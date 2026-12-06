"""Voice-over + word timings for S20 (captions), via edge-tts (free Microsoft neural voices).

    python design-work/audio/voice.py      # -> motion/public/voice/s20.mp3 + motion/src/styles/s20-words.json
"""
from __future__ import annotations

import asyncio
import json
from pathlib import Path

import edge_tts

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "motion" / "public" / "voice"
WORDS = HERE.parent / "motion" / "src" / "styles" / "s20-words.json"
TEXT = ("Most people quit right before it works. The first hundred videos are practice. "
        "The next hundred are reps. And somewhere after that, one of them changes everything.")
VOICE = "en-US-AndrewNeural"


async def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    com = edge_tts.Communicate(TEXT, VOICE, rate="-4%", boundary="WordBoundary")
    words = []
    with open(OUT / "s20.mp3", "wb") as f:
        async for ch in com.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append({"w": ch["text"], "s": round(ch["offset"] / 1e7, 3), "e": round((ch["offset"] + ch["duration"]) / 1e7, 3)})
    WORDS.write_text(json.dumps(words, indent=1), encoding="utf-8")
    print(f"{len(words)} words, ends {words[-1]['e']}s -> {OUT / 's20.mp3'}")


asyncio.run(main())
