"""Check the REAL product shots in the RENDERED films (not just the crop boxes): for every film, every 'screen' scene,
grab the frame at 75% of the scene from out/<id>.mp4, cut out the screen card exactly where the film draws it, and put
all films that use the same product screen on one sheet -> review/proofs_<screen>.jpg

    .venv\\Scripts\\python.exe beat-films-flayel\\proof_sheets.py [A01 B03-noir ...]

Why (user 2026-12-02/03): product-use shots must be cut precisely, whole and centred, never sliced mid-word.
review_crops.py checks the boxes on the source; this checks what a viewer actually sees in every film.
"""
import json
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
OUT = HERE / 'out'
PLANS = HERE / 'motion' / 'src' / 'plans'
FF = str(HERE.parent / '.venv' / 'Lib' / 'site-packages' / 'imageio_ffmpeg' / 'binaries' / 'ffmpeg-win-x86_64-v7.1.exe')
TMP = HERE / 'review' / '_proof_tmp'
W = 1080


def frame(mp4, t, dst):
    subprocess.run([FF, '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', str(mp4), '-frames:v', '1', str(dst)], check=True)
    return Image.open(dst).convert('RGB')


def main(only):
    TMP.mkdir(parents=True, exist_ok=True)
    groups = defaultdict(list)
    for pf in sorted(PLANS.glob('*.json')):
        fid = pf.stem
        if only and not any(fid.startswith(o) or fid.endswith('-' + o) for o in only):
            continue
        mp4 = OUT / f'{fid}.mp4'
        if not mp4.exists():
            continue
        p = json.loads(pf.read_text(encoding='utf-8'))
        bt = p['beats']
        for k, b in enumerate(p['blocks']):
            if b['scene'] != 'screen':
                continue
            x = b['x']
            a = bt[b['a']]
            z = bt[b['b']] if b['b'] < len(bt) else p['duration']
            t = a + 0.75 * (z - a)
            keys = x.get('keys') or [[0, x['crop']]]
            aw, ah = keys[0][1][2], keys[0][1][3]
            dw = x.get('w', 940)
            dh = dw * ah / aw
            top = x.get('top', max(300, 860 - dh / 2))
            im = frame(mp4, t, TMP / f'{fid}_{k}.png')
            m = 40                                         # margin: the card is tilted ~1 degree
            card = im.crop((int((W - dw) / 2 - m), int(top - m), int((W + dw) / 2 + m), int(top + dh + m)))
            screen = Path(x['src']).stem
            groups[screen].append((f'{fid} @{t:.1f}s', card))
    for screen, tiles in groups.items():
        tw = 330
        cols = 6
        th = max(int(tw * c.height / c.width) for _, c in tiles) + 18
        rows = (len(tiles) + cols - 1) // cols
        sheet = Image.new('RGB', (tw * cols, th * rows), (30, 30, 30))
        d = ImageDraw.Draw(sheet)
        for i, (label, c) in enumerate(tiles):
            c = c.resize((tw - 6, int((tw - 6) * c.height / c.width)))
            x0, y0 = (i % cols) * tw, (i // cols) * th
            sheet.paste(c, (x0 + 3, y0 + 16))
            d.text((x0 + 4, y0 + 2), label, fill='white')
        dst = HERE / 'review' / f'proofs_{screen}.jpg'
        sheet.save(dst, quality=85)
        print(f'{dst.name}: {len(tiles)} shots')


if __name__ == '__main__':
    main(sys.argv[1:])
