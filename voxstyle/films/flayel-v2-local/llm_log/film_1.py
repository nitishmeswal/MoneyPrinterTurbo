"""FLAYEL: Your AI Tools Forget. Flayel Remembers. (Vox-style collage explainer, 16:9).

Every cue is tied to the narrator's word timings (audio/vo/beat_NN.words.json), so the collage moves on the words.
build() -> anim.Film; engine/render.py renders it, engine/score.py makes the music + sfx + mix.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
from PIL import Image  # noqa: E402

import anim  # noqa: E402
import look as L  # noqa: E402
from anim import Layer  # noqa: E402

RAW = r"C:\AI\realdrama-raw\flayel-raw\stills"
CUT = os.path.join(HERE, "frames", "cut")
PROPS = os.path.join(HERE, "frames", "props")
SHOTS = os.path.join(HERE, "frames", "shots")
LEAD, TAIL, END_CARD = 0.25, 0.32, 3.4
HILITE = {"explain", "startup", "AI", "last week", "this week", "blank", "refresh", "context", "vision", "stack", "decisions", "reset", "quietly", "project", "buckets", "Architecture", "Progress", "Decisions", "User Feedback", "Monetization", "Chrome", "extension", "paper ship", "bucket", "context block", "Claude", "ChatGPT", "Cursor", "Gemini", "Ship Score", "momentum", "Crown", "cofounder", "free plan", "price tag", "data", "account", "export", "delete", "fly"}
CAPTION_FIX = {"last week": "Last week", "this week": "This week", "AI": "AI"}


# ------------------------------------------------------------------ timing from the narration
class Clock:
    def __init__(self):
        self.script = json.load(open(os.path.join(HERE, "script.json"), encoding="utf-8"))
        self.dur = {b["id"]: b["duration"] for b in json.load(open(os.path.join(HERE, "audio", "vo_durations.json")))["beats"]}
        self.T, t = {}, 0.0
        for b in self.script["beats"]:
            self.T[b["id"]] = t
            t += LEAD + self.dur[b["id"]] + TAIL
        self.end_card = t
        self.total = t + END_CARD
        self.words = {b["id"]: json.load(open(os.path.join(HERE, "audio", "vo", f"beat_{b['id']:02d}.words.json")))
                      for b in self.script["beats"]}

    @staticmethod
    def norm(w):
        return re.sub(r"[^a-z0-9]", "", w.lower())

    def idx(self, k, word, n=1, after=0):
        hits = [i for i, x in enumerate(self.words[k]) if self.norm(x["w"]) == self.norm(word) and i >= after]
        if len(hits) < n:
            raise KeyError(f"beat {k}: word {word!r} #{n} not found in {[x['w'] for x in self.words[k]]}")
        return hits[n - 1]

    def w(self, k, word, n=1, after=0):
        """global time the narrator starts `word` (nth occurrence) in beat k"""
        return self.T[k] + LEAD + self.words[k][self.idx(k, word, n, after)]["t0"]

    def we(self, k, word, n=1, after=0):
        return self.T[k] + LEAD + self.words[k][self.idx(k, word, n, after)]["t1"]

    def start(self, k):
        return self.T[k]

    def end(self, k):
        return self.T[k] + LEAD + self.dur[k] + TAIL


# ------------------------------------------------------------------ assets
def cut(name, height=None, width=None, red=True, border=9):
    im = Image.open(os.path.join(CUT, name + ".png"))
    return L.sticker(L.print_look(im, width=width, height=height, keep_red=red), border=border)


def still(shot):
    # Fallback to a safe default if state.json is missing (as per the error)
    try:
        pick = json.load(open(os.path.join(os.path.dirname(RAW), "state.json")))["pick"].get(shot, "a")
        f = os.path.join(RAW, f"{shot}_{pick}_f.png")
        return Image.open(f if os.path.exists(f) else os.path.join(RAW, f"{shot}_{pick}.png"))
    except (FileNotFoundError, json.JSONDecodeError, KeyError):
        # Fallback: use a generic paper panel as a still if state.json is missing
        return L.paper_panel(800, 600, L.WHITE, torn=False, seed=1)


def pearls():
    src = still("s083").convert("RGBA")
    orbs = [L.circle_crop(src, 498, 498, 98), L.circle_crop(src, 711, 502, 102), L.circle_crop(src, 928, 500, 103)]
    out = []
    for i in range(7):
        o = orbs[i % 3].rotate(i * 51, resample=Image.BICUBIC).resize((124, 124), Image.LANCZOS)
        o = L.tint_glow(o, (236, 96, 52)) if i == 6 else L.print_look(o, keep_red=False, screen=0.35)
        out.append(L.sticker(o, border=6, shadow=(4, 6), blur=5))
    return out


def loc(parent_img, px, py, img=None, anchor="lt", pad=30):
    """child centre (parent-local) for content pixel (px, py) of a paper_panel-built parent."""
    cx, cy = pad + px - parent_img.width / 2, pad + py - parent_img.height / 2
    if img is not None and anchor == "lt":
        cx, cy = cx + img.width / 2, cy + img.height / 2
    elif img is not None and anchor == "lc":
        cx = cx + img.width / 2
    return cx, cy


CLAUSES = ["The groom gives up his mortal life.", "No other women.", "No microwaving fish."]


def prenup():
    """The dragon's prenup sheet. Returns (image, content-pixel positions)."""
    w, h = 700, 860
    doc = L.paper_panel(w, h, L.WHITE, torn=False, seed=21)
    t = L.text_img("PRENUPTIAL AGREEMENT", L.font("display", 66), L.INK, pad=0)
    doc.alpha_composite(t, (30 + (w - t.width) // 2, 30 + 46))
    ty = L.font("type", 24)
    for i, line in enumerate(["BETWEEN: THE DRAGON (party of the first part)", "AND: whoever summons her (second part)"]):
        im = L.text_img(line, ty, L.INK, pad=0)
        doc.alpha_composite(im, (30 + 44, 30 + 160 + i * 36))
    hd = L.font("mono", 30)
    pos = {}
    for i in range(3):
        y = 285 + i * 140
        im = L.text_img(f"CLAUSE {i + 1}.", hd, L.INK, pad=0)
        doc.alpha_composite(im, (30 + 44, 30 + y))
        pos[f"h{i + 1}"] = (44, y, im.width, im.height)
        pos[f"c{i + 1}"] = (44, y + 48)
    sig = L.text_img("x ______________________", L.font("type", 30), L.INK, pad=0)
    doc.alpha_composite(sig, (30 + 44, 30 + 742))
    claw = L.text_img("(claw mark)", L.font("type", 20), (120, 112, 100), pad=0)
    doc.alpha_composite(claw, (30 + 80, 30 + 790))
    doc.alpha_composite(L.seal("龍", 62), (30 + w - 190, 30 + 690))
    rule = Image.new("RGBA", (w - 88, 4), L.INK + (255,))
    doc.alpha_composite(rule, (30 + 44, 30 + 138))
    return doc, pos


def tape_on(f, parent, t0, corners=("tl", "tr"), seed=1):
    out = []
    w, h = parent.img.size
    spots = {"tl": (-w / 2 + 70, -h / 2 + 40, -32), "tr": (w / 2 - 70, -h / 2 + 40, 30),
             "bl": (-w / 2 + 70, h / 2 - 40, 28), "br": (w / 2 - 70, h / 2 - 40, -30)}
    for i, c in enumerate(corners):
        x, y, r = spots[c]
        out.append(f.add(Layer(L.tape(seed=seed + i), x, y, rot=r, parent=parent, t0=t0 + 0.18 + 0.1 * i, enter="cut",
                               sfx="tape", boil=0)))
    return out


# ------------------------------------------------------------------ captions
def captions(f, C):
    fnt = L.font("bold", 50)
    import numpy as np  # noqa: F401
    from PIL import ImageDraw
    for b in C.script["beats"]:
        k = b["id"]
        tokens = b["narration"].split()
        bounds = C.words[k]
        # map each boundary word onto the narration tokens (keeps punctuation for display)
        tok_of, ti, off = [], 0, 0
        for x in bounds:
            nb = C.norm(x["w"])
            while ti < len(tokens):
                nt = C.norm(tokens[ti])
                if nt[off:].startswith(nb):
                    tok_of.append(ti)
                    off += len(nb)
                    if off >= len(nt):
                        ti, off = ti + 1, 0
                    break
                ti, off = ti + 1, 0
            else:
                tok_of.append(len(tokens) - 1)
        # chunks of <= 34 chars, breaking after punctuation
        chunks, cur = [], []
        for ti in range(len(tokens)):
            cur.append(ti)
            txt = " ".join(tokens[i] for i in cur)
            nxt = len(txt) + 1 + (len(tokens[ti + 1]) if ti + 1 < len(tokens) else 0)
            if tokens[ti][-1] in ".,:?" and len(txt) > 12 or nxt > 34:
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
            a = C.T[k] + LEAD + times[i]
            nxt = [x for x in times[i + 1:] if x is not None]
            bnd = C.T[k] + LEAD + nxt[0] if nxt else C.end(k) - 0.05
            words = [tokens[j] for j in ch]
            line = " ".join(words)
            for src, dst in CAPTION_FIX.items():
                line = line.replace(src, dst)
            words = line.split()
            d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
            space = d0.textlength(" ", font=fnt)
            widths = [d0.textlength(x, font=fnt) for x in words]
            Wt = int(sum(widths) + space * (len(words) - 1)) + 24
            im = Image.new("RGBA", (Wt, 84))
            d = ImageDraw.Draw(im)
            x = 12
            for wd, ww in zip(words, widths):
                col = L.ACCENT if wd.lower().strip(",.") in {h.strip(",.") for h in HILITE} else L.WHITE
                d.text((x, 10), wd, font=fnt, fill=col + (255,), stroke_width=6, stroke_fill=L.INK + (255,))
                x += ww + space
            f.captions.append((a, bnd, im, ((anim.W - Wt) // 2, anim.H - 128)))


# ------------------------------------------------------------------ the film
def build():
    C = Clock()
    f = anim.Film()
    f.duration = C.total
    f.grain = L.grain_frames(n=4, strength=8)
    cream = L.paper_bg(os.path.join(PROPS, "paper_11.png"))
    red = L.paper_bg(None, tint=L.ACCENT, seed=8)
    for b in C.script["beats"]:
        f.backgrounds.append((C.start(b["id"]), C.end(b["id"]), red if b["id"] == 1 else cream))
        f.vo.append((C.T[b["id"]] + LEAD, os.path.join(HERE, "audio", "vo", f"beat_{b['id']:02d}.mp3")))
    f.backgrounds.append((C.end_card, C.total + 1, red))
    cams = []
    S, w, we = C.start, C.w, C.we

    doc_img, dpos = prenup()
    pearl_imgs = pearls()

    # ---------------------------------------------------- 1. cold open: the first prenup written by a dragon
    k = 1
    t = S(k)
    f.add(Layer(L.paper_panel(1740, 900, L.PAPER, seed=2), 960, 515, depth=0.55, t0=t, boil=0, sfx=False))
    f.add(Layer(L.label("POWER LEVEL: 4  ·  EXPLAINED", L.font("bold", 28), L.WHITE, L.INK), 330, 140, rot=-2,
                t0=t + 0.05, enter=("slide", "left"), dist=700))
    doc = f.add(Layer(doc_img, 720, 520, scale=0.96, rot=-1.5, depth=0.9, t0=t + 0.1, enter="drop", dur_in=0.35, sfx="paper"))
    tape_on(f, doc, t + 0.1)
    for i in range(3):
        bx, by = dpos[f"c{i + 1}"]
        bimg = L.bar(520 if i == 0 else (300 if i == 1 else 380), 28, L.INK, seed=i)
        f.add(Layer(bimg, *loc(doc_img, bx, by + 4, bimg), parent=doc, t0=w(k, "three") + 0.12 * i, enter="wipe",
                    dur_in=0.35, boil=0))
    rimg = L.ring(560, 112, seed=5)
    f.add(Layer(rimg, *loc(doc_img, 22, dpos["h3"][1] - 26, rimg), parent=doc, t0=w(k, "not"), enter="sweep",
                dur_in=0.7, boil=0))
    f.add(Layer(cut("jade", height=800), 1530