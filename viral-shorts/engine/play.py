"""Interactive (play-along) shorts: the viewer pauses, counts or remembers, then scores themself.

Every moving thing is computed here per frame (marker x, needle angle, zone state), so what a
viewer sees on the frame they pause is exactly what the "green for N frames" counts were made from.
Each day draws its twists from its own seed, so no two days play the same.

    python viral-shorts/engine/play.py i01-levels-d1 i04-reaction-d2
"""

from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import FPS, TL, load_spec, sound, write_data  # noqa: E402


def F(t: float) -> int:
    return int(round(t * FPS))


def tri(u: float) -> float:
    u %= 2.0
    return u if u < 1 else 2 - u


def done(spec: dict, tl: TL, payload: dict, P: float, payoff: list[str]) -> dict:
    data = {"id": spec["id"], "engine": "play", "format": spec["format"], "spec": spec, "fps": FPS, "frames": F(tl.sec),
            "steps": tl.steps, "payoffAt": round(P, 3), "payoff": payoff, **payload}
    write_data(spec["id"], data)
    sound(spec, tl, P)
    return data


BAR_L, BAR_R = 130, 806  # horizontal bar track (x), inside the right safe edge


# ------------------------------------------------------------------ I1 stop green: 10 levels

def levels(spec, rng):
    n, day = 10, spec["day"]
    intro, run, hold = 0.5, 2.3, 0.6
    tl = TL(1.6 + n * (intro + run + hold) + 4.0)
    tl.step(0.2, 1.6, "Pause on green", "10 levels · every level is faster")
    t = 1.6
    out = []
    for k in range(n):
        q = k / (n - 1)
        speed = (0.55 + q * (1.75 + 0.12 * day)) * spec.get("speedMul", 1.0)
        w0 = max(7.0, 150 * (1 - q) ** 1.5 + 7)
        moving = k >= 4 and rng.random() < 0.45 + 0.1 * day
        shrink = k == n - 1 or (k >= 6 and rng.random() < 0.3)
        for _ in range(200):
            c0 = rng.uniform(BAR_L + w0 / 2 + 30, BAR_R - w0 / 2 - 30)
            amp = rng.uniform(70, 200) if moving else 0.0
            zf, ph = rng.uniform(0.25, 0.5), rng.uniform(0, 2 * math.pi)
            start = rng.random()
            f0, f1 = F(t + intro), F(t + intro + run)
            xs, cs, ws, green = [], [], [], 0
            for f in range(f0, f1):
                tau = (f - f0) / FPS
                x = BAR_L + (BAR_R - BAR_L) * tri(start + speed * tau)
                w = w0 * (1 - 0.6 * tau / run) if shrink else w0
                c = min(BAR_R - w / 2, max(BAR_L + w / 2, c0 + amp * math.sin(2 * math.pi * zf * tau + ph)))
                xs.append(round(x, 1))
                cs.append(round(c, 1))
                ws.append(round(w, 1))
                green += abs(x - c) <= w / 2
            if 1 <= green <= max(2, int(40 * (1 - q) ** 1.2) + 2):
                break
        out.append({"f0": f0, "f1": f1, "fh": F(t + intro + run + hold), "x": xs, "c": cs, "w": ws, "green": green, "speed": round(speed, 2), "moving": moving, "shrink": shrink})
        tl.cue(t, "bell", 67 + 2 * k, gain=0.28)
        u = 0
        while u < run:
            tl.cue(t + intro + u, "tick", gain=0.1)
            u += 1 / max(1e-3, 2 * speed)
        tl.cue(t + intro + run, "pop", gain=0.3)
        t += intro + run + hold
    P = t + 0.2
    tl.cue(P, "sting", 64, 2, gain=0.7)
    return done(spec, tl, {"levels": out}, P, ["WHAT LEVEL?", "comment the level you reached"])


# ------------------------------------------------------------------ I2 stop green: fake-out (dial)

TRICK_LABEL = {"none": "NO TRICK THIS TIME", "jump": "IT JUMPED!", "flicker": "IT FLASHED RED!", "reverse": "IT REVERSED!",
               "shrink": "IT SHRANK!", "burst": "SPEED BURST!", "decoy": "WRONG GREEN!"}


def fakeout(spec, rng):
    day = spec["day"]
    pool = ["jump", "flicker", "reverse", "shrink", "burst", "decoy"]
    rng.shuffle(pool)
    tricks = ["none"] + pool[:3] + [rng.choice(["none", pool[3], pool[4]])]
    intro, run, hold = 0.7, 4.0, 1.0
    tl = TL(1.6 + len(tricks) * (intro + run + hold) + 4.0)
    tl.step(0.2, 1.6, "Pause on green", "don't get tricked")
    t = 1.6
    out = []
    for k, trick in enumerate(tricks):
        s = 0.55 + 0.12 * k + 0.04 * day
        w0 = 26 - 2.5 * k
        c = rng.uniform(-55, 55)
        zones = [[c, w0, 0]]
        if trick == "decoy":
            c2 = -c if abs(c) > 25 else (c + 60 if c < 0 else c - 60)
            zones.append([c2, w0, 0])
        phi, d = rng.uniform(-0.3, 0.3), 1
        cool, jumps, flips = 0.0, 0, 0
        red_until = -1.0
        decoyed = False
        f0, f1 = F(t + intro), F(t + intro + run)
        ang, zs, green = [], [], 0
        prev = 80 * math.sin(phi)
        for f in range(f0, f1):
            tau = (f - f0) / FPS
            sp = s * (2.4 if trick == "burst" and tau > 1.7 else 1)
            phi += d * 2 * math.pi * sp / FPS
            a = 80 * math.sin(phi)
            moving = a - prev
            prev = a
            z0 = zones[0]
            near = abs(a - z0[0]) - z0[1] / 2
            if trick == "jump" and tau > 0.8 and near < 12 and tau > cool and jumps < 2 and (z0[0] - a) * moving > 0:
                for _ in range(50):
                    nc = rng.uniform(-70, 70)
                    if abs(nc - a) > 55:
                        break
                z0[0] = nc
                jumps += 1
                cool = tau + 0.5
                tl.cue((f) / FPS, "whoosh", gain=0.25)
            if trick == "reverse" and tau > 0.6 and 0 < near < 9 and tau > cool and flips < 3 and (z0[0] - a) * moving > 0:
                d = -d
                flips += 1
                cool = tau + 0.7
            if trick == "flicker" and near < 16 and tau > cool:
                red_until = tau + 0.35
                cool = tau + 1.0
            if trick == "shrink":
                z0[1] = w0 * (1 - 0.78 * tau / run)
            state0 = 1 if (trick == "flicker" and tau < red_until) else 0
            row = [round(z0[0], 2), round(z0[1], 2), state0]
            if trick == "decoy":
                # the second green is the fake: it turns red the moment the needle reaches it
                z1 = zones[1]
                if not decoyed and abs(a - z1[0]) < z1[1] / 2 + 6:
                    decoyed = True
                row += [round(z1[0], 2), round(z1[1], 2), 1 if decoyed else 0]
            ang.append(round(a, 2))
            zs.append(row)
            green += abs(a - row[0]) <= row[1] / 2 and row[2] == 0
        out.append({"f0": f0, "f1": f1, "fh": F(t + intro + run + hold), "ang": ang, "z": zs, "trick": trick, "label": TRICK_LABEL[trick], "green": green})
        tl.cue(t, "bell", 69 + 2 * k, gain=0.28)
        tl.cue(t + intro + run, "buzz" if trick != "none" else "pop", gain=0.3)
        t += intro + run + hold
    P = t + 0.2
    tl.cue(P, "sting", 62, 2, gain=0.7)
    return done(spec, tl, {"rounds": out}, P, ["DID IT TRICK YOU?", "comment the round that got you"])


# ------------------------------------------------------------------ I3 stop green x2

def double(spec, rng):
    day = spec["day"]
    nr = 3 if day < 4 else 4
    intro, run, hold = 0.7, 4.4, 1.6
    tl = TL(1.6 + nr * (intro + run + hold) + 4.0)
    tl.step(0.2, 1.6, "Pause with BOTH on green", "two bars · one pause")
    t = 1.6
    out = []
    for k in range(nr):
        f0, f1 = F(t + intro), F(t + intro + run)
        n = f1 - f0
        best = None
        for _ in range(4000):
            s1 = (rng.uniform(0.6, 1.0) + 0.18 * k) * spec.get("speedMul", 1.0)
            s2 = s1 * rng.uniform(1.25, 1.9)
            st1, st2 = rng.random(), rng.random()
            w1 = rng.uniform(70, 110) - 12 * k
            w2 = rng.uniform(60, 100) - 12 * k
            c1 = rng.uniform(BAR_L + w1 / 2 + 20, BAR_R - w1 / 2 - 20)
            c2 = rng.uniform(BAR_L + w2 / 2 + 20, BAR_R - w2 / 2 - 20)
            x1 = [BAR_L + (BAR_R - BAR_L) * tri(st1 + s1 * i / FPS) for i in range(n)]
            x2 = [BAR_L + (BAR_R - BAR_L) * tri(st2 + s2 * i / FPS) for i in range(n)]
            g1 = [abs(x - c1) <= w1 / 2 for x in x1]
            g2 = [abs(x - c2) <= w2 / 2 for x in x2]
            both = [i for i in range(n) if g1[i] and g2[i]]
            if 1 <= len(both) <= 4 and sum(g1) >= 8 and sum(g2) >= 8 and both[0] > n * 0.3:
                best = (x1, x2, c1, w1, c2, w2, both)
                break
        x1, x2, c1, w1, c2, w2, both = best
        out.append({"f0": f0, "f1": f1, "fh": F(t + intro + run + hold), "x1": [round(v, 1) for v in x1], "x2": [round(v, 1) for v in x2],
                    "c1": round(c1, 1), "w1": round(w1, 1), "c2": round(c2, 1), "w2": round(w2, 1), "both": both})
        tl.cue(t, "bell", 67 + 3 * k, gain=0.28)
        for i in both:
            tl.cue((f0 + i) / FPS, "tick", gain=0.25)
        tl.cue(t + intro + run + 0.15, "ding", gain=0.35)
        t += intro + run + hold
    P = t + 0.2
    tl.cue(P, "sting", 64, 2, gain=0.7)
    return done(spec, tl, {"rounds": out}, P, ["BOTH ON GREEN?", "comment if you got one"])


# ------------------------------------------------------------------ I4 reaction timer

def reaction(spec, rng):
    day = spec["day"]
    nr = 5
    waits = [rng.uniform(1.4, 3.6) for _ in range(nr)]
    waits[rng.randrange(1, nr)] = rng.uniform(0.55, 0.8)  # one round is a surprise sprint
    waits[rng.randrange(1, nr)] = rng.uniform(4.2, 5.2)  # one makes you wait
    tot = 1.6 + sum(w + 0.5 + 1.3 + 0.8 for w in waits) + 4.0
    tl = TL(tot)
    tl.step(0.2, 1.6, "Pause the moment it turns GREEN", "your paused frame shows your time")
    t = 1.6
    out = []
    kinds = ["yellow", "word", "blue", "flash"]
    for k, w in enumerate(waits):
        f0 = F(t + 0.5)
        fg = F(t + 0.5 + w)
        fakes = []
        if k >= 1 and w > 1.2 and rng.random() < 0.35 + 0.15 * k + 0.05 * day:
            at = rng.uniform(0.5, w - 0.5)
            kind = kinds[(k + day) % len(kinds)] if rng.random() < 0.6 else rng.choice(kinds)
            fakes.append([F(t + 0.5 + at), F(t + 0.5 + at + 0.3), kind])
            tl.cue(t + 0.5 + at, "flip", gain=0.4)
        f1 = F(t + 0.5 + w + 1.3)
        fh = F(t + 0.5 + w + 1.3 + 0.8)
        out.append({"f0": f0, "fg": fg, "f1": f1, "fh": fh, "fakes": fakes})
        tl.cue(t, "bell", 64 + 2 * k, gain=0.25)
        tl.cue(fg / FPS, "kick", gain=0.6)
        tl.cue(fg / FPS, "ding", gain=0.3)
        t += 0.5 + w + 1.3 + 0.8
    P = t + 0.2
    tl.cue(P, "sting", 64, 2, gain=0.7)
    return done(spec, tl, {"rounds": out}, P, ["COMMENT YOUR MS", "your best round"])


# ------------------------------------------------------------------ I5 pressure gauge

def gauge(spec, rng):
    day = spec["day"]
    nr = 4
    tl = TL(60)
    tl.step(0.2, 1.6, "Pause in the MAX band", "miss it and the boiler blows")
    t = 1.6
    out = []
    for k in range(nr):
        bw = max(1.6, 7.5 - 1.7 * k - 0.3 * day)
        b0 = rng.uniform(72, 90 - bw)
        rate = 14 + 6 * k + 1.5 * day
        fake = rng.random() < 0.55 and k > 0
        f0 = F(t + 0.6)
        v, vs, f = 0.0, [], f0
        dipped = False
        dip_t = None
        tau = 0.0
        while v < 100:
            tau = (f - f0) / FPS
            r = rate * (1 + 0.55 * tau)
            if fake and not dipped and v > b0 - rng.uniform(6, 12):
                dipped, dip_t = True, tau
            if dip_t is not None and tau - dip_t < 0.7:
                r = -rate * 1.4
            v = max(0.0, v + r / FPS + 0.9 * math.sin(tau * 23 + k) / FPS * 20 * 0.1)
            vs.append(round(min(100.0, v), 2))
            f += 1
        fb = f
        inband = sum(1 for x in vs if b0 <= x <= b0 + bw)
        f1 = fb + F(1.3)
        out.append({"f0": f0, "fb": fb, "f1": f1, "fh": f1 + F(0.5), "v": vs, "b0": round(b0, 2), "bw": round(bw, 2), "inband": inband, "fake": fake})
        tl.cue(t, "bell", 64 + 2 * k, gain=0.25)
        tl.cue(f0 / FPS, "riser", gain=0.25)
        tl.cue(fb / FPS, "crash", gain=0.8)
        tl.cue(fb / FPS, "thud", gain=0.9)
        tl.cue(fb / FPS + 0.05, "crack", gain=0.6)
        t = (f1 + F(0.5)) / FPS
    P = t + 0.2
    tl.sec = P + 4.0
    tl.cue(P, "sting", 62, 2, gain=0.7)
    return done(spec, tl, {"rounds": out}, P, ["DID YOU SAVE IT?", "comment the round you stopped"])


# ------------------------------------------------------------------ I6 stroop: rule switch / I7 arrow stroop

COLS = ["RED", "BLUE", "GREEN", "YELLOW", "PURPLE"]
RULE_TEXT = {"ink": "Say the COLOUR", "word": "Say the WORD", "card": "Say the CARD colour", "arrow": "Say where the ARROW points", "aword": "Now say the WORD"}


def stroop_rules(spec, rng):
    day = spec["day"]
    rules = ["ink", "word", "card"]
    if day > 1:
        rng.shuffle(rules)
        if rules[0] == "card":
            rules[0], rules[1] = rules[1], rules[0]
    per = 7 + (day >= 3)
    total_words = per * len(rules)
    t = 1.6
    words, banners = [], []
    tl = TL(80)
    tl.step(0.2, 1.6, "Say it out loud", "the rule will change")
    i = 0
    for ri, rule in enumerate(rules):
        banners.append({"f": F(t), "f1": F(t + 1.5), "rule": rule, "text": RULE_TEXT[rule], "n": ri + 1})
        tl.cue(t, "whoosh", gain=0.4)
        tl.cue(t + 0.1, "bell", 72 + 3 * ri, gain=0.35)
        t += 1.6
        for _ in range(per):
            gap = 1.05 - 0.48 * i / (total_words - 1) - 0.03 * day
            word = rng.choice(COLS)
            ink = rng.choice([c for c in COLS if c != word])
            card = rng.choice([c for c in COLS if c not in (word, ink)]) if rule == "card" else None
            words.append({"f": F(t), "word": word, "ink": ink, "card": card, "rule": rule})
            tl.cue(t, "tick", gain=0.25)
            t += gap
            i += 1
    P = t + 0.3
    tl.sec = P + 4.0
    tl.cue(P, "sting", 64, 2, gain=0.7)
    return done(spec, tl, {"words": words, "banners": banners}, P, ["HOW FAR DID YOU GET?", f"comment your score out of {len(words)}"])


DIRS = ["LEFT", "RIGHT", "UP", "DOWN"]


def arrow_stroop(spec, rng):
    day = spec["day"]
    n = 20 + 2 * (day >= 3)
    t = 1.6
    items, banners = [], []
    tl = TL(80)
    tl.step(0.2, 1.6, "Say it out loud", "don't trust your eyes")
    switch = n // 2 + rng.randint(-2, 2)
    for i in range(n):
        if i == 0 or i == switch:
            rule = "arrow" if i == 0 else "aword"
            banners.append({"f": F(t), "f1": F(t + 1.5), "rule": rule, "text": RULE_TEXT[rule], "n": 1 if i == 0 else 2})
            tl.cue(t, "whoosh", gain=0.4)
            t += 1.6
        d = rng.choice(DIRS)
        word = rng.choice([x for x in DIRS if x != d]) if rng.random() < 0.82 else d
        # Simon effect: the arrow often sits on the side its word names
        off = {"LEFT": (-200, 0), "RIGHT": (200, 0), "UP": (0, -150), "DOWN": (0, 150)}[word if rng.random() < 0.6 else rng.choice(DIRS)]
        items.append({"f": F(t), "dir": d, "word": word, "dx": off[0], "dy": off[1], "rule": "arrow" if i < switch else "aword"})
        tl.cue(t, "tick", gain=0.25)
        t += 1.0 - 0.45 * i / (n - 1) - 0.03 * day
    P = t + 0.3
    tl.sec = P + 4.0
    tl.cue(P, "sting", 64, 2, gain=0.7)
    return done(spec, tl, {"items": items, "banners": banners}, P, ["HOW FAR DID YOU GET?", f"comment your score out of {n}"])


# ------------------------------------------------------------------ I8 colour vision test

def vision(spec, rng):
    day = spec["day"]
    n = 12
    show, rev = 2.0 - 0.05 * day, 0.6
    tl = TL(1.6 + n * (show + rev) + 4.0)
    tl.step(0.2, 1.6, "Find the different square", "12 levels · 2 seconds each")
    t = 1.6
    out = []
    for k in range(n):
        g = 2 + min(5, (k + 1) // 2)
        dl = max(1.6, 16 * 0.79 ** k - 0.4 * day)
        hue = rng.uniform(0, 360)
        sat = rng.uniform(55, 80)
        light = rng.uniform(45, 60)
        odd = [rng.randrange(g), rng.randrange(g)]
        out.append({"f0": F(t), "fr": F(t + show), "f1": F(t + show + rev), "g": g, "h": round(hue, 1), "s": round(sat, 1), "l": round(light, 1),
                    "dl": round(dl * (1 if rng.random() < 0.5 else -1), 2), "odd": odd})
        tl.cue(t, "flip", gain=0.35)
        tl.cue(t + show, "ding", gain=0.3)
        t += show + rev
    P = t + 0.2
    tl.cue(P, "sting", 64, 2, gain=0.7)
    return done(spec, tl, {"levels": out}, P, ["WHAT LEVEL?", "comment the level you reached"])


# ------------------------------------------------------------------ I9 what changed?

CHANGES = [("wall", "THE HOUSE CHANGED COLOUR"), ("tree", "THE TREE DISAPPEARED"), ("window", "A WINDOW VANISHED"),
           ("roof", "THE ROOF CHANGED COLOUR"), ("sun", "THE SUN WENT DOWN"), ("fence", "THE FENCE DISAPPEARED"), ("door", "THE DOOR MOVED")]


def changed(spec, rng):
    day = spec["day"]
    kind, label = CHANGES[(day - 1 + spec.get("shift", 0)) % len(CHANGES)]
    scene = {
        "hx": round(rng.uniform(300, 520)), "hw": round(rng.uniform(300, 360)), "wall": rng.choice(["#E76F51", "#2A9D8F", "#F4A261", "#4C8DF0", "#E9C46A"]),
        "roof": rng.choice(["#6D2E46", "#264653", "#8D5524", "#3D405B"]), "treeL": rng.random() < 0.5, "clouds": rng.randint(2, 4),
        "sky": rng.choice([["#8ECAE6", "#CDEFFF"], ["#9BD3F2", "#E8F6FF"], ["#A0C4FF", "#E2ECFF"]]), "seed": rng.randint(0, 9999),
    }
    alt = {"wall": rng.choice([c for c in ["#E76F51", "#2A9D8F", "#4C8DF0", "#9B5DE5", "#43AA8B"] if c != scene["wall"]]),
           "roof": rng.choice([c for c in ["#C1121F", "#2D6A4F", "#1D3557", "#E9C46A"] if c != scene["roof"]])}
    t0, t1 = 2.2, 17.2
    tl = TL(30)
    tl.step(0.2, 2.2, "Watch closely", "something is going to change")
    tq = t1 + 0.4
    tr0 = tq + 1.8
    tr1 = tr0 + 4.2
    tl.step(tq, tr0, "Did you notice?", "")
    for k in range(int((t1 - t0) // 1.2)):
        tl.cue(t0 + 1.2 * k, "note", 57 + [0, 3, 7, 10][k % 4], "marimba", gain=0.12)
    tl.cue(tq, "riser", gain=0.35)
    for k in range(6):
        tl.cue(tr0 + 0.7 * k, "flip", gain=0.4)
    P = tr1
    tl.sec = P + 4.2
    tl.cue(P, "sting", 62, 2, gain=0.7)
    return done(spec, tl, {"scene": scene, "alt": alt, "change": kind, "label": label, "f0": F(t0), "f1": F(t1), "fr0": F(tr0), "fr1": F(tr1)}, P,
                ["DID YOU SEE IT?", "be honest in the comments"])


# ------------------------------------------------------------------ I10 count the gold flash

def gold(spec, rng):
    day = spec["day"]
    rounds = [(14, 0.38), (20, 0.29), (26, 0.22)]
    t = 1.6
    tl = TL(80)
    tl.step(0.2, 1.6, "Count the GOLD flashes", "not the orange ones")
    out = []
    for k, (length, gap) in enumerate(rounds):
        gap -= 0.01 * day
        ng = rng.randint(4, 6) + k + (day >= 3)
        seq = ["gold"] * ng + ["amber"] * rng.randint(2 + k, 4 + k) + ["o"] * (length - ng - (2 + k))
        seq = seq[:length]
        rng.shuffle(seq)
        n_gold = seq.count("gold")
        t += 0.9
        fl = []
        last = -1
        for s in seq:
            cell = rng.choice([c for c in range(9) if c != last])
            last = cell
            col = 0 if s == "gold" else 1 if s == "amber" else rng.randint(2, 5)
            fl.append([F(t), F(t + gap * 0.8), cell, col])
            tl.cue(t, "note", 72 if col == 0 else 67 if col == 1 else 60 + 2 * col, "marimba", gain=0.2)
            t += gap
        fa = F(t + 0.3)
        out.append({"f0": fl[0][0] - F(0.9), "fa": fa, "fh": F(t + 2.0), "fl": fl, "n": n_gold})
        tl.cue(t + 0.3, "ding", gain=0.4)
        t += 2.0
    P = t + 0.2
    tl.sec = P + 4.0
    tl.cue(P, "sting", 64, 2, gain=0.7)
    return done(spec, tl, {"rounds": out}, P, ["HOW MANY DID YOU GET?", "comment your 3 numbers"])


# ------------------------------------------------------------------ I11 memory path

def _walk(rng, n):
    for _ in range(500):
        p = [(rng.randrange(5), rng.randrange(5))]
        while len(p) < n:
            r, c = p[-1]
            nb = [(r + dr, c + dc) for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= r + dr < 5 and 0 <= c + dc < 5 and (r + dr, c + dc) not in p]
            if not nb:
                break
            p.append(rng.choice(nb))
        if len(p) == n:
            return p
    raise SystemExit("no path")


def _decoy(rng, path):
    """Change one step of the path into a different valid route of the same length."""
    for _ in range(500):
        i = rng.randrange(1, len(path))
        head = path[:i]
        q = list(head)
        while len(q) < len(path):
            r, c = q[-1]
            nb = [(r + dr, c + dc) for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= r + dr < 5 and 0 <= c + dc < 5 and (r + dr, c + dc) not in q]
            if not nb:
                break
            q.append(rng.choice(nb))
        if len(q) == len(path) and q != path:
            return q
    return list(reversed(path))


def memory_path(spec, rng):
    day = spec["day"]
    lens = [5 + day // 3, 7 + day // 3, 9 + day // 2]
    t = 1.6
    tl = TL(90)
    tl.step(0.2, 1.6, "Remember the path", "then pick A, B, C or D")
    out = []
    for k, L in enumerate(lens):
        path = _walk(rng, L)
        opts = [path]
        while len(opts) < 4:
            d = _decoy(rng, path)
            if d not in opts:
                opts.append(d)
        rng.shuffle(opts)
        correct = opts.index(path)
        f0 = F(t)
        step = 0.24 - 0.02 * k
        for i in range(L):
            tl.cue(t + 0.5 + i * step, "note", 60 + [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24][i % 11], "marimba", gain=0.25)
        fo = F(t + 0.5 + L * step + 0.9)
        frev = fo + F(3.6)
        tl.cue(frev / FPS, "ding", gain=0.4)
        out.append({"f0": f0, "fs": F(t + 0.5), "step": round(step, 3), "fo": fo, "fr": frev, "fh": frev + F(1.2), "path": [list(x) for x in path],
                    "opts": [[list(x) for x in o] for o in opts], "correct": correct})
        t = (frev + F(1.2)) / FPS
    P = t + 0.2
    tl.sec = P + 4.0
    tl.cue(P, "sting", 64, 2, gain=0.7)
    return done(spec, tl, {"rounds": out}, P, ["HOW MANY RIGHT?", "comment your score out of 3"])


# ------------------------------------------------------------------ I12 pause in the hoop

def hoop(spec, rng):
    day = spec["day"]
    nr = 5
    t = 1.6
    tl = TL(80)
    tl.step(0.2, 1.6, "Pause when the ball is IN the hoop", "it's only inside for a few frames")
    out = []
    for k in range(nr):
        for _ in range(5000):
            g = 1800 + 500 * k + 150 * day
            bx = rng.uniform(260, 680)
            hy = rng.uniform(820, 1020)
            R, r = 92 - 4 * k, 34
            amp = rng.uniform(150, 260)
            om = rng.uniform(1.2, 2.0) + 0.45 * k
            ph = rng.uniform(0, 2 * math.pi)
            hc = rng.uniform(330, 600)
            y0 = 520
            by, hx, inside = [], [], []
            i = 0
            while True:
                tau = i / FPS
                y = y0 + 0.5 * g * tau * tau
                x = hc + amp * math.sin(om * tau + ph)
                by.append(round(y, 1))
                hx.append(round(x, 1))
                if math.hypot(bx - x, y - hy) < R - r:
                    inside.append(i)
                if y > 1420:
                    break
                i += 1
            fall = len(by) / FPS
            if 1 <= len(inside) <= 5 and fall > 0.55:
                break
        wait = rng.uniform(0.6, 1.6)
        f0 = F(t + wait)
        out.append({"fp": F(t), "f0": f0, "by": by, "bx": round(bx, 1), "hx": hx, "hy": round(hy, 1), "R": R, "r": r, "inside": inside, "fh": f0 + len(by) + F(1.4)})
        tl.cue(t, "bell", 66 + 2 * k, gain=0.25)
        tl.cue(f0 / FPS, "whoosh", gain=0.35)
        tl.cue((f0 + inside[0]) / FPS, "tick", gain=0.35)
        tl.cue((f0 + len(by)) / FPS, "thud", gain=0.5)
        t = (f0 + len(by) + F(1.4)) / FPS
    P = t + 0.2
    tl.sec = P + 4.0
    tl.cue(P, "sting", 64, 2, gain=0.7)
    return done(spec, tl, {"rounds": out}, P, ["HOW MANY DID YOU GET?", "comment your score out of 5"])


# ------------------------------------------------------------------ I13 speed read

READS = [
    ("Seven grey owls sat on the old red fence before the storm", "How many owls?", ["Five", "Seven", "Nine"], 1),
    ("The baker sold forty lemon cakes to a man in a blue hat", "What colour was the hat?", ["Blue", "Green", "Red"], 0),
    ("A tiny turtle crossed the bridge at exactly nine fifteen", "What time?", ["8:50", "9:15", "9:50"], 1),
    ("Mia found a silver key under the third step of the attic", "Which step?", ["Second", "Third", "Fourth"], 1),
    ("The train to Oslo left platform six with twelve dogs on board", "Which platform?", ["Six", "Nine", "Twelve"], 0),
    ("Three purple balloons floated over the school roof on Friday", "Which day?", ["Monday", "Thursday", "Friday"], 2),
    ("The chef dropped eight eggs while singing in the kitchen", "How many eggs?", ["Six", "Eight", "Ten"], 1),
    ("Our neighbour painted his front door bright orange last spring", "What colour door?", ["Yellow", "Orange", "Red"], 1),
    ("A pilot named Leo flew over the desert carrying ninety parcels", "How many parcels?", ["Nineteen", "Ninety", "Nine"], 1),
    ("The museum guard counted fifty two paintings before closing", "How many paintings?", ["52", "25", "42"], 0),
    ("Every morning the old fisherman catches two fish and one crab", "How many crabs?", ["One", "Two", "Three"], 0),
    ("Zara parked her green bike next to the tallest oak tree", "Next to which tree?", ["Pine", "Oak", "Birch"], 1),
    ("The robot cleaned eleven windows and then fell asleep at noon", "When did it sleep?", ["Midnight", "Noon", "Sunrise"], 1),
    ("A lost penguin waddled into the cinema during the second film", "Which film?", ["First", "Second", "Third"], 1),
    ("The fox hid four golden coins inside a hollow log by the river", "Where were the coins?", ["Under a rock", "In a hollow log", "In a nest"], 1),
]


def speed_read(spec, rng):
    day = spec["day"]
    wpms = [300, 600, 900] if day <= 3 else [400, 800, 1200]
    picks = READS[(day - 1) * 3:(day - 1) * 3 + 3]
    t = 1.6
    tl = TL(90)
    tl.step(0.2, 1.6, "Read every word", "then answer the question")
    out = []
    for k, ((sent, q, opts, ans), wpm) in enumerate(zip(picks, wpms)):
        tl.cue(t, "bell", 67 + 3 * k, gain=0.3)
        f0 = F(t)
        t += 1.0
        dt = 60 / wpm
        words = []
        for w in sent.split():
            words.append([F(t), w])
            tl.cue(t, "tick", gain=0.12)
            t += dt
        fq = F(t + 0.3)
        fr = fq + F(3.4)
        tl.cue(fr / FPS, "ding", gain=0.4)
        out.append({"f0": f0, "words": words, "wend": F(t), "wpm": wpm, "fq": fq, "q": q, "opts": opts, "correct": ans, "fr": fr, "fh": fr + F(1.3)})
        t = (fr + F(1.3)) / FPS
    P = t + 0.2
    tl.sec = P + 4.0
    tl.cue(P, "sting", 64, 2, gain=0.7)
    return done(spec, tl, {"rounds": out}, P, ["ALL 3 RIGHT?", "comment your score out of 3"])


# ------------------------------------------------------------------ I14 stare at the dot

SCENES = ["beach", "balloons", "fruit", "rainbow", "lighthouse"]


def stare(spec, rng):
    day = spec["day"]
    scene = SCENES[(day - 1) % len(SCENES)]
    t0, ts = 2.2, 20.2
    tl = TL(32)
    tl.step(0.2, 2.2, "Stare at the dot", "don't move your eyes for 18 seconds")
    for k in range(18):
        tl.cue(t0 + k, "tick", gain=0.18 + 0.01 * k)
    tl.cue(ts, "whoosh", gain=0.5)
    tl.cue(ts + 0.05, "sparkle", gain=0.4)
    P = ts + 6.0
    tl.sec = P + 4.0
    tl.cue(P, "sting", 64, 2, gain=0.6)
    return done(spec, tl, {"scene": scene, "f0": F(t0), "fs": F(ts)}, P, ["DID YOU SEE COLOUR?", "it was black and white"])


FORMATS = {"levels": levels, "fakeout": fakeout, "double": double, "reaction": reaction, "gauge": gauge, "stroop-rules": stroop_rules,
           "arrow-stroop": arrow_stroop, "vision": vision, "changed": changed, "gold": gold, "memory-path": memory_path, "hoop": hoop,
           "speed-read": speed_read, "stare": stare}


def build(spec: dict) -> dict:
    rng = random.Random(spec["seed0"])
    d = FORMATS[spec["format"]](spec, rng)
    print(f"{spec['id']}: {spec['format']} {d['frames'] / FPS:.1f}s, payoff at {d['payoffAt']}s")
    return d


if __name__ == "__main__":
    for v in sys.argv[1:]:
        build(load_spec(v))
