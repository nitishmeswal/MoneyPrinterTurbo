"""Voice every line of every episode with edge-tts (cached by text + voice), plus word timings.

.venv\\Scripts\\python.exe voxstyle\\series\\whatif\\voice.py [ids|all]   -> D:\\whatif-raw\\tts\\<hash>.mp3 + .words.json
"""
import asyncio
import json
import os
import subprocess
import sys

import edge_tts

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bible  # noqa: E402
import script as S  # noqa: E402


def probe(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout.strip())


async def speak(text, voice, rate, pitch, mp3):
    comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary")
    words = []
    tmp = mp3 + ".part"
    with open(tmp, "wb") as f:
        async for ch in comm.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append({"w": ch["text"], "t0": ch["offset"] / 1e7, "t1": (ch["offset"] + ch["duration"]) / 1e7})
    os.replace(tmp, mp3)
    json.dump(words, open(mp3.replace(".mp3", ".words.json"), "w"), indent=0)


async def one(ev, sem):
    mp3 = S.line_path(ev)
    if os.path.exists(mp3) and os.path.getsize(mp3) > 1000:
        return
    text = S.speech(ev["text"])[0]
    voice, rate, pitch = S.voice_of(ev["who"])
    async with sem:
        for attempt in range(8):
            try:
                await asyncio.wait_for(speak(text, voice, rate, pitch, mp3), 45)
                return
            except Exception as e:  # noqa: BLE001  (NoAudioReceived / timeouts on the free endpoint)
                if attempt == 3:
                    print("FAILED", ev["who"], repr(text), type(e).__name__, flush=True)
                    return
                await asyncio.sleep(2 + 2 * attempt)


async def run(ids):
    os.makedirs(os.path.join(S.RAW, "tts"), exist_ok=True)
    sem = asyncio.Semaphore(2)
    evs = [e for i in ids for e in S.parse(i) if e["t"] == "line"]
    await asyncio.gather(*(one(e, sem) for e in evs))


if __name__ == "__main__":
    ids = sys.argv[1:] if sys.argv[1:] and sys.argv[1:] != ["all"] else bible.all_ids()
    asyncio.run(run(ids))
    for i in ids:
        evs = S.parse(i)
        sp = sum(probe(S.line_path(e)) for e in evs if e["t"] == "line" and os.path.exists(S.line_path(e)))
        print(i, f"speech {sp:.1f}s", flush=True)
