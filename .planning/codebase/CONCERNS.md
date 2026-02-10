# Codebase Concerns

**Analysis Date:** 2026-02-09

## Tech Debt

**Lazy-Loading Without Initialization Tracking:**
- Issue: Model, tokenizer, and ALTA tokenizer use lazy-loading via properties but have no explicit lifecycle management. Loading can fail silently at runtime instead of during initialization.
- Files: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\translator.py` (lines 105-124)
- Impact: Users don't know if a translator is usable until they call `translate()`. Errors surface late in application execution.
- Fix approach: Add `is_ready()` method or fail-fast during init. Consider eager loading with optional lazy loading flag.

**Incomplete ALTA Tokenizer Integration:**
- Issue: ALTA tokenizer is optional and can gracefully degrade to None, but the preprocessing code assumes it exists and silently returns original text on failure (line 207-209).
- Files: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\translator.py` (lines 182-209)
- Impact: Silent failures make it unclear whether preprocessing is actually happening. Blocks proper error reporting for diagnostics.
- Fix approach: Add explicit warning logging when ALTA fails. Document this as a known limitation. Consider tracking whether preprocessing was applied in TranslationResult.

**Hardcoded Model Paths and No Registry:**
- Issue: Domain-specific models (educational, religious, tourism) are referenced by hard-coded paths in scripts but not managed through configuration.
- Files: `C:\git\SimplyMobilizing\kinyarwanda-translator\scripts\test_translation.py` (lines 106-108)
- Impact: Adding new models requires code changes. No metadata about model capabilities or versioning.
- Fix approach: Create a model registry (JSON/YAML) with metadata. Load models through a factory pattern.

**Document Processor Sentence Splitting is Naive:**
- Issue: Simple regex sentence splitting (line 44 in document_processor.py) fails on abbreviations, decimals, and other edge cases common in educational content.
- Files: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\document_processor.py` (lines 40-45)
- Impact: Sentences may split incorrectly, causing mistranslations or context loss. Educational content with "e.g." "i.e." "Dr." will break.
- Fix approach: Use NLTK or spaCy sentence tokenizer. Add comment noting this is a known limitation.

**Loose Exception Handling in Batch Processing:**
- Issue: `process_directory()` catches all exceptions and prints warnings instead of propagating or collecting errors.
- Files: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\document_processor.py` (lines 308-311)
- Impact: Users don't know which documents failed. Partial results mix success and silently-skipped failures.
- Fix approach: Use a result object with success/failure lists. Provide error summary at the end.

**Corpus Alignment Assumes Document Order:**
- Issue: `extract_parallel_corpus()` naively pairs documents by zip order and sentences by position, with only a warning for count mismatches.
- Files: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\document_processor.py` (lines 314-341)
- Impact: Misaligned documents produce corrupted training data. No detection of structural differences between source/target.
- Fix approach: Implement proper document alignment (size comparison, length ratio checks). Use comment noting this requires proper sentence-alignment tools like Hunalign for production.

**Google Translate Comparison Silently Fails:**
- Issue: `compare_with_google()` and report generation catch broad Exception and store error string instead of failing or retrying.
- Files: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\evaluation.py` (lines 373-374)
- Impact: Unclear why comparison failed. Users may trust partial results thinking Google Translate is unavailable when it's actually a bug.
- Fix approach: Log detailed errors. Separate network errors from API errors. Provide clear user messaging.

## Known Bugs

**Device Mismatch in Training:**
- Symptoms: Training may move model to 'auto' device but then interact with CPU tensors, causing device mismatch errors.
- Files: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\training\lora_finetune.py` (lines 157-165)
- Trigger: Run training with `load_in_8bit=True` on systems with limited VRAM.
- Workaround: Manually specify `device='cuda'` instead of relying on auto-detection. Use `load_in_4bit` instead for very large models.

**Source Language Not Reset Between Batch Translations:**
- Symptoms: When translating multiple batches with different source languages, the tokenizer src_lang may not be reset properly.
- Files: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\training\lora_finetune.py` (line 241)
- Trigger: Call `translate_batch()` multiple times with different source languages on same translator instance.
- Workaround: Create a new translator instance for each language pair.

**Missing Encoding Declaration in Text Processing:**
- Symptoms: Files with non-UTF-8 encoding will fail silently or corrupt during `read_text()`.
- Files: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\document_processor.py` (line 251)
- Trigger: Process documents with different encodings (Latin-1, UTF-16, etc.).
- Workaround: Pre-convert documents to UTF-8 before processing.

## Security Considerations

**Path Traversal Not Validated:**
- Risk: `process()` and `process_directory()` accept user-provided paths without validation. An attacker could use `../` to access files outside intended directories.
- Files: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\document_processor.py` (lines 85-115, 284-312)
- Current mitigation: Path checks use `Path.exists()` and `Path.is_dir()` which are basic.
- Recommendations: Resolve paths to absolute paths and check they remain within a root directory. Document that this tool is for trusted document sources.

**No Rate Limiting on Model Calls:**
- Risk: Batch translation could exhaust GPU memory or trigger quota limits. No backpressure mechanism for large batches.
- Files: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\translator.py` (lines 275-351)
- Current mitigation: Batch size defaults to 8, which is reasonable.
- Recommendations: Add max_batch_size validation. Consider adding memory monitoring and auto-batching adjustments.

**Google Translate Integration Not Authenticated:**
- Risk: Using `googletrans` library which may violate Google's TOS and is unofficial. Blocks/errors unpredictable.
- Files: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\translator.py` (lines 374-403), `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\evaluation.py` (lines 346-374)
- Current mitigation: Wrapped in try-except blocks.
- Recommendations: Document this is for benchmarking only. Consider replacing with official Google Translate API. Add explicit warning in user-facing code.

**No Input Sanitization for Model Generation:**
- Risk: Very long text inputs to translate could trigger DoS. No maximum length enforcement before tokenization.
- Files: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\translator.py` (lines 211-273)
- Current mitigation: Tokenizer truncation is enabled (line 244), max_length defaults to 512.
- Recommendations: Add explicit validation that input text doesn't exceed reasonable size (e.g., 10MB). Document limits.

**Human Evaluation Data Has No Access Control:**
- Risk: Human evaluation feedback is stored as plain text JSONL and TSV files with no encryption or access restrictions.
- Files: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\evaluation.py` (lines 153-222)
- Current mitigation: None.
- Recommendations: Document that evaluation storage should be on secure infrastructure. Consider encrypting sensitive feedback if deployed in multi-tenant environment.

## Performance Bottlenecks

**Batch Decoding is Sequential:**
- Problem: `translate_batch()` uses `zip()` to pair inputs with outputs, requiring full generation before any results available.
- Files: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\translator.py` (lines 330-350)
- Cause: Model generation happens all-at-once, then decoded all-at-once. Progress bar doesn't increment until entire batch completes.
- Improvement path: Use streaming generation if model supports it. Decode results as they become available.

**PDF Processing Uses Fallback Without Performance Penalty:**
- Problem: If pdfplumber is unavailable, code falls back to PyMuPDF without logging which backend is used.
- Files: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\document_processor.py` (lines 190-247)
- Cause: Silent exception handling makes performance issues hard to debug.
- Improvement path: Log which backend is actually used. Add performance metrics.

**Lazy Loading Creates First-Call Overhead:**
- Problem: First call to `translate()` includes full model loading time, causing user-visible delay.
- Files: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\translator.py` (lines 105-117)
- Cause: Intentional design for memory efficiency, but bad UX.
- Improvement path: Add explicit `warmup()` or `initialize()` method. Consider background loading or model caching across instances.

**Training Evaluation Reloads Model:**
- Problem: `evaluate()` method requires that training has already been run, but doesn't cache the model for evaluation.
- Files: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\training\lora_finetune.py` (lines 359-385)
- Cause: Model is loaded during training but not preserved for evaluation.
- Improvement path: Keep model in memory after training. Add option to load trained model separately.

## Fragile Areas

**Parallel Corpus Extraction:**
- Files: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\document_processor.py` (lines 314-361)
- Why fragile: Assumes perfect 1:1 sentence alignment between documents. Fails silently on mismatches. No validation that corpus is actually parallel.
- Safe modification: Add strict mode that validates alignment before writing. Log detailed mismatch reports.
- Test coverage: No tests for this function. Needs unit tests for alignment validation.

**LoRA Training Configuration:**
- Files: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\training\lora_finetune.py` (lines 38-96)
- Why fragile: Many hyperparameters with no guidance on what values work for Kinyarwanda. Wrong rank/dropout silently produces poor models.
- Safe modification: Add validation for hyperparameter ranges. Document recommended values for educational/religious domains.
- Test coverage: Training is not tested. Needs integration tests with small dataset.

**Document Processor Format Detection:**
- Files: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\document_processor.py` (lines 85-115)
- Why fragile: Only checks file extension, not actual file format. A .docx file with PDF content silently fails.
- Safe modification: Add magic number validation. Add better error messages.
- Test coverage: Needs tests with malformed files.

**CLI Output Reconstruction:**
- Files: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\cli.py` (lines 76-86, 125-129)
- Why fragile: Batch output is simple text concatenation. Loses all document structure, formatting, metadata.
- Safe modification: Implement proper document reconstruction that preserves structure. Currently commented as "can be enhanced."
- Test coverage: Output validation tests are missing.

## Scaling Limits

**Model Memory Usage Not Bounded:**
- Current capacity: Small model (~600M) fits on 4GB GPU, medium (~1.3B) needs 8GB, large (~3.3B) needs 16GB+.
- Limit: Running multiple translators simultaneously will OOM. No connection pooling or shared model loading.
- Scaling path: Implement model server (TorchServe, vLLM) with request queuing. Share model across requests.

**Batch Processing Loads All Docs in Memory:**
- Current capacity: Limited by available system memory. Processing a directory of 1000 large documents will fail.
- Limit: Iterator pattern used (line 288) suggests streaming, but docs are sorted in-memory (line 151).
- Scaling path: Use true streaming - process one document at a time without holding in memory.

**Parallel Corpus Size Unbounded:**
- Current capacity: TSV file grows without limit. Loading for training uses full `load_dataset()` which keeps everything in memory.
- Limit: Corpus > available RAM will fail during training.
- Scaling path: Implement streaming dataset loading. Add corpus size limits and auto-pruning.

**Evaluation Storage Unbounded:**
- Current capacity: JSONL and TSV files grow indefinitely.
- Limit: At scale, reading entire evaluation history (line 235-238) becomes slow.
- Scaling path: Implement rolling file management or database backend.

## Dependencies at Risk

**transformers Library Tight Coupling:**
- Risk: Code directly depends on transformers internals (tokenizer src_lang attribute, specific generate() parameters). API changes break compatibility.
- Impact: Version upgrades risky. Custom model integration difficult.
- Migration plan: Wrap transformers API in adapter classes. Version pin with clear upgrade path documented.

**pdfplumber vs PyMuPDF:**
- Risk: Falls back to PyMuPDF if pdfplumber missing, but behavior may differ (line 202-240).
- Impact: Inconsistent text extraction based on which library is installed.
- Migration plan: Make one library required. Or create abstraction layer with explicit fallback logging.

**googletrans Unofficial:**
- Risk: `googletrans` is an unofficial scraping library. Google actively blocks such usage. Breaks unpredictably.
- Impact: Comparison feature fails without clear reason. Users confused about model quality.
- Migration plan: Replace with official Google Cloud Translation API. Or document that comparison is unreliable and for benchmarking only.

**bitsandbytes Version Sensitivity:**
- Risk: 8-bit quantization is experimental in transformers. bitsandbytes requires specific CUDA versions.
- Impact: `--load-8bit` flag may fail on certain systems without clear error.
- Migration plan: Make quantization optional with clear fallback. Test on multiple CUDA versions.

## Missing Critical Features

**No Confidence Scores:**
- Problem: TranslationResult has optional `confidence` field but it's never populated. Users can't distinguish high-confidence translations from low-confidence.
- Blocks: Quality filtering, confidence-based output formatting, uncertainty handling.

**No Translation Memory / Caching:**
- Problem: Identical inputs are retranslated every time. No way to reuse previous translations.
- Blocks: Efficient document updates, cost reduction, consistency across documents.

**No Validation that Output is Actually Kinyarwanda:**
- Problem: Model might fail silently and output English or gibberish. No language detection on output.
- Blocks: Catching model failures. Quality assurance.

**No API Rate Limiting or Quota Management:**
- Problem: Batch operations have no limits. Could exhaust resources unexpectedly.
- Blocks: Production deployment without external rate limiting.

**No Model Versioning or Compatibility Tracking:**
- Problem: Models are saved without metadata about which transformers/torch version they require.
- Blocks: Reproducible results. Model upgrade paths.

## Test Coverage Gaps

**No Unit Tests:**
- Untested areas: All core translation logic, document processing, training configuration.
- Files: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\` (all modules)
- Risk: Regressions undetected. Refactoring dangerous.
- Priority: High - these are critical paths.

**No Integration Tests:**
- Untested areas: Full pipeline from document -> translation -> output.
- Files: End-to-end CLI commands not tested.
- Risk: CLI changes break without detection. File format handling errors undetected.
- Priority: High.

**No Tests for Parallel Corpus Alignment:**
- Untested areas: Document pairing logic, sentence alignment, output validation.
- Files: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\document_processor.py` (lines 314-361)
- Risk: Corrupted training data. Silent failures.
- Priority: Critical.

**No Tests for Edge Cases:**
- Untested areas: Empty documents, very long sentences, special characters, non-UTF-8 encoding, malformed PDFs.
- Files: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\document_processor.py`
- Risk: Production crashes on real-world data.
- Priority: High.

**No Tests for Training:**
- Untested areas: Model loading, LoRA configuration, training loop, model saving.
- Files: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\training\lora_finetune.py`
- Risk: Training silently produces bad models. Hyperparameter changes untested.
- Priority: Critical.

**No Tests for Device Handling:**
- Untested areas: CPU/GPU/MPS device switching, mixed precision, quantization.
- Files: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\translator.py` (lines 82-90, 136-154)
- Risk: Device mismatches on certain hardware configurations.
- Priority: High.

**No Tests for Evaluation Metrics:**
- Untested areas: BLEU calculation, chrF++ calculation, report generation.
- Files: `C:\git\SimplyMobilizing\kinyarwanda-translator\src\kinyarwanda_translator\evaluation.py`
- Risk: Metrics silently wrong. Comparisons unreliable.
- Priority: Medium.

---

*Concerns audit: 2026-02-09*
