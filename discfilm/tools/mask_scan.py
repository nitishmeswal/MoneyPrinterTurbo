"""Before rendering: did prep track the WHOLE actor in every shot?  python discfilm/tools/mask_scan.py <project>

Prints per hero shot the share of the workspace the actor's mask covers (every 10th frame), its minimum, face-crop
frames, and the runs of frames with no mask. Red flags: tiny area (a hand or nothing was tracked - sh001/sh017 on
2026-11-27, Wan then left the old actor in), empty runs in the middle of a shot (tracking lost), faces 0/N.
Empty runs at the very start/end are usually the actor walking in/out: check the source frames.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

d = Path(r"C:\AI\discfilm-raw") / sys.argv[1] / "prep"
for p in sorted(d.iterdir()):
    if not (p / "crop.json").exists():
        continue
    c = json.loads((p / "crop.json").read_text())
    w, h = c["w"], c["h"]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p / "tight.mp4"), "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                         capture_output=True).stdout
    a = (np.frombuffer(raw, np.uint8).reshape(-1, h, w) > 127).mean(axis=(1, 2))
    done = json.loads((p / "done").read_text())
    empty = np.where(a < 0.002)[0]
    runs = [(int(r[0]), int(r[-1])) for r in np.split(empty, np.where(np.diff(empty) != 1)[0] + 1) if len(r)] if len(empty) else []
    flag = ""
    if a.mean() < 0.05:
        flag = "  <-- TINY/NO MASK: wrong thing tracked"
    elif any(0 < r0 and r1 < len(a) - 1 for r0, r1 in runs):
        flag = "  <-- mask lost mid-shot"
    elif done["face_frames"] == 0:
        flag = "  <-- no face found"
    print(f"{p.name} area {a.mean():.3f} (min {a.min():.3f}) faces {done['face_frames']}/{done['frames']} empty {runs}{flag}")
