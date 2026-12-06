"""Post effects for the low-budget-but-DRAMATIC look (added after the ep01 review, 2026-11-22).

Everything here happens in the cut, on finished frames, so none of it can make the video model re-draw a face:
  push      slow digital push-in over the whole shot (replaces LTX camera push-ins, which re-drew faces mid-shot)
  crash     short-drama crash zoom: 1.0 -> 1.22 in 5 frames at `crash_at` seconds, with a hit in the mix
  freeze    hold the last frame, drained of colour, with a character name card (the AI-drama intro trope)
  flashback warm sepia, lifted blacks, heavy vignette, gate weave + flicker
  lower3    a TV news lower third drawn on screen (the model writes gibberish banners, so we draw a real one)
  letterbox scope bars (episode-level LETTERBOX = picture aspect, e.g. 2.22)
"""

from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import build as B

W, H = B.W, B.H
FREEZE = 2.2          # seconds a freeze-frame name card holds


def _zoom(fr, z, cx=0.5, cy=0.45):
    if z <= 1.001:
        return fr
    h, w = fr.shape[:2]
    cw, ch = w / z, h / z
    x0 = min(max(0, cx * w - cw / 2), w - cw)
    y0 = min(max(0, cy * h - ch / 2), h - ch)
    im = Image.fromarray(fr).resize((w, h), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
    return np.asarray(im)


def push(fr, k, amount=0.08, to=(0.5, 0.42)):
    """k = 0..1 through the shot; ease in-out."""
    e = k * k * (3 - 2 * k)
    return _zoom(fr, 1 + amount * e, *to)


def crash(fr, t, at, amount=0.22, to=(0.5, 0.40)):
    if t < at:
        return fr
    k = min(1.0, (t - at) / 0.2)
    k = 1 - (1 - k) ** 3
    out = _zoom(fr, 1 + amount * k, *to)
    if k < 1:                                                      # a touch of motion blur while it snaps in
        out = np.asarray(Image.fromarray(out).filter(ImageFilter.GaussianBlur(2.5 * (1 - k))))
    return out


def flashback(fr, t, rng):
    x = fr.astype(np.float32) / 255
    lum = x @ np.array([0.299, 0.587, 0.114], np.float32)
    sep = np.stack([lum * 1.07 + 0.05, lum * 0.95 + 0.03, lum * 0.74 + 0.01], -1)
    x = 0.82 * sep + 0.18 * x
    x = 0.08 + x * 0.86                                            # lifted, faded blacks
    x *= B.VIG ** 1.8
    x *= 1 + 0.035 * np.sin(t * 37.0) * rng.random()              # projector flicker
    x += rng.normal(0, 0.03, (H // 3, W // 3, 1)).repeat(3, 0).repeat(3, 1)[:H, :W]
    out = (np.clip(x, 0, 1) * 255).astype(np.uint8)
    dy, dx = rng.integers(-3, 4, 2)                                # gate weave
    return np.roll(np.roll(out, dy, 0), dx, 1)


def freeze_look(fr, k):
    """k = 0..1 through the hold: colour drains in the first 0.25."""
    x = fr.astype(np.float32)
    lum = (x @ np.array([0.299, 0.587, 0.114], np.float32))[..., None]
    a = min(1.0, k * 4) * 0.85
    x = x * (1 - a) + lum * a
    x = x * (1 - 0.25 * a)
    return np.clip(x, 0, 255).astype(np.uint8)


def name_card(img, name, role, k):
    """Bold name + role line, slides in from the left."""
    a = min(1.0, k * 5)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    x = int(110 - 60 * (1 - a))
    y = int(H * 0.60)
    fn, fr_ = B.font(B.FONT_TITLE, 118), B.font(B.FONT_SUB, 44)
    d.rectangle([x - 26, y - 8, x - 14, y + 182], fill=(230, 40, 40, int(255 * a)))
    d.text((x, y), name.upper(), font=fn, fill=(255, 255, 255, int(255 * a)), stroke_width=4, stroke_fill=(0, 0, 0, int(200 * a)))
    d.text((x + 4, y + 136), role, font=fr_, fill=(255, 214, 90, int(255 * a)), stroke_width=3, stroke_fill=(0, 0, 0, int(200 * a)))
    img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"))
    return img


def lower3(img, tag, headline, box=(540, 780, 1380, 904), live=True):
    """News lower third sized to the TV screen in the frame. Slightly softened so it sits in the CRT image."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    th = int(h * 0.62)
    tag_f = B.font(B.FONT_SUB, int(th * 0.48))
    tw = int(d.textlength(tag, font=tag_f)) + 36
    d.rectangle([0, 0, tw, th], fill=(200, 16, 30, 255))
    d.text((tw // 2, th // 2), tag, font=tag_f, fill=(255, 255, 255), anchor="mm")
    d.rectangle([tw, 0, w, th], fill=(245, 245, 248, 255))
    hf = B.font(B.FONT_SUB, int(th * 0.50))
    while d.textlength(headline, font=hf) > w - tw - 30 and hf.size > 10:
        hf = B.font(B.FONT_SUB, hf.size - 2)
    d.text((tw + 18, th // 2), headline, font=hf, fill=(18, 22, 40), anchor="lm")
    d.rectangle([0, th, w, h], fill=(16, 28, 70, 255))
    sf = B.font(B.FONT_SUB, int((h - th) * 0.55))
    d.text((14, th + (h - th) // 2), ("LIVE  •  " if live else "") + "CHANNEL 7 NEWS  •  12:47 AM", font=sf,
           fill=(220, 228, 255), anchor="lm")
    ov = ov.filter(ImageFilter.GaussianBlur(1.1))
    base = img.convert("RGBA")
    base.alpha_composite(ov, (x0, y0))
    img.paste(base.convert("RGB"))
    return img


def th_lower(img, name, title, k):
    """Mockumentary talking-head lower third: white name on black + title strip, slides in from the left."""
    a = min(1.0, k)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    x = int(60 - 80 * (1 - a))
    y = int(H * 0.60)
    fn, ft = B.font(B.FONT_SUB, 52), B.font(B.FONT_SUB, 32)
    nw = d.textlength(name, font=fn)
    tw = d.textlength(title, font=ft) if title else 0
    d.rectangle([x, y, x + nw + 40, y + 74], fill=(12, 12, 12, int(235 * a)))
    d.text((x + 20, y + 37), name, font=fn, fill=(255, 255, 255, int(255 * a)), anchor="lm")
    if title:
        d.rectangle([x, y + 74, x + tw + 40, y + 124], fill=(250, 250, 250, int(235 * a)))
        d.text((x + 20, y + 99), title, font=ft, fill=(15, 15, 15, int(255 * a)), anchor="lm")
    img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"))
    return img


def pow(img, text, k):
    """Comic-book burst (Avengers spoof): jagged red star, white letters, pops in."""
    import math
    s = 0.6 + 0.4 * min(1.0, k) if k < 1 else 1.0
    R = int(min(W, H) * 0.36 * s)
    cx, cy = W // 2, int(H * 0.30)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    pts = []
    for i in range(36):
        r = R * (1.0 if i % 2 == 0 else 0.66) * (0.92 + 0.16 * ((i * 7919) % 13) / 13)
        ang = math.pi * i / 18
        pts.append((cx + math.cos(ang) * r * 1.1, cy + math.sin(ang) * r * 0.8))
    d.polygon(pts, fill=(222, 30, 40, 245))
    d.line(pts + [pts[0]], fill=(10, 10, 10, 255), width=9)
    f = B.font(B.FONT_TITLE, int(150 * s))
    while d.textlength(text, font=f) > R * 1.7 and f.size > 40:
        f = B.font(B.FONT_TITLE, f.size - 8)
    d.text((cx, cy), text, font=f, fill=(255, 236, 70, 255), anchor="mm", stroke_width=8, stroke_fill=(10, 10, 10, 255))
    img.paste(Image.alpha_composite(img.convert("RGBA"), ov.rotate(-6, center=(cx, cy), resample=Image.BICUBIC)).convert("RGB"))
    return img


def hook(img, lines, t, dur):
    """Big hook title in the top third for the first seconds of a short. lines = [(text, (r,g,b)), ...]"""
    if t > min(dur, 3.0):
        return img
    k = min(1.0, t / 0.18) * min(1.0, max(0.0, (min(dur, 3.0) - t) / 0.3))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    y = int(H * 0.10)
    for i, (text, col) in enumerate(lines):
        f = B.font(B.FONT_TITLE, 118 if i else 100)
        while d.textlength(text, font=f) > W - 90 and f.size > 40:
            f = B.font(B.FONT_TITLE, f.size - 6)
        d.text((W // 2, y), text, font=f, fill=col + (int(255 * k),), anchor="mt", stroke_width=9,
               stroke_fill=(0, 0, 0, int(255 * k)))
        y += int(f.size * 1.08)
    img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"))
    return img


def letterbox(fr, aspect):
    if not aspect:
        return fr
    bar = max(0, int(round((H - W / aspect) / 2)))
    if bar:
        fr = fr.copy()
        fr[:bar] = 0
        fr[H - bar:] = 0
    return fr
