"""Assemble a season part: final clips (or previews / stills as fallbacks) + Vox file cards + post fx + Hinglish
subtitles + end card -> MPT2/out/<show>/<show>-pNN.mp4 (1080x1920, 24 fps, NVENC). Uses imageio-ffmpeg's ffmpeg
(the ffmpeg on PATH is a 2013 build that decodes muxed mp4 one frame late).

    .venv\\Scripts\\python.exe MPT2\\engine\\cut.py turbotoli 1        # or 1,2,3 / all
"""
import math
import os
import subprocess
import sys

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R  # noqa: E402
import voxcard  # noqa: E402
from tracelog import Tracer  # noqa: E402

L = voxcard.L
FF = imageio_ffmpeg.get_ffmpeg_exe()
W, H, FPS, SR = 1080, 1920, 24, 48000
ACCENT = {"toli": (224, 68, 43), "kittu": (230, 50, 45), "hawaldar": (40, 90, 200), "dhuaan": (130, 60, 200),
          "maha": (224, 68, 43), "kabaad": (190, 80, 30), "kabaadistan": (150, 70, 40), "chingari": (230, 50, 45),
          "kaal": (170, 30, 30), "fauji": (110, 130, 50)}
SUB_FONT = L.font("bold", 52)
NAME_FONT = L.font("display", 130)


def sequence(m, part):
    """[(kind, sid, S|vox_key)] in screen order; stock clips reuse their stock id; Vox cards after their reveal."""
    out, n, used = [], 0, set()
    for key, i, s in m.expand(part):
        if key:
            sid = f"stock_{key}_{i}"
        else:
            n += 1
            sid = f"p{part:02d}s{n:02d}"
        out.append(("clip", sid, s))
        for vk, v in getattr(m, "VOX", {}).items():
            if v["after"] == sid and vk not in used:
                used.add(vk)
                out.append(("vox", vk, v))
    return out


def read_video(path):
    rd = imageio_ffmpeg.read_frames(path)
    meta = next(rd)
    w, h = meta["size"]
    return [Image.frombuffer("RGB", (w, h), f, "raw", "RGB", 0, 1) for f in rd]


def read_audio(path, dur):
    n = int(round(dur * SR))
    try:
        raw = subprocess.run([FF, "-v", "error", "-i", path, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
        a = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    except Exception:
        a = np.zeros((0, 2), np.float32)
    if len(a) < n:
        a = np.concatenate([a, np.zeros((n - len(a), 2), np.float32)])
    return a[:n]


def fit(im):
    """Scale-to-cover 1080x1920."""
    s = max(W / im.width, H / im.height)
    im = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS)
    return im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))


def zoom(im, z, cx=0.5, cy=0.45):
    if z <= 1.001:
        return im
    cw, ch = int(W / z), int(H / z)
    x0, y0 = int((W - cw) * cx), int((H - ch) * cy)
    return im.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.BICUBIC)


def sepia(im):
    a = np.asarray(im).astype(np.float32)
    g = a.mean(-1, keepdims=True)
    s = np.concatenate([g * 1.07, g * 0.92, g * 0.72], -1)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - 0.45 * np.clip(((xx / W - 0.5) ** 2 + (yy / H - 0.5) ** 2) * 2.2, 0, 1)
    return Image.fromarray(np.clip(s * v[..., None], 0, 255).astype(np.uint8))


_SPEED = None


def speedlines():
    global _SPEED
    if _SPEED is None:
        im = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(im)
        rng = np.random.default_rng(5)
        for _ in range(90):
            a = rng.uniform(0, 2 * math.pi)
            r0, r1 = rng.uniform(420, 620), rng.uniform(1100, 1500)
            d.line([(W / 2 + math.cos(a) * r0, H / 2 + math.sin(a) * r0), (W / 2 + math.cos(a) * r1, H / 2 + math.sin(a) * r1)],
                   fill=(255, 255, 255, int(rng.uniform(90, 170))), width=int(rng.uniform(3, 9)))
        _SPEED = im
    return _SPEED


def text_box(text, fnt, fill=(255, 255, 255), stroke=7, width=960):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if L.text_img(t, fnt, pad=0).width > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = t
    lines.append(cur)
    return L.text_img("\n".join(lines), fnt, fill=fill + (255,), stroke=stroke, stroke_fill=(10, 10, 10, 255),
                      spacing=10, align="center")


def subtitle_track(s, dur):
    """[(t0, t1, image)]: each line gets a share of the shot proportional to its length."""
    lines = [t.split("||")[1].strip() for _, t, _ in s.lines if "||" in t]
    if not lines:
        return []
    total = sum(len(x) for x in lines)
    t, out = 0.15, []
    span = max(0.5, dur - 0.3)
    for x in lines:
        d = span * len(x) / total
        out.append((t, t + d, text_box(x, SUB_FONT)))
        t += d
    return out


def name_stamp(name, color):
    t = L.text_img(name, NAME_FONT, fill=(255, 255, 255, 255), stroke=8, stroke_fill=(15, 15, 15, 255))
    bar = Image.new("RGBA", (t.width + 80, 26), color + (255,))
    im = Image.new("RGBA", (t.width + 80, t.height + 40))
    im.alpha_composite(bar, (0, t.height + 4))
    im.alpha_composite(t, (40, 0))
    return im.rotate(-4, resample=Image.BICUBIC, expand=True)


def clip_source(show, sid, s):
    """(src, kind, nframes): final clip, else its stage-1 preview, else the still (silent, slow push)."""
    final = R.pdir(show, "final", f"{sid}.mp4")
    prev = R.pdir(show, "preview", f"{sid}.mp4")
    for src, kind in ((final, "final"), (prev, "preview")):
        if os.path.exists(src):
            return src, kind, imageio_ffmpeg.count_frames_and_secs(src)[0]
    return R.picked_still(show, sid, R.state(show)), "still", int(max(3, s.sec) * FPS)


def clip_audio(src, kind, n):
    return read_audio(src, n / FPS) if kind != "still" else np.zeros((n * SR // FPS, 2), np.float32)


def _src_frames(src, kind, n):
    if kind == "still":
        base = fit(Image.open(src).convert("RGB")) if os.path.exists(src) else Image.new("RGB", (W, H))
        for _ in range(n):
            yield base
        return
    rd = imageio_ffmpeg.read_frames(src)
    meta = next(rd)
    w, h = meta["size"]
    k = 0
    last = None
    for f in rd:
        if k >= n:
            break
        last = fit(Image.frombuffer("RGB", (w, h), f, "raw", "RGB", 0, 1))
        yield last
        k += 1
    while k < n:                                             # pad a short decode with the last frame
        yield last if last is not None else Image.new("RGB", (W, H))
        k += 1


def clip_frames(m, sid, s, src, kind, n):
    """Generator of 1080x1920 frames for one shot with its fx and subtitles applied."""
    fx = s.fx
    dur = n / FPS
    subs = subtitle_track(s, dur)
    names = [f.split(":", 1)[1] for f in fx if f.startswith("title:")]
    color = getattr(m, "STRIP", {}).get(names[0] if names else "", (224, 68, 43))
    stamp = name_stamp(names[0], color) if names else None
    rng = np.random.default_rng(sum(map(ord, sid)))
    for i, im in enumerate(_src_frames(src, kind, n)):
        t = i / FPS
        if kind == "still" and "push" not in fx:             # the still fallback always gets a slow push
            im = zoom(im, 1 + 0.06 * t / dur)
        if "flashback" in fx:
            im = sepia(im)
        if "push" in fx:
            im = zoom(im, 1 + 0.10 * t / dur)
        if "shake" in fx and t < 0.7:
            a = 22 * (1 - t / 0.7)
            dx, dy = int(rng.uniform(-a, a)), int(rng.uniform(-a, a))
            im = zoom(im, 1.05).transform((W, H), Image.AFFINE, (1, 0, dx, 0, 1, dy), resample=Image.BILINEAR)
        im = im.convert("RGBA")
        if "speedlines" in fx and t < 1.2:
            sl = speedlines().copy()
            sl.putalpha(sl.getchannel("A").point(lambda v, k=1 - t / 1.2: int(v * k)))
            im.alpha_composite(sl)
        if "flash" in fx and i < 7:
            im.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * (1 - i / 7)))))
        if stamp is not None and t > 0.15:
            e = voxcard.ease((t - 0.15) / 0.25)
            im.alpha_composite(stamp, (int(-stamp.width + (stamp.width + 50) * e), 1240))
        for t0, t1, img in subs:
            if t0 <= t < t1:
                im.alpha_composite(img, ((W - img.width) // 2, 1560))
        yield im.convert("RGB")


def with_title(frames, m, part):
    """Part title over the first 2.2 s of the stream."""
    t = L.label(f"{m.TITLE}  ·  PART {part}", L.font("mono", 38), fg=(255, 255, 255), bg=(20, 20, 20))
    name = L.text_img(m.PARTS[part][0], L.font("display", 96), fill=(255, 255, 255, 255), stroke=6,
                      stroke_fill=(10, 10, 10, 255))
    for i, f in enumerate(frames):
        if i < int(2.2 * FPS):
            a = min(1.0, (2.2 - i / FPS) / 0.4)
            im = f.convert("RGBA")
            for layer, y in ((t, 150), (name, 220)):
                q = layer.copy()
                q.putalpha(q.getchannel("A").point(lambda v, a=a: int(v * a)))
                im.alpha_composite(q, ((W - q.width) // 2, y))
            f = im.convert("RGB")
        yield f


END_N = int(2.6 * FPS)


def end_card(nxt):
    bg = Image.new("RGB", (W, H), (12, 12, 14))
    big = L.text_img("TO BE\nCONTINUED...", L.font("display", 150), fill=(255, 255, 255, 255), align="center", spacing=4)
    if nxt == "S2":
        sub = L.text_img("SEASON 2 · JALD HI", L.font("bold", 62), fill=(255, 170, 60, 255))
    else:
        sub = L.text_img(f"DROP A      FOR PART {nxt}", L.font("bold", 62), fill=(255, 170, 60, 255))
    for i in range(END_N):
        e = voxcard.ease(i / FPS / 0.5)
        im = bg.copy().convert("RGBA")
        q = big.copy()
        q.putalpha(q.getchannel("A").point(lambda v: int(v * e)))
        im.alpha_composite(q, ((W - big.width) // 2, 640))
        im.alpha_composite(sub, ((W - sub.width) // 2, 1080))
        if nxt != "S2":                                  # an orange heart drawn in the gap (no emoji font needed)
            d = ImageDraw.Draw(im)
            cx = (W - sub.width) // 2 + L.text_img("DROP A ", L.font("bold", 62), pad=6).width + 38
            cy, r = 1080 + sub.height // 2 + 2, 18
            d.ellipse((cx - 2 * r, cy - r - 8, cx, cy + r - 8), fill=(255, 140, 40))
            d.ellipse((cx, cy - r - 8, cx + 2 * r, cy + r - 8), fill=(255, 140, 40))
            d.polygon([(cx - 2 * r + 2, cy), (cx + 2 * r - 2, cy), (cx, cy + 2 * r + 4)], fill=(255, 140, 40))
        yield im.convert("RGB")


def encode(frames_iter, audio, out):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    wav = out[:-4] + ".f32"
    audio.astype(np.float32).tofile(wav)
    base = [FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
            "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", wav]
    for vcodec in (["-c:v", "h264_nvenc", "-preset", "p5", "-cq", "19", "-b:v", "0"], ["-c:v", "libx264", "-crf", "18"]):
        p = subprocess.Popen(base + vcodec + ["-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                                              "-af", "loudnorm=I=-14:TP=-1.5,alimiter=limit=0.84:level=false", "-shortest", "-movflags", "+faststart", out],
                             stdin=subprocess.PIPE)
        try:
            for f in frames_iter():
                p.stdin.write(f.tobytes())
            p.stdin.close()
            if p.wait() == 0:
                break
        except (BrokenPipeError, OSError):
            p.wait()
    os.remove(wav)
    return out


def cut_part(show, m, part):
    """Pass 1: audio + frame counts (small). Pass 2: frames streamed straight into the encoder (never all in RAM)."""
    tr = Tracer(os.path.join(R.ROOT, "runs", show, "trace.jsonl"), run_id=f"{show}-cut")
    segs, audio, kinds = [], [], {}
    st = R.state(show)
    for kind, sid, s in sequence(m, part):
        if kind == "clip":
            src, k, n = clip_source(show, sid, s)
            kinds[sid] = k
            audio.append(clip_audio(src, k, n))
            segs.append(lambda sid=sid, s=s, src=src, k=k, n=n: clip_frames(m, sid, s, src, k, n))
            for f in s.fx:
                if f.startswith("endcard:"):
                    audio.append(np.zeros((END_N * SR // FPS, 2), np.float32))
                    segs.append(lambda nxt=f.split(":")[1]: end_card(nxt))
        else:
            stills = [p for p in (R.picked_still(show, q, st) for q in s["photo"]) if os.path.exists(p)]
            audio.append(voxcard.card_audio(s))
            segs.append(lambda s=s, stills=stills, sid=sid: voxcard.card_frames(s, stills, ACCENT.get(sid, (224, 68, 43))))
    au = np.concatenate(audio)
    out = os.path.join(R.ROOT, "out", show, f"{show}-p{part:02d}.mp4")

    def frames():
        def chain():
            for g in segs:
                yield from g()
        return with_title(chain(), m, part)

    with tr.stage("cut", part=part, sources=kinds) as x:
        encode(frames, au, out)
        x.update(out=out, seconds=round(len(au) / SR, 1))
    missing = [k for k, v in kinds.items() if v != "final"]
    print(out, round(len(au) / SR, 1), "s", "| not final:", missing or "none")
    return out


if __name__ == "__main__":
    show = sys.argv[1]
    m = R.load_show(show)
    spec = sys.argv[2] if len(sys.argv) > 2 else "all"
    parts = sorted(m.PARTS) if spec == "all" else [int(x) for x in spec.split(",")]
    for p in parts:
        cut_part(show, m, p)
