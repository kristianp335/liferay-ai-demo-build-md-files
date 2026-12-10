---
name: generate-demo-video
description: Record scripted, narrated MP4 walkthrough videos of live Liferay demos using Playwright + Gemini 2.5 Flash TTS (needs GEMINI_API_KEY, or OpenAI TTS fallback with OPENAI_API_KEY) + ffmpeg (via imageio-ffmpeg). Use when asked to record a demo video, add a voiceover (including custom accents, personas, or localized languages), or automate a repeatable product walkthrough.
---

# Generate Demo Video

Read **[DEMO_VIDEO_GUIDE.md](references/DEMO_VIDEO_GUIDE.md)** before writing a recording script. Reusable TTS + `ffmpeg` helpers live in **`scripts/video_pipeline.py`**.

## Core Rules (Audio-First Pacing)
1. **Synthesize the voiceover clips FIRST**, one `.wav` per scene, and cache them on disk so re-runs skip already-generated audio.
2. **Measure each `.wav` duration**, then drive the live Liferay site in **Playwright** (`1280×720` or `1920×1080`), recording each scene's real `time.monotonic()` start timestamp and pacing each scene to `duration + 0.7s`.
3. **Never use `wait_until="networkidle"` on Liferay** — Liferay keeps background polling/analytics requests open and `networkidle` times out. Always use `wait_until="load"` plus an explicit selector wait (`page.wait_for_selector(...)`) or short settle sleep.
4. **Never use Playwright's bundled `ffmpeg` for H.264/AAC** — it is stripped to VP8 only. Use `imageio-ffmpeg` (`pip install imageio-ffmpeg`, `imageio_ffmpeg.get_ffmpeg_exe()`) to align all scene `.wav` files via `adelay` + `amix` and encode a crisp `.mp4`.
5. **Never impersonate real people's voices directly** — when asked for a pop-culture vibe, direct an original voice style/accent inspired by that energy (e.g., *"low, gravelly East London fixer"* or *"warm South Yorkshire narrator"*).
