import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "realdrama", "engine"))
import comfy  # noqa: E402

D = os.path.join(os.path.dirname(__file__), "out", "styletest")
KEEP = ("Keep exactly the same art style: clean bold dark outlines, cel shading, same colour palette. "
        "Body plan stays the same: a four-legged quadruped animal standing on all four paws, not humanoid, not standing upright. "
        "Full body, centered, three-quarter view, plain flat pure white background.")

for mp in (1.0, 0.75):
    t = time.time()
    out = os.path.join(D, f"kindlet_stage2_mp{mp}.png")
    comfy.edit([os.path.join(D, "kindlet_11.png")],
               "Evolve this creature into its second stage: a bigger adolescent fox-beast, longer body, bigger flame tail "
               "with two tips, a short flame mane on the neck, confident expression. " + KEEP, out, seed=5, mp=mp, size=(1024, 1024))
    print(f"mp={mp} {time.time() - t:.0f}s {out}", flush=True)
