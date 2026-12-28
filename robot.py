import math

from palette import (CREAM, CRUST, CRUST_DARK, CRUST_LIGHT, FLOUR, GOLD,
                     PINK, S, SCREEN, TEAL, TEAL_DARK, box, pts)


def blob(cx, cy, rx, ry, wobble, phase=0.0):
    out = []
    for i in range(72):
        a = 2 * math.pi * i / 72
        r = 1 + wobble * math.sin(3 * a + phase) + 0.04 * math.cos(5 * a)
        out.append(((cx + rx * r * math.cos(a)) * S,
                    (cy + ry * r * math.sin(a)) * S))
    return out


def draw_robot(d):
    # Legs and feet peeking below the counter line of the body.
    d.rounded_rectangle(box(438, 742, 486, 824), radius=18 * S, fill=TEAL_DARK)
    d.rounded_rectangle(box(540, 742, 588, 824), radius=18 * S, fill=TEAL_DARK)
    d.ellipse(box(414, 806, 502, 846), fill=TEAL_DARK)
    d.ellipse(box(524, 806, 612, 846), fill=TEAL_DARK)
    # Round belly behind the loaf.
    d.rounded_rectangle(box(388, 470, 638, 780), radius=90 * S, fill=TEAL,
                        outline=TEAL_DARK, width=8 * S)
    d.ellipse(box(452, 640, 574, 762), fill=CREAM)
    # Flour handprint pressed proudly on the belly.
    d.ellipse(box(486, 692, 540, 740), fill=FLOUR)
    for x in (478, 498, 518, 536):
        d.ellipse(box(x, 664, x + 16, 700), fill=FLOUR)
    # Neck and head: big, earnest, cream-faced.
    d.rectangle(box(484, 440, 542, 492), fill=TEAL_DARK)
    d.ellipse(box(330, 300, 382, 382), fill=GOLD, outline=TEAL_DARK,
              width=6 * S)
    d.ellipse(box(644, 300, 696, 382), fill=GOLD, outline=TEAL_DARK,
              width=6 * S)
    d.rounded_rectangle(box(356, 196, 670, 470), radius=92 * S, fill=CREAM,
                        outline=TEAL_DARK, width=9 * S)
    d.rounded_rectangle(box(392, 244, 634, 424), radius=70 * S, fill=SCREEN)
    # Eyes looking up at the loaf, delighted; open proud smile.
    for cx in (462, 564):
        d.ellipse(box(cx - 34, 292, cx + 34, 366), fill=(255, 255, 255))
        d.ellipse(box(cx - 15, 292, cx + 19, 338), fill=(24, 30, 40))
        d.ellipse(box(cx + 2, 300, cx + 16, 316), fill=(255, 255, 255))
    d.pieslice(box(468, 338, 558, 424), start=8, end=172, fill=(255, 214, 170))
    d.arc(box(468, 338, 558, 424), start=8, end=172, fill=CREAM, width=7 * S)
    # Flour smudge wiped across the dark face screen: dusted, visibly.
    d.ellipse(box(398, 262, 452, 292), fill=FLOUR)
    d.ellipse(box(586, 384, 628, 408), fill=FLOUR)
    d.ellipse(box(408, 362, 456, 396), fill=PINK)
    d.ellipse(box(572, 362, 620, 396), fill=PINK)
    # Tilted chef hat, dusted with flour.
    d.polygon(pts([(398, 224), (628, 178), (646, 238), (416, 282)]),
              fill=FLOUR, outline=(216, 204, 184))
    for cx, cy, r in ((438, 176, 62), (520, 138, 76), (600, 168, 58)):
        d.ellipse(box(cx - r, cy - r, cx + r, cy + r), fill=FLOUR,
                  outline=(216, 204, 184), width=5 * S)
    d.ellipse(box(560, 108, 618, 140), fill=(255, 255, 255))
    # Flour smudges on head and shoulders.
    for x, y, r in ((380, 452, 30), (636, 440, 24), (410, 520, 26),
                    (618, 536, 30)):
        d.ellipse(box(x - r, y - r // 2, x + r, y + r // 2), fill=FLOUR)


def draw_loaf(d):
    # The hilariously lopsided sourdough: huge left dome, drooping right
    # lobe, held at chest height so it nearly outshines its baker.
    d.polygon(blob(500, 586, 292, 158, 0.07, 0.6), fill=CRUST,
              outline=CRUST_DARK)
    d.polygon(blob(716, 656, 118, 104, 0.10, 2.1), fill=CRUST,
              outline=CRUST_DARK)
    d.polygon(blob(452, 548, 220, 112, 0.06, 0.4), fill=CRUST_LIGHT)
    d.polygon(blob(700, 632, 84, 70, 0.08, 1.8), fill=CRUST_LIGHT)
    # Sourdough score slashes, pale and confident.
    for x, y in ((330, 540), (438, 506), (548, 522)):
        d.arc(box(x - 58, y - 30, x + 58, y + 54), start=205, end=335,
              fill=CREAM, width=13 * S)
    d.arc(box(650, 612, 756, 684), start=205, end=335, fill=CREAM,
          width=11 * S)
    # Flour dusting across the crust.
    for x, y, r in ((300, 612, 42), (500, 640, 54), (648, 576, 36),
                    (760, 700, 30), (410, 690, 34)):
        d.ellipse(box(x - r, y - r // 3, x + r, y + r // 3), fill=FLOUR)
    # Arms reaching round to grip the loaf, hands on top of the crust.
    d.line([396 * S, 540 * S, 286 * S, 612 * S], fill=TEAL_DARK,
           width=44 * S)
    d.line([632 * S, 540 * S, 742 * S, 640 * S], fill=TEAL_DARK,
           width=44 * S)
    for cx, cy in ((272, 620), (756, 650)):
        d.ellipse(box(cx - 42, cy - 36, cx + 42, cy + 36), fill=CREAM,
                  outline=TEAL_DARK, width=7 * S)
        for dx in (-24, 0, 24):
            d.line([(cx + dx) * S, (cy - 30) * S, (cx + dx) * S,
                    (cy - 6) * S], fill=TEAL_DARK, width=6 * S)
    # One floury thumbprint of approval on the drooping lobe.
    d.ellipse(box(742, 612, 776, 648), fill=FLOUR)
