"""Soundtracks for the 2026-11-14 Flayel films, in the shape of the RecapHub remake's music
(recaphub-videos/2026-11-14/compose2.py, same synth engine): a sparse intro under the hook, a build
where the product starts, a half-beat stop and a drop on the payoff, the end chord on the end card.
Neat, punchy and not loud; the finished films are mastered to -16 LUFS.

    python flayel-videos/2026-11-14/compose.py all
    python flayel-videos/2026-11-14/compose.py teaser hero
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
spec = importlib.util.spec_from_file_location("compose2", REPO / "recaphub-videos" / "2026-11-14" / "compose2.py")
c2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c2)
P, ref_style, KEYS, write_wav, SR = c2.P, c2.ref_style, c2.KEYS, c2.write_wav, c2.SR
OUT = HERE / "motion" / "public" / "music"

# Each film's music follows its cut plan (beats): stabs on hook lines, the build where the product
# starts, the drop on the payoff, the end card. `total` = the film's last beat.
TRACKS = {
    "teaser": dict(bpm=132, total=44, key="Fm", stabs=[0, 1, 4.5], build=8, drop=30, end=36, lead=P(0, 3, 6, 10, 13)),
    "intro": dict(bpm=124, total=96, key="Dm", stabs=[0, 1, 5], build=12, drop=74, end=88, lead=P(0, 3, 7, 10, 14)),
    "hero": dict(bpm=128, total=120, key="Am", stabs=[0, 3.5], build=14, drop=95, end=110, lead=P(2, 6, 10, 13, 14)),
    "voice": dict(bpm=126, total=72, key="Em", stabs=[0, 2, 4], build=8, drop=48, end=64, lead=P(0, 3, 6, 8, 11)),
    "cards": dict(bpm=134, total=64, key="Bm", stabs=[0, 2], build=8, drop=44, end=56, lead=P(0, 2, 6, 10, 12, 14)),
    "steps": dict(bpm=128, total=88, key="Gm", stabs=[0, 2], build=8, drop=68, end=80, lead=P(0, 3, 7, 10, 14)),
    "personality": dict(bpm=122, total=72, key="Cm", stabs=[0, 3], build=10, drop=48, end=64, lead=P(2, 6, 10, 13, 14)),
    "momentum": dict(bpm=130, total=68, key="F#m", stabs=[0, 2, 4], build=8, drop=44, end=60, lead=P(0, 3, 6, 9, 12)),
    "formats": dict(bpm=136, total=88, key="C#m", stabs=[0, 2, 4, 6], build=8, drop=64, end=80, lead=P(0, 2, 4, 6, 8, 10, 12, 14)),
    "brain": dict(bpm=126, total=80, key="Ebm", stabs=[0, 3], build=10, drop=56, end=72, lead=P(0, 3, 6, 10, 12)),
    "thoughts": dict(bpm=124, total=72, key="G#m", stabs=[0, 4], build=10, drop=48, end=64, lead=P(0, 3, 6, 10, 13)),
    "crown": dict(bpm=120, total=76, key="Fm", stabs=[0, 3], build=10, drop=52, end=68, lead=P(0, 3, 7, 10, 14)),
    "score": dict(bpm=132, total=72, key="Am", stabs=[0, 2, 4], build=8, drop=48, end=64, lead=P(0, 3, 6, 8, 11)),
    "week": dict(bpm=128, total=64, key="Em", stabs=[0, 2], build=8, drop=40, end=56, lead=P(2, 6, 10, 13, 14)),
    "dash": dict(bpm=124, total=68, key="Bm", stabs=[0, 3], build=8, drop=44, end=60, lead=P(0, 3, 6, 10, 12)),
    "bird": dict(bpm=134, total=88, key="Dm", stabs=[0, 2, 4], build=10, drop=60, end=80, lead=P(0, 2, 6, 10, 12, 14)),
    "sessions": dict(bpm=126, total=68, key="Gm", stabs=[0, 3], build=8, drop=44, end=60, lead=P(0, 3, 7, 10, 14)),
    "milestones": dict(bpm=130, total=64, key="Cm", stabs=[0, 2], build=8, drop=36, end=56, lead=P(0, 3, 6, 9, 12)),
    "dump": dict(bpm=118, total=84, key="Ebm", stabs=[0], build=24, drop=56, end=76, lead=P(0, 3, 6, 10, 13)),
    "cold": dict(bpm=122, total=76, key="F#m", stabs=[0, 4], build=12, drop=52, end=68, lead=P(0, 3, 7, 10, 14)),
}


def build(name: str) -> None:
    c = dict(TRACKS[name])
    key = c.pop("key")
    s = ref_style(c.pop("bpm"), c.pop("total"), KEYS[key], **c)
    audio = s.render()
    OUT.mkdir(parents=True, exist_ok=True)
    write_wav(OUT / f"{name}.wav", audio)
    print(f"{name}: {audio.shape[1] / SR:.1f}s  {s.bpm} BPM  {key}")


if __name__ == "__main__":
    names = sys.argv[1:] or ["all"]
    for n in (TRACKS if names == ["all"] else names):
        build(n)
