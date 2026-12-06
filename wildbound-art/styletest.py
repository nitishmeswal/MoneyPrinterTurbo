"""Quick style probe: a few creature stills with candidate style prompts."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "realdrama", "engine"))
import comfy  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "out", "styletest")

STYLE = (
    "Official creature design for an original monster-collecting video game. {subject}. "
    "One single creature, full body visible head to toe, centered, three-quarter view, standing pose. "
    "Clean bold dark outlines, cel shading with crisp two-tone shadows and a soft rim light, saturated harmonious colours, "
    "appealing chunky silhouette, big expressive eyes, polished hand-drawn 2D game illustration. "
    "Plain flat pure white background, nothing else in the image, no ground, no shadow on the floor, no text, no frame."
)

SUBJECTS = {
    "kindlet": "A small fire-element fox-pup creature with ember-orange fur, a flickering flame tail tip, soot-black paws and cheeky grin",
    "brinny": "A small water-element hermit-crab creature with a pale turquoise rounded shell, stubby claws and sleepy friendly eyes",
}

if __name__ == "__main__":
    for name, subject in SUBJECTS.items():
        for seed in (11, 22):
            out = os.path.join(OUT, f"{name}_{seed}.png")
            comfy.still(STYLE.format(subject=subject), out, w=1024, h=1024, seed=seed, steps=9)
            print("wrote", out, flush=True)
