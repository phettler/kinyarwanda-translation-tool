#!/usr/bin/env python3
"""
Quickstart example for the Kinyarwanda Translator.

This script demonstrates the basic workflow:
1. Translate text
2. Process documents
3. Evaluate quality
"""

from pathlib import Path
import sys

# Add parent to path for development
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))


def example_basic_translation():
    """Basic translation example."""
    print("=" * 50)
    print("Example 1: Basic Translation")
    print("=" * 50)

    from kinyarwanda_translator import KinyarwandaTranslator

    # Initialize (will download model on first run ~2.4GB)
    print("\nInitializing translator (this may take a moment on first run)...")
    translator = KinyarwandaTranslator(model_size='small')

    # Translate some example sentences
    examples = [
        "Welcome to the training course.",
        "Today we will learn about leadership.",
        "God loves you and has a wonderful plan for your life.",
        "Please open your workbook to page 5.",
    ]

    print("\nTranslations:")
    print("-" * 50)

    for text in examples:
        result = translator.translate(text)
        print(f"EN: {result.source}")
        print(f"RW: {result.target}")
        print()


def example_batch_translation():
    """Batch translation for efficiency."""
    print("=" * 50)
    print("Example 2: Batch Translation")
    print("=" * 50)

    from kinyarwanda_translator import KinyarwandaTranslator

    translator = KinyarwandaTranslator()

    # Simulate a lesson plan
    lesson_plan = [
        "Lesson 1: Introduction to Leadership",
        "Objective: Understand the foundations of servant leadership",
        "Key Scripture: Mark 10:45",
        "Discussion Questions:",
        "1. What does it mean to serve others?",
        "2. How can we apply this in our daily lives?",
        "Homework: Read chapters 1-3 of the workbook.",
    ]

    print("\nTranslating lesson plan (batch mode)...")
    results = translator.translate_batch(lesson_plan, show_progress=True)

    print("\nTranslated Lesson Plan:")
    print("-" * 50)
    for result in results:
        print(result.target)


def example_document_processing():
    """Show how to process documents."""
    print("=" * 50)
    print("Example 3: Document Processing")
    print("=" * 50)

    from kinyarwanda_translator import DocumentProcessor

    processor = DocumentProcessor()

    # Show supported formats
    print(f"\nSupported formats: {processor.SUPPORTED_FORMATS}")

    # Example: Create a sample text file and process it
    sample_dir = Path(__file__).parent / 'sample_docs'
    sample_dir.mkdir(exist_ok=True)

    sample_file = sample_dir / 'sample.txt'
    sample_file.write_text("""
# Training Module 1

Welcome to this training module on Christian leadership.

## Objectives

By the end of this module, you will be able to:

1. Define servant leadership
2. Identify key biblical examples
3. Apply principles in your context

## Introduction

Leadership is a calling from God. Every believer is called to
influence others for the Kingdom of God.
""")

    print(f"\nCreated sample file: {sample_file}")

    # Process the document
    doc = processor.process(sample_file)

    print(f"\nDocument processed:")
    print(f"  Segments: {len(doc.segments)}")
    print(f"  Sentences: {len(doc.sentences)}")
    print(f"\nFirst 3 segments:")
    for seg in doc.segments[:3]:
        print(f"  [{seg.segment_type}] {seg.text[:60]}...")


def example_evaluation():
    """Demonstrate quality evaluation."""
    print("=" * 50)
    print("Example 4: Quality Evaluation")
    print("=" * 50)

    from kinyarwanda_translator import TranslationEvaluator

    evaluator = TranslationEvaluator()

    # Simulated translations vs references
    # (In practice, these would be your model outputs vs human translations)
    hypotheses = [
        "Murakaza neza mu mahugurwa.",
        "Uyu munsi tuziga ubuyobozi.",
    ]

    references = [
        "Murakaza neza mu isomo ry'amahugurwa.",  # Slightly different
        "Uyu munsi tuziga ubuyobozi.",  # Exact match
    ]

    result = evaluator.evaluate(hypotheses, [[ref] for ref in references])

    print(f"\nEvaluation Results:")
    print(f"  BLEU Score: {result.bleu:.2f}")
    print(f"  chrF++ Score: {result.chrf:.2f}")
    print(f"  Sample Count: {result.sample_count}")

    print("\nNote: chrF++ is often more reliable for Kinyarwanda")
    print("      (morphologically rich language)")


def example_training_workflow():
    """Show the training data preparation workflow."""
    print("=" * 50)
    print("Example 5: Training Workflow Overview")
    print("=" * 50)

    print("""
    To train your own model, follow these steps:

    1. PREPARE PARALLEL CORPUS
       - Gather your existing English/Kinyarwanda translations
       - Create a TSV file with 'source' and 'target' columns
       - Aim for 10,000+ sentence pairs minimum

       Example corpus.tsv:
       source\\ttarget
       Welcome to the course.\\tMurakaza neza mu isomo.
       God loves you.\\tImana irakunda.

    2. FINE-TUNE MODEL (requires GPU or cloud)

       from kinyarwanda_translator.training import LoRATrainer, TrainingConfig

       config = TrainingConfig(
           num_epochs=5,
           batch_size=4,
           output_dir="./my_model"
       )

       trainer = LoRATrainer(config)
       trainer.train("corpus.tsv")
       trainer.save("./my_model")

    3. USE YOUR MODEL

       translator = KinyarwandaTranslator(lora_path="./my_model")
       result = translator.translate("Your text here")

    4. EVALUATE AND IMPROVE

       - Have native speakers review translations
       - Log corrections for re-training
       - Re-fine-tune monthly with expanded corpus
    """)


def main():
    """Run all examples."""
    print("\n" + "=" * 60)
    print("  KINYARWANDA TRANSLATOR - QUICKSTART EXAMPLES")
    print("=" * 60 + "\n")

    try:
        example_basic_translation()
    except Exception as e:
        print(f"Note: Basic translation requires model download. Error: {e}")
        print("Install with: pip install transformers torch sentencepiece\n")

    example_document_processing()

    try:
        example_evaluation()
    except ImportError:
        print("Note: Evaluation requires sacrebleu. Install with: pip install sacrebleu\n")

    example_training_workflow()

    print("\n" + "=" * 60)
    print("  NEXT STEPS")
    print("=" * 60)
    print("""
    1. Install dependencies:
       pip install -e ".[training,tokenizer]"

    2. Try the CLI:
       kin-translate quick "Hello, how are you?"

    3. Build your corpus from existing translations:
       kin-translate corpus --english ./en --kinyarwanda ./rw -o corpus.tsv

    4. Fine-tune on your domain:
       kin-translate train corpus.tsv -o ./my_model --epochs 5

    5. Share your model on HuggingFace to help the community!
    """)


if __name__ == '__main__':
    main()
