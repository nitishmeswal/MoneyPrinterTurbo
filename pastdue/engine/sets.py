"""Locations. Each set paints a world-wide background, an optional foreground (drawn over actors)
and an optional post pass (lighting). Scene flags (st.flags) drive anything that changes."""

from __future__ import annotations

import math
import random

from PIL import Image

from gfx import (H, INK, ORANGE, PAPER, W, WHITE, bands, darken, dither, font, mix, pen, shade, stars, sticker,
                 text)

GROUND = 218


# ---------------------------------------------------------------------------------- LIEN, the tow ship
def crane_tip(x, y):
    return (x - 52, y - 60)


def draw_ship(img, x, y, t, flame=False, talk=0):
    d = pen(img)
    x, y = int(x), int(y)
    hull, dk = (206, 204, 190), (150, 148, 140)
    for lx in (x - 36, x - 4, x + 28):                                   # legs
        d.rectangle([lx, y - 8, lx + 2, y], fill=(70, 70, 80))
        d.rectangle([lx - 2, y - 1, lx + 4, y], fill=(70, 70, 80))
    d.rectangle([x - 54, y - 30, x - 44, y - 14], fill=(60, 60, 72))     # thruster
    d.rectangle([x - 44, y - 36, x + 30, y - 8], fill=hull, outline=INK)
    d.rectangle([x - 44, y - 12, x + 30, y - 8], fill=dk)
    d.rectangle([x - 43, y - 24, x + 29, y - 21], fill=ORANGE)
    d.polygon([(x + 30, y - 8), (x + 30, y - 46), (x + 40, y - 46), (x + 48, y - 30), (x + 48, y - 8)],
              fill=hull, outline=INK)
    d.polygon([(x + 33, y - 43), (x + 39, y - 43), (x + 45, y - 30), (x + 33, y - 30)], fill=(130, 200, 230))
    d.line([x + 34, y - 41, x + 36, y - 41], fill=WHITE)
    d.rectangle([x - 14, y - 34, x + 8, y - 12], fill=(170, 168, 158), outline=INK)   # elevator doors
    d.line([x - 3, y - 33, x - 3, y - 13], fill=INK)
    d.rectangle([x - 8, y - 41, x + 2, y - 37], fill=INK)                              # floor indicator
    lamp = (120, 255, 190) if (talk and int(t * 10) % 2 == 0) else ((60, 120, 100) if not talk else (200, 255, 230))
    d.rectangle([x - 6, y - 40, x, y - 38], fill=lamp)
    tx, ty = crane_tip(x, y)                                                           # crane
    d.line([x - 34, y - 36, tx, ty], fill=(90, 90, 100), width=3)
    d.line([x - 22, y - 36, tx + 4, ty + 6], fill=(70, 70, 80))
    d.rectangle([tx - 2, ty - 2, tx + 2, ty + 2], fill=ORANGE, outline=INK)
    if flame:
        fl = 6 + (int(t * 14) % 3) * 3
        for lx in (x - 30, x + 2, x + 30):
            d.polygon([(lx - 4, y), (lx + 6, y), (lx + 1, y + fl)], fill=(255, 200, 80))
            d.polygon([(lx - 1, y), (lx + 3, y), (lx + 1, y + fl // 2)], fill=WHITE)


def cable(img, a, b):
    d = pen(img)
    d.line([a[0], a[1], b[0], b[1]], fill=INK, width=1)
    d.rectangle([b[0] - 2, b[1] - 2, b[0] + 2, b[1] + 2], fill=(90, 90, 100), outline=INK)


class Set:
    width = W

    def __init__(self):
        self._cache = {}

    def key(self, st):
        return 0

    def base(self, st) -> Image.Image:
        raise NotImplementedError

    def bg(self, st, t) -> Image.Image:
        k = self.key(st)
        if k not in self._cache:
            self._cache = {k: self.base(st)}
        img = self._cache[k].copy()
        self.dyn(img, st, t)
        return img

    def dyn(self, img, st, t):
        pass

    def fg(self, img, st, t):
        pass

    def post(self, img, st, t) -> Image.Image:
        return img


# ---------------------------------------------------------------------------------- farm (cold open + tag)
class Farm(Set):
    defaults = dict(sun_x=330, sun_y=58, sun_stuck=False, cable=False, dark=0.0, ship_x=404, ship_y=-60,
                    flame=False, lamp=False)

    def base(self, st):
        img = Image.new("RGB", (self.width, H))
        d = pen(img)
        bands(d, 0, 0, W, 170, (104, 176, 236), (206, 232, 248), 9)
        d.polygon([(0, 170), (0, 140), (90, 118), (200, 150), (300, 124), (420, 146), (480, 128), (480, 170)],
                  fill=(96, 160, 110))
        d.rectangle([0, 165, W, H], fill=(124, 182, 96))
        for i, y in enumerate(range(170, 206, 6)):
            d.line([110, y, W, y], fill=(98, 156, 80))
            for x in range(116 + (i % 2) * 7, W, 14):
                d.rectangle([x, y - 3, x + 1, y - 1], fill=(226, 196, 80))
        d.rectangle([0, 206, W, H], fill=(206, 176, 124))
        dither(d, 0, 206, W, H, (188, 158, 108), step=4)
        # house
        d.rectangle([14, 140, 100, 212], fill=(188, 82, 70), outline=INK)
        for y in range(146, 212, 6):
            d.line([15, y, 99, y], fill=(160, 66, 58))
        d.polygon([(6, 142), (57, 104), (108, 142)], fill=(90, 70, 80), outline=INK)
        d.rectangle([48, 176, 68, 212], fill=(110, 76, 50), outline=INK)
        d.point((64, 195), fill=(250, 220, 120))
        d.rectangle([24, 156, 42, 172], fill=(150, 210, 236), outline=INK)
        d.line([33, 156, 33, 172], fill=INK)
        d.rectangle([76, 156, 92, 172], fill=(150, 210, 236), outline=INK)
        for x in range(300, 480, 20):                                     # fence
            d.rectangle([x, 192, x + 2, 206], fill=(226, 216, 196))
        d.line([300, 196, 480, 196], fill=(226, 216, 196))
        return img

    def dyn(self, img, st, t):
        f = st.flags
        d = pen(img)
        sx, sy = int(f["sun_x"]), int(f["sun_y"])
        if -40 < sx < W + 40 and sy > -40:
            if not f["sun_stuck"]:
                for i in range(8):
                    a = i * math.pi / 4 + (int(t * 2) % 2) * 0.39
                    d.line([sx + math.cos(a) * 25, sy + math.sin(a) * 25, sx + math.cos(a) * 31, sy + math.sin(a) * 31],
                           fill=(255, 236, 150), width=2)
            d.ellipse([sx - 21, sy - 21, sx + 21, sy + 21], fill=(255, 214, 80), outline=(230, 160, 40))
            d.ellipse([sx - 14, sy - 16, sx + 6, sy + 4], fill=(255, 236, 150))
            if f["sun_stuck"]:
                sticker(d, sx, sy, 34)
        if f["ship_y"] > -50:
            draw_ship(img, f["ship_x"], f["ship_y"], t, flame=f["flame"], talk=f.get("talk_lien", 0))
            if f["cable"]:
                cable(img, crane_tip(int(f["ship_x"]), int(f["ship_y"])), (sx, sy))

    def fg(self, img, st, t):
        d = pen(img)
        d.rectangle([166, 199, 276, 203], fill=(170, 120, 76), outline=INK)       # picnic table
        for x in (172, 266):
            d.rectangle([x, 203, x + 3, 220], fill=(140, 96, 60))
        for x in (186, 222, 252):
            d.rectangle([x - 5, 197, x + 5, 198], fill=WHITE)
        d.rectangle([236, 190, 241, 198], fill=(250, 190, 90), outline=INK)       # syrup
        if st.flags["lamp"]:
            d.rectangle([206, 190, 210, 198], fill=(90, 90, 100))
            d.rectangle([205, 186, 211, 190], fill=(255, 240, 170))

    def post(self, img, st, t):
        k = st.flags["dark"]
        if k <= 0:
            return img
        night = darken(img, 0.86 * k, (6, 8, 30))
        if k > 0.6:
            dn = pen(night)
            r = random.Random(5)
            for _ in range(90):
                x, y = r.randrange(W), r.randrange(135)
                if x < 112 and y > 100:
                    continue
                dn.point((x, y), fill=(230, 235, 255) if (r.random() > 0.3 or int(t * 2 + x) % 5) else (120, 130, 170))
        if st.flags["lamp"]:
            m = Image.new("L", img.size, 0)
            dm = pen(m)
            for rad, v in ((86, 70), (64, 130), (44, 190)):
                dm.ellipse([208 - rad, 196 - rad * 0.6, 208 + rad, 196 + rad * 0.6], fill=v)
            warm = Image.blend(img, Image.new("RGB", img.size, (255, 190, 90)), 0.18)
            night = Image.composite(warm, night, m)
        return night


# ---------------------------------------------------------------------------------- Branch 9 office
class Office(Set):
    defaults = dict()

    def base(self, st):
        img = Image.new("RGB", (self.width, H))
        d = pen(img)
        d.rectangle([0, 0, W, 132], fill=(150, 160, 138))
        d.rectangle([0, 132, W, 176], fill=(112, 124, 108))
        d.line([0, 132, W, 132], fill=(90, 100, 88))
        for x in range(0, W, 40):
            d.line([x, 133, x, 176], fill=(98, 110, 96))
        for gy in range(176, H, 16):                                             # floor tiles
            for gx in range(0, W, 16):
                d.rectangle([gx, gy, gx + 15, gy + 15],
                            fill=(170, 164, 150) if ((gx // 16 + gy // 16) % 2) else (146, 140, 130))
        d.line([0, 176, W, 176], fill=INK)
        # quota board
        d.rectangle([26, 26, 150, 104], fill=(232, 232, 222), outline=INK)
        text(d, (88, 30), "QUOTA", fill=INK, f=font("Silkscreen", 8), anchor="ma")
        d.line([34, 54, 142, 54], fill=(200, 60, 60))
        for i, (hgt, c) in enumerate(((44, (110, 150, 200)), (30, (110, 150, 200)), (52, (110, 150, 200)),
                                      (12, (110, 150, 200)), (47, ORANGE))):
            d.rectangle([40 + i * 21, 98 - hgt, 52 + i * 21, 98], fill=c, outline=INK)
        d.line([128, 60, 140, 48], fill=INK)
        text(d, (124, 62), "DELL", fill=INK, f=font("Silkscreen", 8))
        # window
        d.rectangle([180, 30, 262, 96], fill=(14, 14, 34), outline=INK)
        stars(pen(img), 0, 0, seed=3, n=0)
        r = random.Random(9)
        for _ in range(26):
            d.point((r.randrange(182, 260), r.randrange(32, 94)), fill=WHITE)
        d.ellipse([226, 60, 252, 86], fill=(190, 120, 90))
        d.arc([220, 66, 258, 80], 0, 180, fill=(236, 200, 150))
        d.line([221, 30, 221, 96], fill=INK)
        d.rectangle([176, 96, 266, 100], fill=(90, 100, 88))
        # mercy sign
        d.rectangle([288, 26, 456, 60], fill=(40, 44, 50), outline=INK)
        text(d, (372, 30), "DAYS SINCE LAST MERCY", fill=(220, 220, 210), f=font("Silkscreen", 8), anchor="ma")
        text(d, (372, 41), "11,315", fill=ORANGE, f=font("VT323", 16), anchor="ma")
        # poster
        d.rectangle([296, 70, 352, 124], fill=(236, 226, 200), outline=INK)
        d.ellipse([312, 76, 336, 100], fill=(255, 214, 80), outline=INK)
        d.point((320, 85), fill=INK)
        d.point((328, 85), fill=INK)
        d.arc([318, 86, 330, 96], 20, 160, fill=INK)
        text(d, (324, 104), "YOU ARE", fill=INK, f=font("Silkscreen", 8), anchor="ma")
        text(d, (324, 113), "VALUED*", fill=ORANGE, f=font("Silkscreen", 8), anchor="ma")
        # cabinets
        for x in (372, 404, 436):
            d.rectangle([x, 96, x + 30, 190], fill=(120, 130, 140), outline=INK)
            for y in (104, 134, 164):
                d.rectangle([x + 3, y, x + 27, y + 24], fill=(140, 150, 160), outline=(90, 100, 110))
                d.rectangle([x + 11, y + 10, x + 19, y + 12], fill=(60, 66, 76))
        # Quill's desk (back)
        d.rectangle([24, 170, 124, 176], fill=(150, 104, 64), outline=INK)
        d.rectangle([28, 176, 120, 204], fill=(124, 84, 52), outline=INK)
        d.rectangle([36, 160, 56, 170], fill=PAPER, outline=INK)
        d.rectangle([38, 156, 58, 166], fill=PAPER, outline=INK)
        d.rectangle([90, 164, 106, 170], fill=(190, 40, 40), outline=INK)       # ink pad
        # water cooler
        d.rectangle([272, 150, 288, 196], fill=(210, 214, 220), outline=INK)
        d.rounded_rectangle([273, 126, 287, 150], radius=3, fill=(140, 200, 236), outline=INK)
        return img

    def dyn(self, img, st, t):
        d = pen(img)
        d.point((276 + int(t * 1.5) % 8, 146 - int(t * 5) % 16), fill=WHITE)    # cooler bubble

    def fg(self, img, st, t):
        d = pen(img)
        d.rectangle([366, 196, 462, 202], fill=(150, 104, 64), outline=INK)     # dispatch desk
        d.rectangle([370, 202, 458, 236], fill=(124, 84, 52), outline=INK)
        d.rectangle([390, 210, 438, 220], fill=(40, 44, 50), outline=INK)
        text(d, (414, 211), "DISPATCH", fill=ORANGE, f=font("Silkscreen", 8), anchor="ma")
        d.rectangle([374, 188, 392, 196], fill=PAPER, outline=INK)              # crossword
        for i in range(3):
            d.point((378 + i * 4, 191), fill=INK)
            d.point((380 + i * 4, 193), fill=INK)
        d.rectangle([440, 184, 452, 196], fill=(60, 60, 72), outline=INK)       # phone


# ---------------------------------------------------------------------------------- LIEN's cockpit
JARS = [((255, 214, 80), "SUN"), ((120, 200, 255), "TUE"), ((255, 140, 160), "HOPE"), ((170, 240, 150), "LUCK"),
        ((220, 220, 230), "FOG"), ((255, 170, 90), "ZEAL"), ((190, 150, 255), "HUSH")]


class Cockpit(Set):
    defaults = dict(warp=True, dim=0.0, drawer=False, meter=False, newjar=False, planet=0.0)

    def base(self, st):
        img = Image.new("RGB", (self.width, H))
        d = pen(img)
        d.rectangle([0, 0, W, 222], fill=(52, 64, 76))
        for x in range(0, W, 48):
            d.line([x, 0, x, 222], fill=(44, 54, 66))
            d.point((x + 3, 6), fill=(90, 104, 118))
            d.point((x + 3, 214), fill=(90, 104, 118))
        d.rectangle([0, 222, W, H], fill=(38, 44, 54))
        for y in range(226, H, 6):
            d.line([0, y, W, y], fill=(30, 34, 44))
        d.line([0, 222, W, 222], fill=INK)
        d.rounded_rectangle([26, 28, 334, 152], radius=8, fill=(8, 8, 24), outline=INK, width=2)   # windshield
        d.polygon([(20, 152), (340, 152), (350, 178), (10, 178)], fill=(90, 100, 112), outline=INK)  # dash
        d.rectangle([10, 178, 350, 184], fill=(60, 68, 80), outline=INK)
        d.rectangle([150, 8, 210, 24], fill=(30, 30, 40), outline=INK)                             # floor dial
        d.rectangle([352, 56, 372, 80], fill=(30, 34, 44), outline=INK)                            # speaker
        for y in range(60, 78, 4):
            d.line([355, y, 369, y], fill=(80, 90, 100))
        for x in (96, 190):                                                                         # seats
            d.rounded_rectangle([x, 170, x + 34, 222], radius=4, fill=(120, 60, 50), outline=INK)
            d.rectangle([x + 4, 176, x + 30, 196], fill=(140, 72, 60))
        # jar shelf + drawers
        d.rectangle([380, 40, 470, 142], fill=(40, 48, 58), outline=INK)
        for y in (72, 106, 140):
            d.rectangle([380, y, 470, y + 2], fill=(110, 84, 60))
        d.rectangle([384, 150, 466, 216], fill=(96, 104, 116), outline=INK)
        for y in (154, 174):
            d.rectangle([388, y, 462, y + 18], fill=(112, 120, 132), outline=(70, 76, 88))
            d.rectangle([420, y + 8, 430, y + 10], fill=(50, 54, 64))
        return img

    def key(self, st):
        return 0

    def dyn(self, img, st, t):
        f = st.flags
        d = pen(img)
        r = random.Random(11)
        for _ in range(46):                                                     # stars / streaks
            x0, y, sp = r.randrange(300), r.randrange(34, 148), r.choice([20, 40, 90])
            ln = {20: 1, 40: 3, 90: 8}[sp] if f["warp"] else 0
            x = 30 + int((x0 - (t * sp if f["warp"] else 0)) % 300)
            d.line([x, y, min(330, x + ln), y], fill=WHITE if sp > 20 else (130, 140, 180))
        if f["planet"] > 0:
            rad = int(6 + f["planet"] * 34)
            d.ellipse([250 - rad, 92 - rad, 250 + rad, 92 + rad], fill=(150, 200, 150), outline=(90, 140, 110))
            d.ellipse([250 - rad // 2, 92 - rad // 2, 250, 92], fill=(180, 220, 170))
        d.rounded_rectangle([26, 28, 334, 152], radius=8, outline=INK, width=2)
        for i, x in enumerate(range(34, 330, 22)):                              # dash lights
            on = (int(t * 2) + i * 3) % 7 < 3
            d.rectangle([x, 160, x + 6, 164], fill=((120, 255, 160) if i % 3 else ORANGE) if on else (50, 60, 70))
        a = math.pi * (0.75 + 0.5 * (0.5 + 0.5 * math.sin(t * 0.9)))            # floor needle
        d.line([180, 23, 180 + math.cos(a) * 12, 23 - abs(math.sin(a)) * 12], fill=ORANGE)
        tk = f.get("talk_lien", 0)
        d.rectangle([358, 82, 366, 86], fill=(120, 255, 200) if (tk and int(t * 10) % 2 == 0) else (40, 90, 80))
        jars = JARS + ([((255, 200, 190), "PELL")] if f["newjar"] else [])
        for i, (c, lab) in enumerate(jars):
            jx = 386 + (i % 3) * 28
            jy = 72 + (i // 3) * 34
            d.rectangle([jx, jy - 20, jx + 14, jy - 1], fill=(170, 200, 210), outline=INK)
            d.rectangle([jx, jy - 22, jx + 14, jy - 20], fill=(120, 90, 60), outline=INK)
            lvl = 6 + (i * 5) % 8
            d.rectangle([jx + 1, jy - 1 - lvl, jx + 13, jy - 2], fill=c)
            d.rectangle([jx + 2, jy - 12, jx + 12, jy - 7], fill=PAPER)
            d.line([jx + 4, jy - 10, jx + 10, jy - 10], fill=(120, 110, 100))
        if f["drawer"]:
            d.rectangle([384, 194, 472, 216], fill=(124, 132, 144), outline=INK)
            d.rectangle([390, 190, 446, 198], fill=PAPER, outline=INK)
            d.rectangle([434, 191, 444, 195], fill=ORANGE)
        else:
            d.rectangle([388, 194, 462, 212], fill=(112, 120, 132), outline=(70, 76, 88))
            d.rectangle([420, 202, 430, 204], fill=(50, 54, 64))
        if f["meter"]:
            d.rounded_rectangle([296, 138, 308, 152], radius=3, fill=(200, 60, 60), outline=INK)
            d.rectangle([298, 141, 306, 146], fill=(230, 240, 220))
            d.point((300, 143), fill=INK)
            d.point((304, 143), fill=INK)
            if f.get("talk_meter", 0):
                d.line([301, 145, 303, 145], fill=INK)
            d.rectangle([297, 147, 307, 150], fill=ORANGE)

    def post(self, img, st, t):
        return darken(img, st.flags["dim"], (8, 10, 30))


# ---------------------------------------------------------------------------------- Pindle
HOUSES = [(214, 58, 54, (236, 150, 130)), (280, 60, 66, (150, 190, 220)), (346, 50, 48, (240, 214, 130)),
          (590, 60, 58, (170, 210, 150)), (660, 56, 70, (220, 160, 200)), (722, 40, 50, (236, 180, 120))]
LOOSE = [(256, "barrel"), (372, "pot"), (604, "bench"), (690, "cart")]


class Pindle(Set):
    width = 760
    defaults = dict(float=0.0, gsticker=False, cable=False, shadows=True, sky=0.0, ledger=False, ship_talk=0,
                    puff=0.0)

    def base(self, st):
        img = Image.new("RGB", (self.width, H))
        d = pen(img)
        bands(d, 0, 0, self.width, 180, (150, 206, 240), (255, 226, 190), 10)
        d.polygon([(0, 180), (0, 150), (120, 128), (260, 156), (400, 130), (560, 158), (700, 126), (760, 150),
                   (760, 180)], fill=(150, 196, 150))
        for cx_, cy_ in ((80, 40), (330, 26), (640, 46)):                       # clouds
            d.rectangle([cx_, cy_, cx_ + 44, cy_ + 8], fill=WHITE)
            d.rectangle([cx_ + 8, cy_ - 6, cx_ + 32, cy_], fill=WHITE)
        d.rectangle([0, 176, self.width, 206], fill=(140, 190, 120))
        d.rectangle([0, 206, self.width, H], fill=(196, 186, 172))
        for y in range(208, H, 8):                                              # cobbles
            for x in range(((y // 8) % 2) * 8, self.width, 16):
                d.rectangle([x, y, x + 13, y + 5], fill=(180, 170, 158))
        d.line([0, 206, self.width, 206], fill=(120, 110, 100))
        for x, w_, h_, c in HOUSES:
            y0 = 206 - h_
            d.rectangle([x, y0, x + w_, 206], fill=c, outline=INK)
            d.polygon([(x - 5, y0), (x + w_ // 2, y0 - 26), (x + w_ + 5, y0)], fill=shade(c, 0.55), outline=INK)
            d.rectangle([x + w_ // 2 - 6, 184, x + w_ // 2 + 6, 206], fill=shade(c, 0.5), outline=INK)
            d.rectangle([x + 6, y0 + 10, x + 20, y0 + 24], fill=(236, 246, 250), outline=INK)
            d.line([x + 13, y0 + 10, x + 13, y0 + 24], fill=INK)
            d.rectangle([x + 5, y0 + 25, x + 21, y0 + 27], fill=(120, 80, 50))
            for fx_ in range(x + 7, x + 20, 4):
                d.point((fx_, y0 + 24), fill=(240, 80, 110))
        # town hall
        d.rectangle([410, 104, 566, 206], fill=(236, 228, 210), outline=INK)
        d.polygon([(402, 104), (488, 66), (574, 104)], fill=(190, 180, 164), outline=INK)
        d.ellipse([478, 76, 498, 96], fill=WHITE, outline=INK)
        d.line([488, 86, 488, 80], fill=INK)
        d.line([488, 86, 493, 88], fill=INK)
        for x in range(420, 560, 22):
            d.rectangle([x, 126, x + 8, 206], fill=WHITE, outline=(170, 160, 150))
        d.rectangle([474, 168, 502, 206], fill=(120, 80, 60), outline=INK)
        d.rectangle([424, 108, 552, 122], fill=(140, 40, 70), outline=INK)
        text(d, (488, 111), "PINDLE TOWN HALL", fill=(250, 215, 90), f=font("Silkscreen", 8), anchor="ma")
        # loading zone sign
        d.rectangle([178, 176, 180, 218], fill=(110, 110, 120))
        d.rectangle([160, 158, 200, 178], fill=WHITE, outline=INK)
        text(d, (180, 159), "LOADING", fill=(200, 40, 40), f=font("Silkscreen", 8), anchor="ma")
        text(d, (180, 167), "ZONE", fill=(200, 40, 40), f=font("Silkscreen", 8), anchor="ma")
        return img

    def _loose(self, img, x, kind, lift, sh, t):
        d = pen(img)
        y = 218 - int(lift)
        if sh:
            d.line([x - 8, 219, x + 8, 219], fill=(150, 140, 130))
        if kind == "barrel":
            d.rounded_rectangle([x - 7, y - 16, x + 7, y], radius=2, fill=(150, 100, 60), outline=INK)
            d.line([x - 6, y - 11, x + 6, y - 11], fill=(80, 80, 90))
            d.line([x - 6, y - 5, x + 6, y - 5], fill=(80, 80, 90))
        elif kind == "pot":
            d.rectangle([x - 5, y - 8, x + 5, y], fill=(200, 110, 80), outline=INK)
            d.rectangle([x - 1, y - 16, x, y - 8], fill=(80, 150, 80))
            d.ellipse([x - 4, y - 21, x + 3, y - 14], fill=(250, 120, 160), outline=INK)
        elif kind == "bench":
            d.rectangle([x - 16, y - 10, x + 16, y - 7], fill=(150, 110, 70), outline=INK)
            d.rectangle([x - 14, y - 7, x - 12, y], fill=INK)
            d.rectangle([x + 12, y - 7, x + 14, y], fill=INK)
        else:
            d.rectangle([x - 14, y - 14, x + 14, y - 4], fill=(120, 150, 190), outline=INK)
            d.ellipse([x - 12, y - 7, x - 4, y + 1], fill=(90, 70, 60), outline=INK)
            d.ellipse([x + 4, y - 7, x + 12, y + 1], fill=(90, 70, 60), outline=INK)
            d.ellipse([x - 8, y - 20, x - 1, y - 13], fill=(240, 120, 60))
            d.ellipse([x, y - 20, x + 7, y - 13], fill=(240, 120, 60))

    def dyn(self, img, st, t):
        f = st.flags
        draw_ship(img, 96, 217, t, talk=f.get("talk_lien", 0))
        fl = f["float"]
        for i, (x, kind) in enumerate(LOOSE):
            lift = fl * (70 + i * 22) + (math.sin(t * 1.3 + i) * 3 if fl > 0.2 else 0)
            self._loose(img, x + int(fl * math.sin(i * 2.1) * 14), kind, lift, f["shadows"], t)
        d = pen(img)
        if f["gsticker"]:
            sticker(d, 470, 226, 34)
        if f["cable"]:
            cable(img, crane_tip(96, 217), (470, 224))

    def fg(self, img, st, t):
        f = st.flags
        d = pen(img)
        if f["ledger"] and "mayor" in st.actors:
            m = st.actors["mayor"]
            rows = ["AGE: 306", "1 YOUTH, PREMIUM", "+ HAIR PACKAGE", "PAID BY: PINDLE"]
            x0, y0 = int(m.x) + 16, int(m.y) - 104
            d.rectangle([x0, y0, x0 + 92, y0 + 37], fill=INK, outline=ORANGE)
            d.line([x0 - 6, y0 + 30, x0, y0 + 24], fill=ORANGE)
            for i, row in enumerate(rows):
                if t * 3 % 40 > i or True:
                    text(d, (x0 + 4, y0 + 2 + i * 8), row, fill=ORANGE if i else WHITE, f=font("Silkscreen", 8))
        if f["puff"] > 0:
            k = f["puff"]
            for name, a in st.actors.items():
                if a.spec.kind in ("human", "cow") and a.visible:
                    px = a.x + (470 - a.x) * k
                    py = a.y + (226 - a.y) * k
                    d.ellipse([px - 8 * (1 - k) - 2, py - 2, px + 8 * (1 - k) + 2, py + 2], fill=(40, 34, 60))

    def post(self, img, st, t):
        return darken(img, st.flags["sky"] * 0.5, (40, 20, 70))


# ---------------------------------------------------------------------------------- open space (tow shot)
class Space(Set):
    defaults = dict(ship_x=240, ship_y=150, tow=False, flame=True)

    def base(self, st):
        img = Image.new("RGB", (self.width, H), (8, 8, 24))
        d = pen(img)
        stars(d, W, H, seed=21, n=220)
        d.ellipse([-60, 190, 180, 430], fill=(96, 160, 110), outline=(60, 110, 80))
        d.ellipse([-20, 210, 80, 300], fill=(124, 182, 96))
        return img

    def dyn(self, img, st, t):
        f = st.flags
        x, y = f["ship_x"], f["ship_y"] + math.sin(t * 2) * 2
        d = pen(img)
        if f["tow"]:
            tx, ty = crane_tip(int(x), int(y))
            sx, sy = tx - 70, ty + 26
            d.ellipse([sx - 30, sy - 30, sx + 30, sy + 30], fill=(255, 214, 80), outline=(230, 160, 40))
            d.ellipse([sx - 20, sy - 22, sx + 8, sy + 6], fill=(255, 236, 150))
            sticker(d, sx, sy, 38)
            cable(img, (tx, ty), (sx + 22, sy - 14))
        draw_ship(img, x, y, t, flame=False, talk=f.get("talk_lien", 0))
        if f["flame"]:
            fl = 10 + (int(t * 14) % 3) * 4
            d.polygon([(x - 54, y - 28), (x - 54, y - 16), (x - 54 - fl, y - 22)], fill=(255, 200, 80))


# ---------------------------------------------------------------------------------- cards
def _stamp(label, f, col=(214, 60, 40), pad=6, angle=-8):
    wd = int(f.getlength(label)) + pad * 2 + 6
    hg = f.size + pad * 2 + 4
    im = Image.new("RGBA", (wd, hg), (0, 0, 0, 0))
    d = pen(im)
    d.rectangle([0, 0, wd - 1, hg - 1], outline=col, width=3)
    d.text((wd // 2, hg // 2), label, font=f, fill=col, anchor="mm")
    px = im.load()
    r = random.Random(4)
    for _ in range(wd * hg // 14):                                              # worn ink
        px[r.randrange(wd), r.randrange(hg)] = (0, 0, 0, 0)
    return im.rotate(angle, resample=Image.NEAREST, expand=True)


class Title(Set):
    defaults = dict(episode="", name="")

    def base(self, st):
        img = Image.new("RGB", (self.width, H), (30, 28, 40))
        d = pen(img)
        d.rectangle([60, 14, 420, 262], fill=PAPER, outline=INK)
        d.rectangle([60, 14, 420, 40], fill=(60, 80, 110))
        text(d, (240, 19), "FIRST MUTUAL OF EVERYTHING", fill=WHITE, f=font("Silkscreen", 8), anchor="ma")
        text(d, (240, 29), "STATEMENT OF ACCOUNT", fill=(190, 210, 236), f=font("Silkscreen", 8), anchor="ma")
        rows = [("1  UNIVERSE, STANDARD", "FINANCED"), ("   STARS (ALL)", "FINANCED"), ("   GRAVITY", "FINANCED"),
                ("   TUESDAYS", "FINANCED"), ("   YOU", "FINANCED")]
        for i, (a, b) in enumerate(rows):
            y = 50 + i * 13
            text(d, (76, y), a, fill=(70, 66, 80), f=font("Silkscreen", 8))
            text(d, (404, y), b, fill=(70, 66, 80), f=font("Silkscreen", 8), anchor="ra")
            d.line([76, y + 10, 404, y + 10], fill=(206, 196, 170))
        text(d, (76, 122), "AMOUNT DUE", fill=INK, f=font("Silkscreen", 8))
        text(d, (404, 118), "EVERYTHING", fill=INK, f=font("VT323", 16), anchor="ra")
        return img

    def dyn(self, img, st, t):
        f = st.flags
        if t >= 0.5:
            s = _stamp("PAST DUE", font("PressStart2P", 32))
            img.paste(s, (240 - s.width // 2, 176 - s.height // 2), s)
        d = pen(img)
        if t >= 1.9:
            text(d, (240, 236), f["episode"], fill=(110, 100, 110), f=font("Silkscreen", 8), anchor="ma")
            text(d, (240, 245), f["name"], fill=INK, f=font("VT323", 16), anchor="ma")


class Writ(Set):
    """Close-up of a document. flags: lines=[(text, colour-or-None)], stamp=str, baby=bool, reveal=seconds per line."""
    defaults = dict(lines=(), stamp="", baby=False, reveal=0.55, head="BUREAU OF ARREARS")

    def base(self, st):
        img = Image.new("RGB", (self.width, H), (58, 46, 40))
        d = pen(img)
        for y in range(0, H, 9):
            d.line([0, y, W, y], fill=(50, 40, 34))
        d.rectangle([52, 10, 428, 270], fill=PAPER, outline=INK)
        d.rectangle([52, 10, 428, 30], fill=ORANGE)
        text(d, (240, 13), st.flags["head"], fill=INK, f=font("VT323", 16), anchor="ma")
        return img

    def dyn(self, img, st, t):
        f = st.flags
        d = pen(img)
        y = 40
        for i, (s, col) in enumerate(f["lines"]):
            if t < i * f["reveal"]:
                break
            text(d, (68, y), s, fill=col or (60, 54, 66), f=font("VT323", 16))
            y += 17
        n = len(f["lines"])
        if f["baby"] and t >= n * f["reveal"]:
            bx, by = 350, 150
            d.rectangle([bx - 30, by - 34, bx + 30, by + 34], fill=(214, 204, 180), outline=INK)
            d.rounded_rectangle([bx - 14, by - 20, bx + 14, by + 6], radius=6, fill=(226, 180, 140), outline=INK)
            d.ellipse([bx - 6, by - 27, bx + 6, by - 17], fill=(70, 44, 30))
            d.rectangle([bx - 7, by - 9, bx - 5, by - 6], fill=INK)
            d.rectangle([bx + 5, by - 9, bx + 7, by - 6], fill=INK)
            d.line([bx - 3, by, bx + 3, by], fill=(140, 90, 70))
            d.rounded_rectangle([bx - 16, by + 6, bx + 16, by + 30], radius=4, fill=(240, 240, 230), outline=INK)
            if t >= n * f["reveal"] + 0.9:
                sticker(d, bx, by + 18, 30)
        if f["stamp"] and t >= (n + 1) * f["reveal"] + 1.2:
            s = _stamp(f["stamp"], font("PressStart2P", 16), angle=-6, pad=4)
            img.paste(s, (150 - s.width // 2, 226 - s.height // 2), s)


class Credits(Set):
    defaults = dict(lines=(), speed=30)

    def base(self, st):
        img = Image.new("RGB", (self.width, H), (12, 12, 20))
        stars(pen(img), W, H, seed=8, n=80)
        return img

    def dyn(self, img, st, t):
        d = pen(img)
        y = H - int(t * st.flags["speed"])
        for s, big in st.flags["lines"]:
            if -20 < y < H:
                if big:
                    text(d, (240, y), s, fill=ORANGE, f=font("PressStart2P", 16), anchor="ma")
                else:
                    text(d, (240, y), s, fill=WHITE, f=font("VT323", 16), anchor="ma")
            y += 28 if big else 18


SETS = dict(farm=Farm, office=Office, cockpit=Cockpit, pindle=Pindle, space=Space, title=Title, writ=Writ,
            credits=Credits)
