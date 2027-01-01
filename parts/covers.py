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
EDGE = 17.0                                # radius of the roof edge of the low hull
HEAD_R = 70.5                              # raised front wall bends round the pan axis: radius at its foot
CHEEK = 8.0                                # how far forward the foot of its two shoulders reaches
LEAN = 0.42                                # and how much it leans back: mm per mm of height
SPINE = 27.0                               # half width of the foot of the spine
EYE_Y = 57.0                               # the hollows round the tether eyes straighten out here
BLEND = 24.0
ROUND = 8.0                                # its rounded top edge
PADS_F = [(20, 60), (100, 60)]              # grid screws, and their mirror images
PADS_R = [(-80, 60)]
SIDE_X = (-8.0, 62.0, -36.0, -100.0)       # screws through the hull sides into the fenders
END_Y = 40.0                               # and through nose and tail
JOINT_Y = (60.0, 75.0)                     # screws that join front and rear fender into one side unit
CLIP_X = (97.0, -114.75)                   # the lower chassis plate bends down into its end lips here
CLIP_W = (-2.4, 7.6)                       # lifting clips: from, to, outward from that bend
CLIP_TIP = 5.6                             # the hook itself stops short of that, to pass over the track cleats
CLIP_Y = (41.0, 51.1, 54.7, 67.0)          # tongue, arm inner and outer face, flange end
CLIP_SCREW_Y = 60.5
CLIP_T = 7.0                               # flange on top of the fender
BLOCK = (10.0, 11.0)                       # fender screw block: width, height


def _plan(grow):
    """Top view: flat nose and tail, and one smooth curve round each corner."""
    w, n, tail, k = HALF_W + grow, NOSE + grow, TAIL - grow, 0.6     # k: 0.55 is an ellipse, 1 a corner

    def corner(x0, x1, y1):        # from the straight side at x0 to the flat end at (x1, y1)
        return [(x0, w), (x0 + k * (x1 - x0), w), (x1, y1 + k * (w - y1)), (x1, y1)]

    a, b = corner(74, n, 46), corner(-100, tail, 46)
    flip = lambda pts: [(x, -y) for x, y in pts]
    return make_face([Line(b[0], a[0]), Bezier(*a), Line(a[3], flip(a)[3]), Bezier(*reversed(flip(a))),
                      Line(flip(a)[0], flip(b)[0]), Bezier(*flip(b)), Line(flip(b)[3], b[3]), Bezier(*reversed(b))])


def _across(grow):
    """Cross-section: upright at the track, then one smooth cast-hull curve up to the roof."""
    w, top = HALF_W + grow, HIGH + grow
    a, b = (w, -12), (w - 33, top)
    k = (0.62, 0.62)                               # roundness: 0.55 is an ellipse, 1 a corner
    c = [(a[0], a[1]), (a[0], a[1] + k[0] * (b[1] - a[1])), (b[0] + k[1] * (a[0] - b[0]), b[1]), b]
    right = Bezier(*[(0, y, z) for y, z in c])
    left = Bezier(*[(0, -y, z) for y, z in reversed(c)])
    rest = Polyline((0, -a[0], a[1]), (0, -a[0], -60), (0, a[0], -60), (0, a[0], a[1]))
    return make_face([right, Line((0, *b), (0, -b[0], b[1])), left, *rest.edges()])


def _low(grow):
    """The low hull, its roof edge rounded over all the way round."""
    b = Pos(0, 0, -60) * extrude(_plan(grow), 60 + LOW + grow)
    return fillet(b.faces().sort_by(Axis.Z)[-1].edges(), EDGE + grow)


def _slope(x):
    """Height of the fastback roof: parallel to the rear flashlight's axis, just above its socket."""
    a = tan(radians(P.AFT_LIGHT_PITCH))
    return P.AFT_LIGHT_AT[2] + (x - P.AFT_LIGHT_AT[0]) * a + (LIGHT_R + 1.2 + T) * sqrt(1 + a * a)


def _bay(grow, side):
    """Cutter for the hollow round a tether eye: an arc from the back wall to the spine, whose flank leans."""
    def plan(z):
        y = SPINE + grow * (1 + LEAN ** 2) ** 0.5 - LEAN * (z - LOW)       # flank of the spine at this height
        x, r = REAR_WALL - grow, EYE_Y - y
        m = r * (1 - sqrt(0.5))
        edges = [Line((-300, y, z), (x - r, y, z)), ThreePointArc((x - r, y, z), (x - m, y + m, z), (x, EYE_Y, z)),
                 Line((x, EYE_Y, z), (x, 200, z)), Line((x, 200, z), (-300, 200, z)), Line((-300, 200, z), (-300, y, z))]
        return make_face(edges)

    b = loft([plan(-20), plan(HIGH + 6)], ruled=True)
    return b if side > 0 else mirror(b, Plane.XZ)


def _high(grow):
    """The raised part, one form from the camera head to the tail. Its front leans back and bends round the
    sweep of the head; behind, it bends the same way round the tether eyes and leaves a spine that runs down
    to the tail with the flashlight inside."""
    top, g = HIGH + grow, grow * (1 + LEAN ** 2) ** 0.5
    face = lambda z: CHEEK + g - LEAN * (z - LOW)
    a = radians(P.AFT_LIGHT_PITCH)
    tail, up = TAIL - grow, grow / cos(a)
    x_top = P.AFT_LIGHT_AT[0] + (top - up - _slope(P.AFT_LIGHT_AT[0])) / tan(a)
    side = [(tail, -60), (tail, _slope(tail) + up), (x_top, top), (face(top), top), (face(-60), -60)]
    b = Pos(tail - 1, 0, 0) * extrude(_across(grow), 300, dir=(1, 0, 0))
    form = extrude(make_face(Polyline(*[(x, 0, z) for x, z in side], close=True)), 200, dir=(0, 1, 0), both=True)
    crease = [e for e in form.edges().filter_by(Axis.Y) if abs(e.center().X - x_top) < 0.01 and abs(e.center().Z - top) < 0.01]
    b &= fillet(crease, BLEND + grow)                                        # the slope flows into the flat roof
    r = lambda z: HEAD_R - g + LEAN * (z - LOW)
    b -= Pos(*P.PAN_AT, -40) * Cone(r(-40), r(60), 100, align=(Align.CENTER, Align.CENTER, Align.MIN))
    b -= [_bay(grow, s) for s in (1, -1)]
    b &= box(-300, 300, -200, 200, -19, 100)
    horns = [e for e in b.edges() if e.geom_type not in (GeomType.LINE, GeomType.CIRCLE) and e.bounding_box().size.Z > 52 and e.center().X > 0]
    b = fillet(horns, 1.5 * ROUND + grow)
    b = fillet([e for e in b.edges() if abs(e.center().X - tail) < 0.01 and e.bounding_box().size.Z > 15], ROUND + grow)
    roof = b.faces().filter_by(Axis.Z).sort_by(Axis.Z)[-1]
    b = fillet([e for e in roof.edges() if e.center().X > SEAM - 30 and not (e.geom_type == GeomType.LINE and abs(e.tangent_at(0.5).X) > 0.9)], ROUND + grow)
    tops = [f for f in b.faces() if f.normal_at().Z > 0.9 and f.center().Z > 10 and (f.geom_type == GeomType.PLANE or abs(f.center().X - x_top) < 6)]
    edges = [e for f in tops for e in f.edges() if e.center().X < REAR_WALL + 6 and not (abs(e.center().Y) < 0.01 and e.center().X > tail + 1)]
    return fillet(edges, ROUND - 3 + grow)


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


def _light_socket():
    """Rear flashlight socket inside the spine: (solid, cuts). A trough with a round floor whose sides run
    straight up into the hull roof, so the roof closes it and every wall is T thick. The light slides in
    from behind, with room over it for the button, which shows in a window in the roof, for a finger."""
    from .mounts import rear_light_frame
    f, r, top, back = rear_light_frame(), LIGHT_R, LIGHT_R + 1.2, -P.LIGHT_L - 0.6

    def trough(x0, x1, r, top, corner):
        b = cyl_x(x0, x1, 0, 0, 2 * r) + box(x0, x1, -r, r, 0, top)
        return fillet([e for e in b.edges().filter_by(Axis.X) if e.center().Z > top - 0.01], corner) if corner else b

    solid = f * (trough(back - T, 20, r + T, 40, 0) + box(-47, -37, 0, 40, -1, 40))
    xb = -P.LIGHT_BUTTON
    # The grub screw bears above the middle of the light, so it also presses it down onto the floor.
    cuts = [f * trough(back, 30, r, top, 6), f * Pos(xb, 0, 0) * extrude(SlotOverall(22, 15.5), 40),
            f * cyl_y(-42, 0, 40, 4, P.M3_PILOT), f * cyl_y(-42, LIGHT_R + 5.5, 40, 4, P.M3 + 0.4)]
    return solid & _high(0) & box(-200, 0, -50, 50, -7.4, 50), cuts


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
    solid, cuts = _light_socket()
    b = b + solid - cuts
    pads = [_pad(x, s * y, LOW - 1) for x, y in PADS_R for s in (1, -1)]
    b += [p for p, _ in pads]
    b -= [c for _, c in pads]
    b -= [rbox(-107, -85.4, *sorted((s * 33.8, s * 66.2)), -2, 20, 3) for s in (1, -1)]   # tether eyes
    b -= box(-67.7, -32.3, -200, P.SWITCH_FACE_Y + 3.3, -0.4, 35.8)          # kill switch recess
    ax, ay = P.VTX_AT[0], P.VTX_AT[1] + 23
    b -= cyl(ax, ay, 0, 60, P.ANTENNA_D + 3)
    b -= box(-56, -44, P.MAST_Y - 2.3, P.MAST_Y + 3.8, 20, 60)               # receiver antenna
    # Fan grille over the VTX. The air leaves through the scoops and the side vents.
    fx, fy = P.FAN_AT
    b -= [box(fx + k - 1.6, fx + k + 1.6, fy - 30, fy + 30, 30, 60) & cyl(fx, fy, 20, 70, P.FAN_L - 2.5) for k in range(-15, 16, 5)]
    b -= [cyl(fx + i * P.FAN_HOLES / 2, fy + j * P.FAN_HOLES / 2, 30, 60, P.M3) for i in (1, -1) for j in (1, -1)]
    eye = EYE_Y - SPINE                                                      # and the same slots round the tether eyes
    b -= [Pos(REAR_WALL - eye, s * EYE_Y, 0) * Rot(0, 0, s * -a) * box(eye - 5, eye + 12, -1.1, 1.1, 12, 27) for a in range(4, 68, 9) for s in (1, -1)]
    b -= [Pos(*P.PAN_AT, 0) * Rot(0, 0, 180 + s * a) * box(HEAD_R - 4, HEAD_R + 22, -1.1, 1.1, 12, 27) for a in range(12, 45, 4) for s in (1, -1)]
    b -= _vents(-112 + 20, -72, -24, -12) + _side_screws(SIDE_X[2:3])
    return b


def make_clip(side):
    """Lifting clip, front corner: hooks sideways under the sloping end lip of the lower chassis plate, through
    the gap between lip and side wall. Its flange lies on the fender, so the fender carries the robot and
    the screw only keeps the clip in place. Turned half round it fits the opposite rear corner."""
    under, top, x0 = FLOOR - 2.0, FENDER_Z[1], CLIP_X[0]
    a, b = CLIP_W
    y0, y1, y2, y3 = CLIP_Y
    e = CLIP_TIP
    lip = [(a, under - 0.35), (0, under - 0.35), (e, under - e - 0.5)]           # follows the plate, 0.35 mm below it
    foot = [(e, under - e - 3.6), (-0.15, under - 3.05), (a, under - 3.05)]
    face = lambda pts: make_face(Polyline(*[(x0 + x, 0, z) for x, z in pts], close=True))
    c = Pos(0, y2, 0) * extrude(face(lip + foot), y2 - y0, dir=(0, -1, 0))
    c += Pos(0, y2, 0) * extrude(face([(a, top + 1), (e, top + 1)] + foot), y2 - y1, dir=(0, -1, 0))
    c += box(x0 + a, x0 + b, y0, y3, top, top + CLIP_T)
    c -= cyl(x0 + sum(CLIP_W) / 2, CLIP_SCREW_Y, top - 1, top + P.M3_INSERT_HOLE, P.M3_INSERT_D)
    return c if side > 0 else mirror(c, Plane.XZ)


def clip_place(front, side):
    """(which clip, its move) for a corner: clip 1 fits front left and rear right."""
    return (side, Pos()) if front else (-side, Pos(CLIP_X[0] + CLIP_X[1], 0, 0) * Rot(0, 0, 180))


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
        if x != SIDE_X[3]:                        # that one only guides the lid
            b -= cyl_y(x, y - P.M3_INSERT_HOLE, y + 1, zm, P.M3_INSERT_D)
    s = 1 if front else -1
    xe = NOSE - g if front else TAIL + g
    b += box(*sorted((xe, xe - s * 9)), END_Y - w, END_Y + w, z1 - 1, z1 + h)
    if front:
        b -= cyl_x(xe - P.M3_INSERT_HOLE, xe + 1, END_Y, zm, P.M3_INSERT_D)
    cx = sorted(CLIP_X[0 if front else 1] + s * w for w in CLIP_W)              # lifting clip: slot, screw, rib
    cm = sum(cx) / 2
    b -= box(cx[0] - 0.4, cx[1] + 0.4, CLIP_Y[0] - 0.4, CLIP_Y[2] + 0.4, -70, 0)
    b -= cyl(cm, CLIP_SCREW_Y, -70, 0, P.M3)
    b += box(cm - 2, cm + 2, CLIP_Y[3] + 0.4, 200, z1 - 1, z1 + 9) & Pos(0, 0, -70) * extrude(_plan(-g), 70)
    for y in JOINT_Y:
        if front:
            b += box(x0, x0 + 5, y - w, y + w, z1 - 1, z1 + h)
            b -= cyl_x(x0 - 1, x0 + 6, y, zm, P.M3)
        else:
            b += box(x1 - 9, x1, y - w, y + w, z1 - 1, z1 + h)
            b -= cyl_x(x1 - P.M3_INSERT_HOLE, x1 + 1, y, zm, P.M3_INSERT_D)
    return b if side > 0 else mirror(b, Plane.XZ)
