#!/usr/bin/env python3
"""Half Past Roost -- a sleepy owl barista's first latte art.

Entry for make.fun's "Brewed to Perfection: A Sleepy Owl Barista's First
Latte Art". The program draws one 1024x1024 picture with Pillow and writes
it to $MAKEFUN_OUTPUT_DIR/entry.png (falling back to /output/entry.png).

Three original concepts were drafted for this final-round polish:

1. "Half Past Roost" (CHOSEN): the tiny owl stands on a stack of cookbooks
   to reach the counter, leaning her whole body into the pour. A huge mug
   fills the lower-right foreground so the crooked heart -- one lobe
   bloated, the other a shy nub, the point kicked sideways -- reads at a
   glance. One eye is half-shut, a sleep bubble swells at her beak, and
   three Z's drift up past her ruffled ear tufts. A wall clock stuck at
   5:58 explains everything. Clearest subject, biggest gag, warmest charm.
2. "The 6 A.M. Lean": owl nearly horizontal, pitcher slipping from her
   wing, milk splashing the counter. Rejected: the splash and tilt made
   the heart hard to read, and clarity is judged ahead of chaos.
3. "One Eye on the Pour": extreme close-up of the face with the mug small
   in a corner. Rejected: the crooked heart -- the comedic payoff --
   shrank to a detail, and a detail cannot carry the joke.

The scene is drawn at twice final size and downscaled, so every edge is
smooth. No randomness, no network, no fonts: the Z's and the clock hands
are plain geometry, so two runs produce byte-identical output.
"""

import math
import os

from PIL import Image, ImageDraw

S = 2  # supersampling factor; final picture is 1024x1024
W = H = 1024 * S


def sc(points):
    """Scale a flat [x, y, x, y, ...] list from design units to pixels."""
    return [v * S for v in points]


def ellipse(d, box, **kw):
    d.ellipse(sc(box), **kw)


def rrect(d, box, radius, **kw):
    d.rounded_rectangle(sc(box), radius=radius * S, **kw)


def poly(d, points, **kw):
    d.polygon([(x * S, y * S) for x, y in points], **kw)


def line(d, points, width=4, **kw):
    d.line([(x * S, y * S) for x, y in points], width=int(width * S),
           joint="curve", **kw)


def arc(d, box, start, end, width=4, **kw):
    d.arc(sc(box), start, end, width=int(width * S), **kw)


# Palette: dawn cafe -- peach wall, honey wood, teal ceramic, cocoa owl.
WALL = (250, 226, 196)
WALL_LOW = (243, 205, 165)
WOOD = (166, 106, 64)
WOOD_DARK = (128, 76, 42)
TEAL = (38, 138, 140)
TEAL_DARK = (24, 102, 108)
CREAM = (255, 248, 232)
COFFEE = (96, 54, 32)
COFFEE_TOP = (122, 72, 40)
FOAM = (250, 236, 205)
OWL = (146, 96, 62)
OWL_DARK = (112, 70, 44)
OWL_LIGHT = (222, 184, 140)
BELLY = (246, 226, 192)
APRON = (196, 74, 62)
APRON_DARK = (160, 54, 46)
INK = (58, 38, 28)
GOLD = (240, 178, 84)
BLUSH = (244, 150, 130)
STEEL = (196, 204, 210)
STEEL_DARK = (140, 150, 158)


def draw_room(d):
    """Peach wall, round sunrise window, shelf of cups, wooden counter."""
    d.rectangle([0, 0, W, H], fill=WALL)
    d.rectangle(sc([0, 700, 1024, 1024]), fill=WALL_LOW)
    # Round window, top right, with a just-risen sun.
    ellipse(d, [688, 52, 972, 336], fill=(255, 214, 150), outline=WOOD_DARK, width=10 * S)
    ellipse(d, [716, 80, 944, 308], fill=(255, 236, 196))
    ellipse(d, [782, 168, 878, 264], fill=(255, 176, 92))          # sun
    poly(d, [(716, 308), (800, 238), (872, 292), (944, 246), (944, 308)],
         fill=(232, 160, 110))                                     # hills
    line(d, [(830, 80), (830, 308)], width=7, fill=WOOD_DARK)
    line(d, [(716, 194), (944, 194)], width=7, fill=WOOD_DARK)
    # Shelf with two spare cups and a jam jar, top left.
    rrect(d, [40, 150, 300, 170], 8, fill=WOOD)
    rrect(d, [40, 170, 300, 182], 6, fill=WOOD_DARK)
    for x, colour in [(70, TEAL), (146, APRON)]:
        rrect(d, [x, 100, x + 56, 150], 10, fill=colour)
        arc(d, [x + 44, 108, x + 78, 142], -80, 80, width=7, fill=colour)
    rrect(d, [228, 88, 278, 150], 10, fill=(214, 120, 90))
    rrect(d, [224, 76, 282, 92], 6, fill=GOLD)
    # Wall clock stuck at 5:58 -- two minutes before the shift, and it shows.
    ellipse(d, [392, 66, 512, 186], fill=CREAM, outline=WOOD_DARK, width=9 * S)
    for i in range(12):
        a = math.radians(i * 30)
        x1, y1 = 452 + 44 * math.sin(a), 126 - 44 * math.cos(a)
        x2, y2 = 452 + 52 * math.sin(a), 126 - 52 * math.cos(a)
        line(d, [(x1, y1), (x2, y2)], width=4, fill=INK)
    line(d, [(452, 126), (452 - 30, 126 + 14)], width=8, fill=INK)   # hour ~6
    line(d, [(452, 126), (452 - 8, 126 - 44)], width=6, fill=APRON)  # minute 58
    ellipse(d, [444, 118, 460, 134], fill=INK)
    # Counter the mug sits on.
    d.rectangle(sc([0, 884, 1024, 1024]), fill=WOOD)
    d.rectangle(sc([0, 884, 1024, 908]), fill=WOOD_DARK)
    for x in range(60, 1024, 150):
        line(d, [(x, 930), (x + 90, 930)], width=5, fill=WOOD_DARK)


def draw_books(d):
    """The cookbook stack the tiny owl stands on to reach the counter."""
    books = [(150, 824, 420, 884, TEAL_DARK), (172, 768, 404, 826, APRON),
             (196, 716, 388, 770, (92, 110, 168))]
    for x1, y1, x2, y2, colour in books:
        rrect(d, [x1, y1, x2, y2], 10, fill=colour)
        rrect(d, [x1 + 14, y1 + 10, x2 - 14, y2 - 10], 6, fill=CREAM)
        line(d, [(x1 + 30, (y1 + y2) // 2), (x2 - 60, (y1 + y2) // 2)],
             width=5, fill=colour)


def draw_owl(d):
    """The barista herself: ruffled, half-asleep, leaning into the pour."""
    cx, cy = 300, 470  # body centre; she leans right, toward the mug
    # Tail feathers poking out behind, left.
    for dx, dy in [(-118, 150), (-138, 108), (-128, 66)]:
        poly(d, [(cx - 70, cy + 130), (cx + dx, cy + dy + 60),
                 (cx - 40, cy + 90)], fill=OWL_DARK)
    # Body: a plump teardrop, wider at the bottom.
    ellipse(d, [cx - 148, cy - 190, cx + 152, cy + 252], fill=OWL)
    ellipse(d, [cx - 108, cy - 60, cx + 112, cy + 238], fill=BELLY)
    # Belly scallops, three soft rows.
    for row, y in enumerate((cy + 60, cy + 112, cy + 164)):
        for i in range(4 - row):
            x = cx - 66 + i * 44 + row * 22
            arc(d, [x, y, x + 40, y + 30], 15, 165, width=5, fill=OWL_LIGHT)
    # Ruffled ear tufts: three spikes each side, one flopped over.
    poly(d, [(cx - 118, cy - 150), (cx - 168, cy - 238), (cx - 78, cy - 196)],
         fill=OWL_DARK)
    poly(d, [(cx - 84, cy - 178), (cx - 108, cy - 268), (cx - 40, cy - 204)],
         fill=OWL)
    poly(d, [(cx + 118, cy - 150), (cx + 176, cy - 216), (cx + 82, cy - 198)],
         fill=OWL_DARK)
    poly(d, [(cx + 84, cy - 182), (cx + 148, cy - 244), (cx + 128, cy - 168)],
         fill=OWL)  # the flopped one
    # Stray ruffled feathers on the crown.
    for x, tilt in [(cx - 40, -16), (cx, 4), (cx + 42, 20)]:
        line(d, [(x, cy - 196), (x + tilt, cy - 238)], width=9, fill=OWL_DARK)
    # Face disc: two overlapping cream circles, classic owl heart-mask.
    ellipse(d, [cx - 118, cy - 188, cx + 6, cy - 52], fill=OWL_LIGHT)
    ellipse(d, [cx - 6, cy - 188, cx + 118, cy - 52], fill=OWL_LIGHT)
    ellipse(d, [cx - 104, cy - 176, cx - 6, cy - 66], fill=CREAM)
    ellipse(d, [cx + 6, cy - 176, cx + 104, cy - 66], fill=CREAM)
    # Left eye: half-shut, a heavy lid over a sliver of eye.
    ellipse(d, [cx - 84, cy - 150, cx - 28, cy - 94], fill=INK)
    ellipse(d, [cx - 70, cy - 140, cx - 54, cy - 124], fill=CREAM)
    poly(d, [(cx - 90, cy - 156), (cx - 22, cy - 156), (cx - 26, cy - 122),
             (cx - 56, cy - 112), (cx - 86, cy - 122)], fill=OWL_LIGHT)
    line(d, [(cx - 88, cy - 124), (cx - 56, cy - 113), (cx - 24, cy - 124)],
         width=6, fill=OWL_DARK)
    # Right eye: open, but drooping, aimed down at the pour.
    ellipse(d, [cx + 30, cy - 148, cx + 86, cy - 92], fill=INK)
    ellipse(d, [cx + 52, cy - 128, cx + 70, cy - 110], fill=CREAM)
    arc(d, [cx + 24, cy - 162, cx + 92, cy - 104], 190, 345, width=8,
        fill=OWL_DARK)
    # Sleepy brows, angled like little roofs.
    line(d, [(cx - 92, cy - 168), (cx - 30, cy - 158)], width=8, fill=OWL_DARK)
    line(d, [(cx + 28, cy - 158), (cx + 92, cy - 170)], width=8, fill=OWL_DARK)
    # Tiny beak, slightly open with effort.
    poly(d, [(cx - 16, cy - 96), (cx + 16, cy - 96), (cx, cy - 68)],
         fill=(240, 150, 60))
    line(d, [(cx - 16, cy - 96), (cx + 16, cy - 96)], width=5, fill=INK)
    # Sleep bubble swelling at the beak's corner.
    ellipse(d, [cx + 14, cy - 92, cx + 52, cy - 54],
            fill=(205, 232, 245), outline=(150, 196, 220), width=4 * S)
    ellipse(d, [cx + 22, cy - 86, cx + 36, cy - 72], fill=CREAM)
    # Blush cheeks.
    ellipse(d, [cx - 112, cy - 96, cx - 66, cy - 66], fill=BLUSH)
    ellipse(d, [cx + 68, cy - 96, cx + 114, cy - 66], fill=BLUSH)
    # Apron: bib, skirt, waist strap, pocket with a pencil.
    poly(d, [(cx - 66, cy - 34), (cx + 66, cy - 34), (cx + 96, cy + 218),
             (cx - 96, cy + 218)], fill=APRON)
    poly(d, [(cx - 66, cy - 34), (cx + 66, cy - 34), (cx + 72, cy + 40),
             (cx - 72, cy + 40)], fill=APRON_DARK)
    line(d, [(cx - 58, cy - 34), (cx - 30, cy - 84)], width=10, fill=APRON_DARK)
    line(d, [(cx + 58, cy - 34), (cx + 30, cy - 84)], width=10, fill=APRON_DARK)
    rrect(d, [cx - 88, cy + 44, cx + 88, cy + 66], 8, fill=CREAM)
    rrect(d, [cx - 44, cy + 120, cx + 44, cy + 196], 12, fill=APRON_DARK)
    rrect(d, [cx - 44, cy + 120, cx + 44, cy + 142], 10, fill=CREAM)
    line(d, [(cx + 22, cy + 122), (cx + 34, cy + 82)], width=9, fill=GOLD)
    # A small cream heart stitched on the bib -- the plan, anyway.
    hx, hy = cx, cy + 2
    ellipse(d, [hx - 26, hy - 14, hx, hy + 12], fill=CREAM)
    ellipse(d, [hx, hy - 14, hx + 26, hy + 12], fill=CREAM)
    poly(d, [(hx - 24, hy + 2), (hx + 24, hy + 2), (hx, hy + 34)], fill=CREAM)
    # Left wing hanging limp with tiredness.
    poly(d, [(cx - 132, cy - 20), (cx - 178, cy + 130), (cx - 140, cy + 196),
             (cx - 96, cy + 60)], fill=OWL_DARK)
    for i in range(3):
        arc(d, [cx - 168 + i * 6, cy + 96 + i * 30, cx - 104, cy + 140 + i * 30],
            60, 160, width=5, fill=OWL)
    # Feet gripping the top cookbook.
    for fx in (cx - 58, cx + 34):
        for toe in (-20, 0, 20):
            line(d, [(fx, cy + 246), (fx + toe, cy + 272)], width=10,
                 fill=(240, 150, 60))


def draw_zzz(d):
    """Three Z's drifting up from the crown, growing as they rise."""
    for x, y, size, colour in [(120, 238, 28, (150, 130, 170)),
                               (78, 196, 38, (128, 108, 158)),
                               (30, 140, 50, (106, 88, 146))]:
        line(d, [(x, y), (x + size, y), (x, y + size), (x + size, y + size)],
             width=9, fill=colour)


def crooked_heart(d, cx, cy, scale):
    """The gag: one lobe bloated, one a shy nub, the point kicked sideways.

    Drawn as a parametric heart whose left half is stretched and whose
    lower point is dragged right, so it reads as a heart that nodded off
    halfway through being poured.
    """
    pts = []
    for i in range(161):
        t = 2 * math.pi * i / 160
        x = 16 * math.sin(t) ** 3
        y = (13 * math.cos(t) - 5 * math.cos(2 * t)
             - 2 * math.cos(3 * t) - math.cos(4 * t))
        if x < 0:
            x *= 1.45            # the bloated left lobe
            y *= 1.12
        else:
            x *= 0.55            # the shy right nub
            y *= 0.82
        kick = max(0.0, (-y - 4) / 14) ** 2 * 9  # point slides sideways
        pts.append((cx + (x + kick) * scale, cy - y * scale * 0.62))
    poly(d, pts, fill=FOAM)
    # A foam drip escaping the bloated lobe, mid-slide across the coffee.
    ellipse(d, [cx - 150, cy + 8, cx - 118, cy + 24], fill=FOAM)


def draw_mug_and_pitcher(d):
    """Huge foreground mug, tilted steel pitcher, milk stream, steam."""
    # Saucer shadow on the counter.
    ellipse(d, [566, 896, 982, 946], fill=(140, 88, 50))
    ellipse(d, [590, 884, 958, 928], fill=CREAM)
    ellipse(d, [630, 892, 918, 920], fill=(238, 220, 192))
    # Mug body: teal ceramic, slightly tapered, with a highlight stripe.
    poly(d, [(612, 648), (936, 648), (912, 900), (636, 900)], fill=TEAL)
    poly(d, [(612, 648), (700, 648), (686, 900), (636, 900)], fill=TEAL_DARK)
    poly(d, [(724, 648), (762, 648), (750, 900), (716, 900)],
         fill=(86, 178, 178))
    # Handle on the right.
    arc(d, [892, 688, 1010, 848], -78, 78, width=34, fill=TEAL_DARK)
    arc(d, [892, 688, 1010, 848], -78, 78, width=20, fill=TEAL)
    # Coffee surface and the crooked heart sprawled across it.
    ellipse(d, [600, 588, 948, 700], fill=CREAM)
    ellipse(d, [616, 596, 932, 694], fill=COFFEE_TOP)
    ellipse(d, [632, 602, 916, 688], fill=COFFEE)
    crooked_heart(d, 772, 640, 6.0)
    # Two stray foam dots where the pour overshot.
    ellipse(d, [884, 626, 902, 640], fill=FOAM)
    ellipse(d, [652, 660, 668, 672], fill=FOAM)
    # Right wing stretched out, gripping the pitcher handle.
    poly(d, [(428, 452), (560, 470), (588, 516), (452, 540), (414, 500)],
         fill=OWL_DARK)
    for i in range(3):
        arc(d, [452 + i * 34, 478, 520 + i * 34, 536], 200, 320, width=5,
            fill=OWL)
    # Steel pitcher, tipped hard toward the mug, spout at (668, 470).
    poly(d, [(566, 428), (676, 470), (652, 596), (548, 560)], fill=STEEL)
    poly(d, [(566, 428), (606, 444), (588, 574), (548, 560)], fill=STEEL_DARK)
    poly(d, [(640, 452), (700, 462), (676, 486), (648, 484)], fill=STEEL)
    ellipse(d, [556, 414, 664, 462], fill=STEEL_DARK)
    ellipse(d, [568, 420, 652, 456], fill=FOAM)      # milk inside, brimming
    arc(d, [520, 446, 596, 540], 96, 268, width=16, fill=STEEL_DARK)
    # Wing-tip feathers wrapped over the handle.
    for i in range(3):
        ellipse(d, [540 + i * 16, 462 + i * 22, 578 + i * 16, 496 + i * 22],
                fill=OWL)
    # The milk stream: a wobbling ribbon from spout to coffee.
    stream = [(690, 470), (716, 522), (706, 572), (728, 620)]
    line(d, stream, width=23, fill=(232, 206, 168))
    line(d, stream, width=15, fill=FOAM)
    line(d, [(x - 4, y) for x, y in stream], width=6, fill=CREAM)
    ellipse(d, [700, 606, 756, 632], fill=FOAM)      # splash where it lands
    # One escaping droplet, caught mid-air.
    ellipse(d, [742, 540, 760, 566], fill=FOAM)
    # Steam curls rising off the coffee, shaped almost like question marks.
    for x, phase in [(668, 0), (792, 2), (876, 4)]:
        pts = [(x + 16 * math.sin(phase + i / 9), 596 - i * 7)
               for i in range(22)]
        line(d, pts, width=7, fill=(255, 252, 244))


def draw_sign(d):
    """Little chalkboard on the counter: a heart doodle and three stars."""
    rrect(d, [66, 884, 238, 1006], 12, fill=WOOD_DARK)
    rrect(d, [80, 898, 224, 992], 8, fill=(62, 78, 72))
    hx, hy = 126, 936
    ellipse(d, [hx - 24, hy - 16, hx, hy + 10], fill=CREAM)
    ellipse(d, [hx, hy - 16, hx + 24, hy + 10], fill=CREAM)
    poly(d, [(hx - 22, hy), (hx + 22, hy), (hx + 8, hy + 34)], fill=CREAM)
    for sx, sy in [(176, 922), (198, 950), (172, 972)]:
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            r = 15 if i % 2 == 0 else 6
            pts.append((sx + r * math.cos(a), sy + r * math.sin(a)))
        poly(d, pts, fill=GOLD)


def main():
    img = Image.new("RGB", (W, H), WALL)
    d = ImageDraw.Draw(img)
    draw_room(d)
    draw_books(d)
    draw_owl(d)
    draw_mug_and_pitcher(d)
    draw_sign(d)
    draw_zzz(d)
    img = img.resize((1024, 1024), Image.LANCZOS)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    img.save(os.path.join(out_dir, "entry.png"), "PNG", optimize=True)


if __name__ == "__main__":
    main()
