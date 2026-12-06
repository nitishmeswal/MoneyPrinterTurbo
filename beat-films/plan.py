"""Plan every beat-film: analysis (beats, sections, energy) + films.py (direction) -> scene blocks.

    .venv\\Scripts\\python.exe beat-films\\plan.py            # all 20 -> motion/src/plans/*.json + out/*.cues.md

The sync logic:
  tier    each section gets an energy tier: 3 drop/peak, 2 high, 1 mid/build, 0 calm (from its relative energy
          and its label). Tier sets the cut rhythm AND how hard the global punch/shake hits.
  blocks  a new scene every 4 bars in tier 2-3 and every 8 bars in tier 0-1, never crossing a section
          boundary, so every block is a clean, self-contained clip you can lift out.
  rate    beats per state change, chosen so one state lasts ~0.3 s on drops, ~0.55 s high, ~1.1 s mid,
          ~2.2 s calm at THIS song's tempo (a 90 BPM rap and a 145 BPM dubstep feel equally driven).
          Text-heavy scenes never go below 0.3 s per word so they stay readable.
  hook    frame 0 is a hook scene with the film's hook copy (readable on the first frame), 2-4 bars long.
  drops   the first block of every drop is the film's signature `drop` scene with an accent-colour
          scheme and a flash; the biggest drop also gets the hook copy, so any drop is a hook.
  end     the last section (or last 8 bars) is the end card, which fades with the song.
"""
import hashlib
import json
import math
from pathlib import Path

import numpy as np

from films import FILMS

HERE = Path(__file__).resolve().parent
ANA = HERE / 'analysis'
PLANS = HERE / 'motion' / 'src' / 'plans'
OUT = HERE / 'out'
GRAIN = HERE / 'motion' / 'public' / 'grain'

FAST = {'montage', 'tiles', 'morph', 'halftone', 'split', 'tunnel', 'ripple', 'marquee', 'eq', 'spectrum', 'strings'}
MIN_RATE = {'route': 1, 'cards': 1, 'phone': 1, 'product': 1, 'speedo': 1, 'flap': 1, 'redact': 2, 'quote': 1, 'stack': 1, 'endcard': 1, 'orbit': 1, 'count': 1}
MAX_RATE = {'quote': 2, 'jelly': 1, 'cards': 2, 'flap': 2, 'tape': 2, 'comic': 2, 'countdown': 2, 'slam': 2, 'glitch': 2, 'flip': 2, 'route': 2, 'endcard': 1, 'split': 2, 'tiles': 2}
TARGET = {3: 0.3, 2: 0.55, 1: 1.1, 0: 2.2}
TRANS = {3: ['slice', 'whip', 'zoom', 'flash', 'wipe'], 2: ['whip', 'zoom', 'cut', 'slice', 'wipe'], 1: ['iris', 'wipe', 'zoom', 'cut'], 0: ['fade', 'iris', 'cut']}
TEXT_FALLBACK = {'flap': 'words', 'comic': 'words', 'tape': 'words', 'jelly': 'words', 'glitch': 'words', 'flip': 'words', 'split': 'words', 'marquee': 'words', 'slam': 'words', 'stack': 'words', 'quote': 'words'}


def tier_of(e: float, kind: str, q: dict) -> int:
    """Tiers are ranked inside the song: only drops and its loudest fifth are tier 3."""
    if kind == 'drop' or (e >= q[80] and e >= 0.7 and kind not in ('intro', 'break', 'calm', 'outro')):
        return 3
    if (e >= q[50] and e >= 0.5) or kind == 'high':
        return 2 if kind != 'intro' or e >= 0.75 else 1
    if e >= max(0.25, q[20]) or kind == 'build':
        return 1
    return 0


def rate_for(tier: int, spb: float, scene: str) -> float:
    target = TARGET[tier]
    opts = [r for r in (0.5, 1, 2, 4) if r >= MIN_RATE.get(scene, 0.5) and r <= MAX_RATE.get(scene, 4)]
    if scene not in FAST:
        opts = [r for r in opts if r * spb >= 0.3] or [max(opts)]
    return min(opts, key=lambda r: abs(math.log(r * spb / target)))


def seed_of(*parts) -> int:
    return int(hashlib.md5('|'.join(map(str, parts)).encode()).hexdigest()[:6], 16) % 997


def copy_for(film: dict, scene: str, uses: int, hook: bool = False, first: bool = False) -> list:
    cp = film['copy']
    if hook and 'drop' in cp and not first:
        return list(cp['drop'])
    if hook and 'hook' in cp and scene in ('slam', 'glitch', 'flip', 'split', 'quote', 'jelly', 'comic', 'marquee', 'tiles', 'montage', 'halftone', 'tunnel', 'morph', 'ripple'):
        return list(cp['hook'])
    lst = cp.get(scene) or cp.get(TEXT_FALLBACK.get(scene, 'words')) or cp.get('words') or [film['title']]
    if scene in ('redact', 'count', 'countdown', 'endcard', 'product', 'phone', 'tape', 'route'):
        return list(lst)  # these read their copy positionally
    k = (uses * 3) % max(1, len(lst))
    return list(lst[k:] + lst[:k])


def chunks(a: int, b: int, size: int):
    out, x = [], a
    while x < b:
        y = min(b, x + size)
        if b - y < size // 2 and b - y > 0:
            y = b
        out.append((x, y))
        x = y
    return out


def plan_film(film: dict) -> tuple[dict, list]:
    d = json.loads((ANA / f"{film['id']}.json").read_text(encoding='utf-8'))
    beats = d['beats']
    nb = len(beats)
    spb = float(np.median(np.diff(beats)))
    secs = d['sections']
    # end card: the outro, or the last 8 bars
    last = secs[-1]
    end_a = last['a'] if (last['kind'] == 'outro' and last['b'] - last['a'] <= 64) else max(secs[-1]['a'], nb - 32)
    end_a = min(end_a, nb - 16) if nb > 40 else end_a

    raw = []  # (a, b, section)
    es = [s['e'] for s in secs]
    q = {p: float(np.percentile(es, p)) for p in (20, 50, 80)}
    for s in secs:
        a, b = s['a'], min(s['b'], end_a)
        if b <= a:
            continue
        tier = tier_of(s['e'], s['kind'], q)
        for k, (x, y) in enumerate(chunks(a, b, 16 if tier >= 2 else 32)):
            raw.append(dict(a=x, b=y, sec=s, tier=tier, firstOfSec=k == 0))
    # hook: frame 0, 2-4 bars
    h = raw[0]
    hook_len = 16 if spb * 16 <= 9 else 8
    if h['b'] - h['a'] > hook_len + 4:
        raw.insert(1, dict(h, a=h['a'] + hook_len, firstOfSec=False))
        raw[0] = dict(h, b=h['a'] + hook_len)

    blocks, cues = [], []
    used: dict = {}
    recent: list = []
    big_t = d['bigDrop']
    for i, r in enumerate(raw):
        s = r['sec']
        tier = r['tier']
        kind = s['kind']
        if i == 0:
            scene, kind = film['hook'], 'hook'
            tier = max(tier, 2)
        elif r['firstOfSec'] and kind == 'drop' and film['drop'] not in recent[-1:]:
            scene = film['drop']
        else:
            pool = film['pools'][tier]
            cand = [p for p in pool if p not in recent[-2:]] or pool
            scene = min(cand, key=lambda p: (used.get(p, 0), (pool.index(p) + i) % len(pool)))
        t0 = beats[r['a']]
        is_big = r['firstOfSec'] and abs(t0 - big_t) < 0.05
        rate = rate_for(tier, spb, scene)
        cp = copy_for(film, scene, used.get(scene, 0), hook=(i == 0 or is_big), first=(i == 0))
        used[scene] = used.get(scene, 0) + 1
        recent.append(scene)
        sch = 0 if i == 0 else 1 if kind == 'drop' else (2 if len(film['look']['schemes']) > 2 and i % 3 == 2 else 0)
        tin = 'cut' if i == 0 else 'flash' if kind == 'drop' and r['firstOfSec'] else TRANS[tier][seed_of(film['id'], i) % len(TRANS[tier])]
        blocks.append(dict(scene=scene, a=r['a'], b=r['b'], tier=tier, kind=kind, rate=rate, copy=cp, seed=seed_of(film['id'], i, scene), tin=tin, sch=sch, label=f'{scene} · {kind}'))
    blocks.append(dict(scene='endcard', a=end_a, b=nb, tier=1, kind='end', rate=1, copy=list(film['copy']['endcard']), seed=seed_of(film['id'], 'end'), tin='iris', sch=0, label='endcard · end'))

    dur = d['duration']
    plan = dict(id=film['id'], title=film['title'], artist=film['artist'], template=film['template'], brand=film['brand'],
                song=f"songs/{film['id']}.mp3", duration=dur, frames=int(math.ceil(dur * 30)),
                beats=beats, mutes=d['mutes'], hits=d['hits'], impacts=d['impacts'], env=d['env'],
                look=film['look'], blocks=blocks)
    return plan, blocks


def ts(t: float) -> str:
    m, s = divmod(max(0.0, t), 60)
    return f'{int(m)}:{s:05.2f}'


def cue_sheet(film: dict, plan: dict) -> tuple[str, list, str]:
    beats = plan['beats']
    bt = lambda x: beats[x] if x < len(beats) else plan['duration']
    spb = float(np.median(np.diff(beats)))
    bpm = 60 / spb
    rows = []
    for k, b in enumerate(plan['blocks']):
        a, z = bt(b['a']), bt(b['b']) if k < len(plan['blocks']) - 1 else plan['duration']
        txt = ' / '.join(c.replace('|', ' ').lstrip('*!') for c in b['copy'][:3])
        rows.append((k + 1, a, z, b))
    d = json.loads((ANA / f"{film['id']}.json").read_text(encoding='utf-8'))
    big = d['bigDrop']
    pre = max(0.0, big - 4 * spb)
    clips = [dict(name='hook-15s', start=0.0, dur=min(15.0, plan['duration'])), dict(name='drop-20s', start=round(pre, 3), dur=round(min(20.0, plan['duration'] - pre), 3))]
    # the loudest 30 s that starts on a block boundary
    rms = np.array([ord(ch) - 48 for ch in plan['env']['rms']], dtype=float)
    best, best_t = -1, 0.0
    for _, a, _, b in rows:
        if a + 30 > plan['duration']:
            continue
        v = rms[int(a * 30):int((a + 30) * 30)].mean()
        if v > best:
            best, best_t = v, a
    clips.append(dict(name='peak-30s', start=round(best_t, 3), dur=30.0))
    md = [f"# {film['id'][:2]} · {film['title']} — {film['artist']}", '',
          f"**Template:** {film['template']}  ·  **Brand placeholder:** {film['brand']}  ·  **{bpm:.0f} BPM**, {len(beats)} beats, {ts(plan['duration'])}", '',
          f"**Song read:** {film['read']}", '',
          '**Ready clips** (in `clips/`): ' + ', '.join(f"`{c['name']}` {ts(c['start'])}–{ts(c['start'] + c['dur'])}" for c in clips), '',
          '| # | in | out | len | section | scene | beat rate | text |', '|---|---|---|---|---|---|---|---|']
    for n, a, z, b in rows:
        txt = ' / '.join(c.replace('|', ' ').lstrip('*!') for c in b['copy'][:3])
        md.append(f"| {n} | {ts(a)} | {ts(z)} | {z - a:4.1f}s | {b['kind']} (tier {b['tier']}) | **{b['scene']}** | every {b['rate']:g} beat | {txt} |")
    chapters = [';FFMETADATA1']
    for n, a, z, b in rows:
        chapters += ['[CHAPTER]', 'TIMEBASE=1/1000', f'START={int(a * 1000)}', f'END={int(z * 1000)}', f"title={n:02d} {b['scene']} ({b['kind']})"]
    return '\n'.join(md) + '\n', clips, '\n'.join(chapters) + '\n'


def make_grain():
    GRAIN.mkdir(parents=True, exist_ok=True)
    from PIL import Image
    rng = np.random.default_rng(7)
    for i in range(8):
        p = GRAIN / f'g{i}.png'
        if p.exists():
            continue
        n = np.clip(128 + rng.normal(0, 46, (960, 540)), 0, 255).astype(np.uint8)
        Image.fromarray(n, 'L').resize((1080, 1920), Image.NEAREST).save(p, optimize=True)


if __name__ == '__main__':
    PLANS.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(exist_ok=True)
    make_grain()
    index, master, allclips = [], ['# Beat-films cue sheet', '', 'Every film is the full song, cut on its real beat grid. Each row is a self-contained block you can lift out; chapters with the same names are embedded in each mp4.', ''], {}
    for film in FILMS:
        plan, blocks = plan_film(film)
        (PLANS / f"{film['id']}.json").write_text(json.dumps(plan, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
        md, clips, chap = cue_sheet(film, plan)
        (OUT / f"{film['id']}.cues.md").write_text(md, encoding='utf-8')
        (ANA / f"{film['id']}.chapters.txt").write_text(chap, encoding='utf-8')
        allclips[film['id']] = clips
        index.append(film['id'])
        master += [md, '']
        scenes = sorted({b['scene'] for b in blocks})
        print(f"{film['id']:<22} {film['template']:<6} blocks {len(blocks):>3}  scenes {len(scenes):>2}: {' '.join(scenes)}")
    (OUT / 'CUESHEET.md').write_text('\n'.join(master), encoding='utf-8')
    (ANA / 'clips.json').write_text(json.dumps(allclips, indent=1), encoding='utf-8')
    names = [f"p{x[:2]}" for x in index]
    ts_src = ["// generated by beat-films/plan.py", "import type { Plan } from '../core';"]
    ts_src += [f"import {n} from './{x}.json';" for n, x in zip(names, index)]
    ts_src += [f"export const PLANS = [{', '.join(names)}] as unknown as Plan[];", '']
    (PLANS / 'index.ts').write_text('\n'.join(ts_src), encoding='utf-8')
