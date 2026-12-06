"""Review sheet from finished films: N evenly spaced frames per film, one row each.

    python filmsheet.py out.png 04-voice 05-cards ... --n 8
"""
import argparse
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
FF = HERE.parents[2] / ".venv" / "Lib" / "site-packages" / "imageio_ffmpeg" / "binaries" / "ffmpeg-win-x86_64-v7.1.exe"

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("films", nargs="+")
ap.add_argument("--n", type=int, default=8)
ap.add_argument("--w", type=int, default=320)
a = ap.parse_args()
rows = []
for f in a.films:
    mp4 = next(OUT.glob(f"flayel-{f}*.mp4"))
    dur = float(subprocess.run([str(FF), "-i", str(mp4)], capture_output=True, text=True).stderr.split("Duration: ")[1].split(",")[0].split(":")[-1]) + 60 * int(subprocess.run([str(FF), "-i", str(mp4)], capture_output=True, text=True).stderr.split("Duration: ")[1].split(",")[0].split(":")[1])
    ims = []
    for i in range(a.n):
        t = dur * (i + 0.5) / a.n
        tmp = HERE / "_f.png"
        subprocess.run([str(FF), "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(mp4), "-frames:v", "1", "-vf", f"scale={a.w}:-1", str(tmp)], check=True)
        im = Image.open(tmp).convert("RGB")
        ImageDraw.Draw(im).text((4, a.w * 9 // 16 - 14), f"{f} {t:.1f}s", fill=(255, 80, 80))
        ims.append(im)
    rows.append(ims)
h = rows[0][0].height
sheet = Image.new("RGB", (a.w * a.n, h * len(rows)), "white")
for r, ims in enumerate(rows):
    for c, im in enumerate(ims):
        sheet.paste(im, (c * a.w, r * h))
sheet.save(a.out)
print(a.out)
