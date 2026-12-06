"""Scene player for PAST DUE. An episode is a list of scenes; a scene is a set, a cast and timed cues
(lines, moves, flags, shots, sounds). build() turns it into frames + a mixed soundtrack + an mp4."""

from __future__ import annotations

import os
import subprocess
import sys
import time
from dataclasses import dataclass, field

from PIL import Image

import audio
from cast import Actor, C, paste
from gfx import FPS, H, INK, W, font, pen, text, wrap
from sets import SETS

SUB_FONT = ("VT323", 16)


@dataclass
class State:
    flags: dict
    actors: dict
    cam: dict = field(default_factory=lambda: dict(mode="wide", a=None, b=None, cx=None, z=1))
    sub: tuple | None = None        # (lines, colour)
    shake: float = 0.0
    fade: float = 0.0               # 0 clear .. 1 black


class Scene:
    def __init__(self, ep, set_name, music=None, **flags):
        self.ep = ep
        self.set_name = set_name
        self.set = SETS[set_name]()
        self.music = music
        self.flags0 = dict(self.set.defaults)
        self.flags0.update(flags)
        self.cast0 = {}
        self.cues = []      # (t, fn(state))
        self.tweens = []    # (t0, t1, kind, target, attr, value)
        self.sounds = []    # (t, kind, payload, gain, pan)
        self.t = 0.0
        self.default_shot = "cu"
        self.wide_cx = None
        self._pos = {}
        self.lines = 0

    # ---- setup
    def cast(self, **who):
        """name=(x, facing) or name=(x, facing, dict(attr=value))."""
        for name, v in who.items():
            a = Actor(name, x=v[0], face=v[1])
            if len(v) > 2:
                for k, val in v[2].items():
                    setattr(a, k, val)
            self.cast0[name] = a
        return self

    # ---- time
    def wait(self, d):
        self.t += d
        return self

    def at(self, fn):
        self.cues.append((self.t, fn))
        return self

    # ---- actors
    def set_(self, who, **kw):
        names = who if isinstance(who, (list, tuple)) else [who]

        def fn(st):
            for n in names:
                for k, v in kw.items():
                    setattr(st.actors[n], k, v)
        return self.at(fn)

    def tween(self, who, attr, value, dur, wait=False):
        names = who if isinstance(who, (list, tuple)) else [who]
        for n in names:
            self.tweens.append((self.t, self.t + dur, "actor", n, attr, value))
        if wait:
            self.t += dur
        return self

    def move(self, who, x, dur=None, wait=True, speed=70):
        """Walk to x."""
        cur = self._pos.get(who, self.cast0[who].x)
        d = dur if dur else max(0.3, abs(x - cur) / speed)
        self._pos[who] = x
        self.tweens.append((self.t, self.t + d, "walk", who, "x", x))
        if wait:
            self.t += d
        return self

    def caption(self, line, dur=2.0, col=(245, 240, 230)):
        self.at(lambda st: setattr(st, "sub", ([line], col)))
        self.t += dur
        self.at(lambda st: setattr(st, "sub", None))
        return self

    # ---- flags
    def flag(self, **kw):
        def fn(st):
            st.flags.update(kw)
        return self.at(fn)

    def ftween(self, key, value, dur, wait=False):
        self.tweens.append((self.t, self.t + dur, "flag", key, None, value))
        if wait:
            self.t += dur
        return self

    # ---- camera / screen
    def shot(self, mode, a=None, b=None, cx=None, z=None):
        if mode == "wide" and cx is None:
            cx = self.wide_cx

        def fn(st):
            st.cam = dict(mode=mode, a=a, b=b, cx=cx, z=z)
        return self.at(fn)

    def shake(self, amount=3.0, dur=0.4):
        self.at(lambda st: setattr(st, "shake", amount))
        t = self.t
        self.cues.append((t + dur, lambda st: setattr(st, "shake", 0.0)))
        return self

    def fade(self, to, dur=0.5, wait=True):
        self.tweens.append((self.t, self.t + dur, "state", "fade", None, to))
        if wait:
            self.t += dur
        return self

    # ---- sound
    def sfx(self, name, gain=0.5, pan=0.0, dt=0.0):
        self.sounds.append((self.t + dt, "fx", name, gain, pan))
        return self

    def song(self, mood):
        """Change the music from here on."""
        self.sounds.append((self.t, "song", mood, 1.0, 0.0))
        return self

    # ---- dialogue
    def say(self, who, line, emo=None, shot=None, pose=None, gap=0.28, spoken=None, face=None):
        """shot: None=default, 'hold'=keep, 'wide', 'cu', 'ecu', ('two', a, b)."""
        spec = C[who]
        wav = audio.tts(spoken or line, spec)
        dur = len(wav) / audio.SR
        mouth = audio.mouth(wav, FPS)
        t0 = self.t
        self.sounds.append((t0, "voice", wav, 1.0, 0.0))
        self.lines += 1
        pages = _pages(line)
        total = sum(len(" ".join(p)) for p in pages) or 1
        bounds, acc = [], 0.0
        for p in pages:
            share = len(" ".join(p)) / total * dur
            bounds.append((acc, acc + share, p))
            acc += share
        voice_only = spec.kind == "voice" or who not in self.cast0
        sh = shot if shot is not None else self.default_shot

        def start(st):
            if not voice_only:
                a = st.actors[who]
                if emo:
                    a.emo = emo
                if pose:
                    a.pose = pose
                if face:
                    a.face = face
            if sh != "hold":
                if isinstance(sh, tuple):
                    st.cam = dict(mode=sh[0], a=sh[1], b=sh[2] if len(sh) > 2 else None, cx=None, z=None)
                elif sh in ("cu", "ecu"):
                    if voice_only:
                        pass
                    else:
                        st.cam = dict(mode=sh, a=who, b=None, cx=None, z=None)
                elif sh == "wide":
                    st.cam = dict(mode="wide", a=None, b=None, cx=self.wide_cx, z=1)
        self.cues.append((t0, start))
        for i in range(len(mouth)):
            lv = mouth[i]
            tt = t0 + i / FPS

            def fn(st, lv=lv, tt=tt):
                if voice_only:
                    st.flags["talk_" + who] = lv
                else:
                    st.actors[who].talk = lv
                for a_, b_, p in bounds:
                    if a_ <= tt - t0 < b_ + 1e-3:
                        st.sub = (p, spec.sub)
            self.cues.append((tt, fn))

        def stop(st):
            if voice_only:
                st.flags["talk_" + who] = 0
            else:
                st.actors[who].talk = 0
            st.sub = None
        self.cues.append((t0 + dur + 0.06, stop))
        self.t = t0 + dur + gap
        return self


def _pages(line: str) -> list[list[str]]:
    lines = wrap(line, W - 56, font(*SUB_FONT))
    return [lines[i:i + 2] for i in range(0, len(lines), 2)]


class Episode:
    def __init__(self, code: str, title: str):
        self.code = code
        self.title = title
        self.scenes: list[Scene] = []

    def scene(self, set_name, music=None, **flags) -> Scene:
        s = Scene(self, set_name, music, **flags)
        self.scenes.append(s)
        return s

    @property
    def duration(self):
        return sum(s.t for s in self.scenes)

    # ------------------------------------------------------------ render
    def build(self, out_path: str, only: tuple | None = None, stills: list | None = None):
        raw = audio.RAW
        scenes = self.scenes if only is None else self.scenes[only[0]:only[1]]
        total = sum(s.t for s in scenes)
        print(f"{self.code}: {len(scenes)} scenes, {total / 60:.1f} min, {sum(s.lines for s in scenes)} lines", flush=True)
        if stills is not None:
            return self._stills(scenes, stills)
        # ---- sound
        mix = audio.Mix(total)
        segs, off = [], 0.0            # music segments (mood, t0)
        for s in scenes:
            if s.music is not None:
                segs.append((off, s.music))
            for (t, kind, payload, gain, pan) in s.sounds:
                if kind == "voice":
                    mix.say(payload, off + t, pan)
                elif kind == "fx":
                    mix.effect(audio.sfx(payload), off + t, gain, pan)
                elif kind == "song":
                    segs.append((off + t, payload))
            off += s.t
        segs.sort(key=lambda v: v[0])
        merged = []
        for t0, mood in segs:
            if merged and merged[-1][1] == mood:
                continue
            merged.append((t0, mood))
        for i, (t0, mood) in enumerate(merged):
            t1 = merged[i + 1][0] if i + 1 < len(merged) else total
            if mood and mood != "none" and t1 - t0 > 0.4:
                mix.song(mood, t0, t1)
        wav_path = os.path.join(raw, self.code + ".wav")
        mix.write(wav_path)
        # ---- picture
        vid_path = os.path.join(raw, self.code + ".silent.mp4")
        ff = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
             "-i", "-", "-vf", "scale=1920:1080:flags=neighbor", "-c:v", "libx264", "-preset", "medium", "-crf", "15",
             "-pix_fmt", "yuv420p", vid_path], stdin=subprocess.PIPE)
        t_start, done = time.time(), 0
        for s in scenes:
            for img in _frames(s):
                ff.stdin.write(img.tobytes())
                done += 1
                if done % 1200 == 0:
                    print(f"  {done / FPS / 60:.1f} / {total / 60:.1f} min  ({done / (time.time() - t_start):.0f} fps)", flush=True)
        ff.stdin.close()
        ff.wait()
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid_path, "-i", wav_path, "-c:v", "copy", "-c:a", "aac", "-strict", "-2",
                        "-b:a", "192k", "-shortest", "-movflags", "+faststart", out_path], check=True)
        print("wrote", out_path, flush=True)

    def _stills(self, scenes, times):
        out, off = [], 0.0
        want = sorted(times)
        for s in scenes:
            local = [t - off for t in want if off <= t < off + s.t]
            if local:
                for i, img in enumerate(_frames(s)):
                    tt = i / FPS
                    while local and tt >= local[0]:
                        out.append((off + local.pop(0), img.copy()))
                    if not local:
                        break
            off += s.t
        return out


def _lerp(a, b, k):
    return a + (b - a) * k


def _frames(s: Scene):
    """Yield one 480x270 RGB frame per tick of scene s."""
    import copy
    import random
    st = State(flags=dict(s.flags0), actors={k: copy.copy(a) for k, a in s.cast0.items()})
    cues = sorted(enumerate(s.cues), key=lambda v: (v[1][0], v[0]))
    ci = 0
    tweens = sorted(s.tweens, key=lambda v: v[0])
    ti = 0
    live = []
    n = max(1, int(round(s.t * FPS)))
    rng = random.Random(1)
    world = s.set.width
    f_sub = font(*SUB_FONT)
    for i in range(n):
        t = i / FPS
        while ci < len(cues) and cues[ci][1][0] <= t + 1e-6:
            cues[ci][1][1](st)
            ci += 1
        while ti < len(tweens) and tweens[ti][0] <= t + 1e-6:
            t0, t1, kind, target, attr, val = tweens[ti]
            if kind in ("actor", "walk"):
                a = st.actors[target]
                start = getattr(a, attr)
                if kind == "walk":
                    a.walking = True
                    if abs(val - start) > 1:
                        a.face = 1 if val > start else -1
            elif kind == "flag":
                start = st.flags[target]
            else:
                start = getattr(st, target)
            live.append((t0, t1, kind, target, attr, start, val))
            ti += 1
        keep = []
        for (t0, t1, kind, target, attr, start, val) in live:
            k = 1.0 if t1 <= t0 else min(1.0, (t - t0) / (t1 - t0))
            v = _lerp(start, val, k)
            if kind in ("actor", "walk"):
                setattr(st.actors[target], attr, v)
                if k >= 1 and kind == "walk":
                    st.actors[target].walking = False
            elif kind == "flag":
                st.flags[target] = v
            else:
                setattr(st, target, v)
            if k < 1:
                keep.append((t0, t1, kind, target, attr, start, val))
        live = keep
        # ---- paint
        img = s.set.bg(st, t)
        shadows = st.flags.get("shadows", True)
        for a in sorted(st.actors.values(), key=lambda a: a.y):
            paste(img, a, t, shadows)
        s.set.fg(img, st, t)
        img = s.set.post(img, st, t)
        # ---- camera
        cam = st.cam
        mode = cam["mode"]
        z, cx, cy = 1, cam.get("cx") or world / 2, H / 2
        if mode in ("cu", "ecu") and cam["a"] in st.actors:
            a = st.actors[cam["a"]]
            z = 3 if mode == "ecu" else 2
            tall = {"auditor": 78, "meter": 24, "cow": 22}.get(a.spec.kind, a.spec.leg + a.spec.torso + a.spec.head[1])
            cx = a.x + a.face * (6 if z == 2 else 3)
            cy = a.y - a.lift - (tall - 12 if z == 3 else max(40, tall * 0.62))
        elif mode == "two" and cam["a"] in st.actors:
            a = st.actors[cam["a"]]
            b = st.actors.get(cam["b"], a)
            cx = (a.x + b.x) / 2
            z = 2 if abs(a.x - b.x) < 190 else 1
            cy = min(a.y - a.lift, b.y - b.lift) - 50
        elif mode == "at":
            z = cam.get("z") or 2
            cx, cy = cam["cx"], cam.get("a") or 150
        if cam.get("z") and mode != "at":
            z = cam["z"]
        vw, vh = W / z, H / z
        x0 = int(max(0, min(world - vw, cx - vw / 2)))
        y0 = int(max(0, min(H - vh, cy - vh / 2)))
        if st.shake:
            x0 = int(max(0, min(world - vw, x0 + rng.randint(-1, 1) * st.shake)))
            y0 = int(max(0, min(H - vh, y0 + rng.randint(-1, 1) * st.shake)))
        frame = img.crop((x0, y0, x0 + int(vw), y0 + int(vh)))
        if z != 1:
            frame = frame.resize((W, H), Image.NEAREST)
        if st.fade > 0:
            frame = Image.blend(frame, Image.new("RGB", (W, H), (0, 0, 0)), min(1.0, st.fade))
        if st.sub:
            lines, col = st.sub
            wmax = max(int(f_sub.getlength(ln)) for ln in lines)
            y = H - 10 - 15 * len(lines)
            box = (W // 2 - wmax // 2 - 6, y - 1, W // 2 + wmax // 2 + 6, y + 15 * len(lines) + 3)
            strip = frame.crop(box)
            frame.paste(Image.blend(strip, Image.new("RGB", strip.size, INK), 0.72), box)
            d = pen(frame)
            for ln in lines:
                text(d, (W // 2, y), ln, fill=col, f=f_sub, anchor="ma")
                y += 15
        yield frame


def cli(make):
    """python episodes/eXX.py [stills t1 t2 ...] [scenes a b]"""
    ep = make()
    args = sys.argv[1:]
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out", f"pastdue-{ep.code}.mp4")
    if args and args[0] == "stills":
        times = [float(v) for v in args[1:]]
        for t, img in ep.build(out, stills=times):
            p = os.path.join(audio.RAW, f"{ep.code}-{int(t * 10):05d}.png")
            img.resize((W * 2, H * 2), Image.NEAREST).save(p)
            print(p)
    elif args and args[0] == "info":
        off = 0.0
        for i, s in enumerate(ep.scenes):
            print(f"{i:2d} {s.set_name:8s} {off:7.1f}s  +{s.t:5.1f}s  {s.lines} lines")
            off += s.t
        print(f"total {off / 60:.2f} min")
    else:
        ep.build(out)
