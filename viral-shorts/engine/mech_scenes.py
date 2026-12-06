"""The 16 physics mechanism formats. Each builder runs real seeds through mech.World and writes the best.

Layout: the machine lives in x 50..886 (right 15% stays clear for the app buttons) and y 420..1420
(title above, caption below). Every count on screen (balls, survivors, tons, bins) is read off the sim.
"""

from __future__ import annotations

import math

import pymunk

from mech import BALL, FPS, HAZ, KILL, SENSOR, WALL, GATE, World, search, write

DYN, KIN = pymunk.Body.DYNAMIC, pymunk.Body.KINEMATIC
X0, X1, CX = 56, 880, 468
COLS = [("RED", "#E63946"), ("BLUE", "#1D7CF2"), ("GREEN", "#2ECC71"), ("YELLOW", "#FFD166"), ("PURPLE", "#9B5DE5"),
        ("ORANGE", "#FF8C42"), ("CYAN", "#00C2C7"), ("PINK", "#FF5FA2"), ("WHITE", "#EDEDED"), ("LIME", "#A6E22E")]
GREEN, RED, GOLD = "#38EF7D", "#FF4D6D", "#FFD23F"


# ------------------------------------------------------------------ helpers

def num(w, label, x, y, size=84, color=GOLD, v0=0, suffix=""):
    h = {"type": "num", "label": label, "x": x, "y": y, "size": size, "color": color, "suffix": suffix, "pts": [[0, v0]]}
    w.hud.append(h)
    return h


def setv(w, h, v):
    if h["pts"][-1][1] != v:
        if h["pts"][-1][0] == w.f:
            h["pts"][-1][1] = v
        else:
            h["pts"].append([w.f, v])


def teams(w, names, y=1330):
    h = {"type": "teams", "y": y, "items": [{"name": n, "color": c, "pts": [[0, v]]} for n, c, v in names]}
    w.hud.append(h)
    return h


def text(w, s, x, y, size=34, color="#F4F1EA", f0=0, f1=None):
    w.hud.append({"type": "text", "text": s, "x": x, "y": y, "size": size, "color": color, "f0": f0, "f1": f1})


def drive(w, body, fn):
    """Kinematic motion: fn(t) -> (x, y, angle); velocities are set so pushes are physical."""
    def hook(w):
        t1 = (w.f + 1) / FPS
        x, y, a = fn(t1)
        body.velocity = ((x - body.position.x) * FPS, (y - body.position.y) * FPS)
        body.angular_velocity = (a - body.angle) * FPS
    w.frame_hooks.append(hook)


def on_kill(w, ctype=KILL, cond=None, fx="pop"):
    def begin(arb, space, data):
        b = arb.bodies[0]
        if b.body_type == DYN and (cond is None or cond(arb)):
            w.kill(b, fx)
    w.space.on_collision(BALL, ctype, begin=begin)


def late(frac, best=0.86):
    return max(0.0, 1 - abs(frac - best) * 3)


def frame_box(w, top=420, bottom=1400, mat="steel"):
    w.wall((X0, top), (X0, bottom), 16, mat)
    w.wall((X1, top), (X1, bottom), 16, mat)


# ====================================================================== P04 crusher room

def crusher_room(spec):
    day = spec["day"]
    prefer = ["yes", "no", "yes", "no", "yes"][day - 1]

    def run(spec, seed):
        w = World(seed, sub=6)
        rng = w.rng
        L0, R0, T0, B0 = 90, 846, 470, 1320
        r = 32
        close = rng.uniform(17, 24)  # seconds until the room is a ball wide
        vx = ((R0 - L0) / 2 - r * 1.05) / close
        vy = ((B0 - T0) - 2 * r * 1.1) / close
        side = rng.choice([-1, 1])
        gy = B0 - rng.uniform(120, 420)
        gh = 2 * r + rng.uniform(16, 34)
        w.wall((L0 - 120, B0 + 8), (R0 + 120, B0 + 8), 16, "concrete", el=1.0, fr=0.0)
        th = 44
        # left / right walls are kinematic; the gap is cut in one of them
        def side_wall(sx):
            x = L0 - th / 2 if sx < 0 else R0 + th / 2
            if sx == side:
                # segment caps are round (radius th/2), so stop the segments th/2 short of the opening
                segs = [((0, T0 - 22 - gy), (0, -gh / 2 - th / 2)), ((0, gh / 2 + th / 2), (0, B0 - gy))]
                body = w.segs_body(x, gy, segs, th, "hazard", el=1.0, fr=0.0)
            else:
                body = w.segs_body(x, (T0 + B0) / 2, [((0, -(B0 - T0) / 2 - 22), (0, (B0 - T0) / 2))], th, "hazard", el=1.0, fr=0.0)
            y0 = body.position.y
            drive(w, body, lambda t, x=x, y0=y0, sx=sx: (x - sx * vx * min(t, close), y0, 0.0))
            return body
        lw, rw = side_wall(-1), side_wall(1)
        ceil = w.segs_body((L0 + R0) / 2, T0 - th / 2, [((-(R0 - L0) / 2 - 10, 0), ((R0 - L0) / 2 + 10, 0))], th, "hazard", el=1.0, fr=0.0)
        drive(w, ceil, lambda t: ((L0 + R0) / 2, T0 - th / 2 + vy * min(t, close), 0.0))
        a = rng.uniform(0, 2 * math.pi)
        sp = rng.uniform(1000, 1400)
        ball = w.ball((L0 + R0) / 2, (T0 + B0) / 2, r, "rubber", "#E63946", el=0.97, fr=0.0, vel=(sp * math.cos(a), sp * math.sin(a)))
        timer = num(w, "CRUSH IN", 250, 1395, 46, RED, round(close, 1), "s")
        w.deco(k="glow", x=(L0 - 20) if side < 0 else (R0 + 20), y=gy, h=gh, side=side)
        out, fo, near = None, None, 0
        was_near = False
        while w.f < (close + 2.5) * FPS:
            w.step()
            t = w.f / FPS
            setv(w, timer, round(max(0.0, close - t), 1))
            x, y = ball.position
            Lc, Rc = L0 + vx * min(t, close), R0 - vx * min(t, close)
            Tc = T0 + vy * min(t, close)
            wall_x = Lc if side < 0 else Rc
            nr = abs(x - wall_x) < r + 30 and abs(y - gy) < gh
            if nr and not was_near:
                near += 1
            was_near = nr
            if out is None and ((side < 0 and x < Lc - th - r) or (side > 0 and x > Rc + th + r)):
                out, fo = "yes", w.f
            if out is None and (Rc - Lc < 2 * r * 1.08 or B0 - Tc < 2 * r * 1.1 or (gy - gh / 2 < Tc and abs(x - wall_x) > r + 20 and Rc - Lc < 2 * r * 1.6)):
                out, fo = "no", w.f
                w.kill(ball, "pop")
                w.event("shake", x, y, size=30)
            if out and w.f > fo + 90:
                break
        if out is None:
            return w, None
        score = late(fo / (close * FPS), 0.82) * 10 + min(near, 6)
        return w, {"score": score, "outcome": out, "fo": fo, "near": near}

    w, res = search(spec, run, 24, prefer)
    pay = ["ESCAPED!", "it found the way out", GREEN] if res["outcome"] == "yes" else ["CRUSHED!", "so closeâ€¦", RED]
    fo = res["fo"]
    return write(spec, w, payoff_sim=fo + 20, payoff=pay, slows=[(fo - 50, fo + 15, 0.3)],
                 steps=[(0.2, 2.0, "Will it escape?", "the walls never stop")], meta=res)


# ====================================================================== P07 galton board

def galton(spec):
    day = spec["day"]

    def run(spec, seed):
        w = World(seed, sub=3, iters=8)
        rng = w.rng
        nb = 11
        bw = (X1 - X0) / nb
        r = 7.0
        N = [360, 400, 380, 420, 400][day - 1]
        # hopper
        w.wall((X0 + 40, 430), (CX - 22, 520), 12, "steel")
        w.wall((X1 - 40, 430), (CX + 22, 520), 12, "steel")
        rows, sp, y0 = 11, bw * 0.92, 580
        for i in range(rows):
            n = i + 3
            for j in range(n):
                x = CX + (j - (n - 1) / 2) * sp * 0.62
                w.peg(x, y0 + i * 38, 5.5, "brass")
        top = 1020
        for k in range(nb + 1):
            x = X0 + k * bw
            w.wall((x, top), (x, 1400), 8, "steel")
        w.wall((X0, 1400), (X1, 1400), 14, "steel")
        frame_box(w, 420, 1400)
        counts = [num(w, "", X0 + (k + 0.5) * bw, 990, 30, "#F4F1EA") for k in range(nb)]
        for k in range(nb):
            text(w, str(k + 1), X0 + (k + 0.5) * bw, 1418, 26, "rgba(244,241,234,0.7)")
        dropped = num(w, "DROPPED", CX, 455, 44, GOLD, 0)
        made = 0
        lead_changes, lead = 0, -1
        settled_f = None
        while w.f < 40 * FPS:
            if made < N and w.f % 2 == 0:
                w.ball(CX + rng.uniform(-6, 6), 470, r, "plastic", COLS[made % 7][1], el=0.35, fr=0.2)
                made += 1
            w.step()
            setv(w, dropped, made)
            c = [0] * nb
            for e in w.items:
                if e["b1"] is None and e["k"] == "ball":
                    x, y = e["_b"].position
                    if y > top:
                        c[min(nb - 1, max(0, int((x - X0) / bw)))] += 1
            for k in range(nb):
                setv(w, counts[k], c[k])
            best = max(range(nb), key=lambda k: c[k])
            if c[best] > 5 and best != lead and sorted(c)[-1] != sorted(c)[-2]:
                lead_changes += 1
                lead = best
            if made >= N and sum(c) >= N - 2 and settled_f is None:
                settled_f = w.f
            if settled_f and w.f > settled_f + 60:
                break
        c = [counts[k]["pts"][-1][1] for k in range(nb)]
        order = sorted(range(nb), key=lambda k: -c[k])
        if c[order[0]] == c[order[1]]:
            return w, None
        margin = c[order[0]] - c[order[1]]
        sc = 10 - margin + lead_changes * 0.8 + (3 if order[0] != nb // 2 else 0)
        return w, {"score": sc, "win": order[0] + 1, "count": c[order[0]], "margin": margin, "end": w.f, "counts": c}

    w, res = search(spec, run, 4)
    w.hud.append({"type": "curve", "x0": X0, "x1": X1, "base": 1400, "counts": res["counts"], "f0": res["end"]})
    return write(spec, w, payoff_sim=res["end"], payoff=[f"BIN {res['win']} WINS!", f"{res['count']} balls Â· by {res['margin']}", GOLD],
                 steps=[(0.2, 2.0, "Pick a bin", "1 to 11")], meta={k: v for k, v in res.items() if k != "counts"})


# ====================================================================== P08 peg drop (points)

VALUES = [1000, 100, 25, 10, 5, 1, 5, 10, 25, 100, 1000]


def plinko(spec):
    day = spec["day"]
    prefer = ["yes", "no", "yes", "no", "no"][day - 1]

    def run(spec, seed):
        w = World(seed, sub=6, iters=12)
        rng = w.rng
        nb = len(VALUES)
        bw = (X1 - X0) / nb
        frame_box(w, 420, 1400)
        rows, y0, dy = 10, 560, 62
        for i in range(rows):
            n = nb if i % 2 == 0 else nb - 1
            for j in range(n):
                x = X0 + bw * (j + (0.5 if i % 2 == 0 else 1.0))
                w.peg(x, y0 + i * dy, 7, "brass", el=0.55)
        top = y0 + rows * dy - 10
        for k in range(nb + 1):
            w.wall((X0 + k * bw, top + 40), (X0 + k * bw, 1400), 8)
        w.wall((X0, 1400), (X1, 1400), 14)
        for k, v in enumerate(VALUES):
            text(w, str(v), X0 + (k + 0.5) * bw, 1360, 26 if v < 1000 else 22, GOLD if v >= 100 else "#F4F1EA")
        score = num(w, "POINTS", CX, 470, 70, GOLD, 0)
        balls_left = num(w, "BALLS LEFT", 760, 470, 34, "#F4F1EA", 5)
        total, results, slows = 0, [], []
        for k in range(5):
            x = CX + rng.uniform(-60, 60)
            b = w.ball(x, 470, 17, "gold", GOLD, el=0.5, fr=0.3)
            setv(w, balls_left, 4 - k)
            landed = None
            stall = 0
            while w.f < 70 * FPS:
                w.step()
                y = b.position.y
                if y > top + 40 and landed is None:
                    landed = w.f
                if landed and (b.velocity.length < 15 or w.f > landed + 90):
                    stall += 1
                    if stall > 10:
                        break
            if landed is None:
                return w, None
            bin_ = min(nb - 1, max(0, int((b.position.x - X0) / bw)))
            total += VALUES[bin_]
            results.append(VALUES[bin_])
            setv(w, score, total)
            w.event("flash", b.position.x, b.position.y, GOLD, 40)
            w.cue("ding", gain=0.45 if VALUES[bin_] >= 100 else 0.25)
            slows.append((landed - 36, landed + 6, 0.35))
            w.step(int(0.5 * FPS))
        out = "yes" if total >= 1000 else "no"
        sc = (12 if results[-1] >= 100 else 0) + (10 - abs(total - 1000) / 120 if out == "no" else 6) + len(set(results))
        return w, {"score": sc, "outcome": out, "total": total, "results": results, "end": w.f, "slows": slows}

    w, res = search(spec, run, 30, prefer)
    pay = [f"{res['total']} POINTS!", "it beat 1000!" if res["outcome"] == "yes" else "so close to 1000", GOLD if res["outcome"] == "yes" else RED]
    return write(spec, w, payoff_sim=res["end"], payoff=pay, slows=res["slows"], steps=[(0.2, 2.0, "5 balls", "can they beat 1000 points?")],
                 meta={k: v for k, v in res.items() if k != "slows"})


# ====================================================================== P10 pendulum wave (top view, real pendulum equation)

def pendulum(spec):
    day = spec["day"]
    w = World(spec["seed0"])
    n = [15, 16, 18, 15, 20][day - 1]
    cycle = [40.0, 36.0, 40.0, 32.0, 40.0][day - 1]
    base = [18, 20, 16, 20, 18][day - 1]
    g = 9.81
    arc = 0.08  # every bob pulled back 8 cm, like the board on a real wave machine
    bar_y, zs = 880, 3600.0  # top view: the bar runs across the screen; swing depth (m) -> screen px
    xs = [X0 + 40 + k * (X1 - X0 - 80) / (n - 1) for k in range(n)]
    Ls = [g * (cycle / (base + k) / (2 * math.pi)) ** 2 for k in range(n)]  # metres
    th = [arc / L for L in Ls]
    om = [0.0] * n
    w.deco(k="bar", x0=X0 + 10, x1=X1 - 10, y=bar_y)
    bobs = []
    for k in range(n):
        b = w.ball(xs[k], bar_y + zs * Ls[k] * math.sin(th[k]), 22, "plastic", COLS[k % 10][1], kind=KIN)
        b.entry["tx"], b.entry["ty"] = round(xs[k], 1), bar_y
        bobs.append(b)
    total = cycle + 1.5
    sub = 20
    prev = [math.sin(t) for t in th]
    notes = [57, 60, 62, 64, 67, 69, 72, 74, 76, 79, 81, 84, 86, 88, 91, 93, 96, 98, 100, 103]
    while w.f < total * FPS:
        for _ in range(sub):
            dt = 1 / (FPS * sub)
            for k in range(n):  # semi-implicit Euler on theta'' = -(g/L) sin(theta)
                om[k] -= g / Ls[k] * math.sin(th[k]) * dt
                th[k] += om[k] * dt
        for k in range(n):
            z = zs * Ls[k] * math.sin(th[k])
            b = bobs[k]
            b.velocity = (0, (bar_y + z - b.position.y) * FPS)
            s = math.sin(th[k])
            if (s > 0) != (prev[k] > 0) and k % 2 == 0:
                w.cue("note", notes[k % len(notes)], "marimba", gain=0.12)
            prev[k] = s
        w.step()
    return write(spec, w, payoff_sim=int(cycle * FPS), payoff=["BACK IN LINE!", f"{n} pendulums Â· {cycle:.0f} seconds", GOLD],
                 steps=[(0.2, 2.5, "Wait for itâ€¦", "every pendulum is a little longer")], meta={"n": n, "cycle": cycle})


FORMATS = {"crusher-room": crusher_room, "galton": galton, "plinko": plinko, "pendulum": pendulum}
