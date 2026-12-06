"""Weapon Wars: one wheel spin picks two weapons, then they fight like spinning tops in a pixel arena.

Units are arcade-screen pixels (the 270 x 480 screen the video is drawn on, scaled x4).
Both weapons spin, slide in a bowl (pulled to the centre), charge each other, clash and bounce.
Every clash deals damage from ATK / DEF and impact speed; each weapon's power (roster.py) changes
the fight. Deterministic: fixed 240 Hz steps, one seeded RNG; the seed search keeps a close fight,
pass 2 re-runs that seed sampled on a time map (KO in slow motion).

    python weapon-wars/engine/battle.py w01-wars-d1
"""

from __future__ import annotations

import bisect
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import AUDIO, FPS, A, load_spec, write_data  # noqa: E402
from roster import ROSTER  # noqa: E402

STATS = {w["id"]: w for w in ROSTER}
CX, CY = 135.0, 222.0     # arena centre (screen px)
RA = 104.0                # arena radius
FR = 19.0                 # fighter radius
SUB = 4
DT = 1 / (FPS * SUB)
T_MAX = 40.0
WHEEL_DUR = 3.6
FIGHT_AT = 6.4            # video seconds when the sim starts (wheel 0-3.6, reveal, VS card, FIGHT!)


class Fighter:
    def __init__(self, wid, side, rng):
        s = STATS[wid]
        self.id, self.name, self.side, self.s = wid, s["name"], side, s
        self.hpmax = 92 + s["hp"] * 5
        self.hp = float(self.hpmax)
        a = math.pi if side == 0 else 0.0
        self.x, self.y = CX + math.cos(a) * 62, CY + rng.uniform(-14, 14)
        self.vx, self.vy = (1 if side == 0 else -1) * rng.uniform(60, 90), rng.uniform(-40, 40)
        self.ang = rng.uniform(0, 6.28)
        self.spin = (1 if side == 0 else -1) * (13 + s["spd"] * 0.6)
        self.stun = self.frozen = self.burn = self.latched = self.clones = self.phase_fx = -1.0
        self.bleeds: list[float] = []
        self.hits = 0
        self.cd = 0.0            # power cooldown clock (timed powers)
        self.charge = -1.0       # railgun charge start
        self.aim = None
        self.lock = None
        self.glitched = False
        self.pending: list[tuple[float, float, str]] = []  # (t, dmg, kind) delayed hits (trident)
        self.blink_at = -1.0
        self.dead = -1.0
        self.wobble = rng.uniform(0, 6.28)
        self.last_clone_hit = [-9.0, -9.0]
        self.latch_tick = 0.0


def run(a_id, b_id, seed, samples=None):
    rng = random.Random(seed)
    F = [Fighter(a_id, 0, rng), Fighter(b_id, 1, rng)]
    ev = []          # (t, kind, ...)
    shots = []       # dict: x,y,vx,vy,owner,alive
    strikes = []     # thunder telegraphs: dict t0, x, y, owner, done
    rec = {"t": [], "f": [], "p": [], "c": [], "aim": [], "zap": []}
    t = 0.0
    si = 0
    last_clash = -9.0
    ko = None
    lead = None
    lead_changes = 0
    power_uses = [0, 0]

    def other(f):
        return F[1 - f.side]

    def dist(a, b):
        return math.hypot(a.x - b.x, a.y - b.y)

    def damage(att, tgt, amount, kind, x, y, contact=True):
        nonlocal ko
        if tgt.dead >= 0 or amount <= 0:
            return 0.0
        if contact and tgt.id == "alien-dagger" and rng.random() < 0.3 and t - tgt.phase_fx > 1.0:
            tgt.phase_fx = t
            tgt.blink_at = t + 0.25
            ev.append((t, "phase", tgt.side, round(tgt.x, 1), round(tgt.y, 1)))
            power_uses[tgt.side] += 1
            return 0.0
        mult = 1.0
        crit = False
        if att.id == "viking-axe" and att.hp < 0.4 * att.hpmax and kind in ("clash", "stab"):
            mult *= 2.0
        if att.id == "katana" and kind == "clash" and rng.random() < 0.3:
            mult *= 2.5
            crit = True
            power_uses[att.side] += 1
        if tgt.frozen > t:
            mult *= 1.25
        if kind in ("clash", "stab", "clone", "tri"):
            mult *= 1 - tgt.s["df"] * 0.03
        if kind == "clash" and rng.random() < tgt.s["spd"] * 0.024:
            mult *= 0.5  # a fast weapon glances the hit off
        dmg = amount * mult
        tgt.hp -= dmg
        ev.append((t, "hit", tgt.side, round(x, 1), round(y, 1), round(dmg, 1), kind, 1 if crit else 0))
        if att.id == "reaper-scythe" and kind != "dot" and att.dead < 0:
            heal = min(att.hpmax - att.hp, dmg * 0.5)
            if heal > 0.5:
                att.hp += heal
                ev.append((t, "heal", att.side, round(heal, 1)))
        if tgt.hp <= 0 and ko is None:
            tgt.hp = 0
            tgt.dead = t
            ko = (t, att.side)
            ev.append((t, "ko", tgt.side, round(tgt.x, 1), round(tgt.y, 1)))
        return dmg

    def on_clash(att, tgt, impact, x, y):
        """att hits tgt in a clash (called for both sides)."""
        if att.frozen > t or att.dead >= 0:
            return
        base = (3.6 + att.s["atk"] * 0.5) * impact * (0.6 if att.stun > t else 1.0)
        if att.id == "trident":
            for k in range(3):
                att.pending.append((t + 0.07 * k, base * 0.5, "tri"))
            power_uses[att.side] += 1
            ev.append((t, "power", att.side, "trident"))
            return
        dealt = damage(att, tgt, base, "clash", x, y)
        if dealt <= 0:
            return
        att.hits += 1
        pid = att.id
        if pid == "war-mallet" and att.hits % 3 == 0:
            tgt.stun = t + 1.0
            nx, ny = (tgt.x - att.x), (tgt.y - att.y)
            n = math.hypot(nx, ny) or 1
            tgt.vx += nx / n * 340
            tgt.vy += ny / n * 340
            ev.append((t, "quake", att.side, round(x, 1), round(y, 1)))
            power_uses[att.side] += 1
        elif pid == "morning-star":
            tgt.bleeds.append(t + 3.0)
            power_uses[att.side] += 1
        elif pid == "frost-spear" and t - att.cd > 2.4:
            tgt.frozen = t + 1.2
            att.cd = t
            ev.append((t, "freeze", tgt.side))
            power_uses[att.side] += 1
        elif pid == "plasma-saber":
            if tgt.burn < t:
                power_uses[att.side] += 1
            tgt.burn = t + 2.2
        elif pid == "chainsaw" and t - att.cd > 1.5:
            att.cd = t
            att.latched = t + 0.6
            att.latch_tick = t
            ev.append((t, "grind", att.side))
            power_uses[att.side] += 1

    def deflects(tgt):
        return tgt.id == "plasma-saber" and tgt.dead < 0 and rng.random() < 0.6

    steps = int(T_MAX * FPS * SUB)
    for step in range(steps + 1):
        t = step * DT
        if samples is not None:
            while si < len(samples) and samples[si] <= t + 1e-9:
                record = []
                for f in F:
                    flags = (1 if f.stun > t else 0) | (2 if f.frozen > t else 0) | (4 if f.burn > t else 0) | (8 if any(b > t for b in f.bleeds) else 0) \
                        | (16 if f.id == "viking-axe" and f.hp < 0.4 * f.hpmax else 0) | (32 if f.latched > t else 0) | (64 if t - f.phase_fx < 0.35 else 0) | (128 if f.dead >= 0 else 0)
                    record += [round(f.x, 1), round(f.y, 1), round(f.ang % (2 * math.pi), 2), round(f.hp, 1), flags]
                rec["f"].append(record)
                rec["t"].append(round(t, 4))
                rec["p"].append([v for s in shots if s["alive"] for v in (round(s["x"], 1), round(s["y"], 1), s["owner"])])
                cl = []
                for f in F:
                    if f.clones > t:
                        for k in range(2):
                            a = t * 5 + k * math.pi
                            cl += [round(f.x + math.cos(a) * 34, 1), round(f.y + math.sin(a) * 34, 1), round(f.ang + k, 2), f.side]
                rec["c"].append(cl)
                rec["aim"].append([[f.side, round(f.lock if f.lock is not None else f.aim, 3), round((t - f.charge) / 2.0, 2)] for f in F if f.charge >= 0 and f.aim is not None])
                rec["zap"].append([[round(s["x"], 1), round(s["y"], 1), round((t - s["t0"]) / 0.35, 2)] for s in strikes if not s["done"]])
                si += 1
        if ko is not None and t > ko[0] + 0.05:
            if samples is None or si >= len(samples):
                break
        # ---------------- powers on the 60 Hz clock
        if step % SUB == 0 and ko is None:
            for f in F:
                o = other(f)
                if f.dead >= 0:
                    continue
                for (pt, pd, pk) in [p for p in f.pending if p[0] <= t]:
                    f.pending.remove((pt, pd, pk))
                    damage(f, o, pd, pk, o.x, o.y)
                # damage over time
                f.bleeds = [b for b in f.bleeds if b > t]
                dot = (1.1 * len(f.bleeds) if f.bleeds else 0) + (4.0 if f.burn > t else 0)
                if dot and step % (SUB * 15) == 0:
                    damage(o, f, dot * 0.25, "dot", f.x, f.y - 12, contact=False)
                if f.id == "flintlock" and t - f.cd >= 2.2 and t > 0.8:
                    f.cd = t
                    ang = math.atan2(o.y - f.y, o.x - f.x)
                    shots.append({"x": f.x, "y": f.y, "vx": math.cos(ang) * 270, "vy": math.sin(ang) * 270, "owner": f.side, "alive": True, "t0": t})
                    ev.append((t, "shot", f.side, round(f.x, 1), round(f.y, 1)))
                    power_uses[f.side] += 1
                if f.id == "thunder-hammer" and t - f.cd >= 4.0 and t > 1.5:
                    f.cd = t
                    strikes.append({"t0": t, "x": o.x, "y": o.y, "owner": f.side, "done": False})
                    ev.append((t, "mark", f.side, round(o.x, 1), round(o.y, 1)))
                if f.id == "railgun":
                    if f.charge < 0 and t - f.cd >= 2.2 and t > 1.0:
                        f.charge, f.lock = t, None
                        ev.append((t, "charge", f.side))
                    if f.charge >= 0:
                        if f.lock is None:
                            f.aim = math.atan2(o.y - f.y, o.x - f.x)
                            if t - f.charge >= 1.85:
                                f.lock = f.aim
                        if t - f.charge >= 2.0:
                            ang = f.lock
                            ux, uy = math.cos(ang), math.sin(ang)
                            rx, ry = o.x - f.x, o.y - f.y
                            along = rx * ux + ry * uy
                            off = abs(-rx * uy + ry * ux)
                            hit = along > 0 and off < FR + 8 and o.dead < 0
                            x2, y2 = f.x + ux * 240, f.y + uy * 240
                            if hit and deflects(o):
                                ev.append((t, "beam", f.side, round(f.x, 1), round(f.y, 1), round(o.x, 1), round(o.y, 1), 2))
                                damage(o, f, 34, "beam", f.x, f.y, contact=False)
                                ev.append((t, "deflect", o.side))
                            elif hit:
                                ev.append((t, "beam", f.side, round(f.x, 1), round(f.y, 1), round(x2, 1), round(y2, 1), 1))
                                damage(f, o, 34, "beam", o.x, o.y, contact=False)
                            else:
                                ev.append((t, "beam", f.side, round(f.x, 1), round(f.y, 1), round(x2, 1), round(y2, 1), 0))
                            power_uses[f.side] += 1
                            f.vx -= ux * 140
                            f.vy -= uy * 140
                            f.charge, f.cd, f.aim, f.lock = -1.0, t, None, None
                if f.id == "glitch-sword" and not f.glitched and f.hp < 0.6 * f.hpmax:
                    f.glitched = True
                    f.clones = t + 5.0
                    ev.append((t, "glitch", f.side))
                    power_uses[f.side] += 1
                if f.clones > t:
                    for k in range(2):
                        a = t * 5 + k * math.pi
                        cx, cy = f.x + math.cos(a) * 34, f.y + math.sin(a) * 34
                        if math.hypot(cx - o.x, cy - o.y) < FR * 2 + 6 and t - f.last_clone_hit[k] > 0.3:
                            f.last_clone_hit[k] = t
                            damage(f, o, (4.4 + f.s["atk"] * 0.62) * 1.0, "clone", cx, cy)
                if f.blink_at > 0 and t >= f.blink_at:
                    f.blink_at = -1.0
                    sp = math.hypot(o.vx, o.vy) or 1
                    bx, by = o.x - o.vx / sp * 40, o.y - o.vy / sp * 40
                    d0 = math.hypot(bx - CX, by - CY)
                    if d0 > RA - FR:
                        bx, by = CX + (bx - CX) / d0 * (RA - FR - 2), CY + (by - CY) / d0 * (RA - FR - 2)
                    ev.append((t, "blink", f.side, round(f.x, 1), round(f.y, 1), round(bx, 1), round(by, 1)))
                    f.x, f.y = bx, by
                    damage(f, o, 4 + f.s["atk"] * 0.6, "stab", o.x, o.y, contact=False)
                if f.latched > t and t - f.latch_tick >= 0.06:
                    f.latch_tick = t
                    if dist(f, o) < FR * 2 + 12:
                        damage(f, o, 0.8 + f.s["atk"] * 0.12, "grind", (f.x + o.x) / 2, (f.y + o.y) / 2, contact=False)
            for s in strikes:
                if not s["done"] and t - s["t0"] >= 0.35:
                    s["done"] = True
                    tgt = F[1 - s["owner"]]
                    hit = math.hypot(tgt.x - s["x"], tgt.y - s["y"]) < 32 and tgt.dead < 0
                    ev.append((t, "zap", s["owner"], round(s["x"], 1), round(s["y"], 1), 1 if hit else 0))
                    power_uses[s["owner"]] += 1
                    if hit:
                        damage(F[s["owner"]], tgt, 20, "zap", tgt.x, tgt.y, contact=False)
                        tgt.stun = max(tgt.stun, t + 0.3)
            # lead tracking
            r0, r1 = F[0].hp / F[0].hpmax, F[1].hp / F[1].hpmax
            if abs(r0 - r1) > 0.06:
                cur = 0 if r0 > r1 else 1
                if lead is not None and cur != lead:
                    lead_changes += 1
                    ev.append((t, "lead", cur))
                lead = cur
        # ---------------- motion
        for f in F:
            o = other(f)
            ax = -(f.x - CX) * 2.4
            ay = -(f.y - CY) * 2.4
            alive = f.dead < 0 and ko is None
            if alive and f.stun < t and f.frozen < t:
                dx, dy = o.x - f.x, o.y - f.y
                d = math.hypot(dx, dy) or 1
                urge = 0.55 + 0.45 * math.sin(t * (1.6 + f.s["spd"] * 0.08) + f.wobble)
                drive = (120 + f.s["spd"] * 20) * urge
                ax += dx / d * drive - dy / d * 55 * (1 if f.side == 0 else -1)
                ay += dy / d * drive + dx / d * 55 * (1 if f.side == 0 else -1)
            fric = 0.55 if alive else 3.5
            if f.frozen > t:
                fric = 4.0
            f.vx += ax * DT
            f.vy += ay * DT
            f.vx *= 1 - fric * DT
            f.vy *= 1 - fric * DT
            vmax = 120 + f.s["spd"] * 13
            sp = math.hypot(f.vx, f.vy)
            if sp > vmax * 1.8:
                f.vx, f.vy = f.vx / sp * vmax * 1.8, f.vy / sp * vmax * 1.8
            if f.latched > t and alive:
                o.vx, o.vy = f.vx, f.vy
            f.x += f.vx * DT
            f.y += f.vy * DT
            spin_k = 0.35 + 0.65 * f.hp / f.hpmax if f.dead < 0 else max(0.0, 1 - (t - f.dead) * 1.5)
            if f.frozen > t:
                spin_k *= 0.15
            f.ang += f.spin * spin_k * DT
            d = math.hypot(f.x - CX, f.y - CY)
            if d > RA - FR:
                nx, ny = (f.x - CX) / d, (f.y - CY) / d
                f.x, f.y = CX + nx * (RA - FR), CY + ny * (RA - FR)
                vn = f.vx * nx + f.vy * ny
                if vn > 0:
                    f.vx -= 1.8 * vn * nx
                    f.vy -= 1.8 * vn * ny
                    if vn > 90 and step % 2 == 0:
                        ev.append((t, "rim", f.side, round(f.x, 1), round(f.y, 1)))
        a, b = F
        d = dist(a, b)
        if d < FR * 2 and d > 0:
            nx, ny = (b.x - a.x) / d, (b.y - a.y) / d
            over = FR * 2 - d
            a.x -= nx * over / 2
            a.y -= ny * over / 2
            b.x += nx * over / 2
            b.y += ny * over / 2
            rel = (a.vx - b.vx) * nx + (a.vy - b.vy) * ny
            if rel > 0:
                a.vx -= rel * nx
                a.vy -= rel * ny
                b.vx += rel * nx
                b.vy += rel * ny
                kick = 70 + 6 * (a.s["atk"] + b.s["atk"]) / 2
                a.vx -= nx * kick
                a.vy -= ny * kick
                b.vx += nx * kick
                b.vy += ny * kick
                if t - last_clash > 0.26 and ko is None and a.latched < t and b.latched < t:
                    last_clash = t
                    impact = max(0.55, min(1.6, (rel + 60) / 170))
                    x, y = (a.x + b.x) / 2, (a.y + b.y) / 2
                    ev.append((t, "clash", round(x, 1), round(y, 1), round(impact, 2)))
                    on_clash(a, b, impact, x, y)
                    on_clash(b, a, impact, x, y)
        # ---------------- shots
        for s in shots:
            if not s["alive"]:
                continue
            s["x"] += s["vx"] * DT
            s["y"] += s["vy"] * DT
            if math.hypot(s["x"] - CX, s["y"] - CY) > RA + 4:
                s["alive"] = False
                continue
            tgt = F[1 - s["owner"]]
            if math.hypot(s["x"] - tgt.x, s["y"] - tgt.y) < FR + 3 and tgt.dead < 0 and ko is None:
                if deflects(tgt):
                    s["vx"], s["vy"], s["owner"] = -s["vx"] * 1.2, -s["vy"] * 1.2, tgt.side
                    ev.append((t, "deflect", tgt.side))
                else:
                    s["alive"] = False
                    damage(F[s["owner"]], tgt, 17, "shot", s["x"], s["y"], contact=False)
    if samples is not None:
        while si < len(samples):
            rec["f"].append(rec["f"][-1])
            rec["t"].append(rec["t"][-1])
            for k in ("p", "c", "aim", "zap"):
                rec[k].append([])
            si += 1
    winner = ko[1] if ko else (0 if F[0].hp / F[0].hpmax >= F[1].hp / F[1].hpmax else 1)
    return {"ev": ev, "rec": rec, "ko": ko, "winner": winner, "end": ko[0] if ko else T_MAX, "lead_changes": lead_changes,
            "left": [F[0].hp / F[0].hpmax, F[1].hp / F[1].hpmax], "uses": power_uses, "hpmax": [F[0].hpmax, F[1].hpmax]}


# ------------------------------------------------------------------ the story
def search(spec):
    best = None
    for k in range(spec.get("seeds", 36)):
        seed = spec["seed0"] + k * 173
        r = run(spec["a"], spec["b"], seed)
        if r["ko"] is None:
            continue
        T = r["end"]
        wl = r["left"][r["winner"]]
        score = 10.0
        score -= abs(wl - 0.14) * 22                 # the winner barely survives
        score += min(3, r["lead_changes"]) * 1.6      # the lead swaps
        score -= max(0, 11 - T) * 1.2 + max(0, T - 24) * 0.8
        score += min(3, r["uses"][0]) * 0.5 + min(3, r["uses"][1]) * 0.5
        if spec.get("prefer") is not None and r["winner"] != spec["prefer"]:
            score -= 4
        if best is None or score > best[0]:
            best = (score, seed, r)
    if best is None:
        raise RuntimeError(f"{spec['id']}: no KO in {spec.get('seeds', 36)} seeds")
    return best


def timemap(T_end, slow):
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


def wheel_plan(spec, rng):
    """Every weapon still alive gets TWO slices. A lands under the top pointer (270 deg = up),
    B under the bottom pointer (90 deg), on opposite slices. Copies of a weapon never touch."""
    alive = spec["alive"]
    n = 2 * len(alive)
    half = n // 2
    found = None
    for strict in (True, False):  # tiny wheels (final 3 / final 2) can't keep copies apart
        for _ in range(4000):
            order = [w for w in alive for _ in (0, 1)]
            rng.shuffle(order)
            ok = not strict or (all(order[i] != order[(i + 1) % n] for i in range(n)) and all(order[i] != order[(i + half) % n] for i in range(n)))
            hits = [i for i in range(n) if order[i] == spec["a"] and order[(i + half) % n] == spec["b"]]
            if ok and hits:
                found = (order, rng.choice(hits))
                break
        if found:
            break
    order, ia = found
    step = 360 / n
    final = (270 - ia * step) % 360
    total = 360 * 4 + rng.uniform(0, 300)
    return {"order": order, "final": final, "total": total, "dur": WHEEL_DUR, "step": step, "ia": ia}


def wheel_angle(w, t):
    u = min(1.0, max(0.0, t / w["dur"]))
    return w["final"] + (1 - u) ** 3 * w["total"]


def build(spec):
    score, seed, r0 = search(spec)
    end = r0["end"]
    slow = [(end - 0.9, end + 0.06, 0.25)]
    samples = timemap(end + 0.05, slow)
    r = run(spec["a"], spec["b"], seed, samples=samples)
    i0 = int(round(FIGHT_AT * FPS))
    nf = len(samples)
    tail = 5.4  # winner 2 s, then the elimination card
    total = i0 + nf + int(tail * FPS)
    vf = lambda st: i0 + bisect.bisect_left(samples, st - 1e-9)  # noqa: E731
    rng = random.Random(spec["seed0"] * 3 + 1)
    wheel = wheel_plan(spec, rng)
    evs = []
    for e in r["ev"]:
        if e[0] > end + 0.06:
            continue
        evs.append([vf(e[0]), *e[1:]])
    P = (i0 + nf) / FPS + 0.1
    win = r["winner"]
    names = [STATS[spec["a"]]["name"], STATS[spec["b"]]["name"]]
    payoff = [f"{names[win].upper()} WINS", f"{round(r['left'][win] * 100)}% HP left"]
    data = {"id": spec["id"], "engine": "wars", "spec": spec, "fps": FPS, "frames": total, "payoffAt": round(P, 3), "payoff": payoff,
            "a": spec["a"], "b": spec["b"], "names": names, "hpmax": r["hpmax"], "fightAt": i0, "n": nf, "winner": win,
            "arena": {"cx": CX, "cy": CY, "r": RA, "fr": FR}, "wheel": wheel,
            "rt": r["rec"]["t"], "f": r["rec"]["f"], "shots": r["rec"]["p"], "clones": r["rec"]["c"], "aim": r["rec"]["aim"], "zap": r["rec"]["zap"],
            "ev": evs, "slow": [[vf(a), vf(min(b, end + 0.05))] for a, b, _ in slow], "seed": seed,
            "alive": spec["alive"], "out": spec.get("out", []), "loser": [spec["a"], spec["b"]][1 - win], "final": len(spec["alive"]) == 2,
            "wheelEnd": int(round(WHEEL_DUR * FPS)),
            "roster": {w["id"]: {"name": w["name"], "power": w["power"], "glow": w["glow"], "hp": w["hp"], "atk": w["atk"], "df": w["df"], "spd": w["spd"], "era": w["era"]} for w in ROSTER}}
    write_data(spec["id"], data)
    war_sound(spec, data, wheel)
    print(f"{spec['id']}: {names[0]} vs {names[1]} seed {seed} -> {names[win]} wins at {end:.1f}s with {r['left'][win]:.0%}, "
          f"{r['lead_changes']} lead changes, powers {r['uses']}, video {total / FPS:.1f}s")
    return data


# ------------------------------------------------------------------ sound
def war_sound(spec, d, wheel):
    import chip
    total_s = d["frames"] / FPS
    mix = A.Mix(total_s)
    # wheel ticks: every slice edge passing the pointer
    step = wheel["step"]
    last = None
    for k in range(int(wheel["dur"] * 240)):
        t = k / 240
        n = math.floor(wheel_angle(wheel, t) / step)
        if last is not None and n != last:
            mix.add(chip.square(88, 0.025, 0.5, 60), t, 0.32)
        last = n
    mix.add(chip.jingle_ready(), wheel["dur"] + 0.02, 0.5, limit=False)
    mix.add(chip.boom(False), WHEEL_DUR + 0.9, 0.35)
    mix.add(chip.gate_in(), FIGHT_AT - 0.45, 0.6)
    P = d["payoffAt"]
    chip.track(mix, FIGHT_AT, P - 0.15, bpm=160, root=[45, 43, 47, 44, 46][spec["day"] % 5], seed=spec["seed0"] % 991, gain=0.19, intense_from=P - 6)
    lastc = -1.0
    for e in d["ev"]:
        t = e[0] / FPS
        k = e[1]
        if k == "clash":
            if t - lastc > 0.05:
                mix.add(chip.noise(0.09, 30, 2, int(t * 100)) + chip.square(50 + int(e[4] * 8), 0.09, 0.5, 30), t, 0.45)
                lastc = t
        elif k == "hit" and e[6] in ("shot", "beam", "zap", "stab", "clone") or (k == "hit" and e[7]):
            mix.add(chip.square(84, 0.12, 0.25, 14, slide=-12), t, 0.35)
        elif k == "quake":
            mix.add(chip.boom(True), t, 0.6)
        elif k == "shot":
            mix.add(chip.noise(0.18, 18, 4, 3), t, 0.5)
        elif k == "mark":
            mix.add(chip.square(96, 0.4, 0.5, 2, slide=-5), t, 0.18)
        elif k == "zap":
            mix.add(chip.noise(0.5, 6, 1, 9) + chip.square(36, 0.5, 0.5, 4), t, 0.6)
        elif k == "charge":
            mix.add(chip.square(60, 2.0, 0.5, 0.2, slide=24), t, 0.14)
        elif k == "beam":
            mix.add(chip.square(96, 0.35, 0.5, 6, slide=-36) + chip.noise(0.35, 8, 1, 4), t, 0.55)
        elif k == "freeze":
            mix.add(chip.cat(*[chip.square(m, 0.04, 0.125, 8) for m in (96, 100, 103, 108)]), t, 0.35)
        elif k == "grind":
            mix.add(chip.noise(0.6, 2, 3, 5), t, 0.35)
        elif k == "heal":
            mix.add(chip.cat(chip.square(79, 0.05, 0.25, 8), chip.square(86, 0.08, 0.25, 8)), t, 0.18)
        elif k == "phase":
            mix.add(chip.square(90, 0.2, 0.5, 6, slide=24), t, 0.3)
        elif k == "blink":
            mix.add(chip.square(70, 0.12, 0.5, 10, slide=-24), t, 0.35)
        elif k == "glitch":
            mix.add(chip.cat(*[chip.square(60 + (i * 37) % 40, 0.03, 0.5, 5) for i in range(12)]), t, 0.35)
        elif k == "deflect":
            mix.add(chip.square(100, 0.08, 0.5, 20), t, 0.4)
        elif k == "ko":
            mix.add(chip.boom(True), t, 0.7)
    mix.add(chip.jingle_clear(), P + 0.3, 0.7, limit=False)
    ec = P + 2.1  # elimination card
    if d["final"]:
        mix.add(chip.jingle_clear(), ec, 0.7, limit=False)
        mix.add(chip.boom(True), ec, 0.4)
    else:
        mix.add(chip.square(64, 0.7, 0.5, 2, slide=-24), ec, 0.5)
        mix.add(chip.boom(False), ec + 0.35, 0.45)
    mix.write(AUDIO / f"{spec['id']}.wav", total_s)


if __name__ == "__main__":
    for vid in sys.argv[1:]:
        build(load_spec(vid))
