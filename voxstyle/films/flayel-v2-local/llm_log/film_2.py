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
    f.add(Layer(cut("jade", height=800), 1530, 585, depth=1.15, t0=w(k, "dragon") - 0.15, enter=("slide", "right"),
                dur_in=0.55, dist=900))
    f.end_beat(C.end(k))
    cams.append((S(k), C.end(k),1.0, 1.05, 720, 640))

    # ---------------------------------------------------- 2. go back to 1974
    k = 2
    t = S(k)
    ph = f.add(Layer(L.photo_panel(still("s021"), 900, seed=31), 1260, 470, rot=2.5, depth=0.85, t0=t + 0.03,
                     enter="drop", dur_in=0.3, sfx="paper"))
    tape_on(f, ph, t + 0.03, ("tl", "tr"), seed=4)
    f.add(Layer(L.label("FLASHBACK", L.font("bold", 30), L.WHITE, L.INK), 300, 250, rot=-3, t0=t + 0.15,
                enter=("slide", "left"), dist=600))
    f.add(Layer(L.text_img("1974", L.font("display", 330), L.INK), 470, 500, rot=-2, depth=1.1, t0=w(k, "nineteen") - 0.1,
                enter="stamp", dur_in=0.3))
    f.add(Layer(L.scribble_line(470, width=12), 470, 712, rot=-2, t0=w(k, "nineteen") + 0.4, enter="wipe", dur_in=0.4))
    f.end_beat(C.end(k))
    cams.append((S(k), C.end(k),1.0, 1.06, 1100, 480))

    # ---------------------------------------------------- 3. Hiro, seven pearls, "are you hungry?"
    k = 3
    t = S(k)
    f.add(Layer(cut("hiro", height=700), 520, 620, depth=1.0, t0=t + 0.03, enter=("slide", "left"), dist=1000))
    import math
    for i, p in enumerate(pearl_imgs):
        x = 1010 + i * 118
        y = 290 - 95 * math.sin(math.pi * i / 6)
        f.add(Layer(p, x, y, scale=1.25 if i == 6 else 1.0, depth=1.05, t0=w(k, "seven") + 0.09 * i, enter="pop",
                    dur_in=0.3))
    card = L.paper_panel(640, 270, L.WHITE, seed=13)
    cl = f.add(Layer(card, 1350, 700, rot=-1.5, depth=0.95, t0=w(k, "does") - 0.45, enter="drop", dur_in=0.3, sfx="paper"))
    hd = L.text_img("HE ASKS FOR:", L.font("mono", 30), L.INK, pad=0)
    f.add(Layer(hd, *loc(card, 34, 26, hd), parent=cl, t0=w(k, "does") - 0.3, boil=0, sfx=False))
    g_f, g_sz = L.type_frames("[ ] GOLD", L.font("type", 44))
    gx, gy = loc(card, 34, 82)
    f.add(Layer(None, gx + g_sz[0] / 2, gy + g_sz[1] / 2, parent=cl, t0=w(k, "ask"), enter="type", frames=g_f,
                n_frames=8, dur_in=0.45, boil=0))
    tyf = L.font("type", 44)
    pre = tyf.getlength("[ ] ")
    gw = tyf.getlength("GOLD")
    st = L.scribble_line(int(gw) + 16, width=9)
    f.add(Layer(st, gx + 6 + pre + gw / 2, gy + g_sz[1] / 2 + 2, parent=cl, t0=w(k, "gold") + 0.25, enter="wipe",
                dur_in=0.3, boil=0))
    h_txt = "[x] \"ARE YOU HUNGRY?\""
    h_f, h_sz = L.type_frames(h_txt, tyf)
    hx, hy = loc(card, 34, 160)
    f.add(Layer(None, hx + h_sz[0] / 2, hy + h_sz[1] / 2, parent=cl, t0=w(k, "asks"), enter="type", frames=h_f,
                n_frames=len(h_txt), dur_in=we(k, "hungry") - w(k, "asks"), boil=0))
    pre = tyf.getlength("[x] ")
    qw = tyf.getlength("\"ARE YOU HUNGRY?\"")
    rr = L.ring(int(qw) + 30, 84, seed=11)
    f.add(Layer(rr, hx + 6 + pre + qw / 2, hy + h_sz[1] / 2 + 2, parent=cl, t0=we(k, "hungry") + 0.05, enter="sweep",
                dur_in=0.55, boil=0))
    f.end_beat(C.end(k))
    cams.append((S(k), C.end(k),1.0, 1.05, 900, 560))

    # ---------------------------------------------------- 4. dragon law: the summoner is promised to her
    k = 4
    t = S(k)
    f.add(Layer(cut("dragon", width=1500, red=False, border=7), 880, 215, depth=0.8, t0=t, enter=("slide", "left"),
                dur_in=0.9, dist=1900, drift=(14, 0)))
    f.add(Layer(cut("umbrella", height=640), 1330, 700, depth=1.05, t0=t + 0.2, enter="drop", dur_in=0.35, sfx="paper"))
    law = L.paper_panel(600, 270, L.WHITE, seed=17)
    lw = f.add(Layer(law, 520, 700, rot=-2, depth=0.95, t0=w(k, "dragon") - 0.25, enter="drop", dur_in=0.3, sfx="paper"))
    lh = L.text_img("DRAGON LAW, ART. 1", L.font("mono", 32), L.ACCENT, pad=0)
    f.add(Layer(lh, *loc(law, 34, 26, lh), parent=lw, t0=w(k, "dragon") - 0.1, boil=0, sfx=False))
    body = "Whoever summons the dragon\nis promised to the dragon."
    b_f, b_sz = L.type_frames(body, L.font("type", 36), spacing=14)
    bx, by = loc(law, 34, 92)
    f.add(Layer(None, bx + b_sz[0] / 2, by + b_sz[1] / 2, parent=lw, t0=w(k, "whoever"), enter="type", frames=b_f,
                n_frames=len(body), dur_in=we(k, "her", 2) - w(k, "whoever"), boil=0))
    f.add(Layer(L.stamp("ENGAGED", L.font("bold", 64), rot=-10), 1560, 470, depth=1.1, t0=w(k, "yes") - 0.05,
                enter="stamp", dur_in=0.25))
    f.end_beat(C.end(k))
    cams.append((S(k), C.end(k),1.0, 1.05, 1100, 600))

    # ---------------------------------------------------- 5. the night before the wedding, he runs
    k = 5
    t = S(k)
    bride = f.add(Layer(L.photo_panel(still("s027"), 860, seed=41), 700, 480, rot=-2, depth=0.85, t0=t + 0.02,
                        enter="drop", dur_in=0.3, sfx="paper"))
    tape_on(f, bride, t + 0.02, ("tl", "tr"), seed=9)
    tag = L.label("THE WEDDING DAY, 1974", L.font("bold", 28), L.WHITE, L.INK)
    f.add(Layer(tag, -180, bride.img.height / 2 - 40, rot=1, parent=bride, t0=t + 0.5, enter=("slide", "left"), dist=500))
    run_t = w(k, "runs") - 0.05
    f.add(Layer(cut("hiro", height=560), 1500, 600, depth=1.1, t0=t + 0.12, enter=("slide", "right"), dist=800,
                t1=run_t, exit=("slide", "right", 1300), dur_out=0.4))
    f.add(Layer(pearl_imgs[6], 1290, 740, scale=1.2, depth=1.15, t0=w(k, "seventh"), enter="pop", dur_in=0.3,
                t1=run_t + 0.06, exit=("slide", "right", 1400), dur_out=0.4))
    f.add(Layer(L.arrow(300), 1520, 330, t0=run_t + 0.15, enter="wipe", dur_in=0.3))
    f.add(Layer(L.stamp("GONE", L.font("bold", 80), rot=-8), 1560, 560, depth=1.1, t0=run_t + 0.45, enter="stamp",
                dur_in=0.25))
    f.end_beat(C.end(k))
    cams.append((S(k), C.end(k),1.0, 1.05, 820, 480))

    # ---------------------------------------------------- 6. fifty years: nothing for a dragon, forever for a heart
    k = 6
    t = S(k)
    f.add(Layer(cut("jade_close", height=780), 390, 600, depth=1.0, t0=t + 0.03, enter=("slide", "left"), dist=900))
    X0 = 800
    rows = [("A DRAGON'S LIFETIME", 290), ("THE WAIT", 500), ("THE WAIT, FOR A HEART", 710)]
    lb = L.font("bold", 30)
    for i, (txt, y) in enumerate(rows):
        im = L.text_img(txt, lb, L.ACCENT if i == 2 else L.INK, pad=0)
        t_lab = [w(k, "fifty") - 0.4, w(k, "fifty") - 0.1, w(k, "heart") - 0.3][i]
        f.add(Layer(im, X0 + im.width / 2, y - 50, t0=t_lab, enter=("slide", "up"), dist=40, dur_in=0.3, sfx=False))
    big = L.bar(1000, 60, L.INK, seed=3)
    f.add(Layer(big, X0 + big.width / 2, 290, t0=w(k, "fifty") - 0.35, enter="wipe", dur_in=0.6))
    v1 = L.text_img("3,000 YEARS", L.font("bold", 30), L.WHITE, pad=0)
    f.add(Layer(v1, X0 + 1000 - v1.width / 2 - 16, 290, t0=w(k, "fifty") + 0.2, enter="fade", dur_in=0.2, boil=0,
                sfx=False))
    tiny = L.bar(17, 60, L.ACCENT, seed=4)
    f.add(Layer(tiny, X0 + 12, 500, t0=w(k, "fifty") + 0.05, enter="pop", dur_in=0.25))
    v2 = L.text_img("50 YEARS", L.font("bold", 30), L.INK, pad=0)
    f.add(Layer(v2, X0 + 40 + v2.width / 2, 500, t0=w(k, "fifty") + 0.15, enter="fade", dur_in=0.2, sfx=False))
    nb = L.text_img("(that's nothing)", L.font("type", 34), L.INK, pad=0)
    f.add(Layer(nb, X0 + 230 + nb.width / 2, 500, t0=w(k, "nothing"), enter="fade", dur_in=0.25, sfx=False))
    long = L.bar(1300, 60, L.ACCENT, seed=5)
    f.add(Layer(long, X0 + long.width / 2, 710, t0=w(k, "heart") + 0.05, enter="wipe",
                dur_in=we(k, "time") - w(k, "heart") + 0.2))
    f.end_beat(C.end(k))
    cams.append((S(k), C.end(k),1.0, 1.04, 1100, 520))

    # ---------------------------------------------------- 7. the grandson, a burger cook: power level four
    k = 7
    t = S(k)
    kai = f.add(Layer(cut("kai_polo", height=820), 610, 610, depth=1.0, t0=t + 0.03, enter=("slide", "left"), dist=1000))
    f.add(Layer(L.reticle(150), -30, -150, parent=kai, t0=w(k, "Kai"), enter="pop", dur_in=0.35, boil=0.3))
    scan = L.highlight(700, 6)
    f.add(Layer(scan, 620, 250, opacity=0.8, t0=w(k, "Kai"), enter="fade", dur_in=0.1, drift=(0, 260),
                t1=w(k, "Kai") + 2.4, exit="fade", dur_out=0.2, boil=0, sfx=False))
    panel = L.paper_panel(620, 440, L.INK, seed=19)
    pn = f.add(Layer(panel, 1400, 470, rot=1.5, depth=1.0, t0=w(k, "burger") - 0.3, enter="drop", dur_in=0.3, sfx="paper"))
    pl = L.text_img("POWER LEVEL", L.font("bold", 48), L.ACCENT, pad=0)
    f.add(Layer(pl, *loc(panel, 310, 62), parent=pn, t0=w(k, "burger") - 0.2, boil=0, sfx=False))
    vals = ["9,001", "8,214", "6,870", "5,032", "3,388", "1,950", "870", "312", "96", "27", "11", "6", "4"]
    cache = {}

    def counter(n):
        n = max(0, min(len(vals) - 1, n))
        if n not in cache:
            last = n == len(vals) - 1
            cache[n] = L.text_img(vals[n], L.font("display", 250 if last else 170), L.ACCENT if last else L.WHITE, pad=10)
        return cache[n]
    cx, cy = loc(panel, 310, 250)
    f.add(Layer(None, cx, cy, parent=pn, t0=w(k, "Power"), enter="type", frames=counter, n_frames=len(vals) - 1,
                dur_in=w(k, "four") - w(k, "Power") + 0.05, boil=0, sfx="tick"))
    f.sfx.append((w(k, "four") + 0.05, "sadbeep"))
    f.end_beat(C.end(k))
    cams.append((S(k), C.end(k),1.0, 1.06, 700, 470))

    # ---------------------------------------------------- 8. she walks into his wedding with paperwork
    k = 8
    t = S(k)
    f.add(Layer(cut("kai_tux", height=730), 740, 610, depth=1.0, t0=t + 0.02, enter=("slide", "left"), dist=900))
    f.add(Layer(cut("doris", height=600), 1130, 680, depth=1.05, t0=t + 0.25, enter=("slide", "down"), dist=700))
    gc = L.paper_panel(470, 150, L.WHITE, seed=23)
    gl = f.add(Layer(gc, 1150, 165, rot=-2, t0=t + 0.2, enter="drop", dur_in=0.25, sfx="paper"))
    gt = "GUESTS INVITED: 50\nGUESTS WHO CAME: 1"
    g_f, g_sz = L.type_frames(gt, L.font("type", 36), spacing=16)
    gx, gy = loc(gc, 28, 24)
    f.add(Layer(None, gx + g_sz[0] / 2, gy + g_sz[1] / 2, parent=gl, t0=t + 0.35, enter="type", frames=g_f,
                n_frames=len(gt), dur_in=1.5, boil=0))
    f.add(Layer(L.arrow(90, head=26).rotate(-90, expand=True, resample=Image.BICUBIC), 1135, 318, t0=t + 1.95,
                enter="wipe_down", dur_in=0.25))
    f.add(Layer(cut("jade", height=780), 1600, 570, depth=1.12, t0=w(k, "walks") - 0.1, enter=("slide", "right"),
                dist=800, dur_in=0.5))
    mini = doc_img.resize((doc_img.width * 36 // 100, doc_img.height * 36 // 100), Image.LANCZOS)
    f.add(Layer(mini, 1430, 790, rot=9, depth=1.2, t0=w(k, "paperwork") - 0.05, enter=("slide", "right"), dist=900,
                dur_in=0.45))
    f.end_beat(C.end(k))
    cams.append((S(k), C.end(k),1.0, 1.05, 1000, 560))

    # ---------------------------------------------------- 9. the three clauses
    k = 9
    t = S(k)
    d9 = f.add(Layer(doc_img, 740, 505, scale=1.0, rot=-1, depth=0.9, t0=t, enter="drop", dur_in=0.3, sfx="paper"))
    tape_on(f, d9, t, ("tl", "tr"), seed=12)
    ty = L.font("type", 34)
    spans = [(w(k, "The"), we(k, "life")), (w(k, "No"), we(k, "women")), (w(k, "No", 2), we(k, "fish"))]
    for i in range(3):
        hx, hy, hw, hh = dpos[f"h{i + 1}"]
        hl = L.highlight(hw + 8, hh + 6)
        f.add(Layer(hl, *loc(doc_img, hx - 14, hy - 13, hl), parent=d9, t0=w(k, "Clause", i + 1), enter="wipe",
                    dur_in=0.25, boil=0, z=-1, sfx=False, opacity=0.55))
        c_f, c_sz = L.type_frames(CLAUSES[i], ty)
        cx, cy = loc(doc_img, *dpos[f"c{i + 1}"])
        a, b = spans[i]
        f.add(Layer(None, cx + c_sz[0] / 2, cy + c_sz[1] / 2, parent=d9, t0=a, enter="type", frames=c_f,
                    n_frames=len(CLAUSES[i]), dur_in=max(0.4, b - a), boil=0))
    f.add(Layer(cut("microwave", height=300), 1530, 380, rot=4, depth=1.1, t0=w(k, "microwaving") - 0.1,
                enter=("slide", "right"), dist=800, dur_in=0.45))
    f.add(Layer(cut("fish", width=560), 1500, 680, rot=-6, depth=1.15, t0=w(k, "fish") - 0.15, enter=("slide", "right"),
                dist=900, dur_in=0.45))
    sx, sy = loc(doc_img, 445, dpos["h3"][1] + 6)
    f.add(Layer(L.stamp("NON-NEGOTIABLE", L.font("bold", 50), rot=-7), sx, sy, parent=d9, t0=we(k, "fish") + 0.12,
                enter="stamp", dur_in=0.25, boil=0))
    f.end_beat(C.end(k))
    cams.append((S(k), C.end(k),1.0, 1.07, 760, 700))

    # ---------------------------------------------------- 10. the joke vs the cost
    k = 10
    t = S(k)
    cut_t = w(k, "No") - 0.3
    d10 = f.add(Layer(doc_img, 760, 505, scale=0.95, rot=1, depth=0.9, t0=t, enter="cut", sfx=False,
                      t1=cut_t, exit=("slide", "left", 1500), dur_out=0.35))
    for i in range(3):
        c_img = L.text_img(CLAUSES[i], ty, L.INK, pad=6)
        f.add(Layer(c_img, *loc(doc_img, *dpos[f"c{i + 1}"], c_img), parent=d10, t0=t, boil=0, sfx=False))
    f.add(Layer(L.stamp("NON-NEGOTIABLE", L.font("bold", 50), rot=-7), sx, sy, parent=d10, t0=t, boil=0, sfx=False))
    jk = L.label("THE JOKE", L.font("bold", 40), L.WHITE, L.INK)
    f.add(Layer(jk, 1380, 650, rot=-3, t0=w(k, "joke") - 0.2, enter=("slide", "right"), dist=700, t1=cut_t,
                exit=("slide", "left", 1600), dur_out=0.35))
    rimg = L.ring(600, 120, seed=7)
    f.add(Layer(rimg, *loc(doc_img, 20, dpos["h1"][1] - 26, rimg), parent=d10, t0=w(k, "cost") - 0.15, enter="sweep",
                dur_in=0.55, boil=0))
    ck = L.label("THE COST", L.font("bold", 40), L.WHITE, L.ACCENT)
    f.add(Layer(ck, 1380, 290, rot=2, t0=w(k, "cost") - 0.1, enter=("slide", "right"), dist=700, t1=cut_t,
                exit=("slide", "left", 1600), dur_out=0.35))
    cams.append((S(k), cut_t, 1.0, 1.04, 760, 380))
    p_t = cut_t + 0.2
    doris = cut("doris", height=560)
    pham = cut("pham", height=470)
    f.add(Layer(cut("kai_tux", height=640), 960, 640, depth=1.0, t0=p_t, enter="drop", dur_in=0.3, sfx="paper"))
    f.add(Layer(doris, 420, 680, depth=1.05, t0=p_t + 0.1, enter=("slide", "left"), dist=800, ghost_img=L.ghost(doris),
                t1=w(k, "grow") - 0.1, exit="ghost", dur_out=0.7))
    f.add(Layer(pham, 1520, 690, depth=1.05, t0=p_t + 0.2, enter=("slide", "right"), dist=900, ghost_img=L.ghost(pham),
                t1=w(k, "old") - 0.05, exit="ghost", dur_out=0.7))
    for word, x, rot in (("aging", 700, -3), ("death", 1220, 2)):
        tg = L.label("NO " + word.upper(), L.font("bold", 40), L.WHITE, L.INK)
        f.add(Layer(tg, x, 190, rot=rot, t0=w(k, word) - 0.1, enter="pop", dur_in=0.3))
    f.sfx.append((w(k, "grow"), "fadeaway"))
    f.end_beat(C.end(k))
    cams.append((cut_t, C.end(k), 1.02, 1.07, 960, 560))

    # ---------------------------------------------------- 11. Hiro chose them: the only reason Kai exists
    k = 11
    t = S(k)
    f.add(Layer(cut("hiro", height=560), 400, 560, depth=1.0, t0=t + 0.02, enter=("slide", "left"), dist=800))
    f.add(Layer(cut("kai_polo", height=580), 1530, 560, depth=1.0, t0=t + 0.2, enter=("slide", "right"), dist=800))
    f.add(Layer(L.scribble_line(720, width=8, seed=9), 965, 620, t0=w(k, "only") - 0.2, enter="wipe", dur_in=0.7))
    for i, (txt, x) in enumerate((("GRANDMA", 800), ("MOM", 1130))):
        tg = L.label(txt, L.font("bold", 30), L.WHITE, L.INK)
        f.add(Layer(tg, x, 620, rot=(-3, 2)[i], t0=w(k, "only") + 0.15 + 0.3 * i, enter="pop", dur_in=0.3))
    for txt, x in (("1974", 400), ("NOW", 1530)):
        tg = L.text_img(txt, L.font("display", 60), L.ACCENT, pad=0)
        f.add(Layer(tg, x, 240, t0=t + 0.3, enter="fade", dur_in=0.3, sfx=False))
    f.end_beat(C.end(k))
    cams.append((S(k), C.end(k),1.0, 1.04, 960, 560))

    # ---------------------------------------------------- 12. the quote: the one you walk away from
    k = 12
    t = S(k)
    f.add(Layer(cut("pham", height=520), 430, 600, depth=1.0, t0=t + 0.03, enter=("slide", "left"), dist=900))
    at = L.text_img("— MR. PHAM, THE BUSBOY, 1974", L.font("type", 30), L.INK, pad=0)
    f.add(Layer(at, 430, 905, t0=w(k, "busboy") - 0.1, enter="fade", dur_in=0.3, sfx=False))
    q_lines = [["SOMETIMES", "THE"], ["HIGHEST", "POWER"], ["LEVEL", "IS", "THE", "ONE"], ["YOU", "WALK", "AWAY"], ["FROM."]]
    qf = L.font("display", 108)
    from PIL import ImageDraw
    dd = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    sp = dd.textlength(" ", font=qf)
    start_i = C.idx(k, "sometimes")
    cursor = start_i
    y = 150
    for line in q_lines:
        x = 960
        for word in line:
            wi = C.idx(k, word, after=cursor)
            cursor = wi + 1
            tw = C.T[k] + LEAD + C.words[k][wi]["t0"]
            hot = word in ("WALK", "AWAY")
            im = L.text_img(word, qf, L.WHITE if hot else L.INK, pad=4)
            if hot:
                hl = L.highlight(im.width + 10, im.height - 10, seed=len(word))
                f.add(Layer(hl, x + im.width / 2, y + im.height / 2 + 4, t0=tw - 0.05, enter="wipe", dur_in=0.2,
                            boil=0, sfx=False))
            f.add(Layer(im, x + im.width / 2, y + im.height / 2, t0=tw - 0.04, enter=("slide", "up"), dist=30,
                        dur_in=0.22, sfx=False))
            x += dd.textlength(word, font=qf) + sp
        y += 140
    f.end_beat(C.end(k))
    cams.append((S(k), C.end(k),1.0, 1.04, 1100, 500))

    # ---------------------------------------------------- end card
    t = C.end_card
    f.add(Layer(L.paper_panel(1300, 560, L.PAPER, seed=29), 960, 500, rot=-1, depth=0.7, t0=t, boil=0, sfx="paper"))
    f.add(Layer(L.text_img("POWER LEVEL: 4", L.font("display", 190), L.INK), 960, 430, rot=-1, t0=t + 0.12, enter="stamp",
                dur_in=0.3))
    f.add(Layer(L.label("EPISODE 2  ·  THE DRAGON WANTS A PRENUP", L.font("bold", 38), L.WHITE, L.INK), 960, 640, rot=1,
                t0=t + 0.55, enter=("slide", "down"), dist=500))
    f.add(Layer(L.seal("龍", 70), 1500, 300, t0=t + 0.9, enter="stamp", dur_in=0.25))
    cams.append((C.end_card, C.total + 1, 1.0, 1.03, 960, 500))

    f.cam = anim.Camera(cams)
    captions(f, C)
    f.music = {"open": 0.0, "flash": S(2), "romance": S(3), "law": S(4), "run": w(5, "runs") - 0.05, "wait": S(6),
               "kai": S(7), "four": w(7, "four"), "wedding": S(8), "clauses": S(9), "cost": cut_t, "chose": S(11),
               "quote": S(12), "end": C.end_card, "total": C.total}
    return f


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {len(f.captions)} captions, {len(f.sfx)} sfx, {f.duration:.1f}s")
