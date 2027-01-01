"""Hiwonder tank chassis (two-deck version), measured from the maker's STEP file.

Lengths in mm. Chassis frame: X toward the drive sprockets and motors, Y left, Z = 0 on the
top plate's upper face, origin at the middle of the top plate. `place()` turns that into the
plate frame the printed parts use, for either choice of front.
"""
import params as P

TOP_T = 2.0
FLOOR = -119.4                 # bottom of the tracks, suspension as drawn (unloaded)
OUTLINE = [(135.0, 29.0), (92.0, 71.8), (-97.0, 71.8), (-135.0, 48.5)]   # half outline, corners

# Openings in the top plate, one side of the centreline: x, y, length along x, width along y.
ROUND = [(65.7, 43.8, 3.2), (37.4, 53.7, 3.2), (-100.7, 53.7, 3.2), (-114.9, 47.1, 3.2)]   # M3 clearance
SLOTS_X = [(56.6, 57.4, 29.0, 3.2), (18.4, 57.4, 29.0, 3.2), (-23.4, 57.4, 29.0, 3.2), (-61.6, 57.4, 29.0, 3.2),
           (37.5, 65.4, 67.2, 3.2), (-42.5, 65.4, 67.2, 3.2)]
# Openings across the middle: x, length along y, width along x. The two 8.5 mm ones pass cables.
SLOTS_Y = [(130.4, 43.2, 3.2), (50.7, 76.9, 8.5), (24.5, 72.7, 3.2), (16.5, 72.7, 3.2), (8.0, 72.7, 3.2),
           (0.0, 72.7, 3.2), (-24.3, 76.9, 8.5), (-54.7, 68.3, 4.3), (-70.7, 68.3, 4.3), (-86.7, 68.3, 4.3),
           (-102.7, 68.3, 4.3), (-128.1, 73.4, 5.4)]
# Screw heads standing on the top plate (they hold it to the pillars).
HEADS = [(93.3, 34.1), (-93.5, 31.4)]
HEAD_D, HEAD_H = 10.0, 2.5     # size across the head is an estimate, height is from the file

LOWER_Z, LOWER = -27.1, (127.9, -115.7, 50.7)        # lower deck: upper face, front, rear, half width
BODY_BOTTOM = -87.0
TRACK_Y = (55.8, 96.8)         # inner and outer edge of a track
TRACK_TOP = -31.4
TRACK_LOOP = [(124.7, -60), (122.5, -48.5), (116, -38.6), (107, -32.5), (98, -31.4), (-85, -31.4), (-94, -34.7), (-104.5, -39.2),
              (-124, -48), (-132.5, -52.5), (-142, -62.5), (-145, -76),   # over the cleat tips, 1 mm to spare at the ends
              (-138, -92), (-78, -117), (-60, -119.4), (52, -119.4), (70, -112), (118, -76)]


def place(x, y):
    """Chassis frame to plate frame."""
    s = 1 if P.SPROCKETS_FRONT else -1
    return s * x - P.PLATE_X, s * y


def openings():
    """Every top-plate opening as (x, y, length along X, length along Y), plate frame."""
    out = []
    for s in (1, -1):
        out += [(*place(x, s * y), d, d) for x, y, d in ROUND]
        out += [(*place(x, s * y), l, w) for x, y, l, w in SLOTS_X]
    return out + [(*place(x, 0), w, l) for x, l, w in SLOTS_Y]


def heads():
    return [place(x, s * y) for x, y in HEADS for s in (1, -1)]


# M3 holes in the lower plate that match the Pi's own pattern: x of each pair, and the y pair used.
# The Pi has the front set, turned so its camera connectors face the slits in the middle.
BOARD_X = {"pi": (17.3, 66.3), "stm32": (-77.7, -28.7)}
BOARD_Y = {"pi": (-21.5, 36.5), "stm32": (-36.5, 21.5)}
GAP = -TOP_T - LOWER_Z         # clear height between the two plates


def board_holes(which):
    return [place(x, y) for x in BOARD_X[which] for y in BOARD_Y[which]]
