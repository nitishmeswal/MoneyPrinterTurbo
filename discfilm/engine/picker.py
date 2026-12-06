"""First frame of every shot with a 10% grid, so the hero can be marked as a point: picker.py <name>"""
import sys

from PIL import Image, ImageDraw, ImageFont

from common import load_manifest, proj_dir, read_frames

name = sys.argv[1]
m = load_manifest(name)
W, H = 480, 200
want = {s["f0"]: s["id"] for s in m["shots"]}
thumbs = {}
for i, f in enumerate(read_frames(proj_dir(name) / "source.mp4", W, H)):
    if i in want:
        thumbs[want[i]] = Image.fromarray(f)
font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 16)
small = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 10)
cols, shots = 4, m["shots"]
sheet = Image.new("RGB", (cols * W, (len(shots) + cols - 1) // cols * H))
d = ImageDraw.Draw(sheet)
for i, s in enumerate(shots):
    x, y = i % cols * W, i // cols * H
    sheet.paste(thumbs[s["id"]], (x, y))
    for k in range(1, 10):
        d.line([x + k * W // 10, y, x + k * W // 10, y + H], fill=(0, 255, 255), width=1)
        d.line([x, y + k * H // 10, x + W, y + k * H // 10], fill=(0, 255, 255), width=1)
        d.text((x + k * W // 10 + 2, y + H - 12), str(k), fill="yellow", font=small)
        d.text((x + 2, y + k * H // 10 + 1), str(k), fill="yellow", font=small)
    d.rectangle([x, y, x + 60, y + 18], fill="black")
    d.text((x + 3, y + 1), s["id"], fill="yellow", font=font)
out = proj_dir(name) / "picker.jpg"
sheet.save(out, quality=90)
print(out)
