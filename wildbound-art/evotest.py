"""Probe: build an evolution line + egg from one base still with Qwen-Image-Edit (identity carries over)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "realdrama", "engine"))
import comfy  # noqa: E402

D = os.path.join(os.path.dirname(__file__), "out", "styletest")
BASE = os.path.join(D, "kindlet_11.png")

KEEP = ("Keep exactly the same art style: clean bold dark outlines, cel shading, same colour palette, same species identity. "
        "Full body, centered, three-quarter view, plain flat pure white background.")

STEPS = [
    ("egg", BASE, "Replace the creature with its egg: a single smooth rounded egg standing upright, patterned with this creature's "
     "ember-orange and soot-brown colours, a small flame-shaped marking on the front, glossy highlight. Only the egg, no creature. " + KEEP),
    ("stage2", BASE, "Evolve this creature into its second stage: an adolescent version, taller and leaner, longer legs, bigger flame "
     "tail with two tips, a flame mane starting on the neck, confident expression. " + KEEP),
]

if __name__ == "__main__":
    prev = None
    for name, src, prompt in STEPS:
        out = os.path.join(D, f"kindlet_{name}.png")
        comfy.edit([src], prompt, out, seed=5, size=(1024, 1024))
        print("wrote", out, flush=True)
        prev = out
    # stage 3 and 4 chain from the previous stage so each step stays a small change
    s3 = os.path.join(D, "kindlet_stage3.png")
    comfy.edit([prev], "Evolve this creature into its third stage: a powerful adult beast, muscular build, full blazing flame mane, "
               "glowing ember markings along the body, fierce proud stance. " + KEEP, s3, seed=5, size=(1024, 1024))
    print("wrote", s3, flush=True)
    s4 = os.path.join(D, "kindlet_stage4.png")
    comfy.edit([s3], "Evolve this creature into its final legendary stage: a majestic large flame beast with obsidian armour plates "
               "on the shoulders, a crown of fire between the ears, three blazing tails, molten-gold eyes, regal and imposing. " + KEEP,
               s4, seed=5, size=(1024, 1024))
    print("wrote", s4, flush=True)
