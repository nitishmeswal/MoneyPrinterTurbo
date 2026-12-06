"""Zig-zag ramp course: Ball Multiplier (P01), Multiplier vs Traps (P02), Booby Trap Run (P05).

Five ramps, each tilted toward a gap at its low end, so balls roll left, drop, roll right, drop...
Gates are sliding panels (multiply only while they are down); traps are saws, crushers, trapdoors,
spike gaps and swinging blades, all kinematic and all killing on real contact.
"""

from __future__ import annotations

import math

import pymunk

from mech import BALL, FPS, GATE, HAZ, KILL, SENSOR, World, search, write
from mech_scenes import COLS, CX, DYN, GOLD, GREEN, KIN, RED, X0, X1, drive, late, num, on_kill, setv, teams

GATES = {"×2": (2, "#00C2C7"), "×3": (3, "#2ECC71"), "×5": (5, "#9B5DE5"), "×10": (10, GOLD), "÷2": (0.5, RED)}


class Course:
    def __init__(self, w: World, n=5, y0=500, dy=176, drop=58, gap=78, th=14):
        self.w, self.th = w, th
        self.rs = []
        for i in range(n):
            ltr = i % 2 == 0
            yt = y0 + i * dy
            hi = (X0, yt) if ltr else (X1, yt)
            lo = (X1 - gap, yt + drop) if ltr else (X0 + gap, yt + drop)
            self.rs.append({"ltr": ltr, "hi": hi, "lo": lo, "holes": []})
        w.wall((X0, 420), (X0, 1400), 16)
        w.wall((X1, 420), (X1, 1400), 16)

    def x_at(self, i, u):
        r = self.rs[i]
        return r["hi"][0] + (r["lo"][0] - r["hi"][0]) * u

    def y_at(self, i, x):
        r = self.rs[i]
        (x0, y0), (x1, y1) = r["hi"], r["lo"]
        return y0 + (y1 - y0) * (x - x0) / (x1 - x0)

    def slope(self, i):
        r = self.rs[i]
        (x0, y0), (x1, y1) = r["hi"], r["lo"]
        return math.atan2(y1 - y0, x1 - x0)

    def ceiling(self, i, x):
        """Lowest point above ramp i at x: the underside of the ramp above (or the top of the machine)."""
        return 410.0 if i == 0 else self.y_at(i - 1, x) + self.th / 2

    def hole(self, i, xa, xb):
        self.rs[i]["holes"].append((min(xa, xb), max(xa, xb)))

    def build(self):
        h = self.th / 2
        for i, r in enumerate(self.rs):
            xa, xb = sorted([r["hi"][0], r["lo"][0]])
            cur = xa
            pieces = []
            for a, b in sorted(r["holes"]):
                pieces.append((cur, a - h))
                cur = b + h
            pieces.append((cur, xb))
            for a, b in pieces:
                if b - a > 6:
                    self.w.wall((a, self.y_at(i, a)), (b, self.y_at(i, b)), self.th)


def gate(w, c: Course, i, u, label, slide=True, rng=None):
    mult, col = GATES[label]
    x = c.x_at(i, u)
    ys = c.y_at(i, x)
    down = ys - 58
    g = w.box(x, down, 110, 104, "gate", kind=KIN, ctype=GATE, sensor=True, color=col, label=label)
    g.mult, g.gid = mult, id(g)
    g.hits = 0
    if slide:
        per, ph = rng.uniform(2.2, 3.6), rng.uniform(0, 1)
        up = rng.uniform(0.35, 0.55)  # share of the cycle the gate is lifted out of the way

        def pos(t, x=x, down=down, per=per, ph=ph, up=up):
            q = (t / per + ph) % 1.0
            lift = 0.0 if q < 1 - up else math.sin(math.pi * (q - (1 - up)) / up)
            return (x, down - 150 * lift, 0.0)
        drive(w, g, pos)
    return g


def multiply_rules(w: World, state: dict, r: float, cap: int = 1500):
    pending = []

    def begin(arb, space, data):
        b, g = arb.bodies
        if b.body_type != DYN or b in w.dead:
            return
        used = getattr(b, "used", frozenset())
        if g.gid in used:
            return
        b.used = used | {g.gid}
        pending.append((b, g))

    w.space.on_collision(BALL, GATE, begin=begin)

    def apply(w):
        for b, g in pending:
            if b in w.dead:
                continue
            if g.mult < 1:
                g.hits += 1
                if g.hits % 2 == 0:
                    w.kill(b, "fizz")
                continue
            if state["alive"] > cap:
                state["capped"] = True
                continue
            x, y = b.position
            for k in range(int(g.mult) - 1):
                dx = (k // 2 + 1) * 2.1 * r * (1 if k % 2 else -1)
                nb = w.ball(min(X1 - 16, max(X0 + 16, x + dx)), y - w.rng.uniform(0, 6), r, "plastic", g.entry["c"],
                            vel=(b.velocity.x * w.rng.uniform(0.7, 1.1), b.velocity.y - w.rng.uniform(0, 80)), el=0.3, fr=0.5)
                nb.used = b.used
                state["alive"] += 1
            w.event("flash", x, y, g.entry["c"], 24)
            w.cue("note", 72 + {2: 0, 3: 4, 5: 7, 10: 12}.get(int(g.mult), 0), "pluck", gain=0.12)
        pending.clear()

    w.frame_hooks.append(apply)


def collector(w: World, y: float, state: dict, key="collected", on=None):
    w.wall((X0, y + 30), (X1, y + 30), 14)
    w.sensor((X0 + 8, y), (X1 - 8, y), 10, SENSOR)

    def begin(arb, space, data):
        b = arb.bodies[0]
        if b.body_type == DYN and b not in w.dead:
            w.dead.add(b)
            b.entry["b1"] = w.f + 1
            w.space.add_post_step_callback(lambda space, key, b=b: space.remove(b, *b.shapes) if b.space is not None else None, b)
            state[key] += 1
            if on:
                on(b)
    w.space.on_collision(BALL, SENSOR, begin=begin)


# ------------------------------------------------------------------ traps

def pulse(q, on):
    """0 most of the cycle, a smooth bump of width 'on' at the start of it."""
    return math.sin(math.pi * q / on) if q < on else 0.0


def trap(w: World, c: Course, i: int, kind: str, u: float, gapw: float = 40, door=(0.72, 0.86), slam=1.0):
    rng = w.rng
    x = c.x_at(i, u)
    ys = c.y_at(i, x)
    ang = c.slope(i)
    if kind in ("crusher", "blade") and ys - c.ceiling(i, x) < 150:
        kind = "saw"  # not enough headroom: a hanging trap would block the ramp
    if kind == "saw":
        s = w.ball(x, ys, 36, "saw", kind=KIN, ctype=KILL, k="saw", teeth=12)
        per, ph, sd = rng.uniform(2.4, 3.4), rng.uniform(0, 1), 1 if c.rs[i]["ltr"] else -1
        # hidden under the ramp (top of the blade below the surface) most of the cycle, then it pops up
        drive(w, s, lambda t, x=x, ys=ys, per=per, ph=ph, sd=sd: (x, ys + 52 - 78 * pulse((t / per + ph) % 1.0, 0.14), sd * 12 * t))
    elif kind == "crusher":
        top = c.ceiling(i, x)  # the crusher lives under the ramp above, never through it
        ch = 70
        up = top + ch / 2 + 6
        travel = ys - 8 - ch / 2 - up
        cr = w.box(x, up, 84, ch, "hazard", kind=KIN, ctype=HAZ)
        per, ph = rng.uniform(2.4, 3.2), rng.uniform(0, 1)

        # slam < 1 shortens the whole drop-hold-rise window (1.0 = the original timing)
        q0, q1, q2, q3 = 0.85 - 0.25 * slam, 0.85 - 0.19 * slam, 0.85 - 0.14 * slam, 0.85

        def pos(t, x=x, ys=ys, per=per, ph=ph):
            q = (t / per + ph) % 1.0
            if q < q0:
                d = 0.0
            elif q < q1:
                d = ((q - q0) / (q1 - q0)) ** 2
            elif q < q2:
                d = 1.0
            elif q < q3:
                d = 1 - (q - q2) / (q3 - q2)
            else:
                d = 0.0
            return (x, up + travel * d, 0.0)
        drive(w, cr, pos)
    elif kind in ("trapdoor", "gap"):
        wdt = 92 if kind == "trapdoor" else gapw
        xa, xb = x - wdt / 2, x + wdt / 2
        c.hole(i, xa, xb)
        py = c.y_at(i, x) + 64
        for k in range(int(wdt // 22)):
            sx = xa + 4 + k * 22
            w.spolygon([(sx, py + 10), (sx + 11, py - 18), (sx + 22, py + 10)], "steel", ctype=KILL)
        w.wall((xa - 6, py + 12), (xb + 6, py + 12), 8)
        if kind == "trapdoor":
            ltr = c.rs[i]["ltr"]
            hx = xa if ltr else xb
            hy = c.y_at(i, hx)
            L = wdt
            seg = ((0, 0), (L, 0))  # the ramp's own angle points the flap across the hole on both kinds of ramp
            d = w.segs_body(hx, hy, [seg], 12, "hazard", kind=KIN)
            d.angle = ang
            per, ph = rng.uniform(2.6, 3.6), rng.uniform(0, 1)
            sgn = 1 if ltr else -1

            qa, qb = door

            def pos(t, hx=hx, hy=hy, per=per, ph=ph, sgn=sgn, ang=ang):
                q = (t / per + ph) % 1.0
                o = 0.0 if q < qa else min(1.0, (q - qa) / 0.05) if q < qb else max(0.0, 1 - (q - qb) / (1 - qb))
                return (hx, hy, ang + sgn * 1.25 * o)
            drive(w, d, pos)
    elif kind == "blade":
        py = c.ceiling(i, x) + 8  # hangs from the underside of the ramp above
        L = ys - py - 30
        bl = w.segs_body(x, py, [((0, 0), (0, L - 12)), ((-24, L), (24, L))], 12, "steel", kind=KIN, ctype=KILL)
        for s in bl.shapes:  # only the blade bar kills; the rod just knocks
            s.collision_type = KILL if abs(s.a.y - s.b.y) < 1 else s.collision_type * 0 + 2
        w.deco(k="peg", x=x, y=py, r=12, m="steel")
        per, ph, A = rng.uniform(3.2, 4.2), rng.uniform(0, 6.3), rng.uniform(1.1, 1.3)
        drive(w, bl, lambda t, x=x, py=py, per=per, ph=ph, A=A: (x, py, A * math.sin(2 * math.pi * t / per + ph)))


def _kills(w: World):
    on_kill(w, KILL)
    on_kill(w, HAZ, cond=lambda arb: arb.bodies[1].velocity.y > 30 and arb.bodies[0].position.y > arb.bodies[1].position.y + 20)


# ====================================================================== P01 Ball Multiplier

def multiplier(spec):
    day = spec["day"]

    def run(spec, seed):
        w = World(seed, gravity=2000, sub=3, iters=8)
        rng = w.rng
        c = Course(w)
        r = 9.0
        st = {"alive": 1, "collected": 0, "capped": False}
        plan = [["×3"], [rng.choice(["×2", "×3"])], [rng.choice(["×5", "×3"]), "÷2"], [rng.choice(["×2", "×3", "×10"])], [rng.choice(["÷2", "×2", "×5"])]]
        for i, labels in enumerate(plan):
            for j, lab in enumerate(labels):
                u = 0.3 + 0.35 * j + rng.uniform(-0.05, 0.05) if len(labels) > 1 else rng.uniform(0.35, 0.65)
                gate(w, c, i, u, lab, slide=i > 0, rng=rng)
        c.build()
        multiply_rules(w, st, r)
        collector(w, 1350, st)
        total = num(w, "BALLS", CX, 1420, 92, GOLD, 1)
        b = w.ball(X0 + 40, 450, r, "plastic", "#EDEDED", el=0.3, fr=0.5)
        b.used = frozenset()
        last_change, prev = 0, 1
        while w.f < 50 * FPS:
            w.step()
            alive = sum(1 for e in w.items if e["k"] == "ball" and e["b1"] is None)
            st["alive"] = alive
            tot = alive + st["collected"]
            setv(w, total, tot)
            if tot != prev:
                last_change, prev = w.f, tot
            if w.f > 120 and alive == 0:
                break
        if st["capped"] or w.f >= 50 * FPS:
            return w, None
        n = st["collected"]
        if not 40 <= n <= 1400:
            return w, None
        sc = late(last_change / w.f, 0.85) * 6 + min(n, 1000) / 120 + (6 if day == 4 and 700 <= n <= 1300 else 0)
        return w, {"score": sc, "n": n, "end": w.f}

    w, res = search(spec, run, 24)
    return write(spec, w, payoff_sim=res["end"], payoff=[f"{res['n']} BALLS!", "how close was your guess?", GOLD],
                 steps=[(0.2, 2.2, "1 ball goes in", "guess how many come out")], meta=res)


# ====================================================================== P02 Multiplier vs Traps

import os


def dbg(s):
    if os.environ.get("MDEBUG"):
        print(s, flush=True)


TRAPS = ["saw", "crusher", "trapdoor", "gap", "blade"]


def mult_traps(spec):
    def run(spec, seed):
        w = World(seed, gravity=2000, sub=3, iters=8)
        rng = w.rng
        c = Course(w)
        r = 9.0
        st = {"alive": 1, "collected": 0, "capped": False}
        gate(w, c, 0, rng.uniform(0.4, 0.6), "×5", slide=False)
        gate(w, c, 1, rng.uniform(0.3, 0.45), "×10", slide=True, rng=rng)
        gate(w, c, 1, rng.uniform(0.62, 0.72), "×2", slide=True, rng=rng)
        kinds = rng.sample(TRAPS, 5) + [rng.choice(TRAPS)]
        for k, kind in enumerate(kinds):
            i = 2 + k // 2
            trap(w, c, i, kind, 0.28 + 0.42 * (k % 2) + rng.uniform(-0.04, 0.04), gapw=24)
        c.build()
        _kills(w)
        multiply_rules(w, st, r)
        collector(w, 1350, st)
        alive_h = num(w, "ALIVE", 260, 1420, 64, "#F4F1EA", 1)
        saved = num(w, "SURVIVED", 680, 1420, 64, GREEN, 0)
        b = w.ball(X0 + 40, 450, r, "plastic", "#EDEDED", el=0.3, fr=0.5)
        b.used = frozenset()
        made = 1
        last_kill = 0
        while w.f < 55 * FPS:
            n_items = len(w.items)
            w.step()
            alive = sum(1 for e in w.items if e["k"] == "ball" and e["b1"] is None)
            st["alive"] = alive
            made += sum(1 for e in w.items[n_items:] if e["k"] == "ball")
            setv(w, alive_h, alive)
            setv(w, saved, st["collected"])
            if any(ev[0] == w.f - 1 and ev[1] == "pop" for ev in w.events[-5:]):
                last_kill = w.f
            if w.f > 120 and alive == 0:
                break
        if st["capped"] or w.f >= 55 * FPS:
            return w, None
        n = st["collected"]
        dbg(f'traps: made={made} n={n} f={w.f} capped={st["capped"]}')
        if made < 80 or not 2 <= n <= made * 0.6:
            return w, None
        sc = 10 - abs(n / made - 0.2) * 25 + late(last_kill / w.f, 0.85) * 4
        return w, {"score": sc, "n": n, "made": made, "end": w.f}

    w, res = search(spec, run, 30)
    return write(spec, w, payoff_sim=res["end"], payoff=[f"{res['n']} SURVIVED", f"out of {res['made']} balls", GREEN],
                 steps=[(0.2, 2.2, "Multiply, then survive", "how many make it?")], meta=res)


# ====================================================================== P05 Booby Trap Run

def corridor(spec):
    day = spec["day"]

    def run(spec, seed):
        w = World(seed, gravity=2000, sub=4, iters=10)
        rng = w.rng
        c = Course(w)
        kinds = rng.sample(TRAPS, 5) + [rng.choice(TRAPS)]
        rng.shuffle(kinds)
        # ramp 0 keeps its start clear (balls are still slow there): 1 + 1 + 2 + 1 + 1 traps
        spots = [(0, 0.72), (1, 0.5), (2, 0.32), (2, 0.72), (3, 0.5), (4, 0.5)]
        for kind, (i, u) in zip(kinds, spots):
            trap(w, c, i, kind, u + rng.uniform(-0.04, 0.04))
        c.build()
        _kills(w)
        names = COLS[:10]
        tm = teams(w, [(n, col, 1) for n, col in names], y=1300)
        st = {"done": 0}
        finish = []
        balls = []

        def fin(b):
            finish.append(b.name)
            w.cue("ding", gain=0.35)
            w.event("flash", b.position.x, 1340, b.entry["c"], 40)
        collector(w, 1350, st, "done", on=fin)
        order = list(range(10))
        rng.shuffle(order)
        deaths = []
        while w.f < 50 * FPS:
            if len(balls) < 10 and w.f % 48 == 0:
                k = order[len(balls)]
                b = w.ball(X0 + 36, 452, 17, "plastic", names[k][1], el=0.25, fr=0.6, vel=(rng.uniform(240, 320), 0))
                b.name = names[k][0]
                b.k = k
                balls.append(b)
            w.step()
            for b in balls:
                if b in w.dead and b.name not in finish and b.name not in deaths:
                    deaths.append(b.name)
                    setv(w, tm["items"][b.k], 0)
                    tm["items"][b.k]["pts"][-1][0] = w.f
            if len(balls) == 10 and all(b in w.dead for b in balls):
                break
        surv = [n for n in finish]
        dbg(f'corridor: surv={surv} deaths={deaths} f={w.f}')
        if not 1 <= len(surv) <= 4 or len(deaths) < 5:
            return w, None
        last = max(w.f - 1, 1)
        sc = 10 - abs(len(surv) - 2) * 2 + late(last / (w.f), 0.9)
        return w, {"score": sc, "winner": surv[0], "survivors": surv, "end": w.f, "outcome": "one" if len(surv) == 1 else "many"}

    w, res = search(spec, run, 160, "one" if day in (2, 4) else None)
    win = res["winner"]
    sub = "the only survivor!" if len(res["survivors"]) == 1 else f"{len(res['survivors'])} made it · first: {win}"
    return write(spec, w, payoff_sim=res["end"], payoff=[f"{win} WINS!", sub, GREEN],
                 steps=[(0.2, 2.2, "Pick your ball", "10 balls · 8 traps")], meta=res)


# ====================================================================== P05 Booby Trap Run: the Gauntlet track
# Six tighter ramps and 12 traps, with two new ones: a sweeping saw that rides up the ramp against the
# balls (then sinks and slides back hidden) and a spiked mace on a pendulum. Balls leave the hopper in
# a tight stream so they bunch up, and the deciding moment plays in slow motion.

def sweeper(w: World, c: Course, i: int, ua: float, ub: float):
    """A saw that surfaces at ub, sweeps uphill to ua against the traffic, sinks, slides back hidden."""
    rng = w.rng
    s = w.ball(c.x_at(i, ub), c.y_at(i, c.x_at(i, ub)) + 42, 28, "saw", kind=KIN, ctype=KILL, k="saw", teeth=12)
    per, ph = rng.uniform(3.6, 4.2), rng.uniform(0, 1)
    sd = 1 if c.rs[i]["ltr"] else -1

    def pos(t, per=per, ph=ph):
        q = (t / per + ph) % 1.0
        if q < 0.03:      # burst up at the low end
            u, d = ub, q / 0.03
        elif q < 0.12:    # lunge uphill, teeth out
            u, d = ub + (ua - ub) * (q - 0.03) / 0.09, 1.0
        elif q < 0.15:    # sink at the high end
            u, d = ua, 1 - (q - 0.12) / 0.03
        elif q < 0.5:     # slide back underneath
            u, d = ua + (ub - ua) * (q - 0.15) / 0.35, 0.0
        else:             # wait, hidden
            u, d = ub, 0.0
        x = c.x_at(i, u)
        return (x, c.y_at(i, x) + 42 - 70 * d, -sd * 14 * t)
    drive(w, s, pos)


def popsaw(w: World, c: Course, i: int, u: float):
    """A compact pop-up saw: tucked right under its ramp, so it never reaches the ramp below."""
    rng = w.rng
    x = c.x_at(i, u)
    ys = c.y_at(i, x)
    s = w.ball(x, ys + 38, 28, "saw", kind=KIN, ctype=KILL, k="saw", teeth=11)
    per, ph, sd = rng.uniform(3.0, 3.6), rng.uniform(0, 1), 1 if c.rs[i]["ltr"] else -1
    drive(w, s, lambda t: (x, ys + 38 - 64 * pulse((t / per + ph) % 1.0, 0.06), sd * 12 * t))


def mace(w: World, c: Course, i: int, u: float):
    """A spiked ball on a rod hanging from the ramp above, swinging across the ramp."""
    rng = w.rng
    x = c.x_at(i, u)
    ys = c.y_at(i, x)
    py = c.ceiling(i, x) + 6
    L = ys - py - 58  # at the bottom of the swing the spikes just reach the top of a rolling ball
    rod = w.segs_body(x, py, [((0, 0), (0, L - 16))], 7, "steel", kind=KIN)
    for s in rod.shapes:
        s.filter = pymunk.ShapeFilter(categories=0)
    w.deco(k="peg", x=x, y=py, r=11, m="brass")
    m = w.ball(x, py + L, 24, "saw", kind=KIN, ctype=KILL, k="saw", teeth=9)
    per, ph, A = rng.uniform(2.9, 3.5), rng.uniform(0, 6.3), rng.uniform(1.2, 1.35)
    drive(w, rod, lambda t, per=per, ph=ph, A=A: (x, py, A * math.sin(2 * math.pi * t / per + ph)))
    drive(w, m, lambda t, per=per, ph=ph, A=A: (x - L * math.sin(A * math.sin(2 * math.pi * t / per + ph)),
                                                py + L * math.cos(A * math.sin(2 * math.pi * t / per + ph)), 3 * t))


GAUNTLET = [  # ramp, trap, where along it (0 = high end)
    (0, "saw", 0.38), (0, "saw", 0.72),
    (1, "trapdoor", 0.36), (1, "mace", 0.8),
    (2, "sweeper", (0.42, 0.56)), (2, "blade", 0.87),
    (3, "saw", 0.4), (3, "mace", 0.78),
    (4, "trapdoor", 0.4), (4, "crusher", 0.78),
    (5, "sweeper", (0.36, 0.5)), (5, "crusher", 0.8),
]
GAUNTLET2 = [  # a second arrangement for later days, same 12 trap count
    (0, "saw", 0.32), (0, "saw", 0.7),
    (1, "saw", 0.4), (1, "mace", 0.8),
    (2, "trapdoor", 0.4), (2, "saw", 0.78),
    (3, "sweeper", (0.42, 0.56)), (3, "blade", 0.87),
    (4, "trapdoor", 0.36), (4, "mace", 0.8),
    (5, "sweeper", (0.36, 0.5)), (5, "crusher", 0.8),
]


def gauntlet(spec):
    day = spec["day"]

    def run(spec, seed):
        w = World(seed, gravity=2000, sub=4, iters=10)
        rng = w.rng
        c = Course(w, n=6, y0=476, dy=134, drop=46, gap=80)
        tname = {}
        for i, kind, u in (GAUNTLET2 if spec.get("layout") == 2 else GAUNTLET):
            before = set(w.space.shapes)
            if kind == "sweeper":
                sweeper(w, c, i, *u)
            elif kind == "saw":
                popsaw(w, c, i, u + rng.uniform(-0.03, 0.03))
            elif kind == "mace":
                mace(w, c, i, u + rng.uniform(-0.03, 0.03))
            else:
                trap(w, c, i, kind, u + rng.uniform(-0.03, 0.03), gapw=spec.get("gapw", 40), door=(0.84, 0.91), slam=0.6)
            for s in set(w.space.shapes) - before:
                tname[s] = f"{i}-{kind}"
        c.build()
        killer = {}

        def begin(arb, space, data):
            b, t = arb.bodies
            if b.body_type == DYN and b not in w.dead:
                killer[b] = tname.get(arb.shapes[1], "?")
                w.kill(b, "pop")
        w.space.on_collision(BALL, KILL, begin=begin)

        def crush(arb, space, data):
            b, t = arb.bodies
            if b.body_type == DYN and b not in w.dead and t.velocity.y > 30 and b.position.y > t.position.y + 20:
                killer[b] = tname.get(arb.shapes[1], "?")
                w.kill(b, "pop")
                w.event("shake", b.position.x, b.position.y, size=14)
        w.space.on_collision(BALL, HAZ, begin=crush)
        names = COLS[:10]
        tm = teams(w, [(n, col, 1) for n, col in names], y=1322)
        st = {"done": 0}
        finish, deaths, balls = [], [], []

        def fin(b):
            finish.append((b.name, w.f))
            w.cue("ding", gain=0.35)
            w.event("flash", b.position.x, 1262, b.entry["c"], 40)
        collector(w, 1262, st, "done", on=fin)
        order = list(range(10))
        rng.shuffle(order)
        gap_f = rng.choice([30, 34, 38])
        last_pos = {}
        while w.f < 55 * FPS:
            if len(balls) < 10 and w.f % gap_f == 0:
                k = order[len(balls)]
                b = w.ball(X0 + 34, 446, 16, "plastic", names[k][1], el=0.25, fr=0.6, vel=(rng.uniform(220, 320), 0))
                b.name, b.k = names[k][0], k
                balls.append(b)
            w.step()
            done = {n for n, _ in finish}
            for b in balls:
                if b in w.dead and b.name not in done and b.name not in [d[0] for d in deaths]:
                    deaths.append((b.name, w.f, killer.get(b, "?")))
                    setv(w, tm["items"][b.k], 0)
                    tm["items"][b.k]["pts"][-1][0] = w.f
            if len(balls) == 10 and all(b in w.dead for b in balls):
                break
            if w.f % 120 == 0:  # a ball wedged somewhere never finishes: drop the seed early
                pos = {b: (b.position.x, b.position.y) for b in balls if b not in w.dead}
                if any(b in last_pos and abs(p[0] - last_pos[b][0]) + abs(p[1] - last_pos[b][1]) < 3 for b, p in pos.items()):
                    return w, None
                last_pos = pos
        if w.f >= 55 * FPS:
            return w, None
        surv = [n for n, _ in finish]
        dbg(f'gauntlet: surv={surv} f={w.f} killers={sorted(d[2] for d in deaths)}')
        if not 1 <= len(surv) <= 3:
            return w, None
        traps_used = len({d[2] for d in deaths})
        # the deciding moment: the last death or the last finish, whichever comes later
        key = max([f for _, f in finish] + [f for _, f, _ in deaths])
        last_death = max(f for _, f, _ in deaths)
        sc = 10 - abs(len(surv) - 1) * 3 + traps_used * 0.8 + late(last_death / w.f, 0.85) * 4
        if surv[0] in spec.get("avoid", []):  # a winner from an earlier day: viewers would spot the repeat
            sc -= 50
        return w, {"score": sc, "winner": surv[0], "survivors": surv, "end": w.f, "key": key, "lastDeath": last_death,
                   "traps": traps_used, "outcome": "one" if len(surv) == 1 else "many"}

    w, res = search(spec, run, spec.get("seeds", 120), "one" if day in (2, 4) else None)
    win = res["winner"]
    sub = "the only survivor!" if len(res["survivors"]) == 1 else f"{len(res['survivors'])} made it · first: {win}"
    k = res["lastDeath"]
    slows = [(k - 75, k + 25, 0.3)]
    return write(spec, w, payoff_sim=res["end"], payoff=[f"{win} WINS!", sub, GREEN], slows=slows,
                 steps=[(0.2, 2.4, "Pick your ball", "10 balls · 12 traps")], meta=res)


FORMATS = {"multiplier": multiplier, "mult-traps": mult_traps, "trap-corridor": corridor, "trap-gauntlet": gauntlet}
