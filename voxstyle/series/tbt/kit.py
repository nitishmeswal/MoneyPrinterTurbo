"""TOKEN BY TOKEN reel kit: the voxstyle collage engine at 1080x1920 for 60-second reels.

An episode's film.py does:
    R = kit.Reel(__file__)                      # clock from audio/vo, chrome, backgrounds
    k = R.beat(1, bg="accent")                  # background for beat 1, returns its start time
    R.add(img, x, y, R.w(1, "guess"), enter="stamp")
    R.end(1, push=(1.0, 1.06, 540, 800))        # hard cut + camera push for the beat
    ...
    return R.finish(drops=[...], calm=[...])     # captions, header, progress bar, end card, music cues

Layout (Instagram/TikTok safe zones): header 200-350, content band 360-1290, captions centred at y=1400,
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
ACCENT = (38, 84, 235)
CUT = os.path.join(HERE, "assets", "cut")
PROPS = os.path.join(HERE, "assets", "props")
LEAD, TAIL, END_CARD = 0.10, 0.20, 1.7
CAP_Y = 1400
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


def cut(name, height=None, width=None, border=8, screen=0.42, accent=False, contrast=1.05):
    """Halftone print cutout with a white sticker edge. accent=True prints it in cobalt instead of ink."""
    im = L.print_look(_load(os.path.join(CUT, name + ".png")), width=width, height=height, keep_red=False,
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


def photo(name, width, seed=7, crop=None):
    """Torn-edge archival print of a raw prop photo."""
    return L.photo_panel(_load(os.path.join(PROPS, name + ".png")).convert("RGB"), width, crop=crop, seed=seed,
                         keep_red=False)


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
                    "ink": lambda: L.paper_bg(None, size=(W, H), tint=(36, 35, 40), seed=9)}[kind]()
    return BG[kind]


# ------------------------------------------------------------------ the reel
class Reel:
    def __init__(self, film_file):
        self.dir = os.path.dirname(os.path.abspath(film_file))
        self.C = Clock(self.dir)
        s = self.C.script
        self.day, self.level, self.fmt, self.title = s["day"], s["level"], s["format"], s["title"]
        self.hot = {self.C.norm(x) for x in s.get("hot", [])}
        self.f = anim.Film()
        self.f.duration = self.C.total
        self.f.grain = L.grain_frames(size=(W, H), n=4, strength=7)
        self.cams = []
        self.home = {"E": "paper", "H": "grid", "T": "kraft"}[s["fmt"]]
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
        """Background for beat k (default = the format's home paper). Returns the beat start time."""
        a = self.C.start(k)
        self.f.backgrounds.append((a, until if until is not None else self.C.end(k), bg(bg_kind or self.home)))
        return a

    def bg_at(self, a, b, bg_kind):
        self.f.backgrounds.append((a, b, bg(bg_kind)))

    def add(self, img, x, y, t0, enter="cut", dur_in=0.35, boil=0.3, **kw):
        return self.f.add(Layer(img, x, y, t0=t0, enter=enter, dur_in=dur_in, boil=boil, **kw))

    def typed(self, s, x, y, t0, dur, size=44, color=INK, kind="mono", parent=None, anchor="lt", spacing=12, sfx=True):
        """Typewriter text. (x, y) = top-left (anchor 'lt') or centre ('c'), in screen or parent-local pixels."""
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
        """A progress bar that fills from 0 to frac. (x, y) = left-centre."""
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
        # no drop areas: if the beat's first element is cued late, bring it in on the beat's first frames
        mine = [l for l in self.f.layers[getattr(self.f, "_mark", 0):] if l.parent is None and l.z < 80]
        if mine:
            first = min(mine, key=lambda l: l.t0)
            start = self.C.start(k)
            if first.t0 > start + 0.5:
                if first.t1 is not None and first.t1 <= start + 0.3:
                    pass
                else:
                    first.t0 = start + 0.12
        self.f.end_beat(e)
        if push:
            z0, z1, fx, fy = push
            self.cams.append((self.C.start(k), e, z0, z1, fx, fy))

    def cam(self, a, b, z0, z1, fx, fy):
        self.cams.append((a, b, z0, z1, fx, fy))

    def teaser(self, k, prop, line, prop_h=380, rot=-6):
        """Last beat: 'Day N+1: ...' on cobalt paper, a prop and the hook line for tomorrow."""
        a = self.beat(k, "accent")
        self.add(text(f"DAY {self.day + 1}", 190, WHITE), 540, 560, a + 0.02, enter="stamp", dur_in=0.25)
        self.add(cut(prop, height=prop_h), 540, 910, a + 0.2, enter="pop", dur_in=0.3, rot=rot)
        self.add(label(line, 38, INK, WHITE), 540, 1210, a + 0.45, enter=("slide", "up"), dist=300)
        self.end(k, (1.0, 1.06, 540, 860))

    def chapter(self, step, name, t, y=500, color=INK, sub_color=None):
        """'STEP 2' tag + big display title, the Vox chapter card."""
        self.add(label(step, 34, WHITE, sub_color or ACCENT), 540, y - 95, t, enter="pop", dur_in=0.2)
        return self.add(text(name, 130, color), 540, y + 30, t + 0.08, enter="stamp", dur_in=0.25)

    # -------------------------------------------------- chrome, captions, end card, music
    def _header(self):
        t = 0.0
        T = self.C.total
        lab = label(SERIES, 30, WHITE, INK, padx=16, pady=10)
        self.f.add(Layer(lab, 40 + lab.width / 2, 245, t0=t, depth=0, boil=0, sfx=False, z=80))
        day = label(f"DAY {self.day:02d}/20", 30, WHITE, ACCENT, padx=16, pady=10)
        self.f.add(Layer(day, 40 + lab.width + 14 + day.width / 2, 245, t0=t, depth=0, boil=0, sfx=False, z=80))
        lvl = L.label(f"LVL {self.level} · {self.fmt}", F("mono", 22), INK, WHITE, padx=10, pady=8)
        self.lvl_layer = self.f.add(Layer(lvl, 1040 - lvl.width / 2, 247, t0=t, depth=0, boil=0, sfx=False, z=80))
        dts = dots(20, 1, cell=34, gap=8, color=(200, 192, 178), accent_n=self.day)
        strip = Image.new("RGBA", (dts.width + 20, dts.height + 12))     # white backing: readable on cobalt/ink too
        ImageDraw.Draw(strip).rounded_rectangle((0, 0, strip.width - 1, strip.height - 1), radius=10,
                                                fill=WHITE + (235,))
        strip.alpha_composite(dts, (10, 6))
        self.f.add(Layer(strip, W / 2, 312, t0=t, depth=0, boil=0, sfx=False, z=80))
        steps = 300

        def prog(n):
            im = Image.new("RGBA", (W, 12))
            ImageDraw.Draw(im).rectangle((0, 0, int(W * n / steps), 11), fill=ACCENT + (255,))
            return im
        self.f.add(Layer(None, W / 2, 6, t0=0, enter="type", frames=prog, n_frames=steps, dur_in=T, depth=0, boil=0,
                         sfx=False, z=95))

    def _end_card(self):
        t = self.C.end_card
        nxt = next((e for e in EPISODES if e["day"] == self.day + 1), None)
        self.f.backgrounds.append((t, self.C.total + 1, bg("accent")))
        self.f.add(Layer(text(SERIES, 150, WHITE, spacing=0), W / 2, 760, t0=t, enter="stamp", dur_in=0.25, depth=0.6,
                         boil=0.2))
        self.f.add(Layer(stamp(f"DAY {self.day} DONE", 60, rot=-6, color=WHITE), W / 2, 960, t0=t + 0.25, enter="stamp",
                         dur_in=0.22, depth=0.6))
        if nxt:
            tl = label(f"TOMORROW: {nxt['title']}", 34, INK, WHITE, padx=18, pady=12)
            self.f.add(Layer(tl, W / 2, 1110, t0=t + 0.5, enter=("slide", "up"), dist=300, dur_in=0.3, depth=0.6))
        else:
            tl = label("START AGAIN FROM DAY 1", 38, INK, WHITE)
            self.f.add(Layer(tl, W / 2, 1110, t0=t + 0.5, enter=("slide", "up"), dist=300, dur_in=0.3, depth=0.6))
        self.cams.append((t, self.C.total + 1, 1.0, 1.03, 540, 900))

    def _captions(self):
        C = self.C
        fnt = F("bold", 62)
        d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
        space = d0.textlength(" ", font=fnt)
        fixes = sorted(CAPTION_FIX.items(), key=lambda kv: -len(kv[0]))
        for b in C.script["beats"]:
            k = b["id"]
            tokens = b["narration"].split()
            bounds = C.words[k]
            tok_of, ti, off = [], 0, 0
            for x in bounds:                                   # boundary word -> narration token
                nb = C.norm(x["w"])
                hit, j, o = None, ti, off
                for _ in range(4):                             # look a few tokens ahead; never run off the end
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
                else:                                          # spoken form differs (numbers): stay in place
                    tok_of.append(min(ti, len(tokens) - 1))
            glue = set()                                       # never split a phrase that gets a caption fix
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
                if (tokens[i][-1] in ".,:?!" and len(txt) > 7) or nxt > 20 or len(cur) >= 4:
                    chunks.append(cur)
                    cur = []
            if cur:
                chunks.append(cur)
            times = []
            for ch in chunks:
                js = [j for j, t in enumerate(tok_of) if t in ch]
                times.append(bounds[js[0]]["t0"] if js else None)
            for i, ch in enumerate(chunks):
                if times[i] is None:
                    continue
                a = C.T[k] + C.lead[k] + times[i]
                nx = [x for x in times[i + 1:] if x is not None]
                bnd = C.T[k] + C.lead[k] + nx[0] if nx else C.end(k) - 0.04
                line = " ".join(tokens[j] for j in ch)
                for src, dst in fixes:
                    line = line.replace(src, dst)
                words = line.split()
                widths = [d0.textlength(x, font=fnt) for x in words]
                Wt = int(sum(widths) + space * (len(words) - 1)) + 60
                im = Image.new("RGBA", (Wt, 120))
                d = ImageDraw.Draw(im)
                x = 30
                for wd, ww in zip(words, widths):
                    if C.norm(wd) in self.hot:
                        d.rounded_rectangle((x - 12, 18, x + ww + 12, 104), radius=14, fill=ACCENT + (255,))
                        d.text((x, 26), wd, font=fnt, fill=WHITE + (255,))
                    else:
                        d.text((x, 26), wd, font=fnt, fill=WHITE + (255,), stroke_width=8, stroke_fill=INK + (255,))
                    x += ww + space
                if Wt > 980:
                    im = im.resize((980, int(120 * 980 / Wt)), Image.LANCZOS)
                self.f.add(Layer(im, W / 2, CAP_Y, t0=a, enter="drop", dur_in=0.09, t1=bnd, exit="fade", dur_out=0.01,
                                 depth=0, boil=0, sfx=False, z=90))

    def finish(self, drops=(), calm=(), bpm=96):
        self._end_card()
        self.f.end_beat(self.C.total + 1)
        self._header()
        self._captions()
        self.f.cam = anim.Camera(sorted(self.cams))
        self.f.music = {"style": "reel", "total": self.C.total, "end": self.C.end_card, "bpm": bpm,
                        "drops": list(drops), "calm": [list(x) for x in calm]}
        return self.f
