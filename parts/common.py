"""Small helpers shared by the part modules (build123d, algebra style)."""
from math import cos, pi, radians, sin, sqrt, tan, acos

from build123d import *  # noqa: F401,F403
import params as P


def box(x0, x1, y0, y1, z0, z1):
    """Axis-aligned box from its limits."""
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def cyl(x, y, z0, z1, d):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(d / 2, z1 - z0)


def cyl_x(x0, x1, y, z, d):
    return Pos((x0 + x1) / 2, y, z) * Rot(0, 90, 0) * Cylinder(d / 2, abs(x1 - x0))


def cyl_y(x, y0, y1, z, d):
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(d / 2, abs(y1 - y0))


def rbox(x0, x1, y0, y1, z0, z1, r):
    """Box with rounded vertical corners."""
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, z0) * extrude(RectangleRounded(x1 - x0, y1 - y0, r), z1 - z0)


def slot(x, y, length, width, z0, z1, angle=0):
    return Pos(x, y, z0) * Rot(0, 0, angle) * extrude(SlotOverall(length, width), z1 - z0)


def hexagon(x, y, z0, z1, af, angle=0):
    return Pos(x, y, z0) * Rot(0, 0, angle) * extrude(RegularPolygon(af / sqrt(3), 6), z1 - z0)


def prism_y(points, y0, y1):
    """Polygon given as (x, z) points, extruded from y0 to y1."""
    face = make_face(Polyline(*[(x, y0, z) for x, z in points], close=True))
    return extrude(face, y1 - y0, dir=(0, 1, 0))


def prism_x(points, x0, x1):
    """Polygon given as (y, z) points, extruded from x0 to x1."""
    face = make_face(Polyline(*[(x0, y, z) for y, z in points], close=True))
    return extrude(face, x1 - x0, dir=(1, 0, 0))


def grid():
    nx, ny = P.GRID_NX // 2, P.GRID_NY // 2
    return [(i * P.PITCH, j * P.PITCH) for i in range(-nx, nx + 1) for j in range(-ny, ny + 1)]


def tray_screws(x0, x1, y0, y1, avoid, gap=7.5, edge=5.0):
    """The four outermost usable grid holes under a tray: inside its outline, clear of `avoid`."""
    ok = [(x, y) for x, y in grid()
          if x0 + edge <= x <= x1 - edge and y0 + edge <= y <= y1 - edge
          and all((x - a) ** 2 + (y - b) ** 2 >= gap ** 2 for a, b in avoid)]
    corners = {max(ok, key=lambda p, s=s: s[0] * p[0] + 1.01 * s[1] * p[1])
               for s in ((1, 1), (1, -1), (-1, 1), (-1, -1))}
    if len(corners) < 4:
        raise ValueError(f"only {len(corners)} usable grid holes under this tray: move it or its board holes")
    return sorted(corners)


def spur_gear(teeth, module, height, backlash=0.0, pressure=20.0):
    """Involute spur gear standing on Z = 0, with a tooth centred on +X."""
    rp = teeth * module / 2
    rb, ro, rr = rp * cos(radians(pressure)), rp + module, rp - 1.25 * module
    inv = lambda r: (lambda a: tan(a) - a)(acos(min(1.0, rb / r)))
    half = pi / (2 * teeth) - backlash / (2 * rp) + inv(rp)   # half tooth angle at the base circle
    r0 = max(rb, rr)
    flank = [(r0 + (ro - r0) * i / 6) for i in range(7)]
    at = lambda r, a: (r * cos(a), r * sin(a))
    edges, last, first = [], None, None
    for k in range(teeth):
        c = 2 * pi * k / teeth
        up = [at(r, c - (half - inv(r))) for r in flank]
        down = [at(r, c + (half - inv(r))) for r in reversed(flank)]
        start, end = up[0], down[-1]
        if rr < r0:                      # undercut-free radial root below the base circle
            start, end = at(rr, c - half), at(rr, c + half)
            edges += [Line(start, up[0]), Line(down[-1], end)]
        edges += [Spline(*up), Line(up[-1], down[0]), Spline(*down)]
        if last:
            edges.append(Line(last, start))
        first, last = first or start, end
    edges.append(Line(last, first))
    return extrude(make_face(Wire(edges)), height)


def servo_cutters(depth):
    """Cut-outs to hang a servo under a deck: output shaft on the Z axis pointing up,
    ears against the deck's underside at Z = 0, deck `depth` thick, body running to -X."""
    f = P.SV_FIT / 2
    mid = P.SV_SHAFT - P.SV_L / 2
    body = box(mid - P.SV_L / 2 - f, mid + P.SV_L / 2 + f, -P.SV_W / 2 - f, P.SV_W / 2 + f, -1, depth + 1)
    return body + [cyl(mid + s * P.SV_HOLES / 2, 0, -1, depth + 1, P.M2_PILOT) for s in (1, -1)]


def horn_pocket(depth):
    """Pocket for a one-arm servo horn, opening at Z = 0 and going down, arm along -X; the
    middle is open right through for the spline screw. Two M2 pilots fix the arm."""
    w, n = P.SV_HORN_W + 0.3, P.SV_HORN_LEN + 0.3
    t = P.SV_HORN_T
    return (cyl(0, 0, -t, 1, P.SV_HORN_HUB + 0.3) + box(-n, 0, -w / 2, w / 2, -t, 1)
            + cyl(0, 0, -depth - 1, 1, 5.5)
            + [cyl(-x, 0, -depth - 1, 1, P.M2_PILOT) for x in (7.0, 11.0)])


def camera_wall(y0, y1, z0, z1):
    """Plate a B0311 screws to. Camera looks along +X; origin on the lens axis at the
    plate's front face. The board sits behind on posts and the lens comes through."""
    t, s, dz = P.CAM_PLATE_T, P.CAM_STANDOFF, -P.CAM_LENS_Z   # dz: board centre above the lens
    w = P.CAM_WINDOW / 2
    wall = box(-t, 0, y0, y1, z0, z1)
    holes = [(sy * P.CAM_HOLE_Y, z + dz) for sy in (1, -1) for z in P.CAM_HOLES_Z]
    wall += [cyl_x(-t - s, -t + 0.1, y, z, 4.6) for y, z in holes]
    # A 45-degree flare in front keeps the wide view clear of the plate.
    flare = Pos(-t / 2, 0, 0) * Rot(0, 90, 0) * loft(
        [Rectangle(2 * w, 2 * w), Pos(0, 0, t / 2 + 0.01) * Rectangle(2 * w + t, 2 * w + t)])
    return wall - box(-t - 1, 1, -w, w, -w, w) - flare - [cyl_x(-t - s - 1, -0.6, y, z, P.M2_PILOT) for y, z in holes]


LIGHT_R = (P.LIGHT_D + P.LIGHT_FIT) / 2
LIGHT_RO = LIGHT_R + P.LIGHT_WALL


def light_ring(x0, x1, up):
    """Split ring for a flashlight along X, as (solid, cutters). One M3 x 16 and a nut close it.
    The screw ears point up or down; its head is on the -Y side."""
    s, xm = (1 if up else -1), (x0 + x1) / 2
    z0, z1 = sorted((s * (LIGHT_R + 0.5), s * (LIGHT_RO + 9)))
    zs = s * (LIGHT_RO + 4.6)
    solid = cyl_x(x0, x1, 0, 0, 2 * LIGHT_RO) + box(x0, x1, -5.8, 5.8, z0, z1)
    z0, z1 = sorted((0, s * (LIGHT_RO + 10)))
    nut = Pos(xm, 0, zs) * Rot(-90, 0, 0) * hexagon(0, 0, 5.8 - 2.0, 8, P.M3_NUT_AF)
    return solid, [cyl_x(x0 - 1, x1 + 1, 0, 0, 2 * LIGHT_R), box(x0 - 1, x1 + 1, -0.8, 0.8, z0, z1),
                   cyl_y(xm, -7, 7, zs, P.M3), nut]
