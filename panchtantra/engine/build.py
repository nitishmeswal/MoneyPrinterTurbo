"""Build Panchtantra videos from the storybook + generated illustrations.

  D:\\panchtantra-env\\Scripts\\python.exe panchtantra\\engine\\build.py voices s01-s60,y01-y12   synthesise + cache narration
  D:\\panchtantra-env\\Scripts\\python.exe panchtantra\\engine\\build.py video s01-s10            render videos
  D:\\panchtantra-env\\Scripts\\python.exe panchtantra\\engine\\build.py preview s01 out.png 1 9 30 58
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
import wave
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

import music  # noqa: E402
import voice  # noqa: E402
from jobs import expand  # noqa: E402
from stories import ALL  # noqa: E402

SR = voice.SR
RAW = os.environ.get("PANCH_RAW", r"D:\panchtantra-raw")
IMG = os.path.join(RAW, "img")
OUT = os.path.join(ROOT, "out")

OPENER = ("Long, long ago, in ancient India, a wise teacher named Vishnu Sharma told wonderful stories to three young "
          "princes, to teach them how to live wisely. These are the tales of the Panchtantra.")
CLOSER = "Until next time, sleep well, and stay wise."
SHORT_MAX = 59.0


# ------------------------------------------------------------------ captions
def _tokens(text):
    return text.split()


def _norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def align(text, words, dur):
    """Map display tokens (with punctuation) onto TTS word timings."""
    toks = _tokens(text)
    if len(words) == len(toks):
        return [(w0, w1, tok) for (w0, w1, _), tok in zip(words, toks)]
    out, j = [], 0
    for tok in toks:
        n = _norm(tok)
        hit = None
        for k in range(j, min(j + 4, len(words))):
            if _norm(words[k][2]) and (_norm(words[k][2]) in n or n in _norm(words[k][2])):
                hit = k
                break
        if hit is not None:
            out.append((words[hit][0], words[hit][1], tok))
            j = hit + 1
        else:
            prev = out[-1][1] if out else 0.0
            out.append((prev, prev + 0.25, tok))
    # keep it monotonic and inside the clip
    fixed, last = [], 0.0
    for w0, w1, tok in out:
        w0 = max(w0, last)
        w1 = max(w1, w0 + 0.08)
        fixed.append((w0, min(w1, dur), tok))
        last = w0
    return fixed


def chunks(aligned, max_words, t_off):
    """Split a line's words into caption groups, breaking after punctuation."""
    groups, cur = [], []
    for w0, w1, tok in aligned:
        cur.append((w0 + t_off, w1 + t_off, tok))
        if len(cur) >= max_words or (tok[-1] in ".,!?;:" and len(cur) >= max(2, max_words // 2)):
            groups.append(cur)
            cur = []
    if cur:
        if groups and len(cur) <= 1:
            groups[-1] += cur
        else:
            groups.append(cur)
    return groups


# ------------------------------------------------------------------ assembly
def lines_for(st, rate):
    if st.kind == "short":
        lines = [("hook", 0, st.hook)] + [("scene", i, n) for i, n in enumerate(st.narration())]
        lines.append(("moral", None, "Moral of the story: " + st.moral))
    else:
        lines = [("open", 0, OPENER), ("open", 0, st.intro)]
        lines += [("scene", i, n) for i, n in enumerate(st.narration())]
        lines.append(("moral", None, f"And that was the story of {st.title}. The moral of the story: {st.moral}"))
        lines.append(("close", None, CLOSER))
    return [(kind, idx, text, *voice.say(text, rate)) for kind, idx, text in lines]


def plan(st):
    short = st.kind == "short"
    rates = ["+0%", "+5%", "+10%"] if short else ["-10%"]
    for rate in rates:
        L = lines_for(st, rate)
        gap_line, gap_scene = (0.3, 0.55) if short else (0.55, 1.1)
        t = 0.6
        placed = []
        prev_idx = None
        for kind, idx, text, x, words in L:
            if placed:
                t += gap_scene if (kind != prev_kind or idx != prev_idx) else gap_line
            placed.append((kind, idx, text, x, words, t))
            t += len(x) / SR
            prev_kind, prev_idx = kind, idx
        end = t + (1.9 if short else 3.2)
        if not short or end <= SHORT_MAX:
            break
    return placed, end, rate


def build_timeline(st, placed, end):
    from render import Cap, Seg, Timeline
    short = st.kind == "short"
    W, H = (1080, 1920) if short else (1920, 1080)
    tl = Timeline(W, H, end, cap_style="short" if short else "long")
    seed = zlib.crc32(st.id.encode())
    motions = ["in", "up", "in_left", "out", "down", "in_right"] if short else ["in", "right", "out", "in_left", "left", "in_right", "up"]
    # scene starts
    starts = {}
    for kind, idx, text, x, words, t in placed:
        if kind in ("scene", "hook", "open") and idx is not None and idx not in starts:
            starts[idx] = t - (0.6 if idx == 0 else 0.35)
    moral_t = next(t for kind, idx, text, x, words, t in placed if kind == "moral")
    n = len(st.scenes)
    for i in range(n):
        t0 = 0.0 if i == 0 else starts[i]
        t1 = starts[i + 1] if i + 1 < n else moral_t - 0.4
        img = os.path.join(IMG, f"{st.id}__sc{i + 1:02d}.png")
        tl.segs.append(Seg(img, t0, t1, motions[(i + seed) % len(motions)]))
    last = os.path.join(IMG, f"{st.id}__sc{n:02d}.png")
    tl.segs.append(Seg(last, moral_t - 0.4, end, "still", blur=True))
    tl.card = (moral_t - 0.1, end, "Moral of the Story", st.moral)
    if short:
        tl.title = (0.0, max(3.2, starts.get(1, 4) - 0.2) if False else 3.4, "Panchtantra", st.title, "short")
    else:
        first_scene = next(t for kind, idx, text, x, words, t in placed if kind == "scene")
        tl.title = (0.0, first_scene - 0.5, "Tales of the Panchtantra", st.title, "long")
    # captions (not over the moral card text, which is on screen)
    for kind, idx, text, x, words, t in placed:
        if kind == "moral":
            continue
        if kind == "open" and not short:
            continue                                        # the title card carries the opening
        al = align(text, words, len(x) / SR)
        for g in chunks(al, 4 if short else 9, t):
            tl.caps.append(Cap(g[0][0], g[-1][1] + 0.25, g))
    tl.caps.sort(key=lambda c: c.t0)
    for a, b in zip(tl.caps, tl.caps[1:]):                  # no overlap
        a.t1 = min(a.t1, b.t0)
    return tl


def mix_audio(st, placed, end, tl, path):
    n = int(SR * (end + 1))
    vox = np.zeros(n, dtype=np.float32)
    for kind, idx, text, x, words, t in placed:
        a = int(t * SR)
        vox[a:a + len(x)] += x[: n - a]
    marks = [s.t0 for s in tl.segs[1:]]
    bed = music.bed(end + 1, seed=zlib.crc32(st.id.encode()) % 997, marks=marks)[:n]
    env = np.abs(vox)
    k = int(SR * 0.3)
    cs = np.cumsum(np.concatenate([np.zeros(k), env.astype(np.float64), np.zeros(k)]))
    env = ((cs[2 * k:] - cs[:-2 * k]) / (2 * k))[:n]
    duck = 1.0 - 0.62 * np.clip(env * 12, 0, 1)
    peak = np.abs(bed).max() or 1
    level = 0.30 if st.kind == "short" else 0.26
    out = np.stack([vox, vox], 1) * 0.92 + bed / peak * level * duck[:, None]
    out = np.tanh(out * 1.05) * 0.97
    pcm = (np.clip(out, -1, 1) * 32000).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def build(sid, preview=None):
    from render import render
    st = ALL[sid]
    placed, end, rate = plan(st)
    tl = build_timeline(st, placed, end)
    missing = [s.img for s in tl.segs if not os.path.exists(s.img)]
    if missing:
        print(f"{sid}: missing {len(missing)} images, skipped", flush=True)
        return None
    if preview is not None:
        return render(tl, None, None, preview_times=preview)
    sub = "shorts" if st.kind == "short" else "youtube"
    os.makedirs(os.path.join(OUT, sub), exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "-", st.title.lower()).strip("-")
    out = os.path.join(OUT, sub, f"{sid}-{slug}.mp4")
    wav = os.path.join(RAW, f"{sid}.wav")
    mix_audio(st, placed, end, tl, wav)
    t0 = time.time()
    render(tl, wav, out)
    print(f"{sid}: {end:6.1f}s  rate {rate}  rendered in {time.time() - t0:5.1f}s -> {out}", flush=True)
    return dict(id=sid, title=st.title, seconds=round(end, 1), file=out, moral=st.moral, kind=st.kind)


if __name__ == "__main__":
    cmd, ids = sys.argv[1], expand(sys.argv[2])
    if cmd == "voices":
        for sid in ids:
            placed, end, rate = plan(ALL[sid])
            print(f"{sid}: {end:6.1f}s at {rate}  ({ALL[sid].title})", flush=True)
    elif cmd == "video":
        made = []
        for sid in ids:
            r = build(sid)
            if r:
                made.append(r)
        log = os.path.join(OUT, "built.json")
        old = json.load(open(log)) if os.path.exists(log) else {}
        old.update({m["id"]: m for m in made})
        json.dump(old, open(log, "w"), indent=1)
    elif cmd == "preview":
        out = sys.argv[3]
        times = [float(v) for v in sys.argv[4:]]
        from PIL import Image
        frames = build(ids[0], preview=times)
        w, h = frames[0].size
        sc = 360 / h
        tw, th = int(w * sc), 360
        sheet = Image.new("RGB", (tw * min(4, len(frames)), th * ((len(frames) + 3) // 4)))
        for i, f in enumerate(frames):
            sheet.paste(f.resize((tw, th), Image.LANCZOS), ((i % 4) * tw, (i // 4) * th))
        sheet.save(out)
        print(out)
