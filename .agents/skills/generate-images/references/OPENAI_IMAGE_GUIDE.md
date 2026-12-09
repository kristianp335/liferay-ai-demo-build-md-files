# OpenAI Image Generation (`gpt-image-1`) Fallback Guide

Use this guide when `GEMINI_API_KEY` is not set and `OPENAI_API_KEY` is available (common when running Shirley on OpenAI Codex).

## Endpoint & Payload

- **URL:** `https://api.openai.com/v1/images/generations`
- **Model:** `gpt-image-1`
- **Sizes:** `1536x1024` (landscape — heroes and cards), `1024x1024` (square — avatars, icons, fragment thumbnails), `1024x1536` (portrait)
- **Quality:** `medium` (fast, crisp for demo cards/thumbnails) or `high` (full-width hero banners)
- **Output format:** `jpeg` (with `output_compression: 85`) or `png` (when transparency is needed)

## Python Template

```python
import base64
import os
import requests

api_key = os.environ["OPENAI_API_KEY"]

resp = requests.post(
    "https://api.openai.com/v1/images/generations",
    headers={
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    },
    json={
        "model": "gpt-image-1",
        "prompt": "Editorial wide-angle photograph of fresh British produce in a sunlit studio, zero text or logos.",
        "size": "1536x1024",
        "quality": "medium",
        "output_format": "jpeg",
        "output_compression": 85,
    },
    timeout=90,
)
resp.raise_for_status()
b64 = resp.json()["data"][0]["b64_json"]
with open("hero.jpg", "wb") as f:
    f.write(base64.b64decode(b64))
```

## Notes

- Prefer `jpeg` with `output_compression: 85` for photos so fragment collection zips stay lean.
- Crop to exact aspect ratios (e.g. `16:9` or `3:2`) with Pillow if the layout requires it.
- Never hardcode `OPENAI_API_KEY` in scripts or commit it to the repo.
