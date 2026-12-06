"""The regular cast of SPARE: voice, size on stage, and the description the painter uses."""

# h = height on stage as a fraction of the frame in a wide shot; fly = centre height for floating characters.
# Theo, Julian and Trey share one voice on purpose: they are copies of the same man.
CAST = {
    "theo": dict(
        voice="en-GB-ThomasNeural", rate="+16%", pitch="+8Hz", h=0.66,
        look="a slim pale young man of twenty-nine with neat brown hair, worried eyebrows, a small black barcode tattoo "
             "on the side of his neck, a plain grey sweatshirt with a printed number 4 on the chest, grey joggers and "
             "white plimsolls"),
    "julian": dict(
        voice="en-GB-ThomasNeural", rate="+6%", pitch="-8Hz", h=0.68,
        look="a handsome but puffy bloated man of fifty-two with swept-back silver-brown hair, a deep orange fake tan, a "
             "smug grin, a crisp white chef's jacket worn open over a red silk shirt, gold rings, holding a big glass of "
             "red wine"),
    "trey": dict(
        voice="en-GB-ThomasNeural", rate="+8%", pitch="-14Hz", fx="jar", h=0.3, shelf=0.5,
        look="a large glass pickling jar with a metal screw lid, filled with pale blue liquid, with a man's head and no "
             "body floating inside it, the head has messy brown hair, stubble and half-closed cynical eyes, a bendy "
             "drinking straw sticking out of the lid"),
    "five": dict(
        voice="en-GB-ThomasNeural", rate="+10%", pitch="+0Hz", h=0.68,
        look="a handsome smug young man of twenty-nine with slicked-back glossy brown hair, a sly grin, raised eyebrow, a "
             "small black barcode tattoo on the side of his neck, a fitted black polo neck jumper with a printed number 5 "
             "on the chest, black trousers and shiny black boots"),
    "fivejar": dict(
        voice="en-GB-ThomasNeural", rate="+10%", pitch="+0Hz", fx="jar", h=0.3, shelf=0.5,
        look="a large glass pickling jar with a metal screw lid, filled with pale blue liquid, with a smug young man's head "
             "and no body floating inside it, the head has slicked-back glossy brown hair, a sly grin and one raised "
             "eyebrow"),
    "celeste": dict(
        voice="en-GB-SoniaNeural", rate="+6%", pitch="-8Hz", h=0.7,
        look="a tall elegant icy woman of forty-five with a sleek platinum blonde bob, sharp cheekbones, red lipstick, a "
             "white silk blouse, wide black trousers and heels, holding a martini glass"),
    "poppy": dict(
        voice="en-GB-MaisieNeural", rate="+12%", pitch="-6Hz", h=0.58,
        look="a sixteen-year-old goth girl with a black bob and a short blunt fringe, heavy black eyeliner, a red beret, "
             "round glasses, an oversized black jumper covered in badges and safety pins, a tartan skirt, ripped tights "
             "and big black boots, holding scissors and a glue stick"),
    "halloway": dict(
        voice="en-ZA-LeahNeural", rate="+12%", pitch="+0Hz", h=0.64,
        look="a cheerful woman doctor of sixty with a white crew cut, huge round pink-tinted glasses, a big smile, a "
             "pristine white lab coat, bright pink rubber gloves and a stethoscope, holding a white cool box with a red "
             "cross on it"),
    "barry": dict(
        voice="en-AU-WilliamMultilingualNeural", rate="+14%", pitch="-2Hz", h=0.58,
        look="a short stocky man of sixty with an orange fake tan, huge white veneers, thin slicked-back hair, a shiny "
             "purple suit with an open shirt and a gold chain, sunglasses pushed up on his head, holding a vape and a "
             "phone"),
    "nadia": dict(
        voice="en-GB-LibbyNeural", rate="+8%", pitch="-6Hz", h=0.64,
        look="a tattoo artist woman of thirty with a shaved head, brown skin, a nose ring, arms covered in colourful "
             "tattoos, a black vest, green combat trousers and boots, holding a tattoo machine"),
}

POSES = {
    "neutral": "standing relaxed",
    "explain": "one hand raised explaining",
    "shock": "arms thrown up in shock",
    "grump": "arms folded and frowning",
}
