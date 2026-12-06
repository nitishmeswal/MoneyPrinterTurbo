"""Lift subjects out of episode stills / props into RGBA cutouts (rembg BiRefNet, CPU).

C:\\AI\\vox-env\\Scripts\\python.exe voxstyle\\engine\\cutout.py <film_dir> [names...]
Reads CUTS below; writes <film>/frames/cut/<name>.png (colour RGBA, trimmed to the subject).
"""
import json
import os
import sys

import numpy as np
from PIL import Image
from rembg import new_session, remove

RAW = r"C:\AI\realdrama-raw\powerlevel4-ep02"

# name: (source, crop box as fractions x0,y0,x1,y1)   source = ep02 shot id or props/<file>
CUTS = {
    "hiro": ("s022", (0.30, 0.0, 0.88, 1.0)),
    "kai_tux": ("s013", (0.30, 0.0, 0.75, 1.0)),
    "doris": ("s005", (0.36, 0.05, 0.78, 1.0)),
    "jade": ("s034", (0.45, 0.0, 0.86, 1.0)),
    "jade_close": ("s014", (0.22, 0.0, 0.82, 1.0)),
    "umbrella": ("s025", (0.26, 0.0, 0.92, 1.0)),
    "kai_polo": ("s056", (0.20, 0.0, 0.72, 1.0)),
    "pham": ("s077", (0.22, 0.0, 0.98, 1.0)),
    "dragon": ("props/dragon_11.png", (0, 0, 1, 1)),
    "microwave": ("props/microwave_11.png", (0, 0, 1, 1)),
    "fish": ("props/fish_11.png", (0, 0, 1, 1)),
}


def source(film, src):
    if src.startswith("props/"):
        return os.path.join(film, "frames", src)
    pick = json.load(open(os.path.join(RAW, "state.json")))["pick"].get(src, "a")
    f = os.path.join(RAW, "stills", f"{src}_{pick}_f.png")
    return f if os.path.exists(f) else os.path.join(RAW, "stills", f"{src}_{pick}.png")


def main():
    film = sys.argv[1]
    names = sys.argv[2:] or list(CUTS)
    out = os.path.join(film, "frames", "cut")
    os.makedirs(out, exist_ok=True)
    sess = new_session("birefnet-general")
    for n in names:
        src, (x0, y0, x1, y1) = CUTS[n]
        im = Image.open(source(film, src)).convert("RGB")
        W, H = im.size
        im = im.crop((int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)))
        rgba = remove(im, session=sess, post_process_mask=True)
        a = np.array(rgba)[..., 3]
        a[a < 24] = 0
        rgba.putalpha(Image.fromarray(a))
        bb = rgba.getbbox()
        rgba.crop(bb).save(os.path.join(out, f"{n}.png"))
        print("cut", n, rgba.crop(bb).size, flush=True)


if __name__ == "__main__":
    main()
