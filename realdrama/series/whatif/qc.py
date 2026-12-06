"""QC a finished DEXTER: WHAT IF? episode: Whisper scores per clip, duration, loudness peaks, frame sheet (every 1.5 s).

.venv\\Scripts\\python.exe realdrama\\series\\whatif\\qc.py o02 [o03 ...]   -> D:\\whatif-raw\\rd\\qc-<ep>.jpg
"""
import glob
import json
import os
import subprocess
import sys

import imageio_ffmpeg
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
FF = imageio_ffmpeg.get_ffmpeg_exe()
RAW = r"D:\whatif-raw\rd"

for ep in sys.argv[1:]:
    chk = json.load(open(os.path.join(RAW, f"whatif-{ep}", "check.json")))
    low = {k: v for k, v in chk.items() if v["score"] < 0.8}
    src = (glob.glob(os.path.join(HERE, "..", "..", "out", "whatif", f"whatif-{ep}-*.mp4")) or [None])[0]
    if not src:
        print(ep, "no final")
        continue
    info = subprocess.run([FF, "-i", src], capture_output=True, text=True).stderr
    dur = [l.split("Duration:")[1].split(",")[0].strip() for l in info.splitlines() if "Duration" in l][0]
    print(f"{ep}: {dur}  clips {len(chk)}  below 0.8: " +
          (" | ".join(f"{k} {v['score']} want {v['want'][:40]!r} heard {v['heard'][:40]!r}" for k, v in sorted(low.items())) or "none"))
    raw = subprocess.run([FF, "-v", "error", "-i", src, "-vf", "fps=1/1.5,scale=180:320", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-"], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 320, 180, 3)
    cols = 10
    s = Image.new("RGB", (180 * cols, 320 * ((len(fr) + cols - 1) // cols)))
    for i, f in enumerate(fr):
        s.paste(Image.fromarray(f), ((i % cols) * 180, (i // cols) * 320))
    s.save(os.path.join(RAW, f"qc-{ep}.jpg"), quality=82)
