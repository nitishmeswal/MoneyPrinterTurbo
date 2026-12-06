r"""The daily.sensory live progress screen, watching viral-shorts instead of instavideos.

    .\.venv\Scripts\python.exe viral-shorts\progress.py              # follows the newest viral-shorts\out\batch*.log

Same screen as instavideos\progress.py (redraws in place every 2 s: batch bar, the video
rendering now, per-series bars, speed, ETA, GPU / NVENC use, latest log lines). Read-only.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("ds_progress", HERE.parent / "instavideos" / "progress.py")
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)

P.ROOT = HERE
P.OUT = HERE / "out"
P.DATA = HERE / "motion" / "public" / "data"
P.SPECS = HERE / "specs"
P.STATUS = P.OUT / "render_status.json"
P.ACCOUNTS = {"i": "play", "p": "mech"}
P.all_ids = lambda: sorted(p.stem for p in P.SPECS.rglob("*.json"))

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    P.main()
