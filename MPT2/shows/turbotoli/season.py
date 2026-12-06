"""TURBO TOLI season 1: the single source of truth (STORY.md = bible, SCRIPT.md = generated from this file).

Shot = S(place, frame, act, lines, sec, fx, stock)
  place  key of PLACES          frame  cast keys visible (":r" = Rakshak form)
  act    what moves, positive wording only (LTX adds whatever a prompt names, even negated)
  lines  [(WHO, "देवनागरी || Hinglish", "delivery")]  Devanagari is spoken/checked, Hinglish is the subtitle
  sec    3-7 s (12 GB budget at 704x1280)   fx  post effects (push, shake, flash, speedlines, freeze, title)
  stock  reuse key: rendered once, reused every part (transformations, MAHA-YANTRA lock-up, finisher)
"""
from dataclasses import dataclass, field

TITLE = "TURBO TOLI"
W, H, FPS = 704, 1280, 24

LOOK = ("Glossy 3D animated feature film, vertical frame, soft warm global illumination, saturated Indian street colours, "
        "shallow depth of field, expressive cartoon acting.")
# Design probe 2026-12-01: faces drawn on the car (headlights/bumper or an LED band) failed 12/12, Z-Image always put
# cartoon eyes in the windshield (another franchise's signature look). Concept C passed 12/12: car mode is a faceless,
# real-looking vehicle (the team keeps a low profile); its grille light strip (drawn in post, pulsing with its voice)
# is the only tell. Faces exist only as Rakshak helmet visors. Never put eye/mouth/smile words in a car description.
FACE = ("It is a realistic-looking vehicle in a stylised 3D world: mirror-tinted windshield and windows reflecting the "
        "sky like mirrors, clean bodywork, and one slim glowing light strip in its grille.")
# User 2026-12-01: "the world is full of car-like people": Chakkapur's citizens are ALL vehicles (riderless scooters,
# shopkeeper tempos, bus crowds). Positive wording only; the probe stills drew riders and pedestrians when it was vaguer.
# v2 (2026-12-01 still review): "riderless scooters" still drew riders and open autos drew drivers in 10/12 stills ->
# no scooters at all, every vehicle closed with dark tinted glass, pavements empty except parked vehicles.
# v3: dark tint still showed drivers in most autos/cars and the pavements filled with pedestrians -> mirror glass
# (opaque by nature), closed curtains, pavements stated as empty with plants.
WORLD = ("Every citizen of this city is a self-driving vehicle. Every car, van, bus and tempo has mirror-tinted windows "
         "that reflect the sky like mirrors; every auto-rickshaw has closed dark canvas side curtains. The pavements are "
         "empty apart from parked vehicles and potted plants. Shop signs show simple pictures.")
# Final QC 2026-12-01: a car that SPEAKS while facing the camera can still grow a face (p02s10, p04s10) -> stage
# speaking car shots from behind / the side; never a front close-up on a talking car.
# Round 3: naming auto-rickshaws in WORLD turned other heroes (Kittu, Fauji) into autos -> shots without Rani use this.
WORLD_CARS = ("Every citizen of this city is a self-driving four-wheeled vehicle. Every car, van, bus and tempo has "
              "mirror-tinted windows that reflect the sky like mirrors. The pavements are empty apart from parked "
              "vehicles and potted plants. Shop signs show simple pictures.")
# Names in CAPS inside an image prompt get painted onto signs ("KITTU" on the college gate): prompts use these tags.
SHORT = {"KABAAD RAJA": "the giant rusty crusher truck", "DHUAAN RANI": "the sleek black sports car",
         "MAHA-YANTRA": "the giant combined robot", "KITTU": "the little red hatchback",
         "BHOLA": "the old yellow-and-black taxi", "RANI": "the green-and-yellow auto-rickshaw",
         "TAU": "the big blue tempo truck", "LATA": "the white ambulance", "FAUJI": "the old olive army four-by-four",
         "KABAAD": "the giant rusty crusher truck", "DHUAAN": "the sleek black sports car",
         "HAWALDAR": "the white-and-blue police jeep", "GOBBLER": "the pothole monster", "PONKASUR": "the horn monster",
         "JAMBOO": "the traffic-jam monster", "KAAL": "the scrap giant", "KATKAT": "the rusty scrap crawlers",
         "MAHA": "the giant combined robot", "PEHLIBUS": "the cheerful old bus"}
SHORT_R = {"KITTU": "the red armoured hero", "BHOLA": "the yellow-and-black armoured hero",
           "RANI": "the green armoured robot warrior", "TAU": "the huge blue armoured hero", "LATA": "the white armoured robot warrior"}
STRIP = {"KITTU": (255, 60, 50), "BHOLA": (255, 205, 40), "RANI": (90, 230, 90), "TAU": (70, 150, 255),
         "LATA": (255, 255, 255), "FAUJI": (170, 190, 90), "DHUAAN": (170, 90, 255), "HAWALDAR": (255, 60, 60)}

# Rakshak v2 (probe 2026-12-01: v1 "smooth helmet, glowing visor" came out as a red armoured hero with glowing eyes in a
# face-shaped helmet, too close to a famous superhero, and the belt plate printed the name). Every suit is built from car
# parts: one wide horizontal headlight visor (no eyes), a grille mouthguard, hood chest plate, wheel-rim shoulder guards.
# v3 (still review 2026-12-01): v2 heroes sat on vehicles like go-karts -> say the body stands on its own legs.
RAKSHAK = ("a man-sized robot warrior standing on its own two armoured legs, full body in frame, sentai-style armour built "
           "from car parts: a rounded helmet whose whole face is one wide horizontal "
           "headlight visor glowing {glow}, a chrome grille mouthguard under it, a car-hood chest plate with a tyre-tread "
           "stripe, wheel-rim shoulder guards, bumper knee guards, {armour}")

CAST = {   # car mode / Rakshak form ("<key>:r")
    "KITTU": ("a tiny glossy red four-wheeled hatchback car with a rounded roof, a hatchback rear door and college "
              "stickers on the rear window"),
    "KITTU:r": ("a slim armoured hero in glossy red car-panel armour, round wheel shoulder guards, a smooth red helmet with a "
                "glowing white visor, a small number plate on the belt"),
    "BHOLA": "an old boxy yellow-and-black taxi with a roof sign and a round fare meter on the dashboard",
    "BHOLA:r": ("a broad armoured hero in yellow-and-black chequered car-panel armour, a round meter-dial shield on the arm, "
                "a smooth yellow helmet with a glowing black visor"),
    "RANI": "a green-and-yellow three-wheeled auto-rickshaw with a black canvas hood and tassels",
    "RANI:r": ("a quick armoured heroine in green-and-yellow armour, a three-bladed wheel disc on her back, a smooth green "
               "helmet with a glowing yellow visor"),
    "TAU": "a big blue cargo tempo truck with a tarp-covered load bed and a dented chrome grille",
    "TAU:r": ("a huge armoured hero in heavy blue truck-panel armour, a crane-hook mace in his hand, a smooth blue helmet "
              "with a glowing white visor"),
    "LATA": "a clean white ambulance with a red stripe and a roof siren light bar",
    "LATA:r": ("a tall armoured heroine in white-and-red armour, a bow made of a siren light bar, a smooth white helmet with "
               "a glowing red visor"),
    "FAUJI": "an old olive-green army four-by-four with a spare wheel on the back and a dented steel bumper",
    "KABAAD": ("a colossal rust-red scrapyard crusher truck, jagged teeth in its crusher jaw, wearing a glowing "
               "electromagnet crown, sparks dripping from its joints"),
    "DHUAAN": "a sleek black sports car with violet tail-lights trailing slow curls of black smoke",
    # v1 "small rusty gremlins" made Z-Image draw a famous studio's yellow minion characters (p07s02, 2026-12-01):
    # never use creature-type words that point at a known franchise; describe the machine.
    "KATKAT": ("a swarm of knee-high spider-like scrap crawlers, each one a rusty bicycle-chain body on six thin bent-wire "
               "legs with a single glowing red bulb on top and dented hubcap plates on its back"),
    "HAWALDAR": "a stout white-and-blue police jeep with a single red beacon on the roof",
    "GOBBLER": "a giant pothole monster: a moving crater in the road with a ring of broken asphalt teeth and scrap claws",
    "PONKASUR": "a scrap monster made of a hundred bent truck horns, its mouth a huge brass horn bell",
    "JAMBOO": "a scrap monster shaped like a traffic jam, a long tangle of rusty car shells with glue dripping from it",
    "KAAL": ("a mountain-sized walking heap of scrapped cars, buses and tyres, built like a crude giant robot with a "
             "crushed bus for a head and one red light glowing deep in its chest"),
    "PEHLIBUS": ("a cheerful old round-nosed city bus in cream and red paint, marigold garlands on its bumper, "
                 "mirror-tinted windows reflecting the sky"),
    "MAHA": ("a giant combined robot, taller than the buildings: blue truck legs and torso, a yellow-black chequered chest with a meter "
             "shield, a green wheel-disc left arm, a white siren-cannon right arm and a red helmet head with a white visor"),
}
CAST.update({   # Rakshak v2 replaces the v1 ":r" lines above
    "KITTU:r": RAKSHAK.format(glow="white", armour="slim build, glossy red armour, twin wiper-blade swords"),
    "BHOLA:r": RAKSHAK.format(glow="warm white", armour="broad build, yellow-and-black chequered armour, a round meter-dial shield"),
    "RANI:r": RAKSHAK.format(glow="yellow", armour="quick light build, green-and-yellow armour, a three-bladed wheel disc on her back"),
    "TAU:r": RAKSHAK.format(glow="white", armour=("huge round-shouldered build with a smooth dome helmet, sky-blue armour, " "big round wheel-hub fists, a short tarp cape, a crane-hook mace")),
    # p01s06 preview 2026-12-01: 'blue truck armour' on a giant robot drifted toward another franchise's famous blue truck robot (crest + face plate). Dome helmet + tarp cape keep Tau ours.
    "LATA:r": RAKSHAK.format(glow="red", armour="tall build, white armour with a red stripe, a bow made of a siren light bar"),
})
# intime's measured form (Whisper 0.97): every voice says it speaks Hinglish in an Indian accent. The MPT2 bench clip
# without it came out as babble on old AND new pipelines (2026-12-01), so this wording is not optional.
_HI = "speaking Hinglish, Hindi mixed with English words, in a strong Indian accent"
SPEAKER = {k: f"{v} {_HI}" for k, v in {          # one fixed voice per character keeps voices close across clips
    "KITTU": "a young, nervous Indian college boy's voice", "BHOLA": "a warm, gravelly old Mumbai taxi-driver's voice",
    "RANI": "a fast, cheeky young Mumbai woman's voice", "TAU": "a deep, gentle Haryanvi uncle's voice",
    "LATA": "a calm, clear Indian woman doctor's voice", "FAUJI": "a crisp, proud old Indian army major's voice",
    "KABAAD": "a huge, rumbling, metallic old man's voice", "DHUAAN": "a soft, smoky, whispering woman's voice",
    "HAWALDAR": "a loud, nasal Indian policeman's voice",
    "PEHLIBUS": "a huge, warm, rumbling old man's voice",
    "NARRATOR": "a deep, dramatic Indian male narrator's voice, like a TV serial voice-over",
}.items()}
OPENING = "A single continuous shot from a glossy high-end 3D animated film, starting from the given first frame."
ACTING = ("The vehicles keep their realistic bodywork and move gently on their suspension; the speaking vehicle's grille "
          "light strip pulses in rhythm with its voice.")
ACTING_RAKSHAK = ("The armoured heroes act with clear body language and head tilts; their helmet visors glow brighter on "
                  "every word.")

PLACES = {
    "flyover": "a busy Chakkapur flyover at golden hour, honking traffic of cartoon vehicles, city skyline and billboards",
    "college": "a college gate with a crowded parking lot of small cars and vans, banners and trees",
    "market": "a crowded Indian street market lane, fruit stalls under colourful awnings, strings of marigolds",
    "garage": "Fauji Garage: a dusty old repair shop, tools on the walls, a big service lift in the middle, a tube light",
    "underpass": ("the Underpass: a secret underground garage with a low concrete ceiling and pillars, five glowing "
                  "team-colour parking bays in red, yellow, green, blue and white, wall map screens, cool blue light"),
    "mgroad": "MG Road at noon: a wide road between glass-front shops with mirror windows, a traffic signal, a jam of cartoon vehicles",
    "chai": "a roadside chai tapri at dusk, steam rising from a big kettle, small cars parked around, a radio on the counter",
    "smog": "the city under thick black smog at dusk, street lights glowing orange through the smoke",
    "junction": "the giant six-road junction of Chakkapur, every lane jammed solid, glue-like goo on the road",
    "kabaadistan": "Kabaadistan: a valley of rusting scrapped vehicles under a red sky, cranes, sparks, piles of tyres",
    "throne": "Kabaad Raja's throne: a mountain of crushed cars with a giant electromagnet glowing above it",
    "rooftop": "an empty rooftop parking deck at night, the city lights spread out below, a big moon",
    "ruins": "Chakkapur in ruins at dawn, the broken flyover, smoke, a giant shadow over the city",
}


@dataclass
class S:
    place: str
    frame: list
    act: str
    lines: list = field(default_factory=list)
    sec: float = 5
    fx: list = field(default_factory=list)
    stock: str = ""


def L(who, text, how):
    return (who, text, how)


# ------------------------------------------------------------------------------------------ stock sequences
STOCK = {   # rendered once, reused every part (the genre's own trick, about 30% fewer clips from Part 2)
    "shift_bhola": [S("underpass", ["BHOLA"], "BHOLA's headlights flare bright gold and his body glows from inside with golden light."),
                    S("underpass", ["BHOLA:r"], "BHOLA in his armoured form lands in a heroic pose and raises his meter shield.", sec=3, fx=["flash", "title:BHOLA"])],
    "shift_rani": [S("underpass", ["RANI"], "RANI's headlight glows green and her canvas hood ripples in a gust of light."),
                   S("underpass", ["RANI:r"], "RANI in her armoured form spins once and catches her wheel disc.", sec=3, fx=["flash", "title:RANI"])],
    "shift_tau": [S("underpass", ["TAU"], "TAU's headlights blaze blue and the load bed glows from inside with blue light."),
                  S("underpass", ["TAU:r"], "TAU in his armoured form plants his feet and rests the crane-hook mace on his shoulder.", sec=3, fx=["flash", "title:TAU"])],
    "shift_lata": [S("underpass", ["LATA"], "LATA's siren light bar flashes white and red and her body glows from inside."),
                   S("underpass", ["LATA:r"], "LATA in her armoured form draws her siren bow and holds it ready.", sec=3, fx=["flash", "title:LATA"])],
    "shift_kittu": [S("underpass", ["KITTU"], "KITTU's headlights flare bright red and red light races along his body like sparks."),
                    S("underpass", ["KITTU:r"], "KITTU in his armoured form crosses his twin wiper-blade swords in front of his visor.", sec=3, fx=["flash", "title:KITTU"])],
    "maha_lock": [S("flyover", ["TAU:r", "BHOLA:r", "RANI:r", "LATA:r", "KITTU:r"], "the five armoured heroes stand in a line and raise their fists together as coloured light rises around them.",
                    [L("KITTU", "पाँच पहिए... एक शक्ति... || Paanch pahiye... ek shakti...", "all five together, rising")], 4),
                  S("flyover", ["MAHA"], "MAHA-YANTRA rises above the flyover against the sunset, its visor lighting up white.",
                    [L("KITTU", "महा-यंत्र! || MAHA-YANTRA!", "all five together, shouting")], 4, ["shake", "flash"])],
    "toofan": [S("flyover", ["MAHA"], "MAHA-YANTRA spins its green wheel-disc arm faster and faster until it becomes a glowing storm of light.",
                 [L("KITTU", "टर्बो तूफ़ान! || TURBO TOOFAN!", "shouting")], 4, ["speedlines", "flash"])],
}

# ------------------------------------------------------------------------------------------------ the parts
PARTS = {}

PARTS[1] = ("METER DOWN", [
    S("flyover", ["GOBBLER"], "a ring of broken asphalt teeth bursts up through the middle of the busy road and snaps shut.",
      [L("NARRATOR", "इस शहर की हर गाड़ी का एक राज़ है... || Is shehar ki har gaadi ka ek raaz hai...", "deep, dramatic whisper")], 3, ["shake", "title:TURBO TOLI"]),
    S("flyover", ["KITTU"], "KITTU races up the busy flyover, his red grille light flickering fast, weaving between big trucks.",
      [L("KITTU", "पहला दिन, पहला लेक्चर... और मैं फिर लेट! || Pehla din, pehla lecture... aur main phir late!", "panicked, fast")], 4, ["push"]),
    S("flyover", ["KITTU"], "the road in front of KITTU cracks open and chunks of asphalt fall away, KITTU brakes hard, his nose dipping and his red grille light flaring bright.",
      [L("KITTU", "ये... ये सड़क खा रहा है?! || Ye... ye sadak kha raha hai?!", "terrified whisper")], 5, ["shake"]),
    S("flyover", ["GOBBLER"], "the pothole monster rises out of the road, broken asphalt teeth grinding, scrap claws reaching for a bus.",
      [L("NARRATOR", "चक्कापुर का सबसे बड़ा गड्ढा... आज भूखा था। || Chakkapur ka sabse bada gaddha... aaj bhookha tha.", "deep, dramatic")], 5, ["shake"]),
    S("flyover", ["BHOLA", "RANI", "TAU", "LATA"], "a taxi, an auto-rickshaw, a tempo and an ambulance stop side by side and look at each other calmly.",
      [L("BHOLA", "मीटर डाउन। || Meter down.", "quiet, serious"),
       L("RANI", "चलो, साइड दो सबको! || Chalo, side do sabko!", "excited, quick")], 5),
    S("flyover", ["BHOLA:r", "RANI:r", "TAU:r", "LATA:r"], "four armoured heroes stand where the four vehicles stood, visors glowing, facing the monster.", [], 3, ["flash", "shake"], ),
    S("flyover", ["KITTU"], "KITTU hides behind a pillar, nose peeking out, his dash-cam light blinking red as he records.",
      [L("KITTU", "गाड़ियाँ... इंसान बन गईं?! नहीं, रोबोट? नहीं... हीरो?! || Gaadiyan... insaan ban gayi?! Nahi, robot? Nahi... hero?!", "stunned, stammering")], 5, ["push"]),
    S("flyover", ["RANI:r"], "RANI in armour runs along the side of a bus and flips over a scared little hatchback, landing in front of it.",
      [L("RANI", "साइड दो, दीदी! || Side do, didi!", "fast, cheeky")], 4, ["speedlines"]),
    S("flyover", ["TAU:r", "GOBBLER"], "TAU in armour swings his crane-hook mace into the monster's claw and the claw bursts into scrap.",
      [L("TAU", "माफ़ करियो भाई... लोड ले लिया! || Maaf kariyo bhai... load le liya!", "gentle, then booming")], 4, ["shake", "flash"]),
    S("flyover", ["BHOLA:r"], "BHOLA in armour throws his round meter shield, it spins across the road and smacks the monster's teeth, then flies back to his hand.",
      [L("BHOLA", "तीन सौ चालीस हो गया! || Teen sau chaalees ho gaya!", "dry, catching the shield")], 4, ["speedlines"]),
    S("flyover", ["LATA:r"], "LATA in armour draws her siren bow and a ring of white sound light bursts from the arrow.",
      [L("LATA", "रास्ता दो। || Raasta do.", "calm, cold")], 4, ["flash"]),
    S("flyover", ["GOBBLER"], "the pothole monster shrinks back into the road with a howl and the asphalt seals over it.",
      [L("BHOLA", "भाग गया... पर वापस आएगा। मीटर अभी चालू है। || Bhaag gaya... par wapas aayega. Meter abhi chaalu hai.", "off-screen, grim")], 4),
    S("flyover", ["KITTU", "FAUJI"], "KITTU turns around and an old olive army four-by-four stands right behind him in the shadow, its headlamps switching on.",
      [L("FAUJI", "रिकॉर्डिंग बंद कर, छोटू। || Recording band kar, chhotu.", "low, stern")], 5, ["push"]),
    S("flyover", ["KITTU"], "KITTU looks down at himself as his own headlights flicker with a soft red glow, his body trembling on its springs.",
      [L("FAUJI", "और डर मत... तू भी चमक रहा है। || Aur darr mat... tu bhi chamak raha hai.", "off-screen, quiet, knowing")], 5, ["push", "endcard:2"]),
])

PARTS[2] = ("GEAR BADLO", [
    S("garage", ["KITTU"], "KITTU rolls into the dusty garage, headlights glowing faint red, looking around nervously.",
      [L("NARRATOR", "पिछली बार... किट्टू ने चार गाड़ियों को हीरो बनते देखा। और उसकी अपनी हेडलाइट जल उठी। || Pichhli baar... Kittu ne chaar gaadiyon ko hero bante dekha. Aur uski apni headlight jal uthi.", "deep, dramatic")], 6),
    S("garage", ["KITTU", "FAUJI"], "side by side on one wide steel floor platform, KITTU, a red four-door hatchback car, and FAUJI sink slowly down through the garage floor into blue light.",
      [L("FAUJI", "नीचे चल। जो देखेगा, किसी को बताना मत। || Neeche chal. Jo dekhega, kisi ko batana mat.", "stern")], 5),
    S("underpass", ["BHOLA", "RANI", "TAU", "LATA"], "the four vehicles wait in their glowing coloured bays and turn their noses towards the lift, grille lights glowing.",
      [L("RANI", "ओहो, नया बच्चा! इसका नाम क्या है, सेल्फ़-स्टार्ट? || Oho, naya baccha! Iska naam kya hai, self-start?", "teasing, quick"),
       L("TAU", "रानी, बच्चे को डरा मत। || Rani, bacche ko dara mat.", "gentle")], 5),
    S("underpass", ["BHOLA", "KITTU"], "BHOLA rolls close to KITTU and his fare meter glows warmly on his dashboard.",
      [L("BHOLA", "तेरे इंजन में चिंगारी है, किट्टू। हम पाँच में से एक कम थे। || Tere engine mein chingari hai, Kittu. Hum paanch mein se ek kam the.", "warm, serious")], 6),
    S("underpass", ["TAU", "KITTU"], "TAU rolls beside KITTU and breathes in slowly, showing him, KITTU copies the slow breath.",
      [L("TAU", "पहले साँस... फिर शिफ़्ट। इंजन से नहीं, दिल से। || Pehle saans... phir shift. Engine se nahi, dil se.", "gentle, slow")], 5),
    S("underpass", ["KITTU"], "KITTU rocks on his wheels and strains, half of his body turns into red armour while his back half stays a car, he wobbles.",
      [L("KITTU", "आधा हुआ... आधा ही हुआ! || Aadha hua... aadha hi hua!", "panicking, comic")], 4, ["shake"]),
    S("underpass", ["RANI"], "RANI bounces on her three wheels so hard her canvas hood shakes and her tassels fly, her green grille light flashing.",
      [L("RANI", "आधा हीरो, आधा हैचबैक! || Aadha hero, aadha hatchback!", "laughing")], 3),
    S("underpass", ["LATA"], "an alarm light flashes red across the Underpass and LATA's siren bar lights up.",
      [L("LATA", "मार्केट में गड्ढा फिर से खुला है। || Market mein gaddha phir se khula hai.", "urgent, calm")], 4, ["flash"]),
    S("market", ["GOBBLER"], "the pothole monster tears through the market lane, fruit carts tipping into its mouth.", [], 4, ["shake"]),
    S("market", ["KITTU"], "seen from behind, KITTU, a red four-door hatchback car, stands alone in the market lane facing the danger ahead, his tail-lights and grille light glowing steady red.",
      [L("KITTU", "सोचना बंद... गियर बदलो! || Sochna band... GEAR BADLO!", "trembling, then shouting")], 5, ["push"]),
    S("market", ["KITTU:r"], "KITTU in full red armour lands in front of the monster and crosses his twin wiper-blade swords.",
      [L("KITTU", "ये तो... मज़ेदार है! || Ye toh... mazedaar hai!", "amazed, breathless")], 4, ["flash", "title:KITTU"]),
    S("market", ["KITTU:r", "GOBBLER"], "KITTU in armour dashes in a red blur and slashes both wiper blades across the monster's teeth, sparks flying.",
      [L("KITTU", "टर्बो! || TURBO!", "shouting")], 3, ["speedlines", "flash"]),
    S("market", ["BHOLA:r", "RANI:r", "TAU:r", "LATA:r"], "the four armoured heroes arrive at the end of the lane and stop, staring at the scrap pile where the monster was.",
      [L("RANI", "हमारे आने से पहले ही?! || Humare aane se pehle hi?!", "shocked"),
       L("BHOLA", "टोली पूरी हो गई। || Toli poori ho gayi.", "quiet pride")], 5),
    S("throne", ["KABAAD"], "far away, KABAAD RAJA's electromagnet crown slowly lights up and one huge cracked headlamp blazes on.",
      [L("KABAAD", "चिंगारी जाग गई... || Chingari jaag gayi...", "huge rumbling whisper")], 5, ["push", "endcard:3"]),
])

PARTS[3] = ("LOW PROFILE", [
    S("college", ["KITTU"], "KITTU skids into the college parking lot covered in dust, sagging low on his tired suspension.",
      [L("NARRATOR", "पिछली बार... किट्टू बना पाँचवाँ रक्षक। पर दिन में? बस एक लेट स्टूडेंट। || Pichhli baar... Kittu bana paanchvaan rakshak. Par din mein? Bas ek late student.", "deep, dramatic")], 5),
    S("chai", ["RANI", "BHOLA"], "RANI and BHOLA wait at the chai tapri like normal vehicles, steam rising between them.",
      [L("RANI", "लो प्रोफ़ाइल, भोला भाई। हम बस आम गाड़ियाँ हैं। || Low profile, Bhola bhai. Hum bas aam gaadiyan hain.", "whisper, playful"),
       L("BHOLA", "आम गाड़ी चाय नहीं पीती, रानी। || Aam gaadi chai nahi peeti, Rani.", "dry")], 5),
    S("chai", ["HAWALDAR"], "a stout police jeep rolls past slowly, its red beacon turning towards them.",
      [L("HAWALDAR", "जब भी मुसीबत आती है... तुम पाँच गायब हो जाते हो। हम्म? || Jab bhi musibat aati hai... tum paanch gaayab ho jaate ho. Hmm?", "nasal, suspicious")], 5, ["push"]),
    S("mgroad", ["PONKASUR"], "a monster made of bent truck horns stomps onto MG Road and blasts its brass horn mouth, shop windows shatter.",
      [L("NARRATOR", "पोंकासुर। एक हॉर्न... और पूरा शहर बहरा। || Ponkasur. Ek horn... aur poora shehar behra.", "deep, dramatic")], 5, ["shake", "flash"]),
    S("college", ["KITTU"], "KITTU in the college lot hears a distant boom, looks at the gate, then at his class, then back at the gate.",
      [L("KITTU", "अटेंडेंस... या शहर? शहर। || Attendance... ya shehar? Shehar.", "torn, then decided")], 4, ["push"]),
    S("chai", ["RANI", "BHOLA"], "RANI and BHOLA look at each other, then at the police jeep's back, then nod.",
      [L("BHOLA", "मीटर डाउन... पर चुपचाप। || Meter down... par chupchaap.", "low")], 4),
    S("underpass", [], "", [], 0, [], "shift_kittu"),
    S("mgroad", ["KITTU:r"], "KITTU in armour is blown backwards by a blast of sound and skids along the road, covering his helmet.",
      [L("KITTU", "कान... फट गए! || Kaan... phat gaye!", "dazed")], 4, ["shake"]),
    S("mgroad", ["BHOLA:r"], "BHOLA in armour faces the monster while his meter dial spins and stops, glowing on one spot.",
      [L("BHOLA", "इसका कमज़ोर पॉइंट... भोंपू के अंदर। लता! || Iska kamzor point... bhonpu ke andar. Lata!", "focused")], 5),
    S("mgroad", ["RANI:r"], "RANI in armour runs sideways along a shop wall and her wheel disc scrapes a bright scratch into the wall.",
      [L("RANI", "साइड दो, साइड दो! || Side do, side do!", "fast, singing")], 4, ["speedlines"]),
    S("mgroad", ["LATA:r", "PONKASUR"], "LATA in armour fires a siren arrow straight into the brass horn bell and the horns crumple inward.",
      [L("LATA", "शोर का इलाज... ख़ामोशी। || Shor ka ilaaj... khamoshi.", "calm")], 4, ["flash"]),
    S("mgroad", ["PONKASUR"], "the horn monster collapses into a pile of bent horns with one last squeaky honk.", [], 3, ["shake"]),
    S("mgroad", ["HAWALDAR"], "the police jeep rolls up to the scratched wall and stops at the three-bladed scratch mark, its beacon flashing once.",
      [L("HAWALDAR", "तीन पहिए का निशान... दीवार पर? || Teen pahiye ka nishaan... deewar par?", "slow, suspicious")], 5, ["push"]),
    S("chai", ["RANI"], "RANI, back at the chai tapri as a normal auto, freezes beside her chai glass, her green grille light dimming guiltily.",
      [L("RANI", "ओ माँ... || O maa...", "tiny, guilty")], 3, ["push", "endcard:4"]),
])

PARTS[4] = ("DHUAAN RANI", [
    S("smog", ["LATA"], "LATA drives slowly through thick black smog, her siren lights cutting red-white lines through it.",
      [L("NARRATOR", "पिछली बार... हवलदार को एक निशान मिला। आज शहर को धुआँ मिला। || Pichhli baar... Hawaldar ko ek nishaan mila. Aaj shehar ko dhuaan mila.", "deep, dramatic")], 5),
    S("smog", ["DHUAAN"], "a sleek black sports car glides out of the smoke, violet tail-lights glowing, smoke curling from her exhaust.",
      [L("DHUAAN", "साँस लो, एम्बुलेंस दीदी... जितनी बची है। || Saans lo, ambulance didi... jitni bachi hai.", "soft, smoky whisper")], 5, ["push"]),
    S("smog", ["LATA"], "LATA's siren bar flares bright red and white.",
      [L("LATA", "बाक़ी सबको बुलाओ। अभी। || Baaki sabko bulao. Abhi.", "into her radio, calm and fast")], 4),
    S("underpass", ["RANI", "KITTU"], "in the Underpass RANI and KITTU hear the radio crackle, RANI's green grille light flickering with worry.",
      [L("RANI", "दीदी अकेली नहीं लड़ेगी। चल, सेल्फ़-स्टार्ट! || Didi akeli nahi ladegi. Chal, self-start!", "fast, worried")], 4),
    S("underpass", [], "", [], 0, [], "shift_lata"),
    S("smog", ["LATA:r"], "LATA in armour fires siren arrows upward and rings of white light push the smog back in waves.",
      [L("LATA", "हवा साफ़... रास्ता साफ़। || Hawa saaf... raasta saaf.", "focused")], 5, ["flash"]),
    S("smog", ["DHUAAN"], "DHUAAN RANI revs softly and breathes a long black plume straight at the camera.", [], 3),
    S("smog", ["LATA:r"], "LATA in armour coughs, black smoke leaking from the joints of her armour, she drops to one knee.",
      [L("LATA", "मेरे... इंजन में... || Mere... engine mein...", "coughing, weak")], 4, ["shake"]),
    S("smog", ["BHOLA:r", "TAU:r"], "BHOLA and TAU in armour charge out of the smoke, the meter shield raised.",
      [L("TAU", "दीदी को हाथ मत लगाइयो! || Didi ko haath mat lagaiyo!", "booming, angry")], 4, ["speedlines"]),
    S("smog", ["KITTU:r", "DHUAAN"], "KITTU in armour dashes at DHUAAN RANI in a red blur and slices straight through her, she turns to smoke around his blades.",
      [L("DHUAAN", "जल्दी में हो, छोटू? || Jaldi mein ho, chhotu?", "amused whisper")], 4, ["speedlines"]),
    S("smog", ["DHUAAN"], "seen from behind, DHUAAN RANI glides away into the thick black smoke and is gone, only her violet tail-lights fade last.",
      [L("DHUAAN", "चिंगारी मेरी होगी... || Chingari meri hogi...", "fading whisper")], 4),
    S("underpass", ["LATA", "KITTU"], "back in the Underpass LATA lies in her bay, a thin line of smoke rising from her bonnet, KITTU beside her.",
      [L("KITTU", "दीदी? दीदी, आपका सायरन? || Didi? Didi, aapka siren?", "scared")], 5),
    S("underpass", ["LATA"], "LATA tries to switch on her siren bar and it only flickers once, then goes dark.", [], 4, ["push", "endcard:5"]),
])

PARTS[5] = ("MAHA-YANTRA", [
    S("junction", ["JAMBOO"], "a monster shaped like a traffic jam sprawls across the six-road junction, glue dripping onto every lane.",
      [L("NARRATOR", "पिछली बार... लता दीदी का सायरन ख़ामोश हुआ। और आज... पूरा शहर रुक गया। || Pichhli baar... Lata didi ka siren khamosh hua. Aur aaj... poora shehar ruk gaya.", "deep, dramatic")], 6, ["push"]),
    S("junction", ["BHOLA:r", "RANI:r", "TAU:r", "KITTU:r"], "four armoured heroes stand stuck in glue up to their knees, straining.",
      [L("RANI", "ये तो गोंद से भी बुरा है! || Ye toh gond se bhi bura hai!", "frustrated")], 4),
    S("underpass", ["LATA"], "LATA's siren bar lights up again, weakly, then steadily, and she lifts her head.",
      [L("LATA", "मेरा सायरन... वापस। || Mera siren... wapas.", "quiet, determined")], 4),
    S("junction", ["LATA:r"], "LATA in armour fires a sound arrow and the glue around the four heroes cracks and shatters.", [], 4, ["flash"]),
    S("junction", ["BHOLA:r"], "BHOLA in armour looks up at the jam monster, now growing taller than the buildings.",
      [L("BHOLA", "ये बड़ा हो रहा है। हमें बड़ा होना होगा। महा-यंत्र! || Ye bada ho raha hai. Humein bada hona hoga. MAHA-YANTRA!", "grave")], 5),
    S("junction", ["KITTU:r"], "the five heroes raise their fists, the light rises and then sputters out, KITTU's red light flickering.",
      [L("TAU", "जुड़ नहीं रहा... कोई एक रोक रहा है। || Jud nahi raha... koi ek rok raha hai.", "worried")], 4, ["shake"]),
    S("junction", ["KITTU:r"], "KITTU in armour lowers his swords and looks at the ground, his visor dim.",
      [L("KITTU", "मैं... मैं डरा हुआ हूँ। सच में। || Main... main dara hua hoon. Sach mein.", "small, honest")], 5, ["push"]),
    S("junction", ["BHOLA:r", "KITTU:r"], "BHOLA in armour places a big hand on KITTU's shoulder.",
      [L("BHOLA", "डर बोल दिया... अब डर हल्का है। मीटर डाउन, बेटा। || Darr bol diya... ab darr halka hai. Meter down, beta.", "warm")], 5),
    S("flyover", [], "", [], 0, [], "maha_lock"),
    S("flyover", [], "", [], 0, [], "toofan"),
    S("junction", ["JAMBOO"], "the jam monster bursts apart into harmless rusty shells that bounce across the road.", [], 3, ["shake", "flash"]),
    S("throne", ["KABAAD"], "KABAAD RAJA rises from his scrap throne, his magnet crown blazing.",
      [L("KABAAD", "बहुत हुआ खेल। अब... मैं ख़ुद आऊँगा। || Bahut hua khel. Ab... main khud aaunga.", "huge, rumbling")], 5, ["push", "shake", "endcard:6"]),
])

PARTS[6] = ("PEHLI BUS", [
    S("chai", ["BHOLA", "RANI", "TAU", "LATA", "KITTU"], "the five vehicles crowd around the chai tapri laughing, steam rising, the radio playing.",
      [L("NARRATOR", "पिछली बार... महा-यंत्र पहली बार खड़ा हुआ। आज... दुश्मन की कहानी। || Pichhli baar... Maha-Yantra pehli baar khada hua. Aaj... dushman ki kahani.", "deep, dramatic"),
       L("RANI", "महा-यंत्र का सिर कौन था? किट्टू! || Maha-Yantra ka sir kaun tha? Kittu!", "teasing, proud")], 6),
    S("chai", ["KITTU"], "KITTU bounces proudly on his springs, his red grille light blazing, then a phone screen on his dashboard buzzes and he sinks low.",
      [L("KITTU", "मेजर का मैसेज... 'गैराज। अभी।' || Major ka message... 'Garage. Abhi.'", "suddenly serious")], 4),
    S("garage", ["FAUJI", "KITTU", "BHOLA", "RANI", "TAU", "LATA"], "the team gathers around FAUJI in the garage under the tube light.",
      [L("TAU", "मेजर, आप तो कभी डरते नहीं। || Major, aap toh kabhi darte nahi.", "worried")], 4),
    S("garage", ["FAUJI"], "FAUJI looks at an old faded photo pinned on the wall, his headlamps dim and soft.",
      [L("FAUJI", "कबाड़ राजा कभी पहली बस था। पूरा शहर उसपे चढ़ के बड़ा हुआ। || Kabaad Raja kabhi Pehli Bus tha. Poora shehar uspe chadh ke bada hua.", "quiet, heavy")], 6, ["push"]),
    S("kabaadistan", ["PEHLIBUS"], "a sepia memory: the cheerful old bus parked alone in the scrapyard rain, its headlights slowly dimming.",
      [L("FAUJI", "फिर फ़्लाईओवर आए... और उसे यहाँ फेंक दिया। अकेला। || Phir flyover aaye... aur use yahan phenk diya. Akela.", "off-screen, sad")], 6, ["flashback"]),
    S("flyover", ["FAUJI", "PEHLIBUS"], "a sepia memory: a young olive army four-by-four drives proudly beside the cheerful old bus, crowds of vehicles cheering.",
      [L("FAUJI", "मैं उसका पहला एस्कॉर्ट था। दोस्त था। || Main uska pehla escort tha. Dost tha.", "off-screen, quiet")], 5, ["flashback"]),
    S("garage", ["KITTU"], "KITTU rolls closer to the photo, his red grille light fading low.",
      [L("KITTU", "तो वो बुरा नहीं... वो बस भुला दिया गया? || Toh woh bura nahi... woh bas bhula diya gaya?", "soft")], 4),
    S("garage", ["BHOLA"], "BHOLA looks away from the photo, his meter dark, his voice low.",
      [L("BHOLA", "भूलने वालों में... मैं भी था। || Bhoolne walon mein... main bhi tha.", "ashamed, low")], 4, ["push"]),
    S("garage", ["FAUJI"], "the garage lights flicker and every metal tool on the wall starts to rattle and pull toward the door.",
      [L("FAUJI", "मैग्नेट मंत्र... वो यहीं है! || Magnet Mantra... woh yahin hai!", "alarmed")], 4, ["shake"]),
    S("garage", ["KABAAD"], "KABAAD RAJA's huge rusty crusher jaw fills the open garage door, his magnet crown blazing.",
      [L("KABAAD", "फ़ौजी... पुराने दोस्त। तूने भी मुझे बचाया नहीं था। || Fauji... purane dost. Tune bhi mujhe bachaya nahi tha.", "rumbling, hurt")], 5, ["push"]),
    S("garage", ["FAUJI"], "FAUJI's wheels skid backwards across the floor as an invisible pull drags him toward the door.",
      [L("FAUJI", "मुझे मत बचाना... चिंगारी को बचाना! || Mujhe mat bachana... chingari ko bachana!", "shouting")], 5, ["shake", "speedlines"]),
    S("garage", ["KITTU"], "KITTU reaches out with his armour half-formed, but the doorway is empty, dust swirling.",
      [L("KITTU", "मेजर! || MAJOR!", "screaming")], 3, ["push"]),
    S("garage", [], "the service lift stands empty in the middle of the garage, the tube light swinging slowly above it.", [], 4, ["push", "endcard:7"]),
])

PARTS[7] = ("KABAADISTAN", [
    S("kabaadistan", ["BHOLA", "RANI", "TAU", "LATA", "KITTU"], "the five vehicles roll slowly into the valley of scrap under a red sky.",
      [L("NARRATOR", "पिछली बार... मेजर फ़ौजी को कबाड़ राजा ले गया। आज... टोली जाएगी वहाँ जहाँ कोई वापस नहीं आता। || Pichhli baar... Major Fauji ko Kabaad Raja le gaya. Aaj... toli jaayegi wahan jahan koi wapas nahi aata.", "deep, dramatic")], 6),
    S("kabaadistan", ["KATKAT"], "hundreds of rusty scrap crawlers scuttle out of tyre piles on wire legs, their red bulbs blinking.", [], 4, ["shake"]),
    S("kabaadistan", ["BHOLA"], "BHOLA's meter flickers as hundreds of small red lights glow in the scrap piles around them.",
      [L("BHOLA", "मीटर डाउन, टोली। || Meter down, toli.", "low, steady")], 3),
    S("underpass", [], "", [], 0, [], "shift_rani"),
    S("underpass", [], "", [], 0, [], "shift_tau"),
    S("kabaadistan", ["RANI:r", "TAU:r"], "RANI and TAU in armour stand back to back as the scrap crawlers swarm around them.",
      [L("RANI", "कट-कट-कट... बहुत बोलते हो तुम! || Kat-kat-kat... bahut bolte ho tum!", "fierce, fast"),
       L("TAU", "माफ़ करियो, सबको! || Maaf kariyo, sabko!", "booming")], 5, ["speedlines"]),
    S("kabaadistan", ["TAU"], "TAU stops in front of a rusted blue tempo shell half buried in sand and sinks low on his suspension, his blue grille light flickering.",
      [L("TAU", "गुड्डू... मेरा यार। तू यहाँ पड़ा है? || Guddu... mera yaar. Tu yahan pada hai?", "broken, gentle")], 6, ["push"]),
    S("kabaadistan", ["KITTU", "TAU"], "KITTU rolls up beside TAU quietly and leans against him.",
      [L("KITTU", "शायद... कबाड़ राजा सबके लिए लड़ रहा है जिन्हें भूल गए। || Shaayad... Kabaad Raja sabke liye lad raha hai jinhe bhool gaye.", "thoughtful")], 5),
    S("throne", ["KABAAD"], "KABAAD RAJA looks down from his throne at the team, his crown humming, piles of old vehicles behind him.",
      [L("KABAAD", "इन्हें देखो। सब तुम्हारे जैसे थे... काम के। फिर बेकार। || Inhe dekho. Sab tumhare jaise the... kaam ke. Phir bekaar.", "slow, bitter")], 6, ["push"]),
    S("throne", ["FAUJI"], "FAUJI hangs from the giant electromagnet above the scrap throne, sparks crackling around him.", [], 4),
    S("throne", ["LATA:r"], "LATA in armour fires one siren arrow at the electromagnet and it sparks and drops FAUJI into TAU's arms.", [], 4, ["flash"]),
    S("throne", ["FAUJI", "KITTU"], "FAUJI, dented and weak, looks straight at KITTU.",
      [L("FAUJI", "किट्टू... तेरी चिंगारी... कबाड़ राजा की है। || Kittu... teri chingari... Kabaad Raja ki hai.", "weak whisper")], 5, ["push", "endcard:8"]),
])

PARTS[8] = ("KITTU KA SACH", [
    S("underpass", ["KITTU"], "KITTU sits alone in his red bay, his headlights glowing and dimming like a heartbeat.",
      [L("NARRATOR", "पिछली बार... मेजर ने सच बताया। किट्टू की चिंगारी... दुश्मन की है। || Pichhli baar... Major ne sach bataya. Kittu ki chingari... dushman ki hai.", "deep, dramatic")], 5),
    S("underpass", ["FAUJI", "KITTU"], "FAUJI rolls beside KITTU, both looking at the map screen.",
      [L("FAUJI", "जिस दिन पहली बस को फेंका, उसकी चिंगारी निकाल ली गई। वो चिंगारी तुझमें आई। || Jis din Pehli Bus ko phenka, uski chingari nikaal li gayi. Woh chingari tujhmein aayi.", "slow, heavy")], 6),
    S("underpass", ["KITTU"], "KITTU sinks low on his wheels, and red light pulses through his whole body.",
      [L("KITTU", "तो मेरी ताक़त... किसी और का दिल है। || Toh meri taakat... kisi aur ka dil hai.", "shaken")], 4, ["push"]),
    S("underpass", ["BHOLA", "KITTU"], "BHOLA rolls slowly to KITTU's bay and switches his fare meter off, the first time it has ever been dark.",
      [L("BHOLA", "चिंगारी किसकी है, ये मायने नहीं रखता। उसे जलाता कौन है, वो रखता है। || Chingari kiski hai, ye maayne nahi rakhta. Use jalaata kaun hai, woh rakhta hai.", "warm, slow")], 7),
    S("throne", ["DHUAAN", "KABAAD"], "DHUAAN RANI curls smoke around KABAAD RAJA's throne, whispering close to his ear.",
      [L("DHUAAN", "वो लड़का आएगा, राजा। और जब आएगा... चिंगारी मुझे देना। || Woh ladka aayega, Raja. Aur jab aayega... chingari mujhe dena.", "silky whisper"),
       L("KABAAD", "चिंगारी मेरी है। || Chingari meri hai.", "low growl")], 6),
    S("rooftop", ["KITTU", "RANI"], "at night on a rooftop RANI finds KITTU staring at the city lights.",
      [L("RANI", "कहाँ जा रहा है, सेल्फ़-स्टार्ट? || Kahan ja raha hai, self-start?", "soft, worried"),
       L("KITTU", "जो उसका है, वो लौटाने। || Jo uska hai, woh lautaane.", "quiet, firm")], 6),
    S("rooftop", ["RANI"], "RANI watches KITTU's red tail-lights disappear down the road, her green grille light flaring.",
      [L("RANI", "किट्टू! अकेले मत जा! || Kittu! Akele mat ja!", "shouting")], 3),
    S("kabaadistan", ["KITTU"], "KITTU drives alone past the toll plaza into the red-lit scrap valley, rusty lamps flickering on in the piles as he passes.",
      [L("KITTU", "डर बोल दिया था ना... अब डर हल्का है। || Darr bol diya tha na... ab darr halka hai.", "whispering to himself")], 5),
    S("underpass", ["BHOLA", "TAU", "LATA", "FAUJI"], "in the Underpass the four look at KITTU's empty red bay as its light slowly goes dark.",
      [L("FAUJI", "वो गलत नहीं है... पर अकेला है। || Woh galat nahi hai... par akela hai.", "heavy")], 4, ["push"]),
    S("throne", ["KITTU", "KABAAD"], "tiny KITTU stops at the foot of the scrap mountain as KABAAD RAJA leans down over him, sparks falling.",
      [L("KABAAD", "छोटी गाड़ी... बड़ी हिम्मत। || Chhoti gaadi... badi himmat.", "huge, amused")], 5, ["push"]),
    S("throne", ["KITTU"], "KITTU looks up, small and steady, headlights bright.",
      [L("KITTU", "आपकी चिंगारी मेरे अंदर है। पर शहर को तोड़ के आप वापस नहीं मिलोगे। || Aapki chingari mere andar hai. Par shehar ko tod ke aap wapas nahi miloge.", "brave, shaking")], 6),
    S("throne", ["KABAAD"], "KABAAD RAJA's magnet crown blazes and a beam of magnetic light locks onto KITTU, lifting him off the ground.",
      [L("KABAAD", "मुझे शहर नहीं चाहिए... मुझे मेरा दिल चाहिए! || Mujhe shehar nahi chahiye... mujhe mera dil chahiye!", "roaring")], 5, ["shake", "flash", "endcard:9"]),
])

PARTS[9] = ("EK PAHIYA KAM", [
    S("ruins", ["KAAL"], "a mountain-sized giant made of scrapped vehicles stands up over Chakkapur, a red light glowing in its chest.",
      [L("NARRATOR", "पिछली बार... किट्टू अकेला गया, और पकड़ा गया। अब कबाड़िस्तान ख़ुद चल पड़ा है। || Pichhli baar... Kittu akela gaya, aur pakda gaya. Ab Kabaadistan khud chal pada hai.", "deep, dramatic")], 6, ["shake"]),
    S("ruins", ["BHOLA:r", "RANI:r", "TAU:r", "LATA:r"], "four armoured heroes raise their fists, light rises and falls apart.",
      [L("TAU", "सिर के बिना महा-यंत्र नहीं बनेगा। || Sir ke bina Maha-Yantra nahi banega.", "grim")], 4),
    S("ruins", ["KITTU"], "deep inside the dark scrap giant, KITTU's headlamps slowly flicker on, a faint red glow around him.",
      [L("KITTU", "मैं... कहाँ हूँ? || Main... kahan hoon?", "weak, groggy")], 4),
    S("ruins", ["RANI:r"], "RANI in armour steps forward and spins her wheel disc onto her back.",
      [L("RANI", "तो हम पैदल लड़ेंगे। जब तक वो वापस ना आए। || Toh hum paidal ladenge. Jab tak woh wapas na aaye.", "fierce")], 5, ["push"]),
    S("ruins", ["BHOLA:r"], "BHOLA in armour raises his meter shield as a giant scrap fist falls toward him.",
      [L("BHOLA", "मीटर अभी चालू है! || Meter abhi chaalu hai!", "roaring")], 3, ["shake", "flash"]),
    S("ruins", ["BHOLA:r"], "BHOLA in armour kneels in a crater, his shield cracked, the meter dial on it still turning.",
      [L("BHOLA", "किराया बाक़ी है, कबाड़ राजा... अभी उतरा नहीं हूँ। || Kiraaya baaki hai, Kabaad Raja... abhi utra nahi hoon.", "hurt, defiant")], 5, ["push"]),
    S("ruins", ["FAUJI"], "FAUJI, dented, drives between the falling debris to the heroes, his spare wheel glowing faintly olive.",
      [L("FAUJI", "जब तक किट्टू अंदर है, इसे गिराना नहीं... रोकना है! || Jab tak Kittu andar hai, ise giraana nahi... rokna hai!", "urgent")], 5),
    S("ruins", ["HAWALDAR"], "the police jeep stands in the road staring up at the heroes, then switches on his red beacon and pushes the crowd back.",
      [L("HAWALDAR", "मुझे पता था! चलो, रास्ता खाली करो, हीरो लोग काम पे हैं! || Mujhe pata tha! Chalo, raasta khaali karo, hero log kaam pe hain!", "loud, proud")], 6),
    S("ruins", ["TAU:r"], "TAU in armour braces himself under a falling slab of concrete and holds it up over a crowd of small frightened hatchbacks.",
      [L("TAU", "निकलो बच्चो... लोड मैंने ले लिया! || Niklo bachcho... load maine le liya!", "straining, booming")], 5, ["shake"]),
    S("ruins", ["RANI:r", "LATA:r"], "RANI and LATA in armour stand side by side, battered and breathing hard, looking up.",
      [L("RANI", "दीदी, हम चार हैं... वो पहाड़ है। || Didi, hum chaar hain... woh pahaad hai.", "exhausted"),
       L("LATA", "पहाड़ भी गिरते हैं, रानी। || Pahaad bhi girte hain, Rani.", "calm, certain")], 6),
    S("ruins", ["KAAL"], "the scrap giant kicks the flyover and a whole section of it falls in slow motion.", [], 4, ["shake"]),
    S("ruins", ["LATA:r"], "LATA in armour looks up at the giant's chest and her visor reflects a flickering red light inside it.",
      [L("LATA", "वो लाल रोशनी... किट्टू ज़िंदा है। अंदर है। || Woh laal roshni... Kittu zinda hai. Andar hai.", "breathless")], 5, ["push", "endcard:10"]),
])

PARTS[10] = ("PAANCH PAHIYE, EK SHAKTI", [
    S("ruins", ["KITTU"], "inside the giant's dark scrap chest, KITTU glows red, tangled in magnet cables.",
      [L("NARRATOR", "पिछली बार... बिना सिर के टोली लड़ी। और कबाड़ के दिल में... एक लाल रोशनी जली। || Pichhli baar... bina sir ke toli ladi. Aur kabaad ke dil mein... ek laal roshni jali.", "deep, dramatic")], 6),
    S("ruins", ["KABAAD"], "KABAAD RAJA's huge crusher jaw looms in the dark scrap around KITTU, his crown dim and flickering.",
      [L("KABAAD", "अब तू मेरा है, चिंगारी। || Ab tu mera hai, chingari.", "rumbling, tired")], 4),
    S("ruins", ["KITTU"], "KITTU stops struggling and glows softer and steady, looking up at him kindly.",
      [L("KITTU", "बदला नहीं... मरम्मत। आधी चिंगारी आपकी, आधी मेरी। || Badla nahi... marammat. Aadhi chingari aapki, aadhi meri.", "gentle, sure")], 6, ["push"]),
    S("ruins", ["KABAAD"], "a ball of red light splits in two between them and half of it floats into KABAAD RAJA, his old headlamps lighting up warm.", [], 5, ["flash"]),
    S("ruins", ["KITTU:r"], "KITTU in red armour bursts out of the giant's chest in a shower of scrap.",
      [L("KITTU", "गियर बदलो! || GEAR BADLO!", "shouting")], 3, ["flash", "speedlines"]),
    S("ruins", ["FAUJI"], "FAUJI drives into the ruins at full speed, his spare wheel glowing olive.",
      [L("FAUJI", "जोश में होश... और आज, मैं भी! || Josh mein hosh... aur aaj, main bhi!", "proud")], 4, ["speedlines"]),
    S("flyover", [], "", [], 0, [], "maha_lock"),
    S("ruins", ["MAHA"], "MAHA-YANTRA with an olive booster pack on its back fires its thrusters and flies straight at the scrap giant.",
      [L("BHOLA", "फ़ौजी मोड! || FAUJI MODE!", "all together")], 4, ["shake", "speedlines"]),
    S("flyover", [], "", [], 0, [], "toofan"),
    S("ruins", ["KAAL"], "the scrap giant crumbles gently into a hill of old vehicles, dust drifting in the sunrise.", [], 4, ["shake"]),
    S("flyover", ["PEHLIBUS"], "the cheerful old bus, freshly painted, drives slowly across the broken flyover into the sunrise as vehicles cheer.",
      [L("PEHLIBUS", "पहली बस... फिर से चली। || Pehli Bus... phir se chali.", "warm, crying")], 6, ["push"]),
    S("rooftop", ["DHUAAN"], "on a dark rooftop DHUAAN RANI holds a tiny glowing violet spark under her bumper and smiles.",
      [L("DHUAAN", "आधी चिंगारी... आधा खेल। सीज़न दो... मेरा है। || Aadhi chingari... aadha khel. Season do... mera hai.", "smoky whisper")], 5, ["push", "endcard:S2"]),
])


# ------------------------------------------------------------------------------------------- Vox-style "files"
# User 2026-12-01: "middle cuts shown like vox style to show the new character, origin, power... friendly info".
# Paper-collage cards (voxstyle/engine/look.py), ~5 s each, inserted after the reveal shot (after = shot id). photo = shot id whose
# still is cut into the collage. rows = (LABEL, text). Text is Hinglish, short, friendly.
VOX = {
    "toli": dict(after="p01s06", kicker="TEAM FILE", title="TURBO TOLI", photo=["p01s06"],
                 rows=[("BHOLA", "kaali-peeli taxi · dhaal: Meter-Chakra"), ("RANI", "auto-rickshaw · drift queen"),
                       ("TAU", "cargo tempo · sab kuch utha le"), ("LATA DIDI", "ambulance · siren se heal")],
                 seal="Din mein gaadi, raat mein rakshak"),
    "kittu": dict(after="p02s11", kicker="RAKSHAK FILE #05", title="KITTU", photo=["p02s11", "p02s01"],
                  rows=[("ORIGIN", "naya hai shehar mein, college ka late-latif"), ("POWER", "TURBO · jab sochna band karta hai"),
                        ("WEAPON", "Wiper Blades · do talwaarein"), ("WEAKNESS", "overthinking")],
                  seal="Gear badlo!"),
    "hawaldar": dict(after="p03s03", kicker="CITIZEN FILE", title="HAWALDAR SIREN", photo=["p03s03"],
                     rows=[("JOB", "Chakkapur police jeep"), ("HOBBY", "sab pe shak karna"),
                           ("DANGER LEVEL", "sirf secrets ke liye")], seal="Hmm?"),
    "dhuaan": dict(after="p04s02", kicker="VILLAIN FILE", title="DHUAAN RANI", photo=["p04s02"],
                   rows=[("ORIGIN", "Kabaadistan ki sabse tez gaadi"), ("POWER", "kaala dhuaan · engine jam kar de"),
                         ("WANTS", "Chingari... sirf apne liye")], seal="Saans lo... jitni bachi hai"),
    "maha": dict(after="stock_maha_lock_1", kicker="MEGA FILE", title="MAHA-YANTRA", photo=["stock_maha_lock_1"],
                 rows=[("LEGS + TORSO", "TAU"), ("CHEST + SHIELD", "BHOLA"), ("LEFT ARM", "RANI · chakram"),
                       ("RIGHT ARM", "LATA · siren cannon"), ("HEAD + TURBO CORE", "KITTU")], seal="Paanch pahiye, ek shakti"),
    "kabaad": dict(after="p06s06", kicker="VILLAIN FILE", title="KABAAD RAJA", photo=["p06s05", "p06s10"],
                   rows=[("ORIGIN", "Pehli Bus · shehar ki pehli public bus"), ("WHAT HAPPENED", "flyover aaye, use phenk diya"),
                         ("POWER", "Magnet Mantra · kabaad se monster"), ("WANTS", "apna dil wapas")], seal="Bhula diya gaya"),
    "kabaadistan": dict(after="p07s01", kicker="PLACE FILE", title="KABAADISTAN", photo=["p07s01"],
                        rows=[("WHERE", "aakhri toll plaza ke paar"), ("WHO LIVES THERE", "jinhe sab bhool gaye"),
                              ("RULE", "jo andar gaya, wapas nahi aaya")], seal="Warning"),
    "chingari": dict(after="p08s02", kicker="POWER FILE", title="CHINGARI", photo=["p08s01"],
                     rows=[("KYA HAI", "engine ke andar ki chingari jo gaadi ko rakshak banaye"),
                           ("KITNI HAIN", "paanch... aur ek chhupi hui"), ("KITTU KI", "Pehli Bus ka dil")], seal="Twist!"),
    "kaal": dict(after="p09s01", kicker="MONSTER FILE", title="KABAAD-KAAL", photo=["p09s01"],
                 rows=[("SIZE", "poora Kabaadistan"), ("HEART", "ek laal roshni... Kittu"), ("WEAK POINT", "andar se")],
                 seal="Danger: MAX"),
    "fauji": dict(after="p10s07", kicker="UPGRADE FILE", title="FAUJI MODE", photo=["p10s07", "p10s06"],
                  rows=[("KAUN", "Major Fauji · purana army 4x4"), ("KYA KARTA HAI", "Maha-Yantra ka booster jetpack"),
                        ("MOTTO", "Josh mein hosh")], seal="Level up"),
}


def expand(part):
    """Shots of a part with stock sequences inlined (marked so the renderer reuses the stock clip)."""
    out = []
    for s in PARTS[part][1]:
        if s.stock:
            out += [(s.stock, i, st) for i, st in enumerate(STOCK[s.stock])]
        else:
            out.append((None, None, s))
    return out


def runtime(part):
    return sum(st.sec for _, _, st in expand(part))
