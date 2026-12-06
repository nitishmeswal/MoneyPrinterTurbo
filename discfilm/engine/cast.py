"""CAST: build the replacement character's reference image for Wan Animate.

    python discfilm/engine/cast.py kai

Qwen-Image-Edit re-poses the canonical show still on a plain backdrop (nothing from the old scene leaks into the
movie), then the figure is centred on a canvas with the movie's aspect so ComfyUI's centre-crop keeps all of it.
"""
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "realdrama" / "engine"))
import comfy  # noqa: E402  (realdrama's headless ComfyUI driver)

from common import RAW  # noqa: E402

CAST = {
    "kai": {
        "src": r"C:\AI\realdrama-raw\powerlevel4-ep01_full\stills\s006_b.png",
        "prompt": ("Show the man from image 1 standing alone, photographed from the waist up so his head and shoulders fill "
                   "the upper half of the picture, facing the camera, arms relaxed at his sides, neutral calm face, in front "
                   "of a plain light grey studio wall with soft even daylight. Same face with light stubble and the small "
                   "scar through his left eyebrow, same thick tall dramatic spiky jet-black hair, same red short-sleeve polo "
                   "shirt and dark red apron."),
    },
    # back-of-head shots (over-the-shoulder): with only a frontal reference Wan turned the head TO the camera (sh007)
    "kai_back": {
        "src": r"C:\AI\realdrama-raw\powerlevel4-ep01_full\stills\s006_b.png",
        "prompt": ("Show the man from image 1 seen from directly behind, standing alone, photographed from the waist up: "
                   "the back of his head with the same thick tall dramatic spiky jet-black hair, the back of his neck and "
                   "shoulders, the same red short-sleeve polo shirt and the dark red apron straps tied across his back, "
                   "in front of a plain light grey studio wall with soft even daylight. Only the back of his head shows."),
    },
}


def build(name, w=960, h=400, seed=7):
    c = CAST[name]
    d = RAW / "cast"
    d.mkdir(parents=True, exist_ok=True)
    raw = d / f"{name}_edit_s{seed}.png"
    if not raw.exists():
        comfy.edit([c["src"]], c["prompt"], str(raw), seed=seed, mp=1.0)
    import cv2
    import numpy as np
    fig = Image.open(raw).convert("RGB")
    s = h / fig.height
    fig = np.asarray(fig.resize((round(fig.width * s), h), Image.LANCZOS))
    pad = max(0, w - fig.shape[1])
    canvas = cv2.copyMakeBorder(fig, 0, 0, pad // 2, pad - pad // 2, cv2.BORDER_REPLICATE)   # extend the wall sideways
    out = d / f"{name}_ref_{w}x{h}.png"
    Image.fromarray(canvas[:, (canvas.shape[1] - w) // 2:][:, :w]).save(out)
    print(out)
    return out


if __name__ == "__main__":
    build(sys.argv[1], seed=int(sys.argv[2]) if len(sys.argv) > 2 else 7)
