"""Plan every v2 film: analysis (beats, sections, energy; same as v1) + worlds.py (a world per film) -> blocks.

    .venv\\Scripts\\python.exe beat-films-v2\\plan.py

Sync logic is v1's (it worked): tiers ranked inside the song, a new block every 4 bars when loud / 8 when calm,
never across a section boundary; beats-per-state chosen so a state lasts ~0.3 s on drops ... 2.2 s calm.
What changed: blocks are MODES of the film's own world, transitions come from that world's set, and a mode's
`uses` count is passed on so the same mode looks different the next time it comes round.
"""
import hashlib
import json
import math
from pathlib import Path

import numpy as np

from films import FILMS
from worlds import EXTRA_COPY, WORLDS

HERE = Path(__file__).resolve().parent
ANA = HERE / 'analysis'
PLANS = HERE / 'motion' / 'src' / 'plans'
OUT = HERE / 'out'
TARGET = {3: 0.3, 2: 0.55, 1: 1.1, 0: 2.2}


def tier_of(e: float, kind: str, q: dict) -> int:
    if kind == 'drop' or (e >= q[80] and e >= 0.7 and kind not in ('intro', 'break', 'calm', 'outro')):
        return 3
    if (e >= q[50] and e >= 0.5) or kind == 'high':
        return 2 if kind != 'intro' or e >= 0.75 else 1
    if e >= max(0.25, q[20]) or kind == 'build':
        return 1
    return 0


def rate_for(tier: int, spb: float, spec: dict) -> float:
    target = TARGET[tier]
    opts = [r for r in (0.5, 1, 2, 4) if spec['lo'] <= r <= spec['hi']] or [spec['lo']]
    if not spec['fast']:
        opts = [r for r in opts if r * spb >= 0.3] or [max(opts)]
    return min(opts, key=lambda r: abs(math.log(r * spb / target)))


def seed_of(*parts) -> int:
    return int(hashlib.md5('|'.join(map(str, parts)).encode()).hexdigest()[:6], 16) % 997


def copy_for(cp: dict, key: str, uses: int, hook=False, big=False) -> list:
    if big and 'drop' in cp:
        return list(cp['drop'])
    if (hook or big) and 'hook' in cp:
        return list(cp['hook'])
    lst = cp.get(key) or cp.get('words') or ['']
    if key in ('redact', 'countdown', 'endcard', 'product', 'phone', 'route', 'cards', 'cover', 'count'):
        return list(lst)
    k = (uses * 3) % max(1, len(lst))
    return list(lst[k:] + lst[:k])


def chunks(a: int, b: int, size: int):
    out, x = [], a
    while x < b:
        y = min(b, x + size)
        if 0 < b - y < size // 2:
            y = b
        out.append((x, y))
        x = y
    return out


def plan_film(film: dict) -> dict:
    wd = WORLDS[film['id']]
    cp = dict(film['copy'], **EXTRA_COPY.get(film['id'], {}))
    d = json.loads((ANA / f"{film['id']}.json").read_text(encoding='utf-8'))
    beats = d['beats']
    nb = len(beats)
    spb = float(np.median(np.diff(beats)))
    secs = d['sections']
    last = secs[-1]
    end_a = last['a'] if (last['kind'] == 'outro' and last['b'] - last['a'] <= 64) else max(secs[-1]['a'], nb - 32)
    end_a = min(end_a, nb - 16) if nb > 40 else end_a
    es = [s['e'] for s in secs]
    q = {p: float(np.percentile(es, p)) for p in (20, 50, 80)}
    raw = []
    for s in secs:
        a, b = s['a'], min(s['b'], end_a)
        if b <= a:
            continue
        tier = tier_of(s['e'], s['kind'], q)
        for k, (x, y) in enumerate(chunks(a, b, 16 if tier >= 2 else 32)):
            raw.append(dict(a=x, b=y, sec=s, tier=tier, firstOfSec=k == 0))
    h = raw[0]
    hook_len = 16 if spb * 16 <= 9 else 8
    if h['b'] - h['a'] > hook_len + 4:
        raw.insert(1, dict(h, a=h['a'] + hook_len, firstOfSec=False))
        raw[0] = dict(h, b=h['a'] + hook_len)

    blocks, used, recent = [], {}, []
    big_t = d['bigDrop']
    for i, r in enumerate(raw):
        tier, kind = r['tier'], r['sec']['kind']
        if i == 0:
            mode, kind, tier = wd['hook'], 'hook', max(tier, 2)
        elif r['firstOfSec'] and kind == 'drop' and wd['drop'] not in recent[-1:]:
            mode = wd['drop']
        else:
            pool = wd['pools'][tier]
            cand = [p for p in pool if p not in recent[-2:]] or pool
            mode = min(cand, key=lambda p: (used.get(p, 0), (pool.index(p) + i) % len(pool)))
        spec = wd['modes'][mode]
        is_big = r['firstOfSec'] and abs(beats[r['a']] - big_t) < 0.05
        uses = used.get(mode, 0)
        sch = 0 if i == 0 else 1 if kind == 'drop' else (2 if len(wd['look']['schemes']) > 2 and i % 3 == 2 else (1 if i % 4 == 3 else 0))
        tset = wd['trans'][tier]
        tin = 'cut' if i == 0 else 'flash' if kind == 'drop' and r['firstOfSec'] else tset[seed_of(film['id'], i) % len(tset)]
        blocks.append(dict(scene=mode, a=r['a'], b=r['b'], tier=tier, kind=kind, rate=rate_for(tier, spb, spec),
                           copy=copy_for(cp, spec['copy'], uses, hook=i == 0, big=is_big), seed=seed_of(film['id'], i, mode),
                           tin=tin, sch=sch, uses=uses, label=f'{mode} · {kind}'))
        used[mode] = uses + 1
        recent.append(mode)
    blocks.append(dict(scene='end', a=end_a, b=nb, tier=1, kind='end', rate=1, copy=list(cp['endcard']), seed=seed_of(film['id'], 'end'),
                       tin=wd['trans'][0][0], sch=0, uses=0, label='end · end'))
    dur = d['duration']
    return dict(id=film['id'], title=film['title'], artist=film['artist'], template=film['template'], brand=film['brand'], world=wd['world'],
                song=f"songs/{film['id']}.mp3", duration=dur, frames=int(math.ceil(dur * 30)), beats=beats, mutes=d['mutes'],
                hits=d['hits'], impacts=d['impacts'], env=d['env'], look=wd['look'], blocks=blocks, bigDrop=big_t)


def ts(t: float) -> str:
    mm, s = divmod(max(0.0, t), 60)
    return f'{int(mm)}:{s:05.2f}'


def cue_sheet(film: dict, plan: dict):
    beats = plan['beats']
    bt = lambda x: beats[x] if x < len(beats) else plan['duration']
    spb = float(np.median(np.diff(beats)))
    rows = []
    for k, b in enumerate(plan['blocks']):
        a, z = bt(b['a']), (bt(b['b']) if k < len(plan['blocks']) - 1 else plan['duration'])
        rows.append((k + 1, a, z, b))
    pre = max(0.0, plan['bigDrop'] - 4 * spb)
    clips = [dict(name='hook-15s', start=0.0, dur=min(15.0, plan['duration'])), dict(name='drop-20s', start=round(pre, 3), dur=round(min(20.0, plan['duration'] - pre), 3))]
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
          f"**World:** `{plan['world']}`  ·  **Template:** {film['template']}  ·  **Brand placeholder:** {film['brand']}  ·  **{60 / spb:.0f} BPM**, {ts(plan['duration'])}", '',
          '**Ready clips** (in `clips/`): ' + ', '.join(f"`{c['name']}` {ts(c['start'])}–{ts(c['start'] + c['dur'])}" for c in clips), '',
          '| # | in | out | len | section | mode | transition in | beat rate | text |', '|---|---|---|---|---|---|---|---|---|']
    for n, a, z, b in rows:
        txt = ' / '.join(c.replace('|', ' ').replace('*', '').lstrip('!') for c in b['copy'][:3])
        md.append(f"| {n} | {ts(a)} | {ts(z)} | {z - a:4.1f}s | {b['kind']} (tier {b['tier']}) | **{b['scene']}** | {b['tin']} | every {b['rate']:g} beat | {txt} |")
    chapters = [';FFMETADATA1']
    for n, a, z, b in rows:
        chapters += ['[CHAPTER]', 'TIMEBASE=1/1000', f'START={int(a * 1000)}', f'END={int(z * 1000)}', f"title={n:02d} {b['scene']} ({b['kind']})"]
    return '\n'.join(md) + '\n', clips, '\n'.join(chapters) + '\n'


if __name__ == '__main__':
    PLANS.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(exist_ok=True)
    index, master, allclips = [], ['# Beat-films v2 cue sheet', '', 'Every film is the full song in its own visual world, cut on its real beat grid. Each row is a block you can lift out; the same rows are chapters in each mp4.', ''], {}
    for film in FILMS:
        plan = plan_film(film)
        (PLANS / f"{film['id']}.json").write_text(json.dumps(plan, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
        md, clips, chap = cue_sheet(film, plan)
        (OUT / f"{film['id']}.cues.md").write_text(md, encoding='utf-8')
        (ANA / f"{film['id']}.chapters.txt").write_text(chap, encoding='utf-8')
        allclips[film['id']] = clips
        index.append(film['id'])
        master += [md, '']
        modes = sorted({b['scene'] for b in plan['blocks']})
        print(f"{film['id']:<22} {plan['world']:<10} blocks {len(plan['blocks']):>3}  modes: {' '.join(modes)}")
    (OUT / 'CUESHEET.md').write_text('\n'.join(master), encoding='utf-8')
    (ANA / 'clips.json').write_text(json.dumps(allclips, indent=1), encoding='utf-8')
    names = [f"p{x[:2]}" for x in index]
    src = ["// generated by beat-films-v2/plan.py", "import type { Plan } from '../core';"]
    src += [f"import {n} from './{x}.json';" for n, x in zip(names, index)]
    src += [f"export const PLANS = [{', '.join(names)}] as unknown as Plan[];", '']
    (PLANS / 'index.ts').write_text('\n'.join(src), encoding='utf-8')
