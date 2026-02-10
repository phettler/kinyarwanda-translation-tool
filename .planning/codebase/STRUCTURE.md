# Codebase Structure

**Analysis Date:** 2026-02-09

## Directory Layout

```
C:\git\SimplyMobilizing\kinyarwanda-translator/
├── src/
│   └── kinyarwanda_translator/          # Main package source
│       ├── __init__.py                  # Public API exports
│       ├── translator.py                # Core translation engine
│       ├── document_processor.py        # Document format handling
│       ├── evaluation.py                # Quality metrics and human feedback
│       ├── cli.py                       # Command-line interface
│       └── training/
│           ├── __init__.py              # Training subpackage
│           └── lora_finetune.py         # LoRA fine-tuning implementation
├── examples/
│   └── quickstart.py                    # Usage examples and demos
├── scripts/
│   ├── download_resources.py            # Model/data downloading utilities
│   └── test_translation.py              # Translation testing script
├── docs/
│   └── EXISTING_RESOURCES.md            # Resource inventory
├── data/
│   └── downloads/
│       └── translation_models/          # Downloaded fine-tuned models
├── pyproject.toml                       # Project metadata, dependencies
└── README.md                            # User documentation
```

## Directory Purposes

**src/kinyarwanda_translator/**
- Purpose: Core package implementation with translation, document processing, evaluation, training
- Contains: Python modules for inference, training, and quality assessment
- Key files: `translator.py` (engine), `document_processor.py` (I/O), `evaluation.py` (metrics), `cli.py` (interface)

**src/kinyarwanda_translator/training/**
- Purpose: Optional fine-tuning module for domain-specific model adaptation
- Contains: LoRA-based parameter-efficient fine-tuning implementation
- Key files: `lora_finetune.py` (trainer and config)

**examples/**
- Purpose: Demonstrate library usage patterns and workflows
- Contains: Example scripts showing translation, document processing, evaluation, training
- Key files: `quickstart.py` (5 examples covering core workflows)

**scripts/**
- Purpose: Utility scripts for development and testing
- Contains: Resource downloading, translation testing
- Key files: `download_resources.py` (fetch models), `test_translation.py` (validation)

**docs/**
- Purpose: Additional documentation on resources and setup
- Contains: Inventory of existing translation models and resources
- Key files: `EXISTING_RESOURCES.md` (resource listing)

**data/**
- Purpose: Local storage for downloaded models and datasets
- Contains: Fine-tuned NLLB models (not in version control)
- Key files: Model directories like `Nllb_finetuned_general_en_kin/`

## Key File Locations

**Entry Points:**

- `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\__init__.py`: Package initialization with public API
- `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\cli.py`: CLI command dispatcher (main entry point for CLI usage)
- `C:\git\SimplyMobilizing\kinyarwanda-translator\examples\quickstart.py`: Example usage and demo entry point

**Configuration:**

- `C:\git\SimplyMobilizing\kinyarwanda-translator\pyproject.toml`: Project metadata, dependencies, CLI script entrypoint (`kin-translate` command)
- `C:\git\SimplyMobilizing\kinyarwanda-translator\README.md`: User-facing documentation with quick start and API examples

**Core Logic:**

- `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\translator.py`: Translation engine (NLLB-200 wrapper, lazy loading, batch processing)
- `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\document_processor.py`: Document format support (DOCX, PDF, TXT, MD extraction)
- `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\evaluation.py`: Quality metrics (BLEU, chrF++) and human feedback tracking

**Training:**

- `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\training\lora_finetune.py`: LoRA fine-tuning orchestration and configuration

**Testing:**

- `C:\git\SimplyMobilizing\kinyarwanda-translator\scripts\test_translation.py`: Translation validation script
- `C:\git\SimplyMobilizing\kinyarwanda-translator\examples\quickstart.py`: Usage examples with runnable demonstrations

## Naming Conventions

**Files:**

- Snake case for modules: `translator.py`, `document_processor.py`, `lora_finetune.py`
- Descriptive names matching primary class: `translator.py` contains `KinyarwandaTranslator`
- Package-style directories: `training/` subpackage with `__init__.py`

**Directories:**

- Snake case for directory names: `kinyarwanda_translator`, `translation_models`
- Descriptive grouping: `training/` (fine-tuning code), `scripts/` (utilities), `examples/` (demos)

**Classes:**

- PascalCase: `KinyarwandaTranslator`, `DocumentProcessor`, `TranslationEvaluator`, `LoRATrainer`
- Dataclasses for containers: `TranslationResult`, `ProcessedDocument`, `TextSegment`, `EvaluationResult`, `TrainingConfig`

**Functions/Methods:**

- Snake case: `translate()`, `translate_batch()`, `process_document()`, `preprocess_function()`
- Underscore prefix for internal methods: `_load_model()`, `_process_docx()`, `_extract_para_style()`
- Private utility functions: `_write_docx()`, `_check_docx()`, `_load_alta_tokenizer()`

**Constants:**

- Upper case: `LANG_CODES`, `MODEL_OPTIONS`, `SUPPORTED_FORMATS`
- Class-level mappings for language/model configuration

## Where to Add New Code

**New Feature (Inference-Related):**
- Primary code: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\translator.py`
  - Add methods to `KinyarwandaTranslator` class for new translation modes
  - Example: `translate_streaming()`, `translate_with_confidence()`, etc.
- Tests: Not currently in repo, would go in `tests/test_translator.py` (follow pytest conventions)
- CLI command: Add to command group in `cli.py` with `@main.command()` decorator

**New Document Format Support:**
- Implementation: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\document_processor.py`
  - Add format to `SUPPORTED_FORMATS` set (line 54)
  - Implement `_process_<format>()` method following existing pattern (DOCX/PDF/text examples)
  - Add optional dependency check if needed (see `_check_docx()`, `_check_pdf()`)
- CLI integration: Automatic via `process()` method routing

**New Evaluation Metric:**
- Location: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\evaluation.py`
  - Add field to `EvaluationResult` dataclass
  - Implement calculation in `TranslationEvaluator.evaluate()` method
  - Update report generation in `create_evaluation_report()`

**New Training Feature:**
- Primary code: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\training\lora_finetune.py`
  - Extend `TrainingConfig` with new hyperparameters
  - Add methods to `LoRATrainer` for new training modes
  - Example: `resume_from_checkpoint()`, `evaluate_on_test_set()` (partially exists)
- CLI command: Add to `cli.py` with new `@main.command()` if separate CLI needed

**Shared Utilities:**
- Language code helpers: Already in `KinyarwandaTranslator.LANG_CODES` (translator.py line 42-48)
- Text preprocessing: ALTA tokenizer integration (translator.py line 194-209)
- Common utilities: Create `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\utils.py` if needed

**Example Code:**
- Location: `C:\git\SimplyMobilizing\kinyarwanda-translator\examples\quickstart.py`
- Pattern: Define example function, call from `main()` function
- Follows: Try/except for optional dependencies, clear output formatting

## Special Directories

**data/downloads/**
- Purpose: Local cache for downloaded models and training data
- Generated: Yes (populated by `download_resources.py` script)
- Committed: No (models too large; git-ignored)
- Usage: Referenced in `KinyarwandaTranslator.lora_path` parameter or training output

**src/kinyarwanda_translator/training/**
- Purpose: Separate subpackage for fine-tuning (optional, not required for inference)
- Generated: No
- Committed: Yes (source code only, not trained models)
- Dependency: Optional via `pip install -e ".[training]"` extras in `pyproject.toml`

**scripts/**
- Purpose: Development utilities, not installed with package
- Generated: No (manually executed)
- Committed: Yes
- Usage: `python scripts/test_translation.py`, `python scripts/download_resources.py`

---

*Structure analysis: 2026-02-09*
