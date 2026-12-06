"""Contact sheet: python sheet.py out.png img1 img2 ... (labels = file stems)."""
import os
import sys

from PIL import Image, ImageDraw

def sheet(out, paths, cell=256, cols=None):
    cols = cols or min(len(paths), 6)
    rows = (len(paths) + cols - 1) // cols
    canvas = Image.new("RGB", (cols * cell, rows * (cell + 22)), (40, 44, 40))
    d = ImageDraw.Draw(canvas)
    for i, p in enumerate(paths):
        im = Image.open(p).convert("RGBA")
        # checkerboard behind transparent cutouts so leftover background is visible in review
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        cd = ImageDraw.Draw(bg)
        step = max(8, im.width // 32)
        for yy in range(0, im.height, step):
            for xx in range((yy // step) % 2 * step, im.width, step * 2):
                cd.rectangle([xx, yy, xx + step - 1, yy + step - 1], fill=(222, 226, 232, 255))
        bg.alpha_composite(im)
        im = bg.convert("RGB")
        im.thumbnail((cell, cell))
        x, y = (i % cols) * cell, (i // cols) * (cell + 22)
        canvas.paste(im, (x + (cell - im.width) // 2, y))
        d.text((x + 6, y + cell + 4), os.path.splitext(os.path.basename(p))[0][:34], fill=(230, 230, 220))
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    canvas.save(out)
    return out

if __name__ == "__main__":
    print(sheet(sys.argv[1], sys.argv[2:]))
