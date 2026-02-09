#!/usr/bin/env python3
"""
Test the downloaded MBAZA-NLP translation models.

This script tests the Kinyarwanda translation using the downloaded
fine-tuned NLLB models.
"""

import sys
from pathlib import Path

def test_translation():
    """Test translation with the downloaded General model."""

    print("=" * 60)
    print("KINYARWANDA TRANSLATION TEST")
    print("=" * 60)

    # Check for downloaded model
    model_path = Path("./data/downloads/translation_models/Nllb_finetuned_general_en_kin")

    if not model_path.exists():
        print(f"[ERROR] Model not found at: {model_path}")
        print("Run: python scripts/download_resources.py --translation-models")
        return False

    print(f"[OK] Found model at: {model_path}")

    # Import transformers
    try:
        from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
        import torch
    except ImportError:
        print("[ERROR] Missing transformers. Install with:")
        print("  pip install transformers torch sentencepiece")
        return False

    print("\nLoading model (this may take a minute)...")

    try:
        # Load the fine-tuned model
        tokenizer = AutoTokenizer.from_pretrained(str(model_path))
        model = AutoModelForSeq2SeqLM.from_pretrained(str(model_path))

        # Move to appropriate device
        device = "cuda" if torch.cuda.is_available() else "cpu"
        model = model.to(device)
        print(f"[OK] Model loaded on {device}")

    except Exception as e:
        print(f"[ERROR] Failed to load model: {e}")
        return False

    # Test sentences
    test_sentences = [
        "Welcome to the training course.",
        "God loves you.",
        "Today we will learn about leadership.",
        "Please open your workbook to page five.",
        "The Bible teaches us about love and forgiveness.",
    ]

    print("\n" + "=" * 60)
    print("TRANSLATIONS")
    print("=" * 60)

    for sentence in test_sentences:
        print(f"\nEnglish: {sentence}")

        try:
            # Tokenize
            inputs = tokenizer(sentence, return_tensors="pt", padding=True)
            inputs = {k: v.to(device) for k, v in inputs.items()}

            # Generate translation
            with torch.no_grad():
                outputs = model.generate(
                    **inputs,
                    max_length=128,
                    num_beams=5,
                    early_stopping=True
                )

            # Decode
            translation = tokenizer.decode(outputs[0], skip_special_tokens=True)
            print(f"Kinyarwanda: {translation}")

        except Exception as e:
            print(f"[ERROR] Translation failed: {e}")

    print("\n" + "=" * 60)
    print("TEST COMPLETE")
    print("=" * 60)

    return True


def compare_models():
    """Compare translations from different domain models."""

    print("\n" + "=" * 60)
    print("MODEL COMPARISON (if available)")
    print("=" * 60)

    models = {
        "General": "./data/downloads/translation_models/Nllb_finetuned_general_en_kin",
        "Education": "./data/downloads/translation_models/Nllb_finetuned_education_en_kin",
        "Tourism": "./data/downloads/translation_models/Nllb_finetuned_tourism_en_kin",
    }

    # Check which models are available
    available = {}
    for name, path in models.items():
        if Path(path).exists():
            # Check if model files are complete
            model_file = Path(path) / "pytorch_model.bin"
            if model_file.exists():
                available[name] = path
                print(f"[OK] {name} model available")
            else:
                print(f"[--] {name} model incomplete (still downloading?)")
        else:
            print(f"[--] {name} model not downloaded")

    if len(available) < 2:
        print("\nNeed at least 2 models for comparison. Skipping.")
        return

    # Educational sentence to compare
    test_sentence = "The student completed the homework assignment successfully."

    print(f"\nTest sentence: {test_sentence}")
    print("-" * 60)

    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
    import torch

    device = "cuda" if torch.cuda.is_available() else "cpu"

    for name, path in available.items():
        try:
            tokenizer = AutoTokenizer.from_pretrained(path)
            model = AutoModelForSeq2SeqLM.from_pretrained(path).to(device)

            inputs = tokenizer(test_sentence, return_tensors="pt", padding=True)
            inputs = {k: v.to(device) for k, v in inputs.items()}

            with torch.no_grad():
                outputs = model.generate(**inputs, max_length=128, num_beams=5)

            translation = tokenizer.decode(outputs[0], skip_special_tokens=True)
            print(f"{name:12}: {translation}")

            # Clean up memory
            del model
            if torch.cuda.is_available():
                torch.cuda.empty_cache()

        except Exception as e:
            print(f"{name:12}: [ERROR] {e}")


if __name__ == "__main__":
    # Change to project directory
    import os
    script_dir = Path(__file__).parent
    os.chdir(script_dir.parent)

    success = test_translation()

    if success:
        compare_models()
