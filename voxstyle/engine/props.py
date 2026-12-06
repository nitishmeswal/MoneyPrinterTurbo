"""Generate the few collage props that are not in the episode (Z-Image-Turbo via the realdrama ComfyUI driver).

Run with the repo .venv:  .venv\\Scripts\\python.exe voxstyle\\engine\\props.py <film_dir>
Each prop is drawn on a flat white ground so engine/cutout.py can lift it out.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "realdrama", "engine"))
import comfy  # noqa: E402

PROPS = {
    "dragon": ("a long serpentine East Asian dragon flying horizontally from left to right, its body in graceful S curves, "
               "flowing whiskers, small claws, flame-like mane, drawn as a detailed antique woodblock engraving with black ink "
               "crosshatching, isolated on a plain flat pure white background, the whole dragon inside the frame with white space "
               "around it", 1536, 640),
    "microwave": ("a single 1980s countertop microwave oven with a dark glass door and a dial panel, seen slightly from the "
                  "front, vintage magazine advertisement photograph, isolated on a plain flat pure white background, the whole "
                  "object inside the frame with white space around it", 1024, 1024),
    "fish": ("a single whole raw mackerel fish lying flat in side view, silver and blue striped skin, vintage scientific "
             "illustration photograph, isolated on a plain flat pure white background, the whole fish inside the frame with "
             "white space around it", 1280, 768),
    "paper": ("top-down flat scan of a large blank sheet of aged cream-coloured paper, subtle paper fibres, faint uneven "
              "warm stains, soft grain, evenly lit, the paper fills the entire frame edge to edge", 1920, 1088),
}

if __name__ == "__main__":
    out = os.path.join(sys.argv[1], "frames", "props")
    os.makedirs(out, exist_ok=True)
    for name, (prompt, w, h) in PROPS.items():
        for seed in (11, 12):
            p = os.path.join(out, f"{name}_{seed}.png")
            if not os.path.exists(p):
                comfy.still(prompt, p, w=w, h=h, seed=seed)
                print("ok", p, flush=True)
    comfy.free()
