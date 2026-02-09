from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from pathlib import Path
import uuid

from ..config import UPLOAD_DIR, EXPORT_DIR
from ..models.schemas import (
    DocumentResponse, Segment, TranslateRequest,
    UpdateSegmentRequest, ExportRequest
)
from ..services.document_processor import (
    extract_segments, export_translated_document, export_bilingual_document
)
from ..services.gemini_translator import translate_text
from .. import database as db

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(file: UploadFile = File(...)):
    """Upload a Word document and extract segments."""
    if not file.filename.endswith((".docx", ".doc")):
        raise HTTPException(400, "Only Word documents (.docx) are supported")

    # Generate document ID
    doc_id = str(uuid.uuid4())

    # Save uploaded file
    file_path = UPLOAD_DIR / f"{doc_id}_{file.filename}"
    content = await file.read()
    with open(file_path, "wb") as f:
        f.write(content)

    # Extract segments
    segments = extract_segments(file_path)

    # Save to database
    db.save_document(doc_id, file.filename, str(file_path), segments)

    return DocumentResponse(
        id=doc_id,
        filename=file.filename,
        segments=[Segment(**seg) for seg in segments]
    )


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(document_id: str):
    """Get document with all segments."""
    doc = db.get_document(document_id)
    if not doc:
        raise HTTPException(404, "Document not found")

    return DocumentResponse(
        id=doc["id"],
        filename=doc["filename"],
        segments=[Segment(**seg) for seg in doc["segments"]]
    )


@router.post("/{document_id}/translate")
async def translate_document(document_id: str, request: TranslateRequest = None):
    """Translate all or selected segments using Gemini."""
    doc = db.get_document(document_id)
    if not doc:
        raise HTTPException(404, "Document not found")

    segments = doc["segments"]
    translated_count = 0

    for segment in segments:
        # Skip if segment_ids specified and this segment not in list
        if request and request.segment_ids:
            if segment["id"] not in request.segment_ids:
                continue

        # Skip already translated segments (unless specifically requested)
        if segment["target"] and not (request and request.segment_ids):
            continue

        # Translate
        try:
            segment["target"] = translate_text(segment["source"])
            translated_count += 1
        except Exception as e:
            segment["target"] = f"[Translation error: {str(e)}]"

    # Save updated segments
    db.update_segments(document_id, segments)

    return {
        "document_id": document_id,
        "translated_count": translated_count,
        "total_segments": len(segments)
    }


@router.patch("/{document_id}/segments/{segment_id}")
async def update_segment(
    document_id: str,
    segment_id: str,
    request: UpdateSegmentRequest
):
    """Update a segment's translation."""
    doc = db.get_document(document_id)
    if not doc:
        raise HTTPException(404, "Document not found")

    segments = doc["segments"]

    for segment in segments:
        if segment["id"] == segment_id:
            segment["target"] = request.target
            segment["approved"] = request.approved
            # Save to database
            db.update_segments(document_id, segments)
            return {"status": "updated", "segment": Segment(**segment)}

    raise HTTPException(404, "Segment not found")


@router.post("/{document_id}/export")
async def export_document(document_id: str, request: ExportRequest):
    """Export translated document."""
    doc = db.get_document(document_id)
    if not doc:
        raise HTTPException(404, "Document not found")

    original_path = Path(doc["file_path"])

    if request.format == "bilingual":
        output_filename = f"{document_id}_bilingual.docx"
        output_path = EXPORT_DIR / output_filename
        export_bilingual_document(doc["segments"], output_path)
    else:
        output_filename = f"{document_id}_translated.docx"
        output_path = EXPORT_DIR / output_filename
        export_translated_document(original_path, doc["segments"], output_path)

    return FileResponse(
        path=output_path,
        filename=output_filename,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )


@router.get("/")
async def list_documents():
    """List all uploaded documents."""
    return db.list_documents()


@router.delete("/{document_id}")
async def delete_document(document_id: str):
    """Delete a document."""
    doc = db.get_document(document_id)
    if not doc:
        raise HTTPException(404, "Document not found")

    # Delete from database
    db.delete_document(document_id)

    # Optionally delete file
    file_path = Path(doc["file_path"])
    if file_path.exists():
        file_path.unlink()

    return {"status": "deleted", "document_id": document_id}
