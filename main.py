#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M.

A program that draws one PNG: inside a glowing fridge at night, the
leftovers hold a secret meeting around a pizza while the cake — one
slice already missing, crumbs on its face — pretends it was never
touched. The milk carton stands guard with a flashlight.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
OUT = "/output/entry.png" if os.path.isdir("/output") else "entry.png"

INK = (24, 28, 52)
NIGHT = (13, 18, 44)
GLOW = (255, 244, 190)
FRIDGE = (214, 232, 244)
FRIDGE_D = (150, 184, 210)
SHELF = (238, 248, 255)


def font(size, bold=True):
    names = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    ]
    for n in names:
        if os.path.exists(n):
            return ImageFont.truetype(n, size)
    return ImageFont.load_default()


def rr(d, box, r, **kw):
    d.rounded_rectangle(box, radius=r, **kw)


def eyes(d, cx, cy, gap=26, r=9, look=(0, 0), guilty=False):
    for s in (-1, 1):
        ex = cx + s * gap
        d.ellipse([ex - r - 7, cy - r - 9, ex + r + 7, cy + r + 9],
                  fill=(255, 255, 255), outline=INK, width=4)
        d.ellipse([ex + look[0] - r, cy + look[1] - r,
                   ex + look[0] + r, cy + look[1] + r], fill=INK)
        if guilty:  # raised worried brows
            d.line([ex - 16, cy - 30, ex + 14, cy - 38], fill=INK, width=6)


def mouth(d, cx, cy, kind="smile", w=44):
    if kind == "smile":
        d.arc([cx - w // 2, cy - 16, cx + w // 2, cy + 22], 15, 165,
              fill=INK, width=6)
    elif kind == "o":
        d.ellipse([cx - 11, cy - 12, cx + 11, cy + 14], fill=INK)
    elif kind == "flat":  # pretending nothing happened
        d.line([cx - w // 2, cy, cx + w // 2, cy], fill=INK, width=6)
    elif kind == "grin":
        d.pieslice([cx - w // 2, cy - 18, cx + w // 2, cy + 26], 0, 180,
                   fill=(120, 40, 40), outline=INK, width=4)
        d.rectangle([cx - w // 2 + 4, cy, cx + w // 2 - 4, cy + 9],
                    fill=(255, 255, 255))


def arms(d, x1, y1, x2, y2, w=13):
    d.line([x1, y1, x2, y2], fill=INK, width=w)
    d.ellipse([x2 - 11, y2 - 11, x2 + 11, y2 + 11], fill=INK)


def main():
    img = Image.new("RGB", (W, H), NIGHT)
    d = ImageDraw.Draw(img, "RGBA")

    # stars + moon outside the fridge glow
    for x, y, r in [(70, 80, 5), (150, 160, 4), (940, 90, 5), (880, 190, 4),
                    (60, 300, 4), (960, 330, 4), (120, 880, 4), (920, 860, 5)]:
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 240, 180))
    d.ellipse([856, 52, 936, 132], fill=(250, 240, 200))
    d.ellipse([886, 40, 956, 124], fill=NIGHT)

    # clock: 3:00
    d.ellipse([52, 52, 172, 172], fill=(255, 255, 255), outline=INK, width=8)
    d.line([112, 112, 112, 74], fill=INK, width=9)          # minute hand up
    d.line([112, 112, 146, 112], fill=(220, 60, 60), width=9)  # hour hand at 3
    d.ellipse([104, 104, 120, 120], fill=INK)

    # fridge body, door swung open on the right
    rr(d, [196, 96, 828, 964], 36, fill=FRIDGE, outline=INK, width=10)
    rr(d, [228, 128, 796, 932], 24, fill=(255, 250, 220), outline=FRIDGE_D, width=6)
    # warm light spilling from the top lamp
    d.polygon([(300, 150), (724, 150), (796, 932), (228, 932)],
              fill=(255, 236, 160, 70))
    rr(d, [452, 138, 572, 172], 14, fill=GLOW, outline=INK, width=5)

    # open door with jars
    d.polygon([(828, 120), (972, 196), (972, 900), (828, 940)],
              fill=(188, 216, 236), outline=INK, width=8)
    for i, (jy, col) in enumerate([(300, (230, 90, 90)), (470, (120, 200, 120)),
                                   (640, (250, 190, 80))]):
        jx = 872
        rr(d, [jx, jy, jx + 62, jy + 96], 12, fill=col, outline=INK, width=5)
        d.rectangle([jx + 4, jy - 18, jx + 58, jy], fill=(90, 90, 110),
                    outline=INK, width=4)
        eyes(d, jx + 31, jy + 42, gap=15, r=5, look=(-4, 0))
        mouth(d, jx + 31, jy + 70, "o" if i == 1 else "smile", 26)

    shelves = [392, 648, 900]
    for sy in shelves:
        d.rectangle([228, sy, 796, sy + 16], fill=SHELF, outline=FRIDGE_D, width=4)

    # ---- top shelf: milk guard + eggs + cheese ----
    # milk carton with flashlight
    mx, my = 300, 196
    d.polygon([(mx, my + 60), (mx + 55, my), (mx + 110, my + 60)],
              fill=(240, 90, 90), outline=INK, width=6)
    rr(d, [mx, my + 56, mx + 110, my + 196], 8, fill=(255, 255, 255),
       outline=INK, width=6)
    d.rectangle([mx, my + 120, mx + 110, my + 152], fill=(90, 160, 240))
    eyes(d, mx + 55, my + 96, gap=24, r=8, look=(6, 2))
    mouth(d, mx + 55, my + 172, "flat", 36)
    arms(d, mx + 108, my + 130, mx + 168, my + 104)       # holds flashlight
    d.polygon([(mx + 160, my + 88), (mx + 196, my + 100),
               (mx + 196, my + 124), (mx + 160, my + 120)],
              fill=(70, 70, 90), outline=INK, width=4)
    d.polygon([(mx + 196, my + 96), (700, 470), (700, 620), (mx + 196, my + 128)],
              fill=(255, 240, 150, 90))                    # beam onto meeting

    # egg carton, eggs peeking
    ex, ey = 520, 300
    for i in range(4):
        cx = ex + 34 + i * 62
        d.ellipse([cx - 26, ey - 58, cx + 26, ey + 12], fill=(255, 250, 235),
                   outline=INK, width=5)
        eyes(d, cx, ey - 26, gap=11, r=4, look=(0, 3))
    rr(d, [ex, ey, ex + 272, ey + 92], 10, fill=(210, 180, 140),
       outline=INK, width=6)
    mouth(d, ex + 136, ey + 52, "grin", 60)

    # ---- middle shelf: THE MEETING around a pizza ----
    # pizza "map" on the shelf
    px, py = 512, 600
    d.ellipse([px - 190, py - 52, px + 190, py + 52], fill=(245, 200, 110),
              outline=INK, width=7)
    d.ellipse([px - 162, py - 40, px + 162, py + 40], fill=(250, 220, 130))
    for dx, dy in [(-90, -12), (0, 14), (90, -14), (-40, 20), (55, 18)]:
        d.ellipse([px + dx - 22, py + dy - 13, px + dx + 22, py + dy + 13],
                  fill=(205, 70, 60), outline=INK, width=3)
    d.line([px - 150, py, px + 150, py], fill=(200, 150, 80), width=5)

    # leftover containers leaning in, pointing at the pizza
    def tub(cx, base, col, label_col, look, mkind, point_to):
        rr(d, [cx - 78, base - 128, cx + 78, base], 16, fill=col,
           outline=INK, width=6)
        rr(d, [cx - 88, base - 152, cx + 88, base - 118], 12, fill=label_col,
           outline=INK, width=6)
        eyes(d, cx, base - 74, gap=26, r=8, look=look)
        mouth(d, cx, base - 34, mkind, 42)
        arms(d, cx + (70 if point_to > cx else -70), base - 60,
             point_to, base - 18)

    tub(330, 648, (170, 220, 250), (90, 160, 240), (6, 4), "grin", 452)
    tub(694, 648, (255, 205, 170), (240, 140, 80), (-6, 4), "o", 572)

    # pickle jar chairing the meeting, tiny gavel (spoon)
    jx, jy = 512, 452
    rr(d, [jx - 52, jy, jx + 52, jy + 104], 14, fill=(150, 220, 150),
       outline=INK, width=6)
    d.rectangle([jx - 56, jy - 22, jx + 56, jy + 2], fill=(90, 90, 110),
                outline=INK, width=5)
    for dx in (-26, 0, 26):
        rr(d, [jx + dx - 13, jy + 52, jx + dx + 13, jy + 96], 12,
           fill=(70, 160, 80), outline=INK, width=3)
    eyes(d, jx, jy + 34, gap=20, r=7, look=(0, 2))
    mouth(d, jx, jy + 62, "smile", 34)
    arms(d, jx + 50, jy + 44, jx + 104, jy - 6)
    d.line([jx + 104, jy - 6, jx + 128, jy - 44], fill=(160, 160, 175), width=9)
    d.ellipse([jx + 112, jy - 66, jx + 146, jy - 34], fill=(200, 205, 220),
              outline=INK, width=4)

    # speech bubble: the plan
    bx, by = 640, 420
    rr(d, [bx, by, bx + 150, by + 64], 26, fill=(255, 255, 255),
       outline=INK, width=5)
    d.polygon([(bx + 18, by + 58), (bx - 16, by + 92), (bx + 52, by + 62)],
              fill=(255, 255, 255), outline=INK, width=4)
    d.text((bx + 75, by + 32), "3 A.M.!", font=font(34), fill=INK, anchor="mm")

    # ---- bottom shelf: the cake, one slice gone, acting innocent ----
    cx, base = 400, 900
    # plate
    d.ellipse([cx - 190, base - 26, cx + 190, base + 22], fill=(255, 255, 255),
              outline=INK, width=6)
    # cake body with a wedge cut out on the right
    d.pieslice([cx - 165, base - 215, cx + 165, base + 15], 38, 322,
               fill=(255, 170, 200), outline=INK, width=7)
    d.pieslice([cx - 165, base - 215, cx + 165, base + 15], 38, 322,
               outline=INK, width=7)
    # cut faces showing layers
    for ang in (38, 322):
        x2 = cx + 165 * math.cos(math.radians(ang))
        y2 = (base - 100) + 115 * math.sin(math.radians(ang))
        d.line([cx, base - 100, x2, y2], fill=INK, width=6)
    d.polygon([(cx, base - 100),
               (cx + 130, base - 29), (cx + 130, base - 171)],
              fill=(255, 240, 210))
    for yy in (-140, -100, -60):
        d.line([cx + 8, base + yy, cx + 126, base + yy + (38 if yy < -100 else -38) // 2],
               fill=(240, 150, 180), width=7)
    # icing drips + cherries on top edge
    for i, dx in enumerate(range(-140, 60, 40)):
        d.ellipse([cx + dx - 16, base - 196, cx + dx + 16, base - 158],
                  fill=(255, 255, 255), outline=INK, width=3)
        d.ellipse([cx + dx - 11, base - 214, cx + dx + 11, base - 192],
                  fill=(220, 40, 70), outline=INK, width=3)
    # guilty face, looking away from the missing slice
    eyes(d, cx - 55, base - 118, gap=28, r=9, look=(-7, -2), guilty=True)
    mouth(d, cx - 55, base - 76, "flat", 40)
    # crumbs on its face / plate
    for dx, dy in [(-118, -64), (-96, -48), (60, -6), (110, 2), (150, -12)]:
        d.ellipse([cx + dx - 7, base + dy - 6, cx + dx + 7, base + dy + 6],
                  fill=(190, 130, 70), outline=INK, width=2)
    # the incriminating fork, still on the plate
    d.line([cx + 118, base - 2, cx + 168, base - 44], fill=(120, 125, 145), width=8)
    for t in (-9, 0, 9):
        d.line([cx + 168 + t, base - 44, cx + 178 + t, base - 66],
               fill=(120, 125, 145), width=5)
    arms(d, cx - 150, base - 90, cx - 196, base - 150)   # shrug
    arms(d, cx + 96, base - 60, cx + 150, base - 118)

    # carrot witness pointing at the cake
    kx, ky = 700, 900
    d.polygon([(kx - 42, ky - 190), (kx + 42, ky - 190), (kx, ky - 6)],
              fill=(250, 140, 50), outline=INK, width=6)
    for dx, dy in [(-24, -238), (0, -250), (24, -238)]:
        d.line([kx, ky - 190, kx + dx, ky + dy + 190], fill=(70, 180, 90), width=11)
    eyes(d, kx, ky - 140, gap=20, r=7, look=(-6, 0))
    mouth(d, kx, ky - 104, "o", 30)
    arms(d, kx - 30, ky - 110, kx - 104, ky - 130)       # pointing at cake

    # caption-free: a small "shhh" from the milk is enough; keep frame clean
    img.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT}: {os.path.getsize(OUT)} bytes")


if __name__ == "__main__":
    main()
