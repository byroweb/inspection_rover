"""Export every part: `python build.py` writes out/<part>.step and out/<part>.stl, the
assembly as one STEP, and the 3D viewer. `--measure` only lists the MEASURE values."""
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE / "out"


def measure_list():
    rows = []
    for line in (HERE / "params.py").read_text().splitlines():
        m = re.match(r"([A-Z][A-Z0-9_, ]*?) = (.*?)\s+# (.*?)MEASURE\s*(.*)", line)
        if m:
            rows.append((m[1], m[2], (m[3] + m[4]).strip() or m[1]))
    return rows


def main():
    if "--measure" in sys.argv:
        for name, value, note in measure_list():
            print(f"{name:34} {value:34} {note}")
        return
    from build123d import Compound, export_step, export_stl
    import assembly
    import viewer

    OUT.mkdir(exist_ok=True)
    parts = assembly.printed_parts()
    for name, shape in parts.items():
        shape.label = name
        export_step(shape, str(OUT / f"{name}.step"))
        flat = assembly.PRINTED[name][1] * shape          # STL: ready to slice
        bb = flat.bounding_box()
        flat = assembly.Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * flat
        export_stl(flat, str(OUT / f"{name}.stl"), tolerance=0.03, angular_tolerance=0.2)
        print(f"{name:20} {bb.size.X:6.1f} x {bb.size.Y:6.1f} x {bb.size.Z:6.1f} mm  {shape.volume / 1000:6.1f} cm3")
    items = assembly.items(parts)
    kids = []
    for it in items:
        c = Compound(children=[s for s in it.shape.solids()])
        c.label = it.name
        kids.append(c)
    export_step(Compound(label="rover_assembly", children=kids), str(OUT / "assembly.step"))
    print("viewer:", viewer.write(items, OUT / "viewer.html"))
    if viewer.MESH.exists():
        print("viewer with the maker's chassis:", viewer.write(items, viewer.MESH.parent / "viewer.html", real_chassis=True))


if __name__ == "__main__":
    main()
