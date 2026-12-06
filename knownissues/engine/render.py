"""Turns an episode script into a finished film.

  python knownissues/engine/render.py e01            full render -> knownissues/out/known-issues-e01.mp4
  python knownissues/engine/render.py e01 0 60       only seconds 0..60 (preview)
  python knownissues/engine/render.py e01 sheet      contact sheet of one frame per shot (no video)
"""

from __future__ import annotations

import hashlib
import math
import os
import pickle
import re
import subprocess
import sys
import textwrap

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import script as S  # noqa: E402
import sound  # noqa: E402
import sprites  # noqa: E402
from cast import CAST  # noqa: E402

W, H, FPS = 1920, 1080, 24
ROOT = S.ROOT
RAW = sound.RAW
ART = os.path.join(RAW, "art", "final")
OUT = os.path.join(ROOT, "out")
F_CAP = os.path.join(ROOT, "assets", "fonts", "Baloo2.ttf")
F_TITLE = os.path.join(ROOT, "assets", "fonts", "Bangers.ttf")
F_UI, F_UIB = r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\segoeuib.ttf"
ORANGE = (242, 122, 34)
GROUND = 0.955

ISSUES = ["#0001  Death", "#0002  Mondays", "#0003  Deja vu (cache)", "#0004  Mosquitoes (test data)", "#0005  The appendix",
          "#0006  Lost socks", "#0007  Hiccups", "#0008  Wasps", "#0009  Printer drivers", "#0010  The platypus",
          "#0011  Small talk", "#0012  Gravity (intermittent)", "#0013  Regret", "#0014  Wet socks", "#0015  Time (hot)",
          "#0016  Geese", "#0017  Knees", "#0018  Tuesdays, also", "#0019  Free will (beta)", "#0020  Joy  - TODO"]


def font(path, size, bold=False):
    f = ImageFont.truetype(path, size)
    if bold and path == F_CAP:
        try:
            f.set_variation_by_name("Bold")
        except Exception:
            pass
    return f


# ------------------------------------------------------------------ timeline
def build(ep):
    sc = S.parse(ep)
    t = 0.0
    shots, cues, music = [], [], []
    st = dict(bg=None, cast=[], mood=None, mood_t=0.0, n=0, new=True, cam=("wide",))

    def set_mood(m):
        if m == st["mood"]:
            return
        if st["mood"]:
            music.append((st["mood"], st["mood_t"], t))
        st["mood"], st["mood_t"] = m, t

    def stage(d, speaker=None, pose="neutral", mouth=None, text=None, cam=None):
        shots.append(dict(kind="stage", t0=t, t1=t + d, bg=st["bg"], cast=[dict(c) for c in st["cast"]], cam=cam or st["cam"],
                          speaker=speaker, pose=pose, mouth=mouth, text=text))

    evs = sc["events"]
    for i, e in enumerate(evs):
        k = e["k"]
        if k == "scene":
            st["bg"], st["cast"], st["n"], st["new"] = e["bg"], [], 0, True
            st["est"] = True
            if e["mood"] != "=":
                set_mood(None if e["mood"] == "-" else e["mood"])
        elif k == "cast":
            st["cast"], st["new"] = e["who"], True
        elif k == "enter":
            st["cast"] = [c for c in st["cast"] if c["name"] != e["who"]["name"]] + [e["who"]]
            st["new"] = True
        elif k == "exit":
            st["cast"] = [c for c in st["cast"] if c["name"] != e["name"]]
            st["new"] = True
        elif k == "music":
            set_mood(None if e["mood"] == "-" else e["mood"])
        elif k == "sfx":
            cues.append(("sfx", e["name"], t))
            hold = {"honk": 0.6, "ring": 1.3, "thud": 0.45, "splash": 0.6, "drip": 0.7, "buzz": 0.45, "ding": 0.5}.get(e["name"])
            if hold and st["bg"] and st["cast"]:
                if st["new"]:
                    st["cam"] = ("wide",) if len(st["cast"]) != 1 else ("med", st["cast"][0]["name"])
                    st["new"] = False
                stage(hold)
                t += hold
        elif k == "beat":
            if st["new"]:
                st["cam"] = ("wide",) if len(st["cast"]) != 1 else ("med", st["cast"][0]["name"])
                st["new"] = False
            stage(e["d"])
            t += e["d"]
        elif k == "say":
            v = S.voice_of(sc, e["who"])
            names = [c["name"] for c in st["cast"]]
            if st.get("est") and names:                      # a breath on the new set before anyone speaks
                st["est"] = False
                stage(0.75, cam=("wide",) if len(names) != 1 else ("med", names[0]))
                t += 0.75
            off = e["who"] not in names
            x = sound.tts(S.spoken(e["text"]), dict(v, fx="phone") if off else v)
            d = len(x) / sound.SR
            words = len(e["text"].split())
            nxt = evs[i + 1]["k"] if i + 1 < len(evs) else "end"
            gap = 0.3 if nxt == "say" else 0.5
            if off:
                if st["new"]:
                    st["cam"] = ("med", names[0]) if names else ("wide",)
            elif len(names) == 1:
                st["cam"] = ("med", e["who"]) if st["new"] or st["n"] % 3 == 0 else ("mcu", e["who"])
            elif st["new"] or st["n"] % 6 == 5:
                st["cam"] = ("wide",)
            elif words <= 3:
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
            cues.append(("say", x, t, pan))
            stage(d + gap, None if off else e["who"], e["pose"], sound.mouth(x, FPS), e["text"])
            t += d + gap
        elif k == "ins":
            shots.append(dict(kind="ins", t0=t, t1=t + e["d"], key=e["key"]))
            t += e["d"]
            st["new"] = True
        elif k == "screen":
            cues.append(("sfx", "pop", t))
            shots.append(dict(kind="screen", t0=t, t1=t + e["d"], rows=e["rows"]))
            t += e["d"]
            st["new"] = True
        elif k == "card":
            shots.append(dict(kind="card", t0=t, t1=t + e["d"], text=e["text"]))
            t += e["d"]
        elif k == "title":
            set_mood("theme")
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


# ------------------------------------------------------------------ pictures
_img = {}


def art(kind, key):
    k = f"{kind}__{key}"
    if k not in _img:
        p = os.path.join(ART, k + ".png")
        if os.path.exists(p):
            im = Image.open(p).convert("RGB")
        else:
            hsh = int(hashlib.sha1(k.encode()).hexdigest(), 16)
            im = Image.new("RGB", (W, H), (60 + hsh % 100, 70 + (hsh >> 8) % 100, 80 + (hsh >> 16) % 100))
            d = ImageDraw.Draw(im)
            d.rectangle([0, int(H * 0.8), W, H], fill=(70, 60, 55))
            d.text((40, 30), k, font=font(F_CAP, 60), fill=(255, 255, 255))
        if im.size != (W, H):
            r = max(W / im.width, H / im.height)
            im = im.resize((math.ceil(im.width * r), math.ceil(im.height * r)), Image.LANCZOS)
            x, y = (im.width - W) // 2, (im.height - H) // 2
            im = im.crop((x, y, x + W, y + H))
        _img[k] = im
    return _img[k]


def char_info(name, guests):
    return CAST.get(name) or guests.get(name) or dict(h=0.6)


def layout(c, guests):
    info = char_info(c["name"], guests)
    hc = info.get("h", 0.6) * H
    x = c["x"] * W
    top = info["fly"] * H - hc / 2 if "fly" in info else GROUND * H - hc
    return x, top, hc, "fly" in info


def cam_rect(cam, cast, guests):
    pos = {c["name"]: layout(c, guests) for c in cast}
    kind = cam[0]
    if kind == "wide" or cam[1] not in pos:
        return 0.0, 0.0, 1.0
    x, top, hc, fly = pos[cam[1]]
    if kind == "two" and cam[2] in pos:
        x2, top2, hc2, _ = pos[cam[2]]
        z = max(1.15, min(1.6, W / (abs(x - x2) + 760)))
        vw, vh = W / z, H / z
        cx = (x + x2) / 2
        y0 = min(top, top2) - 0.1 * vh
    elif fly:
        z = 2.5 if kind == "mcu" else 1.9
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


_capcache = {}


def caption(text):
    if text not in _capcache:
        if len(_capcache) > 30:
            _capcache.clear()
        f = font(F_CAP, 50, bold=True)
        lines = textwrap.wrap(text, 52)[:3]
        lh = 62
        im = Image.new("RGBA", (W, lh * len(lines) + 24), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for i, ln in enumerate(lines):
            d.text((W // 2, 10 + i * lh + lh // 2), ln, font=f, fill=(255, 255, 255), anchor="mm", stroke_width=6,
                   stroke_fill=(16, 16, 16))
        _capcache[text] = im
    return _capcache[text]


def _blink(name, f):
    hsh = int(hashlib.sha1(name.encode()).hexdigest(), 16)
    return (f + hsh % 97) % (82 + hsh % 40) < 3


class StageShot:
    def __init__(self, s, guests):
        self.s, self.guests = s, guests
        x0, y0, z = cam_rect(s["cam"], s["cast"], guests)
        self.x0, self.y0, self.z = x0, y0, z
        bg = art("bg", s["bg"])
        if z > 1.001:
            bg = bg.crop((int(x0), int(y0), int(x0 + W / z), int(y0 + H / z))).resize((W, H), Image.LANCZOS)
            bg = bg.filter(ImageFilter.GaussianBlur(3.2 if z >= 1.8 else 1.6))
        else:
            bg = bg.copy()
        xs = [c["x"] for c in s["cast"]]
        self.chars = []
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        for c in s["cast"]:
            x, top, hc, fly = layout(c, guests)
            others = [q for q in xs if q != c["x"]]
            faces_left = (sum(others) / len(others) < c["x"]) if others else False
            base_left = sprites.meta().get(c["name"], {}).get("faces") == "left"
            flip = faces_left != base_left
            pose = s["pose"] if c["name"] == s["speaker"] else "neutral"
            spr = sprites.get(c["name"], pose)
            sx, sy, hh = (x - x0) * z, (top - y0) * z, hc * z
            if sx < -hh or sx > W + hh:
                continue
            fy = (GROUND * H - y0) * z
            rw = hh * (0.2 if not fly else 0.12)
            sd.ellipse([sx - rw, fy - rw * 0.16, sx + rw, fy + rw * 0.16], fill=(0, 0, 0, 70))
            self.chars.append(dict(name=c["name"], spr=spr, sx=sx, sy=sy, hh=hh, flip=flip, fly=fly))
        bg.paste(sh, (0, 0), sh.filter(ImageFilter.GaussianBlur(6)))
        self.base = bg
        self.chars.sort(key=lambda c: (c["name"] == s["speaker"], c["hh"]))

    def frame(self, f):
        s = self.s
        im = self.base.copy()
        i = f - s["f0"]
        for c in self.chars:
            m, dy = -1, 0
            if c["name"] == s["speaker"] and s["mouth"] and i < len(s["mouth"]):
                m = s["mouth"][i]
                dy = -int((0, 4, 9)[m] * self.z)
            if c["fly"]:
                dy += int(math.sin(f / 9.0 + len(c["name"])) * 7 * self.z)
            img = c["spr"].scaled(c["hh"], c["flip"], m, _blink(c["name"], f))
            im.paste(img, (int(c["sx"] - img.width / 2), int(c["sy"] + dy)), img)
        if s["text"]:
            cap = caption(s["text"])
            im.paste(cap, (0, H - cap.height - 44), cap)
        return im


class InsShot:
    def __init__(self, s):
        self.s = s
        self.im = art("ins", s["key"]).resize((int(W * 1.12), int(H * 1.12)), Image.LANCZOS)
        self.dir = 1 if int(hashlib.sha1(s["key"].encode()).hexdigest(), 16) % 2 else -1

    def frame(self, f):
        s = self.s
        u = (f - s["f0"]) / max(1, s["f1"] - s["f0"])
        zoom = 1.12 - 0.07 * u if self.dir > 0 else 1.05 + 0.07 * u
        vw, vh = self.im.width / zoom * (W / self.im.width) * 1.12, self.im.height / zoom * (H / self.im.height) * 1.12
        cx = self.im.width / 2 + self.dir * (u - 0.5) * 60
        cy = self.im.height / 2
        return self.im.resize((W, H), Image.BILINEAR, box=(cx - vw / 2, cy - vh / 2, cx + vw / 2, cy + vh / 2))


def screen_card(rows):
    im = Image.new("RGB", (W, H), (228, 231, 236))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 96], fill=ORANGE)
    d.ellipse([40, 22, 92, 74], outline=(255, 255, 255), width=9)
    d.text((112, 48), "ONTOLOGIC", font=font(F_UIB, 40), fill=(255, 255, 255), anchor="lm")
    d.text((380, 50), "|   Customer Support Portal", font=font(F_UI, 32), fill=(255, 236, 220), anchor="lm")
    d.text((W - 40, 50), "Signed in as: Customer 1 of 1", font=font(F_UI, 26), fill=(255, 236, 220), anchor="rm")
    d.rounded_rectangle([250, 170, W - 250, H - 130], 14, fill=(255, 255, 255), outline=(200, 204, 210), width=3)
    y = 230
    for i, r in enumerate(rows):
        m = re.fullmatch(r"(\d+)%", r)
        if m:
            p = int(m.group(1))
            col = (204, 60, 50) if p < 30 else (230, 160, 40) if p < 70 else (60, 170, 90)
            d.text((W // 2, y + 110), r, font=font(F_UIB, 210), fill=col, anchor="mm")
            y += 240
            d.rounded_rectangle([420, y, W - 420, y + 44], 22, fill=(225, 228, 233))
            if p > 0:
                d.rounded_rectangle([420, y, 420 + max(44, int((W - 840) * p / 100)), y + 44], 22, fill=col)
            y += 90
        elif i == 0:
            d.text((330, y), r, font=font(F_UIB, 60), fill=(40, 44, 52))
            y += 96
            d.line([330, y, W - 330, y], fill=(220, 223, 228), width=3)
            y += 36
        elif r.startswith("[") and r.endswith("]"):
            lab = r.strip("[] ")
            d.rounded_rectangle([330, y + 10, 330 + 60 + len(lab) * 30, y + 90], 10, fill=ORANGE)
            d.text((360, y + 50), lab, font=font(F_UIB, 44), fill=(255, 255, 255), anchor="lm")
            y += 110
        else:
            for ln in textwrap.wrap(r, 44):
                d.text((330, y), ln, font=font(F_UI, 52), fill=(60, 64, 72))
                y += 72
            y += 14
    d.text((W // 2, H - 70), "Reality as a Service.   This existence may be recorded for quality and training purposes.",
           font=font(F_UI, 26), fill=(130, 136, 146), anchor="mm")
    return im


class StillShot:
    def __init__(self, im):
        self.im = im

    def frame(self, f):
        return self.im


def card(text):
    im = Image.new("RGB", (W, H), (14, 14, 16))
    ImageDraw.Draw(im).text((W // 2, H // 2), text, font=font(F_CAP, 92, bold=True), fill=(245, 242, 235), anchor="mm")
    return im


class TitleShot:
    def __init__(self, s):
        self.s = s
        self.ft = font(F_TITLE, 250)
        self.fs = font(F_CAP, 58, bold=True)
        self.fl = font(F_UIB, 40)

    def frame(self, f):
        s = self.s
        i = f - s["f0"]
        im = Image.new("RGB", (W, H), ORANGE)
        d = ImageDraw.Draw(im)
        off = int(i * 3.2)
        for k in range(26):
            y = 80 + k * 62 - off % 62
            d.text((90 + (k % 2) * 30, y), ISSUES[(k + off // 62) % len(ISSUES)] + "    -    status: known", font=self.fl,
                   fill=(226, 104, 22))
            d.text((1150 + (k % 2) * 30, y + 30), ISSUES[(k * 7 + 3 + off // 62) % len(ISSUES)] + "    -    won't fix",
                   font=self.fl, fill=(226, 104, 22))
        sweep = min(360, i * 22)
        d.arc([W // 2 - 420, H // 2 - 420, W // 2 + 420, H // 2 + 420], -90, -90 + sweep, fill=(255, 244, 230), width=46)
        word = "KNOWN ISSUES"
        shown = max(0, min(len(word), (i - 12) // 2))
        if shown:
            txt = word[:shown]
            full = d.textlength(word, font=self.ft)
            x = W // 2 - full / 2
            pop = 1.0
            d.text((x + 10, H // 2 - 40 + 10), txt, font=self.ft, fill=(255, 244, 230), anchor="lm")
            d.text((x, H // 2 - 40 * pop), txt, font=self.ft, fill=(20, 18, 16), anchor="lm")
        if i > 44:
            label = f"Episode {s['num']}:  {s['title']}"
            tw = d.textlength(label, font=self.fs)
            d.rounded_rectangle([W // 2 - tw / 2 - 40, H // 2 + 150, W // 2 + tw / 2 + 40, H // 2 + 250], 12, fill=(20, 18, 16))
            d.text((W // 2, H // 2 + 200), label, font=self.fs, fill=(255, 244, 230), anchor="mm")
        return im


def end_card(s):
    im = Image.new("RGB", (W, H), (14, 14, 16))
    d = ImageDraw.Draw(im)
    d.text((W // 2, 380), "KNOWN ISSUES", font=font(F_TITLE, 210), fill=ORANGE, anchor="mm")
    d.text((W // 2, 590), "Ticket #1 :  STILL OPEN", font=font(F_UIB, 56), fill=(245, 242, 235), anchor="mm")
    if s.get("next"):
        d.text((W // 2, 720), f"Next:  {s['next']}", font=font(F_CAP, 54, bold=True), fill=(170, 170, 176), anchor="mm")
    return im


def make_shot(s, guests):
    k = s["kind"]
    if k == "stage":
        return StageShot(s, guests)
    if k == "ins":
        return InsShot(s)
    if k == "screen":
        return StillShot(screen_card(s["rows"]))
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
                           "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p", out],
                          stdin=subprocess.PIPE)
    for s in tl["shots"]:
        if s["f1"] <= f0 or s["f0"] >= f1:
            continue
        shot = make_shot(s, tl["guests"])
        for f in range(max(f0, s["f0"]), min(f1, s["f1"])):
            ff.stdin.write(shot.frame(f).tobytes())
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
        fr = make_shot(s, tl["guests"]).frame((s["f0"] + s["f1"]) // 2).resize((tw, th), Image.BILINEAR)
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
        p = os.path.join(work, f"frame-{int(t)}.jpg")
        make_shot(s, tl["guests"]).frame(int(t * FPS)).save(p, quality=90)
        print(p)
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
    out = os.path.join(OUT, f"known-issues-{ep}{'-preview' if preview else ''}.mp4")
    subprocess.run([sound.FFMPEG, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-ss", f"{a / FPS:.3f}", "-i", wav,
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    print("wrote", out, flush=True)


if __name__ == "__main__":
    main()
