"""animalcam: "Ranking The Funniest AI ___ Videos" shorts — fake doorbell / CCTV / bodycam clips of animals.

Picture AND sound of every clip come from one LTX-2.5 generation (barks, crashes, the unseen owner's voice).
Nothing is added in post except the ranking overlay (title, 5..1 list, cam timestamp, "comment your favorite").

    .venv\\Scripts\\python.exe animalcam\\make.py <short|all> stills          # 2 first-frame candidates per clip + contact.jpg
    .venv\\Scripts\\python.exe animalcam\\make.py dogs pick d5=b d2=b
    .venv\\Scripts\\python.exe animalcam\\make.py dogs reroll d5             # new still seeds
    .venv\\Scripts\\python.exe animalcam\\make.py dogs crop d2=0.2           # zoom past a camera drawn on the ceiling
    .venv\\Scripts\\python.exe animalcam\\make.py <short|all> clips [ids]    # LTX-2.5 video+audio (skips done)
    .venv\\Scripts\\python.exe animalcam\\make.py dogs reclip d4             # new motion seed
    .venv\\Scripts\\python.exe animalcam\\make.py <short|all> check          # Whisper: line spoken? animals silent?
    .venv\\Scripts\\python.exe animalcam\\make.py dogs prompt d1             # print the LTX prompt
    .venv\\Scripts\\python.exe animalcam\\make.py dogs overlay              # overlay preview PNG (no clips needed)
    .venv\\Scripts\\python.exe animalcam\\make.py <short|all> cut            # 1080x1920 seamless-loop short -> animalcam/out/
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
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "realdrama", "engine"))
import comfy  # noqa: E402
from shorts import CAMS, SHORTS, SPEAK_RULE  # noqa: E402

import imageio_ffmpeg  # noqa: E402

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
RAW = r"C:\AI\animalcam-raw"                 # NVMe (D: is a slow HDD)
OUTDIR = os.path.join(HERE, "out")
W, H, FPS, SR = 1080, 1920, 24, 48000
CW, CH = 704, 1280                            # LTX clip size (stage 1 runs at 352x640)
SW, SH = 768, 1408                            # Z-Image first frame
LOOP = 10                                     # frames of the end dissolved into the opening (seamless loop)
FONT = r"C:\Windows\Fonts\seguibl.ttf"
EMOJI = r"C:\Windows\Fonts\seguiemj.ttf"
MONO = r"C:\Windows\Fonts\consolab.ttf"
NIGHT = {"cctv_ir": 2, "doorbell_night": 22, "bodycam_night": 23, "drivethru": 23}


# ------------------------------------------------------------------ model
class Short:
    def __init__(self, name):
        self.name, self.d = name, SHORTS[name]
        self.clips = self.d["clips"]
        self.raw = os.path.join(RAW, name)
        os.makedirs(os.path.join(self.raw, "stills"), exist_ok=True)
        os.makedirs(os.path.join(self.raw, "clips"), exist_ok=True)
        self.sp = os.path.join(self.raw, "state.json")
        self.state = json.load(open(self.sp)) if os.path.exists(self.sp) else {}

    def save(self):
        json.dump(self.state, open(self.sp, "w"), indent=1)

    def bump(self, key, cid):
        self.state.setdefault(key, {})[cid] = self.state.get(key, {}).get(cid, 0) + 1
        self.save()

    def pick(self, cid, k):
        self.state.setdefault("pick", {})[cid] = k
        self.save()

    def cand(self, c, k):
        return os.path.join(self.raw, "stills", f"{c['id']}_{k}.png")

    def still_of(self, c):
        p = self.cand(c, self.state.get("pick", {}).get(c["id"], "a"))
        top = self.state.get("crop", {}).get(c["id"])
        if not top or not os.path.exists(p):
            return p
        # zoom in from the bottom-centre to cut a security camera Z-Image drew on the ceiling out of the top
        out = p[:-4] + f"_crop{int(top * 100)}.png"
        if not os.path.exists(out):
            im = Image.open(p)
            w, h = im.size
            im.crop((int(w * top / 2), int(h * top), int(w * (1 - top / 2)), h)).resize((w, h), Image.LANCZOS).save(out)
        return out

    def clip_of(self, c):
        return os.path.join(self.raw, "clips", c["id"] + ".mp4")

    def order(self):
        return sorted(self.clips, key=lambda c: -c["rank"])       # 5 first, the funniest last

    @staticmethod
    def seed(c):
        return int(hashlib.md5(c["id"].encode()).hexdigest()[:6], 16)


def still_prompt(c):
    return f"{CAMS[c['cam']]['still']} In the frame: {c['still']}"


def av_prompt(c):
    p = [CAMS[c["cam"]]["motion"], "A single continuous take starting from the given first frame.", c["act"]]
    lines = c.get("lines", [])
    for who, voice, text, how in lines:
        p.append(f'{who} says ({how}), in {voice}: "{text}"')
    p.append(f"Audio: {c['sound']}.")
    if lines:
        seen = "never seen" not in lines[0][0]
        p.append("That is the only human speech" + (", clear dialogue in perfect lip sync." if seen else ", clear and close to the microphone."))
    else:
        p.append("Nobody speaks; there is no human voice at all.")
    p.append(SPEAK_RULE + " No music, no background score. Realistic animal anatomy, fur and natural movement, physically "
             "plausible, it looks like a genuine viral clip, raw camera footage with a clean picture.")
    # "No on-screen text, no subtitles" made LTX burn the quoted line in as a subtitle (a3, a2, c1 on 2026-11-22)
    return " ".join(p)


# ------------------------------------------------------------------ stills
def stage_stills(sh, only=None):
    comfy.free()
    for c in sh.clips:
        if only and c["id"] not in only:
            continue
        r = sh.state.get("reroll", {}).get(c["id"], 0)
        for k, off in (("a", 0), ("b", 1)):
            p = sh.cand(c, k)
            if not os.path.exists(p):
                t0 = time.time()
                comfy.still(still_prompt(c), p, w=SW, h=SH, seed=sh.seed(c) * 7 + off + 101 * r)
                print(f"  still {sh.name}/{c['id']}_{k} in {time.time() - t0:.0f}s", flush=True)
    contact(sh)


def contact(sh):
    tw, th = 260, 476
    sheet = Image.new("RGB", (tw * len(sh.clips), th * 2 + 40), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(FONT, 22)
    for i, c in enumerate(sh.order()):
        pk = sh.state.get("pick", {}).get(c["id"], "a")
        d.text((i * tw + 8, 8), f"{c['id']} {c['label']} [{pk}]", font=f, fill=(255, 230, 80))
        for j, k in enumerate("ab"):
            p = sh.cand(c, k)
            if os.path.exists(p):
                sheet.paste(Image.open(p).convert("RGB").resize((tw - 6, th - 6)), (i * tw + 3, 40 + j * th + 3))
            d.text((i * tw + 10, 46 + j * th), k, font=f, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
    path = os.path.join(sh.raw, "contact.jpg")
    sheet.save(path, quality=88)
    print("  contact sheet:", path)


# ------------------------------------------------------------------ clips
def stage_clips(sh, only=None):
    todo = [c for c in sh.order() if (not only or c["id"] in only) and not os.path.exists(sh.clip_of(c))]
    if not todo:
        return
    comfy.free()
    comfy.encode(comfy.LTX_NEG)
    for c in todo:
        comfy.encode(av_prompt(c))
    comfy.free()                                              # the 14.6 GB text encoder must be gone before sampling
    for c in todo:
        t0, secs = time.time(), min(7, c.get("sec", 7))       # 704x1280 x 8 s always runs out of VRAM on 12 GB
        seed = sh.seed(c) + 977 * sh.state.get("reclip", {}).get(c["id"], 0)
        for attempt in range(3):
            try:
                comfy.av_clip(sh.still_of(c), av_prompt(c), sh.clip_of(c), seconds=secs, seed=seed, w=CW, h=CH)
                break
            except RuntimeError as e:
                if ("VRAM" not in str(e) and "out of memory" not in str(e).lower()) or attempt == 2:
                    raise
                print(f"  {c['id']}: out of VRAM at {secs}s, retrying", flush=True)
                comfy.restart()                               # a CUDA OOM leaves the server half-dead
                if attempt == 1:
                    secs = max(5, secs - 1)
        print(f"  av clip {sh.name}/{c['id']}  {secs}s in {time.time() - t0:.0f}s", flush=True)


# ------------------------------------------------------------------ check (Whisper)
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
    segs, _ = _wm.transcribe(clip_audio(path, 16000, 1), language="en", word_timestamps=True, vad_filter=True,
                             initial_prompt="Buster, babe, burger.")
    return [(w.start, w.end, w.word.strip()) for s in segs for w in (s.words or [])]


def norm(t):
    return re.sub(r"[^a-z0-9' ]", " ", t.lower()).split()


def stage_check(sh, quiet=False):
    path = os.path.join(sh.raw, "check.json")
    res = json.load(open(path)) if os.path.exists(path) else {}
    for c in sh.order():
        p = sh.clip_of(c)
        if not os.path.exists(p):
            continue
        mt = os.path.getmtime(p)
        if res.get(c["id"], {}).get("mtime") == mt:
            continue
        words = listen(p)
        heard = " ".join(w for _, _, w in words)
        want = " ".join(l[2] for l in c.get("lines", []))
        if want:
            score = difflib.SequenceMatcher(None, norm(want), norm(heard)).ratio()
        else:                                                 # no line: any real words = an animal that talks
            score = 1.0 if len(norm(heard)) <= 2 else 0.4
        res[c["id"]] = dict(mtime=mt, score=round(score, 2), want=want, heard=heard)
        json.dump(res, open(path, "w"), indent=1)
    if not quiet:
        for c in sh.order():
            r = res.get(c["id"])
            if r:
                flag = "  <-- reclip" if r["score"] < 0.6 else ""
                print(f"  {sh.name}/{c['id']} {r['score']:.2f}  want: {r['want'] or '-'}  |  heard: {r['heard'] or '-'}{flag}")
    return res


# ------------------------------------------------------------------ overlay
def _f(size, path=FONT):
    return ImageFont.truetype(path, size)


def runs_width(runs, size):
    w = 0
    for text, _, emo in runs:
        w += _f(int(size * 0.92), EMOJI).getlength(text) if emo else _f(size).getlength(text)
    return w


def draw_runs(img, x, y, runs, size, stroke):
    """runs = [(text, colour, is_emoji)]; draws left to right from (x, y)."""
    d = ImageDraw.Draw(img)
    for text, col, emo in runs:
        if emo:
            f = _f(int(size * 0.92), EMOJI)
            d.text((x, y + size * 0.06), text, font=f, embedded_color=True)
        else:
            f = _f(size)
            d.text((x, y), text, font=f, fill=col, stroke_width=stroke, stroke_fill=(0, 0, 0))
        x += f.getlength(text)
    return x


def draw_center(img, y, runs, size, stroke):
    draw_runs(img, (W - runs_width(runs, size)) / 2, y, runs, size, stroke)


YEL, BLUE, LIME = (255, 225, 60), (60, 175, 255), (212, 255, 58)
LIST_Y, LIST_STEP = 700, 82


def label_img(c):
    """One list entry's label (without the number) as a tight RGBA image."""
    size = 50
    runs = [(c["label"] + " ", c["color"], False), (c["emoji"], None, True)]
    im = Image.new("RGBA", (int(runs_width(runs, size)) + 20, size + 30), (0, 0, 0, 0))
    draw_runs(im, 6, 4, runs, size, 5)
    return im


def base_overlay(sh, revealed, comment):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_center(im, 46, [("Ranking The ", "white", False), ("Funniest", YEL, False)], 74, 7)
    t = sh.d["title"]
    draw_center(im, 140, [("AI", BLUE, False), (t[2:] + " ", "white", False), (sh.d["title_emoji"], None, True)], 74, 7)
    draw_center(im, 236, [("(Last One Is The ", "white", False), ("Funniest", YEL, False), (")", "white", False)], 40, 5)
    nf = _f(54)
    d = ImageDraw.Draw(im)
    for c in sh.clips:
        y = LIST_Y + (c["rank"] - 1) * LIST_STEP
        d.text((34, y), f"{c['rank']}.", font=nf, fill="white", stroke_width=6, stroke_fill=(0, 0, 0))
        if c["id"] in revealed:
            lab = label_img(c)
            im.alpha_composite(lab, (100, y))
    if comment:
        draw_center(im, int(H * 0.73), [("Comment your favorite", LIME, False)], 60, 6)
        draw_center(im, int(H * 0.73) + 76, [("one down below ", LIME, False), ("👇👀", None, True)], 60, 6)
    return im


def stamp_text(c, t, idx, sh):
    tpl = CAMS[c["cam"]].get("stamp")
    if not tpl:
        return None
    mdy, hh, mm, ss = sh.d["clock"]
    hh = NIGHT.get(c["cam"], hh)
    secs = hh * 3600 + (mm + 7 * idx) * 60 + ss + Short.seed(c) % 50 + int(t)
    hms = f"{secs // 3600 % 24:02d}:{secs // 60 % 60:02d}:{secs % 60:02d}"
    m, d_, y = mdy.split("/")
    return tpl.format(date=mdy, iso=f"{y}-{m}-{d_}", time=hms)


def to_arrays(im):
    a = np.asarray(im, np.float32) / 255.0
    return a[..., :3] * a[..., 3:4], a[..., 3:4]               # premultiplied rgb, alpha


class Overlays:
    """Per-frame overlay with a small cache (overlay states only change at clip starts and once a second)."""

    def __init__(self, sh):
        self.sh, self.cache, self.labels = sh, {}, {c["id"]: label_img(c) for c in sh.clips}
        self.stf = _f(30, MONO)

    def get(self, revealed, anim, anim_t, comment, stamp):
        key = (tuple(revealed), anim if anim_t < 1 else None, round(min(anim_t, 1), 2), comment, stamp)
        if key in self.cache:
            return self.cache[key]
        im = base_overlay(self.sh, [r for r in revealed if r != anim or anim_t >= 1], comment)
        if anim and anim_t < 1:
            e = 1 - (1 - anim_t) ** 3
            c = next(c for c in self.sh.clips if c["id"] == anim)
            lab = self.labels[anim].copy()
            lab.putalpha(Image.eval(lab.getchannel("A"), lambda v: int(v * e)))
            im.alpha_composite(lab, (int(100 - 70 * (1 - e)), LIST_Y + (c["rank"] - 1) * LIST_STEP))
        if stamp:
            ImageDraw.Draw(im).text((36, 298), stamp, font=self.stf, fill=(255, 255, 255, 235),
                                    stroke_width=2, stroke_fill=(0, 0, 0, 200))
        if len(self.cache) > 6:
            self.cache.clear()
        self.cache[key] = to_arrays(im)
        return self.cache[key]


def stage_overlay(sh):
    """Preview: the last state (all labels + comment) over the picked stills, side by side."""
    ov = Overlays(sh)
    order = sh.order()
    shots = []
    for i, c in enumerate(order):
        bg = Image.open(sh.still_of(c)).convert("RGB") if os.path.exists(sh.still_of(c)) else Image.new("RGB", (SW, SH), (70, 90, 70))
        bg = np.asarray(bg.resize((W, int(W * bg.height / bg.width))).crop((0, 0, W, H)), np.float32) / 255
        rgb, a = ov.get([x["id"] for x in order[:i + 1]], c["id"], 1.0, i == len(order) - 1, stamp_text(c, 3, i, sh))
        shots.append(Image.fromarray((np.clip(bg * (1 - a) + rgb, 0, 1) * 255).astype(np.uint8)).resize((W // 3, H // 3)))
    sheet = Image.new("RGB", (W // 3 * len(shots), H // 3))
    for i, s in enumerate(shots):
        sheet.paste(s, (i * W // 3, 0))
    os.makedirs(OUTDIR, exist_ok=True)
    path = os.path.join(OUTDIR, f"{sh.name}-overlay.jpg")
    sheet.save(path, quality=90)
    print("  overlay preview:", path)


# ------------------------------------------------------------------ cut
def clip_reader(path):
    return subprocess.Popen([FFMPEG, "-v", "error", "-i", path, "-vf",
                             f"scale={W}:-2:flags=lanczos,crop={W}:{H},fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                            stdout=subprocess.PIPE)


def level(a):
    """Bring every clip to a similar loudness (80th-percentile 50 ms RMS), clamped so silence stays silence."""
    m = a.mean(1)
    win = SR // 20
    n = len(m) // win
    if n == 0:
        return a
    rms = np.sqrt((m[:n * win].reshape(n, win) ** 2).mean(1))
    ref = np.percentile(rms, 80)
    return a * float(np.clip(0.11 / max(ref, 1e-4), 0.5, 3.0))


def stage_cut(sh):
    order = sh.order()
    missing = [c["id"] for c in order if not os.path.exists(sh.clip_of(c))]
    if missing:
        sys.exit(f"missing clips: {missing}")
    spf = SR // FPS
    auds, frames = [], []
    for c in order:
        a = level(clip_audio(sh.clip_of(c)))
        n = int(round(len(a) / SR * FPS))
        a = np.pad(a, ((0, max(0, n * spf - len(a))), (0, 0)))[:n * spf].copy()
        fade = int(0.012 * SR)
        a[:fade] *= np.linspace(0, 1, fade)[:, None]
        a[-fade:] *= np.linspace(1, 0, fade)[:, None]
        auds.append(a)
        frames.append(n)
    aud = np.concatenate(auds)
    aud = np.tanh(aud * 1.15) / np.tanh(1.15)                  # soft limiter
    L = LOOP * spf                                             # seamless loop: end dissolves into the opening
    g = np.sin(np.linspace(0, np.pi / 2, L))[:, None]
    out_a = aud[L:].copy()
    out_a[-L:] = out_a[-L:] * np.cos(np.linspace(0, np.pi / 2, L))[:, None] + aud[:L] * g
    os.makedirs(OUTDIR, exist_ok=True)
    wav = os.path.join(sh.raw, "mix.wav")
    import scipy.io.wavfile as wf
    wf.write(wav, SR, (np.clip(out_a, -1, 1) * 32767).astype(np.int16))

    out = os.path.join(OUTDIR, f"ranking-ai-{sh.name}.mp4")
    enc = subprocess.Popen([FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium",
                            "-crf", "18", "-profile:v", "high", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
                            "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    ov = Overlays(sh)
    total = sum(frames)
    head, f_idx, thumbs = [], 0, []
    for i, (c, n) in enumerate(zip(order, frames)):
        rd = clip_reader(sh.clip_of(c))
        last = None
        revealed = [x["id"] for x in order[:i + 1]]
        for j in range(n):
            buf = rd.stdout.read(W * H * 3)
            if len(buf) == W * H * 3:
                last = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
            t = j / FPS
            rgb, a = ov.get(revealed, c["id"], t / 0.3, i == len(order) - 1 and t > n / FPS - 3.6,
                            stamp_text(c, t, i, sh))
            fr = last.astype(np.float32) / 255 * (1 - a) + rgb
            if j == n // 2:
                thumbs.append(Image.fromarray((fr * 255).astype(np.uint8)).resize((W // 4, H // 4)))
            if f_idx < LOOP:
                head.append(fr)                                 # the opening is shown at the very end instead
            else:
                k = f_idx - (total - LOOP)
                if k >= 0:
                    w = np.sin((k + 1) / (LOOP + 1) * np.pi / 2) ** 2
                    fr = fr * (1 - w) + head[k] * w
                enc.stdin.write((np.clip(fr, 0, 1) * 255).astype(np.uint8).tobytes())
            f_idx += 1
        rd.stdout.close()
        rd.wait()
        print(f"  {c['id']} {n / FPS:.1f}s", flush=True)
    enc.stdin.close()
    enc.wait()
    sheet = Image.new("RGB", (W // 4 * len(thumbs), H // 4))
    for i, t in enumerate(thumbs):
        sheet.paste(t, (i * W // 4, 0))
    sheet.save(os.path.join(OUTDIR, f"ranking-ai-{sh.name}-sheet.jpg"), quality=88)
    print(f"  -> {out}  {(total - LOOP) / FPS:.1f}s, seamless loop")


# ------------------------------------------------------------------ cli
def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    name, cmd, *rest = sys.argv[1:]
    names = list(SHORTS) if name == "all" else [name]
    if cmd in ("stills", "clips"):                            # GPU stages: all stills first, so one model swap
        for n in names:
            sh = Short(n)
            (stage_stills if cmd == "stills" else stage_clips)(sh, rest or None)
        return
    for n in names:
        sh = Short(n)
        if cmd == "pick":
            for kv in rest:
                k, v = kv.split("=")
                sh.pick(k, v)
            contact(sh)
        elif cmd == "crop":                                  # crop d2=0.2: cut the top 20% (a camera drawn on the ceiling)
            for kv in rest:
                k, v = kv.split("=")
                sh.state.setdefault("crop", {})[k] = float(v)
            sh.save()
            for c in sh.clips:
                if c["id"] in sh.state["crop"]:
                    print("  ", sh.still_of(c))
        elif cmd == "reroll":
            for cid in rest:
                c = next(c for c in sh.clips if c["id"] == cid)
                for k in "ab":
                    if os.path.exists(sh.cand(c, k)):
                        os.remove(sh.cand(c, k))
                sh.bump("reroll", cid)
            stage_stills(sh, rest)
        elif cmd == "reclip":
            for cid in rest:
                c = next(c for c in sh.clips if c["id"] == cid)
                if os.path.exists(sh.clip_of(c)):
                    os.remove(sh.clip_of(c))
                sh.bump("reclip", cid)
            stage_clips(sh, rest)
        elif cmd == "check":
            stage_check(sh)
        elif cmd == "prompt":
            for c in sh.clips:
                if c["id"] in rest:
                    print(f"[{c['id']}] still: {still_prompt(c)}\n\n[{c['id']}] av ({c.get('sec', 7)}s): {av_prompt(c)}\n")
        elif cmd == "overlay":
            stage_overlay(sh)
        elif cmd == "cut":
            stage_cut(sh)
        else:
            sys.exit(__doc__)


if __name__ == "__main__":
    main()
