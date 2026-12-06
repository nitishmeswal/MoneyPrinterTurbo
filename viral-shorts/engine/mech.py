"""Physics mechanism shorts: real rigid-body physics (pymunk / Chipmunk2D), recorded frame by frame.

A World wraps a pymunk Space. Every body that moves is recorded every frame (x, y, and the angle for
anything that rotates); the Remotion side only draws the recording, it never simulates. Breakable
joints break on their real impulse; kills (saws, pits, crushers) happen on real contact. Picking a seed
is the only curation: each format runs several seeds and keeps the one with the best drama score
(late outcome, close race, lead changes), and a day's preference (YES or NO) is honoured when asked.

Slow motion is a time map (video frame -> sim frame), so the sim itself is never edited.

    python viral-shorts/engine/mech.py p04-room-d1        # search seeds, write the best
"""

from __future__ import annotations

import math
import random
import sys
import time
from pathlib import Path

import pymunk

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import FPS, TL, load_spec, sound, write_data  # noqa: E402

GRAV = 2600.0
BALL, WALL, KILL, GATE, SENSOR, HAZ = 1, 2, 3, 4, 5, 6


class World:
    def __init__(self, seed: int, gravity: float = GRAV, sub: int = 4, iters: int = 12):
        self.space = pymunk.Space()
        self.space.gravity = (0, gravity)
        self.space.iterations = iters
        self.sub = sub
        self.dt = 1.0 / (FPS * sub)
        self.f = 0
        self.rng = random.Random(seed)
        self.items: list[dict] = []
        self.static: list[dict] = []
        self.links: list[dict] = []
        self.events: list[list] = []
        self.cues: list[tuple] = []
        self.hud: list[dict] = []
        self.dead: set = set()
        self.breakables: list[list] = []
        self.broken: set = set()
        self.max_ratio = 0.0
        self.frame_hooks: list = []
        self._hits: list[tuple] = []
        self.space.on_collision(begin=self._begin)

    # ------------------------------------------------------------ sound from real impacts
    def _begin(self, arb, space, data):
        a, b = arb.bodies
        v = abs((a.velocity - b.velocity).dot(arb.normal))
        if v > 260:
            sa, sb = arb.shapes
            self._hits.append((v, getattr(sa, "mat", ""), getattr(sb, "mat", ""), arb.contact_point_set.points[0].point_a if arb.contact_point_set.points else a.position))

    # ------------------------------------------------------------ bodies
    def _entry(self, body, k: str, mat: str, rot: bool, **geo) -> dict:
        e = {"k": k, "m": mat, "b0": self.f, "b1": None, "rot": rot, "t": [], **geo}
        body.entry = e
        e["_b"] = body
        x, y = body.position
        e["t"] += [round(x * 2), round(y * 2)] + ([round(body.angle * 1000)] if rot else [])
        self.items.append(e)
        return e

    def ball(self, x, y, r, mat="steel", color=None, mass=None, el=0.45, fr=0.5, ctype=BALL, kind=pymunk.Body.DYNAMIC, vel=(0, 0), label=None, density=1.0, k="ball", **geo):
        if kind == pymunk.Body.DYNAMIC:
            m = mass if mass is not None else density * r * r * 0.01
            body = pymunk.Body(m, pymunk.moment_for_circle(m, 0, r))
        else:
            body = pymunk.Body(body_type=kind)
        body.position = (x, y)
        body.velocity = vel
        s = pymunk.Circle(body, r)
        s.elasticity, s.friction, s.collision_type, s.mat = el, fr, ctype, mat
        self.space.add(body, s)
        e = self._entry(body, k, mat, k != "ball", r=r, **geo)
        if color:
            e["c"] = color
        if label:
            e["label"] = label
        return body

    def box(self, x, y, w, h, mat="steel", mass=None, angle=0.0, el=0.3, fr=0.7, ctype=WALL, kind=pymunk.Body.DYNAMIC, color=None, label=None, sensor=False, radius=0.0, density=1.0):
        if kind == pymunk.Body.DYNAMIC:
            m = mass if mass is not None else density * w * h * 0.004
            body = pymunk.Body(m, pymunk.moment_for_box(m, (w, h)))
        else:
            body = pymunk.Body(body_type=kind)
        body.position = (x, y)
        body.angle = angle
        s = pymunk.Poly.create_box(body, (w, h), radius)
        s.elasticity, s.friction, s.collision_type, s.mat, s.sensor = el, fr, ctype, mat, sensor
        self.space.add(body, s)
        e = self._entry(body, "box", mat, True, w=w, h=h)
        if color:
            e["c"] = color
        if label:
            e["label"] = label
        return body

    def poly(self, x, y, pts, mat="steel", mass=None, el=0.3, fr=0.7, ctype=WALL, kind=pymunk.Body.DYNAMIC, color=None, angle=0.0, k="poly", draw=None):
        if kind == pymunk.Body.DYNAMIC:
            area = abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))) / 2
            m = mass if mass is not None else max(0.05, area * 0.004)
            body = pymunk.Body(m, pymunk.moment_for_poly(m, pts))
        else:
            body = pymunk.Body(body_type=kind)
        body.position = (x, y)
        body.angle = angle
        s = pymunk.Poly(body, pts)
        s.elasticity, s.friction, s.collision_type, s.mat = el, fr, ctype, mat
        self.space.add(body, s)
        e = self._entry(body, k, mat, True, pts=[[round(a, 1), round(b, 1)] for a, b in (draw or pts)])
        if color:
            e["c"] = color
        return body

    def segs_body(self, x, y, segs, w, mat="steel", kind=pymunk.Body.KINEMATIC, mass=None, el=0.4, fr=0.6, ctype=WALL, k="segs"):
        """A body made of thick segments (cups, trapdoors, levers, blades)."""
        if kind == pymunk.Body.DYNAMIC:
            m = mass or 5.0
            mom = sum(pymunk.moment_for_segment(m / len(segs), a, b, w / 2) for a, b in segs)
            body = pymunk.Body(m, mom)
        else:
            body = pymunk.Body(body_type=kind)
        body.position = (x, y)
        shapes = []
        for a, b in segs:
            s = pymunk.Segment(body, a, b, w / 2)
            s.elasticity, s.friction, s.collision_type, s.mat = el, fr, ctype, mat
            shapes.append(s)
        self.space.add(body, *shapes)
        self._entry(body, k, mat, True, segs=[[round(a[0], 1), round(a[1], 1), round(b[0], 1), round(b[1], 1)] for a, b in segs], w=w)
        return body

    # ------------------------------------------------------------ static scenery (collides, drawn every frame)
    def wall(self, a, b, w=14, mat="steel", el=0.5, fr=0.6, ctype=WALL, draw=True, sensor=False):
        s = pymunk.Segment(self.space.static_body, a, b, w / 2)
        s.elasticity, s.friction, s.collision_type, s.mat, s.sensor = el, fr, ctype, mat, sensor
        self.space.add(s)
        if draw:
            self.static.append({"k": "seg", "a": [round(a[0], 1), round(a[1], 1)], "b": [round(b[0], 1), round(b[1], 1)], "w": w, "m": mat})
        return s

    def peg(self, x, y, r, mat="steel", el=0.5, draw=True):
        s = pymunk.Circle(self.space.static_body, r, (x, y))
        s.elasticity, s.friction, s.collision_type, s.mat = el, 0.3, WALL, mat
        self.space.add(s)
        if draw:
            self.static.append({"k": "peg", "x": round(x, 1), "y": round(y, 1), "r": r, "m": mat})
        return s

    def spolygon(self, pts, mat="steel", el=0.4, ctype=WALL, draw=True):
        s = pymunk.Poly(self.space.static_body, pts)
        s.elasticity, s.friction, s.collision_type, s.mat = el, 0.6, ctype, mat
        self.space.add(s)
        if draw:
            self.static.append({"k": "poly", "pts": [[round(a, 1), round(b, 1)] for a, b in pts], "m": mat})
        return s

    def sensor(self, a, b, w=10, ctype=SENSOR):
        s = pymunk.Segment(self.space.static_body, a, b, w / 2)
        s.sensor, s.collision_type = True, ctype
        self.space.add(s)
        return s

    def deco(self, **d):
        """Drawn only (pipes, labels, stands)."""
        self.static.append(d)

    # ------------------------------------------------------------ life and death
    def kill(self, body, fx="pop"):
        if body in self.dead or not hasattr(body, "entry"):
            return
        self.dead.add(body)
        e = body.entry
        e["b1"] = self.f + 1
        x, y = body.position
        if fx:
            self.events.append([self.f, fx, round(x, 1), round(y, 1), e.get("c") or e["m"], e.get("r", 20)])
            self.cue(fx if fx in ("pop", "crack") else "pop", gain=0.35)

        def _rm(space, key):
            if body.space is not None:
                space.remove(body, *body.shapes)
                for c in list(body.constraints):
                    if c not in self.broken:
                        self.broken.add(c)
                        try:
                            space.remove(c)
                        except Exception:  # noqa: BLE001  (already removed)
                            pass

        self.space.add_post_step_callback(_rm, body)

    def cue(self, kind, *args, gain=0.4, f=None):
        self.cues.append((self.f if f is None else f, kind, args, gain))

    def event(self, kind, x, y, extra=None, size=20):
        self.events.append([self.f, kind, round(x, 1), round(y, 1), extra, size])

    def breakable(self, c, limit, link=None, fx="crack"):
        """A joint that breaks when its impulse per step goes over limit."""
        self.breakables.append([c, limit, link, fx, False])

    def link(self, a, b, mat="steel", w=10, aa=(0, 0), ab=(0, 0)):
        """A drawn member between two recorded bodies (bridge beams). Stress is recorded per frame (0-100)."""
        L = {"a": a.entry, "b": b.entry, "aa": list(aa), "ab": list(ab), "m": mat, "w": w, "b1": None, "s": [0], "f0": self.f}
        self.links.append(L)
        return L

    # ------------------------------------------------------------ stepping
    def step(self, frames: int = 1):
        for _ in range(frames):
            for h in self.frame_hooks:
                h(self)
            self._hits = []
            peak = {}
            for _s in range(self.sub):
                self.space.step(self.dt)
                for br in self.breakables:
                    c, limit, L, fx, gone = br
                    if gone or c in self.broken:
                        continue
                    imp = abs(c.impulse)
                    self.max_ratio = max(self.max_ratio, imp / limit)
                    if L is not None:
                        peak[id(L)] = max(peak.get(id(L), 0), imp / limit)
                    if imp > limit:
                        self.space.remove(c)
                        br[4] = True
                        self.broken.add(c)
                        if L is not None:
                            L["b1"] = self.f
                        p = c.a.local_to_world(c.anchor_a)
                        self.event(fx, p.x, p.y, size=26)
                        self.cue("crack", gain=0.55)
            # sounds: the 3 hardest impacts of the frame
            for v, ma, mb, p in sorted(self._hits, key=lambda h: -h[0])[:3]:
                mats = (ma, mb)
                g = min(0.45, 0.05 + v / 5000)
                kind = "brick" if "glass" in mats else "thud" if ("wood" in mats and v > 700) or v > 1600 else "tick"
                self.cues.append((self.f, kind, (), g))
            self.f += 1
            for e in self.items:
                if e["b1"] is not None:
                    continue
                b = e["_b"]
                x, y = b.position
                e["t"].append(round(x * 2))
                e["t"].append(round(y * 2))
                if e["rot"]:
                    e["t"].append(round(b.angle * 1000))
                if y > 2300 or y < -800 or x < -600 or x > 1700:
                    e["b1"] = self.f + 1
                    self.dead.add(b)
                    if b.space is not None:
                        self.space.remove(b, *b.shapes)
            for L in self.links:
                if L["b1"] is None:
                    L["s"].append(min(100, round(peak.get(id(L), 0) * 100)))

    def alive(self, pred=None):
        return [e["_b"] for e in self.items if e["b1"] is None and (pred is None or pred(e))]


# ====================================================================== time map + output

def timemap(nsim: int, slows=(), hold: float = 3.6) -> list[float]:
    """Video frame -> sim frame. slows = [(sim_from, sim_to, rate)], rate 0.25 = 4x slower."""
    out, s = [], 0.0
    while s < nsim - 1:
        out.append(round(s, 3))
        r = 1.0
        for a, b, rr in slows:
            if a <= s < b:
                r = rr
        s += r
    out += [float(nsim - 1)] * int(hold * FPS)
    return out


def to_video(tm: list[float], simf: float) -> int:
    lo, hi = 0, len(tm) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if tm[mid] < simf:
            lo = mid + 1
        else:
            hi = mid
    return lo


def write(spec: dict, w: World, *, payoff_sim: int, payoff: list, slows=(), hold: float = 3.6, steps=(), extra: dict | None = None, meta: dict | None = None):
    tm = timemap(w.f + 1, slows, hold)
    P = to_video(tm, payoff_sim) / FPS
    items = []
    for e in w.items:
        if not e["t"]:
            continue
        d = {k: v for k, v in e.items() if not k.startswith("_")}
        items.append(d)
    idx = {id(e): i for i, e in enumerate(it for it in w.items if it["t"])}
    links = [{"a": idx[id(L["a"])], "b": idx[id(L["b"])], "aa": L["aa"], "ab": L["ab"], "m": L["m"], "w": L["w"], "b1": L["b1"], "s": L["s"], "f0": L["f0"]}
             for L in w.links if id(L["a"]) in idx and id(L["b"]) in idx]
    tl = TL(len(tm) / FPS)
    for s in steps:
        tl.step(*s)
    seen = {}
    for f, kind, args, gain in w.cues:
        t = to_video(tm, f) / FPS
        key = (round(t * 30), kind)
        if seen.get(key, 0) >= 2:  # thin out crowded impacts
            continue
        seen[key] = seen.get(key, 0) + 1
        tl.cue(t, kind, *args, gain=gain)
    tl.cue(P, "sting", 64, 2, gain=0.6)
    data = {"id": spec["id"], "engine": "mech", "format": spec["format"], "spec": spec, "fps": FPS, "frames": len(tm), "tmap": tm,
            "static": w.static, "items": items, "links": links, "events": w.events, "hud": w.hud, "steps": tl.steps,
            "payoffAt": round(P, 3), "payoff": payoff, "meta": meta or {}, **(extra or {})}
    write_data(spec["id"], data)
    if spec.get("asmr"):
        import asmr
        asmr.sound(spec, w, tm, P, len(tm) / FPS, slows)
    else:
        sound(spec, tl, P)
    return data


# ====================================================================== search + build

def search(spec: dict, run, seeds: int, prefer=None):
    """Run several seeds; keep the best drama score (and the preferred outcome when one is asked for)."""
    best = None
    base = spec["seed0"]
    for k in range(seeds):
        w, res = run(spec, base + k)
        if res is None:
            continue
        sc = res["score"] + (100 if prefer is None or res.get("outcome") == prefer else 0)
        if best is None or sc > best[0]:
            best = (sc, w, res)
    if best is None:
        raise SystemExit(f"no seed worked for {spec['id']}")
    return best[1], best[2]


def build(spec: dict) -> dict:
    import mech_course
    import mech_more
    import mech_scenes

    t0 = time.time()
    fn = {**mech_scenes.FORMATS, **mech_course.FORMATS, **mech_more.FORMATS}[spec["format"]]
    d = fn(spec)
    print(f"{spec['id']}: {spec['format']} {d['frames'] / FPS:.1f}s, payoff at {d['payoffAt']}s, {d['meta']} ({time.time() - t0:.0f}s)")
    return d


if __name__ == "__main__":
    for v in sys.argv[1:]:
        build(load_spec(v))
