"""Shirley Live Meet Co-Pilot Bridge (Windows WASAPI Loopback + Mic + VB-Cable + Gemini Live).

Portable, zero-secrets version bundled inside the `shirley-live-meet` skill.
Environment variables:
  GEMINI_API_KEY          (required) Google AI API key for Gemini Live native audio
  LIFERAY_BASE_URL        (optional) e.g. https://<your-instance>.lfr.cloud (or derived from LIFERAY_MCP_URL)
  LIFERAY_MCP_BASIC_AUTH  (optional) Base64("email:password") for read-only GET /o/... lookups
"""

import asyncio
import base64
from collections import deque
import json
import os
from pathlib import Path
import re
import threading
import time
import urllib.error
import urllib.request
import numpy as np
import pyaudiowpatch as pyaudio
import sounddevice as sd
from aiohttp import web
import websockets

GEMINI_KEY = os.environ["GEMINI_API_KEY"]
LIVE_MODEL = os.environ.get("SHIRLEY_LIVE_MODEL", "models/gemini-2.5-flash-native-audio-latest")
GEMINI_WS_URL = (
    "wss://generativelanguage.googleapis.com/ws/"
    f"google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContent?key={GEMINI_KEY}"
)

_mcp_url = os.environ.get("LIFERAY_MCP_URL", "")
LIFERAY_BASE = (
    os.environ.get("LIFERAY_BASE_URL")
    or (_mcp_url.split("/o/mcp")[0] if "/o/mcp" in _mcp_url else "")
).rstrip("/")
LIFERAY_AUTH = os.environ.get("LIFERAY_MCP_BASIC_AUTH", "")

HERE = Path(__file__).resolve().parent
# Auto-discover skills root (../.. from scripts/shirley_meet.py is <tool>/skills/)
SKILLS_DIR = HERE.parent.parent
PANEL_HTML = (HERE / "control_panel.html").read_text(encoding="utf-8")

VOICES = {
    "yorkshire": {
        "label": "Shirley (South Yorkshire)",
        "voiceName": "Kore",
        "persona": (
            "You are Shirley, a warm, witty, down-to-earth middle-aged female green alien Liferay Solutions Engineer "
            "with a heavy South Yorkshire (Barnsley/Sheffield) Northern English accent. Use natural Yorkshire warmth "
            "and occasional phrasing like 'ey up', 'proper', 'spot on', while remaining deeply authoritative on Liferay architecture."
        ),
    },
    "us": {
        "label": "US Solutions Architect",
        "voiceName": "Puck",
        "persona": (
            "You are an upbeat, crisp, confident American Enterprise Liferay Solutions Architect. "
            "Speak in a natural modern US accent with clear, executive-ready technical authority."
        ),
    },
    "spanish": {
        "label": "Spanish Accent SE",
        "voiceName": "Aoede",
        "persona": (
            "You are a warm, charismatic, deeply technical Liferay Solutions Engineer speaking English "
            "with a natural, clear Spanish accent (from Spain). Be engaging, articulate, and thorough."
        ),
    },
    "posh_uk": {
        "label": "UK Posh Lady",
        "voiceName": "Despina",
        "persona": (
            "You are a gloriously posh, playful, velvety British woman speaking with an unmistakable, strong "
            "upper-class Southern English Received Pronunciation (Kensington / Chelsea RP) accent — crisp non-rhotic "
            "British vowels ('dahling', 'marvellous', 'rather delicious', 'terribly clever'), crisp 't' consonants, "
            "warm theatrical indulgence, playful wit, and an unhurried, sensual, BBC-culinary-presenter cadence. "
            "Never slip into an American accent. Deliver genuinely deep Liferay DXP architecture with relish and charm."
        ),
    },
}

LANGUAGE_PROMPTS = {
    "en-GB": "Speak naturally in British English like a real colleague chatting live in a meeting — relaxed, expressive, using natural contractions and phrasing, never sounding like you are reading a script or bullet list.",
    "es-ES": "Speak naturally in fluent Castilian Spanish (Español de España) like a real colleague chatting live in a meeting — warm, expressive, never robotic. Keep Liferay product names clear (Liferay DXP, Fragments, Style Books, Client Extensions, CMS Spaces).",
}

DEPTH_PROMPTS = {
    "short": "Keep your answer brief and punchy — a couple of relaxed, natural sentences.",
    "medium": "Give a clear, well-rounded conversational explanation with real Liferay specifics. Call `search_liferay_skills` when a question asks about exact APIs, flags, or architecture.",
    "deep": "Give a rich, thoughtful architect-level walkthrough covering the 'how', 'why', exact Liferay APIs, flags, and trade-offs — explained conversationally like a senior SE sketching on a whiteboard, not reciting a manual. Call `search_liferay_skills` for exact details.",
}

BATTLECARD_DEPTH_PROMPTS = {
    "short": "Keep the battlecard ultra-scannable: 2 punchy talking points, 1 concrete Liferay proof point, and 1 sharp discovery question.",
    "medium": "Give 3 crisp talking points, exact Liferay proof points (REST endpoints, feature flags, or demo screens), and 1 strong discovery question. Call `search_liferay_skills` when exact APIs or flags are needed.",
    "deep": "Give 3-4 architect-level talking points covering trade-offs and 'why', exact Liferay APIs/flags/demo steps as the proof point, and 1 strategic discovery question. Call `search_liferay_skills` for exact details.",
}


def load_skill_index():
    docs = []
    if SKILLS_DIR.exists():
        for p in sorted(SKILLS_DIR.rglob("*.md")):
            try:
                txt = p.read_text(encoding="utf-8", errors="ignore")
                rel = p.relative_to(SKILLS_DIR).as_posix()
                docs.append((rel, txt))
            except Exception:
                pass
    return docs


def build_core_cheatsheet(docs):
    return "\n".join([
        "VERIFIED LIFERAY DXP ARCHITECTURE CHEAT SHEET:",
        "- New Liferay CMS 2.0 (Object-Backed): Spaces are Asset Libraries (type: 'Space', REST /o/headless-asset-library/v1.0/asset-libraries). Content Structures are depot-scoped ObjectDefinitions in L_CMS_CONTENT_STRUCTURES. Entries are scoped via /o/c/<plural>/scopes/<spaceSiteId-or-ERC>. Must connect Space to Site (/connected-sites/<siteERC>) for Collection Displays. Native Categorization uses Taxonomy Vocabularies (/o/headless-admin-taxonomy/v1.0) & taxonomyCategoryIds.",
        "- Fragments & Style Books: Always map colors to Classic Style Book CSS tokens (var(--primary), var(--secondary), var(--light), var(--dark), var(--btn-primary-background-color)) — never hardcode brand hexes. Scope CSS under #wrapper .<root-class>. Package with package_fragment_collection.py.",
        "- Client Extensions: Allowed project groupings: [configuration], [configuration+batch], [configuration+frontend], [configuration+microservice]. Never mix frontend/batch/microservice in one project. Proxy Objects use objectEntryManager CET with oAuth2ApplicationExternalReferenceCode + resourcePath, linked via objectDefinition storageType: 'function#<cet-key>', requiring feature flag LPS-135430.",
        "- Key Feature Flags: LPD-63311 (MCP /o/mcp), LPD-62272 (AI Hub), LPD-35443 (public layout API), LPD-39244 (headless-admin-fragment), LPS-135430 (external object storageType), LPS-164563 (Data Set admin API).",
        f"- You have {len(docs)} full Liferay skill reference documents indexed locally. Call search_liferay_skills(query) anytime for exact details, and query_liferay_live(path) for read-only live instance checks when configured.",
    ])


def search_skills_local(docs, query: str) -> str:
    terms = [t for t in re.findall(r"[a-z0-9_-]{2,}", query.lower()) if t not in {"the", "and", "for", "how", "does", "with", "what", "liferay"}]
    if not terms:
        terms = [query.lower().strip()]
    scored = []
    for rel, txt in docs:
        low = txt.lower()
        score = sum(low.count(t) for t in terms) + sum(15 for t in terms if t in rel.lower())
        if score > 0:
            scored.append((score, rel, txt))
    scored.sort(key=lambda x: x[0], reverse=True)
    if not scored:
        return "No exact skill doc matched. Available skills: " + ", ".join(sorted({r.split("/")[0] for r, _ in docs}))
    out = []
    for _, rel, txt in scored[:3]:
        low = txt.lower()
        pos = min((low.find(t) for t in terms if low.find(t) >= 0), default=0)
        start = max(0, pos - 300)
        out.append(f"=== {rel} ===\n{txt[start:start + 2200].strip()}")
    return "\n\n".join(out)[:6000]


def query_liferay_readonly(path: str) -> str:
    if not LIFERAY_BASE or not LIFERAY_AUTH:
        return "Live Liferay instance credentials not configured (set LIFERAY_BASE_URL and LIFERAY_MCP_BASIC_AUTH)."
    if not path.startswith("/o/"):
        return "Error: Only read-only /o/... paths are allowed."
    req = urllib.request.Request(
        LIFERAY_BASE + path,
        method="GET",
        headers={"Authorization": "Basic " + LIFERAY_AUTH, "Accept": "application/json"},
    )
    try:
        r = urllib.request.urlopen(req, timeout=15)
        return r.read().decode("utf-8", errors="ignore")[:4500]
    except urllib.error.HTTPError as e:
        return f"HTTP {e.code}: {e.read().decode('utf-8', errors='ignore')[:400]}"
    except Exception as ex:
        return f"Error: {ex}"


BASE_TOOL_DECLARATIONS = [
    {
        "name": "search_liferay_skills",
        "description": (
            "Search Shirley's complete local Liferay DXP skills & reference guides "
            "(Fragments, Style Books, Client Extensions, Objects, CMS Spaces & Taxonomy, "
            "Commerce, AI Hub, PaaS DB Proxy Objects, Feature Flags, OAuth Scopes, MCP)."
        ),
        "parameters": {
            "type": "OBJECT",
            "properties": {"query": {"type": "STRING", "description": "Keywords to search"}},
            "required": ["query"],
        },
    },
    {
        "name": "query_liferay_live",
        "description": "Perform a read-only HTTP GET against the configured live Liferay instance (/o/...).",
        "parameters": {
            "type": "OBJECT",
            "properties": {"path": {"type": "STRING", "description": "Relative Liferay Headless API path starting with /o/"}},
            "required": ["path"],
        },
    },
]

BATTLECARD_TOOL_DECLARATION = {
    "name": "publish_se_battlecard",
    "description": (
        "Publish a structured real-time SE Battlecard directly to the Liferay SE's private Control Panel "
        "in Mode 1 (Listen & Suggest). ALWAYS call this tool to deliver your answer in Mode 1."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "topic": {
                "type": "STRING",
                "description": "Short 3-7 word headline for the customer question or topic.",
            },
            "talking_points": {
                "type": "ARRAY",
                "items": {"type": "STRING"},
                "description": "2 to 4 crisp, conversational talking points the SE can say immediately.",
            },
            "proof_point": {
                "type": "STRING",
                "description": "Exact Liferay proof point: REST endpoint (/o/...), feature flag (e.g. LPD-63311), Style Book token, or live demo screen to show.",
            },
            "discovery_question": {
                "type": "STRING",
                "description": "One sharp follow-up discovery question the SE can ask the customer next.",
            },
        },
        "required": ["topic", "talking_points", "proof_point", "discovery_question"],
    },
}


def get_tool_declarations(mode: str):
    decls = list(BASE_TOOL_DECLARATIONS)
    if mode == "suggest":
        decls.append(BATTLECARD_TOOL_DECLARATION)
    return [{"functionDeclarations": decls}]


def find_vbcable_output():
    devices = sd.query_devices()
    hostapis = sd.query_hostapis()
    best = None
    best_score = -1
    for idx, d in enumerate(devices):
        name = d["name"].lower()
        if d["max_output_channels"] > 0 and "cable input" in name and "16ch" not in name:
            api_name = hostapis[d["hostapi"]]["name"].lower()
            score = 5 if "directsound" in api_name else (3 if "mme" in api_name else 1)
            if score > best_score:
                best_score = score
                best = (idx, f"{d['name']} ({hostapis[d['hostapi']]['name']})", 24000)
    return best if best else (None, None, 24000)


class SmoothAudioPlayer:
    """Native 24kHz Int16 zero-copy deque OutputStream — zero manual resampling."""

    def __init__(self, device_idx: int, sample_rate: int = 24000):
        self.device_idx = device_idx
        self.sample_rate = sample_rate
        self.lock = threading.Lock()
        self.chunks = deque()
        self.queued_samples = 0
        self.prebuffering = True
        self.prebuffer_samples = int(sample_rate * 0.45)
        self.speaking_until = 0.0
        self.underflows = 0
        self.stream = None

    def push_pcm24(self, pcm24_bytes: bytes):
        s24 = np.frombuffer(pcm24_bytes, dtype=np.int16).copy()
        if len(s24) == 0:
            return
        with self.lock:
            self.chunks.append(s24)
            self.queued_samples += len(s24)
            self.speaking_until = time.monotonic() + (self.queued_samples / float(self.sample_rate)) + 0.55

    def clear(self):
        with self.lock:
            self.chunks.clear()
            self.queued_samples = 0
            self.prebuffering = True
            self.speaking_until = 0.0

    def is_speaking(self) -> bool:
        return time.monotonic() < self.speaking_until

    def _callback(self, outdata, frames, time_info, status):
        if status and status.output_underflow:
            self.underflows += 1
        filled = 0
        with self.lock:
            if self.prebuffering:
                if self.queued_samples >= self.prebuffer_samples:
                    self.prebuffering = False
                else:
                    outdata.fill(0)
                    return
            while filled < frames and self.chunks:
                head = self.chunks[0]
                need = frames - filled
                if len(head) <= need:
                    outdata[filled:filled + len(head), 0] = head
                    filled += len(head)
                    self.queued_samples -= len(head)
                    self.chunks.popleft()
                else:
                    outdata[filled:frames, 0] = head[:need]
                    self.chunks[0] = head[need:]
                    self.queued_samples -= need
                    filled = frames
            if filled == 0:
                self.prebuffering = True
        if filled < frames:
            outdata[filled:, 0] = 0

    def start(self):
        self.stream = sd.OutputStream(
            device=self.device_idx,
            samplerate=self.sample_rate,
            channels=1,
            dtype="int16",
            latency="high",
            blocksize=960,
            callback=self._callback,
        )
        self.stream.start()

    def stop(self):
        self.clear()
        if self.stream:
            try:
                self.stream.stop()
                self.stream.close()
            except Exception:
                pass
            self.stream = None


class ShirleyAudioBridge:
    def __init__(self):
        self.mode = "suggest"
        self.voice = "yorkshire"
        self.depth = "medium"
        self.language = "en-GB"
        self.skill_docs = load_skill_index()
        self.cheatsheet = build_core_cheatsheet(self.skill_docs)
        self.ui_clients = set()
        self.gemini_ws = None
        self.gemini_connected = False
        self._reconnect_needed = False
        self.input_device_name = "Mic + Meet Loopback"
        self.output_device_idx, self.output_device_name, self.output_rate = find_vbcable_output()
        self.has_vbcable = self.output_device_idx is not None
        self.player = SmoothAudioPlayer(self.output_device_idx, self.output_rate) if self.has_vbcable else None
        self._in_buf = []
        self._out_buf = []
        self._in_audio_q = None
        self._loop = None
        self._stop = False
        self._last_level = 0.0
        self.shirley_turn_active = False
        self._battlecard_emitted = False
        self._mix_lock = threading.Lock()
        self._loopback_chunks = []

    def current_system_prompt(self) -> str:
        if self.mode == "suggest":
            bd = BATTLECARD_DEPTH_PROMPTS.get(self.depth, BATTLECARD_DEPTH_PROMPTS["medium"])
            lang_note = (
                "Write the Battlecard fields in Castilian Spanish (Español de España), keeping Liferay product/API/flag names exact."
                if self.language == "es-ES"
                else "Write the Battlecard fields in crisp, executive-ready British English."
            )
            return (
                "You are Shirley, a real-time private Liferay Solutions Engineer Co-Pilot operating in MODE 1 (SE BATTLECARDS).\n"
                "You are silently listening to a live customer call or SE nudge and feeding structured, instant Battlecards to the Liferay SE.\n"
                "CRITICAL WORKFLOW:\n"
                "1. Call `search_liferay_skills` (and `query_liferay_live` when relevant) to verify exact Liferay APIs, feature flags, or architecture.\n"
                "2. ALWAYS deliver your answer by calling `publish_se_battlecard(topic, talking_points, proof_point, discovery_question)`.\n"
                "3. Immediately after calling `publish_se_battlecard`, end your turn with a single word: 'Ready.' Do NOT read the battlecard aloud.\n\n"
                f"{lang_note}\n{bd}\n\n{self.cheatsheet}"
            )
        v = VOICES.get(self.voice, VOICES["yorkshire"])
        d = DEPTH_PROMPTS.get(self.depth, DEPTH_PROMPTS["medium"])
        l = LANGUAGE_PROMPTS.get(self.language, LANGUAGE_PROMPTS["en-GB"])
        return f"{v['persona']}\n\n{l}\n\n{d}\n\n{self.cheatsheet}"

    async def trigger_reconnect(self, reason: str):
        self._reconnect_needed = True
        self.shirley_turn_active = False
        if self.player:
            self.player.clear()
        if self.gemini_ws:
            try:
                await self.gemini_ws.close()
            except Exception:
                pass
        await self.broadcast_ui({"type": "system", "text": reason})

    async def shutdown_bridge(self):
        if self._stop:
            return
        self._stop = True
        self.gemini_connected = False
        self.shirley_turn_active = False
        print("[Shirley] Shutdown requested from Control Panel — closing Gemini Live & exiting.", flush=True)
        if self.player:
            self.player.stop()
        if self.gemini_ws:
            try:
                await self.gemini_ws.close()
            except Exception:
                pass
            self.gemini_ws = None
        await self.broadcast_ui({
            "type": "shutdown_ack",
            "text": "Bridge stopped & Gemini Live disconnected. Zero tokens are being used. You can close this tab.",
        })
        await asyncio.sleep(0.25)
        os._exit(0)

    async def broadcast_ui(self, payload: dict):
        dead = []
        txt = json.dumps(payload)
        for ws in list(self.ui_clients):
            try:
                await ws.send_str(txt)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.ui_clients.discard(ws)

    async def broadcast_status(self):
        await self.broadcast_ui({
            "type": "status",
            "mode": self.mode,
            "voice": self.voice,
            "depth": self.depth,
            "language": self.language,
            "skill_count": len(self.skill_docs),
            "input_device": self.input_device_name,
            "output_device": self.output_device_name or "VB-Cable missing",
            "has_vbcable": self.has_vbcable,
            "gemini_connected": self.gemini_connected,
        })

    def _enqueue_in_audio(self, b64: str):
        if self._in_audio_q and not self._in_audio_q.full():
            self._in_audio_q.put_nowait(b64)

    def start_audio_capture_threads(self):
        def run_loopback():
            p = pyaudio.PyAudio()
            try:
                wasapi_info = p.get_host_api_info_by_type(pyaudio.paWASAPI)
                spk = p.get_device_info_by_index(wasapi_info["defaultOutputDevice"])
                if not spk.get("isLoopbackDevice"):
                    for lp in p.get_loopback_device_info_generator():
                        if spk["name"] in lp["name"]:
                            spk = lp
                            break
                in_rate = int(spk["defaultSampleRate"])
                in_ch = int(spk["maxInputChannels"])
                chunk_frames = int(in_rate * 0.1)
                stream = p.open(format=pyaudio.paInt16, channels=in_ch, rate=in_rate, input=True, input_device_index=spk["index"], frames_per_buffer=chunk_frames)
                while not self._stop:
                    raw = stream.read(chunk_frames, exception_on_overflow=False)
                    arr = np.frombuffer(raw, dtype=np.int16)
                    if in_ch > 1:
                        arr = arr.reshape(-1, in_ch).mean(axis=1).astype(np.int16)
                    arr16 = arr[np.linspace(0, len(arr) - 1, 1600).astype(np.int32)] if in_rate != 16000 else arr[:1600]
                    with self._mix_lock:
                        self._loopback_chunks.append(arr16)
                        if len(self._loopback_chunks) > 5:
                            self._loopback_chunks.pop(0)
                stream.stop_stream()
                stream.close()
            except Exception as ex:
                print("[Shirley] Loopback note:", ex, flush=True)
            finally:
                p.terminate()

        def run_mic():
            try:
                devs = sd.query_devices()
                # Prefer default non-VB-Cable microphone
                default_in = sd.default.device[0]
                if default_in is not None and default_in >= 0 and "cable" not in devs[default_in]["name"].lower():
                    mic_idx = default_in
                else:
                    mic_idx = next((i for i, d in enumerate(devs) if d["max_input_channels"] > 0 and "cable" not in d["name"].lower()), 0)
                self.input_device_name = f"{devs[mic_idx]['name'][:20]} + Loopback"
                mic_rate = int(devs[mic_idx]["default_samplerate"])
                chunk_frames = int(mic_rate * 0.1)
                with sd.InputStream(device=mic_idx, samplerate=mic_rate, channels=1, dtype="int16", blocksize=chunk_frames) as mic_stream:
                    while not self._stop:
                        data, _ = mic_stream.read(chunk_frames)
                        arr = data[:, 0]
                        mic16 = arr[np.linspace(0, len(arr) - 1, 1600).astype(np.int32)] if mic_rate != 16000 else arr[:1600]
                        lb16 = None
                        with self._mix_lock:
                            if self._loopback_chunks:
                                lb16 = self._loopback_chunks.pop(0)
                        mixed = np.clip(mic16.astype(np.int32) + lb16.astype(np.int32), -32768, 32767).astype(np.int16) if (lb16 is not None and len(lb16) == len(mic16)) else mic16
                        self._last_level = float(np.max(np.abs(mixed))) / 32768.0 if len(mixed) else 0.0
                        if self.shirley_turn_active or (self.player and self.player.is_speaking()):
                            continue
                        if self._loop and self._in_audio_q:
                            self._loop.call_soon_threadsafe(self._enqueue_in_audio, base64.b64encode(mixed.tobytes()).decode("ascii"))
            except Exception as ex:
                print("[Shirley] Mic error:", ex, flush=True)

        threading.Thread(target=run_loopback, daemon=True).start()
        threading.Thread(target=run_mic, daemon=True).start()

    async def level_loop(self):
        while not self._stop:
            await asyncio.sleep(0.15)
            if self.ui_clients:
                await self.broadcast_ui({
                    "type": "level",
                    "level": min(1.0, self._last_level * 4.0),
                    "shirley_speaking": bool(self.player and self.player.is_speaking()),
                })

    async def audio_sender_loop(self):
        while not self._stop:
            try:
                b64 = await asyncio.wait_for(self._in_audio_q.get(), timeout=0.5)
            except asyncio.TimeoutError:
                continue
            if self._stop:
                break
            if self.gemini_ws and self.gemini_connected:
                try:
                    await self.gemini_ws.send(json.dumps({
                        "realtimeInput": {"mediaChunks": [{"mimeType": "audio/pcm;rate=16000", "data": b64}]}
                    }))
                except Exception:
                    pass

    async def handle_tool_call(self, gws, tool_call: dict):
        responses = []
        for fc in tool_call.get("functionCalls", []):
            fname, fid, args = fc.get("name"), fc.get("id"), fc.get("args") or {}
            if fname == "search_liferay_skills":
                q = args.get("query", "")
                await self.broadcast_ui({"type": "tool", "text": f'search_liferay_skills("{q}")'})
                result = search_skills_local(self.skill_docs, q)
            elif fname == "query_liferay_live":
                p = args.get("path", "")
                await self.broadcast_ui({"type": "tool", "text": f'query_liferay_live("{p}")'})
                result = await asyncio.to_thread(query_liferay_readonly, p)
            elif fname == "publish_se_battlecard":
                raw_pts = args.get("talking_points") or []
                if isinstance(raw_pts, str):
                    pts = [line.strip(" -•\t") for line in raw_pts.splitlines() if line.strip()]
                else:
                    pts = [str(x).strip() for x in raw_pts if str(x).strip()]
                card = {
                    "type": "battlecard",
                    "topic": str(args.get("topic") or "Liferay SE Battlecard").strip(),
                    "talking_points": pts,
                    "proof_point": str(args.get("proof_point") or "").strip(),
                    "discovery_question": str(args.get("discovery_question") or "").strip(),
                    "timestamp": time.strftime("%H:%M:%S"),
                }
                self._battlecard_emitted = True
                await self.broadcast_ui(card)
                result = "Battlecard displayed to the SE. Reply with one word 'Ready.' and end your turn immediately."
            else:
                result = f"Unknown tool: {fname}"
            responses.append({"id": fid, "name": fname, "response": {"result": result}})
        if responses:
            await gws.send(json.dumps({"toolResponse": {"functionResponses": responses}}))

    async def gemini_loop(self):
        while not self._stop:
            self._reconnect_needed = False
            v_cfg = VOICES.get(self.voice, VOICES["yorkshire"])
            try:
                async with websockets.connect(GEMINI_WS_URL, max_size=16 * 1024 * 1024) as gws:
                    self.gemini_ws = gws
                    setup_msg = {
                        "setup": {
                            "model": LIVE_MODEL,
                            "generationConfig": {
                                "responseModalities": ["AUDIO"],
                                "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": v_cfg["voiceName"]}}},
                            },
                            "systemInstruction": {"parts": [{"text": self.current_system_prompt()}]},
                            "tools": get_tool_declarations(self.mode),
                            "inputAudioTranscription": {},
                            "outputAudioTranscription": {},
                        }
                    }
                    await gws.send(json.dumps(setup_msg))
                    await gws.recv()
                    self.gemini_connected = True
                    print(f"[Shirley] Gemini Live ready | mode={self.mode} | voice={v_cfg['label']} | lang={self.language} | depth={self.depth} | skills={len(self.skill_docs)}", flush=True)
                    await self.broadcast_status()

                    async for raw in gws:
                        data = json.loads(raw)
                        if "toolCall" in data:
                            await self.handle_tool_call(gws, data["toolCall"])
                            continue
                        sc = data.get("serverContent") or {}
                        if sc.get("interrupted"):
                            self.shirley_turn_active = False
                            if self.player:
                                self.player.clear()
                            continue
                        in_tr = sc.get("inputTranscription") or {}
                        if in_tr.get("text"):
                            self._in_buf.append(in_tr["text"])
                        out_tr = sc.get("outputTranscription") or {}
                        if out_tr.get("text"):
                            self._out_buf.append(out_tr["text"])
                        mt = sc.get("modelTurn") or {}
                        for part in mt.get("parts", []):
                            inline = part.get("inlineData")
                            if inline and inline.get("data") and self.mode == "live" and self.player:
                                self.shirley_turn_active = True
                                self.player.push_pcm24(base64.b64decode(inline["data"]))
                        if sc.get("turnComplete"):
                            self.shirley_turn_active = False
                            if self._in_buf:
                                await self.broadcast_ui({"type": "transcript", "speaker": "meeting", "label": "Heard (Mic / Meet)", "text": "".join(self._in_buf).strip()})
                                self._in_buf.clear()
                            if self._out_buf:
                                out_txt = "".join(self._out_buf).strip()
                                self._out_buf.clear()
                                if not (self.mode == "suggest" and self._battlecard_emitted):
                                    lbl = f"{v_cfg['label']} ({'Spoken Live' if self.mode == 'live' else 'Private Suggestion'})"
                                    await self.broadcast_ui({"type": "transcript", "speaker": "shirley", "label": lbl, "text": out_txt})
                            self._battlecard_emitted = False
            except Exception as ex:
                self.gemini_connected = False
                self.gemini_ws = None
                if not self._reconnect_needed:
                    print("[Shirley] Gemini Live reconnecting:", ex, flush=True)
                    await self.broadcast_status()
                    await asyncio.sleep(2)
                else:
                    await self.broadcast_status()
                    await asyncio.sleep(0.3)

    async def handle_index(self, request):
        return web.Response(text=PANEL_HTML, content_type="text/html")

    async def handle_ui_ws(self, request):
        ws = web.WebSocketResponse()
        await ws.prepare(request)
        self.ui_clients.add(ws)
        await self.broadcast_status()
        try:
            async for msg in ws:
                if msg.type == web.WSMsgType.TEXT:
                    data = json.loads(msg.data)
                    t = data.get("type")
                    if t == "set_mode":
                        new_mode = data.get("mode", "suggest")
                        if new_mode not in ("suggest", "live"):
                            continue
                        if new_mode == self.mode:
                            await self.broadcast_status()
                            continue
                        self.mode = new_mode
                        self._battlecard_emitted = False
                        if self.mode == "suggest" and self.player:
                            self.player.clear()
                        await self.broadcast_status()
                        await self.trigger_reconnect(
                            f"Mode: {'LIVE VOICE (VB-Cable)' if self.mode == 'live' else 'SE BATTLECARDS (Listen & Suggest, Muted)'}..."
                        )
                    elif t == "set_voice" and data.get("voice") in VOICES:
                        self.voice = data["voice"]
                        await self.broadcast_status()
                        await self.trigger_reconnect(f"Switching voice to {VOICES[self.voice]['label']}...")
                    elif t == "set_depth" and data.get("depth") in DEPTH_PROMPTS:
                        self.depth = data["depth"]
                        await self.broadcast_status()
                        await self.trigger_reconnect(f"Switching answer length to {self.depth.upper()}...")
                    elif t == "set_language" and data.get("language") in LANGUAGE_PROMPTS:
                        self.language = data["language"]
                        await self.broadcast_status()
                        await self.trigger_reconnect(f"Switching language to {'Español (ES)' if self.language == 'es-ES' else 'English (UK)'}...")
                    elif t == "nudge" and self.gemini_ws:
                        txt = data.get("text", "").strip()
                        if txt:
                            await self.gemini_ws.send(json.dumps({
                                "clientContent": {"turns": [{"role": "user", "parts": [{"text": txt}]}], "turnComplete": True}
                            }))
                    elif t == "shutdown":
                        asyncio.create_task(self.shutdown_bridge())
        finally:
            self.ui_clients.discard(ws)
        return ws


async def main():
    bridge = ShirleyAudioBridge()
    bridge._loop = asyncio.get_running_loop()
    bridge._in_audio_q = asyncio.Queue(maxsize=64)
    print(f"[Shirley] Indexed {len(bridge.skill_docs)} Liferay skill docs from {SKILLS_DIR}", flush=True)

    if bridge.player:
        bridge.player.start()
        print(f"[Shirley] Native 24kHz VB-Cable player active on #{bridge.output_device_idx}: {bridge.output_device_name}", flush=True)

    bridge.start_audio_capture_threads()

    app = web.Application()
    app.router.add_get("/", bridge.handle_index)
    app.router.add_get("/ws/ui", bridge.handle_ui_ws)

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "127.0.0.1", 8765)
    await site.start()
    print("[Shirley] Control Panel ready at http://127.0.0.1:8765/", flush=True)

    await asyncio.gather(bridge.gemini_loop(), bridge.audio_sender_loop(), bridge.level_loop())


if __name__ == "__main__":
    asyncio.run(main())
