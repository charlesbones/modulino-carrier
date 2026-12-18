# Qwiic -> magnetic chain adapter: places, routes and fills qwiic-adapter.kicad_pcb, then self-checks.
# Plugs into the first carrier's male J1, so it carries the female half on its right edge, at the
# carrier's exact pad heights and nets. Run with KiCad's Python:
# /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
import os, pcbnew
from pcbnew import VECTOR2I, FromMM as mm, ToMM

HERE = os.path.dirname(os.path.abspath(__file__))
STOCK = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"
LOCAL = os.path.join(HERE, "..", "carrier", "modulino-carrier.pretty")
W, H, R = 22.0, 27.0, 1.0
Y = {"SCL": 9.75, "SDA": 12.25, "3V3": 14.75, "GND": 17.25}   # same rows as the carrier's J1/J2

b = pcbnew.BOARD()
b.SetCopperLayerCount(2)
nets = {}
for n in Y:
    nets[n] = pcbnew.NETINFO_ITEM(b, n); b.Add(nets[n])
F, B = pcbnew.F_Cu, pcbnew.B_Cu
def P(x, y): return VECTOR2I(mm(x), mm(y))

def edge(shape, *pts):
    s = pcbnew.PCB_SHAPE(b, shape); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1))
    if shape == pcbnew.SHAPE_T_ARC: s.SetArcGeometry(*map(lambda p: P(*p), pts))
    else: s.SetStart(P(*pts[0])); s.SetEnd(P(*pts[1]))
    b.Add(s)
k = R * (1 - 0.70710678)
S, A = pcbnew.SHAPE_T_SEGMENT, pcbnew.SHAPE_T_ARC
edge(S, (R, 0), (W - R, 0)); edge(A, (W - R, 0), (W - k, k), (W, R))
edge(S, (W, R), (W, H - R)); edge(A, (W, H - R), (W - k, H - k), (W - R, H))
edge(S, (W - R, H), (R, H)); edge(A, (R, H), (k, H - k), (0, H - R))
edge(S, (0, H - R), (0, R)); edge(A, (0, R), (k, k), (R, 0))

def place(lib, name, ref, value, x, y, rot=0, bottom=False, padnets=None):
    fp = pcbnew.FootprintLoad(lib, name); assert fp, name
    nick = "modulino-carrier" if lib == LOCAL else os.path.basename(lib)[:-len(".pretty")]
    fp.SetFPID(pcbnew.LIB_ID(nick, name))
    fp.SetReference(ref); fp.SetValue(value)
    fp.SetPosition(P(x, y)); fp.SetOrientationDegrees(rot)
    b.Add(fp)
    if bottom: fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    for pad in fp.Pads():
        n = (padnets or {}).get(pad.GetNumber())
        if n: pad.SetNet(nets[n])
    return fp

CONN = {"1": "SCL", "2": "SDA", "3": "3V3", "4": "GND"}
place(LOCAL, "Adafruit_5358_Female", "J2", "Adafruit 5358 (female)", W - 2.5, Y["SCL"], padnets=CONN)

# Qwiic (JST SH, pin 1 GND / 2 3V3 / 3 SDA / 4 SCL) on the bottom, opening facing the left edge.
# Bottom-side mirroring puts pin 4 SCL at the top, matching the magnetic row order, so nothing crosses.
QW = {"1": "GND", "2": "3V3", "3": "SDA", "4": "SCL", "MP": "GND"}
j1 = place(STOCK + "/Connector_JST.pretty", "JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal",
           "J1", "Qwiic (SM04B-SRSS-TB)", 5.0, 13.5, rot=90, bottom=True, padnets=QW)
fab = [g.GetBoundingBox() for g in j1.GraphicalItems() if g.GetLayer() == pcbnew.B_Fab and g.GetClass() == "PCB_SHAPE"]
INSET = 0.7   # mounting tabs stick 0.2 past the body front; 0.7 keeps them 0.5 mm off the edge (KiCad default)
j1.Move(VECTOR2I(mm(INSET) - min(bb.GetLeft() for bb in fab), 0))

for i, (x, y) in enumerate([(11.0, 4.0), (11.0, 23.0)], 1):
    place(STOCK + "/MountingHole.pretty", "MountingHole_3.2mm_M3", f"H{i}", "NPTH 3.2mm", x, y).Reference().SetVisible(False)
ESD = {"1": "SDA", "2": "SCL", "4": "3V3", "3": "GND", "8": "GND"}   # SLESD3324P: I/O 1,2,4,5; GND 3,8
X0 = W - 6.5                                                          # same offset from J2 as the carrier's U2
u1 = place(STOCK + "/Package_DFN_QFN.pretty", "Diodes_UDFN-10_1x2.5mm_P0.5mm", "U1", "SLESD3324P",
           X0, 13.5, rot=90, bottom=True, padnets=ESD)
u1.Reference().SetPosition(P(X0, 9.9 - 2.0)); u1.Reference().SetTextAngleDegrees(0)
for pad in u1.Pads():                               # solid GND fill: no room for 2 thermal spokes at 0.5 mm pitch
    if pad.GetNetname() == "GND": pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
place(STOCK + "/Capacitor_SMD.pretty", "C_0402_1005Metric", "C1", "0.1uF", 10.5, 13.5,
      bottom=True, padnets={"1": "3V3", "2": "GND"})

for layer in (F, B):                                                  # GND pour both sides
    z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(nets["GND"])
    z.SetLocalClearance(mm(0.3)); z.SetMinThickness(mm(0.25)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    ol = z.Outline(); ol.NewOutline()
    for x, y in [(0, 0), (W, 0), (W, H), (0, H)]: ol.Append(mm(x), mm(y))
    b.Add(z)

# ---------------- Routing ----------------
def track(pts, layer, n, w=0.3):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(P(x0, y0)); t.SetEnd(P(x1, y1))
        t.SetLayer(layer); t.SetWidth(mm(w)); t.SetNet(nets[n]); b.Add(t)
def via(x, y, n):
    v = pcbnew.PCB_VIA(b); v.SetPosition(P(x, y)); v.SetWidth(mm(0.6)); v.SetDrill(mm(0.3)); v.SetNet(nets[n]); b.Add(v)

# Qwiic pads -> short bottom stubs -> vias -> top-layer fan-out to the J2 rows
qp = {p.GetNumber(): (ToMM(p.GetPosition().x), ToMM(p.GetPosition().y)) for p in j1.Pads() if p.GetNumber() != "MP"}
VX = max(x for x, _ in qp.values()) + 1.3
for num, (x, y) in qp.items():
    n = QW[num]
    track([(x, y), (VX, y)], B, n, 0.25); via(VX, y, n)
    if n != "GND":
        track([(VX, y), (VX + 1.2, y), (VX + 1.2 + abs(Y[n] - y), Y[n]), (W - 2.5, Y[n])], F, n)

# ESD fan-out: copied from the carrier's U1/U2 (same footprint, same rows)
track([(X0 + 1.0, 13.887), (X0 + 1.4, 13.887), (X0 + 1.4, Y["SDA"])], B, "SDA", 0.2); via(X0 + 1.4, Y["SDA"], "SDA")
track([(X0 + 0.5, 13.887), (X0 + 0.5, 14.6), (X0 + 2.1, 14.6), (X0 + 2.1, Y["SCL"])], B, "SCL", 0.2); via(X0 + 2.1, Y["SCL"], "SCL")
track([(X0 - 0.5, 13.887), (X0 - 0.5, Y["3V3"])], B, "3V3", 0.2); via(X0 - 0.5, Y["3V3"], "3V3")
track([(X0, 13.85), (X0, 11.0)], B, "GND", 0.2); via(X0, 11.0, "GND")
# C1: 3V3 up to its row, GND to a via
track([(10.98, 13.5), (10.98, Y["3V3"])], B, "3V3", 0.2); via(10.98, Y["3V3"], "3V3")
track([(10.02, 13.5), (10.02, 16.2)], B, "GND", 0.2); via(10.02, 16.2, "GND")
for x, y in [(3, 3), (3, 24), (8, 2.5), (8, 24.5), (15, 3), (15, 24), (19.5, 3), (19.5, 24),
             (13, 11), (13, 16.5), (16, 19.5), (8, 19.5)]:
    via(x, y, "GND")

pcbnew.ZONE_FILLER(b).Fill(b.Zones())
out = os.path.join(HERE, "qwiic-adapter.kicad_pcb")
b.Save(out)

# ---------------- Self-check ----------------
print(f"{'Ref':4} {'Side':6} {'x':>6} {'y':>6} {'rot':>4}")
for fp in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
    p = fp.GetPosition()
    print(f"{fp.GetReference():4} {'bottom' if fp.IsFlipped() else 'top':6} {ToMM(p.x):6.2f} {ToMM(p.y):6.2f} {fp.GetOrientationDegrees():4.0f}")
fps = {f.GetReference(): f for f in b.GetFootprints()}
j2 = sorted((ToMM(p.GetPosition().y), p.GetNetname()) for p in fps["J2"].Pads())
assert j2 == [(Y[n], n) for n in ("SCL", "SDA", "3V3", "GND")], j2
qw = [n for _, n in sorted((ToMM(p.GetPosition().y), p.GetNetname()) for p in fps["J1"].Pads() if p.GetNumber() != "MP")]
assert qw == ["SCL", "SDA", "3V3", "GND"], qw                        # top to bottom, same as J2: no crossings
assert abs(ToMM(min(bb.GetLeft() for bb in [g.GetBoundingBox() for g in fps["J1"].GraphicalItems()
            if g.GetLayer() == pcbnew.B_Fab and g.GetClass() == "PCB_SHAPE"])) - INSET) < 1e-3, "Qwiic body not at INSET"
print("CHECK J2 rows/nets = carrier J2 (SCL,SDA,3V3,GND @ 9.75..17.25): PASS")
print("CHECK Qwiic order top->bottom matches J2, body 0.7 mm from left edge: PASS")
print("saved", out)
