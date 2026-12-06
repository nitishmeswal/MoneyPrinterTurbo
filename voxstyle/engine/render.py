"""Render a film module to video, in parallel parts.

.venv\\Scripts\\python.exe voxstyle\\engine\\render.py <film_dir> preview t1,t2,...   -> <film>/preview.jpg (contact sheet)
.venv\\Scripts\\python.exe voxstyle\\engine\\render.py <film_dir> video [workers]     -> <film>/clips/picture.mp4 (silent)
"""
import importlib.util
import os
import subprocess
import sys
import time

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anim  # noqa: E402


def load(film_dir):
    spec = importlib.util.spec_from_file_location("film", os.path.join(film_dir, "film.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.build()


def part(film_dir, i, n, out):
    f = load(film_dir)
    total = int(round(f.duration * anim.FPS))
    a, b = total * i // n, total * (i + 1) // n
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{anim.W}x{anim.H}",
           "-r", str(anim.FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    for fr in range(a, b):
        p.stdin.write(f.frame(fr / anim.FPS).tobytes())
        if (fr - a) % 150 == 0:
            print(f"part {i}: {fr - a}/{b - a} frames, {time.time() - t0:.0f}s", flush=True)
    p.stdin.close()
    p.wait()


def main():
    film_dir, mode = sys.argv[1], sys.argv[2]
    if mode == "preview":
        f = load(film_dir)
        ts = [float(x) for x in sys.argv[3].split(",")]
        tw, tht = (640, 360) if anim.W >= anim.H else (360, 640)
        th = [f.frame(t).resize((tw, tht), Image.LANCZOS) for t in ts]
        cols = 3 if anim.W >= anim.H else 5
        sheet = Image.new("RGB", (tw * cols, tht * ((len(th) + cols - 1) // cols)), "black")
        for k, im in enumerate(th):
            sheet.paste(im, ((k % cols) * tw, (k // cols) * tht))
        out = sys.argv[4] if len(sys.argv) > 4 else os.path.join(film_dir, "preview.jpg")
        sheet.save(out, quality=88)
        print("preview", out, f"duration {f.duration:.1f}s")
    elif mode == "frame":
        f = load(film_dir)
        f.frame(float(sys.argv[3])).save(sys.argv[4])
    elif mode == "part":
        part(film_dir, int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
    elif mode == "video":
        n = int(sys.argv[3]) if len(sys.argv) > 3 else 6
        d = os.path.join(film_dir, "clips")
        os.makedirs(d, exist_ok=True)
        outs = [os.path.join(d, f"part_{i:02d}.mp4") for i in range(n)]
        procs = [subprocess.Popen([sys.executable, __file__, film_dir, "part", str(i), str(n), outs[i]]) for i in range(n)]
        for p in procs:
            p.wait()
        lst = os.path.join(d, "parts.txt")
        with open(lst, "w") as fh:
            fh.writelines(f"file '{os.path.abspath(o)}'\n" for o in outs)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                        os.path.join(d, "picture.mp4")], check=True)
        print("picture", os.path.join(d, "picture.mp4"))
    elif mode == "final":
        name = sys.argv[3] if len(sys.argv) > 3 else os.path.basename(os.path.abspath(film_dir))
        d = os.path.join(film_dir, "final")
        os.makedirs(d, exist_ok=True)
        out = os.path.join(d, name + ".mp4")
        ff = r"C:\AI\tools\ffmpeg\bin\ffmpeg.exe"          # full build (the PATH ffmpeg has no loudnorm)
        subprocess.run([ff if os.path.exists(ff) else "ffmpeg", "-y", "-loglevel", "error", "-i",
                        os.path.join(film_dir, "clips", "picture.mp4"),
                        "-i", os.path.join(film_dir, "audio", "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                        "-shortest", "-movflags", "+faststart", out], check=True)
        print("final", out)


if __name__ == "__main__":
    main()
