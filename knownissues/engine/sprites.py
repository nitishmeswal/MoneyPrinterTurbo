"""Character sprites for KNOWN ISSUES.

A painted model sheet (several poses of one character on white) is cut into separate figures. For each figure the eyes
are found automatically and a mouth position is estimated, so the renderer can draw talking mouths and blinks on top of
the painted art. Corrections live in assets/sprites.json.

  python knownissues/engine/sprites.py cut  <name> [sheet.png]   cut a sheet into raw figures
  python knownissues/engine/sprites.py debug <name ...>           contact sheet with detected eyes and mouths
"""

from __future__ import annotations

import hashlib
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.environ.get("KI_RAW", r"D:\knownissues-raw")
SPR = os.path.join(RAW, "sprites")
os.makedirs(SPR, exist_ok=True)
META = os.path.join(ROOT, "assets", "sprites.json")
FONT = os.path.join(ROOT, "assets", "fonts", "Baloo2.ttf")


KEEP_WHITE = {"brie", "tbenny", "fan", "patient", "pell", "tourist", "goose", "gaz"}


ARM_GAPS = {("deb", "neutral"), ("deb", "grump"), ("benny", "neutral")}


def meta():
    if os.path.exists(META):
        with open(META, encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_meta(m):
    with open(META, "w", encoding="utf-8") as f:
        json.dump(m, f, indent=1, sort_keys=True)


# ------------------------------------------------------------------ cutting
def _components(mask, min_area):
    """Connected blobs of a boolean array, largest first: list of (area, x0, y0, x1, y1, blob_mask)."""
    h, w = mask.shape
    lab = _label(mask)
    out = []
    if lab.max() == 0:
        return out
    areas = np.bincount(lab.ravel())
    for k in np.where(areas >= max(1, min_area))[0]:
        if k == 0:
            continue
        blob = lab == k
        by, bx = np.where(blob)
        out.append((int(areas[k]), int(bx.min()), int(by.min()), int(bx.max()) + 1, int(by.max()) + 1, blob))
    return sorted(out, key=lambda c: -c[0])


def _label(mask):
    """4-connected labelling by run-length union-find (no scipy here). 0 = background."""
    h, w = mask.shape
    lab = np.zeros((h, w), np.int32)
    parent = [0]

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    prev = []
    for y in range(h):
        row = mask[y]
        d = np.diff(np.concatenate(([0], row.astype(np.int8), [0])))
        starts, ends = np.where(d == 1)[0], np.where(d == -1)[0]
        cur = []
        j = 0
        for s, e in zip(starts.tolist(), ends.tolist()):
            k = 0
            while j < len(prev) and prev[j][1] <= s:
                j += 1
            jj = j
            while jj < len(prev) and prev[jj][0] < e:
                r = find(prev[jj][2])
                if k == 0:
                    k = r
                elif r != k:
                    parent[r] = k
                jj += 1
            if k == 0:
                k = len(parent)
                parent.append(k)
            cur.append((s, e, k))
            lab[y, s:e] = k
        prev = cur
    roots = np.array([find(i) for i in range(len(parent))], np.int32)
    _, dense = np.unique(roots, return_inverse=True)
    return dense.astype(np.int32)[lab]


def cutout(im, tol=34):
    """White background -> transparent: near-white joined to the border. Enclosed whites (eyes, shirts) survive."""
    rgb = im.convert("RGB")
    a0 = np.array(rgb)
    white = a0.min(axis=2) > 255 - tol
    pad = np.pad(white, 1, constant_values=True)
    lab = _label(pad)
    bgm = (lab == lab[0, 0])[1:-1, 1:-1]
    alpha = Image.fromarray(((~bgm) * 255).astype(np.uint8))
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7))
    out = rgb.convert("RGBA")
    out.putalpha(alpha)
    return out


def cut_sheet(path, name, expect=4):
    im = cutout(Image.open(path))
    a = np.array(im)[:, :, 3] > 40
    small = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))   # join antennae, mugs, shadows
    comps = _components(np.array(small) > 0, min_area=a.size * 0.012)
    comps = sorted(comps[:expect + 2], key=lambda c: c[1])
    figs = []
    for i, (_, x0, y0, x1, y1, blob) in enumerate(comps):
        fig = np.array(im).copy()
        fig[:, :, 3] = np.where(blob, fig[:, :, 3], 0)
        f = Image.fromarray(fig).crop((max(0, x0 - 4), max(0, y0 - 4), x1 + 4, y1 + 4))
        p = os.path.join(SPR, f"{name}__raw{i}.png")
        f.save(p)
        figs.append(p)
    return figs


# ------------------------------------------------------------------ features
def find_eyes(im):
    """Round white blobs in the top half of the figure: [(cx, cy, rx, ry)] in pixels, at most two."""
    a = np.array(im)
    h, w = a.shape[:2]
    white = (a[:, :, :3].min(axis=2) > 205) & (a[:, :, 3] > 200)
    tall = h > w * 1.9
    head = 0.25 if tall else 0.5
    white[int(h * head):] = False
    cands = []
    for area, x0, y0, x1, y1, _ in _components(white, min_area=(h * 0.011) ** 2)[:16]:
        bw, bh = x1 - x0, y1 - y0
        if bh > h * 0.2 or bw > w * 0.6 or not 0.3 < bw / bh < 3.0:
            continue
        if area / (np.pi / 4 * bw * bh) < 0.45:
            continue
        cands.append((area, (x0 + x1) / 2, (y0 + y1) / 2, bw / 2, bh / 2))
    if not cands:
        return []
    best_pair, best_score = None, 0
    for i, c1 in enumerate(cands):
        for c2 in cands[i + 1:]:
            dx, dy = abs(c1[1] - c2[1]), abs(c1[2] - c2[2])
            r = max(c1[3], c2[3])
            if dy < max(c1[4], c2[4]) * 1.1 and r * 0.9 < dx < r * 4.5 and 0.3 < c1[0] / c2[0] < 3.3:
                sc = c1[0] + c2[0]
                if sc > best_score:
                    best_pair, best_score = [c1, c2], sc
    if not best_pair and tall:
        return []
    eyes = best_pair or [cands[0]]
    return [(e[1], e[2], e[3], e[4]) for e in sorted(eyes, key=lambda e: e[1])]


def auto_features(im):
    eyes = find_eyes(im)
    if not eyes:
        return dict(eyes=[], mouth=None)
    cx = sum(e[0] for e in eyes) / len(eyes)
    cy = sum(e[1] for e in eyes) / len(eyes)
    ry = sum(e[3] for e in eyes) / len(eyes)
    rx = sum(e[2] for e in eyes) / len(eyes)
    span = (eyes[-1][0] - eyes[0][0]) if len(eyes) == 2 else rx * 2
    mw = max(span * 0.8, rx * 1.6)
    return dict(eyes=[[round(v, 1) for v in e] for e in eyes],
                mouth=[round(cx, 1), round(cy + ry * 2.5, 1), round(mw, 1), round(mw * 0.42, 1)])


def _skin(a, cx, cy, w):
    x0, x1 = int(max(0, cx - w)), int(min(a.shape[1], cx + w))
    y0, y1 = int(max(0, cy - w * 0.9)), int(min(a.shape[0], cy + w * 0.9))
    reg = a[y0:y1, x0:x1].reshape(-1, 4).astype(int)
    lum = reg[:, :3].sum(axis=1)
    ok = (reg[:, 3] > 200) & (lum > 190) & (lum < 700)
    if ok.sum() < 20:
        return (225, 180, 150)
    px = reg[ok][:, :3]
    q = (px // 12).astype(int)                                           # most common flat colour
    keys, counts = np.unique(q[:, 0] * 10000 + q[:, 1] * 100 + q[:, 2], return_counts=True)
    k = keys[counts.argmax()]
    sel = (q[:, 0] * 10000 + q[:, 1] * 100 + q[:, 2]) == k
    return tuple(int(v) for v in px[sel].mean(axis=0))


# ------------------------------------------------------------------ sprite objects
class Sprite:
    def __init__(self, name, pose, im, feat):
        self.name, self.pose, self.im, self.feat = name, pose, im, feat
        self._var = {}
        self._scaled = {}

    def variant(self, mouth=-1, blink=False):
        """mouth -1 = as painted, 0 closed, 1 half, 2 open."""
        key = (mouth, blink)
        if key in self._var:
            return self._var[key]
        im = self.im
        f = self.feat
        if (mouth >= 0 and f.get("mouth")) or (blink and f.get("eyes")):
            ss = 3
            a = np.array(im)
            big = im.resize((im.width * ss, im.height * ss), Image.LANCZOS)
            d = ImageDraw.Draw(big)
            lw = max(2, int(im.height / 150)) * ss
            if blink and f.get("eyes"):
                for cx, cy, rx, ry in f["eyes"]:
                    skin = _skin(a, cx, cy + ry * 2.2, rx * 2.2)
                    box = [(cx - rx * 0.92) * ss, (cy - ry * 0.92) * ss, (cx + rx * 0.92) * ss, (cy + ry * 0.92) * ss]
                    d.ellipse(box, fill=skin)
                    d.arc([box[0], cy * ss - ry * ss * 0.5, box[2], cy * ss + ry * ss * 0.5], 10, 170, fill=(20, 20, 20), width=lw)
            if mouth >= 0 and f.get("mouth"):
                cx, cy, mw, mh = f["mouth"]
                skin = _skin(a, cx, cy, mw)
                d.ellipse([(cx - mw * 0.72) * ss, (cy - mh * 1.05) * ss, (cx + mw * 0.72) * ss, (cy + mh * 1.25) * ss], fill=skin)
                if mouth == 0:
                    d.arc([(cx - mw * 0.42) * ss, (cy - mh * 0.7) * ss, (cx + mw * 0.42) * ss, (cy + mh * 0.35) * ss],
                          20, 160, fill=(20, 20, 20), width=lw)
                else:
                    ow, oh = (mw * 0.36, mh * 0.42) if mouth == 1 else (mw * 0.44, mh * 0.86)
                    box = [(cx - ow) * ss, (cy - oh * 0.75) * ss, (cx + ow) * ss, (cy + oh * 1.25) * ss]
                    d.ellipse(box, fill=(70, 22, 30), outline=(20, 20, 20), width=lw)
                    if mouth == 2:
                        d.chord([box[0] + lw, box[1] + (box[3] - box[1]) * 0.45, box[2] - lw, box[3] - lw * 0.6], 0, 180,
                                fill=(214, 88, 96))
                        d.chord([box[0] + lw, box[1] + lw * 0.5, box[2] - lw, box[1] + (box[3] - box[1]) * 0.5], 180, 360,
                                fill=(245, 245, 240))
            out = big.resize(im.size, Image.LANCZOS)
            out.putalpha(im.getchannel("A"))
            im = out
        self._var[key] = im
        return im

    def scaled(self, height, flip, mouth=-1, blink=False):
        key = (int(height), flip, mouth, blink)
        if key not in self._scaled:
            if len(self._scaled) > 40:
                self._scaled.clear()
            v = self.variant(mouth, blink)
            w = max(1, int(v.width * height / v.height))
            s = v.resize((w, int(height)), Image.LANCZOS)
            self._scaled[key] = s.transpose(Image.FLIP_LEFT_RIGHT) if flip else s
        return self._scaled[key]


def _placeholder(name, pose):
    hsh = int(hashlib.sha1(name.encode()).hexdigest(), 16)
    col = (90 + hsh % 130, 90 + (hsh >> 8) % 130, 90 + (hsh >> 16) % 130)
    im = Image.new("RGBA", (360, 820), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([60, 260, 300, 815], 60, fill=col, outline=(20, 20, 20), width=8)
    d.ellipse([70, 20, 290, 250], fill=(230, 190, 160), outline=(20, 20, 20), width=8)
    for ex in (140, 225):
        d.ellipse([ex - 30, 90, ex + 30, 150], fill=(255, 255, 255), outline=(20, 20, 20), width=5)
        d.ellipse([ex + 2, 112, ex + 16, 126], fill=(20, 20, 20))
    f = ImageFont.truetype(FONT, 44)
    d.text((180, 520), name, font=f, fill=(255, 255, 255), anchor="mm")
    d.text((180, 580), pose, font=ImageFont.truetype(FONT, 30), fill=(255, 255, 255), anchor="mm")
    return im, dict(eyes=[[140, 120, 30, 30], [225, 120, 30, 30]], mouth=[185, 195, 80, 34])


_cache = {}


def get(name, pose):
    key = (name, pose)
    if key in _cache:
        return _cache[key]
    m = meta().get(name, {})
    path = os.path.join(SPR, f"{name}__{pose}.png")
    if not os.path.exists(path) and pose != "neutral":
        return get(name, "neutral") if os.path.exists(os.path.join(SPR, f"{name}__neutral.png")) else _store(key, *_placeholder(name, pose))
    if not os.path.exists(path):
        return _store(key, *_placeholder(name, pose))
    im = Image.open(path).convert("RGBA")
    feat = auto_features(im)
    ov = dict(m.get(pose) or {})
    if ov.get("mouth") != "auto":
        feat["mouth"] = None                                 # estimated mouths are used only where approved
    ov.pop("mouth", None) if ov.get("mouth") == "auto" else None
    if "mouth" not in ov and ov.get("eyes"):                 # corrected eyes, mouth still estimated from them
        e = ov["eyes"]
        cx, cy = sum(v[0] for v in e) / len(e), sum(v[1] for v in e) / len(e)
        rx, ry = sum(v[2] for v in e) / len(e), sum(v[3] for v in e) / len(e)
        mw = max((e[-1][0] - e[0][0]) * 0.8, rx * 1.6)
        ov["mouth"] = [cx, cy + ry * 2.5, mw, mw * 0.42]
    feat.update(ov)
    return _store(key, im, feat)


def _store(key, im, feat):
    _cache[key] = Sprite(key[0], key[1], im, feat)
    return _cache[key]


def debug(names, out):
    tiles = []
    for name in names:
        for pose in ("neutral", "explain", "shock", "grump"):
            if not os.path.exists(os.path.join(SPR, f"{name}__{pose}.png")):
                continue
            s = get(name, pose)
            row = [s.variant(-1), s.variant(1), s.variant(2, True)]
            hh = 420
            strip = Image.new("RGB", (sum(int(r.width * hh / r.height) for r in row) + 20, hh + 34), (200, 200, 200))
            x = 0
            for r in row:
                r2 = r.resize((int(r.width * hh / r.height), hh), Image.LANCZOS)
                strip.paste(r2, (x, 34), r2)
                x += r2.width + 10
            ImageDraw.Draw(strip).text((6, 2), f"{name}/{pose} {s.im.size} eyes={len(s.feat.get('eyes') or [])}",
                                       font=ImageFont.truetype(FONT, 22), fill=(0, 0, 0))
            tiles.append(strip)
    if not tiles:
        print("no sprites")
        return
    cols = 3
    cw = max(t.width for t in tiles)
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (cw * cols, rows * 460), (170, 170, 170))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % cols) * cw, (i // cols) * 460))
    sheet.save(out, quality=88)
    print(out, sheet.size)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "cut":
        name = sys.argv[2]
        src = sys.argv[3] if len(sys.argv) > 3 else os.path.join(RAW, "art", "final", f"char__{name}.png")
        print(cut_sheet(src, name))
    elif cmd == "cands":
        # cut every candidate sheet of the named characters and lay the figures out, labelled k.i, for picking
        cand = os.path.join(RAW, "art", "cand")
        for name in sys.argv[2:]:
            tiles = []
            for k in range(4):
                src = os.path.join(cand, f"ki__char__{name}__{k}.png")
                if not os.path.exists(src):
                    continue
                for i, p in enumerate(cut_sheet(src, f"_c_{name}_{k}", expect=5)):
                    t = Image.open(p)
                    if t.height > 150:
                        tiles.append((f"{k}.{i}", t))
            hh = 400
            W = sum(int(t.width * hh / t.height) + 12 for _, t in tiles)
            sh = Image.new("RGB", (W, hh + 40), (185, 185, 185))
            x = 0
            for lab, t in tiles:
                t2 = t.resize((max(1, int(t.width * hh / t.height)), hh), Image.LANCZOS)
                sh.paste(t2, (x, 40), t2)
                ImageDraw.Draw(sh).text((x + 4, 2), f"{lab} {t.size[1]}", font=ImageFont.truetype(FONT, 24), fill=(0, 0, 0))
                x += t2.width + 12
            out = os.path.join(RAW, f"cands-{name}.jpg")
            sh.save(out, quality=86)
            print(out, sh.size)
    elif cmd == "pick":
        # pick <name> neutral=k.i explain=k.i shock=k.i grump=k.i
        name = sys.argv[2]
        for kv in sys.argv[3:]:
            pose, ki = kv.split("=")
            k, i = ki.split(".")
            desat = i.endswith("d")
            i = i.rstrip("d")
            im = Image.open(os.path.join(SPR, f"_c_{name}_{k}__raw{i}.png")).convert("RGBA")
            a = np.array(im)
            hh, ww = a.shape[:2]
            if name not in KEEP_WHITE:                                   # white trapped between the legs
                wm = (a[:, :, :3].min(axis=2) > 238) & (a[:, :, 3] > 128)
                for area, x0, y0, x1, y1, blob in _components(wm, ww * hh * 0.002):
                    if (y0 + y1) / 2 > hh * 0.55 and y1 > hh * 0.8 and (y1 - y0) > (x1 - x0) * 1.15:
                        grow = np.array(Image.fromarray((blob * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 0
                        a[:, :, 3] = np.where(grow & (a[:, :, :3].min(axis=2) > 150), 0, a[:, :, 3])
            if (name, pose) in ARM_GAPS:                                 # white trapped between arm and body
                wm = (a[:, :, :3].min(axis=2) > 238) & (a[:, :, 3] > 128)
                for area, x0, y0, x1, y1, blob in _components(wm, ww * hh * 0.0008):
                    if y0 > hh * 0.3 and y1 < hh * 0.85 and area < (x1 - x0) * (y1 - y0) * 0.8:
                        grow = np.array(Image.fromarray((blob * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 0
                        a[:, :, 3] = np.where(grow & (a[:, :, :3].min(axis=2) > 150), 0, a[:, :, 3])
            if desat:                                                   # blue clothes -> grey, to match the other poses
                r, g, b = [a[:, :, c].astype(float) for c in range(3)]
                blue = (b > r + 18) & (b > 90)
                lum = 0.3 * r + 0.5 * g + 0.2 * b
                for c, tint in enumerate((0.98, 1.0, 1.1)):
                    a[:, :, c] = np.where(blue, np.clip(lum * tint * 0.92, 0, 255), a[:, :, c]).astype(np.uint8)
            im = Image.fromarray(a)
            if name == "patient":                                        # the javelin
                d = ImageDraw.Draw(im)
                y = int(hh * 0.4)
                d.line([(0, y + 26), (ww - 1, y - 26)], fill=(20, 20, 20), width=11)
                d.line([(0, y + 26), (ww - 1, y - 26)], fill=(196, 150, 84), width=6)
                d.polygon([(ww - 1, y - 26), (ww - 34, y - 36), (ww - 30, y - 12)], fill=(190, 196, 204), outline=(20, 20, 20))
            im.save(os.path.join(SPR, f"{name}__{pose}.png"))
        print("picked", name)
    elif cmd == "heads":
        # heads <names>: head close-ups with a 20 px grid, detected eyes (green) and mouth (red), for hand correction
        tiles, seen = [], {}
        for name in sys.argv[2:]:
            for pose in ("neutral", "explain", "shock", "grump"):
                p = os.path.join(SPR, f"{name}__{pose}.png")
                if not os.path.exists(p):
                    continue
                dig = hashlib.sha1(open(p, "rb").read()).hexdigest()
                if dig in seen:
                    continue
                seen[dig] = 1
                s = get(name, pose)
                im = s.im
                ch = int(im.height * (0.4 if im.height > im.width * 1.9 else 0.6))
                z = 2
                t = Image.new("RGB", (im.width * z, ch * z + 26), (200, 200, 200))
                crop = im.crop((0, 0, im.width, ch)).resize((im.width * z, ch * z), Image.LANCZOS)
                t.paste(crop, (0, 26), crop)
                d = ImageDraw.Draw(t)
                small = ImageFont.truetype(FONT, 13)
                for gx in range(0, im.width, 20):
                    d.line([gx * z, 26, gx * z, t.height], fill=(120, 120, 255) if gx % 100 == 0 else (175, 175, 175), width=1)
                    if gx % 40 == 0:
                        d.text((gx * z + 2, 26), str(gx), font=small, fill=(0, 0, 160))
                for gy in range(0, ch, 20):
                    d.line([0, gy * z + 26, t.width, gy * z + 26], fill=(120, 120, 255) if gy % 100 == 0 else (175, 175, 175), width=1)
                    if gy % 40 == 0:
                        d.text((2, gy * z + 26), str(gy), font=small, fill=(0, 0, 160))
                t.paste(crop, (0, 26), Image.eval(crop.getchannel("A"), lambda v: int(v * 0.8)))
                for cx, cy, rx, ry in s.feat.get("eyes") or []:
                    d.ellipse([(cx - rx) * z, (cy - ry) * z + 26, (cx + rx) * z, (cy + ry) * z + 26], outline=(0, 220, 0), width=2)
                if s.feat.get("mouth"):
                    cx, cy, mw, mh = s.feat["mouth"]
                    d.rectangle([(cx - mw / 2) * z, (cy - mh / 2) * z + 26, (cx + mw / 2) * z, (cy + mh / 2) * z + 26], outline=(255, 0, 0), width=2)
                d.text((4, 2), f"{name}/{pose}", font=ImageFont.truetype(FONT, 18), fill=(0, 0, 0))
                tiles.append(t)
        rows, row, x = [], [], 0
        for t in tiles:
            if x + t.width > 2000 and row:
                rows.append(row)
                row, x = [], 0
            row.append(t)
            x += t.width + 8
        rows.append(row)
        H = sum(max(t.height for t in r) + 8 for r in rows)
        sheet = Image.new("RGB", (2000, H), (150, 150, 150))
        y = 0
        for r in rows:
            x = 0
            for t in r:
                sheet.paste(t, (x, y))
                x += t.width + 8
            y += max(t.height for t in r) + 8
        out = os.path.join(RAW, "heads.jpg")
        sheet.save(out, quality=88)
        print(out, sheet.size)
    elif cmd == "debug":
        debug(sys.argv[2:], os.path.join(RAW, "sprites-debug.jpg"))
