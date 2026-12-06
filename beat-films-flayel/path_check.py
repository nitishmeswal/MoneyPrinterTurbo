"""Check EVERY frame of every real product shot, not just its first and last box (user 2026-12-03: "complete the final QC
... what about the correct cutting out of product use snapshots?").

For each screen scene in motion/src/plans/*.json this recomputes the box the film draws at each moment (the same key
interpolation + INOUT easing as flayel.tsx `screen`, the first key's aspect, `until` freeze), at the scene's REAL length,
grabs the source frame at that video time, and scores the box edges with cropsnap.edge_ink (ink on the edge + text
lines that continue across it). It found what the start/end check missed: pans whose middle boxes slice columns
(week, dashboard), recordings that scroll before a long scene ends (overview), panels that fill in late (voice).

    .venv\\Scripts\\python.exe beat-films-flayel\\path_check.py [proof-src-substring ...]   -> review/path_check.jpg + list
"""
import json
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from cropsnap import edge_ink, ink  # noqa: E402

PUB = HERE / 'motion' / 'public' / 'flayel'
PLANS = HERE / 'motion' / 'src' / 'plans'
FF = str(HERE.parent / '.venv' / 'Lib' / 'site-packages' / 'imageio_ffmpeg' / 'binaries' / 'ffmpeg-win-x86_64-v7.1.exe')
TMP = HERE / 'review' / '_path_tmp'
LIMIT = 0.02          # edge score above this = an edge cuts content
STEP = 0.15


def bezier(x1, y1, x2, y2):
    def f(x):
        lo, hi = 0.0, 1.0
        for _ in range(40):                                    # solve bx(u) = x
            u = (lo + hi) / 2
            bx = 3 * (1 - u) ** 2 * u * x1 + 3 * (1 - u) * u ** 2 * x2 + u ** 3
            lo, hi = (u, hi) if bx < x else (lo, u)
        u = (lo + hi) / 2
        return 3 * (1 - u) ** 2 * u * y1 + 3 * (1 - u) * u ** 2 * y2 + u ** 3
    return f


INOUT = bezier(0.65, 0, 0.35, 1)


def box_at(keys, lt):
    ki = 0
    while ki < len(keys) - 2 and keys[ki + 1][0] <= lt:
        ki += 1
    (ka, A), (kb, B) = keys[ki][:2], keys[min(ki + 1, len(keys) - 1)][:2]
    pk = INOUT(min(1, max(0, (lt - ka) / (kb - ka)))) if kb > ka else 1
    ah = keys[0][1][3] / keys[0][1][2]
    cw = A[2] + (B[2] - A[2]) * pk
    return [A[0] + (B[0] - A[0]) * pk, A[1] + (B[1] - A[1]) * pk, cw, cw * ah]


_cache = {}
_dur = {}


def vdur(src):
    if src not in _dur:
        import re
        err = subprocess.run([FF, '-i', str(PUB / src)], capture_output=True, text=True).stderr
        h, mi, s = re.search(r'Duration: (\d+):(\d+):([\d.]+)', err).groups()
        _dur[src] = int(h) * 3600 + int(mi) * 60 + float(s)
    return _dur[src]


def ink_at(src, vt):
    if src.endswith('.mp4'):
        vt = min(vt, vdur(src) - 0.1)                          # past the end the video holds its last frame
    key = (src, round(vt, 1) if src.endswith('.mp4') else 0)
    if key not in _cache:
        if src.endswith('.mp4'):
            f = TMP / f"{Path(src).stem}_{key[1]:.1f}.png"
            if not f.exists():
                subprocess.run([FF, '-v', 'error', '-y', '-ss', f'{key[1]:.2f}', '-i', str(PUB / src), '-frames:v', '1', str(f)], check=True)
            im = Image.open(f).convert('RGB')
        else:
            im = Image.open(PUB / src).convert('RGB')
        _cache[key] = (im, ink(im))
    return _cache[key]


def main(only):
    TMP.mkdir(parents=True, exist_ok=True)
    scenes = defaultdict(set)                                  # (src, keys, from, until) -> scene lengths used
    films = defaultdict(set)
    for pf in sorted(PLANS.glob('*.json')):
        p = json.loads(pf.read_text(encoding='utf-8'))
        bt = p['beats']
        for b in p['blocks']:
            if b['scene'] != 'screen':
                continue
            x = b['x']
            if only and not any(o in x['src'] for o in only):
                continue
            keys = x.get('keys') or [[0, x['crop']], [3.6, x.get('crop2', x['crop'])]]
            z = bt[b['b']] if b['b'] < len(bt) else p['duration']
            k = (x['src'], json.dumps(keys), x.get('from', 0), x.get('until'))
            scenes[k].add(round(z - bt[b['a']], 2))
            films[k].add(pf.stem)
    bad, worst_tiles = [], []
    for (src, kj, frm, until), durs in scenes.items():
        keys = json.loads(kj)
        worst = (0, 0, None)
        # a fast push between two holds (<= 1 s, two-shot proofs) is camera motion: text sliding past the edge while
        # the box moves is not a framing. Only the frames where the box is still are judged.
        moves = [(a[0], b[0]) for a, b in zip(keys, keys[1:]) if a[1] != b[1] and b[0] - a[0] <= 1.0]
        for lt in np.arange(0, max(durs) + 1e-6, STEP):
            if any(a < lt < b for a, b in moves):
                continue
            vt = min(frm + lt, until if until is not None else 1e9)
            im, m = ink_at(src, vt)
            bx = box_at(keys, lt)
            e = edge_ink(m, *bx)
            if e > worst[0]:
                worst = (e, lt, bx)
        name = f"{Path(src).stem} from={frm} keys0={keys[0][1]}"
        if worst[0] > LIMIT:
            e, lt, bx = worst
            bad.append(f"{name}: worst edge {e:.3f} at {lt:.2f}s of the scene (longest {max(durs)}s), box {[round(v) for v in bx]}"
                       f" in {len(films[(src, kj, frm, until)])} films")
            im, _ = ink_at(src, min(frm + lt, until if until is not None else 1e9))
            worst_tiles.append((f"{name}\n{e:.3f} @ {lt:.2f}s", im.crop(tuple(int(round(v)) for v in (bx[0], bx[1], bx[0] + bx[2], bx[1] + bx[3])))))
    print(f"{len(scenes)} distinct product-shot paths checked, {len(bad)} with an edge that cuts content")
    print('\n'.join(bad) if bad else 'all clean')
    if worst_tiles:
        tw = 520
        th = max(int(tw * t.height / t.width) for _, t in worst_tiles) + 34
        cols = 3
        sheet = Image.new('RGB', (tw * cols, th * ((len(worst_tiles) + cols - 1) // cols)), (30, 30, 30))
        d = ImageDraw.Draw(sheet)
        for i, (lab, t) in enumerate(worst_tiles):
            t = t.resize((tw - 8, int((tw - 8) * t.height / t.width)))
            x0, y0 = (i % cols) * tw, (i // cols) * th
            sheet.paste(t, (x0 + 4, y0 + 32))
            d.text((x0 + 4, y0 + 2), lab, fill=(255, 220, 120))
        sheet.save(HERE / 'review' / 'path_check.jpg', quality=88)
        print(HERE / 'review' / 'path_check.jpg')
    return bad


if __name__ == '__main__':
    main(sys.argv[1:])
