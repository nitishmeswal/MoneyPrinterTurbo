"""Characters of PAST DUE: specs (look + voice) and the sprite painter."""

from __future__ import annotations

from dataclasses import dataclass, field

from PIL import Image, ImageFilter, ImageOps

from gfx import INK, ORANGE, pen, shade, font

SW, SH = 80, 104       # sprite box
AX, AY = 40, 100       # feet anchor inside the box


@dataclass
class Spec:
    name: str
    sub: tuple                      # subtitle colour
    voice: str
    rate: str = "+0%"
    pitch: str = "+0Hz"
    fx: str = ""                    # "robot" | "small" | "old"
    kind: str = "human"
    skin: tuple = (224, 172, 130)
    hair: tuple = (60, 40, 30)
    style: str = "short"
    top: tuple = (80, 90, 120)
    trim: tuple | None = None
    bottom: tuple = (50, 50, 70)
    shoes: tuple = (30, 26, 34)
    leg: int = 18
    torso: int = 22
    tw: int = 16
    head: tuple = (17, 16)
    coat: int = 0
    tired: bool = False
    extra: str = ""


C = {}


def _add(key, **kw):
    C[key] = Spec(**kw)


_add("oma", name="Oma", sub=(255, 170, 90), voice="en-US-EmmaMultilingualNeural", rate="-6%", pitch="-14Hz",
     skin=(150, 100, 72), hair=(190, 190, 200), style="bun", top=(42, 74, 84), trim=ORANGE, bottom=(34, 36, 48),
     leg=14, torso=22, tw=18, head=(18, 16), coat=9, tired=True, extra="armband")
_add("tuck", name="Tuck", sub=(140, 220, 255), voice="en-US-AndrewMultilingualNeural", rate="+6%", pitch="+10Hz",
     skin=(226, 180, 140), hair=(70, 44, 30), style="curly", top=(232, 198, 60), trim=(250, 250, 240),
     bottom=(60, 70, 110), leg=24, torso=22, tw=14, head=(16, 16), extra="vest")
_add("quill", name="Quill", sub=(220, 200, 150), voice="en-GB-ThomasNeural", rate="+12%", pitch="+6Hz",
     skin=(200, 150, 100), top=(110, 84, 60), trim=(190, 40, 40), bottom=(70, 54, 44), leg=16, torso=22, tw=18,
     head=(20, 16), style="none", extra="stamp")
_add("dolly", name="Dolly", sub=(210, 160, 255), voice="en-AU-NatashaNeural", rate="-12%", pitch="-8Hz",
     skin=(170, 130, 210), hair=(250, 120, 160), style="beehive", top=(60, 130, 120), bottom=(40, 60, 70),
     leg=14, torso=20, tw=16, head=(18, 16), extra="eye3")
_add("mayor", name="Mayor Pell", sub=(255, 230, 120), voice="en-US-BrianMultilingualNeural", rate="+2%",
     skin=(240, 196, 160), hair=(250, 215, 90), style="swoop", top=(140, 40, 70), trim=(250, 215, 90),
     bottom=(40, 36, 56), leg=22, torso=24, tw=16, head=(17, 16), extra="tophat")
_add("oldmayor", name="Mayor Pell", sub=(255, 230, 120), voice="en-US-BrianMultilingualNeural", rate="-22%",
     pitch="-10Hz", fx="old", skin=(214, 186, 170), hair=(235, 235, 235), style="bald", top=(140, 40, 70),
     trim=(250, 215, 90), bottom=(40, 36, 56), leg=14, torso=20, tw=16, head=(17, 16), extra="oldhat")
_add("mabel", name="Mabel", sub=(255, 180, 200), voice="en-IE-EmilyNeural", rate="-4%", pitch="-4Hz",
     skin=(236, 200, 176), hair=(230, 230, 240), style="perm", top=(170, 90, 140), bottom=(120, 70, 110),
     leg=10, torso=22, tw=18, head=(18, 16), coat=8, extra="glasses")
_add("farmer", name="Hobb", sub=(170, 230, 140), voice="en-IE-ConnorNeural", rate="-2%", pitch="-6Hz",
     skin=(214, 160, 120), hair=(150, 90, 40), style="short", top=(70, 120, 70), bottom=(60, 80, 130),
     leg=20, torso=24, tw=20, head=(18, 16), extra="strawhat")
_add("pkid", name="Pip", sub=(255, 255, 160), voice="en-GB-MaisieNeural", rate="+6%",
     skin=(236, 190, 150), hair=(200, 70, 40), style="pigtails", top=(240, 120, 90), bottom=(70, 70, 120),
     leg=10, torso=13, tw=12, head=(16, 15))
_add("pa", name="Pa", sub=(160, 230, 170), voice="en-US-RogerNeural", rate="-2%",
     skin=(120, 190, 130), hair=(40, 80, 60), style="short", top=(180, 70, 60), bottom=(70, 80, 120),
     leg=20, torso=24, tw=20, head=(19, 17), extra="antenna")
_add("ma", name="Ma", sub=(200, 240, 160), voice="en-US-JennyNeural",
     skin=(130, 200, 140), hair=(60, 110, 80), style="bun", top=(230, 200, 90), bottom=(110, 80, 130),
     leg=14, torso=22, tw=17, head=(18, 16), coat=8, extra="antenna")
_add("kid", name="Kid", sub=(230, 255, 200), voice="en-US-AnaNeural",
     skin=(140, 210, 150), hair=(50, 100, 70), style="pigtails", top=(90, 150, 230), bottom=(60, 70, 110),
     leg=10, torso=13, tw=12, head=(16, 15), extra="antenna")
_add("auditor", name="The Auditor", sub=(200, 205, 215), voice="en-US-SteffanNeural", rate="-16%", pitch="-40Hz",
     fx="robot", kind="auditor")
_add("meter", name="Meter", sub=(255, 120, 120), voice="en-GB-MaisieNeural", rate="+4%", pitch="+30Hz", fx="small",
     kind="meter")
_add("lien", name="LIEN", sub=(160, 255, 220), voice="en-GB-SoniaNeural", rate="-4%", kind="voice")
_add("mutual", name="First Mutual", sub=(255, 255, 255), voice="en-US-AriaNeural", rate="-8%", kind="voice")
_add("cow", name="Cow", sub=(255, 255, 255), voice="en-US-RogerNeural", kind="cow")


@dataclass
class Actor:
    key: str
    x: float = 0
    y: float = 218
    face: int = 1            # 1 looks right, -1 left
    emo: str = "neutral"     # neutral happy angry sad shock smug
    pose: str = "down"       # down up point hips hold
    talk: int = 0            # mouth 0..2
    walking: bool = False
    visible: bool = True
    squash: float = 1.0
    lift: float = 0.0        # pixels above the ground (floating)
    floaty: bool = False     # bobs when lifted
    sticker: bool = False
    shadow: bool = True
    prop: str = ""           # "writ" | "sticker" | "jar"
    phase: float = 0.0
    spec: Spec = field(init=False)

    def __post_init__(self):
        self.spec = C[self.key]
        self.phase = (sum(map(ord, self.key)) % 7) * 0.37


def _outline(im: Image.Image) -> Image.Image:
    a = im.split()[3]
    fat = a.filter(ImageFilter.MaxFilter(3))
    out = Image.new("RGBA", im.size, INK + (0,))
    out.putalpha(fat)
    out.alpha_composite(im)
    return out


def _hair(d, sp, hx, hy, hw, hh):
    c, st = sp.hair, sp.style
    dk = shade(c, 0.75)
    if st in ("none", "bald"):
        if st == "bald":
            d.rectangle([hx, hy + 5, hx + 2, hy + 9], fill=c)
        return
    d.rectangle([hx, hy - 1, hx + hw, hy + 4], fill=c)             # cap
    d.rectangle([hx, hy + 4, hx + 3, hy + 9], fill=c)              # back of head
    if st == "bun":
        d.ellipse([hx - 5, hy - 4, hx + 3, hy + 4], fill=c)
        d.point((hx - 2, hy), fill=dk)
    elif st == "curly":
        for i in range(0, hw + 2, 4):
            d.ellipse([hx + i - 2, hy - 5, hx + i + 3, hy + 1], fill=c)
        d.ellipse([hx - 3, hy + 1, hx + 2, hy + 7], fill=c)
    elif st == "swoop":
        d.polygon([(hx - 1, hy + 2), (hx + hw + 4, hy - 1), (hx + hw + 1, hy - 6), (hx + 3, hy - 5)], fill=c)
        d.line([hx + 4, hy - 3, hx + hw, hy - 3], fill=shade(c, 1.4))
    elif st == "beehive":
        d.rounded_rectangle([hx - 1, hy - 14, hx + hw - 1, hy + 4], radius=5, fill=c)
        for yy in (hy - 10, hy - 5, hy):
            d.line([hx + 1, yy, hx + hw - 3, yy], fill=dk)
    elif st == "perm":
        for i in range(-2, hw + 2, 4):
            d.ellipse([hx + i - 1, hy - 4, hx + i + 4, hy + 2], fill=c)
        d.ellipse([hx - 3, hy + 2, hx + 2, hy + 9], fill=c)
    elif st == "pigtails":
        d.ellipse([hx - 6, hy + 2, hx, hy + 9], fill=c)
        d.rectangle([hx - 2, hy + 2, hx, hy + 4], fill=ORANGE)
    else:
        d.line([hx, hy - 1, hx + hw, hy - 1], fill=dk)


def _face(d, a, hx, hy, hw, hh, t):
    sp, emo = a.spec, a.emo
    ex1, ex2 = hx + int(hw * 0.42), hx + int(hw * 0.78)
    ey = hy + int(hh * 0.42)
    blink = ((t + a.phase * 3) % 3.7) < 0.12
    wide = emo == "shock"
    for ex in (ex1, ex2):
        if blink and not wide:
            d.line([ex, ey + 1, ex + 1, ey + 1], fill=INK)
        elif wide:
            d.rectangle([ex - 1, ey - 1, ex + 2, ey + 3], fill=(250, 250, 250))
            d.rectangle([ex, ey, ex + 1, ey + 1], fill=INK)
        elif emo == "happy":
            d.line([ex - 1, ey + 1, ex, ey], fill=INK)
            d.line([ex, ey, ex + 2, ey + 1], fill=INK)
        else:
            d.rectangle([ex, ey - 1, ex + 1, ey + 2], fill=INK)
            d.point((ex + 1, ey - 1), fill=(250, 250, 250))
    if sp.tired and emo not in ("shock", "happy"):
        for ex in (ex1, ex2):
            d.line([ex - 1, ey + 4, ex + 2, ey + 4], fill=shade(sp.skin, 0.7))
            d.line([ex - 1, ey - 2, ex + 2, ey - 2], fill=shade(sp.skin, 0.62))  # heavy lids
    brow = shade(sp.hair, 0.6) if sp.style not in ("none",) else INK
    by = ey - 4
    if emo == "angry":
        d.line([ex1 - 1, by, ex1 + 2, by + 2], fill=brow)
        d.line([ex2 - 1, by + 2, ex2 + 2, by], fill=brow)
    elif emo == "sad":
        d.line([ex1 - 1, by + 2, ex1 + 2, by], fill=brow)
        d.line([ex2 - 1, by, ex2 + 2, by + 2], fill=brow)
    elif emo == "shock":
        d.line([ex1 - 1, by - 2, ex1 + 2, by - 2], fill=brow)
        d.line([ex2 - 1, by - 2, ex2 + 2, by - 2], fill=brow)
    elif emo == "smug":
        d.line([ex1 - 1, by + 1, ex1 + 2, by + 1], fill=brow)
        d.line([ex2 - 1, by - 1, ex2 + 2, by], fill=brow)
    # nose
    d.point((hx + hw, ey + 3), fill=shade(sp.skin, 0.8))
    d.line([hx + hw - 1, ey + 4, hx + hw, ey + 4], fill=shade(sp.skin, 0.8))
    # mouth
    mx0, mx1 = ex1, ex2 + 1
    my = hy + hh - 4
    lip = shade(sp.skin, 0.45)
    if a.talk >= 2:
        d.rectangle([mx0, my - 1, mx1, my + 2], fill=INK)
        d.line([mx0 + 1, my + 2, mx1 - 1, my + 2], fill=(190, 60, 70))
    elif a.talk == 1:
        d.rectangle([mx0 + 1, my, mx1 - 1, my + 1], fill=INK)
    elif emo == "shock":
        d.rectangle([mx0 + 1, my - 1, mx0 + 3, my + 2], fill=INK)
    elif emo in ("happy", "smug"):
        d.line([mx0, my, mx1, my], fill=lip)
        d.point((mx1 + 1, my - 1), fill=lip)
        if emo == "happy":
            d.point((mx0 - 1, my - 1), fill=lip)
    elif emo in ("sad", "angry"):
        d.line([mx0, my, mx1, my], fill=lip)
        d.point((mx0 - 1, my + 1), fill=lip)
        d.point((mx1 + 1, my + 1), fill=lip)
    else:
        d.line([mx0, my, mx1, my], fill=lip)


def _human(a: Actor, t: float) -> Image.Image:
    sp = a.spec
    im = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = pen(im)
    walk = a.walking
    step = int(t * 7) % 2 if walk else 0
    breath = step if walk else int(t * 1.4 + a.phase) % 2
    foot, cx = AY, AX
    hip = foot - sp.leg
    sh_y = hip - sp.torso + breath
    hw, hh = sp.head
    tw = sp.tw
    # legs
    for i, lx in enumerate((cx - tw // 2 + 1, cx + tw // 2 - 5)):
        lift = 2 if (walk and step == i) else 0
        fwd = 0
        if walk:
            fwd = (3 if i == step else -2)
        d.rectangle([lx + fwd, hip - 1, lx + fwd + 4, foot - 3 - lift], fill=sp.bottom)
        d.rectangle([lx + fwd, foot - 2 - lift, lx + fwd + 6, foot - lift], fill=sp.shoes)
    # back arm
    arm = shade(sp.top, 0.82)
    if a.pose == "up":
        d.rectangle([cx - tw // 2 - 3, sh_y - 12, cx - tw // 2, sh_y + 4], fill=arm)
        d.rectangle([cx - tw // 2 - 3, sh_y - 15, cx - tw // 2, sh_y - 12], fill=sp.skin)
    else:
        d.rectangle([cx - tw // 2 - 3, sh_y + 2, cx - tw // 2, sh_y + 15], fill=arm)
        d.rectangle([cx - tw // 2 - 3, sh_y + 15, cx - tw // 2, sh_y + 18], fill=sp.skin)
    # torso (+ coat)
    d.rectangle([cx - tw // 2, sh_y, cx + tw // 2, hip + sp.coat], fill=sp.top)
    d.rectangle([cx - tw // 2, sh_y, cx - tw // 2 + 2, hip + sp.coat], fill=shade(sp.top, 0.8))
    if sp.coat:
        d.line([cx + 2, sh_y + 4, cx + 2, hip + sp.coat], fill=shade(sp.top, 0.7))
    if sp.extra == "vest":
        d.rectangle([cx - tw // 2, sh_y + 9, cx + tw // 2, sh_y + 11], fill=sp.trim)
        d.rectangle([cx - tw // 2, sh_y + 15, cx + tw // 2, sh_y + 17], fill=sp.trim)
        d.rectangle([cx + 1, sh_y, cx + 3, hip], fill=shade(sp.top, 0.75))
    if sp.extra in ("tophat", "oldhat"):
        d.line([cx - tw // 2, sh_y + 2, cx + tw // 2, sh_y + 14], fill=sp.trim, width=2)  # sash
    if sp.extra == "stamp":
        d.rectangle([cx + 2, sh_y + 2, cx + 4, sh_y + 12], fill=sp.trim)  # tie
    # head
    hx = cx - hw // 2 + 2
    hy = sh_y - hh - 1
    d.rectangle([cx - 1, sh_y - 2, cx + 4, sh_y], fill=shade(sp.skin, 0.8))  # neck
    if sp.extra == "stamp":
        wood = (150, 100, 60)
        d.rectangle([hx - 1, hy + 4, hx + hw + 1, hy + hh], fill=(196, 170, 130))     # stamp block (face)
        d.rectangle([hx - 1, hy + hh - 2, hx + hw + 1, hy + hh], fill=sp.trim)        # inked rubber
        d.rectangle([hx + 2, hy + 1, hx + hw - 2, hy + 4], fill=shade(wood, 0.8))     # collar
        d.rectangle([hx + hw // 2 - 2, hy - 4, hx + hw // 2 + 2, hy + 1], fill=wood)  # short handle
        d.rounded_rectangle([hx + hw // 2 - 7, hy - 10, hx + hw // 2 + 7, hy - 4], radius=2, fill=wood)  # flat knob
        d.line([hx + hw // 2 - 5, hy - 9, hx + hw // 2 + 3, hy - 9], fill=shade(wood, 1.4))
        _face(d, a, hx, hy + 3, hw, hh - 3, t)
    else:
        d.rounded_rectangle([hx, hy, hx + hw, hy + hh], radius=3, fill=sp.skin)
        d.rectangle([hx, hy + 3, hx + 1, hy + hh - 3], fill=shade(sp.skin, 0.85))
        _hair(d, sp, hx, hy, hw, hh)
        _face(d, a, hx, hy, hw, hh, t)
    ex = sp.extra
    if ex == "antenna":
        d.line([hx + hw // 2, hy - 1, hx + hw // 2, hy - 7], fill=shade(sp.skin, 0.7))
        d.ellipse([hx + hw // 2 - 2, hy - 10, hx + hw // 2 + 2, hy - 6], fill=(250, 230, 120))
    elif ex == "eye3":
        d.rectangle([hx + hw // 2 + 1, hy + 1, hx + hw // 2 + 4, hy + 3], fill=(250, 250, 250))
        d.point((hx + hw // 2 + 3, hy + 2), fill=INK)
    elif ex == "glasses":
        ey = hy + int(hh * 0.42)
        d.rectangle([hx + 5, ey - 2, hx + 10, ey + 3], outline=(60, 60, 80))
        d.rectangle([hx + 12, ey - 2, hx + 17, ey + 3], outline=(60, 60, 80))
    elif ex == "strawhat":
        d.rectangle([hx - 4, hy - 1, hx + hw + 5, hy + 1], fill=(226, 196, 110))
        d.rectangle([hx + 1, hy - 6, hx + hw - 1, hy - 1], fill=(236, 206, 120))
    elif ex == "tophat":
        d.rectangle([hx - 2, hy - 3, hx + hw + 3, hy - 1], fill=INK)
        d.rectangle([hx + 1, hy - 15, hx + hw - 1, hy - 3], fill=(40, 36, 56))
        d.rectangle([hx + 1, hy - 6, hx + hw - 1, hy - 4], fill=sp.trim)
    elif ex == "oldhat":
        d.rectangle([hx - 3, hy + 2, hx + hw + 4, hy + 4], fill=INK)      # hat too big, slipped down
        d.rectangle([hx, hy - 10, hx + hw, hy + 2], fill=(40, 36, 56))
        d.rectangle([hx, hy - 1, hx + hw, hy + 1], fill=sp.trim)
        d.polygon([(hx + 6, hy + hh - 2), (hx + hw, hy + hh - 2), (hx + hw - 3, hy + hh + 9)], fill=(240, 240, 240))  # beard
    elif ex == "armband":
        pass
    # front arm
    fx = cx + tw // 2
    if a.pose == "point":
        d.rectangle([fx - 1, sh_y + 3, fx + 12, sh_y + 6], fill=sp.top)
        d.rectangle([fx + 12, sh_y + 3, fx + 15, sh_y + 6], fill=sp.skin)
    elif a.pose == "up":
        d.rectangle([fx, sh_y - 12, fx + 3, sh_y + 4], fill=sp.top)
        d.rectangle([fx, sh_y - 15, fx + 3, sh_y - 12], fill=sp.skin)
    elif a.pose == "hips":
        d.rectangle([fx, sh_y + 2, fx + 5, sh_y + 5], fill=sp.top)
        d.rectangle([fx + 3, sh_y + 5, fx + 6, sh_y + 11], fill=sp.top)
        d.rectangle([fx, sh_y + 11, fx + 4, sh_y + 13], fill=sp.skin)
    elif a.pose == "hold":
        d.rectangle([fx, sh_y + 2, fx + 3, sh_y + 10], fill=sp.top)
        d.rectangle([fx + 1, sh_y + 8, fx + 9, sh_y + 11], fill=sp.top)
        d.rectangle([fx + 9, sh_y + 8, fx + 12, sh_y + 11], fill=sp.skin)
    else:
        d.rectangle([fx, sh_y + 2, fx + 3, sh_y + 15], fill=sp.top)
        d.rectangle([fx, sh_y + 15, fx + 3, sh_y + 18], fill=sp.skin)
    if ex == "armband":
        if a.pose in ("down", "hold", "hips"):
            d.rectangle([fx, sh_y + 5, fx + 3, sh_y + 7], fill=ORANGE)
        elif a.pose == "point":
            d.rectangle([fx + 3, sh_y + 3, fx + 5, sh_y + 6], fill=ORANGE)
    # prop in the front hand
    if a.prop and a.pose in ("hold", "point"):
        px = fx + (16 if a.pose == "point" else 13)
        py = sh_y + (4 if a.pose == "point" else 9)
        if a.prop == "writ":
            d.rectangle([px - 2, py - 8, px + 6, py + 4], fill=(236, 226, 200))
            for yy in range(py - 6, py + 3, 2):
                d.line([px, yy, px + 4, yy], fill=(150, 140, 120))
            d.rectangle([px + 2, py + 1, px + 5, py + 3], fill=ORANGE)
        elif a.prop == "sticker":
            d.rectangle([px - 1, py - 4, px + 8, py + 1], fill=ORANGE)
            d.line([px + 1, py - 2, px + 6, py - 2], fill=INK)
        elif a.prop == "jar":
            d.rectangle([px, py - 7, px + 6, py + 2], fill=(190, 225, 235))
            d.rectangle([px, py - 8, px + 6, py - 7], fill=(120, 90, 60))
            d.rectangle([px + 1, py - 2, px + 5, py + 1], fill=(255, 220, 120))
    if a.sticker:
        d.rectangle([hx + 3, hy + 1, hx + hw - 2, hy + 5], fill=ORANGE)
        d.line([hx + 5, hy + 3, hx + hw - 4, hy + 3], fill=INK)
    return im


def _auditor(a: Actor, t: float) -> Image.Image:
    im = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = pen(im)
    cx = AX
    robe, dk = (120, 124, 136), (84, 88, 100)
    sway = int(t * 1.2) % 2
    d.polygon([(cx - 9, 34), (cx + 9, 34), (cx + 15, AY - 6 + sway), (cx - 15, AY - 6 + sway)], fill=robe)
    d.polygon([(cx - 9, 34), (cx - 3, 34), (cx - 8, AY - 6 + sway), (cx - 15, AY - 6 + sway)], fill=dk)
    for i in range(-14, 15, 6):                                     # ragged hem
        d.polygon([(cx + i, AY - 6 + sway), (cx + i + 6, AY - 6 + sway), (cx + i + 3, AY - 1)], fill=robe)
    d.rectangle([cx - 13, 36, cx - 10, 62], fill=dk)                # sleeves
    d.rectangle([cx + 10, 36, cx + 13, 62], fill=dk)
    # calculator head
    d.rectangle([cx - 10, 6, cx + 10, 33], fill=(60, 62, 72))
    d.rectangle([cx - 8, 8, cx + 8, 14], fill=(170, 210, 150))      # display
    num = "".join(str((int(t * 9) * 7 + i * 3) % 10) for i in range(2)) if a.talk else "00"
    d.text((cx + 8, 8), num, font=font("Silkscreen", 8), fill=(30, 60, 30), anchor="ra")
    for r in range(3):
        for c_ in range(4):
            lit = a.talk and ((int(t * 12) + r * 4 + c_) % 5 == 0)
            col = ORANGE if (c_ == 3) else (200, 200, 210)
            if lit:
                col = (255, 255, 255)
            d.rectangle([cx - 8 + c_ * 4, 17 + r * 5, cx - 6 + c_ * 4, 19 + r * 5], fill=col)
    return im


def _meter(a: Actor, t: float) -> Image.Image:
    im = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = pen(im)
    cx = AX
    hop = 1 if (a.talk and int(t * 10) % 2) else 0
    d.rectangle([cx - 1, AY - 14, cx + 1, AY - 3], fill=(130, 130, 140))          # pole
    d.rectangle([cx - 5, AY - 3, cx + 5, AY], fill=(90, 90, 100))                 # wheels base
    d.point((cx - 4, AY), fill=INK)
    d.point((cx + 4, AY), fill=INK)
    d.rounded_rectangle([cx - 6, AY - 28 - hop, cx + 6, AY - 14 - hop], radius=3, fill=(200, 60, 60))
    d.rectangle([cx - 4, AY - 25 - hop, cx + 4, AY - 20 - hop], fill=(230, 240, 220))
    eye = INK if not (((t + 1) % 3.1) < 0.12) else (230, 240, 220)
    d.point((cx - 2, AY - 23 - hop), fill=eye)
    d.point((cx + 2, AY - 23 - hop), fill=eye)
    if a.talk:
        d.line([cx - 1, AY - 21 - hop, cx + 1, AY - 21 - hop], fill=INK)
    d.rectangle([cx - 1, AY - 18 - hop, cx + 1, AY - 16 - hop], fill=(60, 20, 20))  # coin slot
    if a.sticker:
        d.rectangle([cx - 5, AY - 19 - hop, cx + 5, AY - 15 - hop], fill=ORANGE)
    return im


def _cow(a: Actor, t: float) -> Image.Image:
    im = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = pen(im)
    cx = AX
    w = (240, 236, 226)
    d.rectangle([cx - 16, AY - 24, cx + 12, AY - 9], fill=w)
    d.rectangle([cx - 12, AY - 22, cx - 5, AY - 16], fill=INK)
    d.rectangle([cx + 1, AY - 17, cx + 7, AY - 11], fill=INK)
    for lx in (cx - 15, cx - 9, cx + 4, cx + 9):
        d.rectangle([lx, AY - 9, lx + 2, AY], fill=w)
        d.rectangle([lx, AY - 2, lx + 2, AY], fill=(60, 50, 50))
    d.rectangle([cx + 10, AY - 30, cx + 20, AY - 19], fill=w)        # head
    d.rectangle([cx + 16, AY - 24, cx + 21, AY - 19], fill=(240, 180, 180))
    d.point((cx + 14, AY - 27), fill=INK)
    d.point((cx + 12, AY - 31), fill=(200, 190, 160))
    d.point((cx + 18, AY - 31), fill=(200, 190, 160))
    d.rectangle([cx - 4, AY - 8, cx, AY - 6], fill=(240, 180, 180))  # udder
    d.line([cx - 17, AY - 23, cx - 19, AY - 14], fill=w)
    return im


def sprite(a: Actor, t: float) -> Image.Image:
    """RGBA sprite with outline, feet at (AX, AY) for squash == 1."""
    kind = a.spec.kind
    if kind == "auditor":
        im = _auditor(a, t)
    elif kind == "meter":
        im = _meter(a, t)
    elif kind == "cow":
        im = _cow(a, t)
    else:
        im = _human(a, t)
    im = _outline(im)
    if a.face < 0:
        im = ImageOps.mirror(im)
    if a.squash != 1.0:
        nh = max(8, int(SH * a.squash))
        nw = int(SW * (1 + (1 - a.squash) * 0.35))
        sq = im.resize((nw, nh), Image.NEAREST)
        out = Image.new("RGBA", (SW + 40, SH), (0, 0, 0, 0))
        out.paste(sq, ((SW + 40 - nw) // 2, SH - nh - (SH - AY) + int((SH - AY) * a.squash)))
        return out
    return im


def paste(dst: Image.Image, a: Actor, t: float, shadows: bool = True):
    if not a.visible or a.spec.kind == "voice":
        return
    im = sprite(a, t)
    lift = a.lift + (2 * ((int(t * 2 + a.phase) % 2)) if (a.floaty and a.lift > 3) else 0)
    x = int(round(a.x)) - im.width // 2
    y = int(round(a.y - lift)) - AY
    if shadows and a.shadow:
        d = pen(dst)
        sw = max(4, int((a.spec.tw + 8) * (1 - min(0.7, a.lift / 160))))
        if a.spec.kind == "auditor":
            sw = 16
        yy = int(a.y)
        base = dst.crop((int(a.x) - sw, yy - 2, int(a.x) + sw + 1, yy + 3))
        dark = Image.eval(base, lambda v: int(v * 0.6))
        m = Image.new("L", base.size, 0)
        pen(m).ellipse([0, 0, base.width - 1, base.height - 1], fill=255)
        dst.paste(dark, (int(a.x) - sw, yy - 2), m)
    dst.paste(im, (x, y), im)
