"""Dust covers in the rounded shape of an M4 Sherman hull (covers only: no turret, no gun).

Fenders close the electronics bay over the tracks. Two front hull halves and one rear hull sit on
the fenders and close the deck. Plate frame.
"""
from .common import *
import chassis as CH

T = 2.4
SEAM = -22.0                               # front hull / rear hull joint
FLOOR = -P.PLATE_H + CH.LOWER_Z            # lower chassis plate, upper face
FENDER_Z = (FLOOR + 2.0, FLOOR + 2.0 + T)  # 2 mm of foam strip between fender and plate
NOSE, TAIL = 122.8, -152.8
HALF_W = 95.0
LOW, HIGH = 5.6, 38.0                      # roof over the front deck, roof over the switch and VTX
REAR_WALL = -73.4                          # back of the high part, ahead of the rear camera mount
BOTTOM = FENDER_Z[1] + 0.2
HEAD_R = 84.0                              # raised front wall curves round the pan axis at this radius
CHEEK = 6.0                                # how far forward its two shoulders reach
PADS_F = [(20, 60), (100, 60)]              # grid screws, and their mirror images
PADS_R = [(-80, 60)]
SIDE_X = (-8.0, 62.0, -36.0, -100.0)       # screws through the hull sides into the fenders
END_Y = 40.0                               # and through nose and tail
BLOCK = (10.0, 11.0)                       # fender screw block: width, height


def _plan(grow):
    """Top view: flat nose and tail with big rounded corners."""
    w, n, t = HALF_W + grow, NOSE + grow, TAIL - grow
    half = [(t, 0), (t, 52), (t + 6, 64), (t + 18, 76), (-112, w - 1), (-106, w), (78, w), (95, w - 5), (109, w - 18), (118, w - 34), (n, 50), (n, 0)]
    return make_face(Polyline(*half, *[(x, -y) for x, y in reversed(half[1:-1])], close=True))


def _across(grow, high):
    """Cross-section: upright at the track, then the rounded cast-hull shoulder."""
    w, top = HALF_W + grow, (HIGH if high else LOW) + grow
    if high:
        pts = [(w, -60), (w, -12), (w - 1.5, -2), (w - 5, 9), (w - 10.5, 20), (w - 17, 29), (w - 24, 35), (w - 33, top)]
    else:
        pts = [(w, -60), (w, -12), (w - 1.5, -5), (w - 5, 0.5), (w - 10.5, 4), (w - 18, top)]
    pts = [(y, z) for y, z in pts]
    return make_face(Polyline(*[(0, y, z) for y, z in pts], *[(0, -y, z) for y, z in reversed(pts)], close=True))


def _along(grow):
    """Side view of the low hull: sloped glacis at the nose, sloping tail."""
    top, n, t = LOW + grow, NOSE + grow, TAIL - grow
    pts = [(t, -60), (t, -4.5 + grow), (t + 3, -2 + grow), (-112, top), (92, top), (107, 3.2 + grow), (117, -1.5 + grow), (n, -7), (n, -60)]
    return make_face(Polyline(*[(x, 0, z) for x, z in pts], close=True))


def _low(grow):
    a = Pos(0, 0, -60) * extrude(_plan(grow), 120)
    return a & extrude(_across(grow, False), 400, dir=(1, 0, 0), both=True) & extrude(_along(grow), 200, dir=(0, 1, 0), both=True)


def _high(grow):
    """Raised part. Its front is scooped out round the sweep of the camera head and flashlight."""
    x0, x1 = REAR_WALL - grow, CHEEK + grow
    b = Pos(x0, 0, 0) * extrude(_across(grow, True), x1 - x0, dir=(1, 0, 0)) & box(x0, x1, -200, 200, -60, 100)
    return b - cyl(*P.PAN_AT, -70, 110, 2 * (HEAD_R - grow))


def _pad(x, y, top):
    return cyl(x, y, 0, top, P.M3_HEAD_ACCESS + 2 * T), cyl(x, y, -1, 2.6, P.M3) + cyl(x, y, 2.4, 60, P.M3_HEAD_ACCESS)


def _side_screws(xs):
    """Cuts for the screws into the fenders: heads sink into the hull side."""
    z = (BOTTOM + FENDER_Z[1] + BLOCK[1]) / 2
    return [cyl_y(x, s * (HALF_W - 10), s * (HALF_W + 1), z, P.M3) for x in xs for s in (1, -1)]


def _vents(x0, x1, z0, z1):
    return [box(x - 0.9, x + 0.9, s * HALF_W - 4, s * HALF_W + 4, z0, z1) for x in range(x0, x1 + 1, 5) for s in (1, -1)]


def make_hull_front(side):
    """One half of the front hull (side +1 left, -1 right). It slides in from the side, so the
    camera head stays on. Prints roof down."""
    b = _low(0) - (_low(-T) - box(-200, SEAM - 1, -200, 200, -70, 100))
    b &= box(SEAM, 200, -200, 200, BOTTOM, 100)
    # A tongue runs under the rear hull's front wall.
    b += box(SEAM - 5.2, SEAM + 1, -66, 66, LOW - T, LOW)
    pads = [_pad(x, s * y, LOW - 1) for x, y in PADS_F for s in (1, -1)]
    b += [p for p, _ in pads]
    b -= [c for _, c in pads]
    (px, py), (x0, x1, y0, y1) = P.PAN_AT, _base()
    b -= rbox(px + x0 - 0.8, px + x1 + 0.8, py + y0 - 0.8, py + y1 + 0.8, -2, 20, 6)
    b -= _side_screws(SIDE_X[:2]) + _vents(6, 51, -24, -12)
    b -= [cyl_x(NOSE - 9, NOSE + 1, s * END_Y, (BOTTOM + FENDER_Z[1] + BLOCK[1]) / 2, P.M3) for s in (1, -1)]
    return b & (box(-60, 200, 0.15, 200, -70, 100) if side > 0 else box(-60, 200, -200, -0.15, -70, 100))


def _base():
    from .pan_tilt import BASE
    return BASE


def make_hull_rear():
    """Deck cover over the kill switch, VTX and receiver, with the tail. Lifts straight off. Prints roof down."""
    lid = LOW + 0.2
    back = box(-200, SEAM - 0.3, -200, 200, -70, 100)
    b = (_low(0) & back) + (_high(0) & back)
    b -= _low(-T) + _high(-T)
    # Shoulders: they stand on the front hull's roof, so that half still slides out from under them.
    b += (_high(0) - _high(-T) - _low(0.2)) & box(SEAM - 0.4, 50, -200, 200, -1.5, 100)
    b -= box(SEAM - 10, SEAM + 1, -66.4, 66.4, LOW - T - 0.2, lid)          # front hull's tongue
    b -= box(SEAM - T - 0.3, SEAM + 1, -75, 75, -70, lid)
    b &= box(-200, 50, -200, 200, BOTTOM, 100)
    pads = [_pad(x, s * y, LOW - 1) for x, y in PADS_R for s in (1, -1)]
    b += [p for p, _ in pads]
    b -= [c for _, c in pads]
    b -= [rbox(-107, -85.4, *sorted((s * 33.8, s * 66.2)), -2, 20, 3) for s in (1, -1)]   # tether eyes
    b -= box(-67.7, -32.3, -200, P.SWITCH_FACE_Y + 3.3, -0.4, 35.8)          # kill switch recess
    ax, ay = P.VTX_AT[0], P.VTX_AT[1] + 23
    b -= cyl(ax, ay, 0, 60, P.ANTENNA_D + 3)
    b -= box(-56, -44, P.MAST_Y - 2.3, P.MAST_Y + 3.8, 20, 60)               # receiver antenna
    # Fan grille over the VTX. The air leaves through the front scoop, the shoulders and the back wall.
    fx, fy = P.FAN_AT
    b -= [box(fx + k - 1.6, fx + k + 1.6, fy - 30, fy + 30, 30, 60) & cyl(fx, fy, 20, 70, P.FAN_L - 2.5) for k in range(-15, 16, 5)]
    b -= [cyl(fx + i * P.FAN_HOLES / 2, fy + j * P.FAN_HOLES / 2, 30, 60, P.M3) for i in (1, -1) for j in (1, -1)]
    b -= [box(REAR_WALL - 4, REAR_WALL + 4, *sorted((s * y - 1.1, s * y + 1.1)), 12, 30) for y in range(14, 50, 5) for s in (1, -1)]
    b -= [box(CHEEK - 4, CHEEK + 4, s * y - 1.1, s * y + 1.1, 11, 27) for y in (70, 74.5) for s in (1, -1)]
    b -= [Pos(*P.PAN_AT, 0) * Rot(0, 0, 180 + s * a) * box(HEAD_R - 4, HEAD_R + 6, -1.1, 1.1, 12, 30) for a in range(20, 46, 4) for s in (1, -1)]
    b -= _vents(-112 + 20, -72, -24, -12) + _side_screws(SIDE_X[2:])
    b -= [cyl_x(TAIL - 1, TAIL + 9, s * END_Y, (BOTTOM + FENDER_Z[1] + BLOCK[1]) / 2, P.M3) for s in (1, -1)]
    return b


def make_fender(front, side):
    """Floor of the sponson: closes the gap between chassis and hull above the track. Flat."""
    z0, z1 = FENDER_Z
    b = Pos(0, 0, z0) * extrude(_plan(0), T)
    x0, x1 = (SEAM + 0.15, 200) if front else (-200, SEAM - 0.15)
    b &= box(x0, x1, 0.15, 200, -70, 0)
    b -= box(-113.2, 94.5, -1, 48.8, -70, 0)
    g = T + 0.3                                   # blocks stand just inside the hull wall
    zm = (BOTTOM + z1 + BLOCK[1]) / 2
    w, h = BLOCK[0] / 2, BLOCK[1]
    for x in (SIDE_X[:2] if front else SIDE_X[2:]):
        y = HALF_W - g
        b += box(x - w, x + w, y - 9, y, z1 - 1, z1 + h)
        b -= cyl_y(x, y - P.M3_INSERT_HOLE, y + 1, zm, P.M3_INSERT_D)
    s = 1 if front else -1
    xe = NOSE - g if front else TAIL + g
    b += box(*sorted((xe, xe - s * 9)), END_Y - w, END_Y + w, z1 - 1, z1 + h)
    b -= cyl_x(*sorted((xe - s * P.M3_INSERT_HOLE, xe + s)), END_Y, zm, P.M3_INSERT_D)
    return b if side > 0 else mirror(b, Plane.XZ)
