"""Weapon Wars: the roster (pixel sprites + stats + powers).

Every sprite is drawn upright in local coordinates (x across, y up from the pommel, 0..60) and
rasterised at 45 degrees onto a 48 x 48 pixel grid, then shaded (light top-left, dark bottom-right)
and outlined, so all weapons share one pixel-art style.

    python weapon-wars/engine/roster.py            # writes motion/public/weapons/<id>.png + out/weapon-roster.png
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import OUT, PUBLIC  # noqa: E402

G = 48          # sprite grid
L = 62          # local length the grid diagonal holds
OUTLINE = (18, 13, 24)

# ------------------------------------------------------------------ colours
WOOD, WOOD_D, WOOD_L = (139, 90, 43), (94, 58, 26), (176, 122, 64)
LEATHER, LEATHER_D = (110, 62, 38), (62, 36, 22)
STEEL, STEEL_D, STEEL_L = (150, 162, 176), (88, 100, 114), (214, 222, 230)
IRON = (70, 76, 86)
GOLD, GOLD_D = (255, 200, 61), (200, 144, 30)
WHITE = (250, 250, 255)


def H(h: str) -> tuple:
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ------------------------------------------------------------------ primitives (local coords)
def rect(x0, x1, y0, y1, c):
    return lambda x, y: c if x0 <= x <= x1 and y0 <= y <= y1 else None


def circ(cx, cy, r, c):
    return lambda x, y: c if (x - cx) ** 2 + (y - cy) ** 2 <= r * r else None


def poly(pts, c):
    def f(x, y):
        inside = False
        n = len(pts)
        for i in range(n):
            (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % n]
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                inside = not inside
        return c if inside else None
    return f


def seg(x0, y0, x1, y1, w, c):
    def f(x, y):
        dx, dy = x1 - x0, y1 - y0
        t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy)))
        return c if (x - x0 - t * dx) ** 2 + (y - y0 - t * dy) ** 2 <= (w / 2) ** 2 else None
    return f


def fn(f):
    return f


# ------------------------------------------------------------------ the 14 sprites
def viking_axe():
    return [
        rect(-1.6, 1.6, 2, 54, WOOD), circ(0, 2.5, 2.4, WOOD_D),
        rect(-2.1, 2.1, 6, 17, LEATHER), *[rect(-2.1, 2.1, y, y + 0.9, LEATHER_D) for y in (8, 11, 14)],
        poly([(-3, 52), (-3, 40), (-8, 36), (-13, 37), (-16.5, 45), (-14, 55), (-8, 57.5), (-3, 54)], STEEL),
        seg(-13.5, 38.5, -16, 45.5, 1.4, STEEL_L), seg(-16, 45.5, -13.6, 54, 1.4, STEEL_L),
        rect(-3.2, 3.2, 41, 53, STEEL_D), poly([(3, 50), (3, 44), (8.5, 47)], STEEL),
        circ(0, 47, 1.2, GOLD), circ(0, 43.5, 0.9, GOLD),
    ]


def war_mallet():
    head = H("#5A4636")
    return [
        rect(-1.7, 1.7, 1, 46, WOOD), rect(-2.2, 2.2, 3, 15, LEATHER), *[rect(-2.2, 2.2, y, y + 0.9, LEATHER_D) for y in (5, 8.5, 12)],
        circ(0, 1.5, 2.6, IRON),
        rect(-13, 13, 43, 57, head), rect(-13, -9.5, 42, 58, IRON), rect(9.5, 13, 42, 58, IRON),
        rect(-2.3, 2.3, 43, 57, GOLD), rect(-0.6, 0.6, 45, 55, GOLD_D),
        *[circ(sx * 11.2, y, 0.8, STEEL_L) for sx in (-1, 1) for y in (45, 50, 55)],
    ]


def katana():
    def blade(x, y):
        if not 16 <= y <= 58.5:
            return None
        c = -0.0022 * (y - 16) ** 2
        w = 1.9 if y < 52 else 1.9 * max(0.0, (58.5 - y) / 6.5)
        if abs(x - c) > w:
            return None
        return WHITE if x - c < -w + 0.9 else (STEEL_L if x - c < 0.2 else STEEL)
    return [
        rect(-1.7, 1.7, 1, 14, H("#26243A")), *[circ(0, y, 1.0, H("#E8E2D0")) for y in (3.5, 7, 10.5)],
        rect(-1.9, 1.9, 0, 1.6, GOLD),
        rect(-4.5, 4.5, 13.5, 16, GOLD), rect(-4.5, 4.5, 13.5, 14.2, GOLD_D),
        fn(blade),
    ]


def morning_star():
    head = []
    for k in range(8):
        a = k * math.pi / 4 + math.pi / 8
        cx, cy = 0, 47
        tip = (cx + 11 * math.cos(a), cy + 11 * math.sin(a))
        b1 = (cx + 6 * math.cos(a + 0.35), cy + 6 * math.sin(a + 0.35))
        b2 = (cx + 6 * math.cos(a - 0.35), cy + 6 * math.sin(a - 0.35))
        head.append(poly([tip, b1, b2], STEEL_L))
    return [
        rect(-1.7, 1.7, 1, 41, WOOD_D), rect(-2.2, 2.2, 3, 14, LEATHER), circ(0, 1.5, 2.4, IRON),
        rect(-2.6, 2.6, 37, 41, STEEL_D),
        *head, circ(0, 47, 6.6, IRON), circ(-2, 49, 2.2, STEEL), circ(-2.6, 49.6, 0.9, STEEL_L),
    ]


def trident():
    gold, teal = GOLD, H("#2EE6D6")
    return [
        rect(-1.1, 1.1, 0, 46, GOLD_D), *[rect(-1.6, 1.6, y, y + 1.2, gold) for y in (6, 12, 18)], circ(0, 0.8, 2, gold),
        rect(-9, 9, 43.5, 46.5, gold),
        rect(-1.2, 1.2, 46, 57, gold), poly([(-2.6, 56), (2.6, 56), (0, 62)], STEEL_L),
        rect(-9, -6.8, 40, 54, gold), poly([(-10.3, 53), (-5.5, 53), (-8.5, 59)], STEEL_L), poly([(-6.8, 50), (-4.4, 48), (-6.8, 46.5)], gold),
        rect(6.8, 9, 40, 54, gold), poly([(5.5, 53), (10.3, 53), (8.5, 59)], STEEL_L), poly([(6.8, 50), (4.4, 48), (6.8, 46.5)], gold),
        circ(0, 44.8, 2.1, teal), circ(-0.6, 45.4, 0.7, WHITE),
    ]


def reaper_scythe():
    edge, blade = H("#C9A8FF"), H("#D9DEE8")

    def crescent(x, y):
        if x > 1.5 or y < 31:
            return None
        o, i = math.hypot(x + 3, y - 30), math.hypot(x + 5.5, y - 26.5)
        if o < 18.5 and i > 16.6:
            return edge if i < 17.6 else blade
        return None
    return [
        rect(-1.3, 1.3, 0, 49, H("#3A2A22")), rect(-1.8, 1.8, 6, 16, H("#2A2030")),
        circ(0, 0.8, 2.2, STEEL_D),
        fn(crescent), rect(-2.4, 2.4, 41, 49, STEEL), circ(0, 45, 1.4, H("#B48CFF")), circ(0, 45, 0.6, WHITE),
    ]


def chainsaw():
    orange, black = H("#FF7A1A"), H("#1E1E24")

    def teeth(x, y):
        if 22 <= y <= 55 and 3.6 <= abs(x) <= 4.9 and int(y) % 2 == 0:
            return IRON
        return None
    return [
        rect(-3, 3, 0, 6, black), rect(-1.2, 1.2, 0, 2.5, H("#3A3A44")),
        rect(-6.5, 6.5, 5, 23, orange), rect(-6.5, 6.5, 13, 15, black), rect(-6.5, -4.5, 5, 23, H("#E0600C")),
        poly([(-6.5, 23), (6.5, 23), (5, 20), (-5, 20)], black), rect(7, 9, 9, 19, black),
        rect(-3.6, 3.6, 22, 55, STEEL), circ(0, 55, 3.6, STEEL), rect(-1.5, 1.5, 24, 52, STEEL_L),
        fn(teeth),
    ]


def flintlock():
    return [
        poly([(-2.2, 19), (3.4, 19), (10, 5), (8.5, 0.5), (4.5, 1.5)], WOOD), poly([(8.5, 0.5), (10.6, 4.6), (12, 3), (10.5, -0.5)], GOLD),
        seg(4.5, 15, 7.5, 14, 1.2, GOLD_D),
        rect(-3.2, 4.2, 15, 23, STEEL_D), poly([(4.2, 21), (7.8, 25), (6.2, 26.5), (4.2, 23.5)], IRON),
        rect(-3, -1, 19, 44, WOOD_D),
        rect(-1.9, 1.9, 19, 56, IRON), rect(-0.6, 0.6, 21, 54, STEEL),
        *[rect(-2.4, 2.4, y, y + 1.3, GOLD) for y in (29, 41)], rect(-2.6, 2.6, 54.5, 57, GOLD),
    ]


def frost_spear():
    ice, ice_d = H("#8FE8FF"), H("#3FB6E0")
    return [
        rect(-1.1, 1.1, 0, 46, H("#9FC9E8")), *[rect(-1.6, 1.6, y, y + 1.4, H("#3D5A80")) for y in (5, 9, 13)],
        circ(0, 0.8, 2, H("#3D5A80")),
        poly([(0, 63), (-5.5, 51), (0, 44.5), (5.5, 51)], ice), poly([(0, 63), (0, 44.5), (5.5, 51)], ice_d),
        seg(0, 47, 0, 60, 1.0, WHITE),
        poly([(-2, 45), (-6.5, 41.5), (-1, 43)], ice), poly([(2, 45), (6.5, 41.5), (1, 43)], ice_d),
        rect(-2.2, 2.2, 42, 45, H("#DDF7FF")),
    ]


def thunder_hammer():
    head, face, rune, spark = H("#3B4252"), H("#5F6B80"), H("#FFD54A"), H("#7DF9FF")

    def bolt(x, y):
        pts = [(-1.5, 55), (2.2, 50.5), (-0.4, 49.5), (1.8, 44), (-2.2, 48.5), (0.4, 49.4)]
        return poly(pts, rune)(x, y)
    return [
        rect(-1.6, 1.6, 0, 42, STEEL_D), rect(-2.1, 2.1, 3, 17, LEATHER), *[rect(-2.1, 2.1, y, y + 0.9, LEATHER_D) for y in (6, 10, 14)],
        circ(0, 1.5, 2.6, GOLD),
        rect(-12, 12, 41, 57, head), rect(-12, -10, 40, 58, face), rect(10, 12, 40, 58, face),
        rect(-12, 12, 41, 42.5, face), fn(bolt),
        *[circ(px, py, 0.8, spark) for px, py in ((-14, 52), (14.5, 45), (-14.5, 44), (13.8, 55.5))],
    ]


def plasma_saber():
    core, glow = H("#FFF1E6"), H("#FF4D2E")

    def blade(x, y):
        if 18 <= y <= 58 and abs(x) <= 2.4 or math.hypot(x, y - 58) <= 2.4:
            return core if abs(x) <= 0.9 and y <= 58.5 else glow
        return None
    return [
        rect(-2.1, 2.1, 0, 17, H("#C9CFD6")), *[rect(-2.3, 2.3, y, y + 1.6, H("#22252B")) for y in (2.5, 6, 9.5)],
        circ(1.8, 13, 0.9, H("#FF3B3B")), rect(-2.6, 2.6, 15.5, 18, H("#8A939E")),
        fn(blade),
    ]


def alien_dagger():
    green, green_d, purple = H("#7CFFB2"), H("#22A866"), H("#3B1F4A")

    def blade(x, y):
        if not 20 <= y <= 57:
            return None
        c = 1.6 * math.sin((y - 20) / 3.1)
        w = 3.6 * max(0.0, 1 - (y - 20) / 37) ** 0.65
        if abs(x - c) > w:
            return None
        return WHITE if abs(x - c) < 0.5 and y < 50 else (green if x - c < w * 0.35 else green_d)
    return [
        rect(-1.6, 1.6, 0, 18, purple), *[circ(0, y, 1.6, H("#55F0A0")) for y in (4, 9, 14)],
        poly([(-8, 24), (-1, 17.5), (1, 17.5), (8, 24), (5.5, 20.5), (0, 19.5), (-5.5, 20.5)], H("#5B2A6E")),
        fn(blade), circ(0, 19.5, 1.8, H("#FF3DF2")), circ(-0.5, 20, 0.6, WHITE),
    ]


def glitch_sword():
    cyan, mag, blade_c = H("#3DF5FF"), H("#FF3DCB"), H("#E8FBFF")

    def blade(x, y):
        shift = 1.6 if 33 <= y <= 35 else (-1.4 if 44 <= y <= 45.5 else 0)
        x -= shift
        inside = (-2.6 <= x <= 2.6 and 16 <= y <= 54) or poly([(-2.6, 54), (2.6, 54), (0, 59)], 1)(x, y)
        if inside:
            return H("#9AD7FF") if x > 1.2 else blade_c
        if (-3.8 <= x < -2.6 and 17 <= y <= 53) or poly([(-3.8, 53), (-2.6, 53), (-1, 57.5)], 1)(x, y):
            return mag
        if 2.6 < x <= 3.8 and 17 <= y <= 53:
            return cyan
        return None
    return [
        rect(-1.6, 1.6, 2, 13, H("#6A3BBF")), circ(0, 2, 2.6, cyan),
        rect(-8.5, 8.5, 12.5, 16, cyan), rect(-8.5, -6.5, 11, 17.5, mag), rect(6.5, 8.5, 11, 17.5, mag),
        fn(blade),
    ]


def railgun():
    gun, core, copper = H("#3C4450"), H("#3DF5FF"), H("#E08A3C")
    return [
        poly([(-4, 0), (4, 0), (4, 9), (-4, 12)], H("#2A2F38")), poly([(2, 12), (6, 12), (10, 3), (7, 2)], H("#2A2F38")),
        rect(-4.5, 4.5, 9, 31, gun), rect(-4.5, 4.5, 20, 21.5, core), circ(2.5, 14, 1, core),
        rect(-3.8, -1.6, 30, 59, STEEL), rect(1.6, 3.8, 30, 59, STEEL),
        rect(-1.0, 1.0, 30, 57, core), rect(-0.35, 0.35, 31, 56, WHITE),
        *[rect(-5, 5, y, y + 1.6, copper) for y in (34, 40, 46, 52)],
    ]


# ------------------------------------------------------------------ roster
# hp/atk/def/spd are 1..10 bars; the battle engine reads them, so they ARE the balance sheet.
ROSTER = [
    dict(id="viking-axe", name="Viking Axe", era="VIKING", draw=viking_axe, glow="#FFB547", hp=7, atk=7, df=5, spd=4,
         power="BERSERK", desc="Below 40% HP every hit does double damage"),
    dict(id="war-mallet", name="War Mallet", era="MEDIEVAL", draw=war_mallet, glow="#FFD166", hp=9, atk=9, df=6, spd=2,
         power="QUAKE", desc="Every 3rd hit sends a shockwave that stuns for 1 s"),
    dict(id="katana", name="Katana", era="SAMURAI", draw=katana, glow="#F4F1EA", hp=5, atk=7, df=3, spd=9,
         power="CRITICAL", desc="30% of hits are critical: x2.5 damage"),
    dict(id="morning-star", name="Morning Star", era="MEDIEVAL", draw=morning_star, glow="#E63946", hp=7, atk=6, df=7, spd=5,
         power="BLEED", desc="Every hit makes it bleed: damage over 3 s, stacks"),
    dict(id="trident", name="Trident", era="ANCIENT", draw=trident, glow="#2EE6D6", hp=6, atk=5, df=5, spd=7,
         power="TRIPLE STAB", desc="Each hit strikes three times"),
    dict(id="reaper-scythe", name="Reaper Scythe", era="MYTH", draw=reaper_scythe, glow="#B48CFF", hp=6, atk=7, df=4, spd=6,
         power="SOUL DRAIN", desc="Heals half of the damage it deals"),
    dict(id="chainsaw", name="Chainsaw", era="MODERN", draw=chainsaw, glow="#FF7A1A", hp=7, atk=4, df=6, spd=5,
         power="GRIND", desc="Latches on and keeps sawing for 0.6 s per hit"),
    dict(id="flintlock", name="Flintlock", era="PIRATE", draw=flintlock, glow="#C8901E", hp=5, atk=4, df=4, spd=6,
         power="MUSKET SHOT", desc="Fires a lead ball every 2 s from range"),
    dict(id="frost-spear", name="Frost Spear", era="NORSE MYTH", draw=frost_spear, glow="#8FE8FF", hp=6, atk=5, df=5, spd=7,
         power="FREEZE", desc="Hits freeze it solid for 1.2 s (+25% damage taken)"),
    dict(id="thunder-hammer", name="Thunder Hammer", era="MYTH", draw=thunder_hammer, glow="#7DF9FF", hp=8, atk=7, df=6, spd=3,
         power="STORM", desc="Calls a lightning strike on the enemy every 4 s"),
    dict(id="plasma-saber", name="Plasma Saber", era="FUTURE", draw=plasma_saber, glow="#FF4D2E", hp=5, atk=6, df=5, spd=8,
         power="BURN + DEFLECT", desc="Hits set it on fire; reflects bullets and beams"),
    dict(id="alien-dagger", name="Alien Dagger", era="ALIEN", draw=alien_dagger, glow="#7CFFB2", hp=4, atk=6, df=3, spd=10,
         power="PHASE", desc="Dodges 30% of hits, then blinks behind and stabs"),
    dict(id="glitch-sword", name="Glitch Sword", era="8-BIT", draw=glitch_sword, glow="#3DF5FF", hp=6, atk=6, df=5, spd=6,
         power="GLITCH", desc="Low on HP it splits into 3 copies for 5 s"),
    dict(id="railgun", name="Railgun", era="FUTURE", draw=railgun, glow="#3DF5FF", hp=5, atk=3, df=4, spd=5,
         power="RAIL BEAM", desc="Charges 2 s, then a piercing beam: 34 damage"),
]


# ------------------------------------------------------------------ raster
def raster(prims) -> np.ndarray:
    img = np.zeros((G, G, 4), dtype=np.uint8)
    up = np.array([1.0, -1.0]) / math.sqrt(2)
    right = np.array([1.0, 1.0]) / math.sqrt(2)
    scale = L / (G * math.sqrt(2))
    for py in range(G):
        for px in range(G):
            rel = (np.array([px + 0.5, py + 0.5]) - G / 2) * scale
            ly = L / 2 + rel @ up
            lx = rel @ right
            col = None
            for p in prims:
                c = p(lx, ly)
                if c is not None and c != 1:
                    col = c
            if col is not None:
                img[py, px] = (*col, 255)
    a = img[..., 3] > 0
    out = img.astype(np.int16)
    for py in range(G):
        for px in range(G):
            if not a[py, px]:
                continue
            tl = py == 0 or px == 0 or not a[py - 1, px] or not a[py, px - 1]
            br = py == G - 1 or px == G - 1 or not a[py + 1, px] or not a[py, px + 1]
            if tl and not br:
                out[py, px, :3] = np.minimum(255, out[py, px, :3] * 1.22 + 18)
            elif br and not tl:
                out[py, px, :3] = out[py, px, :3] * 0.68
    out = out.clip(0, 255).astype(np.uint8)
    for py in range(G):
        for px in range(G):
            if a[py, px]:
                continue
            near = any(0 <= py + dy < G and 0 <= px + dx < G and a[py + dy, px + dx] for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if near:
                out[py, px] = (*OUTLINE, 255)
    return out


def sprites() -> dict[str, Image.Image]:
    d = PUBLIC / "weapons"
    d.mkdir(parents=True, exist_ok=True)
    res = {}
    for w in ROSTER:
        im = Image.fromarray(raster(w["draw"]()))
        im.save(d / f"{w['id']}.png")
        res[w["id"]] = im
    return res


def roster_json() -> list[dict]:
    return [{k: v for k, v in w.items() if k != "draw"} for w in ROSTER]


# ------------------------------------------------------------------ preview sheet
def sheet(ims: dict[str, Image.Image], path: Path):
    cols, cw, ch = 4, 470, 600
    rows = math.ceil(len(ROSTER) / cols)
    W_, H_ = cols * cw + 40, rows * ch + 200
    im = Image.new("RGB", (W_, H_), (12, 10, 20))
    dr = ImageDraw.Draw(im)
    fdir = Path("C:/Windows/Fonts")
    big = ImageFont.truetype(str(fdir / "impact.ttf"), 84)
    name_f = ImageFont.truetype(str(fdir / "impact.ttf"), 46)
    small = ImageFont.truetype(str(fdir / "consolab.ttf"), 22)
    pw = ImageFont.truetype(str(fdir / "consolab.ttf"), 28)
    dr.text((40, 40), "WEAPON WARS - THE ROSTER", font=big, fill=(244, 241, 234))
    dr.text((44, 140), f"{len(ROSTER)} fighters  |  pixel sprites as they appear in the videos (48x48, scaled up)", font=small, fill=(160, 160, 180))
    for i, w in enumerate(ROSTER):
        x0, y0 = 20 + (i % cols) * cw, 200 + (i // cols) * ch
        dr.rounded_rectangle((x0 + 10, y0 + 10, x0 + cw - 10, y0 + ch - 10), 24, fill=(24, 20, 36), outline=H(w["glow"]), width=3)
        sp = ims[w["id"]].resize((288, 288), Image.NEAREST)
        glow = Image.new("RGBA", (288, 288), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gc = H(w["glow"])
        for r in range(130, 40, -10):
            gd.ellipse((144 - r, 144 - r, 144 + r, 144 + r), fill=(*gc, int(10 + (130 - r) * 0.25)))
        im.paste(glow, (x0 + (cw - 288) // 2, y0 + 24), glow)
        im.paste(sp, (x0 + (cw - 288) // 2, y0 + 24), sp)
        dr.text((x0 + 34, y0 + 318), w["name"].upper(), font=name_f, fill=(244, 241, 234))
        dr.text((x0 + cw - 34, y0 + 334), w["era"], font=small, fill=H(w["glow"]), anchor="ra")
        dr.text((x0 + 34, y0 + 378), w["power"], font=pw, fill=H(w["glow"]))
        words, line, ly = w["desc"].split(), "", y0 + 414
        for wd in words:
            if dr.textlength(line + " " + wd, font=small) > cw - 70:
                dr.text((x0 + 34, ly), line.strip(), font=small, fill=(214, 214, 224))
                line, ly = "", ly + 26
            line += " " + wd
        dr.text((x0 + 34, ly), line.strip(), font=small, fill=(214, 214, 224))
        for k, (lab, key) in enumerate((("HP", "hp"), ("ATK", "atk"), ("DEF", "df"), ("SPD", "spd"))):
            by = y0 + 480 + k * 24
            dr.text((x0 + 34, by - 2), lab, font=small, fill=(150, 150, 170))
            for s in range(10):
                c = H(w["glow"]) if s < w[key] else (52, 48, 66)
                dr.rectangle((x0 + 100 + s * 32, by, x0 + 126 + s * 32, by + 16), fill=c)
    im.save(path)
    print(f"sheet -> {path}")


if __name__ == "__main__":
    ims = sprites()
    import json
    (PUBLIC / "weapons" / "roster.json").write_text(json.dumps(roster_json(), indent=1), encoding="utf-8")
    OUT.mkdir(exist_ok=True)
    sheet(ims, OUT / "weapon-roster.png")
