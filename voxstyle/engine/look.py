"""The Vox collage look as code: print treatment, sticker borders, tape, torn photo panels, labels, stamps, marks.

Every function returns a PIL RGBA image sized for a 1920x1080 frame, so print textures (halftone cells, borders)
are in screen pixels. Palette = cream paper + charcoal ink + ONE accent (set ACCENT before building).
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "fonts")
INK = (30, 28, 26)
PAPER = (243, 236, 222)
WHITE = (252, 250, 244)
ACCENT = (224, 68, 43)


def set_accent(rgb):
    """The film's one accent colour (red for POWER LEVEL: 4). Call before building any layer."""
    global ACCENT
    ACCENT = tuple(rgb)


def font(name, size):
    files = {"display": "Anton-Regular.ttf", "bold": "ArchivoBlack-Regular.ttf", "type": "SpecialElite-Regular.ttf",
             "mono": "CourierPrime-Bold.ttf", "sans": "Inter.ttf"}
    if name == "cjk":
        return ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", size)
    return ImageFont.truetype(os.path.join(FONTS, files[name]), size)


def _smooth(a, lo, hi):
    t = np.clip((a - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ print treatment
def halftone_screen(gray, cell=5.5, angle=45):
    """gray 0..1 (1 = white) -> ink coverage 0..1 of an AM halftone screen."""
    h, w = gray.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    u = (xx * c - yy * s) / cell
    v = (xx * s + yy * c) / cell
    p = 0.5 + 0.25 * (np.cos(2 * np.pi * u) + np.cos(2 * np.pi * v))
    dark = 1 - gray
    return np.clip((p + dark - 1) / 0.14 + 0.5, 0, 1)


def print_look(img, width=None, height=None, screen=0.42, keep_red=True, contrast=1.0):
    """Photo -> printed cutout: tonal B/W on warm paper with a halftone screen; reds survive as the accent colour."""
    img = img.convert("RGBA")
    if width or height:
        if width and not height:
            height = round(img.height * width / img.width)
        if height and not width:
            width = round(img.width * height / img.height)
        img = img.resize((width, height), Image.LANCZOS)
    a = np.asarray(img).astype(np.float32) / 255
    rgb, alpha = a[..., :3], a[..., 3]
    lum = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
    m = alpha > 0.5
    lo, hi = (np.percentile(lum[m], 2), np.percentile(lum[m], 98)) if m.any() else (0, 1)
    g = np.clip((lum - lo) / max(hi - lo, 1e-3), 0, 1)
    g = np.clip(0.5 + (g - 0.5) * contrast, 0, 1) ** 0.92
    ink = halftone_screen(g)
    tone = g * (1 - screen) + (1 - ink) * screen
    out = np.array(INK, np.float32) / 255 * (1 - tone[..., None]) + np.array(WHITE, np.float32) / 255 * tone[..., None]
    if keep_red:
        mx, mn = rgb.max(-1), rgb.min(-1)
        sat = (mx - mn) / np.maximum(mx, 1e-3)
        r, gg, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        redness = (_smooth(sat, 0.32, 0.5) * _smooth(r - np.maximum(gg, b), 0.10, 0.22) * _smooth(mx, 0.12, 0.25)
                   * _smooth(1 - gg / np.maximum(r, 1e-3), 0.45, 0.58))       # true reds only, not orange/fries
        shade = np.clip(0.35 + 0.95 * g, 0, 1.15)[..., None]
        red = np.clip(np.array(ACCENT, np.float32) / 255 * shade, 0, 1)
        red = red * (1 - 0.25 * ink[..., None]) + 0.25 * ink[..., None] * red * 0.55
        out = out * (1 - redness[..., None]) + red * redness[..., None]
    res = np.dstack([out, alpha])
    return Image.fromarray((np.clip(res, 0, 1) * 255).astype(np.uint8), "RGBA")


def tint_glow(img, color=(255, 140, 50)):
    """Make a grey stone orb glow (the seventh pearl)."""
    a = np.asarray(img.convert("RGBA")).astype(np.float32) / 255
    lum = a[..., :3] @ np.array([0.299, 0.587, 0.114], np.float32)
    lum = np.clip((lum - lum[a[..., 3] > 0.5].min()) / (np.ptp(lum[a[..., 3] > 0.5]) + 1e-3), 0, 1)
    col = np.array(color, np.float32) / 255
    rgb = np.clip(col * (0.55 + 0.75 * lum[..., None]) + 0.25 * lum[..., None] ** 3, 0, 1)
    return Image.fromarray((np.dstack([rgb, a[..., 3]]) * 255).astype(np.uint8), "RGBA")


# ------------------------------------------------------------------ sticker border + shadow
def sticker(img, border=9, shadow=(7, 10), blur=9, shadow_alpha=0.34, edge=WHITE):
    """White die-cut sticker edge + soft drop shadow. Returns a padded RGBA."""
    img = img.convert("RGBA")
    pad = border + max(abs(shadow[0]), abs(shadow[1])) + blur * 2 + 4
    W, H = img.width + 2 * pad, img.height + 2 * pad
    alpha = np.zeros((H, W), np.float32)
    alpha[pad:pad + img.height, pad:pad + img.width] = np.asarray(img)[..., 3] / 255
    solid = alpha > 0.45
    if border:
        yy, xx = np.mgrid[-border:border + 1, -border:border + 1]
        disk = xx * xx + yy * yy <= border * border
        grown = ndimage.binary_dilation(solid, structure=disk)
        grown = ndimage.binary_closing(grown, structure=np.ones((5, 5)))
    else:
        grown = solid
    ga = ndimage.gaussian_filter(grown.astype(np.float32), 0.8)
    sh = ndimage.shift(ga, (shadow[1], shadow[0]), order=1)
    sh = ndimage.gaussian_filter(sh, blur) * shadow_alpha
    out = np.zeros((H, W, 4), np.float32)
    out[..., :3] = np.array(INK, np.float32) / 255
    out[..., 3] = sh
    e = np.array(edge, np.float32) / 255
    out[..., :3] = out[..., :3] * (1 - ga[..., None]) + e * ga[..., None]
    out[..., 3] = ga + out[..., 3] * (1 - ga)
    base = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), "RGBA")
    base.alpha_composite(img, (pad, pad))
    return base


def ghost(sticker_img):
    """The 'gone' version of a sticker: an empty white die-cut silhouette with a faint pencil edge."""
    a = np.asarray(sticker_img)[..., 3].astype(np.float32) / 255
    solid = (a > 0.6).astype(np.float32)
    edge = solid - ndimage.binary_erosion(solid > 0.5, iterations=2)
    out = np.zeros(a.shape + (4,), np.float32)
    out[..., :3] = np.array(PAPER, np.float32) / 255 * 1.02
    out[..., 3] = solid * 0.92
    out[..., :3] = out[..., :3] * (1 - edge[..., None] * 0.6) + np.array(INK, np.float32) / 255 * edge[..., None] * 0.6
    sh = ndimage.gaussian_filter(ndimage.shift(solid, (6, 4)), 6) * 0.18
    out[..., 3] = np.maximum(out[..., 3], sh)
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), "RGBA")


def circle_crop(img, cx, cy, r):
    im = img.convert("RGBA").crop((cx - r, cy - r, cx + r, cy + r))
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).ellipse((1, 1, 2 * r - 2, 2 * r - 2), fill=255)
    im.putalpha(m.filter(ImageFilter.GaussianBlur(0.8)))
    return im


# ------------------------------------------------------------------ paper, panels, tape
def noise_field(h, w, scale, seed):
    rng = np.random.default_rng(seed)
    n = rng.standard_normal((h // scale + 3, w // scale + 3)).astype(np.float32)
    n = ndimage.zoom(n, scale, order=3)[:h, :w]
    return n / (n.std() + 1e-6)


def paper_bg(path=None, size=(1920, 1080), tint=None, seed=3):
    W, H = size
    if path and os.path.exists(path):
        im = Image.open(path).convert("RGB")
        s = max(W / im.width, H / im.height)
        im = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS)
        im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))
        a = np.asarray(im).astype(np.float32)
        # pull toward the palette cream, keep the fibres
        a = a * 0.55 + np.array(PAPER, np.float32) * 0.45 + (a - a.mean((0, 1))) * 0.35
    else:
        a = np.ones((H, W, 3), np.float32) * np.array(PAPER, np.float32)
        a += noise_field(H, W, 64, seed)[..., None] * 4 + noise_field(H, W, 4, seed + 1)[..., None] * 2.5
    if tint is not None:
        lum = a.mean(-1, keepdims=True) / 235
        a = np.array(tint, np.float32) * (0.82 + 0.22 * lum) + noise_field(H, W, 3, seed + 2)[..., None] * 3
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = ((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2
    a *= (1 - 0.10 * np.clip(v - 0.3, 0, 1))[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB").convert("RGBA")


def torn_edge_alpha(w, h, inset, amp=4.0, seed=1):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.minimum.reduce([xx - inset, (w - 1 - inset) - xx, yy - inset, (h - 1 - inset) - yy])
    n = noise_field(h, w, 18, seed) * amp + noise_field(h, w, 3, seed + 7) * amp * 0.35
    return np.clip(d + n + 0.5, 0, 1)


def paper_panel(w, h, color=WHITE, torn=True, seed=5, shadow=True):
    """A blank paper sheet (torn edges, drop shadow) to pin things on."""
    pad = 30
    W, H = w + 2 * pad, h + 2 * pad
    al = torn_edge_alpha(W, H, pad, 3.5, seed) if torn else np.pad(np.ones((h, w), np.float32), pad)
    rgb = np.ones((H, W, 3), np.float32) * np.array(color, np.float32) / 255
    rgb += noise_field(H, W, 3, seed + 3)[..., None] * 0.012
    out = np.dstack([rgb, al])
    if shadow:
        sh = ndimage.gaussian_filter(ndimage.shift(al, (10, 7)), 10) * 0.30
        a2 = al + sh * (1 - al)
        col = (rgb * al[..., None] + np.array(INK, np.float32) / 255 * (sh * (1 - al))[..., None]) / np.maximum(a2, 1e-4)[..., None]
        out = np.dstack([col, a2])
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), "RGBA")


def photo_panel(photo, width, crop=None, margin=16, seed=7, keep_red=True):
    """Archival print: a photo in the print look inside a torn white border."""
    im = photo.convert("RGBA")
    if crop:
        W, H = im.size
        im = im.crop((int(crop[0] * W), int(crop[1] * H), int(crop[2] * W), int(crop[3] * H)))
    pic = print_look(im, width=width, keep_red=keep_red, screen=0.38)
    w, h = pic.width + 2 * margin, pic.height + 2 * margin
    panel = paper_panel(w, h, WHITE, torn=True, seed=seed)
    panel.alpha_composite(pic, (30 + margin, 30 + margin))
    return panel


def tape(w=170, h=46, color=(232, 222, 182), alpha=0.80, seed=2):
    rng = random.Random(seed)
    a = np.zeros((h, w), np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    tooth = 5
    zl = 6 + 4 * np.abs(((yy / tooth) % 2) - 1) + rng.random() * 2
    zr = w - 6 - 4 * np.abs((((yy + 2) / tooth) % 2) - 1)
    a = ((xx > zl) & (xx < zr)).astype(np.float32) * alpha
    a *= 1 + noise_field(h, w, 6, seed) * 0.03
    rgb = np.ones((h, w, 3), np.float32) * np.array(color, np.float32) / 255
    rgb *= (1 + noise_field(h, w, 2, seed + 1) * 0.02)[..., None]
    edge = (yy < 2) | (yy > h - 3)
    rgb[edge] *= 0.93
    return Image.fromarray((np.clip(np.dstack([rgb, a]), 0, 1) * 255).astype(np.uint8), "RGBA")


# ------------------------------------------------------------------ type
def text_img(text, fnt, fill=INK, stroke=0, stroke_fill=INK, spacing=8, align="left", pad=6, width=None):
    """Rendered text on a transparent canvas, tight to the glyphs (plus pad). width: canvas width for left-aligned
    typewriter reveals, so every prefix renders at the same place."""
    d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    bb = d0.multiline_textbbox((0, 0), text, font=fnt, spacing=spacing, align=align, stroke_width=stroke)
    W = math.ceil((width or (bb[2] - bb[0])) + 2 * pad)          # centred multiline boxes come back fractional
    H = math.ceil(bb[3] - bb[1] + 2 * pad)
    im = Image.new("RGBA", (W, H))
    ImageDraw.Draw(im).multiline_text((pad - bb[0], pad - bb[1]), text, font=fnt, fill=fill, spacing=spacing,
                                      align=align, stroke_width=stroke, stroke_fill=stroke_fill)
    return im


def type_frames(text, fnt, fill=INK, spacing=10):
    """Typewriter: returns f(n) -> image of the first n characters, all on the full text's canvas."""
    d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    bb = d0.multiline_textbbox((0, 0), text, font=fnt, spacing=spacing)
    W, H = bb[2] - bb[0] + 12, bb[3] - bb[1] + 12
    cache = {}

    def f(n):
        n = max(0, min(len(text), n))
        if n not in cache:
            im = Image.new("RGBA", (W, H))
            ImageDraw.Draw(im).multiline_text((6 - bb[0], 6 - bb[1]), text[:n], font=fnt, fill=fill, spacing=spacing)
            cache[n] = im
        return cache[n]
    return f, (W, H)


def label(text, fnt, fg=INK, bg=WHITE, padx=18, pady=12, shadow=True, seed=4):
    t = text_img(text, fnt, fg, pad=0)
    w, h = t.width + 2 * padx, t.height + 2 * pady
    card = Image.new("RGBA", (w, h), bg + (255,))
    card.alpha_composite(t, (padx, pady))
    return sticker(card, border=0, shadow=(5, 7), blur=6, shadow_alpha=0.28) if shadow else card


def stamp(text, fnt, color=None, rot=-8, seed=9, border=8):
    """Rubber stamp: bordered caps, worn ink."""
    color = color or ACCENT
    t = text_img(text, fnt, color + (255,), pad=0)
    p = 22
    w, h = t.width + 2 * p, t.height + 2 * p
    im = Image.new("RGBA", (w + 20, h + 20))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, 10 + w, 10 + h), radius=14, outline=color + (255,), width=border)
    im.alpha_composite(t, (10 + p, 10 + p))
    a = np.asarray(im).astype(np.float32)
    n = noise_field(im.height, im.width, 3, seed) + 0.6 * noise_field(im.height, im.width, 14, seed + 1)
    a[..., 3] *= np.clip(n * 0.6 + 1.25, 0, 1) * 0.92
    im = Image.fromarray(a.astype(np.uint8), "RGBA")
    return im.rotate(rot, resample=Image.BICUBIC, expand=True)


# ------------------------------------------------------------------ hand-drawn marks (accent)
def ring(w, h, color=None, width=7, seed=3, loops=1.15):
    """Hand-drawn marker ellipse (slightly more than one loop). Reveal with the 'sweep' entrance."""
    color = color or ACCENT
    rng = np.random.default_rng(seed)
    pad = width * 3
    im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad))
    d = ImageDraw.Draw(im)
    n = 220
    ph = rng.random(3) * 6
    pts = []
    for i in range(n + 1):
        t = -math.pi / 2 + loops * 2 * math.pi * i / n
        wob = 1 + 0.035 * math.sin(3 * t + ph[0]) + 0.02 * math.sin(7 * t + ph[1]) + 0.04 * i / n
        pts.append((pad + w / 2 + math.cos(t) * w / 2 * wob, pad + h / 2 + math.sin(t) * h / 2 * wob))
    d.line(pts, fill=color + (235,), width=width, joint="curve")
    return im


def scribble_line(w, color=None, width=8, seed=2, h=24):
    color = color or ACCENT
    rng = np.random.default_rng(seed)
    im = Image.new("RGBA", (w + 20, h + 20))
    pts = [(10 + w * i / 40, 10 + h / 2 + rng.normal() * 1.6 + (i / 40 - 0.5) * 6) for i in range(41)]
    ImageDraw.Draw(im).line(pts, fill=color + (240,), width=width, joint="curve")
    return im


def arrow(length, color=None, width=9, head=34):
    color = color or ACCENT
    im = Image.new("RGBA", (length + head + 20, head * 2 + 20))
    d = ImageDraw.Draw(im)
    y = im.height // 2
    d.line([(10, y + 3), (length, y - 2)], fill=color + (245,), width=width)
    d.polygon([(length + head, y - 2), (length - 6, y - head), (length - 6, y + head)], fill=color + (245,))
    return im


def highlight(w, h, color=None, seed=6):
    """Marker-pen highlight bar with rough ends (sits behind words)."""
    color = color or ACCENT
    a = torn_edge_alpha(w + 20, h + 20, 10, 2.5, seed)
    rgb = np.ones((h + 20, w + 20, 3), np.float32) * np.array(color, np.float32) / 255
    return Image.fromarray((np.dstack([rgb, a * 0.95]) * 255).astype(np.uint8), "RGBA")


def reticle(r, color=None, width=6):
    color = color or ACCENT
    s = 2 * r + 80
    im = Image.new("RGBA", (s, s))
    d = ImageDraw.Draw(im)
    c = s / 2
    d.ellipse((c - r, c - r, c + r, c + r), outline=color + (240,), width=width)
    d.ellipse((c - r * 0.62, c - r * 0.62, c + r * 0.62, c + r * 0.62), outline=color + (150,), width=3)
    for ang in range(0, 360, 90):
        a = math.radians(ang)
        d.line([(c + math.cos(a) * (r - 18), c + math.sin(a) * (r - 18)), (c + math.cos(a) * (r + 36), c + math.sin(a) * (r + 36))],
               fill=color + (240,), width=width)
    for ang in range(0, 360, 15):
        a = math.radians(ang)
        d.line([(c + math.cos(a) * (r + 8), c + math.sin(a) * (r + 8)), (c + math.cos(a) * (r + 16), c + math.sin(a) * (r + 16))],
               fill=color + (200,), width=2)
    return im


def bar(w, h, color=INK, seed=1):
    a = torn_edge_alpha(w + 8, h + 8, 4, 1.2, seed)
    rgb = np.ones((h + 8, w + 8, 3), np.float32) * np.array(color, np.float32) / 255
    ink = halftone_screen(np.full((h + 8, w + 8), 0.25, np.float32), cell=5)
    rgb = rgb * (0.9 + 0.1 * ink[..., None])
    return Image.fromarray((np.dstack([np.clip(rgb, 0, 1), a]) * 255).astype(np.uint8), "RGBA")


def seal(text, r=70, color=None):
    color = color or ACCENT
    im = Image.new("RGBA", (2 * r + 10, 2 * r + 10))
    d = ImageDraw.Draw(im)
    d.ellipse((5, 5, 5 + 2 * r, 5 + 2 * r), fill=color + (235,))
    f = font("cjk", int(r * 1.15))
    bb = d.textbbox((0, 0), text, font=f)
    d.text((5 + r - (bb[0] + bb[2]) / 2, 5 + r - (bb[1] + bb[3]) / 2), text, font=f, fill=WHITE + (255,))
    a = np.asarray(im).astype(np.float32)
    a[..., 3] *= np.clip(noise_field(im.height, im.width, 3, 4) * 0.5 + 1.3, 0, 1)
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def grain_frames(size=(1920, 1080), n=4, strength=9, seed=1):
    W, H = size
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n):
        g = rng.normal(0, 1, (H, W)).astype(np.float32)
        a = np.zeros((H, W, 4), np.uint8)
        a[..., :3] = np.where(g[..., None] > 0, 255, 0)
        a[..., 3] = np.clip(np.abs(g) * strength, 0, 255).astype(np.uint8)
        out.append(Image.fromarray(a, "RGBA"))
    return out
