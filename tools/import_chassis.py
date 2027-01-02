"""Turn the maker's chassis STEP into a light mesh for the 3D viewer (kept out of git).

    python tools/import_chassis.py "Chassis Model Drawing.stp"

Writes vendor/chassis.npz in the chassis frame of chassis.py. Bodies are converted in four
processes; it takes about three minutes. Screws, springs and other small bodies are left out.
"""
import subprocess
import sys
from pathlib import Path

import numpy as np

VENDOR = Path(__file__).parent.parent / "vendor"
CENTRE = (8.96, 3.96, 125.23)      # top plate middle and upper face, file coordinates


def worker(path, k):
    from build123d import Compound
    from nanocct.STEPControl import STEPControl_Reader
    r = STEPControl_Reader()
    r.ReadFile(path)
    model = r.Model()
    bodies = [e for i in range(1, model.NbEntities() + 1)
              if (e := model.Value(i)).DynamicType().Name() in
              ("StepShape_ManifoldSolidBrep", "StepShape_ShellBasedSurfaceModel")]
    out = {}
    for n, e in list(enumerate(bodies))[k::4]:
        r.TransferEntity(e)
        out[n] = Compound(r.Shape(r.NbShapes()))
    save(out, k)


def save(shapes, k):
    VENDOR.mkdir(exist_ok=True)
    data = {}
    for n, s in shapes.items():
        b = s.bounding_box()
        if max(b.size) < 15 or len(s.faces()) in (59, 97):      # small hardware and springs' ends
            continue
        v, t = s.tessellate(0.5, 1.0)
        v = np.array([(-(q.Y - CENTRE[1]), q.X - CENTRE[0], q.Z - CENTRE[2]) for q in v], np.float32)
        data[f"v{n}"], data[f"t{n}"] = v, np.array(t, np.uint32)
        # Tracks (82 faces a link) and the rest are drawn in different colours.
        data[f"k{n}"] = np.array([len(s.faces()) == 82])
    np.savez_compressed(VENDOR / f"part{k}.npz", **data)


def merge():
    groups = {"body": ([], []), "tracks": ([], [])}
    for k in range(4):
        z = np.load(VENDOR / f"part{k}.npz")
        for name in z.files:
            if name[0] == "v":
                vs, ts = groups["tracks" if z["k" + name[1:]][0] else "body"]
                ts.append(z["t" + name[1:]] + sum(map(len, vs)))
                vs.append(z[name])
        z.close()
        (VENDOR / f"part{k}.npz").unlink()
    np.savez_compressed(VENDOR / "chassis.npz", **{f"{g}_{c}": np.concatenate(a)
                                                   for g, va in groups.items() for c, a in zip("vt", va)})
    for g, (v, t) in groups.items():
        print(g, sum(map(len, t)), "triangles")


if __name__ == "__main__":
    if len(sys.argv) == 3:
        worker(sys.argv[1], int(sys.argv[2]))
    else:
        jobs = [subprocess.Popen([sys.executable, __file__, sys.argv[1], str(k)]) for k in range(4)]
        if any([j.wait() for j in jobs]):
            sys.exit("conversion failed")
        merge()
