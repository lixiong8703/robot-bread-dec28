from palette import (COUNTER, COUNTER_TOP, CREAM, FLOUR, GOLD, S, TILE,
                     WALL, WALL_LOW, box, pts)


def draw_kitchen(d):
    d.rectangle(box(0, 0, 1024, 1024), fill=WALL)
    d.rectangle(box(0, 560, 1024, 1024), fill=WALL_LOW)
    # Backsplash tiles, kept pale so the robot stays the focal point.
    for x in range(0, 1024, 128):
        d.line([x * S, 560 * S, x * S, 800 * S], fill=TILE, width=4 * S)
    for y in (640, 720):
        d.line([0, y * S, 1024 * S, y * S], fill=TILE, width=4 * S)
    # Arched morning window, left.
    d.rounded_rectangle(box(56, 84, 300, 470), radius=110 * S,
                        fill=(174, 216, 232), outline=CREAM, width=16 * S)
    d.ellipse(box(196, 130, 262, 196), fill=GOLD)
    d.line([178 * S, 92 * S, 178 * S, 462 * S], fill=CREAM, width=10 * S)
    d.line([64 * S, 286 * S, 292 * S, 286 * S], fill=CREAM, width=10 * S)
    d.polygon(pts([(56, 470), (300, 470), (340, 520), (20, 520)]),
              fill=CREAM)
    # Shelf with jars, right.
    d.rectangle(box(724, 250, 972, 272), fill=COUNTER)
    for x, h, c in ((748, 92, (214, 120, 92)), (828, 118, (120, 168, 150)),
                    (908, 82, (232, 190, 110))):
        d.rounded_rectangle(box(x, 250 - h, x + 52, 250), radius=12 * S,
                            fill=c, outline=CREAM, width=5 * S)
        d.rectangle(box(x + 8, 250 - h - 16, x + 44, 250 - h), fill=COUNTER)
    # Hanging lamp.
    d.line([512 * S, 0, 512 * S, 58 * S], fill=COUNTER, width=8 * S)
    d.polygon(pts([(452, 118), (572, 118), (536, 56), (488, 56)]),
              fill=(196, 84, 70))
    d.ellipse(box(488, 104, 536, 140), fill=(255, 226, 150))
    # Counter the robot stands behind.
    d.rectangle(box(0, 800, 1024, 1024), fill=COUNTER)
    d.rectangle(box(0, 800, 1024, 838), fill=COUNTER_TOP)
    # Flour dusting and footprints on the counter front edge.
    for x, y, r in ((120, 852, 46), (250, 880, 30), (790, 860, 52),
                    (918, 890, 34), (650, 902, 26), (370, 908, 24)):
        d.ellipse(box(x - r, y - r // 3, x + r, y + r // 3), fill=FLOUR)
    for x, y in ((430, 946), (492, 972), (556, 946)):
        d.ellipse(box(x, y, x + 34, y + 16), fill=FLOUR)
    # Rolling pin resting right, eggs left: small baking cues.
    d.rounded_rectangle(box(742, 756, 946, 792), radius=18 * S,
                        fill=(222, 170, 112), outline=COUNTER, width=5 * S)
    d.rectangle(box(712, 766, 744, 782), fill=COUNTER)
    d.rectangle(box(944, 766, 976, 782), fill=COUNTER)
    for x in (92, 146, 200):
        d.ellipse(box(x, 742, x + 44, 800), fill=CREAM,
                  outline=(214, 180, 140), width=4 * S)
