import requests
from typing import List
from ..config import GEMINI_API_KEY, GEMINI_URL


def translate_text(text: str) -> str:
    """Translate English text to Kinyarwanda using Gemini API."""
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY not set in environment")

    url = f"{GEMINI_URL}?key={GEMINI_API_KEY}"

    payload = {
        "contents": [{
            "parts": [{
                "text": f"Translate the following English text into Kinyarwanda. Return only the translation, no explanations:\n\n{text}"
            }]
        }]
    }

    response = requests.post(url, json=payload, timeout=60)
    response.raise_for_status()

    result = response.json()
    return result["candidates"][0]["content"]["parts"][0]["text"].strip()


def translate_batch(texts: List[str]) -> List[str]:
    """Translate multiple texts to Kinyarwanda."""
    translations = []
    for text in texts:
        if text.strip():
            translation = translate_text(text)
            translations.append(translation)
        else:
            translations.append("")
    return translations
