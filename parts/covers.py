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
PADS_F = [(0, 60), (100, 60)]              # grid screws, and their mirror images
PADS_R = [(-80, 60)]
SIDE_X = (-8.0, 62.0, -36.0, -100.0)       # screws through the hull sides into the fenders
END_Y, END_YR = 40.0, 28.0                               # and through nose and tail
TAIL_POD = (17.0, -43.0)                   # rear camera box: half width, bottom
LIGHT_POD = (-65.0, -39.0, -33.4)          # rear flashlight socket: y range, bottom
NOSE_POD = (15.5, -30.5)                   # ToF unit: half width, bottom
POD_TOP = -P.PLATE_H - 1.9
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
    x0, x1 = REAR_WALL - grow, SEAM - T - 0.2 + grow
    return Pos(x0, 0, 0) * extrude(_across(grow, True), x1 - x0, dir=(1, 0, 0)) & box(x0, x1, -200, 200, -60, 100)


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
    b -= box(112, 140, -NOSE_POD[0] - 0.3, NOSE_POD[0] + 0.3, -60, POD_TOP)   # ToF unit
    b -= _side_screws(SIDE_X[:2]) + _vents(6, 51, -24, -12)
    b -= [cyl_x(NOSE - 9, NOSE + 1, s * END_Y, (BOTTOM + FENDER_Z[1] + BLOCK[1]) / 2, P.M3) for s in (1, -1)]
    return b & (box(-60, 200, 0.15, 200, -70, 100) if side > 0 else box(-60, 200, -200, -0.15, -70, 100))


def _base():
    from .pan_tilt import BASE
    return BASE


def make_hull_rear():
    """Deck cover over the kill switch, VTX and receiver, with the tail. Lifts straight off. Prints roof down."""
    lid = LOW + 0.2
    b = (_low(0) & box(-200, SEAM - 0.3, -200, 200, -70, 100)) + _high(0)
    b -= _low(-T) + _high(-T)
    b -= box(SEAM - 10, SEAM + 1, -66.4, 66.4, LOW - T - 0.2, lid)          # front hull's tongue
    b -= box(SEAM - T - 0.3, SEAM + 1, -(HALF_W - T), HALF_W - T, -70, lid)
    b &= box(-200, SEAM - 0.3, -200, 200, BOTTOM, 100)
    pads = [_pad(x, s * y, LOW - 1) for x, y in PADS_R for s in (1, -1)]
    b += [p for p, _ in pads]
    b -= [c for _, c in pads]
    b -= [rbox(-107, -85.4, *sorted((s * 33.8, s * 66.2)), -2, 20, 3) for s in (1, -1)]   # tether eyes
    # Notches for the camera box and the flashlight socket, open below so the hull lifts straight off.
    b -= box(-170, -140, -TAIL_POD[0] - 0.3, TAIL_POD[0] + 0.3, -60, POD_TOP)
    b -= box(-170, -124, LIGHT_POD[0] - 0.3, LIGHT_POD[1] + 0.3, -60, POD_TOP)
    b -= box(-67.7, -32.3, -200, P.SWITCH_FACE_Y + 3.3, -0.4, 35.8)          # kill switch recess
    ax, ay = P.VTX_AT[0], P.VTX_AT[1] + 23
    b -= cyl(ax, ay, 0, 60, P.ANTENNA_D + 3)
    b -= box(-56, -44, P.MAST_Y - 2.3, P.MAST_Y + 3.8, 20, 60)               # receiver antenna
    # Engine-deck grille over the VTX, and louvres in the sides.
    b -= [box(x - 0.9, x + 0.9, 18, 44, 30, 60) for x in range(-66, -29, 5)]
    b -= _vents(-112 + 20, -72, -24, -12) + _side_screws(SIDE_X[2:])
    b -= [cyl_x(TAIL - 1, TAIL + 9, s * END_YR, (BOTTOM + FENDER_Z[1] + BLOCK[1]) / 2, P.M3) for s in (1, -1)]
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
    ye = END_Y if front else END_YR
    b += box(*sorted((xe, xe - s * 9)), ye - w, ye + w, z1 - 1, z1 + h)
    b -= cyl_x(*sorted((xe - s * P.M3_INSERT_HOLE, xe + s)), ye, zm, P.M3_INSERT_D)
    b = b if side > 0 else mirror(b, Plane.XZ)
    if not front:
        b -= box(-170, -131.2, -TAIL_POD[0] - 0.3, TAIL_POD[0] + 0.3, -60, 0)
        if side < 0:
            b -= box(-170, -123.7, LIGHT_POD[0] - 0.3, LIGHT_POD[1] + 0.3, -60, 0)
    return b
