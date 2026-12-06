"""After matte.py: does the new character's cut-out cover him?  python discfilm/tools/matte_scan.py <project>

Ratio = cut-out area / old actor's (tight) area, per shot (every 5th frame). Around 0.6-1.3 is normal (the new
character may be slimmer or have taller hair). Far below (sh019 2026-11-27: only the hair tips, 0.0x) means the
matte grabbed the wrong thing and the composite will show the clean-plate guess instead of the character.
matte.py's own "frames with character N/N" only checks that SOME pixel is set, so it misses this.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

d = Path(r"C:\AI\discfilm-raw") / sys.argv[1] / "prep"


def load(p, w, h):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-vf", "select=not(mod(n\\,5))", "-vsync", "0",
                          "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32) / 255


for p in sorted(d.iterdir()):
    if not (p / "kai_alpha.mp4").exists():
        continue
    c = json.loads((p / "crop.json").read_text())
    a, t = load(p / "kai_alpha.mp4", c["w"], c["h"]), load(p / "tight.mp4", c["w"], c["h"])
    n = min(len(a), len(t))
    ok = t[:n].mean((1, 2)) > 0.01
    r = a[:n][ok].sum((1, 2)) / np.maximum(t[:n][ok].sum((1, 2)), 1)
    flag = "  <-- MATTE FAILED" if len(r) and np.median(r) < 0.35 else ("  <-- weak in places" if len(r) and r.min() < 0.2 else "")
    print(f"{p.name} cutout/actor median {np.median(r) if len(r) else 0:.2f} min {r.min() if len(r) else 0:.2f}{flag}")
