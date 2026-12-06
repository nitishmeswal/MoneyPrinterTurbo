"""Undo the face pass on shots whose acting is the point (shouting / shocked): Qwen-Edit flattens those to neutral.
Found 2026-11-30 in o08 s005, o09 s006 (Deb's yells went calm), o08 s004 (Dexter's shock), o07 s008 (Arthur's rage).

.venv\\Scripts\\python.exe realdrama\\series\\whatif\\keepacting.py o02 o03 ...   (or: all)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
sys.path.insert(0, os.path.join(HERE, ".."))
import build as B  # noqa: E402

KEYS = ("shouting furiously", "wide-eyed and shocked", "slams", "medium two-shot", "DOAKES", "DEXTERLUMBER", "FURRY", "STORK", "CAPTAIN", "BIGGREEN")   # + Doakes loses his sleeves, the lumberjack his beard   # two-shots: strangers get added (o07 s002, b01 s001)
args = sys.argv[1:]
ids = [f"{w}{n:02d}" for w in "oba" for n in range(1, 11)] if args == ["all"] else args
for ep in ids:
    e = B.Ep(f"whatif.{ep}")
    for s in e.shots():
        if "still" not in s or not any(k in s["still"] for k in KEYS):
            continue
        f = e.still_of(s, raw=True)[:-4] + "_f.png"
        if os.path.exists(f):
            os.remove(f)
            for s2 in e.shots():
                c = e.clip_of(s2)
                if s2.get("reuse", s2["id"]) == s["id"] and os.path.exists(c):
                    os.remove(c)
            print(ep, s["id"], "kept original (acting)")
