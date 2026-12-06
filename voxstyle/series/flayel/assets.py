"""FLAYEL, EXPLAINED collage assets.

.venv\\Scripts\\python.exe voxstyle\\series\\flayel\\assets.py gen [names]        Z-Image props -> assets/props/<name>.png
C:\\AI\\vox-env\\Scripts\\python.exe voxstyle\\series\\flayel\\assets.py cut [names] rembg cutouts -> assets/cut/<name>.png
.venv\\Scripts\\python.exe voxstyle\\series\\flayel\\assets.py ui                  real Flayel UI crops -> assets/ui/<name>.png

Props the TOKEN BY TOKEN series already made (goldfish, notes, laptop, gpu, padlock, phone, ...) are reused from
voxstyle/series/tbt/assets/cut (kit.cut looks there second).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
PROPS_DIR = os.path.join(HERE, "assets", "props")
CUT_DIR = os.path.join(HERE, "assets", "cut")
UI_DIR = os.path.join(HERE, "assets", "ui")
SHOTS = os.path.join(ROOT, "flayel-videos", "2026-11-14", "motion", "public", "shots")

OBJ = ("{}, vintage magazine advertisement photograph, sharp focus, isolated on a plain flat pure white background, "
       "the whole subject inside the frame with white space around it, no text, no letters, no logos")

PROPS = {
    "paperboat": (OBJ.format("a single folded white paper boat made from a sheet of lined notebook paper, side view"), 1216, 896),
    "crown": (OBJ.format("a single antique gold king's crown with red velvet inside"), 1024, 1024),
    "microphone": (OBJ.format("a vintage chrome studio microphone on a short desk stand"), 832, 1216),
    "postits": (OBJ.format("a messy pile of many blank yellow and pink sticky notes scattered and overlapping, seen from above"), 1216, 896),
    "sportscar": (OBJ.format("a sleek modern sports car, side profile view, glossy paint"), 1216, 640),
    "motorbike": (OBJ.format("a modern sport motorcycle, side profile view"), 1216, 832),
    "clapper": (OBJ.format("a classic black and white film clapperboard, open, blank slate"), 1024, 1024),
    "safe": (OBJ.format("a heavy old steel bank vault safe with a round dial, door closed, three-quarter view"), 1024, 1024),
    "keys": (OBJ.format("a ring of old brass keys"), 1024, 1024),
    "hourglass": (OBJ.format("a wooden hourglass with sand running"), 832, 1216),
    "compass": (OBJ.format("an antique brass pocket compass, open, seen from above"), 1024, 1024),
    "seedling": (OBJ.format("a small green seedling sprouting from a terracotta pot"), 832, 1216),
    "skyscraper": (OBJ.format("a single tall glass skyscraper, architectural model, upright"), 832, 1216),
    "chisel": (OBJ.format("a woodworking chisel with a wooden handle lying diagonally"), 1216, 832),
    "gears": (OBJ.format("three interlocking brass clockwork gears"), 1024, 1024),
    "speaker": (OBJ.format("a vintage hi-fi loudspeaker cabinet, front view"), 832, 1216),
    "brain": (OBJ.format("an anatomical model of a human brain, pink plaster, side view"), 1216, 896),
    "filmreel": (OBJ.format("a vintage metal film reel with a strip of film unwinding"), 1024, 1024),
    "projector": (OBJ.format("a vintage 1960s film projector, side view"), 1216, 896),
    "trophy": (OBJ.format("a small gold trophy cup"), 832, 1216),
    "receipt": (OBJ.format("a long curled thermal paper shop receipt, blank, no printing"), 832, 1216),
    "headphones": (OBJ.format("a pair of studio headphones"), 1024, 1024),
    # THE VISION series
    "chessking": (OBJ.format("a single classic wooden chess king piece, black lacquer, upright"), 832, 1216),
    "coffee": (OBJ.format("a plain white ceramic coffee mug with steam rising, side view"), 1024, 1024),
    "megaphone": (OBJ.format("a vintage chrome and red megaphone, side view"), 1216, 832),
    "sandpaper": (OBJ.format("a small wooden sanding block wrapped in coarse brown sandpaper"), 1216, 832),
    "oldmap": (OBJ.format("an old folded paper road map, partly unfolded, seen from above, with plain lines and no words"), 1216, 896),
    "telescope": (OBJ.format("a brass telescope on a wooden tripod, side view"), 832, 1216),
    "paper_v": ("top-down flat scan of a large blank sheet of aged cream-coloured paper, subtle paper fibres, faint uneven warm "
                "stains, soft grain, evenly lit, the paper fills the entire frame edge to edge", 1088, 1920),
}

# real product screenshots (flayel-videos/2026-11-14: live flayel.com + the latest app build, demo project "Beam")
# name: (file, crop box as fractions x0, y0, x1, y1)
UI = {
    "brain": ("app-brain.png", (0.21, 0.0, 0.79, 0.62)),
    "brain_vision": ("app-brain.png", (0.21, 0.27, 0.80, 0.62)),
    "captures": ("app-captures.png", (0.21, 0.08, 0.75, 0.95)),
    "crown": ("app-crown.png", (0.21, 0.08, 1.0, 0.75)),
    "overview": ("app-overview.png", (0.21, 0.0, 1.0, 0.45)),
    "tasks": ("app-tasks.png", (0.21, 0.05, 1.0, 0.65)),
    "voice": ("live-voice-filled.png", (0.0, 0.0, 1.0, 1.0)),
    "cards": ("live-cards.png", (0.0, 0.08, 0.62, 0.75)),
    "personality": ("live-step-personality.png", (0.0, 0.05, 0.62, 1.0)),
    "format_claude": ("live-format-claude.png", (0.0, 0.0, 1.0, 0.75)),
    "bird_injected": ("bird-injected.png", (0.18, 0.12, 1.0, 1.0)),
    "bird_insight": ("bird-insight.png", (0.0, 0.0, 1.0, 1.0)),
    "bird_empty": ("bird-ai-empty.png", (0.18, 0.12, 1.0, 1.0)),
    "landing": ("live-landing-hero.png", (0.0, 0.0, 1.0, 1.0)),
    "dashboard": ("app-dashboard.png", (0.0, 0.0, 1.0, 1.0)),
    "progress": ("app-progress.png", (0.21, 0.0, 1.0, 0.6)),
}


def gen(names):
    sys.path.insert(0, os.path.join(ROOT, "realdrama", "engine"))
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
        if n == "paper_v":                        # the background scan, not a cutout ("paperboat" is a prop)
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


def ui():
    from PIL import Image
    os.makedirs(UI_DIR, exist_ok=True)
    for n, (f, (x0, y0, x1, y1)) in UI.items():
        im = Image.open(os.path.join(SHOTS, f)).convert("RGB")
        W, H = im.size
        im.crop((int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H))).save(os.path.join(UI_DIR, n + ".png"))
        print("ui", n, flush=True)


if __name__ == "__main__":
    mode = sys.argv[1]
    names = [a for a in sys.argv[2:] if not a.startswith("--")] or list(PROPS)
    {"gen": lambda: gen(names), "cut": lambda: cut(names), "ui": ui}[mode]()
