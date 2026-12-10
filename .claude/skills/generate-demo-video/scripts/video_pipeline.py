"""Reusable TTS + FFmpeg pipeline helpers for scripted Liferay demo videos.

Supports Gemini 2.5 Flash TTS (GEMINI_API_KEY, primary) with automatic OpenAI TTS
fallback (OPENAI_API_KEY), per-scene WAV disk caching, and H.264/AAC MP4 muxing
via imageio-ffmpeg.
"""

import base64
import json
import os
from pathlib import Path
import subprocess
import time
import urllib.request
import wave


def wait_until(target_monotonic: float) -> None:
    """Sleep until the target monotonic timestamp."""
    rem = target_monotonic - time.monotonic()
    if rem > 0:
        time.sleep(rem)


def get_wav_duration(wav_path: Path) -> float:
    with wave.open(str(wav_path), "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())


def synth_scene_tts(
    name: str,
    text: str,
    work_dir: Path,
    style_prompt: str,
    voice_name: str = "Kore",
    openai_voice: str = "alloy",
    retries: int = 3,
    timeout: int = 150,
):
    """Synthesize (or load cached) WAV voiceover for one scene.

    Returns (wav_path, duration_seconds).
    """
    work_dir.mkdir(parents=True, exist_ok=True)
    wav_path = work_dir / f"{name}.wav"
    if wav_path.exists() and wav_path.stat().st_size > 10000:
        dur = get_wav_duration(wav_path)
        print(f"TTS {name}: {dur:.2f}s (cached) -> {wav_path.name}")
        return wav_path, dur

    gemini_key = os.environ.get("GEMINI_API_KEY")
    openai_key = os.environ.get("OPENAI_API_KEY")

    if gemini_key:
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"gemini-2.5-flash-preview-tts:generateContent?key={gemini_key}"
        )
        payload = json.dumps({
            "contents": [{"parts": [{"text": f"{style_prompt.rstrip()}\n\n{text}"}]}],
            "generationConfig": {
                "responseModalities": ["AUDIO"],
                "speechConfig": {
                    "voiceConfig": {
                        "prebuiltVoiceConfig": {"voiceName": voice_name}
                    }
                },
            },
        }).encode("utf-8")
        headers = {"Content-Type": "application/json"}
        mode = "gemini"
    elif openai_key:
        url = "https://api.openai.com/v1/audio/speech"
        payload = json.dumps({
            "model": "gpt-4o-mini-tts",
            "voice": openai_voice,
            "input": text,
            "instructions": style_prompt,
            "response_format": "wav",
        }).encode("utf-8")
        headers = {
            "Authorization": f"Bearer {openai_key}",
            "Content-Type": "application/json",
        }
        mode = "openai"
    else:
        raise RuntimeError("Set GEMINI_API_KEY or OPENAI_API_KEY to synthesize demo voiceover.")

    last_err = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, data=payload, method="POST", headers=headers)
            resp = urllib.request.urlopen(req, timeout=timeout)
            raw = resp.read()
            if mode == "gemini":
                data = json.loads(raw.decode("utf-8"))
                pcm_b64 = data["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]
                pcm_bytes = base64.b64decode(pcm_b64)
                with wave.open(str(wav_path), "wb") as wf:
                    wf.setnchannels(1)
                    wf.setsampwidth(2)
                    wf.setframerate(24000)
                    wf.writeframes(pcm_bytes)
            else:
                wav_path.write_bytes(raw)
            dur = get_wav_duration(wav_path)
            print(f"TTS {name} ({mode}): {dur:.2f}s -> {wav_path.name}")
            return wav_path, dur
        except Exception as ex:
            last_err = ex
            print(f"TTS {name} retry {attempt + 1}/{retries}: {ex}")
            time.sleep(3 * (attempt + 1))

    raise last_err


def mux_scenes_to_mp4(
    raw_video: Path,
    wavs: dict,
    timestamps: dict,
    scene_names: list,
    out_mp4: Path,
    bg_music: Path = None,
    voice_volume: float = 1.35,
    bg_volume: float = 0.08,
) -> Path:
    """Align scene WAV clips to recorded timestamps and encode H.264/AAC MP4."""
    import imageio_ffmpeg

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [ffmpeg, "-y", "-i", str(raw_video)]
    for name in scene_names:
        cmd.extend(["-i", str(wavs[name])])

    filters = []
    labels = []
    for idx, name in enumerate(scene_names, start=1):
        delay_ms = int(round(timestamps[name] * 1000))
        lbl = f"a{idx}"
        filters.append(f"[{idx}:a]adelay={delay_ms}|{delay_ms},volume={voice_volume}[{lbl}]")
        labels.append(f"[{lbl}]")

    total_inputs = len(scene_names)
    if bg_music and Path(bg_music).exists():
        cmd.extend(["-stream_loop", "-1", "-i", str(bg_music)])
        bg_idx = len(scene_names) + 1
        filters.append(f"[{bg_idx}:a]volume={bg_volume}[abg]")
        labels.append("[abg]")
        total_inputs += 1

    mix = "".join(labels) + (
        f"amix=inputs={total_inputs}:duration=longest:dropout_transition=0:normalize=0[aout]"
    )
    cmd.extend([
        "-filter_complex", ";".join(filters + [mix]),
        "-map", "0:v:0",
        "-map", "[aout]",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "22",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-movflags", "+faststart",
        "-shortest",
        str(out_mp4),
    ])

    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"ffmpeg failed:\n{res.stderr[-800:]}")
    print(f"FINAL MP4: {out_mp4} ({out_mp4.stat().st_size:,} bytes)")
    return out_mp4
