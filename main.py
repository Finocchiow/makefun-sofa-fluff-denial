#!/usr/bin/env python3
"""Sofa Fluff Denial: a golden retriever swears it never touched the sofa.

Stdlib-only cartoon renderer (zlib/struct PNG writer, no Pillow) so it
runs in the grader sandbox. Writes a 1024x1024 PNG to /output/entry.png
when that directory exists, else ./output/entry.png.

The joke reads in one glance: one paw raised like an oath, eyes sliding
sideways, a whistle of innocence, cushion fluff piled on the dog's head
and a torn teal cushion spilling stuffing behind it.
"""
import math
import os
import random
import struct
import zlib

W = H = 1024
INK = (43, 36, 32)
WALL = (247, 228, 199)
FLOOR = (198, 142, 97)
FLOOR_LINE = (172, 118, 76)
TEAL = (22, 112, 117)
TEAL_DARK = (15, 82, 89)
TEAL_LIGHT = (54, 148, 150)
GOLD = (233, 170, 77)
GOLD_LIGHT = (248, 205, 126)
GOLD_DARK = (197, 127, 49)
CREAM = (255, 253, 245)
PINK = (239, 140, 140)
BROWN = (122, 72, 48)

PX = bytearray(WALL * (W * H))


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        PX[i:i + 3] = bytes(color)


def span(x0, x1, y, color):
    x0, x1 = max(0, int(x0)), min(W, int(x1))
    if x1 > x0 and 0 <= y < H:
        i = (y * W + x0) * 3
        PX[i:i + (x1 - x0) * 3] = bytes(color) * (x1 - x0)


def rect(x0, y0, x1, y1, color):
    for y in range(max(0, int(y0)), min(H, int(y1))):
        span(x0, x1, y, color)


def ellipse(box, fill, outline=INK, width=7):
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = max(1.0, (x1 - x0) / 2), max(1.0, (y1 - y0) / 2)
    for y in range(int(y0), int(y1) + 1):
        t = (y - cy) / ry
        if abs(t) <= 1:
            dx = rx * math.sqrt(1 - t * t)
            span(cx - dx, cx + dx + 1, y, fill)
    if outline and width:
        for a in range(720):
            th = a / 720 * 2 * math.pi
            disc(cx + rx * math.cos(th), cy + ry * math.sin(th),
                 width / 2, outline)


def disc(cx, cy, r, color):
    ellipse([cx - r, cy - r, cx + r, cy + r], color, None, 0)


def polygon(points, fill, outline=INK, width=7):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
            if (ay <= y < by) or (by <= y < ay):
                nodes.append(ax + (y - ay) / (by - ay) * (bx - ax))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(nodes[i], nodes[i + 1] + 1, y, fill)
    if outline and width:
        for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
            line(ax, ay, bx, by, outline, width)


def line(x0, y0, x1, y1, color, width=6):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0)))
    for i in range(steps + 1):
        t = i / steps
        disc(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, color)


def rounded(box, radius, fill, outline=INK, width=7):
    x0, y0, x1, y1 = box
    rect(x0 + radius, y0, x1 - radius, y1, fill)
    rect(x0, y0 + radius, x1, y1 - radius, fill)
    for cx, cy in [(x0 + radius, y0 + radius), (x1 - radius, y0 + radius),
                   (x0 + radius, y1 - radius), (x1 - radius, y1 - radius)]:
        disc(cx, cy, radius, fill)
    if outline and width:
        line(x0 + radius, y0, x1 - radius, y0, outline, width)
        line(x0 + radius, y1, x1 - radius, y1, outline, width)
        line(x0, y0 + radius, x0, y1 - radius, outline, width)
        line(x1, y0 + radius, x1, y1 - radius, outline, width)
        for cx, cy, a0 in [(x0 + radius, y0 + radius, 180),
                           (x1 - radius, y0 + radius, 270),
                           (x1 - radius, y1 - radius, 0),
                           (x0 + radius, y1 - radius, 90)]:
            for a in range(a0, a0 + 91, 3):
                th = math.radians(a)
                disc(cx + radius * math.cos(th), cy + radius * math.sin(th),
                     width / 2, outline)


def fluff(cx, cy, scale, seed):
    """One cloud of cushion stuffing: overlapping cream puffs."""
    rng = random.Random(seed)
    puffs = [(0, 0, 62), (-58, 16, 46), (58, 14, 48), (-30, -30, 44),
             (32, -32, 46), (0, 30, 50), (-78, 34, 32), (80, 36, 34)]
    # Ink pass first, slightly larger, then cream fills merge the puffs
    # into one cloud with a single scalloped outline.
    for dx, dy, r in puffs:
        disc(cx + dx * scale, cy + dy * scale, (r + 5) * scale, INK)
    for dx, dy, r in puffs:
        disc(cx + dx * scale, cy + dy * scale, r * scale, CREAM)
    for _ in range(4):
        dx, dy = rng.uniform(-55, 55) * scale, rng.uniform(-25, 30) * scale
        ellipse([cx + dx - 13 * scale, cy + dy - 8 * scale,
                 cx + dx + 13 * scale, cy + dy + 8 * scale],
                CREAM, INK, 4)


def scene():
    # Room: wall, floorboards, one crooked picture knocked by the blast.
    rect(0, 762, W, H, FLOOR)
    line(0, 762, W, 762, INK, 6)
    for i in range(-2, 9):
        line(i * 170, H, i * 170 + 150, 762, FLOOR_LINE, 5)
    polygon([(96, 104), (318, 82), (336, 268), (112, 292)], CREAM)
    polygon([(128, 130), (292, 112), (304, 244), (140, 262)], TEAL)
    disc(216, 178, 34, GOLD)
    fluff(168, 140, 0.32, 11)
    fluff(268, 222, 0.26, 12)

    # The victim: a teal sofa, cushions burst, one spring escaping.
    rounded([86, 468, 938, 650], 70, TEAL)
    rounded([52, 580, 250, 858], 60, TEAL_DARK)
    rounded([774, 580, 972, 858], 60, TEAL_DARK)
    rounded([232, 606, 512, 742], 36, TEAL_LIGHT)
    rounded([512, 606, 792, 742], 36, TEAL)
    rounded([196, 712, 500, 858], 44, TEAL)
    rounded([524, 712, 828, 858], 44, TEAL_DARK)
    pts = [(250 + i * 16, 772 + (26 if i % 2 else -26)) for i in range(8)]
    for a, b in zip(pts, pts[1:]):
        line(a[0], a[1], b[0], b[1], (168, 176, 178), 9)
    # Torn cushion kicked sideways, stuffing spilling from the rip.
    polygon([(640, 640), (900, 556), (940, 742), (676, 820)], TEAL_LIGHT)
    line(700, 668, 878, 724, CREAM, 10)
    for i in range(7):
        line(716 + i * 24, 676 + i * 7, 706 + i * 24, 700 + i * 7, INK, 5)
    fluff(210, 548, 0.95, 21)
    fluff(806, 528, 0.9, 22)
    fluff(122, 660, 0.8, 23)
    fluff(918, 626, 0.78, 24)

    # The suspect, sitting proudly in front of the evidence.
    polygon([(700, 800), (872, 846), (828, 916), (664, 862)], GOLD_DARK)
    for i in range(5):
        line(716 + i * 28, 822 + i * 8, 700 + i * 28, 862 + i * 8, BROWN, 5)
    ellipse([330, 540, 694, 924], GOLD)                    # body
    ellipse([404, 612, 620, 900], GOLD_LIGHT, None, 0)     # chest
    rounded([414, 706, 500, 916], 42, GOLD)                # front legs
    rounded([524, 706, 610, 916], 42, GOLD)
    ellipse([398, 884, 516, 944], GOLD_LIGHT)              # paws
    ellipse([508, 884, 626, 944], GOLD_LIGHT)
    for x in (438, 472, 548, 582):
        line(x, 908, x, 932, INK, 5)
    # Raised paw: the oath. "I swear it exploded by itself."
    polygon([(400, 660), (230, 452), (322, 398), (486, 596)], GOLD)
    ellipse([168, 330, 332, 494], GOLD_LIGHT)
    ellipse([216, 408, 288, 468], PINK)
    for cx, cy in [(200, 390), (242, 370), (284, 390)]:
        ellipse([cx - 20, cy - 24, cx + 20, cy + 24], PINK)
    # Head with long ears, sideways eyes and a whistling mouth.
    polygon([(386, 300), (300, 356), (330, 650), (430, 560)], GOLD_DARK)
    polygon([(638, 300), (724, 356), (694, 650), (594, 560)], GOLD_DARK)
    for i in range(4):
        line(352 + i * 16, 420, 366 + i * 16, 580, BROWN, 4)
        line(672 - i * 16, 420, 658 - i * 16, 580, BROWN, 4)
    ellipse([356, 238, 668, 580], GOLD)
    ellipse([398, 392, 626, 562], GOLD_LIGHT)
    ellipse([456, 396, 568, 476], INK, None, 0)            # nose
    ellipse([482, 410, 522, 434], (96, 90, 86), None, 0)
    for cx in (442, 582):                                  # shifty eyes
        ellipse([cx - 42, 322, cx + 42, 406], CREAM)
        disc(cx + 18, 364, 21, INK)
        disc(cx + 25, 356, 7, CREAM)
    line(472, 520, 548, 520, INK, 6)                       # smug smile
    ellipse([548, 492, 592, 536], BROWN)                   # whistle pucker
    polygon([(592, 470), (668, 444), (684, 512), (606, 534)], TEAL)
    # Fluff evidence worn like a wig, plus a scrap of cushion fabric.
    fluff(452, 232, 0.92, 31)
    fluff(586, 248, 0.72, 32)
    polygon([(486, 196), (562, 224), (534, 282), (462, 250)], TEAL)
    fluff(176, 322, 0.55, 33)

    # Innocence, whistled: two music notes drifting away.
    for cx, cy, s in [(842, 392, 1.0), (896, 330, 0.8)]:
        ellipse([cx - 22 * s, cy - 16 * s, cx + 22 * s, cy + 16 * s],
                INK, None, 0)
        line(cx + 20 * s, cy, cx + 20 * s, cy - 74 * s, INK, int(8 * s))
        polygon([(cx + 20 * s, cy - 74 * s), (cx + 58 * s, cy - 58 * s),
                 (cx + 20 * s, cy - 40 * s)], INK, None, 0)
    # Loose stuffing everywhere, including three floor piles.
    rng = random.Random(7)
    for _ in range(26):
        x, y = rng.uniform(40, 984), rng.uniform(110, 740)
        r = rng.uniform(9, 22)
        ellipse([x - r, y - r * 0.62, x + r, y + r * 0.62], CREAM, INK, 4)
    fluff(150, 930, 1.05, 41)
    fluff(512, 962, 1.0, 42)
    fluff(876, 930, 1.05, 43)


def write_png(path):
    raw = b"".join(b"\x00" + bytes(PX[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    scene()
    out = "/output" if os.path.isdir("/output") else "output"
    os.makedirs(out, exist_ok=True)
    size = write_png(os.path.join(out, "entry.png"))
    print(f"wrote {out}/entry.png {W}x{H} {size} bytes")


if __name__ == "__main__":
    main()
