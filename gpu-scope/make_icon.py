"""Draws ui/icon.ico (a chip with pins) with no image libraries: raw 32-bit DIBs in an ICO container."""
import os
import struct


def draw(n):
    px = [[(0, 0, 0, 0)] * n for _ in range(n)]
    s = n / 64.0
    bg, edge, core, pin = (19, 26, 35, 255), (92, 200, 255, 255), (74, 222, 128, 255), (92, 200, 255, 255)

    def rect(x0, y0, x1, y1, c, r=0):
        for y in range(int(y0 * s), int(y1 * s)):
            for x in range(int(x0 * s), int(x1 * s)):
                if r:
                    cx = min(max(x, (x0 + r) * s), (x1 - r) * s - 1)
                    cy = min(max(y, (y0 + r) * s), (y1 - r) * s - 1)
                    if (x - cx) ** 2 + (y - cy) ** 2 > (r * s) ** 2:
                        continue
                if 0 <= x < n and 0 <= y < n:
                    px[y][x] = c

    for i in range(4):  # pins on all four sides
        p = 16 + i * 9
        rect(p, 2, p + 4, 12, pin)
        rect(p, 52, p + 4, 62, pin)
        rect(2, p, 12, p + 4, pin)
        rect(52, p, 62, p + 4, pin)
    rect(9, 9, 55, 55, edge, r=7)
    rect(12, 12, 52, 52, bg, r=5)
    rect(22, 22, 42, 42, core, r=3)
    rect(26, 26, 38, 38, bg, r=2)
    return px


def dib(n):
    px = draw(n)
    hdr = struct.pack("<IiiHHIIiiII", 40, n, n * 2, 1, 32, 0, 0, 0, 0, 0, 0)
    data = b"".join(bytes((b, g, r, a)) for row in reversed(px) for (r, g, b, a) in row)
    mask_row = ((n + 31) // 32) * 4
    return hdr + data + b"\x00" * (mask_row * n)


sizes = [16, 24, 32, 48, 64, 128, 256]
imgs = [dib(n) for n in sizes]
out = struct.pack("<HHH", 0, 1, len(sizes))
off = 6 + 16 * len(sizes)
for n, im in zip(sizes, imgs):
    out += struct.pack("<BBBBHHII", n % 256, n % 256, 0, 0, 1, 32, len(im), off)
    off += len(im)
out += b"".join(imgs)
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui", "icon.ico")
with open(path, "wb") as f:
    f.write(out)
print("wrote", path, len(out), "bytes")
