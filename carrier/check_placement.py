# Placement report + checks for modulino-carrier.kicad_pcb. Run with KiCad's Python.
import os, pcbnew
from pcbnew import ToMM

b = pcbnew.LoadBoard(os.path.join(os.path.dirname(os.path.abspath(__file__)), "modulino-carrier.kicad_pcb"))
outline = pcbnew.SHAPE_POLY_SET()
assert b.GetBoardPolygonOutlines(outline, False), "outline not closed"

print(f"{'Ref':5} {'Side':6} {'x':>7} {'y':>7} {'rot':>5}  Value")
for fp in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
    p = fp.GetPosition()
    print(f"{fp.GetReference():5} {'bottom' if fp.IsFlipped() else 'top':6} {ToMM(p.x):7.2f} {ToMM(p.y):7.2f} "
          f"{fp.GetOrientationDegrees():5.0f}  {fp.GetValue()}")

fps = {f.GetReference(): f for f in b.GetFootprints()}
def column(ref):
    return sorted(((ToMM(p.GetPosition().y), ToMM(p.GetPosition().x), p.GetNumber(), p.GetNetname())
                   for p in fps[ref].Pads()))
j1, j2 = column("J1"), column("J2")
print("\nJ1 pad (x,y) net            | J2 pad (x,y) net")
for a, c in zip(j1, j2):
    print(f"  {a[2]} ({a[1]:.2f},{a[0]:.2f}) {a[3]:4}  |  {c[2]} ({c[1]:.2f},{c[0]:.2f}) {c[3]:4}")
ok_y = [a[0] for a in j1] == [c[0] for c in j2]
ok_net = [a[3] for a in j1] == [c[3] for c in j2] == ["SCL", "SDA", "3V3", "GND"]
print("CHECK J1/J2 pad y identical:", "PASS" if ok_y else "FAIL")
print("CHECK J1/J2 nets match top->bottom (SCL,SDA,3V3,GND):", "PASS" if ok_net else "FAIL")

def inside(bbox):
    return all(outline.Contains(pcbnew.VECTOR2I(x, y)) for x in (bbox.GetLeft(), bbox.GetRight())
               for y in (bbox.GetTop(), bbox.GetBottom()))
SILK = (pcbnew.F_SilkS, pcbnew.B_SilkS)
bad = []
for fp in b.GetFootprints():
    r = fp.GetReference()
    for p in fp.Pads():
        if not inside(p.GetBoundingBox()): bad.append(f"{r} pad {p.GetNumber()}")
    items = list(fp.GraphicalItems()) + [fp.Reference(), fp.Value()]
    for it in items:
        hidden = hasattr(it, "IsVisible") and not it.IsVisible()  # hidden text is not printed
        if it.GetLayer() in SILK and not hidden and not inside(it.GetBoundingBox()):
            bad.append(f"{r} silk {it.GetClass()} on {b.GetLayerName(it.GetLayer())}")
for d in b.GetDrawings():
    if d.GetLayer() in SILK and not inside(d.GetBoundingBox()): bad.append(f"board silk {d.GetClass()}")
print("CHECK no pad/silk outside board:", "PASS" if not bad else "FAIL " + "; ".join(bad))
print("  (J1/J2 bodies are on F.Fab/F.CrtYd only and are expected to overhang)")
