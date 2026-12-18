# Routes modulino-carrier.kicad_pcb in place (run after build_modulino_carrier.py), fills GND pours.
# Run with KiCad's Python.
import os, pcbnew
from pcbnew import VECTOR2I, FromMM as mm

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "modulino-carrier.kicad_pcb")
b = pcbnew.LoadBoard(PCB)
net = lambda n: b.FindNet(n)
F, B = pcbnew.F_Cu, pcbnew.B_Cu
BUS, FINE = 0.3, 0.2  # track widths, mm

def track(pts, layer, n, w=BUS):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(VECTOR2I(mm(x0), mm(y0))); t.SetEnd(VECTOR2I(mm(x1), mm(y1)))
        t.SetLayer(layer); t.SetWidth(mm(w)); t.SetNet(net(n)); b.Add(t)

def via(x, y, n):
    v = pcbnew.PCB_VIA(b); v.SetPosition(VECTOR2I(mm(x), mm(y)))
    v.SetWidth(mm(0.6)); v.SetDrill(mm(0.3)); v.SetNet(net(n)); b.Add(v)

# Bus: straight top-layer lines J1 -> J2 at the shared pad heights (GND pad row 17.25 is on the pours)
Y = {"SCL": 9.75, "SDA": 12.25, "3V3": 14.75}
for n, y in Y.items():
    track([(2.5, y), (54.5, y)], F, n)

# P1 header row (y=2.05): SCL drops on top (first line it meets); SDA/3V3 drop on bottom to vias on their lines
track([(32.31, 2.05), (32.31, Y["SCL"])], F, "SCL")
track([(29.77, 2.05), (29.77, Y["SDA"])], B, "SDA"); via(29.77, Y["SDA"], "SDA")
track([(27.23, 2.05), (27.23, Y["3V3"])], B, "3V3"); via(27.23, Y["3V3"], "3V3")

# ESD arrays (bottom). U2 is U1 shifted +44 mm. Bottom-row pads: 1 SDA, 2 SCL, 3 GND, 4 3V3; pad 8 GND on top row.
# SDA and SCL exit right (SCL loops under SDA), 3V3 drops straight down, GND goes up between the NC pads.
for x0 in (6.5, 50.5):
    track([(x0 + 1.0, 13.887), (x0 + 1.4, 13.887), (x0 + 1.4, Y["SDA"])], B, "SDA", FINE); via(x0 + 1.4, Y["SDA"], "SDA")
    track([(x0 + 0.5, 13.887), (x0 + 0.5, 14.6), (x0 + 2.1, 14.6), (x0 + 2.1, Y["SCL"])], B, "SCL", FINE); via(x0 + 2.1, Y["SCL"], "SCL")
    track([(x0 - 0.5, 13.887), (x0 - 0.5, Y["3V3"])], B, "3V3", FINE); via(x0 - 0.5, Y["3V3"], "3V3")
    track([(x0, 13.85), (x0, 13.088), (x0, 11.0)], B, "GND", FINE); via(x0, 11.0, "GND")

# C1 (bottom): 3V3 down to the 3V3 line, GND down to a via
track([(28.98, 13.5), (28.98, Y["3V3"])], B, "3V3", FINE); via(28.98, Y["3V3"], "3V3")
track([(28.02, 13.5), (28.02, 16.0)], B, "GND", FINE); via(28.02, 16.0, "GND")

# Test points (bottom, y=24). TP1 GND is on the pour.
track([(24.5, 24), (24.5, Y["3V3"])], B, "3V3"); via(24.5, Y["3V3"], "3V3")
track([(32.5, 24), (32.5, Y["SDA"])], B, "SDA"); via(32.5, Y["SDA"], "SDA")
track([(36.5, 24), (36.5, Y["SCL"])], B, "SCL"); via(36.5, Y["SCL"], "SCL")

# GND stitching: ties the top-layer bands (split by the bus lines) to the bottom pour
for x, y in [(4.5, 6), (52.5, 6), (21, 3), (36, 3), (17, 8), (22, 8), (26, 8), (31, 6), (35, 8), (40, 8),
             (11, 11), (17, 11), (22, 11), (26, 11), (31, 11), (35, 11), (40, 11), (46, 11),
             (11, 13.5), (17, 13.5), (22, 13.5), (26, 13.5), (31, 13.5), (35, 13.5), (40, 13.5), (46, 13.5),
             (11, 16.5), (17, 16.5), (22, 16.5), (30, 16.5), (34.5, 16.5), (40, 16.5), (46, 16.5),
             (4.5, 20), (17, 20), (22, 20), (28, 20), (30, 20), (34.5, 20), (40, 20), (52.5, 20), (28, 25)]:
    via(x, y, "GND")

pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(PCB)
print("routed + filled", PCB)
