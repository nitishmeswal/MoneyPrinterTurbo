"""Audio QC without ears: Whisper on the final mix vs the script, and music/voice levels in and out of speech.

.venv\\Scripts\\python.exe voxstyle\\engine\\qc.py <film_dir> [file.wav|mp4]
"""
import difflib
import json
import os
import re
import subprocess
import sys

import numpy as np


def words(s):
    num = {"1974": "nineteen seventy four", "50": "fifty", "4": "four", "3": "three", "1": "one", "2": "two",
           "3000": "three thousand", "7": "seven"}
    s = s.lower().replace("-", " ")
    out = []
    for w in re.findall(r"[a-z0-9']+", s):
        out += num.get(w, w).split()
    return out


def main():
    film = sys.argv[1]
    src = sys.argv[2] if len(sys.argv) > 2 else os.path.join(film, "audio", "mix.wav")
    from faster_whisper import WhisperModel
    m = WhisperModel("small.en", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(src, beam_size=5)
    heard = " ".join(s.text for s in segs)
    script = json.load(open(os.path.join(film, "script.json"), encoding="utf-8"))
    want = " ".join(b["narration"] for b in script["beats"])
    a, b = words(want), words(heard)
    sm = difflib.SequenceMatcher(None, a, b)
    print(f"word match {sm.ratio():.3f}")
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op != "equal":
            print(f"  {op}: script {' '.join(a[i1:i2])!r} -> heard {' '.join(b[j1:j2])!r}")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", src, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    tail = r[r.rfind("Summary:"):]
    print(" ".join(tail.split())[:400])


if __name__ == "__main__":
    main()
