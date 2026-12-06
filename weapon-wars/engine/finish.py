"""Finishing pass: light grade, full->TV range, loudnorm -14 LUFS, NVENC (same recipe as viral-shorts).

    python weapon-wars/engine/finish.py w01-wars-d1
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import FFMPEG, OUT  # noqa: E402

RAW = Path(os.environ["WARS_RAW"]) if os.environ.get("WARS_RAW") else OUT / "raw"


def finish(vid: str) -> Path:
    raw = RAW / f"{vid}.mp4"
    dst = OUT / "videos" / f"{vid}.mp4"
    dst.parent.mkdir(parents=True, exist_ok=True)
    vf = "[0:v]eq=saturation=1.05:contrast=1.04,scale=in_range=full:out_range=limited,format=yuv420p[v]"
    cmd = [str(FFMPEG), "-v", "error", "-y", "-i", str(raw), "-filter_complex", vf, "-map", "[v]", "-map", "0:a",
           "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000",
           "-c:v", "h264_nvenc", "-preset", "p6", "-tune", "hq", "-rc", "vbr", "-cq", "21", "-b:v", "8M", "-maxrate", "12M", "-bufsize", "24M",
           "-spatial-aq", "1", "-temporal-aq", "1", "-profile:v", "high", "-bf", "3",
           "-r", "60", "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "smpte170m", "-color_primaries", "smpte170m", "-color_trc", "smpte170m",
           "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", str(dst)]
    r = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    if r.returncode:
        raise SystemExit(f"finish {vid} failed: {r.stderr[-1500:]}")
    return dst


if __name__ == "__main__":
    for v in sys.argv[1:]:
        print(f"{v} -> {finish(v)}")
