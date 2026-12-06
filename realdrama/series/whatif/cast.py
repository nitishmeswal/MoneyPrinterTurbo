"""DEXTER: WHAT IF? cast sheet: one clean portrait per identity = the face references (REFS) for every episode."""
from whatif import common as C

ENGINE = "ltx"
TITLE = "DEXTER: WHAT IF? cast"
EP = "cast"
NEXT = NEXT_SUB = ""
ASPECT = C.ASPECT
STILL_SIZE = (896, 1152)
CAST, TAG, VOICE, PLACES, AMBIENCE = C.CAST, C.TAG, C.VOICE, C.PLACES, C.AMBIENCE
LOOK = ("photorealistic close-up portrait photograph, 85mm lens, soft even studio light, natural skin texture with visible "
        "pores, realistic hair strands, true-to-life proportions, sharp focus on the eyes")
SHOTS = [dict(id=f"c{i + 1:03d}", still=f"head and shoulders portrait of {t} alone, facing the camera straight on, a calm "
                                        f"neutral expression, plain softly lit medium grey studio backdrop")
         for i, t in enumerate(C._CAST_IDS)]
RAW_ROOT = C.RAW_ROOT
