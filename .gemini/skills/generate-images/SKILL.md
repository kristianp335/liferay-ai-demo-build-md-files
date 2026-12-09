---
name: generate-images
description: Generate and post-process images (hero backgrounds, product thumbnails, avatars, icons, patterns, fragment thumbnails) using the Google gemini-3.1-flash-image REST API (needs GEMINI_API_KEY) or OpenAI gpt-image-1 fallback (needs OPENAI_API_KEY). Use when generating AI assets, enforcing aspect ratios (e.g. 16:9), changing resolutions (1K or 2K), or optimizing file sizes for web delivery.
---

# Generate Images

Read **[GEMINI_3_1_FLASH_IMAGE_GUIDE.md](references/GEMINI_3_1_FLASH_IMAGE_GUIDE.md)** for the primary Google Gemini endpoint, payload and Python template before calling the API. If `GEMINI_API_KEY` is not set and `OPENAI_API_KEY` is available (e.g. on OpenAI Codex), use **[OPENAI_IMAGE_GUIDE.md](references/OPENAI_IMAGE_GUIDE.md)** (`gpt-image-1`) instead.

- **Aspect ratio and size go in the prompt text** (e.g. "Aspect Ratio: 16:9, Size: 1K"); they are not payload properties. If the result is off, crop it with Pillow.
- Prefer `1K` over `2K` unless the asset is a full-width hero.
- Convert large PNGs to compressed JPEG or WebP before using them on a page or uploading them to Commerce.
- For fragment `thumbnail.png` files and tiling patterns, ask for a plain background and no text.
