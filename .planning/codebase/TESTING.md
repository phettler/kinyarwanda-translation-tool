# Testing Patterns

**Analysis Date:** 2026-02-09

## Test Framework

**Runner:**
- Pytest 7.4.0+
- Configured as dev dependency in `pyproject.toml`
- Config: No explicit pytest.ini detected; uses default discovery

**Assertion Library:**
- Built-in pytest assertions (standard library `assert`)

**Run Commands:**
```bash
pip install -e ".[dev]"                # Install with dev dependencies
pytest                                  # Run all tests (default discovery)
pytest -v                              # Verbose output
pytest --tb=short                      # Shorter traceback format
pytest -k "test_pattern"               # Run tests matching pattern
```

## Test File Organization

**Location:**
- No dedicated `tests/` directory found in codebase structure
- Script-based testing model: `scripts/test_translation.py` exists
- Testing appears to be script-based rather than pytest-structured

**Naming:**
- Test script: `test_translation.py` in `scripts/` directory
- Functions prefixed with `test_` for pytest discovery convention
- Actual test functions: `test_translation()`, `compare_models()`

**Structure:**
```
kinyarwanda-translator/
├── src/
│   └── kinyarwanda_translator/          # Main package
├── scripts/
│   └── test_translation.py              # Integration test script
└── pyproject.toml                       # Project config with dev dependencies
```

## Test Structure

**Manual Integration Test Pattern:**
Located in `C:\git\SimplyMobilizing\kinyarwanda-translator\scripts\test_translation.py`:

```python
def test_translation():
    """Test translation with the downloaded General model."""

    print("=" * 60)
    print("KINYARWANDA TRANSLATION TEST")
    print("=" * 60)

    # 1. Verify resources exist
    model_path = Path("./data/downloads/translation_models/Nllb_finetuned_general_en_kin")
    if not model_path.exists():
        print(f"[ERROR] Model not found at: {model_path}")
        return False

    # 2. Check dependencies
    try:
        from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
        import torch
    except ImportError:
        print("[ERROR] Missing transformers...")
        return False

    # 3. Initialize components
    tokenizer = AutoTokenizer.from_pretrained(str(model_path))
    model = AutoModelForSeq2SeqLM.from_pretrained(str(model_path))
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = model.to(device)

    # 4. Test with predefined sentences
    test_sentences = [
        "Welcome to the training course.",
        "God loves you.",
        "Today we will learn about leadership.",
    ]

    # 5. Execute and report
    for sentence in test_sentences:
        inputs = tokenizer(sentence, return_tensors="pt", padding=True)
        inputs = {k: v.to(device) for k, v in inputs.items()}
        with torch.no_grad():
            outputs = model.generate(**inputs, max_length=128, num_beams=5)
        translation = tokenizer.decode(outputs[0], skip_special_tokens=True)
        print(f"English: {sentence}")
        print(f"Kinyarwanda: {translation}\n")

    return True
```

**Patterns:**
- Early validation: Check file existence, imports before executing
- Graceful degradation: Return boolean success/failure
- Detailed output: Print statements for debugging
- Device detection: Auto-select GPU or CPU
- Context managers: `torch.no_grad()` for inference

## Mocking

**Framework:** Not actively used in current test structure

**Patterns:**
- Not implemented; tests use actual model files
- Optional dependencies checked with try/except instead of mocking

**What to Mock (if unit tests added):**
- Model loading: Mock `AutoModelForSeq2SeqLM.from_pretrained()`
- Tokenizer: Mock `AutoTokenizer.from_pretrained()`
- External APIs: Mock `googletrans.Translator` in evaluation comparisons
- File I/O: Mock `Path.open()` for file processing tests

**What NOT to Mock:**
- Core translation logic: Test with real NLLB models
- Document processing: Requires actual document structures
- Dataset loading: Transformers Dataset API is complex to mock
- Device handling: Test actual CUDA/CPU switching

## Fixtures and Factories

**Test Data:**
No dedicated test fixtures found. Testing appears manual:
- Hardcoded test sentences in `test_translation.py`:
  ```python
  test_sentences = [
      "Welcome to the training course.",
      "God loves you.",
      "Today we will learn about leadership.",
      "Please open your workbook to page five.",
      "The Bible teaches us about love and forgiveness.",
  ]
  ```

**Location:**
- `scripts/test_translation.py`: Contains test data and test execution
- Model data: `data/downloads/translation_models/` - external, not part of test suite
- No fixtures directory

## Coverage

**Requirements:** Not explicitly enforced

**View Coverage:**
```bash
pip install pytest-cov
pytest --cov=kinyarwanda_translator --cov-report=html
pytest --cov=kinyarwanda_translator --cov-report=term
```

Note: Coverage measurement not configured in `pyproject.toml`. Add to dev dependencies if needed.

## Test Types

**Unit Tests:**
- Not currently implemented in pytest structure
- Would test individual functions: `_load_model()`, `_process_docx()`, `preprocess_function()`
- Should mock dependencies and model loading

**Integration Tests:**
- Manual script-based: `scripts/test_translation.py`
- Scope: End-to-end translation pipeline
- Approach: Run actual inference with downloaded models
- Tests model initialization, tokenization, generation, decoding

**Model Comparison Tests:**
- `compare_models()` in `test_translation.py`
- Scope: Compare translations across domain-specific models (General, Education, Tourism)
- Approach: Uses same test sentence with multiple models
- Outputs translations for manual inspection

**E2E Tests:**
- Not formally structured
- CLI commands designed to be testable manually:
  ```bash
  kin-translate translate document.docx -o output.docx
  kin-translate batch ./input_docs -o ./output_docs
  kin-translate train corpus.tsv -o ./my_model
  kin-translate evaluate --model ./my_model --test test.tsv
  ```

## Common Patterns

**Dependency Checking:**
Pattern used throughout for optional features:
```python
try:
    import bitsandbytes
    model_kwargs['load_in_8bit'] = True
except ImportError:
    logger.warning("bitsandbytes not available...")
```

**Device Selection:**
```python
device = "cuda" if torch.cuda.is_available() else "cpu"
model = model.to(device)
```

**Progress Tracking:**
Uses `tqdm` for batch operations:
```python
from tqdm import tqdm

iterator = range(0, len(texts), batch_size)
if show_progress:
    iterator = tqdm(iterator, desc="Translating", unit="batch")

for i in iterator:
    batch_texts = texts[i:i + batch_size]
    # Process batch
```

**Context Managers for Inference:**
```python
with torch.no_grad():
    outputs = model.generate(
        **inputs,
        max_length=max_length,
        num_beams=num_beams,
        early_stopping=True,
    )
```

**File Existence Validation:**
```python
if not path.exists():
    raise FileNotFoundError(f"Document not found: {path}")
```

## Testing Strategy Recommendations

**Current State:**
- Focused on integration/manual testing
- Script-based validation of downloaded models
- No unit test framework currently used

**For Unit Tests (if adding):**
```python
import pytest
from unittest.mock import Mock, patch, MagicMock

def test_translator_initialization():
    """Test translator can be initialized without loading model."""
    translator = KinyarwandaTranslator(model_size='small')
    assert translator.model_size == 'small'
    # Model not loaded yet due to lazy loading

@patch('transformers.AutoModelForSeq2SeqLM.from_pretrained')
def test_translate_basic(mock_model):
    """Test basic translation with mocked model."""
    # Setup
    translator = KinyarwandaTranslator()
    mock_model.return_value = MagicMock()

    # Execute
    result = translator.translate("Hello")

    # Verify
    assert isinstance(result, TranslationResult)
```

**For Integration Tests (current approach):**
- Keep script-based testing for end-to-end validation
- Add checkpoint validation before resource-heavy operations
- Document expected model locations
- Return boolean success/failure for automation

---

*Testing analysis: 2026-02-09*
