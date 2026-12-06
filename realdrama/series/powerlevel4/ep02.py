"""POWER LEVEL: 4 - Episode 2 "The Dragon Wants a Prenup" (LTX-2.5 native audio + lip-sync, ~10 min).

Written after the ep01 review (2026-11-22). Rules this episode follows:
  * DRAMA FIRST, jokes inside it: every scene has a real feeling under the gag (Kai's empty wedding, Jade's 50-year
    wait, Bradley's fall, Hiro's choice). Low-budget-drama toolkit: rain, close-ups, silence, name-card freezes,
    crash zooms, a sepia flashback, a slap stopped mid-air, a cliffhanger.
  * REALISM: no big physical action inside one clip (wind-up -> cut -> reaction/aftermath instead), quiet acting,
    eyelines off-camera, the camera holds still (digital push-ins/crash zooms are added in the cut, so no face redraw),
    clips 3-8 s, signs and screens are wordless shapes (all real text is drawn in post).
  * LOOK: 2.22:1 scope frame (1280x576 clips, letterboxed in the cut), varied angles (wides, OTS, profiles, inserts).

Shot keys as in ep01_full, plus (engine/fx.py): fx push | crash (+crash_at) | flashback | shake | title | end,
freeze=(NAME, role) name card hold, lower3=(TAG, headline) TV banner, trim=(head, tail).
"""

ENGINE = "ltx"
TITLE = "POWER LEVEL: 4"
EP = "Episode 2 - The Dragon Wants a Prenup"
NEXT = "NEXT EPISODE"
NEXT_SUB = "Episode 3 - The Second Wish"
YT_TITLE = ("【AI Drama】I Was Left Alone at My Own Wedding — Then a Dragon Walked In and Said She'd Waited 50 Years "
            "for My Grandfather")

ASPECT = (1280, 576)          # 2.22:1 clips (fit ~8.5 s in 12 GB at this size)
STILL_SIZE = (1408, 640)
LETTERBOX = 1280 / 576
IMG_STRENGTH = 1.0            # first frame fully locked (0.7 let faces drift in ep01)
IMG_COMPRESSION = 18          # pinned: the approved takes were made with it (new episodes default to 10)
REALISM = 1                  # approved takes keep their exact prompts; the 7 reworked shots use realism=2 (no "tripod")
OFFSCREEN = ("JADEVO",)
# face pass (build.py faces): one reference face per person, ep01's stills for the returning cast so episodes match
REFS = {"KAI": "powerlevel4.ep01_full:s006", "CHLOE": "powerlevel4.ep01_full:s021",
        "BRADLEY": "powerlevel4.ep01_full:s024", "PHAM": "powerlevel4.ep01_full:s014",
        "DORIS": "powerlevel4.ep01_full:s003", "JADE": "s014", "OLDHIRO": "s108", "LAWYER": "s060"}
IDENTITY = {"KAITUX": "KAI", "HIRO": "KAI", "DORISHAT": "DORIS", "BRADROBE": "BRADLEY", "BRADCOOK": "BRADLEY",
            "JADE74": "JADE", "JADEBRIDE": "JADE"}

_KAI = ("a handsome 28-year-old Japanese-American man with an angular face, thick dark eyebrows, a small white scar "
        "through his left eyebrow, light stubble, tired dark brown eyes, thick spiky jet-black hair swept up in sharp "
        "dramatic spikes, lean athletic build")
_JADE = ("a striking ageless East Asian woman who looks about 35, very long straight silver-white hair, pale jade-green "
         "eyes, high cheekbones, a calm regal face")
_BRAD = ("a 40-year-old white British man with slicked-back dark brown hair with a sharp widow's peak, square jaw, "
         "a cracked gold earpiece holding one small green glass lens over his left eye only")
_DORIS = "a sharp-eyed 75-year-old Black American woman with short silver curls and big round red glasses"

CAST = {
    "KAI": _KAI + ", wearing a red short-sleeve polo shirt with a blank white name badge and a dark red apron",
    "KAITUX": _KAI + ", wearing a slightly too big rented black tuxedo with a loosened black bow tie",
    "HIRO": ("a handsome 28-year-old Japanese-American man in 1974 with an angular face, thick dark eyebrows, light stubble, "
             "warm dark brown eyes, thick spiky jet-black hair swept up in sharp spikes, wearing a white short-sleeve "
             "cook's shirt and a white apron"),
    "OLDHIRO": ("a 78-year-old Japanese-American man with a lined angular face, thick white eyebrows, warm dark brown eyes, "
                "thick spiky snow-white hair swept up in spikes, wearing an old brown raincoat over a white cook's shirt"),
    "JADE": _JADE + ", wearing a long dark emerald-green velvet coat with a high collar and a small jade pendant on a thin gold chain",
    "JADE74": _JADE + ", her long silver-white hair loose, wearing a 1970s emerald-green silk dress",
    "JADEBRIDE": _JADE + ", wearing a simple 1970s white lace wedding dress and a short veil",
    "DORIS": _DORIS + ", wearing a lilac cardigan and a pearl necklace",
    "DORISHAT": _DORIS + ", wearing a lilac church hat with a small veil, a lilac dress suit and a pearl necklace",
    "DORIS74": ("a sharp-eyed 25-year-old Black American woman in 1974 with a big round afro and red cat-eye glasses, "
                "wearing a pink waitress uniform with a white apron"),
    "PHAM": ("a 68-year-old bald Vietnamese man with a long thin white beard and round dark sunglasses, wearing a red "
             "short-sleeve manager shirt and a dark red apron"),
    "PHAM74": ("a skinny 18-year-old Vietnamese busboy in 1974 with a bowl haircut and round dark sunglasses, wearing a "
               "white busboy jacket"),
    "BRADLEY": _BRAD + ", clean-shaven, wearing a wrinkled navy three-piece suit with a loosened red tie",
    "BRADROBE": _BRAD + ", unshaven, wearing a white silk bathrobe over striped pyjamas",
    "BRADCOOK": _BRAD + ", wearing a red short-sleeve polo shirt with a blank white name badge and a dark red apron",
    "CHLOE": ("a glamorous 26-year-old white American woman with long wavy honey-blonde hair, blue eyes, red lipstick, "
              "wearing a white faux-fur coat over a short black dress, diamond drop earrings, big dark sunglasses pushed up "
              "on her head"),
    "LAWYER": ("a slick 55-year-old white lawyer with grey hair combed back and rimless glasses, wearing a grey pinstripe "
               "suit and carrying a black leather briefcase"),
    "MOVERS": "two burly moving men in grey overalls",
}
TAG = {
    "KAI": "Kai, the young cook with spiky black hair and a red polo shirt",
    "KAITUX": "Kai, the young man with spiky black hair in a black tuxedo",
    "HIRO": "Hiro, the young 1970s cook with spiky black hair in a white cook's shirt",
    "OLDHIRO": "the old man with spiky white hair in a brown raincoat",
    "JADE": "Jade, the silver-haired woman in the emerald coat",
    "JADE74": "Jade, the silver-haired woman in the emerald dress",
    "JADEBRIDE": "the silver-haired woman in the white wedding dress",
    "JADEVO": "Jade's voice-over",
    "DORIS": "Doris, the old woman with silver curls and red glasses",
    "DORISHAT": "Doris, the old woman in the lilac church hat",
    "DORIS74": "the young waitress with an afro and cat-eye glasses",
    "PHAM": "Mr. Pham, the old bald manager with a white beard and round sunglasses",
    "PHAM74": "the skinny teenage busboy in round sunglasses",
    "BRADLEY": "Bradley, the British man in the wrinkled navy suit with a gold eyepiece",
    "BRADROBE": "Bradley, the unshaven British man in a white bathrobe",
    "BRADCOOK": "Bradley, the British man in a red polo shirt and apron with a gold eyepiece",
    "CHLOE": "Chloe, the blonde woman in the white fur coat",
    "LAWYER": "the grey-haired lawyer in the pinstripe suit",
    "MOVERS": "the two moving men",
}
_V = {
    "KAI": "a warm, slightly husky young American man's voice",
    "HIRO": "a warm, slightly husky young American man's voice",
    "JADE": "a low, calm, resonant woman's voice with an ancient, faintly echoing warmth",
    "DORIS": "a raspy, sassy old Southern American woman's voice",
    "DORIS74": "a sassy young Southern American woman's voice",
    "PHAM": "a slow, gravelly old man's voice with a light Vietnamese accent",
    "BRADLEY": "a smooth, posh, upper-class British man's voice",
    "CHLOE": "a bright, sharp young American woman's voice with a bored drawl",
    "LAWYER": "a fast, nasal, smug middle-aged man's voice",
}
VOICE = dict(_V, KAITUX=_V["KAI"], JADE74=_V["JADE"], JADEBRIDE=_V["JADE"], JADEVO=_V["JADE"] + ", narrating softly",
             DORISHAT=_V["DORIS"], BRADROBE=_V["BRADLEY"], BRADCOOK=_V["BRADLEY"])

PLACES = {
    "HALL": ("a cheap rented wedding reception hall at night: rows of empty white folding chairs, white paper streamers, a "
             "long head table with a white tablecloth and candles, a three-tier white wedding cake, tall rain-streaked "
             "windows, half the fluorescent ceiling lights switched off, cold blue light with warm candle glow"),
    "DINER": ("inside a small retro American burger restaurant, red and white checker floor tiles, red vinyl booths, "
              "backlit menu boards showing only burger photos, a steel kitchen counter and fryers behind, big front "
              "windows with clear plastic sheeting taped over one cracked pane, the window neon signs are plain glowing "
              "outlines of a burger and a coffee cup"),
    "KITCHEN": ("the cramped steel kitchen of a small burger restaurant, flat-top grill, deep fryers, a hanging ticket rail, "
                "fluorescent light, steam"),
    "BACKROOM": ("a cramped staff back room of a burger restaurant, dented grey metal lockers, a mop bucket, a single bare "
                 "bulb, rain sounds through the wall"),
    "STREET": ("a rainy city street at night, wet asphalt reflecting neon, a small corner burger restaurant with a striped "
               "awning and a red neon sign shaped like a plain burger outline"),
    "DINER74": ("the same small burger restaurant in 1974: warm yellow tungsten light, wood-panelled walls, chrome stools "
                "along a long counter, a glowing jukebox in the corner, rain on the big window, 1970s details"),
    "STREET74": ("a rainy city street at night in 1974, boxy 1970s cars parked at the curb, warm orange sodium streetlights, "
                 "wet asphalt, a small corner burger restaurant with a striped awning"),
    "MANSION": ("the grand marble foyer of a mansion, a sweeping double staircase, pale empty rectangles on the walls where "
                "paintings used to hang, cardboard moving boxes, cold grey morning light through tall windows"),
}
AMBIENCE = {
    "HALL": "rain on tall windows, the buzz of a fluorescent tube, a big empty room's echo",
    "DINER": "the low hum of the refrigerators and the faint sizzle of the grill, rain outside",
    "KITCHEN": "the hiss of the grill, bubbling fryer oil and the buzz of fluorescent lights",
    "BACKROOM": "a buzzing bulb and muffled rain through the wall",
    "STREET": "heavy rain splashing on asphalt and dripping from the awning, distant traffic",
    "DINER74": "rain on the window, a soft old jukebox playing far away, the clink of plates",
    "STREET74": "heavy rain on asphalt, an old car passing slowly",
    "MANSION": "a huge echoing marble room, footsteps, cardboard boxes scraping",
}
LOOK = ("35mm anamorphic motion picture film still from a prestige streaming drama series, 2.39 widescreen composition, "
        "photorealistic live action, shot on ARRI Alexa 35 with Cooke anamorphic lenses, shallow depth of field, practical "
        "light sources, soft film halation, natural skin texture with visible pores and small imperfections, realistic hair "
        "strands, true-to-life proportions, subtle film grain, moody cinematic color grade, every sign and screen is "
        "wordless")
NEG_STILL = ""

L = lambda who, text, how="": (who, text, how)

SHOTS = [
    # ================================================================ 1. SATURDAY (the empty wedding)
    dict(id="s001", card="SATURDAY", dur=2.4),
    dict(id="s002", place="HALL", sec=7, music="rain", fx=["push"],
         still="very wide shot of HALL from the very back of the room: rows of fifty empty white chairs fill most of the "
               "frame, and at the far end of the room, tiny in the distance, a lone man with spiky black hair in a black "
               "tuxedo sits by himself at the head table next to the wedding cake, candles flickering, he is very small",
         act="Nothing moves except the candle flames and the rain running down the windows; far away KAITUX sits perfectly "
             "still at the head table.",
         sound="rain on the windows, a buzzing fluorescent tube"),
    dict(id="s003", place="HALL", sec=5,
         still="extreme close-up insert of the top tier of a white wedding cake in HALL, the little plastic bride figurine has "
               "fallen over on its side next to the standing groom figurine, candlelight, shallow focus, no people",
         act="A man's hand in a black tuxedo sleeve gently sets the little bride figurine upright; after a moment it slowly "
             "tips over again.",
         sound="a tiny plastic click"),
    dict(id="s004", place="HALL", sec=6, fx=["push"],
         still="close-up of KAITUX at the head table in HALL eating wedding cake straight from the cake with a plastic fork, "
               "eyes red and wet, numb expression, looking down, candlelight on his face",
         act="KAITUX takes another small bite of cake, chews slowly, swallows, and stares at nothing. A tear runs down.",
         sound="a plastic fork on a paper plate"),
    dict(id="s005", place="HALL", sec=5,
         still="medium shot of DORISHAT standing in the open double doorway of HALL holding a small wrapped wedding gift, "
               "rain behind her, looking across the room toward the head table with a soft sad smile",
         act="DORISHAT stands in the doorway, shakes the rain off her gift and walks in slowly.",
         lines=[L("DORISHAT", "I RSVP'd, honey. I don't waste a hat.", "warm, dry")]),
    dict(id="s006", place="HALL",
         still="medium close-up of KAITUX at the head table in HALL looking up toward the doorway off-screen right, tired "
               "half-smile, eyes wet",
         act="KAITUX looks up toward the doorway and gives a tired half-smile.",
         lines=[L("KAITUX", "She's not coming, Doris.", "quiet")]),
    dict(id="s007", place="HALL",
         still="two-shot in HALL: DORISHAT sitting down next to KAITUX at the head table, picking up a plastic fork, the cake "
               "between them, candlelight",
         act="DORISHAT sits down next to KAITUX, picks up a fork and takes a bite of the cake.",
         lines=[L("DORISHAT", "I know. I came for the cake. And for you.", "gentle")]),
    dict(id="s008", place="HALL", sec=5, reuse="s007", fx=["push"],
         act="They eat cake side by side in silence. DORISHAT pats KAITUX's hand twice without looking at him.",
         sound="rain, a fork on a plate"),
    dict(id="s009", place="HALL", reuse="s006",
         act="KAITUX looks down at his plate and asks it quietly.",
         lines=[L("KAITUX", "Am I just... a four, Doris?", "barely audible")]),
    dict(id="s010", place="HALL",
         still="close-up of DORISHAT at the head table in HALL, looking off-screen left at Kai with fierce love, candlelight "
               "reflecting in her red glasses",
         act="DORISHAT turns to him and says it firmly, almost smiling.",
         lines=[L("DORISHAT", "Baby, you're a four that made a dragon say 'easy'.", "firm, loving")]),
    dict(id="s011", place="HALL", sec=5, music="mystery",
         still="wide shot of the double doors of HALL thrown wide open, wind and rain blowing in, white paper streamers "
               "whipping, in the doorway the dark silhouette of a tall woman with very long silver-white hair, lightning "
               "outside behind her",
         act="The wind blows the streamers wild, lightning flashes behind the tall silhouette in the doorway; she does not move.",
         sound="the doors banging against the walls, a gust of wind, a thunderclap"),
    dict(id="s012", place="HALL", sec=7,
         still="medium wide shot down the aisle of HALL between the rows of empty white chairs: JADE walking slowly toward the "
               "camera, rain dripping from her coat, the candles on the side tables flickering",
         act="JADE walks slowly down the aisle with total calm; as she passes, each candle flame bends toward her.",
         sound="slow heels on the wooden floor, the wind dying away"),
    dict(id="s013", place="HALL",
         still="medium shot of KAITUX standing up behind the head table in HALL, confused, napkin still in his hand, looking "
               "off-screen left",
         act="KAITUX stands up slowly, napkin in hand, confused and polite.",
         lines=[L("KAITUX", "Sorry... the wedding's cancelled.", "polite, confused")]),
    dict(id="s014", place="HALL", freeze=("JADE", "The dragon. In a coat."),
         still="close-up of JADE in HALL, rain on her silver-white hair, looking off-screen right at Kai with deep unreadable "
               "pale jade-green eyes, candlelight",
         act="JADE looks at him for a long moment, then speaks very softly.",
         lines=[L("JADE", "No. It is only fifty years late.", "soft, ancient, certain")]),
    dict(id="s015", place="HALL", fx=["crash"], crash_at=0.2,
         still="close-up of DORISHAT at the head table in HALL frozen with a forkful of cake halfway to her mouth, staring "
               "off-screen at the woman, recognition and alarm",
         act="DORISHAT slowly lowers her fork and stares.",
         lines=[L("DORISHAT", "Oh, Lord. Not her again.", "low, alarmed")]),
    dict(id="s016", place="HALL", reuse="s013",
         act="KAITUX looks from Doris to the stranger and back.",
         lines=[L("KAITUX", "Fifty years?", "confused")]),
    dict(id="s017", realism=2, place="HALL", reuse="s014", fx=["push"],
         act="JADE stays where she is, alone in the frame, and studies him quietly; her eyes soften as she remembers.",
         lines=[L("JADE", "You have his face. Hiro's face.", "quiet, pained")]),
    dict(id="s018", place="HALL", fx=["crash"], crash_at=0.15, music="sting",
         still="close-up of KAITUX in HALL, eyes wide, the blood draining from his face, candlelight, looking off-screen left",
         act="KAITUX goes completely still.",
         lines=[L("KAITUX", "...My grandfather?", "a whisper")]),
    dict(id="s019", realism=2, place="STREET", sec=7, fx=["title"], music="rain",
         still="wide exterior shot of a rain-soaked small wedding hall at night, warm light in its tall windows, a single "
               "streetlight, the street empty, heavy rain",
         act="Rain pours down on the small hall; inside, the warm windows flicker.",
         sound="heavy rain, distant thunder"),

    # ================================================================ 2. 1974 (flashback, Jade narrates)
    dict(id="s020", card="1974", dur=2.0),
    dict(id="s021", place="DINER74", sec=7, fx=["flashback"], music="flash",
         still="wide shot of DINER74: behind the counter HIRO wipes a glass and smiles, across the counter JADE74 sits on a "
               "chrome stool with her back half to the camera, rain on the window, warm yellow light",
         act="HIRO wipes the glass and glances shyly at the woman at the counter; she watches the rain.",
         lines=[L("JADEVO", "The last time the pearls were gathered, a young cook summoned me.", "softly, remembering")]),
    dict(id="s022", place="DINER74", sec=7, fx=["flashback"],
         still="medium close-up of HIRO behind the counter in DINER74 sliding a plate of french fries across the counter "
               "toward the woman off-screen left, a warm shy smile",
         act="HIRO slides the plate of fries across the counter with a shy smile and looks away, embarrassed.",
         lines=[L("JADEVO", "He did not ask for gold. He asked me if I was hungry.", "softly")]),
    dict(id="s023", place="DINER74", sec=7, fx=["flashback"],
         still="close-up of JADE74 at the counter in DINER74 holding a single french fry, laughing softly for the first time, "
               "warm yellow light on her face",
         act="JADE74 looks at the fry, then laughs softly, surprised at herself, and eats it.",
         lines=[L("JADEVO", "No one had asked me that in three thousand years.", "softly, smiling")]),
    dict(id="s024", place="DINER74", sec=6, fx=["flashback"],
         still="medium shot in DINER74: DORIS74 leaning on the counter with her arms crossed next to HIRO, rolling her eyes, "
               "and PHAM74 carrying a tub of dirty plates behind them, grinning",
         act="DORIS74 leans toward HIRO and teases him; HIRO grins and doesn't look away from the counter.",
         lines=[L("DORIS74", "Hiro, she's been here four hours.", "teasing"), L("HIRO", "Five.", "smiling")]),
    dict(id="s025", place="STREET74", sec=7, fx=["flashback"],
         still="medium wide shot of HIRO and JADE74 walking slowly under one black umbrella on STREET74 in the rain, his hand "
               "holding hers, warm streetlight, seen from behind and slightly to the side",
         act="They walk slowly under the umbrella; HIRO squeezes her hand and she rests her head on his shoulder.",
         lines=[L("JADEVO", "By law, the one who summons me is promised to me. He said yes. Smiling.", "softly")]),
    dict(id="s026", place="STREET74", sec=6, fx=["flashback"], music="sad",
         still="medium close-up of HIRO alone on STREET74 at night in the rain holding a small glowing orange crystal orb "
               "with a red star inside in his palm, looking back over his shoulder, tears and rain on his face",
         act="HIRO looks back over his shoulder one last time, closes his hand around the glowing orb, and turns away.",
         lines=[L("JADEVO", "The night before our wedding, he took the seventh pearl... and ran.", "softly, steady")]),
    dict(id="s027", place="DINER74", sec=8, fx=["flashback", "push"],
         still="wide shot of the empty DINER74 at dawn: JADEBRIDE sits alone on a chrome stool at the counter, her back "
               "straight, a cold untouched plate of fries in front of her, grey dawn light at the window",
         act="JADEBRIDE sits perfectly still; outside the window the sky slowly turns grey with dawn.",
         lines=[L("JADEVO", "I waited. Fifty years is not long for a dragon. It is very long for a heart.", "softly, breaking")]),

    # ================================================================ 3. THE PRENUP
    dict(id="s028", place="HALL", fx=["push"],
         still="close-up of KAITUX in HALL, stunned, eyes wet, looking off-screen left at the woman, candlelight",
         act="KAITUX breathes out slowly, shaking his head.",
         lines=[L("KAITUX", "He never told us. He said he was just a cook.", "stunned, quiet")]),
    dict(id="s029", place="HALL", reuse="s014",
         act="JADE's face softens for a moment.",
         lines=[L("JADE", "He was a terrible cook.", "dry, fond")]),
    dict(id="s030", place="HALL", reuse="s010",
         act="DORISHAT nods slowly with her eyes closed.",
         lines=[L("DORISHAT", "He was. I ate his meatloaf for six years.", "deadpan")]),
    dict(id="s031", place="HALL", reuse="s018", fx=["crash"], crash_at=0.1,
         act="KAITUX turns sharply toward Doris.",
         lines=[L("KAITUX", "You KNEW him?", "shocked")]),
    dict(id="s032", place="HALL", reuse="s010",
         act="DORISHAT shrugs and takes another bite of cake.",
         lines=[L("DORISHAT", "Honey, I've been eating at that diner since Nixon.", "matter-of-fact")]),
    dict(id="s033", realism=2, place="HALL", sec=5,
         still="extreme close-up insert of a woman's elegant hand unrolling a long ancient silk scroll across a white "
               "tablecloth in HALL, gold wax seals and faded ornate red patterns, candlelight, no faces",
         act="The hand rests on the open scroll and slowly smooths it flat against the tablecloth; the scroll stays open; "
             "fine dust drifts in the candlelight.",
         sound="old silk unrolling, a soft wax seal crack"),
    dict(id="s034", place="HALL",
         still="medium shot of JADE standing at the head table in HALL, one hand resting on an unrolled ancient scroll, "
               "looking off-screen right at Kai, formal and serious",
         act="JADE keeps her hand on the scroll and speaks formally.",
         lines=[L("JADE", "The pearls were gathered again. By his blood. The contract stands.", "formal")]),
    dict(id="s035", place="HALL", reuse="s013",
         act="KAITUX stares at the scroll.",
         lines=[L("KAITUX", "...Contract?", "small voice")]),
    dict(id="s036", place="HALL", reuse="s034", fx=["crash"], crash_at=1.4,
         act="JADE answers with complete seriousness.",
         lines=[L("JADE", "A prenuptial agreement. I have been burned before.", "dead serious")]),
    dict(id="s037", place="HALL",
         still="close-up of DORISHAT at the head table in HALL holding the edge of the ancient scroll close to her face, "
               "peering through her red glasses, reading intently",
         act="DORISHAT pulls the scroll closer and reads aloud.",
         lines=[L("DORISHAT", "Clause one. The groom gives up his mortal life.", "reading")]),
    dict(id="s038", place="HALL", reuse="s018", fx=["crash"], crash_at=0.1,
         act="KAITUX nearly chokes.",
         lines=[L("KAITUX", "My WHAT?", "choking")]),
    dict(id="s039", place="HALL", reuse="s037",
         act="DORISHAT keeps reading, unbothered.",
         lines=[L("DORISHAT", "Clause two, no other women. Clause three, no microwaving fish.", "reading")]),
    dict(id="s040", place="HALL", reuse="s034",
         act="JADE nods once, gravely.",
         lines=[L("JADE", "Clause three is not negotiable.", "grave")]),

    # ================================================================ 4. BRADLEY FALLS
    dict(id="s041", place="MANSION", sec=6, music="sting", freeze=("BRADLEY ASHWORTH-VANCE", "Former billionaire. Power level 4. Forever."),
         still="wide shot of MANSION: MOVERS carry a huge gold-framed painting toward the front door while BRADROBE hurries "
               "after them barefoot on the marble",
         act="MOVERS carry the big painting toward the door; BRADROBE follows them, pointing and pleading.",
         lines=[L("BRADROBE", "That's a Rembrandt! ...It's a print. But it's MY print!", "desperate")],
         sound="echoing footsteps on marble"),
    dict(id="s042", place="MANSION",
         still="medium close-up of BRADROBE in MANSION holding a smartphone to his ear, pacing, unshaven, panicked, cold "
               "morning light",
         act="BRADROBE presses the phone to his ear and listens, getting paler.",
         lines=[L("BRADROBE", "Ninety percent? Overnight? Why?", "panicked")]),
    dict(id="s043", place="MANSION", reuse="s042", fx=["crash"], crash_at=1.8,
         act="BRADROBE stops pacing and repeats it in disbelief.",
         lines=[L("BRADROBE", "...Because investors can smell a four.", "hollow")]),
    dict(id="s044", place="MANSION", sec=7, fx=["push"], music="sad",
         still="wide shot of BRADROBE sitting alone on the bottom step of the grand staircase in the empty MANSION, holding his "
               "cracked gold eyepiece in both hands, pale rectangles on the walls, grey light",
         act="BRADROBE sits alone on the stairs turning the cracked eyepiece over in his hands. He does not cry. Almost.",
         sound="a big empty echoing room, a distant door closing"),

    # ================================================================ 5. THE JOB INTERVIEW
    dict(id="s045", place="DINER", sec=5, music="silence",
         still="wide shot of DINER on a grey rainy morning: plastic sheeting over a cracked window, chairs stacked on tables, "
               "PHAM up on a stepladder replacing a ceiling light, nobody else",
         act="PHAM screws a bulb into the ceiling light from the top of the stepladder; rain taps on the plastic sheeting.",
         sound="rain on plastic, a bulb squeaking into its socket"),
    dict(id="s046", place="DINER", sec=5,
         still="medium shot of BRADLEY standing just inside the glass front door of DINER holding a thin folder, wrinkled suit, "
               "rain on his shoulders, swallowing his pride, looking up off-screen left",
         act="BRADLEY steps in, the door closing behind him, and grips the folder with both hands.",
         sound="a little bell above the door, rain"),
    dict(id="s047", place="DINER",
         still="low angle medium shot of PHAM on top of a stepladder in DINER looking down off-screen right over his round dark "
               "sunglasses, unimpressed",
         act="PHAM looks down at the visitor over his sunglasses.",
         lines=[L("PHAM", "We're closed. Dragon damage.", "flat")]),
    dict(id="s048", place="DINER", reuse="s046",
         act="BRADLEY lifts the folder slightly and forces the words out.",
         lines=[L("BRADLEY", "I'm here about the job.", "forced, quiet")]),
    dict(id="s049", place="DINER", reuse="s047", fx=["crash"], crash_at=0.1,
         act="PHAM slowly lowers his sunglasses a little further.",
         lines=[L("PHAM", "You have experience?", "slow")]),
    dict(id="s050", place="DINER", reuse="s046",
         act="BRADLEY straightens his back.",
         lines=[L("BRADLEY", "I owned eleven restaurants.", "proud, then unsure")]),
    dict(id="s051", place="DINER", reuse="s047",
         act="PHAM doesn't blink.",
         lines=[L("PHAM", "Can you clean a fryer?", "flat")]),
    dict(id="s052", place="DINER", sec=6,
         still="close-up of BRADLEY in DINER, jaw tight, eyes down, a long humiliated pause, rain-light on his face",
         act="BRADLEY's jaw works; he looks down; a long pause; then he answers.",
         lines=[L("BRADLEY", "...I can learn.", "quiet, swallowing pride")]),
    dict(id="s053", place="DINER", sec=4,
         still="insert shot in DINER: a folded dark red apron in mid-air tossed toward a man in a navy suit whose hands are "
               "coming up to catch it, checker floor behind, faces out of frame",
         act="The apron lands against his chest and his hands clumsily catch it.",
         sound="cloth flapping"),
    dict(id="s054", place="DINER", sec=5, music="tension",
         still="over-the-shoulder shot in DINER from behind BRADLEY: across the room KAI stands in the kitchen doorway in his "
               "red polo and apron, holding a spatula, staring at him",
         act="KAI stands in the kitchen doorway and stares; neither man moves.",
         sound="the fryer bubbling, a clock ticking"),
    dict(id="s055", place="DINER", reuse="s047",
         act="PHAM climbs down one step of the ladder and nods toward the kitchen.",
         lines=[L("PHAM", "Kai. Meet your new fry cook.", "dry")]),
    dict(id="s056", place="DINER",
         still="medium close-up of KAI in the kitchen doorway of DINER, a slow small smile forming, looking off-screen left",
         act="A slow, small smile spreads across KAI's face.",
         lines=[L("KAI", "Welcome to Burger Planet, Bradley.", "calm, a little pleased")]),
    dict(id="s057", place="DINER", reuse="s052",
         act="BRADLEY clutches the apron and answers through his teeth.",
         lines=[L("BRADLEY", "Thank you... chef.", "through gritted teeth")]),

    # ================================================================ 6. CHLOE WANTS THE RING
    dict(id="s058", place="STREET", sec=5,
         still="a glossy white sports car pulled up at the curb outside the corner burger restaurant on STREET in the rain, "
               "CHLOE stepping out of the passenger side, LAWYER getting out of the other side with his briefcase",
         act="CHLOE steps out and lowers her sunglasses; LAWYER shuts his door and follows her.",
         sound="car doors closing, rain"),
    dict(id="s059", place="DINER", freeze=("CHLOE", "Ex-fiancee. Read the news."),
         still="medium shot of CHLOE striding into DINER with LAWYER behind her, chin up, looking off-screen right",
         act="CHLOE stops in the middle of the restaurant and plants her hands on her hips.",
         lines=[L("CHLOE", "Kai. We need to talk about MY ring.", "cold")]),
    dict(id="s060", place="DINER", freeze=("MARTIN GREAVES, ESQ.", "Bills by the second."),
         still="medium close-up of LAWYER in DINER holding his briefcase in front of him, adjusting his rimless glasses, smug",
         act="LAWYER adjusts his glasses and speaks quickly.",
         lines=[L("LAWYER", "My client maintains the ring was a gift. A gift is a gift.", "fast, smug")]),
    dict(id="s061", place="DINER", reuse="s056",
         act="KAI's smile is gone; he answers flatly.",
         lines=[L("KAI", "She threw it at my face.", "flat")]),
    dict(id="s062", place="DINER", reuse="s060",
         act="LAWYER raises one finger.",
         lines=[L("LAWYER", "Which legally constitutes... a delivery.", "smug")]),
    dict(id="s063", realism=2, place="DINER", sec=6, music="mystery",
         still="wide shot of the front door of DINER swinging open, cold mist rolling in across the checker floor, JADE "
               "stepping inside, the ceiling lights dimming",
         act="JADE stands just inside the doorway, perfectly still, the only person in the room; the ceiling lights dim "
             "and flicker and cold mist rolls slowly across the floor around her feet.",
         sound="a deep hum, the lights buzzing and flickering"),
    dict(id="s064", place="DINER",
         still="close-up of CHLOE in DINER looking the newcomer up and down with contempt, her breath faintly visible in "
               "the cold air",
         act="CHLOE looks her up and down slowly.",
         lines=[L("CHLOE", "And who are you?", "contemptuous")]),
    dict(id="s065", place="DINER",
         still="close-up of JADE in DINER, perfectly calm, looking off-screen left at the blonde woman, faint mist around her",
         act="JADE answers without any expression at all.",
         lines=[L("JADE", "His fiancee.", "calm")]),
    dict(id="s066", place="DINER", reuse="s064", fx=["crash"], crash_at=0.1,
         act="CHLOE's jaw drops.",
         lines=[L("CHLOE", "Since WHEN?", "shrill")]),
    dict(id="s067", place="DINER", reuse="s065",
         act="JADE tilts her head very slightly.",
         lines=[L("JADE", "Since 1974.", "calm")]),
    dict(id="s068", realism=2, place="DINER", reuse="s064",
         act="CHLOE, alone in the frame, snaps her head to look off to the right, outraged.",
         lines=[L("CHLOE", "You're cheating on me with a SENIOR?", "outraged")]),
    dict(id="s069", place="DINER",
         still="DORIS in her red booth in DINER with a coffee cup, looking up off-screen right over her red glasses, offended",
         act="DORIS sets down her coffee without looking away.",
         lines=[L("DORIS", "Watch it.", "warning")]),
    dict(id="s070", place="DINER", sec=8, fx=["push"],
         still="tight two-shot in profile in DINER: JADE on the right standing very close to CHLOE on the left, face to face, "
               "JADE's pale eyes catching a faint amber glow",
         act="JADE leans in close; a faint amber light rises in her eyes; CHLOE freezes.",
         lines=[L("JADE", "Little girl. You threw away a pearl. I waited fifty years for one.", "very quiet, dangerous")]),
    dict(id="s071", place="DINER", sec=4, fx=["crash"], crash_at=0.7,
         still="medium close-up of CHLOE in DINER raising her right hand high to slap someone off-screen right, furious",
         act="CHLOE swings her raised hand forward.",
         sound="a whoosh"),
    dict(id="s072", realism=2, place="DINER", sec=3,
         still="extreme close-up insert in DINER: an elegant woman's hand firmly holding another woman's wrist in mid-air, red "
               "nails, a white fur sleeve, the caught hand frozen, faces out of frame",
         act="The frame holds on the two hands in the centre: the caught wrist strains once against the grip and stops; "
             "the elegant hand holds it without effort, perfectly still.",
         sound="a sharp grip, a tiny gasp"),
    dict(id="s073", place="DINER", reuse="s064",
         act="CHLOE pulls her hand back, rubs her wrist and takes a step backward, shaken.",
         lines=[L("CHLOE", "...My lawyer will call your lawyer.", "shaken")]),
    dict(id="s074", place="DINER", reuse="s065",
         act="JADE smooths her coat.",
         lines=[L("JADE", "My lawyer is a turtle. He is four hundred years old. He has never lost.", "calm")]),
    dict(id="s075", place="DINER", reuse="s060",
         act="LAWYER closes his briefcase, turns and walks out without a word to anyone, then says it over his shoulder.",
         lines=[L("LAWYER", "I'm out.", "flat")]),

    # ================================================================ 7. WHY HE RAN (the heart)
    dict(id="s076", place="BACKROOM", sec=6, music="sad",
         still="medium shot of KAI in BACKROOM standing at an open dented grey locker, inside sit seven dull grey stone orbs, "
               "one bare bulb, PHAM in the doorway behind him",
         act="KAI looks at the dull stone orbs in the locker; PHAM leans in the doorway, quiet.",
         lines=[L("KAI", "You were there. In 1974.", "quiet")]),
    dict(id="s077", place="BACKROOM",
         still="close-up of PHAM in BACKROOM under the bare bulb, slowly taking off his round dark sunglasses, revealing old wet "
               "eyes, looking off-screen left",
         act="PHAM slowly takes off his sunglasses and folds them.",
         lines=[L("PHAM", "I was the busboy. I washed the plates the night he ran.", "slow")]),
    dict(id="s078", place="BACKROOM",
         still="close-up of KAI in BACKROOM in profile, lit by the bare bulb, looking off-screen right at Pham, hurt and "
               "searching",
         act="KAI turns to face him.",
         lines=[L("KAI", "Why did he run? Everyone says he loved her.", "hurt")]),
    dict(id="s079", place="BACKROOM", reuse="s077", fx=["push"],
         act="PHAM looks at the floor.",
         lines=[L("PHAM", "To marry a dragon, you stop being a man. No aging. No death. No family.", "heavy")]),
    dict(id="s080", place="BACKROOM", reuse="s077",
         act="PHAM looks up at him, gently.",
         lines=[L("PHAM", "Your grandmother walked in the next spring. Then your mother. Then you.", "gentle")]),
    dict(id="s081", place="BACKROOM", sec=7, fx=["push"],
         still="extreme close-up of KAI in BACKROOM, a tear rolling down his cheek, the bare bulb reflected in his eyes",
         act="KAI's chin trembles; he breathes in, and a tear rolls down.",
         lines=[L("KAI", "So I exist... because he broke her heart.", "breaking")]),
    dict(id="s082", place="BACKROOM", reuse="s077",
         act="PHAM puts his sunglasses back on.",
         lines=[L("PHAM", "Sometimes the highest power level is the one you walk away from.", "quiet")]),
    dict(id="s083", place="BACKROOM", sec=5,
         still="insert of seven dull grey stone orbs in a dented metal locker in BACKROOM, one of them faintly glowing orange "
               "deep inside, no people",
         act="Deep inside one grey stone a faint orange light pulses once, like a heartbeat.",
         sound="a faint low heartbeat hum"),

    # ================================================================ 8. THE THEFT
    dict(id="s084", place="DINER", sec=6, music="tension",
         still="wide shot of the closed DINER late at night, pitch-black night outside every window, only half the "
               "ceiling lights on, chairs up on the tables, BRADCOOK alone mopping the checker floor, "
               "glancing toward the back room door",
         act="BRADCOOK mops slowly, stops, and looks toward the back room door.",
         sound="the mop sloshing, rain, the refrigerator hum"),
    dict(id="s085", place="DINER",
         still="close-up of BRADCOOK in DINER whispering into his phone with his hand cupped around it, eyes darting",
         act="BRADCOOK whispers into the phone, glancing over his shoulder.",
         lines=[L("BRADCOOK", "Chloe. I can get you the ring. Half the money. ...Deal.", "whispering")]),
    dict(id="s086", place="BACKROOM", sec=5,
         still="insert in the dark BACKROOM lit only by a phone flashlight: a man's hand with a red polo sleeve reaching into "
               "an open locker toward a glowing orange orb set in a gold ring, no faces",
         act="The hand reaches slowly into the locker and closes around the ring.",
         sound="a locker creak, careful breathing"),
    dict(id="s087", place="BACKROOM", sec=5, fx=["crash"], crash_at=0.25,
         still="medium shot of the BACKROOM doorway: the light just switched on, JADE standing in the doorway, looking "
               "off-screen left, utterly still",
         act="JADE stands in the doorway and does not blink.",
         sound="a light switch click, the bulb buzzing on"),
    dict(id="s088", place="BACKROOM",
         still="medium close-up of BRADCOOK in BACKROOM frozen at the open locker with the ring in his hand, caught, turning "
               "his head toward the doorway off-screen right",
         act="BRADCOOK freezes with the ring in his hand and says the first thing he can think of.",
         lines=[L("BRADCOOK", "...I was dusting.", "caught")]),
    dict(id="s089", place="BACKROOM", reuse="s087",
         act="JADE tilts her head.",
         lines=[L("JADE", "You smell like fear and fryer oil.", "cold")]),
    dict(id="s090", place="BACKROOM", sec=8, fx=["push"],
         still="BRADCOOK sitting on the floor of BACKROOM with his back against the lockers, knees up, the ring in his open "
               "hand, eyepiece cracked, broken",
         act="BRADCOOK slides down the lockers to the floor, looking at the ring, his voice cracking.",
         lines=[L("BRADCOOK", "I had everything. Now I'm a four. Do you know what that's like?", "cracking")]),
    dict(id="s091", place="BACKROOM",
         still="medium shot of KAI standing in the BACKROOM doorway next to the silver-haired woman, looking down off-screen "
               "at the man on the floor with quiet sympathy",
         act="KAI looks down at him and answers simply.",
         lines=[L("KAI", "Yeah. I do.", "quiet")]),
    dict(id="s092", place="BACKROOM", sec=7,
         still="two-shot in BACKROOM: KAI sitting on the floor next to BRADCOOK, both with their backs against the dented "
               "lockers, knees up, the bare bulb above",
         act="KAI sits down next to him on the floor; they both stare ahead.",
         lines=[L("KAI", "It's not so bad. You find out who stays.", "gentle")]),
    dict(id="s093", place="BACKROOM", reuse="s092",
         act="BRADCOOK looks at him, ashamed, and presses the ring into KAI's hand.",
         lines=[L("BRADCOOK", "Keep it away from me.", "ashamed")]),
    dict(id="s094", place="BACKROOM", sec=5, fx=["push"],
         still="close-up of JADE in the BACKROOM doorway watching the two men on the floor, her face softening for the first "
               "time, bare bulb light",
         act="JADE watches them; something in her face softens."),

    # ================================================================ 9. THE CHOICE
    dict(id="s095", place="STREET", sec=7, music="sad",
         still="medium wide shot of KAI and JADE standing under the dripping striped awning of the burger restaurant on STREET "
               "at night, heavy rain beyond, facing each other",
         act="Rain pours off the awning; JADE speaks first.",
         lines=[L("JADE", "Say yes, and you will never grow old.", "soft")]),
    dict(id="s096", place="STREET",
         still="close-up of KAI under the awning on STREET at night, rain behind him, looking off-screen right at Jade",
         act="KAI asks it carefully.",
         lines=[L("KAI", "And Doris? Mr. Pham? My mom?", "careful")]),
    dict(id="s097", place="STREET",
         still="close-up of JADE under the awning on STREET at night, rain behind her, looking off-screen left at Kai",
         act="JADE holds his gaze a long moment before she answers.",
         lines=[L("JADE", "...You will watch them go.", "very soft")]),
    dict(id="s098", place="STREET", reuse="s096", fx=["push"],
         act="KAI nods slowly; he understands.",
         lines=[L("KAI", "He chose them. I think I get it now.", "quiet")]),
    dict(id="s099", place="STREET", reuse="s097", fx=["push"],
         act="A tear runs down JADE's cheek; she does not wipe it.",
         lines=[L("JADE", "He said that too. On this street.", "breaking softly")]),
    dict(id="s100", place="STREET", sec=6,
         still="medium shot under the awning on STREET: KAI holding out a gold ring with a glowing orange orb toward JADE on "
               "his open palm, rain behind",
         act="KAI holds the ring out to her on his open palm.",
         lines=[L("KAI", "Then let me give back what he took.", "gentle")]),
    dict(id="s101", place="STREET", sec=5,
         still="extreme close-up insert of an elegant woman's palm under the awning at night, a glowing orange orb with a red "
               "star resting in it, rain drops in the light, no faces",
         act="The orb brightens slowly into a warm gold light that fills her palm.",
         sound="a soft rising crystalline chime"),
    dict(id="s102", place="STREET", reuse="s097",
         act="JADE smiles through her tears.",
         lines=[L("JADE", "Fifty years... and his grandson says goodbye properly.", "smiling through tears")]),
    dict(id="s103", realism=2, place="STREET", reuse="s097", music="mystery",
         act="JADE, alone in the frame, lets her smile fade; her eyes turn serious, looking off to the side.",
         lines=[L("JADE", "But there is one thing he never told you.", "serious")]),
    dict(id="s104", place="STREET", reuse="s096",
         act="KAI waits.",
         lines=[L("KAI", "What?", "quiet")]),
    dict(id="s105", place="STREET", reuse="s097", fx=["push"],
         act="JADE says it slowly.",
         lines=[L("JADE", "Your grandfather didn't die. He made a second wish.", "slow")]),
    dict(id="s106", place="STREET", sec=4, fx=["crash"], crash_at=0.1, music="sting",
         still="close-up of KAI under the awning on STREET at night, frozen in shock, rain behind him",
         act="KAI stares, unable to breathe.",
         sound="the rain suddenly louder"),
    dict(id="s107", place="STREET", sec=7, fx=["push"],
         still="very wide shot of STREET at night in heavy rain seen from under the restaurant awning: the empty wet "
               "street fills the frame, and far across it, tiny under a single streetlight, stands a lone old man with "
               "spiky snow-white hair in a brown raincoat, very small in the frame, watching",
         act="OLDHIRO stands motionless under the streetlight in the pouring rain, watching.",
         sound="heavy rain, a distant thunder roll"),
    dict(id="s108", place="STREET", sec=6, fx=["push", "end"],
         still="close-up of OLDHIRO under a streetlight at night in the rain, water running down his face, looking off-screen "
               "toward the restaurant with a sad, tender smile",
         act="OLDHIRO's tender sad smile; rain runs down his face; he blinks slowly.",
         sound="heavy rain"),
]
