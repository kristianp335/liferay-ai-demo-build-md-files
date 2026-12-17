# Google Hero Video Guide (`gemini-omni-1.2-flash` & Veo 3.1)

Use this guide when a Liferay hero needs **photorealistic or cinematic video footage** (people, architecture, products, nature, macro cinematography) generated purely with Google tools (`google-genai` + `imageio-ffmpeg`).

---

## 1. Primary Model: `models/gemini-omni-1.2-flash` (Verified on Gemini API `v1beta`)

Use `client.interactions.create(...)` with `http_options={"api_version": "v1beta"}` — generates a 10-second 720p 24fps MP4 directly in ~30–40 seconds using `GEMINI_API_KEY` (no separate Veo provisioning needed).

Requires `pip install -U google-genai imageio-ffmpeg pillow`.

> **Important:** Always pass `http_options={"api_version": "v1beta"}` on `genai.Client(...)`; omitting it defaults to `v1` and returns `404 Model 'gemini-omni-1.2-flash' not found`.

---

## 2. Python Generation & Web-Optimization Template (`gemini-omni-1.2-flash`)

```python
import base64
import os
import subprocess
from pathlib import Path

import imageio_ffmpeg
from google import genai
from PIL import Image


def generate_hero_video(
    prompt: str,
    out_dir: str = "hero-video",
    duration: str = "10s",
):
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set.")

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    raw_mp4 = out / "hero-raw.mp4"
    web_mp4 = out / "hero.mp4"
    poster_webp = out / "poster.webp"

    client = genai.Client(
        api_key=api_key,
        http_options={"api_version": "v1beta"},
    )

    interaction = client.interactions.create(
        model="models/gemini-omni-1.2-flash",
        input=(
            f"{prompt}. Smooth, slow, continuous ambient motion suitable for a "
            f"looping 16:9 website hero background. Leave clean negative space for "
            f"headline typography. No text, no logos, no watermarks, no abrupt cuts."
        ),
        generation_config={"max_output_tokens": 65536},
        response_modalities=["video"],
        response_format={
            "type": "video",
            "duration": duration,
        },
    )

    saved = False
    for step in getattr(interaction, "steps", []) or []:
        if getattr(step, "type", None) == "model_output" and getattr(step, "content", None):
            for part in step.content:
                if getattr(part, "type", None) == "video":
                    data = getattr(part, "data", None)
                    if data:
                        raw = base64.b64decode(data) if isinstance(data, str) else bytes(data)
                        raw_mp4.write_bytes(raw)
                        saved = True
                        break

    if not saved:
        raise RuntimeError("No video output returned by gemini-omni-1.2-flash.")

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    # Strip audio, optimize for fast progressive web playback (<1-3 MB)
    subprocess.run(
        [
            ffmpeg, "-y", "-i", str(raw_mp4),
            "-an", "-vf", "scale='min(1280,iw)':-2",
            "-c:v", "libx264", "-preset", "slow", "-crf", "26",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            str(web_mp4),
        ],
        check=True,
    )
    frame0 = out / "_frame0.png"
    subprocess.run([ffmpeg, "-y", "-i", str(web_mp4), "-vframes", "1", str(frame0)], check=True)
    Image.open(frame0).convert("RGB").save(poster_webp, "WEBP", quality=84)
    frame0.unlink(missing_ok=True)
    print(f"Ready: {web_mp4} ({web_mp4.stat().st_size / 1_048_576:.2f} MB) + {poster_webp}")
```

*(Alternative when Vertex AI / Veo 3.1 is provisioned: `client.models.generate_videos(model="veo-3.1-fast-generate-preview", ...)` with optional Nano Banana keyframe `image=types.Image.from_file(...)`, polled until `operation.done`.)*

---

## 3. Delivering into Liferay DXP

### Primary Pattern — Documents & Media + Editable Fragment Config
1. Upload `hero.mp4` and `poster.webp` to **Documents & Media** (via Headless Delivery API `POST /o/headless-delivery/v1.0/sites/{siteId}/documents` or the UI) and note their `contentUrl` paths.
2. Expose `videoUrl` (`text`, `defaultValue: ""`) and `posterUrl` (`text`, `defaultValue: ""`) in `configuration.json` so marketers can swap videos in Page Editor without re-importing zips.

### Portable Fallback — Bundled Fragment Resource (`< 3 MB`)
For Site Initializers or self-contained fragment zips, compress to `< 3 MB` (`-crf 26`, `1280` width), place `hero.mp4` and `poster.webp` in the collection's `resources/` folder, and reference `[resources:hero.mp4]` and `[resources:poster.webp]`.

### Hero Fragment `<video>` Markup & Accessibility

```html
<section class="hero-video-section">
  <video
    class="hero-video-bg"
    autoplay
    muted
    loop
    playsinline
    preload="metadata"
    poster="${activePosterUrl}"
    aria-hidden="true"
  >
    <source src="${activeVideoUrl}" type="video/mp4" />
  </video>
  <div class="hero-video-scrim" aria-hidden="true"></div>
  <div class="container position-relative hero-video-content">
    <h1 data-lfr-editable-id="hero-title" data-lfr-editable-type="text">Hero Headline</h1>
  </div>
</section>
```

Always wrap fragment `index.js` in an IIFE `(() => { ... })();` (never use a top-level `return;` in Liferay fragments), pause the video for `prefers-reduced-motion: reduce` / `layoutMode === 'edit'`, and pause off-screen with `IntersectionObserver`.
