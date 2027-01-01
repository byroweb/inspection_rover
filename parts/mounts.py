"""5. tail panel with the rear camera and flashlight, 6. nose panel with the ToF sensor, their
floor brackets, 12. tether eyelet.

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
NOSE_POSTS = (-P.NOSE_HOLES_Y, P.NOSE_HOLES_Y)
TAIL_POSTS = (-21.5, 15.5)
PORT = (-45.0, -28.5, -7.5, 7.5)                  # charging opening: y and z limits
CAM_Y, CAM_Z = -3.0, -2.0                         # rear camera lens
LIGHT_Y, LIGHT_Z = 32.5, 1.0                      # flashlight axis where it passes the lip corners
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


def _panel(posts, hooks):
    b = prism_y(_sym(OUT) + _sym(IN)[::-1], -LAP_Y, LAP_Y)
    ends = prism_y(_sym(OUT)[1:-1], -LAP_Y, LAP_Y) - box(-50, 0.4, -99, 99, -50, 50)
    b += ends - box(-50, 50, -INNER_Y, INNER_Y, -50, 50)
    b += [box(-8, 5, *sorted((s * (INNER_Y - 2.4), s * INNER_Y)), -30, 30) & _room() for s in (1, -1)]
    b += [prism_y([(3.8, 8.0), (-6, 17.8), (-8, 15.6), (3.8, 3.8)], y0, y1) for y0, y1 in hooks]
    b += [cyl_x(1.0, 5.0, y, POST_Z, 9.0) for y in posts]
    b -= [cyl_x(-1, 12, y, POST_Z, P.M3) for y in posts]
    return b - [cyl_x(4.4, 12, y, POST_Z, 6.4) for y in posts]      # heads sunk into the face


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


def _light():
    return Pos(0, LIGHT_Y, LIGHT_Z) * Rot(0, P.REAR_PITCH, 0)


def make_tail_panel():
    """Closes the rear of the chassis: camera in the middle, flashlight socket beside it, both aimed
    down by REAR_PITCH. Prints face down."""
    room, f, l = _room(), _cam(), _light()
    b = _panel(TAIL_POSTS, [(-26, -18), (11.5, 19.0)])
    b += f * box(-3, 20, -13.5, 13.5, -10.5, 14.5) & room & box(-30, 30, -99, 99, -11.5, 12.5)
    b += f * camera_wall(-13.5, 13.5, -10.5, 14.5) & room
    b += l * cyl_x(-22, 30, 0, 0, 2 * LIGHT_RO) & room
    b += box(0.6, 6, LIGHT_Y - 5, LIGHT_Y + 5, -16, -8) & room          # thread for the grub screw
    b -= box(-20, 20, *PORT)
    w = P.CAM_WINDOW
    b -= f * box(-4, 4, -w / 2, w / 2, -w / 2, w / 2)
    b -= f * Pos(3, 0, 0) * Rot(0, 90, 0) * loft([Rectangle(14, 14), Pos(0, 0, 8) * Rectangle(26, 34)])
    b -= [f * cyl_x(-12, -0.6, s * P.CAM_HOLE_Y, z - P.CAM_LENS_Z, P.M2_PILOT) for s in (1, -1) for z in P.CAM_HOLES_Z]
    b -= l * cyl_x(-40, 40, 0, 0, 2 * LIGHT_R)
    return b - cyl(3.2, LIGHT_Y, -30, 0, P.M3_PILOT)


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
    """Flashlight axis, origin at its front end."""
    return tail_frame() * _light() * Pos(SKIN + P.LIGHT_REAR, 0, 0)


def _bracket(posts, hole_x, holes_y):
    """Bolts to the chassis floor behind a panel. Panel frame. Inserts take the panel screws from
    in front and the floor screws from below."""
    z0 = P.FLOOR_IN - P.END_Z + 0.1
    w, h = POST_W / 2, 8.0
    ys = list(posts) + list(holes_y)
    b = box(hole_x - 6, -17.5, min(ys) - 6, max(ys) + 6, z0, z0 + h)
    b += [prism_y([(-28, z0), (-17.5, z0), (0.6, -11.4), (0.6, -2.5), (-10, -2.5), (-28, z0 + h)], y - w, y + w) for y in posts]
    b -= [cyl_x(0.6 - P.M3_INSERT_HOLE, 2, y, POST_Z, P.M3_INSERT_D) for y in posts]
    return b - [cyl(hole_x, y, z0 - 1, z0 + P.M3_INSERT_HOLE, P.M3_INSERT_D) for y in holes_y]


def make_nose_bracket():
    return _bracket(NOSE_POSTS, P.NOSE_HOLES_X - P.END_X[0], NOSE_POSTS)


def make_tail_bracket():
    return _bracket(TAIL_POSTS, P.END_X[1] - P.TAIL_HOLES_X, (-P.TAIL_HOLES_Y, P.TAIL_HOLES_Y))


def make_eyelet():
    """Tether eye, pulled rearward (-X). Bolts right through the plate into nuts. Origin
    between its two bolts. Use the pair with a bridle so the robot tracks straight."""
    b = rbox(-6, 14, -15.5, 15.5, 0, 5, 4)
    eye = prism_y([(-6, 0), (14, 0), (14, 6), (6, 16), (-2, 18), (-6, 15)], -4, 4)
    b += eye - cyl_y(0, -10, 10, 11, 8.0)
    b -= [cyl(0, s * P.PITCH / 2, -1, 6, P.M3) for s in (1, -1)]
    b -= [cyl(0, s * P.PITCH / 2, 5, 20, P.M3_HEAD + 0.6) for s in (1, -1)]
    return b
