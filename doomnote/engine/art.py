"""DOOM NOTE art: smooth cel-shaded anime busts and painted backgrounds. Everything is drawn at 2x and
downsampled, so edges are clean (no pixel look)."""

from __future__ import annotations

import math
import os
import random
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SS = 2
PW, PH = 1408, 792          # plate (10% larger than the 1280x720 frame, for camera moves)
FW, FH = 1280, 720
INK = (18, 14, 22)
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_FONTS = os.path.join(_ROOT, "resource", "fonts")


@lru_cache(maxsize=None)
def font(name="BeVietnamPro-Bold", size=36):
    return ImageFont.truetype(os.path.join(_FONTS, name + ".ttf"), size)


def chaikin(pts, n=2, closed=True):
    for _ in range(n):
        out = []
        m = len(pts)
        rng = range(m) if closed else range(m - 1)
        if not closed:
            out.append(pts[0])
        for i in rng:
            a, b = pts[i], pts[(i + 1) % m]
            out.append((a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25))
            out.append((a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75))
        if not closed:
            out.append(pts[-1])
        pts = out
    return pts


def shade(c, k):
    if k <= 1:
        return tuple(int(v * k) for v in c)
    return tuple(int(v + (255 - v) * (k - 1)) for v in c)


class Cv:
    """Drawing surface with a local coordinate system (origin, scale, optional mirror)."""

    def __init__(self, img, ox, oy, sc, flip=False):
        self.d = ImageDraw.Draw(img)
        self.ox, self.oy, self.sc, self.flip = ox, oy, sc, flip

    def t(self, p):
        return (self.ox + (-p[0] if self.flip else p[0]) * self.sc, self.oy + p[1] * self.sc)

    def poly(self, pts, fill=None, outline=None, w=0, smooth=0):
        if smooth:
            pts = chaikin(pts, smooth)
        P = [self.t(p) for p in pts]
        if fill is not None:
            self.d.polygon(P, fill=fill)
        if outline is not None:
            self.d.line(P + [P[0], P[1]], fill=outline, width=max(1, int(w * self.sc)), joint="curve")

    def line(self, pts, fill, w, smooth=0):
        if smooth:
            pts = chaikin(pts, smooth, closed=False)
        P = [self.t(p) for p in pts]
        wd = max(1, int(w * self.sc))
        self.d.line(P, fill=fill, width=wd, joint="curve")
        r = wd / 2
        for x, y in (P[0], P[-1]):
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def ell(self, cx, cy, rx, ry, fill=None, outline=None, w=0):
        x, y = self.t((cx, cy))
        rx, ry = rx * self.sc, ry * self.sc
        self.d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=fill, outline=outline,
                       width=max(1, int(w * self.sc)) if outline else 0)


# ------------------------------------------------------------------------------------------ expressions
EMO = dict(
    neutral=dict(o=1.0, iris=1.0, brow=(-36, -38), mouth="flat"),
    smirk=dict(o=0.78, iris=1.0, brow=(-27, -42), mouth="smirk"),
    evil=dict(o=0.62, iris=0.9, brow=(-22, -46), mouth="grin", evil=True),
    shock=dict(o=1.4, iris=0.5, brow=(-56, -58), mouth="o"),
    panic=dict(o=1.4, iris=0.42, brow=(-58, -52), mouth="o", sweat=True),
    angry=dict(o=0.85, iris=0.95, brow=(-22, -46), mouth="frown"),
    yell=dict(o=0.95, iris=0.8, brow=(-20, -48), mouth="frown", big=True),
    dead=dict(o=0.5, iris=1.0, brow=(-34, -35), mouth="flat"),
    happy=dict(o=0.0, iris=1.0, brow=(-44, -42), mouth="smile"),
    sad=dict(o=0.9, iris=1.0, brow=(-48, -30), mouth="frown"),
    think=dict(o=0.7, iris=0.95, brow=(-30, -40), mouth="flat", sweat=False),
)

CHARS = dict(
    kai=dict(name="Kai", skin=(246, 214, 188), hair=(92, 54, 36), iris=(150, 92, 40), style="spike", cloth="blazer"),
    zed=dict(name="Zed", skin=(236, 222, 214), hair=(214, 218, 230), iris=(70, 90, 110), style="bowl", cloth="vest",
             glasses=True, bags=True),
    bar=dict(name="Barista", skin=(206, 160, 124), hair=(40, 70, 80), iris=(60, 50, 40), style="bob", cloth="apron"),
    mort=dict(name="Mort", kind="mort"),
)


def _eye(cv, ex, ey, side, o, iris_c, iris_r, white, cover, look, lash, blink):
    def P(u, v):
        return (ex + side * u, ey + v)
    if o <= 0.05 or blink:
        up = -1 if (o <= 0.05 and not blink) else 1          # happy eyes arc upward
        cv.line([P(-32, 4), P(-10, 4 + 9 * up), P(14, 4 + 9 * up), P(34, 2)], lash, 6, smooth=2)
        return
    top = [P(-32, 4), P(-18, -15 * o), P(10, -19 * o), P(34, -8 * o - 2)]
    bot = [P(34, -8 * o - 2), P(22, 12 * o), P(-12, 14 * o), P(-32, 4)]
    cv.poly(top + bot[1:-1], fill=white, smooth=2)
    cx = side * 0 + look
    cv.ell(ex + cx, ey - 1, iris_r, iris_r * 1.08, fill=iris_c, outline=shade(iris_c, 0.5), w=2.5)
    cv.ell(ex + cx, ey - 1, iris_r * 0.42, iris_r * 0.46, fill=INK)
    cv.ell(ex + cx - 6, ey - 7, iris_r * 0.26, iris_r * 0.26, fill=(255, 255, 255))
    stop, sbot = chaikin(top, 2, closed=False), chaikin(bot, 2, closed=False)
    cv.poly([P(-44, -40)] + stop + [P(46, -40)], fill=cover)                 # lids hide iris overflow
    cv.poly(sbot + [P(-44, 22), P(46, 22)], fill=cover)
    cv.line(top + [P(41, -14 * o - 5)], lash, 6.5, smooth=2)
    cv.line(bot, shade(cover, 0.72), 2, smooth=2)
    cv.line([P(-22, -22 * o - 6), P(6, -27 * o - 6), P(30, -18 * o - 6)], shade(cover, 0.8), 2, smooth=2)


def _mouth(cv, kind, lv, big, skin):
    dark, y = (70, 24, 34), 106
    if lv > 0:
        rx, ry = ((15, 7) if lv == 1 else (23, 18))
        if big:
            rx, ry = rx * 1.7, ry * 1.8
            y += 8
        cv.ell(0, y, rx, ry, fill=dark, outline=INK, w=3)
        if lv == 2 or big:
            cv.poly([(-rx * 0.7, y - ry * 0.75), (rx * 0.7, y - ry * 0.75), (rx * 0.55, y - ry * 0.4),
                     (-rx * 0.55, y - ry * 0.4)], fill=(250, 250, 250))
            cv.ell(0, y + ry * 0.5, rx * 0.55, ry * 0.4, fill=(220, 110, 120))
        return
    if kind == "smirk":
        cv.line([(-20, 109), (4, 108), (27, 97)], INK, 3.5, smooth=2)
    elif kind == "grin":
        pts = [(-42, 94), (0, 103), (44, 90), (33, 113), (0, 123), (-30, 114)]
        cv.poly(pts, fill=(250, 250, 250), outline=INK, w=3.5, smooth=2)
        for x in (-22, -8, 6, 20):
            cv.line([(x, 100), (x, 119)], shade(skin, 0.5), 1.5)
    elif kind == "frown":
        cv.line([(-20, 111), (0, 104), (20, 111)], INK, 3.5, smooth=2)
    elif kind == "o":
        cv.ell(0, 110, 9, 13, fill=dark, outline=INK, w=3)
    elif kind == "smile":
        cv.line([(-22, 101), (0, 113), (22, 101)], INK, 3.5, smooth=2)
    else:
        cv.line([(-17, 107), (17, 107)], INK, 3.5)


def _hand(cv, prop, skin):
    """A fist at the lower right holding something."""
    if not prop:
        return
    hx, hy = 170, 215
    if prop == "chip":
        cv.ell(hx + 6, hy - 62, 38, 24, fill=(250, 214, 110), outline=INK, w=3.5)
        cv.line([(hx - 18, hy - 66), (hx + 28, hy - 58)], (226, 180, 70), 3, smooth=0)
    elif prop == "pen":
        cv.poly([(hx - 14, hy - 120), (hx - 2, hy - 124), (hx + 30, hy + 20), (hx + 18, hy + 24)], fill=(30, 30, 40),
                outline=INK, w=3)
        cv.poly([(hx + 18, hy + 24), (hx + 30, hy + 20), (hx + 30, hy + 42)], fill=(200, 200, 210))
    elif prop == "pickle":
        cv.poly([(hx - 20, hy - 110), (hx + 10, hy - 118), (hx + 26, hy - 20), (hx - 6, hy - 14)], fill=(110, 160, 70),
                outline=INK, w=3.5, smooth=2)
        for i in range(4):
            cv.ell(hx - 4 + i * 4, hy - 96 + i * 20, 3, 3, fill=(80, 126, 50))
    elif prop == "cup":
        cv.poly([(hx - 30, hy - 90), (hx + 30, hy - 90), (hx + 22, hy + 6), (hx - 22, hy + 6)], fill=(245, 240, 232),
                outline=INK, w=3.5)
        cv.poly([(hx - 28, hy - 60), (hx + 28, hy - 60), (hx + 25, hy - 30), (hx - 25, hy - 30)], fill=(150, 100, 70))
    elif prop == "note":
        cv.poly([(hx - 80, hy - 150), (hx + 40, hy - 170), (hx + 62, hy - 10), (hx - 58, hy + 12)], fill=(24, 22, 30),
                outline=INK, w=4)
        cv.line([(hx - 52, hy - 112), (hx + 22, hy - 124)], (230, 230, 235), 6)
        cv.line([(hx - 46, hy - 86), (hx + 4, hy - 94)], (230, 230, 235), 4)
    cv.poly([(hx - 34, hy - 30), (hx + 30, hy - 40), (hx + 44, hy + 10), (hx + 30, hy + 44), (hx - 30, hy + 50),
             (hx - 44, hy + 8)], fill=skin, outline=INK, w=4, smooth=2)
    for i in range(3):
        cv.line([(hx - 20 + i * 18, hy - 22), (hx - 16 + i * 18, hy + 6)], shade(skin, 0.7), 2.5)
    cv.poly([(hx - 34, hy + 40), (hx + 34, hy + 34), (hx + 60, hy + 400), (hx - 50, hy + 400)], fill=shade(skin, 0.95),
            outline=INK, w=4)


def _human(cv, c, emo, lv, blink, prop, look):
    e = EMO[emo]
    skin, hair = c["skin"], c["hair"]
    sk_sh = shade(skin, 0.8)
    evil = e.get("evil", False)
    # ---- clothes
    if c["cloth"] == "blazer":
        cv.poly([(-285, 620), (-250, 262), (-95, 196), (95, 196), (250, 262), (285, 620)], fill=(40, 44, 74),
                outline=INK, w=5, smooth=1)
        cv.poly([(-70, 196), (70, 196), (0, 330)], fill=(245, 245, 248), outline=INK, w=3)
        cv.poly([(-14, 228), (14, 228), (22, 420), (0, 450), (-22, 420)], fill=(170, 30, 40), outline=INK, w=3)
        cv.poly([(-95, 196), (-40, 205), (-6, 360), (-90, 290)], fill=(54, 60, 98), outline=INK, w=3)
        cv.poly([(95, 196), (40, 205), (6, 360), (90, 290)], fill=(54, 60, 98), outline=INK, w=3)
    elif c["cloth"] == "vest":
        cv.poly([(-285, 620), (-250, 262), (-95, 196), (95, 196), (250, 262), (285, 620)], fill=(130, 136, 150),
                outline=INK, w=5, smooth=1)
        cv.poly([(-250, 262), (-95, 196), (-40, 330), (-60, 620), (-285, 620)], fill=(236, 130, 40), outline=INK, w=4)
        cv.poly([(250, 262), (95, 196), (40, 330), (60, 620), (285, 620)], fill=(236, 130, 40), outline=INK, w=4)
        for y in (330, 400, 470):
            cv.line([(-240, y), (-60, y + 6)], (200, 100, 26), 3)
            cv.line([(240, y), (60, y + 6)], (200, 100, 26), 3)
        cv.poly([(-66, 150), (66, 150), (74, 222), (-74, 222)], fill=(150, 156, 170), outline=INK, w=3)
    else:
        cv.poly([(-285, 620), (-250, 262), (-95, 196), (95, 196), (250, 262), (285, 620)], fill=(240, 236, 226),
                outline=INK, w=5, smooth=1)
        cv.poly([(-120, 250), (120, 250), (150, 620), (-150, 620)], fill=(60, 120, 90), outline=INK, w=4)
        cv.line([(-120, 250), (-60, 190)], (60, 120, 90), 10)
        cv.line([(120, 250), (60, 190)], (60, 120, 90), 10)
    # ---- neck
    cv.poly([(-46, 110), (46, 110), (52, 220), (-52, 220)], fill=skin, outline=INK, w=3)
    cv.poly([(-46, 130), (46, 130), (40, 172), (0, 186), (-40, 172)], fill=sk_sh)
    # ---- hair behind
    st = c["style"]
    if st == "spike":
        cv.poly([(-128, 70), (-142, -20), (-156, -92), (-122, -120), (-130, -176), (-82, -178), (-62, -222), (-15, -194),
                 (25, -230), (60, -188), (108, -202), (116, -152), (156, -124), (134, -60), (146, 14), (126, 70)],
                fill=hair, outline=INK, w=4)
    elif st == "bowl":
        cv.poly([(-134, 50), (-140, -80), (-96, -178), (0, -204), (96, -178), (140, -80), (134, 50)], fill=hair,
                outline=INK, w=4, smooth=2)
    else:
        cv.poly([(-136, 120), (-142, -80), (-96, -176), (0, -200), (96, -176), (142, -80), (136, 120), (96, 140),
                 (-96, 140)], fill=hair, outline=INK, w=4, smooth=2)
    # ---- ears + face
    for sx in (-1, 1):
        cv.ell(sx * 108, 18, 16, 28, fill=skin, outline=INK, w=3)
    face = [(-105, -60), (-108, 20), (-96, 82), (-58, 134), (0, 160), (58, 134), (96, 82), (108, 20), (105, -60),
            (88, -132), (0, -158), (-88, -132)]
    cv.poly(face, fill=skin, outline=INK, w=4, smooth=2)
    cv.poly([(104, -20), (108, 20), (96, 82), (58, 134), (0, 160), (16, 138), (58, 96), (80, 40)], fill=sk_sh, smooth=2)
    cover = skin
    if evil:
        cover = shade(skin, 0.42)
        cv.poly([(-103, -130), (103, -130), (107, 27), (-107, 27)], fill=cover)
        cv.poly([(-107, 27), (107, 27), (104, 46), (-104, 46)], fill=shade(skin, 0.68))
    # ---- eyes, brows
    white = (250, 250, 250) if not evil else (226, 206, 206)
    iris_c = c["iris"] if not evil else (232, 30, 40)
    for side in (-1, 1):
        _eye(cv, side * 52, 5, side, e["o"], iris_c, 17 * e["iris"], white, cover, look, INK, blink)
        if c.get("bags") and e["o"] > 0.05:
            cv.line([(side * 28, 26), (side * 52, 31), (side * 76, 25)], shade(skin, 0.7), 3, smooth=2)
    bi, bo = e["brow"]
    brow = shade(hair, 0.55) if sum(hair) < 500 else shade(hair, 0.62)
    for side in (-1, 1):
        cv.line([(side * 20, bi), (side * 50, (bi + bo) / 2 - 4), (side * 86, bo)], brow, 9, smooth=2)
    if c.get("glasses"):
        for side in (-1, 1):
            cv.ell(side * 54, 6, 44, 42, outline=(40, 40, 50), w=6)
            cv.poly([(side * 54 - 30, -16), (side * 54 - 14, -24), (side * 54 - 30, 12), (side * 54 - 38, 4)],
                    fill=(236, 244, 250))
        cv.line([(-12, 2), (12, 2)], (40, 40, 50), 6)
    # ---- nose, mouth
    cv.line([(2, 46), (10, 70), (0, 75)], shade(skin, 0.66), 2.5, smooth=1)
    _mouth(cv, e["mouth"], lv, e.get("big", False), skin)
    # ---- hair front
    if st == "spike":
        cv.poly([(-112, -148), (0, -172), (112, -148), (114, -58), (90, -16), (82, -72), (56, -12), (40, -82), (10, -22),
                 (-10, -88), (-40, -18), (-56, -86), (-86, -28), (-96, -80), (-114, -36)], fill=hair, outline=INK, w=3.5)
        for x0, x1 in ((-70, -52), (-20, -6), (30, 46), (76, 86)):
            cv.line([(x0, -150), (x1, -70)], shade(hair, 1.35), 3)
    elif st == "bowl":
        cv.poly([(-114, -150), (0, -176), (114, -150), (116, -44), (60, -52), (0, -48), (-60, -52), (-116, -44)],
                fill=hair, outline=INK, w=3.5, smooth=1)
        cv.line([(-80, -150), (-70, -70)], shade(hair, 0.82), 3)
        cv.line([(30, -160), (36, -66)], shade(hair, 0.82), 3)
    else:
        cv.poly([(-114, -148), (0, -174), (114, -148), (118, 10), (96, -60), (40, -100), (-30, -70), (-100, -40),
                 (-118, 10)], fill=hair, outline=INK, w=3.5, smooth=1)
        cv.poly([(-120, -128), (0, -200), (120, -128), (150, -118), (0, -150), (-124, -110)], fill=(60, 120, 90),
                outline=INK, w=3.5, smooth=1)                                               # visor cap
    if e.get("sweat"):
        cv.poly([(84, -96), (98, -66), (84, -52), (70, -66)], fill=(170, 214, 250), outline=INK, w=2.5, smooth=2)
    _hand(cv, prop, skin)


def _mort(cv, emo, lv, blink, prop, look):
    fur, dk = (126, 116, 150), (84, 76, 108)
    # wings
    for sx in (-1, 1):
        cv.poly([(sx * 90, 220), (sx * 360, 60), (sx * 430, 260), (sx * 330, 520), (sx * 120, 560)], fill=(70, 62, 88),
                outline=INK, w=5, smooth=2)
        cv.ell(sx * 300, 270, 54, 54, fill=(214, 180, 90), outline=INK, w=4)
        cv.ell(sx * 300, 270, 24, 24, fill=INK)
    cv.poly([(-150, 620), (-120, 250), (-50, 200), (50, 200), (120, 250), (150, 620)], fill=(40, 36, 52), outline=INK, w=5)
    for i in range(-4, 5):
        cv.ell(i * 30, 205 + abs(i) * 5, 28, 26, fill=(232, 226, 240), outline=INK, w=3)                  # ruff
    cv.poly([(-12, 232), (12, 232), (18, 330), (0, 352), (-18, 330)], fill=(170, 30, 40), outline=INK, w=3)
    # antennae
    for sx in (-1, 1):
        stem = [(sx * 40, -120), (sx * 70, -210), (sx * 130, -262)]
        cv.line(stem, INK, 7, smooth=2)
        for k in range(7):
            x, y = sx * (56 + k * 12), -170 - k * 14
            cv.line([(x, y), (x + sx * 26, y + 16)], dk, 4)
            cv.line([(x, y), (x - sx * 8, y - 26)], dk, 4)
    # fuzzy head
    r = random.Random(3)
    for k in range(40):
        a = k / 40 * math.tau
        rr = 1.0 + r.random() * 0.12
        cv.poly([(math.cos(a - 0.1) * 124, math.sin(a - 0.1) * 134), (math.cos(a) * 140 * rr, math.sin(a) * 152 * rr),
                 (math.cos(a + 0.1) * 124, math.sin(a + 0.1) * 134)], fill=fur, outline=INK, w=3)
    cv.ell(0, 0, 128, 138, fill=fur)
    cv.ell(34, 20, 86, 100, fill=shade(fur, 0.9))
    # eyes
    e = EMO[emo]
    half = emo in ("dead", "smirk", "think")
    for sx in (-1, 1):
        ex = sx * 58
        if blink:
            cv.line([(ex - 40, -8), (ex, 2), (ex + 40, -8)], INK, 6, smooth=2)
            continue
        rad = 48 if emo not in ("shock", "panic") else 56
        cv.ell(ex, -12, rad, rad, fill=(246, 236, 150), outline=INK, w=6)
        pr = 10 if emo not in ("shock", "panic") else 5
        cv.ell(ex + look, -8, pr, pr, fill=INK)
        if half:
            cv.poly([(ex - rad - 6, -12 - rad - 6), (ex + rad + 6, -12 - rad - 6), (ex + rad + 6, -20), (ex - rad - 6, -20)],
                    fill=fur)
            cv.line([(ex - rad, -20), (ex + rad, -20)], INK, 6)
    # mouth: wide grin full of teeth
    gap = {0: 0, 1: 14, 2: 30}[lv]
    top = [(-92, 66), (-40, 84), (0, 88), (40, 84), (92, 66)]
    bot = [(92, 66 + gap * 0.3), (40, 104 + gap), (0, 110 + gap), (-40, 104 + gap), (-92, 66 + gap * 0.3)]
    cv.poly(top + bot, fill=(60, 20, 40), outline=INK, w=4, smooth=2)
    for i in range(-4, 5):
        x = i * 19
        yy = 86 - abs(i) * 4.4
        cv.poly([(x - 9, yy - 3), (x + 9, yy - 3), (x, yy + 15)], fill=(250, 250, 244), outline=INK, w=1.5)
        if lv:
            y2 = 108 + gap - abs(i) * 4.4
            cv.poly([(x - 9, y2 + 2), (x + 9, y2 + 2), (x, y2 - 14)], fill=(250, 250, 244), outline=INK, w=1.5)
    if prop == "note":
        hx, hy = 190, 250
        cv.poly([(hx - 80, hy - 150), (hx + 40, hy - 170), (hx + 62, hy - 10), (hx - 58, hy + 12)], fill=(236, 230, 214),
                outline=INK, w=4)
        for i in range(5):
            cv.line([(hx - 56 + i * 3, hy - 118 + i * 24), (hx + 26 + i * 3, hy - 130 + i * 24)], (90, 90, 110), 3)
        cv.poly([(hx - 40, hy - 20), (hx + 30, hy - 30), (hx + 40, hy + 30), (hx - 30, hy + 40)], fill=dk, outline=INK, w=4,
                smooth=2)


def char_layer(key, x, y, s, emo="neutral", lv=0, blink=False, prop="", flip=False, look=0) -> Image.Image:
    """Transparent plate-sized layer with one character; (x, y) is the face centre in plate pixels."""
    img = Image.new("RGBA", (PW * SS, PH * SS), (0, 0, 0, 0))
    cv = Cv(img, x * SS, y * SS, s * SS, flip)
    c = CHARS[key]
    if c.get("kind") == "mort":
        _mort(cv, emo, lv, blink, prop, look)
    else:
        _human(cv, c, emo, lv, blink, prop, look)
    return img.resize((PW, PH), Image.LANCZOS)


# ------------------------------------------------------------------------------------------ backgrounds
def _vgrad(top, bottom, w=PW, h=PH):
    t = np.linspace(0, 1, h)[:, None, None]
    a = np.array(top, dtype=np.float32)[None, None, :] * (1 - t) + np.array(bottom, dtype=np.float32)[None, None, :] * t
    return np.repeat(a, w, axis=1)


def _radial(cx, cy, rad, w=PW, h=PH):
    yy, xx = np.mgrid[0:h, 0:w]
    return np.clip(1 - np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / rad, 0, 1)[:, :, None]


def _to_img(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")


def _shapes(base: Image.Image, fn):
    """Draw anti-aliased shapes over a background: fn(Cv) paints on a 2x transparent layer."""
    lay = Image.new("RGBA", (PW * SS, PH * SS), (0, 0, 0, 0))
    fn(Cv(lay, 0, 0, SS))
    lay = lay.resize((PW, PH), Image.LANCZOS)
    out = base.convert("RGBA")
    out.alpha_composite(lay)
    return out.convert("RGB")


def background(name: str, **p) -> Image.Image:
    r = random.Random(7)
    if name == "room":
        a = _vgrad((26, 30, 62), (10, 10, 24))
        a += _radial(250, 560, 620) ** 2 * np.array([150, 96, 40])                     # desk lamp
        img = _to_img(a)

        def fn(cv):
            cv.poly([(930, 90), (1300, 90), (1300, 470), (930, 470)], fill=(22, 30, 70), outline=(60, 54, 70), w=10)
            cv.ell(1200, 180, 46, 46, fill=(240, 236, 210))
            cv.ell(1218, 170, 40, 40, fill=(22, 30, 70))
            for i in range(9):
                bx, bh = 940 + i * 40, r.randrange(60, 190)
                cv.poly([(bx, 470), (bx, 470 - bh), (bx + 34, 470 - bh), (bx + 34, 470)], fill=(14, 16, 36))
                for k in range(3):
                    if r.random() < 0.6:
                        cv.poly([(bx + 6 + k * 9, 470 - bh + 14), (bx + 11 + k * 9, 470 - bh + 14),
                                 (bx + 11 + k * 9, 470 - bh + 22), (bx + 6 + k * 9, 470 - bh + 22)], fill=(250, 220, 130))
            cv.line([(1115, 90), (1115, 470)], (60, 54, 70), 8)
            cv.line([(930, 280), (1300, 280)], (60, 54, 70), 8)
            cv.poly([(60, 120), (330, 120), (330, 520), (60, 520)], fill=(30, 26, 44), outline=(16, 14, 24), w=6)   # shelf
            for row in range(3):
                x = 74
                while x < 310:
                    wd = r.randrange(12, 26)
                    cv.poly([(x, 240 + row * 130), (x, 240 + row * 130 - r.randrange(70, 104)),
                             (x + wd, 240 + row * 130 - 90), (x + wd, 240 + row * 130)],
                            fill=r.choice([(120, 50, 50), (50, 80, 120), (90, 100, 60), (130, 110, 60), (70, 60, 100)]))
                    x += wd + 3
                cv.line([(60, 244 + row * 130), (330, 244 + row * 130)], (16, 14, 24), 6)
            cv.poly([(0, 690), (PW, 690), (PW, PH), (0, PH)], fill=(40, 28, 26))
        return _shapes(img, fn)
    if name == "void":
        col = dict(red=(190, 14, 26), blue=(30, 60, 170), white=(230, 230, 240), green=(30, 130, 80))[p.get("col", "red")]
        a = np.zeros((PH, PW, 3), dtype=np.float32) + np.array([8, 6, 12])
        a += _radial(PW / 2, PH * 0.45, 900) ** 1.6 * np.array(col)
        return _to_img(a)
    if name == "hq":
        a = _vgrad((10, 16, 30), (6, 8, 16))
        a += _radial(PW / 2, 260, 800) ** 2 * np.array([20, 70, 110])
        img = _to_img(a)

        def fn(cv):
            for row in range(3):
                for col_ in range(7):
                    x, y = 60 + col_ * 186, 50 + row * 150
                    cv.poly([(x, y), (x + 166, y), (x + 166, y + 124), (x, y + 124)], fill=(20, 60, 90),
                            outline=(8, 12, 20), w=8)
                    for k in range(5):
                        cv.line([(x + 14, y + 20 + k * 20), (x + 14 + r.randrange(40, 140), y + 20 + k * 20)],
                                (90, 220, 240) if r.random() < 0.8 else (250, 90, 90), 4)
            cv.poly([(0, 560), (PW, 560), (PW, PH), (0, PH)], fill=(10, 14, 24))
        return _shapes(img, fn)
    if name == "cafe":
        a = _vgrad((236, 196, 150), (170, 112, 76))
        a += _radial(1100, 250, 700) ** 2 * np.array([40, 40, 30])
        img = _to_img(a)

        def fn(cv):
            cv.poly([(840, 70), (1340, 70), (1340, 430), (840, 430)], fill=(200, 232, 244), outline=(110, 70, 50), w=12)
            cv.line([(1090, 70), (1090, 430)], (110, 70, 50), 10)
            cv.poly([(840, 330), (1340, 300), (1340, 430), (840, 430)], fill=(150, 200, 150))
            cv.poly([(70, 80), (470, 80), (470, 330), (70, 330)], fill=(40, 50, 46), outline=(110, 70, 50), w=12)   # menu
            for i in range(6):
                cv.line([(100, 120 + i * 34), (100 + r.randrange(140, 330), 120 + i * 34)], (236, 236, 226), 5)
            for x in (300, 700, 1100):
                cv.line([(x, 0), (x, 40)], (60, 40, 30), 5)
                cv.poly([(x - 40, 80), (x - 20, 40), (x + 20, 40), (x + 40, 80)], fill=(250, 220, 130), outline=(60, 40, 30), w=4)
            cv.poly([(0, 640), (PW, 640), (PW, PH), (0, PH)], fill=(110, 70, 50), outline=(70, 44, 30), w=8)
        return _shapes(img, fn)
    if name == "door":
        a = _vgrad((14, 14, 30), (6, 6, 14))
        img = _to_img(a)

        def fn(cv):
            cv.poly([(520, 60), (900, 60), (900, 720), (520, 720)], fill=(255, 236, 180))
            cv.poly([(520, 720), (900, 720), (1180, PH), (300, PH)], fill=(140, 120, 80))
            sil = (30, 24, 34)
            cv.ell(710, 230, 62, 70, fill=sil)
            cv.ell(710, 150, 36, 32, fill=sil)                                             # bun
            cv.poly([(610, 720), (630, 330), (680, 290), (740, 290), (790, 330), (810, 720)], fill=sil, smooth=1)
            cv.poly([(630, 350), (560, 450), (620, 520), (650, 470), (610, 450), (650, 400)], fill=sil)          # arms akimbo
            cv.poly([(790, 350), (860, 450), (800, 520), (770, 470), (810, 450), (770, 400)], fill=sil)
        return _shapes(img, fn)
    if name == "page":
        a = _vgrad((40, 30, 30), (20, 14, 16))
        img = _to_img(a)
        lay = Image.new("RGBA", (PW * SS, PH * SS), (0, 0, 0, 0))
        cv = Cv(lay, 0, 0, SS)
        cv.poly([(180, 40), (1260, 40), (1260, 780), (180, 780)], fill=(238, 232, 214), outline=INK, w=6)
        for y in range(130, 760, 62):
            cv.line([(210, y), (1230, y)], (170, 180, 200), 2)
        cv.line([(300, 40), (300, 780)], (220, 130, 130), 2)
        rr = random.Random(p.get("seed", 2))
        n = p.get("strokes", 46)
        x, y = 340.0, 300.0
        pts = [(x, y)]
        for _ in range(n):                                                                  # unreadable handwriting
            x += rr.uniform(6, 34)
            y = 300 + rr.uniform(-46, 46) + (x - 340) * 0.03
            pts.append((x, y))
        cv.line(pts, (24, 20, 40), 7, smooth=2)
        if p.get("label"):
            d = ImageDraw.Draw(lay)
            d.text((340 * SS, 470 * SS), p["label"], font=font("Charm-Bold", 64 * SS), fill=(150, 30, 40))
        lay = lay.resize((PW, PH), Image.LANCZOS).rotate(-4, resample=Image.BICUBIC)
        out = img.convert("RGBA")
        out.alpha_composite(lay)
        return out.convert("RGB")
    if name == "card":
        a = np.zeros((PH, PW, 3), dtype=np.float32) + np.array([8, 6, 10])
        a += _radial(PW / 2, PH / 2, 760) ** 2 * np.array([110, 8, 16])
        img = _to_img(a)
        d = ImageDraw.Draw(img)
        d.line([(200, 250), (PW - 200, 250)], fill=(150, 20, 30), width=3)
        d.line([(200, 560), (PW - 200, 560)], fill=(150, 20, 30), width=3)
        d.text((PW / 2, 330), p.get("head", "What if..."), font=font("Charm-Bold", 120), fill=(240, 236, 230), anchor="mm")
        lines = p.get("text", "").split("\n")
        for i, ln in enumerate(lines):
            d.text((PW / 2, 450 + i * 52), ln, font=font("BeVietnamPro-Medium", 40), fill=(220, 60, 70), anchor="mm")
        return img
    raise KeyError(name)


def grade(img: Image.Image, light: str) -> Image.Image:
    a = np.asarray(img, dtype=np.float32)
    vig = 0.35 + 0.65 * (_radial(PW / 2, PH / 2, 1050) ** 0.7)
    if light == "red":
        g = a.mean(axis=2, keepdims=True)
        a = (a * 0.45 + g * 0.55) * np.array([1.25, 0.5, 0.52]) * (0.2 + 0.8 * vig)
    elif light == "inner":
        g = a.mean(axis=2, keepdims=True)
        a = (a * 0.4 + g * 0.6) * np.array([0.62, 0.78, 1.18]) * (0.25 + 0.75 * vig)
    elif light == "dark":
        a = a * 0.55 * vig
    else:
        a = a * (0.55 + 0.45 * vig)
    return _to_img(a)


@lru_cache(maxsize=8)
def speed_lines(seed: int, dark: bool = False) -> Image.Image:
    lay = Image.new("RGBA", (FW * SS, FH * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    r = random.Random(seed)
    cx, cy = FW * SS / 2, FH * SS * 0.45
    col = (10, 8, 14, 235) if dark else (255, 255, 255, 225)
    for _ in range(90):
        a = r.uniform(0, math.tau)
        far = 1900 * SS
        near = r.uniform(330, 560) * SS
        wd = r.uniform(0.006, 0.03)
        d.polygon([(cx + math.cos(a - wd) * far, cy + math.sin(a - wd) * far),
                   (cx + math.cos(a + wd) * far, cy + math.sin(a + wd) * far),
                   (cx + math.cos(a) * near, cy + math.sin(a) * near * 0.62)], fill=col)
    return lay.resize((FW, FH), Image.LANCZOS)
