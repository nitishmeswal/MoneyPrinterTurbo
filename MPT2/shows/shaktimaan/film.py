"""SHAKTIMAAN vs KILVISH: a 1-minute photoreal 9:16 fan fight short on the MPT2 engine (2026-12-01).

Look = realdrama live-action (Z-Image still -> LTX-2.5 with its own dialogue audio + sfx), set in a destroyed
New York-style avenue. Costumes follow the user's reference photos (refs/); faces are ORIGINAL (no deepfake of the
actors, same rule as DEXTER: WHAT IF?): Shaktimaan gets a trimmed beard, Kilvish a gaunt narrow face.

Stages (each skips what is done; raw files on C:\\AI\\mpt2-raw\\shaktimaan):
    py film.py cast [n]            character design candidates -> cast_contact.jpg
    py film.py costume             Qwen-Edit: dress the picked cast still in the costume crop of the reference photo
    py film.py stills [sids]       2 candidates per shot -> contact.jpg          py film.py pick s01=b s02=a
    py film.py reroll s03          next candidate letter (auto-picked)          py film.py fix s03 "instruction"
    py film.py faces [sids]        Qwen-Edit identity pass from the cast refs (sNN_x_f.png, review faces.jpg)
    py film.py previews [sids]     LTX stage 1 + half-size preview (cu130)       py film.py redo s05 (new motion seed)
    py film.py check               Whisper (Hindi) vs the script                 py film.py sheet [preview|final]
    py film.py finals [sids]       LTX stage 2 for approved shots                py film.py cut -> MPT2/out/shaktimaan/
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(os.path.dirname(os.path.dirname(HERE)), "engine")
sys.path.insert(0, ENGINE)
import comfyctl  # noqa: E402
import ltx  # noqa: E402
from comfyctl import ROOT, rc  # noqa: E402
from tracelog import Tracer  # noqa: E402

SHOW = "shaktimaan"
RAW = os.path.join(r"C:\AI\mpt2-raw", SHOW)
W, H, FPS = 704, 1280, 24             # LTX clip size (12 GB budget: 704x1280 up to 7 s)
SW, SH = 1056, 1920                   # stills at 1.5x, LTX downscales (sharper first frame than a native 704 still)
ENV = "cu130"
CHECK_MIN = 0.55

# ------------------------------------------------------------------------------------------------ the bible
LOOK = ("Photoreal live-action superhero blockbuster film still, vertical 9:16 frame, shot on a large-format cinema "
        "camera with anamorphic lenses, gritty cinematic colour grade with cold steel-blue shadows and warm orange fire "
        "light, drifting ash and dust in the air, natural skin texture, real fabric and polished metal materials, "
        "dramatic rim light.")
PLACE = ("Setting: a destroyed New York-style avenue between tall glass-and-stone skyscrapers with shattered windows, "
         "cracked and buckled asphalt, overturned yellow taxi cabs and burning cars, a crashed city bus lying on its side, "
         "fallen steel girders and concrete chunks, broken traffic lights, columns of thick smoke, a dark storm of black "
         "clouds swirling above the towers. The street is empty apart from the characters described.")
# Tags, never names: names in CAPS get painted on signs; "Shaktimaan" may pull the actor's face.
TAG = {"SHAKTI": "the maroon-and-gold hero", "KILVISH": "the dark sorcerer"}
CAST = {
    "SHAKTI": ("the maroon-and-gold hero: a tall, broad-shouldered Indian superhero in his early thirties with short neat "
               "black hair and a short trimmed black beard, wearing a fitted deep maroon full-body suit with broad shiny "
               "gold metallic panels over both shoulders running down the outside of his upper arms, gold metallic "
               "forearm guards, a gold high collar, a wide plain band of polished gold metal as a belt, a large gold "
               "sunflower emblem with many long pointed petals and a small six-pointed star in its centre on his chest, "
               "maroon gloves and tall maroon boots"),
    # v1 "chalk-white face paint, black smudged eye make-up" drew a famous comic-film avenger's white face with black
    # eye streaks (cast probe 2026-12-01) -> the reference's ash-grey stage make-up, painted brows, red-rimmed eyes.
    "KILVISH": ("the dark sorcerer: a tall, gaunt Indian man in his fifties with a long narrow face and hollow cheeks, "
                "pale ash-grey stage make-up over his whole face, thick sharply arched painted black eyebrows, deep "
                "red-rimmed eyes with dark grey shadow beneath them, dark maroon lips, long wild black wavy hair past his "
                "shoulders, wearing a heavy flowing black robe with a high stiff collar and wide long sleeves"),
}
_HI = "speaking Hindi in a strong Indian accent"
VOICE = {"SHAKTI": f"a deep, warm, commanding Indian man's voice {_HI}",
         "KILVISH": f"a deep, raspy, sinister Indian man's voice with a slow evil drawl {_HI}"}
OPENING = "A single continuous shot from a photoreal live-action superhero blockbuster, starting from the given first frame."
PHYSICS = ("Real-world physics: every body and object has real weight and momentum; debris, glass and dust fall with "
           "gravity and settle; impacts transfer force, bodies recoil and decelerate naturally, feet stay planted on "
           "the ground unless they are thrown. The characters keep the same faces, hair and costumes from the first "
           "frame to the last, and only the characters already in the frame appear.")
AMB = "Sounds of the ruined city: wind, distant sirens, crackling fires, falling debris."


def S(sid, frame, still, act, lines=(), sec=4, fx=(), sfx=()):
    """still = the first frame (what the image shows), act = what moves (LTX). lines = [(WHO, deva, hinglish, how)]."""
    return dict(sid=sid, frame=list(frame), still=still, act=act, lines=list(lines), sec=sec, fx=list(fx), sfx=list(sfx))


SHOTS = [
    # HOOK: in medias res, the hero has just been smashed into a cab
    S("s01", ["SHAKTI"],
      "a high-angle wide shot looking down: the maroon-and-gold hero lies on his back, arms flung out, in a deep body-shaped crater crushed into the roof of a yellow taxi in the middle of the ruined avenue, the taxi's roof caved in and its windows shattered, glass shards and dust settling around him, fires burning nearby",
      "The crushed taxi rocks and sags on its broken suspension from the impact, crumpled metal groaning; glass shards and "
      "dust rain down and settle around the maroon-and-gold hero lying in the caved-in roof, and he groans and slowly "
      "turns his head to the side.",
      [("KILVISH", "आज शक्तिमान का अंत होगा!", "Aaj Shaktimaan ka ant hoga!", "booming, triumphant, from off-screen")],
      4, ["shake", "flash", "hook"], ["hit"]),
    S("s02", ["KILVISH"],
      "a medium-wide shot: the dark sorcerer walks out of a wall of black smoke in the middle of the ruined avenue, "
      "burning cars on both sides, thin curls of black smoke rising from his fingers",
      "The dark sorcerer walks slowly forward out of the black smoke, his heavy robe dragging and swaying with each step, "
      "smoke curling from his fingers; he stops, lifts his chin and speaks.",
      [("KILVISH", "अंधेरा कायम रहे!", "Andhera kaayam rahe!", "slow, booming, triumphant")], 4),
    S("s03", ["SHAKTI"],
      "a medium close-up from the waist up: the maroon-and-gold hero slumped on the asphalt with his back against the caved-in door of a wrecked yellow taxi, one gloved hand gripping the bent edge of the door, dust on his face, a thin trace of blood at the corner of his lip, glass shards on his shoulders, looking off to the left",
      "The maroon-and-gold hero pushes himself up off the crumpled taxi with one hand, glass shards sliding off his "
      "shoulders, wipes the blood from his lip with his thumb and rises to his full height, looking off to the left.",
      [("SHAKTI", "किल्विश... ये शहर तेरा नहीं है।", "Kilvish... yeh shehar tera nahi hai.", "low, steady, angry")], 5),
    S("s04", ["KILVISH"],
      "a low-angle medium shot: the dark sorcerer stands in the ruined avenue with both arms raised wide, thick black smoke "
      "pouring from his wide sleeves, a row of broken street lights and burning cars behind him",
      "The dark sorcerer raises his arms higher; thick black smoke pours from his sleeves and rolls along the street like "
      "a flood, and the fires and street lights behind him dim one after another as the darkness reaches them.",
      [("KILVISH", "आज से इस दुनिया में... सिर्फ़ अंधेरा।", "Aaj se is duniya mein... sirf andhera.",
        "cold whisper rising to a roar")], 5),
    # TURN: the spin
    S("s05", ["SHAKTI"],
      "a full-body shot: the maroon-and-gold hero stands with his arms stretched out wide in the middle of the cracked "
      "avenue, beginning to spin on the spot, loose paper and dust lifting off the street around his boots",
      "The maroon-and-gold hero spins on the spot, faster and faster, arms out, until his body is a whirling blur of "
      "maroon and gold; a ring of dust, ash and loose paper is sucked off the street and whirls around him in a tight "
      "vortex, with a rising roar of wind.",
      [], 4, ["speedlines"], ["whoosh"]),
    S("s06", ["SHAKTI"],
      "a dynamic shot: the maroon-and-gold hero flies forward low above the cracked avenue, his body horizontal, right "
      "fist thrust forward, a trail of dust and loose paper whipped up behind him, burning cars streaking past",
      "The maroon-and-gold hero flies forward with his body horizontal and both boots off the ground, gliding fast and low above the street toward the right of the frame, fist first, his suit rippling in the wind, dust and paper ripped up off the asphalt beneath him.",
      [], 3, ["speedlines"], ["whoosh"]),
    # CLASH
    S("s07", ["SHAKTI", "KILVISH"],
      "a side-on medium-wide shot: the maroon-and-gold hero on the left drives his right fist into the crossed forearms of "
      "the dark sorcerer on the right, a ring-shaped shockwave of dust exploding outward from the point of contact",
      "On impact the dark sorcerer is shoved backwards across the asphalt, his boots scraping long grooves in the road, "
      "robe and hair whipping back; the shockwave ring of dust blasts outward and lifts debris off the street.",
      [], 3, ["flash", "shake"], ["hit"]),
    S("s08", ["KILVISH"],
      "a medium shot: the dark sorcerer, alone in the frame, thrusts his right open palm forward toward the right of the frame, a dense burst of inky black smoke and crackling violet-black lightning erupting from his palm, his robe billowing behind him",
      "The dark sorcerer thrusts his palm forward and the blast of crackling violet-black lightning and black smoke shoots away out of the frame to the right; the recoil rocks him back on his heels, his robe billows behind him, and his face stays clear and lit by the violet flashes.",
      [], 3, ["flash"], ["hit"]),
    S("s09", ["SHAKTI"],
      "a low wide action shot at ground level: the maroon-and-gold hero airborne and horizontal, flung backwards through the air a metre above the cracked asphalt, his back toward the ground, arms and legs flailing, a cloud of inky black smoke behind him, debris flying",
      "The maroon-and-gold hero crashes down shoulder-first on the cracked asphalt, rolls over twice with real weight, "
      "dust kicking up, and skids to a stop on one knee with one hand braced on the road.",
      [], 4, ["shake"]),
    S("s10", ["KILVISH"],
      "an extreme close-up portrait filling the frame: the dark sorcerer's face, sneering with one corner of his dark mouth raised, wisps of black smoke drifting through his long wild hair, orange fire glow behind him out of focus",
      "The dark sorcerer tilts his head slowly and sneers as he speaks, his face clear and close; thin wisps of smoke drift far behind him and the fires flicker out of focus.",
      [("KILVISH", "तेरा प्रकाश... मेरे अंधेरे के सामने कुछ नहीं।", "Tera prakash... mere andhere ke saamne kuch nahi.",
        "mocking, slow")], 5),
    # RISE
    S("s11", ["SHAKTI"],
      "a close-up portrait from the chest up: the maroon-and-gold hero kneeling, head lowered, dust and sweat on his face and beard, the gold sunflower emblem on his chest glowing with a warm golden light that lights his chin",
      "The maroon-and-gold hero slowly lifts his head and looks off to the left with calm, normal brown eyes, as the gold "
      "emblem on his chest glows brighter and brighter, warm golden light spreading across his face.",
      [("SHAKTI", "अंधेरा कितना भी गहरा हो... एक किरण काफ़ी है।", "Andhera kitna bhi gehra ho... ek kiran kaafi hai.",
        "quiet, unshakeable")], 5),
    S("s12", ["SHAKTI"],
      "a medium-wide shot: the maroon-and-gold hero stands braced in a wide stance thrusting both open palms forward toward the left of the frame, a thick solid beam of bright golden-white sunlight blasting from his palms, lens flare, his body leaning into the force, dust blown away from his boots",
      "The steady beam of golden light pours from the maroon-and-gold hero's palms out of the frame to the left; he leans into it, boots braced on the asphalt, dust and ash blown away around his legs, his face clear and lit gold.",
      [], 3, ["flash"], ["whoosh"]),
    S("s13", ["KILVISH"],
      "a medium shot: the dark sorcerer recoils, turning his face away and covering his eyes with the crook of his raised elbow, his whole body brightly lit by an intense golden-white glow from the right side of the frame, his long hair and black robe blown to the left by a strong wind, black smoke streaming off him",
      "The golden light hits the dark sorcerer; he is pushed backwards, sliding across the asphalt, his robe and hair "
      "whipped back violently and black smoke torn from his body like burning paper.",
      [], 3, ["shake"]),
    # FINISHER
    S("s14", ["SHAKTI", "KILVISH"],
      "a side-on medium shot: the maroon-and-gold hero on the left drives both palms into the chest of the dark sorcerer on "
      "the right, a burst of golden light at the point of impact, the sorcerer folding forward from the blow",
      "The dark sorcerer is launched backwards off his feet out of the frame to the right by the double-palm strike, golden sparks bursting from the impact, while the maroon-and-gold hero stays standing firmly on both feet in his follow-through.",
      [], 3, ["flash", "shake"], ["hit"]),
    S("s15", ["KILVISH"],
      "a wide shot: the dark sorcerer lies crumpled on the asphalt at the foot of a city bus lying on its side, a deep body-shaped dent caved into the bus's steel roof just above him, its windows shattered, glass shards and dust falling around him",
      "Glass shards keep raining down from the bus's shattered windows onto the crumpled dark sorcerer and dust pours off "
      "the dented steel and settles on him; he coughs and drags one hand across the asphalt.",
      [], 4, ["shake"], ["hit"]),
    S("s16", ["KILVISH"],
      "a medium shot: the dark sorcerer down on both knees in rubble and broken glass in front of a crashed bus, hunched forward with one hand on the ground, glaring up with hatred, black smoke rising from his shoulders",
      "The dark sorcerer stays on his knees, glares up and speaks through his teeth, his face clear; thin black smoke curls up from his shoulders and robe around him.",
      [("KILVISH", "मैं लौट के आऊँगा, शक्तिमान... अंधेरा कायम रहे!", "Main laut ke aaunga, Shaktimaan... andhera kaayam rahe!",
        "wounded, hissing, defiant")], 5),
    S("s17", ["SHAKTI"],
      "a heroic low-angle full-body shot: the maroon-and-gold hero stands alone in the middle of the ruined avenue, sunlight "
      "breaking through the black smoke behind him in golden rays, ash drifting down",
      "Ash drifts down around the maroon-and-gold hero as golden sunlight breaks through the smoke behind him; he looks "
      "up at the clearing sky and speaks quietly.",
      [("SHAKTI", "जब तक मैं हूँ... उजाला कायम रहेगा।", "Jab tak main hoon... ujaala kaayam rahega.", "calm, heroic")],
      5, ["end"]),
]
BY = {s["sid"]: s for s in SHOTS}

# ------------------------------------------------------------------------------------------------ prompts
CAST_UP = {   # close-ups: no boots/belt in the text, or Z-Image pulls back to a full-body pose
    "SHAKTI": ("the maroon-and-gold hero: an Indian superhero in his early thirties with short neat black hair and a short "
               "trimmed black beard, a deep maroon suit with broad shiny gold shoulder panels, a gold high collar and a "
               "large gold sunflower emblem with long pointed petals on his chest"),
    "KILVISH": ("the dark sorcerer: a gaunt Indian man in his fifties with a long narrow face, pale ash-grey stage make-up, "
                "thick sharply arched painted black eyebrows, deep red-rimmed eyes, dark maroon lips, long wild black wavy "
                "hair, a black robe with a high stiff collar"),
}
STILL_V2 = {"s01", "s03", "s08", "s09", "s10", "s11", "s12", "s13", "s15", "s16"}   # re-staged after contact review


def still_prompt(s):
    """v1 (LOOK first, moment last): Z-Image drew a posed full-body figure for almost every shot (contact review
    2026-12-01). v2: framing + moment first, then who, then place and look; close-ups get the upper-body cast text."""
    if s["sid"] not in STILL_V2:
        who = " ".join(CAST[k] + "." for k in s["frame"])
        return f"{LOOK} {PLACE} Characters: {who} The moment: {s['still']}."
    close = "close-up" in s["still"][:40]
    who = " ".join((CAST_UP if close else CAST)[k] + "." for k in s["frame"])
    return f"{s['still'][0].upper() + s['still'][1:]}. {who} {PLACE} {LOOK}"


def clip_prompt(s):
    out = [OPENING, s["act"]]
    speakers = []
    for who, deva, _, how in s["lines"]:
        if who in s["frame"]:
            t = TAG[who]
            out.append(f'{t[0].upper() + t[1:]}, in {VOICE[who]}, says ({how}): "{deva}"')
            speakers.append(t)
        else:
            out.append(f'From off-screen, a voice, {VOICE[who]}, says ({how}): "{deva}"')
    if speakers:
        out.append(f"Only {speakers[0]} speaks.")
    out += [PHYSICS, AMB, "No music."]
    return " ".join(out)


# ------------------------------------------------------------------------------------------------ plumbing
def p(*a):
    path = os.path.join(RAW, *a)
    os.makedirs(os.path.dirname(path) if os.path.splitext(path)[1] else path, exist_ok=True)
    return path


def seed(*a):
    return int(hashlib.sha1(":".join(map(str, a)).encode()).hexdigest()[:8], 16) % 2**31


def state():
    f = p("state.json")
    return json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {"pick": {}, "check": {}, "salt": {}, "s1": {}}


def save(st):
    json.dump(st, open(p("state.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)


def tracer(step):
    return Tracer(os.path.join(ROOT, "runs", SHOW, "trace.jsonl"), run_id=f"{SHOW}-{step}")


def picked(sid, st=None):
    st = st or state()
    base = p("stills", f"{sid}_{st['pick'].get(sid, 'a')}")
    return base + "_f.png" if os.path.exists(base + "_f.png") and sid not in st.get("unface", []) else base + ".png"


def clip_seed(st, sid):
    return seed(sid, "clip", st["salt"].get(sid, 0))


def ids(args):
    return [a for a in args if a in BY] or [s["sid"] for s in SHOTS]


# ------------------------------------------------------------------------------------------------ stages
def cast(n=4):
    comfyctl.start(ENV)
    for who in CAST:
        for i in range(n):
            out = p("cast", f"{who}_{'abcdefgh'[i]}.png")
            if not os.path.exists(out):
                pr = (f"{LOOK} {PLACE} Character portrait, full body from head to boots, standing facing three-quarters "
                      f"toward the viewer in the middle of the ruined avenue: {CAST[who]}.")
                rc.still(pr, out, w=SW, h=SH, seed=seed(who, i))
    sheet([p("cast", f) for f in sorted(os.listdir(p("cast"))) if f.endswith(".png")], p("cast_contact.jpg"), (264, 480))


def costume():
    """The user's photo is used for the COSTUME only: a neck-down crop (no face) is the edit reference."""
    from PIL import Image
    comfyctl.start(ENV)
    st = state()
    ref = Image.open(os.path.join(HERE, "refs", "shaktimaan_ref.png")).convert("RGB")
    crop = p("refs", "shakti_costume.png")
    ref.crop((30, 150, ref.width - 30, ref.height - 20)).save(crop)
    src = p("cast", f"SHAKTI_{st['pick'].get('cast_SHAKTI', 'a')}.png")
    for i in range(2):
        out = p("cast", f"SHAKTI_costume_{i}.png")
        if not os.path.exists(out):
            rc.edit([src, crop], "Dress the man in image 1 in exactly the costume from image 2: the same deep maroon "
                    "suit, the same gold shoulder and arm panels, gold forearm guards, gold collar, the wide gold belt and "
                    "the same gold sunburst chest emblem. Keep his face, beard, hair, pose and the ruined street "
                    "background exactly the same.", out, seed=seed("costume", i), size=(SW, SH))
    sheet([src, crop] + [p("cast", f"SHAKTI_costume_{i}.png") for i in range(2)], p("costume_contact.jpg"), (264, 480))


def stills(sids, cands="ab"):
    comfyctl.start(ENV)
    tr = tracer("stills")
    for sid in sids:
        for c in cands:
            out = p("stills", f"{sid}_{c}.png")
            if not os.path.exists(out):
                with tr.stage("still", shot=sid, cand=c, env=ENV):
                    rc.still(still_prompt(BY[sid]), out, w=SW, h=SH, seed=seed(sid, c))
    contact()


def contact():
    files = []
    for s in SHOTS:
        for c in "abcdefgh":
            f = p("stills", f"{s['sid']}_{c}.png")
            if os.path.exists(f):
                files.append(f)
    for k in range(0, len(files), 12):
        sheet(files[k:k + 12], p(f"contact_{k // 12 + 1:02d}.jpg"), (220, 400))


def sheet(files, out, size, cols=6, labels=None):
    from PIL import Image, ImageDraw
    tw, th = size
    rows = (len(files) + cols - 1) // cols
    im = Image.new("RGB", (tw * min(cols, len(files)), (th + 22) * rows), "white")
    d = ImageDraw.Draw(im)
    for i, f in enumerate(files):
        x, y = (i % cols) * tw, (i // cols) * (th + 22)
        if isinstance(f, str):
            d.text((x + 4, y + 4), (labels[i] if labels else os.path.basename(f)), fill="black")
            if os.path.exists(f):
                f = Image.open(f)
            else:
                continue
        elif labels:
            d.text((x + 4, y + 4), labels[i], fill="black")
        im.paste(f.convert("RGB").resize((tw, th)), (x, y + 22))
    im.save(out, quality=88)
    print(out)


def reroll(sids):
    comfyctl.start(ENV)
    st = state()
    for sid in sids:
        cur = st["pick"].get(sid, "a")
        nxt = "abcdefgh"["abcdefgh".index(cur) + 1]
        while os.path.exists(p("stills", f"{sid}_{nxt}.png")):
            nxt = "abcdefgh"["abcdefgh".index(nxt) + 1]
        rc.still(still_prompt(BY[sid]), p("stills", f"{sid}_{nxt}.png"), w=SW, h=SH, seed=seed(sid, nxt))
        st["pick"][sid] = nxt
        save(st)
    contact()


def fix(sid, instruction):
    """Plain-language repair of the picked still (Qwen-Edit) -> becomes the next candidate letter, auto-picked."""
    comfyctl.start(ENV)
    st = state()
    src = picked(sid, st)
    cur = st["pick"].get(sid, "a")
    nxt = "abcdefgh"["abcdefgh".index(cur) + 1]
    while os.path.exists(p("stills", f"{sid}_{nxt}.png")):
        nxt = "abcdefgh"["abcdefgh".index(nxt) + 1]
    rc.edit([src], instruction + " Keep everything else exactly the same.", p("stills", f"{sid}_{nxt}.png"),
            seed=seed(sid, "fix", nxt), size=(SW, SH))
    st["pick"][sid] = nxt
    save(st)
    print(sid, "->", nxt)


FACE_TXT = {"SHAKTI": "the hero in the maroon suit", "KILVISH": "the sorcerer in the black robe"}


def faces(sids):
    """Identity pass: the picked still's character gets the face of the approved cast still (face crop)."""
    from PIL import Image
    comfyctl.start(ENV)
    st = state()
    refs = {}
    for who in CAST:
        f = p("refs", f"{who}_face.png")
        if os.path.exists(f):
            refs[who] = f
    done = []
    for sid in sids:
        s = BY[sid]
        if len(s["frame"]) != 1 or s["frame"][0] not in refs:
            continue                                          # two-shots: the face pass adds strangers (Dexter lesson)
        who = s["frame"][0]
        base = p("stills", f"{sid}_{st['pick'].get(sid, 'a')}")
        if os.path.exists(base + "_f.png"):
            done.append(sid)
            continue
        rc.edit([base + ".png", refs[who]], f"Give {FACE_TXT[who]} in image 1 the face of the person in image 2. Keep "
                "the expression, pose, costume, lighting and everything else in image 1 exactly the same.",
                base + "_f.png", seed=seed(sid, "face"), size=(SW, SH))
        done.append(sid)
    files, labels = [], []
    for sid in done:
        base = p("stills", f"{sid}_{st['pick'].get(sid, 'a')}")
        files += [base + ".png", base + "_f.png"]
        labels += [sid + " raw", sid + " face"]
    if files:
        sheet(files, p("faces.jpg"), (220, 400), cols=6, labels=labels)


def previews(sids):
    st = state()
    comfyctl.start(ENV)
    tr = tracer("previews")
    todo = [sid for sid in sids if not os.path.exists(p("preview", f"{sid}.mp4"))]
    with tr.stage("encode_all", shots=len(todo), env=ENV):
        for sid in todo:
            rc.encode(clip_prompt(BY[sid]))
        rc.encode(rc.LTX_NEG)
    comfyctl.start(ENV, force_restart=True)                     # Gemma's 14 GB out of RAM before the DiT streams
    for sid in todo:
        s, still, sd = BY[sid], picked(sid, st), clip_seed(st, sid)
        key = ltx.shot_key(still, clip_prompt(s), s["sec"], sd, W, H, FPS, 1.0, 10) + "_" + ENV
        with tr.stage("stage1", shot=sid, env=ENV, key=key):
            ltx.stage1(still, clip_prompt(s), key, seconds=s["sec"], seed=sd, w=W, h=H, fps=FPS, img_strength=1.0,
                       img_compression=10, preview_mp4=p("preview", f"{sid}.mp4"))
        st = state()
        st["s1"][sid] = key
        st["still_used"] = dict(st.get("still_used", {}), **{sid: still})
        save(st)


def redo(sids):
    """New motion seed: drop the preview (kept as _failN) and the stage-1 key."""
    st = state()
    for sid in sids:
        st["salt"][sid] = st["salt"].get(sid, 0) + 1
        st["s1"].pop(sid, None)
        st["check"].pop(sid, None)
        for kind in ("preview", "final"):
            f = p(kind, f"{sid}.mp4")
            if os.path.exists(f):
                os.replace(f, f[:-4] + f"_fail{st['salt'][sid]}.mp4")
    save(st)


def check(sids):
    from faster_whisper import WhisperModel
    import difflib
    import numpy as np
    comfyctl.stop()
    dll = r"C:\AI\comfy-env\Lib\site-packages\torch\lib"
    if os.path.isdir(dll):
        os.add_dll_directory(dll)
        os.environ["PATH"] = dll + os.pathsep + os.environ.get("PATH", "")
    try:
        wm = WhisperModel("large-v3-turbo", device="cuda", compute_type="float16")
        list(wm.transcribe(np.zeros(16000, np.float32), language="hi")[0])
    except Exception as e:
        print("whisper cuda failed, cpu:", e)
        wm = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8")
    norm = lambda t: "".join(ch for ch in t if ch.isalnum())
    st = state()
    for sid in sids:
        s = BY[sid]
        f = p("preview", f"{sid}.mp4")
        if not os.path.exists(f):
            continue
        if not s["lines"]:
            st["check"][sid] = {"score": None, "ok": True}
            continue
        want = " ".join(d for _, d, _, _ in s["lines"])
        segs, _ = wm.transcribe(f, language="hi", beam_size=5, word_timestamps=True)
        segs = list(segs)
        heard = " ".join(g.text.strip() for g in segs)
        words = [(w.start, w.end) for g in segs for w in (g.words or [])]
        sc = round(difflib.SequenceMatcher(None, norm(want), norm(heard)).ratio(), 2)
        st["check"][sid] = {"score": sc, "heard": heard, "ok": sc >= CHECK_MIN,
                            "speech": [words[0][0], words[-1][1]] if words else None}
        print(f"{sid} {sc:.2f} {'OK ' if sc >= CHECK_MIN else 'BAD'} want: {want} | heard: {heard}")
    save(st)


def finals(sids):
    st = state()
    comfyctl.start(ENV)
    tr = tracer("finals")
    for sid in sids:
        out = p("final", f"{sid}.mp4")
        if os.path.exists(out) or sid not in st["s1"]:
            continue
        if not (st["check"].get(sid, {}).get("ok") or sid in st.get("force", [])):
            print("skip (check failed):", sid)
            continue
        s = BY[sid]
        still = st.get("still_used", {}).get(sid, picked(sid, st))
        with tr.stage("stage2", shot=sid, env=ENV):
            ltx.stage2(still, clip_prompt(s), st["s1"][sid], out, seconds=s["sec"], seed=clip_seed(st, sid),
                       w=W, h=H, fps=FPS, img_compression=10)


def vsheet(kind="preview", sids=None, fr=(0.0, 0.33, 0.66, 1.0)):
    """Review sheet: 4 frames per clip (start / 33% / 66% / end) for physics, morphs, extra people."""
    import imageio_ffmpeg
    from PIL import Image
    files, labels = [], []
    for sid in sids or [s["sid"] for s in SHOTS]:
        f = p(kind, f"{sid}.mp4")
        if not os.path.exists(f):
            continue
        rd = imageio_ffmpeg.read_frames(f)
        meta = next(rd)
        w, h = meta["size"]
        frames = list(rd)
        for x in fr:
            b = frames[min(len(frames) - 1, int(x * (len(frames) - 1)))]
            files.append(Image.frombuffer("RGB", (w, h), b, "raw", "RGB", 0, 1))
            labels.append(f"{sid} {int(x * 100)}%")
    for k in range(0, len(files), 24):
        sheet(files[k:k + 24], p(f"{kind}_sheet_{k // 24 + 1:02d}.jpg"), (176, 320), cols=8, labels=labels[k:k + 24])


def status():
    st = state()
    for s in SHOTS:
        sid = s["sid"]
        ex = lambda *a: "Y" if os.path.exists(p(*a)) else "-"
        c = st["check"].get(sid, {})
        print(f"{sid} pick {st['pick'].get(sid, 'a')} face {'Y' if picked(sid, st).endswith('_f.png') else '-'} "
              f"prev {ex('preview', sid + '.mp4')} check {c.get('score', '-')} final {ex('final', sid + '.mp4')} "
              f"salt {st['salt'].get(sid, 0)}")


def main():
    cmd, args = sys.argv[1], sys.argv[2:]
    st = state()
    if cmd == "cast":
        cast(int(args[0]) if args else 4)
    elif cmd == "costume":
        costume()
    elif cmd == "stills":
        cands = next((a.split("=")[1] for a in args if a.startswith("cand=")), "ab")
        stills(ids(args), cands)
    elif cmd == "contact":
        contact()
    elif cmd == "pick":
        for a in args:
            k, v = a.split("=")
            st["pick"][k] = v
        save(st)
    elif cmd in ("unface", "force"):
        st[cmd] = sorted(set(st.get(cmd, [])) | set(args))
        save(st)
    elif cmd == "reroll":
        reroll(args)
    elif cmd == "fix":
        fix(args[0], args[1])
    elif cmd == "faces":
        faces(ids(args))
    elif cmd == "previews":
        previews(ids(args))
    elif cmd == "redo":
        redo(args)
    elif cmd == "check":
        check(ids(args))
    elif cmd == "finals":
        finals(ids(args))
    elif cmd == "sheet":
        kind = args[0] if args else "preview"
        vsheet(kind, ids(args[1:]) if len(args) > 1 else None)
    elif cmd == "prompt":
        print(still_prompt(BY[args[0]]), "\n\n", clip_prompt(BY[args[0]]))
    elif cmd == "status":
        status()
    elif cmd == "cut":
        import cutfilm
        cutfilm.main()


if __name__ == "__main__":
    main()
