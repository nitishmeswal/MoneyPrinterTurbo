"""Shared paths and helpers for discfilm (read -> chunk -> edit -> pack -> disc)."""
import json
import subprocess
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAW = Path(r"C:\AI\discfilm-raw")          # big files live on the NVMe, never in the repo
PY = r"C:\AI\comfy-env\Scripts\python.exe"


def proj_dir(name):
    d = RAW / name
    d.mkdir(parents=True, exist_ok=True)
    return d


def load_manifest(name):
    return json.loads((proj_dir(name) / "manifest.json").read_text())


def save_manifest(name, m):
    p = proj_dir(name) / "manifest.json"
    p.write_text(json.dumps(m, indent=1))


def probe(src):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height,r_frame_rate:format=duration", "-of", "json", src])
    j = json.loads(out)
    s = j["streams"][0]
    a, b = s["r_frame_rate"].split("/")
    return {"w": s["width"], "h": s["height"], "fps": float(a) / float(b), "fps_str": s["r_frame_rate"],
            "duration": float(j["format"]["duration"])}


def read_frames(src, w, h, start=None, end=None, extra=()):
    """Yield RGB uint8 frames (h, w, 3) decoded by ffmpeg, scaled to w x h."""
    cmd = ["ffmpeg", "-v", "error"]
    if start is not None:
        cmd += ["-ss", f"{start:.3f}"]
    cmd += ["-i", str(src)]
    if end is not None:
        cmd += ["-t", f"{end - (start or 0):.3f}"]
    cmd += [*extra, "-vf", f"scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=w * h * 3 * 4)
    n = w * h * 3
    while True:
        buf = p.stdout.read(n)
        if len(buf) < n:
            break
        yield np.frombuffer(buf, np.uint8).reshape(h, w, 3)
    p.wait()


class FrameWriter:
    """Pipe RGB frames into an ffmpeg encode."""

    def __init__(self, path, w, h, fps_str, crf=14, extra=()):
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                                   "-r", fps_str, "-i", "-", *extra, "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
                                   "-pix_fmt", "yuv420p", str(path)], stdin=subprocess.PIPE)

    def write(self, frame):
        self.p.stdin.write(np.ascontiguousarray(frame, dtype=np.uint8).tobytes())

    def close(self):
        self.p.stdin.close()
        self.p.wait()
