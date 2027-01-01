"""8. VTX tray with antenna post, 7. receiver mast, 9. kill switch panel. All bolt to the grid."""
from .common import *


def _feet(points, z):
    """Clearance holes for the grid screws, heads standing on a foot of thickness z."""
    return [cyl(x, y, -1, z + 1, P.M3) for x, y in points]


def make_switch_panel():
    """Kill switch facing out to the robot's right (-Y), lever between two guard cheeks.
    Plate frame, bolted at SWITCH_SCREWS."""
    x0, x1, face, t = -67.0, -33.0, P.SWITCH_FACE_Y, 3.0
    top = P.SWITCH_Z + 15
    b = rbox(x0, x1, -75, -33, 0, 4, 3)
    b += box(x0, x1, face, face + t, 0, top)
    for x in (x0, x1 - 3):
        b += prism_x([(face + 1, 0), (-75, 0), (-77, 6), (-77, P.SWITCH_Z + 7), (face + 1, top)], x, x + 3)   # cheeks
        b += prism_x([(face + t - 1, 0), (-33, 0), (face + t - 1, top - 8)], x, x + 3)
    b -= cyl_y(-50, face - 1, face + t + 1, P.SWITCH_Z, P.SWITCH_HOLE)
    b -= _feet(P.SWITCH_SCREWS, 4)
    b -= [box(-54, -46, y, y + 2, -1, 5) for y in (-45.5, -36.5)]        # zip tie over the fuse leads
    return b


def make_vtx_tray():
    """Open frame that holds the VTX clear of the deck for air, with a post for the antenna socket."""
    (cx, cy), h, s = P.VTX_AT, 4.0, P.VTX_HOLES / 2
    b = rbox(cx - 22, cx + 22, cy - 23, cy + 31, 0, h, 3) - rbox(cx - 5, cx + 5, cy - 14, cy + 12, -1, h + 1, 3)
    b += [cyl(cx + i * s, cy + j * s, 0, h + P.VTX_STANDOFF, 6.4) for i in (1, -1) for j in (1, -1)]
    # Antenna post at the outboard edge: the socket points up, its cable comes in from below.
    y1, z = cy + 31, P.SMA_Z
    b += box(cx - 6, cx + 6, y1 - 3, y1, 0, z) + box(cx - 6, cx + 6, y1 - 13, y1, z - 3, z)
    b += [prism_x([(y1 - 2, z - 14), (y1 - 2, z - 1), (y1 - 13, z - 1), (y1 - 13, z - 3)], x, x + 2.4) for x in (cx - 6, cx + 3.6)]
    b -= cyl(cx, y1 - 8, z - 5, z + 1, P.SMA_HOLE)
    b -= [cyl(cx + i * s, cy + j * s, h + P.VTX_STANDOFF - 7, h + P.VTX_STANDOFF + 1, P.VTX_PILOT) for i in (1, -1) for j in (1, -1)]
    return b - _feet(P.VTX_SCREWS, h)


def make_receiver_mast():
    """Fin for the radio receiver, antenna at the top, on the far side from the VTX. Zip ties hold both."""
    x, y = -80.0, -50.0
    b = rbox(x - 5.5, x + 5.5, y - 16, y + 16, 0, 4, 3)
    b += prism_x([(y - 6.5, 0), (y + 6.5, 0), (y + 6.5, 34), (y + 4, 40), (y + 4, P.MAST_H), (y - 4, P.MAST_H), (y - 4, 40), (y - 6.5, 34)], x - 1.5, x + 1.5)
    b += prism_y([(x - 5.5, 3), (x + 5.5, 3), (x + 1.5, 9), (x - 1.5, 9)], y - 6.5, y + 6.5)
    b -= [box(x - 3, x + 3, y + k - 0.9, y + k + 0.9, z, z + 3.2) for z in (13, 27) for k in (-4.6, 4.6)]
    b -= [box(x - 3, x + 3, y + k - 0.8, y + k + 0.8, z, z + 3) for z in (44, P.MAST_H - 7) for k in (-2.4, 2.4)]
    return b - _feet([(x, y - 10), (x, y + 10)], 4)
