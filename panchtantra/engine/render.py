"""GPU compositor for Panchtantra videos (torch on CUDA, NVENC encode).

A Timeline holds image segments (with slow Ken Burns motion and crossfades), caption groups with per-word timing,
a title overlay and a moral card. render() draws every frame on the GPU and pipes it to ffmpeg."""

from __future__ import annotations

import math
import os
import subprocess
from dataclasses import dataclass, field
from functools import lru_cache

import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image, ImageDraw, ImageFilter, ImageFont

DEV = "cuda"
FPS = 30
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(os.path.dirname(HERE), "assets", "fonts")
FFMPEG = os.environ.get("PANCH_FFMPEG", r"c:\Users\nitis\Desktop\MoneyPrinterTurbo\.venv\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe")

CREAM = (255, 246, 224)
SAFFRON = (255, 178, 36)
INK = (52, 30, 14)
MAROON = (120, 26, 30)


@lru_cache(maxsize=None)
def font(name, size, weight=None):
    f = ImageFont.truetype(os.path.join(FONTS, name), size)
    if weight:
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
    return f


# ------------------------------------------------------------------ timeline
@dataclass
class Seg:
    img: str
    t0: float
    t1: float
    motion: str = "in"
    blur: bool = False


@dataclass
class Cap:
    t0: float
    t1: float
    words: list            # [(t0, t1, display_text)]


@dataclass
class Timeline:
    w: int
    h: int
    dur: float
    segs: list = field(default_factory=list)
    caps: list = field(default_factory=list)
    title: tuple | None = None        # (t0, t1, kicker, title, style)
    card: tuple | None = None         # (t0, t1, header, text)
    end_fade: float = 1.2
    xfade: float = 0.7
    cap_style: str = "short"          # short | long


# ------------------------------------------------------------------ static layers
def _paper(w, h, seed=5):
    """Warm paper fibre texture as a multiplicative layer near 1.0."""
    g = torch.Generator(device=DEV).manual_seed(seed)
    n = torch.rand((1, 1, h // 4, w // 4), generator=g, device=DEV)
    n = F.interpolate(n, size=(h, w), mode="bicubic", align_corners=False)
    fine = torch.rand((1, 1, h // 2, w // 2), generator=g, device=DEV)
    fine = F.interpolate(fine, size=(h, w), mode="bilinear", align_corners=False)
    tex = 1.0 + (n - 0.5) * 0.05 + (fine - 0.5) * 0.035
    return tex.expand(1, 3, h, w).contiguous()


def _vignette(w, h):
    yy, xx = torch.meshgrid(torch.linspace(-1, 1, h, device=DEV), torch.linspace(-1, 1, w, device=DEV), indexing="ij")
    r = torch.sqrt((xx * 0.9) ** 2 + (yy * 1.0) ** 2)
    v = 1.0 - 0.38 * torch.clamp((r - 0.55) / 0.85, 0, 1) ** 1.6
    return v[None, None]


def _warm(img):
    """Gentle nostalgic grade: lift blacks, warm mids, slightly soften saturation."""
    lum = (img * torch.tensor([0.299, 0.587, 0.114], device=DEV).view(1, 3, 1, 1)).sum(1, keepdim=True)
    img = img * 0.9 + lum * 0.1
    img = img * torch.tensor([1.03, 1.0, 0.94], device=DEV).view(1, 3, 1, 1)
    return 0.035 + img * 0.95


# ------------------------------------------------------------------ text layers (PIL -> GPU RGBA)
def _to_gpu_rgba(im: Image.Image):
    a = torch.from_numpy(np.array(im, dtype=np.uint8)).to(DEV).float() / 255.0
    return a.permute(2, 0, 1)[None]          # 1x4xHxW


def _stroke_text(d, xy, s, f, fill, stroke, sw, anchor="mm"):
    d.text((xy[0] + sw * 0.5, xy[1] + sw * 0.9), s, font=f, fill=(0, 0, 0, 110), anchor=anchor, stroke_width=sw,
           stroke_fill=(0, 0, 0, 110))
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=stroke)


def _wrap(words, f, maxw):
    lines, cur = [], []
    for w in words:
        trial = " ".join(cur + [w])
        if cur and f.getlength(trial) > maxw:
            lines.append(cur)
            cur = [w]
        else:
            cur.append(w)
    if cur:
        lines.append(cur)
    return lines


def caption_layer(tl: Timeline, cap: Cap, active: int):
    W, H = tl.w, tl.h
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    words = [w for _, _, w in cap.words]
    if tl.cap_style == "short":
        f = font("Baloo2.ttf", 78, 800)
        sw, maxw, cy, lh = 9, W - 160, int(H * 0.70), 92
    else:
        f = font("Baloo2.ttf", 50, 700)
        sw, maxw, cy, lh = 6, W - 360, int(H * 0.86), 62
    lines = _wrap(words, f, maxw)
    y = cy - (len(lines) - 1) * lh / 2
    k = 0
    for line in lines:
        total = f.getlength(" ".join(line))
        x = W / 2 - total / 2
        for wd in line:
            col = SAFFRON if k == active else CREAM
            _stroke_text(d, (x, y), wd, f, col, INK, sw, anchor="lm")
            x += f.getlength(wd + " ")
            k += 1
        y += lh
    return _to_gpu_rgba(im)


def title_layer(tl: Timeline, kicker, title, style):
    W, H = tl.w, tl.h
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if style == "short":
        # soft dark band at the top for legibility
        band = Image.new("L", (W, H), 0)
        bd = ImageDraw.Draw(band)
        for i in range(0, 520, 4):
            bd.rectangle([0, i, W, i + 4], fill=int(150 * (1 - i / 520) ** 1.4))
        im.paste((20, 10, 4, 255), (0, 0), band)
        fk = font("KalamBold.ttf", 46)
        ft = font("YatraOne.ttf", 92)
        _stroke_text(d, (W / 2, 150), kicker, fk, SAFFRON, INK, 5)
        lines = _wrap(title.split(), ft, W - 140)
        y = 260
        for ln in lines:
            _stroke_text(d, (W / 2, y), " ".join(ln), ft, CREAM, INK, 9)
            y += 108
        d.line([(W / 2 - 170, 196), (W / 2 - 60, 196)], fill=SAFFRON, width=4)
        d.line([(W / 2 + 60, 196), (W / 2 + 170, 196)], fill=SAFFRON, width=4)
    else:
        veil = Image.new("RGBA", (W, H), (16, 8, 4, 120))
        im.alpha_composite(veil)
        fk = font("KalamBold.ttf", 54)
        ft = font("YatraOne.ttf", 118)
        _stroke_text(d, (W / 2, H * 0.30), kicker, fk, SAFFRON, INK, 5)
        lines = _wrap(title.split(), ft, W - 300)
        y = H * 0.47 - (len(lines) - 1) * 66
        for ln in lines:
            _stroke_text(d, (W / 2, y), " ".join(ln), ft, CREAM, INK, 10)
            y += 132
        for sx in (-1, 1):
            d.line([(W / 2 + sx * 120, H * 0.36), (W / 2 + sx * 360, H * 0.36)], fill=SAFFRON, width=4)
            d.ellipse([W / 2 + sx * 370 - 8, H * 0.36 - 8, W / 2 + sx * 370 + 8, H * 0.36 + 8], fill=SAFFRON)
    return _to_gpu_rgba(im)


def card_layer(tl: Timeline, header, text):
    W, H = tl.w, tl.h
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    short = tl.cap_style == "short"
    pw, ph = (W - 140, 760) if short else (1240, 560)
    x0, y0 = (W - pw) // 2, (H - ph) // 2 - (60 if short else 20)
    panel = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    pd = ImageDraw.Draw(panel)
    pd.rounded_rectangle([6, 10, pw - 1, ph - 1], radius=36, fill=(0, 0, 0, 90))
    pd.rounded_rectangle([0, 0, pw - 8, ph - 12], radius=36, fill=(246, 230, 196, 250), outline=MAROON, width=6)
    pd.rounded_rectangle([18, 18, pw - 26, ph - 30], radius=26, outline=SAFFRON, width=3)
    rng = np.random.default_rng(3)
    for _ in range(1600):                                     # paper speckle
        x, y = rng.integers(24, pw - 30), rng.integers(24, ph - 34)
        pd.point((int(x), int(y)), fill=(196, 170, 120, 70))
    for cx in (60, pw - 68):                                  # corner flourishes
        for cy in (60, ph - 72):
            pd.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], outline=MAROON, width=3)
            pd.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=SAFFRON)
    fh = font("YatraOne.ttf", 70 if short else 64)
    pd.text((pw / 2, 110 if short else 96), header, font=fh, fill=MAROON, anchor="mm")
    pd.line([(pw / 2 - 150, 168 if short else 146), (pw / 2 + 150, 168 if short else 146)], fill=SAFFRON, width=4)
    ft = font("KalamBold.ttf", 62 if short else 54)
    lines = _wrap(text.split(), ft, pw - 160)
    lh = 84 if short else 72
    y = (ph - 12) / 2 + (40 if short else 34) - (len(lines) - 1) * lh / 2
    for ln in lines:
        pd.text((pw / 2, y), " ".join(ln), font=ft, fill=INK, anchor="mm")
        y += lh
    im.alpha_composite(panel, (x0, y0))
    return _to_gpu_rgba(im)


# ------------------------------------------------------------------ images
_img_cache = {}


def load_img(path, blur=False):
    key = (path, blur)
    if key not in _img_cache:
        if len(_img_cache) > 6:
            _img_cache.clear()
        im = Image.open(path).convert("RGB")
        w0, h0 = im.size
        # FLUX likes to paint a little signature in the bottom corners: trim the bottom edge and a sliver of the sides
        im = im.crop((int(w0 * 0.03), 0, int(w0 * 0.97), int(h0 * 0.92)))
        if blur:
            im = im.filter(ImageFilter.GaussianBlur(18))
        t = torch.from_numpy(np.asarray(im)).to(DEV).permute(2, 0, 1)[None].float() / 255.0
        _img_cache[key] = t
    return _img_cache[key]


def _ease(p):
    return 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, p)))


MOTIONS = {
    "in": ((1.00, 0.0, 0.0), (1.14, 0.0, -0.03)),
    "out": ((1.15, 0.0, -0.02), (1.01, 0.0, 0.0)),
    "up": ((1.12, 0.0, 0.08), (1.12, 0.0, -0.08)),
    "down": ((1.12, 0.0, -0.08), (1.12, 0.0, 0.08)),
    "left": ((1.12, 0.08, 0.0), (1.12, -0.08, 0.0)),
    "right": ((1.12, -0.08, 0.0), (1.12, 0.08, 0.0)),
    "in_left": ((1.02, 0.04, 0.0), (1.15, -0.05, -0.02)),
    "in_right": ((1.02, -0.04, 0.0), (1.15, 0.05, -0.02)),
    "still": ((1.04, 0.0, 0.0), (1.06, 0.0, 0.0)),
}


def kenburns(src, seg: Seg, t, w, h):
    p = _ease((t - seg.t0) / max(0.1, seg.t1 - seg.t0))
    (z0, x0, y0), (z1, x1, y1) = MOTIONS[seg.motion]
    z = z0 + (z1 - z0) * p
    cx = x0 + (x1 - x0) * p
    cy = y0 + (y1 - y0) * p
    lim = 1 - 1 / z
    cx, cy = max(-lim, min(lim, cx)), max(-lim, min(lim, cy))
    sh, sw = src.shape[2], src.shape[3]
    # match aspect: fit output aspect inside the source
    out_a, src_a = w / h, sw / sh
    sx, sy = (out_a / src_a, 1.0) if out_a < src_a else (1.0, src_a / out_a)
    theta = torch.tensor([[[sx / z, 0, cx], [0, sy / z, cy]]], device=DEV, dtype=torch.float32)
    grid = F.affine_grid(theta, (1, 3, h, w), align_corners=False)
    return F.grid_sample(src, grid, mode="bicubic", padding_mode="border", align_corners=False).clamp(0, 1)


# ------------------------------------------------------------------ render
def render(tl: Timeline, wav_path: str, out_path: str, preview_times=None):
    W, H = tl.w, tl.h
    paper = _paper(W, H)
    vig = _vignette(W, H)
    cap_cache = {}
    title = title_layer(tl, *tl.title[2:]) if tl.title else None
    card = card_layer(tl, *tl.card[2:]) if tl.card else None
    n = int(round(tl.dur * FPS))
    gen = torch.Generator(device=DEV).manual_seed(11)

    def frame(i):
        t = i / FPS
        img = None
        for k, s in enumerate(tl.segs):
            lo, hi = s.t0, s.t1 + (tl.xfade if k < len(tl.segs) - 1 else 0)
            if lo <= t < hi or (k == len(tl.segs) - 1 and t >= lo):
                a = 1.0
                if k < len(tl.segs) - 1 and t > s.t1:
                    a = 1.0 - (t - s.t1) / tl.xfade
                fr = kenburns(load_img(s.img, s.blur), s, t, W, H)
                img = fr * a if img is None else img + fr * a
        if img is None:
            img = torch.zeros((1, 3, H, W), device=DEV)
        img = _warm(img) * paper * vig
        grain = (torch.rand((1, 1, H // 2, W // 2), generator=gen, device=DEV) - 0.5) * 0.03
        img = img + F.interpolate(grain, size=(H, W), mode="nearest")
        if card is not None and tl.card[0] <= t:
            a = min(1.0, (t - tl.card[0]) / 0.6)
            img = img * (1 - 0.35 * a)
            img = img * (1 - card[:, 3:] * a) + card[:, :3] * card[:, 3:] * a
        if title is not None and tl.title[0] <= t < tl.title[1]:
            a = min(1.0, (t - tl.title[0]) / 0.5, (tl.title[1] - t) / 0.6)
            img = img * (1 - title[:, 3:] * a) + title[:, :3] * title[:, 3:] * a
        for ci, c in enumerate(tl.caps):
            if c.t0 <= t < c.t1:
                act = -1
                for wi, (w0, w1, _) in enumerate(c.words):
                    if w0 <= t:
                        act = wi
                key = (ci, act)
                if key not in cap_cache:
                    if len(cap_cache) > 40:
                        cap_cache.clear()
                    cap_cache[key] = caption_layer(tl, c, act)
                L = cap_cache[key]
                img = img * (1 - L[:, 3:]) + L[:, :3] * L[:, 3:]
                break
        if t > tl.dur - tl.end_fade:
            img = img * max(0.0, (tl.dur - t) / tl.end_fade)
        if t < 0.4:
            img = img * (t / 0.4)
        return (img.clamp(0, 1)[0].permute(1, 2, 0) * 255).round().to(torch.uint8)

    with torch.inference_mode():
        if preview_times is not None:
            return [Image.fromarray(frame(int(tt * FPS)).cpu().numpy()) for tt in preview_times]
        silent = out_path + ".silent.mp4"
        ff = subprocess.Popen([FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                               "-r", str(FPS), "-i", "-", "-c:v", "h264_nvenc", "-preset", "p7", "-tune", "hq",
                               "-rc", "vbr", "-cq", "17", "-b:v", "0", "-profile:v", "high", "-pix_fmt", "yuv420p",
                               silent], stdin=subprocess.PIPE)
        for i in range(n):
            ff.stdin.write(frame(i).cpu().numpy().tobytes())
        ff.stdin.close()
        ff.wait()
    lufs = "-14" if tl.cap_style == "short" else "-16"          # Instagram / YouTube loudness targets
    subprocess.run([FFMPEG, "-v", "error", "-y", "-i", silent, "-i", wav_path, "-c:v", "copy",
                    "-af", f"loudnorm=I={lufs}:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac",
                    "-b:a", "192k", "-shortest", "-movflags", "+faststart", out_path], check=True)
    os.remove(silent)
