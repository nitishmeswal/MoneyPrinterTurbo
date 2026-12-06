"""Stage 5 + 6 audio: a synthesized documentary underscore that follows the film's sections, collage foley
(paper, tape, stamps, typewriter, marker) from the layer events, narration on top, music ducked under the voice.

.venv\\Scripts\\python.exe voxstyle\\engine\\score.py <film_dir>  -> <film>/audio/mix.wav (+ music.wav, sfx.wav)
"""
import os
import subprocess
import sys

import numpy as np
from scipy import signal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import load  # noqa: E402

SR = 44100
rng = np.random.default_rng(7)


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def bp(x, lo, hi, order=2):
    sos = signal.butter(order, [lo, hi], btype="band", fs=SR, output="sos")
    return signal.sosfilt(sos, x)


def lp(x, hz, order=2):
    return signal.sosfilt(signal.butter(order, hz, fs=SR, output="sos"), x)


def hp(x, hz, order=2):
    return signal.sosfilt(signal.butter(order, hz, btype="high", fs=SR, output="sos"), x)


def env(n, a, d):
    """attack a s, then exponential decay with time constant d s"""
    t = np.arange(n) / SR
    return np.minimum(t / max(a, 1e-4), 1) * np.exp(-np.maximum(t - a, 0) / d)


# ------------------------------------------------------------------ instruments
def piano(f0, dur, vel=0.5, wobble=0.0):
    n = int((dur + 1.6) * SR)
    t = np.arange(n) / SR
    pitch = f0 * (1 + wobble * 0.006 * np.sin(2 * np.pi * 0.7 * t))
    ph = 2 * np.pi * np.cumsum(pitch) / SR
    out = np.zeros(n)
    for h, a in enumerate([1, 0.42, 0.2, 0.09, 0.05, 0.025], 1):
        out += a * np.sin(ph * h * (1 + 0.0004 * h * h)) * np.exp(-t * (0.9 + 0.75 * h))
    out *= np.minimum(t / 0.004, 1)
    rel = np.clip(1 - (t - dur) / 0.35, 0, 1)
    out *= np.where(t > dur, rel, 1)
    hammer = lp(rng.standard_normal(n), 1800) * np.exp(-t / 0.012) * 0.25
    return (out + hammer) * vel * 0.32


def pad(freqs, dur, vel=0.3, attack=1.4):
    n = int((dur + 1.5) * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for f in freqs:
        for det in (-0.07, 0.0, 0.08):
            ph = 2 * np.pi * f * (1 + det / 12) * t + rng.random() * 6
            for h in range(1, 7):
                out += np.sin(ph * h) / h ** 1.6
    out = lp(out, 1500)
    e = np.minimum(t / attack, 1) * np.where(t > dur, np.clip(1 - (t - dur) / 1.4, 0, 1), 1)
    return out * e * vel * 0.05


def pluck(f0, vel=0.4):
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    out = sum(a * np.sin(2 * np.pi * f0 * h * t) * np.exp(-t * (9 + 7 * h)) for h, a in enumerate([1, .5, .3, .15], 1))
    return out * np.minimum(t / 0.002, 1) * vel * 0.35


def hat(vel=0.2):
    n = int(0.06 * SR)
    return hp(rng.standard_normal(n), 7000) * env(n, 0.001, 0.012) * vel * 0.25


def crackle(n, density=6.0):
    x = np.zeros(n)
    k = rng.poisson(density * n / SR)
    idx = rng.integers(0, n, k)
    x[idx] = rng.standard_normal(k) * 0.5
    return hp(x, 1500) * 0.08 + lp(rng.standard_normal(n), 400) * 0.004


def note(name):
    names = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}
    octv = int(name[-1])
    return 440 * 2 ** ((names[name[:-1]] + 12 * (octv + 1) - 69) / 12)


CHORDS = [("A2", ["A3", "C4", "E4", "A4", "C5", "E5"]), ("F2", ["F3", "A3", "C4", "F4", "A4", "C5"]),
          ("C3", ["C4", "E4", "G4", "C5", "E5", "G5"]), ("G2", ["G3", "B3", "D4", "G4", "B4", "D5"])]
ARP = [0, 2, 4, 3, 5, 3, 2, 1]


def music(cues):
    total = cues["total"]
    N = int((total + 2) * SR)
    out = np.zeros((N, 2))
    bpm = 84
    beat = 60 / bpm
    order = ["open", "flash", "romance", "law", "wait", "kai", "wedding", "clauses", "cost", "chose", "quote", "end"]
    marks = sorted((cues[k], k) for k in order)

    def section(t):
        s = "open"
        for (a, k) in marks:
            if t >= a:
                s = k
        return s

    def put(x, t, pan=0.0, gain=1.0):
        i = int(t * SR)
        if i >= N:
            return
        x = x[:N - i] * gain
        out[i:i + len(x), 0] += x * (1 - pan) ** 0.5
        out[i:i + len(x), 1] += x * (1 + pan) ** 0.5

    t, bar = 0.0, 0
    while t < cues["end"]:
        sec = section(t)
        root, tones = CHORDS[bar % 4]
        flash = sec in ("flash", "romance", "law")
        sparse = sec in ("wait", "cost")
        for i in range(8):                                   # eighth-note arpeggio
            tt = t + i * beat / 2
            if tt >= cues["end"] or (cues["run"] <= tt < cues["run"] + 0.9):
                continue
            if sparse and i % 4:
                continue
            vel = {"open": .42, "flash": .40, "romance": .44, "law": .44, "wait": .34, "kai": .40, "wedding": .42,
                   "clauses": .40, "cost": .36, "chose": .40, "quote": .46}.get(sec, .4)
            put(piano(note(tones[ARP[i]]), beat * (2 if sparse else 0.9), vel * (1 if i % 2 == 0 else 0.8),
                      wobble=1.0 if flash else 0), tt, pan=(-0.25 if i % 2 else 0.25))
        if sec not in ("wait", "cost") and not (cues["run"] <= t < cues["run"] + 0.9):
            put(piano(note(root), beat * 3.5, 0.55), t)
        if sec in ("wait", "cost", "quote", "chose"):
            put(pad([note(x) for x in tones[:3]], beat * 4, 0.9 if sec != "quote" else 0.7), t)
        if sec in ("kai", "wedding", "clauses", "open"):
            for i in range(8):
                put(hat(0.35 if i % 2 else 0.2), t + i * beat / 2, pan=0.3)
        if sec in ("kai", "clauses"):
            for i in (0, 3, 6):
                put(pluck(note(tones[i % 3]) * 2, 0.35), t + i * beat / 2, pan=-0.3)
        if flash:
            n = int(beat * 4 * SR)
            c = crackle(n)
            put(c, t, gain=1.0)
        t += beat * 4
        bar += 1
    # resolution: C major chord rings out under the end card
    e = cues["end"]
    for i, x in enumerate(["C3", "G3", "C4", "E4", "G4", "C5"]):
        put(piano(note(x), 3.0, 0.5), e + 0.02 * i)
    put(pad([note("C3"), note("E3"), note("G3")], 2.6, 0.8, attack=0.3), e)
    # hard stop for the run beat: a low boom
    n = int(1.2 * SR)
    tt = np.arange(n) / SR
    boom = np.sin(2 * np.pi * (55 * np.exp(-tt * 1.5)) * tt) * env(n, 0.005, 0.35) * 0.5
    put(boom, cues["run"] + 0.02)
    # reverb
    ir_n = int(2.4 * SR)
    ir_t = np.arange(ir_n) / SR
    for ch in range(2):
        ir = rng.standard_normal(ir_n) * np.exp(-ir_t / 0.55)
        ir = lp(ir, 5000)
        ir /= np.abs(ir).sum() ** 0.5 * 30
        wet = signal.fftconvolve(out[:, ch], ir)[:N]
        out[:, ch] = out[:, ch] * 0.8 + wet * 0.6
    fade = np.ones(N)
    endi = int(total * SR)
    fade[endi - int(1.2 * SR):endi] = np.linspace(1, 0, int(1.2 * SR))
    fade[endi:] = 0
    return out * fade[:, None]


# ------------------------------------------------------------------ reel score (TOKEN BY TOKEN and other 9:16 series)
def kick(vel=1.0):
    n = int(0.42 * SR)
    t = np.arange(n) / SR
    f = 45 + 95 * np.exp(-t * 32)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.16)
    click = hp(rng.standard_normal(n), 3000) * env(n, 0.0005, 0.004) * 0.25
    return np.tanh((body + click) * 1.6) * 0.55 * vel


def snare(vel=1.0):
    n = int(0.3 * SR)
    t = np.arange(n) / SR
    noise = bp(rng.standard_normal(n), 900, 7000) * env(n, 0.001, 0.07)
    body = np.sin(2 * np.pi * 185 * t) * env(n, 0.001, 0.035)
    grit = bp(rng.standard_normal(n), 1100, 4000)
    clap = np.zeros(n)
    for k in (0, int(0.009 * SR), int(0.018 * SR)):       # three hands, a few ms apart
        e = np.zeros(n)
        e[k:] = env(n - k, 0.0005, 0.012)
        clap += grit * e
    return (noise * 0.45 + body * 0.35 + clap * 0.25) * 0.42 * vel


def bass(f0, dur, vel=0.5):
    n = int((dur + 0.1) * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f0 * t) + 0.25 * np.sin(4 * np.pi * f0 * t)
    x = np.tanh(x * 1.4) * np.minimum(t / 0.008, 1) * np.clip((dur - t) / 0.06, 0, 1)
    return lp(x, 700) * vel * 0.32


def riser(dur=1.2):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = rng.standard_normal(n)
    out = np.zeros(n)
    for i in range(8):                         # rising band of noise
        a, b = int(n * i / 8), int(n * (i + 1) / 8)
        lo = 300 * (1 + 12 * i / 8)
        out[a:b] = bp(x[a:b], lo, min(lo * 3, 16000))
    return out * (t / dur) ** 2 * 0.22


def impact():
    n = int(1.4 * SR)
    t = np.arange(n) / SR
    boom = np.sin(2 * np.pi * np.cumsum(38 + 70 * np.exp(-t * 9)) / SR) * env(n, 0.002, 0.45)
    hiss = lp(rng.standard_normal(n), 5000) * env(n, 0.001, 0.25) * 0.35
    return np.tanh((boom + hiss) * 1.4) * 0.5


def reel_music(cues):
    """Lo-fi hip-hop bed: keys + bass + swung drums. cues: total, end, drops [t], calm [[a, b]], bpm."""
    total = cues["total"]
    N = int((total + 2) * SR)
    out = np.zeros((N, 2))
    bpm = cues.get("bpm", 96)
    beat = 60 / bpm
    calm = cues.get("calm", [])
    drops = cues.get("drops", [])

    def is_calm(t):
        return any(a <= t < b for a, b in calm)

    def put(x, t, pan=0.0, gain=1.0):
        i = int(t * SR)
        if i >= N or i < 0:
            return
        x = x[:N - i] * gain
        out[i:i + len(x), 0] += x * (1 - pan) ** 0.5
        out[i:i + len(x), 1] += x * (1 + pan) ** 0.5

    prog = [("A2", ["G3", "C4", "E4", "A4"]), ("F2", ["E3", "A3", "C4", "F4"]),
            ("C3", ["E3", "G3", "B3", "D4"]), ("G2", ["F3", "B3", "D4", "G4"])]
    t, bar = 0.0, 0
    end = cues["end"]
    while t < end:
        root, tones = prog[bar % 4]
        c = is_calm(t)
        for k, x in enumerate(tones):                      # keys: soft chord on 1, ghost chord on the "and" of 2
            put(lp(piano(note(x), beat * 2.6, 0.30 if not c else 0.36), 2600), t + 0.012 * k, pan=-0.2 + 0.13 * k)
            put(lp(piano(note(x), beat * 0.8, 0.12), 2200), t + beat * 1.5 + 0.01 * k, pan=0.2 - 0.13 * k)
        if c:
            put(pad([note(x) for x in tones[:3]], beat * 4, 0.6), t)
        else:
            for pos, v in ((0, 1.0), (1.75, 0.7), (2, 0.95)):
                put(kick(v), t + pos * beat)
            for pos in (1, 3):
                put(snare(), t + pos * beat, pan=0.05)
            for i in range(8):
                sw = 0.58 if i % 2 else 0.0
                put(hat(0.55 if i % 2 else 0.85), t + (i + sw * 0.32) * beat / 2, pan=0.28)
            put(bass(note(root), beat * 1.4, 0.55), t)
            put(bass(note(root), beat * 0.5, 0.4), t + beat * 2.5)
            put(bass(note(root) * 1.5, beat * 0.9, 0.38), t + beat * 3)
        t += beat * 4
        bar += 1
    for d in drops:                                        # riser into each drop, then an impact on it
        put(riser(1.1), d - 1.1, gain=0.9)
        put(impact(), d, gain=0.9)
    root, tones = prog[0]
    for i, x in enumerate([root] + tones):                 # last chord rings under the end card
        put(piano(note(x), 1.8, 0.42), end + 0.015 * i)
    put(kick(1.0), end)
    out[:, 0] += crackle(N, 9) * 1.4                        # vinyl bed: paper-collage texture
    out[:, 1] += crackle(N, 9) * 1.4
    fade = np.ones(N)
    endi = int(total * SR)
    fade[endi - int(0.5 * SR):endi] = np.linspace(1, 0, int(0.5 * SR))
    fade[endi:] = 0
    return out * fade[:, None]


# ------------------------------------------------------------------ foley
def sfx_sound(kind):
    if kind == "impact":
        return impact() * 0.8
    if kind == "riser":
        return riser(1.0)
    if kind == "whoosh":
        n = int(0.45 * SR)
        t = np.arange(n) / SR
        x = rng.standard_normal(n)
        lo = bp(x, 300, 2500) * np.sin(np.pi * t / 0.45) ** 3
        hi = bp(x, 2500, 9000) * np.sin(np.pi * np.clip(t / 0.35, 0, 1)) ** 4
        return (lo * 0.5 + hi * 0.3) * 0.5
    if kind == "blip":
        n = int(0.08 * SR)
        t = np.arange(n) / SR
        return signal.square(2 * np.pi * 1320 * t) * env(n, 0.001, 0.025) * 0.06
    if kind == "ding":
        n = int(1.0 * SR)
        t = np.arange(n) / SR
        return sum(a * np.sin(2 * np.pi * f * t) for f, a in ((1568, 1), (3136, 0.35), (4704, 0.12))) * env(n, 0.002, 0.3) * 0.14
    if kind == "glitch":
        n = int(0.22 * SR)
        x = signal.square(2 * np.pi * np.repeat(rng.uniform(200, 2400, 12), n // 12 + 1)[:n] * np.arange(n) / SR)
        return x * (rng.random(n) > 0.3) * env(n, 0.001, 0.08) * 0.07
    if kind == "click":
        n = int(0.025 * SR)
        return bp(rng.standard_normal(n), 2000, 8000) * env(n, 0.0003, 0.004) * 0.35
    if kind in ("swish", "swish_out"):
        n = int(0.3 * SR)
        t = np.arange(n) / SR
        x = bp(rng.standard_normal(n), 700, 6000)
        e = np.sin(np.pi * np.clip(t / 0.3, 0, 1)) ** 2 if kind == "swish" else np.exp(-t / 0.08) * np.minimum(t / 0.03, 1)
        return x * e * 0.22
    if kind == "paper":
        n = int(0.22 * SR)
        x = bp(rng.standard_normal(n), 1200, 9000) * env(n, 0.005, 0.06)
        x += crackle(n, 300) * 3 * env(n, 0.002, 0.08)
        n2 = int(0.08 * SR)
        thud = np.sin(2 * np.pi * 140 * np.arange(n2) / SR) * env(n2, 0.002, 0.02) * 0.4
        x[:n2] += thud
        return x * 0.5
    if kind == "tape":
        n = int(0.2 * SR)
        x = crackle(n, 1600) * 6 * env(n, 0.01, 0.09) + bp(rng.standard_normal(n), 2500, 9000) * env(n, 0.005, 0.05) * 0.2
        return x * 0.5
    if kind == "pop":
        n = int(0.09 * SR)
        t = np.arange(n) / SR
        f = 900 * np.exp(-t * 14)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.03) * 0.3
    if kind == "stamp":
        n = int(0.4 * SR)
        t = np.arange(n) / SR
        thump = np.sin(2 * np.pi * np.cumsum(95 * np.exp(-t * 4)) / SR) * env(n, 0.002, 0.09)
        slap = lp(rng.standard_normal(n), 2500) * env(n, 0.001, 0.018)
        return (thump * 0.7 + slap * 0.5) * 0.8
    if kind == "marker":
        n = int(0.4 * SR)
        t = np.arange(n) / SR
        x = bp(rng.standard_normal(n), 2500, 6500) * (0.6 + 0.4 * np.sin(2 * np.pi * 22 * t))
        return x * np.sin(np.pi * t / 0.4) * 0.08
    if kind == "key":
        n = int(0.05 * SR)
        x = bp(rng.standard_normal(n), 1800, 5000) * env(n, 0.0005, 0.006)
        x += np.sin(2 * np.pi * (170 + rng.random() * 40) * np.arange(n) / SR) * env(n, 0.001, 0.012) * 0.5
        return x * (0.25 + rng.random() * 0.1)
    if kind == "tick":
        n = int(0.03 * SR)
        return np.sin(2 * np.pi * 2600 * np.arange(n) / SR) * env(n, 0.0005, 0.006) * 0.18
    if kind == "sadbeep":                                   # "wah-wah": deflated power reading
        out = []
        for f0, d, drop in ((392, 0.28, 0.0), (370, 0.28, 0.0), (349, 0.75, 0.12)):
            n = int(d * SR)
            t = np.arange(n) / SR
            f = f0 * (1 - drop * t / d) * (1 + 0.01 * np.sin(2 * np.pi * 6 * t))
            x = signal.sawtooth(2 * np.pi * np.cumsum(f) / SR) * np.minimum(t / 0.02, 1) * np.clip((d - t) / 0.06, 0, 1)
            out.append(lp(x, 1400) * 0.18)
        return np.concatenate(out)
    if kind == "fadeaway":
        n = int(1.6 * SR)
        t = np.arange(n) / SR
        x = sum(np.sin(2 * np.pi * f * t + rng.random() * 6) for f in (1320, 1760, 1980, 2640)) / 4
        return x * np.sin(np.pi * t / 1.6) ** 2 * 0.05
    return np.zeros(10)


def main():
    film_dir = sys.argv[1]
    f = load(film_dir)
    N = int((f.duration + 0.5) * SR)
    vo = np.zeros(N)
    for t, path in f.vo:
        x = decode(path)
        i = int(t * SR)
        vo[i:i + len(x)] += x[:N - i]
    fx = np.zeros((N, 2))
    last = {}
    for t, kind in sorted(f.sfx):
        if kind in ("key", "tick") and t - last.get(kind, -1) < 0.035:
            continue
        last[kind] = t
        x = sfx_sound(kind)
        i = int(t * SR)
        if i >= N:
            continue
        x = x[:N - i]
        pan = rng.uniform(-0.3, 0.3)
        fx[i:i + len(x), 0] += x * (1 - pan)
        fx[i:i + len(x), 1] += x * (1 + pan)
    mus = (reel_music(f.music) if f.music.get("style") == "reel" else music(f.music))[:N]
    if len(mus) < N:
        mus = np.pad(mus, ((0, N - len(mus)), (0, 0)))
    # duck the music under the narration (fast attack, slow release)
    e = np.abs(vo)
    e = signal.sosfilt(signal.butter(1, 8, fs=SR, output="sos"), e)
    e = e / (np.percentile(e[e > 1e-4], 95) + 1e-6)
    hold = np.maximum.accumulate(np.zeros(1))  # noqa: F841
    smooth = np.zeros_like(e)
    a_att, a_rel = np.exp(-1 / (0.03 * SR)), np.exp(-1 / (0.45 * SR))
    from scipy.signal import lfilter  # one-pole smoothing, release-dominant
    smooth = lfilter([1 - a_rel], [1, -a_rel], np.minimum(e, 1))
    smooth = np.maximum(smooth, lfilter([1 - a_att], [1, -a_att], np.minimum(e, 1)) * 0.8)
    gain = 1 - 0.55 * np.clip(smooth * 1.6, 0, 1)
    vo_n = vo / (np.abs(vo).max() + 1e-6) * 0.80
    mix = vo_n[:, None] + mus * 0.55 * gain[:, None] + fx * 0.9
    peak = np.abs(mix).max()
    mix = np.tanh(mix / max(peak, 1e-6) * 1.15) * 0.92
    d = os.path.join(film_dir, "audio")
    import wave

    def save(path, x):
        x = np.clip(x, -1, 1)
        if x.ndim == 1:
            x = np.stack([x, x], 1)
        with wave.open(path, "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((x * 32767).astype(np.int16).tobytes())
    save(os.path.join(d, "mix.wav"), mix)
    save(os.path.join(d, "music.wav"), mus / (np.abs(mus).max() + 1e-6) * 0.8)
    save(os.path.join(d, "sfx.wav"), fx / (np.abs(fx).max() + 1e-6) * 0.8)
    print("mix", os.path.join(d, "mix.wav"), f"{N / SR:.1f}s")


if __name__ == "__main__":
    main()
