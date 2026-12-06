"""FLAYEL, EXPLAINED reel kit (forked from TOKEN BY TOKEN): the voxstyle collage engine at 1080x1920, in Flayel's
brand: cream stage, Flayel blue as the one accent, the small bird badge on screen the whole time, ONE shiny-bird
sting per film (at the problem -> Flayel turn) that flies into the badge, the white word-by-word caption pill, and the
night-navy end card with flayel.com.

An episode's film.py does:
    R = kit.Reel(__file__)
    R.beat(1, "night"); R.add(img, x, y, R.w(1, "word"), enter="stamp"); R.end(1, push=(...))
    R.sting(t)                                  # the shiny bird, once
    return R.finish(drops=[...])

Layout (Instagram/TikTok safe zones): header 200-350, content band 380-1290, captions centred at y=1420,
nothing important below 1500 or right of x=980 in the caption band.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

import anim  # noqa: E402
import look as L  # noqa: E402
from anim import Layer  # noqa: E402
from bible import CAPTION_FIX, EPISODES, SERIES  # noqa: E402

W, H = 1080, 1920
ACCENT = (29, 111, 224)                       # Flayel blue #1D6FE0
NIGHT = (9, 14, 24)                           # Flayel night navy (#070B12, lifted a touch for paper grain)
CUT = os.path.join(HERE, "assets", "cut")
CUT_TBT = os.path.join(HERE, "..", "tbt", "assets", "cut")
PROPS = os.path.join(HERE, "assets", "props")
UI = os.path.join(HERE, "assets", "ui")
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
BIRD = os.path.join(ROOT, "flayel-videos", "2026-11-14", "motion", "public", "brand", "flayel-mark.png")
LEAD, TAIL, END_CARD = 0.10, 0.20, 2.2
CAP_Y = 1420
TOP = 380                     # first content row
BOTTOM = 1290                 # last content row
INK, PAPER, WHITE = L.INK, L.PAPER, L.WHITE
GRID = (150, 170, 196)
KRAFT = (214, 194, 160)


def setup():
    anim.set_size(W, H)
    L.set_accent(ACCENT)


setup()


# ------------------------------------------------------------------ clock
class Clock:
    def __init__(self, film_dir):
        self.dir = film_dir
        self.script = json.load(open(os.path.join(film_dir, "script.json"), encoding="utf-8"))
        self.dur = {b["id"]: b["duration"] for b in
                    json.load(open(os.path.join(film_dir, "audio", "vo_durations.json")))["beats"]}
        self.ids = [b["id"] for b in self.script["beats"]]
        self.T, t = {}, 0.0
        self.lead = {}
        for b in self.script["beats"]:
            k = b["id"]
            # the hook's picture is up on frame 1; its voice waits 0.45 s, because seamless.py moves the first 0.4 s
            # of the video to the end (dissolved into the last frame) and must not cut the first word
            self.lead[k] = 0.45 if k == 1 else LEAD
            self.T[k] = t
            t += self.lead[k] + self.dur[k] + TAIL
        self.end_card = t
        self.total = t + END_CARD
        self.words = {k: json.load(open(os.path.join(film_dir, "audio", "vo", f"beat_{k:02d}.words.json")))
                      for k in self.ids}

    @staticmethod
    def norm(w):
        return re.sub(r"[^a-z0-9]", "", w.lower())

    def idx(self, k, word, n=1, after=0):
        nw = self.norm(word)
        hits = [i for i, x in enumerate(self.words[k]) if self.norm(x["w"]) == nw and i >= after]
        if len(hits) < n:
            hits = [i for i, x in enumerate(self.words[k]) if self.norm(x["w"]).startswith(nw) and i >= after]
        if len(hits) < n:
            raise KeyError(f"beat {k}: word {word!r} #{n} not in {[x['w'] for x in self.words[k]]}")
        return hits[n - 1]

    def w(self, k, word, n=1, after=0):
        return self.T[k] + self.lead[k] + self.words[k][self.idx(k, word, n, after)]["t0"]

    def we(self, k, word, n=1, after=0):
        return self.T[k] + self.lead[k] + self.words[k][self.idx(k, word, n, after)]["t1"]

    def start(self, k):
        return self.T[k]

    def end(self, k):
        return self.T[k] + self.lead[k] + self.dur[k] + TAIL

    def voice_end(self, k):
        return self.T[k] + self.lead[k] + self.dur[k]


# ------------------------------------------------------------------ images
_cache = {}


def _load(path):
    if path not in _cache:
        _cache[path] = Image.open(path)
    return _cache[path]


def cut_path(name):
    p = os.path.join(CUT, name + ".png")
    return p if os.path.exists(p) else os.path.join(CUT_TBT, name + ".png")


def cut(name, height=None, width=None, border=8, screen=0.42, accent=False, contrast=1.05):
    """Halftone print cutout with a white sticker edge. accent=True prints it in Flayel blue instead of ink."""
    im = L.print_look(_load(cut_path(name)), width=width, height=height, keep_red=False,
                      screen=screen, contrast=contrast)
    if accent:
        im = recolor(im, ACCENT)
    return L.sticker(im, border=border, shadow=(6, 9), blur=8)


def recolor(img, ink):
    """Swap the ink of a print-look image for another colour (duotone)."""
    a = np.asarray(img).astype(np.float32)
    lum = (a[..., :3] @ np.array([0.299, 0.587, 0.114], np.float32)) / 255
    t = np.clip((lum - INK[0] / 255) / (WHITE[0] / 255 - INK[0] / 255), 0, 1)[..., None]
    rgb = np.array(ink, np.float32) * (1 - t) + np.array(WHITE, np.float32) * t
    return Image.fromarray(np.dstack([rgb, a[..., 3]]).astype(np.uint8), "RGBA")


def photo(name, width, seed=7, crop=None, path=None):
    """Torn-edge archival print of a raw photo (a prop, or any file via path=)."""
    return L.photo_panel(_load(path or os.path.join(PROPS, name + ".png")).convert("RGB"), width, crop=crop, seed=seed,
                         keep_red=False)


def ui(name, width, crop=None, seed=9, margin=14, path=None):
    """A REAL Flayel screenshot, kept in colour and legible, pinned as a torn-edge print (no halftone)."""
    im = _load(path or os.path.join(UI, name + ".png")).convert("RGB")
    if crop:
        w0, h0 = im.size
        im = im.crop((int(crop[0] * w0), int(crop[1] * h0), int(crop[2] * w0), int(crop[3] * h0)))
    h = round(im.height * width / im.width)
    im = im.resize((width, h), Image.LANCZOS).convert("RGBA")
    pan = L.paper_panel(width + 2 * margin, h + 2 * margin, WHITE, torn=True, seed=seed)
    pan.alpha_composite(im, (30 + margin, 30 + margin))
    return pan


def receipt(lines, width=520, size=34, total=None):
    """A drawn thermal-paper receipt (zigzag top/bottom, mono lines, dashed rules). lines[0] = the header."""
    f, fh = F("mono", size), F("bold", int(size * 1.1))
    lh = int(size * 1.55)
    h = 90 + lh * (len(lines) + (2 if total else 0)) + 60
    im = Image.new("RGBA", (width, h))
    d = ImageDraw.Draw(im)
    tooth = 14
    pts = [(0, tooth)] + [(x, 0 if (x // tooth) % 2 else tooth) for x in range(0, width + 1, tooth)] + [(width, tooth)]
    pts += [(width, h - tooth)] + [(x, h if (x // tooth) % 2 else h - tooth) for x in range(width, -1, -tooth)]
    d.polygon(pts, fill=(250, 249, 244, 255))
    y = 40
    t = L.text_img(lines[0], fh, INK + (255,), pad=0)
    im.alpha_composite(t, ((width - t.width) // 2, y))
    y += lh + 6
    for x in range(24, width - 24, 18):
        d.line((x, y, x + 9, y), fill=INK + (160,), width=2)
    y += 18
    for ln in lines[1:]:
        im.alpha_composite(L.text_img(ln, f, INK + (255,), pad=0), (28, y))
        y += lh
    if total:
        for x in range(24, width - 24, 18):
            d.line((x, y + 6, x + 9, y + 6), fill=INK + (160,), width=2)
        im.alpha_composite(L.text_img(total, fh, ACCENT + (255,), pad=0), (28, y + 24))
    return L.sticker(im, border=0, shadow=(5, 8), blur=7, shadow_alpha=0.28)


def bird(height):
    """The silver Flayel bird (brand mark, kept in its own colours)."""
    im = _load(BIRD).convert("RGBA")
    return im.resize((round(im.width * height / im.height), height), Image.LANCZOS)


def badge(height=58, dark=False):
    """Top-left brand badge: bird + FLAYEL in spaced mono, on a white pill."""
    b = bird(height)
    t = L.text_img("F L A Y E L", F("mono", int(height * 0.52)), (INK if not dark else WHITE) + (255,), pad=0)
    w, h = b.width + t.width + 46, height + 20
    im = Image.new("RGBA", (w, h))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2,
                                         fill=(WHITE if not dark else NIGHT) + (240,))
    im.alpha_composite(b, (14, 10))
    im.alpha_composite(t, (b.width + 28, (h - t.height) // 2))
    return im, (14 + b.width / 2, h / 2)          # image, bird centre inside it


def F(kind, size):
    return L.font(kind, size)


def text(s, size=90, color=INK, kind="display", stroke=0, stroke_fill=WHITE, align="center", spacing=8, pad=6):
    return L.text_img(s, F(kind, size), color + (255,) if len(color) == 3 else color, stroke=stroke,
                      stroke_fill=stroke_fill, align=align, spacing=spacing, pad=pad)


def mono(s, size=30, color=INK):
    return L.text_img(s, F("mono", size), color + (255,), pad=2)


def label(s, size=40, fg=WHITE, bg=INK, kind="bold", padx=20, pady=12):
    return L.label(s, F(kind, size), fg, bg, padx=padx, pady=pady)


def stamp(s, size=70, rot=-7, color=None):
    return L.stamp(s, F("bold", size), color=color, rot=rot)


def chip(s, size=44, fg=INK, bg=WHITE, kind="mono", padx=22, pady=14, radius=14, outline=None, shadow=True):
    """A token chip: rounded paper tag with mono type."""
    t = L.text_img(s, F(kind, size), fg + (255,), pad=0)
    w, h = t.width + 2 * padx, t.height + 2 * pady
    im = Image.new("RGBA", (w + 8, h + 8))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, 4 + w, 4 + h), radius=radius, fill=bg + (255,),
                        outline=(outline or INK) + (255,), width=4)
    im.alpha_composite(t, (4 + padx, 4 + pady))
    return L.sticker(im, border=0, shadow=(4, 6), blur=5, shadow_alpha=0.3) if shadow else im


def box(w, h, title="", size=40, fg=INK, bg=WHITE, kind="bold", outline=INK, width=6, radius=18, sub="", sub_size=28):
    """Diagram box: paper card, ink outline, centred title (+ small subtitle)."""
    im = Image.new("RGBA", (w + 12, h + 12))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, 6 + w, 6 + h), radius=radius, fill=bg + (255,), outline=outline + (255,), width=width)
    if title:
        t = L.text_img(title, F(kind, size), fg + (255,), pad=0, align="center")
        ty = 6 + (h - t.height) // 2 - (sub_size // 2 + 6 if sub else 0)
        im.alpha_composite(t, (6 + (w - t.width) // 2, ty))
        if sub:
            s = L.text_img(sub, F("mono", sub_size), fg + (255,), pad=0, align="center")
            im.alpha_composite(s, (6 + (w - s.width) // 2, ty + t.height + 12))
    return L.sticker(im, border=0, shadow=(5, 8), blur=7, shadow_alpha=0.28)


def panel(w, h, color=WHITE, seed=5, torn=True):
    return L.paper_panel(w, h, color, torn=torn, seed=seed)


def terminal(w, h, title="terminal", seed=3):
    """Dark terminal window on paper. Content origin (left, top) = (34, 96) in panel pixels (+30 paper pad)."""
    im = L.paper_panel(w, h, (26, 28, 34), torn=False, seed=seed)
    d = ImageDraw.Draw(im)
    for i, c in enumerate(((236, 95, 86), (240, 190, 70), (98, 200, 110))):
        d.ellipse((30 + 26 + i * 40, 30 + 24, 30 + 50 + i * 40, 30 + 48), fill=c + (255,))
    t = L.text_img(title, F("mono", 26), (150, 156, 170, 255), pad=0)
    im.alpha_composite(t, (30 + (w - t.width) // 2, 30 + 22))
    d.line((30, 30 + 72, 30 + w, 30 + 72), fill=(60, 64, 76, 255), width=2)
    return im


def bars_img(w, h, frac, color=None, bg=(225, 218, 204)):
    color = color or ACCENT
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=bg + (255,))
    if frac > 0:
        d.rounded_rectangle((0, 0, max(h, int(w * frac)) - 1, h - 1), radius=h // 2, fill=color + (255,))
    return im


def arrow(length, angle=0, color=None, width=10, head=34):
    a = L.arrow(length, color=color, width=width, head=head)
    return a.rotate(angle, resample=Image.BICUBIC, expand=True) if angle else a


def dots(n_cols, n_rows, cell=22, gap=6, color=INK, fill_n=None, accent_n=0):
    """A grid of small squares (GPU cores, tokens, experts...). The first accent_n are cobalt."""
    w, h = n_cols * (cell + gap) + gap, n_rows * (cell + gap) + gap
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    n = 0
    for r in range(n_rows):
        for c in range(n_cols):
            if fill_n is not None and n >= fill_n:
                break
            col = ACCENT if n < accent_n else color
            x, y = gap + c * (cell + gap), gap + r * (cell + gap)
            d.rounded_rectangle((x, y, x + cell, y + cell), radius=4, fill=col + (255,))
            n += 1
    return im


def thermometer(h=420, fill=0.7):
    """Drawn (not generated) thermometer: glass tube, cobalt liquid, plain ticks - no invented numbers."""
    w = 120
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    bulb = 46
    d.rounded_rectangle((w / 2 - 22, 6, w / 2 + 22, h - bulb), radius=22, fill=WHITE + (255,), outline=INK + (255,),
                        width=5)
    d.ellipse((w / 2 - bulb / 2 - 6, h - bulb * 1.5, w / 2 + bulb / 2 + 6, h - 4), fill=ACCENT + (255,),
              outline=INK + (255,), width=5)
    top = (h - bulb) - (h - bulb - 30) * fill
    d.rectangle((w / 2 - 9, top, w / 2 + 9, h - bulb * 0.9), fill=ACCENT + (255,))
    for i in range(10):
        y = 30 + i * (h - bulb - 50) / 9
        d.line((w / 2 + 24, y, w / 2 + (44 if i % 3 == 0 else 34), y), fill=INK + (255,), width=4)
    return L.sticker(im, border=6, shadow=(5, 7), blur=6)


def usbc_plug(w=420):
    """Drawn USB-C connector: black housing + the thin symmetric oval metal tip (generated images kept drawing USB-A)."""
    h = int(w * 0.42)
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    d.rectangle((0, h * 0.42, w * 0.30, h * 0.58), fill=(28, 28, 30, 255))                      # cable
    d.rounded_rectangle((w * 0.26, h * 0.18, w * 0.70, h * 0.82), radius=int(h * 0.2), fill=(32, 32, 36, 255))
    d.rounded_rectangle((w * 0.68, h * 0.30, w * 0.98, h * 0.70), radius=int(h * 0.2), fill=(196, 200, 206, 255),
                        outline=(120, 124, 130, 255), width=3)                                    # oval tip
    d.rounded_rectangle((w * 0.74, h * 0.44, w * 0.94, h * 0.56), radius=int(h * 0.06), fill=(60, 62, 68, 255))
    return L.sticker(im, border=6, shadow=(5, 7), blur=6)


def grid_bg(seed=4):
    bg = L.paper_bg(os.path.join(PROPS, "paper_v.png"), size=(W, H), seed=seed)
    d = ImageDraw.Draw(bg)
    for i, x in enumerate(range(0, W, 45)):
        d.line((x, 0, x, H), fill=GRID + (70 if i % 5 else 120,), width=1 if i % 5 else 2)
    for i, y in enumerate(range(0, H, 45)):
        d.line((0, y, W, y), fill=GRID + (70 if i % 5 else 120,), width=1 if i % 5 else 2)
    return bg


BG = {}


def bg(kind):
    if kind not in BG:
        paper = os.path.join(PROPS, "paper_v.png")
        BG[kind] = {"paper": lambda: L.paper_bg(paper, size=(W, H)),
                    "grid": grid_bg,
                    "kraft": lambda: L.paper_bg(paper, size=(W, H), tint=KRAFT, seed=6),
                    "accent": lambda: L.paper_bg(None, size=(W, H), tint=ACCENT, seed=8),
                    "ink": lambda: L.paper_bg(None, size=(W, H), tint=(36, 35, 40), seed=9),
                    "night": lambda: L.paper_bg(None, size=(W, H), tint=NIGHT, seed=10)}[kind]()
    return BG[kind]


# ------------------------------------------------------------------ the reel
class Reel:
    def __init__(self, film_file):
        self.dir = os.path.dirname(os.path.abspath(film_file))
        self.C = Clock(self.dir)
        s = self.C.script
        self.id, self.kind, self.title = s["id"], s["kind"], s["title"]
        self.project, self.score, self.stage = s.get("project"), s.get("score"), s.get("stage")
        self.hot = {self.C.norm(x) for x in s.get("hot", [])}
        self.f = anim.Film()
        self.f.duration = self.C.total
        self.f.grain = L.grain_frames(size=(W, H), n=4, strength=7)
        self.cams = []
        self.home = "paper"
        self.stung = False
        bimg, bc = badge()
        self.badge_img, self.badge_bird = bimg, (40 + bc[0], 245 - bimg.height / 2 + bc[1])
        for k in self.C.ids:
            self.f.vo.append((self.C.T[k] + self.C.lead[k], os.path.join(self.dir, "audio", "vo", f"beat_{k:02d}.mp3")))

    # timing shortcuts
    def w(self, k, word, n=1, after=0):
        return self.C.w(k, word, n, after)

    def we(self, k, word, n=1, after=0):
        return self.C.we(k, word, n, after)

    def S(self, k):
        return self.C.start(k)

    def E(self, k):
        return self.C.end(k)

    def beat(self, k, bg_kind=None, until=None):
        a = self.C.start(k)
        self.f.backgrounds.append((a, until if until is not None else self.C.end(k), bg(bg_kind or self.home)))
        return a

    def bg_at(self, a, b, bg_kind):
        self.f.backgrounds.append((a, b, bg(bg_kind)))

    def add(self, img, x, y, t0, enter="cut", dur_in=0.35, boil=0.3, **kw):
        return self.f.add(Layer(img, x, y, t0=t0, enter=enter, dur_in=dur_in, boil=boil, **kw))

    def typed(self, s, x, y, t0, dur, size=44, color=INK, kind="mono", parent=None, anchor="lt", spacing=12, sfx=True):
        frames, (tw, th) = L.type_frames(s, F(kind, size), color + (255,), spacing=spacing)
        cx, cy = (x + tw / 2, y + th / 2) if anchor == "lt" else (x, y)
        return self.f.add(Layer(None, cx, cy, t0=t0, enter="type", frames=frames, n_frames=len(s), dur_in=max(dur, 0.05),
                                boil=0, parent=parent, sfx="type" if sfx else False))

    def counter(self, values, x, y, t0, dur, size=200, color=INK, last_color=None, kind="display", parent=None,
                sfx="tick", **kw):
        cache = {}

        def frame(n):
            n = max(0, min(len(values) - 1, n))
            if n not in cache:
                last = n == len(values) - 1
                cache[n] = L.text_img(str(values[n]), F(kind, size), (last_color if last and last_color else color) + (255,),
                                      pad=10)
            return cache[n]
        return self.f.add(Layer(None, x, y, t0=t0, enter="type", frames=frame, n_frames=len(values) - 1, dur_in=dur,
                                boil=0, parent=parent, sfx=sfx, **kw))

    def grow_bar(self, x, y, w, h, frac, t0, dur=0.6, color=None, bg=(225, 218, 204), parent=None, steps=40):
        cache = {}

        def frame(n):
            if n not in cache:
                cache[n] = bars_img(w, h, frac * n / steps, color=color, bg=bg)
            return cache[n]
        return self.f.add(Layer(None, x + w / 2, y, t0=t0, enter="type", frames=frame, n_frames=steps, dur_in=dur,
                                boil=0, parent=parent, sfx=False))

    def sfx(self, t, kind):
        self.f.sfx.append((t, kind))

    def end(self, k, push=(1.0, 1.05, 540, 820), until=None):
        e = until if until is not None else self.C.end(k)
        mine = [l for l in self.f.layers[getattr(self.f, "_mark", 0):] if l.parent is None and l.z < 80]
        if mine:                                     # no drop areas: the beat's first element lands on its first frames
            first = min(mine, key=lambda l: l.t0)
            start = self.C.start(k)
            if first.t0 > start + 0.5 and not (first.t1 is not None and first.t1 <= start + 0.3):
                first.t0 = start + 0.12
        self.f.end_beat(e)
        for l in getattr(self, "_sting_layers", []):  # the bird finishes its flight across the cut
            l.t_kill = None
        if push:
            z0, z1, fx, fy = push
            self.cams.append((self.C.start(k), e, z0, z1, fx, fy))

    def source(self, t, until=None, y=1300):
        """The on-screen citation for a pain-point stat ('SOURCE: ...' from the script's src)."""
        s = self.C.script.get("src")
        if not s:
            return None
        im = L.label("SOURCE: " + s, F("mono", 24), INK, WHITE, padx=12, pady=8)
        if im.width > 1000:
            im = im.resize((1000, round(im.height * 1000 / im.width)), Image.LANCZOS)
        return self.add(im, W / 2, y, t, enter="fade", dur_in=0.25, boil=0, sfx=False, z=60,
                        t1=until, exit="fade" if until else None, dur_out=0.2)

    def cam(self, a, b, z0, z1, fx, fy):
        self.cams.append((a, b, z0, z1, fx, fy))

    def chapter(self, step, name, t, y=500, color=INK, sub_color=None):
        self.add(label(step, 34, WHITE, sub_color or ACCENT), 540, y - 95, t, enter="pop", dur_in=0.2)
        return self.add(text(name, 130, color), 540, y + 30, t + 0.08, enter="stamp", dur_in=0.25)

    # -------------------------------------------------- the shiny bird (once per film)
    def sting(self, t, x=540, y=840, height=520, hold=0.75):
        """The big silver bird: pops in with a light sweep across it, holds, then flies into the badge."""
        assert not self.stung, "one shiny-bird sting per film"
        self.stung = True
        b = bird(height)
        halo = Image.new("RGBA", (b.width + 260, b.height + 260))
        a = np.zeros((halo.height, halo.width), np.float32)
        yy, xx = np.mgrid[0:halo.height, 0:halo.width]
        r = np.hypot(xx - halo.width / 2, yy - halo.height / 2) / (halo.width / 2)
        a = np.clip(1 - r, 0, 1) ** 2 * 0.55
        hal = np.zeros((halo.height, halo.width, 4), np.uint8)
        hal[..., :3] = WHITE
        hal[..., 3] = (a * 255).astype(np.uint8)
        halo = Image.fromarray(hal, "RGBA")
        t_fly = t + 0.25 + hold
        tx, ty = self.badge_bird
        sc = (self.badge_img.height - 20) / height
        hl = self.add(halo, x, y, t, enter="fade", dur_in=0.2, depth=0.2, boil=0, sfx=False, z=70, t1=t_fly - 0.1,
                      exit="fade", dur_out=0.25)
        body = self.add(b, x, y, t, enter="pop", dur_in=0.28, depth=0.2, boil=0, sfx=False, z=71, t1=t_fly,
                        exit=("fly", tx, ty, sc), dur_out=0.55)
        self._sting_layers = [hl, body]
        alpha = np.asarray(b)[..., 3].astype(np.float32) / 255
        steps = 24

        def glint(n):
            p = n / steps
            band = np.clip(1 - np.abs((xx2 + yy2 * 0.6) / b.width - (p * 1.9 - 0.45)) / 0.09, 0, 1) ** 2
            g = np.zeros((b.height, b.width, 4), np.uint8)
            g[..., :3] = 255
            g[..., 3] = (band * alpha * 230).astype(np.uint8)
            return Image.fromarray(g, "RGBA")
        yy2, xx2 = np.mgrid[0:b.height, 0:b.width].astype(np.float32)
        self.f.add(Layer(None, 0, 0, t0=t + 0.12, enter="type", frames=glint, n_frames=steps, dur_in=0.6, boil=0,
                         parent=body, sfx=False, z=72, t1=t + 0.72, exit="fade", dur_out=0.05))
        self.sfx(t - 0.35, "riser")
        self.sfx(t + 0.05, "ding")
        self.sfx(t_fly, "whoosh")
        return t_fly + 0.55

    # -------------------------------------------------- chrome, captions, end card, music
    def _header(self):
        T = self.C.total
        self.f.add(Layer(self.badge_img, 40 + self.badge_img.width / 2, 245, t0=0, depth=0, boil=0, sfx=False, z=80))
        if self.kind == "flayel":
            n = int(self.id[1:])
            tag = label(f"EXPLAINED · {n:02d}", 28, WHITE, ACCENT, padx=14, pady=10)
        elif self.kind == "vision":
            tag = label(f"THE VISION · {int(self.id[1:]):02d}", 28, WHITE, INK, padx=14, pady=10)
        elif self.kind == "pain":
            tag = label(f"PAIN POINT · {int(self.id[1:]):02d}", 28, WHITE, INK, padx=14, pady=10)
        else:
            tag = label(f"IN FLAYEL · {self.project.upper()}", 26, WHITE, INK, padx=14, pady=10)
        room = 1040 - (40 + self.badge_img.width + 24)              # never crowd the bird badge
        if tag.width > room:
            tag = tag.resize((room, round(tag.height * room / tag.width)), Image.LANCZOS)
        self.f.add(Layer(tag, 1040 - tag.width / 2, 245, t0=0, depth=0, boil=0, sfx=False, z=80))
        steps = 300

        def prog(n):
            im = Image.new("RGBA", (W, 12))
            ImageDraw.Draw(im).rectangle((0, 0, int(W * n / steps), 11), fill=ACCENT + (255,))
            return im
        self.f.add(Layer(None, W / 2, 6, t0=0, enter="type", frames=prog, n_frames=steps, dur_in=T, depth=0, boil=0,
                         sfx=False, z=95))

    def _end_card(self):
        from bible import EPISODES
        t = self.C.end_card
        self.f.backgrounds.append((t, self.C.total + 1, bg("night")))
        self.f.add(Layer(bird(300), W / 2, 640, t0=t, enter="pop", dur_in=0.3, depth=0.6, boil=0, sfx="ding"))
        self.f.add(Layer(text("flayel.com", 150, WHITE, spacing=0), W / 2, 920, t0=t + 0.15, enter="stamp", dur_in=0.25,
                         depth=0.6, boil=0.2))
        if self.kind == "flayel":
            sub = "YOUR AI TOOLS FORGET. FLAYEL REMEMBERS."
        elif self.kind == "vision":
            sub = "MODELS CHANGE. YOUR VISION STAYS."
        elif self.kind == "pain":
            sub = "THE FIX: ONE MEMORY FOR YOUR PROJECT."
        else:
            sub = f"TRACKED IN FLAYEL · SHIP SCORE {self.score}/100"
        self.f.add(Layer(label(sub, 32, INK, WHITE, padx=18, pady=12), W / 2, 1070, t0=t + 0.4, enter=("slide", "up"),
                         dist=300, dur_in=0.3, depth=0.6))
        ids = [e["id"] for e in EPISODES]
        i = ids.index(self.id)
        nxt = EPISODES[(i + 1) % len(EPISODES)]
        nl = L.label(f"NEXT: {nxt['title']}", F("mono", 28), WHITE, ACCENT, padx=14, pady=10)
        self.f.add(Layer(nl, W / 2, 1190, t0=t + 0.65, enter="fade", dur_in=0.3, depth=0.6, boil=0, sfx=False))
        self.cams.append((t, self.C.total + 1, 1.0, 1.03, 540, 900))

    def _captions(self):
        """White caption pill, word by word: the spoken word sits on a blue chip, hot words are blue."""
        from bible import CAPTION_FIX
        C = self.C
        fnt = F("bold", 56)
        d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
        space = d0.textlength(" ", font=fnt)
        fixes = sorted(CAPTION_FIX.items(), key=lambda kv: -len(kv[0]))
        for b in C.script["beats"]:
            k = b["id"]
            tokens = b["narration"].split()
            bounds = C.words[k]
            tok_of, ti, off = [], 0, 0
            for x in bounds:
                nb = C.norm(x["w"])
                hit, j, o = None, ti, off
                for _ in range(4):
                    if j >= len(tokens):
                        break
                    if nb and C.norm(tokens[j])[o:].startswith(nb):
                        hit = (j, o)
                        break
                    j, o = j + 1, 0
                if hit:
                    j, o = hit
                    tok_of.append(j)
                    o += len(nb)
                    ti, off = (j + 1, 0) if o >= len(C.norm(tokens[j])) else (j, o)
                else:
                    tok_of.append(min(ti, len(tokens) - 1))
            # first spoken time of every token
            tok_t = {}
            for j, x in zip(tok_of, bounds):
                tok_t.setdefault(j, x["t0"])
            glue = set()
            low = [t.lower() for t in tokens]
            for src, _ in fixes:
                ps = src.lower().split()
                for i in range(len(tokens) - len(ps) + 1):
                    if low[i:i + len(ps)] == ps:
                        glue.update(range(i, i + len(ps) - 1))
            chunks, cur = [], []
            for i in range(len(tokens)):
                cur.append(i)
                txt = " ".join(tokens[j] for j in cur)
                nxt = len(txt) + 1 + (len(tokens[i + 1]) if i + 1 < len(tokens) else 0)
                if i in glue:
                    continue
                if (tokens[i][-1] in ".,:?!" and len(txt) > 7) or nxt > 22 or len(cur) >= 4:
                    chunks.append(cur)
                    cur = []
            if cur:
                chunks.append(cur)
            base = C.T[k] + C.lead[k]
            starts = [min((tok_t[j] for j in ch if j in tok_t), default=None) for ch in chunks]
            for ci, ch in enumerate(chunks):
                if starts[ci] is None:
                    continue
                a = base + starts[ci]
                nx = [x for x in starts[ci + 1:] if x is not None]
                bnd = base + nx[0] if nx else C.end(k) - 0.04
                # display words (caption fixes merge spoken phrases into one display word group)
                groups = []                       # (display text, token indices)
                i = 0
                while i < len(ch):
                    done = False
                    for src, dst in fixes:
                        ps = src.split()
                        seg = [tokens[j] for j in ch[i:i + len(ps)]]
                        if len(seg) == len(ps) and [s.lower().strip(".,:?!") for s in seg] == \
                                [p.lower() for p in ps]:
                            tail = seg[-1][len(seg[-1].rstrip(".,:?!")):]
                            groups.append((dst + tail, ch[i:i + len(ps)]))
                            i += len(ps)
                            done = True
                            break
                    if not done:
                        groups.append((tokens[ch[i]], [ch[i]]))
                        i += 1
                widths = [d0.textlength(g[0], font=fnt) for g in groups]
                Wt = int(sum(widths) + space * (len(groups) - 1)) + 76
                Ht = 112
                gt = [min((tok_t.get(j, 1e9) for j in g[1])) for g in groups]
                for gi in range(len(groups)):
                    t_on = a if gi == 0 else base + gt[gi]
                    if t_on >= 1e8:
                        continue
                    t_off = bnd if gi == len(groups) - 1 else base + gt[gi + 1] if gt[gi + 1] < 1e8 else bnd
                    im = Image.new("RGBA", (Wt + 16, Ht + 16))
                    d = ImageDraw.Draw(im)
                    d.rounded_rectangle((8, 10, 8 + Wt, 10 + Ht), radius=Ht // 2, fill=(0, 0, 0, 60))
                    d.rounded_rectangle((8, 4, 8 + Wt, 4 + Ht), radius=Ht // 2, fill=WHITE + (255,))
                    x = 8 + 38
                    for gj, ((wd, _), ww) in enumerate(zip(groups, widths)):
                        hot = C.norm(wd) in self.hot
                        if gj == gi:
                            d.rounded_rectangle((x - 10, 4 + 14, x + ww + 10, 4 + Ht - 14), radius=16,
                                                fill=ACCENT + (255,))
                            d.text((x, 4 + 22), wd, font=fnt, fill=WHITE + (255,))
                        else:
                            d.text((x, 4 + 22), wd, font=fnt, fill=(ACCENT if hot else INK) + (255,))
                        x += ww + space
                    if im.width > 1000:
                        im = im.resize((1000, int(im.height * 1000 / im.width)), Image.LANCZOS)
                    self.f.add(Layer(im, W / 2, CAP_Y, t0=t_on, enter="drop" if gi == 0 else "cut",
                                     dur_in=0.09, t1=t_off, exit="fade", dur_out=0.01, depth=0, boil=0, sfx=False, z=90))

    def finish(self, drops=(), calm=(), bpm=100):
        self._end_card()
        self.f.end_beat(self.C.total + 1)
        self._header()
        self._captions()
        self.f.cam = anim.Camera(sorted(self.cams))
        self.f.music = {"style": "reel", "total": self.C.total, "end": self.C.end_card, "bpm": bpm,
                        "drops": list(drops), "calm": [list(x) for x in calm]}
        return self.f
