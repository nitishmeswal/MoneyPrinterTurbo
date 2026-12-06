"""The regular cast of KNOWN ISSUES: voice, size on stage, and the description the painter uses."""

# h = height on stage as a fraction of the frame in a wide shot; fly = centre height for floating characters
CAST = {
    "juno": dict(
        voice="en-GB-SoniaNeural", rate="+6%", pitch="-6Hz", h=0.56,
        look="a short stocky woman in her fifties with a huge messy cloud of grey frizzy hair with a yellow pencil stuck in "
             "it, round thick glasses, tired half-closed eyes, a bright orange hi-vis safety vest over a teal cardigan, "
             "brown trousers, a leather tool belt, heavy boots, holding a white coffee mug"),
    "benny": dict(
        voice="en-GB-RyanNeural", rate="+4%", pitch="+4Hz", h=0.64,
        look="a lanky young black man of twenty-three with short curly hair, big anxious eyes, a telephone headset round "
             "his neck, a faded blue hoodie, grey jogging bottoms and white trainers"),
    "patch": dict(
        voice="en-US-AnaNeural", rate="+12%", pitch="+8Hz", fx="small", h=0.2, fly=0.42,
        look="a small floating bright yellow ball-shaped robot assistant with one single huge round eye, a tiny red bow "
             "tie under the eye, two tiny stubby arms and a little antenna, no legs"),
    "deb": dict(
        voice="en-GB-LibbyNeural", rate="+6%", pitch="-4Hz", h=0.6,
        look="a tired black woman nurse of thirty-four with her hair in a tight bun, dark bags under her eyes, green "
             "hospital scrubs, an ID lanyard, white clogs, holding a large takeaway coffee cup"),
    "todd": dict(
        voice="en-US-GuyNeural", rate="+8%", pitch="+0Hz", h=0.66,
        look="a tall confident pale man of thirty-six with slicked blond hair and a big grin, a pink polo shirt under a "
             "navy padded gilet, beige chinos, loafers with no socks, a white wireless earbud in one ear"),
    "plinth": dict(
        voice="en-GB-ThomasNeural", rate="-4%", pitch="-8Hz", h=0.74,
        look="a very tall thin office manager with a smooth blank white egg-shaped head that has only a small calm smile "
             "and two tiny dot eyes, a grey suit, an orange tie, long thin arms, holding a clipboard"),
    "abe": dict(
        voice="en-IE-ConnorNeural", rate="-6%", pitch="-10Hz", h=0.66,
        look="a tall gaunt gentle old man with a long pale face, deep-set kind eyes and thin white hair, a baggy brown "
             "cardigan with elbow patches over a black shirt, black trousers, holding a clipboard and a pen"),
    "chad": dict(
        voice="en-US-BrianNeural", rate="+10%", pitch="+2Hz", h=0.68,
        look="a broad-shouldered salesman with a deep tan, a huge white-toothed smile and swept-back shiny black hair, a "
             "shiny gold suit, a white open-collar shirt and pointed shoes, finger-gunning"),
}

POSES = {
    "neutral": "standing relaxed with arms by the sides, mouth closed",
    "explain": "one hand raised with the palm up, explaining something, eyebrows raised, mouth closed",
    "shock": "arms thrown up, eyes wide with shock, mouth closed in a small line",
    "grump": "arms folded, frowning and unimpressed, mouth closed",
}
