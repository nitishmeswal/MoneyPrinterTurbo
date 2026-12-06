"""memelive: "Famous Animal Memes, But They're Real Videos" - a 16:9 ~10 min compilation.

Every meme: our recreation of the iconic photo (Z-Image) is shown frozen with its Impact caption, then the photo comes
alive as one LTX-2.5 image-to-video take with its own sound. A `then` take starts on the exact last frame of the
first take, so the two play as one unbroken shot. Nothing is cut inside a meme.

    .venv\\Scripts\\python.exe memelive\\make.py stills [ids]        # 2 photo candidates per meme + contact pages
    .venv\\Scripts\\python.exe memelive\\make.py pick m05=b m12=b
    .venv\\Scripts\\python.exe memelive\\make.py reroll m05          # new photo seeds
    .venv\\Scripts\\python.exe memelive\\make.py clips [ids]         # LTX-2.5 video+audio, A then B (skips done)
    .venv\\Scripts\\python.exe memelive\\make.py reclip m05 [m05b]   # new motion seed (m05 = take A and its B)
    .venv\\Scripts\\python.exe memelive\\make.py qc                  # cuts / jitter / blur / Whisper per take
    .venv\\Scripts\\python.exe memelive\\make.py sheets              # 6 frames per take + QC numbers, for eyeballing
    .venv\\Scripts\\python.exe memelive\\make.py prompt m05
    .venv\\Scripts\\python.exe memelive\\make.py cut                 # 1920x1080 -> memelive/out/
"""
from __future__ import annotations

import difflib
import hashlib
import json
import os
import re
import subprocess
import sys
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "realdrama", "engine"))
import comfy  # noqa: E402
from memes import CAMS, MEMES  # noqa: E402

import imageio_ffmpeg  # noqa: E402

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
RAW = r"C:\AI\memelive-raw"                  # NVMe (D: is a slow HDD)
OUTDIR = os.path.join(HERE, "out")
W, H, FPS, SR = 1920, 1080, 24, 48000
CW, CH = 1280, 704                           # LTX clip size (12 GB budget: 7 s max at this size)
SW, SH = 1408, 768                           # Z-Image photo
FREEZE = 1.6                                 # seconds the photo is held with its caption
IMPACT = r"C:\Windows\Fonts\impact.ttf"
BOLD = r"C:\Windows\Fonts\seguibl.ttf"
EMOJI = r"C:\Windows\Fonts\seguiemj.ttf"
comfy.LTX_IMG_COMPRESSION = 10               # sharper, closer to the first frame (realdrama A/B, 2026-11-23)
IMG_STRENGTH = 1.0                           # lock frame 0 to the photo
BY_ID = {m["id"]: m for m in MEMES}

# QC limits (see qc()): a take that breaks any of them is flagged for reclip
CUT_RATIO, PULSE_MIN, DRIFT_MIN, WOBBLE_MAX, WHISPER_MIN = 5.0, 0.85, 0.45, 0.12, 0.6


# ------------------------------------------------------------------ state
class State:
    def __init__(self):
        os.makedirs(os.path.join(RAW, "stills"), exist_ok=True)
        os.makedirs(os.path.join(RAW, "clips"), exist_ok=True)
        self.p = os.path.join(RAW, "state.json")
        self.d = json.load(open(self.p)) if os.path.exists(self.p) else {}

    def save(self):
        json.dump(self.d, open(self.p, "w"), indent=1)

    def get(self, key, mid, default=0):
        return self.d.get(key, {}).get(mid, default)

    def bump(self, key, mid):
        self.d.setdefault(key, {})[mid] = self.get(key, mid) + 1
        self.save()


S = State()


def seed(key):
    return int(hashlib.md5(key.encode()).hexdigest()[:6], 16)


def cand(m, k):
    return os.path.join(RAW, "stills", f"{m['id']}_{k}.png")


def photo_of(m):
    return cand(m, S.get("pick", m["id"], "a"))


def clip_of(m, part="a"):
    return os.path.join(RAW, "clips", f"{m['id']}{'' if part == 'a' else 'b'}.mp4")


def last_frame_of(m):
    return os.path.join(RAW, "clips", f"{m['id']}_last.png")


def takes(m):
    """[(key, part, spec)] - spec has act/sound/lines/sec."""
    t = [(m["id"], "a", m)]
    if m.get("then"):
        t.append((m["id"] + "b", "b", m["then"]))
    return t


# ------------------------------------------------------------------ prompts
def still_prompt(m):
    return f"{CAMS[m['cam']]['still']} In the frame: {m['photo']}"


def av_prompt(m, spec):
    p = [CAMS[m["cam"]]["motion"],
         "One continuous unbroken shot that starts exactly on the given first frame and keeps the same framing.",
         spec["act"]]
    lines = spec.get("lines", [])
    for who, voice, text, how in lines:
        p.append(f'{who} says ({how}), in {voice}: "{text}"')
    p.append(f"Audio: {spec['sound']}.")
    if lines:
        p.append("That is the only human speech, clear and close to the microphone; the speaker stays out of view.")
    else:
        p.append("Nobody speaks; there is no human voice at all.")
    p.append("Animals make only real animal sounds and never talk. Every sound comes from the scene itself and "
             "there is no background score. The animal keeps exactly the same face, fur, markings and size from the "
             "first frame to the last, with real anatomy and natural, physically plausible movement at real-time "
             "speed. Only what is already in the first frame appears in the shot. It looks like a genuine viral "
             "clip with a clean, sharp picture.")
    return " ".join(p)


# ------------------------------------------------------------------ stills
def stage_stills(only=None):
    comfy.free()
    for m in MEMES:
        if only and m["id"] not in only:
            continue
        r = S.get("reroll", m["id"])
        for k, off in (("a", 0), ("b", 1)):
            p = cand(m, k)
            if not os.path.exists(p):
                t0 = time.time()
                comfy.still(still_prompt(m), p, w=SW, h=SH, seed=seed(m["id"]) * 7 + off + 101 * r)
                print(f"  still {m['id']}_{k} in {time.time() - t0:.0f}s", flush=True)
    contact()


def contact(per_page=14):
    tw, th = 400, 218
    f = ImageFont.truetype(BOLD, 20)
    pages = [MEMES[i:i + per_page] for i in range(0, len(MEMES), per_page)]
    for pi, page in enumerate(pages):
        rows = (len(page) + 1) // 2
        sheet = Image.new("RGB", (tw * 4 + 30, rows * (th + 34) + 10), (22, 22, 22))
        d = ImageDraw.Draw(sheet)
        for i, m in enumerate(page):
            x0, y0 = (i % 2) * (tw * 2 + 30), (i // 2) * (th + 34) + 6
            pk = S.get("pick", m["id"], "a")
            d.text((x0 + 6, y0), f"{m['id']} {m['title']}  [{pk}]", font=f, fill=(255, 225, 70))
            for j, k in enumerate("ab"):
                p = cand(m, k)
                if os.path.exists(p):
                    sheet.paste(Image.open(p).convert("RGB").resize((tw - 6, th - 6)), (x0 + j * tw + 3, y0 + 28))
                d.text((x0 + j * tw + 10, y0 + 32), k, font=f, fill="white", stroke_width=3, stroke_fill="black")
        path = os.path.join(RAW, f"contact{pi + 1}.jpg")
        sheet.save(path, quality=88)
        print("  contact:", path)


# ------------------------------------------------------------------ clips
def read_frames(path, w=CW, h=CH, vf=None):
    cmd = [FFMPEG, "-v", "error", "-i", path]
    if vf:
        cmd += ["-vf", vf]
    p = subprocess.run(cmd + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.uint8).reshape(-1, h, w, 3)


def save_last_frame(m):
    fr = read_frames(clip_of(m))
    Image.fromarray(fr[-1]).save(last_frame_of(m))


def render(m, part, spec):
    out = clip_of(m, part)
    first = photo_of(m) if part == "a" else last_frame_of(m)
    if part == "b" and not os.path.exists(first):
        save_last_frame(m)
    key = m["id"] + ("" if part == "a" else "b")
    sd = seed(key) + 977 * S.get("reclip", key)
    secs = min(7, spec.get("sec", 7))
    t0 = time.time()
    for attempt in range(3):
        try:
            comfy.av_clip(first, av_prompt(m, spec), out, seconds=secs, seed=sd, w=CW, h=CH,
                          img_strength=IMG_STRENGTH)
            break
        except RuntimeError as e:
            if ("VRAM" not in str(e) and "out of memory" not in str(e).lower()) or attempt == 2:
                raise
            print(f"  {key}: out of VRAM at {secs}s, retrying", flush=True)
            comfy.restart()
            if attempt == 1:
                secs = max(5, secs - 1)
    print(f"  take {key}  {secs}s in {time.time() - t0:.0f}s", flush=True)
    if part == "a" and m.get("then"):
        save_last_frame(m)


def stage_clips(only=None):
    todo = []
    for m in MEMES:
        for key, part, spec in takes(m):
            if (not only or key in only or m["id"] in only) and not os.path.exists(clip_of(m, part)):
                todo.append((m, part, spec))
    if not todo:
        print("  nothing to render")
        return
    comfy.free()
    comfy.encode(comfy.LTX_NEG)
    for m, part, spec in todo:
        comfy.encode(av_prompt(m, spec))
    comfy.free()                                              # the 14.6 GB text encoder must be gone before sampling
    for m, part, spec in todo:
        if part == "b" and not os.path.exists(clip_of(m, "a")):
            continue
        render(m, part, spec)


# ------------------------------------------------------------------ QC
def clip_audio(path, sr=SR, ch=2):
    p = subprocess.run([FFMPEG, "-v", "error", "-i", path, "-vn", "-ac", str(ch), "-ar", str(sr), "-f", "f32le", "-"],
                       capture_output=True, check=True)
    a = np.frombuffer(p.stdout, np.float32)
    return a.reshape(-1, ch) if ch > 1 else a


_wm = None


def listen(path):
    global _wm
    if _wm is None:
        from faster_whisper import WhisperModel
        _wm = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=8)
    segs, _ = _wm.transcribe(clip_audio(path, 16000, 1), language="en", word_timestamps=True, vad_filter=True)
    return [(w.start, w.end, w.word.strip()) for s in segs for w in (s.words or [])]


NUM = {"forty": "40", "five": "5"}


def norm(t):
    return [NUM.get(w, w) for w in re.sub(r"[^a-z0-9' ]", " ", t.lower()).split()]


def lap(g):
    """Variance of the Laplacian = sharpness."""
    l = -4 * g[1:-1, 1:-1] + g[:-2, 1:-1] + g[2:, 1:-1] + g[1:-1, :-2] + g[1:-1, 2:]
    return float(l.var())


def shift(a, b):
    """Global translation between two grey frames (phase correlation), in pixels."""
    A, B = np.fft.fft2(a), np.fft.fft2(b)
    r = A * np.conj(B)
    r /= np.abs(r) + 1e-9
    c = np.abs(np.fft.ifft2(r))
    y, x = np.unravel_index(np.argmax(c), c.shape)
    h, w = a.shape
    return (y - h if y > h // 2 else y), (x - w if x > w // 2 else x)


def video_qc(path):
    fr = read_frames(path, 640, 352, vf="scale=640:352:flags=area").astype(np.float32)
    g = fr.mean(3)
    n = len(g)
    # 1. invented cuts: one frame-to-frame change far bigger than the clip's normal motion,
    #    and the picture after it does not resemble the picture before it
    d = np.abs(np.diff(g[:, ::4, ::4], axis=0)).mean((1, 2))
    med = max(np.median(d), 0.6)
    cut_at, cut_ratio = None, float(d.max() / med)
    if cut_ratio > CUT_RATIO:
        i = int(d.argmax())
        h0 = np.histogram(fr[max(0, i - 2)], 32, (0, 255))[0].astype(float)
        h1 = np.histogram(fr[min(n - 1, i + 3)], 32, (0, 255))[0].astype(float)
        corr = float(np.corrcoef(h0, h1)[0, 1])
        cut_at = (round(i / FPS, 2), round(corr, 2))
    # 2. sharpness per frame: decode pulse (every 8th frame), drift from the first frame, flicker
    s = np.array([lap(x) for x in g])
    base = np.array([i % 8 == 0 for i in range(n)])
    pulse = float(s[base][1:].mean() / max(s[~base].mean(), 1e-6)) if base.sum() > 2 else 1.0
    drift = float(np.median(s[n // 3:]) / max(s[:3].mean(), 1e-6))
    k = 7
    smooth = np.convolve(np.pad(s, k // 2, mode="edge"), np.ones(k) / k, mode="valid")
    flicker = float(np.abs(s - smooth).mean() / max(s.mean(), 1e-6))
    # 3. wobble: frame-to-frame global shift that is not part of a smooth move
    sh = np.array([shift(g[i], g[i + 1]) for i in range(0, n - 1)], float)
    path_ = np.cumsum(sh, 0)
    sm = np.stack([np.convolve(np.pad(path_[:, j], 6, mode="edge"), np.ones(13) / 13, mode="valid") for j in (0, 1)], 1)
    wobble = float(np.sqrt(((path_ - sm) ** 2).sum(1)).mean())
    return dict(frames=n, cut_ratio=round(cut_ratio, 1), cut_at=cut_at, pulse=round(pulse, 2),
                drift=round(drift, 2), flicker=round(flicker, 3), wobble=round(wobble, 2))


def qc_flags(r):
    f = []
    if r.get("cut_at") and r["cut_at"][1] < 0.9:
        f.append(f"CUT@{r['cut_at'][0]}s")
    elif r.get("cut_at"):
        f.append(f"jump@{r['cut_at'][0]}s?")
    if r["pulse"] < PULSE_MIN:
        f.append("PULSE")
    if r["drift"] < DRIFT_MIN:
        f.append("BLUR")
    if r["flicker"] > WOBBLE_MAX:
        f.append("FLICKER")
    if r["wobble"] > 1.5:
        f.append("WOBBLE")
    if r["whisper"] < WHISPER_MIN:
        f.append("LINE")
    return f


def stage_qc(quiet=False):
    path = os.path.join(RAW, "qc.json")
    res = json.load(open(path)) if os.path.exists(path) else {}
    for m in MEMES:
        for key, part, spec in takes(m):
            p = clip_of(m, part)
            if not os.path.exists(p):
                continue
            mt = os.path.getmtime(p)
            if res.get(key, {}).get("mtime") == mt:
                continue
            r = video_qc(p)
            words = listen(p)
            heard = " ".join(w for _, _, w in words)
            want = " ".join(l[2] for l in spec.get("lines", []))
            if want:
                r["whisper"] = round(difflib.SequenceMatcher(None, norm(want), norm(heard)).ratio(), 2)
            else:
                r["whisper"] = 1.0 if len(norm(heard)) <= 2 else 0.4
            r.update(mtime=mt, want=want, heard=heard)
            res[key] = r
            json.dump(res, open(path, "w"), indent=1)
    if not quiet:
        bad = 0
        for m in MEMES:
            for key, part, spec in takes(m):
                r = res.get(key)
                if not r:
                    continue
                fl = qc_flags(r)
                bad += bool(fl)
                print(f"  {key:5s} cut {r['cut_ratio']:5.1f} pulse {r['pulse']:.2f} drift {r['drift']:.2f} "
                      f"flick {r['flicker']:.3f} wob {r['wobble']:.2f} line {r['whisper']:.2f}  "
                      f"{' '.join(fl) or 'ok'}" + (f"   heard: {r['heard'][:70]}" if 'LINE' in fl else ""))
        print(f"  {bad} flagged")
    return res


def stage_sheets(per_page=10):
    res = stage_qc(quiet=True)
    rows = [(m, key, part) for m in MEMES for key, part, _ in takes(m) if os.path.exists(clip_of(m, part))]
    tw, th, nf = 300, 165, 6
    f = ImageFont.truetype(BOLD, 18)
    for pi in range(0, len(rows), per_page):
        page = rows[pi:pi + per_page]
        sheet = Image.new("RGB", (tw * nf + 10, len(page) * (th + 30) + 10), (22, 22, 22))
        d = ImageDraw.Draw(sheet)
        for i, (m, key, part) in enumerate(page):
            fr = read_frames(clip_of(m, part), 320, 176, vf="scale=320:176")
            idx = np.linspace(0, len(fr) - 1, nf).astype(int)
            y0 = i * (th + 30) + 6
            r = res.get(key, {})
            fl = " ".join(qc_flags(r)) if r else "?"
            d.text((6, y0), f"{key} {m['title']}   {fl or 'ok'}", font=f, fill=(255, 225, 70) if fl else (150, 255, 150))
            for j, k in enumerate(idx):
                sheet.paste(Image.fromarray(fr[k]).resize((tw - 4, th - 4)), (5 + j * tw, y0 + 26))
        p = os.path.join(RAW, f"sheet{pi // per_page + 1}.jpg")
        sheet.save(p, quality=86)
        print("  sheet:", p)


# ------------------------------------------------------------------ cut: overlays
def font(size, path=BOLD):
    return ImageFont.truetype(path, size)


def impact_line(d, text, y, size):
    f = font(size, IMPACT)
    while f.getlength(text) > W * 0.92 and size > 40:
        size -= 6
        f = font(size, IMPACT)
    x = (W - f.getlength(text)) / 2
    d.text((x, y), text, font=f, fill="white", stroke_width=max(4, size // 14), stroke_fill="black")
    return size


def caption_img(m):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if m["top"]:
        impact_line(d, m["top"], 26, 112)
    if m["bot"]:
        f = font(112, IMPACT)
        size = 112
        while f.getlength(m["bot"]) > W * 0.92 and size > 40:
            size -= 6
            f = font(size, IMPACT)
        impact_line(d, m["bot"], H - 40 - int(size * 1.2), size)
    return im


def tag_img(n, title):
    f, fn = font(44), font(44)
    num = f"#{n}"
    wn, wt = fn.getlength(num), f.getlength(title)
    im = Image.new("RGBA", (int(wn + wt + 92), 84), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, 83), 22, fill=(16, 16, 16, 205))
    d.rounded_rectangle((10, 12, 30 + wn, 71), 16, fill=(255, 214, 10, 255))
    d.text((20, 13), num, font=fn, fill=(16, 16, 16))
    d.text((wn + 52, 13), title, font=f, fill="white")
    return im


def premul(im):
    a = np.asarray(im, np.float32) / 255.0
    return a[..., :3] * a[..., 3:4], a[..., 3:4]


def over(frame_u8, layer, alpha=1.0):
    rgb, a = layer
    fr = frame_u8.astype(np.float32) / 255
    out = fr * (1 - a * alpha) + rgb * alpha
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)


def place(layer_im, x, y):
    full = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    full.alpha_composite(layer_im, (x, y))
    return premul(full)


def crash_zoom(fr, z, cx=0.5, cy=0.45):
    if z <= 1.001:
        return fr
    im = Image.fromarray(fr)
    w, h = W / z, H / z
    x0 = min(max(cx * W - w / 2, 0), W - w)
    y0 = min(max(cy * H - h / 2, 0), H - h)
    return np.asarray(im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h)))


# ------------------------------------------------------------------ cut: sound design
def shutter():
    n = int(0.16 * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(7)
    noise = rng.standard_normal(n)
    env = np.exp(-t * 90) + 0.7 * np.exp(-np.maximum(t - 0.07, 0) * 120) * (t > 0.07)
    hp = np.diff(noise, prepend=0)
    return np.stack([hp * env * 0.22] * 2, 1)


def sting():
    """Original three-note dramatic synth stab (two short, one long), for the zoom meme."""
    out = []
    for f, dur in ((146.8, 0.28), (146.8, 0.28), (138.6, 1.5)):
        t = np.arange(int(dur * SR)) / SR
        saw = sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, 9))
        env = np.minimum(t / 0.015, 1) * np.exp(-t * (0.9 if dur > 1 else 4))
        trem = 1 + 0.08 * np.sin(2 * np.pi * 5.5 * t)
        out.append(saw * env * trem * 0.18)
        out.append(np.zeros(int(0.05 * SR)))
    a = np.concatenate(out)
    return np.stack([a, a], 1)


def level(a):
    m = a.mean(1)
    win = SR // 20
    n = len(m) // win
    if n == 0:
        return a
    rms = np.sqrt((m[:n * win].reshape(n, win) ** 2).mean(1))
    ref = np.percentile(rms, 85)
    return a * float(np.clip(0.12 / max(ref, 1e-4), 0.5, 3.0))


def fit(a, nframes):
    n = nframes * (SR // FPS)
    return np.pad(a, ((0, max(0, n - len(a))), (0, 0)))[:n].copy()


def fade(a, ms=12):
    k = min(len(a) // 2, int(ms / 1000 * SR))
    if k:
        a[:k] *= np.linspace(0, 1, k)[:, None]
        a[-k:] *= np.linspace(1, 0, k)[:, None]
    return a


# ------------------------------------------------------------------ cut
VF = f"scale=1964:1080:flags=lanczos,crop={W}:{H},unsharp=5:5:0.45:5:5:0"


def stage_cut(only=None):
    memes = [m for m in MEMES if os.path.exists(clip_of(m)) and (not only or m["id"] in only)]
    missing = [m["id"] for m in MEMES if m not in memes]
    if missing:
        print("  skipping (no take yet):", " ".join(missing))
    os.makedirs(OUTDIR, exist_ok=True)
    out = os.path.join(OUTDIR, "famous-animal-memes-real-life.mp4")
    wav = os.path.join(RAW, "mix.wav")
    spf = SR // FPS
    fz = int(FREEZE * FPS)

    # ---- pass 1: audio + frame plan
    plan, auds = [], []
    intro_n = int(3.0 * FPS)
    auds.append(np.zeros((intro_n * spf, 2), np.float32))
    for i, m in enumerate(memes):
        parts = [clip_of(m)] + ([clip_of(m, "b")] if m.get("then") and os.path.exists(clip_of(m, "b")) else [])
        segs = []
        a_frz = np.zeros((fz * spf, 2), np.float32)
        sh = shutter()
        a_frz[:len(sh)] += sh
        auds.append(a_frz)
        for j, p in enumerate(parts):
            a = level(clip_audio(p))
            n = int(round(len(a) / SR * FPS))
            a = fade(fit(a, n))
            if j:                                              # the B take repeats A's last frame: drop it
                a = a[spf:]
                n -= 1
            if m.get("sting") and j == 0:
                st = sting()
                a[:len(st)] = a[:len(st)] * 0.5 + st[:len(a)]
            auds.append(a)
            segs.append((p, n, j))
        plan.append((i + 1, m, segs))
    outro_n = int(3.2 * FPS)
    auds.append(np.zeros((outro_n * spf, 2), np.float32))
    aud = np.concatenate(auds)
    aud = np.tanh(aud * 1.1) / np.tanh(1.1)
    import scipy.io.wavfile as wf
    wf.write(wav, SR, (np.clip(aud, -1, 1) * 32767).astype(np.int16))

    enc = subprocess.Popen([FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                            "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
                            "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    write = lambda fr: enc.stdin.write(np.ascontiguousarray(fr).tobytes())   # noqa: E731

    # ---- intro: title over the first photo, darkened and blurred
    first = read_frames(clip_of(memes[0]), W, H, vf=VF)[0]
    bg = np.asarray(Image.fromarray(first).filter(ImageFilter.GaussianBlur(18)), np.float32) * 0.45
    t = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    impact_line(d, "FAMOUS ANIMAL MEMES", 330, 150)
    impact_line(d, "BUT THEY'RE REAL VIDEOS", 520, 132)
    sub = font(48)
    s = f"{len(memes)} memes, brought to life"
    d.text(((W - sub.getlength(s)) / 2, 720), s, font=sub, fill=(255, 214, 10), stroke_width=4, stroke_fill="black")
    tl = premul(t)
    for k in range(intro_n):
        a = min(1, k / 8) * min(1, (intro_n - k) / 6)
        write(over(bg.astype(np.uint8), tl, a))

    thumbs, total = [], intro_n
    for n_, m, segs in plan:
        cap = premul(caption_img(m))
        tag = tag_img(n_, m["title"])
        tagl = place(tag, 40, H - 84 - 40) if not m["bot"] else place(tag, 40, 40 + (150 if m["top"] else 0))
        tag_hold = int(3.0 * FPS)
        # freeze on the take's own first frame, so the photo and the video are the same picture
        frames0 = None
        k_global = 0
        for p, n, j in segs:
            fr = read_frames(p, W, H, vf=VF)
            if j:
                fr = fr[1:]
            fr = fr[:n]
            if j == 0:
                frames0 = fr[0]
                for k in range(fz):
                    f_ = frames0
                    if k < 4:                                     # shutter flash
                        f_ = (f_.astype(np.float32) * (1 - (0.85 - 0.2 * k)) + 255 * (0.85 - 0.2 * k)).astype(np.uint8)
                    capa = 1.0 if k < fz - 6 else (fz - k) / 6
                    f_ = over(f_, cap, capa)
                    f_ = over(f_, tagl, min(1, k / 5))
                    write(f_)
                total += fz
            for k in range(len(fr)):
                f_ = fr[k]
                if m.get("sting") and j == 0:
                    tt = k / FPS
                    z = 1 + 0.75 * min(max((tt - 0.35) / 0.25, 0), 1) ** 2
                    f_ = crash_zoom(f_, z)
                if k_global < tag_hold:
                    f_ = over(f_, tagl, min(1, (tag_hold - k_global) / 8))
                write(f_)
                if j == 0 and k == len(fr) // 2:
                    thumbs.append(Image.fromarray(f_).resize((W // 6, H // 6)))
                k_global += 1
            total += len(fr)
        print(f"  #{n_:02d} {m['id']} {m['title']}  ({total / FPS / 60:.1f} min)", flush=True)

    # ---- outro
    last = np.asarray(Image.fromarray(fr[-1]).filter(ImageFilter.GaussianBlur(14)), np.float32) * 0.45
    t = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    impact_line(d, "WHICH ONE GOT YOU?", 380, 140)
    s = "Tell us in the comments"
    d.text(((W - sub.getlength(s)) / 2, 580), s, font=sub, fill=(255, 214, 10), stroke_width=4, stroke_fill="black")
    tl = premul(t)
    for k in range(outro_n):
        write(over(last.astype(np.uint8), tl, min(1, k / 8)))
    total += outro_n
    enc.stdin.close()
    enc.wait()
    cols = 8
    sheet = Image.new("RGB", (W // 6 * cols, H // 6 * ((len(thumbs) + cols - 1) // cols)))
    for i, th in enumerate(thumbs):
        sheet.paste(th, ((i % cols) * W // 6, (i // cols) * H // 6))
    sheet.save(os.path.join(OUTDIR, "famous-animal-memes-sheet.jpg"), quality=86)
    print(f"  -> {out}  {total / FPS / 60:.2f} min")


def stage_preview(mid):
    """One frozen photo with its caption + tag, to check the overlay layout."""
    m = BY_ID[mid]
    bg = Image.open(photo_of(m)).convert("RGB").resize((W, int(W * SH / SW))).crop((0, 0, W, H))
    im = bg.convert("RGBA")
    im.alpha_composite(caption_img(m))
    tag = tag_img(MEMES.index(m) + 1, m["title"])
    im.alpha_composite(tag, (40, H - 124) if not m["bot"] else (40, 40 + (150 if m["top"] else 0)))
    p = os.path.join(RAW, f"preview_{mid}.jpg")
    im.convert("RGB").save(p, quality=90)
    print("  preview:", p)


# ------------------------------------------------------------------ cli
def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    cmd, *rest = sys.argv[1:] or ["help"]
    if cmd == "stills":
        stage_stills(rest or None)
    elif cmd == "contact":
        contact()
    elif cmd == "pick":
        for kv in rest:
            k, v = kv.split("=")
            S.d.setdefault("pick", {})[k] = v
        S.save()
        contact()
    elif cmd == "reroll":
        for mid in rest:
            for k in "ab":
                if os.path.exists(cand(BY_ID[mid], k)):
                    os.remove(cand(BY_ID[mid], k))
            S.bump("reroll", mid)
        stage_stills(rest)
    elif cmd == "clips":
        stage_clips(rest or None)
    elif cmd == "reclip":
        for key in rest:
            m = BY_ID[key.rstrip("b")]
            parts = ["b"] if key.endswith("b") else ["a", "b"]
            for part in parts:
                k2 = m["id"] + ("" if part == "a" else "b")
                if os.path.exists(clip_of(m, part)):
                    os.remove(clip_of(m, part))
                    if part == "a" or key.endswith("b"):
                        S.bump("reclip", k2)
            if os.path.exists(last_frame_of(m)) and "a" in parts:
                os.remove(last_frame_of(m))
        stage_clips(rest)
    elif cmd == "qc":
        stage_qc()
    elif cmd == "sheets":
        stage_sheets()
    elif cmd == "prompt":
        for mid in rest:
            m = BY_ID[mid]
            print(f"[{mid}] still: {still_prompt(m)}\n")
            for key, part, spec in takes(m):
                print(f"[{key}] av ({spec.get('sec', 7)}s): {av_prompt(m, spec)}\n")
    elif cmd == "preview":
        for mid in rest:
            stage_preview(mid)
    elif cmd == "cut":
        stage_cut(rest or None)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
