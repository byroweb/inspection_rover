"""5. rear camera mount, 6. nose ToF mount, 10. flashlight clamp, 12. tether eyelet."""
from .common import *

LIGHT_GAP = 1.0                                   # squeeze left between the clamp halves
LIGHT_AXIS = P.LIGHT_D / 2 + 3.0                  # light centre above what the clamp stands on
REAR_TOP = 22.6                                   # light rail above the lens, along the tilted wall


def rear_frame():
    """Lens frame of the rear camera in the plate frame: +X looks back and down."""
    return Pos(P.REAR_X, 0, P.REAR_LENS_Z) * Rot(0, 0, 180) * Rot(0, P.REAR_PITCH, 0)


def make_rear_mount():
    """Solid foot on four grid screws, camera wall, ribs and hood; light rail on top."""
    f = rear_frame()
    hw, foot = 25.6, 5.0
    b = rbox(-106, -74, -hw, hw, 0, foot, 4)
    wall = camera_wall(-hw, hw, -60, REAR_TOP)
    n = P.REAR_HOOD
    hood = box(-1, n, -17, 17, -11, 13.5) - box(-2, n + 1, -14.5, 14.5, -20, 11)
    rail = box(-15, 0, -hw, hw, REAR_TOP - 7.5, REAR_TOP)
    head = f * (wall + rail + hood)
    # Side ribs run from the foot to the rail.
    top = P.REAR_LENS_Z + REAR_TOP - 4
    ribs = Part() + [prism_y([(P.REAR_X - 6, foot - 1), (-74, foot - 1), (-74, foot + 5), (P.REAR_X + 14, top - 8),
                              (P.REAR_X + 14, top), (P.REAR_X - 6, top)], y0, y0 + 3.2) for y0 in (-hw, hw - 3.2)]
    behind = f * box(-60, -0.5, -40, 40, -80, REAR_TOP)   # keep the ribs behind the camera's face
    b += (head + (ribs & behind)) & box(-140, 0, -40, 40, 0, 200)
    b -= [cyl(x, y, -1, foot + 1, P.M3) + cyl(x, y, foot, foot + 3.2, P.M3_HEAD_ACCESS)
          for x in (-100, -80) for y in (-20, 20)]
    b -= [cyl(-80, y, foot, 120, 6.5) for y in (-20, 20)]   # hex driver past the light rail
    b -= [f * cyl(-7.5, s * P.LIGHT_SCREWS / 2, REAR_TOP - P.M3_INSERT_HOLE, REAR_TOP + 1, P.M3_INSERT_D)
          for s in (1, -1)]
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


def make_light_clamp_base():
    """Lower half of the flashlight clamp. The same two M3 screws clamp the light and hold
    the clamp to the grid, the tilt bracket or the rear mount. Light along X."""
    r, a = P.LIGHT_D / 2, LIGHT_AXIS
    s = P.LIGHT_SCREWS / 2
    b = rbox(-7, 7, -s - 5.5, s + 5.5, 0, a - LIGHT_GAP / 2, 3)
    b -= cyl_x(-10, 10, 0, a, 2 * r)
    b -= [cyl(0, k * s, -1, 50, P.M3) for k in (1, -1)]
    return b


def make_light_clamp_cap():
    r, a = P.LIGHT_D / 2, LIGHT_AXIS
    s = P.LIGHT_SCREWS / 2
    z = a + LIGHT_GAP / 2
    b = rbox(-7, 7, -s - 5.5, s + 5.5, z, z + 8, 3) + cyl_x(-7, 7, 0, a, 2 * r + 6)
    b &= box(-7, 7, -s - 6, s + 6, z, 100)
    b -= cyl_x(-10, 10, 0, a, 2 * r)
    b -= [cyl(0, k * s, -1, 50, P.M3) + cyl(0, k * s, z + 8, 60, P.M3_HEAD + 0.6) for k in (1, -1)]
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
