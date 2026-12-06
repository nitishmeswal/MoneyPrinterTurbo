"""Finishing pass (same as instavideos): colour, vignette, grain, full->TV range, loudnorm -14 LUFS, NVENC.

    python viral-shorts/engine/finish.py i01-levels-d1
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import FFMPEG, OUT, load_spec  # noqa: E402

ENCODER = os.environ.get("FINISH_ENCODER", "nvenc")
LOOKS = {
    "play": {"sat": 1.06, "contrast": 1.05, "vig": "PI/7", "grain": 4},
    "mech": {"sat": 1.04, "contrast": 1.06, "vig": "PI/6", "grain": 5},
}


def finish(vid: str) -> Path:
    spec = load_spec(vid)
    look = LOOKS[spec["account"]]
    raw = Path(os.environ["VIRAL_RAW"]) / f"{vid}.mp4" if os.environ.get("VIRAL_RAW") else OUT / "raw" / f"{vid}.mp4"
    dst = OUT / spec["account"] / f"{vid}.mp4"
    dst.parent.mkdir(parents=True, exist_ok=True)
    vf = (f"[0:v]eq=saturation={look['sat']}:contrast={look['contrast']},"
          f"vignette=angle={look['vig']}:eval=init,noise=c0s={look['grain']}:c0f=t,"
          f"scale=in_range=full:out_range=limited,format=yuv420p[v]")
    if ENCODER == "nvenc":
        venc = ["-c:v", "h264_nvenc", "-preset", "p6", "-tune", "hq", "-rc", "vbr", "-cq", "23", "-b:v", "7M", "-maxrate", "10M", "-bufsize", "20M",
                "-spatial-aq", "1", "-temporal-aq", "1", "-profile:v", "high", "-bf", "3"]
    else:
        venc = ["-c:v", "libx264", "-preset", "medium", "-crf", "18"]
    cmd = [str(FFMPEG), "-v", "error", "-y", "-i", str(raw), "-filter_complex", vf, "-map", "[v]", "-map", "0:a",
           "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000",
           *venc, "-r", "60", "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "smpte170m", "-color_primaries", "smpte170m", "-color_trc", "smpte170m",
           "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", str(dst)]
    r = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    if r.returncode:
        raise SystemExit(f"finish {vid} failed: {r.stderr[-1500:]}")
    return dst


if __name__ == "__main__":
    for v in sys.argv[1:]:
        print(f"{v} -> {finish(v)}")
