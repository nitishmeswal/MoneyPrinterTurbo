"""Turns a SPARE episode script into a finished film, in the zine-collage look described in spare/DESIGN.md.

  python spare/engine/render.py e01            full render -> spare/out/spare-e01.mp4
  python spare/engine/render.py e01 0 60       only seconds 0..60 (preview)
  python spare/engine/render.py e01 sheet      contact sheet of one frame per shot (no video)
  python spare/engine/render.py e01 frame 12.5 one frame as a jpg
"""

from __future__ import annotations

import hashlib
import math
import os
import pickle
import random
import subprocess
import sys
import textwrap

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import script as S  # noqa: E402
import sound  # noqa: E402
import sprites  # noqa: E402
from cast import CAST  # noqa: E402

W, H, FPS = 1920, 1080, 24
ROOT = S.ROOT
RAW = sound.RAW
ART = os.path.join(RAW, "art", "final")
RISO = os.path.join(RAW, "art", "riso")
OUT = os.path.join(ROOT, "out")
os.makedirs(RISO, exist_ok=True)
FD = r"C:\Windows\Fonts"
F_HEAVY = os.path.join(FD, "ariblk.ttf")        # "jan 2025" weight
F_SLAM = os.path.join(FD, "impact.ttf")
F_SERIF = os.path.join(FD, "georgia.ttf") if os.path.exists(os.path.join(FD, "georgia.ttf")) else os.path.join(FD, "georgiab.ttf")
F_LABEL = os.path.join(FD, "courbd.ttf")        # label-maker tape
F_CAP = os.path.join(FD, "seguibl.ttf")

PAPER = (244, 239, 228)
INK = (20, 20, 20)
RED = (240, 50, 60)
YEL = (255, 210, 60)
PINK = (255, 110, 180)
BLUE = (40, 80, 210)
GREEN = (50, 180, 90)
GROUND = 0.955
STICKERS = ["sun", "kidney", "heart", "stool", "frog", "wine", "knife", "pills", "cherry", "star", "scissors", "lipstick"]
_fonts = {}


def font(path, size):
    k = (path, size)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(path, size)
    return _fonts[k]


def _rng(*key):
    return random.Random(int(hashlib.sha1("|".join(map(str, key)).encode()).hexdigest()[:12], 16))


# ------------------------------------------------------------------ timeline
def build(ep):
    sc = S.parse(ep)
    t = 0.0
    shots, cues, music = [], [], []
    st = dict(bg=None, cast=[], mood=None, mood_t=0.0, n=0, new=True, cam=("wide",), red=False, last=None, lastcam=None)

    def set_mood(m):
        if m == st["mood"]:
            return
        if st["mood"]:
            music.append((st["mood"], st["mood_t"], t))
        st["mood"], st["mood_t"] = m, t

    def stage(d, speaker=None, pose="neutral", mouth=None, text=None, cam=None):
        cam = cam or st["cam"]
        shots.append(dict(kind="stage", t0=t, t1=t + d, bg=st["bg"], cast=[dict(c) for c in st["cast"]], cam=cam,
                          speaker=speaker, pose=pose, mouth=mouth, text=text, red=st["red"], snap=cam != st["lastcam"]))
        st["lastcam"] = cam

    def settle():
        if st["new"]:
            st["cam"] = ("wide",) if len(st["cast"]) != 1 else ("med", st["cast"][0]["name"])
            st["new"] = False

    evs = sc["events"]
    for i, e in enumerate(evs):
        k = e["k"]
        if k == "scene":
            st["bg"], st["cast"], st["n"], st["new"], st["red"] = e["bg"], [], 0, True, False
            st["est"] = True
            st["lastcam"] = None
            if e["mood"] != "=":
                set_mood(None if e["mood"] == "-" else e["mood"])
        elif k == "cast":
            st["cast"], st["new"] = e["who"], True
        elif k == "enter":
            st["cast"] = [c for c in st["cast"] if c["name"] != e["who"]["name"]] + [e["who"]]
            st["new"] = True
            cues.append(("sfx", "snip", t))
        elif k == "exit":
            st["cast"] = [c for c in st["cast"] if c["name"] != e["name"]]
            st["new"] = True
        elif k == "red":
            st["red"] = True
            cues.append(("sfx", "heartbeat", t))
        elif k == "music":
            set_mood(None if e["mood"] == "-" else e["mood"])
        elif k == "sfx":
            cues.append(("sfx", e["name"], t))
            hold = {"honk": 0.5, "ring": 1.0, "thud": 0.35, "splash": 0.5, "drip": 0.5, "buzz": 0.35, "ding": 0.4,
                    "applause": 0.9, "flatline": 1.2, "scratch": 0.4, "zap": 0.3, "slam": 0.4}.get(e["name"])
            if hold and st["bg"] and st["cast"]:
                settle()
                stage(hold)
                t += hold
        elif k == "beat":
            settle()
            stage(e["d"])
            t += e["d"]
        elif k == "say":
            v = S.voice_of(sc, e["who"])
            names = [c["name"] for c in st["cast"]]
            if st.get("est") and names:
                st["est"] = False
                stage(0.4, cam=("wide",) if len(names) != 1 else ("med", names[0]))
                t += 0.4
            off = e["who"] not in names
            x = sound.tts(S.spoken(e["text"]), dict(v, fx="phone") if off and v.get("fx") != "jar" else v)
            d = len(x) / sound.SR
            words = len(e["text"].split())
            nxt = evs[i + 1]["k"] if i + 1 < len(evs) else "end"
            gap = 0.12 if nxt == "say" else 0.3
            if off:
                if st["new"]:
                    st["cam"] = ("med", names[0]) if names else ("wide",)
            elif len(names) == 1:
                st["cam"] = ("med", e["who"]) if st["new"] or st["n"] % 3 == 0 else ("mcu", e["who"])
            elif st["new"] or st["n"] % 7 == 6:
                st["cam"] = ("wide",)
            elif words <= 4:
                other = min((c for c in st["cast"] if c["name"] != e["who"]),
                            key=lambda c: abs(c["x"] - next(q["x"] for q in st["cast"] if q["name"] == e["who"])))
                st["cam"] = ("two", e["who"], other["name"])
            else:
                st["cam"] = ("mcu", e["who"])
            st["new"] = False
            st["n"] += 1
            pan = 0.0
            if not off:
                pan = (next(c["x"] for c in st["cast"] if c["name"] == e["who"]) - 0.5) * 0.5
                st["last"] = e["who"]
            cues.append(("say", x, t, pan))
            stage(d + gap, None if off else e["who"], e["pose"], sound.mouth(x, FPS), e["text"])
            t += d + gap
        elif k in ("ins", "memory"):
            cues.append(("sfx", "whoosh" if k == "memory" else "snip", t))
            shots.append(dict(kind=k, t0=t, t1=t + e["d"], key=e["key"], cap=e.get("cap"), red=st["red"] and k == "ins"))
            t += e["d"]
            st["new"] = True
            st["lastcam"] = None
        elif k == "zine":
            cues.append(("sfx", "slam", t))
            shots.append(dict(kind="zine", t0=t, t1=t + e["d"], big=e["big"], small=e["small"], bg=st["bg"],
                              cast=[dict(c) for c in st["cast"]], who=st["last"] or (st["cast"][0]["name"] if st["cast"] else None)))
            t += e["d"]
            st["new"] = True
            st["lastcam"] = None
        elif k == "parts":
            cues.append(("sfx", "tape", t))
            shots.append(dict(kind="parts", t0=t, t1=t + e["d"], rows=e["rows"]))
            t += e["d"]
            st["new"] = True
            st["lastcam"] = None
        elif k == "screen":
            cues.append(("sfx", "pop", t))
            shots.append(dict(kind="parts", t0=t, t1=t + e["d"], rows=e["rows"]))
            t += e["d"]
            st["new"] = True
        elif k == "card":
            shots.append(dict(kind="card", t0=t, t1=t + e["d"], text=e["text"]))
            t += e["d"]
        elif k == "title":
            set_mood("theme")
            cues.append(("sfx", "slam", t + 0.1))
            shots.append(dict(kind="title", t0=t, t1=t + e["d"], title=sc["title"], num=sc["num"]))
            t += e["d"]
            set_mood(None)
        elif k == "end":
            set_mood("theme")
            nxt_title = None
            p = S.ep_path(f"e{sc['num'] + 1:02d}")
            if os.path.exists(p):
                nxt_title = S.parse(f"e{sc['num'] + 1:02d}")["title"]
            shots.append(dict(kind="end", t0=t, t1=t + e["d"], num=sc["num"], next=nxt_title))
            t += e["d"]
    set_mood(None)
    f = 0
    for s in shots:
        s["f0"] = f
        f = int(round(s["t1"] * FPS))
        s["f1"] = f
    return dict(ep=ep, shots=shots, cues=cues, music=music, dur=t, guests=sc["guests"])


# ------------------------------------------------------------------ print textures
_tex = {}


def paper_tex():
    """A warm paper multiplier, H x W x 3 float, with mottling and fibres."""
    if "paper" not in _tex:
        rng = np.random.default_rng(7)
        low = Image.fromarray((rng.uniform(0, 255, (H // 16, W // 16))).astype(np.uint8)).resize((W, H), Image.BICUBIC)
        low = np.asarray(low.filter(ImageFilter.GaussianBlur(18)), np.float32) / 255
        fib = Image.fromarray((rng.uniform(0, 255, (H, W // 3))).astype(np.uint8)).resize((W, H), Image.BILINEAR)
        fib = np.asarray(fib.filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255
        m = 0.95 + 0.035 * low + 0.02 * fib
        tint = np.array(PAPER, np.float32) / 255
        _tex["paper"] = np.clip(m[..., None] * (0.35 + 0.65 * tint), 0, 1.02)
    return _tex["paper"]


def grain(i):
    """Four boiling grain layers (int16, H x W) that change every two frames."""
    if "grain" not in _tex:
        rng = np.random.default_rng(3)
        layers = []
        for _ in range(4):
            g = rng.normal(0, 3.2, (H // 2, W // 2))
            specks = rng.random((H // 2, W // 2)) < 0.0005
            g[specks] -= 60
            layers.append(np.repeat(np.repeat(g, 2, axis=0), 2, axis=1).astype(np.int16))
        _tex["grain"] = layers
    return _tex["grain"][(i // 6) % 4]


def finish(im, f):
    """Every frame: printed grain that boils on twos."""
    a = np.asarray(im, np.int16) + grain(f)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def riso(im):
    """Risograph treatment: ink misregistration, a touch of saturation, printed onto warm paper."""
    im = ImageEnhance.Color(im).enhance(1.18)
    a = np.asarray(im, np.float32)
    r = np.roll(a[..., 0], (2, 3), axis=(0, 1))
    b = np.roll(a[..., 2], (-2, -3), axis=(0, 1))
    a = np.stack([r, a[..., 1], b], -1)
    pt = paper_tex()
    if a.shape[:2] != pt.shape[:2]:
        pt = np.asarray(Image.fromarray((pt * 200).astype(np.uint8)).resize((a.shape[1], a.shape[0])), np.float32) / 200
    a = a * pt
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def redmode(im):
    """One-ink panic (ref 3): red and black only."""
    return ImageOps.colorize(im.convert("L"), black=(16, 4, 8), white=(255, 232, 222), mid=(226, 30, 44),
                             blackpoint=12, whitepoint=246, midpoint=112)


def circles(variant):
    k = f"circles{variant}"
    if k not in _tex:
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        rng = _rng("circles", variant)
        cx, cy = W * (0.62 + 0.02 * variant), H * 0.42
        for r in (180, 300, 430, 610, 820):
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 245, 240, 150), width=3)
        for _ in range(3):
            r = rng.uniform(250, 900)
            a0 = rng.uniform(0, 360)
            d.arc([cx - r, cy - r, cx + r, cy + r], a0, a0 + rng.uniform(40, 120), fill=(255, 255, 255, 230), width=7)
        d.line([0, cy + 40 * variant, W, cy - 60], fill=(255, 245, 240, 90), width=2)
        _tex[k] = im
    return _tex[k]


# ------------------------------------------------------------------ art
_img = {}


def art(kind, key, treat=True):
    k = f"{kind}__{key}"
    ck = (k, treat)
    if ck in _img:
        return _img[ck]
    cache = os.path.join(RISO, k + ".png")
    src = os.path.join(ART, k + ".png")
    if treat and os.path.exists(cache) and os.path.exists(src) and os.path.getmtime(cache) >= os.path.getmtime(src):
        _img[ck] = Image.open(cache).convert("RGB")
        return _img[ck]
    if os.path.exists(src):
        im = Image.open(src).convert("RGB")
    else:
        hsh = int(hashlib.sha1(k.encode()).hexdigest(), 16)
        im = Image.new("RGB", (W, H), (120 + hsh % 100, 90 + (hsh >> 8) % 100, 100 + (hsh >> 16) % 100))
        d = ImageDraw.Draw(im)
        d.rectangle([0, int(H * 0.8), W, H], fill=(90, 70, 80))
        d.text((40, 30), k, font=font(F_HEAVY, 60), fill=(255, 255, 255))
    if im.size != (W, H):
        r = max(W / im.width, H / im.height)
        im = im.resize((math.ceil(im.width * r), math.ceil(im.height * r)), Image.LANCZOS)
        x, y = (im.width - W) // 2, (im.height - H) // 2
        im = im.crop((x, y, x + W, y + H))
    if treat:
        im = riso(im)
        if os.path.exists(src):
            im.save(cache)
    _img[ck] = im
    return im


def cutout_art(key, inner=False):
    """A sticker object (or the gold frame) cut off its white background; inner=True also opens the frame's middle."""
    ck = ("cut", key, inner)
    if ck in _img:
        return _img[ck]
    src = os.path.join(ART, f"stk__{key}.png")
    if not os.path.exists(src):
        im = Image.new("RGBA", (300, 300), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        if inner:
            d.rectangle([10, 10, 290, 290], outline=(212, 168, 60, 255), width=40)
        else:
            d.ellipse([20, 20, 280, 280], fill=_rng(key).choice([RED, YEL, PINK, BLUE, GREEN]) + (255,), outline=INK + (255,), width=10)
        _img[ck] = im
        return im
    im = sprites.cutout(Image.open(src))
    a = np.array(im)
    if inner:
        h, w = a.shape[:2]
        white = (a[:, :, :3].min(axis=2) > 225) & (a[:, :, 3] > 0)
        lab = sprites._label(white)
        k = lab[h // 2, w // 2]
        if k:
            a[:, :, 3] = np.where(lab == k, 0, a[:, :, 3])
    alpha = a[:, :, 3] > 30
    ys, xs = np.where(alpha)
    im = Image.fromarray(a).crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    _img[ck] = im
    return im


_stk = {}


def sticker(im, border, shadow=True, key=None):
    """White sticker border plus a hard offset shadow. Returns (image, pad)."""
    if key is not None and key in _stk:
        return _stk[key]
    b = max(3, int(border))
    pad = b * 2 + 12
    w, h = im.width + 2 * pad, im.height + 2 * pad
    a = Image.new("L", (w, h), 0)
    a.paste(im.getchannel("A"), (pad, pad))
    s = 3
    small = a.resize((max(1, w // s), max(1, h // s)), Image.BILINEAR).point(lambda p: 255 if p > 20 else 0)
    r = max(1, math.ceil(b / s))
    small = small.filter(ImageFilter.MaxFilter(2 * r + 1))
    bord = small.resize((w, h), Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.2)).point(lambda p: 255 if p > 110 else 0)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", (w, h), (20, 12, 16, 0))
        off = max(4, int(b * 0.9))
        sa = Image.new("L", (w, h), 0)
        sa.paste(bord.point(lambda p: int(p * 0.42)), (off, off))
        sh.putalpha(sa)
        out = Image.alpha_composite(out, sh)
    white = Image.new("RGBA", (w, h), (252, 250, 244, 0))
    white.putalpha(bord)
    out = Image.alpha_composite(out, white)
    out.alpha_composite(im, (pad, pad))
    res = (out, pad)
    if key is not None:
        if len(_stk) > 160:
            _stk.clear()
        _stk[key] = res
    return res


def char_info(name, guests):
    return CAST.get(name) or guests.get(name) or dict(h=0.6)


def char_sticker(name, pose, hh, flip, m, blink, ang):
    spr = sprites.get(name, pose)
    key = ("chr", name, pose, int(hh), flip, m, blink, ang)
    if key in _stk:
        return _stk[key]
    v = spr.scaled(hh, flip, m, blink)
    if name == "theo":                                   # the copy is a slightly worse print
        rgb = ImageEnhance.Color(v.convert("RGB")).enhance(0.72)
        rgb = ImageEnhance.Contrast(rgb).enhance(0.92)
        rgb.putalpha(v.getchannel("A"))
        v = rgb
    out, pad = sticker(v, max(4, hh / 75))
    if ang:
        out = out.rotate(ang, resample=Image.BICUBIC, center=(out.width / 2, out.height - pad))
    _stk[key] = (out, pad)
    return out, pad


# ------------------------------------------------------------------ camera
def layout(c, guests):
    info = char_info(c["name"], guests)
    hc = info.get("h", 0.6) * H
    x = c["x"] * W
    if "shelf" in info:
        top = info["shelf"] * H - hc
        kind = "shelf"
    elif "fly" in info:
        top = info["fly"] * H - hc / 2
        kind = "fly"
    else:
        top = GROUND * H - hc
        kind = "floor"
    return x, top, hc, kind


def cam_rect(cam, cast, guests):
    pos = {c["name"]: layout(c, guests) for c in cast}
    kind = cam[0]
    if kind == "wide" or cam[1] not in pos:
        return 0.0, 0.0, 1.0
    x, top, hc, where = pos[cam[1]]
    if kind == "two" and len(cam) > 2 and cam[2] in pos:
        x2, top2, hc2, _ = pos[cam[2]]
        z = max(1.15, min(1.6, W / (abs(x - x2) + 760)))
        vw, vh = W / z, H / z
        cx = (x + x2) / 2
        y0 = min(top, top2) - 0.1 * vh
    elif where != "floor":
        z = 2.3 if kind == "mcu" else 1.8
        vw, vh = W / z, H / z
        cx, y0 = x, top + hc / 2 - vh / 2
    elif kind == "med":
        z = 1.45
        vw, vh = W / z, H / z
        cx, y0 = x, top - 0.1 * vh
    else:
        z = max(1.9, min(2.5, 1.45 * H / hc * 0.62))
        vw, vh = W / z, H / z
        cx, y0 = x, top - 0.09 * vh
    x0 = min(max(0, cx - vw / 2), W - vw)
    y0 = min(max(0, y0), H - vh)
    return x0, y0, z


# ------------------------------------------------------------------ captions: label-maker tape
_capcache = {}


def caption(text):
    if text not in _capcache:
        if len(_capcache) > 30:
            _capcache.clear()
        f = font(F_LABEL, 44)
        lines = textwrap.wrap(text, 50)[:3]
        lh = 64
        im = Image.new("RGBA", (W, lh * len(lines) + 20), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        rng = _rng(text)
        for i, ln in enumerate(lines):
            tw = d.textlength(ln, font=f)
            x0 = W / 2 - tw / 2 - 18 + rng.uniform(-14, 14)
            y0 = 6 + i * lh
            d.rectangle([x0, y0, x0 + tw + 36, y0 + lh - 8], fill=(14, 14, 14, 235))
            d.text((x0 + 18, y0 + (lh - 8) / 2), ln, font=f, fill=(250, 248, 240), anchor="lm")
        _capcache[text] = im
    return _capcache[text]


def _blink(name, f):
    hsh = int(hashlib.sha1(name.encode()).hexdigest(), 16)
    return (f + hsh % 97) % (82 + hsh % 40) < 3


# ------------------------------------------------------------------ shots
class StageShot:
    def __init__(self, s, guests, captions=True):
        self.s, self.guests, self.captions = s, guests, captions
        x0, y0, z = cam_rect(s["cam"], s["cast"], guests)
        self.x0, self.y0, self.z = x0, y0, z
        bg = art("bg", s["bg"])
        if z > 1.001:
            bg = bg.crop((int(x0), int(y0), int(x0 + W / z), int(y0 + H / z))).resize((W, H), Image.LANCZOS)
            bg = bg.filter(ImageFilter.GaussianBlur(1.8 if z >= 1.8 else 0.9))
        else:
            bg = bg.copy()
        xs = [c["x"] for c in s["cast"]]
        self.chars = []
        d = ImageDraw.Draw(bg)
        for c in s["cast"]:
            x, top, hc, where = layout(c, guests)
            others = [q for q in xs if q != c["x"]]
            faces_left = (sum(others) / len(others) < c["x"]) if others else False
            base_left = sprites.meta().get(c["name"], {}).get("faces") == "left"
            flip = faces_left != base_left
            pose = s["pose"] if c["name"] == s["speaker"] else "neutral"
            sx, sy, hh = (x - x0) * z, (top - y0) * z, hc * z
            if sx < -hh or sx > W + hh:
                continue
            if where == "shelf":                         # a plank for the jar to sit on
                pw, pt = hh * 0.95, max(8, hh * 0.07)
                py = sy + hh - pt * 0.2
                d.rectangle([sx - pw / 2 + 6, py + 6, sx + pw / 2 + 6, py + pt + 6], fill=(30, 18, 20))
                d.rectangle([sx - pw / 2, py, sx + pw / 2, py + pt], fill=(214, 150, 70), outline=INK, width=max(2, int(pt / 5)))
            self.chars.append(dict(name=c["name"], pose=pose, sx=sx, sy=sy, hh=hh, flip=flip, fly=where == "fly"))
        self.base = bg
        self.chars.sort(key=lambda c: (c["name"] == s["speaker"], c["hh"]))

    def frame(self, f):
        s = self.s
        im = self.base.copy()
        i = f - s["f0"]
        for c in self.chars:
            m, dy, ang = -1, 0, 0
            if c["name"] == s["speaker"] and s["mouth"] and i < len(s["mouth"]):
                m = s["mouth"][i]
                dy = -int((0, 5, 11)[m] * self.z)
                ang = (0, -1, 2)[m] if c["name"] != "trey" else 0
            if c["fly"]:
                dy += int(math.sin(f / 9.0 + len(c["name"])) * 7 * self.z)
            img, pad = char_sticker(c["name"], c["pose"], c["hh"], c["flip"], m, _blink(c["name"], f), ang)
            im.paste(img, (int(c["sx"] - img.width / 2), int(c["sy"] + dy - pad)), img)
        if s.get("red"):
            im = redmode(im)
            ov = circles((f // 4) % 2)
            im.paste(ov, (0, 0), ov)
        if s.get("snap") and i < 4:                      # snap zoom on every cut
            zf = 1.0 + 0.05 * (4 - i) / 4
            vw, vh = W / zf, H / zf
            im = im.resize((W, H), Image.BILINEAR, box=((W - vw) / 2, (H - vh) / 2, (W + vw) / 2, (H + vh) / 2))
        if s["text"] and self.captions:
            cap = caption(s["text"])
            im.paste(cap, (0, H - cap.height - 40), cap)
        return im


class InsShot:
    def __init__(self, s):
        self.s = s
        self.im = art("ins", s["key"]).resize((int(W * 1.12), int(H * 1.12)), Image.LANCZOS)
        self.dir = 1 if int(hashlib.sha1(s["key"].encode()).hexdigest(), 16) % 2 else -1

    def frame(self, f):
        s = self.s
        u = (f - s["f0"]) / max(1, s["f1"] - s["f0"])
        zoom = 1.12 - 0.08 * u if self.dir > 0 else 1.04 + 0.08 * u
        vw, vh = W / zoom * 1.12, H / zoom * 1.12
        cx = self.im.width / 2 + self.dir * (u - 0.5) * 70
        cy = self.im.height / 2
        im = self.im.resize((W, H), Image.BILINEAR, box=(cx - vw / 2, cy - vh / 2, cx + vw / 2, cy + vh / 2))
        return redmode(im) if s.get("red") else im


class MemoryShot:
    """A borrowed memory: the painting inside an ornate gold frame, held over a glittering market stall (ref 1)."""

    def __init__(self, s):
        self.s = s
        rng = _rng("mem", s["key"])
        stall = art("ins", "stall_gold")
        self.stall = ImageEnhance.Color(stall).enhance(1.25).resize((int(W * 1.15), int(H * 1.15)), Image.LANCZOS)
        frame = cutout_art("frame_gold", inner=True)
        fh = int(H * 0.86)
        fw = int(frame.width * fh / frame.height)
        if fw > W * 0.8:
            fw = int(W * 0.8)
            fh = int(frame.height * fw / frame.width)
        frame = frame.resize((fw, fh), Image.LANCZOS)
        a = np.asarray(frame)[:, :, 3]
        h, w = a.shape
        holes = a < 40
        cy, cx = h // 2, w // 2
        col = holes[:, cx]
        row = holes[cy, :]
        top = cy - np.argmin(col[:cy][::-1]) if not col[:cy].all() else int(h * 0.15)
        bot = cy + np.argmin(col[cy:]) if not col[cy:].all() else int(h * 0.85)
        lef = cx - np.argmin(row[:cx][::-1]) if not row[:cx].all() else int(w * 0.15)
        rig = cx + np.argmin(row[cx:]) if not row[cx:].all() else int(w * 0.85)
        mem = art("ins", s["key"])
        bw, bh = max(10, rig - lef + 16), max(10, bot - top + 16)
        r = max(bw / mem.width, bh / mem.height)
        mem = mem.resize((math.ceil(mem.width * r), math.ceil(mem.height * r)), Image.LANCZOS)
        mx, my = (mem.width - bw) // 2, (mem.height - bh) // 2
        mem = mem.crop((mx, my, mx + bw, my + bh))
        group = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        group.paste(mem, (lef - 8, top - 8))
        group.alpha_composite(frame)
        group, _ = sticker(group, 6, shadow=True)
        self.group = group.rotate(rng.uniform(-4, -1.5), resample=Image.BICUBIC, expand=True)
        cap = s.get("cap") or "NOT YOUR MEMORY"
        f = font(F_HEAVY, 46)
        tw = int(ImageDraw.Draw(Image.new("L", (1, 1))).textlength(cap, font=f))
        lab = Image.new("RGBA", (tw + 50, 84), RED + (255,))
        ImageDraw.Draw(lab).text((25, 42), cap, font=f, fill=(255, 255, 255), anchor="lm")
        lab, _ = sticker(lab, 7)
        self.label = lab.rotate(rng.uniform(4, 8), resample=Image.BICUBIC, expand=True)

    def frame(self, f):
        s = self.s
        i = f - s["f0"]
        u = i / max(1, s["f1"] - s["f0"])
        sx = int(-u * 90)
        im = self.stall.crop((40 - sx, 50, 40 - sx + W, 50 + H))
        z = 0.94 + 0.08 * u
        g = self.group.resize((int(self.group.width * z), int(self.group.height * z)), Image.BILINEAR)
        im.paste(g, (W // 2 - g.width // 2, H // 2 - g.height // 2), g)
        if i >= 5:
            lab = self.label
            im.paste(lab, (int(W / 2 + g.width * 0.18), int(H / 2 + g.height * 0.3)), lab)
        return im


def halftone(L, period=7, angle=45):
    """Greyscale PIL image -> black/white halftone dots, as an RGB image on paper."""
    a = np.asarray(L, np.float32) / 255
    h, w = a.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    th = math.radians(angle)
    u = (xx * math.cos(th) + yy * math.sin(th)) * (2 * math.pi / period)
    v = (-xx * math.sin(th) + yy * math.cos(th)) * (2 * math.pi / period)
    screen = 0.5 + 0.25 * (np.cos(u) + np.cos(v))
    ink = a < screen
    out = np.where(ink[..., None], np.array([22, 20, 22], np.uint8), np.array([238, 236, 230], np.uint8))
    return Image.fromarray(out.astype(np.uint8))


def cracks(d, rng, cx, cy, n=8, length=260):
    for _ in range(n):
        ang = rng.uniform(0, 2 * math.pi)
        x, y = cx, cy
        pts = [(x, y)]
        for _ in range(rng.randint(4, 8)):
            ang += rng.uniform(-0.5, 0.5)
            step = rng.uniform(length * 0.1, length * 0.25)
            x, y = x + math.cos(ang) * step, y + math.sin(ang) * step
            pts.append((x, y))
        d.line(pts, fill=INK, width=rng.choice([2, 3, 4]))


class ZineShot:
    """Poppy's zine slam (ref 4): photocopied halftone panels, huge lowercase type, cracks, three colour stickers."""

    def __init__(self, s, guests):
        self.s = s
        rng = _rng("zine", s["big"])
        page = Image.new("RGB", (W, H), (236, 234, 228))
        page = Image.fromarray((np.asarray(page, np.float32) * paper_tex()).clip(0, 255).astype(np.uint8))
        d = ImageDraw.Draw(page)
        src = None
        if s.get("bg") and s.get("cast") and s.get("who") in [c["name"] for c in s["cast"]]:
            fake = dict(kind="stage", t0=0, t1=1, f0=0, f1=1, bg=s["bg"], cast=s["cast"], cam=("mcu", s["who"]),
                        speaker=None, pose="neutral", mouth=None, text=None, red=False, snap=False)
            src = StageShot(fake, guests, captions=False).frame(0)
        elif s.get("bg"):
            src = art("bg", s["bg"])
        if src is None:
            src = art("ins", "stall_gold")
        L = ImageOps.autocontrast(src.convert("L"), cutoff=2)
        L = ImageEnhance.Contrast(L).enhance(1.5)
        panels = [((90, 70, 900, 560), (0.28, 0.08, 0.72, 0.62)),
                  ((1010, 120, 1830, 470), (0.33, 0.12, 0.67, 0.36)),
                  ((640, 610, 1400, 1010), (0.0, 0.3, 1.0, 1.0))]
        rng.shuffle(panels)
        for (x0, y0, x1, y1), (u0, v0, u1, v1) in panels:
            crop = L.crop((int(u0 * W), int(v0 * H), int(u1 * W), int(v1 * H)))
            pw, ph = x1 - x0, y1 - y0
            r = max(pw / crop.width, ph / crop.height)
            crop = crop.resize((math.ceil(crop.width * r), math.ceil(crop.height * r)), Image.LANCZOS)
            crop = crop.crop((0, 0, pw, ph))
            ht = halftone(crop, period=rng.choice([6, 7, 9]))
            jx, jy = rng.randint(-20, 20), rng.randint(-14, 14)
            d.rectangle([x0 + jx + 8, y0 + jy + 8, x1 + jx + 8, y1 + jy + 8], fill=(60, 58, 60))
            page.paste(ht, (x0 + jx, y0 + jy))
            d.rectangle([x0 + jx, y0 + jy, x1 + jx, y1 + jy], outline=INK, width=4)
        for _ in range(2):
            cracks(d, rng, rng.uniform(300, W - 300), rng.uniform(200, H - 200), n=rng.randint(6, 10), length=rng.uniform(180, 340))
        words = s["big"].lower()
        fsize = 190 if len(words) < 14 else 150 if len(words) < 24 else 118
        f = font(F_HEAVY, fsize)
        lines = textwrap.wrap(words, 14 if fsize >= 150 else 18)[:3]
        y = H * 0.5 - len(lines) * fsize * 0.55
        self.type = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        page_d, d = d, ImageDraw.Draw(self.type)
        for ln in lines:
            x = rng.uniform(120, W - 120 - d.textlength(ln, font=f))
            x = max(60, min(x, W - 60 - d.textlength(ln, font=f)))
            d.text((x + 7, y + 7), ln, font=f, fill=(250, 248, 242, 255))
            d.text((x, y), ln, font=f, fill=INK + (255,))
            y += fsize * 1.02
        d = page_d
        if s.get("small"):
            fs = font(F_SERIF, 26)
            for k, (px, py) in enumerate([(rng.uniform(1300, 1500), rng.uniform(560, 700)), (rng.uniform(80, 260), rng.uniform(820, 960))]):
                for j, ln in enumerate(textwrap.wrap(s["small"], 30)[:4]):
                    d.text((px, py + j * 32), ln, font=fs, fill=INK)
        self.base = page
        self.stk = []
        picks = rng.sample(STICKERS, 3)
        for k, name in enumerate(picks):
            obj = cutout_art(name)
            sz = rng.uniform(220, 320)
            r = sz / max(obj.width, obj.height)
            obj = obj.resize((max(1, int(obj.width * r)), max(1, int(obj.height * r))), Image.LANCZOS)
            obj, pad = sticker(obj, 8)
            obj = obj.rotate(rng.uniform(-18, 18), resample=Image.BICUBIC, expand=True)
            spots = [(rng.uniform(1500, 1680), rng.uniform(20, 110)), (rng.uniform(20, 160), rng.uniform(720, 800)),
                     (rng.uniform(1560, 1700), rng.uniform(740, 800))]
            self.stk.append((obj, spots[k], 3 + k * 4))

    def frame(self, f):
        s = self.s
        i = f - s["f0"]
        im = self.base.copy()
        for obj, (x, y), when in self.stk:
            if i >= when:
                sc = 1.0 + max(0, 0.25 * (when + 3 - i) / 3)
                o = obj if sc == 1.0 else obj.resize((int(obj.width * sc), int(obj.height * sc)), Image.BILINEAR)
                im.paste(o, (int(x - o.width / 2 + obj.width / 2), int(y - o.height / 2 + obj.height / 2)), o)
        im.paste(self.type, (0, 0), self.type)
        jit = (i // 2) % 2
        if jit:
            im = im.transform((W, H), Image.AFFINE, (1, 0, -2, 0, 1, 1), resample=Image.NEAREST, fillcolor=(236, 234, 228))
        return im


class PartsShot:
    """The parts list (ref 2): a scrapbook checklist of what Theo has left."""

    def __init__(self, s):
        self.s = s
        rows = s["rows"]
        rng = _rng("parts", *rows)
        page = Image.new("RGB", (W, H), (250, 248, 242))
        page = Image.fromarray((np.asarray(page, np.float32) * paper_tex()).clip(0, 255).astype(np.uint8))
        d = ImageDraw.Draw(page)
        for x in range(0, W, 48):
            d.line([x, 0, x, H], fill=(205, 214, 228), width=1)
        for y in range(0, H, 48):
            d.line([0, y, W, y], fill=(205, 214, 228), width=1)
        d.line([200, 0, 200, H], fill=(236, 130, 140), width=3)
        head = rows[0]
        fh = font(F_HEAVY, 92)
        d.text((260, 70), head.lower(), font=fh, fill=INK)
        tw = d.textlength(head.lower(), font=fh)
        tape = Image.new("RGBA", (260, 60), RED + (230,))
        ImageDraw.Draw(tape).text((130, 30), "parts left", font=font(F_HEAVY, 34), fill=(255, 255, 255), anchor="mm")
        tape = tape.rotate(-6, resample=Image.BICUBIC, expand=True)
        page.paste(tape, (int(min(W - 320, 280 + tw)), 70), tape)
        self.page = page
        self.rows = []
        y = 250
        for r in rows[1:7]:
            name, _, val = r.partition(":")
            name, val = name.strip(), val.strip()
            v = val.lower()
            bad = v in ("no", "none", "gone", "0") or v.startswith("0 ") or "of" in v and v.split()[0] != v.split()[-1]
            self.rows.append((name, val, bad, y))
            y += 118
        obj = cutout_art(rng.choice(["kidney", "heart", "pills"]))
        rr = 340 / max(obj.width, obj.height)
        obj = obj.resize((int(obj.width * rr), int(obj.height * rr)), Image.LANCZOS)
        obj, _ = sticker(obj, 9)
        self.obj = obj.rotate(rng.uniform(-14, 14), resample=Image.BICUBIC, expand=True)

    def frame(self, f):
        s = self.s
        i = f - s["f0"]
        im = self.page.copy()
        d = ImageDraw.Draw(im)
        fl = font(F_LABEL, 58)
        for k, (name, val, bad, y) in enumerate(self.rows):
            if i < 3 + k * 4:
                break
            d.rectangle([260, y, 320, y + 60], outline=INK, width=5)
            if bad:
                d.line([262, y + 2, 318, y + 58], fill=RED, width=9)
                d.line([318, y + 2, 262, y + 58], fill=RED, width=9)
            else:
                d.line([268, y + 32, 286, y + 52, 318, y + 6], fill=GREEN, width=9)
            d.text((360, y + 30), name, font=fl, fill=INK, anchor="lm")
            d.text((1100, y + 30), val, font=fl, fill=RED if bad else INK, anchor="lm")
        if i > 6:
            im.paste(self.obj, (W - self.obj.width - 120, H - self.obj.height - 90), self.obj)
        return im


class TitleShot:
    """The calendar scrapbook page (ref 2)."""

    CAST_ORDER = ["theo", "julian", "trey", "poppy", "celeste", "halloway", "barry", "nadia"]

    def __init__(self, s):
        self.s = s
        rng = _rng("title", s["num"])
        page = Image.new("RGB", (W, H), (250, 249, 245))
        page = Image.fromarray((np.asarray(page, np.float32) * paper_tex()).clip(0, 255).astype(np.uint8))
        d = ImageDraw.Draw(page)
        gx0, gx1, gy0, gy1 = 70, W - 70, 300, H - 60
        cw, ch = (gx1 - gx0) / 7, (gy1 - gy0) / 4
        for k, day in enumerate(["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"]):
            d.text((gx0 + k * cw + cw / 2, gy0 - 26), day, font=font(F_HEAVY, 30), fill=INK, anchor="mm")
        for r in range(5):
            d.line([gx0, gy0 + r * ch, gx1, gy0 + r * ch], fill=INK, width=4)
        for c in range(8):
            d.line([gx0 + c * cw, gy0, gx0 + c * cw, gy1], fill=INK, width=4)
        fn = font(F_HEAVY, 26)
        n = 1
        for r in range(4):
            for c in range(7):
                d.text((gx0 + c * cw + 12, gy0 + r * ch + 8), str(n), font=fn, fill=INK)
                n += 1
        d.text((gx0, 40), f"{s['num']:02d}", font=font(F_HEAVY, 170), fill=INK)
        d.text((gx1, 150), "spare", font=font(F_HEAVY, 250), fill=INK, anchor="rm")
        self.page = page
        self.items = []
        cells = [(r, c) for r in range(4) for c in range(7)]
        rng.shuffle(cells)
        names = [n for n in self.CAST_ORDER if os.path.exists(os.path.join(sprites.SPR, f"{n}__neutral.png"))]
        rng.shuffle(names)
        when = 4
        for k, (r, c) in enumerate(cells[:16]):
            cx, cy = gx0 + c * cw + cw / 2, gy0 + r * ch + ch / 2
            if k < min(6, len(names)):
                name = names[k]
                try:
                    spr = sprites.get(name, "neutral").im
                except Exception:
                    continue
                hh = ch * 1.45
                v = spr.resize((max(1, int(spr.width * hh / spr.height)), int(hh)), Image.LANCZOS)
                v, _ = sticker(v, 7)
            else:
                obj = cutout_art(STICKERS[(k + s["num"]) % len(STICKERS)])
                sz = ch * rng.uniform(0.8, 1.15)
                rr = sz / max(obj.width, obj.height)
                v = obj.resize((max(1, int(obj.width * rr)), max(1, int(obj.height * rr))), Image.LANCZOS)
                v, _ = sticker(v, 6)
            v = v.rotate(rng.uniform(-12, 12), resample=Image.BICUBIC, expand=True)
            self.items.append((v, cx, cy, when, k < min(6, len(names))))
            when += 2
        f = font(F_HEAVY, 64)
        t = s["title"].lower()
        tw = int(d.textlength(t, font=f))
        tape = Image.new("RGBA", (tw + 90, 100), RED + (238,))
        ImageDraw.Draw(tape).text((45, 50), t, font=f, fill=(255, 255, 255), anchor="lm")
        self.tape = tape.rotate(-3, resample=Image.BICUBIC, expand=True)
        self.when_tape = when + 2
        self.stars = [(rng.uniform(80, W - 80), rng.uniform(gy0, gy1), rng.uniform(26, 50)) for _ in range(8)]

    def frame(self, f):
        s = self.s
        i = f - s["f0"]
        im = self.page.copy()
        d = ImageDraw.Draw(im)
        for k, (x, y, r) in enumerate(self.stars):
            if i > 2 + k * 3:
                pts = [(x + r * (1 if j % 2 == 0 else 0.45) * math.cos(math.pi / 2 + j * math.pi / 5),
                        y - r * (1 if j % 2 == 0 else 0.45) * math.sin(math.pi / 2 + j * math.pi / 5)) for j in range(10)]
                d.polygon(pts, outline=INK, width=4)
        for v, cx, cy, when, is_char in sorted(self.items, key=lambda it: it[4]):
            if i >= when:
                sc = 1.0 + max(0, 0.3 * (when + 3 - i) / 3)
                o = v if sc == 1.0 else v.resize((int(v.width * sc), int(v.height * sc)), Image.BILINEAR)
                im.paste(o, (int(cx - o.width / 2), int(cy - o.height / 2)), o)
        if i >= self.when_tape:
            im.paste(self.tape, (W // 2 - self.tape.width // 2, H - 250), self.tape)
            d.text((W - 90, H - 40), f"{s['num']}/10 done", font=font(F_HEAVY, 40), fill=INK, anchor="rm")
        return im


def end_card(s):
    im = Image.new("RGB", (W, H), (18, 16, 18))
    d = ImageDraw.Draw(im)
    d.text((W // 2, 420), "spare", font=font(F_HEAVY, 300), fill=RED, anchor="mm")
    if s.get("next"):
        t = f"next: {s['next'].lower()}"
        f = font(F_HEAVY, 60)
        tw = d.textlength(t, font=f)
        tape = Image.new("RGBA", (int(tw) + 80, 96), YEL + (245,))
        ImageDraw.Draw(tape).text((40, 48), t, font=f, fill=INK, anchor="lm")
        tape = tape.rotate(2.5, resample=Image.BICUBIC, expand=True)
        im.paste(tape, (W // 2 - tape.width // 2, 680), tape)
    else:
        d.text((W // 2, 720), "end of season one", font=font(F_HEAVY, 60), fill=YEL, anchor="mm")
    return im


def card(text):
    im = Image.new("RGB", (W, H), (250, 248, 242))
    im = Image.fromarray((np.asarray(im, np.float32) * paper_tex()).clip(0, 255).astype(np.uint8))
    ImageDraw.Draw(im).text((W // 2, H // 2), text.lower(), font=font(F_HEAVY, 110), fill=INK, anchor="mm")
    return im


class StillShot:
    def __init__(self, im):
        self.im = im

    def frame(self, f):
        return self.im


def make_shot(s, guests):
    k = s["kind"]
    if k == "stage":
        return StageShot(s, guests)
    if k == "ins":
        return InsShot(s)
    if k == "memory":
        return MemoryShot(s)
    if k == "zine":
        return ZineShot(s, guests)
    if k == "parts":
        return PartsShot(s)
    if k == "card":
        return StillShot(card(s["text"]))
    if k == "title":
        return TitleShot(s)
    return StillShot(end_card(s))


# ------------------------------------------------------------------ output
def render_part(tl_path, f0, f1, out):
    with open(tl_path, "rb") as fh:
        tl = pickle.load(fh)
    ff = subprocess.Popen([sound.FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "25", "-pix_fmt", "yuv420p", out],
                          stdin=subprocess.PIPE)
    for s in tl["shots"]:
        if s["f1"] <= f0 or s["f0"] >= f1:
            continue
        shot = make_shot(s, tl["guests"])
        for f in range(max(f0, s["f0"]), min(f1, s["f1"])):
            ff.stdin.write(finish(shot.frame(f), f).tobytes())
    ff.stdin.close()
    ff.wait()


def write_audio(tl, path):
    mix = sound.Mix(tl["dur"])
    for c in tl["cues"]:
        if c[0] == "say":
            mix.say(c[1], c[2], c[3])
        else:
            mix.effect(sound.sfx(c[1]), c[2])
    for mood, t0, t1 in tl["music"]:
        mix.song(mood, t0, t1)
    mix.write(path)


def sheet(tl, path):
    picks = [s for s in tl["shots"]]
    step = max(1, len(picks) // 48)
    picks = picks[::step][:48]
    tw, th = 480, 270
    out = Image.new("RGB", (tw * 6, th * math.ceil(len(picks) / 6)))
    for i, s in enumerate(picks):
        f = min(s["f1"] - 1, s["f0"] + 30) if s["kind"] in ("title", "zine", "parts", "memory") else (s["f0"] + s["f1"]) // 2
        fr = finish(make_shot(s, tl["guests"]).frame(f), f).resize((tw, th), Image.BILINEAR)
        out.paste(fr, ((i % 6) * tw, (i // 6) * th))
    out.save(path, quality=85)
    print(path)


def main():
    ep = sys.argv[1]
    if ep == "part":
        render_part(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
        return
    tl = build(ep)
    print(f"{ep}: {tl['dur'] / 60:.2f} min, {len(tl['shots'])} shots", flush=True)
    work = os.path.join(RAW, "work", ep)
    os.makedirs(work, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    if len(sys.argv) > 2 and sys.argv[2] == "sheet":
        sheet(tl, os.path.join(work, "sheet.jpg"))
        return
    if len(sys.argv) > 2 and sys.argv[2] == "frame":
        t = float(sys.argv[3])
        s = next(s for s in tl["shots"] if s["t0"] <= t < s["t1"])
        p = os.path.join(work, f"frame-{t:g}.jpg")
        f = int(t * FPS)
        finish(make_shot(s, tl["guests"]).frame(f), f).save(p, quality=90)
        print(p, s["kind"])
        return
    a, b = 0, int(round(tl["dur"] * FPS))
    preview = len(sys.argv) > 3
    if preview:
        a, b = int(float(sys.argv[2]) * FPS), min(b, int(float(sys.argv[3]) * FPS))
    tlp = os.path.join(work, "timeline.pkl")
    with open(tlp, "wb") as fh:
        pickle.dump(tl, fh)
    wav = os.path.join(work, "mix.wav")
    write_audio(tl, wav)
    n = 1 if b - a < 600 else max(1, min(6, (os.cpu_count() or 4) // 2))
    edges = [a + (b - a) * i // n for i in range(n + 1)]
    procs, parts = [], []
    for i in range(n):
        p = os.path.join(work, f"part{i}.mp4")
        parts.append(p)
        procs.append(subprocess.Popen([sys.executable, os.path.abspath(__file__), "part", tlp, str(edges[i]), str(edges[i + 1]), p]))
    for p in procs:
        if p.wait() != 0:
            raise SystemExit("a render worker failed")
    lst = os.path.join(work, "parts.txt")
    with open(lst, "w") as fh:
        fh.writelines(f"file '{p.replace(os.sep, '/')}'\n" for p in parts)
    out = os.path.join(OUT, f"spare-{ep}{'-preview' if preview else ''}.mp4")
    subprocess.run([sound.FFMPEG, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-ss", f"{a / FPS:.3f}", "-i", wav,
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    print("wrote", out, flush=True)


if __name__ == "__main__":
    main()
