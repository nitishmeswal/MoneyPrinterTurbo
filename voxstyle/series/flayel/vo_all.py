"""Narrate every episode (one at a time) and flag beats edge-tts cut short (spoken words < script words).

.venv\\Scripts\\python.exe voxstyle\\series\\flayel\\vo_all.py [e01 p02 ...]
"""
import glob
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
PY = os.path.join(ROOT, ".venv", "Scripts", "python.exe")
VO = os.path.join(ROOT, "voxstyle", "engine", "vo.py")


def check(d):
    s = json.load(open(os.path.join(d, "script.json"), encoding="utf-8"))
    bad = []
    for b in s["beats"]:
        wj = os.path.join(d, "audio", "vo", f"beat_{b['id']:02d}.words.json")
        # count words the way edge-tts does: hyphenated words ("almost-rights") are ONE boundary, not two
        want = len(re.findall(r"[A-Za-z0-9'][A-Za-z0-9'-]*", b["narration"]))
        got = len(json.load(open(wj))) if os.path.exists(wj) else 0
        if got < want * 0.85:
            bad.append(b["id"])
    return bad


def main():
    names = sys.argv[1:]
    eps = sorted(glob.glob(os.path.join(HERE, "eps", "[epvw]*")))
    if names:
        eps = [e for e in eps if os.path.basename(e)[:3] in names]
    for d in eps:
        for attempt in range(3):
            redo = check(d) if attempt else []
            r = subprocess.run([PY, VO, d, *map(str, redo)], capture_output=True, text=True)
            bad = check(d) if r.returncode == 0 else ["error"]
            if not bad:
                break
        tail = (r.stdout.strip().splitlines() or ["?"])[-1]
        print(f"{os.path.basename(d)}: {tail}" + (f"  SHORT/FAILED beats {bad}" if bad else ""), flush=True)


if __name__ == "__main__":
    main()
