"""READ: take a stretch of a movie (file or ripped disc), split it into shots and <=N-second chunks.

    python discfilm/engine/read.py <name> <src> <start_s> <end_s> [--chunk 8]

Writes C:\\AI\\discfilm-raw\\<name>\\: source.mp4 (frame-exact master, no audio), audio.flac (untouched sound),
shots.jpg (first frame of every shot) and manifest.json (shots -> chunks, hero flags filled in later).
"""
import argparse
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from common import probe, proj_dir, read_frames, save_manifest


def detect_cuts(src):
    """Frame indices where a new shot starts.

    A cut is a one-frame spike in pixel difference that towers over its neighbours (catches shot/reverse-shot
    close-ups with near-identical colours), or a big colour-histogram jump.
    """
    prev_h, prev_g, d, b = None, None, [], []
    for f in read_frames(src, 192, 80):
        hsv = cv2.cvtColor(f, cv2.COLOR_RGB2HSV)
        h = cv2.normalize(cv2.calcHist([hsv], [0, 1, 2], None, [16, 4, 4], [0, 180, 0, 256, 0, 256]), None).flatten()
        g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY).astype(np.float32)
        d.append(0.0 if prev_g is None else float(np.abs(g - prev_g).mean()))
        b.append(0.0 if prev_h is None else cv2.compareHist(prev_h, h, cv2.HISTCMP_BHATTACHARYYA))
        prev_h, prev_g = h, g
    d, b = np.array(d), np.array(b)
    cuts = [0]
    for i in range(1, len(d) - 1):
        ratio = d[i] / (max(d[max(0, i - 3):i].max(), d[i + 1:i + 4].max()) + 0.5)
        if ((ratio > 3 and d[i] > 12) or b[i] > 0.55) and i - cuts[-1] >= 6:
            cuts.append(i)
    return cuts, len(d)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("src")
    ap.add_argument("start", type=float)
    ap.add_argument("end", type=float)
    ap.add_argument("--chunk", type=float, default=8.0, help="max chunk length in seconds")
    a = ap.parse_args()
    d = proj_dir(a.name)
    info = probe(a.src)

    master = d / "source.mp4"
    print("cutting master", a.start, "->", a.end, flush=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a.start:.3f}", "-i", a.src, "-t", f"{a.end - a.start:.3f}",
                    "-map", "0:v:0", "-c:v", "libx264", "-preset", "medium", "-crf", "12", "-pix_fmt", "yuv420p",
                    str(master)], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a.start:.3f}", "-i", a.src, "-t", f"{a.end - a.start:.3f}",
                    "-map", "0:a:0", "-c:a", "flac", str(d / "audio.flac")], check=True)

    cuts, n = detect_cuts(master)
    bounds = cuts + [n]
    shots, chunks = [], []
    max_len = int(round(a.chunk * info["fps"]))
    for si in range(len(cuts)):
        s0, s1 = bounds[si], bounds[si + 1]
        shot = {"id": f"sh{si:03d}", "f0": s0, "f1": s1, "hero": None, "chunks": []}
        k = max(1, int(np.ceil((s1 - s0) / max_len)))
        edges = np.linspace(s0, s1, k + 1).round().astype(int)
        for ci in range(k):
            c = {"id": f"c{len(chunks):04d}", "shot": shot["id"], "f0": int(edges[ci]), "f1": int(edges[ci + 1]),
                 "state": "read"}
            chunks.append(c)
            shot["chunks"].append(c["id"])
        shots.append(shot)

    # one thumbnail per shot so the hero can be marked
    W, H = 384, 160
    thumbs = {}
    want = {s["f0"] + min(6, (s["f1"] - s["f0"]) // 2): s["id"] for s in shots}
    for i, f in enumerate(read_frames(master, W, H)):
        if i in want:
            thumbs[want[i]] = Image.fromarray(f)
    cols = 5
    rows = (len(shots) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * W, rows * H))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 18)
    for i, s in enumerate(shots):
        x, y = i % cols * W, i // cols * H
        sheet.paste(thumbs[s["id"]], (x, y))
        dr.rectangle([x, y, x + 150, y + 22], fill="black")
        dr.text((x + 3, y + 1), f"{s['id']} {(s['f1'] - s['f0']) / info['fps']:.1f}s", fill="yellow", font=font)
    sheet.save(d / "shots.jpg", quality=88)

    save_manifest(a.name, {"name": a.name, "src": a.src, "start": a.start, "end": a.end, "fps": info["fps"],
                           "fps_str": info["fps_str"], "w": info["w"], "h": info["h"], "frames": n,
                           "shots": shots, "chunks": chunks})
    print(f"{n} frames, {len(shots)} shots, {len(chunks)} chunks -> {d}")


if __name__ == "__main__":
    main()
