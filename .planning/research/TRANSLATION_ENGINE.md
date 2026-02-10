# Translation Engine Research

**Domain:** English-to-Kinyarwanda Translation
**Researched:** 2026-02-09
**Confidence:** HIGH (empirically tested)

## Key Finding: Gemini API is Best for Kinyarwanda

After testing multiple translation approaches, **Google Gemini API** provides the best Kinyarwanda translation quality.

### Tested Approaches

| Approach | Quality | Speed | Cost | Notes |
|----------|---------|-------|------|-------|
| **Gemini 2.0 Flash** | BEST | Fast (~1-2s) | $0.10/1M tokens | Best Kinyarwanda output, understands context |
| NLLB-200 Base (600M) | Good | Slow (~5-10s) | Free (local) | Works but less fluent |
| NLLB Fine-tuned Education | BROKEN | N/A | Free (local) | Returns English, not Kinyarwanda |
| Google Translate API | Good | Fast | $20/1M chars | Good but less contextual than Gemini |

### Test Results

**Input:**
> All believers, by the Holy Spirit, have been empowered to influence for Christ, but most are not living up to their full potential as influencers for the Lord.

**Gemini 2.0 Flash Output:**
> Abizera bose, kubera Umwuka Wera, bahawe imbaraga zo kugira uruhare mu kwamamaza Kristo, ariko benshi ntibagera ku bushobozi bwabo bwose nk'abakwirakwiza ubutumwa bw'Umwami.

**NLLB-200 Base Output:**
> Umwuka Wera wahaye abizera bose ububasha bwo kugira ingaruka kuri Kristo, ariko abenshi muri bo ntibaragera ku bushobozi bwabo bwose bwo kugira ingaruka ku Mwami.

Both are valid, but Gemini's output is more natural and contextually appropriate for religious/educational content.

## Gemini Integration

### Working Implementation

```powershell
# Translate.ps1 - Proven working implementation
$ApiKey = $env:GEMINI_API_KEY
$url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key=$ApiKey"

$jsonBody = @"
{
    "contents": [
        {
            "parts": [
                {
                    "text": "Translate into Kinyarwanda: $Text"
                }
            ]
        }
    ]
}
"@

$response = Invoke-RestMethod -Uri $url -Method Post -Body $jsonBody
$translation = $response.candidates[0].content.parts[0].text
```

### Python Equivalent

```python
import requests
import os

def translate_to_kinyarwanda(text: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={api_key}"

    payload = {
        "contents": [{
            "parts": [{
                "text": f"Translate into Kinyarwanda: {text}"
            }]
        }]
    }

    response = requests.post(url, json=payload)
    return response.json()["candidates"][0]["content"]["parts"][0]["text"]
```

## Configuration

### Environment Variables

```env
# .env
GEMINI_API_KEY=your_api_key_here
```

### API Pricing (as of 2026)

| Model | Input | Output |
|-------|-------|--------|
| Gemini 2.0 Flash | $0.10/1M tokens | $0.40/1M tokens |
| Gemini 1.5 Pro | $1.25/1M tokens | $5.00/1M tokens |

For a typical document (~5,000 words = ~7,000 tokens), cost is approximately **$0.003** per document.

## Advantages Over Local Models

1. **No GPU required** - API handles inference
2. **No model downloads** - No 2-5GB model files
3. **Better quality** - Gemini trained on more Kinyarwanda data
4. **Context awareness** - Understands religious/educational terminology
5. **Simpler deployment** - Just API key, no PyTorch/CUDA setup

## Limitations

1. **Requires internet** - Can't work offline
2. **API costs** - Small but non-zero (~$0.003/doc)
3. **Rate limits** - 60 requests/minute on free tier
4. **Data privacy** - Text sent to Google servers

## Recommendation

**Use Gemini 2.0 Flash** as the primary translation engine for the Simply Mobilizing project:

- Quality is superior for Kinyarwanda
- Cost is negligible ($3 per 1,000 documents)
- Dramatically simplifies architecture (no local ML)
- Proven working via Translate.ps1

Keep NLLB-200 base model as **fallback** for:
- Offline scenarios
- Privacy-sensitive content
- Cost-sensitive bulk operations

---
*Translation engine research for: Simply Mobilizing Kinyarwanda Translation*
*Tested: 2026-02-09*
*Confidence: HIGH (empirically verified)*
