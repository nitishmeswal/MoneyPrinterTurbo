"""Stage 2: narration first. One file per beat + word timings; the durations are the film's master clock.

.venv\\Scripts\\python.exe voxstyle\\engine\\vo.py <film_dir> [beat ids to redo]
Writes audio/vo/beat_NN.mp3, audio/vo/beat_NN.words.json and audio/vo_durations.json.
"""
import asyncio
import json
import os
import subprocess
import sys
import time

import edge_tts


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip()
    return float(out)


async def speak(text, voice, rate, mp3, words_json):
    comm = edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary")
    words = []
    with open(mp3, "wb") as f:
        async for ch in comm.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append({"w": ch["text"], "t0": ch["offset"] / 1e7, "t1": (ch["offset"] + ch["duration"]) / 1e7})
    json.dump(words, open(words_json, "w"), indent=1)


def main():
    film = sys.argv[1]
    only = {int(x) for x in sys.argv[2:]}
    s = json.load(open(os.path.join(film, "script.json"), encoding="utf-8"))
    voice, rate = s.get("voice", "en-US-AndrewMultilingualNeural"), s.get("rate", "-4%")
    d = os.path.join(film, "audio", "vo")
    os.makedirs(d, exist_ok=True)
    beats = []
    for b in s["beats"]:
        mp3 = os.path.join(d, f"beat_{b['id']:02d}.mp3")
        wj = mp3.replace(".mp3", ".words.json")
        if not os.path.exists(mp3) or os.path.getsize(mp3) < 1000 or b["id"] in only:
            for attempt in range(8):            # edge-tts's free endpoint drops requests at random (NoAudioReceived)
                try:                            # ...or hangs forever on a dead stream: time it out and retry
                    asyncio.run(asyncio.wait_for(speak(b["narration"], voice, rate, mp3, wj), 45))
                    break
                except (edge_tts.exceptions.NoAudioReceived, asyncio.TimeoutError, TimeoutError):
                    if attempt == 7:
                        raise
                    time.sleep(2 + 2 * attempt)
        dur = probe(mp3)
        beats.append({"id": b["id"], "file": mp3, "duration": round(dur, 3)})
        print(f"beat {b['id']:2d}  {dur:5.2f}s  {b['narration'][:60]}")
    total = sum(x["duration"] for x in beats)
    json.dump({"beats": beats, "total": round(total, 2)}, open(os.path.join(film, "audio", "vo_durations.json"), "w"), indent=1)
    print(f"total VO {total:.1f}s")


if __name__ == "__main__":
    main()
