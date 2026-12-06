"""Collage animator: flat paper layers moved by a 2D camera, the Vox motion grammar in code.

Motion vocabulary (from the vox-explainer style guide): slow 2D push-in, layer parallax by depth, elements that slide
in from an edge and settle, pop/stamp/type/draw-on accents, one living element. Never 3D, never morphing.
A layer's x/y/scale/rot are in screen pixels around the image centre; a child (parent=...) is placed in the parent's
local pixels and inherits its transform. Times are global seconds.
"""
import math
import random

import numpy as np
from PIL import Image

W, H, FPS = 1920, 1080, 30


def set_size(w, h):
    """Frame size for this film (call before building layers): 1920x1080 landscape, 1080x1920 for reels."""
    global W, H
    W, H = w, h


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def ease_out_cubic(p):
    return 1 - (1 - p) ** 3


def ease_in_cubic(p):
    return p ** 3


def ease_in_out(p):
    return 3 * p * p - 2 * p * p * p


def ease_out_back(p, s=1.25):
    p -= 1
    return 1 + (s + 1) * p ** 3 + s * p ** 2


DIRS = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}
SFX_FOR = {"slide": "swish", "pop": "pop", "stamp": "stamp", "type": "type", "tape": "tape", "sweep": "marker",
           "wipe": "marker", "drop": "paper"}


class Layer:
    def __init__(self, img=None, x=None, y=None, scale=1.0, rot=0.0, depth=1.0, t0=0.0, enter="cut", dur_in=0.45,
                 t1=None, exit=None, dur_out=0.35, parent=None, boil=0.6, opacity=1.0, drift=(0, 0), frames=None,
                 n_frames=None, dist=None, sfx=True, ghost_img=None, name="", z=0):
        x = W / 2 if x is None else x
        y = H / 2 if y is None else y
        self.img, self.x, self.y, self.scale, self.rot, self.depth = img, x, y, scale, rot, depth
        self.t0, self.enter, self.dur_in, self.t1, self.exit, self.dur_out = t0, enter, dur_in, t1, exit, dur_out
        self.parent, self.boil, self.opacity, self.drift = parent, boil, opacity, drift
        self.frames, self.n_frames = frames, n_frames          # typewriter: frames(n) -> image, n_frames = len(text)
        self.dist, self.sfx, self.ghost_img, self.name, self.z = dist, sfx, ghost_img, name, z
        self.seed = random.randint(0, 10 ** 6)
        self.t_kill = None                  # hard cut (end of the beat)
        self._mask_cache = {}

    # -------------------------------------------------- state
    def kind(self, spec):
        return spec[0] if isinstance(spec, tuple) else spec

    def visible(self, t):
        if t < self.t0 or (self.t_kill is not None and t >= self.t_kill):
            return False
        if self.t1 is not None and self.exit not in ("ghost",) and t >= self.t1 + self.dur_out:
            return False
        if self.parent is not None and not self.parent.visible(t):
            return False
        return True

    def local(self, t):
        """(dx, dy, scale_mul, rot_add, opacity, reveal 0..1, image)"""
        dx = dy = 0.0
        sm, ra, op, rev = 1.0, 0.0, self.opacity, 1.0
        img = self.img
        p = clamp((t - self.t0) / max(self.dur_in, 1e-3))
        k = self.kind(self.enter)
        if k == "slide":
            d = DIRS[self.enter[1]]
            dist = self.dist or 1400
            e = ease_out_back(p, 0.9) if p < 1 else 1
            dx, dy = d[0] * dist * (1 - e), d[1] * dist * (1 - e)
        elif k == "pop":
            sm *= max(0.0, ease_out_back(p, 1.9)) if p < 1 else 1
            op *= clamp(p * 4)
        elif k == "stamp":
            sm *= 1 + 0.9 * (1 - ease_out_cubic(p))
            op *= clamp(p * 3)
            ra += 4 * (1 - p)
        elif k == "drop":
            sm *= 1 + 0.12 * (1 - ease_out_cubic(p))
            op *= clamp(p * 3)
        elif k == "fade":
            op *= ease_in_out(p)
        elif k in ("wipe", "sweep", "wipe_down"):
            rev = ease_in_out(p) if k != "sweep" else ease_out_cubic(p)
        elif k == "type":
            n = int(self.n_frames * p + 0.999 * (p >= 1))
            img = self.frames(n)
        if self.drift != (0, 0):
            dt = t - self.t0
            dx += self.drift[0] * dt
            dy += self.drift[1] * dt
        if self.t1 is not None and t >= self.t1:
            q = clamp((t - self.t1) / max(self.dur_out, 1e-3))
            ke = self.kind(self.exit)
            if ke == "slide":
                d = DIRS[self.exit[1]]
                dist = (self.exit[2] if len(self.exit) > 2 else 1500)
                dx += d[0] * dist * ease_in_cubic(q)
                dy += d[1] * dist * ease_in_cubic(q)
            elif ke == "fade":
                op *= 1 - q
            elif ke == "pop":
                sm *= 1 - ease_in_cubic(q)
            elif ke == "fly":                        # ("fly", x, y, scale): glide into a target (a logo into its badge)
                e = ease_in_out(q)
                dx += (self.exit[1] - self.x) * e
                dy += (self.exit[2] - self.y) * e
                sm *= 1 + (self.exit[3] / self.scale - 1) * e
            elif ke == "ghost":
                return dx, dy, sm, ra, op, rev, ("ghost", q)
        if self.boil:
            step = int(t * 10)                       # stop-motion "boil" at 10 fps
            r = random.Random(self.seed * 7919 + step)
            ra += (r.random() - 0.5) * 0.5 * self.boil
            dx += (r.random() - 0.5) * 1.6 * self.boil
            dy += (r.random() - 0.5) * 1.6 * self.boil
        return dx, dy, sm, ra, op, rev, img

    def matrix(self, t):
        """2x3 affine from image-centred coords to parent/screen coords, plus opacity, reveal and image."""
        dx, dy, sm, ra, op, rev, img = self.local(t)
        s = self.scale * sm
        a = math.radians(self.rot + ra)
        c, si = math.cos(a) * s, math.sin(a) * s
        M = np.array([[c, -si, self.x + dx], [si, c, self.y + dy], [0, 0, 1]])
        if self.parent is not None:
            PM, pop, _, _ = self.parent.matrix(t)
            M = PM @ M
            op *= pop
        return M, op, rev, img


class Camera:
    """Per-beat slow push: zoom z0 -> z1 around a focus point; layers scale by 1 + (zoom-1) * depth (parallax)."""

    def __init__(self, keys):
        self.keys = keys           # list of (t_start, t_end, z0, z1, fx, fy)

    def at(self, t):
        for (a, b, z0, z1, fx, fy) in self.keys:
            if a <= t < b:
                p = ease_in_out(clamp((t - a) / max(b - a, 1e-3)))
                return z0 + (z1 - z0) * p, fx, fy
        return 1.0, W / 2, H / 2

    def matrix(self, t, depth):
        z, fx, fy = self.at(t)
        ze = 1 + (z - 1) * depth
        return np.array([[ze, 0, fx * (1 - ze)], [0, ze, fy * (1 - ze)], [0, 0, 1]])


def _reveal(layer, img, rev):
    k = layer.kind(layer.enter)
    if rev >= 1 or k not in ("wipe", "sweep", "wipe_down"):
        return img
    key = (id(img), round(rev, 3))
    if key in layer._mask_cache:
        return layer._mask_cache[key]
    w, h = img.size
    if k == "wipe":
        x = np.arange(w, dtype=np.float32)
        m = np.clip((rev * (w + 12) - x) / 12, 0, 1)[None, :].repeat(h, 0)
    elif k == "wipe_down":
        y = np.arange(h, dtype=np.float32)
        m = np.clip((rev * (h + 12) - y) / 12, 0, 1)[:, None].repeat(w, 1)
    else:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        ang = (np.arctan2(yy - h / 2, xx - w / 2) + np.pi / 2) % (2 * np.pi) / (2 * np.pi)
        m = (ang <= rev).astype(np.float32)
    a = np.asarray(img).copy()
    a[..., 3] = (a[..., 3] * m).astype(np.uint8)
    out = Image.fromarray(a, "RGBA")
    if len(layer._mask_cache) > 400:
        layer._mask_cache.clear()
    layer._mask_cache[key] = out
    return out


def draw_layer(frame, layer, t, cam):
    M, op, rev, img = layer.matrix(t)
    if isinstance(img, tuple):                      # ghost exit: crossfade to the empty silhouette
        q = img[1]
        base = layer.img
        g = layer.ghost_img
        img = Image.blend(base, g, ease_in_out(q)) if q < 1 else g
    if img is None or op <= 0.003:
        return
    img = _reveal(layer, img, rev)
    root = layer
    while root.parent is not None:
        root = root.parent
    M = cam.matrix(t, root.depth) @ M
    w, h = img.size
    corners = np.array([[-w / 2, -h / 2, 1], [w / 2, -h / 2, 1], [w / 2, h / 2, 1], [-w / 2, h / 2, 1]]).T
    sc = M @ corners
    x0, y0 = int(math.floor(sc[0].min())) - 1, int(math.floor(sc[1].min())) - 1
    x1, y1 = int(math.ceil(sc[0].max())) + 1, int(math.ceil(sc[1].max())) + 1
    cx0, cy0, cx1, cy1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
    if cx1 <= cx0 or cy1 <= cy0:
        return
    Mi = np.linalg.inv(M)
    # output pixel (X, Y) in region -> screen (X + cx0, Y + cy0) -> image coords centred -> + (w/2, h/2)
    a, b, c = Mi[0]
    d, e, f = Mi[1]
    data = (a, b, a * cx0 + b * cy0 + c + w / 2, d, e, d * cx0 + e * cy0 + f + h / 2)
    region = img.transform((cx1 - cx0, cy1 - cy0), Image.AFFINE, data, resample=Image.BICUBIC)
    if op < 0.999:
        arr = np.asarray(region).copy()
        arr[..., 3] = (arr[..., 3] * op).astype(np.uint8)
        region = Image.fromarray(arr, "RGBA")
    frame.alpha_composite(region, (cx0, cy0))


class Film:
    def __init__(self):
        self.layers = []
        self.backgrounds = []          # (t0, t1, image)
        self.captions = []             # (t0, t1, image)
        self.sfx = []                  # (t, kind)
        self.vo = []                   # (t, path)
        self.music = {}                # cue name -> time
        self.cam = Camera([])
        self.duration = 0.0
        self.grain = None

    def end_beat(self, t_end):
        """every layer added since the last call disappears at t_end (hard cut to the next beat)"""
        for layer in self.layers[getattr(self, "_mark", 0):]:
            layer.t_kill = t_end if layer.t_kill is None else min(layer.t_kill, t_end)
        self._mark = len(self.layers)

    def add(self, layer):
        self.layers.append(layer)
        if layer.sfx:
            k = layer.kind(layer.enter)
            kind = layer.sfx if isinstance(layer.sfx, str) else SFX_FOR.get(k)
            if kind in ("type", "tick"):
                n = layer.n_frames or 1
                for i in range(n):
                    ch_t = layer.t0 + layer.dur_in * i / n
                    self.sfx.append((ch_t, "key" if kind == "type" else "tick"))
            elif kind:
                self.sfx.append((layer.t0 + (0.0 if k != "stamp" else layer.dur_in * 0.8), kind))
            if layer.exit and layer.kind(layer.exit) == "slide":
                self.sfx.append((layer.t1, "swish_out"))
        return layer

    def frame(self, t):
        bg = None
        for (a, b, img) in self.backgrounds:
            if a <= t < b:
                bg = img
        frame = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        if bg is not None:
            M = self.cam.matrix(t, 0.45)
            Mi = np.linalg.inv(M)
            frame = bg.transform((W, H), Image.AFFINE, (Mi[0, 0], Mi[0, 1], Mi[0, 2], Mi[1, 0], Mi[1, 1], Mi[1, 2]),
                                 resample=Image.BILINEAR).convert("RGBA")
        for layer in sorted([l for l in self.layers if l.visible(t)], key=lambda l: (l.z, self.layers.index(l))):
            draw_layer(frame, layer, t, self.cam)
        for (a, b, img, pos) in self.captions:
            if a <= t < b:
                frame.alpha_composite(img, pos)
        if self.grain:
            frame.alpha_composite(self.grain[int(t * FPS / 2) % len(self.grain)])
        return frame.convert("RGB")
