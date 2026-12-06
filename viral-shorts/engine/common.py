"""Paths and helpers shared by the viral-shorts engines (play = interactive, mech = physics)."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # viral-shorts/
REPO = ROOT.parent
MOTION = ROOT / "motion"
PUBLIC = MOTION / "public"
DATA = PUBLIC / "data"
AUDIO = PUBLIC / "audio"
SPECS = ROOT / "specs"
OUT = ROOT / "out"
FFMPEG = REPO / ".venv" / "Lib" / "site-packages" / "imageio_ffmpeg" / "binaries" / "ffmpeg-win-x86_64-v7.1.exe"
FPS = 60
W, H = 1080, 1920

# account folder per id prefix: i = interactive (play along), p = physics mechanisms
ACCOUNTS = {"i": "play", "p": "mech", "b": "play", "c": "play", "s": "play", "x": "play", "r": "play"}


def _load_audio():
    """The instavideos synth (every sound generated in code), loaded by path so its folder's common.py can't shadow ours."""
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


class TL:
    """A timeline: instruction steps on screen + sound cues."""

    def __init__(self, seconds: float):
        self.sec = seconds
        self.steps: list[dict] = []
        self.cues: list[tuple] = []

    def step(self, t0, t1, text, sub=None, **kw):
        self.steps.append({"t0": round(t0, 3), "t1": round(t1, 3), "text": text, **({"sub": sub} if sub else {}), **kw})

    def cue(self, t, kind, *args, gain=0.5):
        self.cues.append((round(t, 4), kind, args, gain))


FX = ("tick", "pop", "thud", "brick", "whoosh", "flip", "buzz", "crack", "kick", "hat", "snare", "crash", "riser")


def sound(spec: dict, tl: TL, payoff_t: float):
    mix = A.Mix(tl.sec)
    m = spec.get("music", {})
    A.music_bed(mix, tl.sec, bpm=m.get("bpm", 120), root=m.get("root", 45), mode=m.get("mode", "minor"), hit=payoff_t,
                gain=m.get("gain", 0.28), style=m.get("style", "drive"), seed=spec.get("seed0", 7) % 97)
    for t, kind, args, gain in tl.cues:
        if kind in FX:
            mix.add(A.fx(kind, int(t * 10) % 3 if kind in ("tick", "flip", "whoosh", "brick", "crack", "hat") else 0), t, gain)
        elif kind == "note":
            mix.add(A.tone(args[1] if len(args) > 1 else "marimba", args[0]), t, gain)
        elif kind == "bell":
            mix.add(A.tone("bell", args[0]), t, gain)
        elif kind == "sting":
            mix.add(A.sting(args[0] if args else 60, args[1] if len(args) > 1 else 2), t, gain)
        elif kind == "sparkle":
            mix.add(A.sparkle(int(t * 7)), t, gain)
        elif kind == "ding":
            mix.add(A.tone("bell", 84), t, gain)
            mix.add(A.tone("bell", 91), t + 0.08, gain * 0.7)
    mix.write(AUDIO / f"{spec['id']}.wav", tl.sec)
