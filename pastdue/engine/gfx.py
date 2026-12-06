"""Low-res pixel canvas helpers for PAST DUE. Everything is drawn at 480x270 and scaled x4 with no smoothing."""

from __future__ import annotations

import os
import random
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont

W, H = 480, 270
FPS = 24
INK = (21, 18, 28)
ORANGE = (255, 122, 26)
PAPER = (236, 226, 200)
WHITE = (245, 240, 230)

_FONTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "fonts")


@lru_cache(maxsize=None)
def font(name: str = "VT323", size: int = 16) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(os.path.join(_FONTS, name + ".ttf"), size)


def pen(img: Image.Image) -> ImageDraw.ImageDraw:
    d = ImageDraw.Draw(img)
    d.fontmode = "1"  # no anti-aliasing: hard pixels
    return d


def text(d, xy, s, fill=WHITE, f=None, outline=None, anchor="la"):
    f = f or font()
    x, y = xy
    if outline is not None:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx or dy:
                    d.text((x + dx, y + dy), s, font=f, fill=outline, anchor=anchor)
    d.text((x, y), s, font=f, fill=fill, anchor=anchor)


def text_w(s, f=None) -> int:
    f = f or font()
    return int(f.getlength(s))


def wrap(s: str, max_w: int, f=None) -> list[str]:
    words, lines, cur = s.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_w(trial, f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def shade(c, k: float):
    """k<1 darkens, k>1 lightens."""
    if k <= 1:
        return tuple(int(v * k) for v in c[:3])
    return tuple(int(v + (255 - v) * (k - 1)) for v in c[:3])


def mix(a, b, k: float):
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))


def bands(d, x0, y0, x1, y1, top, bottom, n=8):
    """Stepped vertical gradient (no smooth blends)."""
    hgt = y1 - y0
    for i in range(n):
        ya = y0 + hgt * i // n
        yb = y0 + hgt * (i + 1) // n
        d.rectangle([x0, ya, x1, yb], fill=mix(top, bottom, i / max(1, n - 1)))


def dither(d, x0, y0, x1, y1, c, step=2, phase=0):
    """Checker dots of colour c over a rectangle."""
    for y in range(y0, y1 + 1):
        for x in range(x0 + ((y + phase) % step), x1 + 1, step):
            if (x + y) % 2 == 0:
                d.point((x, y), fill=c)


def stars(d, w, h, seed=1, n=120, y_max=None):
    r = random.Random(seed)
    for _ in range(n):
        x, y = r.randrange(w), r.randrange(y_max or h)
        c = r.choice([(255, 255, 255), (180, 190, 255), (255, 230, 180), (120, 130, 170)])
        d.point((x, y), fill=c)
        if r.random() < 0.08:
            d.point((x + 1, y), fill=c)
            d.point((x, y + 1), fill=c)


def sticker(d, cx, cy, w=30, label="SEIZED", tilt=0):
    """The Bureau's orange sticker."""
    h = max(7, w * 2 // 5)
    x0, y0 = cx - w // 2, cy - h // 2
    d.rectangle([x0 + 1, y0 + 1, x0 + w + 1, y0 + h + 1], fill=INK)
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=ORANGE)
    d.rectangle([x0, y0, x0 + w, y0 + 1], fill=shade(ORANGE, 1.4))
    if w >= 26:
        f = font("Silkscreen", 8)
        d.text((cx + 1, cy), label, font=f, fill=INK, anchor="mm")
    else:
        d.line([x0 + 2, cy, x0 + w - 2, cy], fill=INK)


def darken(img: Image.Image, k: float, tint=(10, 12, 40)) -> Image.Image:
    """Blend the whole picture toward a night tint."""
    if k <= 0:
        return img
    return Image.blend(img, Image.new("RGB", img.size, tint), min(1.0, k))
