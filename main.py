import math
import os
import struct
import zlib

S = 2
W = H = 1024 * S
px = bytearray(W * H * 3)


def rect(x, y, w, h, c):
    x0, y0 = int(x * S), int(y * S)
    x1, y1 = int((x + w) * S), int((y + h) * S)
    row = bytes(c) * max(0, x1 - x0)
    for yy in range(max(0, y0), min(H, y1)):
        i = (yy * W + max(0, x0)) * 3
        px[i:i + len(row)] = row


def poly(pts, c):
    pts = [(x * S, y * S) for x, y in pts]
    ys = [p[1] for p in pts]
    for yy in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        xs = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            rect(a / S, yy / S, (b - a) / S + 1 / S, 1 / S, c)


def ell(cx, cy, rx, ry, c, rot=0.0, a0=0.0, a1=2 * math.pi):
    pts = []
    n = 80
    for i in range(n + 1):
        t = a0 + (a1 - a0) * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * math.cos(rot) - y * math.sin(rot),
                    cy + x * math.sin(rot) + y * math.cos(rot)))
    if a1 - a0 < 2 * math.pi - 0.01:
        pts.append((cx, cy))
    poly(pts, c)


def ring(cx, cy, r, w, c, a0=0.0, a1=2 * math.pi, ry=None, rot=0.0):
    ry = r if ry is None else ry
    pts = []
    n = 96
    for i in range(n + 1):
        t = a0 + (a1 - a0) * i / n
        x, y = r * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * math.cos(rot) - y * math.sin(rot),
                    cy + x * math.sin(rot) + y * math.cos(rot)))
    for i in range(n, -1, -1):
        t = a0 + (a1 - a0) * i / n
        x, y = (r - w) * math.cos(t), (ry - w) * math.sin(t)
        pts.append((cx + x * math.cos(rot) - y * math.sin(rot),
                    cy + x * math.sin(rot) + y * math.cos(rot)))
    poly(pts, c)


def line(p1, p2, w, c):
    steps = max(2, int(math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / 3))
    for i in range(steps + 1):
        t = i / steps
        ell(p1[0] + (p2[0] - p1[0]) * t, p1[1] + (p2[1] - p1[1]) * t,
            w / 2, w / 2, c)


def curve(p0, p1, p2, w, c):
    prev = p0
    for i in range(1, 41):
        t = i / 40
        q = ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
        line(prev, q, w, c)
        prev = q


INK = (52, 40, 58)
ORANGE = (244, 146, 62)
DARK_ORANGE = (214, 104, 40)
CREAM = (252, 238, 214)


# ---- dawn bedroom: wall, window with first light, floor, rug ----
for y in range(1024):
    t = y / 1024
    rect(0, y, 1024, 1, (int(96 - 34 * t), int(88 - 30 * t), int(140 - 44 * t)))
rect(742, 64, 222, 300, INK)
rect(756, 78, 194, 272, (255, 196, 140))
ell(900, 300, 62, 62, (255, 232, 168))
poly([(756, 350), (830, 262), (892, 316), (950, 272), (950, 350)], (120, 84, 110))
rect(845, 78, 14, 272, INK)
rect(756, 202, 194, 12, INK)
poly([(742, 64), (700, 64), (716, 380), (756, 380)], (214, 84, 96))
poly([(964, 64), (1006, 64), (990, 380), (950, 380)], (214, 84, 96))
for i in range(26):
    ell(60 + (i * 173) % 640, 60 + (i * 131) % 300, 3, 3, (190, 196, 230))
rect(0, 776, 1024, 248, (104, 72, 66))
for i in range(7):
    line((0, 812 + i * 34), (1024, 800 + i * 34), 4, (84, 56, 52))
ell(560, 896, 470, 96, (64, 110, 118))
ell(560, 896, 420, 80, (78, 132, 140))
ell(560, 896, 330, 58, (64, 110, 118))

# ---- cat bed: a plump cushion the cat has fully claimed ----
ell(668, 796, 318, 104, INK)
ell(668, 788, 306, 96, (214, 84, 96))
ell(668, 778, 262, 74, (232, 116, 128))
ell(668, 772, 216, 56, (244, 150, 158))

# ---- the impossibly sleepy orange cat, curled in a perfect loaf ----
# tail wrapped around the front, tip twitching
curve((906, 742), (958, 820), (842, 868), 46, DARK_ORANGE)
curve((906, 742), (958, 820), (842, 868), 34, ORANGE)
for tx, ty in [(938, 786), (926, 830), (884, 858)]:
    line((tx - 16, ty - 12), (tx + 14, ty + 14), 12, DARK_ORANGE)
ell(852, 866, 30, 24, CREAM, rot=0.5)
# body
ell(676, 668, 272, 176, INK)
ell(676, 660, 260, 166, ORANGE)
ell(700, 712, 196, 104, (250, 168, 88))
for i in range(5):  # back stripes
    bx = 560 + i * 66
    curve((bx, 512 + abs(i - 2) * 16), (bx + 8, 566), (bx - 4, 612), 17, DARK_ORANGE)
# hind paw stretched out in total surrender
ell(880, 806, 84, 40, ORANGE, rot=0.22)
for toe in range(3):
    ell(946, 792 + toe * 22, 20, 13, CREAM)
# head resting on front paws
ell(486, 646, 148, 126, INK)
ell(486, 640, 138, 117, ORANGE)
for ex, rot in [(398, -0.34), (574, 0.34)]:  # ears, one flopped
    poly([(ex - 44, 580), (ex + (18 if rot < 0 else -18), 472), (ex + 52, 574)], INK)
    poly([(ex - 32, 572), (ex + (14 if rot < 0 else -14), 492), (ex + 40, 566)], ORANGE)
    poly([(ex - 16, 562), (ex + (10 if rot < 0 else -10), 512), (ex + 24, 558)], (250, 178, 168))
for i in range(3):  # forehead stripes
    line((452 + i * 34, 536), (452 + i * 34, 574), 13, DARK_ORANGE)
ell(486, 692, 82, 58, CREAM)  # muzzle
# blissfully shut eyes, serene smile, one fang of contentment
curve((392, 642), (424, 664), (458, 642), 10, INK)
curve((514, 642), (546, 664), (580, 642), 10, INK)
poly([(470, 680), (502, 680), (486, 700)], (214, 96, 110))
curve((486, 700), (468, 724), (440, 720), 8, INK)
curve((486, 700), (504, 724), (532, 720), 8, INK)
poly([(512, 714), (528, 714), (520, 738)], (255, 255, 255))
for side in (-1, 1):  # whiskers drooping with sleep
    for i in range(3):
        curve((486 + side * 56, 686 + i * 14),
              (486 + side * 130, 680 + i * 22),
              (486 + side * 178, 706 + i * 26), 5, (255, 246, 230))
ell(398, 694, 28, 16, (250, 160, 130))
ell(574, 694, 28, 16, (250, 160, 130))
# front paws tucked under the chin, one draped over an ear-side cushion
ell(428, 772, 74, 36, ORANGE, rot=-0.14)
ell(556, 776, 74, 36, ORANGE, rot=0.14)
for px_ in (388, 420, 524, 556):
    ell(px_, 782, 17, 14, CREAM)
# dream bubble: a whole fish, because priorities
ell(596, 458, 22, 22, (220, 232, 248))
ell(638, 398, 34, 34, (220, 232, 248))
ell(716, 296, 88, 70, (232, 242, 252))
ell(704, 296, 54, 32, (120, 190, 220))
poly([(750, 296), (788, 266), (788, 326)], (120, 190, 220))
ell(672, 287, 8, 8, INK)
curve((658, 308), (672, 318), (686, 308), 5, INK)
ring(716, 296, 88, 6, (170, 200, 230), ry=70)


# ---- the hopeless alarm clock, giving it absolutely everything ----
# motion arcs and sound waves blasting toward the cat
for r in (196, 248, 300):
    ring(238, 560, r, 13, (250, 210, 110), -0.62, 0.62)
for r in (168, 216):
    ring(238, 560, r, 10, (244, 150, 130), -0.5, 0.5)
# legs mid-sprint, leaning into the effort
line((196, 716), (132, 806), 30, INK)
line((282, 716), (352, 792), 30, INK)
ell(118, 820, 46, 22, (214, 72, 80), rot=-0.2)
ell(368, 802, 46, 22, (214, 72, 80), rot=0.3)
# arms flailing: one waving a tiny flag of surrender, one pointing at the cat
curve((356, 560), (428, 500), (452, 420), 26, INK)
ell(454, 412, 24, 24, CREAM)
line((454, 412), (454, 318), 8, (196, 204, 214))
poly([(454, 318), (528, 340), (454, 368)], (250, 240, 220))
curve((128, 580), (66, 520), (52, 440), 26, INK)
ell(52, 432, 24, 24, CREAM)
for dx, dy in [(-20, -34), (4, -42), (26, -30)]:
    line((52, 432), (52 + dx, 432 + dy), 11, CREAM)
# bells hammering, sweat flying
for bx, rot in [(128, -0.6), (350, 0.6)]:
    ell(bx, 392, 66, 44, INK, rot=rot)
    ell(bx, 388, 56, 36, (250, 196, 84), rot=rot)
    ell(bx - 14, 376, 20, 11, (255, 232, 168), rot=rot)
line((238, 408), (238, 352), 14, INK)
ell(238, 342, 24, 24, (214, 72, 80))
for sx, sy in [(96, 300), (150, 262), (330, 262), (388, 306), (238, 238)]:
    ell(sx, sy, 11, 17, (150, 210, 240))
    poly([(sx - 10, sy - 8), (sx + 10, sy - 8), (sx, sy - 30)], (150, 210, 240))
# clock body, tilted with strain
ell(238, 560, 158, 158, INK)
ell(238, 560, 146, 146, (214, 72, 80))
ell(238, 560, 126, 126, CREAM)
for i in range(12):  # tick marks, no numerals
    a = 2 * math.pi * i / 12
    r1 = 104 if i % 3 == 0 else 112
    line((238 + r1 * math.cos(a), 560 + r1 * math.sin(a)),
         (238 + 120 * math.cos(a), 560 + 120 * math.sin(a)),
         10 if i % 3 == 0 else 6, INK)
# hands spinning wildly
line((238, 560), (238, 468), 13, INK)
line((238, 560), (322, 600), 11, INK)
line((238, 560), (168, 640), 6, (214, 72, 80))
ell(238, 560, 15, 15, (214, 72, 80))
# face: bulging eyes, screaming open mouth
ell(196, 522, 27, 33, (255, 255, 255))
ell(282, 522, 27, 33, (255, 255, 255))
ell(206, 526, 11, 14, INK)
ell(292, 526, 11, 14, INK)
curve((168, 478), (196, 462), (226, 478), 10, INK)
curve((254, 478), (282, 462), (312, 478), 10, INK)
ell(240, 632, 42, 52, (110, 36, 48))
ell(240, 656, 28, 24, (232, 116, 128))
rect(214, 586, 52, 16, (255, 255, 255))
ell(156, 596, 24, 15, (250, 160, 130))
ell(324, 596, 24, 15, (250, 160, 130))
# the cat's verdict: one paw has already found the snooze button in its sleep
curve((428, 748), (386, 700), (352, 652), 34, ORANGE)
ell(348, 646, 30, 26, CREAM)


def save_png(path):
    raw = bytearray()
    for y in range(1024):
        raw.append(0)
        for x in range(1024):
            acc = [0, 0, 0]
            for dy in range(S):
                base = ((y * S + dy) * W + x * S) * 3
                for dx in range(S):
                    i = base + dx * 3
                    acc[0] += px[i]
                    acc[1] += px[i + 1]
                    acc[2] += px[i + 2]
            raw += bytes(v // (S * S) for v in acc)

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


try:
    os.makedirs("/output", exist_ok=True)
    save_png("/output/entry.png")
except OSError:
    save_png("entry.png")
