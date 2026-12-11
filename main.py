#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M.

One frame, one joke: the cake pretends it was never touched. A slice
is already served on a plate beside it, crumbs on its face, fork
still warm. The milk stands guard with a flashlight, the pickles and
eggs witness, the clock says three.

Pure standard library: a small signed-distance rasterizer with
analytic anti-aliasing, and a zlib PNG writer. No Pillow in the
grader image, so the entry brings its own drawing.
"""
import math
import os
import struct
import zlib

W = H = 1024
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR") or (
    "/output" if os.path.isdir("/output") else ".")
OUT = os.path.join(OUT_DIR, "entry.png")

INK = (26, 30, 58)
NIGHT = (11, 16, 40)
NIGHT2 = (20, 28, 66)
FRAME = (191, 227, 242)
FRAME_D = (139, 180, 205)
WARM_T = (255, 246, 205)
WARM_B = (255, 226, 160)
SHELF = (240, 250, 255)
PINK = (255, 158, 187)
PINK_D = (244, 114, 158)
CREAM = (255, 240, 214)
CHOCO = (122, 72, 48)
CHERRY = (224, 49, 79)
MILK_BLUE = (84, 160, 255)
PICKLE = (110, 200, 120)
PICKLE_D = (64, 160, 84)
CHEESE = (255, 196, 64)
GOLD = (255, 209, 102)
WHITE = (255, 255, 255)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def blend(self, x, y, color, cov):
        if cov <= 0:
            return
        if len(color) == 4:
            cov *= color[3] / 255.0
        i = (y * W + x) * 3
        if cov >= 1:
            self.px[i:i + 3] = bytes(color[:3])
        else:
            inv = 1 - cov
            self.px[i] = int(color[0] * cov + self.px[i] * inv)
            self.px[i + 1] = int(color[1] * cov + self.px[i + 1] * inv)
            self.px[i + 2] = int(color[2] * cov + self.px[i + 2] * inv)

    def paint(self, bbox, dist_fn, fill, outline=None, width=6, clip=None):
        x0 = max(0, int(math.floor(bbox[0])) - 2)
        y0 = max(0, int(math.floor(bbox[1])) - 2)
        x1 = min(W - 1, int(math.ceil(bbox[2])) + 2)
        y1 = min(H - 1, int(math.ceil(bbox[3])) + 2)
        if clip:
            x0, y0 = max(x0, clip[0]), max(y0, clip[1])
            x1, y1 = min(x1, clip[2]), min(y1, clip[3])
        half = width / 2.0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                d = dist_fn(x + 0.5, y + 0.5)
                if fill is not None:
                    self.blend(x, y, fill, min(1.0, max(0.0, 0.5 - d)))
                if outline is not None:
                    cov = min(1.0, max(0.0, half + 0.5 - abs(d)))
                    self.blend(x, y, outline, cov)

    def rows(self, x0, x1, y0, y1, color_fn):
        for y in range(y0, y1):
            row = bytes(color_fn(y)) * (x1 - x0)
            i = (y * W + x0) * 3
            self.px[i:i + len(row)] = row

    def rr(self, b, r, fill, outline=INK, width=6):
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        hx, hy = (b[2] - b[0]) / 2 - r, (b[3] - b[1]) / 2 - r

        def dist(x, y):
            qx = abs(x - cx) - hx
            qy = abs(y - cy) - hy
            ax, ay = max(qx, 0.0), max(qy, 0.0)
            return math.hypot(ax, ay) + min(max(qx, qy), 0.0) - r
        self.paint(b, dist, fill, outline, width)

    def ell(self, b, fill, outline=INK, width=6, clip=None):
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        rx, ry = (b[2] - b[0]) / 2, (b[3] - b[1]) / 2

        def dist(x, y):
            dx, dy = x - cx, y - cy
            q = math.hypot(dx / rx, dy / ry)
            if q == 0:
                return -min(rx, ry)
            grad = math.hypot(dx / (rx * rx), dy / (ry * ry)) / q
            return (q - 1.0) / grad
        self.paint(b, dist, fill, outline, width, clip=clip)

    def poly(self, p, fill, outline=INK, width=6):
        xs = [q[0] for q in p]
        ys = [q[1] for q in p]
        edges = list(zip(p, p[1:] + [p[0]]))

        def dist(x, y):
            inside = False
            dmin = 1e9
            for (ax, ay), (bx, by) in edges:
                if (ay > y) != (by > y):
                    if x < (bx - ax) * (y - ay) / (by - ay) + ax:
                        inside = not inside
                vx, vy = bx - ax, by - ay
                t = max(0.0, min(1.0, ((x - ax) * vx + (y - ay) * vy) /
                                 (vx * vx + vy * vy or 1)))
                dmin = min(dmin, math.hypot(x - ax - t * vx, y - ay - t * vy))
            return -dmin if inside else dmin
        self.paint([min(xs), min(ys), max(xs), max(ys)], dist,
                   fill, outline, width)

    def line(self, p, fill=INK, width=8):
        for a, b in zip(p, p[1:]):
            vx, vy = b[0] - a[0], b[1] - a[1]
            ln = vx * vx + vy * vy or 1

            def dist(x, y, a=a, vx=vx, vy=vy, ln=ln):
                t = max(0.0, min(1.0, ((x - a[0]) * vx + (y - a[1]) * vy) / ln))
                return math.hypot(x - a[0] - t * vx, y - a[1] - t * vy) \
                    - width / 2.0
            pad = width / 2 + 2
            self.paint([min(a[0], b[0]) - pad, min(a[1], b[1]) - pad,
                        max(a[0], b[0]) + pad, max(a[1], b[1]) + pad],
                       dist, fill)

    def arc(self, b, a0, a1, fill=INK, width=7):
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        rx, ry = (b[2] - b[0]) / 2, (b[3] - b[1]) / 2

        def dist(x, y):
            dx, dy = x - cx, y - cy
            ang = math.degrees(math.atan2(dy, dx)) % 360
            if not (a0 <= ang <= a1):
                return 1e9
            q = math.hypot(dx / rx, dy / ry)
            if q == 0:
                return 1e9
            grad = math.hypot(dx / (rx * rx), dy / (ry * ry)) / q
            return abs(q - 1.0) / grad - width / 2.0
        pad = width / 2 + 2
        self.paint([b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad],
                   dist, fill)

    def eye(self, cx, cy, r=17, look=(0, 0), wide=False):
        self.ell([cx - r, cy - r, cx + r, cy + r], WHITE, width=5)
        pr = r * (0.42 if wide else 0.5)
        px, py = cx + look[0], cy + look[1]
        self.ell([px - pr, py - pr, px + pr, py + pr], INK, outline=None)
        hr = pr * 0.38
        self.ell([px - hr - 3, py - hr - 4, px + hr - 3, py + hr - 4],
                 WHITE, outline=None)

    def shadow(self, cx, cy, rx, ry, alpha=70):
        self.ell([cx - rx, cy - ry, cx + rx, cy + ry],
                 (90, 60, 30, alpha), outline=None)

    def save(self, path):
        raw = bytearray()
        stride = W * 3
        for y in range(H):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]

        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data +
                    struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))
        png = (b"\x89PNG\r\n\x1a\n" +
               chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
               chunk(b"IDAT", zlib.compress(bytes(raw), 6)) +
               chunk(b"IEND", b""))
        with open(path, "wb") as f:
            f.write(png)
        return len(png)


def draw():
    c = Canvas()

    # night background, stars, moon
    c.rows(0, W, 0, H, lambda y: lerp(NIGHT, NIGHT2, y / H))
    for x, y, r in [(60, 300, 4), (95, 560, 3), (55, 800, 4), (130, 120, 3),
                    (960, 90, 3), (70, 950, 3)]:
        c.ell([x - r, y - r, x + r, y + r], (255, 240, 190), outline=None)
    c.ell([905, 45, 975, 115], (255, 238, 180), outline=None)
    c.ell([928, 38, 990, 108], NIGHT, outline=None)

    # open door panel, right
    c.poly([(872, 130), (982, 190), (982, 900), (872, 955)], FRAME_D)
    for jy, col in [(300, CHERRY), (520, PICKLE), (730, CHEESE)]:
        c.rr([905, jy, 958, jy + 95], 14, col)
        c.rr([912, jy - 16, 951, jy + 2], 6, INK)
        c.eye(924, jy + 42, 10, look=(-3, 0))
        c.eye(944, jy + 42, 10, look=(-3, 0))
        c.arc([924, jy + 58, 944, jy + 78], 15, 165, width=5)

    # fridge body + warm interior gradient
    c.rr([150, 70, 880, 965], 42, FRAME, width=8)
    c.rows(188, 842, 105, 925,
           lambda y: lerp(WARM_T, WARM_B, (y - 105) / 820))

    # bulb glow, inside the interior only
    for r, a in [(300, 34), (230, 46), (165, 60), (105, 78)]:
        c.ell([515 - r, 175 - r * 0.66, 515 + r, 175 + r * 0.66],
              (255, 250, 200, a), outline=None, clip=(188, 105, 842, 925))
    c.rr([185, 102, 845, 928], 30, None, outline=FRAME_D, width=5)
    c.ell([488, 118, 542, 168], (255, 252, 220), width=5)
    c.rr([500, 100, 530, 124], 6, INK)

    # shelves
    for sy in (368, 608):
        c.rr([188, sy, 842, sy + 16], 7, SHELF, outline=FRAME_D, width=4)

    # clock: three o'clock, hands bold and unambiguous
    c.ell([212, 158, 338, 284], WHITE, width=8)
    for ang in range(0, 360, 30):
        x1 = 275 + 50 * math.sin(math.radians(ang))
        y1 = 221 - 50 * math.cos(math.radians(ang))
        x2 = 275 + 58 * math.sin(math.radians(ang))
        y2 = 221 - 58 * math.cos(math.radians(ang))
        c.line([(x1, y1), (x2, y2)], width=5)
    c.line([(275, 221), (275, 176)], width=10)           # minute: up
    c.line([(275, 221), (318, 221)], fill=CHERRY, width=12)  # hour: three
    c.ell([266, 212, 284, 230], INK, outline=None)

    # eggs peeking from their carton, top shelf
    c.shadow(715, 372, 115, 13)
    for ex in (648, 700, 752, 800):
        c.ell([ex - 27, 252, ex + 27, 322], WHITE, width=5)
        c.eye(ex - 11, 292, 10, look=(-3, 3))
        c.eye(ex + 11, 292, 10, look=(-3, 3))
    c.rr([612, 308, 828, 372], 12, (214, 178, 132))
    c.arc([688, 330, 742, 362], 10, 170, width=6)

    # jam jar beside the clock, also watching
    c.shadow(445, 372, 55, 10)
    c.rr([402, 272, 488, 368], 16, (255, 120, 140))
    c.rr([410, 250, 480, 276], 8, INK)
    c.eye(428, 316, 12, look=(4, 4))
    c.eye(462, 316, 12, look=(4, 4))
    c.ell([438, 336, 454, 352], INK, outline=None)

    # milk carton on guard duty, middle shelf left
    c.shadow(292, 612, 82, 13)
    c.poly([(228, 448), (292, 398), (356, 448)], WHITE)
    c.rr([228, 448, 356, 608], 14, WHITE)
    c.rows(232, 352, 520, 562, lambda y: MILK_BLUE)
    # guard cap perched on the carton peak, roof fold stays visible
    c.line([(292, 398), (292, 448)], fill=FRAME_D, width=5)
    c.arc([252, 384, 332, 436], 180, 360, fill=INK, width=20)
    c.line([(246, 414), (338, 414)], width=11)
    c.ell([280, 404, 304, 428], GOLD, width=4)
    c.eye(266, 491, 15, look=(6, 2))
    c.eye(318, 491, 15, look=(6, 2))
    c.line([(248, 466), (282, 476)], width=7)    # determined brows
    c.line([(336, 466), (302, 476)], width=7)
    c.line([(278, 578), (308, 578)], width=7)
    # arm + flashlight
    c.line([(352, 540), (402, 512)], width=13)
    c.poly([(398, 492), (448, 506), (448, 540), (398, 532)], INK)
    c.ell([436, 502, 456, 544], GOLD, width=5)

    # pickle jar witness, middle shelf right
    c.shadow(752, 612, 78, 13)
    c.rr([688, 442, 816, 608], 20, (190, 235, 195))
    for px, py in [(722, 520), (758, 545), (788, 515)]:
        c.ell([px - 17, py - 42, px + 17, py + 42], PICKLE,
              outline=PICKLE_D, width=4)
    c.rr([700, 416, 804, 448], 9, INK)
    c.eye(728, 492, 15, look=(-5, 4), wide=True)
    c.eye(776, 492, 15, look=(-5, 4), wide=True)
    c.ell([742, 516, 764, 542], INK, outline=None)   # gasp
    c.line([(692, 548), (632, 596)], width=13)       # pointing at cake
    c.ell([618, 588, 644, 614], PICKLE, width=5)

    # flashlight beam onto the cake
    c.poly([(450, 508), (712, 682), (612, 884), (452, 542)],
           (255, 220, 90, 185), outline=None)

    # the cake: focal point, pretending innocence
    c.shadow(505, 902, 255, 26, alpha=85)
    c.ell([252, 862, 758, 922], WHITE, width=6)       # plate
    c.ell([278, 598, 732, 900], PINK, width=8)        # body
    for fx, fr in [(352, 30), (414, 40), (484, 44), (554, 40), (618, 30)]:
        c.ell([fx - fr, 586, fx + fr, 586 + fr * 1.7], PINK_D, outline=None)
    c.arc([278, 598, 732, 900], 180, 360, fill=INK, width=8)
    # missing wedge, cut open to the layers
    cx, cy = 505, 749
    wedge = [(cx, cy)]
    for ang in range(-38, 39, 6):
        wedge.append((cx + 222 * math.cos(math.radians(ang)),
                      cy + 146 * math.sin(math.radians(ang))))
    c.poly(wedge, CREAM, width=7)
    for ly in (716, 782):
        c.line([(578, ly), (670, ly)], fill=CHOCO, width=10)
    # cherries, one fallen
    for chx, chy in [(368, 606), (448, 588), (528, 588), (606, 606)]:
        c.line([(chx, chy - 16), (chx + 12, chy - 34)], fill=PICKLE_D,
               width=6)
        c.ell([chx - 19, chy - 19, chx + 19, chy + 19], CHERRY, width=5)
        c.ell([chx - 10, chy - 12, chx - 1, chy - 3], WHITE, outline=None)
    c.ell([318, 856, 350, 888], CHERRY, width=5)
    # halo, worn at a guilty angle
    c.ell([412, 520, 532, 554], None, outline=GOLD, width=10)
    # face: eyes shut, whistling, crumbs give it away
    c.arc([372, 712, 428, 752], 15, 165, width=9)
    c.arc([458, 712, 514, 752], 15, 165, width=9)
    c.line([(378, 700), (420, 692)], width=7)
    c.line([(466, 692), (508, 700)], width=7)
    c.ell([432, 772, 458, 798], WHITE, width=6)       # whistle mouth
    c.ell([352, 756, 396, 784], (255, 130, 160, 150), outline=None)
    for bx, by, br in [(470, 800, 6), (492, 818, 5), (452, 824, 4),
                       (512, 798, 4)]:
        c.ell([bx - br, by - br, bx + br, by + br], CHOCO, outline=None)
    # sweat drop
    c.poly([(648, 640), (632, 678), (664, 678)], MILK_BLUE, width=5)
    c.ell([632, 664, 664, 696], MILK_BLUE, width=5)
    c.line([(292, 760), (232, 712)], width=13)        # shrugging arm

    # the served slice on its own plate, front right: the evidence
    c.shadow(782, 910, 105, 16, alpha=85)
    c.ell([684, 878, 884, 928], WHITE, width=6)
    c.poly([(708, 886), (860, 886), (824, 800), (744, 800)], CREAM, width=7)
    c.line([(724, 852), (844, 852)], fill=CHOCO, width=11)
    c.line([(736, 824), (832, 824)], fill=PINK_D, width=11)
    c.ell([736, 782, 832, 818], PINK, width=6)
    c.ell([766, 752, 802, 788], CHERRY, width=5)
    # fork beside the slice
    c.line([(668, 918), (716, 862)], fill=(150, 160, 180), width=9)
    for fx in (-12, 0, 12):
        c.line([(716 + fx, 862), (728 + fx, 832)],
               fill=(150, 160, 180), width=6)
    for bx, by, br in [(640, 906, 6), (612, 918, 5), (664, 928, 4)]:
        c.ell([bx - br, by - br, bx + br, by + br], CHOCO, outline=None)

    # fridge frame over the interior edges, handle
    c.rr([150, 70, 880, 965], 42, None, width=9)
    c.line([(852, 300), (852, 470)], fill=FRAME_D, width=15)

    print(OUT, c.save(OUT))


if __name__ == "__main__":
    draw()
