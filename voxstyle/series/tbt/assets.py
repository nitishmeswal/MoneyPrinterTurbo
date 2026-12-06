"""TOKEN BY TOKEN collage assets: Z-Image-Turbo stills on white (ComfyUI, GPU) -> rembg BiRefNet cutouts (CPU).

.venv\\Scripts\\python.exe voxstyle\\series\\tbt\\assets.py gen [names]        -> assets/props/<name>.png
C:\\AI\\vox-env\\Scripts\\python.exe voxstyle\\series\\tbt\\assets.py cut [names] -> assets/cut/<name>.png (RGBA, trimmed)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROPS_DIR = os.path.join(HERE, "assets", "props")
CUT_DIR = os.path.join(HERE, "assets", "cut")

OBJ = ("{}, vintage magazine advertisement photograph, sharp focus, isolated on a plain flat pure white background, "
       "the whole subject inside the frame with white space around it")
PERSON = ("{}, full body, natural candid pose, studio photograph, soft even light, isolated on a plain flat pure white "
          "background, the whole person inside the frame with white space around it")

# name: (prompt, w, h)        sizes are multiples of 64; tall for people, wide for long objects
PROPS = {
    # d01 guessing machine
    "cat": (OBJ.format("a fluffy tabby cat sitting upright, facing the camera"), 896, 1152),
    "doormat": (OBJ.format("a single rectangular woven coir doormat seen from a low angle"), 1216, 832),
    "sofa": (OBJ.format("a single mid-century three-seat sofa in plain fabric, side three-quarter view"), 1216, 832),
    "rocket": (OBJ.format("a 1950s retro toy space rocket with fins, standing upright"), 832, 1216),
    "phone": (OBJ.format("a modern smartphone lying at a slight angle, blank dark screen"), 896, 1152),
    # d02 tokens
    "strawberry": (OBJ.format("a single ripe strawberry with green leaves"), 1024, 1024),
    "scissors": (OBJ.format("a pair of open steel tailor's scissors"), 1216, 832),
    "magnifier": (OBJ.format("a brass magnifying glass with a wooden handle"), 1024, 1024),
    # d03 school
    "books": (OBJ.format("a tall messy stack of old hardcover books"), 896, 1216),
    "gradcap": (OBJ.format("a black graduation mortarboard cap with a tassel"), 1024, 1024),
    "redpen": (OBJ.format("a single red ballpoint pen lying diagonally"), 1216, 832),
    "student": (PERSON.format("a young man in his early twenties in an oversized hoodie holding a pile of books"), 832, 1216),
    # d04 dials
    "mixer": (OBJ.format("a large vintage analogue audio mixing console covered in rows of knobs and faders, seen from above at an angle"), 1216, 832),
    "violin": (OBJ.format("a single violin with its bow"), 832, 1216),
    "usb": (OBJ.format("a single metal USB flash drive"), 1024, 1024),
    # d05 goldfish
    "goldfish": (OBJ.format("a round glass fishbowl with water and one orange goldfish"), 1024, 1024),
    "notes": (OBJ.format("a small stack of yellow sticky notes"), 1024, 1024),
    # d06 / d07 inside + attention
    "dog": (OBJ.format("a tired scruffy dog lying down with its head on its paws"), 1216, 832),
    "crossing": (OBJ.format("a short section of street with a black and white zebra crossing, seen from above"), 1216, 832),
    "spotlight": (OBJ.format("a vintage theatre spotlight lamp on a stand"), 896, 1152),
    "engine": (OBJ.format("a vintage car engine block, chrome and steel"), 1216, 832),
    # d08 GPU
    "gpu": (OBJ.format("a modern graphics card with two cooling fans, three-quarter view"), 1216, 832),
    "cpu": (OBJ.format("a single square desktop computer processor chip, gold pins underneath, three-quarter view"), 1024, 1024),
    "gamepad": (OBJ.format("a single video game controller"), 1216, 832),
    "soldiers": (OBJ.format("a dense crowd of small green plastic toy soldiers standing in rows"), 1216, 832),
    "professor": (PERSON.format("an old professor with white hair, glasses and a tweed jacket, thinking with one hand on his chin"), 832, 1216),
    "servers": (OBJ.format("a single tall data center server rack with blinking lights"), 832, 1216),
    # d09 / d10 memory + quantization
    "tape": (OBJ.format("a yellow retractable tape measure, partly extended"), 1216, 832),
    "suitcase": (OBJ.format("an overstuffed plain brown leather suitcase bursting with folded clothes, no labels, no stickers, no magazines, no text anywhere"), 1216, 896),
    "ruler": (OBJ.format("a single wooden ruler lying diagonally"), 1216, 832),
    # d11 run locally
    "laptop": (OBJ.format("an open silver laptop computer, three-quarter view, the screen is switched off and plain glossy black with no image and no text"), 1216, 896),
    "llama": (OBJ.format("a fluffy white llama standing, side view, looking at the camera"), 896, 1152),
    # d12 temperature
    "dice": (OBJ.format("a pair of red dice tumbling"), 1024, 1024),
    "knob": (OBJ.format("a large vintage chrome control knob with numbered dial markings, front view"), 1024, 1024),
    "thermometer": (OBJ.format("a plain glass laboratory thermometer with a red liquid column and simple unlabeled tick marks, vertical, no numbers, no letters"), 832, 1216),
    # d13 hallucinations
    "crystalball": (OBJ.format("a fortune teller's crystal ball on a brass stand"), 1024, 1024),
    "gavel": (OBJ.format("a wooden judge's gavel resting on its sound block"), 1216, 832),
    "lawyer": (PERSON.format("a nervous lawyer in a suit holding a thick legal brief"), 832, 1216),
    # d14 uncensored
    "padlock": (OBJ.format("a heavy steel padlock, open, shackle unlocked"), 1024, 1024),
    "bolt": (OBJ.format("a pair of large red-handled bolt cutters"), 1216, 832),
    # d15 local vs paid
    "piggybank": (OBJ.format("a plain glossy white ceramic piggy bank with no decoration and no pattern, side view"), 1024, 1024),
    "house": (OBJ.format("a small detached suburban house, three-quarter view"), 1216, 896),
    "kid": (PERSON.format("a schoolboy copying homework from another notebook at a desk, sneaky expression"), 1024, 1024),
    # d16 fast/slow brain
    "batball": (OBJ.format("a wooden baseball bat lying next to a white baseball"), 1216, 832),
    "thinker": (OBJ.format("Rodin's The Thinker bronze sculpture"), 832, 1216),
    "sprinter": (PERSON.format("a sprinter running at full speed, mid stride"), 1216, 896),
    # d17 distillation
    "teacher": (PERSON.format("a tall older teacher with a pointer stick, standing, explaining"), 832, 1216),
    "pupil": (PERSON.format("a small child sitting cross-legged writing in a notebook"), 1024, 1024),
    # d18 experts
    "switchboard": (PERSON.format("a 1950s telephone switchboard operator woman with a headset plugging cables into a switchboard, side view"), 1216, 896),
    "swissknife": (OBJ.format("an open red Swiss army knife with all tools out"), 1216, 832),
    # d19 agents
    "toolbox": (OBJ.format("an open red metal toolbox full of tools"), 1216, 896),
    "usbc": (OBJ.format("a single modern USB type-C cable connector, the small thin oval symmetrical USB-C plug tip clearly visible, black cable, side close-up, no text"), 1216, 832),
    "robotarm": (OBJ.format("a white industrial robot arm"), 896, 1152),
    # d20 world models
    "baby": (PERSON.format("a baby sitting on the floor looking up curiously, wearing a plain onesie"), 1024, 1024),
    "apple": (OBJ.format("a single red apple"), 1024, 1024),
    "globe": (OBJ.format("a vintage desk globe on a stand"), 896, 1152),
    # paper
    "paper_v": ("top-down flat scan of a large blank sheet of aged cream-coloured paper, subtle paper fibres, faint uneven warm "
                "stains, soft grain, evenly lit, the paper fills the entire frame edge to edge", 1088, 1920),
}


def gen(names):
    sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "realdrama", "engine"))
    import comfy
    os.makedirs(PROPS_DIR, exist_ok=True)
    for n in names:
        p = os.path.join(PROPS_DIR, n + ".png")
        if os.path.exists(p):
            continue
        prompt, w, h = PROPS[n]
        comfy.still(prompt, p, w=w, h=h, seed=11)
        print("ok", n, flush=True)
    comfy.free()


def cut(names):
    import numpy as np
    from PIL import Image
    from rembg import new_session, remove
    os.makedirs(CUT_DIR, exist_ok=True)
    sess = new_session("birefnet-general")
    for n in names:
        if n.startswith("paper"):
            continue
        out = os.path.join(CUT_DIR, n + ".png")
        if os.path.exists(out) and "--force" not in sys.argv:
            continue
        im = Image.open(os.path.join(PROPS_DIR, n + ".png")).convert("RGB")
        rgba = remove(im, session=sess, post_process_mask=True)
        a = np.array(rgba)[..., 3]
        a[a < 24] = 0
        rgba.putalpha(Image.fromarray(a))
        rgba = rgba.crop(rgba.getbbox())
        rgba.save(out)
        print("cut", n, rgba.size, flush=True)


if __name__ == "__main__":
    mode = sys.argv[1]
    names = [a for a in sys.argv[2:] if not a.startswith("--")] or list(PROPS)
    gen(names) if mode == "gen" else cut(names)
