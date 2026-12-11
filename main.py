#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M.

One frame, one joke: the cake pretends it was never touched. A slice
is already served on a plate beside it, crumbs on its face, fork
still warm. The milk stands guard with a flashlight, the pickles and
eggs witness, the clock says three. Drawn with Pillow at 3x and
downscaled, so edges stay clean at thumbnail size.
"""
import math
import os

from PIL import Image, ImageDraw

S = 3                      # supersample factor
W = H = 1024
OUT = "/output/entry.png" if os.path.isdir("/output") else "entry.png"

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
        self.img = Image.new("RGB", (W * S, H * S), NIGHT)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def box(self, b):
        return [v * S for v in b]

    def pts(self, p):
        return [(x * S, y * S) for x, y in p]

    def rr(self, b, r, fill, outline=INK, width=6):
        self.d.rounded_rectangle(self.box(b), r * S, fill=fill,
                                 outline=outline, width=width * S)

    def ell(self, b, fill, outline=INK, width=6):
        self.d.ellipse(self.box(b), fill=fill, outline=outline,
                       width=width * S)

    def poly(self, p, fill, outline=INK, width=6):
        self.d.polygon(self.pts(p), fill=fill)
        if outline:
            self.d.line(self.pts(p + [p[0]]), fill=outline,
                        width=width * S, joint="curve")

    def line(self, p, fill=INK, width=8):
        self.d.line(self.pts(p), fill=fill, width=width * S, joint="curve")
        for x, y in (p[0], p[-1]):
            r = width / 2
            self.d.ellipse(self.box([x - r, y - r, x + r, y + r]), fill=fill)

    def arc(self, b, a0, a1, fill=INK, width=7):
        self.d.arc(self.box(b), a0, a1, fill=fill, width=width * S)

    def eye(self, cx, cy, r=17, look=(0, 0), wide=False):
        self.ell([cx - r, cy - r, cx + r, cy + r], WHITE, width=5)
        pr = r * (0.42 if wide else 0.5)
        px, py = cx + look[0], cy + look[1]
        self.ell([px - pr, py - pr, px + pr, py + pr], INK, outline=None)
        hr = pr * 0.38
        self.ell([px - hr - 3, py - hr - 4, px + hr - 3, py + hr - 4],
                 WHITE, outline=None)

    def shadow(self, cx, cy, rx, ry, alpha=70):
        self.d.ellipse(self.box([cx - rx, cy - ry, cx + rx, cy + ry]),
                       fill=(90, 60, 30, alpha))


def draw():
    c = Canvas()
    d = c.d

    # night background, stars, moon
    for y in range(H):
        d.line([(0, y * S), (W * S, y * S)], fill=lerp(NIGHT, NIGHT2, y / H))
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
    for i in range(0, 820, 4):
        y = 105 + i
        d.rectangle([188 * S, y * S, 842 * S, (y + 4) * S],
                    fill=lerp(WARM_T, WARM_B, i / 820))
    c.rr([185, 102, 845, 928], 30, None, outline=FRAME_D, width=5)

    # bulb glow, clipped to the interior
    glow = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for r, a in [(300, 34), (230, 46), (165, 60), (105, 78)]:
        gd.ellipse(c.box([515 - r, 175 - r * 0.66, 515 + r, 175 + r * 0.66]),
                   fill=(255, 250, 200, a))
    mask = Image.new("L", (W * S, H * S), 0)
    ImageDraw.Draw(mask).rounded_rectangle(c.box([185, 102, 845, 928]),
                                           30 * S, fill=255)
    c.img.paste(Image.alpha_composite(c.img.convert("RGBA"), glow),
                (0, 0), mask)
    c.d = ImageDraw.Draw(c.img, "RGBA")
    d = c.d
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
    c.line([(275, 221), (275, 176)], width=10)          # minute: up
    c.line([(275, 221), (318, 221)], fill=CHERRY, width=12)  # hour: three
    c.ell([266, 212, 284, 230], INK, outline=None)

    # eggs peeking from their carton, top shelf
    c.shadow(715, 372, 115, 13)
    for i, ex in enumerate((648, 700, 752, 800)):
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
    c.d.rectangle(c.box([228, 520, 356, 562]), fill=MILK_BLUE)
    # guard cap perched on the carton peak, roof fold stays visible
    c.line([(292, 398), (292, 448)], fill=FRAME_D, width=5)
    c.arc([252, 384, 332, 436], 180, 360, fill=INK, width=20)
    c.line([(246, 414), (338, 414)], width=11)
    c.ell([280, 404, 304, 428], GOLD, width=4)
    c.eye(266, 491, 15, look=(6, 2))
    c.eye(318, 491, 15, look=(6, 2))
    c.line([(248, 466), (282, 476)], width=7)   # determined brows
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
        c.ell([px - 17, py - 42, px + 17, py + 42], PICKLE, outline=PICKLE_D,
              width=4)
    c.rr([700, 416, 804, 448], 9, INK)
    c.eye(728, 492, 15, look=(-5, 4), wide=True)
    c.eye(776, 492, 15, look=(-5, 4), wide=True)
    c.ell([742, 516, 764, 542], INK, outline=None)   # gasp
    c.line([(692, 548), (632, 596)], width=13)       # pointing at cake
    c.ell([618, 588, 644, 614], PICKLE, width=5)

    # flashlight beam onto the cake
    d.polygon(c.pts([(450, 508), (712, 682), (612, 884), (452, 542)]),
              fill=(255, 232, 130, 150))

    # the cake: focal point, pretending innocence
    c.shadow(505, 902, 255, 26, alpha=85)
    c.ell([252, 862, 758, 922], WHITE, width=6)       # plate
    c.ell([278, 598, 732, 900], PINK, width=8)        # body
    # frosting drips along the top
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
        c.line([(chx, chy - 16), (chx + 12, chy - 34)], fill=PICKLE_D, width=6)
        c.ell([chx - 19, chy - 19, chx + 19, chy + 19], CHERRY, width=5)
        c.ell([chx - 10, chy - 12, chx - 1, chy - 3], WHITE, outline=None)
    c.ell([318, 856, 350, 888], CHERRY, width=5)
    # halo, worn at a guilty angle
    c.d.ellipse(c.box([412, 520, 532, 554]), outline=GOLD + (255,),
                width=13 * S)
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
    # shrugging arms
    c.line([(292, 760), (232, 712)], width=13)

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

    img = c.img.resize((W, H), Image.LANCZOS)
    img.save(OUT, optimize=True)
    print(OUT, os.path.getsize(OUT))


if __name__ == "__main__":
    draw()
