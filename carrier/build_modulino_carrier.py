# Generates modulino-carrier.kicad_pcb (placement only, no routing).
# Run with KiCad's Python: /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
import os, pcbnew
from pcbnew import VECTOR2I, FromMM as mm

HERE = os.path.dirname(os.path.abspath(__file__))
STOCK = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"
LOCAL = os.path.join(HERE, "modulino-carrier.pretty")
W, H, R = 57.0, 27.0, 1.0

b = pcbnew.BOARD()
b.SetCopperLayerCount(2)
nets = {}
for n in ["GND", "3V3", "SDA", "SCL"]:
    nets[n] = pcbnew.NETINFO_ITEM(b, n)
    b.Add(nets[n])

def P(x, y): return VECTOR2I(mm(x), mm(y))

# Outline: 57 x 27, 1 mm corner radius, origin top-left
def seg(a, c):
    s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_SEGMENT); s.SetStart(P(*a)); s.SetEnd(P(*c))
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); b.Add(s)
def arc(a, m, c):
    s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_ARC); s.SetArcGeometry(P(*a), P(*m), P(*c))
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); b.Add(s)
k = R * (1 - 0.70710678)
seg((R, 0), (W - R, 0)); arc((W - R, 0), (W - k, k), (W, R))
seg((W, R), (W, H - R)); arc((W, H - R), (W - k, H - k), (W - R, H))
seg((W - R, H), (R, H)); arc((R, H), (k, H - k), (0, H - R))
seg((0, H - R), (0, R)); arc((0, R), (k, k), (R, 0))

def place(lib, name, ref, value, x, y, rot=0, bottom=False, padnets=None):
    fp = pcbnew.FootprintLoad(lib, name)
    assert fp, name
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

# Top to bottom. GND sits at the female's N end / male's S end, which is the bottom on both edges
# (vendor drawings), so the order is reversed from the original brief.
CONN = {"1": "SCL", "2": "SDA", "3": "3V3", "4": "GND"}
place(LOCAL, "Adafruit_5358_Male", "J1", "Adafruit 5358 (male)", 2.5, 9.75, padnets=CONN)
place(LOCAL, "Adafruit_5358_Female", "J2", "Adafruit 5358 (female)", 54.5, 9.75, padnets=CONN)

for i, (x, y) in enumerate([(12.5, 5.5), (44.5, 5.5), (12.5, 21.5), (44.5, 21.5)], 1):
    place(STOCK + "/MountingHole.pretty", "MountingHole_3.2mm_M3", f"H{i}", "NPTH 3.2mm", x, y)

# Modulino back-side I2C pads: Modulino centred on the holes (left edge x=8, top edge y=0.82),
# GND hole 16.69 mm from its left edge (ABX00114 p.9: 11.61 + 2x2.54); row 1.23 mm in from its top edge
# (scaled from p.9, not dimensioned; user checked it on a real Modulino 2026-12-15). Stock 1x4 header, rotated so pins run along +x.
HDR = {"1": "GND", "2": "3V3", "3": "SDA", "4": "SCL"}
place(STOCK + "/Connector_PinHeader_2.54mm.pretty", "PinHeader_1x04_P2.54mm_Vertical", "P1", "Modulino I2C header 1x4",
      24.69, 2.05, rot=90, padnets=HDR)

ESD = {"1": "SDA", "2": "SCL", "4": "3V3", "3": "GND", "8": "GND"}
DFN = STOCK + "/Package_DFN_QFN.pretty"
u1 = place(DFN, "Diodes_UDFN-10_1x2.5mm_P0.5mm", "U1", "ESD3324P", 6.5, 13.5, rot=90, bottom=True, padnets=ESD)
u1.Reference().SetPosition(P(6.5, 9.9)); u1.Reference().SetTextAngleDegrees(0)  # clear of pin-1 mark
u2 = place(DFN, "Diodes_UDFN-10_1x2.5mm_P0.5mm", "U2", "ESD3324P", 50.5, 13.5, rot=90, bottom=True, padnets=ESD)
u2.Reference().SetPosition(P(50.5, 9.9)); u2.Reference().SetTextAngleDegrees(0)  # clear of pin-1 mark

place(STOCK + "/Capacitor_SMD.pretty", "C_0402_1005Metric", "C1", "0.1uF", 28.5, 13.5,
      bottom=True, padnets={"1": "3V3", "2": "GND"})
for i, (n, x) in enumerate([("GND", 20.5), ("3V3", 24.5), ("SDA", 32.5), ("SCL", 36.5)], 1):
    place(STOCK + "/TestPoint.pretty", "TestPoint_Pad_1.0x1.0mm", f"TP{i}", n, x, 24,
          bottom=True, padnets={"1": n})

# GND pour on both layers (filled at routing time)
for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
    z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(nets["GND"])
    z.SetLocalClearance(mm(0.3)); z.SetMinThickness(mm(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    ol = z.Outline(); ol.NewOutline()
    for x, y in [(0, 0), (W, 0), (W, H), (0, H)]: ol.Append(mm(x), mm(y))
    b.Add(z)

out = os.path.join(HERE, "modulino-carrier.kicad_pcb")
b.Save(out)
print("saved", out)
