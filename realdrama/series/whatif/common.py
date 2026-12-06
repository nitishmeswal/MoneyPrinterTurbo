"""DEXTER: WHAT IF? - photoreal LTX-2.5 crossover sitcom shorts (9:16, ~1 min each, 30 episodes).

Ten Dexter moments x three worlds (o = The Office mockumentary, b = Big Bang-style multi-cam with a laugh track,
a = Avengers-style spoof). Characters are costume-accurate parodies with ORIGINAL faces: wardrobe, hair, build,
props, sets and catchphrase energy make them readable; no real actor's likeness is ever prompted or targeted.

Episode modules (o01.py ...) just call episode(); the directed scripts are in scripts.py.
Script DSL (one line each):
  @PLACE TOKA TOKB                    new scene (one or two people)
  TOK[/expr]: text {delivery}         dialogue (first line of a scene plays on the two-shot, the rest on singles)
  TH TOK[/expr]: text {delivery}      mockumentary talking head (lower third with name + title)
  CLOSE TOK[/expr]: text {delivery}   tight close-up
  OS TOK: text {delivery}             off-screen voice over the scene partner's reaction
  VO @PLACE still => act :: text      Dexter's inner voice over a silent shot (CAPS tokens in still/act)
  INSERT @PLACE still => act          silent prop insert
  LOOK TOK                            silent look straight into the lens (the Office look)
  [laugh] [laugh big] [laugh small] [ooh] [aww] [gasp]   audience reaction after the previous shot
  [pow TEXT]  [bleep word]            comic burst / bleep on the previous shot
"""
import os
import re

SERIES = "DEXTER: WHAT IF?"
FRAME = (1080, 1920)
ASPECT = (704, 1280)
STILL_SIZE = (768, 1344)
IMG_STRENGTH = 1.0
IMG_COMPRESSION = 10
REALISM = 2
END_CARD = 2.6
AUTOTRIM = True
LAUGHS = r"D:\whatif-raw\laughs"
RAW_ROOT = r"D:\whatif-raw\rd"          # stills / clips / checks on D: (C: is full of models + page file)

# ------------------------------------------------------------------ cast: costume-accurate, original faces
_DEX = ("a 38-year-old white American man with short neat dark brown hair, clean-shaven, a calm pleasant face with a "
        "polite blank half-smile, lean build")
CAST = {
    "DEXTER": _DEX + ", wearing a fitted dark grey henley shirt",
    "DEXTEROFFICE": _DEX + ", wearing a short-sleeve pale blue dress shirt, a plain navy tie and a blue ID lanyard",
    "DEXTERKILL": _DEX + ", wearing a dark olive long-sleeve henley, a clear plastic apron and black rubber gloves",
    "DEXTERHERO": _DEX + (", wearing a homemade vigilante costume: a dark olive long-sleeve shirt with a hand-sewn red blood-drop "
                          "patch on the chest, wrapped in shiny clear plastic wrap, and a cape made of clear plastic sheeting"),
    "DEXTERLUMBER": ("a 45-year-old white American man with a full short dark brown beard, calm tired eyes, lean build, wearing a "
                     "red and black buffalo-plaid flannel shirt and a dark knit beanie"),
    "DEB": ("a 30-year-old white American woman with long dark brown hair in a messy ponytail, sharp features, tough "
            "expression, wearing a grey tank top under an open black jacket, a gold police detective badge on her belt"),
    "DOAKES": ("a 40-year-old muscular bald Black American man with a short trimmed goatee, intense glaring eyes and a "
               "furrowed brow, wearing a dark maroon fitted button-up shirt with a gold detective badge on his belt"),
    "TRINITY": ("a very tall lanky 60-year-old white American man with a long face, thin receding grey hair and a gentle "
                "polite smile, wearing a beige zip-up windbreaker over a plaid flannel shirt"),
    "MIGUEL": ("a 45-year-old Cuban-American man with slicked-back black hair, a confident politician's smile, wearing a "
               "dark charcoal suit, white shirt and a silver tie"),
    "HANNAH": ("a 33-year-old white American woman with long wavy golden-blonde hair and a knowing smile, wearing a white "
               "blouse"),
    "BRIAN": ("a 38-year-old white American man with neat dark hair, pale blue eyes and a charming crooked smile, wearing a "
              "white medical lab coat over a dark shirt"),
    # the paper company
    "MITCH": ("a 45-year-old white American man with neat side-parted dark brown hair and a huge eager grin, wearing a cheap "
              "grey suit, a white shirt and a loud patterned tie"),
    "DWAYNE": ("a tall 38-year-old white American man with a short center-parted brown haircut, rectangular wire-rimmed "
               "glasses and a very serious face, wearing a mustard-yellow short-sleeve dress shirt and a brown tie, a pen "
               "clipped to the pocket"),
    "TIM": ("a tall lanky 30-year-old white American man with floppy brown hair and a friendly smirk, wearing a loose light "
            "blue dress shirt and a dark tie"),
    "ANGIE": ("a petite 40-year-old white American woman with blonde hair pulled into a tight bun and a prim disapproving "
              "face, wearing a beige cardigan buttoned to the collar"),
    # the apartment
    "SHELDRICK": ("a very tall thin 30-year-old white American man with short neat dark hair and a smug precise expression, "
                  "wearing a bright red t-shirt printed with a simple white atom symbol over a grey long-sleeve thermal shirt"),
    "LENNY": ("a short 30-year-old white American man with curly dark hair and thick black-rimmed glasses, wearing a navy zip "
              "hoodie over a plain heather-grey t-shirt"),
    "PENNIE": "a 27-year-old white American woman with long blonde hair and a bright friendly smile, wearing a pink tank top",
    "HOWIE": ("a skinny 30-year-old white American man with a dark bowl haircut, wearing a turtleneck dickey under a "
              "patterned shirt, tight bright pink trousers and a big shiny belt buckle"),
    # the tower
    "STORK": ("a stocky 50-year-old white American man with short curly salt-and-pepper hair, a round face, a short grey-flecked goatee and tinted aviator sunglasses, "
              "a smug grin, wearing a black band t-shirt under a dark blazer"),
    "CAPTAIN": ("a tall broad 35-year-old white American man with a sandy-brown buzz cut, freckles and a wide friendly face, wearing a navy "
                "blue tactical suit with a single white star on the chest, a dented plain grey galvanized garbage "
                "can lid strapped to his back"),
    "THORVALD": ("a huge barrel-chested 50-year-old man with a broad ruddy round face, a crooked nose, wild long red-orange hair and a big bushy red beard braided at the chin, wearing silver scale armor and "
                 "a long red cape, holding a short-handled square stone war hammer"),
    "BIGGREEN": ("a huge hulking green-skinned muscular giant man with messy black hair, a heavy brow and torn purple shorts, "
                 "bare chested"),
    "FURRY": ("a heavy-set 62-year-old bald Black American man with a round full face, a thick white beard and mustache and a black eyepatch over his left eye, wearing a long "
              "black leather coat over a black turtleneck"),
}
IDENTITY = {"DEXTEROFFICE": "DEXTER", "DEXTERKILL": "DEXTER", "DEXTERHERO": "DEXTER"}
PROMPT_NAME = {"STORK": "Tony", "DEXTEROFFICE": "Dexter", "DEXTERKILL": "Dexter", "DEXTERHERO": "Dexter", "DEXTERLUMBER": "Dexter",
               "BIGGREEN": "Big Green"}
TAG = {
    "DEXTER": "Dexter, the calm man in the grey henley", "DEXTEROFFICE": "Dexter, the calm man in the blue shirt and tie",
    "DEXTERKILL": "Dexter, the calm man in the plastic apron", "DEXTERHERO": "Dexter, the calm man in the plastic-wrap costume",
    "DEXTERLUMBER": "the bearded man in the plaid flannel", "DEB": "Deb, the dark-haired woman with the ponytail",
    "DOAKES": "Doakes, the bald muscular man in the maroon shirt", "TRINITY": "Arthur, the tall grey-haired man in the windbreaker",
    "MIGUEL": "Miguel, the man with slicked-back hair in the suit", "HANNAH": "Hannah, the blonde woman in the white blouse",
    "BRIAN": "Brian, the man in the white lab coat", "MITCH": "Mitch, the grinning manager in the grey suit",
    "DWAYNE": "Dwayne, the serious man in the mustard shirt and glasses", "TIM": "Tim, the tall man in the light blue shirt",
    "ANGIE": "Angie, the prim blonde woman in the cardigan", "SHELDRICK": "Sheldrick, the tall thin man in the red atom t-shirt",
    "LENNY": "Lenny, the short man with curly hair and glasses", "PENNIE": "Pennie, the blonde woman in the pink top",
    "HOWIE": "Howie, the man with the bowl haircut and pink trousers", "STORK": "Stork, the curly-haired man with the goatee and sunglasses",
    "CAPTAIN": "the Captain, the freckled man in the navy star suit", "THORVALD": "Thorvald, the huge red-bearded man in armor and a red cape",
    "BIGGREEN": "Big Green, the huge green giant", "FURRY": "Furry, the bald white-bearded man with the eyepatch",
}
NAMES = {"DEXTER": "DEXTER MORGAN", "DEB": "DEBRA MORGAN", "DOAKES": "SGT. DOAKES", "TRINITY": "ARTHUR", "MIGUEL": "MIGUEL",
         "HANNAH": "HANNAH", "BRIAN": "BRIAN", "MITCH": "MITCH", "DWAYNE": "DWAYNE", "TIM": "TIM", "ANGIE": "ANGIE"}
TITLES = {"DEXTER": "BLOOD SPATTER ANALYST", "MITCH": "REGIONAL MANAGER", "DWAYNE": "ASSISTANT TO THE REGIONAL MANAGER",
          "TIM": "SALES", "ANGIE": "ACCOUNTING", "DOAKES": "SECURITY", "MIGUEL": "OUR BIGGEST CLIENT",
          "TRINITY": "ACCOUNTING, 30 YEARS", "HANNAH": "LANDSCAPING", "DEB": "DEXTER'S SISTER", "BRIAN": "CORPORATE"}
_V = {
    "DEXTER": "a calm, soft-spoken, dry, slightly sardonic American man's voice",
    "DEB": "a fast, tough, exasperated young American woman's voice",
    "DOAKES": "a deep, gravelly, intense American man's voice",
    "TRINITY": "a soft, slow, gentle older American man's voice with quiet menace underneath",
    "MIGUEL": "a smooth, confident, warm Cuban-American man's voice",
    "HANNAH": "a soft, warm, playful Southern American woman's voice",
    "BRIAN": "a charming, playful, slightly unhinged American man's voice",
    "MITCH": "an eager, loud, slightly nasal middle-aged American man's voice",
    "DWAYNE": "a stiff, intense, self-important American man's voice",
    "TIM": "a relaxed, dry, amused young American man's voice",
    "ANGIE": "a prim, clipped, disapproving American woman's voice",
    "SHELDRICK": "a fast, precise, nasal, condescending young American man's voice",
    "LENNY": "a nervous, friendly young American man's voice",
    "PENNIE": "a bright, bubbly young American woman's voice",
    "HOWIE": "a cocky, nasal young American man's voice",
    "STORK": "a fast, smug, witty American man's voice",
    "CAPTAIN": "a sincere, firm, old-fashioned American man's voice",
    "THORVALD": "a booming, theatrical, grand man's voice",
    "BIGGREEN": "a huge, deep, growling monster's voice",
    "FURRY": "a deep, stern, no-nonsense American man's voice",
}
VOICE = dict(_V, DEXTEROFFICE=_V["DEXTER"], DEXTERKILL=_V["DEXTER"], DEXTERHERO=_V["DEXTER"],
             DEXTERLUMBER=_V["DEXTER"] + ", a little rougher",
             DEXTERVO=_V["DEXTER"] + ", an intimate close-miked voice-over narration")
TAG["DEXTERVO"] = "Dexter's inner voice-over"

PLACES = {
    "BULLPEN": ("a drab regional paper company office: beige cubicles, old desktop computers, stacks of paper reams, a "
                "water cooler, grey carpet, fluorescent ceiling lights, cheap window blinds"),
    "CONF": "a small drab office conference room with a long table, office chairs, a blank whiteboard and window blinds",
    "TH": ("a quiet corner of a drab paper company office used for documentary interviews: grey filing cabinets, a fake "
           "potted plant and a window with blinds behind the person"),
    "BREAK": "a small office break room with a humming refrigerator, a vending machine, a microwave and a round table",
    "CONFWRAP": ("a small office conference room at night with the walls, table and floor completely covered in clear plastic "
                 "sheeting, one desk lamp glowing"),
    "DINNER": ("a warm suburban family dining room set for a holiday dinner, a golden roast turkey on the table, candles, "
               "patterned wallpaper"),
    "FOREST": "a misty pine forest logging site in Oregon with stacked cut logs and an old pickup truck, overcast light",
    "APT": ("a nerdy apartment living room: a worn brown leather couch, whiteboards covered in handwritten equations, shelves "
            "of action figures in their boxes, a desk with computers, warm lamps"),
    "STAIRS": "the fourth-floor stairwell landing of an old apartment building, two facing wooden apartment doors, an old elevator",
    "LAUNDRY": ("a dim apartment building basement laundry room at night with washing machines and dryers, the floor and one "
                "machine covered in clear plastic sheeting"),
    "TOWER": ("a sleek superhero team headquarters lounge at the top of a skyscraper at night: glass walls, a glittering city "
              "skyline, a glowing round high-tech table, a bar"),
    "BATTLE": "a ruined city street after a giant battle, smoking debris, overturned cars, a dramatic stormy sky",
    "FREEZER": "the inside of a refrigerated truck, frosty metal walls, hanging plastic strip curtains, cold blue light",
    "CHURCH": "a dim small church at midnight, wooden pews, candles flickering by the altar, clear plastic sheeting on the floor",
    "KILLROOM": ("a small room completely covered in clear plastic sheeting on the walls and floor, a table wrapped in plastic, "
                 "one harsh hanging lamp, rows of photos taped to the plastic"),
    "LAB": "a forensic police lab with microscopes, evidence bags and monitors, Miami sunlight through blinds",
    "BOAT": "the deck of a small white motorboat at night on a dark calm sea under the moon",
    "STORM": "a small white motorboat alone on a huge dark stormy sea, lightning, enormous waves",
}
AMBIENCE = {
    "BULLPEN": "the hum of fluorescent lights, a printer, distant keyboards and a phone ringing far away",
    "CONF": "a quiet office room tone and the hum of the lights", "TH": "a quiet office room tone",
    "BREAK": "a humming refrigerator and a vending machine", "CONFWRAP": "a quiet room at night, plastic sheeting rustling",
    "DINNER": "a quiet tense dining room, cutlery clinking", "FOREST": "wind in the pines, distant birds, a chainsaw far away",
    "APT": "a quiet apartment room tone", "STAIRS": "an echoing stairwell", "LAUNDRY": "washing machines rumbling",
    "TOWER": "a quiet high-tech hum, wind against the glass", "BATTLE": "distant sirens, smoke, crackling fire",
    "FREEZER": "a refrigeration unit humming", "CHURCH": "a silent church, candles", "KILLROOM": "a buzzing lamp, rustling plastic",
    "LAB": "a quiet lab, computer fans", "BOAT": "gentle waves lapping the hull", "STORM": "howling wind, crashing waves, thunder",
}
LOOKS = {
    "o": ("vertical 9:16 frame, photorealistic still from an American mockumentary workplace TV comedy, handheld documentary "
          "look, flat natural fluorescent office light, slightly muted colors, natural skin texture with visible pores, "
          "realistic hair strands, true-to-life proportions, every sign and screen is wordless"),
    "b": ("vertical 9:16 frame, photorealistic still from an American multi-camera TV sitcom, bright even studio lighting, warm "
          "saturated colors, clean sharp picture, natural skin texture, realistic hair, true-to-life proportions, every sign "
          "and screen is wordless"),
    "a": ("vertical 9:16 frame, photorealistic still from a big-budget superhero action comedy movie, dramatic teal and orange "
          "cinematic lighting, shallow depth of field, natural skin texture, realistic hair, true-to-life proportions, every "
          "sign and screen is wordless"),
}
WORLD = {
    "o": dict(name="THE OFFICE", hook=[("WHAT IF DEXTER", (235, 40, 45)), ("WAS IN THE OFFICE?", (255, 255, 255))],
              music="office", dexter="DEXTEROFFICE"),
    "b": dict(name="THE BIG BANG THEORY", hook=[("WHAT IF DEXTER LIVED", (235, 40, 45)), ("ACROSS THE HALL?", (255, 255, 255))],
              music="bumper", dexter="DEXTER"),
    "a": dict(name="AVENGERS", hook=[("WHAT IF DEXTER", (235, 40, 45)), ("JOINED THE AVENGERS?", (255, 255, 255))],
              music="assemble", dexter="DEXTERHERO"),
}
MOMENTS = ["THE CODE", "THE ICE TRUCK KILLER", "THE BAY HARBOR BUTCHER", "SURPRISE", "THE FRIEND", "HELLO, DEXTER MORGAN",
           "HUNGRY MAN", "OH MY GOD", "THE POISONER", "THE LUMBERJACK"]
EXPR = {"shock": "wide-eyed and shocked, mouth slightly open", "yell": "shouting furiously, mouth wide open, leaning forward",
        "dark": "a cold menacing stare with a tiny smile", "hammer": "holding his stone hammer up, laughing boldly",
        "smug": "a smug little smile", "sad": "a sad, deflated face", "happy": "a big happy grin"}
REACT = {"laugh": "laugh", "laugh big": "laugh_big", "laugh small": "laugh_small", "ooh": "ooh", "aww": "aww", "gasp": "gasp"}


def _split_delivery(text):
    m = re.search(r"\{([^}]*)\}\s*$", text)
    return (text[:m.start()].strip(), m.group(1)) if m else (text.strip(), "")


def _tok(spec):
    t, _, e = spec.partition("/")
    return t.strip(), (e.strip() or None)


def episode(eid):
    """Build the module globals of one episode from scripts.py."""
    from whatif import scripts as SC
    w, n = eid[0], int(eid[1:])
    W_ = WORLD[w]
    shots, offscreen, cast_extra, tag_extra, voice_extra = [], [], {}, {}, {}
    k = 0
    scene = None
    singles = {}                         # (scene#, tok, expr) -> still shot id
    starts = []                          # index of each scene's first shot (multi-cam bumpers)

    def sid():
        nonlocal k
        k += 1
        return f"s{k:03d}"

    def single(tok, expr, side):
        key = (scene["n"], tok, expr)
        if key in singles:
            return dict(reuse=singles[key])
        i = sid_peek()
        singles[key] = i
        face = EXPR.get(expr, "a natural, engaged expression")
        return dict(still=f"medium close-up of {tok} alone in {scene['place']}, head and chest in a vertical frame, {face}, "
                          f"looking off to the {side} of the frame toward someone")

    def sid_peek():
        return f"s{k + 1:03d}"

    def line_shot(tok, expr, text, how, kind="say"):
        nonlocal scene
        other = [c for c in scene["cast"] if c != tok] if scene else []
        to = f" to {other[0]}" if other else ""
        how_ = how or "natural, understated"
        lines = [(tok, text, how_)]
        if kind == "th":
            d = dict(still=f"documentary interview medium close-up of {tok} alone sitting in TH, head and chest in a vertical "
                           f"frame, {EXPR.get(expr, 'a natural expression')}, looking just past the lens to the side",
                     place="TH", act=f"{tok} talks to an interviewer just beside the lens, small natural gestures.",
                     th=(NAMES.get(tok.replace('OFFICE', ''), tok.title()) if tok != "DEXTEROFFICE" else "DEXTER MORGAN",
                         TITLES.get(tok.replace("OFFICE", ""), "")))
        elif kind == "close":
            d = dict(still=f"tight close-up of {tok} alone in {scene['place']}, face filling a vertical frame, "
                           f"{EXPR.get(expr, 'an intense expression')}", place=scene["place"],
                     act=f"{tok} delivers the line straight at someone just off-screen, {how_}.")
        elif not scene["used_two"] and len(scene["cast"]) == 2:
            a, b = scene["cast"]
            d = dict(still=f"medium two-shot in {scene['place']}, a vertical frame, {a} standing on the left and {b} standing "
                           f"on the right, both visible from the waist up, facing each other, "
                           f"{tok} {EXPR.get(expr, 'talking')}", place=scene["place"],
                     act=f"{tok} says the line{to}, {how_}; the other one listens and reacts with a small face.")
            scene["used_two"] = True
        else:
            side = "right" if scene["cast"].index(tok) == 0 else "left"
            d = dict(single(tok, expr, side), place=scene["place"], act=f"{tok} says the line{to}, {how_}.")
        d.update(id=sid(), lines=lines)
        return d

    for raw in SC.EPS[eid].strip().splitlines():
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith("@"):
            parts = s[1:].split()
            scene = dict(n=(scene["n"] + 1 if scene else 1), place=parts[0], cast=parts[1:], used_two=len(parts[1:]) < 2)
            if len(parts[1:]) == 1:                                   # a one-person scene opens on that person
                scene["used_two"] = True
            starts.append(len(shots))
            continue
        if s.startswith("["):
            body = s.strip("[]").strip()
            prev = shots[-1]
            if body in REACT:
                prev["laugh"] = REACT[body]
            elif body.startswith("pow "):
                prev["pow"] = (body[4:].strip(), 0.4)
            elif body.startswith("bleep "):
                prev["bleep"] = body[6:].strip().lower()
            else:
                raise ValueError(f"{eid}: unknown cue {s}")
            continue
        if s.startswith("VO ") or s.startswith("INSERT "):
            kind, rest = s.split(" ", 1)
            place, rest = rest.split(" ", 1)
            place = place.lstrip("@")
            if kind == "VO":
                vis, text = rest.split("::", 1)
                still, act = [x.strip() for x in vis.split("=>")]
                text = text.strip()
                shots.append(dict(id=sid(), place=place, still=still + ", vertical frame", act=act,
                                  lines=[("DEXTERVO", text, "calm, intimate, dry")], music="dark"))
                offscreen.append("DEXTERVO")
                scene_music_back = True
            else:
                still, act = [x.strip() for x in rest.split("=>")]
                shots.append(dict(id=sid(), place=place, still=still + ", vertical frame, no people", act=act, sec=3))
            continue
        if s.startswith("LOOK "):
            tok = s[5:].strip()
            shots.append(dict(id=sid(), place=scene["place"] if tok in scene["cast"] else "BULLPEN",
                              still=f"medium close-up of {tok} alone in {scene['place'] if tok in scene['cast'] else 'BULLPEN'}, "
                                    f"head and chest in a vertical frame, looking straight into the lens with a deadpan "
                                    f"expression, eyebrows slightly raised",
                              act=f"{tok} stands still with his eyes wide open, staring straight into the camera lens at the "
                                  f"viewer with a blank deadpan face, and slowly raises his eyebrows once; his eyes stay open "
                                  f"and fixed on the viewer the whole time.", sec=3))
            continue
        head, text = s.split(":", 1)
        text, how = _split_delivery(text)
        head = head.strip()
        if head.startswith("TH "):
            tok, expr = _tok(head[3:])
            shots.append(line_shot(tok, expr, text, how, "th"))
        elif head.startswith("CLOSE "):
            tok, expr = _tok(head[6:])
            shots.append(line_shot(tok, expr, text, how, "close"))
        elif head.startswith("OS "):
            tok = head[3:].strip()
            os_tok = tok + "OS"
            tag_extra[os_tok] = f"{TAG[tok].split(',')[0]}'s voice from off-screen"
            voice_extra[os_tok] = VOICE[tok]
            offscreen.append(os_tok)
            listener = scene["cast"][0]
            d = dict(single(listener, None, "right"), place=scene["place"],
                     act=f"{listener}, alone in the frame, hears a voice from off-screen and slowly reacts, saying nothing.",
                     lines=[(os_tok, text, how or "natural")])
            d["id"] = sid()
            shots.append(d)
        else:
            tok, expr = _tok(head)
            shots.append(line_shot(tok, expr, text, how))
    # music: world bed from the start, back to it after each Dexter VO; bumpers on multi-cam scene changes
    first = shots[0]
    first["music"] = W_["music"]
    first["hook"] = W_["hook"]
    for i in range(1, len(shots)):
        if shots[i - 1].get("music") == "dark" and not shots[i].get("music"):
            shots[i]["music"] = W_["music"] if w != "b" else "silence"
    if w == "b":                                                   # slap-bass bumper on every scene change
        for i in starts:
            if 0 < i < len(shots) and shots[i].get("music") in (None, "silence"):
                shots[i]["music"] = "bumper"
    # sitcom pacing for the clip lengths (the cut trims to the words anyway)
    for s in shots:
        if s.get("lines") and not s.get("sec"):
            words = sum(len(t.split()) for _, t, _ in s["lines"])
            s["sec"] = int(max(3, min(7, -(-(1.3 + words / 2.5) // 1))))
    last = shots[-1]
    last.setdefault("fx", [])
    nxt = f"NEXT: EP {n + 1:02d} - {MOMENTS[n]}" if n < 10 else {"o": "NEXT: DEXTER x THE BIG BANG THEORY",
                                                                   "b": "NEXT: DEXTER x AVENGERS", "a": "THAT'S A WRAP."}[w]
    cast = dict(CAST)
    return dict(
        ENGINE="ltx", TITLE=SERIES, EP=f"{W_['name']} - EP {n:02d} - {MOMENTS[n - 1]}",
        NEXT="DEXTER: WHAT IF?", NEXT_SUB=nxt,
        YT_TITLE=f"What If DEXTER Was in {W_['name'].title()}? Ep {n}: {MOMENTS[n - 1].title()}",
        FRAME=FRAME, ASPECT=ASPECT, STILL_SIZE=STILL_SIZE, IMG_STRENGTH=IMG_STRENGTH, IMG_COMPRESSION=IMG_COMPRESSION,
        REALISM=REALISM, END_CARD=END_CARD, AUTOTRIM=AUTOTRIM, LAUGHS=LAUGHS, OFFSCREEN=tuple(sorted(set(offscreen))),
        REFS=REFS, IDENTITY=IDENTITY, CAST=cast, TAG=dict(TAG, **tag_extra), VOICE=dict(VOICE, **voice_extra),
        PLACES=PLACES, AMBIENCE=AMBIENCE, LOOK=LOOKS[w], NEG_STILL="", SHOTS=shots, PROMPT_NAME=PROMPT_NAME,
        RAW_ROOT=RAW_ROOT,
    )


# face references: the cast sheet (whatif.cast), one portrait per identity
REFS = {}
_CAST_IDS = ["DEXTER", "DEXTERLUMBER", "DEB", "DOAKES", "TRINITY", "MIGUEL", "HANNAH", "BRIAN", "MITCH", "DWAYNE", "TIM",
             "ANGIE", "SHELDRICK", "LENNY", "PENNIE", "HOWIE", "STORK", "CAPTAIN", "THORVALD", "BIGGREEN", "FURRY"]
for _i, _t in enumerate(_CAST_IDS):
    REFS[_t] = f"whatif.cast:c{_i + 1:03d}"
