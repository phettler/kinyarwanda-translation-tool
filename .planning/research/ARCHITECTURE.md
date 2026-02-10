# Architecture Research: Translation Review Workflow

**Domain:** Web-based translation review tool with Gemini API backend
**Researched:** 2026-02-09 (Updated for Gemini API)
**Confidence:** HIGH

## Key Architecture Decision: Gemini API

Based on empirical testing, **Gemini 2.0 Flash** provides superior Kinyarwanda translation quality compared to local NLLB models. This significantly simplifies the architecture.

See: [TRANSLATION_ENGINE.md](./TRANSLATION_ENGINE.md) for testing details.

## System Overview (Simplified with Gemini)

```
┌─────────────────────────────────────────────────────────────────────┐
│                        FRONTEND (Browser)                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐             │
│  │ Document     │  │ Side-by-Side │  │ Export       │             │
│  │ Viewer       │  │    Editor    │  │ Controls     │             │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘             │
│         │                  │                  │                      │
│         └──────────────────┴──────────────────┘                      │
│                            │                                          │
│                         REST API                                     │
├─────────────────────────────┼────────────────────────────────────────┤
│                      BACKEND (Python)                                │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │              FastAPI Application Server                     │    │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────────┐             │    │
│  │  │ Document │  │Translation│  │ Export       │             │    │
│  │  │ Routes   │  │ Routes   │  │ Routes       │             │    │
│  │  └────┬─────┘  └────┬─────┘  └──────┬───────┘             │    │
│  └───────┼─────────────┼────────────────┼──────────────────────    │
│          │             │                 │                           │
│  ┌───────┴─────────────┴─────────────────┴───────────────────┐     │
│  │                  Service Layer                              │     │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────────┐             │     │
│  │  │Document  │  │Gemini    │  │Export        │             │     │
│  │  │Processor │  │Translator│  │Service       │             │     │
│  │  └────┬─────┘  └────┬─────┘  └──────┬───────┘             │     │
│  └───────┼─────────────┼────────────────┼──────────────────────     │
│          │             │                 │                           │
│          │             ↓                 │                           │
│          │     ┌──────────────┐         │                           │
│          │     │ Gemini API   │         │                           │
│          │     │ (External)   │         │                           │
│          │     └──────────────┘         │                           │
│          │                               │                           │
├──────────┼───────────────────────────────┼───────────────────────────┤
│                    DATA LAYER (Local Filesystem)                     │
│  ┌──────────┐  ┌──────────┐  ┌──────────────┐                       │
│  │Documents │  │Translation│  │ Exported     │                       │
│  │ (Source) │  │ Memory    │  │ Documents    │                       │
│  └──────────┘  └──────────┘  └──────────────┘                       │
└──────────────────────────────────────────────────────────────────────┘
```

## What Changed from Original Architecture

| Component | Before (NLLB) | After (Gemini) |
|-----------|---------------|----------------|
| Translation Engine | Local NLLB-200 model (2-5GB) | Gemini API (no local model) |
| GPU Requirement | Required for speed | Not needed |
| Fine-tuning | LoRA training pipeline | Not needed (Gemini handles quality) |
| Complexity | High (PyTorch, CUDA, model loading) | Low (REST API calls) |
| Offline Support | Yes | No (requires internet) |
| Cost | Free (compute only) | ~$0.003/document |

### Component Responsibilities

| Component | Responsibility | Typical Implementation |
|-----------|----------------|------------------------|
| **Document Viewer** | Display original document (Word/PDF) | PDF.js for PDF, docx-preview for Word |
| **Side-by-Side Editor** | Show source/target text for editing | React component with Lexical editor |
| **Export Controls** | Export translated document in original format | Format-preserving export (Word→Word, PDF→PDF) |
| **FastAPI Server** | Handle HTTP requests, route to services | FastAPI with uvicorn ASGI server |
| **Document Processor** | Extract text from documents preserving structure | python-docx for Word, PyMuPDF for PDF |
| **Gemini Translator** | Call Gemini API for translations | REST client with retry logic |
| **Export Service** | Generate translated documents in original format | python-docx for Word, PyMuPDF for PDF |
| **Translation Memory** | Store/retrieve previous translations | SQLite database with fuzzy matching |

## Side-by-Side Translation Tool Design

### Core Workflow

```
1. UPLOAD DOCUMENT (Word or PDF)
          ↓
2. EXTRACT TEXT SEGMENTS (preserve structure)
          ↓
3. TRANSLATE VIA GEMINI API (batch segments)
          ↓
4. DISPLAY SIDE-BY-SIDE (English | Kinyarwanda)
          ↓
5. HUMAN REVIEW & EDIT (optional corrections)
          ↓
6. EXPORT IN ORIGINAL FORMAT (Word→Word, PDF→PDF)
```

### Side-by-Side UI Layout

```
┌──────────────────────────────────────────────────────────────────┐
│  [Upload] [Export Word] [Export PDF]              [Progress: 85%]│
├─────────────────────────────┬────────────────────────────────────┤
│       ENGLISH (Source)      │      KINYARWANDA (Target)          │
├─────────────────────────────┼────────────────────────────────────┤
│ All believers, by the Holy  │ Abizera bose, kubera Umwuka        │
│ Spirit, have been empowered │ Wera, bahawe imbaraga zo           │
│ to influence for Christ...  │ kugira uruhare mu kwamamaza...     │
│                             │                     [Edit] [✓]     │
├─────────────────────────────┼────────────────────────────────────┤
│ This course aims to shift   │ Iri somo rigamije guhindura        │
│ this paradigm to the right  │ iyi myumvire ikajya mu             │
│ orientation...              │ cyerekezo cyiza...                 │
│                             │                     [Edit] [✓]     │
├─────────────────────────────┼────────────────────────────────────┤
│ [Segment 3...]              │ [Translation 3...]                 │
└─────────────────────────────┴────────────────────────────────────┘
```

### Export Format Preservation

#### Word Documents (.docx)

```python
from docx import Document

def export_translated_word(original_path: str, translations: dict, output_path: str):
    """Replace English text with Kinyarwanda while preserving formatting."""
    doc = Document(original_path)

    for paragraph in doc.paragraphs:
        original_text = paragraph.text
        if original_text in translations:
            # Preserve runs (formatting spans) structure
            for run in paragraph.runs:
                if run.text.strip():
                    # Map portion of translation to this run
                    run.text = get_translated_portion(run.text, translations)

    doc.save(output_path)
```

#### PDF Documents (.pdf)

```python
import fitz  # PyMuPDF

def export_translated_pdf(original_path: str, translations: dict, output_path: str):
    """Overlay Kinyarwanda text on PDF preserving layout."""
    doc = fitz.open(original_path)

    for page in doc:
        text_instances = page.get_text("dict")["blocks"]

        for block in text_instances:
            if block["type"] == 0:  # Text block
                for line in block["lines"]:
                    for span in line["spans"]:
                        original = span["text"]
                        if original in translations:
                            # Get bounding box
                            bbox = fitz.Rect(span["bbox"])
                            # Redact original
                            page.add_redact_annot(bbox)
                            page.apply_redactions()
                            # Insert translation
                            page.insert_textbox(
                                bbox,
                                translations[original],
                                fontsize=span["size"],
                                fontname=span["font"]
                            )

    doc.save(output_path)
```

### Bilingual Export Option

For side-by-side printed documents:

```python
def export_bilingual_word(original_path: str, translations: dict, output_path: str):
    """Create two-column document: English | Kinyarwanda."""
    doc = Document()

    # Create two-column table
    table = doc.add_table(rows=1, cols=2)
    table.columns[0].width = Inches(3)
    table.columns[1].width = Inches(3)

    # Header row
    table.rows[0].cells[0].text = "English"
    table.rows[0].cells[1].text = "Kinyarwanda"

    # Add segments
    for english, kinyarwanda in translations.items():
        row = table.add_row()
        row.cells[0].text = english
        row.cells[1].text = kinyarwanda

    doc.save(output_path)
```

## Recommended Project Structure

```
simply-mobilizing/
├── kinyarwanda-translator/          # Existing Python package (ML layer)
│   └── src/kinyarwanda_translator/
│       ├── translator.py            # Existing: KinyarwandaTranslator
│       ├── document_processor.py    # Existing: DocumentProcessor
│       └── training/
│           └── lora_finetune.py     # Existing: LoRATrainer
│
├── backend/                         # NEW: Web API server
│   ├── main.py                      # FastAPI app entry point
│   ├── api/
│   │   ├── routes/
│   │   │   ├── documents.py         # Document upload/processing endpoints
│   │   │   ├── translations.py      # Translation endpoints
│   │   │   └── review.py            # Review feedback endpoints
│   │   └── websocket.py             # WebSocket handlers for real-time updates
│   ├── services/
│   │   ├── document_service.py      # Wraps DocumentProcessor + layout extraction
│   │   ├── translation_service.py   # Wraps KinyarwandaTranslator
│   │   ├── review_service.py        # Manages review workflow
│   │   └── training_service.py      # Background job for fine-tuning
│   ├── models/
│   │   ├── schemas.py               # Pydantic models for API
│   │   └── state.py                 # Session/document state management
│   └── storage/
│       ├── translation_memory.py    # TM storage (JSON/SQLite)
│       └── document_store.py        # Document metadata storage
│
├── frontend/                        # NEW: Web UI
│   ├── public/
│   │   └── index.html
│   ├── src/
│   │   ├── components/
│   │   │   ├── PDFViewer.jsx        # PDF display with highlights
│   │   │   ├── SideBySideEditor.jsx # Source/target editor
│   │   │   ├── ReviewPanel.jsx      # Review controls
│   │   │   └── TranslationMemory.jsx # TM suggestions
│   │   ├── services/
│   │   │   ├── api.js               # REST API client
│   │   │   └── websocket.js         # WebSocket client
│   │   ├── state/
│   │   │   └── store.js             # Client-side state (Zustand/Redux)
│   │   └── App.jsx                  # Main application
│   ├── package.json
│   └── vite.config.js               # Build config
│
└── data/                            # Existing: Data storage
    ├── documents/                   # Uploaded PDFs
    ├── translations/                # Translation outputs
    ├── training_data/               # Fine-tuning corpus
    └── models/                      # LoRA adapters
```

### Structure Rationale

- **backend/** - FastAPI server acts as thin orchestration layer wrapping existing ML components. Keeps web concerns separate from ML logic.
- **frontend/** - Modern JavaScript framework (React/Vue) for responsive UI. Compiled to static files served by FastAPI.
- **Existing kinyarwanda-translator/** - No changes needed. Backend services import and use these classes directly.
- **data/** - Filesystem-based storage (local constraint). Consider SQLite for structured data (TM, metadata).

## Architectural Patterns

### Pattern 1: Document Processing Pipeline

**What:** Multi-stage pipeline for extracting translatable text while preserving layout information.

**When to use:** All document uploads. Essential for PDF layout preservation during translation.

**Trade-offs:** More complex than simple text extraction, but necessary for maintaining visual fidelity.

**Example:**
```python
# backend/services/document_service.py
from kinyarwanda_translator import DocumentProcessor
from layout_detection import DocLayoutYOLO  # Integration needed

class DocumentService:
    def __init__(self):
        self.processor = DocumentProcessor()
        self.layout_detector = DocLayoutYOLO()

    async def process_document(self, pdf_path: Path) -> ProcessedDocument:
        # Stage 1: Extract text segments (existing)
        doc = self.processor.process(pdf_path)

        # Stage 2: Detect layout (NEW - from research)
        layout = await self.layout_detector.detect(pdf_path)

        # Stage 3: Merge text with coordinates
        for segment in doc.segments:
            segment.bbox = layout.get_bbox(segment.source_location)

        return doc
```

### Pattern 2: Human-in-the-Loop with Immediate Fine-tuning

**What:** Capture human edits as training data and trigger incremental model updates.

**When to use:** Every time a reviewer approves a corrected translation. Implements active learning.

**Trade-offs:** Requires background job processing. Training can take minutes-hours depending on data size.

**Example:**
```python
# backend/services/review_service.py
from kinyarwanda_translator.training import LoRATrainer
import asyncio

class ReviewService:
    def __init__(self, training_service):
        self.training_service = training_service
        self.feedback_queue = []

    async def submit_correction(self, source: str, original: str,
                               corrected: str, approved: bool):
        # Store in translation memory
        await self.tm.add_entry(source, corrected, score=5.0)

        # Queue for training if approved
        if approved:
            self.feedback_queue.append({
                'source': source,
                'target': corrected
            })

            # Trigger incremental training when threshold reached
            if len(self.feedback_queue) >= 50:  # Configurable
                await self.training_service.queue_training(
                    self.feedback_queue
                )
                self.feedback_queue = []
```

### Pattern 3: Translation Memory with Fuzzy Matching

**What:** Store previous translations and suggest similar segments to reviewers.

**When to use:** Before sending text to ML model. Can save translation costs and improve consistency.

**Trade-offs:** Requires fuzzy string matching (CPU cost). Benefits increase with TM size.

**Example:**
```python
# backend/storage/translation_memory.py
from rapidfuzz import fuzz
import json

class TranslationMemory:
    def __init__(self, store_path: Path):
        self.store_path = store_path
        self.entries = self._load()

    def find_matches(self, source_text: str,
                     threshold: float = 0.85) -> list[dict]:
        """Find fuzzy matches for source text."""
        matches = []

        for entry in self.entries:
            similarity = fuzz.ratio(
                source_text.lower(),
                entry['source'].lower()
            ) / 100.0

            if similarity >= threshold:
                matches.append({
                    'source': entry['source'],
                    'target': entry['target'],
                    'similarity': similarity
                })

        return sorted(matches, key=lambda x: x['similarity'], reverse=True)
```

### Pattern 4: WebSocket State Synchronization

**What:** Real-time updates between server and client for collaborative features.

**When to use:** Translation progress updates, multi-user review (future), model training status.

**Trade-offs:** More complex than REST. Requires connection management and reconnection logic.

**Example:**
```python
# backend/api/websocket.py
from fastapi import WebSocket
from typing import Dict, Set

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, Set[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, session_id: str):
        await websocket.accept()
        if session_id not in self.active_connections:
            self.active_connections[session_id] = set()
        self.active_connections[session_id].add(websocket)

    async def broadcast_to_session(self, session_id: str, message: dict):
        """Send message to all connections in a session."""
        if session_id in self.active_connections:
            for connection in self.active_connections[session_id]:
                await connection.send_json(message)

# Usage in routes
@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    await manager.connect(websocket, session_id)
    try:
        while True:
            data = await websocket.receive_json()
            # Process and broadcast
            await manager.broadcast_to_session(
                session_id,
                {"type": "update", "data": data}
            )
    except WebSocketDisconnect:
        manager.disconnect(websocket, session_id)
```

### Pattern 5: Microservice-Style Separation (Future Scaling)

**What:** Separate translation service from web server for independent scaling.

**When to use:** If translation becomes bottleneck or needs GPU resources separate from web server.

**Trade-offs:** Adds complexity. Only needed if processing >100 concurrent translations.

**Example:**
```python
# For now: monolithic (translation service in same process)
# Future: Separate translation service communicating via Redis queue

# backend/services/translation_service.py
class TranslationService:
    def __init__(self, translator: KinyarwandaTranslator):
        self.translator = translator  # Same process (current)
        # self.queue = RedisQueue()   # Future: external service

    async def translate_batch(self, texts: list[str]) -> list[dict]:
        # Current: direct call
        results = self.translator.translate_batch(texts)

        # Future: queue job and poll
        # job_id = await self.queue.enqueue('translate', texts)
        # results = await self.queue.wait_for_result(job_id)

        return results
```

## Data Flow

### Request Flow: Document Translation

```
[User uploads PDF]
    ↓
[FastAPI /documents/upload] → [DocumentService.process_document()]
    ↓                              ↓
[Store document metadata]      [DocumentProcessor.process()] (existing)
    ↓                              ↓
[WebSocket: processing]        [Layout detection (DocLayout-YOLO)]
    ↓                              ↓
[TranslationService.translate_batch()]
    ↓                              ↓
[KinyarwandaTranslator.translate_batch()] (existing)
    ↓                              ↓
[Store translations]           [Check Translation Memory first]
    ↓                              ↓
[WebSocket: complete]          [Return TranslationResult objects]
    ↓
[Client displays in side-by-side editor]
```

### Request Flow: Human Review & Fine-tuning

```
[User edits translation]
    ↓
[Client: debounced autosave] → [REST: PATCH /translations/{id}]
    ↓                              ↓
[TranslationMemory.add_entry()] [Store corrected version]
    ↓
[User clicks "Approve"]
    ↓
[REST: POST /review/approve] → [ReviewService.submit_correction()]
    ↓                              ↓
[Add to feedback queue]        [Feedback count >= 50?]
    ↓                              ↓
                                [YES] → [TrainingService.queue_training()]
                                   ↓
                            [Background job: LoRATrainer.train()] (existing)
                                   ↓
                            [Save new LoRA adapter]
                                   ↓
                            [WebSocket: model_updated event]
                                   ↓
                            [TranslationService reloads model]
```

### State Management

```
CLIENT STATE (Zustand/Redux)
    ↓ (load)
[Current Document] ← REST API → [Server-side session state]
[Current Segment]                     ↓
[Edit History]                   [PostgreSQL/SQLite]
[TM Suggestions]                       OR
    ↓ (persist)                  [In-memory (single user)]
WebSocket / REST API
```

## Scaling Considerations

| Scale | Architecture Adjustments |
|-------|--------------------------|
| **1 user (local workstation)** | Monolithic: FastAPI + frontend in same process. SQLite for metadata. Model runs on CPU. Sufficient for MVP. |
| **2-10 users (small team)** | Separate frontend build. FastAPI on dedicated port. Consider GPU for translation. SQLite still fine. Add basic auth. |
| **10-100 users (organization)** | Redis for WebSocket pub/sub. PostgreSQL for metadata. Dedicated GPU server for translation. Horizontal scaling of FastAPI workers. CDN for static frontend. |
| **100+ users (enterprise)** | Microservices: separate translation service. Load balancer. Document processing queue (Celery/Redis). Model caching layer. Consider managed ML inference service. |

### Scaling Priorities

1. **First bottleneck:** Translation model inference (CPU-bound)
   - **Fix:** Move to GPU, or use quantized model (8-bit), or implement request batching

2. **Second bottleneck:** WebSocket connection limits
   - **Fix:** Redis pub/sub for cross-process communication, add more FastAPI workers

3. **Third bottleneck:** PDF processing (memory-bound for large files)
   - **Fix:** Background job queue, chunk processing, streaming uploads

## Anti-Patterns

### Anti-Pattern 1: Synchronous Translation in Request Handler

**What people do:** Call `translator.translate()` directly in FastAPI route handler, blocking the request.

**Why it's wrong:** Blocks event loop. Can't handle concurrent requests. Translation takes 1-5 seconds per batch.

**Do this instead:** Use FastAPI BackgroundTasks or async job queue.

```python
# BAD
@app.post("/translate")
def translate_document(doc_id: str):
    doc = load_document(doc_id)
    results = translator.translate_batch(doc.texts)  # BLOCKS!
    return results

# GOOD
@app.post("/translate")
async def translate_document(
    doc_id: str,
    background_tasks: BackgroundTasks
):
    background_tasks.add_task(
        translation_service.translate_document_async,
        doc_id
    )
    return {"status": "processing", "doc_id": doc_id}
```

### Anti-Pattern 2: Recreating PDF from Scratch

**What people do:** Translate text, then try to rebuild PDF with new text using libraries like ReportLab.

**Why it's wrong:** Loses original layout, fonts, images, formatting. Extremely difficult to match original appearance.

**Do this instead:** Use coordinate-based replacement. Overlay translated text at original positions.

```python
# BAD
def create_translated_pdf(original_pdf, translations):
    new_pdf = ReportLab.Canvas()
    for text in translations:
        new_pdf.drawString(x, y, text)  # Where do x, y come from?
    return new_pdf

# GOOD
def overlay_translations(original_pdf, translations_with_coords):
    pdf_doc = fitz.open(original_pdf)
    for page in pdf_doc:
        for trans in translations_with_coords:
            page.add_redact_annot(trans.bbox)  # Remove original
            page.apply_redactions()
            page.insert_textbox(trans.bbox, trans.text)  # Add translation
    return pdf_doc
```

### Anti-Pattern 3: Training on Every Edit

**What people do:** Trigger LoRA fine-tuning immediately when user makes a correction.

**Why it's wrong:** Fine-tuning takes 5-30 minutes. Wasteful for single edits. Model thrashing with tiny updates.

**Do this instead:** Batch feedback (50-100 corrections) before training. Schedule nightly training jobs.

```python
# BAD
async def on_correction(source, target):
    await tm.add(source, target)
    await trainer.train([{'source': source, 'target': target}])  # WAY TOO EXPENSIVE

# GOOD
async def on_correction(source, target):
    await tm.add(source, target)
    await feedback_queue.append(source, target)

    if len(feedback_queue) >= 50:
        await schedule_training_job(feedback_queue)
        feedback_queue.clear()
```

### Anti-Pattern 4: Storing Everything in Memory

**What people do:** Load all documents, translations, TM entries into Python dictionaries.

**Why it's wrong:** Memory grows unbounded. Can't survive server restarts. Can't share across processes.

**Do this instead:** Use SQLite (simple) or PostgreSQL (production) for structured data. Filesystem for documents.

```python
# BAD
class TranslationMemory:
    def __init__(self):
        self.entries = []  # Grows forever, lost on restart

# GOOD
class TranslationMemory:
    def __init__(self, db_path: str):
        self.conn = sqlite3.connect(db_path)
        self._create_tables()

    def add_entry(self, source, target):
        self.conn.execute(
            "INSERT INTO translations (source, target, timestamp) VALUES (?, ?, ?)",
            (source, target, datetime.now())
        )
        self.conn.commit()
```

### Anti-Pattern 5: Client-Side Only State

**What people do:** Store document edits, review status only in browser (localStorage/Redux).

**Why it's wrong:** Lost on browser refresh. Can't collaborate. No server audit trail.

**Do this instead:** Server is source of truth. Client caches locally, syncs on change.

```javascript
// BAD
function saveEdit(segmentId, newText) {
    localStorage.setItem(`segment_${segmentId}`, newText);  // Only local
}

// GOOD
async function saveEdit(segmentId, newText) {
    // Optimistic update
    updateLocalState(segmentId, newText);

    // Persist to server
    try {
        await api.updateSegment(segmentId, newText);
    } catch (error) {
        // Rollback on failure
        revertLocalState(segmentId);
    }
}
```

## Integration Points

### External Services

| Service | Integration Pattern | Notes |
|---------|---------------------|-------|
| **DocLayout-YOLO** | Python library import or Docker container | For PDF layout detection. ~300MB model download. GPU optional but faster. |
| **PDF.js** | Frontend JavaScript library (CDN or npm) | For rendering PDFs in browser. MIT license, no API key needed. |
| **Translation Memory** | Local SQLite database | No external service. Consider Postgres for multi-user. |
| **Model Storage** | HuggingFace Hub (optional) | For sharing fine-tuned models. Local filesystem works fine. |

### Internal Boundaries

| Boundary | Communication | Notes |
|----------|---------------|-------|
| **Frontend ↔ Backend** | REST API + WebSocket | REST for CRUD, WebSocket for real-time updates (translation progress, model training status). |
| **Backend ↔ ML Layer** | Direct Python imports | Same process. KinyarwandaTranslator, DocumentProcessor, LoRATrainer are Python classes. |
| **Backend ↔ Storage** | Filesystem + SQLite | Documents on disk, metadata in SQLite. Consider Postgres for production. |
| **Translation Service ↔ TM** | Direct function calls | Same process. TM lookup before ML translation. |
| **Training Service ↔ GPU** | PyTorch CUDA calls | If GPU available. Falls back to CPU (slower). |

## Build Order Implications

Based on dependencies and risk, recommended build sequence:

### Phase 1: Backend API Foundation (Weeks 1-2)
**Build:** FastAPI server, document upload endpoint, basic translation endpoint
**Why first:** Establishes integration with existing ML components. Can test without UI.
**Depends on:** Existing KinyarwandaTranslator, DocumentProcessor
**Deliverable:** Can upload PDF, get translated segments via API

### Phase 2: PDF Layout Preservation (Weeks 2-3)
**Build:** Integrate DocLayout-YOLO, extract text with coordinates, overlay translations
**Why second:** High-risk technical component. Validate approach early.
**Depends on:** Phase 1 (document processing endpoint)
**Deliverable:** Translated PDFs maintain original layout

### Phase 3: Frontend Editor (Weeks 3-5)
**Build:** React/Vue app, side-by-side editor, PDF viewer integration
**Why third:** Can develop against Phase 1 API. Most user-visible component.
**Depends on:** Phase 1 (API endpoints)
**Deliverable:** Web UI for reviewing translations

### Phase 4: Real-time Updates (Week 5-6)
**Build:** WebSocket connection, live translation progress, status updates
**Why fourth:** Enhancement to Phase 3. Not critical path.
**Depends on:** Phase 3 (frontend app)
**Deliverable:** User sees live progress instead of waiting

### Phase 5: Translation Memory (Week 6-7)
**Build:** SQLite storage, fuzzy matching, TM suggestions in UI
**Why fifth:** Quality improvement. Works independently.
**Depends on:** Phase 3 (editor to display suggestions)
**Deliverable:** Faster translations via reuse

### Phase 6: Incremental Fine-tuning (Week 7-9)
**Build:** Feedback collection, training job queue, model hot-reloading
**Why last:** Uses existing LoRATrainer. Most complex workflow.
**Depends on:** Phase 5 (need TM for storing corrections)
**Deliverable:** Model improves from human feedback

## Technology Choices (From Existing Codebase)

| Layer | Technology | Reason |
|-------|-----------|--------|
| **ML Framework** | PyTorch + HuggingFace Transformers | Already in use. NLLB-200 model requires it. |
| **Translation Model** | Meta NLLB-200 (600M-3.3B params) | Already in use. Best open-source multilingual model. |
| **Fine-tuning** | LoRA (PEFT library) | Already in use. Parameter-efficient, works on consumer GPU. |
| **Document Processing** | python-docx, pdfplumber/PyMuPDF | Already in use. Standard Python libraries. |
| **Backend Framework** | FastAPI | Best Python async web framework in 2026. Native WebSocket support. |
| **Frontend Framework** | React or Vue | Modern, component-based. Large ecosystem. |
| **Frontend Build** | Vite | Fast, modern. Better than webpack for 2026. |
| **Layout Detection** | DocLayout-YOLO | From research: SOTA for PDF layout in 2025-26. |
| **Translation Memory** | SQLite + rapidfuzz | Simple, local, no external dependencies. |
| **Job Queue** | FastAPI BackgroundTasks (MVP) → Celery (production) | Start simple, scale when needed. |

## Sources

**CAT Tool Architecture:**
- [CAT Tools Explained: Features, Benefits & Best Options in 2026](https://geotargetly.com/blog/cat-tools)
- [Computer-Assisted Translation - Wikipedia](https://en.wikipedia.org/wiki/Computer-assisted_translation)
- [Translation API Architecture: Building Scalable Language Infrastructure](https://translated.com/resources/translation-api-architecture-scalable-language-infrastructure)

**PDF Layout Preservation:**
- [PDFMathTranslate: Scientific Document Translation Preserving Layouts](https://arxiv.org/html/2507.03009v2)
- [How to Translate a PDF While Preserving Layout Using XLIFF and SDK](https://apryse.com/blog/translate-pdf-preserve-layout-xliff-sdk)
- [How LLMs Can Actually Translate PDFs (Layout Matters)](https://medium.com/@turgutgvcn/how-llms-can-actually-translate-pdfs-layout-matters-f990b175b6e7)

**Machine Translation & Fine-tuning:**
- [Continual Learning for Multilingual Neural Machine Translation](https://openreview.net/forum?id=Gzuzpl4Jje)
- [Fine-Tuning Large Language Models for Adaptive Machine Translation](https://arxiv.org/html/2312.12740v1)
- [Parameter-efficient fine-tuning in large language models](https://link.springer.com/article/10.1007/s10462-025-11236-4)

**Human-in-the-Loop:**
- [The Human-In-The-Loop - ModernMT](https://blog.modernmt.com/human-in-the-loop/)
- [What is Human in the Loop AI Translation? - LILT](https://lilt.com/blog/human-in-the-loop-ai-translation)
- [Human-in-the-Loop Review Workflows for LLM Applications](https://www.comet.com/site/blog/human-in-the-loop/)

**FastAPI & WebSockets:**
- [WebSockets - FastAPI Official Docs](https://fastapi.tiangolo.com/advanced/websockets/)
- [Real-time Communication in Python with WebSockets and FastAPI](https://leapcell.io/blog/real-time-communication-in-python-with-websockets-and-fastapi)
- [How to Build WebSocket Servers with FastAPI and Redis](https://oneuptime.com/blog/post/2026-01-25-websocket-servers-fastapi-redis/view)

**Collaborative Editing:**
- [Building Collaborative Interfaces: Operational Transforms vs. CRDTs](https://dev.to/puritanic/building-collaborative-interfaces-operational-transforms-vs-crdts-2obo)
- [How collaborative editing drove CKEditor 5's architecture](https://ckeditor.com/blog/lessons-learned-from-creating-a-rich-text-editor-with-real-time-collaboration/)

**Local Translation (No Cloud):**
- [Browser-based multilingual translation without the cloud - Bergamot Project](https://cordis.europa.eu/article/id/442389-browser-based-multilingual-translation-without-the-cloud)
- [LibreTranslate - Free and Open Source Machine Translation API](https://github.com/LibreTranslate/LibreTranslate)

**Python Backend Architecture:**
- [AI Chat: JavaScript frontend + Python backend - Microsoft](https://learn.microsoft.com/en-us/azure/developer/javascript/ai/chat-app-with-separate-front-back-end)
- [Top Python Web Development Frameworks in 2026](https://reflex.dev/blog/2026-01-09-top-python-web-frameworks-2026/)

**Document Processing Pipelines:**
- [Building a Scalable OCR Pipeline - HealthEdge](https://healthedge.com/resources/blog/building-a-scalable-ocr-pipeline-technical-architecture-behind-healthedge-s-document-processing-platform)
- [Document Processing Platform Guide: AI, OCR & IDP Solutions 2025](https://www.v7labs.com/blog/document-processing-platform)

---
*Architecture research for: Translation Review Workflow with ML Backend*
*Researched: 2026-02-09*
