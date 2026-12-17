---
name: generate-images
description: Generate and post-process images (hero backgrounds, product thumbnails, avatars, icons, logos, patterns, fragment thumbnails) using Antigravity's built-in Nano Banana image-generator (no API key needed on Gemini Pro/AI plans), the Google Gemini REST API with Nano Banana 3 (gemini-nano-banana-3) or Nano Banana 2 (gemini-3.1-flash-image, needs GEMINI_API_KEY), or OpenAI gpt-image-1 fallback (needs OPENAI_API_KEY). Use when generating AI assets, enforcing aspect ratios (e.g. 16:9), changing resolutions (1K or 2K), or optimizing file sizes for web delivery.
---

# Generate Images

Choose the backend in this order (unless the user specifies a model or provider):

1. **Antigravity built-in `image-generator` subagent (first choice when running in Antigravity):** Powered by Nano Banana and included with your Antigravity / Gemini Pro plan — **no `GEMINI_API_KEY` needed** and no separate API billing. Invoke the `image-generator` subagent with a clear brief (subject, style, aspect ratio, resolution, target file path).
2. **Google Gemini REST API (`GEMINI_API_KEY` — for Claude Code, Copilot, Codex, Gemini CLI, or direct scripts):** Read **[GEMINI_IMAGE_GUIDE.md](references/GEMINI_IMAGE_GUIDE.md)** before calling the API. Smart default by task (always let the user override for cost vs. quality):
   - **Nano Banana 3 (`gemini-nano-banana-3`)** — hero banners, transparent-background logos/icons, exact brand hex-code recoloring, and localized photo/text edits.
   - **Nano Banana 2 (`gemini-3.1-flash-image`)** — faster, lower-cost bulk assets (Commerce product thumbnails, avatars, fragment thumbnails).
3. **OpenAI fallback (`OPENAI_API_KEY`):** If neither Antigravity's `image-generator` nor `GEMINI_API_KEY` is available, read **[OPENAI_IMAGE_GUIDE.md](references/OPENAI_IMAGE_GUIDE.md)** (`gpt-image-1`).

## Asset Quality & Post-Processing Rules

- **Aspect ratio and size go in the prompt text** (e.g. "Aspect Ratio: 16:9, Size: 1K") when calling the REST API; if the result is off, crop it with Pillow.
- Prefer `1K` over `2K` unless the asset is a full-width hero.
- Convert large PNGs to compressed JPEG or WebP before using them on a page or uploading them to Commerce.
- For fragment `thumbnail.png` files and tiling patterns, ask for a plain background and no text.
