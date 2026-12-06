"""Blend It: render (Blender, EEVEE on the GPU), overlay text, synth sound, encode, loop.

    python blender-fusion/make.py all            # every combo (renders only missing frames)
    python blender-fusion/make.py f01-pizza-boat
    python blender-fusion/make.py f01-pizza-boat --post   # skip rendering, redo overlay + sound + encode

Frames go to D:\\blender-renders\\<id>\\, finished loops to blender-fusion/out/<id>.mp4.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "shortkit"))
from kit import SR, A, VideoWriter, ease, ease_out_back, pill, seamless, text  # noqa: E402

BLENDER = Path(r"D:\tools\blender-4.5.16-windows-x64\blender.exe")
FRAMES_DIR = Path(r"D:\blender-renders")
OUT = HERE / "out"
COMBOS = json.loads((HERE / "combos.json").read_text(encoding="utf-8"))
FPS, N = 30, 480
T = {"a": 14, "a_land": 32, "b": 58, "b_land": 76, "lid": 98, "lid_on": 108, "blend": 112, "flash": 285, "lift": 288, "pop": 296, "pop_end": 322}


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def render(cid):
    d = FRAMES_DIR / cid
    d.mkdir(parents=True, exist_ok=True)
    have = len(list(d.glob("f*.png")))
    if have >= N:
        return d
    print(f"{cid}: rendering {N} frames in Blender…", flush=True)
    subprocess.run([str(BLENDER), "-b", "--factory-startup", "--python", str(HERE / "scene.py"), "--", cid, str(d)], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return d


def motor(dur, rng):
    t = np.arange(int(SR * dur)) / SR
    ramp = np.minimum(1, t / 1.2)
    f = 70 + 120 * ramp + 6 * np.sin(2 * np.pi * 7 * t)
    ph = np.cumsum(f) / SR
    buzz = sum(np.sin(2 * np.pi * k * ph) / k for k in range(1, 9))
    grit = rng.standard_normal(len(t))
    grit = np.convolve(grit, np.ones(12) / 12, mode="same")
    env = ramp * np.minimum(1, (dur - t) / 0.3)
    return ((buzz * 0.35 + grit * 0.5) * env * (0.85 + 0.15 * np.sin(2 * np.pi * 13 * t))).astype(np.float32)


def sound(cid, c, wav: Path):
    rng = np.random.default_rng(abs(hash(cid)) % 999)
    total = N / FPS + 0.5
    mix = A.Mix(total)
    pop_t = T["pop"] / FPS
    A.music_bed(mix, total, bpm=100, root=48, mode="major", hit=pop_t, gain=0.16, style="soft", seed=c["day"] * 7)
    for k in ("a", "b"):
        mix.add(A.fx("whoosh", 1), T[k] / FPS + 0.05, 0.35)
        mix.add(A.fx("thud"), T[f"{k}_land"] / FPS, 0.55)
        mix.add(A.tone("bell", 88 + (3 if k == "b" else 0), 0.4), T[f"{k}_land"] / FPS, 0.12)  # glass clink
    mix.add(A.fx("thud"), T["lid_on"] / FPS, 0.5)
    mix.add(A.fx("tick"), T["lid_on"] / FPS + 0.05, 0.4)
    b0, fl = T["blend"] / FPS, T["flash"] / FPS
    mix.add(motor(fl - b0 + 0.2, rng), b0, 0.42, limit=False)
    t = b0 + 0.3
    while t < fl - 1.5:  # chunks hitting the blades
        mix.add(A.fx("crack", int(rng.integers(0, 3))), t, float(rng.uniform(0.12, 0.25)), pan=float(rng.uniform(-0.4, 0.4)))
        t += float(rng.uniform(0.15, 0.4))
    mix.add(A.fx("riser"), fl - 2.0, 0.45)
    mix.add(A.fx("crash"), fl, 0.6)
    mix.add(A.fx("kick"), fl, 0.7)
    mix.add(A.sting(60, 3), pop_t, 0.55)
    mix.add(A.sparkle(5), pop_t + 0.1, 0.4)
    mix.write(wav, total)


def overlay(img: Image.Image, f: int, c: dict):
    acc = hexrgb(c["accent"])
    W = img.width
    # DAY pill
    pill(img, f"DAY {c['day']}", W / 2, 118, size=34, bg=(255, 209, 102))
    pop0 = T["pop"]
    if f < pop0:
        # "PIZZA + BOAT = ?" with each word lighting up as its item drops in
        la, lb = c["la"], c["lb"]
        size = 100 if len(la) + len(lb) < 12 else 84
        aa = 0.45 + 0.55 * ease((f - T["a"]) / 10)
        ab = 0.45 + 0.55 * ease((f - T["b"]) / 10)
        sa = 1 + 0.18 * max(0.0, 1 - abs(f - T["a_land"]) / 8)
        sb = 1 + 0.18 * max(0.0, 1 - abs(f - T["b_land"]) / 8)
        text(img, la, W / 2, 230, size, (255, 255, 255), stroke=6, shadow=8, alpha=aa, scale=sa)
        text(img, f"+ {lb} = ?", W / 2, 345, size, (255, 255, 255), stroke=6, shadow=8, alpha=ab, scale=sb)
        if T["blend"] <= f < T["flash"]:
            q = (f - T["blend"]) / (T["flash"] - T["blend"])
            from PIL import ImageDraw
            d = ImageDraw.Draw(img)
            x0, x1, y = 250, 830, 440
            d.rounded_rectangle((x0, y, x1, y + 22), radius=11, fill=(255, 255, 255, 60), outline=(255, 255, 255))
            d.rounded_rectangle((x0 + 4, y + 4, x0 + 4 + (x1 - x0 - 8) * q, y + 18), radius=7, fill=acc)
            text(img, f"BLENDING {int(q * 100)}%", W / 2, 490, 40, (255, 255, 255), name="bold", stroke=3, shadow=4)
    else:
        q = (f - pop0) / 14
        text(img, f"{c['la']} + {c['lb']} =", W / 2, 215, 62, (255, 255, 255), stroke=5, shadow=6, alpha=ease(q * 2))
        size = 132 if len(c["lr"]) <= 9 else 112
        text(img, c["lr"], W / 2, 335, size, acc, stroke=8, stroke_fill=(20, 16, 10), shadow=10, scale=max(0.01, ease_out_back(q, 2.2)))
    text(img, "@daily.sensory", 62, 1395, 30, (235, 235, 235), name="bold", anchor="lm", alpha=0.75)
    # flash
    fl = T["flash"]
    if fl - 2 <= f <= fl + 14:
        a = max(0.0, 1 - abs(f - (fl + 1)) / (3 if f < fl + 1 else 13))
        flash = Image.new("RGBA", img.size, (255, 255, 255, int(235 * a)))
        img.alpha_composite(flash)


def post(cid):
    c = COMBOS[cid]
    d = FRAMES_DIR / cid
    raw = OUT / "raw" / f"{cid}.mp4"
    wav = OUT / "raw" / f"{cid}.wav"
    wav.parent.mkdir(parents=True, exist_ok=True)
    sound(cid, c, wav)
    vw = VideoWriter(raw, fps=FPS, wav=wav)
    for i in range(1, N + 1):
        img = Image.open(d / f"f{i:04d}.png").convert("RGBA")
        overlay(img, i, c)
        vw.add(img)
    vw.close()
    final = OUT / f"{cid}.mp4"
    seamless(raw, final, end=15.6)
    return final


def main():
    ids = list(COMBOS) if sys.argv[1:2] == ["all"] else [a for a in sys.argv[1:] if not a.startswith("--")]
    for cid in ids:
        if "--post" not in sys.argv:
            render(cid)
        print(post(cid), flush=True)


if __name__ == "__main__":
    main()
