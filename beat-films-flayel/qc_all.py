"""QC every rendered Flayel beat-film: video-qc's vqc.py (parallel) + one review sheet per topic (a row of frames per world).

    .venv\\Scripts\\python.exe beat-films-flayel\\qc_all.py [A03 ...] [--jobs 3] [--sheets-only]

Writes out/<id>_qc/ (vqc), review/qc_<topic>.jpg (10 worlds x 14 frames) and out/QC.md (flags per film + loudness).
Flags on the sting / spinning headlines / transitions are intended motion (see video-qc lessons 2026-12-02); LOOK at the
sheets and strips before calling anything good.
"""
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
OUT = HERE / 'out'
FF = str(REPO / '.venv' / 'Lib' / 'site-packages' / 'imageio_ffmpeg' / 'binaries' / 'ffmpeg-win-x86_64-v7.1.exe')
VQC = [r'C:\AI\comfy-env\Scripts\python.exe', str(REPO / '.claude' / 'skills' / 'video-qc' / 'scripts' / 'vqc.py')]
ID = re.compile(r'^([AB]\d\d)-([a-z]+)(-15s)?\.mp4$')        # full films + 15 s cut-downs


def films(only):
    fs = sorted(f for f in OUT.glob('*.mp4') if ID.match(f.name))
    return [f for f in fs if not only or any(f.stem.startswith(o) or f.stem.endswith('-' + o) for o in only)]


def vqc(f):
    qc = OUT / f'{f.stem}_qc' / 'qc.json'
    if not qc.exists() or qc.stat().st_mtime < f.stat().st_mtime:
        subprocess.run(VQC + [str(f), '--cuts-ok'], capture_output=True)
    loud = subprocess.run([FF, '-i', str(f), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = re.findall(r'I:\s+(-?[\d.]+) LUFS', loud)
    return f.stem, (json.loads(qc.read_text()) if qc.exists() else None), (float(m[-1]) if m else None)


def sheet(topic, fs):
    from PIL import Image, ImageDraw
    rows = []
    for f in fs:
        dur = float(re.search(r'Duration: (\d+):(\d+):([\d.]+)', subprocess.run([FF, '-i', str(f)], capture_output=True, text=True).stderr).groups()[2])
        tmp = OUT / f'_sheet_{f.stem}.png'
        subprocess.run([FF, '-v', 'error', '-y', '-i', str(f), '-vf', f'fps=14/{dur:.2f},scale=120:-1,tile=14x1', '-frames:v', '1', str(tmp)], check=True)
        rows.append((f.stem, Image.open(tmp).convert('RGB')))
        tmp.unlink()
    w = max(r.width for _, r in rows) + 130
    im = Image.new('RGB', (w, sum(r.height + 4 for _, r in rows)), (20, 20, 20))
    d = ImageDraw.Draw(im)
    y = 0
    for name, r in rows:
        d.text((6, y + r.height // 2), name, fill='white')
        im.paste(r, (130, y))
        y += r.height + 4
    out = HERE / 'review' / f'qc_{topic}.jpg'
    im.save(out, quality=86)
    return out


if __name__ == '__main__':
    jobs = int(sys.argv[sys.argv.index('--jobs') + 1]) if '--jobs' in sys.argv else 3
    skip = {sys.argv.index('--jobs') + 1} if '--jobs' in sys.argv else set()
    args = [a for i, a in enumerate(sys.argv) if i and i not in skip and not a.startswith('--')]
    fs = films(args)
    if '--sheets-only' not in sys.argv:
        with ThreadPoolExecutor(jobs) as ex:
            res = list(ex.map(vqc, fs))
        md = ['# QC: Flayel beat-films', '', '| film | flagged shots | loudness (LUFS) | audio |', '|---|---|---|---|']
        for name, q, lufs in res:
            flagged = [f"{s['t0']:.1f}-{s['t1']:.1f}s {','.join(s['flags'])}" for s in (q or {}).get('shots', []) if s.get('flags')] if q else ['NO QC']
            md.append(f"| {name} | {'; '.join(flagged) or 'none'} | {lufs} | {(q or {}).get('audio', {}).get('flags', '?')} |")
        (OUT / 'QC.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
        print('\n'.join(md))
    group = lambda f: f.stem.split('-')[0] + ('-15s' if f.stem.endswith('-15s') else '')
    for g in sorted({group(f) for f in fs}):
        print(sheet(g, [f for f in fs if group(f) == g]))
