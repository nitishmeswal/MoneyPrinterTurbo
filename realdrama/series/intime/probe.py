"""Hinglish probe (run.py probe): does LTX-2.5 speak Hinglish better from Devanagari or from romanized prompt text?
Same still, same line; s001/s003 prompt in Devanagari, s002/s004 in Hinglish. Whisper (large-v3-turbo, language hi)
scores all four against the script (Devanagari, or the Hinglish if Whisper writes Latin) -> spoken.json.
Also the first look at the watch-head characters (Mohan, Maa) in the reference style."""
from intime import common as C

ENGINE = "ltx"
TITLE, EP, NEXT, NEXT_SUB = "TIME HI PAISA HAI probe", "probe", "", ""
FRAME, ASPECT, STILL_SIZE = C.FRAME, C.ASPECT, C.STILL_SIZE
IMG_STRENGTH, IMG_COMPRESSION, REALISM, END_CARD, AUTOTRIM = C.IMG_STRENGTH, C.IMG_COMPRESSION, C.REALISM, 1.0, False
LANG, WHISPER_PROMPT, RAW_ROOT, SUBTITLES = C.LANG, C.WHISPER_PROMPT, C.RAW_ROOT, C.SUBTITLES
CAST, TAG, VOICE, PLACES, AMBIENCE, LOOK = C.CAST, C.TAG, C.VOICE, C.PLACES, C.AMBIENCE, C.LOOK
AV_OPENING, ACTING, REALISM_TAIL = C.AV_OPENING, C.ACTING, C.REALISM_TAIL
PROMPT_NAME, REFS, IDENTITY, OFFSCREEN, NEG_STILL = C.PROMPT_NAME, {}, {}, (), ""

_R = ("माँ, सब की घड़ी खुल गई... मेरी क्यों नहीं? बोलो ना, माँ!", "Maa, sab ki ghadi khul gayi... meri kyun nahi? Bolo na, Maa!")
_M = ("कल वो तुझे पिघला देंगे... अब तुझे सच बताना पड़ेगा, मेरे लाल।",
      "Kal woh tujhe pighla denge... ab tujhe sach batana padega, mere laal.")
_STILL = ("medium shot of {t} alone in CHAWL, from the waist up in a vertical frame with empty space above the head, "
          "{e}, looking off to the right of the frame toward someone")
_PUSH = " The camera slowly pushes in toward {t}."
SHOTS = [
    dict(id="s001", place="CHAWL", still=_STILL.format(t="MOHAN", e="heartbroken, eyes wet"),
         act="MOHAN says the line, hurt and close to tears." + _PUSH.format(t="MOHAN"),
         lines=[("MOHAN", _R[0], "hurt, close to tears")], subs=[_R[1]], sec=6),
    dict(id="s002", reuse="s001", place="CHAWL", act="MOHAN says the line, hurt and close to tears." + _PUSH.format(t="MOHAN"),
         lines=[("MOHAN", _R[0], "hurt, close to tears")], subs=[_R[1]], say=[_R[1]], sec=6),
    dict(id="s003", place="CHAWL", still=_STILL.format(t="MAA", e="crying, big tears running down the dial"),
         act="MAA says the line, crying and trembling." + _PUSH.format(t="MAA"), lines=[("MAA", _M[0], "crying, trembling")],
         subs=[_M[1]], sec=6),
    dict(id="s004", reuse="s003", place="CHAWL", act="MAA says the line, crying and trembling." + _PUSH.format(t="MAA"),
         lines=[("MAA", _M[0], "crying, trembling")], subs=[_M[1]], say=[_M[1]], sec=6),
]
