"""DOOM NOTE film player: shots made of painted plates (limited animation, like TV anime): mouth flaps, blinks,
slow camera pushes, speed lines, flashes, inner-monologue grading. Voices via edge-tts, orchestral-ish synth score."""

from __future__ import annotations

import os
import random
import subprocess
import sys
import time
from types import SimpleNamespace

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "pastdue", "engine"))
import audio  # noqa: E402  (shared voice cache + mixer)
import art  # noqa: E402

FPS = 24
RAW = r"D:\doomnote-raw"
os.makedirs(RAW, exist_ok=True)
SR = audio.SR

VOICES = dict(
    kai=SimpleNamespace(name="Kai", voice="en-US-AndrewMultilingualNeural", rate="+4%", pitch="+2Hz", fx="", col=(255, 236, 200)),
    zed=SimpleNamespace(name="Zed", voice="en-GB-RyanNeural", rate="-8%", pitch="-6Hz", fx="", col=(200, 230, 255)),
    mort=SimpleNamespace(name="Mort", voice="en-US-ChristopherNeural", rate="-6%", pitch="-22Hz", fx="", col=(214, 196, 255)),
    mom=SimpleNamespace(name="Mom", voice="en-US-JennyNeural", rate="+0%", pitch="+0Hz", fx="", col=(255, 210, 220)),
    bar=SimpleNamespace(name="Barista", voice="en-AU-NatashaNeural", rate="-6%", pitch="-4Hz", fx="", col=(200, 255, 220)),
    nar=SimpleNamespace(name="Narrator", voice="en-GB-ThomasNeural", rate="-12%", pitch="-14Hz", fx="", col=(240, 236, 230)),
)


# ------------------------------------------------------------------ score
def _env(n, attack, release):
    e = np.ones(n)
    a, r = min(n, int(SR * attack)), min(n, int(SR * release))
    if a:
        e[:a] = np.linspace(0, 1, a)
    if r:
        e[-r:] *= np.linspace(1, 0, r)
    return e


def _tone(m, dur, harm, attack=0.02, release=0.1, vib=0.0, detune=0.0):
    n = int(SR * dur)
    t = np.arange(n) / SR
    f = audio.hz(m) * (1 + detune)
    ph = 2 * np.pi * f * t + (vib * np.sin(2 * np.pi * 5.2 * t) if vib else 0)
    x = sum(a * np.sin(ph * (k + 1)) for k, a in enumerate(harm))
    return x * _env(n, attack, release) / (sum(harm) or 1)


ORG = [1, 0.5, 0.35, 0.2, 0.12]
SAW = [1 / k for k in range(1, 10)]
CHO = [1, 0.6, 0.25, 0.4, 0.12, 0.06]


def choir(m, dur):
    return (_tone(m, dur, CHO, 0.45, 0.6, vib=0.35, detune=0.004) + _tone(m, dur, CHO, 0.5, 0.6, vib=0.3, detune=-0.004)) * 0.5


def bell(m, dur=3.0):
    n = int(SR * dur)
    t = np.arange(n) / SR
    f = audio.hz(m)
    return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) for r, a, d in
               ((1, 1, 1.2), (2.76, 0.5, 2.0), (5.4, 0.3, 3.2), (8.93, 0.15, 5.0))) * 0.5


def timp(m=38):
    n = int(SR * 0.9)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * audio.hz(m) * t * (1 + 0.3 * np.exp(-t * 18))) * np.exp(-t * 5) + audio.noise(0.9, 16, 5, 1) * 0.3


def pluck(m, dur=0.25):
    n = int(SR * dur)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * audio.hz(m) * t) + 0.3 * np.sin(4 * np.pi * audio.hz(m) * t)) * np.exp(-t * 14) * 0.7


PROG = [(38, (0, 3, 7)), (34, (0, 4, 7)), (31, (0, 3, 7)), (33, (0, 4, 7))]     # Dm  Bb  Gm  A


def score(mood: str, dur: float) -> np.ndarray:
    n = int(SR * (dur + 4))
    out = np.zeros(n)

    def put(x, t, g):
        a = int(t * SR)
        if a < n:
            x = x[: n - a]
            out[a:a + len(x)] += x * g

    if mood == "dread":
        beat, bar = 1.0, 0
        t = 0.0
        while t < dur:
            root, ch = PROG[bar % 4]
            put(_tone(root, 4.2, ORG, 0.3, 0.8), t, 0.9)
            for c in ch:
                put(choir(root + 24 + c, 4.2), t, 0.34)
            if bar % 2 == 0:
                put(bell(root + 36), t, 0.5)
            for b in range(4):
                put(audio.noise(0.03, 90, 2, b), t + b * beat, 0.16)
            t += 4 * beat
            bar += 1
    elif mood == "epic":
        s8, k = 60 / 152 / 2, 0
        t = 0.0
        while t < dur:
            bar, pos = divmod(k, 8)
            root, ch = PROG[bar % 4]
            seq = [0, ch[2], 12, ch[2], ch[1], ch[2], 12, ch[2]]
            put(_tone(root + 12 + seq[pos], s8 * 1.05, SAW, 0.01, 0.05), t, 0.55)
            put(_tone(root + 24 + seq[(pos + 4) % 8], s8 * 1.05, SAW, 0.01, 0.05), t, 0.28)
            if pos == 0:
                for c in ch:
                    put(choir(root + 36 + c, s8 * 8.4), t, 0.3)
                put(timp(root), t, 0.9)
                if bar % 4 == 0:
                    put(bell(root + 36), t, 0.5)
            if pos in (4, 6, 7) and bar % 2:
                put(timp(root), t, 0.5)
            t += s8
            k += 1
    elif mood == "comedy":
        s8, k = 60 / 112 / 2, 0
        chords = [(48, (0, 4, 7)), (53, (0, 4, 7)), (55, (0, 4, 7)), (48, (0, 4, 7))]
        t = 0.0
        while t < dur:
            bar, pos = divmod(k, 8)
            root, ch = chords[bar % 4]
            if pos in (0, 4):
                put(pluck(root - 12 + (7 if pos == 4 else 0), 0.3), t, 0.9)
            if pos in (2, 6):
                for c in ch:
                    put(pluck(root + 12 + c, 0.18), t, 0.35)
            if (bar % 2, pos) in ((1, 5), (1, 7)):
                put(pluck(root + 24 + ch[1], 0.2), t, 0.4)
            t += s8
            k += 1
    return out[: int(SR * dur)]


audio.score = score  # the shared mixer calls audio.score(mood, dur)


def _add(*xs):
    out = np.zeros(max(len(x) for x in xs))
    for x in xs:
        out[: len(x)] += x
    return out


def sfx(name):
    if name == "bell":
        return bell(74, 3.5)
    if name == "hit":
        return _add(timp(34) * 1.3, audio.noise(0.5, 9, 3, 2) * 0.5)
    if name == "scratch":
        return np.concatenate([audio.noise(0.09, 14, 3, i) * 0.7 for i in range(9)])
    if name == "crunch":
        return np.concatenate([audio.noise(0.07, 30, 2, 3), np.zeros(1500), audio.noise(0.12, 16, 4, 4)]) * 1.5
    if name == "whoosh":
        n = int(SR * 0.5)
        return audio.noise(0.5, 0.1, 6, 5) * np.sin(np.linspace(0, np.pi, n)) ** 2
    if name == "door":
        return np.concatenate([audio.noise(0.3, 6, 12, 6) * 0.6, audio.square(40, 0.1, 0.5, 30)])
    if name == "sting":
        return _add(sum(_tone(m, 1.6, SAW, 0.01, 1.2) for m in (50, 57, 62, 65)) * 0.8, timp(38))
    return audio.sfx(name)


def echo(x):
    """Inner-monologue voice: a little hall."""
    out = np.concatenate([x, np.zeros(int(SR * 0.6))])
    for d, g in ((0.11, 0.42), (0.23, 0.26), (0.37, 0.14)):
        k = int(SR * d)
        out[k:k + len(x)] += x * g
    return out * 0.85


# ------------------------------------------------------------------ timeline
class Shot:
    def __init__(self, film, bg, chars, light, cam, music, bgp, flash, focus):
        self.film, self.bg, self.bgp = film, bg, bgp or {}
        self.chars0 = {c["key"]: dict(c) for c in chars}
        self.light0, self.cam, self.music, self.flash, self.focus = light, cam, music, flash, focus
        self.cues, self.sounds, self.t, self.lines = [], [], 0.0, 0

    def hold(self, d, **upd):
        if upd:
            self.cues.append((self.t, dict(upd)))
        self.t += d
        return self

    def sfx(self, name, gain=0.5, dt=0.0):
        self.sounds.append((self.t + dt, "fx", name, gain))
        return self

    def song(self, mood):
        self.sounds.append((self.t, "song", mood, 1.0))
        return self

    def say(self, who, line, emo=None, inner=False, gap=0.3, spoken=None, **upd):
        """upd: light=, fx=, shake=, emos={key: emo}, props={key: prop}"""
        v = VOICES[who]
        wav = audio.tts(spoken or line, v)
        if inner:
            wav = echo(wav)
        dur = len(wav) / SR - (0.5 if inner else 0)
        mouth = audio.mouth(wav, FPS)
        t0 = self.t
        self.sounds.append((t0, "voice", wav, 1.0))
        self.lines += 1
        first = dict(upd)
        first["sub"] = (("(" + line + ")") if inner else line, v.col, inner)
        first["inner"] = inner
        if emo:
            first.setdefault("emos", {})[who] = emo
        self.cues.append((t0, first))
        if not inner and who in self.chars0:
            last = -1
            for i in range(int(dur * FPS)):
                if mouth[i] != last:
                    self.cues.append((t0 + i / FPS, dict(talk=(who, mouth[i]))))
                    last = mouth[i]
        self.cues.append((t0 + dur + 0.05, dict(talk=(who, 0), sub=None, inner=False)))
        self.t = t0 + dur + gap
        return self


class Film:
    def __init__(self, code):
        self.code, self.shots = code, []

    def shot(self, bg, chars=(), light="normal", cam=(1.0, 1.06), music=None, flash=False, focus=None, **bgp) -> Shot:
        s = Shot(self, bg, chars, light, cam, music, bgp, flash, focus)
        self.shots.append(s)
        return s

    def card(self, text, head="What if...", dur=3.2, vo=None):
        s = self.shot("card", cam=(1.0, 1.05), music="dread", flash=True, text=text, head=head)
        s.sfx("bell", 0.5)
        if vo:
            s.hold(0.3).say("nar", vo, gap=0.5)
            s.cues = [(t, {k: v for k, v in c.items() if k != "sub"}) for t, c in s.cues]   # the card is the caption
        else:
            s.hold(dur)
        return s

    @property
    def duration(self):
        return sum(s.t for s in self.shots)

    # ------------------------------------------------------------ render
    def build(self, out_path, stills=None):
        total = self.duration
        print(f"{self.code}: {len(self.shots)} shots, {total / 60:.2f} min, {sum(s.lines for s in self.shots)} lines", flush=True)
        if stills is not None:
            return self._stills(stills)
        mix = audio.Mix(total)
        segs, off = [], 0.0
        for s in self.shots:
            if s.music is not None:
                segs.append((off, s.music))
            for (t, kind, payload, gain) in s.sounds:
                if kind == "voice":
                    mix.say(payload, off + t)
                elif kind == "fx":
                    mix.effect(sfx(payload), off + t, gain)
                else:
                    segs.append((off + t, payload))
            off += s.t
        segs.sort(key=lambda v: v[0])
        merged = []
        for t0, mood in segs:
            if not merged or merged[-1][1] != mood:
                merged.append((t0, mood))
        for i, (t0, mood) in enumerate(merged):
            t1 = merged[i + 1][0] if i + 1 < len(merged) else total
            if mood and mood != "none" and t1 - t0 > 0.4:
                mix.song(mood, t0, t1)
        wav_path = os.path.join(RAW, self.code + ".wav")
        mix.write(wav_path)
        vid = os.path.join(RAW, self.code + ".silent.mp4")
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{art.FW}x{art.FH}",
                               "-r", str(FPS), "-i", "-", "-vf", "scale=1920:1080:flags=lanczos", "-c:v", "libx264",
                               "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
        t_start, done = time.time(), 0
        for s in self.shots:
            for img in _frames(s):
                ff.stdin.write(img.tobytes())
                done += 1
                if done % 720 == 0:
                    print(f"  {done / FPS / 60:.1f} / {total / 60:.1f} min ({done / (time.time() - t_start):.0f} fps)", flush=True)
        ff.stdin.close()
        ff.wait()
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", wav_path, "-c:v", "copy", "-c:a", "aac", "-strict", "-2",
                        "-b:a", "192k", "-shortest", "-movflags", "+faststart", out_path], check=True)
        print("wrote", out_path, flush=True)

    def _stills(self, times):
        out, off, want = [], 0.0, sorted(times)
        for s in self.shots:
            local = [t - off for t in want if off <= t < off + s.t]
            if local:
                for i, img in enumerate(_frames(s)):
                    while local and i / FPS >= local[0]:
                        out.append(img.copy())
                        local.pop(0)
                    if not local:
                        break
            off += s.t
        return out


def _frames(s: Shot):
    chars = {k: dict(v) for k, v in s.chars0.items()}
    st = dict(light=s.light0, fx=None, shake=0, sub=None, inner=False)
    talk = {}
    cues = sorted(enumerate(s.cues), key=lambda v: (v[1][0], v[0]))
    ci = 0
    n = max(1, int(round(s.t * FPS)))
    bg = art.background(s.bg, **s.bgp).convert("RGBA")
    layers, plates = {}, {}
    rng = random.Random(4)
    f_sub = art.font("BeVietnamPro-Bold", 38)
    fx_, fy_ = s.focus or (art.PW / 2, art.PH / 2)
    for i in range(n):
        t = i / FPS
        while ci < len(cues) and cues[ci][1][0] <= t + 1e-6:
            u = cues[ci][1][1]
            for k, v in u.items():
                if k == "emos":
                    for who, e in v.items():
                        if who in chars:
                            chars[who]["emo"] = e
                elif k == "props":
                    for who, p in v.items():
                        chars[who]["prop"] = p
                elif k == "talk":
                    talk[v[0]] = v[1]
                else:
                    st[k] = v
            ci += 1
        light = "inner" if (st["inner"] and st["light"] == "normal") else st["light"]
        key = [light]
        specs = []
        for j, (k, c) in enumerate(chars.items()):
            emo = c.get("emo", "neutral")
            blink = emo not in ("shock", "panic", "happy") and ((t + j * 1.3 + 0.7) % 3.9) < 0.13
            sp = (k, c["x"], c["y"], c["s"], emo, talk.get(k, 0), blink, c.get("prop", ""), c.get("flip", False))
            specs.append(sp)
            key.append(sp)
        key = tuple(key)
        if key not in plates:
            if len(plates) > 40:
                plates.clear()
            img = bg.copy()
            for sp in specs:
                if sp not in layers:
                    if len(layers) > 40:
                        layers.clear()
                    layers[sp] = art.char_layer(sp[0], sp[1], sp[2], sp[3], sp[4], sp[5], sp[6], sp[7], sp[8])
                img.alpha_composite(layers[sp])
            plates[key] = art.grade(img.convert("RGB"), light)
        plate = plates[key]
        z = s.cam[0] + (s.cam[1] - s.cam[0]) * (i / max(1, n - 1))
        vw, vh = art.PW / z, art.PH / z
        cx = fx_ + (rng.uniform(-1, 1) * st["shake"] if st["shake"] else 0)
        cy = fy_ + (rng.uniform(-1, 1) * st["shake"] if st["shake"] else 0)
        x0 = max(0, min(art.PW - vw, cx - vw / 2))
        y0 = max(0, min(art.PH - vh, cy - vh / 2))
        frame = plate.resize((art.FW, art.FH), Image.BILINEAR, box=(x0, y0, x0 + vw, y0 + vh))
        if st["fx"] in ("lines", "darklines"):
            ov = art.speed_lines(1 + (i // 2) % 3, st["fx"] == "darklines")
            frame.paste(ov, (0, 0), ov)
        if s.flash and t < 0.3:
            frame = Image.blend(frame, Image.new("RGB", frame.size, (255, 255, 255)), 0.9 * (1 - t / 0.3))
        if st["sub"]:
            line, col, inner = st["sub"]
            d = ImageDraw.Draw(frame)
            words, rows, cur = line.split(), [], ""
            for w in words:
                trial = (cur + " " + w).strip()
                if f_sub.getlength(trial) <= 1060 or not cur:
                    cur = trial
                else:
                    rows.append(cur)
                    cur = w
            rows.append(cur)
            y = art.FH - 46 - 48 * len(rows)
            for rrow in rows:
                d.text((art.FW / 2, y), rrow, font=f_sub, fill=(170, 214, 255) if inner else col, anchor="ma",
                       stroke_width=5, stroke_fill=(10, 8, 14))
                y += 48
        yield frame


def cli(make):
    film = make()
    out = os.path.join(os.path.dirname(HERE), "out", f"doomnote-{film.code}.mp4")
    args = sys.argv[1:]
    if args and args[0] == "info":
        off = 0.0
        for i, s in enumerate(film.shots):
            print(f"{i:3d} {s.bg:6s} {off:6.1f}s +{s.t:5.1f}s {s.lines}")
            off += s.t
        print(f"total {off / 60:.2f} min")
    elif args and args[0] == "stills":
        got = film.build(out, stills=[float(v) for v in args[2:]])
        cols = 4
        sheet = Image.new("RGB", (640 * cols, 360 * ((len(got) + cols - 1) // cols)))
        for i, im in enumerate(got):
            sheet.paste(im.resize((640, 360), Image.LANCZOS), ((i % cols) * 640, (i // cols) * 360))
        sheet.save(args[1])
        print(len(got), "frames ->", args[1])
    else:
        film.build(out)
