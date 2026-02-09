from pathlib import Path
from typing import List, Dict, Any
from docx import Document
from docx.shared import Pt
import uuid
import zipfile
import xml.etree.ElementTree as ET


def extract_textbox_content(docx_path: Path) -> List[Dict[str, Any]]:
    """Extract text from text boxes/shapes in a Word document."""
    segments = []

    # Word XML namespaces
    namespaces = {
        'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
        'wp': 'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing',
        'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
        'wps': 'http://schemas.microsoft.com/office/word/2010/wordprocessingShape',
        'mc': 'http://schemas.openxmlformats.org/markup-compatibility/2006',
    }

    with zipfile.ZipFile(docx_path) as z:
        xml_content = z.read('word/document.xml')
        root = ET.fromstring(xml_content)

        # Find all text box content elements
        # Text boxes are in wps:txbx/w:txbxContent or similar paths
        for txbx in root.iter():
            if txbx.tag.endswith('}txbxContent'):
                # Get all paragraphs in this text box
                paragraphs = []
                for p in txbx.iter():
                    if p.tag.endswith('}p'):
                        # Collect all text in this paragraph
                        para_text = []
                        for t in p.iter():
                            if t.tag.endswith('}t') and t.text:
                                para_text.append(t.text)
                        if para_text:
                            paragraphs.append(''.join(para_text))

                # Join paragraphs that belong to the same text box
                if paragraphs:
                    full_text = '\n'.join(paragraphs).strip()
                    if full_text:
                        segments.append({
                            "id": str(uuid.uuid4()),
                            "index": len(segments),
                            "source": full_text,
                            "target": "",
                            "style": "TextBox",
                            "approved": False
                        })

    return segments


def extract_segments(docx_path: Path) -> List[Dict[str, Any]]:
    """Extract text segments from a Word document (paragraphs + text boxes)."""
    doc = Document(docx_path)
    segments = []
    index = 0

    # Extract regular paragraphs
    for para in doc.paragraphs:
        text = para.text.strip()
        if text:
            style_name = para.style.name if para.style else "Normal"
            segments.append({
                "id": str(uuid.uuid4()),
                "index": index,
                "source": text,
                "target": "",
                "style": style_name,
                "approved": False
            })
            index += 1

    # Extract table content
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                text = cell.text.strip()
                if text:
                    segments.append({
                        "id": str(uuid.uuid4()),
                        "index": index,
                        "source": text,
                        "target": "",
                        "style": "TableCell",
                        "approved": False
                    })
                    index += 1

    # Extract text box content
    textbox_segments = extract_textbox_content(docx_path)
    for seg in textbox_segments:
        seg["index"] = index
        segments.append(seg)
        index += 1

    return segments


def export_translated_document(
    original_path: Path,
    segments: List[Dict[str, Any]],
    output_path: Path
) -> Path:
    """Export translated document preserving original formatting."""
    doc = Document(original_path)

    # Build lookup from original text to translation
    translation_map = {seg["source"]: seg["target"] for seg in segments}

    # Replace in paragraphs
    for para in doc.paragraphs:
        original_text = para.text.strip()
        if original_text in translation_map and translation_map[original_text]:
            translated = translation_map[original_text]

            if para.runs:
                first_run = para.runs[0]
                font_name = first_run.font.name
                font_size = first_run.font.size
                bold = first_run.font.bold
                italic = first_run.font.italic

                for run in para.runs:
                    run.text = ""

                first_run.text = translated
                if font_name:
                    first_run.font.name = font_name
                if font_size:
                    first_run.font.size = font_size
                first_run.font.bold = bold
                first_run.font.italic = italic
            else:
                para.text = translated

    # Replace in tables
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                original_text = cell.text.strip()
                if original_text in translation_map and translation_map[original_text]:
                    # Replace cell text (simplified - loses some formatting)
                    for para in cell.paragraphs:
                        if para.text.strip() == original_text:
                            if para.runs:
                                for run in para.runs:
                                    run.text = ""
                                para.runs[0].text = translation_map[original_text]
                            else:
                                para.text = translation_map[original_text]

    # Note: Text boxes require direct XML manipulation which is complex
    # For now, text box translations are available in bilingual export

    doc.save(output_path)
    return output_path


def export_bilingual_document(
    segments: List[Dict[str, Any]],
    output_path: Path
) -> Path:
    """Export side-by-side bilingual document."""
    doc = Document()

    doc.add_heading("Bilingual Translation", 0)

    table = doc.add_table(rows=1, cols=2)
    table.style = "Table Grid"

    header_cells = table.rows[0].cells
    header_cells[0].text = "English"
    header_cells[1].text = "Kinyarwanda"

    for cell in header_cells:
        for para in cell.paragraphs:
            for run in para.runs:
                run.font.bold = True

    for seg in segments:
        if seg["source"].strip():
            row = table.add_row()
            row.cells[0].text = seg["source"]
            row.cells[1].text = seg["target"] or "[Not translated]"

    doc.save(output_path)
    return output_path
