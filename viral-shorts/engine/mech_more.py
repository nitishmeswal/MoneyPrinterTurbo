"""The other nine physics formats: press, bridge, chain reaction, block tower, last ball standing,
shredder, balance scale, hourglass race, trapdoor lottery. Same rules as mech_scenes: real pymunk
physics, kills and breaks on real contact or real impulse, seed choice is the only curation."""

from __future__ import annotations

import math
import os

import pymunk

from mech import BALL, FPS, KILL, SENSOR, World, search, write
from mech_scenes import COLS, CX, DYN, GOLD, GREEN, KIN, RED, X0, X1, drive, late, num, on_kill, setv, teams, text

PRESS = 7
INF = float("inf")


def group(shapes, g):
    for s in shapes:
        s.filter = pymunk.ShapeFilter(group=g)


# ====================================================================== P03 hydraulic press

KF = 20000.0  # force units per displayed ton (50 t is several times the heaviest object's weight)
OBJ = ["marbles", "rubber", "glass", "wood", "jelly"]


def press(spec):
    day = spec["day"]
    obj = OBJ[day - 1]
    prefer = {"rubber": "survived", "glass": "crushed", "wood": "survived", "jelly": "crushed"}.get(obj)
    floor_y = 1300

    def run(spec, seed):
        w = World(seed, sub=8, iters=30)
        rng = w.rng
        w.wall((150, floor_y + 9), (786, floor_y + 9), 18, "steel")
        w.deco(k="rect", x=120, y=floor_y + 18, w=696, h=90, rx=10, fill="#2B2E33", stroke="#16181C", sw=3)
        for x in (100, 836):
            w.deco(k="rect", x=x - 20, y=380, w=40, h=floor_y - 380 + 40, rx=8, fill="#3A3F46", stroke="#16181C", sw=3)
        plate = pymunk.Body(60, INF)
        plate.position = (CX, 520)
        ps = pymunk.Poly.create_box(plate, (600, 60), 4)
        ps.collision_type, ps.friction, ps.elasticity, ps.mat = PRESS, 0.6, 0.0, "steel"
        w.space.add(plate, ps)
        w.space.add(pymunk.GrooveJoint(w.space.static_body, plate, (CX, 300), (CX, 1500), (0, 0)))
        w._entry(plate, "press", "steel", True, w=600, h=60)
        st = {"phase": "approach", "tons": 0.0, "hold": 0, "broken": False, "fail_f": None, "contact": 0.0}

        def vf(body, gravity, damping, dt):
            if st["phase"] == "approach":
                # fast until it's just above the object, then a slow final approach (a real press creeps in)
                body.velocity = (0, 150 if body.position.y + 30 < st.get("top", 2000) - 40 else 40)
            elif st["phase"] == "retract":
                body.velocity = (0, -300)
            elif st["phase"] == "hold":
                body.velocity = (0, min(body.velocity.y, 0) * 0.5)
            else:
                vy = body.velocity.y * 0.97 + st["tons"] * KF / body.mass * dt
                body.velocity = (0, min(vy, 260))
        plate.velocity_func = vf

        def contact(arb, space, data):
            st["contact"] += arb.total_impulse.length
        w.space.on_collision(PRESS, None, post_solve=contact)
        tons_h = {"type": "gauge", "label": "TONS", "max": 50, "x": 46, "y": 470, "h": 560, "pts": [[0, 0]]}
        w.hud.append(tons_h)
        res = {"outcome": None}
        cy = floor_y
        # ------------------------------------------------ the object
        marbles, joints, springs, blob = [], [], [], None
        if obj == "marbles":
            r = 20
            for row in range(10):
                n = 10 - row
                for k in range(n):
                    x = CX + (k - (n - 1) / 2) * (2 * r + 0.5)
                    y = cy - r - row * (2 * r * 0.866 + 0.3)
                    b = w.ball(x, y, r, "glass", el=0.1, fr=0.5, density=1.0)
                    b.load = 0.0
                    b.strength = math.exp(rng.uniform(math.log(10), math.log(80)))  # tons this marble can take (real glass varies a lot)
                    marbles.append(b)

            def load(arb, space, data):
                b = arb.bodies[0]
                b.load = getattr(b, "load", 0.0) + arb.total_impulse.length
            w.space.on_collision(BALL, None, post_solve=load)
            surv = num(w, "SURVIVED", 640, 1430, 56, GREEN, len(marbles))
        elif obj in ("glass", "wood"):
            # a grid of pieces glued along every shared edge by breakable joints (glass: jittered shards, wood: a block tower)
            glass = obj == "glass"
            gx, gy, cw, ch = (6, 4, 62, 58) if glass else (3, 6, 66, 56)
            jit = (14, 12) if glass else (0, 0)
            x0, y0 = CX - gx * cw / 2, cy - gy * ch
            P = [[(x0 + i * cw + (rng.uniform(-jit[0], jit[0]) if 0 < i < gx else 0), y0 + j * ch + (rng.uniform(-jit[1], jit[1]) if 0 < j < gy else 0)) for j in range(gy + 1)] for i in range(gx + 1)]
            grid = {}
            for i in range(gx):
                for j in range(gy):
                    quad = [P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]]
                    mx = sum(p[0] for p in quad) / 4
                    my = sum(p[1] for p in quad) / 4
                    b = w.poly(mx, my, [(p[0] - mx, p[1] - my) for p in quad], obj, el=0.05, fr=0.7, mass=8 if glass else 6)
                    group(b.shapes, 9)
                    grid[(i, j)] = b
            # base limits measured from the press's real joint loads: roughly half the seeds crack before 50 t
            lim = rng.uniform(0.35, 1.0) * 900 / 2600 if glass else rng.uniform(0.45, 1.2) * 1050 / 2600
            for (i, j), b in grid.items():
                for di, dj in ((1, 0), (0, 1)):
                    o = grid.get((i + di, j + dj))
                    if o is None:
                        continue
                    a1 = P[i + di][j + dj] if di else P[i][j + 1]
                    a2 = P[i + 1][j + 1]
                    for q in (0.3, 0.7):
                        p = (a1[0] + (a2[0] - a1[0]) * q, a1[1] + (a2[1] - a1[1]) * q)
                        c = pymunk.PivotJoint(b, o, p)
                        c.collide_bodies = False
                        w.space.add(c)
                        w.breakable(c, lim * 2600 * rng.uniform(0.8, 1.2), fx="shatter" if glass else "crack")
                        joints.append(c)
        else:  # rubber ball (ring + spokes) or jelly (grid)
            hidden = "hidden"
            if obj == "rubber":
                n, R = 26, 150
                ctr = w.ball(CX, cy - R - 8, 10, hidden, mass=3)
                ring = []
                for k in range(n):
                    a = 2 * math.pi * k / n
                    ring.append(w.ball(CX + R * math.cos(a), cy - R - 8 + R * math.sin(a), 13, hidden, mass=0.6, el=0.2, fr=0.9))
                stiff = rng.uniform(900, 2400)
                for k in range(n):
                    a, b = ring[k], ring[(k + 1) % n]
                    for o, s in ((b, 14000), (ring[(k + 2) % n], 5000)):
                        L = (a.position - o.position).length
                        sp = pymunk.DampedSpring(a, o, (0, 0), (0, 0), L, s, 40)
                        w.space.add(sp)
                        springs.append((sp, L, 1.9))
                    sp = pymunk.DampedSpring(ctr, a, (0, 0), (0, 0), R, stiff, 30)
                    w.space.add(sp)
                    springs.append((sp, R, None))
                burst_ratio = rng.uniform(0.26, 0.42)
                blob = {"idx": [w.items.index(b.entry) for b in ring], "fill": "url(#pc" + "E63946" + ")", "stroke": "#7A0F18", "b1": None}
                blob["fill"] = "#D62839"
                soft = ring
            else:
                gx, gy, sp_ = 7, 6, 46
                x0, y0 = CX - (gx - 1) * sp_ / 2, cy - 14 - (gy - 1) * sp_
                g = {}
                for i in range(gx):
                    for j in range(gy):
                        g[(i, j)] = w.ball(x0 + i * sp_, y0 + j * sp_, 13, hidden, mass=0.5, el=0.1, fr=0.9)
                stiff = rng.uniform(500, 1500)
                tear = rng.uniform(1.55, 1.9)
                for (i, j), a in g.items():
                    for di, dj, s in ((1, 0, 1.0), (0, 1, 1.0), (1, 1, 0.6), (-1, 1, 0.6)):
                        o = g.get((i + di, j + dj))
                        if o is None:
                            continue
                        L = (a.position - o.position).length
                        spr_ = pymunk.DampedSpring(a, o, (0, 0), (0, 0), L, stiff * s, 25)
                        w.space.add(spr_)
                        springs.append((spr_, L, tear))
                burst_ratio = None
                per = [g[(i, 0)] for i in range(gx)] + [g[(gx - 1, j)] for j in range(1, gy)] + [g[(i, gy - 1)] for i in range(gx - 2, -1, -1)] + [g[(0, j)] for j in range(gy - 2, 0, -1)]
                blob = {"idx": [w.items.index(b.entry) for b in per], "fill": "rgba(80,230,140,0.55)", "stroke": "rgba(40,160,90,0.9)", "b1": None}
                soft = list(g.values())
        # ------------------------------------------------ run
        st["top"] = min(s.bb.bottom for s in w.space.shapes if s.body.body_type == DYN and s.body is not plate)  # bb.bottom = smallest y = visual top
        while w.f < 40 * FPS:
            st["contact"] = 0.0
            w.step()
            touching = st["contact"] > 1.0
            if st["phase"] == "approach" and touching:
                st["phase"] = "press"
                w.cue("thud", gain=0.5)
            if st["phase"] == "press":
                st["tons"] = min(50.0, st["tons"] + 4.0 / FPS)
                if w.f % 6 == 0:
                    w.cue("tick", gain=0.08)
                if st["tons"] >= 50.0:
                    st["phase"] = "hold"
                    st["hold"] = w.f
                if plate.position.y + 30 > floor_y - 24:
                    st["phase"] = "hold"
                    st["hold"] = w.f
            if st["phase"] == "hold" and w.f > st["hold"] + 70:
                st["phase"] = "retract"
                st["retract"] = w.f
            if st["phase"] == "retract" and w.f > st["retract"] + 110:
                break
            setv(w, tons_h, round(st["tons"]))
            # breaking
            if obj == "marbles":
                for b in marbles:
                    if b in w.dead:
                        continue
                    t = getattr(b, "load", 0.0) * FPS / KF
                    b.load = 0.0
                    if t > b.strength and w.f > 30:  # the first half second is the pile settling into place
                        x, y = b.position
                        w.kill(b, "shatter")
                        for k in range(5):
                            a = 2 * math.pi * k / 5 + rng.uniform(0, 1)
                            pts = [(0, 0), (12 * math.cos(a), 12 * math.sin(a)), (12 * math.cos(a + 1.1), 12 * math.sin(a + 1.1))]
                            sh = w.poly(x, y, pts, "glass", el=0.2, fr=0.4, k="shard")
                            sh.velocity = (math.cos(a + 0.5) * rng.uniform(150, 500), math.sin(a + 0.5) * rng.uniform(150, 500) - 100)
                        st["fail_f"] = st["fail_f"] or w.f
                setv(w, surv, sum(1 for b in marbles if b not in w.dead))
            elif obj in ("glass", "wood"):
                broke = sum(1 for c in joints if c in w.broken)
                if broke and st["fail_f"] is None:
                    st["fail_f"] = w.f
                if broke > len(joints) * 0.25 and not st["broken"]:
                    st["broken"] = True
                    w.event("shake", CX, cy, size=26)
            else:
                if not st["broken"]:
                    bad = False
                    for sp, L, mx in springs:
                        cur = (sp.a.position - sp.b.position).length
                        if (mx and cur > L * mx) or (burst_ratio and mx is None and cur < L * burst_ratio):
                            bad = True
                            break
                    if bad:
                        st["broken"], st["fail_f"] = True, w.f
                        for sp, _, _ in springs:
                            w.space.remove(sp)
                        c0 = sum((b.position for b in soft), pymunk.Vec2d(0, 0)) / len(soft)
                        for b in soft:
                            d = (b.position - c0)
                            b.velocity = d.normalized() * rng.uniform(500, 900) if d.length > 1 else (0, -400)
                            b.entry["m"] = "rubber" if obj == "rubber" else "jelly"
                            b.entry["c"] = "#D62839" if obj == "rubber" else "#50E68C"
                        blob["b1"] = w.f
                        w.event("pop", c0.x, c0.y, "#D62839" if obj == "rubber" else "#50E68C", 70)
                        w.event("shake", c0.x, c0.y, size=34)
                        w.cue("crash", gain=0.6)
        # ------------------------------------------------ outcome
        ff = st["fail_f"]
        if obj == "marbles":
            alive = sum(1 for b in marbles if b not in w.dead)
            if os.environ.get("MDEBUG"):
                print("marbles alive", alive, "tons", round(st["tons"]), flush=True)
            if not 3 <= alive <= len(marbles) - 5:
                return w, None
            out = "count"
            res = {"score": 10 - abs(alive / len(marbles) - 0.4) * 10 + (late(ff / w.f, 0.55) if ff else 0), "alive": alive, "n": len(marbles), "fail_f": ff, "tons": round(st["tons"])}
        elif obj in ("glass", "wood"):
            if os.environ.get("MDEBUG"):
                print("joints peak load / limit", round(w.max_ratio, 3), "lim", round(lim, 2), flush=True)
            out = "crushed" if st["broken"] else "survived"
            res = {"score": 5 + (late(ff / w.f, 0.55) * 5 if ff else 0), "tons": round(st["tons"]), "fail_f": ff, "broke": sum(1 for c in joints if c in w.broken)}
        else:
            out = "crushed" if st["broken"] else "survived"
            res = {"score": 5 + (late(ff / w.f, 0.55) * 5 if ff else 3), "tons": round(st["tons"]), "fail_f": ff}
        res["outcome"] = out
        res["end"] = w.f
        res["blob"] = blob
        if ff is not None:  # the tonnage on the gauge at the moment it failed (not the press's final value)
            res["fail_tons"] = max([v for f, v in tons_h["pts"] if f <= ff] or [0])
        return w, res

    w, res = search(spec, run, 8, prefer)
    blob = res.pop("blob")
    extra = {"blobs": [blob]} if blob else {}
    ff = res.get("fail_f")
    slows = [(ff - 20, ff + 70, 0.25)] if ff else []
    if obj == "marbles":
        pay = [f"{res['alive']} SURVIVED", f"of {res['n']} marbles at {res['tons']} tons", GREEN]
        pf = res["end"] - 60
    elif res["outcome"] == "survived":
        pay = ["IT SURVIVED!", f"all {res['tons']} tons", GREEN]
        pf = res["end"] - 100
    else:
        ft = res.get("fail_tons", res["tons"])
        pay = ["CRUSHED!", f"it gave up at {ft} tons" if ft >= 1 else "it shattered on contact", RED]
        pf = (ff or res["end"]) + 40
    return write(spec, w, payoff_sim=pf, payoff=pay, slows=slows, steps=[(0.2, 2.2, "Will it survive?", "the press goes up to 50 tons")], extra=extra, meta=res)


# ====================================================================== P06 bridge load test

def bridge(spec):
    day = spec["day"]
    mat = "steel" if day in (4,) else ("wood" if day in (1, 3) else "steel")

    def run(spec, seed):
        w = World(seed, sub=10, iters=40)
        rng = w.rng
        L0, R0, yb, hgt = 150, 786, 1040, 100
        w.spolygon([(X0, yb + 6), (L0, yb + 6), (L0, 1400), (X0, 1400)], "concrete")
        w.spolygon([(R0, yb + 6), (X1, yb + 6), (X1, 1400), (R0, 1400)], "concrete")
        n = 8
        pw = (R0 - L0) / n
        bot, top = [], []
        for k in range(n + 1):
            b = w.ball(L0 + k * pw, yb, 7, "steel", mass=1.5, el=0.0)
            group(b.shapes, 5)
            bot.append(b)
        for k in range(n):
            b = w.ball(L0 + (k + 0.5) * pw, yb - hgt, 7, "steel", mass=1.0, el=0.0)
            group(b.shapes, 5)
            top.append(b)
        for b in (bot[0], bot[-1]):
            w.space.add(pymunk.PivotJoint(w.space.static_body, b, b.position))
        strength = rng.uniform(0.75, 1.3) * (1.2 if mat == "steel" else 1.0)
        base = 5200 * strength

        def member(a, b, k):
            c = pymunk.PinJoint(a, b)
            w.space.add(c)
            L = w.link(a, b, mat, 10 if mat == "steel" else 12)
            w.breakable(c, base * k * rng.uniform(0.8, 1.2), L)
        for k in range(n):
            plank = w.box(L0 + (k + 0.5) * pw, yb + 8, pw, 14, mat, density=0.5, el=0.0, fr=0.8)
            group(plank.shapes, 5)
            for end, nb in ((-pw / 2, bot[k]), (pw / 2, bot[k + 1])):
                c = pymunk.PivotJoint(plank, nb, (plank.position.x + end, yb))
                w.space.add(c)
                w.breakable(c, base * 1.6 * rng.uniform(0.8, 1.2), None)
            member(bot[k], top[k], 1.0)
            member(top[k], bot[k + 1], 1.0)
            if k < n - 1:
                member(top[k], top[k + 1], 1.2)
        count = num(w, "BALLS", CX, 1420, 92, GOLD, 0)
        dropped = 0
        first = None
        while w.f < 55 * FPS:
            if first is None and w.f % 7 == 0 and w.f > 40:
                w.ball(rng.uniform(300, 636), 450, 12, "steel", density=3.0, el=0.05, fr=0.6)
                dropped += 1
                setv(w, count, dropped)
            w.step()
            if first is None and any(L["b1"] is not None for L in w.links):
                first = w.f
                w.event("shake", CX, yb, size=30)
            if first and w.f > first + 200:
                break
        if first is None:
            return w, None
        res = {"score": 8 + min(dropped, 400) / 80 + late(first / w.f, 0.8), "n": dropped, "first": first, "end": w.f, "outcome": "broke"}
        return w, res

    w, res = search(spec, run, 8)
    f0 = res["first"]
    return write(spec, w, payoff_sim=f0 + 80, payoff=[f"{res['n']} BALLS", "is what it took to break it", GOLD], slows=[(f0 - 30, f0 + 60, 0.25)],
                 steps=[(0.2, 2.2, "How many balls?", "guess before it snaps")], meta=res)


# ====================================================================== P09 chain reaction

def chain(spec):
    day = spec["day"]
    prefer = ["yes", "no", "yes", "yes", "no"][day - 1]
    mir = day % 2 == 0

    def run(spec, seed):
        w = World(seed, sub=8, iters=20)
        rng = w.rng
        M = (lambda x: 936 - x) if mir else (lambda x: x)
        j = lambda v, s=6: v + rng.uniform(-s, s)  # noqa: E731
        st = {"stage": 0}
        stages = teams(w, [("ROLL", "#00C2C7", 0), ("DOMINOES", "#FF8C42", 0), ("SEESAW", "#9B5DE5", 0), ("BELL", GOLD, 0)], y=1320)
        for it in stages["items"]:
            it["showNum"] = False

        def stage(k):
            st.setdefault("seen", set()).add(k)
            if st["stage"] < k:
                st["stage"] = k
                setv(w, stages["items"][k - 1], 1)
                w.cue("bell", 72 + 3 * k, gain=0.3)
        # 1 ramp + start ball
        sm = -1 if mir else 1  # +1: the machine runs left to right
        # 1 a long ramp down to the left, a back wall, and a landing slope that turns the ball back to the right
        w.wall((M(56), 420), (M(56), 900), 14)
        w.wall((M(860), 500), (M(200), j(640)), 14)
        start = w.ball(M(830), 470, 22, "steel", density=3.0, el=0.1, fr=0.7)
        ly = 772
        w.wall((M(62), 650), (M(190), ly), 14)
        # 2 dominoes on a flat ledge; the last one shoves a heavy steel ball off the end
        w.wall((M(190), ly), (M(440), ly), 14)
        dom = [w.box(M(j(246 + k * 29, 1.5)), ly - 67, 20, 120, "wood", density=j(0.5, 0.1), el=0.0, fr=0.7) for k in range(6)]
        heavy = w.ball(M(j(424, 2)), ly - 29, 22, "steel", density=j(3.0, 0.6), el=0.05, fr=0.3)
        w.wall((M(440), ly), (M(462), ly + 6), 10)
        w.wall((M(532), 700), (M(532), 860), 10)  # guide: the steel ball drops onto the raised end of the seesaw
        # 3 seesaw: the steel ball lands on the raised right end; the gold ball on the low left end is thrown over the pivot
        pv = (M(j(362, 6)), 1100)
        w.wall((M(80), 1178), (M(560), 1178), 14, "concrete")
        w.deco(k="poly", pts=[[pv[0] - 26, 1171], [pv[0], pv[1]], [pv[0] + 26, 1171]], m="steel")
        half = j(180, 6)
        lipx = -(half - 6) * sm
        plank = w.segs_body(pv[0], pv[1], [((-half, 0), (half, 0)), ((lipx, 0), (lipx, -26))], 14, "wood", kind=DYN, mass=j(4.0, 1.0))
        plank.angle = -0.36 * sm
        plank.entry["t"][2] = round(plank.angle * 1000)
        w.space.add(pymunk.PivotJoint(w.space.static_body, plank, pv))
        ex = pv[0] - (half - 30) * math.cos(0.36) * sm
        launch = w.ball(ex, pv[1] + (half - 30) * math.sin(0.36) - 28, 18, "gold", GOLD, density=j(0.9, 0.25), el=0.3, fr=0.6)
        # 4 funnel + bell
        fx = M(j(700, 25))
        w.wall((fx - 150, 870), (fx - 30, 990), 12)
        w.wall((fx + 150, 870), (fx + 30, 990), 12)
        bell = w.peg(fx, 1236, 42, "brass", el=0.6)
        bell.collision_type = SENSOR
        w.deco(k="rect", x=fx - 6, y=1272, w=12, h=120, fill="#6E5017")

        def ding(arb, space, data):
            if st["stage"] < 4:
                stage(4)
                b = arb.bodies[0]
                w.event("ding", fx, 1230, None, 40)
                w.cue("ding", gain=0.7)
                st["ding_f"] = w.f
                del b
        w.space.on_collision(BALL, SENSOR, begin=ding)
        launched = False
        while w.f < 30 * FPS:
            w.step()
            if w.f == 10:
                stage(1)
            if st["stage"] >= 1 and abs(dom[-1].angle) > 0.6:
                stage(2)
            if st["stage"] >= 2 and not launched and launch.velocity.y < -250:
                launched = True
                stage(3)
            if st["stage"] == 4 and w.f > st["ding_f"] + 90:
                break
            if launched and launch.position.y > 1420 and st["stage"] < 4:
                break
            if w.f > 22 * FPS and not launched:
                break
        out = "yes" if st["stage"] == 4 else "no"
        if os.environ.get("MDEBUG"):
            print("chain stage", st["stage"], "start", [round(v) for v in start.position], "last", [round(v) for v in dom[-1].position], "heavy", [round(v) for v in heavy.position],
                  "dom0", round(dom[0].angle, 2), "dom6", round(dom[-1].angle, 2), "plank", round(plank.angle, 2), "launch", [round(v) for v in launch.position], flush=True)
        if st["stage"] < 3 and out == "no":
            return w, None  # it must at least launch, so a fail is a near miss
        if not {1, 2, 3} <= st.get("seen", set()):
            return w, None  # every stage has to really happen (no skipped dominoes)
        d = abs(launch.position.x - fx)
        res = {"score": (8 if out == "yes" else 10 - min(d, 300) / 60), "outcome": out, "stage": st["stage"], "end": w.f}
        res["pf"] = st.get("ding_f", w.f - 30)
        return w, res

    w, res = search(spec, run, 40, prefer)
    pay = ["IT RANG!", "the whole chain worked", GOLD] if res["outcome"] == "yes" else ["SO CLOSE!", "it missed the bell", RED]
    pf = res["pf"]
    return write(spec, w, payoff_sim=pf + 20, payoff=pay, slows=[(pf - 70, pf + 10, 0.35)], steps=[(0.2, 2.2, "Will it ring the bell?", "one push starts it all")], meta=res)


# ====================================================================== P11 block tower

def jenga(spec):
    day = spec["day"]

    def run(spec, seed):
        w = World(seed, sub=8, iters=25)
        rng = w.rng
        fy = 1300
        w.wall((CX - 260, fy + 8), (CX + 260, fy + 8), 16, "concrete")
        layers = []
        bh = 38
        y = fy - bh / 2
        for L in range(15):
            row = []
            if L % 2 == 0:
                for k in (-1, 0, 1):
                    b = w.box(CX + k * 70 + rng.uniform(-1.2, 1.2), y, 66 + rng.uniform(-1, 1), bh - rng.uniform(0, 0.8), "wood", density=0.5, el=0.0, fr=0.65)
                    row.append(b)
            else:
                row.append(w.box(CX + rng.uniform(-1.5, 1.5), y, 208, bh - rng.uniform(0, 0.8), "wood", density=0.5, el=0.0, fr=0.65))
            layers.append(row)
            y -= bh
        pulls_h = num(w, "PULL", CX, 1420, 92, GOLD, 0)
        cand = [(L, k) for L in range(2, 12, 2) for k in range(3)]
        rng.shuffle(cand)
        top0 = layers[-1][0].position.y
        npull, fell = 0, None
        nxt = 120
        aimed = None
        while w.f < 50 * FPS:
            if fell is None and cand and w.f == nxt - 36:
                L, k = cand[0]
                aimed = layers[L][k]
                w.event("aim", aimed.position.x, aimed.position.y)
            if fell is None and cand and w.f == nxt:
                L, k = cand.pop(0)
                b = layers[L][k]
                if b not in w.dead:
                    w.events.append([w.f, "pull", round(b.position.x, 1), round(b.position.y, 1), [66, bh], 0])
                    w.kill(b, None)
                    w.cue("whoosh", gain=0.35)
                    npull += 1
                    setv(w, pulls_h, npull)
                    for o in layers[L] + (layers[L + 1] if L + 1 < len(layers) else []):
                        if o is not b and o not in w.dead:
                            o.apply_impulse_at_local_point((rng.uniform(-60, 60), 0))
                nxt = w.f + rng.randint(108, 140)
            w.step()
            if fell is None:
                tilt = max(abs(b.angle) for row in layers for b in row if b not in w.dead)
                drop = layers[-1][0].position.y - top0
                if tilt > 0.3 or drop > 26:
                    fell = w.f
                    w.event("shake", CX, 900, size=22)
            if fell and w.f > fell + 170:
                break
            if not cand and fell is None and w.f > nxt + 120:
                break
        if fell is None:
            if day != 5:
                return w, None
            res = {"score": 6, "outcome": "stood", "pulls": npull, "end": w.f, "fell": None}
        else:
            if not 5 <= npull <= 14:
                return w, None
            res = {"score": 6 + npull / 2 + late(fell / w.f, 0.8), "outcome": "fell", "pulls": npull, "end": w.f, "fell": fell}
        return w, res

    w, res = search(spec, run, 20, "stood" if day == 5 else "fell")
    if res["fell"]:
        f0 = res["fell"]
        return write(spec, w, payoff_sim=f0 + 60, payoff=[f"PULL #{res['pulls']}!", "that's the one that dropped it", RED], slows=[(f0 - 40, f0 + 50, 0.3)],
                     steps=[(0.2, 2.2, "Which pull drops it?", "comment the number")], meta=res)
    return write(spec, w, payoff_sim=res["end"] - 60, payoff=["IT STOOD!", f"{res['pulls']} pulls and still up", GREEN], steps=[(0.2, 2.2, "Which pull drops it?", "comment the number")], meta=res)


# ====================================================================== P12 last ball standing

def last_standing(spec):
    def run(spec, seed):
        w = World(seed, sub=4, iters=12)
        rng = w.rng
        prof = [(120, 975), (200, 1025), (300, 1055), (CX, 1066), (636, 1055), (736, 1025), (816, 975)]
        for a, b in zip(prof, prof[1:]):
            w.wall(a, b, 16, "steel", el=0.3, fr=0.5)
        w.deco(k="rect", x=X0, y=1360, w=X1 - X0, h=60, rx=10, fill="rgba(255,90,20,0.55)")
        w.sensor((X0 - 200, 1380), (X1 + 200, 1380), 20, KILL)
        on_kill(w, KILL)
        piv = (CX, 600)
        L = 1066 - 600 - 8 - 45 - 20
        ham = w.segs_body(piv[0], piv[1], [((0, 0), (0, L - 30))], 14, "steel", kind=KIN)
        head = w.box(piv[0], piv[1] + L, 70, 90, "hazard", kind=KIN)
        w.deco(k="peg", x=piv[0], y=piv[1], r=16, m="steel")
        A0, om = rng.uniform(0.35, 0.45), rng.uniform(1.5, 1.9)
        ph = rng.choice([0, math.pi])

        def ang(t):
            A = min(1.1, A0 + 0.016 * t)
            return A * math.sin(om * t * (1 + 0.006 * t) + ph)
        drive(w, ham, lambda t: (piv[0], piv[1], ang(t)))
        drive(w, head, lambda t: (piv[0] - L * math.sin(ang(t)), piv[1] + L * math.cos(ang(t)), ang(t)))
        cols = COLS[:6]
        teams_h = teams(w, [(n, c, 7) for n, c in cols], y=1300)
        balls = []
        k = 0
        for row in range(6):
            for col in range(7):
                x = 220 + col * 82 + rng.uniform(-6, 6)
                y = 860 + row * -40
                ci = k % 6
                b = w.ball(x, y, 17, "plastic", cols[ci][1], el=0.35, fr=0.5)
                b.team = ci
                balls.append(b)
                k += 1
        leader_changes, leader = 0, None
        winner, wf = None, None
        while w.f < 55 * FPS:
            w.step()
            cnt = [0] * 6
            for b in balls:
                if b not in w.dead:
                    cnt[b.team] += 1
            for i in range(6):
                setv(w, teams_h["items"][i], cnt[i])
            live = [i for i in range(6) if cnt[i]]
            top = max(range(6), key=lambda i: cnt[i])
            if cnt[top] and top != leader and sorted(cnt)[-1] != sorted(cnt)[-2]:
                leader_changes += 1
                leader = top
            if len(live) == 1 and winner is None:
                winner, wf = live[0], w.f
            if winner is not None and w.f > wf + 120:
                break
            if not live:
                return w, None
        if winner is None:
            return w, None
        sc = late(wf / (55 * FPS), 0.75) * 6 + leader_changes * 0.7
        return w, {"score": sc, "winner": cols[winner][0], "wf": wf, "end": w.f, "left": cnt[winner]}

    w, res = search(spec, run, 10)
    wf = res["wf"]
    return write(spec, w, payoff_sim=wf + 10, payoff=[f"{res['winner']} WINS!", "last colour standing", GREEN], slows=[(wf - 50, wf + 10, 0.35)],
                 steps=[(0.2, 2.2, "Pick your colour", "last one on the platform wins")], meta=res)


# ====================================================================== P13 shredder drop

def shredder(spec):
    def run(spec, seed):
        w = World(seed, sub=6, iters=14)
        rng = w.rng
        R, cy = 110, 1170
        om = rng.uniform(3.2, 4.6)
        rolls = []
        for sx, sgn in ((CX - 118, 1), (CX + 118, -1)):
            body = pymunk.Body(body_type=KIN)
            body.position = (sx, cy)
            shapes = [pymunk.Circle(body, R)]
            for k in range(12):
                a = 2 * math.pi * k / 12
                ca, sa = math.cos(a), math.sin(a)
                pts = [(ca * R - sa * -14, sa * R + ca * -14), (ca * R - sa * 14, sa * R + ca * 14), (ca * (R + 24) - sa * 12, sa * (R + 24) + ca * 12), (ca * (R + 24) - sa * -12, sa * (R + 24) + ca * -12)]
                shapes.append(pymunk.Poly(body, pts))
            for s in shapes:
                s.elasticity, s.friction, s.collision_type, s.mat = 0.95, 0.8, 2, "steel"
            w.space.add(body, *shapes)
            w._entry(body, "gear", "steel", True, r=R, teeth=12)
            body.angular_velocity = sgn * om
            rolls.append(body)
        w.sensor((CX - 26, cy + 10), (CX + 26, cy + 10), 30, KILL)
        on_kill(w, KILL, fx="pop")
        w.wall((X0, 420), (X0, 1400), 16)
        w.wall((X1, 420), (X1, 1400), 16)
        w.wall((X0, 1400), (X1, 1400), 14)
        w.wall((CX - 60, 1300), (CX + 60, 1300), 10)
        for sx in (CX - 240, CX + 240):  # low dividers: the SAFE bins are outside them
            w.wall((sx, 1300), (sx, 1400), 10)
        st = {"safe": 0}
        safe_h = num(w, "SAFE", 180, 1420, 64, GREEN, 0)
        dead_h = num(w, "SHREDDED", 760, 1420, 64, RED, 0)
        N = 40
        balls = []
        last_change, prev = 0, (0, 0)
        while w.f < 40 * FPS:
            if len(balls) < N and w.f % 13 == 0:
                c = COLS[len(balls) % 8][1]
                balls.append(w.ball(rng.uniform(260, 676), 450, 20, "plastic", c, el=0.7, fr=0.4))
            for b in rolls:
                b.angle += b.angular_velocity / FPS * 0  # kinematic: the solver turns it
            w.step()
            safe = sum(1 for b in balls if b not in w.dead and b.position.y > 1300 and (b.position.x < CX - 240 or b.position.x > CX + 240))
            dead = sum(1 for b in balls if b in w.dead)
            st["safe"] = safe
            setv(w, safe_h, safe)
            setv(w, dead_h, dead)
            if (safe, dead) != prev:
                last_change, prev = w.f, (safe, dead)
            if len(balls) == N and (all(b in w.dead or (b.position.y > 1300) for b in balls) or w.f - last_change > 200):
                break
        safe = st["safe"]
        if os.environ.get("MDEBUG"):
            print("shredder safe", safe, "dead", sum(1 for b in balls if b in w.dead), flush=True)
        dead = sum(1 for b in balls if b in w.dead)
        if not 3 <= safe <= 24:
            return w, None
        return w, {"score": 10 - abs(safe - 10) * 0.4, "safe": safe, "dead": dead, "end": w.f}

    w, res = search(spec, run, 10)
    return write(spec, w, payoff_sim=res["end"], payoff=[f"{res['safe']} SURVIVED", f"{res['dead']} shredded", GREEN], steps=[(0.2, 2.2, "Will any survive?", "40 balls · 2 rollers")], meta=res)


# ====================================================================== P14 balance scale war

def scale(spec):
    day = spec["day"]
    prefer = ["red", "blue", "red", "blue", "red"][day - 1]

    def run(spec, seed):
        w = World(seed, sub=6, iters=20)
        rng = w.rng
        pv = (CX, 760)
        w.deco(k="rect", x=CX - 16, y=760, w=32, h=640, fill="#3A3F46", stroke="#16181C", sw=3)
        w.wall((CX - 140, 1400), (CX + 140, 1400), 16, "steel")
        beam = w.box(CX, pv[1], 640, 18, "steel", mass=12, el=0.0)
        group(beam.shapes, 3)
        w.space.add(pymunk.PivotJoint(w.space.static_body, beam, pv))
        w.space.add(pymunk.RotaryLimitJoint(w.space.static_body, beam, -0.3, 0.3))
        w.deco(k="peg", x=CX, y=pv[1], r=14, m="brass")
        pans = []
        for sx in (-300, 300):
            pan = w.segs_body(CX + sx, pv[1] + 170, [((-100, -30), (-86, 60)), ((-86, 60), (86, 60)), ((86, 60), (100, -30))], 10, "steel", kind=DYN, mass=3)
            group(pan.shapes, 3)
            w.space.add(pymunk.PivotJoint(beam, pan, (CX + sx, pv[1])))
            w.link(beam, pan, "steel", 3, aa=(sx, 0), ab=(-100, -30))
            w.link(beam, pan, "steel", 3, aa=(sx, 0), ab=(100, -30))
            pans.append(pan)
        side = [("RED", "#E63946", 12, 3.0), ("BLUE", "#1D7CF2", 19, 1.15)]
        tm = teams(w, [("RED", "#E63946", 0), ("BLUE", "#1D7CF2", 0)], y=1290)
        phases = [[rng.choice([0, 2, 4, 6, 8]) for _ in range(6)] for _ in range(2)]
        dur = 2.4
        mass_of = [3.0 * 144 * 0.01, 1.15 * 361 * 0.01]
        tot = [sum(phases[s]) * dur * mass_of[s] for s in range(2)]
        if abs(tot[0] - tot[1]) / max(tot) > 0.16:
            return w, None
        balls = [[], []]
        sign_changes, last_sign = 0, 0
        end_pour = int(6 * dur * FPS)
        acc = [0.0, 0.0]
        while w.f < end_pour + 4 * FPS:
            ph = min(5, int(w.f / (dur * FPS)))
            for s in range(2):
                if w.f < end_pour:
                    acc[s] += phases[s][ph] / FPS
                    if acc[s] >= 1:
                        acc[s] -= 1
                        n, c, r, dens = side[s]
                        bx = CX + (-300 if s == 0 else 300) + rng.uniform(-40, 40)
                        balls[s].append(w.ball(bx, 450, r, "plastic", c, density=dens, el=0.15, fr=0.6))
            w.step()
            for s in range(2):
                pan = pans[s]
                m = 0.0
                for b in balls[s] + balls[1 - s]:
                    if b in w.dead:
                        continue
                    lp = pan.world_to_local(b.position)
                    if -100 < lp.x < 100 and -60 < lp.y < 62:
                        m += b.mass
                setv(w, tm["items"][s], round(m))
            a = beam.angle
            sg = 1 if a > 0.06 else -1 if a < -0.06 else 0
            if sg and sg != last_sign:
                if last_sign:
                    sign_changes += 1
                last_sign = sg
        a = beam.angle
        if abs(a) < 0.1:
            return w, None
        win = "red" if a < 0 else "blue"  # left pan (red) is down when the beam turns counter-clockwise
        return w, {"score": sign_changes * 2 + (3 if abs(a) < 0.25 else 0), "outcome": win, "changes": sign_changes, "end": w.f}

    w, res = search(spec, run, 20, prefer)
    col = "#E63946" if res["outcome"] == "red" else "#1D7CF2"
    return write(spec, w, payoff_sim=res["end"] - 40, payoff=[f"{res['outcome'].upper()} WINS!", "heavier side hits the floor", col],
                 steps=[(0.2, 2.2, "Which side wins?", "small heavy red vs big light blue")], meta=res)


# ====================================================================== P15 hourglass race

def hourglass(spec):
    def run(spec, seed):
        w = World(seed, gravity=330, sub=4, iters=10)
        rng = w.rng
        xs = [190, CX, 746]
        necks = [rng.uniform(18, 24) for _ in range(3)]
        rads = [rng.uniform(3.2, 4.0) for _ in range(3)]
        caps = [rng.randint(380, 480) for _ in range(3)]
        prof = [(560, 105), (640, 105), (770, 66), (855, 0), (875, 0), (960, 66), (1090, 105), (1240, 105)]
        grains = [[], [], []]
        stoppers = []
        for g in range(3):
            cx, n = xs[g], necks[g]
            pts = [(y, max(hw, n / 2 + 0) if hw == 0 else hw) for y, hw in prof]
            pts = [(y, n / 2 if hw == 0 else hw) for y, hw in prof]
            for sg in (-1, 1):
                for (y0, h0), (y1, h1) in zip(pts, pts[1:]):
                    w.wall((cx + sg * (h0 + 5), y0), (cx + sg * (h1 + 5), y1), 8, "glass", el=0.1, fr=0.3)
            w.wall((cx - 110, 556), (cx + 110, 556), 10, "wood")
            w.wall((cx - 110, 1244), (cx + 110, 1244), 10, "wood")
            stoppers.append(w.wall((cx - n / 2 - 6, 858), (cx + n / 2 + 6, 858), 6, draw=False))
            r = rads[g]
            cnt = 0
            y = 600
            while y < 830 and cnt < caps[g]:
                hw = 105 if y < 640 else 105 - (105 - 66) * (y - 640) / 130 if y < 770 else 66 - 66 * (y - 770) / 85
                k = -hw + r + 4
                while k < hw - r - 4 and cnt < caps[g]:
                    grains[g].append(w.ball(cx + k + rng.uniform(-0.5, 0.5), y, r, "plastic", ["#F2C14E", "#4CC9F0", "#FF5FA2"][g], el=0.05, fr=0.35))
                    cnt += 1
                    k += 2 * r + 0.6
                y += 2 * r + 0.6
        tm = teams(w, [("1", "#F2C14E", len(grains[0])), ("2", "#4CC9F0", len(grains[1])), ("3", "#FF5FA2", len(grains[2]))], y=1290)
        for k, x in enumerate(xs):
            text(w, str(k + 1), x, 535, 40, GOLD)
        fin = [None, None, None]
        while w.f < 50 * FPS:
            if w.f == 70:
                for s in stoppers:
                    w.space.remove(s)
                w.cue("pop", gain=0.4)
            w.step()
            for g in range(3):
                left = sum(1 for b in grains[g] if b.position.y < 862)
                setv(w, tm["items"][g], left)
                if left == 0 and fin[g] is None:
                    fin[g] = w.f
                    w.event("flash", xs[g], 860, GOLD, 60)
                    w.cue("ding", gain=0.5)
            if all(fin) or (any(fin) and w.f > min(f for f in fin if f) + 4 * FPS):
                break
        done = [f for f in fin if f]
        if not done:
            return w, None
        order = sorted(range(3), key=lambda g: fin[g] or 10 ** 9)
        win = order[0]
        gap = ((fin[order[1]] or w.f) - fin[win]) / FPS
        sc = 10 - gap * 2 + late(fin[win] / (40 * FPS), 0.6) * 4
        return w, {"score": sc, "win": win + 1, "t": round(fin[win] / FPS, 1), "gap": round(gap, 2), "end": w.f, "wf": fin[win]}

    w, res = search(spec, run, 8)
    wf = res["wf"]
    return write(spec, w, payoff_sim=wf + 10, payoff=[f"#{res['win']} WINS!", f"by {res['gap']} seconds", GOLD], slows=[(wf - 60, wf + 10, 0.4)],
                 steps=[(0.2, 2.2, "Which empties first?", "pick 1, 2 or 3")], meta=res)


# ====================================================================== P16 trapdoor lottery

def trapdoor(spec):
    def run(spec, seed):
        w = World(seed, sub=4, iters=12)
        rng = w.rng
        fy = 1150
        n = 10
        pw = (X1 - X0 - 16) / n
        w.wall((X0, 420), (X0, 1400), 16)
        w.wall((X1, 420), (X1, 1400), 16)
        w.sensor((X0 - 100, 1390), (X1 + 100, 1390), 20, KILL)
        on_kill(w, KILL, fx=None)
        doors = []
        sched = {}
        t = 3.0
        opens = []
        while t < 30:
            d = rng.randrange(n)
            opens.append((t, d))
            t += rng.uniform(2.6, 3.4)
        for k in range(n):
            hx = X0 + 8 + k * pw
            dbody = w.segs_body(hx, fy, [((2, 0), (pw - 2, 0))], 14, "hazard" if False else "steel", kind=KIN)
            doors.append(dbody)
            sched[k] = [t0 for t0, d in opens if d == k]
            text(w, str(k + 1), hx + pw / 2, 1205, 26, "rgba(244,241,234,0.7)")

            def pos(tt, hx=hx, k=k):
                o = 0.0
                for t0 in sched[k]:
                    q = tt - t0
                    if 0 <= q < 0.2:
                        o = max(o, q / 0.2)
                    elif 0.2 <= q < 1.2:
                        o = 1.0
                    elif 1.2 <= q < 1.6:
                        o = max(o, 1 - (q - 1.2) / 0.4)
                shake = 5 * math.sin(2 * math.pi * 3.2 * tt) if tt > 0.8 else 0.0
                return (hx, fy + shake, 1.35 * o)
            drive(w, dbody, pos)
        for t0, d in opens:
            w.events.append([int((t0 - 0.7) * FPS), "warn", round(X0 + 8 + d * pw, 1), fy, [round(pw, 1)], 0])
            w.cues.append((int(t0 * FPS), "crack", (), 0.4))
        balls = []
        for k in range(100):
            x = X0 + 30 + (k % 20) * 40 + rng.uniform(-3, 3)
            y = 640 + (k // 20) * 60
            balls.append(w.ball(x, y, 13, "plastic", COLS[k % 10][1], el=0.75, fr=0.3))
        left_h = num(w, "LEFT", CX, 1420, 92, GOLD, 100)
        end = int((opens[-1][0] + 3.0) * FPS)
        while w.f < end:
            w.step()
            setv(w, left_h, sum(1 for b in balls if b not in w.dead and b.position.y < fy + 60))
        left = sum(1 for b in balls if b not in w.dead and b.position.y < fy + 60)
        if not 8 <= left <= 70:
            return w, None
        return w, {"score": 10 - abs(left - 30) / 6, "left": left, "opens": len(opens), "end": w.f}

    w, res = search(spec, run, 6)
    return write(spec, w, payoff_sim=res["end"] - 30, payoff=[f"{res['left']} LEFT!", f"after {res['opens']} trapdoors", GOLD],
                 steps=[(0.2, 2.2, "How many are left?", "100 balls · 10 trapdoors")], meta=res)


FORMATS = {"press": press, "bridge": bridge, "chain": chain, "jenga": jenga, "last-standing": last_standing, "shredder": shredder,
           "scale": scale, "hourglass": hourglass, "trapdoor": trapdoor}
