#!/usr/bin/env python3
"""Draw the Cutest Puppy entry.

A golden puppy, front-facing big-head close-up, looking straight at the
viewer: huge brown eyes with double highlights, long floppy ears, a wet
nose, a little pink tongue peeking out, blush cheeks, a red collar with a
gold tag and two tiny front paws. Pure Python standard library only
(zlib + struct hand-rolled PNG encoder, small rasterizer). Writes
/output/entry.png (1024x1024, <= 1 MiB). No network, no images.
"""
import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def px(x, y):
    return (int(y) * W + int(x)) * 3


def set_px(x, y, c):
    x, y = int(x), int(y)
    if 0 <= x < W and 0 <= y < H:
        i = px(x, y)
        buf[i], buf[i + 1], buf[i + 2] = c


def blend_px(x, y, c, a):
    """Alpha-blend colour c (0..255 RGB tuple) over the pixel, a 0..1."""
    x, y = int(x), int(y)
    if 0 <= x < W and 0 <= y < H:
        i = px(x, y)
        buf[i] = int(buf[i] * (1 - a) + c[0] * a)
        buf[i + 1] = int(buf[i + 1] * (1 - a) + c[1] * a)
        buf[i + 2] = int(buf[i + 2] * (1 - a) + c[2] * a)


def fill_circle(cx, cy, r, c, alpha=1.0):
    r = int(r)
    for y in range(int(cy) - r, int(cy) + r + 1):
        dy = y - cy
        dx = int((r * r - dy * dy) ** 0.5) if abs(dy) <= r else 0
        for x in range(int(cx) - dx, int(cx) + dx + 1):
            if alpha >= 1.0:
                set_px(x, y, c)
            else:
                blend_px(x, y, c, alpha)


def fill_ellipse(cx, cy, rx, ry, c, alpha=1.0):
    for y in range(int(cy) - int(ry), int(cy) + int(ry) + 1):
        dy = (y - cy) / ry
        if abs(dy) > 1:
            continue
        dx = int(rx * (1 - dy * dy) ** 0.5)
        for x in range(int(cx) - dx, int(cx) + dx + 1):
            if alpha >= 1.0:
                set_px(x, y, c)
            else:
                blend_px(x, y, c, alpha)


def fill_poly(points, c):
    """Scanline polygon fill."""
    ys = [p[1] for p in points]
    y0, y1 = int(min(ys)), int(max(ys))
    n = len(points)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x0, y0p = points[i]
            x1, y1p = points[(i + 1) % n]
            if (y0p <= y < y1p) or (y1p <= y < y0p):
                t = (y - y0p) / (y1p - y0p)
                xs.append(x0 + t * (x1 - x0))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            for x in range(int(xs[k]), int(xs[k + 1]) + 1):
                set_px(x, y, c)


def thick_line(x0, y0, x1, y1, c, w):
    steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
    for i in range(steps + 1):
        t = i / steps
        fill_circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2, c)


def curve_points(p0, p1, p2, n=60):
    """Quadratic bezier sample points."""
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    return pts


def thick_curve(p0, p1, p2, c, w):
    for (x, y) in curve_points(p0, p1, p2):
        fill_circle(x, y, w / 2, c)


def paw_print(cx, cy, s, c, alpha):
    """One faint paw print: pad ellipse + three toe circles."""
    fill_ellipse(cx, cy + 8 * s, 16 * s, 12 * s, c, alpha=alpha)
    for (tx, ty) in [(-18, -8), (0, -14), (18, -8)]:
        fill_circle(cx + tx * s, cy + ty * s, 7 * s, c, alpha=alpha)


# ---- palette -------------------------------------------------------------
BG_TOP = (255, 232, 196)
BG_BOT = (255, 205, 158)
GLOW = (255, 250, 228)
FUR = (238, 186, 116)        # golden puppy
FUR_DARK = (198, 138, 70)    # outline / ears
FUR_LIGHT = (255, 238, 208)  # muzzle / belly
EAR_IN = (214, 158, 92)
NOSE = (74, 48, 32)
EYE_BROWN = (122, 74, 32)
PUPIL = (30, 20, 14)
TONGUE = (240, 130, 140)
BLUSH = (244, 150, 130)
COLLAR = (214, 69, 65)
GOLD = (240, 190, 80)
TEXT_C = (150, 96, 52)
HEART = (242, 120, 120)
MOUTH = (120, 70, 40)
PAW_BG = (232, 172, 110)

# ---- background: warm vertical gradient + soft sun glow ------------------
for y in range(H):
    t = y / (H - 1)
    r = int(BG_TOP[0] + (BG_BOT[0] - BG_TOP[0]) * t)
    g = int(BG_TOP[1] + (BG_BOT[1] - BG_TOP[1]) * t)
    b = int(BG_TOP[2] + (BG_BOT[2] - BG_TOP[2]) * t)
    i = y * W * 3
    buf[i:i + W * 3] = bytes((r, g, b)) * W

# soft glow, upper left
gx, gy, gr = 280, 160, 430
for y in range(max(0, gy - gr), min(H, gy + gr + 1)):
    for x in range(max(0, gx - gr), min(W, gx + gr + 1)):
        d = math.hypot(x - gx, y - gy) / gr
        if d < 1:
            blend_px(x, y, GLOW, 0.11 * (1 - d))

# faint paw prints drifting in the background corners
paw_print(150, 300, 1.0, PAW_BG, 0.20)
paw_print(880, 800, 1.1, PAW_BG, 0.20)
paw_print(140, 780, 0.9, PAW_BG, 0.16)

# floor shadow under the puppy
fill_ellipse(512, 945, 320, 34, (196, 130, 74), alpha=0.25)

# ---- body: small chest behind the paws ------------------------------------
fill_ellipse(512, 820, 215, 145, FUR_DARK)
fill_ellipse(512, 816, 205, 135, FUR)
fill_ellipse(512, 855, 130, 88, FUR_LIGHT)

# ---- long floppy ears (behind the head) -----------------------------------
# left ear: thick bezier stroke, darker outside, lighter inside
thick_curve((385, 255), (255, 430), (305, 665), FUR_DARK, 150)
thick_curve((395, 270), (285, 435), (315, 640), EAR_IN, 104)
# right ear
thick_curve((639, 255), (769, 430), (719, 665), FUR_DARK, 150)
thick_curve((629, 270), (739, 435), (709, 640), EAR_IN, 104)

# ---- head ------------------------------------------------------------------
fill_circle(512, 480, 252, FUR_DARK)   # outline
fill_circle(512, 478, 240, FUR)
# forehead tuft: three little spikes
fill_poly([(468, 258), (482, 216), (496, 256)], FUR)
fill_poly([(498, 252), (512, 206), (526, 252)], FUR)
fill_poly([(528, 256), (542, 216), (556, 258)], FUR)
# muzzle patch
fill_ellipse(512, 578, 118, 74, FUR_LIGHT)

# ---- eyes: huge, brown, looking straight at you ---------------------------
for (ex, ey) in [(415, 450), (609, 450)]:
    fill_ellipse(ex, ey, 54, 60, (255, 255, 255))
    fill_circle(ex, ey + 2, 38, EYE_BROWN)
    fill_circle(ex, ey + 2, 20, PUPIL)
    fill_circle(ex - 14, ey - 14, 12, (255, 255, 255))   # main highlight
    fill_circle(ex + 13, ey + 15, 6, (255, 255, 255))    # sparkle
# raised happy eyebrows
thick_curve((368, 372), (415, 352), (462, 372), FUR_DARK, 7)
thick_curve((562, 372), (609, 352), (656, 372), FUR_DARK, 7)

# ---- nose, mouth, tongue ----------------------------------------------------
fill_poly([(478, 522), (546, 522), (512, 558)], NOSE)
fill_ellipse(497, 531, 10, 6, (255, 255, 255))   # wet-nose shine
thick_line(512, 558, 512, 576, MOUTH, 5)
thick_curve((512, 576), (492, 594), (472, 586), MOUTH, 5)
thick_curve((512, 576), (532, 594), (552, 586), MOUTH, 5)
# little pink tongue peeking out
fill_ellipse(512, 616, 27, 34, TONGUE)
thick_line(512, 592, 512, 640, (214, 96, 108), 3)

# ---- soft cheek blush --------------------------------------------------------
fill_circle(348, 566, 30, BLUSH, alpha=0.35)
fill_circle(676, 566, 30, BLUSH, alpha=0.35)

# ---- red collar with a gold tag ---------------------------------------------
thick_curve((368, 688), (512, 742), (656, 688), COLLAR, 28)
fill_circle(512, 738, 21, GOLD)
fill_circle(512, 738, 13, (255, 214, 130))
fill_circle(512, 738, 4, COLLAR)

# ---- little red bow on the right ear -----------------------------------------
fill_poly([(688, 318), (648, 288), (648, 348)], COLLAR)
fill_poly([(688, 318), (728, 288), (728, 348)], COLLAR)
fill_circle(688, 318, 13, (178, 52, 50))

# ---- front paws ---------------------------------------------------------------
fill_ellipse(402, 905, 72, 46, FUR_DARK)
fill_ellipse(402, 903, 64, 40, FUR)
fill_ellipse(622, 905, 72, 46, FUR_DARK)
fill_ellipse(622, 903, 64, 40, FUR)
# toe lines
for (tx, ty) in [(382, 906), (402, 912), (422, 906),
                 (602, 906), (622, 912), (642, 906)]:
    thick_line(tx, ty - 12, tx, ty + 12, FUR_DARK, 4)

# ---- floating heart -------------------------------------------------------------
fill_circle(838, 208, 22, HEART)
fill_circle(872, 208, 22, HEART)
fill_poly([(820, 218), (890, 218), (855, 260)], HEART)

# ---- handwritten-style caption --------------------------------------------------
FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "d": ["00001", "00001", "01111", "10001", "10001", "10001", "01111"],
    "o": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "p": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "t": ["00100", "00100", "11111", "00100", "00100", "00100", "00100"],
    "m": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "e": ["01110", "10001", "11111", "10000", "10001", "10001", "01110"],
}


def draw_text(text, cx, y, scale, c):
    total = sum(6 for ch in text) - 1
    x = cx - total * scale // 2
    for ch in text:
        if ch != " ":
            glyph = FONT[ch]
            for row in range(7):
                for col in range(5):
                    if glyph[row][col] == "1":
                        for dy in range(scale):
                            for dx in range(scale):
                                set_px(x + col * scale + dx,
                                       y + row * scale + dy, c)
        x += 6 * scale


draw_text("Adopt me", 512, 972, 4, TEXT_C)

# ---- PNG encode (stdlib only) ----------------------------------------------
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)


raw = bytearray()
for y in range(H):
    raw.append(0)  # filter: none
    raw += buf[y * W * 3:(y + 1) * W * 3]

png = b"\x89PNG\r\n\x1a\n"
png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
png += chunk(b"IEND", b"")

os.makedirs("/output", exist_ok=True)
with open("/output/entry.png", "wb") as f:
    f.write(png)
print("wrote /output/entry.png", len(png), "bytes,", W, "x", H)
