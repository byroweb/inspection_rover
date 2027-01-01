"""4. Pan/tilt head. The pan servo stands beside a hollow shaft and turns it through a 1:1
gear pair, so the camera ribbon has the whole pan axis to itself.

Head frame: origin on the pan axis, Z = 0 on the grid bosses. The yoke and tilt bracket
have their own frames (see below); assembly.py puts them together.
"""
from .common import *

C = P.GEAR_M * P.GEAR_T                   # gear centre distance
R_OUT = C / 2 + P.GEAR_M
SHAFT_GAP = 0.6                           # gear teeth off the deck
SHAFT_GEAR_H = 12.4                       # tall enough to lift the yoke over the gear housing
YOKE_Z = P.RISER + SHAFT_GAP + SHAFT_GEAR_H   # yoke underside
HORN_Z = P.RISER + (P.SV_H - P.SV_EAR_Z - P.SV_EAR_T - P.PAN_DECK) + P.SV_BOSS_H   # base of the spline
SERVO_GEAR = (HORN_Z + 0.3, P.RISER + 8.4)
HOUSING_TOP = YOKE_Z - 1.6
SCREW_R = 14.4                            # yoke to gear screws
STOP_R = (15.4, 19.2)                     # hard-stop groove in the deck
LUG_HALF = 8.0                            # half width of the stop lug, degrees
COLLAR_H = 7.0
BASE = (-27.0, 26.5, -27.0, 67.0)         # x0, x1, y0, y1
COLUMNS = [(-20, -20), (20, -20), (-20, 60), (20, 60)]   # on the grid

# Tilt bracket, across the head (camera frame: +X forward, Y left, Z up, origin on the tilt axis)
FACE_X = 7.0                              # front of the camera plate
PI_Y = -12.0                              # Pi camera lens
DIV_Y = (1.5, 3.9)                        # wall between the cameras
FPV_Y = DIV_Y[1] + 0.2 + P.FPV / 2
EAR_Y = (-32.0, -25.2, FPV_Y + P.FPV / 2 + 0.2, FPV_Y + P.FPV / 2 + 7.2)   # idler ear, servo ear
TOP_Z = 17.6
# Yoke arms: inner faces
ARM_T = 4.0
IDLER_T = 5.0                             # thick enough to sink the pivot screw head
IDLER_Y = EAR_Y[0] - 0.6
HORN_FACE = P.SV_H - P.SV_EAR_Z - P.SV_EAR_T - ARM_T + P.SV_BOSS_H + 0.3   # servo arm inner face to bracket
SERVO_Y = EAR_Y[3] + HORN_FACE + P.SV_HORN_T * 0.25
# The front flashlight lies outside the idler arm, level with the lenses.
LIGHT_Y = IDLER_Y - IDLER_T - 0.6 - LIGHT_RO
RING_X = (-11.5, FACE_X)
BUTTON_X = P.LIGHT_FRONT - P.LIGHT_BUTTON  # the front light's button, turned to the top
GRUB_X = -8.6
DISC_R = R_OUT + 2.5
# Camera pod and servo cap: one rounded shape round the tilt axis (bracket frame).
POD_X = (-15.5, 16.0)
POD_Z = (-15.2, 21.0)
POD_Y = (LIGHT_Y - 15.5, SERVO_Y - 0.7)   # its open end meets the servo cap
POD_R = 10.0
POD_T = 2.4
POD_SCREWS = [(-1.5, (EAR_Y[0] + EAR_Y[1]) / 2), (-1.5, (EAR_Y[2] + EAR_Y[3]) / 2)]
CAP_X = (-28.0, POD_X[1])
CAP_Y1 = SERVO_Y + ARM_T + P.SV_EAR_T + P.SV_EAR_Z + 3.2
POD_SWEEP = 23.2                          # everything on the pod but the flashlight turns inside this radius
FOOT_Y = SERVO_Y + ARM_T + 9              # outer edge of the yoke
CAP_SCREWS = (-17.1, 6.1)


def sector(r0, r1, a0, a1, z0, z1):
    n = max(2, int(abs(a1 - a0) / 3))
    A = [radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    pts = [(r1 * cos(a), r1 * sin(a), z0) for a in A] + [(r0 * cos(a), r0 * sin(a), z0) for a in reversed(A)]
    return extrude(make_face(Polyline(*pts, close=True)), z1 - z0, dir=(0, 0, 1))


def make_base():
    """Riser with the pan bearing, servo mount and +/-95 degree stop. Prints deck down."""
    x0, x1, y0, y1 = BASE
    h, d, w = P.RISER, P.PAN_DECK, 2.8
    b = rbox(x0, x1, y0, y1, 0, h, 6) - rbox(x0 + w, x1 - w, y0 + w, y1 - w, -1, h - d, 3.2)
    b += [cyl(x, y, 0, h, P.M3_HEAD_ACCESS + 2 * P.WALL) for x, y in COLUMNS]
    b += cyl(0, 0, h - P.PAN_BEARING, h, P.PAN_TUBE + 2 * 3.0)
    b &= rbox(x0, x1, y0, y1, 0, h, 6)
    for x, y in COLUMNS:
        b -= cyl(x, y, 4, h + 1, P.M3_HEAD_ACCESS) + cyl(x, y, -1, 5, P.M3)
    b -= cyl(0, 0, -1, h + 1, P.PAN_TUBE + P.FIT_SLIDE)
    # The lug sits at the back (180 degrees) when the head looks ahead.
    a = P.PAN_STOP + LUG_HALF
    b -= sector(*STOP_R, 180 - a, 180 + a, h - 2.6, h + 1)
    b -= Pos(0, C, h - d) * servo_cutters(d)
    # Openings at the bottom edge: ribbon from behind, servo lead and tools at the sides.
    b -= rbox(x0 - 1, x0 + 8, -12, 12, -5, 15, 2)
    b -= rbox(x0 - 1, x0 + 8, 30, 50, -5, 15, 2)
    b -= rbox(-11, 11, y0 - 1, y0 + 8, -5, 12, 2)
    b -= rbox(-11, 11, y1 - 8, y1 + 1, -5, 12, 2)
    b -= rbox(x1 - 8, x1 + 1, -11, 11, -5, 12, 2)
    return b


def make_shaft():
    """Hollow pan shaft with its gear and stop lug. Prints gear face down."""
    z = P.RISER
    top = YOKE_Z
    low = z - P.PAN_BEARING - COLLAR_H - 0.6
    b = Pos(0, 0, z + SHAFT_GAP) * spur_gear(P.GEAR_T, P.GEAR_M, SHAFT_GEAR_H, P.GEAR_BACKLASH)
    # Above the servo gear the teeth run out to a plain hub, so none show under the yoke.
    b &= cyl(0, 0, z, z + 9.0, 60) + Pos(0, 0, z + 9.0) * Cone(R_OUT + 0.1, R_OUT - 3.4, 3.4 - 0.9, align=(Align.CENTER, Align.CENTER, Align.MIN)) + cyl(0, 0, z, top, 2 * R_OUT - 6.8)
    b += cyl(0, 0, z, z + SHAFT_GAP, 2 * STOP_R[0] - 0.4)
    b += cyl(0, 0, low, top, P.PAN_TUBE)
    b += sector(STOP_R[0] + 0.3, STOP_R[1] - 0.4, 180 - LUG_HALF, 180 + LUG_HALF, z - 2.1, z + SHAFT_GAP + 1)
    b -= cyl(0, 0, low - 1, top + 1, P.PAN_BORE)
    b -= [cyl(SCREW_R * cos(a), SCREW_R * sin(a), top - P.M3_INSERT_HOLE, top + 1, P.M3_INSERT_D)
          for a in (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4)]
    return b


def make_servo_gear():
    """Drives the shaft; the servo horn drops into its underside. Origin on the servo shaft."""
    z0, z1 = SERVO_GEAR
    b = Pos(0, 0, z0) * Rot(0, 0, 180 / P.GEAR_T) * spur_gear(P.GEAR_T, P.GEAR_M, z1 - z0, P.GEAR_BACKLASH)
    b -= Pos(0, 0, z0) * Rot(180, 0, 0) * horn_pocket(z1 - z0)
    return b


def make_collar():
    """Split ring that holds the shaft down from inside the base. One M3 x 16 and a nut."""
    z1 = P.RISER - P.PAN_BEARING - 0.3
    z0, zc = z1 - COLLAR_H, z1 - COLLAR_H / 2
    b = cyl(0, 0, z0, z1, P.PAN_TUBE + 6) + box(10, 22, -6, 6, z0, z1)
    b -= cyl(0, 0, z0 - 1, z1 + 1, P.PAN_TUBE + 0.05)
    b -= box(5, 25, -0.8, 0.8, z0 - 1, z1 + 1)
    b -= cyl_y(18.2, -10, 10, zc, P.M3)
    return b


def make_yoke():
    """Turns with the pan shaft and carries the tilt servo. Yoke frame: Z = 0 is its
    underside. Prints flat, arms up."""
    t, h = 5.0, P.TILT_AXIS
    b = cyl(0, 0, 0, t, 2 * DISC_R)                                      # covers the hole in the gear housing
    b += rbox(-15, 15, IDLER_Y - IDLER_T, SERVO_Y + ARM_T + 9, 0, t, 2)
    b += rbox(-26, 0, -16, 16, 0, t, 5)
    # Idler arm: narrow and round-topped, so the bridge to the flashlight clamp swings over it.
    y0, y1 = IDLER_Y - IDLER_T, IDLER_Y
    b += prism_y([(-15, t - 1), (15, t - 1), (7, t + 9), (7, h), (-7, h), (-7, t + 9)], y0, y1) + cyl_y(0, y0, y1, h, 14)
    # Servo arm: the servo lies flat along it, pointing back, to keep the head low.
    xa, xb = -25.0, 13.0
    b += rbox(xa, xb, SERVO_Y - 4, SERVO_Y + ARM_T + 9, 0, t, 2) + box(xa, xb, SERVO_Y, SERVO_Y + ARM_T, 0, h + 9)
    for x in (xa, xb - 2.8, -7.0):
        b += prism_x([(SERVO_Y + ARM_T - 1, t - 1), (SERVO_Y + ARM_T + 8.5, t - 1), (SERVO_Y + ARM_T - 1, h - 7.5)], x, x + 2.8)
    for x in CAP_SCREWS:                                                 # blocks for the servo cap
        b += box(x - 5.2, x + 5.2, SERVO_Y + ARM_T - 1, FOOT_Y, t - 1, 14.0)
        b -= cyl_y(x, FOOT_Y - P.M3_INSERT_HOLE, FOOT_Y + 1, 9.0, P.M3_INSERT_D)
    b += [cyl(-20, y, 0, P.M3_INSERT_HOLE + 1.2, P.M3_BOSS) for y in (-10, 10)]   # ribbon clamp seat
    b -= cyl(0, 0, -1, t + 1, P.PAN_BORE)
    b -= [cyl(SCREW_R * cos(a), SCREW_R * sin(a), -1, t + 1, P.M3) for a in
          (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4)]
    b -= [cyl(-20, y, 1.2, 20, P.M3_INSERT_D) for y in (-10, 10)]
    b -= cyl_y(0, y0 - 1, IDLER_Y + 1, h, P.M3) + cyl_y(0, y0 - 1, y0 + 2.0, h, P.M3_HEAD + 0.6)
    # Servo outside the arm, shaft pointing in (-Y), body toward the back.
    b -= Pos(0, SERVO_Y + ARM_T, h) * Rot(90, 0, 0) * servo_cutters(ARM_T)
    return b


def make_tilt_bracket():
    """Pi camera and FPV camera side by side, lenses parallel, and the flashlight clamp
    level with them. Prints on its face."""
    t = P.CAM_PLATE_T
    lo, hi = EAR_Y[0], EAR_Y[3]
    zb = -14.0
    b = Pos(FACE_X, PI_Y, 0) * camera_wall(lo - PI_Y, hi - PI_Y, zb, TOP_Z)
    b += box(-6.5, FACE_X, lo, hi, TOP_Z - 2.4, TOP_Z)                       # top flange
    b += cyl_x(*RING_X, LIGHT_Y, 0, 2 * LIGHT_RO)
    b += box(-6.5, FACE_X, LIGHT_Y, lo + 3, 8.6, TOP_Z)                      # bridge over the idler arm
    b += box(-9, FACE_X - t + 1, *DIV_Y, zb, TOP_Z - 3)                      # wall between the cameras
    b += box(-7, FACE_X - t + 1, EAR_Y[0], EAR_Y[1], -7, TOP_Z - 3)           # idler ear
    b += box(-17, FACE_X - t + 1, EAR_Y[2], EAR_Y[3], -7, 7) + box(-6.5, FACE_X - t + 1, EAR_Y[2], EAR_Y[3], 0, TOP_Z - 3)
    # FPV camera: pushed in from behind against a 1.2 mm lip.
    f = P.FPV / 2 + 0.2
    b -= box(-30, FACE_X - 1.2, FPV_Y - f, FPV_Y + f, -f, f)
    b -= box(FACE_X - 2, FACE_X + 1, FPV_Y - f + 1.4, FPV_Y + f - 1.4, -f + 1.4, f - 1.4)
    b -= cyl_y(FACE_X - 1.2 - P.FPV_HOLE_BACK, DIV_Y[0] - 1, DIV_Y[1] + 1, 0, P.M2)
    b -= cyl_y(0, lo - 1, lo + 6.0, 0, P.M3_INSERT_D)
    b -= Pos(0, hi, 0) * Rot(-90, 0, 0) * horn_pocket(hi - EAR_Y[2])
    b -= cyl_x(RING_X[0] - 1, RING_X[1] + 1, LIGHT_Y, 0, 2 * LIGHT_R)
    b += box(RING_X[0], -6, LIGHT_Y - 5, LIGHT_Y + 5, 8, 14.2)
    b -= cyl_x(RING_X[0] - 1, RING_X[1] + 1, LIGHT_Y, 0, 2 * LIGHT_R)
    b -= cyl(GRUB_X, LIGHT_Y, 0, TOP_Z + 1, P.M3_PILOT)                     # grub screw from above
    b -= cyl(BUTTON_X, LIGHT_Y, 0, TOP_Z + 1, P.ROD)                        # rod to the button, straight down
    w = P.LIGHT_BUTTON_W / 2
    b -= box(BUTTON_X - w, FACE_X + 1, LIGHT_Y - w, LIGHT_Y + w, 0, LIGHT_R + 1.2)   # the button slides in here
    b -= [cyl(x, y, TOP_Z - P.M3_INSERT_HOLE, TOP_Z + 1, P.M3_INSERT_D) for x, y in POD_SCREWS]
    b -= cyl_y(0, LIGHT_Y - LIGHT_RO - 1, lo - 1, 0, P.M3_HEAD_ACCESS)       # driver to the pivot screw, light out
    return b


def make_gear_housing():
    """Closes both gears in and hides the base. Drops over the gears before the yoke goes on; the four
    base screws (M3 x 30) go down through it. Head frame."""
    x0, x1, y0, y1 = BASE
    g, lo, top, lean = 5.6, 6.0, HOUSING_TOP, 8.5
    plan = lambda o, r: Pos((x0 + x1) / 2, (y0 + y1) / 2, 0) * RectangleRounded(x1 - x0 + 2 * o, y1 - y0 + 2 * o, r)
    b = Pos(0, 0, lo) * extrude(plan(g, 11), top - lo, taper=lean)
    b = fillet(b.faces().sort_by(Axis.Z)[-1].edges(), 5)
    b -= Pos(0, 0, lo - 0.01) * extrude(plan(g - 2.45, 8.6), top - 2.4 - lo, taper=lean)
    for x, y in COLUMNS:
        b += cyl(x, y, P.RISER + 0.1, top - 1, 11)
    b -= [cyl(0, y, P.RISER - 1, top - 2.4, 2 * (R_OUT + 0.6)) for y in (0, C)]
    b -= cyl(0, 0, 0, top + 1, 2 * (R_OUT + 0.8))
    for x, y in COLUMNS:
        b -= cyl(x, y, P.RISER - 1, top + 1, P.M3) + cyl(x, y, P.RISER + 2.6, top + 1, 6.6)
    return b


def make_pod():
    """Hood over both cameras and the flashlight; turns with the tilt bracket. Two screws from above.
    Bracket frame. Prints on its face."""
    (x0, x1), (y0, y1), (z0, z1), t = POD_X, POD_Y, POD_Z, POD_T
    keep = box(-100, 100, -200, y1, -100, 100)
    b = pillow(x0, x1, y0, y1 + 30, z0, z1, POD_R) & keep
    # The flashlight runs out at the back in a tapering tail; its end stays free for the switch.
    b += Pos(-41, LIGHT_Y, 0) * Rot(0, 90, 0) * Cone(LIGHT_R + 2.6, 15.0, 28, align=(Align.CENTER, Align.CENTER, Align.MIN))
    b -= pillow(x0 + t, x1 - t, y0 + t, y1 + 30, z0 + t, TOP_Z + 0.1, POD_R - t)
    b -= cyl_x(-60, 60, LIGHT_Y, 0, 2 * LIGHT_R + 0.6) + cyl_x(RING_X[0] - 0.3, RING_X[1] + 0.3, LIGHT_Y, 0, 2 * LIGHT_RO + 0.5)
    b -= box(-60, x0 + 2, IDLER_Y - IDLER_T - 1, 0, -40, 11)                 # the tail passes the yoke's arm
    for y, x, r, k in ((PI_Y, FACE_X + 4.0, 5.2, 1.45), (FPV_Y, FACE_X + 5.5, 7.6, 1.0)):     # flared windows
        d = x1 - x + 1
        b -= Pos(x, y, 0) * Rot(0, 90, 0) * Cone(r, r + k * d, d, align=(Align.CENTER, Align.CENTER, Align.MIN)) + cyl_x(0, x + 0.1, y, 0, 2 * r)
    # Open below and behind: the ribbon, the FPV lead and the yoke's arm need the way.
    b -= box(x0 - 1, x1 - t - 1.5, IDLER_Y - IDLER_T - 1, y1 + 1, z0 - 1, -2)
    b -= box(x0 - 1, 0, IDLER_Y - IDLER_T - 1, y1 + 1, -3, 11)
    b -= box(0, x1 + 1, IDLER_Y - IDLER_T - 1, IDLER_Y + 1, z0 - 1, -3)
    for x, y in POD_SCREWS:
        b -= cyl(x, y, 0, z1 + 1, P.M3) + cyl(x, y, z1 - 1.8, z1 + 1, 6.6)
    w = P.LIGHT_BUTTON_W / 2
    b -= box(0, x1 + 1, LIGHT_Y - w, LIGHT_Y + w, 0, LIGHT_R + 1.5)
    b -= cyl(BUTTON_X, LIGHT_Y, 0, z1 + 1, P.ROD) + Pos(BUTTON_X, LIGHT_Y, z1 - 1.5) * Cone(P.ROD / 2, P.ROD / 2 + 1.6, 1.6, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return b - cyl(GRUB_X, LIGHT_Y, 0, z1 + 1, P.M3)


def make_servo_cap():
    """Carries the pod's shape on over the tilt servo and round the back of the cameras, over the ribbon.
    Slides on from the side; two screws into the yoke.
    Yoke frame. Prints on its outer end."""
    t, h, y0 = POD_T, P.TILT_AXIS, SERVO_Y
    low = h - 9.2
    (x0, x1), y1, z1 = CAP_X, CAP_Y1 + t, h + POD_Z[1]
    full = pillow(x0, x1, IDLER_Y - 30, y1, h - 40, z1, POD_R)
    b = full - pillow(x0 + t, x1 - t, IDLER_Y - 30, y1 - t, h - 40, z1 - t, POD_R - t)
    back = (b & box(-100, 0, IDLER_Y - 2, y0 + 1, 5.3, 100)) - cyl_y(0, -100, 100, h, 2 * POD_SWEEP)
    b = (b & box(-100, 100, y0 + 0.1, 100, low, 100)) + back
    b += full & box(-100, 100, FOOT_Y + 0.3, 100, low, low + t)   # floor under the servo
    b += box(x0 + 3, x1 - 3, FOOT_Y + 0.3, FOOT_Y + 0.3 + t, 1.0, low + 1)     # skirt with the screws
    b -= [cyl_y(x, FOOT_Y - 1, FOOT_Y + 5, 9.0, P.M3) for x in CAP_SCREWS]
    return b


def make_ribbon_clamp():
    """Two of these pinch a ribbon between neighbouring grid bosses, or on the yoke."""
    b = rbox(-5, 5, -15.5, 15.5, 0, 3, 3)
    b -= [cyl(0, s * P.PITCH / 2, -1, 4, P.M3) for s in (1, -1)]
    return b
