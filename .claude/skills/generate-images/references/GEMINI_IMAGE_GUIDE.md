# Gemini Image Generation Guide (Nano Banana 3 & Nano Banana 2)

Use this guide when generating or editing images with Google's Nano Banana models via the Gemini REST API (`GEMINI_API_KEY`), or when choosing between models for cost vs. quality.

> **Using Antigravity?** Prefer Antigravity's built-in `image-generator` subagent first — it runs Nano Banana on your Antigravity / Gemini Pro plan with **no `GEMINI_API_KEY` required**. Use the REST API below on tools without a built-in generator (Claude Code, Copilot, Codex, Gemini CLI) or when scripting batch generation.

---

## Model Selection (Cost vs. Quality)

Always honor the user's explicit model choice. Otherwise, pick by task:

| Model | Model ID | Best For |
| --- | --- | --- |
| **Nano Banana 3** | `gemini-nano-banana-3` | Full-width hero banners, transparent-background logos/icons, exact brand hex-code recoloring, localized layout/text edits, high-fidelity mockups (1K–4K/8K) |
| **Nano Banana 2** | `gemini-3.1-flash-image` | Fast, lower-cost bulk generation — Commerce product thumbnails, avatars, fragment `thumbnail.png` files, background patterns (0.5K–4K) |

Both models use the same `generateContent` endpoint:

```text
https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}
```

---

## Python REST API Template

Unlike the legacy `imagen-4.0-generate-001:predict` endpoint, Nano Banana models use the standard `generateContent` JSON payload and return image bytes in an `inlineData` part.

```python
import base64
import os
import requests

NANO_BANANA_3 = "gemini-nano-banana-3"
NANO_BANANA_2 = "gemini-3.1-flash-image"


def generate_image(
    prompt,
    filename,
    model=NANO_BANANA_2,
    aspect_ratio="16:9",
    size="1K",
    thinking_level="minimal",
):
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set.")

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"

    # Pass configuration hints directly in the text prompt so the model adheres to constraints
    full_prompt = (
        f"{prompt}. Aspect Ratio: {aspect_ratio}, Size: {size}, "
        f"Thinking Level: {thinking_level}."
    )

    payload = {
        "contents": [
            {
                "parts": [{"text": full_prompt}]
            }
        ]
    }

    response = requests.post(url, json=payload, timeout=120)
    response.raise_for_status()
    data = response.json()
    for candidate in data.get("candidates", []):
        for part in candidate.get("content", {}).get("parts", []):
            inline = part.get("inlineData")
            if inline and inline.get("data"):
                with open(filename, "wb") as f:
                    f.write(base64.b64decode(inline["data"]))
                print(f"Successfully generated {filename} ({model})")
                return True
    return False
```

---

## Best Practices

1. **Aspect Ratio Enforcement:** Include the desired aspect ratio explicitly at the end of the prompt text (`16:9`, `1:1`, `9:16`, `21:9`, etc.). If the output dimensions are slightly off, crop with Pillow.
2. **Exact Brand Colors & Transparent Logos:** Use `gemini-nano-banana-3` when you need exact hex-code colors (e.g. `#0B5FFF`) or a transparent-background logo/icon.
3. **Bulk Assets:** Use `gemini-3.1-flash-image` at `1K` (or `0.5K`) with `thinking_level="minimal"` for fast, low-cost batches of product thumbnails and avatars.
4. **Text Accuracy:** Put any required visible text in quotes in your prompt.
5. **Web Delivery:** Convert large PNGs to compressed JPEG or WebP (with Pillow) before embedding on Liferay pages or uploading to Commerce.
