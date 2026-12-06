"""Quick QC of a cut part: duration, audio loudness, silent gaps, and a frame sheet at chosen moments.
    python cutqc.py <part.mp4> <out.jpg> [t1,t2,...]"""
import subprocess
import sys

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw

FF = imageio_ffmpeg.get_ffmpeg_exe()


def main(path, out, times=None):
    n, secs = imageio_ffmpeg.count_frames_and_secs(path)
    raw = subprocess.run([FF, "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32)
    rms = np.sqrt(np.mean(a ** 2) + 1e-12)
    win = a[: len(a) // 1600 * 1600].reshape(-1, 1600)          # 0.1 s windows
    quiet = np.sqrt((win ** 2).mean(1)) < 0.003
    runs, cur = [], 0
    for q in quiet:
        cur = cur + 1 if q else 0
        if cur == 15:                                          # 1.5 s of near-silence
            runs.append(1)
    peak = float(np.abs(a).max())
    print(f"{path}: {secs:.1f} s, {n} frames, audio rms {20 * np.log10(rms):.1f} dBFS, peak {20 * np.log10(peak + 1e-9):.1f} dBFS, "
          f"silent stretches >=1.5 s: {len(runs)}")
    times = times or [0.5, 1.5, secs * 0.25, secs * 0.5, secs * 0.75, secs - 1.0]
    rd = imageio_ffmpeg.read_frames(path)
    meta = next(rd)
    w, h = meta["size"]
    want = sorted(int(t * 24) for t in times)
    got, i = {}, 0
    for f in rd:
        if i in want:
            got[i] = Image.frombuffer("RGB", (w, h), f, "raw", "RGB", 0, 1).resize((270, 480))
        i += 1
        if i > max(want):
            break
    sheet = Image.new("RGB", (270 * len(want), 500), "white")
    d = ImageDraw.Draw(sheet)
    for k, fi in enumerate(want):
        if fi in got:
            sheet.paste(got[fi], (k * 270, 20))
        d.text((k * 270 + 4, 4), f"{fi / 24:.1f}s", fill="black")
    sheet.save(out, quality=88)


if __name__ == "__main__":
    ts = [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
    main(sys.argv[1], sys.argv[2], ts)
