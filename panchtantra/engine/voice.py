"""Narration: edge-tts Indian-English neural voice, one request per line, cached with word timings."""

from __future__ import annotations

import asyncio
import hashlib
import json
import os
import subprocess
import time

import numpy as np

SR = 44100
RAW = os.environ.get("PANCH_RAW", r"D:\panchtantra-raw")
CACHE = os.path.join(RAW, "voice")
os.makedirs(CACHE, exist_ok=True)
FFMPEG = os.environ.get("PANCH_FFMPEG", r"c:\Users\nitis\Desktop\MoneyPrinterTurbo\.venv\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe")

NARRATOR = os.environ.get("PANCH_VOICE", "en-IN-NeerjaExpressiveNeural")
PITCH = "-2Hz"


async def _synth(text, voice, rate, pitch, mp3, words_path):
    import edge_tts
    words = []
    com = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary")
    with open(mp3, "wb") as f:
        async for ch in com.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append([ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7, ch["text"]])
    with open(words_path, "w", encoding="utf-8") as f:
        json.dump(words, f)


def _decode(path):
    raw = subprocess.run([FFMPEG, "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def say(text: str, rate: str = "+0%"):
    """Returns (samples float32 mono, words [(t0, t1, word)]) with leading/trailing silence trimmed."""
    key = hashlib.sha1(f"{NARRATOR}|{rate}|{PITCH}|{text}".encode()).hexdigest()[:20]
    mp3 = os.path.join(CACHE, key + ".mp3")
    wj = os.path.join(CACHE, key + ".json")
    if not (os.path.exists(mp3) and os.path.getsize(mp3) > 1000 and os.path.exists(wj)):
        last = None
        for attempt in range(10):
            try:
                asyncio.run(_synth(text, NARRATOR, rate, PITCH, mp3, wj))
                if os.path.getsize(mp3) > 1000:
                    break
            except Exception as e:  # the free service drops requests now and then
                last = e
            time.sleep(2 + attempt * 3)
        else:
            raise RuntimeError(f"TTS failed: {text!r}: {last}")
    x = _decode(mp3)
    with open(wj, encoding="utf-8") as f:
        words = json.load(f)
    idx = np.where(np.abs(x) > 0.01)[0]
    a = max(0, idx[0] - int(SR * 0.03)) if len(idx) else 0
    b = min(len(x), idx[-1] + int(SR * 0.12)) if len(idx) else len(x)
    shift = a / SR
    words = [(max(0.0, w0 - shift), max(0.0, w1 - shift), w) for w0, w1, w in words]
    x = x[a:b]
    peak = float(np.abs(x).max()) or 1.0
    return x / peak * 0.89, words
