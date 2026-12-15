# Shirley Live Meet Bridge Guide

Run Shirley live in any **Google Meet, Zoom, or Microsoft Teams** call in two switchable modes:
- **Mode 1 — SE Battlecards (Listen & Suggest — Private SE Co-Pilot):** Shirley listens to your microphone + meeting audio (Windows WASAPI Loopback) and pops instant structured **SE Battlecards** (*What to Say*, *Exact Liferay Proof Point*, *Follow-Up Discovery Question*) on `http://127.0.0.1:8765/` via `publish_se_battlecard` without speaking into the call.
- **Mode 2 — Live Voice:** Shirley joins the call through a real **Chrome Incognito** window routed via **VB-Cable** and speaks live in real time using the **Gemini Live API** (`gemini-2.5-flash-native-audio-latest`).

---

## Architecture

```text
Your Headset Mic + Meeting Speaker (WASAPI Loopback)
        │  16 kHz Int16 mono PCM (mixed + turn-level echo gate)
        ▼
shirley_meet.py (Local Control Panel http://127.0.0.1:8765)
        │  Bidirectional WebSocket + Live Function Calling
        ├──► search_liferay_skills(query)  ──► .claude/skills/**/*.md
        ├──► query_liferay_live(path)      ──► Read-only GET /o/...
        ├──► publish_se_battlecard(...)    ──► Mode 1 structured Battlecard UI
        ▼
Gemini Live API (gemini-2.5-flash-native-audio-latest)
        │  Native 24 kHz Int16 PCM (untouched, zero manual upsampling)
        ▼
DirectSound CABLE Input (VB-Cable) ──► CABLE Output (Incognito Chrome Meet Mic)
```

---

## Prerequisites

1. **Python 3.10+** with:
   ```bash
   pip install pyaudiowpatch sounddevice numpy aiohttp websockets
   ```
2. **Environment Variables:**
   - `GEMINI_API_KEY` *(required)* — Google AI key with access to `gemini-2.5-flash-native-audio-latest`.
   - `LIFERAY_BASE_URL` *(optional, or derived from `LIFERAY_MCP_URL`)* — e.g. `https://<your-instance>.lfr.cloud` for live read-only API queries.
   - `LIFERAY_MCP_BASIC_AUTH` *(optional)* — Base64 `email:password` for read-only `/o/...` lookups.
3. **VB-Cable (Windows, required only for Mode 2 Live Voice):**
   - Download the official `VBCABLE_Driver_Pack*.zip` from `https://vb-audio.com/Cable/`.
   - Extract, right-click `VBCABLE_Setup_x64.exe` → **Run as administrator** → **Install Driver**.
   - Confirm Windows' default playback device stays on your real headset/speakers (not `CABLE Input`).

---

## Running a Live Google Meet Session

1. Start the bridge:
   ```bash
   python -u .claude/skills/shirley-live-meet/scripts/shirley_meet.py
   ```
2. Open **`http://127.0.0.1:8765/`** in your browser and confirm all status badges are green (**In**, **Out: CABLE Input**, **Skills**, **Gemini Live: Connected**).
3. For **Mode 2 (Live Voice)**:
   - Open a normal **Chrome Incognito** window (`Ctrl+Shift+N`) on your Google Meet URL (do **not** use Playwright — Google Meet's guest anti-bot gate blocks automated browsers).
   - Click **Continue as guest**, enter **`Shirley (Liferay AI)`**.
   - Set Meet's **Microphone** to **`CABLE Output (VB-Audio Virtual Cable)`**, turn camera off, leave mic **unmuted**.
   - Right-click the Incognito tab → **Mute site** (prevents double audio/echo).
   - In Meet's **⋮ → Settings → Audio**, turn **OFF Noise cancellation** so Meet does not chop synthetic speech.
   - Click **Ask to join** → **Admit** Shirley in your main Meet window.
4. Use the Control Panel to toggle **Mode 1 / Mode 2**, **Voice** (*Shirley South Yorkshire*, *US Architect*, *Spanish Accent*, *UK Posh Lady*), **Answer Length** (*Short / Medium / Deep*), **Language** (*English UK / Español*), or send direct text nudges.

---

## Audio Engineering Lessons Built Into `scripts/shirley_meet.py`

- **Native 24 kHz DirectSound passthrough:** Opening DirectSound `CABLE Input` directly at `samplerate=24000, channels=1, dtype="int16", latency="high"` eliminates metallic/robotic artifacts from manual upsampling.
- **Zero-copy `deque` buffer + 450 ms pre-buffer:** Prevents lock contention and choppy audio during long 30–60s technical answers.
- **Turn-level echo gate (`shirley_turn_active`):** Locks out mic/loopback forwarding from the first output audio chunk until both `turnComplete` arrives and playback drains, preventing phantom echo barge-ins mid-sentence.
