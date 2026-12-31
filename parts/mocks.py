"""Simple stand-ins for the bought hardware, for looking at and for interference checks. Not printed."""
from .common import *

PT = P.PLATE_H + (P.GROMMET_GAP if P.GROMMETS else 0)   # boss plane above the chassis top


def chassis():
    l, bw = P.CHASSIS_L / 2, P.CHASSIS_BODY_W / 2
    b = box(-l - P.PLATE_X, l - P.PLATE_X, -bw, bw, -PT - 55, -PT)
    return b - [cyl(x, y, -PT - 10, -PT + 1, 3.3) for x, y in P.CHASSIS_HOLES]


def tracks():
    l, top, floor = P.CHASSIS_L / 2, -PT - P.TRACK_TOP_BELOW, -PT - P.CHASSIS_TOP_Z
    y1 = P.CHASSIS_W / 2
    h = top - floor
    prof = [(-l + 40, floor), (l - 40, floor), (l, floor + h * 0.62), (l - 8, top - 6), (l - 25, top),
            (-l + 25, top), (-l + 8, top - 6), (-l, floor + h * 0.62)]
    prof = [(x - P.PLATE_X, z) for x, z in prof]
    return prism_y(prof, y1 - P.TRACK_W, y1) + prism_y(prof, -y1, -y1 + P.TRACK_W)


def pi5():
    """Origin at the board's centre underside, SD card toward -X, USB-C toward -Y."""
    l, w, t = P.PI_L / 2, P.PI_W / 2, P.PI_T
    b = rbox(-l, l, -w, w, 0, t, 3) - [cyl(x - l, y - w, -1, t + 1, 2.7) for x, y in P.PI_HOLES]
    b += box(-22, 22, -14, 20, t, t + P.PI_COOLER_H)                    # active cooler
    b += box(l - 18, l + 2.5, -26, -11, t, t + 13.5)                    # Ethernet
    b += box(l - 15, l + 2.5, -8, 6, t, t + 16) + box(l - 15, l + 2.5, 11, 25, t, t + 16)   # USB-A
    b += box(-l + 7, -l + 57, w - 6, w - 1, t, t + 8.5)                 # GPIO header
    b += box(-l + 6.7, -l + 15.7, -w - 1.2, -w + 6, t, t + 3.2)         # USB-C
    b += box(-l + 22, -l + 29, -w - 1, -w + 6, t, t + 3) + box(-l + 35, -l + 42, -w - 1, -w + 6, t, t + 3)
    b += box(-l + 47, -l + 50, -w + 1, -w + 13, t, t + 4.5) + box(-l + 54, -l + 57, -w + 1, -w + 13, t, t + 4.5)
    return b


def stm32():
    l, w, t = P.STM_L / 2, P.STM_W / 2, P.STM_T
    b = rbox(-l, l, -w, w, 0, t, 3) - [cyl(x - l, y - w, -1, t + 1, P.STM_HOLE_D) for x, y in P.STM_HOLES]
    b += box(-l + 10, l - 10, -w + 0.5, -w + 9, t, t + 11) + box(-l, -l + 9, -14, 14, t, t + P.STM_PARTS_H)
    b += box(-l + 12, l - 12, w - 8, w - 0.5, t, t + 9) + box(-7, 7, -7, 7, t, t + 1.5)
    return b


def camera():
    """In the camera_wall frame: lens axis on X, front face of the wall at X = 0."""
    x = -P.CAM_PLATE_T - P.CAM_STANDOFF
    dz = -P.CAM_LENS_Z
    b = box(x - P.CAM_T, x, -P.CAM_W / 2, P.CAM_W / 2, dz - P.CAM_H / 2, dz + P.CAM_H / 2)
    b -= [cyl_x(x - 3, x + 1, s * P.CAM_HOLE_Y, z + dz, 2.2) for s in (1, -1) for z in P.CAM_HOLES_Z]
    b += box(x, x + 6, -5.9, 5.9, -5.9, 5.9) + cyl_x(x, x - P.CAM_T + P.CAM_DEPTH, 0, 0, 9.5)
    b += box(x - P.CAM_T - 2.6, x - P.CAM_T, -10.5, 10.5, dz - P.CAM_H / 2, dz - P.CAM_H / 2 + 5.5)
    return b


def servo():
    """Output shaft on Z pointing up, top of the ears at Z = 0, body toward -X."""
    mid, low = P.SV_SHAFT - P.SV_L / 2, -(P.SV_EAR_Z + P.SV_EAR_T)
    top = low + P.SV_H
    b = box(mid - P.SV_L / 2, mid + P.SV_L / 2, -P.SV_W / 2, P.SV_W / 2, low, top)
    ears = box(mid - P.SV_EAR_L / 2, mid + P.SV_EAR_L / 2, -P.SV_W / 2, P.SV_W / 2, -P.SV_EAR_T, 0)
    b += ears - [cyl(mid + s * P.SV_HOLES / 2, 0, -5, 1, 2.0) for s in (1, -1)]
    return b + cyl(0, 0, top, top + P.SV_BOSS_H, P.SV_BOSS_D) + cyl(0, 0, top, top + P.SV_BOSS_H + P.SV_SPLINE_H, 4.8)


def fpv():
    """Front of the body at X = 0."""
    f = P.FPV / 2
    return (box(-P.FPV_D, 0, -f, f, -f, f) - cyl_y(-P.FPV_HOLE_BACK, -f - 1, f + 1, 0, 2.0)
            + cyl_x(0, 8, 0, 0, P.FPV_LENS_D))


def tof():
    b = box(-P.TOF_T, 0, -P.TOF_W / 2, P.TOF_W / 2, -P.TOF_H / 2, P.TOF_H / 2)
    b -= [cyl_x(-3, 1, y, z, 2.4) for y, z in P.TOF_HOLES]
    y, z = P.TOF_SENSOR
    return b + box(0, 1.6, y - 3.2, y + 3.2, z - 1.5, z + 1.5)


def light():
    return cyl_x(-P.LIGHT_L / 2, P.LIGHT_L / 2 - 18, 0, 0, P.LIGHT_D - 0.2) + cyl_x(
        P.LIGHT_L / 2 - 18, P.LIGHT_L / 2, 0, 0, P.LIGHT_HEAD_D)


def screw(length, x=0, y=0, z=0):
    """M3 button head standing on Z, thread going down."""
    return cyl(x, y, z, z + 1.7, P.M3_HEAD) + cyl(x, y, z - length, z + 0.1, 3.0)
