"""Paths and helpers for Weapon Wars (pixel weapon battles for @daily.sensory)."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # weapon-wars/
REPO = ROOT.parent
MOTION = ROOT / "motion"
PUBLIC = MOTION / "public"
DATA = PUBLIC / "data"
AUDIO = PUBLIC / "audio"
SPECS = ROOT / "specs"
OUT = ROOT / "out"
FFMPEG = REPO / ".venv" / "Lib" / "site-packages" / "imageio_ffmpeg" / "binaries" / "ffmpeg-win-x86_64-v7.1.exe"
FPS = 60


def _load_audio():
    """The instavideos synth (Mix + noise helpers), loaded by path so its common.py can't shadow ours."""
    p = REPO / "instavideos" / "engine" / "audio.py"
    spec = importlib.util.spec_from_file_location("ds_audio", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


A = _load_audio()


def load_spec(vid: str) -> dict:
    for p in SPECS.rglob(f"{vid}.json"):
        return json.loads(p.read_text(encoding="utf-8"))
    raise SystemExit(f"no spec {vid} in {SPECS}")


def all_specs() -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(SPECS.rglob("*.json"))]


def write_data(vid: str, data: dict) -> Path:
    DATA.mkdir(parents=True, exist_ok=True)
    p = DATA / f"{vid}.json"
    p.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    return p
