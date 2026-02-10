# External Integrations

**Analysis Date:** 2026-02-09

## APIs & External Services

**Hugging Face Model Hub:**
- Facebook NLLB-200 models - Machine translation models hosted on Hugging Face
  - SDK/Client: transformers library
  - Models used:
    - `facebook/nllb-200-distilled-600M` (default, ~600M parameters, CPU-friendly)
    - `facebook/nllb-200-1.3B` (medium, ~1.3B parameters)
    - `facebook/nllb-200-3.3B` (large, ~3.3B parameters)
  - Auto-downloaded on first use via `AutoModelForSeq2SeqLM.from_pretrained()` and `AutoTokenizer.from_pretrained()` in `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\translator.py` (lines 131, 147)
  - Models stored in cache (typically `~/.cache/huggingface/`)

**YALI Labs - ALTA Tokenizer (Optional):**
- Kinyarwanda morphological tokenizer for improved text preprocessing
  - Package: `alta-tokenizer`
  - Integration: Optional enhancement in `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\translator.py` (lines 182-209)
  - Used for preprocessing Kinyarwanda text before translation
  - Lazy-loaded: only imports if `use_alta_tokenizer=True` in constructor

**Google Translate (Optional, Benchmarking Only):**
- Used for comparison/benchmarking of translation quality
  - Package: `googletrans`
  - Integration: Optional, lazy-loaded comparison function in `translator.py` (lines 374-403) and `evaluation.py` (line 348)
  - Not required for core functionality - gracefully handles ImportError if not installed

## Data Storage

**Databases:**
- None - Not applicable. Application is stateless for inference.

**File Storage:**
- Local filesystem only
  - Input documents: Supported formats via DocumentProcessor
    - `.docx` - Word documents (via python-docx)
    - `.pdf` - PDF documents (via pdfplumber or PyMuPDF)
    - `.txt` - Plain text
    - `.md` - Markdown files
  - Output storage: Plain text, Markdown, or DOCX files written to filesystem
  - Model weights: Cached locally from Hugging Face Hub (~2GB for small model)
  - Training corpus: TSV files (tab-separated values) for parallel English/Kinyarwanda pairs
  - LoRA adapters: Saved to local filesystem as fine-tuned weights

**Caching:**
- Hugging Face Hub transformers cache for model weights
  - Location: `~/.cache/huggingface/hub/`
  - Auto-managed by transformers library
- No Redis, Memcached, or other caching services required

## Authentication & Identity

**Auth Provider:**
- None - Application does not use external authentication
- Hugging Face Hub: Public models, no authentication required for model downloads
- Google Translate comparison (if enabled): No authentication required for googletrans library

## Monitoring & Observability

**Error Tracking:**
- None - No external error tracking service integrated
- Logging via Python standard library `logging` module in all modules:
  - `logger = logging.getLogger(__name__)` pattern used throughout
  - Example in `translator.py`: logs model loading, device selection, ALTA tokenizer status
  - Example in `document_processor.py`: logs document processing steps

**Logs:**
- Standard Python logging to console/stderr
- Log level: INFO by default (controlled by Python logging configuration)
- No persistent logging storage configured
- Examples:
  - `logger.info(f"Translator initialized: model={self.model_name}, device={self.device}")` in `translator.py`
  - `logger.warning("ALTA tokenizer not available...")` in `translator.py`

## CI/CD & Deployment

**Hosting:**
- No deployment platform specified - this is a library/tool package
- Can be deployed as:
  - Python package (pip installable via `pip install -e .`)
  - CLI tool (installed via entry point `kin-translate` in pyproject.toml)
  - Library imported into other Python applications

**CI Pipeline:**
- None detected in codebase - No GitHub Actions, GitLab CI, or other CI configuration found

## Environment Configuration

**Required env vars:**
- None explicitly required in code
- Optional environment variables:
  - `HUGGINGFACE_HOME` - Set custom Hugging Face Hub cache directory (used by transformers library)
  - Device control via code parameters, not environment variables:
    - Model size selection via CLI `--model-size` or Python parameter
    - Custom model path via CLI `--model` or Python `model_path` parameter
    - Device auto-detection: CUDA → MPS → CPU (see `translator.py` lines 82-90)

**Secrets location:**
- No secrets stored in codebase
- Hugging Face Hub access: Public models require no authentication tokens
- Google Translate comparison (if enabled): No API keys required for googletrans library

## Webhooks & Callbacks

**Incoming:**
- None - Not applicable. Application is stateless, batch-processing oriented.

**Outgoing:**
- None - Application does not make outbound webhook calls
- All external integrations are request-response (model downloads from Hugging Face Hub)

## Data Flow - Model Downloads

1. User runs translation command via CLI or Python API
2. `KinyarwandaTranslator.__init__()` initializes with model name (default: `facebook/nllb-200-distilled-600M`)
3. On first property access (`.model` or `.tokenizer`), lazy loading occurs:
   - `AutoTokenizer.from_pretrained(model_name)` - Downloads tokenizer from Hugging Face Hub
   - `AutoModelForSeq2SeqLM.from_pretrained(model_name)` - Downloads model weights from Hugging Face Hub
4. Models cached locally in `~/.cache/huggingface/hub/`
5. Optional: Load LoRA adapter weights from local filesystem (if `lora_path` provided)
6. Optional: Load ALTA tokenizer (if `use_alta_tokenizer=True`)
7. Inference proceeds locally with no further external calls (except optional Google Translate comparison)

## Training Data Pipeline

1. User provides parallel corpus (TSV file with `source` and `target` columns) or builds one via `corpus` command
2. `DocumentProcessor.process_directory()` extracts text from documents
3. `extract_parallel_corpus()` creates TSV file from document pairs
4. `LoRATrainer.train()` loads dataset via `datasets` library and trains model
5. Fine-tuned LoRA weights saved to local output directory
6. User can then use custom model via `--model` parameter pointing to local adapter directory

---

*Integration audit: 2026-02-09*
