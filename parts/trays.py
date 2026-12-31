"""2. Pi 5 tray and 3. STM32 tray: open-edged floors with standoffs, bolted to the grid."""
from .common import *

FLOOR = 4.0
TAB = 9.0   # zip-tie strip past the board's rear end


def _tray(at, size, holes, standoff, hole_d, post_d, nut_af, nut_h, turn):
    """`holes` are from the board's own corner. `turn` puts the board's far end at the rear."""
    (cx, cy), (l, w) = at, size
    s = -1 if turn else 1
    pts = [(cx + s * (x - l / 2), cy + s * (y - w / 2)) for x, y in holes]
    x0, x1, y0, y1 = cx - l / 2 - TAB, cx + l / 2 + 1, cy - w / 2 - 1, cy + w / 2 + 1
    screws = tray_screws(x0, x1, y0, y1, pts)
    b = rbox(x0, x1, y0, y1, 0, FLOOR, 3)
    b += [cyl(x, y, 0, FLOOR + standoff, post_d) for x, y in pts]
    # Lightening windows, which also let air reach the underside of the board.
    keep = pts + screws
    for i in range(-3, 4):
        for j in (-1, 0, 1):
            wx, wy = cx + i * 12.5, cy + j * 17
            if all(max(abs(wx - a) - 4.5, 0) ** 2 + max(abs(wy - c) - 6.5, 0) ** 2 > 7.0 ** 2 for a, c in keep):
                b -= rbox(wx - 4.5, wx + 4.5, wy - 6.5, wy + 6.5, -1, FLOOR + 1, 2)
    for x, y in pts:
        b -= cyl(x, y, -1, FLOOR + standoff + 1, hole_d)
        b -= hexagon(x, y, -1, nut_h, nut_af)
    b -= [cyl(x, y, -1, FLOOR + 1, P.M3) for x, y in screws]
    for i in (-1.5, -0.5, 0.5, 1.5):   # pairs of zip-tie slots
        for dy in (-3.5, 3.5):
            b -= box(x0 + 3, x0 + 7, cy + i * 13 + dy - 0.9, cy + i * 13 + dy + 0.9, -1, FLOOR + 1)
    return b


def make_pi():
    # Turned so USB-C, HDMI and both camera connectors face outboard and USB-A faces the rear.
    return _tray(P.PI_AT, (P.PI_L, P.PI_W), P.PI_HOLES, P.PI_STANDOFF, P.M25, 6.0,
                 P.M25_NUT_AF, P.M25_NUT_H, True)


def make_stm32():
    return _tray(P.STM_AT, (P.STM_L, P.STM_W), P.STM_HOLES, P.STM_STANDOFF, P.STM_HOLE_D, 7.5,
                 P.M3_NUT_AF, P.M3_NUT_H, False)
