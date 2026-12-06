"""FLAYEL beat-films: the director. 10 topics (topics.py) x 10 song worlds = 100 films.

Every topic is told in the same 12 slots (hook, evid, drop, stat, broll, sting, fix, proof1, vox, proof2, payoff,
end). WORLDS maps each slot to that world's own mode, so the same story looks and moves like that song's world.
Scene lengths come from the song's tempo (whole bars, ~3.4 s each; long proofs ~5 s), and the window starts so the
DROP slot lands on the song's biggest drop. (The first hand-written sample is kept in films_a01_sample.py.)

A scene: S(mode, beats, copy, rate, tin, tier, **x). x = extras read by the modes (c.x). Copy: "*word" = accent,
"|" = line break.
"""
import importlib.util
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ANA = HERE.parent / 'beat-films-v2' / 'analysis'
_spec = importlib.util.spec_from_file_location('flayel_topics', HERE / 'topics.py')
_topics = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_topics)
PROOFS, TOPICS, TOPICS_B = _topics.PROOFS, _topics.TOPICS, _topics.TOPICS_B
ALL = {**TOPICS, **TOPICS_B}
# music: every film plays the Demucs instrumental (songs_inst/, vocals stripped; user 2026-12-02). NOTE: an
# instrumental of a commercial song is still that song's composition + master: stripping vocals does not clear rights.
MUSIC = 'inst'


def S(mode, beats, copy=(), rate=None, tin=None, tier=None, **x):
    return dict(mode=mode, beats=beats, copy=list(copy), rate=rate or beats, tin=tin, tier=tier, x=x)


DAILY = dict(mast='The Daily Prompt', dateline=['THE INTERNET', 'NEW CHAT EDITION', 'FREE'])
DARK = 'radial-gradient(circle at 50% 38%, #3a3226, #0b0a09 72%)'

# slot -> world mode. evid 'screen' = shared real-footage scene; anything else is the world's own picture mode.
WORLDS = {
    'noir': dict(song='18-trunks', hook='headline', evid='flashlight', drop='ransom', stat='meter', fix='board', payoff='headline',
                 frame='evidence', bg=DARK, hookx=DAILY),
    'track': dict(song='20-victory-lap-five', hook='streak', evid='screen', drop='finish', stat='stopwatch', fix='lanes', payoff='streak',
                  frame='card', bg='linear-gradient(180deg, #0e1a3a, #1238ff 70%, #0b0b0b)'),
    'pulse': dict(song='05-grit', hook='ecg', evid='screen', drop='stripes', stat='reps', fix='app', payoff='rings',
                  frame='monitor', bg='radial-gradient(circle at 50% 40%, #2a2a2a, #111 70%)'),
    'cctv': dict(song='12-no-trespassing', hook='laser', evid='screen', drop='alarm', stat='scan', fix='quad', payoff='laser',
                 frame='monitor', bg='#030403'),
    'scrapbook': dict(song='17-tour-shit', hook='stamps', evid='photos', drop='stamps', stat='tickets', fix='map', payoff='stamps',
                      frame='evidence', bgImg='props/kraft.jpg', hookx=dict(size=760, head='★ FLAYEL ★', date='FLAYEL.COM')),
    'truck': dict(song='09-maruti', hook='road', evid='screen', drop='panel', stat='speedo', fix='lights', payoff='panel',
                  frame='card', bgImg='props/truckart.jpg'),
    'ember': dict(song='01-blood-sweat-tears', hook='slash', evid='smoke', drop='embers', stat='march', fix='banner', payoff='slash',
                  frame='card', bg='radial-gradient(circle at 50% 70%, #4a1c10, #0b0807 70%)'),
    'vhs': dict(song='07-instant-crush', hook='tape', evid='polaroid', drop='rewind', stat='crt', fix='heart', payoff='tape',
                frame='monitor', bg='radial-gradient(circle at 50% 45%, #2a2030, #07060a 70%)'),
    'particles': dict(song='16-spitfire', hook='form', evid='screen', drop='burst', stat='fire', fix='form', payoff='burst',
                      frame='card', bg='radial-gradient(circle at 50% 45%, #2a1408, #060403 70%)'),
    'doodle': dict(song='11-namastute', hook='circle', evid='screen', drop='scribble', stat='note', fix='sticky', payoff='circle',
                   frame='card', bgImg='props/notebook.jpg'),
}
ORDER = ['noir', 'track', 'pulse', 'cctv', 'scrapbook', 'truck', 'ember', 'vhs', 'particles', 'doodle']

# seconds each slot aims for, and the shortest a single state may last
# broll stays <= ~3.7 s: LTX clips soften / change after ~4 s (QC 2026-12-02)
TARGET = dict(hook=3.6, evid=3.4, drop=3.2, stat=3.4, broll=3.2, sting=3.3, fix=3.6, proof=3.6, long=5.2, vox=3.6, payoff=1.8, end=5.0)
MIN_STATE = dict(hook=1.5, evid=1.5, drop=0.38, stat=1.3, broll=1.3, sting=2.5, fix=0.3, proof=1.4, long=2.2, vox=0.35, payoff=1.4, end=4.0)


def bars(slot, spb, states=1):
    k = max(1, round(TARGET[slot] / (4 * spb)))
    while (4 * k * spb) / max(1, states) < MIN_STATE[slot] and k < 4:
        k += 1
    return 4 * k


def flat(s):
    return s.replace('|', ' ')


def song_window(d, pre_beats, total_beats):
    n = len(d['beats'])
    cands = [d['bigDropBeat']] + [s['a'] for s in d['sections'] if s['kind'] in ('drop', 'high')]
    for drop in cands:
        start = drop - pre_beats
        if start >= 0 and start + total_beats < n - 2:
            return start
    return 0


# framings snapped so no edge cuts text (review_crops.py -> crops_snapped.json; user 2026-12-02: precise, clean shots)
_SNAP_F = HERE / 'crops_snapped.json'
SNAP = json.loads(_SNAP_F.read_text(encoding='utf-8')) if _SNAP_F.exists() else {}


def screen_x(name, w, **more):
    p = dict(PROOFS[name])
    if name in SNAP:
        p.pop('crop', None)
        p.pop('crop2', None)
        sn = SNAP[name]
        p['keys'] = [k[:2] for k in sn['keys']]
        if sn.get('until') is not None:
            p['until'] = sn['until']               # hold the recording's last still frame (no scroll / no running out)
    x = dict(p, frame=w['frame'], **more)
    x.pop('long', None)
    for k in ('bg', 'bgImg'):
        if k in w:
            x[k] = w[k]
    return x


def film(tid, wname):
    t, w = ALL[tid], WORLDS[wname]
    d = json.loads((ANA / f"{w['song']}.json").read_text(encoding='utf-8'))
    gaps = sorted(b - a for a, b in zip(d['beats'], d['beats'][1:]))
    spb = gaps[len(gaps) // 2]
    sc = []
    ev = t['evid']

    # hook
    hb = bars('hook', spb, 2)
    hook = [flat(h) if w['hook'] in ('tape', 'note') else h for h in t['hook']]
    # photo-footage worlds (vhs tape/rewind/crt) play only real photos (the MPT2 still), never a blown-up screenshot
    photos = [f"crops/{t['broll']['id']}-full.png"]          # the whole tall still: full-frame footage is never a sliver
    sc.append(S(w['hook'], hb, hook, rate=hb / 2, tin='cut', imgs=photos if wname == 'vhs' else ev['imgs'], **w.get('hookx', {})))

    # evidence: the problem, shown
    eb = bars('evid', spb, 2)
    if w['evid'] == 'screen':
        sc.append(S('screen', eb, ev['lines'], rate=eb / 2, tier=1, **screen_x(ev['screen'], w, tag='THE PROBLEM', tagColor='#b3121b')))
    elif w['evid'] == 'flashlight':
        sc.append(S('flashlight', eb, [flat(l).replace('*', '').upper() for l in ev['lines']], rate=eb / 2, big=1.45, imgs=ev['imgs'],
                    labels=(['A: THE CHAT', 'B: THE BUILDER', 'C: AGAIN', 'D', 'E', 'F'] if tid[0] == 'A'
                            else ['EXHIBIT A', 'EXHIBIT B', 'EXHIBIT C', 'D', 'E', 'F'])))
    elif w['evid'] == 'photos':
        sc.append(S('photos', eb, [l.replace('*', '') for l in ev['lines']], rate=eb / 2, imgs=ev['imgs']))
    elif w['evid'] == 'polaroid':
        sc.append(S('polaroid', eb, [l.lower() for l in ev['lines']], rate=eb / 2, imgs=ev['imgs']))
    elif w['evid'] == 'smoke':
        sc.append(S('smoke', eb, [l.upper() for l in ev['lines']], rate=eb / 2))

    # drop
    db = bars('drop', spb, 4)
    drop = [flat(x) for x in t['drop']] if w['drop'] == 'ransom' else t['drop']
    sc.append(S(w['drop'], db, drop, rate=db / 4, tin='flash', imgs=photos if wname == 'vhs' else ev['imgs'], **(w.get('hookx', {}) if w['drop'] == 'stamps' else {})))

    # stat
    stb = bars('stat', spb, 2)
    stat = t['stat']
    if w['stat'] == 'tickets':
        stat = [f"FLAYEL|{s.split('|')[0].replace('*', '')}|{s.split('|')[1] if '|' in s else ''}" for s in stat]
    if w['stat'] == 'note':
        stat = [flat(s) for s in stat]
    sc.append(S(w['stat'], stb, stat, rate=stb / 2, imgs=photos if wname == 'vhs' else ev['imgs']))

    # b-roll (MPT2)
    bb = bars('broll', spb, 2)
    sc.append(S('broll', bb, t['broll']['lines'], rate=bb / 2, tin='cut', tier=1, src=f"broll/{t['broll']['id']}.mp4", from_=0.0))

    # the shiny bird, once
    sc.append(S('sting', bars('sting', spb), [t['sting']], tin='flash', tier=1))

    # the fix: everything connects to FLAYEL
    items = t['fix']['items']
    if w['fix'] == 'board':
        hold = math.ceil(1.3 / spb)
        fb = bars('fix', spb)
        while (fb - hold) / len(items) * spb < 0.28:
            fb += 4
        sc.append(S('board', fb, items, rate=(fb - hold) / len(items), tin='cut', hub='FLAYEL', title=t['fix']['title']))
    else:
        lst = items + ['*FLAYEL']
        if w['fix'] == 'quad':
            lst = [f'{i} ... STORED' for i in items] + ['ALL OF IT ... IN FLAYEL']
        elif w['fix'] == 'heart':
            lst = [i.lower() for i in items[:4]] + ['*flayel']
        elif w['fix'] == 'sticky':
            lst = items[:4] + ['*FLAYEL']
        fb = bars('fix', spb)
        while fb / len(lst) * spb < 0.42:
            fb += 4
        sc.append(S(w['fix'], fb, lst, rate=fb / len(lst), tin='cut', imgs=ev['imgs']))

    # proof 1, the Vox insert, proof 2
    for key in ('proof1', 'vox', 'proof2'):
        if key == 'vox':
            v = t['vox']
            hold = math.ceil(1.0 / spb)
            vb = bars('vox', spb)
            while (vb - hold) / len(v['items']) * spb < 0.35:
                vb += 4
            # the Vox insert is themed per world, its prop generated in that world's style (props.py voxgen)
            sc.append(S('vox', vb, v['items'], rate=(vb - hold) / len(v['items']), tin='cut', tier=1, title=v['title'], theme=wname,
                        propSrc=f'props/vox/{tid}-{wname}.png', stamp=v['stamp']))
            continue
        p = PROOFS[t[key]['p']]
        b = bars('long' if p.get('long') else 'proof', spb, 2)
        sc.append(S('screen', b, t[key]['cap'], rate=b / 2, tin='cut', tier=1, **screen_x(t[key]['p'], w, tag=t[key]['tag'])))

    # payoff + end card
    pb = bars('payoff', spb)
    pay = flat(t['payoff']) if w['payoff'] in ('tape', 'note') else t['payoff']
    sc.append(S(w['payoff'], pb, [pay], tin='cut', imgs=photos if wname == 'vhs' else ev['imgs'], **w.get('hookx', {})))
    nb = bars('end', spb)
    sc.append(S('fend', nb, t['end'] + ['PROJECT CONTINUITY FOR AI BUILDERS'], rate=nb, tin='dissolve', tier=1))

    start = song_window(d, hb + eb, sum(s['beats'] for s in sc))
    return dict(id=f'{tid}-{wname}', topic=tid, song=w['song'], world=wname, start=start, fade=2.4, title=t['title'], scenes=sc,
                music=MUSIC)


# ------------------------------------------------------------------ 15 s cut-downs (YouTube in-stream / Shorts)
CUT_MAX = 14.8          # seconds, the whole cut incl. the end card's fade


def cutdown(tid, wname):
    """hook -> the bird lands ON the biggest drop -> one real product proof -> end card. Whole bars, <= 15 s."""
    t, w = ALL[tid], WORLDS[wname]
    d = json.loads((ANA / f"{w['song']}.json").read_text(encoding='utf-8'))
    gaps = sorted(b - a for a, b in zip(d['beats'], d['beats'][1:]))
    spb = gaps[len(gaps) // 2]
    ev = t['evid']
    photos = [f"crops/{t['broll']['id']}-full.png"]
    hook = [flat(h) if w['hook'] in ('tape', 'note') else h for h in t['hook']]
    lens = dict(hook=bars('hook', spb, 2), sting=bars('sting', spb), proof=bars('proof', spb, 2), end=bars('end', spb))
    floor = dict(hook=(2 * 1.2, 2), sting=(2.2, 1), proof=(2 * 1.3, 2), end=(3.4, 1))   # (shortest seconds, states)
    while sum(lens.values()) * spb > CUT_MAX:
        # trim one bar from the slot with the most slack above its floor (beats stay whole bars)
        # half bars (2 beats): a whole bar overshoots on fast songs (pulse fell to 12.6 s with a 1.3 s/line hook)
        slack = {k: v * spb - floor[k][0] for k, v in lens.items() if v > 4 and (v - 2) * spb >= floor[k][0]}
        if not slack:
            # very slow songs: drop to half bars (2 beats) rather than run long
            k = max(lens, key=lambda k: lens[k] * spb - floor[k][0])
            lens[k] -= 2
            if lens[k] < 2:
                break
            continue
        lens[max(slack, key=slack.get)] -= 2
    while (sum(lens.values()) + 2) * spb <= CUT_MAX:                     # spare half bars go back to the hook (reading time)
        lens['hook'] += 2
    hb = lens['hook']
    sc = [S(w['hook'], hb, hook, rate=hb / 2, tin='cut', imgs=photos if wname == 'vhs' else ev['imgs'], **w.get('hookx', {})),
          S('sting', lens['sting'], [t['sting']], tin='flash', tier=1)]
    pb = lens['proof']
    sc.append(S('screen', pb, t['proof1']['cap'], rate=pb / 2, tin='cut', tier=1, **screen_x(t['proof1']['p'], w, tag=t['proof1']['tag'])))
    nb = lens['end']
    sc.append(S('fend', nb, t['end'] + ['PROJECT CONTINUITY FOR AI BUILDERS'], rate=nb, tin='dissolve', tier=1))
    start = song_window(d, hb, sum(s['beats'] for s in sc))             # the sting (bird) lands on the drop
    return dict(id=f'{tid}-{wname}-15s', topic=tid, song=w['song'], world=wname, start=start, fade=1.2, title=t['title'],
                scenes=sc, music=MUSIC, cut=True)


FILMS = [film(tid, wn) for tid in ALL for wn in ORDER] + [cutdown(tid, wn) for tid in ALL for wn in ORDER]
