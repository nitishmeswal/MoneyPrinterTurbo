"""Vox-style "file" cards for a series' mid-cuts (character / place / power intros), 1080x1920, built from the
voxstyle look kit (paper, torn photo prints, tape, labels, marker highlights, rubber stamps, grain).

    frames, audio = card(spec, stills, accent)   # list of PIL RGB frames (24 fps), float32 stereo 48 kHz
spec = dict(kicker, title, rows=[(LABEL, text)], seal, photo=[...]); stills = [paths]. Text is typeset, never generated.
"""
import math
import os
import sys

import numpy as np
from PIL import Image

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(os.path.join(REPO, "voxstyle", "engine"))   # append, never insert: voxstyle has its own render.py
import look as L  # noqa: E402

W, H, FPS, SR = 1080, 1920, 24, 48000
DUR = 5.4


def ease(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


def wrap(text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if L.text_img(t, fnt, pad=0).width > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = t
    return "\n".join(lines + [cur])


def _layers(spec, stills, accent):
    L.set_accent(accent)
    lay = {"bg": L.paper_bg(size=(W, H), seed=len(spec["title"]))}
    lay["kicker"] = L.label(spec["kicker"], L.font("mono", 40), fg=L.WHITE, bg=tuple(accent))
    lay["title"] = L.text_img(spec["title"], L.font("display", 150 if len(spec["title"]) < 12 else 118))
    photos = []
    n = len(stills)
    many = len(spec["rows"]) >= 4                 # 2026-12-01: the stamp landed on the last row of 4-5 row files
    pw = (620 if many else 760) if n == 1 else (420 if many else 500)
    for i, p in enumerate(stills):
        im = Image.open(p).convert("RGB")
        panel = L.photo_panel(im, pw, crop=(0.0, 0.16, 1.0, 0.60) if many else (0.0, 0.14, 1.0, 0.70), seed=7 + i)
        panel = panel.rotate((-3, 4)[i % 2], resample=Image.BICUBIC, expand=True)
        t = L.tape(170, 46, seed=i + 2).rotate((6, -5)[i % 2], expand=True)
        panel.alpha_composite(t, (panel.width // 2 - t.width // 2, 6))
        photos.append(panel)
    lay["photos"] = photos
    rows = []
    for lab, txt in spec["rows"]:
        lt = L.text_img(lab, L.font("bold", 50), fill=L.INK)
        hl = L.highlight(lt.width + 8, lt.height - 6, color=tuple(accent), seed=len(lab))
        vt = L.text_img(wrap(txt, L.font("type", 52), 920), L.font("type", 52), fill=L.INK, spacing=6)
        rows.append((hl, lt, vt))
    lay["rows"] = rows
    lay["stamp"] = L.stamp(spec["seal"].upper(), L.font("display", 60), color=tuple(accent), rot=-7)
    lay["grain"] = L.grain_frames(size=(W, H), n=3, strength=7)
    return lay


def card(spec, stills, accent=(224, 68, 43)):
    return list(card_frames(spec, stills, accent)), card_audio(spec)


def card_audio(spec):
    return _audio(len(spec["rows"]), int(DUR * FPS) / FPS)


def card_frames(spec, stills, accent=(224, 68, 43)):
    """Generator: one 1080x1920 RGB frame at a time (a whole card in memory would be ~800 MB)."""
    lay = _layers(spec, stills, accent)
    n = int(DUR * FPS)
    rows_y0 = 1250 if len(spec["rows"]) <= 3 else 1020 if len(spec["rows"]) == 4 else 960
    for f in range(n):
        t = f / FPS
        im = lay["bg"].copy()
        # kicker slides in from the left
        k = ease(t / 0.35)
        im.alpha_composite(lay["kicker"], (int(-lay["kicker"].width + (lay["kicker"].width + 70) * k), 140))
        # photos drop in
        ph = lay["photos"]
        total = sum(p.width for p in ph) - 60 * (len(ph) - 1)
        x = (W - total) // 2
        for i, p in enumerate(ph):
            e = ease((t - 0.15 - 0.18 * i) / 0.45)
            if e > 0:
                y = int(380 - 260 * (1 - e))
                q = p.copy()
                q.putalpha(q.getchannel("A").point(lambda a, e=e: int(a * e)))
                im.alpha_composite(q, (x, y))
            x += p.width - 60
        # title types on
        tt = lay["title"]
        c = ease((t - 0.35) / 0.7)
        if c > 0:
            wcut = max(1, int(tt.width * c))
            im.alpha_composite(tt.crop((0, 0, wcut, tt.height)), (70, 215))
        # rows: highlight sweeps, label, then value
        y = rows_y0
        for i, (hl, lt, vt) in enumerate(lay["rows"]):
            t0 = 1.25 + 0.55 * i
            e = ease((t - t0) / 0.3)
            if e > 0:
                im.alpha_composite(hl.crop((0, 0, max(1, int(hl.width * e)), hl.height)), (62, y - 6))
                im.alpha_composite(lt, (70, y))
                v = ease((t - t0 - 0.15) / 0.3)
                if v > 0:
                    q = vt.copy()
                    q.putalpha(q.getchannel("A").point(lambda a, v=v: int(a * v)))
                    im.alpha_composite(q, (70, y + lt.height + 4))
            y += lt.height + vt.height + 26
        # stamp slams in
        ts = 1.25 + 0.55 * len(lay["rows"]) + 0.25
        if t >= ts:
            s = lay["stamp"]
            sc = 1 + 0.6 * max(0.0, 1 - (t - ts) / 0.12)
            q = s.resize((int(s.width * sc), int(s.height * sc)), Image.BICUBIC)
            im.alpha_composite(q, (W - 60 - s.width - (q.width - s.width) // 2, min(H - s.height - 90, y + 10) - (q.height - s.height) // 2))
        im.alpha_composite(lay["grain"][f % 3])
        # slow push-in
        z = 1 + 0.03 * t / DUR
        if z > 1.001:
            cw, ch = int(W / z), int(H / z)
            im = im.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H), Image.BILINEAR)
        yield im.convert("RGB")


def _audio(nrows, dur):
    """Paper whoosh in, a tick per row, a stamp thud. Synthesised, quiet."""
    rng = np.random.default_rng(3)
    a = np.zeros(int(dur * SR), np.float32)

    def put(t, sig):
        i = int(t * SR)
        j = min(len(a), i + len(sig))
        a[i:j] += sig[: j - i]
    n = int(0.45 * SR)
    noise = rng.normal(0, 1, n).astype(np.float32)
    env = np.sin(np.linspace(0, math.pi, n)) ** 2
    lp = np.convolve(noise, np.ones(18) / 18, mode="same")
    put(0.0, lp * env * 0.35)
    for i in range(nrows):
        k = int(0.04 * SR)
        put(1.25 + 0.55 * i, rng.normal(0, 1, k).astype(np.float32) * np.exp(-np.linspace(0, 9, k)) * 0.18)
    ts = 1.25 + 0.55 * nrows + 0.25
    k = int(0.35 * SR)
    tt = np.linspace(0, 0.35, k)
    put(ts, (np.sin(2 * math.pi * 62 * tt) * np.exp(-tt * 14) * 0.7 + rng.normal(0, 1, k) * np.exp(-tt * 40) * 0.25).astype(np.float32))
    return np.stack([a, a], 1)


if __name__ == "__main__":   # preview: python voxcard.py out.jpg still.png
    spec = dict(kicker="RAKSHAK FILE #05", title="KITTU", seal="Gear badlo!",
                rows=[("ORIGIN", "naya hai shehar mein"), ("POWER", "TURBO"), ("WEAPON", "Wiper Blades")])
    fr, _ = card(spec, sys.argv[2:], (230, 50, 45))
    fr[-1].resize((540, 960)).save(sys.argv[1], quality=90)
