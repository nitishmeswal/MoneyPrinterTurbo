"""DEXTER: WHAT IF? collage assets. Z-Image stills on white (ComfyUI) -> pick -> Qwen-Edit variants -> rembg cutouts.

Heavy files live on D:\\whatif-raw (C: is nearly full). Never name an actor or a show in a prompt: these are
parody archetypes, not likenesses.

.venv\\Scripts\\python.exe voxstyle\\series\\whatif\\assets.py gen [names]      Z-Image candidates (2 seeds) -> gen/<name>_<seed>.png
.venv\\Scripts\\python.exe voxstyle\\series\\whatif\\assets.py sheet [names]    contact sheet of candidates -> D:\\whatif-raw\\sheet.jpg
.venv\\Scripts\\python.exe voxstyle\\series\\whatif\\assets.py pick name=seed ...
.venv\\Scripts\\python.exe voxstyle\\series\\whatif\\assets.py vary [names]     Qwen-Edit pose/outfit variants of picked bases
C:\\AI\\vox-env\\Scripts\\python.exe voxstyle\\series\\whatif\\assets.py cut [names]   rembg -> cut/<name>.png
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = r"D:\whatif-raw"
GEN = os.path.join(RAW, "gen")
CUT = os.path.join(RAW, "cut")
STATE = os.path.join(HERE, "assets_state.json")

PERSON = ("{}, waist-up portrait facing the camera, {}, photographed for a TV comedy cast poster, soft even studio light, "
          "sharp focus, isolated on a plain flat pure white background, the head and shoulders fully inside the frame "
          "with white space around")
OBJ = ("{}, vintage magazine advertisement photograph, sharp focus, isolated on a plain flat pure white background, "
       "the whole object inside the frame with white space around it")
SET = ("{}, empty, no people, wide establishing shot, TV sitcom set photograph, even soft light, sharp focus")

# ---------------------------------------------------------------- cast (base portraits)
CAST = {
    # the Miami side
    "dexter": "a calm clean-cut man around 38, short neat dark brown hair, clean-shaven, wearing a fitted dark grey henley shirt",
    "deb": "a lean tough woman around 30, messy dark brown hair in a loose ponytail, grey tank top under an open dark jacket, police badge on her belt",
    "doakes": "a muscular bald Black man around 40, wearing a dark maroon fitted shirt and a police badge on his belt",
    "harry": "a weathered police sergeant around 55, short grey hair, grey mustache, wearing a 1980s light blue police uniform shirt",
    "brian": "a charming man around 38, slicked-back dark hair, wearing a white medical coat over a dark shirt",
    "trinity": "a tall lanky man around 60, thin receding grey hair, wearing a beige zip-up windbreaker over a plaid shirt",
    "miguel": "a handsome Latino man around 45, slicked-back black hair, dark expensive suit and tie",
    "hannah": "a woman around 33, long wavy blonde hair, wearing a white blouse, holding a small potted purple flower",
    "laguerta": "a stylish Latina woman around 45, sleek dark shoulder-length hair, black blazer, police badge clipped to her belt",
    "masuka": "a cheerful Asian-American man around 40, short spiky black hair, white lab coat with pens in the pocket",
    # the paper company
    "mitch": "an eager middle-aged man around 45, neat side-parted brown hair, cheap grey suit with a loud patterned tie",
    "dwayne": "a stiff intense man around 38, center-parted short hair, rectangular glasses, mustard-yellow short-sleeve dress shirt and a brown tie",
    "tim": "a tall lanky friendly man around 30, floppy brown hair, loose light blue dress shirt and a dark tie",
    "angie": "a small prim woman around 40, tight blonde bun, beige cardigan with a small cat brooch, buttoned-up collar",
    # the apartment
    "sheldrick": "a very tall thin man around 30, short neat dark hair, a red t-shirt printed with a simple white atom symbol layered over a long-sleeve grey shirt",
    "lenny": "a short man around 30, curly dark hair, thick black-rimmed glasses, a zip hoodie over a plain t-shirt",
    "pennie": "a friendly woman around 27, long blonde hair, a casual pink tank top",
    "howie": "a skinny man around 30, dark bowl haircut, a turtleneck under a tight bright shirt, a huge shiny belt buckle",
    # the tower
    "stork": "a confident man around 45, short dark hair, trimmed goatee, tinted sunglasses, a black t-shirt under a sharp blazer",
    "captain": "a square-jawed blond man around 33, short neat hair, navy blue tactical suit with a white star on the chest",
    "thorvald": "a huge muscular man around 35 with long blond hair and a beard, silver armor and a long red cape",
    "biggreen": "a huge hulking green-skinned muscular giant man with messy black hair, torn purple shorts, bare chest",
    "furry": "a stern bald Black man around 55, a black eyepatch over his left eye, a long black leather coat",
}

# expression on the base shot (all neutral-friendly so variants can be edited from it)
BASE_EXPR = {k: "a mild neutral expression" for k in CAST}
BASE_EXPR.update({"dexter": "a mild polite smile", "doakes": "an intense suspicious glare", "mitch": "a huge eager grin",
                  "dwayne": "a very serious face", "tim": "a small smirk", "angie": "a disapproving frown",
                  "sheldrick": "a smug know-it-all expression", "stork": "a smug grin", "biggreen": "an angry snarl",
                  "trinity": "a gentle polite smile", "hannah": "a knowing smile", "deb": "an exasperated expression"})

# ---------------------------------------------------------------- variants (Qwen-Edit from the picked base)
# name: (base, edit prompt).  Describe only what should be there (the editor adds whatever a prompt names).
VARIANTS = {
    "dexter_dark": ("dexter", "Change his expression to a cold, slightly sinister half smile with narrowed eyes. Keep his face, hair, shirt and the white background identical."),
    "dexter_shock": ("dexter", "Change his expression to wide-eyed alarmed surprise with his mouth slightly open. Keep his face, hair, shirt and the white background identical."),
    "dexter_talk": ("dexter", "Make him speak mid-sentence with his mouth open and one open hand raised at chest height, explaining calmly. Keep his face, hair, shirt and the white background identical."),
    "dexter_office": ("dexter", "Dress him in a white short-sleeve dress shirt with a plain navy tie and a blue ID lanyard around his neck. Keep his face, hair, mild smile and the white background identical."),
    "dexter_kill": ("dexter", "Dress him in a dark olive long-sleeve shirt with a clear plastic apron over it and black rubber gloves on his raised hands. Give him a calm cold stare. Keep his face, hair and the white background identical."),
    "dexter_lumber": ("dexter", "Dress him in a red and black plaid flannel shirt and a dark knit beanie and give him a short full beard. Keep his face and the white background identical."),
    "dexter_hero": ("dexter", "Dress him in a homemade superhero costume made of shiny clear plastic wrap over a black shirt, with a cape made of clear plastic sheeting. Keep his face, hair, mild smile and the white background identical."),
    "dexter_office_shock": ("dexter_office", "Change his expression to wide-eyed alarmed surprise with his mouth slightly open. Keep his face, hair, shirt, tie, lanyard and the white background identical."),
    "dexter_office_dark": ("dexter_office", "Change his expression to a cold, slightly sinister half smile with narrowed eyes. Keep his face, hair, shirt, tie, lanyard and the white background identical."),
    "dexter_hero_shock": ("dexter_hero", "Change his expression to wide-eyed alarmed surprise with his mouth slightly open. Keep his face, hair, costume, cape and the white background identical."),
    "dexter_hero_dark": ("dexter_hero", "Change his expression to a cold, slightly sinister half smile with narrowed eyes. Keep his face, hair, costume, cape and the white background identical."),
    "deb_shock": ("deb", "Change her expression to stunned horror with her mouth open. Keep her face, hair, clothes and the white background identical."),
    "deb_yell": ("deb", "Make her shout angrily with her mouth wide open, pointing forward. Keep her face, hair, clothes and the white background identical."),
    "doakes_yell": ("doakes", "Make him shout with his mouth wide open, furious, leaning forward. Keep his face, clothes and the white background identical."),
    "trinity_dark": ("trinity", "Change his expression to a cold menacing stare with a tight jaw. Keep his face, hair, clothes and the white background identical."),
    "mitch_shock": ("mitch", "Change his expression to horrified surprise with his mouth wide open. Keep his face, hair, suit and the white background identical."),
    "dwayne_shock": ("dwayne", "Change his expression to alarmed panic with wide eyes. Keep his face, hair, glasses, clothes and the white background identical."),
    "tim_look": ("tim", "Make him look straight into the camera with raised eyebrows and a deadpan unimpressed expression. Keep his face, hair, clothes and the white background identical."),
    "sheldrick_shock": ("sheldrick", "Change his expression to appalled indignant shock with his mouth open. Keep his face, hair, clothes and the white background identical."),
    "lenny_shock": ("lenny", "Change his expression to nervous panic with wide eyes. Keep his face, hair, glasses, clothes and the white background identical."),
    "pennie_shock": ("pennie", "Change her expression to wide-eyed shock with her mouth open. Keep her face, hair, clothes and the white background identical."),
    "stork_armor": ("stork", "Dress him in a clunky red and gold metal armor suit, helmet off, keeping the tinted sunglasses. Keep his face, goatee, smug grin and the white background identical."),
    "captain_shock": ("captain", "Change his expression to stunned disbelief. Keep his face, hair, suit and the white background identical."),
    "thorvald_hammer": ("thorvald", "Make him hold a big rectangular stone war hammer with a short wrapped handle up next to his head, booming laugh. Keep his face, hair, beard, armor, cape and the white background identical."),
    "furry_shock": ("furry", "Change his expression to exhausted disbelief, rubbing his forehead with one hand. Keep his face, eyepatch, coat and the white background identical."),
}

# ---------------------------------------------------------------- sets (printed photo panels behind the cast)
SETS = {
    "set_bullpen": SET.format("a drab 2000s regional paper company office bullpen, beige cubicles, desks with old beige computer monitors, fluorescent ceiling lights"),
    "set_conf": SET.format("a small drab office conference room with a blank whiteboard, a long table and office chairs"),
    "set_th": SET.format("a cluttered office corner with grey filing cabinets, a potted plant and a window with blinds, shallow depth of field"),
    "set_apt": SET.format("a cozy nerdy apartment living room with a worn brown leather couch, two whiteboards covered in handwritten math scribbles, shelves of toy robots and figurines, warm lamps"),
    "set_stairs": SET.format("an apartment building stairwell landing with two facing wooden apartment doors and an old elevator"),
    "set_tower": SET.format("a sleek futuristic headquarters lounge, glass walls overlooking a city skyline at night, a glowing high-tech round table"),
    "set_battle": SET.format("a ruined city street after a giant battle, smoking debris, overturned cars, dramatic stormy sky"),
    "set_killroom": SET.format("a small room completely covered in clear plastic sheeting on walls and floor, a table wrapped in plastic in the middle, one harsh hanging lamp"),
    "set_lab": SET.format("a forensic police lab with microscopes, evidence bags and computer screens, sunlight through window blinds"),
    "set_dinner": SET.format("a suburban family dining room set for a holiday dinner, a roast turkey on the table, empty chairs, warm lamps"),
    "set_church": SET.format("a dim small church interior with wooden pews and lit candles near the altar"),
    "set_forest": SET.format("a misty pine forest logging site with stacked cut logs, overcast sky"),
    "set_ocean": SET.format("a small white motorboat alone on a dark stormy ocean, huge grey clouds"),
    "set_freezer": SET.format("an old supermarket refrigerated truck interior, frosty metal walls, cold blue light"),
}
SET_SIZE = (1216, 896)

# ---------------------------------------------------------------- props (cutouts)
PROPS = {
    "slides": OBJ.format("a small open wooden box filled with rows of glass microscope slides, each slide with a single bright red drop of blood"),
    "donuts": OBJ.format("an open pink cardboard box of a dozen glazed and sprinkled donuts, seen from above at an angle"),
    "wrap": OBJ.format("a large roll of clear plastic wrap film"),
    "syringe": OBJ.format("a single medical syringe with a clear barrel"),
    "beets": OBJ.format("a bunch of three fresh red beets with green leaves"),
    "jello": OBJ.format("a yellow office stapler encased inside a wobbly block of translucent orange gelatin dessert on a white plate"),
    "mug": OBJ.format("a plain white ceramic coffee mug, side view"),
    "doll": OBJ.format("a vintage plastic fashion doll's head and arms neatly arranged on crushed ice in a small tray"),
    "bag": OBJ.format("a black plastic garbage bag tied shut, heavy, standing upright"),
    "turkey": OBJ.format("a whole golden roast turkey on a white serving platter"),
    "axe": OBJ.format("a lumberjack's axe with a long wooden handle, lying diagonally"),
    "flower": OBJ.format("a small purple flowering plant in a terracotta pot"),
    "hammer": OBJ.format("a big rectangular grey stone war hammer with a short leather-wrapped handle"),
    "lid": OBJ.format("a dented round galvanized metal trash can lid with a handle in the middle, front view"),
    "knife": OBJ.format("a single stainless steel chef's knife, lying diagonally"),
    "badge": OBJ.format("a gold police detective badge in a black leather holder"),
    "bongos": OBJ.format("a pair of small wooden bongo drums"),
    "flag": OBJ.format("a small cardboard desk name plate, blank white front"),
    "shades": OBJ.format("a pair of tinted aviator sunglasses"),
    "boat": OBJ.format("a small white fishing motorboat, side view"),
    "paper_v": None,
}
PROP_SIZE = {"axe": (1216, 832), "knife": (1216, 832), "boat": (1216, 832), "wrap": (1216, 832)}


def state():
    return json.load(open(STATE)) if os.path.exists(STATE) else {"pick": {}}


def save_state(s):
    json.dump(s, open(STATE, "w"), indent=1, sort_keys=True)


def spec(name):
    if name in CAST:
        return PERSON.format(CAST[name], BASE_EXPR[name]), 896, 1152
    if name in SETS:
        return SETS[name], *SET_SIZE
    if name == "paper_v":
        return ("top-down flat scan of a large blank sheet of aged cream-coloured paper, subtle paper fibres, faint uneven warm "
                "stains, soft grain, evenly lit, the paper fills the entire frame edge to edge"), 1088, 1920
    if name in PROPS:
        return (PROPS[name], *PROP_SIZE.get(name, (1024, 1024)))
    raise KeyError(name)


def gen_path(name, seed):
    return os.path.join(GEN, f"{name}_{seed}.png")


def picked(name):
    """The file for a base/set/prop/variant: picked seed for generated things, the variant file for variants."""
    if name in VARIANTS:
        return os.path.join(GEN, f"{name}.png")
    return gen_path(name, state()["pick"].get(name, 11))


def gen(names, seeds=(11, 12)):
    sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "realdrama", "engine"))
    import comfy
    os.makedirs(GEN, exist_ok=True)
    for n in names:
        if n in VARIANTS:
            continue
        prompt, w, h = spec(n)
        for seed in (seeds if n in CAST or n in SETS else seeds[:1]):
            p = gen_path(n, seed)
            if os.path.exists(p):
                continue
            comfy.still(prompt, p, w=w, h=h, seed=seed)
            print("ok", n, seed, flush=True)


def vary(names):
    sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "realdrama", "engine"))
    import comfy
    for n in names:
        if n not in VARIANTS:
            continue
        out = os.path.join(GEN, f"{n}.png")
        if os.path.exists(out) and "--force" not in sys.argv:
            continue
        base, prompt = VARIANTS[n]
        comfy.edit([picked(base)], prompt, out, seed=3)
        print("vary", n, flush=True)


def sheet(names):
    from PIL import Image, ImageDraw
    tiles = []
    for n in names:
        fs = ([os.path.join(GEN, f"{n}.png")] if n in VARIANTS else [gen_path(n, s) for s in (11, 12)])
        for f in fs:
            if os.path.exists(f):
                im = Image.open(f).convert("RGB")
                im.thumbnail((300, 300))
                c = Image.new("RGB", (300, 330), "white")
                c.paste(im, ((300 - im.width) // 2, 0))
                ImageDraw.Draw(c).text((6, 306), os.path.basename(f)[:-4], fill="black")
                tiles.append(c)
    cols = 8
    out = Image.new("RGB", (300 * cols, 330 * ((len(tiles) + cols - 1) // cols)), "grey")
    for i, t in enumerate(tiles):
        out.paste(t, ((i % cols) * 300, (i // cols) * 330))
    p = os.path.join(RAW, "sheet.jpg")
    out.save(p, quality=85)
    print(p, len(tiles))


def cut(names):
    import numpy as np
    from PIL import Image
    from rembg import new_session, remove
    os.makedirs(CUT, exist_ok=True)
    sess = new_session("birefnet-general")
    for n in names:
        if n in SETS or n == "paper_v":
            continue
        out = os.path.join(CUT, n + ".png")
        if os.path.exists(out) and "--force" not in sys.argv:
            continue
        im = Image.open(picked(n)).convert("RGB")
        rgba = remove(im, session=sess, post_process_mask=True)
        a = np.array(rgba)[..., 3]
        a[a < 24] = 0
        rgba.putalpha(Image.fromarray(a))
        rgba = rgba.crop(rgba.getbbox())
        rgba.save(out)
        print("cut", n, rgba.size, flush=True)


ALL = list(CAST) + list(SETS) + list(PROPS)

if __name__ == "__main__":
    mode = sys.argv[1]
    args = [a for a in sys.argv[2:] if not a.startswith("--")]
    if mode == "pick":
        s = state()
        for a in args:
            k, v = a.split("=")
            s["pick"][k] = int(v)
        save_state(s)
    else:
        names = args or (list(VARIANTS) if mode == "vary" else ALL + (list(VARIANTS) if mode in ("cut", "sheet") else []))
        {"gen": gen, "vary": vary, "sheet": sheet, "cut": cut}[mode](names)
