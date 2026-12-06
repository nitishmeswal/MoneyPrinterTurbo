"""Soundtracks for the 20 style references, synthesised on the beat grid of each film.

Each track is a list of sections (beat ranges with a mood), plus the beats where the picture hits (impacts),
risers into them, and half-beat mutes (the "drop out" before a hit that every pro edit uses).

KEEP IN SYNC: `bpm` and the beat numbers here must match the film's FilmDef in motion/src/styles/<file>.tsx.

    python design-work/audio/score.py all
    python design-work/audio/score.py s01 s02
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("song", HERE / "song.py")
cm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cm)
Song, P, write_wav, SR = cm.Song, cm.P, cm.write_wav, cm.SR
OUT = HERE.parent / "motion" / "public" / "music"

KEYS = {
    "Fm": [(41, [65, 68, 72]), (37, [65, 68, 73]), (44, [63, 68, 72]), (39, [63, 67, 70])],
    "Am": [(45, [64, 69, 72]), (41, [65, 69, 72]), (36, [64, 67, 72]), (43, [62, 67, 71])],
    "Dm": [(38, [62, 65, 69]), (34, [62, 65, 70]), (41, [60, 65, 69]), (36, [60, 64, 67])],
    "Em": [(40, [64, 67, 71]), (36, [64, 67, 72]), (43, [62, 67, 71]), (38, [62, 66, 69])],
    "Bm": [(35, [62, 66, 71]), (31, [62, 67, 71]), (38, [62, 66, 69]), (33, [61, 64, 69])],
    "Gm": [(43, [62, 67, 70]), (39, [63, 67, 70]), (34, [62, 65, 70]), (41, [60, 65, 69])],
    "Cm": [(36, [60, 63, 67]), (32, [60, 63, 68]), (39, [63, 67, 70]), (34, [62, 65, 70])],
    "C": [(36, [60, 64, 67]), (43, [59, 62, 67]), (45, [60, 64, 69]), (41, [60, 65, 69])],
    "G": [(43, [62, 67, 71]), (38, [62, 66, 69]), (40, [64, 67, 71]), (36, [64, 67, 72])],
    "D": [(38, [62, 66, 69]), (45, [61, 64, 69]), (47, [62, 66, 71]), (43, [62, 67, 71])],
    "F#m": [(42, [61, 66, 69]), (38, [62, 66, 69]), (45, [61, 64, 69]), (40, [59, 64, 68])],
    "Ebm": [(39, [63, 66, 70]), (35, [63, 66, 71]), (42, [61, 66, 70]), (37, [61, 65, 68])],
}

# moods: named grooves (Song.groove kwargs)
MOOD = {
    "air": dict(kick="none", clap=False, hats=False, shaker=False, bass="long", pluck=None, pad=True, keys=True, v=0.75),
    "pulse": dict(kick="pulse", clap=False, hats=True, shaker=True, bass="long", pluck=P(0, 3, 6, 10, 13), bright=0.6, pad=True, v=0.75),
    "tick": dict(kick="none", clap=False, hats=False, shaker=False, bass="long", pluck=P(0, 4, 8, 12), bright=0.5, pad=True, ticks=True, v=0.7),
    "build": dict(kick="four", clap=False, hats=True, shaker=True, bass="off", pluck=P(0, 3, 6, 10, 13), bright=0.85, pad=True, v=0.85),
    "drive": dict(kick="four", clap=True, hats=True, shaker=True, open_hats=True, bass="drive", pluck=P(0, 3, 6, 8, 11, 14), bright=1.15, pad=True, v=1.0),
    "half": dict(kick="half", clap=True, hats=True, shaker=False, bass="roll", pluck=P(0, 6, 10), bright=0.8, pad=True, v=0.9),
    "lofi": dict(kick="half", clap=True, hats=True, shaker=True, bass="long", pluck=None, pad=True, keys=True, v=0.75),
    "keys": dict(kick="none", clap=False, hats=False, shaker=True, bass="long", pluck=None, pad=True, keys=True, v=0.7),
    # four-on-the-floor without the pluck line (when the picture plays its own notes, S23)
    "beat": dict(kick="four", clap=False, hats=True, shaker=True, bass="off", pluck=None, bright=0.8, pad=True, v=0.8),
    "kit": dict(kick="four", clap=True, hats=True, shaker=True, open_hats=True, bass="drive", pluck=None, bright=1.0, pad=True, v=0.95),
}


def make(bpm, total, key, sections, hits=(), risers=(), mutes=(), stabs=(), end=None, tail=1.2):
    s = Song(bpm, total, tail, KEYS[key])
    for a, b, mood in sections:
        s.groove(a, b, **MOOD[mood])
    for a, b in risers:
        s.riser(a, b, 0.7)
    for a, b in mutes:
        s.mute(a, b)
    for b in hits:
        s.impact(b, 0.8, 1.0)
    for b in stabs:
        s.stab(b, s.chord_at(b)[1], 0.8)
    if end is not None:
        root, chord = s.chord_at(end)
        s.stab(end, chord + [chord[0] + 12], 0.9)
        s.pad(end, [c - 12 for c in chord], max(2, total - end), 0.9)
        s.bass(end, root, max(2, total - end), 0.7)
    return s


# film id -> track (beats).  Each film's header comment explains its beat plan.
TRACKS = {
    "s01": dict(bpm=120, total=24, key="Fm", sections=[(8, 16, "half"), (16, 23, "drive")], hits=[0, 1, 2, 3, 8, 16], risers=[(12, 16)], mutes=[(15.5, 16)], end=23),
    "s02": dict(bpm=110, total=24, key="D", sections=[(0, 8, "air"), (8, 22, "pulse")], hits=[8, 22], risers=[(4, 8), (18, 22)], mutes=[(7.5, 8)], end=22),
    "s03": dict(bpm=100, total=22, key="Cm", sections=[(0, 14, "tick"), (14, 21, "half")], hits=[14], risers=[(10, 14)], mutes=[(13.5, 14)], end=21),
    "s04": dict(bpm=124, total=26, key="Gm", sections=[(0, 4, "tick"), (4, 12, "build"), (12, 24, "drive")], hits=[12], risers=[(8, 12)], mutes=[(11.5, 12)], end=24),
    "s05": dict(bpm=118, total=26, key="Em", sections=[(0, 12, "pulse"), (12, 24, "drive")], hits=[12], risers=[(8, 12)], mutes=[(11.5, 12)], end=24),
    "s06": dict(bpm=116, total=28, key="Am", sections=[(0, 26, "pulse")], stabs=[0, 8, 16], end=26),
    "s07": dict(bpm=96, total=22, key="F#m", sections=[(0, 20, "lofi")], end=20),
    "s08": dict(bpm=120, total=28, key="Dm", sections=[(0, 8, "build"), (8, 26, "drive")], hits=[8], risers=[(4, 8)], mutes=[(7.5, 8)], end=26),
    "s09": dict(bpm=104, total=26, key="C", sections=[(0, 24, "keys")], stabs=[8, 16], end=24),
    "s10": dict(bpm=112, total=28, key="G", sections=[(0, 26, "pulse")], stabs=[0, 16], end=26),
    "s11": dict(bpm=122, total=26, key="Bm", sections=[(0, 8, "air"), (8, 16, "build"), (16, 24, "drive")], hits=[8, 16], risers=[(4, 8), (12, 16)], mutes=[(15.5, 16)], end=24),
    "s12": dict(bpm=84, total=24, key="Em", sections=[(0, 22, "keys")], stabs=[0, 8, 16], end=22),
    "s13": dict(bpm=118, total=30, key="D", sections=[(0, 28, "pulse")], end=28),
    "s14": dict(bpm=110, total=28, key="Am", sections=[(0, 4, "air"), (4, 26, "pulse")], stabs=[4], end=26),
    "s15": dict(bpm=120, total=28, key="Cm", sections=[(0, 4, "tick"), (4, 20, "build"), (20, 26, "drive")], hits=[20], risers=[(16, 20)], mutes=[(19.5, 20)], end=26),
    "s16": dict(bpm=100, total=24, key="Ebm", sections=[(0, 8, "air"), (8, 22, "half")], hits=[8, 16], risers=[(4, 8)], end=22),
    "s17": dict(bpm=128, total=26, key="Fm", sections=[(0, 24, "drive")], hits=[0, 8, 16], risers=[(20, 24)], end=24),
    "s18": dict(bpm=90, total=26, key="Dm", sections=[(0, 24, "air")], stabs=[0, 6, 12, 18], end=24),
    "s19": dict(bpm=140, total=36, key="Gm", sections=[(0, 8, "half"), (8, 16, "build"), (16, 34, "drive")], hits=[16, 24], risers=[(12, 16), (20, 24)], mutes=[(15.5, 16)], end=34),
    "s20": dict(bpm=100, total=22, key="Am", sections=[(0, 16, "lofi")], hits=[16], end=20),
    # organic beat-morph series: a kick on EVERY beat (the picture changes state on each one)
    "s21": dict(bpm=120, total=30, key="D", sections=[(0, 16, "build"), (16, 28, "drive")], hits=[16], risers=[(12, 16)], mutes=[(15.5, 16)], end=28),
    "s22": dict(bpm=100, total=26, key="Em", sections=[(0, 8, "beat"), (8, 24, "drive")], hits=[4, 16], risers=[(12, 16)], mutes=[(15.5, 16)], end=24),
    "s23": dict(bpm=110, total=26, key="Am", sections=[(0, 16, "beat"), (16, 24, "kit")], hits=[16], risers=[(12, 16)], mutes=[(15.5, 16)], end=24),
    "s24": dict(bpm=124, total=26, key="Em", sections=[(0, 8, "build"), (8, 24, "drive")], hits=[8, 16], risers=[(12, 16)], mutes=[(15.5, 16)], end=24),
    "s25": dict(bpm=118, total=28, key="C", sections=[(0, 20, "beat"), (21, 26, "drive")], hits=[21], risers=[(17, 20)], mutes=[(20, 21)], end=26),
    "s26": dict(bpm=110, total=26, key="Dm", sections=[(0, 16, "build"), (17, 24, "drive")], hits=[17], risers=[(13, 16)], end=24),
    "s27": dict(bpm=120, total=28, key="Bm", sections=[(1, 13, "beat"), (13, 25, "build")], hits=[13, 25], risers=[(21, 25)], mutes=[(24.5, 25)], end=25),
    "s28": dict(bpm=100, total=20, key="G", sections=[(0, 8, "beat"), (8, 16, "drive")], hits=[8], risers=[(4, 8)], mutes=[(7.5, 8)], end=16),
    "s29": dict(bpm=116, total=26, key="Gm", sections=[(0, 8, "beat"), (8, 16, "build"), (16, 24, "drive")], hits=[16], risers=[(12, 16)], mutes=[(15.5, 16)], end=24),
    "s30": dict(bpm=104, total=26, key="Ebm", sections=[(0, 8, "build"), (8, 23, "drive")], hits=[8, 16], risers=[(4, 8)], mutes=[(7.5, 8)], end=23),
}


def build(name: str) -> None:
    s = make(**TRACKS[name])
    audio = s.render()
    write_wav(OUT / f"{name}.wav", audio)
    print(f"{name}: {audio.shape[1] / SR:.1f}s  {s.bpm} BPM", flush=True)


if __name__ == "__main__":
    names = sys.argv[1:] or ["all"]
    for n in (TRACKS if names == ["all"] else names):
        build(n)
