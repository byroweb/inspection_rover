"""Gap between the moving camera head (flashlight included) and the raised rear hull, for every
5 degrees of pan and tilt. Used by check.py and shown live in the viewer."""
import numpy as np
from scipy.spatial import cKDTree

import assembly
import params as P

PANS = list(range(-95, 96, 5))
TILTS = list(range(int(P.TILT_MIN), int(P.TILT_MAX) + 1, 5))
_done = {}              # the last answer: the build writes two viewers from the same parts


def surface(shape, pitch=2.0):
    """Points all over a surface, no further apart than about `pitch`."""
    v, t = shape.tessellate(0.1, 0.2)
    v, t = np.array([[p.X, p.Y, p.Z] for p in v]), np.array(t)
    tri, done = v[t], []
    while len(tri):
        side = np.linalg.norm(tri - np.roll(tri, -1, axis=1), axis=2)
        big = side.max(axis=1) > pitch
        done.append(tri[~big].reshape(-1, 3))
        tri, k = tri[big], side[big].argmax(axis=1)
        i = np.arange(len(tri))
        a, b, c = tri[i, k], tri[i, (k + 1) % 3], tri[i, (k + 2) % 3]
        m = (a + b) / 2
        tri = np.concatenate([np.stack([a, m, c], 1), np.stack([m, b, c], 1)])
    return np.unique(np.concatenate(done).round(2), axis=0)


def table(items):
    """Rows by tilt, columns by pan: smallest gap in mm."""
    if _done.get("items") is items:
        return _done["rows"]
    hull = surface(next(i.shape for i in items if i.name == "Hull rear"))
    hull = hull[(hull[:, 0] > P.VTX_AT[0]) & (hull[:, 2] > 0)]        # the part that faces the head
    head = {g: cKDTree(np.concatenate([surface(i.shape) for i in items if i.group == g])) for g in ("pan", "tilt")}
    o, t0 = np.array([*P.PAN_AT, 0]), assembly.TILT.position
    t0 = np.array([t0.X, t0.Y, t0.Z])

    def turn(p, at, axis, deg):
        c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg))
        m = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) if axis == "z" else np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
        return (p - at) @ m.T + at

    def gap(group, p, most=1e9):      # a rough answer from a few points bounds the search over all of them
        most = min(most, head[group].query(p[::60])[0].min())
        return float(min(most, head[group].query(p, distance_upper_bound=most)[0].min()))

    rows = [[0] * len(PANS) for _ in TILTS]
    for k, pan in enumerate(PANS):    # the hull is turned the other way, so the head's points stay put
        seen = turn(hull, o, "z", -pan)
        pan_only = gap("pan", seen)
        for j, tilt in enumerate(TILTS):
            rows[j][k] = round(gap("tilt", turn(seen, t0, "y", tilt), pan_only), 1)
    _done.update(items=items, rows=rows)
    return rows
