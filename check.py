"""Checks the parts against the brief: solids, bed, overlaps through the pan/tilt range,
height, width and camera view. Exits non-zero if anything fails."""
import subprocess
import sys
from math import atan2, degrees, radians, tan

import params as P
import assembly
import chassis
import clearance
from parts import covers, interface_plate, mocks, mounts, pan_tilt as pt

fails = []


def report(ok, text):
    print(("ok    " if ok else "FAIL  ") + text)
    if not ok:
        fails.append(text)


PANS = (-95, -70, -45, -20, 0, 20, 45, 70, 95)
POSES = [(0, 0)] + [(p, t) for p in PANS for t in (P.TILT_MIN, 0, 30, P.TILT_MAX) if (p, t) != (0, 0)]
SHARES = 3
share = int(sys.argv[1]) if len(sys.argv) > 1 else None      # helper process: a third of the poses
helpers = [] if share is not None else [subprocess.Popen([sys.executable, __file__, str(k)], stdout=subprocess.PIPE, text=True)
                                        for k in range(SHARES)]

parts = assembly.printed_parts()
if share is None:
    for name, shape in parts.items():
        bb = (assembly.PRINTED[name][1] * shape).bounding_box().size
        n = len(shape.solids())
        a, b = sorted((bb.X, bb.Y)), sorted(P.BED)
        report(n == 1 and shape.is_valid and a[0] <= b[0] and a[1] <= b[1],
               f"{name}: {n} solid, {bb.X:.0f} x {bb.Y:.0f} x {bb.Z:.0f} mm on the bed")
    report(True, f"interface plate has {len(interface_plate.bosses())} bosses left of {P.GRID_NX * P.GRID_NY}")


used = [(P.PAN_AT[0] + x, P.PAN_AT[1] + y) for x, y in pt.COLUMNS] + P.SWITCH_SCREWS + P.VTX_SCREWS + [(-60, -20), (-40, -20)]
used += [(x, s * y) for x, y in covers.PADS_F + covers.PADS_R for s in (1, -1)]
if share is None:
    gone = [p for p in used if p not in interface_plate.bosses()]
    report(not gone, f"all {len(used)} part screws have a boss under them" + (f", not {gone}" if gone else ""))


def inside(x, y, grow):
    """Is a circle of radius `grow` round (x, y) inside one opening of the top plate?"""
    return any(max(abs(x - a) - max(l - w, 0) / 2, 0) ** 2 + max(abs(y - b) - max(w - l, 0) / 2, 0) ** 2
               <= (min(l, w) / 2 - grow) ** 2 for a, b, l, w in chassis.openings() if min(l, w) / 2 >= grow)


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


if share is not None:
    for pan, tilt in POSES[share::SHARES]:
        bad = overlaps(pan, tilt, (pan, tilt) != (0, 0))
        report(not bad, f"no overlaps at pan {pan}, tilt {tilt:.0f}" + (": " + "; ".join(bad) if bad else ""))
    sys.exit()

for x, y in P.CHASSIS_HOLES:
    report(inside(x, y, 1.5), f"plate screw at ({x}, {y}) meets an M3 opening in the top plate")
for what, (x0, x1, y0, y1) in zip(("ribbon opening", "lead opening"), P.PASS):
    clear = sum(inside(x0 + i + 0.5, y0 + j + 0.5, 0) for i in range(int(x1 - x0)) for j in range(int(y1 - y0)))
    report(clear > 60, f"{what}: about {clear} mm2 open right through the top plate")

# Boards between the two chassis plates.
for name, holes, l, w, h in (("pi", P.PI_HOLES, P.PI_L, P.PI_W, P.PI_T + max(P.PI_COOLER_H, P.PI_USB_H)),
                             ("stm32", P.STM_HOLES, P.STM_L, P.STM_W, P.STM_T + P.STM_PARTS_H)):
    left = chassis.GAP - P.BOARD_STANDOFF - h
    report(left >= P.BOARD_GAP_MIN, f"{name} fits between the chassis plates with {left:.1f} mm over it")
    pts = [(mocks.board_place(name, assembly.Pos(x - l / 2, y - w / 2, 0) * mocks.box(-1, 1, -1, 1, 0, 1))).center() for x, y in holes]
    off = max(min(((p.X - a) ** 2 + (p.Y - b) ** 2) ** 0.5 for a, b in chassis.board_holes(name)) for p in pts)
    report(off <= 0.6, f"{name} holes are within {off:.2f} mm of holes already in the lower plate")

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
report(worst <= P.MAX_HEIGHT, f"tallest with flashlight while tilting: {worst:.0f} mm; without: {max(height(t, False) for t in range(-30, 61, 15)):.0f} mm")

ribbon_x, ribbon_z = (P.PASS[0][0] + P.PASS[0][1]) / 2, P.PLATE_H + chassis.TOP_T + 18     # slit, and the depth of the Pi's connector
pi_edge = mocks.board_place("pi", mocks.pi5()).bounding_box().min.X + 5
front = abs(pi_edge - ribbon_x) + ribbon_z + P.PAN_AT[0] - ribbon_x + 2 * P.PLATE_H + pt.YOKE_Z + P.TILT_AXIS + 15 + P.FFC_LOOP
rear = 2 * 18 + pi_edge + 104 + 75      # over the STM32, down through the wide slot at x = -104, back to the tail
for name, need in (("front", front), ("rear", rear)):
    report(need <= P.FFC_L, f"{name} camera ribbon needs about {need:.0f} of {P.FFC_L:.0f} mm")

gaps = clearance.table(items)
least = min(min(r) for r in gaps)
where = [(p, t) for t, r in zip(clearance.TILTS, gaps) for p, g in zip(clearance.PANS, r) if g == least][0]
report(least >= 5, f"camera head clears the rear hull by {least:.1f} mm at worst (pan {where[0]}, tilt {where[1]})")

# Taking the covers off: the lid goes straight up, then each side unit straight out.
def hits(moving, still, way, steps):
    bad = set()
    for d in steps:
        for m in moving:
            a = assembly.Pos(*(d * w for w in way)) * m.shape
            A = a.bounding_box()
            for s in still:
                B = s.shape.bounding_box()
                if any(getattr(A.min, k) > getattr(B.max, k) or getattr(B.min, k) > getattr(A.max, k) for k in "XYZ"):
                    continue
                r = a & s.shape
                if r and sum(x.volume for x in r.solids()) > 0.5:
                    bad.add(f"{m.name} / {s.name} at {d} mm")
    return sorted(bad)


lid = [i for i in items if i.name in ("Hull rear", "VTX fan", "Rear flashlight")]
rest = [i for i in items if i not in lid]
bad = hits(lid, rest, (0, 0, 1), (2, 6, 12, 20, 30, 45, 60))
report(not bad, "rear lid lifts straight off, antenna and switch in place" + (": " + "; ".join(bad) if bad else ""))
for side, s in (("left", 1), ("right", -1)):
    unit = [i for i in items if i.name in (f"Hull front {side}", f"Fender front {side}", f"Fender rear {side}",
                                            f"Lifting clip front {side}", f"Lifting clip rear {side}")]
    bad = hits(unit, [i for i in rest if i not in unit], (0, s, 0), (2, 6, 12, 20, 35, 60, 90))
    report(not bad, f"{side} side unit slides straight out, camera head in place" + (": " + "; ".join(bad) if bad else ""))
for name, names, way in (("nose", ("Nose panel", "ToF sensor"), 1), ("tail", ("Tail panel", "Rear camera", "Charging plug"), -1)):
    unit = [i for i in items if i.name in names]
    bad = hits(unit, [i for i in items if i not in unit], (way, 0, 0), (0.5, 1, 2, 4, 7, 10, 14, 20, 30))
    report(len(unit) == len(names) and not bad, f"{name} panel goes straight on and off, covers in place" + (": " + "; ".join(bad) if bad else ""))

tip = max(-i.shape.bounding_box().min.Y for i in items if i.name == "Kill switch")
report(tip <= P.CHASSIS_W / 2, f"kill switch lever reaches {tip:.0f} mm out; the track edge is at {P.CHASSIS_W / 2:.0f}")

gap = covers.FENDER_Z[0] - (chassis.TRACK_TOP - P.PLATE_H)
report(gap >= 5, f"fenders clear the top of the tracks by {gap:.1f} mm")

wide = max(max(abs(i.shape.bounding_box().min.Y), i.shape.bounding_box().max.Y) for i in items if i.printed) * 2
report(wide <= P.CHASSIS_W, f"printed parts are {wide:.0f} mm wide (tracks {P.CHASSIS_W:.0f})")

# Rear camera: where the bottom of its view meets the floor.
view, eye = P.REAR_PITCH + P.CAM_VFOV / 2, mounts.rear_frame().position
report(True, f"rear camera lens is {eye.Z - floor:.0f} mm up and sees the floor from {(eye.Z - floor) / tan(radians(view)):.0f} mm behind it")

# Front flashlight: outside the side edge of the camera beside it.
lens = P.CAM_DEPTH - P.CAM_T - P.CAM_STANDOFF - P.CAM_PLATE_T   # ahead of the camera wall
off = degrees(atan2(pt.PI_Y - pt.LIGHT_Y - P.LIGHT_HEAD_D / 2, P.LIGHT_FRONT - pt.FACE_X - lens))
report(off > P.CAM_HFOV / 2, f"front flashlight is {off:.0f} degrees off the lens axis (view edge {P.CAM_HFOV / 2:.0f})")
up = P.AFT_LIGHT_AT[2] - floor
report(True, f"rear flashlight is {up:.0f} mm up; the middle of its beam meets the floor {up / tan(radians(P.AFT_LIGHT_PITCH)):.0f} mm behind it")

# Buttons: a 3 mm rod straight down for the front light, a 14 mm fingertip for the rear one.
half = P.LIGHT_D / 2 + 0.3
for name, tool in (("3 mm rod reaches the front flashlight's button", assembly.TILT * assembly.Pos(P.LIGHT_FRONT - P.LIGHT_BUTTON, pt.LIGHT_Y, 0) * mocks.cyl(0, 0, half, 90, 3.0)),
                   ("fingertip reaches the rear flashlight's button", mounts.rear_light_frame() * assembly.Pos(-P.LIGHT_BUTTON, 0, 0) * mocks.cyl(0, 0, half, 60, 14.0))):
    over = [i.name for i in items if (r := tool & i.shape) and sum(s.volume for s in r.solids()) > 0.05]
    report(not over, name + (", blocked by " + ", ".join(over) if over else ""))

# A 6 mm driver must reach every screw that goes down into the grid.
drive = {"pan_base": [(x, y, 4.2) for x, y in pt.COLUMNS],
         "switch_panel": [(x, y, 4.2) for x, y in P.SWITCH_SCREWS],
         "vtx_tray": [(x, y, 4.2) for x, y in P.VTX_SCREWS],
         "receiver_mast": [(x, -20, 4.2) for x in (-60, -40)],
         "hull_rear": [(-80, y, 2.7) for y in (-60, 60)]}
for name, spots in drive.items():
    blocked = [xy for *xy, z in spots if (r := parts[name] & mocks.cyl(*xy, z, z + 120, 6.0)) and sum(s.volume for s in r.solids()) > 0.01]
    report(not blocked, f"{name}: driver reaches all {len(spots)} grid screws" + (f", not {blocked}" if blocked else ""))

deck = [i for i in items if i.group == "fixed" and i.name not in ("Chassis", "VTX fan") and not i.name.startswith(("Hull", "Fender", "Raspberry", "STM32"))]
for x, y in chassis.heads():
    tool = mocks.cyl(x, y, -5, 60, 6.0)
    over = [i.name for i in deck if (r := tool & i.shape) and sum(s.volume for s in r.solids()) > 0.01]
    print(f"note  deck screw at ({x:.0f}, {y:.0f}): " + ("covered by " + ", ".join(over) if over else "reached from above"))

fixed_top = max(i.shape.bounding_box().max.Z for i in items if i.group == "fixed") - floor
report(fixed_top <= P.MAX_HEIGHT, f"tallest fixed part: {fixed_top:.0f} mm")

for h in helpers:
    text = h.communicate()[0]
    print(text, end="")
    if h.returncode or "FAIL" in text:
        fails.append("poses")

straight = pt.YOKE_Z + 5 + P.PLATE_H
print(f"note  straight ribbon length from the top plate to the yoke: {straight:.0f} mm (brief asks for 80-100 free)")
print(f"\n{len(fails)} failed")
sys.exit(bool(fails))
