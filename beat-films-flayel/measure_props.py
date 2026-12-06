"""Measure where the dial / screen sits inside each generated cut-out, so code-drawn hands, needles and
screen content land exactly on the real prop. Writes motion/src/propgeo.json (fractions of the cut-out size).

    .venv\\Scripts\\python.exe beat-films-flayel\\measure_props.py
"""
import json
import os

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
PROPS = os.path.join(HERE, "motion", "public", "flayel", "props")


def region(name, seed_xy, tol):
    """connected region of pixels close to the colour at seed_xy (fractions) -> centre, radius, bbox (fractions)"""
    im = np.asarray(Image.open(os.path.join(PROPS, name + ".png")).convert("RGBA")).astype(float)
    h, w = im.shape[:2]
    sx, sy = int(seed_xy[0] * w), int(seed_xy[1] * h)
    ref = im[sy - 3:sy + 4, sx - 3:sx + 4, :3].reshape(-1, 3).mean(0)
    near = (np.abs(im[..., :3] - ref).max(-1) < tol) & (im[..., 3] > 200)
    near = ndimage.binary_closing(near, iterations=6)
    lab, _ = ndimage.label(near)
    m = lab == lab[sy, sx]
    m = ndimage.binary_fill_holes(m)
    ys, xs = np.nonzero(m)
    cx, cy = xs.mean() / w, ys.mean() / h
    r = np.sqrt(m.sum() / np.pi) / w
    return dict(w=w, h=h, cx=round(cx, 4), cy=round(cy, 4), r=round(r, 4),
                box=[round(xs.min() / w, 4), round(ys.min() / h, 4), round(xs.max() / w, 4), round(ys.max() / h, 4)])


GEO = {
    "clock": ((0.5, 0.62), 40),       # cream dial (below centre: no hands any more)
    "stopwatch": ((0.5, 0.72), 14),   # white dial (tight: the chrome case is near-white too)
    "speedo": ((0.5, 0.62), 35),      # black dial
    "phone": ((0.5, 0.5), 6),         # black screen (tight: the bezel is black too)
    "crt": ((0.45, 0.42), 30),        # grey glass
}

if __name__ == "__main__":
    out = {n: region(n, s, t) for n, (s, t) in GEO.items()}
    # the phone screen has a reflection gradient the colour match stops at: its glass is set by hand inside the bezel
    out["phone"]["box"] = [0.055, 0.028, 0.945, 0.972]
    for n, g in out.items():
        print(n, g)
    with open(os.path.join(HERE, "motion", "src", "propgeo.json"), "w") as f:
        json.dump(out, f, indent=1)
