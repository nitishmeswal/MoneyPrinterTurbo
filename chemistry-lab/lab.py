"""Chemistry Lab: shared stage (dark lab, glossy bench, glassware with highlights), glow, titles, sound mux.

Every experiment is a generator of frames (numpy HxWx3 float 0-255) that also appends sound events to
ctx.events as (t, kind, *args). make() renders silently, builds the sound from the events, muxes, loops.
"""

from __future__ import annotations

import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "shortkit"))
from kit import FFMPEG, SR, A, VideoWriter, ease, ease_out_back, font, pill, seamless, text  # noqa: E402,F401

W, H, FPS = 1080, 1920, 30
BENCH = 1330  # y of the bench top


def hexf(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def lerp(a, b, t):
    return a + (b - a) * t


# ------------------------------------------------------------------ stage
def background(accent="#4FC3F7"):
    acc = hexf(accent)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    top, mid = hexf("#0B1018"), hexf("#141C28")
    k = np.clip(yy / BENCH, 0, 1)[..., None]
    bg = top * (1 - k) + mid * k
    # soft accent pool behind the experiment
    d = ((xx - W / 2) / 620) ** 2 + ((yy - 900) / 700) ** 2
    bg += acc * 0.10 * np.exp(-d * 1.6)[..., None]
    # faint hex grid on the wall
    hx_ = (np.abs(np.sin(xx / 46 * math.pi + np.sin(yy / 80) * 0.0)) < 0.025) | (np.abs(np.sin((xx * 0.5 + yy * 0.866) / 46 * math.pi)) < 0.025) | \
          (np.abs(np.sin((xx * 0.5 - yy * 0.866) / 46 * math.pi)) < 0.025)
    bg[hx_ & (yy < BENCH)] *= 1.18
    # bench: glossy dark stone with a lit front edge
    bench = (yy >= BENCH)
    bk = np.clip((yy - BENCH) / (H - BENCH), 0, 1)[..., None]
    bg = np.where(bench[..., None], hexf("#1A2230") * (1 - bk * 0.7) + acc * 0.04, bg)
    edge = (yy >= BENCH) & (yy < BENCH + 4)
    bg[edge] = hexf("#3A4A60")
    # vignette
    v = 1 - 0.45 * (((xx / W - 0.5) ** 2) * 1.4 + ((yy / H - 0.47) ** 2) * 1.1)
    return (bg * v[..., None]).astype(np.float32)


def ss_rgba(fn, ss=2):
    """Draw with PIL at ss x scale, downsample (antialiasing). Returns float RGBA HxWx4 (0..1 alpha)."""
    im = Image.new("RGBA", (W * ss, H * ss), (0, 0, 0, 0))
    fn(ImageDraw.Draw(im), ss)
    im = im.resize((W, H), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    a[..., 3] /= 255
    return a


def over(img, rgba):
    a = rgba[..., 3:4]
    return img * (1 - a) + rgba[..., :3] * a


def mask_of(fn, ss=2):
    im = Image.new("L", (W * ss, H * ss), 0)
    fn(ImageDraw.Draw(im), ss)
    im = im.resize((W, H), Image.LANCZOS)
    return np.asarray(im).astype(np.float32) / 255


def glass(shape_fn, inner_fn, streaks=True):
    """Glassware overlay (outline, rim, highlights) + interior mask, from two outline functions."""
    def draw(d, s):
        shape_fn(d, s, outline=(220, 235, 255, 150), width=int(5 * s))
    ov = ss_rgba(draw)
    m = mask_of(lambda d, s: inner_fn(d, s, fill=255))
    # vertical highlight streak on the left of the glass + a fainter one on the right (side-on glassware only)
    ys, xs = np.nonzero(m > 0.5)
    if len(xs) and streaks:
        x0, x1 = xs.min(), xs.max()
        xx = np.arange(W, dtype=np.float32)[None, :]
        streak = np.exp(-((xx - (x0 + (x1 - x0) * 0.16)) / max(4, (x1 - x0) * 0.03)) ** 2) * 0.32
        streak += np.exp(-((xx - (x0 + (x1 - x0) * 0.86)) / max(3, (x1 - x0) * 0.015)) ** 2) * 0.14
        hl = np.zeros((H, W, 4), np.float32)
        hl[..., :3] = 255
        hl[..., 3] = streak * m
        ov = np.maximum(ov, hl) if False else ov + hl * (1 - ov[..., 3:4])
        ov[..., 3] = np.clip(ov[..., 3], 0, 1)
    return ov, m


def beaker(cx, bottom, w, h, r=26):
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, bottom - h, bottom

    def shape(d, s, outline=None, width=1, fill=None):
        d.rounded_rectangle((x0 * s, y0 * s, x1 * s, y1 * s), radius=r * s, outline=outline, width=width, fill=fill)
        d.rectangle(((x0 + 6) * s, (y0 - 4) * s, (x1 - 6) * s, (y0 + 18) * s), fill=(0, 0, 0, 0) if outline else None)
        if outline:
            d.line(((x0 - 8) * s, y0 * s, (x1 + 4) * s, y0 * s), fill=outline, width=width)
            for k in range(1, 5):  # graduations
                yy = y1 - h * k / 5.5
                d.line(((x0 + 14) * s, yy * s, (x0 + 40) * s, yy * s), fill=(220, 235, 255, 70), width=int(2 * s))

    def inner(d, s, fill=255):
        d.rounded_rectangle(((x0 + 6) * s, (y0 + 10) * s, (x1 - 6) * s, (y1 - 6) * s), radius=(r - 6) * s, fill=fill)
    return glass(shape, inner)


def flask(cx, bottom, w, h, neck_w, neck_h):
    body_top = bottom - h + neck_h

    def poly(inset=0):
        return [(cx - neck_w / 2 + inset, bottom - h + inset), (cx + neck_w / 2 - inset, bottom - h + inset), (cx + neck_w / 2 - inset, body_top),
                (cx + w / 2 - inset, bottom - 24 - inset), (cx + w / 2 - 22 - inset, bottom - inset), (cx - w / 2 + 22 + inset, bottom - inset),
                (cx - w / 2 + inset, bottom - 24 - inset), (cx - neck_w / 2 + inset, body_top)]

    def shape(d, s, outline=None, width=1, fill=None):
        d.polygon([(x * s, y * s) for x, y in poly()], outline=outline, width=width)
        d.line(((cx - neck_w / 2 - 8) * s, (bottom - h) * s, (cx + neck_w / 2 + 8) * s, (bottom - h) * s), fill=outline, width=width)

    def inner(d, s, fill=255):
        d.polygon([(x * s, y * s) for x, y in poly(6)], fill=fill)
    return glass(shape, inner)


def tube(cx, bottom, w, h):
    x0, x1, y0 = cx - w / 2, cx + w / 2, bottom - h

    def shape(d, s, outline=None, width=1, fill=None):
        d.rounded_rectangle((x0 * s, y0 * s, x1 * s, bottom * s), radius=(w / 2) * s, outline=outline, width=width)
        d.line(((x0 - 6) * s, y0 * s, (x1 + 6) * s, y0 * s), fill=outline, width=width)

    def inner(d, s, fill=255):
        d.rounded_rectangle(((x0 + 5) * s, (y0 + 6) * s, (x1 - 5) * s, (bottom - 5) * s), radius=(w / 2 - 5) * s, fill=fill)
    return glass(shape, inner)


def dish(cx, cy, r):
    def shape(d, s, outline=None, width=1, fill=None):
        d.ellipse(((cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s), outline=outline, width=int(width * 1.6))
        d.ellipse(((cx - r + 14) * s, (cy - r + 14) * s, (cx + r - 14) * s, (cy + r - 14) * s), outline=(220, 235, 255, 60), width=width)

    def inner(d, s, fill=255):
        d.ellipse(((cx - r + 16) * s, (cy - r + 16) * s, (cx + r - 16) * s, (cy + r - 16) * s), fill=fill)
    ov, m = glass(shape, inner, streaks=False)
    # a curved reflection on the dish lid
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dd = np.hypot(xx - cx, yy - cy)
    ang = np.arctan2(yy - cy, xx - cx)
    arc = np.exp(-((dd - r * 0.86) / 9) ** 2) * np.clip(np.cos(ang + 2.36) * 1.6 - 0.6, 0, 1) * 0.4 * (m > 0.5)
    ov[..., :3] = ov[..., :3] * (1 - arc[..., None]) + 255 * arc[..., None]
    ov[..., 3] = np.clip(ov[..., 3] + arc, 0, 1)
    return ov, m


def bloom(img, thr=170, k=0.7, rad=6):
    small = img[::8, ::8]
    b = np.clip(small - thr, 0, None)
    for _ in range(rad):
        b = (b + np.roll(b, 1, 0) + np.roll(b, -1, 0) + np.roll(b, 1, 1) + np.roll(b, -1, 1)) / 5
    big = np.repeat(np.repeat(b, 8, 0), 8, 1)[:H, :W]
    return img + big * k


def upsample(field, size, resample=Image.BICUBIC):
    """Float 2D/3D field (0..255) -> resized float array."""
    f = np.clip(field, 0, 255).astype(np.uint8)
    return np.asarray(Image.fromarray(f).resize(size, resample)).astype(np.float32)


# ------------------------------------------------------------------ titles
class Ctx:
    def __init__(self, spec):
        self.spec = spec
        self.events = []
        self.t = 0.0

    def ev(self, kind, *args, t=None):
        self.events.append((self.t if t is None else t, kind, *args))


_static = {}


def _static_layer(spec):
    """Chip + title + fact + brand never change: draw once, composite as numpy each frame."""
    if spec["id"] in _static:
        return _static[spec["id"]]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    acc = tuple(int(c) for c in hexf(spec["accent"]))
    pill(im, f"CHEMISTRY LAB  ·  EXP {spec['n']:02d}", W / 2, 118, size=30, bg=acc + (255,), fg=(10, 14, 20))
    lines = spec["title"].split("\n")
    for k, ln in enumerate(lines):
        text(im, ln, W / 2, 215 + k * 98, 88 if len(ln) < 17 else 76 if len(ln) < 20 else 66, (255, 255, 255), stroke=5, stroke_fill=(5, 8, 12), shadow=8)
    if spec.get("fact"):
        text(im, spec["fact"], W / 2, 215 + len(lines) * 98 - 10, 34, (190, 205, 225), name="bold", stroke=2, stroke_fill=(5, 8, 12))
    a = np.asarray(im).astype(np.float32)
    a[..., 3] /= 255
    _static[spec["id"]] = a
    return a


def titles(img_np, spec, f, extra=None):
    """Top: EXP chip + title + one-line fact. extra = list of (text, x, y, size, rgb, alpha, scale)."""
    lay = _static_layer(spec)
    img_np = img_np.copy()
    img_np[:520] = over(img_np[:520], lay[:520])
    img_np[1360:1430] = over(img_np[1360:1430], lay[1360:1430])
    im = Image.fromarray(np.clip(img_np, 0, 255).astype(np.uint8)).convert("RGBA")
    for e in extra or []:
        s, x, y, size, rgb, alpha, scale = e
        text(im, s, x, y, size, rgb, stroke=max(2, size // 16), stroke_fill=(5, 8, 12), shadow=size // 12, alpha=alpha, scale=scale)
    return np.asarray(im.convert("RGB"))


# ------------------------------------------------------------------ sound
def lab_sound(ctx, total, wav, mood="soft"):
    mix = A.Mix(total + 0.5)
    rng = np.random.default_rng(ctx.spec["n"] * 31)
    hit = next((e[0] for e in ctx.events if e[1] == "reveal"), total * 0.8)
    A.music_bed(mix, total + 0.5, bpm=ctx.spec.get("bpm", 92), root=ctx.spec.get("root", 50), mode=ctx.spec.get("mode", "minor"), hit=hit, gain=0.15,
                style=mood, seed=ctx.spec["n"] * 7)
    for e in ctx.events:
        t, kind = e[0], e[1]
        if kind == "bubbles":  # (t, kind, dur, level)
            dur, lvl = e[2], e[3]
            n = int(SR * dur)
            x = np.zeros(n)
            for _ in range(int(dur * 25 * lvl)):
                st = int(rng.integers(0, max(1, n - 4000)))
                tt = np.arange(3000) / SR
                f0 = rng.uniform(400, 1500)
                x[st:st + 3000] += np.sin(2 * np.pi * f0 * (1 + 2 * tt) * tt) * np.exp(-tt * 60) * rng.uniform(0.2, 0.6)
            mix.add(x.astype(np.float32), t, 0.35 * lvl, limit=False)
        elif kind == "fizz":
            dur, lvl = e[2], e[3]
            n = int(SR * dur)
            x = rng.standard_normal(n)
            x = x - np.convolve(x, np.ones(4) / 4, mode="same")
            env = np.minimum(1, np.arange(n) / (0.2 * SR)) * np.minimum(1, (n - np.arange(n)) / (0.4 * SR))
            mix.add((x * env).astype(np.float32), t, 0.12 * lvl, limit=False)
        elif kind == "roar":
            dur, lvl = e[2], e[3]
            n = int(SR * dur)
            x = np.convolve(rng.standard_normal(n), np.ones(40) / 40, mode="same") * 6
            env = np.minimum(1, np.arange(n) / (0.15 * SR)) * np.minimum(1, (n - np.arange(n)) / (0.3 * SR))
            mix.add((x * env).astype(np.float32), t, 0.4 * lvl, limit=False)
        elif kind == "ding":
            mix.add(A.tone("bell", e[2] if len(e) > 2 else 84), t, 0.3)
        elif kind == "pop":
            mix.add(A.fx("pop"), t, 0.4)
        elif kind == "whoosh":
            mix.add(A.fx("whoosh", int(t) % 3), t, 0.35)
        elif kind == "drip":
            tt = np.arange(int(SR * 0.25)) / SR
            f0 = e[2] if len(e) > 2 else 900
            x = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 1.8 * np.exp(-tt * 40))) / SR) * np.exp(-tt * 22)
            mix.add(x.astype(np.float32), t, 0.4)
        elif kind == "crackle":
            dur = e[2]
            n = int(SR * dur)
            x = np.zeros(n)
            for _ in range(int(dur * 120)):
                st = int(rng.integers(0, n - 400))
                x[st:st + 400] += rng.standard_normal(400) * np.exp(-np.arange(400) / 60) * rng.uniform(0.2, 1)
            mix.add(x.astype(np.float32), t, 0.25, limit=False)
        elif kind == "reveal":
            mix.add(A.sting(62, 3), t, 0.5)
            mix.add(A.sparkle(int(t * 10)), t + 0.05, 0.35)
        elif kind == "tick":
            mix.add(A.fx("tick", int(t * 10) % 3), t, 0.3)
        elif kind == "thud":
            mix.add(A.fx("thud"), t, 0.45)
        elif kind == "hum":
            dur, lvl = e[2], e[3]
            tt = np.arange(int(SR * dur)) / SR
            x = (np.sin(2 * np.pi * 60 * tt) + 0.5 * np.sin(2 * np.pi * 120 * tt) + 0.2 * np.sin(2 * np.pi * 180 * tt)) * np.minimum(1, tt / 0.5) * np.minimum(1, (dur - tt) / 0.5)
            mix.add(x.astype(np.float32), t, 0.12 * lvl, limit=False)
    mix.write(wav, total + 0.5)


def make(spec, gen, total, end=None):
    out = HERE / "out"
    raw_v = out / "raw" / f"{spec['id']}-v.mp4"
    raw = out / "raw" / f"{spec['id']}.mp4"
    wav = out / "raw" / f"{spec['id']}.wav"
    raw.parent.mkdir(parents=True, exist_ok=True)
    ctx = Ctx(spec)
    vw = VideoWriter(raw_v, fps=FPS)
    n = int(total * FPS)
    it = gen(ctx)
    for f in range(n):
        ctx.t = f / FPS
        frame = next(it)
        vw.add(np.clip(frame, 0, 255).astype(np.uint8))
    vw.close()
    lab_sound(ctx, total, wav, spec.get("mood", "soft"))
    subprocess.run([str(FFMPEG), "-hide_banner", "-loglevel", "error", "-y", "-i", str(raw_v), "-i", str(wav), "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                    "-shortest", "-movflags", "+faststart", str(raw)], check=True)
    final = out / f"{spec['id']}.mp4"
    seamless(raw, final, end=end or total - 0.1)
    print(f"{spec['id']}: {total:.1f}s -> {final}", flush=True)
    return final


def stills(spec, gen, times, path):
    ctx = Ctx(spec)
    it = gen(ctx)
    want = sorted(int(t * FPS) for t in times)
    ims = []
    for f in range(want[-1] + 1):
        ctx.t = f / FPS
        fr = next(it)
        if f in want:
            ims.append(Image.fromarray(np.clip(fr, 0, 255).astype(np.uint8)).resize((270, 480)))
    sheet = Image.new("RGB", (270 * len(ims), 480))
    for k, im in enumerate(ims):
        sheet.paste(im, (270 * k, 0))
    sheet.save(path)
    print("sheet", path)
