# Technology Stack

**Analysis Date:** 2026-02-09

## Languages

**Primary:**
- Python 3.10+ - Core application language for translation engine, CLI, and training utilities

## Runtime

**Environment:**
- Python 3.10 or higher (specified in `pyproject.toml`)

**Package Manager:**
- pip - Standard Python package manager
- Lockfile: Not enforced (dependency pinning via `pyproject.toml` version constraints)

## Frameworks

**Core:**
- Transformers (4.35.0+) - Hugging Face library for loading and running NLLB-200 models, source in `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\translator.py`
- Torch (2.0.0+) - Deep learning framework for model inference, CPU and GPU support

**CLI/Interface:**
- Click (8.1.0+) - Command-line interface framework, implemented in `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\cli.py`

**Document Processing:**
- python-docx (0.8.11+) - Reading/writing Word documents (.docx), used in `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\document_processor.py`
- pdfplumber (0.10.0+) - PDF text extraction, primary PDF handler
- PyMuPDF/fitz (1.23.0+) - Alternative PDF processing for scanned documents

**Testing:**
- pytest (7.4.0+) - Testing framework (dev optional dependency)

**Build/Dev:**
- black (23.0.0+) - Code formatter (dev optional dependency)
- ruff (0.1.0+) - Fast Python linter (dev optional dependency)
- hatchling - Build backend in `pyproject.toml`

## Key Dependencies

**Critical - Translation Core:**
- transformers (4.35.0+) - Model loading and inference
- torch (2.0.0+) - Neural network runtime, supports CPU/CUDA/MPS devices
- sentencepiece (0.1.99+) - Tokenization library for subword tokenization

**Evaluation:**
- sacrebleu (2.3.0+) - Evaluation metrics (BLEU, chrF++, TER) in `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\evaluation.py`

**Document Handling:**
- python-docx (0.8.11+) - DOCX read/write operations
- pdfplumber (0.10.0+) - PDF text extraction
- PyMuPDF (1.23.0+) - Fallback PDF handling

**Text Processing:**
- pandas (2.0.0+) - Data manipulation for corpus processing
- tqdm (4.66.0+) - Progress bars for batch operations

**Optional - Training:**
- peft (0.6.0+) - Parameter-Efficient Fine-Tuning (LoRA) in `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\training\lora_finetune.py`
- datasets (2.14.0+) - Dataset loading and processing for training
- accelerate (0.24.0+) - Distributed training utilities
- bitsandbytes (0.41.0+) - 8-bit quantization support for memory efficiency

**Optional - Tokenization:**
- alta-tokenizer - YALI Labs Kinyarwanda tokenizer for morphological preprocessing, referenced in `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\translator.py` (lines 182-192)

**Optional - Benchmarking:**
- googletrans - For comparison with Google Translate (optional, lazy-loaded in `translator.py`)

## Configuration

**Environment:**
- Configuration via Python dataclasses and command-line arguments
- TrainingConfig dataclass in `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\training\lora_finetune.py` manages training parameters
- Model size selection: 'small' (600M, CPU-friendly), 'medium' (1.3B, GPU), 'large' (3.3B, high-end GPU)

**Build:**
- `pyproject.toml` at `C:\git\SimplyMobilizing\kinyarwanda-translator\pyproject.toml`
- Configuration includes:
  - Project metadata (name, version, description, authors)
  - Dependencies (core, optional dev, training, tokenizer)
  - Tool configuration for ruff (line-length: 100, target: py310) and black (line-length: 100, target: py310)
  - Entry point script: `kin-translate` → `kinyarwanda_translator.cli:main`

## Platform Requirements

**Development:**
- Python 3.10+ installed
- pip package manager
- For PDF support: pdfplumber or PyMuPDF (either installed)
- For DOCX support: python-docx
- For training: NVIDIA CUDA toolkit (optional, for GPU acceleration) or CPU fallback

**Production:**
- Python 3.10+ runtime
- Minimum 4GB RAM for small model (600M), 8GB+ for medium/large models
- CPU or GPU device support:
  - CPU inference: Supported via torch CPU backend
  - CUDA: Auto-detected if torch.cuda.is_available()
  - MPS (Apple Silicon): Auto-detected via torch.backends.mps
  - Device selection is automatic in `KinyarwandaTranslator.__init__` (lines 82-90 in `translator.py`)
- Disk space: ~2GB for model weights + dependencies

---

*Stack analysis: 2026-02-09*
