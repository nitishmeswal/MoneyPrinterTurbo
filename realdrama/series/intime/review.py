"""Review sheet for chosen shots: candidates side by side, labelled, one row per shot.

.venv\\Scripts\\python.exe realdrama\\series\\intime\\review.py out.jpg e04:s005,s007 e05:s001,s005,s007 ...
"""
import os
import sys

from PIL import Image, ImageDraw

RAW = r"D:\intime-raw\rd"
out, specs = sys.argv[1], sys.argv[2:]
rows = []
for spec in specs:
    ep, ids = spec.split(":")
    for sid in ids.split(","):
        st = os.path.join(RAW, f"intime-{ep}", "stills")
        cands = sorted(f for f in os.listdir(st) if f.startswith(sid + "_") and not f.endswith("_f.png"))
        rows.append((f"{ep} {sid}", [os.path.join(st, f) for f in cands]))
tw, th = 180, 315
cols = max(len(r[1]) for r in rows)
per = 2 if cols <= 3 else 1
sheet = Image.new("RGB", (tw * cols * per, th * ((len(rows) + per - 1) // per)), (20, 20, 20))
d = ImageDraw.Draw(sheet)
for i, (name, files) in enumerate(rows):
    x0, y0 = (i % per) * tw * cols, (i // per) * th
    for j, f in enumerate(files):
        sheet.paste(Image.open(f).convert("RGB").resize((tw, th)), (x0 + j * tw, y0))
        d.text((x0 + j * tw + 4, y0 + 4), f"{name} {os.path.basename(f)[5:6]}", fill=(255, 255, 0))
sheet.save(out, quality=85)
print(out, len(rows), "rows")
