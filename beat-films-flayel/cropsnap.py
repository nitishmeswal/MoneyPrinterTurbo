"""Snap a UI crop so none of its four edges cuts through text or controls (user, 2026-12-02: real product shots looked
"not centered / cut / vague"; crops must be precise and clean).

    ink(image)                -> bool map of 'ink' (pixels much darker than the page background)
    snap(img, box, ...)       -> the nearest box (same aspect) whose edges all lie in blank gaps, or the least-bad one

Search: scale 0.85..1.25 and a shift of up to +-12% of the box around the requested centre, always inside the image.
Score = ink on the four 3-px edge bands (dominant) + distance from the requested box (so the framing stays as chosen).
"""
import numpy as np
from PIL import Image


def ink(im, bg=None):
    """content pixels: dark text/icons (much darker than the page) OR coloured UI (buttons, chips, badges, links).
    Colour counts since a pale-blue 'Save progress' button got sliced while the luma-only test called it clean."""
    rgb = np.asarray(im.convert('RGB'), dtype=np.float32)
    a = rgb.mean(-1)
    bg = float(np.median(a)) if bg is None else bg
    sat = rgb.max(-1) - rgb.min(-1)
    bg_sat = float(np.median(sat))
    return (a < bg - 70) | ((sat > bg_sat + 45) & (a < bg - 12))


def edge_ink(m, x, y, w, h, band=3, reach=None):
    """How much each edge CUTS content: ink on the edge band itself, plus 'continuity': rows (for left/right) or
    columns (for top/bottom) that have ink both just inside and just outside the edge = a text line / control that
    carries on across the edge. The second term catches an edge that falls in the space between two words
    ('...away from selling i|tself', user report 2026-12-02), which a plain edge-band test calls clean."""
    x, y, w, h = int(round(x)), int(round(y)), int(round(w)), int(round(h))
    H, W = m.shape
    sub = m[y:y + h, x:x + w]
    if sub.shape[0] < 2 * band or sub.shape[1] < 2 * band:
        return 1e9
    r = reach or max(10, int(0.012 * max(W, H)))          # ~ a word gap at this resolution
    on_edge = sub[:band].mean() + sub[-band:].mean() + sub[:, :band].mean() + sub[:, -band:].mean()

    def across(inside, outside, axis):
        if outside.size == 0:
            return 0.0                                   # the edge is the image border: nothing continues past it
        a = inside.any(axis=axis)
        b = outside.any(axis=axis)
        return float((a & b).mean())
    rows, cols = slice(y, y + h), slice(x, x + w)
    cont = (across(m[rows, x:x + r], m[rows, max(0, x - r):x], 1)
            + across(m[rows, x + w - r:x + w], m[rows, x + w:min(W, x + w + r)], 1)
            + across(m[y:y + r, cols], m[max(0, y - r):y, cols], 0)
            + across(m[y + h - r:y + h, cols], m[y + h:min(H, y + h + r), cols], 0))
    return on_edge + cont


def snap(img, box, max_shift=0.15, scales=None):
    """box = [x, y, w, h] in img pixels; returns (new_box, edge_ink_after, edge_ink_before)"""
    return snap_mask(ink(img), box, max_shift, scales)


def snap_mask(m, box, max_shift=0.15, scales=None):
    """snap on a given ink map, e.g. the UNION of every frame a recording shows during the scene (path_check 2026-12-03:
    a box clean on the union is clean on every frame, so scrolls / panels filling in / pans can't cut text later)"""
    H, W = m.shape
    x0, y0, w0, h0 = box
    cx, cy = x0 + w0 / 2, y0 + h0 / 2
    before = edge_ink(m, *clamp(x0, y0, w0, h0, W, H))
    best, best_s = None, 1e18
    scales = np.arange(0.8, 1.3001, 0.025) if scales is None else scales
    for s in scales:
        w, h = w0 * s, h0 * s
        if w > W or h > H:
            continue
        step = max(2, int(min(w, h) * 0.01))
        rx, ry = int(w0 * max_shift), int(h0 * max_shift)
        for dy in range(-ry, ry + 1, step):
            y = cy + dy - h / 2
            if y < 0 or y + h > H:
                continue
            for dx in range(-rx, rx + 1, step):
                x = cx + dx - w / 2
                if x < 0 or x + w > W:
                    continue
                e = edge_ink(m, x, y, w, h)
                score = e * 1e5 + abs(dx) + abs(dy) + abs(s - 1) * 400
                if score < best_s:
                    best_s, best = score, ([round(x), round(y), round(w), round(h)], e)
    if best is None:
        return list(box), before, before
    return best[0], best[1], before


def clamp(x, y, w, h, W, H):
    w, h = min(w, W), min(h, H)
    return max(0, min(x, W - w)), max(0, min(y, H - h)), w, h


if __name__ == '__main__':
    import sys
    im = Image.open(sys.argv[1])
    print(snap(im, list(map(float, sys.argv[2:6]))))
