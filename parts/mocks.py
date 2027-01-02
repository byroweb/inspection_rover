"""Simple stand-ins for the bought hardware, for looking at and for interference checks. Not printed."""
from .common import *
import chassis as CH

PT = P.PLATE_H + (P.GROMMET_GAP if P.GROMMETS else 0)   # boss plane above the chassis top


def _loop(half):
    return half + [(x, -y) for x, y in reversed(half)]


def chassis():
    """Top plate with its real openings, pillars, screw heads and a plain lower body."""
    pts = [CH.place(x, y) for x, y in _loop(CH.OUTLINE)]
    b = Pos(0, 0, -PT - CH.TOP_T) * extrude(make_face(Polyline(*pts, close=True)), CH.TOP_T)
    b -= [Pos(x, y, -PT - 5) * extrude(SlotOverall(max(l, w), min(l, w), rotation=0 if l > w else 90)
                                       if l != w else Circle(l / 2), 9) for x, y, l, w in CH.openings()]
    for x, y in CH.heads():
        b += cyl(x, y, -PT - 0.5, -PT + CH.HEAD_H, CH.HEAD_D) + cyl(x, y, -PT + CH.LOWER_Z - 1, -PT - 1, 8)
    (x0, _), (x1, _) = CH.place(CH.LOWER[0], 0), CH.place(CH.LOWER[1], 0)
    w = CH.LOWER[2]
    # Motor bay: deck, floor, side plates, sloped lips, battery and motors.
    x0, x1, top = min(x0, x1), max(x0, x1), -PT + CH.LOWER_Z
    f0, z = P.FLOOR_IN, P.END_Z
    body = box(-112, 94.5, -w, w, top - 2, top) + box(-112, 94.5, -w, w, f0 - 2, f0)
    for s, x in ((1, P.END_X[0]), (-1, P.END_X[1])):
        for k in (1, -1):
            body += prism_y([(x - s * a, z + k * c) for a, c in ((0, 15.2), (1.4, 13.8), (17, 29.3), (20, 29.3), (20, 30.3), (15.1, 30.3))], -w, w)
    body += [box(-112, 94, *sorted((s * (w - 1.9), s * w)), f0, top - 2) for s in (1, -1)]
    body += box(-78, -11, -36, 36, f0, -70.6)                                # battery
    body += box(29, 66, -38, 38, -79, -51) + [box(27, 93, *sorted((s * 38, s * 48.8)), -79, -51) for s in (1, -1)]
    body -= [cyl(P.NOSE_HOLES_X, s * P.NOSE_HOLES_Y, f0 - 5, f0 + 5, 4.3) for s in (1, -1)]
    body -= [cyl(P.TAIL_HOLES_X, s * P.TAIL_HOLES_Y, f0 - 5, f0 + 5, 3.2) for s in (1, -1)]
    body -= box(-109, -99, -22, 22, top - 5, top + 5) + cyl(83.8, 0, top - 5, top + 5, 9)   # ways up for cables
    return b + (body - [cyl(x, y, top - 6, 0, 3.2) for k in CH.BOARD_X for x, y in CH.board_holes(k)])


def board_place(which, shape):
    """A board on the lower plate: long side across the robot, USB-C edge toward the middle."""
    s, turn = (1 if P.SPROCKETS_FRONT else -1), (-1 if which == "pi" else 1)
    x, y = CH.place(sum(CH.BOARD_X[which]) / 2, sum(CH.BOARD_Y[which]) / 2 + 10.0 * turn)
    return Pos(x, y, -PT + CH.LOWER_Z + P.BOARD_STANDOFF) * Rot(0, 0, 90 * s * turn) * shape


def standoffs(which):
    z = -PT + CH.LOWER_Z
    return Part() + [cyl(x, y, z, z + P.BOARD_STANDOFF, 5.0) for x, y in CH.board_holes(which)]


def tracks():
    prof = [(CH.place(x, 0)[0], z - PT) for x, z in CH.TRACK_LOOP]
    y0, y1 = CH.TRACK_Y
    return prism_y(prof, y0, y1) + prism_y(prof, -y1, -y0)


def pi5():
    """Origin at the board's centre underside, SD card toward -X, USB-C toward -Y."""
    l, w, t = P.PI_L / 2, P.PI_W / 2, P.PI_T
    b = rbox(-l, l, -w, w, 0, t, 3) - [cyl(x - l, y - w, -1, t + 1, 2.7) for x, y in P.PI_HOLES]
    b += box(-22, 22, -14, 20, t, t + P.PI_COOLER_H)                    # active cooler
    b += box(l - 18, l + 2.5, -26, -11, t, t + 13.5)                    # Ethernet
    b += box(l - 15, l + 2.5, -8, 6, t, t + P.PI_USB_H) + box(l - 15, l + 2.5, 11, 25, t, t + P.PI_USB_H)   # USB-A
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


def switch():
    """Toggle switch in the panel, in the plate frame."""
    w, h, d = P.SWITCH_BODY
    y, z = P.SWITCH_FACE_Y, P.SWITCH_Z
    return (box(-50 - w / 2, -50 + w / 2, y + 3, y + 3 + d, z - h / 2, z + h / 2) + cyl_y(-50, y - 10, y + 4, z, 11.8)
            + cyl_y(-50, y - P.SWITCH_LEVER, y - 9, z, 5))


def vtx():
    (x, y), z, r = P.VTX_AT, 4.0 + P.VTX_STANDOFF, P.VTX_L / 2
    return box(x - r, x + r, y - r, y + r, z, z + P.VTX_H) - [cyl(x + i * P.VTX_HOLES / 2, y + j * P.VTX_HOLES / 2, 0, 40, 3.2)
                                                             for i in (1, -1) for j in (1, -1)]


def antenna():
    """Stubby antenna head on its seat, cable down to the VTX."""
    x, y, z = P.VTX_AT[0], P.VTX_AT[1] + 23, P.ANTENNA_SEAT
    return fillet(cyl(x, y, z, z + P.ANTENNA_L, P.ANTENNA_D).edges().filter_by(GeomType.CIRCLE).sort_by(Axis.Z)[-1:], 5) + cyl(x, y, 14, z, 1.8)


def fan():
    """40 mm fan under the rear hull's roof, blowing down on the VTX."""
    (x, y), h, top = P.FAN_AT, P.FAN_L / 2, P.ANTENNA_SEAT - 2.4
    b = rbox(x - h, x + h, y - h, y + h, top - P.FAN_T, top, 3) - cyl(x, y, 0, 60, P.FAN_L - 2)
    b += cyl(x, y, top - P.FAN_T + 1, top - 1, 16)
    b += [Pos(x, y, 0) * Rot(0, 0, a) * box(0, h - 0.5, -1, 1, top - P.FAN_T + 1, top - 3) for a in range(0, 360, 60)]
    return b - [cyl(x + i * P.FAN_HOLES / 2, y + j * P.FAN_HOLES / 2, 0, 60, 3.4) for i in (1, -1) for j in (1, -1)]


def receiver():
    w, l, t = P.RX
    b = box(1.5, 1.5 + t, -w / 2, w / 2, 12, 12 + l) + cyl(2.4, 0, 31, P.MAST_H, 1.6)
    return Pos(-50, P.MAST_Y, 0) * Rot(0, 0, 90) * b
