"""POWER LEVEL: 4 - episode 1 "The Seventh Pearl".

A photoreal "AI Drama" web-series parody of shonen power-up anime: original characters, no copied designs.
Kai, a burger-joint night cook, gets dumped by his fiancee for a billionaire whose smart glasses read power levels.
His reads 4. He screams for 47 minutes, goes gold, and the ring she threw at him was the 7th wish pearl.

Shot keys:
  still   - Z-Image prompt (cast/location text gets expanded from CAST / PLACES)
  move    - Wan 2.2 motion prompt
  frames  - 49 (3 s), 65 (4 s) or 81 (5 s) at 16 fps
  lines   - [(speaker, text)]  spoken over the shot, in order
  sfx     - [(name, t)]  effects at t seconds into the shot
  fx      - post effects: hud, flash, shake, card
  reuse   - animate from another shot's still (saves a paint)
"""

TITLE = "POWER LEVEL: 4"
EP = "Episode 1 - The Seventh Pearl"
NEXT = "NEXT EPISODE"
NEXT_SUB = "Episode 2 - The Dragon Wants a Prenup"
YT_TITLE = ("【AI Drama】My Fiancée Dumped Me at the Burger Shop Because My Power Level Was 4 "
            "— She Didn't Know Her Ring Was the 7th Dragon Pearl")

CAST = {
    "KAI": ("a handsome 28-year-old Japanese-American man with an angular face, thick dark eyebrows, a small white scar through "
            "his left eyebrow, light stubble, tired dark brown eyes, thick spiky jet-black hair swept up in sharp dramatic spikes, "
            "lean athletic build, wearing a red short-sleeve polo shirt with a blank white name badge and a dark red apron"),
    "CHLOE": ("a glamorous 26-year-old white American woman with long wavy honey-blonde hair, blue eyes, perfect makeup, red lipstick, "
              "wearing a white faux-fur coat over a short black dress, diamond drop earrings"),
    "BRADLEY": ("a smug 40-year-old white British man with slicked-back dark brown hair with a sharp widow's peak, clean-shaven, "
                "square jaw, wearing a navy three-piece suit with a red tie and a high-tech gold earpiece that holds a single small "
                "transparent glowing green glass lens over his left eye only"),
    "PHAM": ("a 68-year-old bald Vietnamese man with a long thin white beard and round dark sunglasses, wearing a red "
             "short-sleeve manager shirt and a dark red apron, calm wise expression"),
}
PLACES = {
    "DINER": ("inside a small retro American burger restaurant at midnight, red and white checker floor tiles, red vinyl booths, "
              "glowing backlit menu boards with burger photos, steel kitchen counter and deep fryers behind, rain streaking down "
              "the big front windows, neon reflections"),
    "STREET": "a rainy city street at midnight, wet asphalt reflecting neon, a small corner burger restaurant",
}
LOOK = ("cinematic film still from a high-budget streaming drama series, photorealistic, shot on ARRI Alexa with a 35mm lens, "
        "shallow depth of field, moody dramatic lighting with warm neon and cool rain light, natural skin texture, "
        "sharp focus on faces, high detail, 8k, color graded")

VOICES = {
    "KAI": dict(voice="en-US-AndrewNeural", rate="-4%", pitch="-3Hz"),
    "CHLOE": dict(voice="en-US-AriaNeural", rate="+0%", pitch="+0Hz"),
    "BRADLEY": dict(voice="en-GB-RyanNeural", rate="+4%", pitch="-2Hz"),
    "PHAM": dict(voice="en-US-ChristopherNeural", rate="-12%", pitch="-10Hz"),
}

SHOTS = [
    dict(id="s01", frames=65, music="rain",
         still="wide establishing shot of STREET, a glowing red neon sign reading BURGER PLANET above the door, heavy rain, "
               "one lonely figure visible through the window",
         move="slow cinematic dolly push in toward the burger restaurant, heavy rain falling, neon sign flickering, puddles rippling",
         fx=["title"], sfx=[("thunder", 0.6)]),
    dict(id="s02", frames=81,
         still="medium shot of KAI alone mopping the checker floor in DINER, wall clock showing midnight, exhausted but smiling softly",
         move="the man slowly mops the floor, pauses, glances at a small velvet ring box photo on his phone and smiles to himself, rain on windows",
         lines=[("KAI", "Two more days. Saturday, I marry Chloe."), ("KAI", "No more night shifts. No more secrets.")]),
    dict(id="s03", frames=65,
         still="CHLOE walking in through the glass door of DINER arm in arm with BRADLEY, rain behind them, she looks cold and smug",
         move="the glamorous woman and the rich man walk in through the glass door together, rain blowing in, she tosses her hair",
         sfx=[("doorbell", 0.2)]),
    dict(id="s04", frames=49,
         still="close-up of KAI in DINER looking up surprised and happy, holding a mop",
         move="the man looks up, his face lights up with a surprised smile and he speaks",
         lines=[("KAI", "Chloe? I thought you were at your mom's?")]),
    dict(id="s05", frames=65,
         still="medium close-up of CHLOE in DINER, arms crossed, cold expression, BRADLEY's shoulder blurred beside her",
         move="the woman crosses her arms, rolls her eyes and speaks coldly, her hair moves slightly",
         lines=[("CHLOE", "Kai. I'm leaving you.")], music="sting"),
    dict(id="s06", frames=49,
         still="extreme close-up of KAI's face in DINER, heartbroken, eyes glistening, neon light on his skin",
         move="the man's face falls in shock, his eyes tremble and fill with tears, he swallows and speaks softly",
         lines=[("KAI", "We're getting married... on Saturday.")]),
    dict(id="s07", frames=65,
         still="medium shot of BRADLEY in DINER smirking, touching the frame of his gold smart glasses, the small green lens glowing brightly",
         move="the rich man smirks and taps the side of his smart glasses, the green lens lights up and flickers with data",
         lines=[("BRADLEY", "Babe, is this him? Hold on, let me scan him.")], sfx=[("scan", 1.6)]),
    dict(id="s08", reuse="s04", frames=49,
         move="the man stands still holding the mop, confused, looking at the camera",
         fx=["hud"], sfx=[("beep", 0.3), ("beep", 0.9), ("beep", 1.5)]),
    dict(id="s09", frames=81,
         still="medium shot of BRADLEY in DINER laughing loudly, head thrown back, CHLOE giggling beside him",
         move="the rich man bursts out laughing, throws his head back, wipes a tear, then points and speaks, the woman giggles",
         lines=[("BRADLEY", "Four. His power level is four."), ("BRADLEY", "Babe, my golden retriever is a twelve.")]),
    dict(id="s10", frames=65,
         still="CHLOE in DINER pulling an engagement ring with a glowing orange round gemstone off her finger, angry face",
         move="the woman pulls the engagement ring off her finger and throws it forward angrily, her fur coat sways",
         lines=[("CHLOE", "And keep your cheap ring. It doesn't even sparkle.")], sfx=[("whoosh", 2.4)]),
    dict(id="s11", frames=49,
         still="extreme macro product-style close-up of a single male hand with an open palm filling the frame, resting in the "
               "palm is a gold engagement ring set with a round glowing orange crystal orb with a small red star inside it, warm "
               "golden glow on the fingers, no faces, no people visible, dark red diner background completely blurred bokeh",
         move="the hand closes around the ring, the orange orb begins to glow brighter and pulse with light",
         sfx=[("chime", 0.5)], music="mystery"),
    dict(id="s12", frames=81,
         still="soap opera betrayal shot in DINER: in the middle ground the blonde woman CHLOE kisses the man in the navy suit "
               "BRADLEY on the lips, her arms around his neck. In the left foreground, close to camera and slightly out of focus, "
               "KAI stands alone in his red uniform, watching the two of them with a clenched jaw",
         move="the couple kisses passionately in the background while the man in the foreground clenches his jaw and slowly turns his head",
         lines=[("KAI", "Okay.")]),
    dict(id="s13", frames=65,
         still="PHAM peeking out from the steel kitchen doorway of DINER, worried, one hand raised",
         move="the old bald manager leans out of the kitchen doorway, raises a hand in warning and speaks seriously",
         lines=[("PHAM", "Kai. Breathe. Remember what we talked about."), ("PHAM", "Not in the kitchen.")]),
    dict(id="s14", frames=49,
         still="extreme close-up of KAI's clenched fist trembling, veins standing out, tiny sparks of golden light crackling "
               "around his knuckles, DINER background",
         move="the fist trembles harder, golden electric sparks crackle around the knuckles, small crumbs float upward",
         sfx=[("rumble", 0.0), ("crackle", 0.5)], fx=["shake"], music="rise"),
    dict(id="s15", frames=49,
         still="close-up of an unattended steel deep fryer in an empty fast food kitchen with nobody in the frame, the golden "
               "oil boiling violently and erupting in splashes, a fry basket rattling, salt shakers, ketchup bottles and paper "
               "cups levitating in mid-air above the steel counter, flickering ceiling light, poltergeist feeling, no people",
         move="the fryer oil boils violently, salt shakers and cups lift off the counter and float, lights flicker",
         sfx=[("sizzle", 0.0)], fx=["shake"]),
    dict(id="s16", frames=81,
         still="low angle medium shot of KAI screaming with rage in DINER, head tilted back, spiky hair rising, a faint golden "
               "glow starting around his body, papers and napkins flying",
         move="the man screams with fury, his spiky hair rises and lifts in an upward wind, golden light grows around his body, "
              "napkins and debris swirl around him, camera shakes",
         sfx=[("scream", 0.2), ("rumble", 0.0)], fx=["shake"]),
    dict(id="s17", frames=65,
         still="close-up of BRADLEY in DINER, terrified, his gold smart glasses' green lens flashing red with numbers, sparks",
         move="the rich man's face goes pale with fear, his glasses flash red and crack, sparks burst from the lens and he flinches",
         lines=[("BRADLEY", "Five hundred... nine thousand... that's not possible!")],
         sfx=[("beep", 0.2), ("beep", 0.5), ("beep", 0.8), ("pop", 2.6)], fx=["hud_up"]),
    dict(id="s18", card="47 MINUTES LATER", frames=0, dur=2.2, sfx=[("scream_far", 0.0)]),
    dict(id="s19", frames=81,
         still="CHLOE and BRADLEY sitting bored in a red vinyl booth in DINER eating french fries, his gold glasses cracked "
               "and smoking, PHAM sitting at the next table calmly eating a burger, golden light glowing from off-screen",
         move="the bored couple slowly eat french fries, the woman checks her phone, the old manager chews his burger calmly, "
              "golden light flickers on their faces",
         lines=[("CHLOE", "Is he... still doing it?"), ("PHAM", "First time is always the longest.")],
         sfx=[("scream_far", 0.0)]),
    dict(id="s20", frames=81,
         still="full body shot of KAI standing in the middle of the wrecked DINER, transformed: his spiky hair is now completely "
               "bright glowing golden blonde from root to tip and standing straight up, no black hair left, his eyes glow teal, "
               "a blazing golden fire-like energy aura surrounds his whole body, tables knocked over, debris floating, "
               "his red apron fluttering, intense calm stare",
         move="the golden energy aura blazes and swirls around the man, his golden hair glows and sways, floating debris drifts, "
              "camera slowly pushes in",
         sfx=[("aura", 0.0)], music="hero"),
    dict(id="s21", frames=81,
         still="close-up of KAI with glowing golden spiky hair and faint golden aura in DINER, calm confident slight smile, "
               "looking down at an engagement ring with a glowing orange orb in his palm",
         move="the man looks up from the ring with a calm confident smile and speaks, golden light shimmers around him",
         lines=[("KAI", "Chloe, keep the billionaire."), ("KAI", "I'll keep the ring.")]),
    dict(id="s22", frames=81,
         still="KAI opening a dented metal staff locker in the back room, inside sit six glowing orange crystal orbs each "
               "with red stars inside, golden light spilling out onto his face",
         move="the locker door swings open, six glowing orange orbs light up, a seventh orb floats from his hand to join them, "
              "the light grows blinding",
         lines=[("KAI", "I just needed the seventh one.")], sfx=[("chime", 1.2), ("rumble", 2.6)]),
    dict(id="s23", frames=81,
         still="epic wide shot of a colossal jade-green eastern dragon with glowing red eyes coiling through dark storm clouds "
               "above a rainy city skyline at night, lightning, the small burger restaurant glowing below",
         move="the colossal dragon rises and coils through the storm clouds, lightning flashes, the camera tilts up slowly",
         sfx=[("thunder", 0.2), ("roar", 1.4)], music="epic"),
    dict(id="s24", frames=65,
         still="CHLOE and BRADLEY pressed against the rain-streaked diner window looking up in terror, green light on their faces",
         move="the couple stare up through the window in terror with normal human eyes, mouths open, lightning flashes brighten "
              "the room, she grabs his arm and he steps back",
         lines=[("BRADLEY", "What... is THAT?")]),
    dict(id="s25", frames=65,
         still="medium close-up of KAI with glowing golden hair smirking confidently in DINER, apron on, green light flickering",
         move="the man gives a cocky smirk, adjusts his apron and speaks, golden hair glowing",
         lines=[("KAI", "My wedding planner.")], sfx=[("hit", 2.8)], fx=["end"]),
]
