"""DEXTER: WHAT IF? - the sitcom-in-collage kit. Turns a bible script into an anim.Film (9:16, 1080x1920).

Layout (reels-safe: nothing important below y=1600 or in the right 110 px):
  header 40-200  | stage panel ~250-1040, cast standing in front (bottoms ~1190) | caption card from y=1240.
Shots: set (two-shot on a printed set photo), th (mockumentary talking head), close, vo (Dexter's inner voice on red),
look/zoom (silent camera beats), hook card, end card. Every move is tied to the TTS word timings.
"""
import json
import math
import os
import random
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.abspath(os.path.join(HERE, "..", "..", "engine"))
sys.path.insert(0, ENGINE)
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

import anim  # noqa: E402
import look as L  # noqa: E402
from anim import Layer  # noqa: E402

import assets as A  # noqa: E402
import bible  # noqa: E402
import script as S  # noqa: E402

anim.set_size(1080, 1920)
W, H = 1080, 1920
L.set_accent((205, 30, 38))                 # blood red: the one accent

CARD_TOP = 1240
STAGE_Y = 650
CAST_BOTTOM = 1195
POS = {"L": 300, "R": 780, "C": 540}
HOLD = {"laugh_small": 0.95, "laugh": 1.45, "laugh_big": 2.0, "ooh": 1.35, "aww": 1.35, "gasp": 0.95}
GAP, GAP_SWITCH = 0.12, 0.24
HOOK, END = 2.1, 2.6


# ------------------------------------------------------------------ helpers
_dur_cache = {}


def mp3_dur(p):
    if p not in _dur_cache:
        _dur_cache[p] = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                              "csv=p=0", p], capture_output=True, text=True).stdout.strip())
    return _dur_cache[p]


_img = {}


def cutout(name, height=None, width=None, red=True, border=9):
    key = (name, height, width, red, border)
    if key not in _img:
        im = Image.open(os.path.join(A.CUT, name + ".png"))
        _img[key] = L.sticker(L.print_look(im, width=width, height=height, keep_red=red), border=border)
    return _img[key]


def has_cut(name):
    return os.path.exists(os.path.join(A.CUT, name + ".png"))


def art(name, pose, world):
    nm = name
    if nm == "dexter":
        nm = bible.WORLDS[world]["dexter"]
    elif nm == "dexter_plain":
        nm = "dexter"
    if pose:
        for cand in (f"{nm}_{pose}", f"{S.base(nm)}_{pose}"):
            if has_cut(cand):
                return cand
    return nm if has_cut(nm) else S.base(nm)


def set_panel(name, width=1000, seed=3):
    key = ("set", name, width)
    if key not in _img:
        _img[key] = L.photo_panel(Image.open(A.picked(name)), width, seed=seed)
    return _img[key]


def words_of(ev):
    return json.load(open(S.line_path(ev).replace(".mp3", ".words.json")))


def token_times(caption, bounds):
    """time (s, within the line) each display token starts"""
    toks = caption.split()
    out, bi, last = [], 0, 0.0
    for tk in toks:
        nt = S.norm(tk)
        if not nt or bi >= len(bounds):
            out.append(last)
            continue
        last = bounds[bi]["t0"]
        out.append(last)
        acc = ""
        while bi < len(bounds) and len(acc) < len(nt):
            acc += S.norm(bounds[bi]["w"])
            bi += 1
    return toks, out


# ------------------------------------------------------------------ custom layers
class TalkLayer(Layer):
    """A cast cutout that bobs on each word onset while its owner speaks."""

    def __init__(self, *a, beats=(), **k):
        super().__init__(*a, **k)
        self.beats = beats

    def local(self, t):
        dx, dy, sm, ra, op, rev, img = super().local(t)
        for b in self.beats:
            d = t - b
            if 0 <= d < 0.17:
                dy -= 11 * math.sin(math.pi * d / 0.17)
                sm *= 1 + 0.012 * math.sin(math.pi * d / 0.17)
                break
            if b > t:
                break
        return dx, dy, sm, ra, op, rev, img


class WordLayer(Layer):
    """Shows frames(k) where k = number of words already spoken."""

    def __init__(self, *a, times=(), **k):
        super().__init__(*a, **k)
        self.times = times

    def local(self, t):
        dx, dy, sm, ra, op, rev, _ = super().local(t)
        k = sum(1 for x in self.times if x <= t)
        return dx, dy, sm, ra, op, rev, self.frames(k)


class BlinkLayer(Layer):
    def local(self, t):
        r = super().local(t)
        on = int((t - self.t0) * 2) % 2 == 0
        return r[:4] + (r[4] if on else 0.0,) + r[5:]


class GlowLayer(Layer):
    """A sign that is lit (opacity 1) during the given windows, dim otherwise."""

    def __init__(self, *a, windows=(), **k):
        super().__init__(*a, **k)
        self.windows = windows

    def local(self, t):
        r = super().local(t)
        lit = any(a <= t < b for a, b in self.windows)
        return r[:6] + ((self.lit_img if lit else self.img),)


# ------------------------------------------------------------------ typeset pieces
def caption_frames(toks, width=980, size=54, color_hot=None, fg=None, card=True, label=None, label_bg=None):
    """Word-by-word caption: returns (frames(k), image size). k words shown, the newest in the accent colour."""
    fnt = L.font("bold", size)
    d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    sp = d0.textlength(" ", font=fnt)
    pad_x, pad_top = 46, 44 if label else 34
    x, y, lh = 0, 0, int(size * 1.28)
    pos = []
    for tk in toks:
        tw = d0.textlength(tk, font=fnt)
        if x > 0 and x + tw > width - 2 * pad_x:
            x, y = 0, y + lh
        pos.append((x, y, tk))
        x += tw + sp
    text_h = y + lh
    cw, ch = width, text_h + pad_top + 34
    fg = fg or L.INK
    hot = color_hot or L.ACCENT
    base = L.paper_panel(cw, ch, L.WHITE, seed=len(toks) + 7) if card else Image.new("RGBA", (cw + 60, ch + 60))
    lab = None
    if label:
        lab = L.label(label, L.font("bold", 30), L.WHITE, label_bg or L.INK)
    cache = {}

    def f(k):
        k = max(0, min(len(toks), k))
        if k not in cache:
            im = base.copy()
            dr = ImageDraw.Draw(im)
            for i, (px, py, tk) in enumerate(pos[:k]):
                col = hot if i == k - 1 else fg
                kw = {} if card else {"stroke_width": 5, "stroke_fill": L.INK + (255,)}
                dr.text((30 + pad_x + px, 30 + pad_top + py), tk, font=fnt, fill=col + (255,), **kw)
            if lab is not None:
                im.alpha_composite(lab, (30 + 18, 0))
            cache[k] = im
        return cache[k]
    return f, base.size


def brackets(w, h, length=70, width=7, color=L.WHITE):
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    c = color + (235,)
    for (x, y, sx, sy) in ((0, 0, 1, 1), (w - 1, 0, -1, 1), (0, h - 1, 1, -1), (w - 1, h - 1, -1, -1)):
        d.line([(x, y + sy * length), (x, y), (x + sx * length, y)], fill=c, width=width)
    return im


def rec_dot():
    im = Image.new("RGBA", (190, 60))
    d = ImageDraw.Draw(im)
    d.ellipse((6, 12, 40, 46), fill=L.ACCENT + (255,))
    d.text((52, 6), "REC", font=L.font("bold", 40), fill=L.WHITE + (255,), stroke_width=3, stroke_fill=L.INK + (255,))
    return im


def sign(text, lit):
    fnt = L.font("bold", 40)
    t = L.text_img(text, fnt, L.WHITE if lit else (120, 112, 104), pad=0)
    w, h = t.width + 60, t.height + 36
    im = Image.new("RGBA", (w + 20, h + 20))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, 10 + w, 10 + h), radius=12, fill=(L.ACCENT if lit else (70, 60, 56)) + (255,),
                        outline=L.INK + (255,), width=5)
    im.alpha_composite(t, (10 + 30, 10 + 18))
    return im


def burst(text, size=110, seed=1):
    """Comic action burst: a jagged red star with white text."""
    rng = random.Random(seed)
    fnt = L.font("display", size)
    t = L.text_img(text, fnt, L.WHITE, stroke=6, stroke_fill=L.INK, pad=4)
    R = max(t.width, t.height) * 0.78 + 40
    s = int(2 * R + 40)
    im = Image.new("RGBA", (s, s))
    d = ImageDraw.Draw(im)
    pts = []
    n = 18
    for i in range(2 * n):
        r = R * (1.0 if i % 2 == 0 else 0.68) * (0.9 + 0.2 * rng.random())
        a = math.pi * i / n
        pts.append((s / 2 + math.cos(a) * r * 1.15, s / 2 + math.sin(a) * r * 0.82))
    d.polygon(pts, fill=L.ACCENT + (255,), outline=L.INK + (255,))
    d.line(pts + [pts[0]], fill=L.INK + (255,), width=7)
    im.alpha_composite(t, ((s - t.width) // 2, (s - t.height) // 2))
    return im


def speed_lines(seed=2, color=None):
    color = color or L.INK
    rng = random.Random(seed)
    im = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(im)
    cx, cy = W / 2, 620
    for _ in range(70):
        a = rng.random() * 2 * math.pi
        r0 = 380 + rng.random() * 200
        r1 = 1500
        w = rng.randint(4, 14)
        d.line([(cx + math.cos(a) * r0, cy + math.sin(a) * r0), (cx + math.cos(a) * r1, cy + math.sin(a) * r1)],
               fill=color + (90,), width=w)
    return im


# ------------------------------------------------------------------ timeline plan
class Plan:
    """Walks the events once to give every line/shot/cue a time."""

    def __init__(self, eid):
        self.eid, self.meta = eid, bible.ep_meta(eid)
        self.world = self.meta["world"]
        self.events = S.parse(eid)
        self.items = []          # (t0, t1, kind, data)
        self.shots = []          # dicts: kind, t0, t1, ...
        t = HOOK
        cur, last_set, last_who = None, None, None

        def new_shot(kind, **k):
            nonlocal cur
            if cur is not None:
                cur["t1"] = t
            cur = dict(kind=kind, t0=t, t1=None, lines=[], props=[], stamps=[], reacts=[], zooms=[], **k)
            self.shots.append(cur)
            return cur

        for ev in self.events:
            if ev["t"] == "shot":
                new_shot("set", set=ev["set"], cast=ev["cast"], fresh=True)
                last_set = cur
                t += 0.05
            elif ev["t"] == "line":
                mode = ev["mode"]
                if mode == "vo":
                    new_shot("vo", who="dexter")
                elif mode == "th":
                    new_shot("th", who=ev["who"], pose=ev["pose"])
                elif mode == "close":
                    new_shot("close", who=ev["who"], pose=ev["pose"])
                elif cur is None or cur["kind"] != "set":
                    if last_set is None:
                        raise ValueError(f"{eid}: a line before any set")
                    new_shot("set", set=last_set["set"], cast=last_set["cast"], fresh=False)
                    last_set = cur
                if mode in ("vo", "th", "close") and len(cur["lines"]) == 0:
                    t += 0.18
                elif cur["lines"]:
                    t += GAP if last_who == ev["who"] else GAP_SWITCH
                bounds = words_of(ev)
                tts, bleep, cap = S.speech(ev["text"])
                end = (bounds[-1]["t1"] if bounds else mp3_dur(S.line_path(ev))) + 0.1
                line = dict(ev=ev, t0=t, cap=cap, bounds=bounds, bleep=None)
                if bleep:
                    line["bleep"] = t + end - 0.04
                    end += 0.5
                line["t1"] = t + end
                cur["lines"].append(line)
                self.items.append(line)
                t += end
                last_who = ev["who"]
            elif ev["t"] == "react":
                cur["reacts"].append((t, ev["kind"]))
                t += HOLD[ev["kind"]]
            elif ev["t"] == "beat":
                t += ev["s"]
            elif ev["t"] == "prop":
                cur["props"].append((t, ev["name"]))
            elif ev["t"] == "stamp":
                cur["stamps"].append((t, ev["text"]))
                t += 0.55
            elif ev["t"] in ("look", "zoom"):
                who = ev["who"]
                on_stage = cur and cur["kind"] == "set" and any(c[0] == who for c in cur["cast"])
                if ev["t"] == "zoom" and on_stage:
                    cur["zooms"].append((t, who))
                    t += 1.15
                else:
                    keep = cur
                    new_shot("look", who=who, pose="look" if ev["t"] == "look" else "shock")
                    t += 1.3
                    if keep and keep["kind"] == "set":
                        last_set = keep
        if cur is not None:
            cur["t1"] = t + 0.35
            t += 0.35
        self.end_card = t
        self.total = t + END


# ------------------------------------------------------------------ the film
class Builder:
    def __init__(self, eid):
        self.P = Plan(eid)
        self.eid, self.world, self.meta = eid, self.P.world, self.P.meta
        self.f = anim.Film()
        self.f.duration = self.P.total
        self.cams = []
        self.cream = L.paper_bg(A.picked("paper_v"), size=(W, H))
        self.red = L.paper_bg(None, size=(W, H), tint=L.ACCENT, seed=8)
        self.ink = L.paper_bg(None, size=(W, H), tint=(38, 34, 32), seed=9)
        self.audio = {"voice": [], "react": [], "bleep": [], "knock": [], "boom": [], "bumper": [], "sections": []}

    # ---------------- shared chrome
    def header(self, a, b, dark=False):
        f = self.f
        hd = L.label(bible.WORLDS[self.world]["header"], L.font("bold", 32), L.WHITE, L.INK)
        f.add(Layer(hd, 40 + hd.width / 2, 92, rot=-1.2, depth=0, t0=a, boil=0.3, sfx=False, z=50)).t_kill = b
        ep = L.label(f"EP {self.meta['n']:02d}", L.font("bold", 32), L.WHITE, L.ACCENT)
        f.add(Layer(ep, W - 130 - ep.width / 2, 92, rot=1.5, depth=0, t0=a, boil=0.3, sfx=False, z=50)).t_kill = b
        tt = L.text_img(self.meta["title"], L.font("display", 58), L.WHITE if dark else L.INK, pad=2)
        f.add(Layer(tt, 44 + tt.width / 2, 178, depth=0, t0=a, boil=0.25, sfx=False, z=50)).t_kill = b

    def caption(self, line, label, label_bg=None, card=True, y=CARD_TOP):
        toks, tt = token_times(line["cap"], line["bounds"])
        fr, (cw, ch) = caption_frames(toks, label=label, label_bg=label_bg, card=card,
                                      fg=None if card else L.WHITE, color_hot=None if card else L.INK)
        times = [line["t0"] + x for x in tt]
        lay = WordLayer(None, W / 2, y + ch / 2, depth=0.15, t0=line["t0"] - 0.02, frames=fr, times=times, boil=0.25,
                        sfx=False, z=40, rot=random.Random(line["ev"]["k"]).uniform(-0.8, 0.8))
        lay.t_kill = line["t1"] + 0.06
        self.f.add(lay)
        return times

    def voice(self, line):
        self.audio["voice"].append((line["t0"], S.line_path(line["ev"])))
        if line["bleep"]:
            self.audio["bleep"].append(line["bleep"])
        for b in line["bounds"]:                                  # Sheldrick's knock-knock-knock
            if S.norm(b["w"]) == "knock":
                self.audio["knock"].append(line["t0"] + b["t0"])

    def label_for(self, who, off=False):
        nm = bible.NAMES[S.base(who)]
        if who == "dexter_lumber":
            nm = "\"JIM LINDSAY\""
        return nm + ("  (O.S.)" if off else "")

    def label_bg(self, who):
        return L.ACCENT if S.base(who) == "dexter" else L.INK

    # ---------------- shot kinds
    def shot_set(self, s):
        f, t0, t1 = self.f, s["t0"], s["t1"]
        f.backgrounds.append((t0, t1, self.cream))
        self.header(t0, t1)
        seed = sum(map(ord, s["set"]))
        pan = set_panel(s["set"], 1000, seed=seed % 50)
        rot = (seed % 5 - 2) * 0.6
        panel = f.add(Layer(pan, W / 2, STAGE_Y, rot=rot, depth=0.6, t0=t0, enter="drop" if s["fresh"] else "cut",
                            dur_in=0.3, boil=0, sfx="paper" if s["fresh"] else False))
        panel.t_kill = t1
        for i, c in enumerate(("tl", "tr")):
            x = (-1 if c == "tl" else 1) * (pan.width / 2 - 80)
            f.add(Layer(L.tape(seed=seed + i), x, -pan.height / 2 + 42, rot=(-30 if c == "tl" else 28), parent=panel,
                        t0=t0, boil=0, sfx=False)).t_kill = t1
        style = bible.WORLDS[self.world]["style"]
        if style == "multicam":
            win = [(a, a + HOLD[k] + 0.6) for a, k in s["reacts"]]
            g = GlowLayer(sign("LAUGH", False), W - 210, 312, rot=3, depth=0.7, t0=t0, boil=0.2, sfx=False, z=5,
                          windows=win)
            g.lit_img = sign("LAUGH", True)
            f.add(g).t_kill = t1
        # cast: one layer per (character, interval); interval i belongs to line i (bobs while that line is spoken)
        lines = s["lines"]
        cuts = [t0] + [ln["t0"] for ln in lines[1:]] + [t1]
        cast = s["cast"]
        n = len(cast)
        height = 900 if n == 1 else 860
        for ci, (name, pose, pos) in enumerate(cast):
            x = POS[pos]
            for li in range(len(cuts) - 1):
                a, b = cuts[li], cuts[li + 1]
                ln = lines[li] if li < len(lines) else None
                speaking = ln is not None and (ln["ev"]["who"] == name or
                                               (S.base(ln["ev"]["who"]) == S.base(name) and
                                                not any(c[0] == ln["ev"]["who"] for c in cast)))
                p = (ln["ev"]["pose"] or pose) if speaking else pose
                im = cutout(art(name, p, self.world), height=height)
                beats = [ln["t0"] + w_["t0"] for w_ in ln["bounds"]] if speaking else []
                first = li == 0
                ent = ("slide", "left" if pos == "L" else "right" if pos == "R" else "up") if first and s["fresh"] else "cut"
                lay = TalkLayer(im, x, CAST_BOTTOM - im.height / 2 + 30, depth=1.0, t0=a if not first else t0 + 0.08 * ci,
                                enter=ent, dur_in=0.42, dist=900 if pos != "C" else 1200, beats=beats,
                                sfx=("swish" if first and s["fresh"] else False), z=20 if speaking else 10, boil=0.5)
                lay.seed = hash(name) % 100000
                lay.t_kill = b
                f.add(lay)
        for ln in lines:
            who = ln["ev"]["who"]
            off = not any(c[0] == who or S.base(c[0]) == S.base(who) for c in cast)
            self.caption(ln, self.label_for(who, off), self.label_bg(who))
            self.voice(ln)
        self.common(s, focus=(W / 2, 700))

    def common(self, s, focus):
        """props, stamps, reaction visuals, camera for any shot."""
        f, t0, t1 = self.f, s["t0"], s["t1"]
        for i, (t, name) in enumerate(s["props"]):
            im = cutout(name, width=330 if name not in ("bag", "boat", "axe") else 380)
            if max(im.size) > 420:
                im = cutout(name, height=360)
            x, y = (W - 230, 430) if i % 2 == 0 else (240, 430)
            f.add(Layer(im, x, y, rot=random.Random(name).uniform(-9, 9), depth=1.15, t0=t + 0.05, enter="pop",
                        dur_in=0.35, z=30)).t_kill = t1
        for t, text in s["stamps"]:
            if bible.WORLDS[self.world]["style"] == "comic":
                im = burst(text, seed=len(text))
            else:
                im = L.stamp(text, L.font("bold", 90), rot=-9)
            f.add(Layer(im, W / 2, 620, depth=1.2, t0=t, enter="stamp", dur_in=0.22, z=35)).t_kill = t1
            self.audio["boom"].append(t + 0.18)
        if bible.WORLDS[self.world]["style"] == "comic":
            for j, (t, k) in enumerate(s["reacts"]):
                if k.startswith("laugh"):
                    im = burst("HA! HA!" if k != "laugh_small" else "HEH", size=64 if k != "laugh_big" else 80, seed=j + 3)
                    x = 210 if j % 2 else W - 230
                    f.add(Layer(im, x, 330, rot=(-8 if j % 2 else 8), depth=1.1, t0=t + 0.05, enter="pop", dur_in=0.25,
                                t1=t + HOLD[k] + 0.2, exit="pop", dur_out=0.2, z=36, sfx=False)).t_kill = t1
        # camera: slow push, snap zooms on [zoom]
        a = t0
        z = 1.0
        for (tz, who) in s["zooms"]:
            self.cams.append((a, tz, z, 1.035, *focus))
            x = POS[next(c[2] for c in s["cast"] if c[0] == who)]
            self.cams.append((tz, tz + 0.22, 1.035, 1.42, x, 560))
            self.cams.append((tz + 0.22, tz + 1.15, 1.42, 1.45, x, 560))
            self.f.sfx.append((tz, "whoosh"))
            a, z = tz + 1.15, 1.0
        self.cams.append((a, t1, z, 1.045, *focus))

    def shot_th(self, s):
        """mockumentary talking head"""
        f, t0, t1 = self.f, s["t0"], s["t1"]
        f.backgrounds.append((t0, t1, self.cream))
        self.header(t0, t1)
        pan = set_panel("set_th", 1010, seed=4)
        panel = f.add(Layer(pan, W / 2, STAGE_Y, rot=0.6, depth=0.6, t0=t0, boil=0, sfx="paper"))
        panel.t_kill = t1
        who = s["who"]
        ln = s["lines"][0]
        im = cutout(art(who, s["pose"], self.world), height=1000)
        beats = [ln["t0"] + w_["t0"] for w_ in ln["bounds"]]
        lay = TalkLayer(im, W / 2 + 20, CAST_BOTTOM - im.height / 2 + 40, depth=1.0, t0=t0, beats=beats, boil=0.5, z=20,
                        sfx=False)
        lay.seed = hash(who) % 100000
        f.add(lay).t_kill = t1
        if bible.WORLDS[self.world]["style"] == "mock":
            br = brackets(pan.width - 140, pan.height - 140)
            f.add(Layer(br, 0, 0, parent=panel, t0=t0, boil=0, sfx=False, z=25)).t_kill = t1
            f.add(BlinkLayer(rec_dot(), -pan.width / 2 + 180, -pan.height / 2 + 120, parent=panel, t0=t0, boil=0,
                             sfx=False, z=26)).t_kill = t1
        # lower third: name + title
        nm = L.label(self.label_for(who), L.font("bold", 40), L.WHITE, self.label_bg(who))
        tl = bible.TITLES.get(S.base(who), "")
        f.add(Layer(nm, 60 + nm.width / 2, 1035, rot=-1, depth=0.3, t0=t0 + 0.15, enter=("slide", "left"), dist=700,
                    dur_in=0.35, z=30)).t_kill = t1
        if tl:
            ti = L.label(tl, L.font("type", 30), L.INK, L.WHITE)
            f.add(Layer(ti, 70 + ti.width / 2, 1110, rot=0.5, depth=0.3, t0=t0 + 0.3, enter=("slide", "left"), dist=700,
                        dur_in=0.35, z=30, sfx=False)).t_kill = t1
        self.caption(ln, self.label_for(who), self.label_bg(who))
        self.voice(ln)
        self.common(s, focus=(W / 2, 600))

    def shot_close(self, s, silent=False):
        f, t0, t1 = self.f, s["t0"], s["t1"]
        hot = s["pose"] in ("yell", "shock")
        f.backgrounds.append((t0, t1, self.red if hot else self.cream))
        self.header(t0, t1, dark=hot)
        if hot or bible.WORLDS[self.world]["style"] == "comic":
            f.add(Layer(speed_lines(color=L.INK if not hot else (90, 10, 14)), W / 2, H / 2, depth=0.3, t0=t0, boil=0.6,
                        sfx=False)).t_kill = t1
        who = s["who"]
        im = cutout(art(who, s["pose"], self.world), height=1200)
        beats = [ln["t0"] + w_["t0"] for ln in s["lines"] for w_ in ln["bounds"]]
        lay = TalkLayer(im, W / 2, 1230 - im.height / 2 + 30, depth=1.0, t0=t0, enter="stamp" if hot else "cut",
                        dur_in=0.2, beats=beats, boil=0.6, z=20, sfx="swish" if hot else False)
        lay.seed = hash(who) % 100000
        f.add(lay).t_kill = t1
        for ln in s["lines"]:
            self.caption(ln, self.label_for(who), self.label_bg(who))
            self.voice(ln)
        self.common(s, focus=(W / 2, 560))

    def shot_look(self, s):
        """silent camera look / snap zoom on someone"""
        f, t0, t1 = self.f, s["t0"], s["t1"]
        f.backgrounds.append((t0, t1, self.cream))
        self.header(t0, t1)
        pan = set_panel("set_th" if self.world == "o" else ("set_apt" if self.world == "b" else "set_tower"), 1010, seed=6)
        f.add(Layer(pan, W / 2, STAGE_Y, depth=0.6, t0=t0, boil=0, sfx=False)).t_kill = t1
        im = cutout(art(s["who"], s["pose"], self.world), height=1050)
        f.add(Layer(im, W / 2, CAST_BOTTOM - im.height / 2 + 40, depth=1.0, t0=t0, boil=0.4, sfx=False, z=20)).t_kill = t1
        if bible.WORLDS[self.world]["style"] == "mock":
            br = brackets(870, 660)
            f.add(Layer(br, W / 2, STAGE_Y, depth=0.6, t0=t0, boil=0, sfx=False, z=25)).t_kill = t1
            f.add(BlinkLayer(rec_dot(), 200, 380, depth=0.6, t0=t0, boil=0, sfx=False, z=26)).t_kill = t1
        self.cams.append((t0, t0 + 0.25, 1.0, 1.22, W / 2, 470))
        self.cams.append((t0 + 0.25, t1, 1.22, 1.25, W / 2, 470))
        f.sfx.append((t0, "whoosh"))
        self.audio["sections"].append((t0, t1, "silent"))

    def shot_vo(self, s):
        """Dexter's inner voice: red page, his dark half-smile, white words."""
        f, t0, t1 = self.f, s["t0"], s["t1"]
        f.backgrounds.append((t0, t1, self.red))
        self.header(t0, t1, dark=True)
        nm = "dexter_dark" if self.world == "b" else bible.WORLDS[self.world]["dexter"] + "_dark"
        if not has_cut(nm):
            nm = "dexter_dark"
        im = cutout(nm, height=1080, red=False)
        ln = s["lines"][0]
        beats = [ln["t0"] + w_["t0"] for w_ in ln["bounds"]]
        lay = TalkLayer(im, W / 2 + 40, 1215 - im.height / 2 + 30, depth=1.0, t0=t0, enter="fade", dur_in=0.3,
                        beats=[], boil=0.5, z=20, sfx=False)
        f.add(lay).t_kill = t1
        tag = L.label("THE DARK PASSENGER", L.font("bold", 34), L.WHITE, L.INK)
        f.add(Layer(tag, 60 + tag.width / 2, 1235, rot=-2, depth=0.2, t0=t0 + 0.1, enter=("slide", "left"), dist=600,
                    z=41)).t_kill = t1
        toks, tt = token_times(ln["cap"], ln["bounds"])
        fr, (cw, ch) = caption_frames(toks, size=58, card=False, fg=L.WHITE, color_hot=L.INK)
        times = [ln["t0"] + x for x in tt]
        wl = WordLayer(None, W / 2, 1290 + ch / 2, depth=0.15, t0=ln["t0"] - 0.02, frames=fr, times=times, boil=0.2,
                       sfx=False, z=40)
        f.add(wl).t_kill = t1
        self.voice(ln)
        self.audio["sections"].append((t0, t1, "vo"))
        self.common(s, focus=(W / 2, 600))

    # ---------------- cards
    def hook(self):
        f, t1 = self.f, HOOK
        f.backgrounds.append((0, t1, self.cream))
        q = bible.WORLDS[self.world]["q"]
        y = 420
        for i, line in enumerate(q.split("\n")):
            col = L.ACCENT if "DEXTER" in line else L.INK
            im = L.text_img(line, L.font("display", 150 if i != 1 else 120), col, pad=4)
            f.add(Layer(im, W / 2, y + im.height / 2, rot=(-2, 1.5, -1)[i % 3], depth=0.8, t0=0.05 + 0.18 * i,
                        enter="stamp", dur_in=0.2)).t_kill = t1
            y += im.height + 18
        ep = L.label(f"EP {self.meta['n']:02d}  ·  {self.meta['title']}", L.font("bold", 40), L.WHITE, L.INK)
        f.add(Layer(ep, W / 2, y + 70, rot=-1.5, depth=0.9, t0=0.7, enter=("slide", "left"), dist=900)).t_kill = t1
        src = L.text_img("REIMAGINED FROM " + self.meta["src"], L.font("type", 30), L.INK, pad=2)
        f.add(Layer(src, W / 2, y + 160, depth=0.9, t0=0.9, enter="fade", dur_in=0.3, sfx=False)).t_kill = t1
        dx = cutout(art("dexter", None, self.world) if self.world != "a" or self.meta["n"] > 1 else "dexter", height=560)
        f.add(Layer(dx, W / 2 + 230, 1560, rot=4, depth=1.1, t0=0.45, enter=("slide", "right"), dist=800,
                    dur_in=0.45)).t_kill = t1
        self.cams.append((0, t1, 1.0, 1.05, W / 2, 700))
        self.audio["sections"].append((0, t1, "card"))
        self.audio["boom"].append(0.1)

    def end(self):
        f, a, b = self.f, self.P.end_card, self.P.total
        f.backgrounds.append((a, b + 1, self.ink))
        t = L.text_img("DEXTER:", L.font("display", 120), L.WHITE, pad=4)
        f.add(Layer(t, W / 2, 520, rot=-2, depth=0.8, t0=a + 0.05, enter="stamp", dur_in=0.22)).t_kill = b + 1
        t2 = L.text_img("WHAT IF?", L.font("display", 190), L.ACCENT, pad=4)
        f.add(Layer(t2, W / 2, 700, rot=1.5, depth=0.8, t0=a + 0.25, enter="stamp", dur_in=0.22)).t_kill = b + 1
        n, w = self.meta["n"], self.world
        if n < 10:
            nxt = f"NEXT: EP {n + 1:02d} · {bible.MOMENTS[n][0]}"
        else:
            nxt = {"o": "NEXT: DEXTER × THE BIG BANG THEORY", "b": "NEXT: DEXTER × AVENGERS",
                   "a": "THAT'S A WRAP. LITERALLY."}[w]
        lab = L.label(nxt, L.font("bold", 40), L.INK, L.WHITE)
        f.add(Layer(lab, W / 2, 920, rot=-1, depth=0.9, t0=a + 0.6, enter=("slide", "up"), dist=500)).t_kill = b + 1
        hd = L.label(bible.WORLDS[w]["header"], L.font("bold", 34), L.WHITE, L.ACCENT)
        f.add(Layer(hd, W / 2, 1040, rot=1, depth=0.9, t0=a + 0.8, enter="pop", dur_in=0.3)).t_kill = b + 1
        f.add(Layer(cutout("slides", width=300), W / 2 + 250, 1330, rot=-8, depth=1.1, t0=a + 0.9, enter="pop",
                    dur_in=0.3)).t_kill = b + 1
        self.cams.append((a, b + 1, 1.0, 1.04, W / 2, 800))
        self.audio["sections"].append((a, b + 1, "end"))

    def build(self):
        self.hook()
        for s in self.P.shots:
            {"set": self.shot_set, "th": self.shot_th, "close": self.shot_close, "look": self.shot_look,
             "vo": self.shot_vo}[s["kind"]](s)
            for t, k in s["reacts"]:
                self.audio["react"].append((t, k))
            if s["kind"] == "set" and s.get("fresh"):
                self.audio["bumper"].append(s["t0"])
        self.end()
        f = self.f
        f.cam = anim.Camera(sorted(self.cams))
        f.grain = L.grain_frames(size=(W, H), n=4, strength=7)
        f.music = {"style": "whatif", "world": self.world, "total": self.P.total, "end": self.P.end_card}
        f.whatif = self.audio
        return f


def build(eid):
    random.seed(hash(eid) % 1000)
    return Builder(eid).build()


if __name__ == "__main__":
    eid = sys.argv[1]
    p = Plan(eid)
    for s in p.shots:
        print(f"{s['kind']:6s} {s['t0']:6.2f}-{s['t1']:6.2f} {s.get('set', s.get('who', ''))} lines={len(s['lines'])}")
    print(f"{eid}: {p.total:.1f}s")
