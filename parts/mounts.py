"""5. tail unit: rear camera and flashlight socket, 6. nose ToF unit, 12. tether eyelet.

Both units hang under the overhanging ends of the steel top plate, on slots it already has, and
their faces sit flush in notches in the hull."""
from .common import *
from . import covers as CV

UNDER = -P.PLATE_H - 2.0 - 0.1                    # just below the top plate
FOOT = P.M3_INSERT_HOLE                           # foot thickness, deep enough for an insert
TAIL_SCREWS = [(x, y) for x in (-143.1, -117.7) for y in (-22, 22)]
NOSE_SCREWS = [(115.4, -19.5), (115.4, 19.5)]


def rear_frame():
    """Lens frame of the rear camera in the plate frame: +X looks back and down."""
    return Pos(P.REAR_X, 0, P.REAR_LENS_Z) * Rot(0, 0, 180) * Rot(0, P.REAR_PITCH, 0)


def rear_light_frame():
    """Flashlight axis, origin at its front end: +X looks straight back."""
    return Pos(CV.TAIL - P.LIGHT_REAR, *P.REAR_LIGHT_AT) * Rot(0, 0, 180)


def make_rear_mount():
    """Camera box and flashlight socket on one foot. Prints foot down (upside down)."""
    hw, z0, back = CV.TAIL_POD[0], CV.TAIL_POD[1], -131.5
    t, face = P.WALL, CV.TAIL
    ly, lz = P.REAR_LIGHT_AT
    y0, y1, lz0 = CV.LIGHT_POD
    b = box(-149.5, -113, y1 - 1, 27.5, UNDER - FOOT, UNDER)
    # Camera box: closed in front, below and at the sides, open at the back above the lower deck.
    b += box(face, back, -hw, hw, z0, UNDER)
    b -= box(face + t, back - t, -hw + t, hw - t, z0 + t, UNDER + 1)
    b -= box(back - t - 1, -125, -hw + t, hw - t, CV.FLOOR + 1.2, UNDER + 1)
    b += rear_frame() * camera_wall(-hw, hw, -30, 30) & box(face + 0.5, back, -hw + 0.5, hw - 0.5, z0 + 0.5, UNDER)
    f = rear_frame()
    b -= f * Pos(1, 0, 0) * Rot(0, 90, 0) * loft([Rectangle(15, 15), Pos(0, 0, 9) * Rectangle(27, 30)])
    # Flashlight socket, open along the top where the steel plate closes it. Grip screw from below.
    pod = box(face, -124, y0, y1, lz0, UNDER) + cyl(-141, ly, lz0 - 5, lz0 + 1, P.M3_BOSS)
    b += pod & Pos(0, 0, -60) * extrude(CV._plan(0), 120)
    b -= cyl_x(face - 1, -123, ly, lz, 2 * LIGHT_R)
    b -= box(face - 1, -123, ly - 5, ly + 5, lz, 0)
    b -= cyl(-141, ly, lz0 - 6, lz0 - 5 + P.M3_INSERT_HOLE, P.M3_INSERT_D) + cyl(-141, ly, lz0 - 1, lz, P.M3)
    return b - [cyl(x, y, UNDER - FOOT - 1, UNDER + 1, P.M3_INSERT_D) for x, y in TAIL_SCREWS]


def tof_frame():
    """Sensor frame of the nose ToF in the plate frame: +X looks ahead and down."""
    return Pos(CV.NOSE - 1.9, 0, P.TOF_Z) * Rot(0, P.TOF_PITCH, 0)


def make_tof_mount():
    """Sensor wall in the nose, on two ears. Prints foot down (upside down)."""
    f = tof_frame()
    hw, z0 = CV.NOSE_POD
    t, x0 = P.WALL, 106.0
    keep = box(x0, CV.NOSE, -hw, hw, z0, UNDER)
    b = f * box(-3, 0, -hw, hw, -30, 30) & keep
    b += [f * cyl_x(-6.5, -2, y, z, 4.6) for y, z in P.TOF_HOLES]
    b += (box(x0, 130, -hw, -hw + t, z0, UNDER) + box(x0, 130, hw - t, hw, z0, UNDER)
          + box(x0, 130, -hw, hw, z0, z0 + 1.6)) & keep & f * box(-60, -0.5, -40, 40, -60, 60)
    b += [rbox(108, 119.5, *sorted((s * (hw - 1), s * 25)), UNDER - FOOT, UNDER, 2) for s in (1, -1)]
    # Open aperture, flared wider than the sensor's cone.
    sy, sz = P.TOF_SENSOR
    k = tan(radians(P.TOF_FOV / 2 + 6)) * 7.0
    b -= f * Pos(-3.5, sy, sz) * Rot(0, 90, 0) * loft(
        [Rectangle(9, 11), Pos(0, 0, 4) * Rectangle(9 + 2 * k, 11 + 2 * k)])
    b -= [f * cyl_x(-10, -0.6, y, z, P.M2_PILOT) for y, z in P.TOF_HOLES]
    return b - [cyl(x, y, UNDER - FOOT - 1, UNDER + 1, P.M3_INSERT_D) for x, y in NOSE_SCREWS]


def make_eyelet():
    """Tether eye, pulled rearward (-X). Bolts right through the plate into nuts. Origin
    between its two bolts. Use the pair with a bridle so the robot tracks straight."""
    b = rbox(-6, 14, -15.5, 15.5, 0, 5, 4)
    eye = prism_y([(-6, 0), (14, 0), (14, 6), (6, 16), (-2, 18), (-6, 15)], -4, 4)
    b += eye - cyl_y(0, -10, 10, 11, 8.0)
    b -= [cyl(0, s * P.PITCH / 2, -1, 6, P.M3) for s in (1, -1)]
    b -= [cyl(0, s * P.PITCH / 2, 5, 20, P.M3_HEAD + 0.6) for s in (1, -1)]
    return b
