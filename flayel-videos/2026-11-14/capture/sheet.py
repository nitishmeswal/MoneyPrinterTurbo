"""Contact sheet of recorded takes: N evenly spaced frames per take, labelled with their time.

    python sheet.py out.png app-crown app-brain --n 6
"""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REC = HERE.parent / "motion" / "public" / "rec"
FF = HERE.parents[2] / ".venv" / "Lib" / "site-packages" / "imageio_ffmpeg" / "binaries" / "ffmpeg-win-x86_64-v7.1.exe"


def frame(mp4: Path, t: float, w: int) -> Image.Image:
    tmp = HERE / "_frame.png"
    subprocess.run([str(FF), "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(mp4), "-frames:v", "1", "-vf", f"scale={w}:-1", str(tmp)], check=True)
    im = Image.open(tmp).convert("RGB")
    tmp.unlink()
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("takes", nargs="+")
    ap.add_argument("--n", type=int, default=6)
    ap.add_argument("--w", type=int, default=480)
    a = ap.parse_args()
    rows = []
    for take in a.takes:
        meta = json.loads((REC / f"{take}.json").read_text())
        dur = max(0.5, meta["seconds"])
        ts = [dur * (i + 0.5) / a.n for i in range(a.n)]
        ims = []
        for t in ts:
            im = frame(REC / f"{take}.mp4", t, a.w)
            d = ImageDraw.Draw(im)
            d.rectangle((0, 0, 170, 18), fill="black")
            d.text((4, 3), f"{take} {t:.1f}s", fill="white")
            ims.append(im)
        rows.append(ims)
    h = rows[0][0].height
    sheet = Image.new("RGB", (a.w * a.n, h * len(rows)), "white")
    for r, ims in enumerate(rows):
        for c, im in enumerate(ims):
            sheet.paste(im, (c * a.w, r * h))
    sheet.save(a.out)
    print(a.out)


if __name__ == "__main__":
    main()
