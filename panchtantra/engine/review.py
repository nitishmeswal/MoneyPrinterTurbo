"""Review sheets: both candidates of every scene of a story side by side, labelled, for a human (or Claude) pass.

  python panchtantra/engine/review.py s01 [s02 ...]   -> D:/panchtantra-raw/review/<id>.jpg
Short stories: 2 rows (candidate 0 on top, 1 below) x 7 scenes.  Long tellings: split into sheets of 7 scenes.
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

RAW = os.environ.get("PANCH_RAW", r"D:\panchtantra-raw")
CAND = os.path.join(RAW, "cand")
OUT = os.path.join(RAW, "review")
os.makedirs(OUT, exist_ok=True)
F = ImageFont.truetype(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "fonts", "Baloo2.ttf"), 26)


def sheet(sid):
    scenes = sorted({f.split("__")[1] for f in os.listdir(CAND) if f.startswith(sid + "__")})
    if not scenes:
        return []
    first = Image.open(os.path.join(CAND, f"{sid}__{scenes[0]}__0.png"))
    portrait = first.height > first.width
    tw, th = (300, 536) if portrait else (520, 292)
    per = 7 if portrait else 4
    outs = []
    for part in range(0, len(scenes), per):
        chunk = scenes[part:part + per]
        im = Image.new("RGB", (tw * len(chunk), (th + 34) * 2), (30, 26, 24))
        d = ImageDraw.Draw(im)
        for i, sc in enumerate(chunk):
            for k in range(2):
                p = os.path.join(CAND, f"{sid}__{sc}__{k}.png")
                y = k * (th + 34)
                if os.path.exists(p):
                    im.paste(Image.open(p).convert("RGB").resize((tw, th), Image.LANCZOS), (i * tw, y + 34))
                d.text((i * tw + 8, y + 2), f"{sc}  #{k}", font=F, fill=(255, 220, 120))
            d.line([(i * tw, 0), (i * tw, im.height)], fill=(0, 0, 0), width=3)
        path = os.path.join(OUT, f"{sid}{'' if part == 0 else '-' + str(part // per + 1)}.jpg")
        im.save(path, quality=88)
        outs.append(path)
    return outs


if __name__ == "__main__":
    for sid in sys.argv[1:]:
        for p in sheet(sid):
            print(p)
