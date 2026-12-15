---
name: shirley-live-meet
description: Run Shirley as a real-time voice & suggestion co-pilot in a live Google Meet, Zoom, or Teams call using Windows WASAPI Loopback + VB-Cable + Gemini Live API (needs GEMINI_API_KEY), with all Liferay skills and read-only Liferay API tool calling wired in. Use when asked to join a live meeting, set up a live voice co-pilot, or launch the Shirley Meet Control Panel.
---

# Shirley Live Meet Co-Pilot

Read **[LIVE_MEET_BRIDGE_GUIDE.md](references/LIVE_MEET_BRIDGE_GUIDE.md)** for full setup, VB-Cable installation, and audio troubleshooting. The ready-to-run bridge lives in **`scripts/shirley_meet.py`** and **`scripts/control_panel.html`**.

## Quick Launch
1. Ensure Python packages are installed: `pip install pyaudiowpatch sounddevice numpy aiohttp websockets`
2. Ensure `GEMINI_API_KEY` is set in the environment (and optionally `LIFERAY_BASE_URL` + `LIFERAY_MCP_BASIC_AUTH` for read-only live Liferay API queries).
3. Start the bridge (outside sandbox / with local network & audio access):
   ```bash
   python -u .claude/skills/shirley-live-meet/scripts/shirley_meet.py
   ```
4. Open **`http://127.0.0.1:8765/`** for the live Control Panel:
   - **Mode 1 (`SE Battlecards — Listen & Suggest`):** Captures your mic + Windows speaker loopback (WASAPI) and pops instant structured **SE Battlecards** (*What to Say*, *Exact Liferay Proof Point*, *Follow-Up Discovery Question*, with one-click Copy) in the console while keeping VB-Cable silent.
   - **Mode 2 (`Live Voice`):** Speaks live into **`CABLE Input` (VB-Cable)** → open an **Incognito Chrome** window on your Meet link, set Meet's Microphone to **`CABLE Output`**, **mute that Incognito tab**, and **turn OFF Meet's Noise Cancellation** in Audio Settings.
   - **Console Controls:** Switch live between **4 Voices** (*Shirley South Yorkshire*, *US Architect*, *Spanish Accent*, *UK Posh Lady*), **3 Answer Lengths** (*Short / Medium / Deep*), and **2 Languages** (*English UK / Español*).

## Key Rules
- **Never use Playwright to auto-join Google Meet** — Google Meet's guest-join anti-bot check blocks automated Chromium sessions. Always join in a real Chrome Incognito window routed via VB-Cable.
- **Stream native 24 kHz `int16` PCM directly to DirectSound `CABLE Input`** (`latency="high"`, `deque` buffer, 450 ms pre-buffer) — never manually upsample to 48 kHz (causes robotic artifacts).
- **Keep `query_liferay_live` strictly read-only (`GET /o/...`)** during live customer calls so nobody in the meeting can trigger a destructive mutation.
