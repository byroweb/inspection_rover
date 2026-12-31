"""Writes the 3D viewer: one HTML page with every part's mesh inside it."""
import base64
import json
from array import array
from pathlib import Path

import params as P
from parts import pan_tilt as pt
import assembly


def _b64(kind, values):
    return base64.b64encode(array(kind, values).tobytes()).decode()


def write(items, path: Path, tolerance=0.08):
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
    tilt = assembly.TILT.position
    scene = {"items": data, "pan": [*P.PAN_AT, 0], "tilt": [tilt.X, tilt.Y, tilt.Z],
             "tiltRange": [P.TILT_MIN, P.TILT_MAX], "panRange": [-90, 90],
             "rearY": 0, "servoY": P.PAN_AT[1] + pt.C}
    html = (Path(__file__).parent / "template.html").read_text()
    path.write_text(html.replace("/*SCENE*/null", json.dumps(scene, separators=(",", ":"))))
    return f"{path} ({path.stat().st_size / 1e6:.1f} MB)"
