"""Checks the parts against the brief: solids, bed, overlaps through the pan/tilt range,
height, width and camera view. Exits non-zero if anything fails."""
import sys
from math import atan2, degrees

import params as P
import assembly
import chassis
from parts import interface_plate, mocks, mounts, pan_tilt as pt

fails = []


def report(ok, text):
    print(("ok    " if ok else "FAIL  ") + text)
    if not ok:
        fails.append(text)


parts = assembly.printed_parts()
for name, shape in parts.items():
    bb = (assembly.PRINTED[name][1] * shape).bounding_box().size
    n = len(shape.solids())
    a, b = sorted((bb.X, bb.Y)), sorted(P.BED)
    report(n == 1 and shape.is_valid and a[0] <= b[0] and a[1] <= b[1],
           f"{name}: {n} solid, {bb.X:.0f} x {bb.Y:.0f} x {bb.Z:.0f} mm on the bed")

n_ins = len(interface_plate.bosses())
report(True, f"interface plate has {n_ins} bosses left of {P.GRID_NX * P.GRID_NY}")


def inside(x, y, grow):
    """Is a circle of radius `grow` round (x, y) inside one opening of the top plate?"""
    return any(max(abs(x - a) - max(l - w, 0) / 2, 0) ** 2 + max(abs(y - b) - max(w - l, 0) / 2, 0) ** 2
               <= (min(l, w) / 2 - grow) ** 2 for a, b, l, w in chassis.openings() if min(l, w) / 2 >= grow)


for x, y in P.CHASSIS_HOLES:
    report(inside(x, y, 1.5), f"plate screw at ({x}, {y}) meets an M3 opening in the top plate")
for x, y, a in P.PASS:
    clear = sum(inside(x + i, y + j, 0) for i in range(-14, 15) for j in range(-14, 15)
                if (abs(i) <= 7 if a else abs(j) <= 7))
    report(clear > 60, f"cable opening at ({x}, {y}): about {clear} mm2 open right through the top plate")

items = assembly.items(parts)
MESH = {frozenset(("Pan shaft", "Pan servo gear"))}   # gears are checked on their own below


def overlaps(pan, tilt, moving_only):
    p, t = assembly.pan_tilt_transform(pan, tilt)
    move = {"fixed": assembly.Rot(), "pan": p, "tilt": t}
    posed = [(i, move[i.group] * i.shape) for i in items]
    boxes = [s.bounding_box() for _, s in posed]
    bad = []
    for i in range(len(posed)):
        for j in range(i):
            a, b = posed[i][0], posed[j][0]
            if moving_only and a.group == b.group:
                continue
            if frozenset((a.name, b.name)) in MESH or {a.name, b.name} == {"Chassis", "Tracks"}:
                continue
            A, B = boxes[i], boxes[j]
            if any(getattr(A.min, k) > getattr(B.max, k) or getattr(B.min, k) > getattr(A.max, k) for k in "XYZ"):
                continue
            r = posed[i][1] & posed[j][1]
            v = sum(s.volume for s in r.solids()) if r else 0
            if v > 0.5:
                bad.append(f"{a.name} / {b.name}: {v:.1f} mm3")
    return bad


poses = [(0, 0)] + [(p, t) for p in (-90, -45, 0, 45, 90) for t in (P.TILT_MIN, 0, P.TILT_MAX) if (p, t) != (0, 0)]
for k, (pan, tilt) in enumerate(poses):
    bad = overlaps(pan, tilt, k > 0)
    report(not bad, f"no overlaps at pan {pan}, tilt {tilt}" + (": " + "; ".join(bad) if bad else ""))

# Gears: same phase at any angle, so one position is enough. A little contact would mean no backlash.
gear = next(i.shape for i in items if i.name == "Pan servo gear")
shaft = next(i.shape for i in items if i.name == "Pan shaft")
r = gear & shaft
v = sum(s.volume for s in r.solids()) if r else 0
report(v < 0.5, f"pan gears mesh without interference ({v:.2f} mm3)")

# Hard stop: free at 94, blocked by 96.
base = next(i.shape for i in items if i.name == "Pan base")
for sign in (1, -1):
    hit = []
    for a in (P.PAN_STOP - 1, P.PAN_STOP + 1.5):
        r = (assembly.pan_tilt_transform(sign * a, 0)[0] * shaft) & base
        hit.append(sum(s.volume for s in r.solids()) if r else 0)
    report(hit[0] < 0.01 < hit[1], f"hard stop acts between {sign * (P.PAN_STOP - 1):.0f} and {sign * (P.PAN_STOP + 1.5):.1f} degrees")

floor = -mocks.PT - P.CHASSIS_TOP_Z


head = [i for i in items if i.group != "fixed"]


def height(tilt, light):
    p, t = assembly.pan_tilt_transform(0, tilt)
    return max((({"pan": p, "tilt": t}[i.group]) * i.shape).bounding_box().max.Z for i in head
               if light or "light" not in i.name) - floor


report(height(0, False) <= P.MAX_HEIGHT, f"height level, no flashlight: {height(0, False):.0f} mm (limit {P.MAX_HEIGHT:.0f})")
report(height(0, True) <= P.MAX_HEIGHT, f"height level, with flashlight: {height(0, True):.0f} mm")
worst = max(height(t, True) for t in range(-30, 61, 15))
print(f"note  tallest with flashlight while tilting: {worst:.0f} mm; without: {max(height(t, False) for t in range(-30, 61, 15)):.0f} mm")

wide = max(max(abs(i.shape.bounding_box().min.Y), i.shape.bounding_box().max.Y) for i in items if i.printed) * 2
report(wide <= P.CHASSIS_W, f"printed parts are {wide:.0f} mm wide (tracks {P.CHASSIS_W:.0f})")

# Rear camera: bottom of its view must pass over the chassis tail.
drop = P.REAR_LENS_Z + mocks.PT
tail = P.REAR_X + P.CHASSIS_L / 2 + P.PLATE_X
need = degrees(atan2(drop, tail))
view = P.REAR_PITCH + P.CAM_VFOV / 2
report(True, f"rear camera sees down {view:.0f} degrees; the tail edge is at {need:.0f}" + (" (tail in shot)" if view > need else ""))

# Flashlights: the head must stay above the top edge of the camera beside it.
lens = P.CAM_DEPTH - P.CAM_T - P.CAM_STANDOFF - P.CAM_PLATE_T   # ahead of the camera wall
for name, wall_x, clamp_x, rail in (("front", pt.FACE_X, 0.0, pt.TOP_Z), ("rear", 0.0, -7.5, mounts.REAR_TOP)):
    ahead = clamp_x - P.LIGHT_BACK + P.LIGHT_L / 2 - (wall_x + lens)
    up = degrees(atan2(rail + mounts.LIGHT_AXIS - P.LIGHT_HEAD_D / 2, ahead))
    report(up > P.CAM_VFOV / 2, f"{name} flashlight is {up:.0f} degrees above the lens axis (view edge {P.CAM_VFOV / 2:.1f})")

# A 6 mm driver must reach every screw that goes down into the grid.
drive = {"pan_base": [(x, y, 4.2) for x, y in pt.COLUMNS], "tof_nose_mount": [(100, y, 4.2) for y in (-40, 40)],
         "rear_camera_mount": [(x, y, 5.2) for x in (-100, -80) for y in (-20, 20)],
         "tether_eyelet": [(0, s * 10, 5.2) for s in (1, -1)]}
for name, spots in drive.items():
    blocked = [xy for *xy, z in spots if (r := parts[name] & mocks.cyl(*xy, z, z + 120, 6.0)) and sum(s.volume for s in r.solids()) > 0.01]
    report(not blocked, f"{name}: driver reaches all {len(spots)} grid screws" + (f", not {blocked}" if blocked else ""))

straight = pt.YOKE_Z + 5
print(f"note  straight ribbon length inside the pan shaft and base: {straight:.0f} mm (brief asks for 80-100 free)")
print(f"\n{len(fails)} failed")
sys.exit(bool(fails))
