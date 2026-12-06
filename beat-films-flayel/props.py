"""Real generated props for the Flayel beat-films worlds (replaces objects that were drawn in code).

    .venv\\Scripts\\python.exe beat-films-flayel\\props.py gen [names]          Z-Image on this PC's GPU (MPT2 cu130 ComfyUI)
    C:\\AI\\vox-env\\Scripts\\python.exe beat-films-flayel\\props.py cut [names] BiRefNet cutout -> motion/public/flayel/props/
    .venv\\Scripts\\python.exe beat-films-flayel\\props.py sheet                 contact sheet of every prop -> review/props.jpg

`kind`: cut = isolated object, cut out with a clean alpha edge; tex = full-frame texture/plate (no cutout).
Rules (voxstyle lessons): ask for blank faces/labels on anything that normally carries text, check the sheet for
gibberish text before using a prop, describe what IS there.
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
RAW = r"C:\AI\mpt2-raw\flayel-beat\props"
OUT = os.path.join(HERE, "motion", "public", "flayel", "props")

OBJ = ("{}, studio product photograph, sharp focus, soft even lighting, isolated on a plain flat pure white background, "
       "the whole object inside the frame with white space around it, no text, no letters, no numbers, no logos")
TEX = "{}, the texture fills the entire frame edge to edge, evenly lit, photographed straight on, no text, no letters, no logos"

PROPS = {
    # noir
    "clock": ("cut", OBJ.format("an antique round wall clock seen straight from the front, polished brass rim, cream enamel dial "
                                "with only plain black tick marks around the edge, no numerals, no hands at all, empty centre"), 1024, 1024),
    "clockhand": ("cut", OBJ.format("a single long ornate black iron clock hand, spade tip, lying vertically"), 512, 1216),
    "pushpin": ("cut", OBJ.format("a single red plastic push pin with a round head, three-quarter view"), 768, 768),
    "indexcard": ("cut", OBJ.format("a single blank white index card with faint blue ruled lines, slightly worn corners, seen from above"), 1216, 832),
    "cork": ("tex", TEX.format("close-up of a brown cork notice board surface"), 1088, 1920),
    "newsprint": ("tex", TEX.format("a blank sheet of aged off-white newsprint paper, faint fibres and yellowing"), 1088, 1920),
    # track
    "stopwatch": ("cut", OBJ.format("a vintage chrome mechanical stopwatch seen straight from the front, crown button on top, "
                                    "plain white dial with only black tick marks around the edge, no numerals, no hands"), 1024, 1216),
    # pulse
    "barbell": ("cut", OBJ.format("an olympic steel barbell loaded with two black rubber bumper plates on each side, side view, "
                                  "horizontal"), 1344, 640),
    "phone": ("cut", OBJ.format("a modern black smartphone standing upright seen straight from the front, thin bezels, the "
                                "screen completely black and switched off"), 768, 1344),
    # cctv
    "beacon": ("cut", OBJ.format("a red rotating warning beacon light on a short black base, glowing"), 1024, 1024),
    "corridor1": ("tex", TEX.format("grainy black-and-white security camera view looking down an empty office corridor at night, "
                                    "high angle, fluorescent ceiling lights, doors on both sides"), 1088, 1344),
    "corridor2": ("tex", TEX.format("grainy black-and-white security camera view of an empty underground car park at night, high "
                                    "angle, concrete pillars"), 1088, 1344),
    "corridor3": ("tex", TEX.format("grainy black-and-white security camera view of an empty stairwell at night, high angle"), 1088, 1344),
    "corridor4": ("tex", TEX.format("grainy black-and-white security camera view of an empty server room aisle at night, high "
                                    "angle, rows of racks with small lights"), 1088, 1344),
    # scrapbook
    "ticket": ("cut", OBJ.format("a single blank vintage paper admission ticket stub with a perforated edge, cream paper, no "
                                 "printing, seen from above"), 1344, 640),
    # v1 "a single short torn strip of beige masking tape" drew the roll too -> v2 describes a lone flat strip
    "tape": ("cut", OBJ.format("one flat torn piece of beige paper masking tape lying alone on the table, about ten centimetres "
                               "long, both ends torn, seen from directly above, nothing else in the picture"), 1216, 512),
    "kraft": ("tex", TEX.format("brown kraft paper scrapbook page with subtle fibres"), 1088, 1920),
    # truck
    "truckart": ("tex", TEX.format("Indian truck art: a vibrant hand-painted decorative panel with marigold flowers, paisley and "
                                   "a peacock, glossy enamel paint, bold colours, no writing"), 1088, 1920),
    "speedo": ("cut", OBJ.format("a vintage chrome car speedometer gauge seen straight from the front, round, black dial with "
                                 "only white tick marks around the edge, no numerals, no needle"), 1024, 1024),
    "marigold": ("cut", OBJ.format("a single orange marigold flower head seen from above"), 768, 768),
    # ember
    "banner": ("cut", OBJ.format("a tattered dark crimson medieval war banner of heavy cloth hanging straight down from a short "
                                 "wooden crossbar, long pointed tails at the bottom, plain cloth with no emblem"), 768, 1344),
    # vhs
    "crt": ("cut", OBJ.format("a 1990s grey CRT television set seen straight from the front, the screen dark and switched off, two "
                              "small knobs below the screen"), 1216, 1024),
    # doodle
    "notebook": ("tex", TEX.format("a page of a spiral-bound school notebook, white paper with pale blue ruled lines and a red "
                                   "margin line, seen from above"), 1088, 1920),
    "pen": ("cut", OBJ.format("a single blue ballpoint pen with its cap off, lying diagonally"), 1216, 640),
}


# Vox-insert props, one per topic x world, drawn in that world's material (user 2026-12-02: the Vox insert must not look
# like the same paper craft in every film; its props must suit the template). props/vox/<topic>-<world>.png
VOX_OBJ = {
    "A01": "an anatomical model of a human brain", "A02": "a heavy old steel safe with a round dial",
    "A03": "a brass telescope on a small tripod", "A04": "three interlocking cog gears",
    "A05": "an hourglass with sand running", "A06": "a small green seedling sprouting from a pot",
    "A07": "a vintage studio microphone on a short stand", "A08": "a trophy cup with two handles",
    "A09": "a folded paper boat", "A10": "a megaphone",
    # Series B (2026-12-02)
    "B01": "a stack of blank white index cards held by a binder clip", "B02": "a short wooden staircase of five steps",
    "B03": "a lighthouse", "B04": "a small rocket", "B05": "a butterfly net", "B06": "an open toolbox with tools",
    "B07": "a vintage leather suitcase", "B08": "a mechanical metronome", "B09": "a heavy padlock",
    "B10": "a watering can",
}
VOX_STYLE = {
    "noir": "a black-and-white film noir evidence photograph of {}, hard side light, deep shadows, high contrast",
    "track": "{} finished in glossy red and white enamel like sports equipment, studio product photograph",
    "pulse": "{} made of matte black rubber with bright safety-orange accents like gym equipment, studio product photograph",
    "cctv": "{} seen through a green night-vision security camera, grainy monochrome green image",
    "scrapbook": "{} as a vintage 1950s printed magazine illustration, faded halftone print colours",
    "truck": "{} hand-painted in Indian truck-art style, glossy enamel paint, marigold yellow, teal and red with small "
             "flower and paisley patterns",
    "ember": "{} cast in ancient dark bronze and iron with glowing orange embers in its cracks",
    "vhs": "{} in a faded 1990s flash snapshot photograph, warm washed-out film colours",
    "particles": "{} formed entirely from glowing orange embers, fire sparks and molten light",
    "doodle": "a blue ballpoint pen sketch of {} drawn on white paper, hand-drawn lines and cross-hatching",
}
# per-prop prompts where the style template fails (review 2026-12-02: cctv drew a camera box instead of the rocket;
# ember's dark cards were cut away by BiRefNet)
VOX_PROMPT = {
    "B04-cctv": "a small rocket standing upright on its fins, photographed in a grainy monochrome green night-vision image, "
                "the rocket fills the frame",
    "B01-ember": "a thick stack of pale parchment index cards held by a heavy iron binder clip, the card edges charred and "
                 "glowing with orange embers, bright and clearly lit",
}
VOX_TAIL = (", a single object, isolated on a plain flat pure white background, the whole object inside the frame with white "
            "space around it, no text, no letters, no numbers, no logos")


def vox_names(args):
    series = [a.upper() for a in args if len(a) == 1]                         # 'B' -> every B topic x world
    return ([a for a in args if "-" in a and not a.startswith("--")]
            or [f"{t}-{w}" for t in VOX_OBJ for w in VOX_STYLE if not series or t[0] in series])


def vox_gen(names):
    sys.path.insert(0, os.path.join(REPO, "MPT2", "engine"))
    import comfyctl
    from comfyctl import rc
    comfyctl.start("cu130")
    os.makedirs(os.path.join(RAW, "vox"), exist_ok=True)
    for n in names:
        t, w = n.split("-")
        p = os.path.join(RAW, "vox", n + ".png")
        if os.path.exists(p) and "--force" not in sys.argv:
            continue
        rc.still(VOX_PROMPT.get(n, VOX_STYLE[w].format(VOX_OBJ[t])) + VOX_TAIL, p, w=1024, h=1024, seed=seed(n) + (7 if "--force" in sys.argv else 0))
        print("vox", n, flush=True)


def vox_cut(names):
    import numpy as np
    from PIL import Image
    from rembg import new_session, remove
    out_dir = os.path.join(OUT, "vox")
    os.makedirs(out_dir, exist_ok=True)
    sess = new_session("birefnet-general")
    for n in names:
        src, out = os.path.join(RAW, "vox", n + ".png"), os.path.join(out_dir, n + ".png")
        if not os.path.exists(src) or (os.path.exists(out) and "--force" not in sys.argv):
            continue
        rgba = remove(Image.open(src).convert("RGB"), session=sess, post_process_mask=True)
        a = np.array(rgba)[..., 3]
        a[a < 24] = 0
        rgba.putalpha(Image.fromarray(a))
        rgba.crop(rgba.getbbox()).save(out)
        print("voxcut", n, flush=True)


def vox_sheet():
    from PIL import Image, ImageDraw
    d = os.path.join(OUT, "vox")
    tw = 200
    rows = [t for t in VOX_OBJ if any(a.upper() == t[0] for a in sys.argv[2:]) or len(sys.argv) <= 2]
    im = Image.new("RGB", (tw * 10, (tw + 16) * len(rows)), (110, 110, 110))
    dr = ImageDraw.Draw(im)
    for r, t in enumerate(rows):
        for col, w in enumerate(VOX_STYLE):
            f = os.path.join(d, f"{t}-{w}.png")
            x, y = col * tw, r * (tw + 16)
            dr.text((x + 3, y + 2), f"{t}-{w}", fill="white")
            if os.path.exists(f):
                a = Image.open(f).convert("RGBA")
                a.thumbnail((tw - 6, tw - 6))
                im.paste(a, (x + (tw - a.width) // 2, y + 16 + (tw - a.height) // 2), a)
    out = os.path.join(HERE, "review", "vox_props" + ("_" + sys.argv[2] if len(sys.argv) > 2 else "") + ".jpg")
    im.save(out, quality=88)
    print(out)


def seed(n):
    return int(hashlib.sha1(n.encode()).hexdigest()[:8], 16) % 2**31


def gen(names):
    sys.path.insert(0, os.path.join(REPO, "MPT2", "engine"))
    import comfyctl
    from comfyctl import rc
    comfyctl.start("cu130")
    os.makedirs(RAW, exist_ok=True)
    for n in names:
        p = os.path.join(RAW, n + ".png")
        if os.path.exists(p) and "--force" not in sys.argv:
            continue
        kind, prompt, w, h = PROPS[n]
        rc.still(prompt, p, w=w, h=h, seed=seed(n) + (1000 if "--force" in sys.argv else 0))
        print("gen", n, flush=True)


# Z-Image ignored "no hands / no numerals / no text" on these: Qwen-Image-Edit removes them (original kept as _orig.png)
FIX = {
    "clock": "Remove both clock hands and the centre pin completely so the cream dial is empty in the middle. Keep the brass "
             "rim, the roman numerals and everything else exactly the same.",
    "stopwatch": "Remove every number, every small sub-dial and both hands from the white dial, leaving a plain white dial with "
                 "only the black tick marks around the edge. Keep the chrome case, crown and buttons exactly the same.",
    "speedo": "Remove every number and the white needle from the black dial, leaving a plain black dial with only the white "
              "tick marks around the edge. Keep the chrome bezel exactly the same.",
    "barbell": "Remove all lettering and raised text from the black weight plates so they are plain smooth black rubber. Keep "
               "everything else exactly the same.",
}


def fix(names):
    sys.path.insert(0, os.path.join(REPO, "MPT2", "engine"))
    import shutil
    import comfyctl
    from comfyctl import rc
    from PIL import Image
    comfyctl.start("cu130")
    for n in names:
        if n not in FIX:
            continue
        p = os.path.join(RAW, n + ".png")
        orig = os.path.join(RAW, n + "_orig.png")
        if not os.path.exists(orig):
            shutil.copyfile(p, orig)
        size = Image.open(orig).size
        rc.edit([orig], FIX[n], p, seed=seed(n + "fix"), size=size)
        print("fixed", n, flush=True)


def cut(names):
    import numpy as np
    from PIL import Image
    from rembg import new_session, remove
    os.makedirs(OUT, exist_ok=True)
    sess = new_session("birefnet-general")
    for n in names:
        kind = PROPS[n][0]
        src = os.path.join(RAW, n + ".png")
        out = os.path.join(OUT, n + (".png" if kind == "cut" else ".jpg"))
        if not os.path.exists(src) or (os.path.exists(out) and "--force" not in sys.argv):
            continue
        im = Image.open(src).convert("RGB")
        if kind == "tex":
            im.save(out, quality=90)
            print("tex", n, flush=True)
            continue
        rgba = remove(im, session=sess, post_process_mask=True)
        a = np.array(rgba)[..., 3]
        a[a < 24] = 0
        rgba.putalpha(Image.fromarray(a))
        rgba = rgba.crop(rgba.getbbox())
        rgba.save(out)
        print("cut", n, rgba.size, flush=True)


def sheet():
    from PIL import Image, ImageDraw
    fs = [f for f in sorted(os.listdir(OUT))]
    tw, th = 300, 300
    cols = 8
    rows = (len(fs) + cols - 1) // cols
    im = Image.new("RGB", (tw * cols, (th + 18) * rows), (120, 120, 120))
    d = ImageDraw.Draw(im)
    for i, f in enumerate(fs):
        x, y = (i % cols) * tw, (i // cols) * (th + 18)
        a = Image.open(os.path.join(OUT, f)).convert("RGBA")
        a.thumbnail((tw - 8, th - 8))
        im.paste(a, (x + (tw - a.width) // 2, y + 18 + (th - a.height) // 2), a)
        d.text((x + 4, y + 2), f, fill="white")
    out = os.path.join(HERE, "review", "props.jpg")
    im.save(out, quality=88)
    print(out)


if __name__ == "__main__":
    mode = sys.argv[1]
    names = [a for a in sys.argv[2:] if not a.startswith("--")] or list(PROPS)
    vn = vox_names(sys.argv[2:])
    {"gen": lambda: gen(names), "fix": lambda: fix(names), "cut": lambda: cut(names), "sheet": sheet,
     "voxgen": lambda: vox_gen(vn), "voxcut": lambda: vox_cut(vn), "voxsheet": vox_sheet}[mode]()
