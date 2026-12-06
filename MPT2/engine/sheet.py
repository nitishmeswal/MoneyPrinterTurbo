"""Side-by-side frame sheet: rows = videos, columns = frames at fixed fractions. python sheet.py out.jpg a.mp4 b.mp4 ..."""
import sys

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw


def grab(path, fracs):
    rd = imageio_ffmpeg.read_frames(path)
    meta = next(rd)
    w, h = meta["size"]
    fr = [np.frombuffer(f, np.uint8).reshape(h, w, 3) for f in rd]
    return [Image.fromarray(fr[min(len(fr) - 1, int(f * (len(fr) - 1)))]) for f in fracs]


def main(out, *vids, fracs=(0.0, 0.33, 0.66, 1.0), tw=230):
    rows = [grab(v, fracs) for v in vids]
    th = int(rows[0][0].height * tw / rows[0][0].width)
    sheet = Image.new("RGB", (tw * len(fracs), (th + 20) * len(rows)), "white")
    d = ImageDraw.Draw(sheet)
    for r, (v, ims) in enumerate(zip(vids, rows)):
        for c, im in enumerate(ims):
            sheet.paste(im.resize((tw, th)), (c * tw, r * (th + 20) + 20))
        d.text((4, r * (th + 20) + 4), v.split("\\")[-1], fill="black")
    sheet.save(out, quality=90)


if __name__ == "__main__":
    main(sys.argv[1], *sys.argv[2:])
