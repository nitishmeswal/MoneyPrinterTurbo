"""ASMR sound design for the physics shorts: every sound is synthesised from the sim's real motion.

  rolling   filtered noise whose level follows the live balls' real speed (marbles on wood)
  tok       soft wooden knock per impact (pitch + level from the impact speed)
  whirr     low saw hum under everything
  pop       a crunchy bubble pop + a metal 'shing' when a ball dies
  slam      a deep thud for crushers / shakes
  heart     a slow heartbeat once only a few balls are left, a whoosh into the slow-motion finish
"""

from __future__ import annotations

import math

import numpy as np

from common import AUDIO, FPS, A

SR = A.SR


def _t(d):
    return np.arange(int(SR * d)) / SR


def lowpass(x, fc):
    """Gentle 12 dB/oct lowpass done in the frequency domain (numpy only)."""
    x = np.asarray(x, dtype=np.float64)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / (1 + (f / fc) ** 2), len(x))


def highpass(x, fc):
    return x - lowpass(x, fc)


def tok(v, rng):
    f = 700 + min(1.0, v / 1800) * 700 + rng.uniform(-60, 60)
    t = _t(0.09)
    body = np.sin(2 * np.pi * f * t) * np.exp(-t * 55) + 0.5 * np.sin(2 * np.pi * f * 2.7 * t) * np.exp(-t * 90)
    click = rng.standard_normal(len(t)) * np.exp(-t * 900) * 0.4
    return (body + click) * 0.5


def pop(rng):
    t = _t(0.5)
    sweep = np.sin(2 * np.pi * np.cumsum(900 * np.exp(-t * 30) + 220) / SR) * np.exp(-t * 26)
    crunch = highpass(rng.standard_normal(len(t)), 2500) * np.exp(-t * 60) * 0.7
    shing = sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * a for f, a in ((2630, 0.25), (3910, 0.18), (5270, 0.12), (6880, 0.08)))
    shing = shing * np.exp(-t * 7) * np.minimum(1, t / 0.004)
    return sweep * 0.7 + crunch + shing * 0.6


def slam(rng):
    t = _t(0.7)
    boom = np.sin(2 * np.pi * (48 + 40 * np.exp(-t * 20)) * t) * np.exp(-t * 6)
    grit = lowpass(rng.standard_normal(len(t)), 900) * np.exp(-t * 14) * 1.5
    clank = sum(np.sin(2 * np.pi * f * t) for f in (430, 1170, 2210)) * np.exp(-t * 18) * 0.12
    return boom + grit + clank


def heart():
    t = _t(0.5)
    beat = np.sin(2 * np.pi * (52 + 20 * np.exp(-t * 30)) * t) * np.exp(-t * 16)
    return beat + np.concatenate([np.zeros(int(SR * 0.17)), beat[: len(t) - int(SR * 0.17)] * 0.6])


def whoosh(d, rng):
    t = _t(d)
    n = rng.standard_normal(len(t))
    env = np.sin(np.pi * np.minimum(1, t / d)) ** 2
    return (lowpass(n, 2500) - lowpass(n, 300)) * env * 1.4


def bed(seconds, rng):
    """A soft saw whirr + room tone, stereo-ready mono."""
    t = _t(seconds)
    hum = sum(np.sign(np.sin(2 * np.pi * f * t + p)) * a for f, a, p in ((96, 0.5, 0), (143.5, 0.3, 1.0), (191, 0.15, 2.0)))
    hum = lowpass(hum, 420) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.31 * t))
    room = lowpass(rng.standard_normal(len(t)), 600) * 0.25
    return hum * 0.5 + room


def sound(spec, w, tm, P, total_s, slows=()):
    rng = np.random.default_rng(spec.get("seed0", 7))
    n = int(SR * total_s) + SR
    mix = A.Mix(total_s + 1)
    m = spec.get("music", {})
    A.music_bed(mix, total_s, bpm=84, root=m.get("root", 47), mode="minor", hit=P, gain=0.11, style="soft", seed=spec.get("seed0", 7) % 97)

    vf = len(tm)
    # rolling: live race balls' speed per video frame
    roll = np.zeros(vf)
    for e in w.items:
        if e["k"] != "ball" or e["m"] != "plastic" or not e["t"]:
            continue
        xs = np.array(e["t"][0::2], float) / 2
        ys = np.array(e["t"][1::2], float) / 2
        sp = np.hypot(np.diff(xs), np.diff(ys)) * FPS  # px/s per sim frame
        b0 = e["b0"]
        for i, s in enumerate(tm):
            k = int(s) - b0
            if 0 <= k < len(sp):
                roll[i] += min(1.0, sp[k] / 700) * (0.35 if any(a <= s < b for a, b, _ in slows) else 1.0)
    env = np.interp(np.arange(n) / SR, np.arange(vf) / FPS, np.minimum(roll / 3.0, 1.0) ** 0.8)
    noise = rng.standard_normal(n)
    rolling = highpass(lowpass(noise, 1600), 140) * env * (0.8 + 0.2 * np.sin(2 * np.pi * 23 * np.arange(n) / SR))
    mix.add(rolling.astype(np.float32), 0.0, 0.5, limit=False)
    mix.add(bed(total_s, rng).astype(np.float32), 0.0, 0.07, limit=False)

    def vt(simf):
        lo, hi = 0, vf - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if tm[mid] < simf:
                lo = mid + 1
            else:
                hi = mid
        return lo / FPS

    seen = {}
    for f, kind, args, gain in w.cues:
        t = vt(f)
        key = (round(t * 40), kind)
        if seen.get(key, 0) >= 2:
            continue
        seen[key] = seen.get(key, 0) + 1
        if kind in ("tick", "thud", "brick"):
            v = 300 + gain * 4000
            mix.add(tok(v, rng).astype(np.float32), t, min(0.5, 0.12 + gain * 0.9), pan=float(rng.uniform(-0.3, 0.3)))
        elif kind in ("pop", "crack"):
            mix.add(pop(rng).astype(np.float32), t, 0.55, pan=float(rng.uniform(-0.25, 0.25)))
        elif kind == "ding":
            mix.add(A.tone("bell", 84), t, 0.28)
            mix.add(A.tone("bell", 91), t + 0.07, 0.2)
    for ev in w.events:
        if ev[1] == "shake":
            mix.add(slam(rng).astype(np.float32), vt(ev[0]), 0.5)
    # tension: heartbeat from when 3 or fewer race balls are still rolling, until the payoff
    deaths = sorted(e["b1"] for e in w.items if e["k"] == "ball" and e["m"] == "plastic" and e["b1"] is not None)
    if len(deaths) >= 7:
        t0 = vt(deaths[6])
        t = t0
        while t < P - 0.3:
            mix.add(heart().astype(np.float32), t, 0.45, limit=False)
            t += 0.9
    for a, b, _ in slows:
        ta = vt(a)
        mix.add(whoosh(1.4, rng).astype(np.float32), max(0, ta - 1.0), 0.5)
    mix.add(A.sting(64, 2), P, 0.5)
    mix.write(AUDIO / f"{spec['id']}.wav", total_s)
