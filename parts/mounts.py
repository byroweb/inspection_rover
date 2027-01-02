"""5. tail panel with the rear camera and flashlight, 6. nose panel with the ToF sensor, their
floor brackets, 12. tow eye on the tail.

The chassis is open at both ends between two sloped steel lips. Each panel laps over the lips,
hooks behind the upper one and takes two screws into a bracket bolted to holes already in the
floor. Panel frame: X outward from the lip corners, Y as the robot's left for the nose, Z = 0
midway between the lips.
"""
from .common import *

HALF = 15.2                                       # half the opening between the lip corners
LAP_Y, INNER_Y = 51.0, 48.5                       # outside width, and what fits between the side plates
OUT = [(-4.1, 23.1), (3.8, 15.2), (5.6, 11.5), (6.5, 7), (6.8, 0)]    # outside profile, upper half
IN = [(-5.8, 21.4), (0.4, 15.2), (3.0, 10.9), (4.0, 6.6), (4.3, 0)]
POST_Z, POST_W = -7.0, 9.0
NOSE_POSTS = [(-P.NOSE_HOLES_Y, POST_Z), (P.NOSE_HOLES_Y, POST_Z)]     # panel screws: y, z
TAIL_POSTS = [(y, z) for y in (-19.0, 19.0) for z in (POST_Z, 6.0)]    # four: they also carry the tow eye
PORT = (-45.0, -28.5, -7.5, 7.5)                  # charging opening: y and z limits
CAM_Y, CAM_Z = 0.0, -2.0                         # rear camera lens
SKIN = OUT[-1][0]


def nose_frame():
    return Pos(P.END_X[0], 0, P.END_Z)


def tail_frame():
    return Pos(P.END_X[1], 0, P.END_Z) * Rot(0, 0, 180)


def _sym(half):
    return half + [(x, -z) for x, z in reversed(half[:-1])]


def _room():
    """Space a panel may fill: inside its own outline, and clear of the steel lips."""
    front = prism_y([(0.4, HALF - 0.4)] + _sym(OUT)[1:-1] + [(0.4, 0.4 - HALF)], -LAP_Y, LAP_Y)
    return front + prism_y([(1, 11), (-30, 42), (-30, -42), (1, -11)], -INNER_Y, INNER_Y)


def _panel(posts, hooks, sunk=True):
    b = prism_y(_sym(OUT) + _sym(IN)[::-1], -LAP_Y, LAP_Y)
    ends = prism_y(_sym(OUT)[1:-1], -LAP_Y, LAP_Y) - box(-50, 0.4, -99, 99, -50, 50)
    b += ends - box(-50, 50, -INNER_Y, INNER_Y, -50, 50)
    b += [box(-8, 5, *sorted((s * (INNER_Y - 2.4), s * INNER_Y)), -30, 30) & _room() for s in (1, -1)]
    b += [prism_y([(3.8, 8.0), (-6, 17.8), (-8, 15.6), (3.8, 3.8)], y0, y1) for y0, y1 in hooks]
    b += [cyl_x(1.0, 5.0, y, z, 9.0) for y, z in posts]
    b -= [cyl_x(-1, 12, y, z, P.M3) for y, z in posts]
    return b - [cyl_x(4.4, 12, y, z, 6.4) for y, z in posts] if sunk else b      # heads sunk into the face


def make_nose_panel():
    """Closes the front of the chassis, with the ToF sensor behind a flared opening. Prints face down."""
    b = _panel(NOSE_POSTS, [(-44, -16), (16, 44)])
    f = Pos(SKIN - 0.3, 0, 0)
    b += f * box(-3, -0.2, -15, 15, -P.TOF_H / 2 - 1, P.TOF_H / 2 + 1)
    b += [f * cyl_x(-6.5, -2, y, z, 4.6) for y, z in P.TOF_HOLES]
    sy, sz = P.TOF_SENSOR
    k = tan(radians(P.TOF_FOV / 2 + 6)) * 7.0
    b -= f * Pos(-3.5, sy, sz) * Rot(0, 90, 0) * loft(
        [Rectangle(9, 11), Pos(0, 0, 4) * Rectangle(9 + 2 * k, 11 + 2 * k)])
    return b - [f * cyl_x(-10, -0.9, y, z, P.M2_PILOT) for y, z in P.TOF_HOLES]


def tof_frame():
    return nose_frame() * Pos(SKIN - 0.3, 0, 0)


def _cam():
    return Pos(0.5, CAM_Y, CAM_Z) * Rot(0, P.REAR_PITCH, 0)


def make_tail_panel():
    """Closes the rear of the chassis: camera in the middle, aimed down by REAR_PITCH, and the charging
    opening. Prints face down."""
    room, f = _room(), _cam()
    b = _panel(TAIL_POSTS, [(-28, -24), (24, 44)], sunk=False)
    b += f * box(-3, 20, -13.5, 13.5, -10.5, 14.5) & room & box(-30, 30, -99, 99, -11.5, 12.5)
    b += f * camera_wall(-13.5, 13.5, -10.5, 14.5) & room
    b -= box(-20, 20, *PORT)
    w = P.CAM_WINDOW
    b -= f * box(-4, 4, -w / 2, w / 2, -w / 2, w / 2)
    b -= f * Pos(3, 0, 0) * Rot(0, 90, 0) * loft([Rectangle(14, 14), Pos(0, 0, 8) * Rectangle(26, 34)])
    b -= [f * cyl_x(-12, -0.6, s * P.CAM_HOLE_Y, z - P.CAM_LENS_Z, P.M2_PILOT) for s in (1, -1) for z in P.CAM_HOLES_Z]
    return b


def make_port_plug():
    """Soft plug (TPU) for the charging opening. Panel frame."""
    y0, y1, z0, z1 = PORT
    g, t = 0.15, SKIN + 1.6
    b = box(SKIN + 0.02, t, y0 - 2, y1 + 3, z0 - 2.5, z1 + 2.5)
    b += box(1.0, t, y0 + g, y1 - g, z0 + g, z1 - g)
    b += [prism_y([(3.6, s * (z1 - 1)), (3.6, s * (z1 + 0.6)), (1.6, s * (z1 - g)), (1.6, s * (z1 - 1))], y0 + 3, y1 - 3) for s in (1, -1)]
    return b - box(-5, SKIN - 1.6, y0 + 2.2, y1 - 2.2, z0 + 2.2, z1 - 2.2)


def rear_frame():
    """Lens frame of the rear camera in the plate frame: +X looks back and down."""
    return tail_frame() * _cam()


def rear_light_frame():
    """Rear flashlight on the aft deck: +X is the beam, origin at its front end. Plate frame."""
    return Pos(*P.AFT_LIGHT_AT) * Rot(0, 0, 180) * Rot(0, P.AFT_LIGHT_PITCH, 0)


def _bracket(posts, holes, top):
    """Bolts to the chassis floor behind a panel. Panel frame. Inserts take the panel screws from in front
    and the floor screws from below. posts: panel screws (y, z); holes: floor screws (x, y); top: of the posts."""
    z0 = P.FLOOR_IN - P.END_Z + 0.1
    w, h = POST_W / 2, 8.0
    reach = max(abs(y) for y in [p[0] for p in posts] + [q[1] for q in holes]) + 6
    back = min(x for x, _ in holes) - 6
    b = box(back, -17.5, -reach, reach, z0, z0 + h)
    heel = -28 if top < 0 else -36
    b += [prism_y([(heel, z0), (-17.5, z0), (0.6, -11.4), (0.6, top), (-10, top), (heel, z0 + h)], y - w, y + w) for y in {p[0] for p in posts}]
    b -= [cyl_x(0.6 - P.M3_INSERT_HOLE, 2, y, z, P.M3_INSERT_D) for y, z in posts]
    return b - [cyl(x, y, z0 - 1, z0 + P.M3_INSERT_HOLE, P.M3_INSERT_D) for x, y in holes]


def make_nose_bracket():
    return _bracket(NOSE_POSTS, [(P.NOSE_HOLES_X - P.END_X[0], s * P.NOSE_HOLES_Y) for s in (1, -1)], -2.5)


def make_tail_bracket():
    return _bracket(TAIL_POSTS, [(P.END_X[1] - x, s * y) for x, y in ((P.TAIL_HOLES_X, P.TAIL_HOLES_Y), P.TAIL_HOLES_2) for s in (1, -1)], 10.5)


EYE_X, EYE_Z = 12.5, (-27.5, -20.5)               # tow eye: hole centre ahead of the lips, under and upper face


def make_tow_eye():
    """Tow eye: a U round the rear camera with one ring at the bottom, just under the camera's view. Its four
    screws go through the tail panel into the bracket, so the panel only gets squeezed. Panel frame."""
    z0, z1 = EYE_Z
    face, seat, y0, y1 = 11.6, 9.6, 14.5, 23.5
    b = Pos(0, 0, z0) * extrude(make_face(Polyline((-3, -y1, 0), (face, -y1, 0), (18.5, -7, 0), (18.5, 7, 0), (face, y1, 0), (-3, y1, 0), close=True)), z1 - z0)
    b += cyl(EYE_X, 0, z0, z1, 19.0)
    for s in (1, -1):
        up = box(-6, face, *sorted((s * y0, s * y1)), z0, 10.5)
        b += fillet([e for e in up.edges() if e.center().X > face - 0.01 and (abs(e.center().Z - 10.5) < 0.01 or abs(e.center().Y - s * y1) < 0.01)], 2.0)
    hole = cyl(EYE_X, 0, z0 - 1, z1 + 1, 9.0)
    b -= hole
    b = chamfer([e for e in b.edges().filter_by(GeomType.CIRCLE) if abs(e.radius - 4.5) < 0.01], 1.2)
    b -= Pos(0.15, 0, 0) * prism_y(_sym(OUT) + [(-60, -23.1), (-60, 23.1)], -60, 60)          # sits on the panel's face
    b -= [cyl_x(-10, 30, y, z, P.M3) for y, z in TAIL_POSTS]
    return b - [cyl_x(seat, 30, y, z, 6.4) for y, z in TAIL_POSTS]
