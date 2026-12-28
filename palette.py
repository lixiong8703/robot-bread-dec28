S = 2
SIZE = 1024
WALL = (250, 222, 180)
WALL_LOW = (243, 196, 145)
TILE = (238, 205, 160)
COUNTER = (146, 92, 58)
COUNTER_TOP = (176, 118, 74)
TEAL = (38, 139, 143)
TEAL_DARK = (24, 96, 104)
CREAM = (255, 246, 226)
SCREEN = (31, 43, 58)
CRUST = (214, 138, 62)
CRUST_DARK = (166, 94, 38)
CRUST_LIGHT = (240, 178, 96)
FLOUR = (255, 252, 244)
PINK = (244, 150, 140)
GOLD = (245, 184, 64)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def pts(points):
    return [(x * S, y * S) for x, y in points]
