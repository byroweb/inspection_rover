"""8. VTX tray with antenna post, 7. receiver mast, 9. kill switch panel. All bolt to the grid."""
from .common import *


def _feet(points, z):
    """Clearance holes for the grid screws, heads standing on a foot of thickness z."""
    return [cyl(x, y, -1, z + 1, P.M3) for x, y in points]


def make_switch_panel():
    """Kill switch facing out to the robot's right (-Y), in a recess of the hull side.
    Plate frame, bolted at SWITCH_SCREWS."""
    x0, x1, face, t = -67.0, -33.0, P.SWITCH_FACE_Y, 3.0
    top, out = 35.0, -91.8
    b = rbox(x0, x1, out, -33, 0, 4, 2)
    b += box(x0, x1, face, face + t, 0, top)
    over = [(-84.2, 30.1), (-80, 32.6), (-76, 34.3), (-73, top), (face + 1, top)]     # just inside the hull
    shape = [(face + 1, 0), (out, 0), (out, 15.5), (-90.6, 21), (-88, 26)] + over
    b += prism_x(shape, x0, x0 + 2.4) + prism_x(shape, x1 - 2.4, x1)                      # side walls of the recess
    b += prism_x(over + [(face + 1, top - 2.4), (-72.4, top - 2.4), (-75, 32.1), (-78.8, 30.5), (-82.6, 28.2)], x0, x1)                                       # and its roof
    for x in (x0, x1 - 2.4):
        b += prism_x([(face + t - 1, 0), (-33, 0), (-33, 5), (face + t - 1, top - 8)], x, x + 2.4)
    b -= cyl_y(-50, face - 1, face + t + 1, P.SWITCH_Z, P.SWITCH_HOLE)
    b -= [cyl(x, y, -1, 5, P.M3) for x, y in P.SWITCH_SCREWS] + [cyl(x, y, 4, 40, P.M3_HEAD_ACCESS) for x, y in P.SWITCH_SCREWS if y > face]
    b -= [box(-54, -46, y, y + 2, -1, 5) for y in (-45.5, -36.5)]        # zip tie over the fuse leads
    return b


def make_vtx_tray():
    """Open frame that holds the VTX clear of the deck for air, with a post for the antenna socket."""
    (cx, cy), h, s = P.VTX_AT, 4.0, P.VTX_HOLES / 2
    b = rbox(cx - 20, cx + 20, cy - 23, cy + 31, 0, h, 3) - rbox(cx - 5, cx + 5, cy - 14, cy + 12, -1, h + 1, 3)
    b += [cyl(cx + i * s, cy + j * s, 0, h + P.VTX_STANDOFF, 6.4) for i in (1, -1) for j in (1, -1)]
    # Antenna seat at the outboard edge. It fills the hole in the hull roof; the cable drops in from the side.
    y1, z, ya, top = cy + 31, 24.0, cy + 23, P.ANTENNA_SEAT
    b += box(cx - 6, cx + 6, y1 - 3, y1, 0, z) + box(cx - 6, cx + 6, y1 - 14, y1, z - 3, z)
    b += [prism_x([(y1 - 2, z - 14), (y1 - 2, z - 1), (y1 - 14, z - 1), (y1 - 14, z - 3)], x, x + 2.4) for x in (cx - 6, cx + 3.6)]
    b += cyl(cx, ya, z - 1, top, 11) + Pos(cx, ya, top - 6.5) * Cone(5.5, 9.0, 4, align=(Align.CENTER, Align.CENTER, Align.MIN)) + cyl(cx, ya, top - 2.5, top, 18)
    b -= cyl(cx, ya, z - 5, top + 1, 6.0) + box(cx - P.ANTENNA_CABLE / 2, cx + P.ANTENNA_CABLE / 2, ya - 20, ya, z - 5, top + 1)
    b -= [cyl(x, y, z, top + 1, 6.8) for x, y in P.VTX_SCREWS if y > cy]      # hex driver past the seat
    b -= [cyl(cx + i * s, cy + j * s, h + P.VTX_STANDOFF - 7, h + P.VTX_STANDOFF + 1, P.VTX_PILOT) for i in (1, -1) for j in (1, -1)]
    return b - _feet(P.VTX_SCREWS, h)


def make_receiver_mast():
    """Fin for the radio receiver, antenna out through the hull roof. Zip ties hold both."""
    x, y = 0.0, 0.0                       # drawn along Y here, then turned to run fore and aft
    b = rbox(x - 5.5, x + 5.5, y - 16, y + 16, 0, 4, 3)
    b += prism_x([(y - 6.5, 0), (y + 6.5, 0), (y + 6.5, 34), (y + 4, 40), (y + 4, P.MAST_H), (y - 4, P.MAST_H), (y - 4, 40), (y - 6.5, 34)], x - 1.5, x + 1.5)
    b += prism_y([(x - 5.5, 3), (x + 5.5, 3), (x + 1.5, 9), (x - 1.5, 9)], y - 6.5, y + 6.5)
    b -= [box(x - 3, x + 3, y + k - 0.9, y + k + 0.9, z, z + 3.2) for z in (13, 27) for k in (-4.6, 4.6)]
    b -= [box(x - 3, x + 3, y + k - 0.8, y + k + 0.8, z, z + 3) for z in (44, P.MAST_H - 7) for k in (-2.4, 2.4)]
    return Pos(-50, P.MAST_Y, 0) * Rot(0, 0, 90) * (b - _feet([(x, y - 10), (x, y + 10)], 4))
