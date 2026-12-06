"""Timestamped contact sheets of a long video: sheets.py <video> <out_dir> [step_s] [start_s] [end_s]."""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1], Path(sys.argv[2])
step = float(sys.argv[3]) if len(sys.argv) > 3 else 15
start = float(sys.argv[4]) if len(sys.argv) > 4 else 0
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src]))
end = float(sys.argv[5]) if len(sys.argv) > 5 else dur
out.mkdir(parents=True, exist_ok=True)
W, H, COLS, ROWS = 320, 134, 6, 8
font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 16)


def grab(t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", src, "-frames:v", "1",
                          "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.frombytes("RGB", (W, H), raw) if len(raw) == W * H * 3 else Image.new("RGB", (W, H))


def hms(t):
    t = int(t)
    return f"{t // 3600}:{t % 3600 // 60:02d}:{t % 60:02d}"


times = [start + i * step for i in range(int((end - start) / step))]
with ThreadPoolExecutor(8) as ex:
    frames = list(ex.map(grab, times))
per = COLS * ROWS
for s in range(0, len(frames), per):
    sheet = Image.new("RGB", (COLS * W, ROWS * H))
    d = ImageDraw.Draw(sheet)
    for i, (t, im) in enumerate(zip(times[s:s + per], frames[s:s + per])):
        x, y = i % COLS * W, i // COLS * H
        sheet.paste(im, (x, y))
        d.rectangle([x, y, x + 74, y + 20], fill="black")
        d.text((x + 3, y + 1), hms(t), fill="yellow", font=font)
    p = out / f"sheet_{hms(times[s]).replace(':', '-')}.jpg"
    sheet.save(p, quality=85)
    print(p)
