"""Reroll every still that shows given cast tokens (after a character redesign), across episodes.

.venv\\Scripts\\python.exe realdrama\\series\\intime\\redo.py RETBABA            all episodes
.venv\\Scripts\\python.exe realdrama\\series\\intime\\redo.py RETBABA e04 e05    some
Drops the old candidates + picks of those shots, repaints a/b (build.py stills) and prints the shot ids.
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
PY = os.path.join(ROOT, ".venv", "Scripts", "python.exe")
BUILD = os.path.join(ROOT, "realdrama", "engine", "build.py")
sys.path[:0] = [os.path.join(ROOT, "realdrama", "engine"), os.path.join(ROOT, "realdrama", "series")]
import build as B  # noqa: E402

single = "--single" in sys.argv                    # only shots where that token is the one character in frame
toks = [a for a in sys.argv[1:] if not re.fullmatch(r"e\d\d", a) and not a.startswith("--")]
eps = [a for a in sys.argv[1:] if re.fullmatch(r"e\d\d", a)] or [f"e{n:02d}" for n in range(1, 11)]
for e in eps:
    ep = B.Ep(f"intime.{e}")
    hit = [s["id"] for s in ep.shots() if s.get("still") and any(re.search(rf"\b{t}\b", s["still"]) for t in toks)
           and (not single or len(s.get("clocks", [])) == 1)]
    if not hit:
        continue
    for sid in hit:
        for f in os.listdir(ep.stills):
            if f.startswith(sid + "_"):
                os.remove(os.path.join(ep.stills, f))
        ep.state["pick"].pop(sid, None)
    ep.save()
    subprocess.run([PY, BUILD, f"intime.{e}", "stills", *hit], cwd=ROOT, capture_output=True)
    print(e, " ".join(hit), flush=True)
