"""Plan the Flayel beat-films: films.py scenes -> blocks on the song's real beat grid -> motion/src/plans/<id>.json.

    .venv\\Scripts\\python.exe beat-films-flayel\\plan.py            # every film (+ crops + song windows)
    .venv\\Scripts\\python.exe beat-films-flayel\\plan.py A01        # one film

Reuses beat-films-v2: its analysis (beats, sections, hits, per-frame spectrum) and each world's look.
The song is cut to the film's window (from the scene's first beat, fade-out on the end card) so the film starts on a
beat and every scene change is a downbeat. Product scenes are capped at tier 1 (no shake / hard punch on UI).
"""
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
V2 = HERE.parent / 'beat-films-v2'
import importlib.util  # noqa: E402


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


WORLDS = _load('v2_worlds', V2 / 'worlds.py').WORLDS            # v2's looks + transition sets per song
FILMS = _load('flayel_films', HERE / 'films.py').FILMS          # (v2 has its own films.py: never import by name)

ANA = V2 / 'analysis'
PUB = HERE / 'motion' / 'public'
PLANS = HERE / 'motion' / 'src' / 'plans'
FF = str(HERE.parent / '.venv' / 'Lib' / 'site-packages' / 'imageio_ffmpeg' / 'binaries' / 'ffmpeg-win-x86_64-v7.1.exe')
CALM_MODES = {'screen', 'vox', 'broll', 'fend'}
FPS = 30


def tier_of(e, kind, q):
    if kind == 'drop' or (e >= q[80] and e >= 0.7 and kind not in ('intro', 'break', 'calm', 'outro')):
        return 3
    if (e >= q[50] and e >= 0.5) or kind == 'high':
        return 2 if kind != 'intro' or e >= 0.75 else 1
    if e >= max(0.25, q[20]) or kind == 'build':
        return 1
    return 0


# ------------------------------------------------------------------ crops of real screens for the small exhibit photos
CROPS = {
    'blank-chat': ('flayel/shots/bird-ai-empty.png', (1040, 400, 2300, 1244)),
    'desk': (r'C:\AI\mpt2-raw\flayel-beat\stills\a01-desk_b.png', (60, 560, 1000, 1190)),
    # UI crops are SNAPPED (cropsnap.py) so no edge slices text; boxes = the intended framing, 1.49:1 (776x520)
    'builders': ('flayel/shots/live-landing-hero.png', (150, 1050, 1150, 1720)),   # below 'REMEMBERS.' (fine grid 12-03)
    'voice': ('flayel/shots/live-voice-listening.png', (300, 300, 2500, 1777)),
    'formats': ('flayel/shots/live-format-claude.png', (1470, 150, 2550, 875)),
    'sessions': ('flayel/shots/app-progress.png', (1700, 1000, 2790, 1731)),
    'overview': ('flayel/shots/app-overview.png', (580, 150, 1880, 1023)),
    'score': ('flayel/shots/app-progress.png', (610, 360, 1610, 1031)),
    'crown': ('flayel/shots/app-crown.png', (520, 620, 1350, 1177)),
    'docs': ('flayel/shots/bird-page.png', (640, 180, 2240, 1254)),
    # Series B exhibits (fine grid 2026-12-02)
    'cards': ('flayel/shots/live-cards.png', (300, 190, 1780, 1182)),
    'personality': ('flayel/shots/live-step-personality.png', (300, 240, 1760, 1218)),
    'brainready': ('flayel/shots/live-step-brain.png', (300, 240, 1760, 1218)),
    'week': ('flayel/shots/app-week-after.png', (525, 315, 1680, 1089)),
    'auth': ('flayel/shots/live-auth.png', (690, 360, 2190, 1365)),
    'connect': ('flayel/shots/bird-connect.png', (680, 400, 2210, 1425)),
    'dashboard': ('flayel/shots/app-dashboard.png', (500, 735, 1320, 1284)),
}
UI_CROPS = {'blank-chat', 'voice', 'formats', 'sessions', 'overview', 'score', 'crown', 'docs',
            'cards', 'personality', 'brainready', 'week', 'auth', 'connect', 'dashboard'}
BROLL_RAW = Path(r'C:\AI\mpt2-raw\flayel-beat')


def broll_crops():
    """each b-roll's picked still -> crops/<id>.png (exhibit photos / tape footage in photo worlds)"""
    st = json.loads((BROLL_RAW / 'state.json').read_text()) if (BROLL_RAW / 'state.json').exists() else {'pick': {}}
    for f in (BROLL_RAW / 'stills').glob('*_a.png') if (BROLL_RAW / 'stills').exists() else []:
        sid = f.stem[:-2]
        src = BROLL_RAW / 'stills' / f"{sid}_{st['pick'].get(sid, 'a')}.png"
        CROPS[sid] = (str(src), (0, 600, 1056, 1309))
        CROPS[sid + '-full'] = (str(src), (0, 0, 1056, 1920))     # vhs footage: the whole tall still, never a sliver


def make_crops():
    from PIL import Image
    broll_crops()
    out = PUB / 'flayel' / 'crops'
    out.mkdir(parents=True, exist_ok=True)
    for name, (src, box) in CROPS.items():
        dst = out / f'{name}.png'
        if dst.exists() and dst.stat().st_mtime > Path(src if os.path.isabs(src) else PUB / src).stat().st_mtime:
            continue
        p = Path(src) if os.path.isabs(src) else PUB / src
        if p.exists():
            im = Image.open(p).convert('RGB')
            if name in UI_CROPS:
                import sys as _s
                _s.path.insert(0, str(HERE))
                from cropsnap import snap
                x0, y0, x1, y1 = box
                (x, y, w, h), after, before = snap(im, [x0, y0, x1 - x0, (x1 - x0) * 520 / 776])
                box = (x, y, x + w, y + h)
                print(f'  crop {name}: edge ink {before:.4f} -> {after:.4f}')
            c = im.crop(box)
            size = (776, 520) if c.width >= c.height else (720, round(720 * c.height / c.width))
            c.resize(size, Image.LANCZOS).save(dst)


def cut_song(song, fid, t0, dur, fade, music='inst'):
    dst = PUB / 'songs' / f'{fid}.wav'
    # 'inst' = the Demucs htdemucs no_vocals stem (songs_inst/, same length + timing as the mp3, so v2's beat grid holds)
    src = HERE / 'songs_inst' / f'{song}.wav' if music == 'inst' else V2 / 'motion' / 'public' / 'songs' / f'{song}.mp3'
    # -ss/-t as INPUT options: the filter clock then starts at 0 at the window start. (As output options the afade
    # times ran on the song's own clock, so windows starting mid-song faded to silence: QC 2026-12-02, -70 LUFS.)
    subprocess.run([FF, '-v', 'error', '-y', '-ss', f'{t0:.3f}', '-t', f'{dur:.3f}', '-i', str(src),
                    '-af', f'afade=t=in:st=0:d=0.04,afade=t=out:st={max(0, dur - fade):.3f}:d={fade:.3f}', '-ar', '48000', '-ac', '2', str(dst)], check=True)
    return f'songs/{fid}.wav'


def events_of(src):
    f = PUB / 'flayel' / src.replace('.mp4', '.json')
    if not f.exists():
        return None
    ev = json.loads(f.read_text(encoding='utf-8'))['events']
    return [dict(t=round(e['t'], 3), type=e['type'], x=round(e['x'], 1), y=round(e['y'], 1)) for e in ev if 'x' in e]


def plan_film(film):
    d = json.loads((ANA / f"{film['song']}.json").read_text(encoding='utf-8'))
    beats = d['beats']
    A = film['start']
    E = A + sum(s['beats'] for s in film['scenes'])
    assert E < len(beats), f"{film['id']}: film runs past the song ({E} >= {len(beats)})"
    t0 = 0.0 if A == 0 else beats[A] - 0.03
    dur = beats[E] - t0
    secs = d['sections']
    q = {p: float(np.percentile([s['e'] for s in secs], p)) for p in (20, 50, 80)}
    wd = WORLDS[film['song']]
    blocks, a = [], A
    for i, sc in enumerate(film['scenes']):
        b = a + sc['beats']
        sec = next((s for s in secs if s['a'] <= a < s['b']), secs[-1])
        kind = 'hook' if i == 0 else ('end' if sc['mode'] == 'fend' else sec['kind'])
        tier = sc['tier'] if sc['tier'] is not None else tier_of(sec['e'], sec['kind'], q)
        if i == 0:
            tier = max(tier, 2)
        if sc['mode'] in CALM_MODES and sc['tier'] is None:
            tier = min(tier, 1)
        tset = wd['trans'][tier]
        x = {('from' if k == 'from_' else k): v for k, v in sc['x'].items()}
        if sc['mode'] == 'screen' and x.get('src', '').startswith('rec/'):
            x['events'] = events_of(x['src'])
        blocks.append(dict(scene=sc['mode'], a=a - A, b=b - A, tier=tier, kind=kind, rate=sc['rate'], copy=sc['copy'],
                           seed=(i * 131 + 7) % 997, tin=sc['tin'] or ('cut' if i == 0 else tset[i % len(tset)]),
                           sch=0, uses=0, label=f"{sc['mode']} · {kind}", x=x))
        a = b
    f0 = int(round(t0 * FPS))
    nfr = int(math.ceil(dur * FPS))
    env = {k: (v[f0:f0 + nfr + 2] if isinstance(v, str) else [s[f0:f0 + nfr + 2] for s in v]) for k, v in d['env'].items()}
    rel = lambda ts: [round(t - t0, 3) for t in ts if t0 <= t <= t0 + dur]
    song = cut_song(film['song'], film['id'], t0, dur, film.get('fade', 2.0), film.get('music', 'inst'))
    return dict(id=film['id'], title=film['title'], artist='', template='promo', brand='FLAYEL', world=film['world'],
                song=song, duration=round(dur, 3), frames=nfr, beats=[round(t - t0, 4) for t in beats[A:E + 8]],
                mutes=[], hits=rel(d['hits']), impacts=rel(d['impacts']), env=env, look=wd['look'], blocks=blocks,
                bigDrop=round(d['bigDrop'] - t0, 3))


def main(only):
    PLANS.mkdir(parents=True, exist_ok=True)
    make_crops()
    for film in FILMS:
        if only and not any(film['id'].startswith(o) for o in only):
            continue
        plan = plan_film(film)
        (PLANS / f"{film['id']}.json").write_text(json.dumps(plan, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
        bt = plan['beats']
        print(f"{film['id']}: {plan['duration']:.1f}s, {len(plan['blocks'])} scenes, song {film['song']} from beat {film['start']}")
        for b in (plan['blocks'] if len(only) == 1 and '-' in only[0] else []):
            print(f"  {bt[b['a']]:6.2f}-{bt[b['b']] if b['b'] < len(bt) else plan['duration']:6.2f}  {b['scene']:<10} tier {b['tier']} {b['tin']:<8} {' / '.join(b['copy'])[:70]}")
    ids = sorted(p.stem for p in PLANS.glob('*.json'))
    names = [f"p{i}" for i in range(len(ids))]
    src = ["// generated by beat-films-flayel/plan.py", "import type { Plan } from '../core';"]
    src += [f"import {n} from './{x}.json';" for n, x in zip(names, ids)]
    src += [f"export const PLANS = [{', '.join(names)}] as unknown as Plan[];", '']
    (PLANS / 'index.ts').write_text('\n'.join(src), encoding='utf-8')


if __name__ == '__main__':
    main(sys.argv[1:])
