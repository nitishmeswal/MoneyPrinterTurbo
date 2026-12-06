"""Cut SHAKTIMAAN vs KILVISH: finals (else previews, else stills) -> 1080x1920 with hook title, impact fx,
Hinglish subtitles timed to Whisper, a synthesized score (ducked under dialogue), sfx hits and an end card.
    .venv\\Scripts\\python.exe MPT2\\shows\\shaktimaan\\film.py cut      -> MPT2/out/shaktimaan/shaktimaan-vs-kilvish.mp4
"""
import os
import sys

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(os.path.dirname(os.path.dirname(HERE)), "engine")
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, ENGINE)
sys.path.insert(0, HERE)
import cut as C  # noqa: E402
import film as F  # noqa: E402
import voxcard  # noqa: E402

sys.path.insert(0, os.path.join(REPO, "realdrama", "engine"))
import audio as A  # noqa: E402

L = C.L
W, H, FPS, SR = C.W, C.H, C.FPS, C.SR
OUT = os.path.join(F.ROOT, "out", F.SHOW, "shaktimaan-vs-kilvish.mp4")
# sid -> (head_s, tail_s), from the preview review 2026-12-01: tails cut where LTX drifts (s05 spin turns to a blur
# blob, s08 recoil becomes a crouch, s09 ends face-down, s12 lifts a leg, s15 crawl repeats) or after the line ends.
TRIM = {"s01": (0, 0.3), "s02": (0, 0.6), "s03": (0.6, 0), "s04": (0, 0.3), "s05": (0, 1.4), "s06": (0, 0.3),
        "s08": (0, 1.8), "s09": (0, 1.0), "s10": (0, 0.5), "s11": (0, 0.4), "s12": (0, 0.7), "s14": (0, 0.4),
        "s15": (0, 1.0), "s17": (0, 0.3)}
GOLD, RED = (255, 196, 60), (210, 40, 40)
# Screen direction (scan 2026-12-01): two-shots put the hero LEFT, Kilvish RIGHT, but s08's blast went right (away from
# the hero) and s12/s13's beam went left -> mirror them (symmetric costumes, no text in frame).
MIRROR = {"s08", "s12", "s13"}
SECTIONS = [("tension", ["s01", "s02", "s03", "s04"]), ("epic", [f"s{i:02d}" for i in range(5, 15)]),
            ("tension", ["s15", "s16"]), ("hero", ["s17"])]
END_S = 2.2


def source(sid):
    for kind in ("final", "preview"):
        f = F.p(kind, f"{sid}.mp4")
        if os.path.exists(f):
            return f, kind, imageio_ffmpeg.count_frames_and_secs(f)[0]
    s = F.BY[sid]
    return F.picked(sid), "still", int(s["sec"] * FPS)


def frames_of(src, kind, n):
    yield from C._src_frames(src, kind, n)


def shake(im, t, amp=26, dur=0.55, seed=1):
    if t >= dur:
        return im
    a = amp * (1 - t / dur) ** 2
    rng = np.random.default_rng(seed + int(t * 1000))
    dx, dy = int(rng.uniform(-a, a)), int(rng.uniform(-a, a))
    return C.zoom(im, 1.06).transform((W, H), Image.AFFINE, (1, 0, dx, 0, 1, dy), resample=Image.BILINEAR)


def hook_layers():
    big = L.font("display", 190)
    a = L.text_img("SHAKTIMAAN", big, fill=GOLD + (255,), stroke=9, stroke_fill=(20, 10, 0, 255))
    v = L.text_img("vs", L.font("display", 110), fill=(255, 255, 255, 255), stroke=7, stroke_fill=(0, 0, 0, 255))
    b = L.text_img("KILVISH", big, fill=(235, 235, 240, 255), stroke=9, stroke_fill=(90, 0, 0, 255))
    return a, v, b


def overlay_hook(im, t, layers, t0=0.25, t1=2.9):
    if not (t0 <= t < t1):
        return im
    im = im.convert("RGBA")
    k = (t - t0)
    fade = min(1.0, (t1 - t) / 0.35)
    for j, (layer, y) in enumerate(zip(layers, (300, 520, 640))):
        e = voxcard.ease(min(1.0, max(0.0, (k - j * 0.18) / 0.22)))
        if e <= 0:
            continue
        s = 1.6 - 0.6 * e                                    # slam in from big to size
        q = layer.resize((max(1, int(layer.width * s)), max(1, int(layer.height * s))), Image.BICUBIC)
        if q.width > W - 40:
            q = q.resize((W - 40, int(q.height * (W - 40) / q.width)), Image.BICUBIC)
        q.putalpha(q.getchannel("A").point(lambda v, a=e * fade: int(v * a)))
        im.alpha_composite(q, ((W - q.width) // 2, y - (q.height - layer.height) // 2))
    return im.convert("RGB")


def subs_for(sid, dur, st):
    s = F.BY[sid]
    lines = [h for _, _, h, _ in s["lines"]]
    if not lines:
        return []
    sp = st["check"].get(sid, {}).get("speech")
    head = TRIM.get(sid, (0, 0))[0]
    t0, t1 = (sp[0] - head - 0.1, sp[1] - head + 0.4) if sp else (0.2, dur - 0.2)
    t0, t1 = max(0.0, t0), min(dur, max(t1, t0 + 1.2))
    total = sum(len(x) for x in lines)
    out, t = [], t0
    for x in lines:
        d = (t1 - t0) * len(x) / total
        out.append((t, t + d, C.text_box(x, C.SUB_FONT, fill=(255, 255, 255))))
        t += d
    return out


def shot_frames(sid, src, kind, n, st, hook):
    s = F.BY[sid]
    head = int(TRIM.get(sid, (0, 0))[0] * FPS)
    use = n - head - int(TRIM.get(sid, (0, 0))[1] * FPS)
    dur = use / FPS
    subs = subs_for(sid, dur, st)
    for i, im in enumerate(frames_of(src, kind, n)):
        if i < head:
            continue
        k = i - head
        if k >= use:
            break
        t = k / FPS
        if sid in MIRROR:
            im = ImageOps.mirror(im)
        if kind == "still":
            im = C.zoom(im, 1 + 0.06 * t / dur)
        if "shake" in s["fx"]:
            im = shake(im, t, seed=sum(map(ord, sid)))
        im = im.convert("RGBA")
        if "speedlines" in s["fx"] and t < 1.0:
            sl = C.speedlines().copy()
            sl.putalpha(sl.getchannel("A").point(lambda v, a=1 - t: int(v * a * 0.8)))
            im.alpha_composite(sl)
        if "flash" in s["fx"] and k < 5:
            im.alpha_composite(Image.new("RGBA", (W, H), (255, 244, 220, int(230 * (1 - k / 5)))))
        for a, b, img in subs:
            if a <= t < b:
                im.alpha_composite(img, ((W - img.width) // 2, 1500))
        im = im.convert("RGB")
        if hook:
            im = overlay_hook(im, t, hook)
        yield im


def end_frames(last):
    a, v, b = hook_layers()
    q = L.text_img("PART 2 CHAHIYE?\nCOMMENT KARO", L.font("bold", 58), fill=(255, 255, 255, 255), stroke=5,
                   stroke_fill=(0, 0, 0, 255), align="center", spacing=14)   # one line ran off both edges
    base = np.asarray(last).astype(np.float32)
    for i in range(int(END_S * FPS)):
        t = i / FPS
        dim = 1 - 0.65 * min(1.0, t / 0.4)
        im = Image.fromarray((base * dim).astype(np.uint8)).convert("RGBA")
        e = voxcard.ease(min(1.0, t / 0.35))
        for layer, y in ((a, 620), (v, 840), (b, 960)):
            l2 = layer.copy()
            if l2.width > W - 40:
                l2 = l2.resize((W - 40, int(l2.height * (W - 40) / l2.width)), Image.BICUBIC)
            l2.putalpha(l2.getchannel("A").point(lambda x, e=e: int(x * e)))
            im.alpha_composite(l2, ((W - l2.width) // 2, y))
        if t > 0.6:
            q2 = q.copy()
            q2.putalpha(q2.getchannel("A").point(lambda x, e=min(1, (t - 0.6) / 0.3): int(x * e)))
            im.alpha_composite(q2, ((W - q.width) // 2, 1260))
        yield im.convert("RGB")


def resample(x, sr_in=A.SR, sr_out=SR):
    if sr_in == sr_out:
        return x
    n = int(len(x) * sr_out / sr_in)
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)


def build_audio(plan):
    """plan = [(sid, start_s, dur_s)]; returns stereo float32 of the whole film incl. end card."""
    st = F.state()
    total = plan[-1][1] + plan[-1][2] + END_S
    n = int(total * SR)
    mix = np.zeros((n, 2), np.float32)
    starts = {sid: (t, d) for sid, t, d in plan}
    for sid, t, d in plan:                                         # the clips' own dialogue + sfx
        src, kind, nf = source(sid)
        a = C.clip_audio(src, kind, nf)
        head = int(TRIM.get(sid, (0, 0))[0] * SR)
        a = a[head:head + int(d * SR)]
        i = int(t * SR)
        mix[i:i + len(a)] += a[: n - i]
    score = np.zeros(n)
    duck = np.ones(n)
    for name, sids in SECTIONS:
        have = [x for x in sids if x in starts]
        if not have:
            continue
        t0 = starts[have[0]][0]
        t1 = starts[have[-1]][0] + starts[have[-1]][1] + (END_S if have[-1] == plan[-1][0] else 0)
        cue = resample(A.cue(name, t1 - t0 + 0.6))
        i0 = int(t0 * SR)
        seg = cue[: int((t1 - t0) * SR)]
        fade = np.minimum(1, np.minimum(np.arange(len(seg)) / (0.3 * SR), (len(seg) - np.arange(len(seg))) / (0.4 * SR)))
        score[i0:i0 + len(seg)] += (seg * fade)[: n - i0]
    for sid, t, d in plan:                                         # duck under spoken words
        sp = st["check"].get(sid, {}).get("speech")
        if F.BY[sid]["lines"]:
            a, b = (t + sp[0] - TRIM.get(sid, (0, 0))[0], t + sp[1] - TRIM.get(sid, (0, 0))[0]) if sp else (t, t + d)
            duck[int(max(0, a - 0.2) * SR):int((b + 0.3) * SR)] = 0.35
    k = int(0.15 * SR)
    duck = np.convolve(duck, np.ones(k) / k, mode="same")
    score = score / (np.abs(score).max() + 1e-9) * 0.30 * duck
    mix += score[:, None].astype(np.float32)
    for sid, t, d in plan:                                         # designed hits on impacts
        for name in F.BY[sid]["sfx"]:
            x = resample(A.sfx(name)) * (0.55 if name == "hit" else 0.35)
            i = int((t + 0.03) * SR)
            x = x[: n - i]
            mix[i:i + len(x)] += x[:, None].astype(np.float32)
    return mix


def encode(frames_iter, audio, out):
    """cut.encode's chain measured +1.7 dBFS peaks on this mix (sub hits; loudnorm runs at 192 kHz and the limiter sat
    before the resample) -> soft-limit here, resample to 48 kHz BEFORE the limiter, 1.9 dB of headroom for AAC."""
    import subprocess
    os.makedirs(os.path.dirname(out), exist_ok=True)
    a = audio / (np.abs(audio).max() + 1e-9) * 0.9
    a = np.tanh(a * 1.6) / np.tanh(1.6)
    wav = out[:-4] + ".f32"
    a.astype(np.float32).tofile(wav)
    p = subprocess.Popen([C.FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
                          str(FPS), "-i", "-", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", wav,
                          "-c:v", "h264_nvenc", "-preset", "p5", "-cq", "18", "-b:v", "0", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
                          "-af", "loudnorm=I=-14:TP=-2:LRA=11,aresample=48000,alimiter=limit=0.8:level=false",
                          "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for f in frames_iter():
        p.stdin.write(f.tobytes())
    p.stdin.close()
    p.wait()
    os.remove(wav)
    return out


def main():
    st = F.state()
    plan, t, srcs, kinds = [], 0.0, {}, {}
    for s in F.SHOTS:
        sid = s["sid"]
        src, kind, n = source(sid)
        hd, tl = TRIM.get(sid, (0, 0))
        d = (n - int(hd * FPS) - int(tl * FPS)) / FPS
        plan.append((sid, t, d))
        srcs[sid] = (src, kind, n)
        kinds[sid] = kind
        t += d
    audio = build_audio(plan)
    hook = hook_layers()

    def frames():
        last = None
        for sid, _, _ in plan:
            src, kind, n = srcs[sid]
            for im in shot_frames(sid, src, kind, n, st, hook if sid == "s01" else None):
                last = im
                yield im
        yield from end_frames(last)

    encode(frames, audio, OUT)
    print(OUT, round(len(audio) / SR, 1), "s | sources:", {k: v for k, v in kinds.items() if v != "final"} or "all final")


if __name__ == "__main__":
    main()
