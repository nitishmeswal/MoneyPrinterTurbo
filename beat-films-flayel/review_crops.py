"""Review every real-product framing the films use, on one sheet: the exhibit/photo crops (public/flayel/crops) and the
first + last framing of every screen proof (topics.PROOFS crop/crop2/keys), cut exactly as the film shows them.

    .venv\\Scripts\\python.exe beat-films-flayel\\review_crops.py      -> review/crops_check.jpg

Why (user, 2026-12-02): real app shots looked "cut off / vague" (a docs page sliced mid-word inside a tall photo frame).
Rule: the UI that matters must be fully inside the frame, no text cut mid-word, the frame aspect = the crop aspect.
"""
import importlib.util
import os
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
PUB = HERE / 'motion' / 'public' / 'flayel'
FF = str(HERE.parent / '.venv' / 'Lib' / 'site-packages' / 'imageio_ffmpeg' / 'binaries' / 'ffmpeg-win-x86_64-v7.1.exe')
spec = importlib.util.spec_from_file_location('t', HERE / 'topics.py')
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)
TMP = HERE / 'review' / '_crops_tmp'
TMP.mkdir(parents=True, exist_ok=True)


def frame_at(src, t):
    """a frame of a recording at video time t (1440x900), or the still itself (2880x1800)"""
    if not src.endswith('.mp4'):
        return Image.open(PUB / src).convert('RGB')
    out = TMP / f"{Path(src).stem}_{t:.2f}.png"
    if not out.exists():
        subprocess.run([FF, '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', str(PUB / src), '-frames:v', '1', str(out)], check=True)
    return Image.open(out).convert('RGB')


def edge_cuts(im, band=3):
    """Edges of a UI crop that slice through text/controls. A clean crop has blank margins on all four sides.
    'ink' = pixels much darker than the crop's background (median luma - 70); light card outlines do not count.
    Returns e.g. ['left 2.1%', 'bottom 0.9%'] (share of the edge band that is ink), [] when clean."""
    import numpy as np
    a = np.asarray(im.convert('L'), dtype=np.float32)
    bg = float(np.median(a))
    ink = a < bg - 70
    h, w = ink.shape
    bands = {'top': ink[:band, :], 'bottom': ink[h - band:, :], 'left': ink[:, :band], 'right': ink[:, w - band:]}
    out = []
    for side, b in bands.items():
        frac = b.mean()
        if frac > 0.004:
            out.append(f'{side} {frac * 100:.1f}%')
    return out


import json
import sys

sys.path.insert(0, str(HERE))
from cropsnap import snap  # noqa: E402

# 1) frame every proof ONCE, statically, on the UNION of everything its recording shows during the scene window
#    (path_check.py 2026-12-03: 15 of 25 product-shot paths cut text mid-scene - pans between clean boxes, pages that
#    scroll or panels that fill in after the first frame, recordings that ran past their end). A box clean on the union
#    is clean on every frame. Recordings hold their last frame ('until') instead of running out. Keys with 'lock'
#    (the insight toast move) keep their hand-made path.
import numpy as np  # noqa: E402
from cropsnap import ink, snap_mask  # noqa: E402

WIN = 6.0                                    # longest screen scene is 5.62 s
SNAP = {}


def vdur(src):
    import re
    err = subprocess.run([FF, '-i', str(PUB / src)], capture_output=True, text=True).stderr
    h, m_, s = re.search(r'Duration: (\d+):(\d+):([\d.]+)', err).groups()
    return int(h) * 3600 + int(m_) * 60 + float(s)


for name, p in T.PROOFS.items():
    keys = p.get('keys') or [[0, p['crop']], [3.6, p.get('crop2', p['crop'])]]
    ah = keys[0][1][3] / keys[0][1][2]
    frm = p.get('from_', 0)
    until = None
    if p['src'].endswith('.mp4'):
        until = min(p.get('until', 1e9), vdur(p['src']) - 0.15)
    def union(t0, t1):
        if not p['src'].endswith('.mp4'):
            return ink(Image.open(PUB / p['src']).convert('RGB'))
        mm = None
        for vt in np.arange(t0, max(t0, t1) + 1e-6, 0.2):
            mi = ink(frame_at(p['src'], round(float(vt), 2)))
            mm = mi if mm is None else (mm | mi)
        return mm

    def fit(m, box):
        nb, after, before = snap_mask(m, [box[0], box[1], box[2], box[2] * ah], max_shift=0.2, scales=np.arange(0.8, 1.4001, 0.025))
        return nb, after, before

    # TWO-SHOT proofs (hold A, a fast push, hold B: inject, insight, formats, milestones): each hold is framed on the
    # union of its OWN time window; only the <=0.7 s move between them is free (camera motion, not a framing)
    if len(keys) >= 3 and keys[0][1] == keys[1][1]:
        t1, t2 = keys[1][0], keys[2][0]
        end = min(frm + WIN, until) if until is not None else frm + WIN
        A, ea, _ = fit(union(frm, frm + t1 + 0.25), keys[0][1])   # +0.25: the frame right at the push
        if len(keys[2]) > 2 and keys[2][2] == 'lock':
            Bk = keys[2][1]
            B, eb = [Bk[0], Bk[1], Bk[2], Bk[2] * ah], None
        else:
            B, eb, _ = fit(union(frm + t2, end), keys[2][1])
        SNAP[name] = dict(keys=[[0, A], [t1, A], [t2, B]], until=until if (until is not None and frm + WIN > until) else None)
        print(f'  {name}: two-shot  A edge {ea:.3f} {A}   B edge {eb} {B}', flush=True)
        continue
    if any(len(k) > 2 and k[2] == 'lock' for k in keys):
        out_keys = []
        for k in keys:
            lt, box = k[0], k[1]
            bx = [box[0], box[1], box[2], box[2] * ah]
            if len(k) > 2 and k[2] == 'lock':
                out_keys.append([lt, [round(v) for v in bx]])
            else:
                nb, _, _ = snap(frame_at(p['src'], frm + lt), bx)
                out_keys.append([lt, nb])
        SNAP[name] = dict(keys=out_keys, until=until)
        continue
    if p.get('nosnap'):                         # hand-framed on the fine grid (content the ink test can't see)
        SNAP[name] = dict(keys=[[0, [round(v) for v in keys[0][1]]]], until=None, edge=None)
        continue
    if p['src'].endswith('.mp4'):
        end = min(frm + WIN, until)
        m = None
        for vt in np.arange(frm, end + 1e-6, 0.2):
            mi = ink(frame_at(p['src'], round(float(vt), 2)))
            m = mi if m is None else (m | mi)
    else:
        m = ink(Image.open(PUB / p['src']).convert('RGB'))
    box = keys[0][1]
    nb, after, before = snap_mask(m, [box[0], box[1], box[2], box[2] * ah], max_shift=0.2,
                                  scales=np.arange(0.8, 1.4001, 0.025))
    SNAP[name] = dict(keys=[[0, nb]], until=until if (until is not None and frm + WIN > until) else None, edge=round(after, 4))
    print(f'  {name}: union edge {before:.3f} -> {after:.3f}  box {nb}', flush=True)
(HERE / 'crops_snapped.json').write_text(json.dumps(SNAP, indent=1), encoding='utf-8')

tiles = []
flags = []
for name, p in T.PROOFS.items():
    keys = SNAP[name]['keys']
    for i, (lt, box) in enumerate([keys[0][:2], keys[-1][:2]]):
        x, y, w, h = box
        ah = keys[0][1][3] / keys[0][1][2]
        src_im = frame_at(p['src'], p.get('from_', 0) + lt)
        if y + w * ah > src_im.height + 1 or x + w > src_im.width + 1 or x < 0 or y < 0:
            flags.append(f"proof {name} {'start' if i == 0 else 'end'}: box runs OFF the source ({src_im.width}x{src_im.height})")
        im = src_im.crop((int(x), int(y), int(x + w), int(y + w * ah)))
        label = f"proof {name} {'start' if i == 0 else 'end'}"
        from cropsnap import edge_ink, ink as _ink
        e = edge_ink(_ink(src_im), x, y, w, w * ah)
        cuts = [f'edge score {e:.3f}'] if e > 0.02 else []
        if cuts:
            flags.append(f"{label}: cuts {', '.join(cuts)}")
        tiles.append((label + (' !' if cuts else ''), im))
for f in sorted((PUB / 'crops').glob('*.png')):
    im = Image.open(f).convert('RGB')
    photo = f.stem[:1] in ('a', 'b') and f.stem[1:3].isdigit()      # MPT2 b-roll stills: photos, not UI
    cuts = [] if photo else edge_cuts(im)
    if cuts:
        flags.append(f"crop {f.stem}: cuts {', '.join(cuts)}")
    tiles.append((f"crop {f.stem}" + (' !' if cuts else ''), im))

tw, th = 420, 330
cols = 6
rows = (len(tiles) + cols - 1) // cols
sheet = Image.new('RGB', (tw * cols, (th + 20) * rows), (40, 40, 40))
d = ImageDraw.Draw(sheet)
for k, (label, im) in enumerate(tiles):
    im.thumbnail((tw - 8, th - 8))
    x, y = (k % cols) * tw, (k // cols) * (th + 20)
    sheet.paste(im, (x + (tw - im.width) // 2, y + 20 + (th - im.height) // 2))
    d.text((x + 4, y + 4), label, fill='white')
out = HERE / 'review' / 'crops_check.jpg'
sheet.save(out, quality=88)
print(out, len(tiles), 'framings')
print('\n'.join(flags) if flags else 'no edge cuts')
