# Coding Conventions

**Analysis Date:** 2026-02-09

## Naming Patterns

**Files:**
- Lowercase with underscores: `translator.py`, `document_processor.py`, `lora_finetune.py`
- Module packages use underscores: `kinyarwanda_translator/` package directory
- CLI entry point: `cli.py`
- Test/example scripts: `test_translation.py`

**Functions:**
- Snake case: `translate()`, `translate_batch()`, `process_directory()`, `extract_parallel_corpus()`
- Private methods prefixed with underscore: `_load_model()`, `_process_docx()`, `_check_docx()`, `_extract_para_style()`
- Helper functions at module level: `compare_with_google()`, `extract_parallel_corpus()`, `create_evaluation_report()`

**Variables:**
- Snake case for all variables and parameters
- Constants in UPPERCASE: `SUPPORTED_FORMATS`, `LANG_CODES`, `MODEL_OPTIONS`
- Private attributes prefixed with underscore: `self._model`, `self._tokenizer`, `self._alta_tokenizer`
- Meaningful names reflecting purpose: `model_size`, `output_dir`, `learning_rate`, `batch_size`

**Types:**
- Union types use `|` notation (Python 3.10+): `str | Path`, `str | list[str]`
- Generic types with brackets: `list[str]`, `dict[str, int]`, `Iterator[ProcessedDocument]`
- Optional types use `Optional[T]` from typing: `Optional[float]`, `Optional[str]`

## Code Style

**Formatting:**
- Line length: 100 characters (configured in both Black and Ruff)
- Tool: Black for code formatting
- Tool: Ruff for linting
- Configuration in `pyproject.toml`: `[tool.black]` and `[tool.ruff]`

**Linting:**
- Ruff configured with `target-version = "py310"`
- Black configured with same line-length and target-version
- No explicit strict mode configured; relies on defaults

**Documentation:**
- Module-level docstrings at file start (triple quotes)
- Class docstrings with description and optionally usage examples
- Function/method docstrings with Args, Returns, and exception documentation
- Inline comments for complex logic or non-obvious design choices

Example docstring pattern:
```python
class KinyarwandaTranslator:
    """
    English to Kinyarwanda translator using Meta's NLLB-200 model.

    Optionally integrates YALI Labs ALTA tokenizer for improved
    Kinyarwanda morphological handling.

    Usage:
        translator = KinyarwandaTranslator()
        result = translator.translate("Hello, how are you?")
        print(result.target)  # Kinyarwanda translation
    """
```

## Import Organization

**Order:**
1. Standard library imports: `from pathlib import Path`, `import logging`, `import json`
2. Third-party imports: `import torch`, `from transformers import ...`, `from tqdm import tqdm`
3. Local imports (relative): `from .translator import KinyarwandaTranslator`, `from .document_processor import DocumentProcessor`

**Path Aliases:**
- No aliases configured; uses relative imports within package
- Local imports via relative notation: `from .module import Class`

**Lazy Imports:**
- Optional dependencies imported within functions/properties:
  - In `cli.py`: imports within command functions
  - In `translator.py`: ALTA tokenizer loaded on demand
  - In `document_processor.py`: format-specific libraries imported in methods
  - Rationale: Reduces startup time and handles optional dependencies

Example lazy loading pattern:
```python
@property
def model(self):
    """Lazy-load the translation model."""
    if self._model is None:
        self._load_model()
    return self._model
```

## Error Handling

**Patterns:**
- Explicit exception checking for optional dependencies:
  ```python
  try:
      import bitsandbytes
      model_kwargs['load_in_8bit'] = True
  except ImportError:
      logger.warning("bitsandbytes not available...")
  ```

- File not found errors raise descriptive exceptions:
  ```python
  if not path.exists():
      raise FileNotFoundError(f"Document not found: {path}")
  ```

- Value validation with informative messages:
  ```python
  if suffix not in self.SUPPORTED_FORMATS:
      raise ValueError(
          f"Unsupported format: {suffix}. "
          f"Supported: {', '.join(self.SUPPORTED_FORMATS)}"
      )
  ```

- Exception handling with fallback logic (`document_processor.py`):
  ```python
  try:
      import pdfplumber
      # Use pdfplumber
  except ImportError:
      # Fall back to PyMuPDF
      import fitz
  ```

- RuntimeError for invalid state:
  ```python
  if self.trainer is None:
      raise RuntimeError("Must call train() before evaluate()")
  ```

## Logging

**Framework:** `logging` standard library

**Usage:**
- Module-level logger: `logger = logging.getLogger(__name__)`
- Levels used: `info()`, `warning()`, `error()`
- Info for progress: `logger.info(f"Loading model: {self.model_name}")`
- Warning for potential issues: `logger.warning("bitsandbytes not available...")`
- Used in training and model loading operations

**Example:**
```python
import logging
logger = logging.getLogger(__name__)

class LoRATrainer:
    def setup_model(self):
        logger.info(f"Loading base model: {self.config.base_model}")
        # ...
        logger.info(f"Trainable params: {trainable_params:,} ({100 * trainable_params / total_params:.2f}%)")
```

## Comments

**When to Comment:**
- Complex algorithms or non-obvious logic (e.g., sentence splitting in `document_processor.py`)
- Important design decisions: "Simple sentence splitting - can be improved with NLTK/spaCy"
- Integration quirks: "ALTA tokenizer API - adjust based on actual package interface"
- Performance considerations: "Preserve formatting for output reconstruction"

**JSDoc/Docstring Style:**
- Numpy/Google style docstrings (no types in docstring; use annotations in signature)
- Args section describes parameters
- Returns section describes return value
- May include Usage section with code examples

## Function Design

**Size:**
- Most functions 10-50 lines
- Private helper methods 5-20 lines
- Larger functions break work into logical sections with comments
- Example: `translate_batch()` at ~70 lines handles tokenization, generation, decoding

**Parameters:**
- Keyword arguments for optional settings: `model_size='small'`, `show_progress=True`
- Default values for common configurations
- Type hints on all parameters and returns
- Example: `def translate(self, text: str, source_lang: str = 'english', target_lang: str = 'kinyarwanda', max_length: int = 512, num_beams: int = 5) -> TranslationResult:`

**Return Values:**
- Dataclass objects for structured returns: `TranslationResult`, `EvaluationResult`, `ProcessedDocument`
- Lists for batch operations: `list[TranslationResult]`
- Dictionaries for flexible results: `dict[str, EvaluationResult]`
- Tuples for multiple related values: `tuple[Dataset, Dataset]`

## Module Design

**Exports:**
- Package `__init__.py` files define `__all__` explicitly
- Example `kinyarwanda_translator/__init__.py`:
  ```python
  __all__ = [
      "KinyarwandaTranslator",
      "DocumentProcessor",
      "TranslationEvaluator",
  ]
  ```

**Barrel Files:**
- Training module uses barrel pattern: `training/__init__.py` imports and re-exports
- Cleaner API at package level
- Allows `from kinyarwanda_translator.training import LoRATrainer`

**File Organization:**
- One main class per file (e.g., `KinyarwandaTranslator` in `translator.py`)
- Supporting dataclasses in same file as primary class
- Module-level helper functions at end of file
- Related classes grouped: `TranslationEvaluator` and `HumanEvaluationTracker` both in `evaluation.py`

---

*Convention analysis: 2026-02-09*
