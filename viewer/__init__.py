"""Writes the 3D viewer: one HTML page with every part's mesh inside it."""
import base64
import json
from array import array
from pathlib import Path

import params as P
from parts import pan_tilt as pt
from parts.mocks import PT
import assembly
import clearance


def _b64(kind, values):
    return base64.b64encode(array(kind, values).tobytes()).decode()


MESH = Path(__file__).parent.parent / "vendor" / "chassis.npz"


def _real_chassis():
    import numpy as np
    z, out, s = np.load(MESH), [], 1 if P.SPROCKETS_FRONT else -1
    for key, name, color in (("body", "Chassis", "#9aa3ad"), ("tracks", "Tracks", "#4b5563")):
        v = z[key + "_v"] * np.array([s, s, 1], np.float32) + np.array([-P.PLATE_X, 0, -PT], np.float32)
        out.append({"name": name, "group": "fixed", "part": "", "color": color, "explode": (0, 0, 0), "size": [0, 0, 0],
                    "cm3": 0, "v": base64.b64encode(v.astype("<f4").tobytes()).decode(),
                    "i": base64.b64encode(z[key + "_t"].astype("<u4").tobytes()).decode()})
    return out


def write(items, path: Path, tolerance=0.08, real_chassis=False):
    data = []
    for it in items:
        verts, tris = it.shape.tessellate(tolerance, 0.25)
        bb = (assembly.PRINTED[it.part][1] if it.part else assembly.Rot()) * it.shape
        s = bb.bounding_box().size
        data.append({
            "name": it.name, "group": it.group, "part": it.part, "color": it.color, "explode": it.explode,
            "size": [round(s.X, 1), round(s.Y, 1), round(s.Z, 1)], "cm3": round(it.shape.volume / 1000, 1),
            "v": _b64("f", [c for v in verts for c in (v.X, v.Y, v.Z)]),
            "i": _b64("I", [k for t in tris for k in t]),
        })
    if real_chassis and MESH.exists():      # the maker's own CAD in place of the stand-ins
        data = [d for d in data if d["name"] not in ("Chassis", "Tracks")] + _real_chassis()
    tilt = assembly.TILT.position
    scene = {"items": data, "pan": [*P.PAN_AT, 0], "tilt": [tilt.X, tilt.Y, tilt.Z],
             "tiltRange": [P.TILT_MIN, P.TILT_MAX], "panRange": [clearance.PANS[0], clearance.PANS[-1]], "gaps": clearance.table(items),
             "rearY": 0, "servoY": P.PAN_AT[1] + pt.C}
    html = (Path(__file__).parent / "template.html").read_text()
    path.write_text(html.replace("/*SCENE*/null", json.dumps(scene, separators=(",", ":"))))
    return f"{path} ({path.stat().st_size / 1e6:.1f} MB)"
