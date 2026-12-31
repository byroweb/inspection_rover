"""1. Interface plate: M3 heat-set grid that every other part bolts to."""
from .common import *
import chassis


LINER_T = 1.4


def tether_bosses():
    return [(x, y + s * P.PITCH / 2) for x, y in P.TETHER_AT for s in (1, -1)]


def gap_to(x, y, r):
    """Distance from a point to a rectangle."""
    x0, x1, y0, y1 = r
    return max(x0 - x, x - x1, 0) ** 2 + max(y0 - y, y - y1, 0) ** 2


def clear_of_openings(x, y):
    """A boss is left out where an opening or a chassis screw needs the space."""
    r = P.M3_BOSS / 2
    return (all(gap_to(x, y, p) >= r ** 2 for p in P.PASS)
            and all((x - a) ** 2 + (y - b) ** 2 >= (r + 4.2) ** 2 for a, b in P.CHASSIS_HOLES)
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
    b -= [rbox(*p, -h - 1, 1, 3) for p in P.PASS]
    x0, x1, y0, y1 = P.PASS[0]
    b -= rbox(x0 - 2, x1 + 2, y0 - 2, y1 + 2, -h - 1, LINER_T + 0.2 - h, 3)   # seat for the ribbon liner
    x0, x1, yv = P.VENTS
    b -= [rbox(x - 6, x + 6, y - 6, y + 6, -h - 1, 1, 3) for x in range(x0, x1 + 1, 20) for y in range(-yv, yv + 1, 20)
          if all(gap_to(x, y, p) >= 100 for p in P.PASS)
          and all((x - a) ** 2 + (y - c) ** 2 >= 14 ** 2 for a, c in chassis.heads())]
    d = P.GROMMET_HOLE if P.GROMMETS else P.M3
    b -= [cyl(x, y, -h - 1, 1, d) for x, y in P.CHASSIS_HOLES]
    b -= [cyl(x, y, -h - 1, 1, P.HEAD_RELIEF) for x, y in chassis.heads()]
    return b


def make_liner():
    """Keeps the camera ribbons off the steel edge of the slot in the chassis top plate. Drops
    into the slot; the interface plate holds it down. Plate frame, prints flange down."""
    x0, x1, y0, y1 = P.PASS[0]
    h, xm = P.PLATE_H, (x0 + x1) / 2
    b = rbox(x0 - 1.7, x1 + 1.7, y0 - 1.7, y1 + 1.7, -h, LINER_T - h, 3)
    b += rbox(xm - 4.05, xm + 4.05, y0, y1, -h - chassis.TOP_T - 1.0, LINER_T - h, 2)
    inner = rbox(xm - 2.6, xm + 2.6, y0 + 1.45, y1 - 1.45, -h - 5, 1 - h + 3, 1.2)
    b -= inner
    mouth = [e for e in b.faces().sort_by(Axis.Z)[-1].inner_wires()[0].edges()]
    return fillet(mouth, 1.0)
