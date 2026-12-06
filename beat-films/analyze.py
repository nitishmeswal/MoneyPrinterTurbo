"""Beat + structure analysis for the beat-films (one JSON per song).

    .venv\\Scripts\\python.exe beat-films\\analyze.py            # all songs in motion/public/songs
    .venv\\Scripts\\python.exe beat-films\\analyze.py 07-instant-crush

What it measures (everything the video engine syncs to):
  beats    the pulse, in seconds. librosa's tracker on the percussive part of the mix, then cleaned:
           gaps filled, extended back to 0 and forward to the end (so beatless intros still have a
           grid), and folded into a 85-170 BPM "video pulse" (a 75 BPM rap beat gets half-beats).
  down     the bar phase (0-3): which beats are the ONE, chosen by kick energy on each phase.
  bars     bar start beat indices, bar energy.
  sections musical sections on the bar grid, from a novelty curve (self-similarity of timbre +
           harmony per bar) plus energy jumps, snapped to 2/4-bar phrases, labelled
           intro / calm / mid / build / drop / high / break / outro.
  hits     real transients (onset peaks, top 8%) and impacts (kick peaks, top 3%) for shakes/flashes
           that land where the music actually hits, even off the grid.
  mutes    beats where the mix drops out (pre-drop silences) so the picture can black out with it.
  env      per video frame (30 fps): rms, low (<150 Hz), mid, high (>2.5 kHz), onset; ints 0-99.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import librosa

HERE = Path(__file__).resolve().parent
SONGS = HERE / 'motion' / 'public' / 'songs'
OUT = HERE / 'analysis'
PLANS = HERE / 'motion' / 'src' / 'plans'
FF = HERE.parent / '.venv' / 'Lib' / 'site-packages' / 'imageio_ffmpeg' / 'binaries' / 'ffmpeg-win-x86_64-v7.1.exe'
SR = 22050
FPS = 30
HOP_V = SR // FPS  # 735 -> exactly one analysis frame per video frame
HOP = 512


def load(path: Path) -> np.ndarray:
    raw = subprocess.run([str(FF), '-v', 'error', '-i', str(path), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def norm01(x: np.ndarray, lo=5, hi=98) -> np.ndarray:
    a, b = np.percentile(x, lo), np.percentile(x, hi)
    return np.clip((x - a) / max(1e-9, b - a), 0, 1)


def clean_beats(beats: np.ndarray, dur: float) -> tuple[np.ndarray, float]:
    ibi = float(np.median(np.diff(beats))) if len(beats) > 8 else 0.5
    out = [beats[0]]
    for b in beats[1:]:
        gap = b - out[-1]
        if gap > 1.6 * ibi:  # fill dropouts with an even grid
            n = int(round(gap / ibi))
            out += list(out[-1] + np.arange(1, n) * gap / n)
        if gap > 0.45 * ibi:
            out.append(b)
    b = np.array(out)
    head = list(np.arange(b[0] - ibi, -1e-6, -ibi)[::-1])
    tail = list(np.arange(b[-1] + ibi, dur - 0.05, ibi))
    return np.array(head + list(b) + tail), ibi


def fold_pulse(beats: np.ndarray, ibi: float, low_at_beat: np.ndarray) -> tuple[np.ndarray, float]:
    bpm = 60 / ibi
    if bpm < 85:  # half-time feel: add the off-beats so the picture has a usable pulse
        mids = (beats[:-1] + beats[1:]) / 2
        return np.sort(np.concatenate([beats, mids])), ibi / 2
    if bpm > 170:  # double-time tracker: keep the stronger phase
        even, odd = low_at_beat[0::2].mean(), low_at_beat[1::2].mean()
        return beats[0::2] if even >= odd else beats[1::2], ibi * 2
    return beats, ibi


def at_frames(x: np.ndarray, times: np.ndarray, sr=SR, hop=HOP) -> np.ndarray:
    idx = np.clip(np.round(times * sr / hop).astype(int), 0, len(x) - 1)
    return x[idx]


def beat_mean(x: np.ndarray, beats: np.ndarray, dur: float, sr=SR, hop=HOP) -> np.ndarray:
    edges = np.concatenate([beats, [dur]])
    f = np.clip(np.round(edges * sr / hop).astype(int), 0, len(x))
    return np.array([x[f[i]:max(f[i] + 1, f[i + 1])].mean() for i in range(len(beats))])


def checker_novelty(F: np.ndarray, k: int) -> np.ndarray:
    """Foote novelty on a cosine self-similarity matrix of per-bar features."""
    Fn = F / (np.linalg.norm(F, axis=1, keepdims=True) + 1e-9)
    S = Fn @ Fn.T
    n = len(S)
    g = np.outer(np.r_[-np.ones(k), np.ones(k)], np.r_[-np.ones(k), np.ones(k)]) * -1
    w = np.exp(-0.5 * ((np.arange(2 * k) - k + 0.5) / (k * 0.6)) ** 2)
    g = g * np.outer(w, w)
    pad = np.pad(S, k, mode='edge')
    nov = np.array([(pad[i:i + 2 * k, i:i + 2 * k] * g).sum() for i in range(n)])
    return np.maximum(0, nov - np.median(nov))


def analyze(sid: str) -> dict:
    y = load(SONGS / f'{sid}.mp3')
    dur = len(y) / SR
    y_h, y_p = librosa.effects.hpss(y)

    # ---- pulse
    oenv = librosa.onset.onset_strength(y=y_p, sr=SR, hop_length=HOP, aggregate=np.median)
    tempo, bf = librosa.beat.beat_track(onset_envelope=oenv, sr=SR, hop_length=HOP, tightness=120, units='frames')
    raw_beats = librosa.frames_to_time(bf, sr=SR, hop_length=HOP)
    beats, ibi = clean_beats(raw_beats, dur)

    mel = librosa.feature.melspectrogram(y=y, sr=SR, hop_length=HOP, n_mels=64, fmax=11000)
    mdb = librosa.power_to_db(mel, ref=np.max)
    mf = librosa.mel_frequencies(n_mels=64, fmax=11000)
    low_on = np.maximum(0, np.diff(mdb[mf < 150].mean(0), prepend=mdb[mf < 150].mean(0)[0]))
    low_at = np.array([low_on[max(0, i - 2):i + 3].max() for i in np.clip(np.round(beats * SR / HOP).astype(int), 0, len(low_on) - 1)])
    beats, ibi = fold_pulse(beats, ibi, low_at)
    low_at = np.array([low_on[max(0, i - 2):i + 3].max() for i in np.clip(np.round(beats * SR / HOP).astype(int), 0, len(low_on) - 1)])
    beats = beats[beats < dur - 0.02]
    nb = len(beats)

    # ---- bar phase: the ONE is where the kick is strongest on average
    scores = [low_at[p::4].mean() + 0.35 * low_at[p::8].mean() for p in range(4)]
    phase = int(np.argmax(scores))
    bar_starts = list(range(phase, nb, 4))
    if phase > 0:
        bar_starts = [0] + bar_starts  # pickup bar

    # ---- energy
    rms = librosa.feature.rms(y=y, hop_length=HOP)[0]
    rdb = librosa.amplitude_to_db(rms + 1e-6)
    e_frame = norm01(rdb, 3, 97)
    e_beat = beat_mean(e_frame, beats, dur)
    lowband = norm01(mdb[mf < 150].mean(0), 3, 98)
    low_beat = beat_mean(lowband, beats, dur)

    # ---- per-bar features -> novelty -> sections
    mfcc = librosa.feature.mfcc(S=mdb, n_mfcc=14)[1:]
    chroma = librosa.feature.chroma_stft(y=y_h, sr=SR, hop_length=HOP)
    bars_t = np.array([beats[b] for b in bar_starts] + [dur])
    bf_ = np.clip(np.round(bars_t * SR / HOP).astype(int), 0, mdb.shape[1])
    highband = norm01(mdb[mf > 2500].mean(0), 3, 98)
    feats, bar_e = [], []
    for i in range(len(bar_starts)):
        a, b = bf_[i], max(bf_[i] + 1, bf_[i + 1])
        feats.append(np.r_[mfcc[:, a:b].mean(1) / 40, chroma[:, a:b].mean(1), [e_frame[a:b].mean() * 2, lowband[a:b].mean() * 2, highband[a:b].mean() * 2]])
        bar_e.append(0.5 * e_frame[a:b].mean() + 0.25 * lowband[a:b].mean() + 0.25 * highband[a:b].mean())
    feats = np.array(feats)
    # loud modern masters are flat in RMS: rescale per song so the quietest bars are ~0 and the loudest ~1
    bar_e = norm01(np.array(bar_e), 4, 96)
    nbars = len(bar_starts)
    nov = (checker_novelty(feats, k=4) + 0.6 * checker_novelty(feats, k=8)) if nbars > 18 else np.zeros(nbars)
    nov = nov / (nov.max() + 1e-9)
    ejump = np.abs(np.diff(bar_e, prepend=bar_e[0]))
    score = nov + 1.6 * np.clip(ejump - 0.12, 0, None)
    cands = [i for i in range(2, nbars - 1) if score[i] >= score[max(0, i - 2):i + 3].max() and score[i] > 0.2]
    # snap to even bars when nearly as good (phrases are 2/4/8 bars)
    snapped = []
    for i in cands:
        if i % 2 and i + 1 < nbars and score[i + 1] >= 0.7 * score[i]:
            i += 1
        elif i % 2 and score[i - 1] >= 0.7 * score[i]:
            i -= 1
        snapped.append(i)
    bounds = sorted(set([0] + snapped + [nbars]))
    # merge sections shorter than 4 bars into the neighbour that sounds closer
    changed = True
    while changed and len(bounds) > 2:
        changed = False
        for j in range(len(bounds) - 1):
            if bounds[j + 1] - bounds[j] < 4:
                if j == 0:
                    del bounds[1]
                elif j == len(bounds) - 2:
                    del bounds[-2]
                else:
                    el = bar_e[bounds[j - 1]:bounds[j]].mean(); er = bar_e[bounds[j + 1]:bounds[j + 2]].mean(); ec = bar_e[bounds[j]:bounds[j + 1]].mean()
                    del bounds[j if abs(ec - el) < abs(ec - er) else j + 1]
                changed = True
                break
    # split sections longer than 16 bars at their best phrase point (a multiple of 4 bars in)
    out_b = [bounds[0]]
    for j in range(len(bounds) - 1):
        a, b = bounds[j], bounds[j + 1]
        stack = [(a, b)]
        pieces = []
        while stack:
            x, z = stack.pop()
            if z - x <= 16:
                pieces.append((x, z))
                continue
            opts = [x + k for k in range(4, z - x - 3, 4)]
            m = max(opts, key=lambda i: score[i] + 0.15 * (i - x == 8 or z - i == 8))
            stack += [(x, m), (m, z)]
        out_b += sorted(p[1] for p in pieces)
    bounds = sorted(set(out_b))

    secs = []
    for j in range(len(bounds) - 1):
        a, b = bounds[j], bounds[j + 1]
        ba = bar_starts[a]
        bb = bar_starts[b] if b < nbars else nb
        e = float(bar_e[a:b].mean())
        first = float(bar_e[a:min(b, a + 2)].mean())
        last = float(bar_e[max(a, b - 2):b].mean())
        secs.append({'a': ba, 'b': bb, 't0': round(float(beats[ba]), 3), 't1': round(float(beats[bb]) if bb < nb else dur, 3), 'e': round(e, 3), 'slope': round(last - first, 3)})

    es = np.array([s['e'] for s in secs])
    hi_q, lo_q = np.percentile(es, 68), np.percentile(es, 32)
    for j, s in enumerate(secs):
        prev = secs[j - 1]['e'] if j else 0.0
        nxt = secs[j + 1]['e'] if j + 1 < len(secs) else 0.0
        kind = 'high' if s['e'] >= max(hi_q, 0.55) else 'calm' if s['e'] <= min(lo_q, 0.45) else 'mid'
        if kind == 'high' and s['e'] - prev >= 0.2:
            kind = 'drop'
        elif kind != 'high' and nxt - s['e'] >= 0.2 and (s['slope'] > 0.03 or kind == 'mid'):
            kind = 'build'
        elif kind != 'high' and prev - s['e'] >= 0.25 and j > 0:
            kind = 'break'
        if j == 0 and kind not in ('high', 'drop'):
            kind = 'intro'
        if j == len(secs) - 1 and len(secs) > 2 and s['e'] < prev - 0.05:
            kind = 'outro'
        s['kind'] = kind
    drops = [s for s in secs if s['kind'] == 'drop'] or sorted(secs, key=lambda s: -s['e'])[:1]
    big = max(drops, key=lambda s: s['e'] - (secs[secs.index(s) - 1]['e'] if secs.index(s) else 0))

    # ---- real hits
    on_all = librosa.onset.onset_strength(y=y, sr=SR, hop_length=HOP)
    pk = librosa.util.peak_pick(on_all, pre_max=3, post_max=3, pre_avg=8, post_avg=8, delta=0.3, wait=5)
    thr = np.percentile(on_all[pk], 92) if len(pk) else 1e9
    hits = librosa.frames_to_time(pk[on_all[pk] >= thr], sr=SR, hop_length=HOP)
    lpk = librosa.util.peak_pick(low_on, pre_max=4, post_max=4, pre_avg=10, post_avg=10, delta=0.5, wait=8)
    lthr = np.percentile(low_on[lpk], 97) if len(lpk) else 1e9
    impacts = librosa.frames_to_time(lpk[low_on[lpk] >= lthr], sr=SR, hop_length=HOP)

    # ---- mutes: beats where the mix falls away (pre-drop silences)
    mutes = []
    for i in range(nb):
        loc = np.median(e_beat[max(0, i - 8):i + 9])
        if e_beat[i] < 0.45 * loc and loc > 0.35:
            mutes.append(i)

    # ---- per video frame envelopes
    melv = librosa.feature.melspectrogram(y=y, sr=SR, hop_length=HOP_V, n_mels=48, fmax=11000)
    mv = librosa.power_to_db(melv, ref=np.max)
    mfv = librosa.mel_frequencies(n_mels=48, fmax=11000)
    nfr = int(np.ceil(dur * FPS))

    def pack(v: np.ndarray) -> str:
        """0..1 per frame -> one char per frame, 64 levels (chr 48..111)."""
        v = np.resize(np.clip(v, 0, 1), nfr)
        return ''.join(chr(48 + int(round(x * 63))) for x in v)

    def band(m):
        return pack(norm01(m.mean(0), 3, 99))
    rmsv = norm01(librosa.amplitude_to_db(librosa.feature.rms(y=y, hop_length=HOP_V)[0] + 1e-6), 3, 98)
    onv = librosa.onset.onset_strength(y=y_p, sr=SR, hop_length=HOP_V)
    onv = np.clip(onv / (np.percentile(onv, 99) + 1e-9), 0, 1)
    # 12 spectrum bands for visualizers: each band normalised on its own so the treble moves as much as the bass
    edges = np.array_split(np.arange(48), 12)
    env = {
        'rms': pack(rmsv),
        'low': band(mv[mfv < 150]),
        'mid': band(mv[(mfv >= 150) & (mfv < 2500)]),
        'high': band(mv[mfv >= 2500]),
        'onset': pack(onv),
        'spec': [pack(norm01(mv[e].mean(0), 8, 99.5)) for e in edges],
    }
    return {
        'id': sid, 'duration': round(dur, 3), 'bpm': round(60 / ibi, 2), 'trackerBpm': round(float(np.atleast_1d(tempo)[0]), 2),
        'beats': [round(float(b), 3) for b in beats], 'phase': phase, 'bars': bar_starts,
        'barE': [round(float(x), 3) for x in bar_e],
        'beatE': [round(float(x), 3) for x in e_beat], 'beatLow': [round(float(x), 3) for x in low_beat],
        'sections': secs, 'bigDrop': big['t0'], 'bigDropBeat': big['a'],
        'hits': [round(float(h), 3) for h in hits], 'impacts': [round(float(h), 3) for h in impacts],
        'mutes': mutes, 'env': env,
    }


def summary(d: dict) -> str:
    lines = [f"{d['id']}: {d['duration']:.1f}s  {d['bpm']} bpm (tracker {d['trackerBpm']})  beats {len(d['beats'])}  phase {d['phase']}  big drop {d['bigDrop']:.1f}s  hits {len(d['hits'])} impacts {len(d['impacts'])} mutes {len(d['mutes'])}"]
    for s in d['sections']:
        m, x = divmod(s['t0'], 60)
        lines.append(f"   {int(m)}:{x:05.2f}  {s['kind']:<6} e={s['e']:.2f} slope={s['slope']:+.2f}  beats {s['a']}-{s['b']}")
    return '\n'.join(lines)


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    ids = sys.argv[1:] or sorted(p.stem for p in SONGS.glob('*.mp3'))
    for sid in ids:
        d = analyze(sid)
        (OUT / f'{sid}.json').write_text(json.dumps(d, separators=(',', ':')), encoding='utf-8')
        print(summary(d), flush=True)
