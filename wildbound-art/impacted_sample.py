"""Impacted (Vexaroth-corrupted) variant trial: a Qwen-Image-Edit pass over chosen normal forms.

Usage: python impacted_sample.py OUT_DIR SRC1 [SRC2 ...]
Rule (see docs/design/art-direction.md): the design is kept; materials are corrupted; the aura breaks the silhouette.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "realdrama", "engine"))
import comfy  # noqa: E402

_orig_get = comfy._get
comfy._get = lambda path, timeout=10: _orig_get(path, max(timeout, 90))

IMPACTED = (
    "Turn this creature into its corrupted 'Impacted' version. It must stay exactly the same creature: same species, same pose, "
    "same body shape, same anatomy and same design details. Corrupt its materials: its colours become darker and sickly, "
    "its hide turns bruised violet-black and its fur turns dried-blood crimson; every warm orange glow becomes a toxic "
    "crimson-magenta glow. Glowing crimson-violet veins crawl across its whole body. A few jagged dark-violet corrupted crystal "
    "growths burst asymmetrically out of its back and shoulders. Its eyes glow magenta, with a furious snarling expression and "
    "bared teeth. A large swirling aura of dark violet smoke and magenta wisps surrounds it and spills beyond its silhouette. "
    "Keep exactly the same art style and rendering. Plain flat pure white background, only this one creature."
)

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
if not comfy.alive():
    comfy.restart()
for src in sys.argv[2:]:
    dst = os.path.join(out, "impacted__" + os.path.basename(src))
    if not os.path.exists(dst):
        comfy.edit([src], IMPACTED, dst, seed=7, size=(1024, 1024))
        print("done", dst, flush=True)
