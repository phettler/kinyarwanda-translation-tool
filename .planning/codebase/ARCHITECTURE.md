# Architecture

**Analysis Date:** 2026-02-09

## Pattern Overview

**Overall:** Modular Python application with layered separation of concerns - Core translation engine, document processing abstraction, evaluation metrics, CLI orchestration, and optional training module.

**Key Characteristics:**
- Clean separation between inference (translation) and fine-tuning workflows
- Lazy-loading pattern for expensive model initialization (GPU/memory optimized)
- Composition-based design with pluggable components (ALTA tokenizer optional)
- Command-centric CLI interface with independent subcommands for distinct workflows

## Layers

**Application Entry Point:**
- Purpose: CLI command routing and user interaction
- Location: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\cli.py`
- Contains: Click command group with subcommands (translate, batch, train, evaluate, quick, corpus)
- Depends on: All other layers
- Used by: End users via `kin-translate` CLI command

**Translation Engine (Core):**
- Purpose: English-to-Kinyarwanda translation using NLLB-200 with optional LoRA fine-tuning
- Location: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\translator.py`
- Contains: `KinyarwandaTranslator` class with lazy-loaded model, batch translation, document translation
- Depends on: transformers, torch, optional peft (PEFT for LoRA), optional ALTA tokenizer
- Used by: CLI commands, Python API consumers, example scripts

**Document Processing Layer:**
- Purpose: Extract and normalize text from multiple document formats while tracking structure for reconstruction
- Location: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\document_processor.py`
- Contains: `DocumentProcessor` (format detection and routing), `ProcessedDocument` (segment container), `TextSegment` (unit of text with metadata)
- Supports: DOCX, PDF (pdfplumber or PyMuPDF), TXT, MD
- Depends on: python-docx, pdfplumber/PyMuPDF (conditional imports)
- Used by: CLI translate/batch commands, Python API consumers

**Evaluation Layer:**
- Purpose: Measure translation quality using BLEU, chrF++ metrics; track human feedback for continuous improvement
- Location: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\evaluation.py`
- Contains: `TranslationEvaluator` (automated metrics), `HumanEvaluationTracker` (feedback logging), `EvaluationResult` (metrics container)
- Depends on: sacrebleu
- Used by: CLI evaluate command, Python API for quality assessment

**Training/Fine-Tuning Module:**
- Purpose: Domain-specific model adaptation using LoRA (Parameter-Efficient Fine-Tuning)
- Location: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\training\lora_finetune.py`
- Contains: `LoRATrainer` (training orchestration), `TrainingConfig` (hyperparameter container), helper functions
- Depends on: transformers, torch, peft, datasets, accelerate, bitsandbytes (optional quantization)
- Used by: CLI train command, Python API for training workflows
- Special feature: Lazy model loading with optional 8-bit/4-bit quantization for memory efficiency

**Package Interface:**
- Location: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\__init__.py`
- Exports: `KinyarwandaTranslator`, `DocumentProcessor`, `TranslationEvaluator` (public API)

## Data Flow

**Basic Translation Workflow:**

1. User invokes CLI: `kin-translate translate document.docx`
2. CLI layer (`cli.py`) parses arguments and invokes `DocumentProcessor.process()`
3. Document processor extracts segments from DOCX/PDF/TXT, returns `ProcessedDocument`
4. CLI layer initializes `KinyarwandaTranslator` with optional LoRA adapter
5. Translator lazy-loads NLLB-200 model and tokenizer from HuggingFace
6. CLI calls `translator.translate_document()` which internally calls `translate_batch()`
7. Translation produces `TranslationResult` objects (source, target, metadata)
8. CLI writes results to output file (DOCX or text format)

**Batch Translation Workflow:**

1. `kin-translate batch ./input_dir -o ./output_dir`
2. Document processor scans directory with `process_directory()` (recursive by default)
3. For each document:
   - Extract segments
   - Call `translate_batch()` with progress tracking
   - Write to output directory preserving structure

**Fine-Tuning Workflow:**

1. User prepares parallel corpus (TSV: source|target columns)
2. `kin-translate train corpus.tsv -o ./my_model --epochs 5`
3. `LoRATrainer` loads base NLLB-200 model
4. Applies LoRA configuration (rank=16, alpha=32 by default)
5. Trains on parallel corpus for specified epochs with validation split (10% default)
6. Saves LoRA adapter weights to output directory
7. User can then use adapter: `KinyarwandaTranslator(lora_path="./my_model")`

**Evaluation Workflow:**

1. `kin-translate evaluate --test test_set.tsv`
2. Load test data (TSV with source and target columns)
3. Generate translations using current model
4. Calculate BLEU and chrF++ metrics against references
5. Optional: Compare with Google Translate baseline
6. Output JSON report with scores and comparison deltas

**Human Evaluation Loop (Continuous Improvement):**

1. `HumanEvaluationTracker.log_evaluation()` records reviewer feedback
2. Stores in JSONL for audit trail, CSV for corrections
3. `export_corrections_for_training()` extracts human corrections
4. Corrections feed into next fine-tuning cycle
5. `get_statistics()` provides quality trends by category/reviewer

## Key Abstractions

**TranslationResult:**
- Purpose: Container for a single translation with metadata
- Examples: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\translator.py` line 18-26
- Pattern: Dataclass with source, target, language codes, confidence, model name
- Used for: Both single and batch translation returns

**ProcessedDocument:**
- Purpose: Represents extracted document with preserved structure information
- Examples: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\document_processor.py` line 26-45
- Pattern: Container with segments list, metadata dict, and derived properties (full_text, sentences)
- Used for: Tracking document structure across processing pipeline

**TextSegment:**
- Purpose: Atomic unit of translatable text with formatting metadata
- Examples: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\document_processor.py` line 12-23
- Pattern: Dataclass with text, segment_type (paragraph/heading/list_item/table_cell), style dict, source_location
- Used for: Reconstructing formatted documents after translation

**EvaluationResult:**
- Purpose: Container for automated translation quality metrics
- Examples: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\evaluation.py` line 16-25
- Pattern: Dataclass with BLEU, chrF++ scores, optional TER, human_score, sample_count, details dict
- Used for: Quantifying translation quality, comparing models

**TrainingConfig:**
- Purpose: Encapsulate all LoRA fine-tuning hyperparameters with serialization
- Examples: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\training\lora_finetune.py` line 38-96
- Pattern: Dataclass with to_dict/from_dict for serialization, save/load for persistence
- Used for: Reproducible training experiments, config reuse

## Entry Points

**CLI Command: translate**
- Location: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\cli.py` line 34-88
- Triggers: User runs `kin-translate translate <input_file>`
- Responsibilities: Parse options (model size, LoRA path, output format), load document, translate, write output

**CLI Command: batch**
- Location: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\cli.py` line 91-133
- Triggers: User runs `kin-translate batch <input_dir>`
- Responsibilities: Recursively process all supported formats, maintain directory structure, batch translate with progress

**CLI Command: train**
- Location: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\cli.py` line 169-208
- Triggers: User runs `kin-translate train <corpus.tsv>`
- Responsibilities: Parse training config (epochs, batch size, learning rate, etc), orchestrate training, save model

**CLI Command: evaluate**
- Location: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\cli.py` line 211-268
- Triggers: User runs `kin-translate evaluate --test <test_set.tsv>`
- Responsibilities: Load test data, generate translations, calculate metrics, optionally compare with Google

**CLI Command: quick**
- Location: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\cli.py` line 271-282
- Triggers: User runs `kin-translate quick "text to translate"`
- Responsibilities: Translate single sentence, display source and target

**CLI Command: corpus**
- Location: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\cli.py` line 136-166
- Triggers: User runs `kin-translate corpus --english <dir> --kinyarwanda <dir>`
- Responsibilities: Process document pairs, extract parallel corpus, write TSV for training

**Python API Entry:**
- Location: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\__init__.py`
- Classes exported: `KinyarwandaTranslator`, `DocumentProcessor`, `TranslationEvaluator`
- Enables programmatic use without CLI

## Error Handling

**Strategy:** Graceful degradation with informative error messages. Optional dependencies fail at import time with installation instructions.

**Patterns:**

**Import-time errors (optional dependencies):**
- ALTA tokenizer: Logs warning if not available, continues without morphological preprocessing
- Example: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\translator.py` line 182-192

**File format validation:**
- Document processor checks file extension against `SUPPORTED_FORMATS`
- Raises `ValueError` with list of supported formats
- Example: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\document_processor.py` line 100-106

**Format-specific processing errors:**
- DOCX/PDF/text processors catch errors per-file and continue with warnings
- Directory processing doesn't fail on single bad file
- Example: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\document_processor.py` line 308-311

**Model loading errors:**
- Missing HuggingFace model downloads with logging
- LoRA adapter load failures with fallback to base model
- Quantization failures (bitsandbytes missing) with fallback to standard loading
- Examples: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\translator.py` line 136-145, 163-180

## Cross-Cutting Concerns

**Logging:**
- Framework: Python standard `logging` module
- Configuration: Module-level `logger = logging.getLogger(__name__)`
- Usage: Info level for state transitions (model loaded, training started), warnings for degradation (missing optional deps)
- Examples throughout: translator.py, training/lora_finetune.py, evaluation.py

**Validation:**
- Input validation: File existence checks, format validation
- Data validation: Language code resolution with fallback to provided string, document segment text cleaning (normalize whitespace)
- Example: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\document_processor.py` line 21-23 (TextSegment post_init cleanup)

**Device Management (GPU/CPU/Metal):**
- Auto-detection: CUDA > Metal (MPS) > CPU
- Manual override: Accept device parameter in translator and trainer initialization
- Example: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\translator.py` line 82-90

**Memory Optimization:**
- Lazy loading: Model/tokenizer loaded only when accessed (properties with _load_* methods)
- Quantization: Optional 8-bit/4-bit loading for large models
- Batch processing: Configurable batch size for document translation
- Examples: translator.py (lazy-load properties), training/lora_finetune.py (quantization config)

---

*Architecture analysis: 2026-02-09*
