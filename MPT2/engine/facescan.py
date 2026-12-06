"""Face-morph review sheets: for every final, frames at 50% / 80% / 100% (faces grow mid-line, so the start frame is
not enough). 4 shots per row, numbered, so a reviewer can list the shots that grew windshield eyes or mouths.

    .venv\\Scripts\\python.exe MPT2\\engine\\facescan.py turbotoli          -> C:\\AI\\mpt2-raw\\turbotoli\\facescan_NN.jpg
"""
import os
import sys

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R  # noqa: E402

FR = (0.5, 0.8, 1.0)
TW, TH = 150, 273
PER_ROW, ROWS = 4, 4


def grab(path):
    rd = imageio_ffmpeg.read_frames(path)
    meta = next(rd)
    w, h = meta["size"]
    fr = [f for f in rd]
    out = []
    for f in FR:
        b = fr[min(len(fr) - 1, int(f * (len(fr) - 1)))]
        out.append(Image.frombuffer("RGB", (w, h), b, "raw", "RGB", 0, 1).resize((TW, TH)))
    return out


def main(show, which="final"):
    m = R.load_show(show)
    sh = [sid for sid, _ in R.shots(m, sorted(m.PARTS))]
    sh = [s for s in sh if os.path.exists(R.pdir(show, which, f"{s}.mp4"))]
    per = PER_ROW * ROWS
    for page in range(0, len(sh), per):
        ids = sh[page:page + per]
        cell_w = TW * len(FR) + 10
        sheet = Image.new("RGB", (cell_w * PER_ROW, (TH + 20) * ((len(ids) + PER_ROW - 1) // PER_ROW)), "white")
        d = ImageDraw.Draw(sheet)
        for i, sid in enumerate(ids):
            x, y = (i % PER_ROW) * cell_w, (i // PER_ROW) * (TH + 20)
            for j, im in enumerate(grab(R.pdir(show, which, f"{sid}.mp4"))):
                sheet.paste(im, (x + j * TW, y + 20))
            d.text((x + 4, y + 4), sid, fill="black")
        p = R.pdir(show, f"facescan_{page // per + 1:02d}.jpg")
        sheet.save(p, quality=86)
        print(p, ids[0], "..", ids[-1])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "turbotoli", sys.argv[2] if len(sys.argv) > 2 else "final")
