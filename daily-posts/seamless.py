"""Make a short loop seamlessly on Instagram / TikTok: no still tail, no silent tail, no gap at the restart.

    python daily-posts/seamless.py SRC OUT --end 34.4 [--start 0] [--fade 0.4]

The video is cut to [start, end] (end = a moment after the payoff, before the static hold). The opening
`fade` seconds are moved to the end and dissolved in (picture + sound), so the last frame flows straight
into the first frame: output = src[start+fade .. end] with its last `fade` s crossfaded into src[start .. start+fade].
Picture and sound are trimmed to exactly the same frame count, so the player restarts with no hold.
"""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
FFMPEG = REPO / ".venv" / "Lib" / "site-packages" / "imageio_ffmpeg" / "binaries" / "ffmpeg-win-x86_64-v7.1.exe"
FPS = 60


def snap(t: float) -> float:
    return round(t * FPS) / FPS


def make(src: Path, out: Path, start: float, end: float, fade: float = 0.4):
    s, e, d = snap(start), snap(end), snap(fade)
    body = e - s - d  # output length
    fg = (
        f"[0:v]trim=start={s + d:.5f}:end={e:.5f},setpts=PTS-STARTPTS,fps=60,format=yuv420p[va];"
        f"[1:v]trim=start={s:.5f}:end={s + d:.5f},setpts=PTS-STARTPTS,fps=60,format=yuv420p[vb];"
        f"[va][vb]xfade=transition=fade:duration={d:.5f}:offset={body - d:.5f}[v];"
        f"[0:a]atrim=start={s + d:.5f}:end={e:.5f},asetpts=PTS-STARTPTS[aa];"
        f"[1:a]atrim=start={s:.5f}:end={s + d:.5f},asetpts=PTS-STARTPTS[ab];"
        # limit at -1 dBFS with auto-level OFF: alimiter's default level=1 re-normalises the output back up to 0 dBFS,
        # and AAC then overshoots it (TOKEN BY TOKEN day 17 at +1.7 dB, day 4 at +1.35 dB)
        f"[aa][ab]acrossfade=d={d:.5f}:c1=qsin:c2=qsin,alimiter=limit=0.89:level=0,atrim=end={body:.5f}[a]"
    )
    cmd = [str(FFMPEG), "-hide_banner", "-loglevel", "error", "-y", "-i", str(src), "-i", str(src), "-filter_complex", fg,
           "-map", "[v]", "-map", "[a]", "-frames:v", str(round(body * FPS)), "-t", f"{body:.5f}",
           "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-maxrate", "11M", "-bufsize", "22M", "-profile:v", "high",
           "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "smpte170m", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    print(f"{out.name}: {body:.2f}s loop (cut {s:.2f}-{e:.2f}, {d:.2f}s dissolve into the opening)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--end", type=float, required=True)
    ap.add_argument("--fade", type=float, default=0.4)
    a = ap.parse_args()
    make(Path(a.src), Path(a.out), a.start, a.end, a.fade)
