"""Fine grid for pixel-accurate crops of real product shots (user, 2026-12-02: "for accurate shots make finer, smaller grids").

    .venv\\Scripts\\python.exe beat-films-flayel\\finegrid.py <out.png> <src>@<t> x0 y0 x1 y1 [<src>@<t> x0 y0 x1 y1 ...]

src = rec/<name>.mp4 (1440x900, t = video seconds) or shots/<name>.png (2880x1800, t ignored). Renders ONLY the region
x0..x1, y0..y1 at native resolution (2x upscale if small) with a line every 25 px (labelled every 100), so a crop edge
can be placed between two lines of text, not through them.
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
PUB = HERE / 'motion' / 'public' / 'flayel'
FF = str(HERE.parent / '.venv' / 'Lib' / 'site-packages' / 'imageio_ffmpeg' / 'binaries' / 'ffmpeg-win-x86_64-v7.1.exe')


def frame(src, t):
    if not src.endswith('.mp4'):
        return Image.open(PUB / src).convert('RGB')
    tmp = HERE / 'review' / f'_fg_{Path(src).stem}_{t}.png'
    subprocess.run([FF, '-v', 'error', '-y', '-ss', str(t), '-i', str(PUB / src), '-frames:v', '1', str(tmp)], check=True)
    im = Image.open(tmp).convert('RGB')
    tmp.unlink()
    return im


def panel(src_t, x0, y0, x1, y1):
    src, t = (src_t.split('@') + ['0'])[:2]
    im = frame(src, float(t)).crop((x0, y0, x1, y1))
    k = 2 if (x1 - x0) < 900 else 1
    im = im.resize((im.width * k, im.height * k), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    for gx in range((x0 // 25) * 25, x1 + 1, 25):
        X = (gx - x0) * k
        major = gx % 100 == 0
        d.line([(X, 0), (X, im.height)], fill=(230, 0, 0) if major else (255, 160, 160), width=1)
        if major:
            d.text((X + 2, 2), str(gx), fill=(200, 0, 0))
    for gy in range((y0 // 25) * 25, y1 + 1, 25):
        Y = (gy - y0) * k
        major = gy % 100 == 0
        d.line([(0, Y), (im.width, Y)], fill=(230, 0, 0) if major else (255, 160, 160), width=1)
        if major:
            d.text((2, Y + 2), str(gy), fill=(200, 0, 0))
    d.text((6, im.height - 14), f'{src_t} [{x0},{y0} - {x1},{y1}]', fill=(0, 0, 200))
    return im


if __name__ == '__main__':
    out, rest = sys.argv[1], sys.argv[2:]
    panels = [panel(rest[i], *map(int, rest[i + 1:i + 5])) for i in range(0, len(rest), 5)]
    W = max(p.width for p in panels)
    sheet = Image.new('RGB', (W, sum(p.height + 8 for p in panels)), 'white')
    y = 0
    for p in panels:
        sheet.paste(p, (0, y))
        y += p.height + 8
    sheet.save(out)
    print(out)
