"""5. rear camera mount with its flashlight clamp, 6. nose ToF mount, 12. tether eyelet."""
from .common import *

REAR_TOP = 17.6                                   # top of the camera wall above the lens
REAR_HW = 25.6
REAR_LIGHT_Y = -(REAR_HW + LIGHT_R)               # lens frame; the side rib is one wall of the clamp


def rear_frame():
    """Lens frame of the rear camera in the plate frame: +X looks back and down."""
    return Pos(P.REAR_X, 0, P.REAR_LENS_Z) * Rot(0, 0, 180) * Rot(0, P.REAR_PITCH, 0)


def make_rear_mount():
    """Solid foot on four grid screws, camera wall, ribs and hood; flashlight clamp at the side."""
    f = rear_frame()
    hw, foot = REAR_HW, 5.0
    b = rbox(-106, -74, -hw, hw, 0, foot, 4)
    wall = camera_wall(-hw, hw, -60, REAR_TOP)
    n = P.REAR_HOOD
    hood = box(-1, n, -17, 17, -11, 13.5) - box(-2, n + 1, -14.5, 14.5, -20, 11)
    rail = box(-15, 0, -hw, hw, REAR_TOP - 2.6, REAR_TOP)
    ring, ring_cut = light_ring(-16, 0, up=True)
    at, k = Pos(0, REAR_LIGHT_Y, 0), LIGHT_RO * 0.7071
    out = REAR_LIGHT_Y - k                        # 45 degree support below the ring, back to the rib
    ring += Pos(0, -REAR_LIGHT_Y, 0) * prism_x([(out, -k), (-hw + 1, -k - (-hw + 1 - out)), (-hw + 1, 0), (REAR_LIGHT_Y, 0)], -16, 0)
    head = f * (wall + rail + hood)
    # Side ribs run from the foot to the rail.
    top = P.REAR_LENS_Z + REAR_TOP - 4
    ribs = Part() + [prism_y([(P.REAR_X - 6, foot - 1), (-74, foot - 1), (-74, foot + 5), (P.REAR_X + 16, top - 24),
                              (P.REAR_X + 16, top), (P.REAR_X - 6, top)], y0, y0 + 3.2) for y0 in (-hw, hw - 3.2)]
    behind = f * box(-60, -0.5, -40, 40, -80, REAR_TOP)   # keep the ribs behind the camera's face
    b += (head + (ribs & behind)) & box(-140, 0, -40, 40, 0, 200)
    b -= [cyl(x, y, -1, foot + 1, P.M3) + cyl(x, y, foot, foot + 3.2, P.M3_HEAD_ACCESS)
          for x in (-100, -80) for y in (-20, 20)]
    b -= [cyl(-80, y, foot, 120, 6.5) for y in (-20, 20)]   # hex driver past the light rail
    b += f * at * ring
    b -= [f * at * c for c in ring_cut]
    b -= [cyl(-80, y, foot, 120, 6.5) for y in (-20, 20)]   # again, past the flashlight clamp
    return b


def tof_frame():
    """Sensor frame of the nose ToF in the plate frame: +X looks ahead and down."""
    nose = P.CHASSIS_L / 2 - P.PLATE_X
    return Pos(nose + P.TOF_GAP + 9.0, 0, -P.TOF_DROP) * Rot(0, P.TOF_PITCH, 0)


def make_tof_mount():
    """Reaches over the nose and hangs the sensor in front of it. Prints top face down."""
    f = tof_frame()
    nose = P.CHASSIS_L / 2 - P.PLATE_X + P.TOF_GAP
    t, hw = 4.0, 18.0
    front = nose + 12
    b = rbox(90, front, -46, 46, 0, t, 4) - rbox(80, 94.5, -29, 29, -1, t + 1, 3)
    b -= [prism_x([(s * 24, -1), (s * 60, -1), (s * 60, t + 1), (s * 24, t + 1)], 107, front + 1) for s in (1, -1)]
    wall = f * box(-3, 0, -hw, hw, -P.TOF_H / 2 - 2, 60)
    wall += [f * cyl_x(-6.5, -2, y, z, 4.6) for y, z in P.TOF_HOLES]
    ribs = Part() + [prism_y([(nose, t), (front, t), (front, -P.TOF_DROP - 8), (nose, -P.TOF_DROP - 8)], y0, y0 + 2.6)
                     for y0 in (-hw, hw - 2.6)]
    b += (wall & box(nose, front + 20, -40, 40, -80, t)) + (ribs & f * box(-60, -0.5, -40, 40, -P.TOF_H / 2 - 2, 60))
    b += box(99, front, -hw, hw, 0, t)
    # Open aperture, flared wider than the sensor's cone.
    sy, sz = P.TOF_SENSOR
    k = tan(radians(P.TOF_FOV / 2 + 6)) * 7.0
    b -= f * Pos(-3.5, sy, sz) * Rot(0, 90, 0) * loft(
        [Rectangle(9, 11), Pos(0, 0, 4) * Rectangle(9 + 2 * k, 11 + 2 * k)])
    b -= [f * cyl_x(-10, -0.6, y, z, P.M2_PILOT) for y, z in P.TOF_HOLES]
    b -= [cyl(100, y, -1, t + 1, P.M3) for y in (-40, 40)]
    return b


def make_eyelet():
    """Tether eye, pulled rearward (-X). Bolts right through the plate into nuts. Origin
    between its two bolts. Use the pair with a bridle so the robot tracks straight."""
    b = rbox(-6, 14, -15.5, 15.5, 0, 5, 4)
    eye = prism_y([(-6, 0), (14, 0), (14, 6), (6, 16), (-2, 18), (-6, 15)], -4, 4)
    b += eye - cyl_y(0, -10, 10, 11, 8.0)
    b -= [cyl(0, s * P.PITCH / 2, -1, 6, P.M3) for s in (1, -1)]
    b -= [cyl(0, s * P.PITCH / 2, 5, 20, P.M3_HEAD + 0.6) for s in (1, -1)]
    return b
