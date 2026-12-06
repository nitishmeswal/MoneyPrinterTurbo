"""Shared helpers for the frame-rendered series (physics-vault, chemistry-lab, blender-fusion, rings):
ffmpeg pipe writer, PIL text with outlines, the instavideos synth (loaded by path), seamless loop finish.

    from kit import VideoWriter, text, A, FFMPEG, font
"""

from __future__ import annotations

import importlib.util
import subprocess
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[1]
FFMPEG = REPO / ".venv" / "Lib" / "site-packages" / "imageio_ffmpeg" / "binaries" / "ffmpeg-win-x86_64-v7.1.exe"
W, H = 1080, 1920
FONTS = {"black": r"C:\Windows\Fonts\seguibl.ttf", "bold": r"C:\Windows\Fonts\segoeuib.ttf", "impact": r"C:\Windows\Fonts\impact.ttf",
         "bahn": r"C:\Windows\Fonts\bahnschrift.ttf"}


def _load_audio():
    p = REPO / "instavideos" / "engine" / "audio.py"
    spec = importlib.util.spec_from_file_location("ds_audio_kit", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


A = _load_audio()
SR = A.SR


@lru_cache(maxsize=64)
def font(name: str, size: int):
    f = ImageFont.truetype(FONTS[name], size)
    if name == "bahn":
        try:
            f.set_variation_by_name("Bold")
        except Exception:  # noqa: BLE001
            pass
    return f


def text(img: Image.Image, s: str, x: float, y: float, size: int = 80, fill=(255, 255, 255), name: str = "black", anchor: str = "mm",
         stroke: int = 0, stroke_fill=(0, 0, 0), shadow: int = 0, alpha: float = 1.0, scale: float = 1.0):
    """Draw text centred on (x, y) by default. alpha/scale for pops."""
    if alpha <= 0.01 or scale <= 0.01:
        return
    sz = max(4, int(size * scale))
    f = font(name, sz)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    if shadow:
        d.text((x + shadow * 0.4, y + shadow), s, font=f, anchor=anchor, fill=(0, 0, 0, int(150 * alpha)), stroke_width=stroke, stroke_fill=(0, 0, 0, int(150 * alpha)))
    fc = tuple(fill[:3]) + (int(255 * alpha),)
    sc = tuple(stroke_fill[:3]) + (int(255 * alpha),)
    d.text((x, y), s, font=f, anchor=anchor, fill=fc, stroke_width=stroke, stroke_fill=sc)
    img.alpha_composite(layer) if img.mode == "RGBA" else img.paste(layer, (0, 0), layer)


def pill(img: Image.Image, s: str, x: float, y: float, size=34, bg=(255, 209, 102), fg=(17, 17, 17), name="black", pad=(22, 8)):
    f = font(name, size)
    d = ImageDraw.Draw(img)
    l, t, r, b = d.textbbox((x, y), s, font=f, anchor="mm")
    d.rounded_rectangle((l - pad[0], t - pad[1], r + pad[0], b + pad[1]), radius=14, fill=bg)
    d.text((x, y), s, font=f, anchor="mm", fill=fg)


class VideoWriter:
    """Pipe RGB frames (H, W, 3 uint8) into ffmpeg; mux a wav at the end."""

    def __init__(self, out: Path, fps: int = 60, wav: Path | None = None, size=(W, H)):
        self.out = Path(out)
        self.out.parent.mkdir(parents=True, exist_ok=True)
        cmd = [str(FFMPEG), "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size[0]}x{size[1]}",
               "-r", str(fps), "-i", "-"]
        if wav:
            cmd += ["-i", str(wav)]
        cmd += ["-c:v", "h264_nvenc", "-preset", "p6", "-rc", "vbr", "-cq", "19", "-b:v", "9M", "-maxrate", "12M", "-bufsize", "24M",
                "-pix_fmt", "yuv420p", "-colorspace", "smpte170m", "-color_range", "tv", "-vf", "scale=out_range=tv:out_color_matrix=bt601"]
        if wav:
            cmd += ["-c:a", "aac", "-b:a", "256k", "-shortest"]
        cmd += ["-movflags", "+faststart", str(self.out)]
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        self.n = 0

    def add(self, frame):
        if isinstance(frame, Image.Image):
            frame = np.asarray(frame.convert("RGB"))
        self.p.stdin.write(np.ascontiguousarray(frame, dtype=np.uint8).tobytes())
        self.n += 1

    def close(self):
        self.p.stdin.close()
        if self.p.wait():
            raise RuntimeError(f"ffmpeg failed for {self.out}")
        return self.out


def seamless(src: Path, out: Path, end: float, start: float = 0.0, fade: float = 0.4):
    """The daily-posts loop finish (cut still tail, dissolve the end into the opening)."""
    spec = importlib.util.spec_from_file_location("seamless_kit", REPO / "daily-posts" / "seamless.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.make(Path(src), Path(out), start, end, fade)


def ease_out_back(x, s=1.70158):
    x = min(max(x, 0.0), 1.0) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)
