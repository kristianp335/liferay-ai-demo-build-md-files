# Narrated Liferay Demo Video Guide

This guide documents the verified **Audio-First Playwright + TTS + FFmpeg** pipeline for producing repeatable, zero-retake narrated MP4 demo videos of live Liferay sites.

## Prerequisites

- **Python 3** with `playwright` (`pip install playwright && playwright install chromium`)
- **`imageio-ffmpeg`** (`pip install imageio-ffmpeg`) — provides a full standalone `ffmpeg` binary with `libx264`, `aac`, `adelay`, and `amix`. Do **not** use Playwright's bundled `ms-playwright/ffmpeg-*` binary; it is stripped down to VP8/WebM only and fails on `-preset` / `libx264`.
- **TTS API Key:**
  - **Primary:** `GEMINI_API_KEY` using **`gemini-2.5-flash-preview-tts`** (supports rich accent, persona, pacing, and multi-language direction directly in the prompt).
  - **Fallback (e.g., OpenAI Codex):** `OPENAI_API_KEY` using **`gpt-4o-mini-tts`** (`POST https://api.openai.com/v1/audio/speech` with `instructions` and `response_format: "wav"`).

---

## Step 1: Audio-First Voiceover Synthesis (Gemini 2.5 Flash TTS)

- **Endpoint:** `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent?key={GEMINI_API_KEY}`
- **Response format:** Raw 16-bit signed linear PCM at `24000 Hz`, mono (`audio/L16;codec=pcm;rate=24000`) inside `candidates[0].content.parts[0].inlineData.data` (Base64). Wrap it in a standard WAV header using Python's built-in `wave` module (`1` channel, `2` bytes/sample, `24000` Hz).
- **Timeouts & Retries:** Long scenes (~30–40s of speech) can take 60–110s to synthesize. Always use `timeout=150` with 3 retries, and **cache each `.wav` on disk** by scene name so re-recording the browser never re-pays TTS latency.
- **Prebuilt Voice Roster (good starting picks):**
  - `Charon` — deep, grounded male (great for gravelly, authoritative, or dramatic tones)
  - `Kore` — warm, expressive female (great for friendly regional accents, e.g., Yorkshire, Irish, Australian)
  - `Aoede` — bright, polished female (classic executive/product walkthrough)
  - `Puck` — energetic, conversational male (fast-paced feature highlights)
  - `Fenrir` — resonant, crisp male (technical architecture walkthroughs)
- **Style Direction Prompting:** Prefix the scene text with clear voice/accent/cadence instructions and `"Read ONLY the spoken lines naturally:\n\n"` so the model does not read stage directions aloud.

---

## Step 2: Playwright Recording Best Practices for Liferay DXP

1. **Always use `wait_until="load"`** (never `"networkidle"` — Liferay background polling causes 60s timeouts).
2. **Wait for real UI elements** before interacting (e.g., `page.wait_for_selector("input[id$='_login']")` for the Liferay Login Portlet, or `page.wait_for_selector(".coop-faqs__card")` for headless CMS fragments).
3. **Viewport & Resolution:** `1280×720` (`record_video_size={"width": 1280, "height": 720}`) keeps forms, modals, and text super legible on laptops and Slack/Teams previews while encoding quickly. Use `1920×1080` only when requested.
4. **Track Real Scene Timestamps:** Capture `t_rec_start = time.monotonic()` right after the initial page loads, and record `timestamps[scene_name] = time.monotonic() - t_rec_start` as each scene begins. Pad each scene end with `wait_until(scene_start + durations[scene_name] + 0.7)` so clicks and scrolls align cleanly with the narration.
5. **Smooth Visual Pacing:** Use `window.scrollTo({top: ..., behavior: 'smooth'})`, hover buttons briefly before clicking (`0.6–0.9s`), and use `type(..., delay=100)` when typing into search boxes so viewers can follow along effortlessly.

---

## Step 3: Stitching Video + Timed Audio with `ffmpeg`

Use `scripts/video_pipeline.py` (or the `ffmpeg` command below) to delay each scene `.wav` to its exact recorded millisecond timestamp and mux into an H.264 + AAC MP4 with `+faststart` for instant web playback:

```python
from pathlib import Path
import sys
sys.path.insert(0, ".agents/skills/generate-demo-video/scripts")
from video_pipeline import synth_scene_tts, mux_scenes_to_mp4, wait_until
```

### Optional Background Music Ducking
If the user wants a subtle royalty-free background track (`bg.mp3`) under the voiceover, add it as an extra `-stream_loop -1 -i bg.mp3` input scaled to `volume=0.08` (roughly `-22 dB`) inside `amix`.

---

## Reusable Helper (`scripts/video_pipeline.py`)

`scripts/video_pipeline.py` provides:
- `synth_scene_tts(name, text, work_dir, style_prompt, voice_name="Kore")` — caches `.wav`, uses `GEMINI_API_KEY` (with automatic fallback to `OPENAI_API_KEY` if Gemini key is absent), retries on timeout, returns `(wav_path, duration_seconds)`.
- `mux_scenes_to_mp4(raw_video, wavs, timestamps, scene_names, out_mp4, bg_music=None)` — uses `imageio_ffmpeg.get_ffmpeg_exe()` to delay, mix, and encode crisp H.264 + 192 kbps AAC MP4.
- `wait_until(target_monotonic)` — clean pacing helper for Playwright scenes.
