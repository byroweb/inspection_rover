"""1. Interface plate: M3 heat-set grid that every other part bolts to."""
from .common import *
import chassis


def tether_bosses():
    return [(x, y + s * P.PITCH / 2) for x, y in P.TETHER_AT for s in (1, -1)]


def clear_of_openings(x, y):
    """A boss is left out where a pass-through or a chassis screw needs the space."""
    r = P.M3_BOSS / 2
    for px, py, a in P.PASS:
        c, s = cos(radians(a)), sin(radians(a))
        u, v = (x - px) * c + (y - py) * s, -(x - px) * s + (y - py) * c
        if max(abs(u) - (P.PASS_L - P.PASS_W) / 2, 0) ** 2 + v ** 2 < (P.PASS_W / 2 + r) ** 2:
            return False
    return (all((x - a) ** 2 + (y - b) ** 2 >= (r + 4.2) ** 2 for a, b in P.CHASSIS_HOLES)
            and all((x - a) ** 2 + (y - b) ** 2 >= (r + P.HEAD_RELIEF / 2) ** 2 for a, b in chassis.heads()))


def bosses():
    return [p for p in grid() if clear_of_openings(*p)]


def make():
    h, t = P.PLATE_H, P.PLATE_T
    pts, tether = bosses(), tether_bosses()
    b = rbox(-P.PLATE_L / 2, P.PLATE_L / 2, -P.PLATE_W / 2, P.PLATE_W / 2, -h, t - h, 6)
    # Ribs along every row and column of bosses, half way up, for stiffness.
    b += [cyl(x, y, -h, 0, P.M3_BOSS) for x, y in pts]
    s = set(pts)
    for x, y in pts:
        if (x + P.PITCH, y) in s:
            b += box(x, x + P.PITCH, y - 1.2, y + 1.2, -h, -1.5)
        if (x, y + P.PITCH) in s and abs(y) >= 30:
            b += box(x - 1.2, x + 1.2, y, y + P.PITCH, -h, -1.5)
    b -= [cyl(x, y, -P.M3_INSERT_HOLE, 1, P.M3_INSERT_D) for x, y in pts if (x, y) not in tether]
    for x, y in tether:   # nut below, bolt right through
        b -= cyl(x, y, -h - 1, 1, P.M3)
        b -= hexagon(x, y, -h - 1, -h + P.M3_NUT_H, P.M3_NUT_AF)
    b -= [slot(x, y, P.PASS_L, P.PASS_W, -h - 1, 1, a) for x, y, a in P.PASS]
    d = P.GROMMET_HOLE if P.GROMMETS else P.M3
    b -= [cyl(x, y, -h - 1, 1, d) for x, y in P.CHASSIS_HOLES]
    b -= [cyl(x, y, -h - 1, 1, P.HEAD_RELIEF) for x, y in chassis.heads()]
    return b
