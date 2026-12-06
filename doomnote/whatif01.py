"""DOOM NOTE: WHAT IF... (volume 1). Six sketches.   python doomnote/whatif01.py [info | stills out.png t1 t2 ...]"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "engine"))

import art  # noqa: E402
from film import Film, cli  # noqa: E402

X, Y = art.PW / 2, art.PH * 0.44


def cu(key, emo="neutral", s=1.5, prop="", x=X, y=Y, flip=False):
    return dict(key=key, x=x, y=y, s=s, emo=emo, prop=prop, flip=flip)


def ecu(key, emo):
    """Eyes fill the frame."""
    return dict(key=key, x=X, y=art.PH * 0.5, s=3.2, emo=emo)


def pair(a, ea, b, eb, pa="", pb=""):
    return [dict(key=a, x=art.PW * 0.27, y=Y, s=1.0, emo=ea, prop=pa),
            dict(key=b, x=art.PW * 0.73, y=Y, s=1.0, emo=eb, prop=pb, flip=True)]


def make() -> Film:
    f = Film("whatif-01")

    s = f.shot("card", cam=(1.0, 1.08), music="dread", flash=True, head="DOOM NOTE", text="what if...")
    s.sfx("sting", 0.6).hold(3.4)

    # ------------------------------------------------------------ 1. terms and conditions
    f.card("the notebook had\nterms and conditions?", vo="What if the notebook had terms and conditions?")
    s = f.shot("room", [cu("kai", "think", prop="note")], cam=(1.0, 1.1), music="dread")
    s.hold(0.8)
    s.say("kai", "A notebook that ends anyone whose name is written inside it.", inner=True)
    s.say("kai", "With this... I can cleanse the world.", inner=True, emo="smirk")
    s = f.shot("void", [cu("kai", "evil", s=1.8)], light="red", cam=(1.0, 1.14), music="epic", flash=True)
    s.sfx("hit", 0.7)
    s.say("kai", "I will become the god of a new world!", fx="lines", shake=5)
    s = f.shot("room", [cu("mort", "dead", s=1.25, prop="note")], cam=(1.04, 1.0), music="comedy")
    s.say("mort", "Great. Love the energy. Initial here, here, and here.")
    s = f.shot("room", [cu("kai", "shock", prop="note")], cam=(1.0, 1.04))
    s.say("kai", "What?")
    s = f.shot("room", [cu("mort", "dead", s=1.25, prop="note")], cam=(1.0, 1.05))
    s.say("mort", "It's a subscription. The first three names are free. After that, it's nine ninety-nine a month.")
    s = f.shot("room", [cu("kai", "angry", prop="note")], cam=(1.0, 1.04))
    s.say("kai", "I'm seventeen. I don't have nine ninety-nine a month.")
    s = f.shot("room", [cu("mort", "smirk", s=1.25, prop="note")], cam=(1.0, 1.05))
    s.say("mort", "There's a student plan. It only works on substitute teachers.")
    s = f.shot("void", [ecu("kai", "evil")], light="red", cam=(1.0, 1.1), music="epic", col="red")
    s.say("kai", "A god... on the student plan.", inner=True, fx="lines")
    s = f.shot("room", [cu("mort", "dead", s=1.25, prop="note")], cam=(1.0, 1.04), music="comedy")
    s.say("mort", "Also, you can't cancel online. You have to call. And we don't have a phone.", gap=0.7)

    # ------------------------------------------------------------ 2. handwriting
    f.card("he had terrible\nhandwriting?", vo="What if he had terrible handwriting?")
    s = f.shot("room", [cu("kai", "evil", prop="pen")], light="red", cam=(1.0, 1.1), music="epic", flash=True)
    s.say("kai", "Criminal number one. Your time... is up!", fx="lines")
    s = f.shot("page", cam=(1.12, 1.0), music="epic", seed=2)
    s.sfx("scratch", 0.6).hold(1.6)
    s = f.shot("void", [ecu("kai", "smirk")], cam=(1.0, 1.08), col="blue")
    s.say("kai", "Forty seconds. Thirty-nine. Thirty-eight.", inner=True)
    s = f.shot("room", [cu("mort", "think", s=1.25)], cam=(1.0, 1.06), music="comedy")
    s.say("mort", "Sorry. Is that a V, or a K?")
    s = f.shot("room", [cu("kai", "angry", prop="pen")], cam=(1.0, 1.04))
    s.say("kai", "It's cursive.")
    s = f.shot("room", [cu("mort", "dead", s=1.25)], cam=(1.0, 1.04))
    s.say("mort", "Nobody has died of cursive since nineteen ninety-four.")
    s = f.shot("room", [cu("kai", "yell", prop="pen")], cam=(1.0, 1.06))
    s.say("kai", "It clearly says Victor Graves!", shake=3)
    s = f.shot("page", cam=(1.0, 1.1), seed=2, label="Vector Gravy ?")
    s.say("mort", "It says... Vector Gravy.")
    s = f.shot("room", [cu("kai", "angry", prop="pen")], cam=(1.0, 1.04))
    s.say("kai", "There is nobody on Earth named Vector Gravy.", gap=0.9)
    s.sfx("bell", 0.6).hold(1.5, emos=dict(kai="shock"))
    s = f.shot("room", [cu("mort", "smirk", s=1.25)], cam=(1.0, 1.1), music="none")
    s.say("mort", "There was.", gap=1.0)

    # ------------------------------------------------------------ 3. the detective just asks
    f.card("the detective\njust asked?", vo="What if the detective just asked?")
    s = f.shot("hq", [cu("zed", "dead", prop="pickle")], cam=(1.0, 1.08), music="dread")
    s.say("zed", "The killer is a student. Top of his class. Lives in this district. Eats dramatically.")
    s = f.shot("void", pair("zed", "dead", "kai", "neutral", pa="pickle"), cam=(1.0, 1.05), col="blue")
    s.say("zed", "Kai. Are you the killer?", gap=0.6)
    s = f.shot("void", [ecu("kai", "panic")], cam=(1.0, 1.12), music="epic", col="blue", flash=True)
    s.sfx("hit", 0.6)
    s.say("kai", "He knows. No. He can't know. It's a trap.", inner=True, fx="lines", shake=4)
    s.say("kai", "If I say no too fast, I'm guilty. If I say no too slow, I'm guilty.", inner=True)
    s.say("kai", "I must say no... at a perfectly average speed.", inner=True, emos=dict(kai="evil"), light="red")
    s = f.shot("void", [cu("kai", "smirk", s=1.6)], cam=(1.0, 1.03), music="none", col="blue")
    s.hold(0.7).say("kai", "Yes.", gap=1.3)
    s.say("kai", "...I said the wrong one.", inner=True, emo="panic")
    s = f.shot("hq", [cu("zed", "dead", prop="pickle")], cam=(1.0, 1.05), music="comedy")
    s.say("zed", "Huh. That usually takes thirty-seven episodes.")
    s.say("zed", "Could you say it once more? Into the pickle.", gap=0.8)

    # ------------------------------------------------------------ 4. the potato chip
    f.card("it was just a snack?", vo="What if it was just a snack?")
    s = f.shot("room", [cu("kai", "evil", prop="pen")], light="red", cam=(1.0, 1.08), music="epic", flash=True)
    s.say("kai", "I solve equations with my right hand... and with my left...", fx="lines")
    s = f.shot("void", [ecu("kai", "evil")], light="red", cam=(1.0, 1.15), col="red")
    s.say("kai", "I'll take a potato chip...", fx="lines")
    s = f.shot("room", [cu("kai", "yell", prop="chip", s=1.7)], light="red", cam=(1.0, 1.16), flash=True)
    s.sfx("hit", 0.8)
    s.say("kai", "AND EAT IT!", fx="lines", shake=8, spoken="And eat it!")
    s.sfx("crunch", 0.8).hold(0.7)
    s = f.shot("door", cam=(1.1, 1.0), music="none", flash=True)
    s.sfx("door", 0.6).hold(0.6)
    s.say("mom", "Why are you screaming at the chips?")
    s = f.shot("room", [cu("kai", "shock", prop="chip")], cam=(1.0, 1.03))
    s.say("kai", "I'm studying.")
    s = f.shot("door", cam=(1.0, 1.06), music="comedy")
    s.say("mom", "You have been narrating your snacks for an hour. Your father is worried.")
    s = f.shot("void", [ecu("kai", "smirk")], cam=(1.0, 1.08), col="blue")
    s.say("kai", "She suspects nothing.", inner=True)
    s = f.shot("door", cam=(1.0, 1.04))
    s.say("mom", "I can hear that too, sweetie. You're just whispering it.", gap=0.8)

    # ------------------------------------------------------------ 5. timesheet
    f.card("the death spirit was\njust there for work?", vo="What if the death spirit was just there for work?")
    s = f.shot("room", [cu("mort", "dead", s=1.25, prop="note")], cam=(1.0, 1.05), music="comedy")
    s.say("mort", "Okay. End of month. I need a category for every name. Justice, personal, or ego.")
    s = f.shot("room", [cu("kai", "smirk")], cam=(1.0, 1.06))
    s.say("kai", "Justice. All of them. I am justice.")
    s = f.shot("room", [cu("mort", "think", s=1.25, prop="note")], cam=(1.0, 1.04))
    s.say("mort", "This one is the guy who beat you at tennis.")
    s = f.shot("room", [cu("kai", "sad")], cam=(1.0, 1.04))
    s.hold(0.5).say("kai", "...Ego.")
    s = f.shot("room", [cu("mort", "think", s=1.25, prop="note")], cam=(1.0, 1.04))
    s.say("mort", "This one's a barista.")
    s = f.shot("room", [cu("kai", "angry")], cam=(1.0, 1.06))
    s.say("kai", "He wrote 'Kyle' on my cup.")
    s = f.shot("room", [cu("mort", "dead", s=1.25, prop="note")], cam=(1.0, 1.04))
    s.say("mort", "And this one just says... Monday.")
    s = f.shot("void", [cu("kai", "evil", s=1.9)], light="red", cam=(1.0, 1.14), music="epic", flash=True)
    s.say("kai", "Monday knows what it did.", fx="lines", gap=0.8)

    # ------------------------------------------------------------ 6. coffee
    f.card("the two geniuses\nwent for coffee?", vo="What if the two geniuses went for coffee?")
    s = f.shot("cafe", pair("kai", "think", "zed", "dead", pa="cup", pb="pickle"), cam=(1.0, 1.04), music="comedy")
    s.hold(1.2)
    s = f.shot("void", [ecu("kai", "think")], cam=(1.0, 1.08), music="dread", col="blue")
    s.say("kai", "He ordered a latte. He wants me to think he's relaxed. So I'll order a latte. No. That's exactly what he expects.", inner=True)
    s = f.shot("void", [ecu("zed", "dead")], cam=(1.0, 1.08), col="green")
    s.say("zed", "He's hesitating. Only a killer hesitates over milk.", inner=True)
    s = f.shot("cafe", [cu("bar", "dead", s=1.4)], cam=(1.0, 1.03), music="none")
    s.say("bar", "Do you want a receipt?")
    s = f.shot("void", [ecu("kai", "panic")], cam=(1.0, 1.14), music="epic", col="blue", flash=True)
    s.say("kai", "A receipt. Proof that I was here. An alibi... or a trap!", inner=True, fx="lines", shake=4)
    s = f.shot("void", [ecu("zed", "shock")], cam=(1.0, 1.14), col="green", flash=True)
    s.say("zed", "If he takes the receipt, he's guilty. If he doesn't, he's twice as guilty.", inner=True, fx="lines", shake=4)
    s = f.shot("cafe", [cu("bar", "dead", s=1.4)], cam=(1.0, 1.03), music="none")
    s.say("bar", "It's a yes or a no.")
    s = f.shot("void", [cu("kai", "yell", s=1.8)], light="red", cam=(1.0, 1.12), music="epic", flash=True)
    s.say("kai", "That's exactly what he'd want me to say!", fx="lines", shake=6)
    s = f.shot("void", [cu("zed", "yell", s=1.8)], light="red", cam=(1.0, 1.12), flash=True, col="green")
    s.say("zed", "That's exactly what he'd want me to say!", fx="lines", shake=6)
    s = f.shot("cafe", [cu("bar", "dead", s=1.4, prop="note")], cam=(1.0, 1.1), music="none")
    s.hold(0.8).say("bar", "I'm writing both of your names down.", gap=0.6)
    s.sfx("bell", 0.7).hold(1.6, emos=dict(bar="smirk"))

    s = f.shot("card", cam=(1.0, 1.06), music="dread", flash=True, head="DOOM NOTE", text="what if...   volume one")
    s.sfx("sting", 0.5).hold(4.0)
    return f


if __name__ == "__main__":
    cli(make)
