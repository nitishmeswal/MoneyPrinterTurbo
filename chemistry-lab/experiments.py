"""The 10 Chemistry Lab experiments. Each is a generator of frames (see lab.py).

    python chemistry-lab/experiments.py all
    python chemistry-lab/experiments.py c03-bz-spirals --stills 1,8,20
"""

from __future__ import annotations

import heapq
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lab import (BENCH, FPS, H, HERE, W, background, beaker, bloom, dish, ease, ease_out_back, flask, hexf, make, over, stills,  # noqa: E402
                 titles, tube, upsample)

_title_cache = {}


def bbox(m, pad=4):
    ys, xs = np.nonzero(m > 0.01)
    return max(0, ys.min() - pad), min(H, ys.max() + pad), max(0, xs.min() - pad), min(W, xs.max() + pad)


def over_box(img, rgba, box):
    y0, y1, x0, x1 = box
    a = rgba[y0:y1, x0:x1, 3:4]
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - a) + rgba[y0:y1, x0:x1, :3] * a


def blur(a, n=2):
    for _ in range(n):
        a = (a + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 5
    return a


def avg9(x):
    return (x + np.roll(x, 1, 0) + np.roll(x, -1, 0) + np.roll(x, 1, 1) + np.roll(x, -1, 1) + np.roll(np.roll(x, 1, 0), 1, 1) +
            np.roll(np.roll(x, 1, 0), -1, 1) + np.roll(np.roll(x, -1, 0), 1, 1) + np.roll(np.roll(x, -1, 0), -1, 1)) / 9


def lap(x):
    return np.roll(x, 1, 0) + np.roll(x, -1, 0) + np.roll(x, 1, 1) + np.roll(x, -1, 1) - 4 * x


def disc_field(field_rgb, cx, cy, r, img, m):
    """Paste a square RGB field (any res) into a dish interior mask m centred at (cx, cy)."""
    size = int(2 * r)
    up = upsample(field_rgb, (size, size))
    y0, x0 = int(cy - r), int(cx - r)
    reg = img[y0:y0 + size, x0:x0 + size]
    mm = m[y0:y0 + size, x0:x0 + size, None]
    img[y0:y0 + size, x0:x0 + size] = reg * (1 - mm) + up[:reg.shape[0], :reg.shape[1]] * mm


# ====================================================================== 1. Iodine clock
def iodine_clock(ctx):
    spec = ctx.spec
    bg = background(spec["accent"])
    conc = [0.02, 0.05, 0.03, 0.04]
    T = [0.24 / c for c in conc]  # higher iodate -> sooner
    xs = [160, 410, 670, 920]
    gl = [beaker(x, BENCH, 230, 440) for x in xs]
    boxes = [bbox(m, 10) for _, m in gl]
    order = sorted(range(4), key=lambda i: T[i])
    clear = hexf("#BFD8E8")
    dark = hexf("#04061A")
    sheen = hexf("#22308A")
    ctx.ev("hum", 14.0, 1.0)
    for i in range(4):
        ctx.ev("pop", t=1.0 + T[i])
        ctx.ev("ding", 76 + 4 * order.index(i), t=1.0 + T[i] + 0.05)
    ctx.ev("reveal", t=1.0 + max(T) + 0.6)
    yy = np.arange(H, dtype=np.float32)[:, None]
    while True:
        t = ctx.t
        img = bg.copy()
        tt = t - 1.0
        for i, ((ov, m), box) in enumerate(zip(gl, boxes)):
            y0, y1, x0, x1 = box
            sub = m[y0:y1, x0:x1].copy()
            sub[: int((y1 - y0) * 0.30), :] = 0  # liquid fills the lower 70%
            surf = y0 + int((y1 - y0) * 0.30)
            q = np.clip((tt - T[i]) / 0.55, 0, 1)
            col = np.empty((y1 - y0, x1 - x0, 3), np.float32)
            ry, rx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
            dcen = np.hypot((rx - xs[i]) / 90, (ry - (y1 - 90)) / 120)
            k = np.clip((q * 2.2 - dcen) * 3, 0, 1)[..., None]
            swirl = 0.5 + 0.5 * np.sin((rx - xs[i]) * 0.05 + t * 5 + np.sin((ry - y0) * 0.03) * 2)
            liquid_clear = img[y0:y1, x0:x1] * 0.55 + clear * 0.3 + 18 * swirl[..., None]
            liquid_dark = dark + sheen * (0.25 * swirl[..., None])
            col = liquid_clear * (1 - k) + liquid_dark * k
            reg = img[y0:y1, x0:x1]
            img[y0:y1, x0:x1] = reg * (1 - sub[..., None]) + col * sub[..., None]
            img[surf:surf + 3, x0 + 14:x1 - 14] += 60  # meniscus
            # stir bar
            bx = xs[i] + 40 * math.cos(t * 9 + i)
            img[y1 - 30:y1 - 22, int(bx) - 22:int(bx) + 22] = 235
            over_box(img, ov, box)
            if q > 0:  # flash on the switch
                img[y0:y1, x0:x1] += (sheen * 0.8) * max(0, 1 - (tt - T[i]) / 0.4) * sub[..., None] * 0.6
        img = bloom(img, 200, 0.5)
        ex = []
        clock = max(0.0, tt)
        ex.append((f"{clock:05.2f} s", W / 2, 520, 72, (255, 230, 120), 1, 1))
        for i, x in enumerate(xs):
            ex.append((f"{conc[i]:.2f} M", x, BENCH - 500, 38, (200, 215, 235), 1, 1))
            ex.append((chr(65 + i), x, BENCH - 555, 56, (255, 255, 255), 1, 1))
            if tt >= T[i]:
                rank = order.index(i) + 1
                ex.append((["1ST", "2ND", "3RD", "4TH"][rank - 1], x, BENCH - 630, 58, (255, 209, 102) if rank == 1 else (200, 210, 225), 1,
                           max(0.01, ease_out_back((tt - T[i]) / 0.35))))
        if tt > max(T) + 0.6:
            ex.append(("MORE IODATE = FASTER", W / 2, BENCH + 70, 58, (255, 209, 102), min(1, (tt - max(T) - 0.6) * 3), 1))
        yield titles(img, spec, int(t * FPS), ex)


# ====================================================================== 2. Flame test
FLAMES = [("SODIUM", "Na", "#FFB300"), ("COPPER", "Cu", "#1FE3B0"), ("LITHIUM", "Li", "#FF1E4E"), ("POTASSIUM", "K", "#C79BFF"),
          ("BARIUM", "Ba", "#B5F04A"), ("STRONTIUM", "Sr", "#FF2A1A"), ("CALCIUM", "Ca", "#FF6A1A")]


def flame_test(ctx):
    spec = ctx.spec
    bg = background(spec["accent"])
    # burner
    im = Image.fromarray(bg.astype(np.uint8))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((500, 1040, 580, BENCH - 30), radius=10, fill=(120, 128, 140))
    d.rectangle((508, 1040, 520, BENCH - 40), fill=(170, 178, 190))
    d.ellipse((440, BENCH - 50, 640, BENCH + 6), fill=(70, 76, 88))
    d.rectangle((490, BENCH - 120, 590, BENCH - 90), fill=(90, 96, 108))
    bg = np.asarray(im).astype(np.float32)
    LWl, LHl = 270, 480
    rng = np.random.default_rng(7)
    N = 26000
    pos = np.zeros((N, 2), np.float32)
    vel = np.zeros((N, 2), np.float32)
    life = np.zeros(N, np.float32)
    head = 0
    nozzle = np.array([135.0, 258.0])
    t0 = 1.2
    per = 2.8
    ctx.ev("roar", 23.0, 0.8, t=0.0)
    for k in range(len(FLAMES)):
        ctx.ev("whoosh", t=t0 + k * per + 0.05)
        ctx.ev("fizz", 2.4, 1.0, t=t0 + k * per + 0.1)
        ctx.ev("ding", 79, t=t0 + k * per + 1.5)
    ctx.ev("reveal", t=t0 + len(FLAMES) * per - 0.3)
    blue = hexf("#3D6BFF")
    while True:
        t = ctx.t
        dt = 1 / FPS
        k = int((t - t0) // per) if t >= t0 else -1
        ph = (t - t0) - k * per if k >= 0 else 0
        salt = 0.0
        col = blue
        if 0 <= k < len(FLAMES):
            col = hexf(FLAMES[k][2])
            salt = float(np.clip(ph / 0.35, 0, 1) * np.clip((per - 0.15 - ph) / 0.3, 0, 1))
        # emit
        n_new = 700
        idx = (head + np.arange(n_new)) % N
        head = (head + n_new) % N
        pos[idx] = nozzle + rng.normal(0, [9, 1.5], (n_new, 2))
        vel[idx] = np.stack([rng.normal(0, 26, n_new), -rng.uniform(190, 300, n_new)], 1)
        life[idx] = rng.uniform(0.45, 1.0, n_new)
        alive = life > 0
        p = pos[alive]
        turb = np.stack([np.sin(p[:, 1] * 0.09 + t * 9) * 60 + np.sin(p[:, 1] * 0.23 - t * 14) * 30, np.zeros(len(p))], 1)
        vel[alive] += (turb + np.array([0, -120]) - vel[alive] * np.array([2.5, 0.3])) * dt
        vel[alive, 0] += (nozzle[0] - pos[alive, 0]) * 1.2 * dt  # flame narrows to a tip
        pos[alive] += vel[alive] * dt
        life[alive] -= dt
        buf = np.zeros((LHl, LWl, 3), np.float32)
        a2 = life > 0
        q = pos[a2]
        L = life[a2]
        hgt = np.clip((nozzle[1] - q[:, 1]) / 170, 0, 1)
        xi = np.clip(q[:, 0].astype(int), 0, LWl - 1)
        yi = np.clip(q[:, 1].astype(int), 0, LHl - 1)
        cone = np.clip(1 - hgt * 3.2, 0, 1)[:, None]  # blue inner cone near the nozzle
        tint = col * salt + blue * (1 - salt) * 0.55
        c = blue[None, :] * cone * 0.9 + tint[None, :] * (1 - cone) * np.clip(L * 2, 0, 1)[:, None]
        np.add.at(buf, (yi, xi), c * 0.16)
        buf = blur(buf, 4)
        buf = 255 * (1 - np.exp(-buf / 120))  # tone-map: hot core stays coloured, not clipped white
        up = upsample(buf, (W, H), Image.BILINEAR)
        img = bg + up * 1.35
        # wire loop with the salt
        if 0 <= k < len(FLAMES):
            inn = np.clip(ph / 0.35, 0, 1) * np.clip((per - 0.1 - ph) / 0.3, 0, 1)
            lx = 540 + 260 * (1 - inn)
            d_im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
            dd = ImageDraw.Draw(d_im)
            dd.line((lx + 30, 820, 1000, 640), fill=(190, 190, 200), width=5)
            dd.ellipse((lx - 14, 806, lx + 30, 836), outline=(230, 230, 240), width=5)
            dd.ellipse((lx - 6, 812, lx + 14, 830), fill=(250, 250, 255))
            img = np.asarray(d_im).astype(np.float32)
        img = bloom(img, 150, 0.9, 7)
        ex = []
        if 0 <= k < len(FLAMES):
            name, sym, hexc = FLAMES[k]
            rc = tuple(int(v) for v in hexf(hexc))
            if ph < 1.5:
                ex.append(("?", W / 2, 520, 150, (255, 255, 255), 1, 1 + 0.06 * math.sin(t * 8)))
            else:
                s = ease_out_back((ph - 1.5) / 0.3)
                ex.append((f"{name} ({sym})", W / 2, 520, 84, rc, 1, max(0.01, s)))
            ex.append((f"ROUND {k + 1}/{len(FLAMES)}", W / 2, 640, 38, (200, 210, 225), 1, 1))
        elif k >= len(FLAMES):
            ex.append(("HOW MANY DID YOU GET?", W / 2, 540, 64, (255, 209, 102), 1, 1))
        else:
            ex.append(("GUESS THE METAL", W / 2, 540, 70, (255, 255, 255), 1, 1))
        yield titles(img, spec, int(t * FPS), ex)


# ====================================================================== 3. BZ spirals
def bz_spirals(ctx):
    spec = ctx.spec
    bg = background(spec["accent"])
    cx, cy, r = 540, 870, 430
    ov, m = dish(cx, cy, r)
    box = bbox(m, 30)
    n = 170
    rng = np.random.default_rng(11)
    a, b, c = rng.random((n, n)), rng.random((n, n)), rng.random((n, n))
    red, orng, blue = hexf("#E8562A"), hexf("#FFB15C"), hexf("#2F66F0")
    ctx.ev("bubbles", 30.0, 0.25, t=0)
    ctx.ev("reveal", t=18.0)
    while True:
        t = ctx.t
        for _ in range(1):
            sa, sb, sc = avg9(a), avg9(b), avg9(c)
            a = np.clip(sa + sa * (1.2 * sb - sc), 0, 1)
            b = np.clip(sb + sb * (sc - 1.2 * sa), 0, 1)
            c = np.clip(sc + sc * (sa - sb), 0, 1)
        f = a[..., None]
        rgb = red * (1 - f) + blue * f
        rgb = rgb * (0.75 + 0.35 * c[..., None]) + orng * (b[..., None] * 0.25)
        img = bg.copy()
        disc_field(rgb, cx, cy, r - 16, img, m)
        over_box(img, ov, box)
        img = bloom(img, 190, 0.35)
        ex = []
        if t > 18:
            ex.append(("NOBODY IS STIRRING IT", W / 2, 1420 - 60, 52, (255, 209, 102), min(1, (t - 18) * 2), 1))
        yield titles(img, spec, int(t * FPS), ex)


# ====================================================================== 4. Elephant toothpaste race
def toothpaste(ctx):
    spec = ctx.spec
    bg = background(spec["accent"])
    xs = [200, 540, 880]
    setups = [("30% + 1 g", 1.0, 1.0), ("6% + 6 g", 0.2, 6.0), ("30% + 4 g", 1.0, 4.0)]  # (label, H2O2 fraction, KI grams)
    cols = [hexf("#FF5C8A"), hexf("#4FC3F7"), hexf("#7CFF6B")]
    gl = [flask(x, BENCH, 250, 330, 60, 110) for x in xs]
    boxes = [bbox(mm, 10) for _, mm in gl]
    neck_y = BENCH - 330
    chains = [{"p": [], "q": [], "made": 0.0, "max": BENCH, "done": False} for _ in xs]
    R = 24
    gap = 15
    start = 1.4
    for i, (_, conc, ki) in enumerate(setups):
        ctx.ev("roar", 3.5 + conc * 3, 0.6 + 0.2 * conc, t=start + 0.1)
        ctx.ev("fizz", 6.0, 1.0, t=start)
    ctx.ev("pop", t=start)
    ctx.ev("reveal", t=11.0)
    max_h = [0, 0, 0]
    while True:
        t = ctx.t
        dt = 1 / FPS
        img = bg.copy()
        for i, ((ov, mm), box) in enumerate(zip(gl, boxes)):
            y0, y1, x0, x1 = box
            sub = mm[y0:y1, x0:x1].copy()
            lvl = y0 + int((y1 - y0) * 0.55)
            sub[: lvl - y0] = 0
            img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - sub[..., None] * 0.7) + cols[i] * 0.55 * sub[..., None] * 0.7
            over_box(img, ov, box)
        pim = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
        dr = ImageDraw.Draw(pim)
        for i, ch in enumerate(chains):
            _, conc, ki = setups[i]
            te = t - start
            # foam is extruded from the neck: the newest node is driven up at the exit speed (pinned), and the
            # column above it is pushed up, bends under its own weight and topples
            vout = 0.0
            if te > 0:
                tau = 1.4 * conc + 0.2  # more peroxide = it keeps going for longer
                vout = 760 * conc ** 0.5 * (ki / 4) ** 0.65 * math.exp(-te / tau)  # more catalyst = faster, taller
                if not ch["p"]:
                    ch["p"].append([xs[i], neck_y + 10])
                    ch["q"].append([xs[i], neck_y + 10])
            P = np.array(ch["p"], float) if ch["p"] else np.zeros((0, 2))
            Q = np.array(ch["q"], float) if ch["q"] else np.zeros((0, 2))
            ch["len"] = ch.get("len", 0.0) + vout * dt  # foam made so far (px of extruded foam)
            if len(P):
                V = (P - Q) * 0.95
                sp_ = np.linalg.norm(V, axis=1)[:, None]
                V = np.where(sp_ > 30, V * 30 / (sp_ + 1e-6), V)  # foam is heavy and soft: no whipping
                Q = P.copy()
                P = P + V + np.array([0, 700]) * dt * dt
                if vout > 25:  # drive the nozzle node; spawn a new one at the neck once it has risen a node's length
                    P[-1] = [xs[i], Q[-1][1] - vout * dt]
                    if neck_y + 10 - P[-1][1] >= gap:
                        P = np.vstack([P, [xs[i] + random.uniform(-1.5, 1.5), neck_y + 10]])
                        Q = np.vstack([Q, [xs[i], neck_y + 10]])
                pin = vout > 25
                for _ in range(12):
                    n_ = len(P)
                    for step_, L0, kk in ((1, gap, 0.5), (2, 2 * gap, 0.22), (3, 3 * gap, 0.1)):  # stretch + bending stiffness
                        if n_ > step_:
                            dlt = P[step_:] - P[:-step_]
                            dist = np.linalg.norm(dlt, axis=1)[:, None] + 1e-6
                            corr = (dist - L0) / dist * dlt * kk
                            P[:-step_] += corr
                            P[step_:] -= corr
                    if pin:
                        P[-1] = [xs[i], P[-1][1]]
                    P[:, 1] = np.minimum(P[:, 1], BENCH - R)
                    inside = (P[:, 1] > neck_y - 4) & (np.abs(P[:, 0] - xs[i]) < 120)
                    P[inside, 1] = np.minimum(P[inside, 1], neck_y + 10)  # foam can't go back into the flask
                    P[:, 0] = np.clip(P[:, 0], 30, W - 30)
                    P[:, 1] = np.maximum(P[:, 1], 560)  # stays below the title
                ch["p"], ch["q"] = P.tolist(), Q.tolist()
                max_h[i] = ch["len"]
            for k, (x, y) in enumerate(P):
                stripe = (k // 5) % 2
                c = cols[i] if stripe else hexf("#F4F4F8")
                rr = R + 3 * math.sin(k * 0.7)
                dr.ellipse((x - rr, y - rr, x + rr, y + rr), fill=tuple(int(v * 0.7) for v in c))
                dr.ellipse((x - rr + 3, y - rr + 2, x + rr - 5, y + rr - 6), fill=tuple(int(v) for v in c))
                dr.ellipse((x - rr * 0.5, y - rr * 0.6, x - rr * 0.1, y - rr * 0.25), fill=(255, 255, 255))
        img = np.asarray(pim).astype(np.float32)
        ex = []
        for i, x in enumerate(xs):
            ex.append((setups[i][0], x, BENCH + 60, 38, (230, 235, 245), 1, 1))
            hm = max_h[i] / 300
            ex.append((f"{hm:.1f} m of foam", x, BENCH + 115, 40, tuple(int(v) for v in cols[i]), 1, 1))
        ex.append(("H2O2 % + KI CATALYST", W / 2, BENCH + 170, 32, (170, 180, 200), 1, 1))
        if t > 11:
            win = int(np.argmax(max_h))
            ex.append((f"WINNER: {setups[win][0]}", W / 2, 500, 62, (255, 209, 102), min(1, (t - 11) * 3), max(0.01, ease_out_back((t - 11) / 0.4))))
        elif t < start:
            ex.append(("WHICH MAKES THE MOST FOAM?", W / 2, 500, 56, (255, 255, 255), 1, 1))
        yield titles(img, spec, int(t * FPS), ex)


# ====================================================================== 5. Hot ice
def hot_ice(ctx):
    spec = ctx.spec
    bg = background(spec["accent"])
    cx = 540
    ov, m = beaker(cx, BENCH, 560, 600)
    box = bbox(m, 10)
    y0, y1, x0, x1 = box
    surf = y0 + 90
    cs = 4
    gh, gw = (y1 - surf) // cs, (x1 - x0) // cs
    rng = np.random.default_rng(5)
    # orientation field for needle-like growth
    th = np.repeat(np.repeat(rng.random((gh // 8 + 1, gw // 8 + 1)) * 6.28, 8, 0), 8, 1)[:gh, :gw]
    T = np.full((gh, gw), np.inf)
    inside = m[surf:surf + gh * cs:cs, x0:x0 + gw * cs:cs] > 0.5
    sy, sx = 0, gw // 2
    T[sy, sx] = 0
    hq = [(0.0, sy, sx)]
    dirs = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
    while hq:
        tcur, y, x = heapq.heappop(hq)
        if tcur > T[y, x]:
            continue
        for dy, dx in dirs:
            ny, nx = y + dy, x + dx
            if 0 <= ny < gh and 0 <= nx < gw and inside[ny, nx]:
                ang = math.atan2(dy, dx)
                w = math.hypot(dy, dx) * (1 + 9.0 * abs(math.sin(ang - th[ny, nx]))) * (0.5 + rng.exponential(0.5))
                nt = tcur + w
                if nt < T[ny, nx]:
                    T[ny, nx] = nt
                    heapq.heappush(hq, (nt, ny, nx))
    finite = np.isfinite(T)
    T = T / T[finite].max() * 4.2
    streak = 0.5 + 0.5 * np.sin((np.cos(th) * np.arange(gw)[None, :] + np.sin(th) * np.arange(gh)[:, None]) * 1.1)
    t_touch = 2.0
    ctx.ev("drip", 1200, t=t_touch)
    ctx.ev("crackle", 4.4, t=t_touch)
    ctx.ev("reveal", t=t_touch + 4.6)
    liquid = hexf("#CFE6F2")
    ice = hexf("#F4FAFF")
    while True:
        t = ctx.t
        img = bg.copy()
        tg = t - t_touch
        crys = (T <= tg) & finite
        frac = crys.sum() / max(1, finite.sum())
        sub = m[y0:y1, x0:x1].copy()
        sub[: surf - y0] = 0
        reg = img[y0:y1, x0:x1]
        liq = reg * 0.6 + liquid * 0.25
        cg = np.zeros((gh, gw, 3), np.float32)
        cg[crys] = (ice * (0.72 + 0.28 * streak[crys][:, None]))
        cmask = crys.astype(np.float32)
        front = (T > tg) & (T <= tg + 0.25) & finite
        cg[front] = 255
        cmask[front] = 1
        cu = upsample(cg, (gw * cs, gh * cs), Image.BILINEAR)
        mu = upsample(cmask * 255, (gw * cs, gh * cs), Image.BILINEAR)[..., None] / 255 if cmask.ndim == 2 else None
        mu = np.asarray(Image.fromarray((cmask * 255).astype(np.uint8)).resize((gw * cs, gh * cs), Image.BILINEAR)).astype(np.float32)[..., None] / 255
        block = liq.copy()
        yy0 = surf - y0
        block[yy0:yy0 + gh * cs, :gw * cs] = liq[yy0:yy0 + gh * cs, :gw * cs] * (1 - mu * 0.95) + cu * mu * 0.95
        img[y0:y1, x0:x1] = reg * (1 - sub[..., None]) + block * sub[..., None]
        img[surf:surf + 3, x0 + 14:x1 - 14] += 50
        # seed crystal on a rod
        rod_y = surf - 220 + 230 * ease(min(1, t / t_touch))
        img[int(max(0, rod_y - 400)):int(rod_y), cx - 4:cx + 4] = hexf("#9AA4B2")
        img[int(rod_y) - 10:int(rod_y) + 6, cx - 10:cx + 10] = 250
        over_box(img, ov, box)
        img = bloom(img, 215, 0.4)
        temp = 21.0 + 33.0 * frac
        ex = [(f"{temp:4.1f} °C", W - 190, 560, 64, (255, 140, 90) if frac > 0.2 else (200, 220, 240), 1, 1)]
        if t > t_touch + 4.6:
            ex.append(("...AND IT GETS HOT", W / 2, 680, 60, (255, 209, 102), min(1, (t - t_touch - 4.6) * 3), 1))
        yield titles(img, spec, int(t * FPS), ex)


# ====================================================================== 6. Snowflake (Reiter model on a hex grid)
def snowflake(ctx):
    spec = ctx.spec
    bg = background(spec["accent"])
    N = 301
    alpha, beta, gamma = 1.0, 0.4, 0.0015
    s = np.full((N, N), beta)
    c = N // 2
    s[c, c] = 1.0
    age = np.full((N, N), -1.0)
    age[c, c] = 0

    def nsum(x):
        return np.roll(x, 1, 0) + np.roll(x, -1, 0) + np.roll(x, 1, 1) + np.roll(x, -1, 1) + np.roll(np.roll(x, 1, 0), -1, 1) + np.roll(np.roll(x, -1, 0), 1, 1)

    # display map: 450x450 pixels -> axial cell
    D = 450
    yy, xx = np.mgrid[0:D, 0:D].astype(np.float32)
    sc = 0.62
    px, py = (xx - D / 2) * sc, (yy - D / 2) * sc
    j = py / (math.sqrt(3) / 2)
    i = px - j / 2
    I = np.clip(np.round(i).astype(int) + c, 0, N - 1)
    J = np.clip(np.round(j).astype(int) + c, 0, N - 1)
    ice, glow = hexf("#E8F7FF"), hexf("#7FD4FF")
    ctx.ev("crackle", 18.0, t=0.5)
    ctx.ev("reveal", t=17.5)
    steps_done = 0
    while True:
        t = ctx.t
        steps = 6
        if t < 18:
            for _ in range(steps):
                fr = s >= 1
                rec = fr | (nsum(fr.astype(np.float32)) > 0)
                u = np.where(rec, 0, s)
                v = np.where(rec, s + gamma, 0)
                s = u + alpha / 12 * (nsum(u) - 6 * u) + v
                steps_done += 1
                newly = (s >= 1) & (age < 0)
                age[newly] = steps_done
        frozen = (s >= 1)[I, J]
        mass = np.clip(s[I, J], 0, 2)
        edge = frozen & ~(np.roll(frozen, 1, 0) & np.roll(frozen, -1, 0) & np.roll(frozen, 1, 1) & np.roll(frozen, -1, 1))
        rgb = np.zeros((D, D, 3), np.float32)
        ag = age[I, J]
        rel = np.clip(ag / max(1, steps_done), 0, 1)
        ridge = ((ag % 140) < 9).astype(np.float32)
        rgb[frozen] = ice * (0.45 + 0.5 * rel[frozen][:, None]) * (1 - 0.25 * ridge[frozen][:, None])
        rgb[edge] = 255
        near = (~frozen) & (mass > beta + 0.05)
        rgb[near] = glow * np.clip((mass[near] - beta) * 2, 0, 0.5)[:, None]
        up = upsample(rgb, (900, 900))
        img = bg.copy()
        y0 = 920 - 450
        img[y0:y0 + 900, 90:990] = np.maximum(img[y0:y0 + 900, 90:990], up)
        img = bloom(img, 160, 0.9, 7)
        ex = [(f"-15 °C   ·   STEP {steps_done:,}", W / 2, 1460 - 70, 38, (190, 215, 240), 1, 1)]
        if t > 17.5:
            ex.append(("NO TWO ARE THE SAME", W / 2, 560, 60, (255, 255, 255), min(1, (t - 17.5) * 3), 1))
        yield titles(img, spec, int(t * FPS), ex)


# ====================================================================== 7. Chemical garden race
GARDEN = [("COPPER", "#2F80ED", 1.0), ("COBALT", "#7C4DFF", 1.25), ("IRON", "#D2691E", 0.85), ("NICKEL", "#43C463", 1.12), ("MANGANESE", "#F48FB1", 0.95)]


def garden(ctx):
    spec = ctx.spec
    bg = background(spec["accent"])
    ov, m = beaker(540, BENCH, 860, 760, r=30)
    box = bbox(m, 10)
    y0, y1, x0, x1 = box
    surf = y0 + 60
    rng = random.Random(4)
    xs = [x0 + 90 + k * (x1 - x0 - 180) / 4 for k in range(5)]
    tubes = []
    for k, (name, col, sp) in enumerate(GARDEN):
        tubes.append({"paths": [[(xs[k], y1 - 20)]], "tips": [[xs[k], y1 - 20, -math.pi / 2, 1.0]], "col": hexf(col), "sp": sp, "h": 0})
    drop_t = [0.6 + 0.25 * k for k in range(5)]
    for k in range(5):
        ctx.ev("drip", 700 + 90 * k, t=drop_t[k] + 0.35)
    ctx.ev("bubbles", 18.0, 0.6, t=1.5)
    ctx.ev("reveal", t=17.0)
    sil = hexf("#9FC6D9")
    while True:
        t = ctx.t
        dt = 1 / FPS
        img = bg.copy()
        sub = m[y0:y1, x0:x1].copy()
        sub[: surf - y0] = 0
        img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - sub[..., None] * 0.35) + sil * 0.35 * sub[..., None] * 0.35
        img[surf:surf + 3, x0 + 14:x1 - 14] += 40
        pim = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(pim)
        for k, tb in enumerate(tubes):
            if t < drop_t[k]:
                yy = y0 - 120 + (y1 - 20 - (y0 - 120)) * min(1, (t - drop_t[k] + 0.4) / 0.4) if t > drop_t[k] - 0.4 else None
                if yy is not None:
                    d.ellipse((xs[k] - 12, yy - 10, xs[k] + 12, yy + 10), fill=tuple(int(v) for v in tb["col"]))
                continue
            if t < 16.5:
                newtips = []
                for tip in tb["tips"]:
                    x, y, a, w = tip
                    v = 30 * tb["sp"] * (0.7 + 0.6 * rng.random())
                    a += rng.uniform(-0.25, 0.25) + (-math.pi / 2 - a) * 0.08
                    x += math.cos(a) * v * dt
                    y += math.sin(a) * v * dt
                    if y < surf + 12:
                        y = surf + 12
                    tip[:] = [x, y, a, w]
                    tb["h"] = max(tb["h"], (y1 - 20) - y)
                    if rng.random() < 0.006 and len(tb["tips"]) + len(newtips) < 4:
                        newtips.append([x, y, a + rng.choice([-0.7, 0.7]), w * 0.7])
                for i2, tip in enumerate(tb["tips"]):
                    if i2 < len(tb["paths"]):
                        tb["paths"][i2].append((tip[0], tip[1]))
                for ntp in newtips:
                    tb["tips"].append(ntp)
                    tb["paths"].append([(ntp[0], ntp[1])])
            for pi, path in enumerate(tb["paths"]):
                wdt = 16 if pi == 0 else 10
                if len(path) > 1:
                    c = tb["col"]
                    d.line(path, fill=tuple(int(v * 0.55) for v in c), width=wdt + 6, joint="curve")
                    d.line(path, fill=tuple(int(v) for v in c), width=wdt, joint="curve")
                    d.line([(px - wdt * 0.2, py) for px, py in path], fill=tuple(int(min(255, v * 0.6 + 110)) for v in c), width=max(2, wdt // 4), joint="curve")
            d.ellipse((xs[k] - 16, y1 - 34, xs[k] + 16, y1 - 8), fill=tuple(int(v * 0.8) for v in tb["col"]))
        img = np.asarray(pim).astype(np.float32)
        over_box(img, ov, box)
        img = bloom(img, 200, 0.4)
        ex = []
        for k, (name, col, _) in enumerate(GARDEN):
            ex.append((name, xs[k], BENCH + 50, 30, tuple(int(v) for v in hexf(col)), 1, 1))
            ex.append((f"{tubes[k]['h'] / 50:.1f} cm", xs[k], BENCH + 95, 32, (220, 230, 245), 1, 1))
        if t > 17:
            win = max(range(5), key=lambda k: tubes[k]["h"])
            ex.append((f"{GARDEN[win][0]} WINS", W / 2, 500, 70, tuple(int(v) for v in hexf(GARDEN[win][1])), 1, max(0.01, ease_out_back((t - 17) / 0.4))))
        else:
            ex.append(("WHICH GROWS TALLEST?", W / 2, 500, 60, (255, 255, 255), 1, 1))
        yield titles(img, spec, int(t * FPS), ex)


# ====================================================================== 8. pH rainbow
PH = ["#E2231A", "#EE3C24", "#F37021", "#F7A11A", "#FFD200", "#C9DA2A", "#68B744", "#2CA36B", "#00A2A9", "#0A6FB7", "#3A4FA0", "#5B3E96", "#6A2C91", "#4B1F6F"]


def ph_rainbow(ctx):
    spec = ctx.spec
    bg = background(spec["accent"])
    tubes = []
    for k in range(14):
        row, col = divmod(k, 7)
        x = 120 + col * 140
        bottom = 960 if row == 0 else BENCH - 20
        ov, m = tube(x, bottom, 92, 340)
        tubes.append((x, bottom, ov, m, bbox(m, 8)))
    # rack bars
    rng = np.random.default_rng(3)
    parts = [None] * 14
    drop = [1.0 + 0.7 * k for k in range(14)]
    for k in range(14):
        ctx.ev("drip", 1500 - 50 * k, t=drop[k])
    ctx.ev("reveal", t=drop[-1] + 1.6)
    clear = hexf("#D8E6EE")
    while True:
        t = ctx.t
        dt = 1 / FPS
        img = bg.copy()
        for row_y in (960 - 120, BENCH - 140):
            img[row_y:row_y + 16, 40:1040] = hexf("#5A6474")
            img[row_y:row_y + 3, 40:1040] = hexf("#8A96A8")
        for k, (x, bottom, ov, m, box) in enumerate(tubes):
            y0, y1, x0, x1 = box
            sub = m[y0:y1, x0:x1].copy()
            surf = y0 + 70
            sub[: surf - y0] = 0
            gh, gw = (y1 - surf), (x1 - x0)
            dens = np.zeros((gh // 4 + 1, gw // 4 + 1), np.float32)
            if t >= drop[k]:
                if parts[k] is None:
                    n = 700
                    parts[k] = [np.stack([rng.normal(gw / 2, 6, n), rng.uniform(0, 8, n)], 1), np.stack([rng.normal(0, 20, n), rng.uniform(40, 140, n)], 1)]
                P, V = parts[k]
                V[:, 0] += (np.sin(P[:, 1] * 0.05 + t * 2 + k) * 40 - V[:, 0] * 0.6) * dt + rng.normal(0, 30, len(P)) * dt
                V[:, 1] += (-V[:, 1] * 0.25) * dt + rng.normal(0, 25, len(P)) * dt
                P += V * dt
                P[:, 0] = np.clip(P[:, 0], 6, gw - 6)
                P[:, 1] = np.clip(P[:, 1], 0, gh - 6)
                np.add.at(dens, (np.clip((P[:, 1] / 4).astype(int), 0, dens.shape[0] - 1), np.clip((P[:, 0] / 4).astype(int), 0, dens.shape[1] - 1)), 1)
                dens = blur(dens, 3)
                age = t - drop[k]
                dens = dens * 0.9 + min(1.0, age / 3.0) * 1.2  # fully mixed after ~3 s
            a = np.clip(dens * 0.9, 0, 1)
            au = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((gw, gh), Image.BILINEAR)).astype(np.float32)[..., None] / 255
            reg = img[surf:y1, x0:x1]
            liquid = reg * 0.5 + clear * 0.3
            colored = hexf(PH[k]) * (0.85 + 0.15 * np.linspace(1, 0.7, gh)[:, None, None])
            blk = liquid * (1 - au) + colored * au
            s2 = sub[surf - y0:, :, None]
            img[surf:y1, x0:x1] = reg * (1 - s2) + blk * s2
            img[surf:surf + 2, x0 + 8:x1 - 8] += 50
            over_box(img, ov, box)
            # pipette drop
            if drop[k] - 0.4 < t < drop[k]:
                yy = int(surf - 160 + 160 * (t - drop[k] + 0.4) / 0.4)
                img[yy - 8:yy + 8, x - 6:x + 6] = hexf("#3FA34D") * 0.8 + 50
        img = bloom(img, 200, 0.35)
        ex = []
        for k, (x, bottom, *_r) in enumerate(tubes):
            ex.append((str(k + 1), x, bottom - 372 if k < 7 else bottom + 52, 40, (230, 235, 245), 1, 1))
        if t > drop[-1] + 1.6:
            ex.append(("7 = NEUTRAL", W / 2, BENCH + 130, 66, (104, 183, 68), 1, max(0.01, ease_out_back((t - drop[-1] - 1.6) / 0.4))))
        yield titles(img, spec, int(t * FPS), ex)


# ====================================================================== 9. Turing patterns (Gray-Scott)
def turing(ctx):
    spec = ctx.spec
    bg = background(spec["accent"])
    cx, cy, r = 540, 900, 440
    ov, m = dish(cx, cy, r)
    box = bbox(m, 30)
    n = 256
    u = np.ones((n, n), np.float32)
    v = np.zeros((n, n), np.float32)
    rng = np.random.default_rng(2)
    for _ in range(70):
        y, x = rng.integers(10, n - 10, 2)
        v[y - 4:y + 4, x - 4:x + 4] = 0.5
        u[y - 4:y + 4, x - 4:x + 4] = 0.25
    stops = [(0.0, 0.0367, 0.0649, "SPOTS THAT SPLIT"), (9.0, 0.029, 0.057, "MAZES"), (18.0, 0.039, 0.058, "WORMS")]
    pal = [hexf("#06101F"), hexf("#0E5E6F"), hexf("#3FD0C9"), hexf("#F6F7EB"), hexf("#FFB347")]
    ctx.ev("bubbles", 27.0, 0.2, t=0)
    for st in stops[1:]:
        ctx.ev("whoosh", t=st[0])
        ctx.ev("ding", 79, t=st[0] + 0.1)
    ctx.ev("reveal", t=24.0)
    while True:
        t = ctx.t
        k_ = 0
        for k_, st in enumerate(stops):
            if t >= st[0]:
                cur = k_
        F, K = stops[cur][1], stops[cur][2]
        for _ in range(24):
            uvv = u * v * v
            u += 0.16 * lap(u) - uvv + F * (1 - u)
            v += 0.08 * lap(v) + uvv - (F + K) * v
        x = np.clip(v * 3.2, 0, 1)
        idx = x * (len(pal) - 1)
        lo = np.floor(idx).astype(int)
        hi = np.minimum(lo + 1, len(pal) - 1)
        fr = (idx - lo)[..., None]
        P = np.array(pal)
        rgb = P[lo] * (1 - fr) + P[hi] * fr
        img = bg.copy()
        disc_field(rgb, cx, cy, r - 16, img, m)
        over_box(img, ov, box)
        img = bloom(img, 200, 0.45)
        ex = [(stops[cur][3], W / 2, 1420 - 60, 52, (255, 209, 102), 1, 1)]
        yield titles(img, spec, int(t * FPS), ex)


# ====================================================================== 10. Ferrofluid
def ferrofluid(ctx):
    spec = ctx.spec
    bg = background(spec["accent"])
    cx, cy, r = 540, 900, 440
    ov, m = dish(cx, cy, r)
    box = bbox(m, 30)
    n = 320
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    # hexagonal lattice of spike sites
    sp = 15.0
    sites = []
    for row in range(-2, int(n / (sp * 0.866)) + 3):
        for col in range(-2, int(n / sp) + 3):
            sites.append((col * sp + (row % 2) * sp / 2, row * sp * 0.866))
    sites = np.array(sites, np.float32)
    dmask = ((xx - n / 2) ** 2 + (yy - n / 2) ** 2) < (n / 2 - 4) ** 2
    L1 = np.array([-0.5, -0.6, 0.62]); L1 /= np.linalg.norm(L1)
    L2 = np.array([0.6, -0.3, 0.74]); L2 /= np.linalg.norm(L2)
    ctx.ev("hum", 20.0, 1.0, t=1.0)
    ctx.ev("crackle", 3.0, t=2.0)
    ctx.ev("reveal", t=6.0)
    while True:
        t = ctx.t
        # magnet: rises under the centre, then circles, then drifts off and back
        if t < 5:
            mx, my, B = n / 2, n / 2, ease(t / 4.5)
        elif t < 15:
            a = (t - 5) / 10 * 2 * math.pi
            mx, my, B = n / 2 + 55 * math.sin(a), n / 2 + 55 * math.cos(a) - 55 + 55, 1.0
        else:
            mx, my, B = n / 2, n / 2, 1.0 - 0.6 * ease((t - 15) / 3)
        dm = np.hypot(xx - mx, yy - my)
        field = B * np.exp(-(dm / 95) ** 2)
        h = 4 + 18 * field  # the puddle bulges towards the magnet
        # spikes where the field is above the critical value
        fs = B * np.exp(-((sites[:, 0] - mx) ** 2 + (sites[:, 1] - my) ** 2) / 95 ** 2)
        amp = np.clip(fs - 0.25, 0, None) * 42
        on = amp > 0.3
        for (sx, sy), A_ in zip(sites[on], amp[on]):
            x0, x1 = int(max(0, sx - 9)), int(min(n, sx + 10))
            y0, y1 = int(max(0, sy - 9)), int(min(n, sy + 10))
            if x1 <= x0 or y1 <= y0:
                continue
            rr = np.hypot(xx[y0:y1, x0:x1] - sx, yy[y0:y1, x0:x1] - sy)
            h[y0:y1, x0:x1] = np.maximum(h[y0:y1, x0:x1], h[y0:y1, x0:x1] * 0 + 4 + 18 * field[y0:y1, x0:x1] + A_ * np.clip(1 - rr / 8.5, 0, 1) ** 1.6)
        gy, gx = np.gradient(h)
        nz = np.ones_like(h)
        nrm = np.sqrt(gx * gx + gy * gy + nz)
        Nx, Ny, Nz = -gx / nrm, -gy / nrm, nz / nrm
        Vv = np.array([0, 0, 1.0])
        spec_ = 0
        for Lv, k in ((L1, 1.0), (L2, 0.7)):
            Hh = (Lv + Vv) / np.linalg.norm(Lv + Vv)
            ndh = np.clip(Nx * Hh[0] + Ny * Hh[1] + Nz * Hh[2], 0, 1)
            spec_ = spec_ + k * (ndh ** 60 + 0.18 * ndh ** 6)  # sharp glints + a broad glossy sheen
        fres = (1 - Nz) ** 2 * 0.6  # bright rims on spike flanks
        env = np.clip(0.5 - Ny * 0.6, 0, 1) * 0.25 + fres
        base = np.full((n, n, 3), 8, np.float32)
        rgb = base + 255 * (spec_[..., None] * np.array([1.0, 0.97, 0.92]) + env[..., None] * np.array([0.35, 0.45, 0.6]))
        rgb[~dmask] = 0
        img = bg.copy()
        disc_field(rgb, cx, cy, r - 16, img, m)
        over_box(img, ov, box)
        # the magnet glow under the dish
        img = bloom(img, 200, 0.4)
        ex = []
        if t > 6:
            ex.append(("IT'S NANO-IRON IN OIL", W / 2, 1420 - 60, 50, (255, 209, 102), min(1, (t - 6) * 2), 1))
        yield titles(img, spec, int(t * FPS), ex)


EXPS = {
    "c01-iodine-clock": (iodine_clock, 15.0, {"n": 1, "title": "WHICH ONE TURNS\nBLACK FIRST?", "fact": "Same chemicals. Different amounts.", "accent": "#5B7CFF"}),
    "c02-flame-test": (flame_test, 22.0, {"n": 2, "title": "GUESS THE METAL\nBY ITS FLAME", "fact": "Every metal burns its own colour", "accent": "#FFB300", "mood": "drive", "bpm": 104}),
    "c03-bz-spirals": (bz_spirals, 26.0, {"n": 3, "title": "THIS LIQUID DRAWS\nSPIRALS BY ITSELF", "fact": "The Belousov-Zhabotinsky reaction", "accent": "#E63946"}),
    "c04-toothpaste": (toothpaste, 15.0, {"n": 4, "title": "ELEPHANT TOOTHPASTE\nRACE", "fact": "Hydrogen peroxide + potassium iodide", "accent": "#FF5C8A", "mood": "drive", "bpm": 112}),
    "c05-hot-ice": (hot_ice, 12.0, {"n": 5, "title": "TOUCH IT.\nIT TURNS TO ICE.", "fact": "Supersaturated sodium acetate", "accent": "#9AD8FF"}),
    "c06-snowflake": (snowflake, 21.0, {"n": 6, "title": "A SNOWFLAKE, GROWN\nMOLECULE BY MOLECULE", "fact": "Reiter's model of ice growing from vapour", "accent": "#7FD4FF", "mode": "major"}),
    "c07-garden": (garden, 20.0, {"n": 7, "title": "METAL SALTS\nGROW A GARDEN", "fact": "Crystals dropped in sodium silicate", "accent": "#43C463"}),
    "c08-ph-rainbow": (ph_rainbow, 13.5, {"n": 8, "title": "pH 1 TO 14\nIN ONE RACK", "fact": "Universal indicator turns every pH a colour", "accent": "#FFD200", "mode": "major"}),
    "c09-turing": (turing, 27.0, {"n": 9, "title": "2 CHEMICALS.\nNO INSTRUCTIONS.", "fact": "Turing patterns: the maths behind leopard spots", "accent": "#3FD0C9"}),
    "c10-ferrofluid": (ferrofluid, 19.0, {"n": 10, "title": "THIS LIQUID\nFOLLOWS A MAGNET", "fact": "Ferrofluid makes spikes in a magnetic field", "accent": "#B0BEC5"}),
}


if __name__ == "__main__":
    ids = list(EXPS) if sys.argv[1:2] == ["all"] else [a for a in sys.argv[1:] if not a.startswith("--") and a in EXPS]
    for vid in ids:
        fn, total, sp = EXPS[vid]
        spec = {"id": vid, **sp}
        if "--stills" in sys.argv:
            ts = [float(x) for x in sys.argv[sys.argv.index("--stills") + 1].split(",")]
            stills(spec, fn, ts, HERE / "out" / f"sheet-{vid}.png")
        else:
            make(spec, fn, total)
