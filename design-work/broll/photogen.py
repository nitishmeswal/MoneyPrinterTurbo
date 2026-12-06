"""Cinematic b-roll stills for the design-work style library, painted on the local GPU with FLUX.1-schnell.

Reuses the loader in panchtantra/engine/imagegen.py (GGUF transformer, 12 GB card). Photos land in
design-work/motion/public/img/<id>.jpg (1080x1920 crops of 896x1600 paints, upscaled with Lanczos).

    D:\\panchtantra-env\\Scripts\\python.exe design-work\\broll\\photogen.py encode
    D:\\panchtantra-env\\Scripts\\python.exe design-work\\broll\\photogen.py paint
    python design-work\\broll\\photogen.py export          # (repo .venv) copy + resize into public/img
"""
from __future__ import annotations

import json
import os
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RAW = os.environ.get("DW_RAW", r"D:\design-work-raw")
OUT = os.path.join(ROOT, "motion", "public", "img")

LOOK = ("Shot on 35mm film, Kodak Portra 400, natural light, shallow depth of field, gentle film grain, true-to-life "
        "colour, editorial photography, tall vertical framing. No text, no letters, no logo, no watermark.")

PHOTOS = {
    "city-rain": "A lone person with a black umbrella crossing a rain-soaked Tokyo side street at night, warm shop lights reflected in wet asphalt",
    "desert-road": "An empty two-lane desert highway running straight to the horizon at golden hour, long shadows, dust in the air",
    "coffee-pour": "Close-up of hot coffee being poured from a gooseneck kettle into a ceramic cup, curls of steam, dark moody cafe light",
    "summit": "A hiker standing on a narrow rocky mountain ridge at dawn, a sea of clouds below, orange sunrise light",
    "runner": "A runner tying her running shoe on an empty red athletics track in early morning mist, low angle",
    "desk": "A laptop, a notebook and a coffee on a wooden desk beside a large window, morning sunlight, plants, calm workspace",
    "wave": "Aerial top-down drone photo of a turquoise ocean wave breaking over dark sand, white foam patterns",
    "forest-fog": "Aerial photo looking down on a dark pine forest with low fog drifting between the trees, cold blue morning",
    "piano": "Close-up of a pianist's hands on piano keys, warm tungsten light from the side, dark background",
    "skater": "A skateboarder silhouetted mid-air against a huge orange sunset sky, concrete skatepark",
    "tower": "Looking straight up at a glass and steel skyscraper at blue hour, geometric reflections, converging lines",
    "fisherman": "Documentary portrait of an old fisherman with a weathered face and grey beard on a wooden boat, soft overcast light",
    "market": "A busy spice market alley in Marrakech, pyramids of red, yellow and orange spices, shafts of sunlight",
    "studio-orange": "Studio product photo of a single perfect orange in the exact centre of the frame on a plain deep blue background, soft shadow",
    "moon": "The full moon centred in a black night sky above a calm sea, silver reflection on the water",
    "eye": "Extreme macro close-up of a human eye, hazel-green iris filling the centre of the frame, catchlight, eyelashes",
    "vinyl": "Top-down photo of a black vinyl record spinning on a turntable, centred, warm side light, the label in the middle is plain red",
    "athlete": "A boxer wrapping his hands in a dim gritty gym, single hard light from above, sweat, intense focus",
}


def job():
    scenes = [dict(job="dw", id=k, prompt=f"{v}. {LOOK}", shape="portrait", seed=zlib.crc32(k.encode()) % 100000)
              for k, v in PHOTOS.items()]
    return {"candidates": 1, "scenes": scenes}


def imagegen():
    os.environ["PANCH_RAW"] = RAW
    sys.path.insert(0, os.path.join(os.path.dirname(ROOT), "panchtantra", "engine"))
    import imagegen as ig
    ig.full_prompt = lambda s: s["prompt"]
    return ig


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd in ("encode", "paint"):
        ig = imagegen()
        j = job()
        (ig.encode if cmd == "encode" else lambda jj: ig.paint(jj, n_cand=1))(j)
    elif cmd == "export":
        from PIL import Image
        os.makedirs(OUT, exist_ok=True)
        n = 0
        for k in PHOTOS:
            p = os.path.join(RAW, "cand", f"dw__{k}__0.png")
            if os.path.exists(p):
                Image.open(p).convert("RGB").resize((1080, 1928), Image.LANCZOS).crop((0, 4, 1080, 1924)).save(os.path.join(OUT, f"{k}.jpg"), quality=93)
                n += 1
        print(f"exported {n}/{len(PHOTOS)} -> {OUT}")
