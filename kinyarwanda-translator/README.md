# Kinyarwanda Translator

A high-quality English to Kinyarwanda translation tool optimized for religious and educational content. Built on Meta's NLLB-200 with domain-specific fine-tuning using LoRA.

## Why This Over Google Translate?

1. **Kinyarwanda-Optimized Tokenization**: Uses YALI Labs' ALTA tokenizer which understands Kinyarwanda morphology
2. **Domain-Specific Training**: Fine-tuned on your religious and educational content
3. **Continuous Improvement**: Native speaker feedback loop improves translations over time
4. **Cost-Effective**: Runs locally on CPU for batch processing (~$0 ongoing costs)

## Quick Start

### Installation

```bash
# Basic installation
pip install -e .

# With training capabilities
pip install -e ".[training]"

# With ALTA tokenizer (recommended)
pip install -e ".[tokenizer]"

# Full installation
pip install -e ".[dev,training,tokenizer]"
```

### Translate a Document

```bash
# Single file
kin-translate translate lesson_plan.docx -o lesson_plan_rw.docx

# Quick sentence
kin-translate quick "Hello, how are you?"
```

### Batch Translation

```bash
# Translate all documents in a folder
kin-translate batch ./english_docs -o ./kinyarwanda_docs
```

## Building Your Custom Model

### Step 1: Create Parallel Corpus

If you have existing English/Kinyarwanda document pairs:

```bash
# Build corpus from document pairs
kin-translate corpus \
    --english ./english_documents \
    --kinyarwanda ./kinyarwanda_documents \
    -o training_corpus.tsv
```

Or manually create a TSV file with columns: `source` (English) and `target` (Kinyarwanda)

### Step 2: Fine-Tune the Model

```bash
kin-translate train training_corpus.tsv \
    -o ./my_kinyarwanda_model \
    --epochs 5 \
    --batch-size 4
```

For larger corpora or better quality, use GPU and more epochs.

### Step 3: Use Your Custom Model

```bash
kin-translate translate document.docx \
    --model ./my_kinyarwanda_model \
    -o translated.docx
```

### Step 4: Evaluate Quality

```bash
kin-translate evaluate \
    --model ./my_kinyarwanda_model \
    --test test_set.tsv \
    --output evaluation_report.json \
    --compare-google
```

## Python API

```python
from kinyarwanda_translator import KinyarwandaTranslator, DocumentProcessor

# Basic translation
translator = KinyarwandaTranslator()
result = translator.translate("Welcome to the training course.")
print(result.target)  # Kinyarwanda translation

# Batch translation
texts = ["Lesson 1: Introduction", "Lesson 2: Core Concepts"]
results = translator.translate_batch(texts)

# Document translation
processor = DocumentProcessor()
doc = processor.process("course_material.pdf")
translated = translator.translate_document(doc)

# With custom fine-tuned model
translator = KinyarwandaTranslator(lora_path="./my_model")
```

## Training Your Own Model

```python
from kinyarwanda_translator.training import LoRATrainer, TrainingConfig

config = TrainingConfig(
    base_model="facebook/nllb-200-distilled-600M",
    num_epochs=5,
    batch_size=4,
    learning_rate=2e-4,
    output_dir="./religious_model"
)

trainer = LoRATrainer(config)
trainer.train("parallel_corpus.tsv")
trainer.save("./religious_model")
```

## Quality Assurance

Track human evaluations for continuous improvement:

```python
from kinyarwanda_translator.evaluation import HumanEvaluationTracker

tracker = HumanEvaluationTracker("./evaluations")

# Log reviewer feedback
tracker.log_evaluation(
    source="The training begins next week.",
    machine_translation="Amahugurwa azatangira mu cyumweru gitaha.",
    human_score=4,  # 1-5 scale
    reviewer_id="reviewer_001",
    corrected_translation="Amahugurwa atangira mu cyumweru gitaha.",  # Optional
    category="educational"
)

# Export corrections for retraining
tracker.export_corrections_for_training("new_training_data.tsv")
```

## Model Options

| Model | Size | Speed | Quality | Use Case |
|-------|------|-------|---------|----------|
| `small` (default) | 600M | Fast (CPU OK) | Good | Daily batch processing |
| `medium` | 1.3B | Medium (GPU) | Better | Higher quality needs |
| `large` | 3.3B | Slow (GPU) | Best | Final publications |

## Project Structure

```
kinyarwanda-translator/
├── src/kinyarwanda_translator/
│   ├── __init__.py
│   ├── translator.py      # Core translation engine
│   ├── document_processor.py  # DOCX/PDF handling
│   ├── evaluation.py      # BLEU/chrF++ metrics
│   ├── cli.py            # Command-line interface
│   └── training/
│       └── lora_finetune.py  # LoRA fine-tuning
├── pyproject.toml
└── README.md
```

## Contributing Back

This project benefits from and contributes to the Kinyarwanda NLP community:

- **YALI Labs**: [ALTA Tokenizer](https://yalilabs.com/products/alta-tokenizer)
- **MBAZA-NLP**: [GitHub](https://github.com/MBAZA-NLP)
- **Masakhane**: [Machine Translation for Africa](https://github.com/masakhane-io/masakhane-mt)

Share your LoRA adapters on HuggingFace to help others!

## Cost Estimate

| Component | One-Time | Monthly |
|-----------|----------|---------|
| Dependencies | Free | $0 |
| Cloud GPU (training) | ~$20-50 | ~$10-20 |
| Local inference | $0 | $0 |
| **Total** | **~$50** | **~$10-20** |

## License

MIT License - feel free to use and adapt for your translation needs.
