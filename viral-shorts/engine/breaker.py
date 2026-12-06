"""Break The Vault: an auto-played brick breaker where the bricks sit inside a steel vault with ONE way in.

The way in is a one-way gate (balls pass going up, bounce going down), so getting in is the hard part and
once a ball is in it can never fall out: it rattles around demolishing the inside while power-ups rain
down to the paddle (MULTI x3, FIRE, BOMB, +3 BALLS, BIG paddle, NUKE). The clock decides the ending.

Deterministic: fixed 480 Hz micro-steps, one seeded RNG. Pass 1 finds the story (entry time, clear time,
bricks left over time); the seed search keeps the most dramatic one; pass 2 re-runs the same seed and
samples it on a slow-motion time map (entry + final brick in slow-mo).

    python viral-shorts/engine/breaker.py b01-vault-d1
"""

from __future__ import annotations

import bisect
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import AUDIO, FPS, TL, A, load_spec, write_data  # noqa: E402

# Everything lives on a 270 x 480 arcade screen scaled x4: one screen pixel = 4 units here.
X0, Y0 = 60, 472          # top-left of the brick grid (field walls: x 60..1020, roof y 472)
CW, CH = 40, 24           # a 10 x 6 pixel brick
COLS, ROWS = 24, 30
XR = X0 + COLS * CW       # 1020
PY = 1332                 # paddle top
LOSE_Y = 1432
R = 10                    # ball radius (5 x 5 pixel ball)
SPEED = 760
SUB = 8
DT = 1 / (FPS * SUB)
PW = 168
PW_BIG = 268
PSPEED = 1900
PACC = 16000
CAP_V = 330
MAXB = 60
EMPTY, STEEL, GATE = 0, -1, -2
POWERS = ["multi", "fire", "bomb", "plus", "big", "nuke"]
P_WEIGHT = [24, 18, 18, 14, 16, 10]


# ------------------------------------------------------------------ layouts
class Lay:
    def __init__(self, name):
        self.name = name
        self.g = [[EMPTY] * COLS for _ in range(ROWS)]
        self.colour = [[0] * COLS for _ in range(ROWS)]
        self.gold: set[tuple[int, int]] = set()
        self.gates: list[list[tuple[int, int]]] = []
        self.region_seeds: list[tuple[int, int]] = []
        self.halls: set[tuple[int, int]] = set()

    def steel(self, c0, c1, r0, r1):
        for r in range(r0, r1 + 1):
            for c in range(c0, c1 + 1):
                self.g[r][c] = STEEL

    def gate(self, c0, c1, r):
        cells = []
        for c in range(c0, c1 + 1):
            self.g[r][c] = GATE
            cells.append((r, c))
        self.gates.append(cells)
        for rr in (r - 1, r - 2):
            for c in range(c0 - 1, c1 + 2):
                self.halls.add((rr, c))

    def bricks(self, c0, c1, r0, r1, hp=1, colour=None):
        for r in range(r0, r1 + 1):
            for c in range(c0, c1 + 1):
                if self.g[r][c] == EMPTY:
                    self.g[r][c] = hp
                    self.colour[r][c] = colour if colour is not None else r % 8


def fill_region(lay: Lay, cells, rng, golds=8, hard=0.34, armour=0.09):
    rows = sorted({r for r, _ in cells})
    for r, c in cells:
        if (r, c) in lay.halls or lay.g[r][c] != EMPTY:
            continue
        # classic stage: silver in the top two rows, a few silver/bronze strays elsewhere
        k = r - rows[0]
        hp = 2 if k < 2 else 1
        if k >= 2 and rng.random() < hard * 0.3:
            hp = 2
        if rng.random() < armour * 0.5:
            hp = 3
        lay.g[r][c] = hp
        lay.colour[r][c] = (r - rows[0]) % 8
    pool = [(r, c) for r, c in cells if lay.g[r][c] > 0]
    for rc in rng.sample(pool, min(golds, len(pool))):
        lay.gold.add(rc)
        lay.g[rc[0]][rc[1]] = 1


def flood(lay: Lay, start) -> set:
    seen, todo = set(), [start]
    while todo:
        r, c = todo.pop()
        if (r, c) in seen or not (0 <= r < ROWS and 0 <= c < COLS) or lay.g[r][c] in (STEEL, GATE):
            continue
        seen.add((r, c))
        todo += [(r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)]
    return seen


def lay_vault(rng):
    L = Lay("THE VAULT")
    L.steel(2, 21, 0, 0), L.steel(2, 2, 0, 17), L.steel(21, 21, 0, 17), L.steel(2, 21, 17, 17)
    L.gate(11, 12, 17)
    L.region_seeds = [(5, 5)]
    L.bricks(10, 13, 18, 18, hp=1, colour=8)
    return L, dict(golds=9)


def lay_funnel(rng):
    L = Lay("THE FUNNEL")
    L.steel(1, 22, 0, 0), L.steel(1, 1, 0, 12), L.steel(22, 22, 0, 12)
    cl = lambda r: 1 + round((r - 12) * 9 / 7)  # noqa: E731
    for r in range(12, 20):
        a, b = cl(max(12, r - 1)), cl(r)
        L.steel(a, b, r, r)
        L.steel(23 - b, 23 - a, r, r)
    L.gate(11, 12, 19)
    L.region_seeds = [(5, 5)]
    L.bricks(9, 14, 20, 20, hp=1, colour=8)
    return L, dict(golds=10)


def lay_pipe(rng):
    L = Lay("THE PIPE")
    L.steel(2, 2, 3, 21), L.steel(23, 23, 0, 16), L.steel(2, 23, 16, 16)
    L.gate(0, 1, 21)
    L.region_seeds = [(5, 8)]
    for r in range(0, 21):
        L.halls |= {(r, 0), (r, 1)}
    return L, dict(golds=9, door=True)


def lay_twin(rng):
    L = Lay("TWIN VAULTS")
    L.steel(11, 12, 0, 14), L.steel(0, 23, 14, 14)
    L.gate(5, 6, 14)
    L.gate(17, 18, 14)
    L.region_seeds = [(4, 3), (4, 20)]
    return L, dict(golds=5)


def lay_core(rng):
    L = Lay("THE CORE")
    L.steel(1, 1, 0, 18), L.steel(22, 22, 0, 18), L.steel(1, 22, 18, 18)
    L.gate(11, 12, 18)
    L.steel(7, 16, 3, 3), L.steel(7, 7, 3, 11), L.steel(16, 16, 3, 11), L.steel(7, 16, 11, 11)
    L.gate(11, 12, 11)
    for c in range(10, 14):
        for r in (12, 13):
            L.halls.add((r, c))
    L.region_seeds = [(1, 3), (6, 9)]
    return L, dict(golds=6, core=True)


LAYOUTS = {"vault": lay_vault, "funnel": lay_funnel, "pipe": lay_pipe, "twin": lay_twin, "core": lay_core}


def build_layout(name, seed):
    rng = random.Random(seed * 7 + 3)
    L, opt = LAYOUTS[name](rng)
    regions = [flood(L, s) for s in L.region_seeds]
    if opt.get("core"):
        regions[0] -= regions[1]
        fill_region(L, regions[0], rng, golds=opt["golds"], hard=0.2, armour=0.04)
        for r, c in regions[1]:
            if (r, c) not in L.halls:
                L.g[r][c], L.colour[r][c] = 3, 9
        for rc in rng.sample(sorted(c for c in regions[1] if L.g[c[0]][c[1]] > 0), 6):
            L.gold.add(rc)
            L.g[rc[0]][rc[1]] = 1
    else:
        for reg in regions:
            fill_region(L, reg, rng, golds=opt["golds"])
    if opt.get("door"):
        for r in (9, 10):
            for c in (0, 1):
                L.g[r][c], L.colour[r][c] = 3, 9
    return L, regions


# ------------------------------------------------------------------ simulation
class Ball:
    __slots__ = ("x", "y", "vx", "vy", "reg", "bomb", "noise", "held")

    def __init__(self, x, y, vx, vy, reg=0):
        self.x, self.y, self.vx, self.vy, self.reg = x, y, vx, vy, reg
        self.bomb, self.noise, self.held = False, 0.0, 0.0


def cell_of(x, y):
    return int((y - Y0) // CH), int((x - X0) // CW)


def sim(layout: str, seed: int, t_cap: float, aim_sigma: float, samples=None, lay_seed=0):
    rng = random.Random(seed)
    L, regions = build_layout(layout, lay_seed)
    g = [row[:] for row in L.g]
    regmap = [[0] * COLS for _ in range(ROWS)]
    for k, reg in enumerate(regions, 1):
        for r, c in reg:
            regmap[r][c] = k
    left = [sum(1 for r, c in reg if g[r][c] > 0) for reg in regions]
    total0 = sum(left)
    gold = set(L.gold)
    events, caps = [], []  # events: (t, kind, ...)
    rec = {"px": [], "pw": [], "b": [], "n": [], "spare": [], "t": []}
    gate_pts = [((sum(c for _, c in gc) / len(gc) + 0.5) * CW + X0, (gc[0][0] + 1) * CH + Y0) for gc in L.gates]
    # which gate leads into which region (from the outside, region 0)
    gate_reg = []
    for gc in L.gates:
        r, c = gc[0]
        gate_reg.append(regmap[r - 1][c] if r > 0 else 0)
    outer_gates = [i for i, gc in enumerate(L.gates) if gc[0][0] + 1 >= ROWS or regmap[gc[0][0] + 1][gc[0][1]] == 0]

    px, pw = (X0 + XR) / 2, PW
    balls: list[Ball] = []
    spare = 2
    serve_at = 0.35
    t = 0.0
    fire_until = big_until = -1.0
    first_in = {}
    clear_t = None
    lost_all_t = None
    combo_t = -9.0
    steel_snd = -9.0
    si = 0
    ai_target = px
    remaining_curve = [(0.0, total0)]

    def bricks_left():
        return sum(left)

    def jitter(b, deg, steel=False):
        a = math.atan2(b.vy, b.vx) + math.radians(rng.uniform(-deg, deg))
        b.vx, b.vy = SPEED * math.cos(a), SPEED * math.sin(a)
        if abs(b.vy) < 0.3 * SPEED:
            b.vy = math.copysign(0.3 * SPEED, b.vy or 1)
            b.vx = math.copysign(math.sqrt(SPEED ** 2 - b.vy ** 2), b.vx or 1)
        if abs(b.vx) < 0.1 * SPEED:
            b.vx = math.copysign(0.1 * SPEED, b.vx or rng.choice((-1, 1)))
            b.vy = math.copysign(math.sqrt(SPEED ** 2 - b.vx ** 2), b.vy)

    def destroy(r, c, cause):
        nonlocal clear_t
        if g[r][c] <= 0:
            return
        g[r][c] = EMPTY
        k = regmap[r][c]
        if k:
            left[k - 1] -= 1
        events.append((t, "break", r * COLS + c, cause))
        remaining_curve.append((t, bricks_left()))
        if k and left[k - 1] == 0 and bricks_left() > 0:
            open_region(k)
        drop = (r, c) in gold or rng.random() < (0.025 if cause == 0 else 0.008)
        if drop and len(caps) < 400:
            kind = rng.choices(POWERS, P_WEIGHT)[0]
            if (r, c) in gold and kind == "nuke" and rng.random() < 0.5:
                kind = "multi"
            caps.append({"t0": t, "x": X0 + (c + 0.5) * CW, "y": Y0 + (r + 0.5) * CH, "k": kind, "t1": None, "got": 0})
        if clear_t is None and bricks_left() == 0:
            clear_t = t

    def open_region(k):
        """A vault is empty: an inner core shatters its ring (balls join the outer vault),
        an outer vault opens its gate (balls fall out and go after the next vault)."""
        reg = regions[k - 1]
        parent = 0
        for i, gc in enumerate(L.gates):
            if gate_reg[i] == k:
                r, c = gc[0]
                if r + 1 < ROWS:
                    parent = regmap[r + 1][c]
        rs, cs = [r for r, _ in reg], [c for _, c in reg]
        ra, rb, ca, cb = min(rs) - 1, max(rs) + 1, min(cs) - 1, max(cs) + 1
        opened = []
        if parent:
            for r in range(max(0, ra), min(ROWS - 1, rb) + 1):
                for c in range(max(0, ca), min(COLS - 1, cb) + 1):
                    if g[r][c] in (STEEL, GATE):
                        g[r][c] = EMPTY
                        opened.append(r * COLS + c)
            events.append((t, "shatter", k, opened))
        else:
            for i, gc in enumerate(L.gates):
                if gate_reg[i] == k:
                    for r, c in gc:
                        g[r][c] = EMPTY
                        opened.append(r * COLS + c)
            events.append((t, "release", k, opened))
        for r, c in reg:
            regmap[r][c] = parent
        for cell in opened:
            regmap[cell // COLS][cell % COLS] = parent
        for b in balls:
            if b.reg == k:
                b.reg = parent

    def boom(cx, cy, rad, kind):
        events.append((t, "boom", round(cx), round(cy), rad, kind))
        rr, cc = cell_of(cx, cy)
        n = int(rad) + 1
        for r in range(rr - n, rr + n + 1):
            for c in range(cc - n, cc + n + 1):
                if 0 <= r < ROWS and 0 <= c < COLS and g[r][c] > 0 and math.hypot(r - rr, (c - cc) * CW / CH * 0.75) <= rad:
                    destroy(r, c, 2)

    def hit(b, r, c):
        nonlocal steel_snd
        v = g[r][c]
        if v == STEEL or v == GATE:
            if t - steel_snd > 0.07:
                events.append((t, "steel"))
                steel_snd = t
            return True
        if b.bomb:
            b.bomb = False
            boom(X0 + (c + 0.5) * CW, Y0 + (r + 0.5) * CH, 1.7, "bomb")
            return True
        if v > 1:
            g[r][c] = v - 1
            events.append((t, "hit", r * COLS + c))
        else:
            destroy(r, c, 0)
        return True

    def solid(v, axis_y, vy):
        if v == STEEL or v > 0:
            return True
        if v == GATE:
            return axis_y and vy > 0
        return False

    def collide(b, axis_y):
        r0, c0 = cell_of(b.x - R, b.y - R)
        r1, c1 = cell_of(b.x + R - 0.01, b.y + R - 0.01)
        best = None
        fire = t < fire_until
        for r in range(max(0, r0), min(ROWS - 1, r1) + 1):
            for c in range(max(0, c0), min(COLS - 1, c1) + 1):
                v = g[r][c]
                if not solid(v, axis_y, b.vy):
                    continue
                if fire and v > 0 and not b.bomb:
                    destroy(r, c, 1)
                    continue
                if axis_y:
                    d = abs((c + 0.5) * CW + X0 - b.x)
                else:
                    d = abs((r + 0.5) * CH + Y0 - b.y)
                if best is None or d < best[0]:
                    best = (d, r, c)
        if best is None:
            return
        _, r, c = best
        v = g[r][c]
        if axis_y:
            if b.vy > 0:
                b.y = Y0 + r * CH - R - 0.01
            else:
                b.y = Y0 + (r + 1) * CH + R + 0.01
            b.vy = -b.vy
        else:
            if b.vx > 0:
                b.x = X0 + c * CW - R - 0.01
            else:
                b.x = X0 + (c + 1) * CW + R + 0.01
            b.vx = -b.vx
        hit(b, r, c)
        jitter(b, 4.0 if v in (STEEL, GATE) else 1.5)

    def land_x(b):
        """Where an outside ball meets the paddle line (side walls only), and when."""
        if b.vy <= 0:
            return None
        tt = (PY - R - b.y) / b.vy
        if tt < 0:
            return None
        x = b.x + b.vx * tt
        lo, hi = X0 + R, XR - R
        span = hi - lo
        u = (x - lo) % (2 * span)
        return (lo + (u if u <= span else 2 * span - u), tt)

    def aim_theta(x_from):
        if not outer_gates:
            return 0.0
        # the gate whose vault still has the most bricks
        i = max(outer_gates, key=lambda i: (left[gate_reg[i] - 1] if gate_reg[i] else 0, -i))
        gx, gy = gate_pts[i]
        best = None
        for mx in (gx, 2 * (X0 + R) - gx, 2 * (XR - R) - gx):
            th = math.atan2(mx - x_from, PY - gy)
            if best is None or abs(th) < abs(best):
                best = th
        return max(-1.0, min(1.0, best / math.radians(60)))

    def launch(x, u):
        th = u * math.radians(60)
        return Ball(x, PY - R - 0.5, SPEED * math.sin(th), -SPEED * math.cos(th))

    def record():
        rec["t"].append(round(t, 4))
        rec["px"].append(round(px))
        rec["pw"].append(round(pw))
        flat = []
        for b in balls:
            flat += [round(b.x), round(b.y), (1 if t < fire_until else 0) + (2 if b.bomb else 0) + (4 if b.reg else 0)]
        if held is not None:
            flat += [round(held_x()), round(PY - R), 8]
        rec["b"].append(flat)
        rec["n"].append(sum(1 for b in balls if b.reg))
        rec["spare"].append(spare)

    held = None  # a ball resting on the paddle before a serve: u offset

    def held_x():
        return px + (held or 0) * pw / 2

    shots = 0
    pv, read_err, fidget = 0.0, 0.0, 0.0

    def nerves():
        """The first shots at the gate are wild; it settles in after a few tries."""
        return 2.4 if shots < 2 else 1.6 if shots < 5 else 1.0

    steps = int(t_cap * FPS * SUB)
    for step in range(steps + 1):
        t = step * DT
        if samples is not None:
            while si < len(samples) and samples[si] <= t + 1e-9:
                record()
                si += 1
        if clear_t is not None or lost_all_t is not None:
            if samples is None or si >= len(samples):
                break
            continue
        # ---- AI + paddle + capsules, once per video frame
        if step % SUB == 0:
            pw_t = PW_BIG if t < big_until else PW
            pw += (pw_t - pw) * 0.2
            outside = [b for b in balls if b.reg == 0]
            if not outside and held is None and spare > 0 and t >= serve_at:
                held = 0.0
                spare -= 1
                serve_t = t + 0.45
                events.append((t, "serve"))
            threat = None
            for b in outside:
                lx = land_x(b)
                if lx and (threat is None or lx[1] < threat[1]):
                    threat = (b, lx[1], lx[0])
            if held is not None:
                ai_target = (X0 + XR) / 2 + math.sin(seed + t) * 120
                if t >= serve_t:
                    u = aim_theta(px) + rng.gauss(0, aim_sigma * nerves())
                    nb = launch(px, max(-0.9, min(0.9, u)))
                    balls.append(nb)
                    held = None
                    shots += 1
            elif threat is not None and threat[1] < 1.6:
                b, tt, lx = threat
                if b.noise == 0.0:
                    b.noise = rng.gauss(0, aim_sigma * nerves()) or 1e-6
                    shots += 1
                u = max(-0.85, min(0.85, aim_theta(lx) + b.noise))
                ai_target = lx - u * pw / 2
            else:
                live = [cp for cp in caps if cp["t1"] is None]
                if live:
                    cp = min(live, key=lambda cp: (PY - (cp["y"] + CAP_V * (t - cp["t0"]))))
                    ai_target = cp["x"]
                elif outside:
                    ai_target = outside[0].x
            ai_target = max(X0 + pw / 2, min(XR - pw / 2, ai_target))
            # a human hand: re-reads the ball every ~80 ms, misjudges more when it is far away,
            # accelerates instead of teleporting, overshoots a little and fidgets when idle
            if step % (SUB * 5) == 0:
                far = min(1.0, threat[1] / 1.2) if threat is not None and threat[1] < 1.6 else 1.0
                read_err = rng.gauss(0, 5 + 34 * far)
                fidget = rng.uniform(-30, 30) if threat is None or threat[1] >= 1.6 else 0.0
            goal = max(X0 + pw / 2, min(XR - pw / 2, ai_target + read_err + fidget))
            want = max(-PSPEED, min(PSPEED, (goal - px) * 13))
            dv = max(-PACC / FPS, min(PACC / FPS, want - pv))
            pv += dv
            px = max(X0 + pw / 2, min(XR - pw / 2, px + pv / FPS))
            if px in (X0 + pw / 2, XR - pw / 2):
                pv = 0.0
            # capsules
            for cp in caps:
                if cp["t1"] is not None:
                    continue
                cy = cp["y"] + CAP_V * (t - cp["t0"])
                if cy + 14 >= PY and cy - 14 <= PY + 22 and abs(cp["x"] - px) <= pw / 2 + 20:
                    cp["t1"], cp["got"] = t, 1
                    k = cp["k"]
                    events.append((t, "power", k, round(cp["x"])))
                    if k == "multi":
                        for b in list(balls):
                            if len(balls) >= MAXB:
                                break
                            for da in (-0.45, 0.45):
                                a = math.atan2(b.vy, b.vx) + da
                                nb = Ball(b.x, b.y, SPEED * math.cos(a), SPEED * math.sin(a), b.reg)
                                jitter(nb, 0)
                                balls.append(nb)
                    elif k == "fire":
                        fire_until = max(fire_until, t) + 5.0
                    elif k == "bomb":
                        for b in balls:
                            b.bomb = True
                    elif k == "plus":
                        for du in (-0.35, 0.0, 0.35):
                            if len(balls) < MAXB:
                                balls.append(launch(px, max(-0.9, min(0.9, aim_theta(px) + du))))
                    elif k == "big":
                        big_until = max(big_until, t) + 8.0
                    elif k == "nuke":
                        best, bc = -1, None
                        for reg in regions:
                            for r, c in reg:
                                n = sum(1 for rr in range(r - 3, r + 4) for cc in range(c - 3, c + 4)
                                        if 0 <= rr < ROWS and 0 <= cc < COLS and g[rr][cc] > 0)
                                if n > best:
                                    best, bc = n, (r, c)
                        if bc:
                            boom(X0 + (bc[1] + 0.5) * CW, Y0 + (bc[0] + 0.5) * CH, 3.6, "nuke")
                elif cy > LOSE_Y:
                    cp["t1"] = t
        # ---- balls
        for b in balls:
            b.x += b.vx * DT
            if b.x - R < X0:
                b.x, b.vx = X0 + R, abs(b.vx)
            elif b.x + R > XR:
                b.x, b.vx = XR - R, -abs(b.vx)
            collide(b, False)
            oy = b.y
            b.y += b.vy * DT
            if b.y - R < Y0:
                b.y, b.vy = Y0 + R, abs(b.vy)
            collide(b, True)
            if b.reg == 0 and b.vy > 0 and oy + R <= PY + 1 and b.y + R >= PY and abs(b.x - px) <= pw / 2 + R * 0.7:
                u = max(-1.0, min(1.0, (b.x - px) / (pw / 2)))
                th = u * math.radians(60)
                b.vx, b.vy = SPEED * math.sin(th), -SPEED * math.cos(th)
                b.y = PY - R
                b.noise = 0.0
                events.append((t, "paddle", round(b.x)))
            r, c = cell_of(b.x, b.y)
            if 0 <= r < ROWS and 0 <= c < COLS and g[r][c] not in (STEEL, GATE):
                k = regmap[r][c]
                if k != b.reg and k:
                    if b.reg == 0 or k > b.reg:
                        events.append((t, "in", k, round(b.x), round(b.y), k not in first_in))
                        first_in.setdefault(k, t)
                    b.reg = k
                elif k == 0 and b.reg and r >= 0 and g[r][c] != GATE:
                    pass  # never leaves (one-way gates)
        dead = [b for b in balls if b.y > LOSE_Y]
        for b in dead:
            balls.remove(b)
            events.append((t, "lost", round(b.x)))
            serve_at = t + 0.7
        if dead and not balls and spare == 0 and held is None and clear_t is None:
            lost_all_t = t
            events.append((t, "over"))
    if samples is not None:
        while si < len(samples):
            record()
            si += 1
    return {"events": events, "caps": caps, "rec": rec, "first_in": first_in, "clear_t": clear_t, "lost_all_t": lost_all_t,
            "total": total0, "curve": remaining_curve, "layout": L, "regions": regions, "end_t": t}


def left_at(curve, T):
    i = bisect.bisect_right([c[0] for c in curve], T) - 1
    return curve[max(0, i)][1]


# ------------------------------------------------------------------ story search
def search(spec):
    day = spec["day"]
    layout, prefer = spec["layout"], spec["prefer"]
    best = None
    for k in range(spec.get("seeds", 40)):
        seed = spec["seed0"] + k * 131
        res = sim(layout, seed, 75.0, spec.get("aim", 0.16), lay_seed=spec["seed0"])
        fi = min(res["first_in"].values()) if res["first_in"] else None
        if fi is None or fi < 3.0:
            continue
        ct = res["clear_t"]
        for T in range(22, 56):
            if res["lost_all_t"] is not None and res["lost_all_t"] < T:
                continue
            if ct is not None and ct <= T:
                outcome, margin = "yes", T - ct
                score = 10 - abs(margin - 1.2) * 3
            else:
                outcome = "no"
                n = left_at(res["curve"], T)
                if n == 0:
                    continue
                score = 10 - abs(n - 3) * 1.6
            if outcome != prefer:
                score -= 20
            score -= abs(fi - spec.get("entry", 8)) * 0.6   # the "will it get in?" part should last
            score -= max(0, T - 44) * 0.7 + max(0, 26 - T) * 0.7
            if T % 5:
                score -= 0.6
            if best is None or score > best[0]:
                best = (score, seed, T, outcome, fi, ct)
    if best is None:
        raise RuntimeError(f"{spec['id']}: no seed got in")
    return best


# ------------------------------------------------------------------ sound (8-bit)
def arcade_sound(spec, total_s, i0, P, outcome, ev_bricks, ev_fx, steel_ts, ticks, cellinfo):
    import chip
    mix = A.Mix(total_s)
    day = spec["day"]
    mix.add(chip.jingle_ready(), 0.08, 0.55, limit=False)
    chip.track(mix, i0 / FPS, P, bpm=146 + 4 * day, root=[45, 43, 47, 44, 46][day % 5], seed=spec["seed0"] % 991, gain=0.2, intense_from=P - 7)
    last = -1.0
    for f, cell, kind, _cause in sorted(ev_bricks):
        t = f / FPS
        if t - last < 0.035:
            continue
        last = t
        r, v, gold = cellinfo.get(cell, (0, 1, 0))
        mix.add(chip.silver() if kind == 0 else chip.brick(r), t, 0.32 if kind else 0.26)
    last = -1.0
    for t in steel_ts:
        if t - last > 0.11:
            mix.add(chip.wall(), t, 0.16)
            last = t
    for e in ev_fx:
        t, k = e[0] / FPS, e[1]
        if k == "paddle":
            mix.add(chip.paddle(), t, 0.38)
        elif k == "power":
            mix.add(chip.power(), t, 0.42)
        elif k == "lost":
            mix.add(chip.lost(), t, 0.45)
        elif k == "boom":
            mix.add(chip.boom(e[5] == "nuke"), t, 0.55 if e[5] == "nuke" else 0.42)
        elif k == "in":
            mix.add(chip.gate_in(), t, 0.5 if e[5] else 0.3)
        elif k in ("shatter", "release"):
            mix.add(chip.boom(True), t, 0.6)
            mix.add(chip.gate_in(), t + 0.15, 0.45)
        elif k == "serve":
            mix.add(chip.square(84, 0.08, 0.5, 20), t, 0.25)
    for t in ticks:
        mix.add(chip.tick(), t, 0.45)
    mix.add(chip.jingle_clear() if outcome == "yes" else chip.jingle_over(), P, 0.7, limit=False)
    mix.write(AUDIO / f"{spec['id']}.wav", total_s)


# ------------------------------------------------------------------ build
def timemap(T_end, slow):
    """Sample times (sim seconds) for each video frame; slow = [(t0, t1, rate)]."""
    ts, t = [], 0.0
    while t < T_end:
        ts.append(t)
        rate = 1.0
        for a, b, r in slow:
            if a <= t < b:
                rate = min(rate, r)
        t += rate / FPS
    ts.append(T_end)
    return ts


def build(spec: dict) -> dict:
    score, seed, T, outcome, fi, ct = search(spec)
    end = min(T, ct) if ct is not None and ct <= T else T
    slow = [(fi - 0.3, fi + 0.5, 0.28)]
    if outcome == "yes":
        slow.append((end - 0.6, end + 0.01, 0.3))
    else:
        slow.append((end - 1.6, end + 0.01, 0.45))
    samples = timemap(end, slow)
    res = sim(spec["layout"], seed, end + 0.02, spec.get("aim", 0.16), samples=samples, lay_seed=spec["seed0"])
    L, regions = res["layout"], res["regions"]
    intro = 1.0
    i0 = int(round(intro * FPS))
    nf = len(samples)
    tail = 3.6
    total_frames = i0 + nf + int(tail * FPS)
    vt = lambda st: (i0 + bisect.bisect_left(samples, st - 1e-9)) / FPS  # noqa: E731  sim time -> video seconds
    vf = lambda st: i0 + bisect.bisect_left(samples, st - 1e-9)  # noqa: E731

    regmap = {}
    for k, reg in enumerate(regions, 1):
        for rc in reg:
            regmap[rc] = k
    cells = []
    for r in range(ROWS):
        for c in range(COLS):
            v = L.g[r][c]
            if v != EMPTY:
                cells.append([r, c, v, L.colour[r][c], 1 if (r, c) in L.gold else 0, regmap.get((r, c), 0)])
    ev_bricks, ev_fx, snd = [], [], []
    for e in res["events"]:
        if e[0] > end + 1e-6:
            continue
        f = vf(e[0])
        kind = e[1]
        if kind == "break":
            ev_bricks.append([f, e[2], 1, e[3]])
        elif kind == "hit":
            ev_bricks.append([f, e[2], 0, 0])
        elif kind == "boom":
            ev_fx.append([f, "boom", e[2], e[3], e[4], e[5]])
        elif kind == "power":
            ev_fx.append([f, "power", e[2], e[3]])
        elif kind == "in":
            ev_fx.append([f, "in", e[2], e[3], e[4], 1 if e[5] else 0])
        elif kind == "lost":
            ev_fx.append([f, "lost", e[2]])
        elif kind == "paddle":
            ev_fx.append([f, "paddle", e[2]])
        elif kind == "serve":
            ev_fx.append([f, "serve"])
        elif kind in ("shatter", "release"):
            ev_fx.append([f, kind, e[2], e[3]])
        snd.append((f / FPS, kind))
    caps = []
    for cp in res["caps"]:
        if cp["t0"] > end:
            continue
        t1 = cp["t1"] if cp["t1"] is not None else end
        caps.append([vf(cp["t0"]), vf(min(t1, end)), round(cp["x"]), round(cp["y"]), round(cp["t0"], 4), cp["k"], cp["got"] if cp["t1"] is not None and cp["t1"] <= end else 0])
    rec = res["rec"]
    left_end = left_at(res["curve"], end)
    P = (i0 + nf) / FPS + 0.05
    if outcome == "yes":
        payoff = ["VAULT CLEARED!", f"with {T - ct:.1f} seconds left"]
    else:
        payoff = ["TIME'S UP!", f"{left_end} brick{'s' if left_end != 1 else ''} left"]

    steel_ts = [vt(e[0]) for e in res["events"] if e[1] == "steel" and e[0] <= end]
    ticks = [vt(T - k) for k in range(1, 6) if T - k > 0 and (outcome == "no" or T - k < end)]
    tl = TL(total_frames / FPS)
    tl.step(0.0, 1.0, f"{T} seconds to clear it", "one way in")

    data = {"id": spec["id"], "engine": "breaker", "format": "breaker", "spec": spec, "fps": FPS, "frames": total_frames,
            "steps": tl.steps, "payoffAt": round(P, 3), "payoff": payoff, "outcome": outcome,
            "grid": {"x0": X0, "y0": Y0, "cw": CW, "ch": CH, "cols": COLS, "rows": ROWS, "py": PY, "r": R},
            "layoutName": L.name, "limit": T, "total": res["total"], "left": left_end, "intro": i0, "n": nf,
            "cells": cells, "gates": [[[r, c] for r, c in gc] for gc in L.gates], "regions": len(regions),
            "rt": rec["t"], "px": rec["px"], "pw": rec["pw"], "balls": rec["b"], "inside": rec["n"], "spare": rec["spare"],
            "bricks": ev_bricks, "fx": ev_fx, "caps": caps, "slow": [[vf(a), vf(min(b, end))] for a, b, _ in slow],
            "firstIn": vf(fi), "seed": seed}
    write_data(spec["id"], data)
    arcade_sound(spec, total_frames / FPS, i0, P, outcome, ev_bricks, ev_fx, steel_ts, ticks, {r * COLS + c: (r, v, g) for r, c, v, _, g, _ in cells})
    print(f"{spec['id']}: {L.name} seed {seed} limit {T}s -> {outcome} (in at {fi:.1f}s, clear {ct}) {total_frames / FPS:.1f}s video")
    return data


if __name__ == "__main__":
    for vid in sys.argv[1:]:
        build(load_spec(vid))
