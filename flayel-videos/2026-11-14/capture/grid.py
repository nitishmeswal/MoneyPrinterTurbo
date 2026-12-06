"""Stills with a page-pixel grid (every 100 px of the 1440 x 900 page), for choosing crop rectangles.

    python grid.py out.png app-overview app-brain ...   (names in motion/public/shots, 2x pngs)
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

SHOTS = Path(__file__).resolve().parent.parent / "motion" / "public" / "shots"
out, names = sys.argv[1], sys.argv[2:]
TW = 960
tiles = []
for n in names:
    p = SHOTS / f"{n}.png"
    im = Image.open(p).convert("RGB").resize((TW, int(TW * 900 / 1440)))
    d = ImageDraw.Draw(im)
    k = TW / 1440
    for x in range(0, 1441, 100):
        d.line([(x * k, 0), (x * k, im.height)], fill=(255, 0, 0) if x % 500 == 0 else (255, 140, 140), width=1)
        d.text((x * k + 2, 2), str(x), fill=(200, 0, 0))
    for y in range(0, 901, 100):
        d.line([(0, y * k), (TW, y * k)], fill=(255, 0, 0) if y % 500 == 0 else (255, 140, 140), width=1)
        d.text((2, y * k + 2), str(y), fill=(200, 0, 0))
    d.rectangle((TW - 230, im.height - 18, TW, im.height), fill="black")
    d.text((TW - 226, im.height - 15), n, fill="white")
    tiles.append(im)
cols = 2
rows = (len(tiles) + 1) // 2
sheet = Image.new("RGB", (TW * cols, tiles[0].height * rows), "white")
for i, im in enumerate(tiles):
    sheet.paste(im, ((i % cols) * TW, (i // cols) * im.height))
sheet.save(out)
print(out)
