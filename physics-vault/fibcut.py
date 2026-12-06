"""Physics Vault: Fibonacci Cuts. A pixel-art fruit is sliced so the piece count follows Fibonacci:
1 -> 2 -> 3 -> 5 -> 8 -> ... -> 987 -> 1597. Going from F(n) to F(n+1) pieces means cutting F(n-1)
pieces in two, so each stage slices the biggest F(n-1) pieces through their centres.

Every piece is a real rigid body (pymunk): it splits along the cut, the halves are pushed apart, tumble
and pile up on the board. The fruit has a skin layer and a flesh layer per pixel; pixels next to a cut
show the flesh. Drawn on a 360 x 640 pixel canvas, scaled x3, with bloom.

    python physics-vault/fibcut.py v01-watermelon [--stills 1,10,20]
"""

from __future__ import annotations

import math
import random
import sys
from pathlib import Path

import numpy as np
import pymunk

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "shortkit"))
from kit import SR, A, VideoWriter, seamless  # noqa: E402

LW, LH, S = 360, 640, 3
FPS = 60
FLOOR = 440
TRAY = (70, 290)  # flat bottom of the tray; the sides slope out so the pieces heap into a mound
FIB = [1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 377, 610, 987, 1597]


def hx(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


# ====================================================================== pixel font (5x7)
GLYPHS = {
    "0": "01110 10001 10011 10101 11001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00010 00100 01000 11111", "3": "11110 00001 00001 01110 00001 00001 11110",
    "4": "00010 00110 01010 10010 11111 00010 00010", "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "00110 01000 10000 11110 10001 10001 01110", "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00010 01100",
    "A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110", "D": "11100 10010 10001 10001 10001 10010 11100",
    "E": "11111 10000 10000 11110 10000 10000 11111", "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01110 10001 10000 10111 10001 10001 01111", "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "01110 00100 00100 00100 00100 00100 01110", "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001", "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 10001 11001 10101 10011 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110", "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101", "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110", "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 10101 01010", "X": "10001 10001 01010 00100 01010 10001 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100", "Z": "11111 00001 00010 00100 01000 10000 11111",
    " ": "00000 00000 00000 00000 00000 00000 00000", "/": "00001 00010 00010 00100 01000 01000 10000",
    "+": "00000 00100 00100 11111 00100 00100 00000", "?": "01110 10001 00001 00010 00100 00000 00100",
    "!": "00100 00100 00100 00100 00100 00000 00100", ".": "00000 00000 00000 00000 00000 01100 01100",
    ":": "00000 01100 01100 00000 01100 01100 00000", "-": "00000 00000 00000 11111 00000 00000 00000",
    ">": "01000 00100 00010 00001 00010 00100 01000", "x": "00000 00000 10001 01010 00100 01010 10001",
    "'": "00100 00100 01000 00000 00000 00000 00000", "@": "01110 10001 10111 10101 10111 10000 01110",
    "%": "11001 11010 00010 00100 01000 01011 10011", "=": "00000 00000 11111 00000 11111 00000 00000",
    "(": "00010 00100 01000 01000 01000 00100 00010", ")": "01000 00100 00010 00010 00010 00100 01000",
    ",": "00000 00000 00000 00000 01100 00100 01000",
}
GL = {k: np.array([[c == "1" for c in row] for row in v.split()], bool) for k, v in GLYPHS.items()}


def text_w(s, sc=1):
    return len(s) * 6 * sc - sc


def ptext(canvas, s, x, y, col, sc=1, shadow=True, center=False):
    if center:
        x = int(x - text_w(s, sc) / 2)
    for k, ch in enumerate(s.upper() if ch_upper(s) else s):
        g = GL.get(ch, GL[" "])
        gx = x + k * 6 * sc
        big = np.kron(g, np.ones((sc, sc), bool))
        h, w = big.shape
        if shadow:
            _blit(canvas, big, gx + sc, y + sc, np.array([10, 8, 14]))
        _blit(canvas, big, gx, y, col)


def ch_upper(s):
    return True


def _blit(canvas, mask, x, y, col):
    h, w = mask.shape
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(LW, x + w), min(LH, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    m = mask[y0 - y:y1 - y, x0 - x:x1 - x]
    canvas[y0:y1, x0:x1][m] = col


# ====================================================================== fruits (skin + flesh per pixel)
def shade(nx, ny, base, light=(-0.55, -0.65)):
    nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
    lam = np.clip(-(nx * light[0] + ny * light[1]) + nz * 0.6, 0, 1.4)
    k = 0.45 + 0.55 * lam
    k = np.round(k * 5) / 5  # posterise: pixel-art shading bands
    return np.clip(base * k[..., None], 0, 255)


def make_fruit(kind, rng):
    R = 50
    n = 2 * R + 12
    yy, xx = np.mgrid[0:n, 0:n].astype(float)
    cx = cy = n / 2
    if kind == "watermelon":
        rx, ry = 56, 42
    elif kind == "kiwi":
        rx, ry = 50, 40
    elif kind == "dragonfruit":
        rx, ry = 44, 52
    else:
        rx, ry = 48, 48
    rx, ry = rx * 1.45, ry * 1.45  # big hero fruit: more pixels, chunkier pieces at 1597
    n = int(2 * max(rx, ry) + 14)
    yy, xx = np.mgrid[0:n, 0:n].astype(float)
    cx = cy = n / 2
    dx, dy = (xx - cx) / rx, (yy - cy) / ry
    d = np.sqrt(dx * dx + dy * dy)
    if kind == "apple":  # a notch at the top
        notch = np.exp(-((xx - cx) ** 2) / 60) * np.clip(1 - (yy - (cy - ry)) / 18, 0, 1) * 0.18
        d = d + notch
    mask = d <= 1.0
    nx, ny = dx * 0.95, dy * 0.95
    ang = np.arctan2(dy, dx)
    noise = rng.random((n, n))
    skin = np.zeros((n, n, 3))
    flesh = np.zeros((n, n, 3))
    if kind == "watermelon":
        stripe = (np.sin(xx * 0.32 + 3 * np.sin(yy * 0.08)) > 0.1)
        base = np.where(stripe[..., None], hx("#2E7D32"), hx("#7CB342"))
        skin = shade(nx, ny, base)
        flesh[:] = hx("#E53935")
        flesh[d > 0.80] = hx("#F48FB1")
        flesh[d > 0.88] = hx("#F1F8E9")
        flesh[d > 0.94] = hx("#43A047")
        seeds = (noise < 0.035) & (d < 0.72) & (d > 0.2)
        flesh[seeds] = hx("#1B1B1B")
        flesh[(noise > 0.97) & (d < 0.8)] = hx("#FF6F61")
    elif kind == "orange":
        base = hx("#FB8C00") * (0.9 + 0.2 * noise[..., None])
        skin = shade(nx, ny, base)
        flesh[:] = hx("#FFA726")
        seg = (np.abs(((ang + 3.2) % (2 * math.pi / 11)) - 0.02) < 0.06) & (d < 0.86)
        flesh[(noise < 0.25)] = hx("#FFB74D")
        flesh[seg] = hx("#FFE0B2")
        flesh[d < 0.12] = hx("#FFF3E0")
        flesh[d > 0.86] = hx("#FFF3E0")
        flesh[d > 0.95] = hx("#EF6C00")
    elif kind == "apple":
        base = np.where((yy > cy + 10 + 8 * np.sin(xx * 0.2))[..., None], hx("#E53935"), hx("#C62828"))
        base = np.where((noise > 0.93)[..., None], hx("#FFCDD2"), base)
        skin = shade(nx, ny, base)
        flesh[:] = hx("#FFF3C4")
        flesh[noise < 0.2] = hx("#FFECB3")
        core = (np.abs(dx) < 0.18) & (np.abs(dy) < 0.32)
        flesh[core] = hx("#F7E3A1")
        for sx_, sy_ in ((-0.1, -0.1), (0.1, -0.1), (-0.1, 0.12), (0.1, 0.12)):
            flesh[((dx - sx_) ** 2 + (dy - sy_) ** 2 * 0.5) < 0.0035] = hx("#4E342E")
        flesh[d > 0.95] = hx("#C62828")
    elif kind == "kiwi":
        base = hx("#8D6E63") * (0.8 + 0.35 * noise[..., None])
        skin = shade(nx, ny, base)
        flesh[:] = hx("#7CB342")
        flesh[noise < 0.3] = hx("#8BC34A")
        flesh[d < 0.28] = hx("#F1F8E9")
        ring = (d > 0.3) & (d < 0.42) & (np.abs(np.sin(ang * 14)) > 0.75)
        flesh[ring] = hx("#1B1B1B")
        flesh[d > 0.93] = hx("#6D4C41")
    elif kind == "dragonfruit":
        scale = (np.sin(xx * 0.45) * np.sin(yy * 0.4 + xx * 0.1)) > 0.55
        base = np.where(scale[..., None], hx("#9CCC65"), hx("#EC407A"))
        skin = shade(nx, ny, base)
        flesh[:] = hx("#FAFAFA")
        flesh[noise < 0.06] = hx("#212121")
        flesh[(noise > 0.06) & (noise < 0.3)] = hx("#F0F0F0")
        flesh[d > 0.92] = hx("#EC407A")
    # specular highlight
    hl = ((dx + 0.42) ** 2 + (dy + 0.48) ** 2) < 0.025
    skin[hl] = np.clip(skin[hl] * 0.4 + 255 * 0.6, 0, 255)
    ys, xs = np.nonzero(mask)
    extra = []
    if kind == "apple":  # stem + leaf
        for k in range(8):
            extra.append((int(cx) + k // 3, int(cy - ry) - 2 - k, "#5D4037"))
        for k in range(10):
            for j in range(4 - abs(k - 5) // 2):
                extra.append((int(cx) + 3 + k, int(cy - ry) - 6 + j - k // 3, "#43A047"))
    px = [(x, y) for x, y in zip(xs, ys)]
    sk = [skin[y, x] for x, y in px]
    fl = [flesh[y, x] for x, y in px]
    for x, y, c in extra:
        if 0 <= x < n and 0 <= y < n and not mask[y, x]:
            px.append((x, y))
            sk.append(hx(c))
            fl.append(hx(c))
    P = np.array(px, float) - np.array([cx, cy])
    return P, np.array(sk), np.array(fl)


# ====================================================================== sim
class Piece:
    __slots__ = ("idx", "body", "local", "edge")


def hull_poly(body, local):
    """Convex hull of the piece's pixel squares, in body space."""
    pts = np.concatenate([local + o for o in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5))])
    if len(local) > 30:  # keep the hull cheap: corners of boundary-ish pixels only
        c = local.mean(axis=0)
        dd = ((local - c) ** 2).sum(axis=1)
        keep = local[dd >= np.quantile(dd, 0.6)]
        pts = np.concatenate([keep + o for o in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5))])
    return pymunk.Poly(body, [tuple(p) for p in pts], radius=0.2)


def new_piece(space, idx, world_pts, vel, angvel, angle=0.0):
    c = world_pts.mean(axis=0)
    local_w = world_pts - c
    ca, sa = math.cos(-angle), math.sin(-angle)
    local = np.stack([local_w[:, 0] * ca - local_w[:, 1] * sa, local_w[:, 0] * sa + local_w[:, 1] * ca], axis=1)
    m = max(0.05, len(idx) * 0.02)
    body = pymunk.Body(m, 1.0)
    body.position = tuple(c)
    body.angle = angle
    shp = hull_poly(body, local)
    body.moment = pymunk.moment_for_poly(m, shp.get_vertices()) if len(shp.get_vertices()) >= 3 else 1.0
    shp.friction, shp.elasticity = 0.85, 0.08
    body.velocity = vel
    body.angular_velocity = angvel
    space.add(body, shp)
    p = Piece()
    p.idx, p.body, p.local = idx, body, local
    L = np.round(local).astype(int)
    key = set(map(tuple, L))
    p.edge = np.array([any((x + dx, y + dy) not in key for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))) for x, y in L], bool)
    return p


def world_of(p):
    b = p.body
    ca, sa = math.cos(b.angle), math.sin(b.angle)
    L = p.local
    return np.stack([L[:, 0] * ca - L[:, 1] * sa + b.position.x, L[:, 0] * sa + L[:, 1] * ca + b.position.y], axis=1)


def schedule():
    """Stage start times (s) and how long each stage's cuts take."""
    out, t = [], 0.7
    for s in range(1, len(FIB)):
        cuts = FIB[s] - FIB[s - 1]
        spread = min(1.1, 0.0 + 0.045 * cuts) if cuts > 1 else 0.0
        out.append((t, cuts, spread))
        t += 1.05 + spread + 0.06 * s
    return out, t + 2.2


def run(spec, stills=None):
    rng = random.Random(spec["seed"])
    nrng = np.random.default_rng(spec["seed"])
    P0, skin, flesh = make_fruit(spec["fruit"], nrng)
    npx = len(P0)
    exposed = np.zeros(npx, bool)
    space = pymunk.Space()
    space.gravity = (0, 900)
    space.iterations = 12
    space.sleep_time_threshold = 0.6
    for a, b in (((TRAY[0], FLOOR), (TRAY[1], FLOOR)), ((TRAY[0], FLOOR), (TRAY[0] - 52, FLOOR - 62)), ((TRAY[1], FLOOR), (TRAY[1] + 52, FLOOR - 62))):
        sg = pymunk.Segment(space.static_body, a, b, 3)
        sg.friction, sg.elasticity = 0.9, 0.05
        space.add(sg)
    start = P0 + np.array([LW / 2, FLOOR - P0[:, 1].max() - 1])
    pieces = [new_piece(space, np.arange(npx), start, (0, 0), 0.0)]
    sched, total = schedule()
    # every cut, planned on its own frame
    cuts_at = {}
    for s, (t0, n, spread) in enumerate(sched):
        for k in range(n):
            f = int(round((t0 + (spread * k / max(1, n - 1) if n > 1 else 0)) * FPS))
            cuts_at.setdefault(f, []).append(s)
    stage_of_frame = []
    nframes = int(total * FPS)
    flashes, drops, events = [], [], []
    count = 1
    theta_stage = {}
    vw = None
    if stills is None:
        (HERE / "out" / "raw").mkdir(parents=True, exist_ok=True)
        vw = VideoWriter(HERE / "out" / "raw" / f"{spec['id']}-v.mp4", fps=FPS)  # silent; sound is muxed after (it needs the cut events)
    frames_out = {}
    stage_now = 0
    pending = []  # (stage) cuts waiting for this frame
    for f in range(nframes):
        # ---- cuts due this frame: always the biggest pieces
        todo = cuts_at.get(f, [])
        if todo:
            pieces.sort(key=lambda p: -len(p.idx))
        for s in todo:
            stage_now = s + 1
            if s not in theta_stage:
                theta_stage[s] = rng.choice([math.pi / 2, 0.0, math.pi / 4, -math.pi / 4]) + rng.uniform(-0.25, 0.25)
                events.append((f, "stage", s))
            big = pieces.pop(0)
            if len(big.idx) < 2:
                pieces.append(big)
                continue
            th = theta_stage[s] + rng.uniform(-0.35, 0.35)
            nw = np.array([-math.sin(th), math.cos(th)])
            W = world_of(big)
            c = W.mean(axis=0)
            side = (W - c) @ nw
            off = rng.uniform(-0.15, 0.15) * (np.abs(side).max() + 0.5)
            pos = side > off
            if pos.all() or (~pos).all():
                order = np.argsort(side)
                pos = np.zeros(len(side), bool)
                pos[order[len(order) // 2:]] = True
            exposed[big.idx[np.abs(side - off) < 1.6]] = True
            space.remove(big.body, *big.body.shapes)
            v = big.body.velocity
            kick = 70 + 6 * min(20, len(big.idx) ** 0.5)
            for sgn, m in ((1, pos), (-1, ~pos)):
                pieces.append(new_piece(space, big.idx[m], W[m], (v.x + sgn * nw[0] * kick, v.y + sgn * nw[1] * kick - 120),
                                        rng.uniform(-6, 6), big.body.angle))
            count += 1
            L = 0.7 * math.sqrt(len(big.idx)) + 4
            flashes.append((f, c[0], c[1], th, L))
            for _ in range(3 if len(big.idx) > 20 else 1):
                j = big.idx[rng.randrange(len(big.idx))]
                drops.append([f, c[0], c[1], rng.uniform(-160, 160), rng.uniform(-260, -60), flesh[j]])
            events.append((f, "cut", len(big.idx)))
        space.step(1 / (FPS * 2))
        space.step(1 / (FPS * 2))
        stage_of_frame.append((stage_now, count))
        if stills is not None and f not in stills:
            continue
        img = draw(f, pieces, skin, flesh, exposed, flashes, drops, spec, count, stage_now, nframes)
        if vw:
            vw.add(img)
        else:
            frames_out[f] = img
    return vw, frames_out, events, nframes, sched


# ====================================================================== drawing
def backdrop():
    bg = np.zeros((LH, LW, 3))
    top, bot = hx("#1E1A2B"), hx("#2B1F24")
    k = (np.arange(LH) / LH)[:, None, None]
    bg[:] = top * (1 - k) + bot * k
    # wall tiles
    for y in range(0, FLOOR - 40, 24):
        bg[y, :] *= 0.85
    for x in range(0, LW, 24):
        bg[:FLOOR - 40, x] *= 0.88
    # counter top
    bg[FLOOR + 14:FLOOR + 60, :] = hx("#3A2A22")
    bg[FLOOR + 14, :] = hx("#5A4334")
    # wooden tray: flat board + sloped sides
    bd = hx("#B07A47")
    for y in range(FLOOR, FLOOR + 14):
        g = 0.9 + 0.1 * math.sin(y * 1.7)
        bg[y, TRAY[0] - 4:TRAY[1] + 5] = bd * g
    bg[FLOOR, TRAY[0]:TRAY[1]] = hx("#D9A066")
    for x in range(TRAY[0], TRAY[1], 11):
        bg[FLOOR + 3:FLOOR + 12, x] *= 0.86
    for side in (-1, 1):
        x0 = TRAY[0] if side < 0 else TRAY[1]
        for k in range(0, 63):
            x = int(round(x0 + side * k * 52 / 62))
            y = FLOOR - k
            bg[y:y + 6, x - 2:x + 4] = bd * (0.82 + 0.1 * (k % 6 == 0))
            bg[y, x - 2:x + 4] = hx("#D9A066")
    return bg


BG = None


def draw(f, pieces, skin, flesh, exposed, flashes, drops, spec, count, stage, nframes):
    global BG
    if BG is None:
        BG = backdrop()
    can = BG.copy()
    # pieces: forward splat of every pixel (+ a sub-pixel offset to close rotation holes), shadow first
    allW, allI, edge = [], [], []
    for p in pieces:
        W = world_of(p)
        allW.append(W)
        allI.append(p.idx)
        # boundary pixels of the piece (any 4-neighbour missing) draw darker: crisp chunk edges
        edge.append(p.edge)
    W = np.concatenate(allW)
    I = np.concatenate(allI)
    E = np.concatenate(edge)
    col = np.where(exposed[I][:, None], flesh[I], skin[I])
    col = np.where(E[:, None] & exposed[I][:, None], col * 0.72, col)
    for ox, oy in ((0.0, 0.0), (0.35, 0.35), (-0.35, 0.35)):
        xs = np.round(W[:, 0] + ox).astype(int)
        ys = np.round(W[:, 1] + oy).astype(int)
        ok = (xs >= 0) & (xs < LW) & (ys >= 0) & (ys < LH)
        if ox == 0.0:  # soft drop shadow on the board / wall
            sx, sy = xs[ok] + 2, ys[ok] + 2
            ok2 = (sx < LW) & (sy < LH)
            can[sy[ok2], sx[ok2]] *= 0.55
        can[ys[ok], xs[ok]] = col[ok]
    # juice drops
    for d in drops:
        age = (f - d[0]) / FPS
        if 0 <= age < 0.7:
            x = int(d[1] + d[3] * age)
            y = int(d[2] + d[4] * age + 450 * age * age)
            if 0 <= x < LW - 1 and 0 <= y < FLOOR:
                can[y:y + 2, x:x + 2] = d[5]
    # cut flashes: a bright line through the piece for a few frames
    glow = np.zeros((LH, LW))
    for (f0, cx, cy, th, L) in flashes:
        age = f - f0
        if 0 <= age < 5:
            a = 1 - age / 5
            for t in np.linspace(-L, L, int(L * 2.5) + 2):
                x, y = int(cx + math.cos(th) * t), int(cy + math.sin(th) * t)
                if 0 <= x < LW and 0 <= y < LH:
                    glow[y, x] = max(glow[y, x], a)
    can = can * (1 - glow[..., None]) + 255 * glow[..., None]
    # HUD
    acc = hx(spec["accent"])
    ptext(can, f"DAY {spec['day']}", LW / 2, 22, hx("#FFD166"), 2, center=True)
    ptext(can, spec["title1"], LW / 2, 48, np.array([250, 250, 250]), 3, center=True)
    ptext(can, spec["title2"], LW / 2, 76, acc, 3, center=True)
    ptext(can, "PIECES", LW / 2, 118, np.array([180, 175, 200]), 2, center=True)
    ptext(can, str(count), LW / 2, 138, np.array([255, 255, 255]) if count < 1597 else hx("#FFD166"), 6, center=True)
    # Fibonacci strip: the numbers reached so far, current one lit
    shown = [x for x in FIB if x <= count][-5:]
    strip = "  ".join(str(x) for x in shown)
    ptext(can, strip, LW / 2, 196, acc, 2, center=True)
    if count >= 1597 and f % 30 < 22:
        ptext(can, "1597 PIECES!", LW / 2, 236, hx("#FFD166"), 3, center=True)
    ptext(can, "@DAILY.SENSORY", 18, 498, np.array([150, 145, 165]), 1, shadow=False)
    # upscale + bloom + vignette
    img = np.repeat(np.repeat(can, S, axis=0), S, axis=1)
    small = can.reshape(LH // 8, 8, LW // 8, 8, 3).mean(axis=(1, 3))
    bright = np.clip(small - 170, 0, None) * 1.2
    for _ in range(2):
        bright = (bright + np.roll(bright, 1, 0) + np.roll(bright, -1, 0) + np.roll(bright, 1, 1) + np.roll(bright, -1, 1)) / 5
    bloom = np.repeat(np.repeat(bright, 8 * S, axis=0), 8 * S, axis=1)
    img = img + bloom * 0.55
    img *= VIG
    return np.clip(img, 0, 255).astype(np.uint8)


_yy, _xx = np.mgrid[0:LH * S, 0:LW * S]
VIG = (1 - 0.35 * (((_xx / (LW * S) - 0.5) ** 2) * 1.6 + ((_yy / (LH * S) - 0.48) ** 2) * 1.2))[..., None]
del _yy, _xx


# ====================================================================== sound
def chop(rng, big):
    t = np.arange(int(SR * 0.16)) / SR
    thunk = np.sin(2 * np.pi * (180 + 160 * np.exp(-t * 60)) * t) * np.exp(-t * 35)
    crisp = rng.standard_normal(len(t)) * np.exp(-t * (90 if big else 140))
    hp = crisp - np.convolve(crisp, np.ones(6) / 6, mode="same")
    juice = np.convolve(rng.standard_normal(len(t)), np.ones(25) / 25, mode="same") * np.exp(-t * 25) * 3
    return (thunk * (0.8 if big else 0.25) + hp * 0.9 + juice * 0.5).astype(np.float32)


def sound(spec, events, nframes, wav):
    rng = np.random.default_rng(spec["seed"])
    total = nframes / FPS + 0.3
    mix = A.Mix(total)
    end_t = max(t for t, kind, _ in [(e[0] / FPS, e[1], e[2]) for e in events])
    A.music_bed(mix, total, bpm=88, root=50, mode="major", hit=end_t + 0.3, gain=0.13, style="soft", seed=spec["seed"] % 97)
    per_frame = {}
    for f, kind, val in events:
        if kind == "stage":
            mix.add(A.fx("whoosh", val % 3), max(0, f / FPS - 0.12), 0.32)
            m = 60 + [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24, 26, 28, 31, 33][min(val, 14)]
            mix.add(A.tone("bell", m, 0.6), f / FPS, 0.16)
        else:
            per_frame[f] = per_frame.get(f, 0) + 1
    for f, n in per_frame.items():  # at most 2 chops per frame; a big stage becomes a crunchy roll
        for k in range(min(2, n)):
            mix.add(chop(rng, n == 1), f / FPS + k * 0.006, 0.42 if n == 1 else 0.3, pan=float(rng.uniform(-0.35, 0.35)))
    mix.add(A.sting(62, 3), end_t + 0.3, 0.5)
    mix.add(A.sparkle(3), end_t + 0.35, 0.4)
    mix.write(wav, total)


def make(spec):
    import subprocess
    from kit import FFMPEG
    vw, _, events, nframes, sched = run(spec)
    wav = HERE / "out" / "raw" / f"{spec['id']}.wav"
    sound(spec, events, nframes, wav)
    silent = vw.close()
    raw = HERE / "out" / "raw" / f"{spec['id']}.mp4"
    subprocess.run([str(FFMPEG), "-hide_banner", "-loglevel", "error", "-y", "-i", str(silent), "-i", str(wav), "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                    "-shortest", "-movflags", "+faststart", str(raw)], check=True)
    final = HERE / "out" / f"{spec['id']}.mp4"
    end_t = max(e[0] for e in events) / FPS + 2.0
    seamless(raw, final, end=min(end_t, nframes / FPS - 0.1))
    print(f"{spec['id']}: {nframes / FPS:.1f}s -> {final}")


VIDEOS = {
    "v01-watermelon": {"day": 1, "fruit": "watermelon", "title1": "WATERMELON", "title2": "FIBONACCI CUTS", "accent": "#FF6F61", "seed": 101},
    "v02-orange": {"day": 2, "fruit": "orange", "title1": "ORANGE", "title2": "FIBONACCI CUTS", "accent": "#FFB74D", "seed": 202},
    "v03-apple": {"day": 3, "fruit": "apple", "title1": "APPLE", "title2": "FIBONACCI CUTS", "accent": "#FF5252", "seed": 303},
    "v04-kiwi": {"day": 4, "fruit": "kiwi", "title1": "KIWI", "title2": "FIBONACCI CUTS", "accent": "#9CCC65", "seed": 404},
    "v05-dragonfruit": {"day": 5, "fruit": "dragonfruit", "title1": "DRAGON FRUIT", "title2": "FIBONACCI CUTS", "accent": "#F06292", "seed": 505},
}


if __name__ == "__main__":
    ids = list(VIDEOS) if sys.argv[1:2] == ["all"] else [a for a in sys.argv[1:] if not a.startswith("--")]
    st = None
    if "--stills" in sys.argv:
        st = [int(float(x) * FPS) for x in sys.argv[sys.argv.index("--stills") + 1].split(",")]
    for vid in ids:
        spec = {"id": vid, **VIDEOS[vid]}
        if st is not None:
            from PIL import Image
            _, frames, _, _, _ = run(spec, stills=set(st))
            ims = [Image.fromarray(frames[f]).resize((360, 640)) for f in sorted(frames)]
            sheet = Image.new("RGB", (360 * len(ims), 640))
            for k, im in enumerate(ims):
                sheet.paste(im, (360 * k, 0))
            sheet.save(HERE / "out" / f"sheet-{vid}.png")
            print("sheet", HERE / "out" / f"sheet-{vid}.png")
        else:
            make(spec)
