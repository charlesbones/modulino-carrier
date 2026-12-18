# Snap-fit enclosures for the magnetic chain: modulino-carrier (+ any Modulino node) and the Qwiic adapter.
# Run: /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd enclosure.py
# Coordinates match each KiCad board: x right, y down (board top-left = 0,0), z up from the base floor.
# Both use the same z stack, so magnet faces line up when units sit side by side.
import os
import Part
from FreeCAD import Vector as V

OUT = os.path.dirname(os.path.abspath(__file__))
C = 0.2                                   # FDM clearance, 0.4 mm nozzle

# --- Shared board stack (mm) ---
BH, BT = 27.0, 1.6                        # board height (y), thickness
FLOOR, UNDER = 1.6, 3.0                   # floor; room under the board for THT pin tails (connector 1.8) and bottom SMDs
Z_CB = FLOOR + UNDER                      # board bottom
Z_CT = Z_CB + BT                          # board top (also the base/lid split line)

# --- Magnetic connector (MG04254, vendor drawing; recheck when parts arrive) ---
FACE_OUT = 3.0                            # face sits 3.0 mm past the board edge -> chain ends end here
FACE_Y = (3.0, 24.0)                      # 21 mm face, centred on the pad column (y 13.5)
FACE_Z = (Z_CT - 1.0, Z_CT + 6.0)         # 7 mm face, contact centreline 2.5 mm above the board

# --- Enclosure ---
WALL = 2.6                                # long (y) walls: 1.0 base inner wall + C + 1.4 lid skirt (0.85 left at the groove: >=0.8 for SLA/MJF)
END_WALL = 2.0                            # plain end wall (no magnet on that side)
Y0, Y1 = -C - WALL, BH + C + WALL
TOP = FACE_Z[1] + C + 1.6                 # top plate clears the connector body
PLATE = 1.6
SKIRT_Z = Z_CT - 3.0                      # lid skirt overlaps the base this far down
PIN_R = (3.2 - 2 * 0.15) / 2              # locating pin in a 3.2 mm hole

def box(x0, y0, z0, x1, y1, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))

def cyl(x, y, r, z0, z1):
    return Part.makeCylinder(r, z1 - z0, V(x, y, z0))

def prism_x(pts_yz, x0, x1):
    """Extrude a closed (y, z) profile along x."""
    w = Part.makePolygon([V(x0, y, z) for y, z in pts_yz] + [V(x0, *pts_yz[0])])
    return Part.Face(w).extrude(V(x1 - x0, 0, 0))

def mirror_y(s):
    return s.mirror(V(0, BH / 2, 0), V(0, 1, 0))

def build(name, BW, holes, male_left, pin_top, rib_x, base_cuts=(), lid_cuts=(), keepouts=()):
    """Base + lid for a BW x 27 board with a female magnet on the right edge (and a male on the left if male_left)."""
    X0 = -FACE_OUT if male_left else -C - END_WALL
    X1 = BW + FACE_OUT                                   # flush with the female face so enclosed units mate

    def end_slots(z0, z1):                               # connector slots, open toward the split line
        s = [box(BW + C - 0.01, FACE_Y[0] - C, z0, X1 + 1, FACE_Y[1] + C, z1)]
        if male_left:
            s.append(box(X0 - 1, FACE_Y[0] - C, z0, -C + 0.01, FACE_Y[1] + C, z1))
        return s

    # ---------------- Base ----------------
    base = box(X0, Y0, 0, X1, Y1, Z_CT)
    base = base.cut(box(-C, -C, FLOOR, BW + C, BH + C, Z_CT + 1))              # pocket for the board
    cut = box(X0 - 1, Y0 - 1, SKIRT_Z, X1 + 1, -C - 1.0, Z_CT + 1)             # outer half of long walls -> lid skirt
    base = base.cut(cut).cut(mirror_y(cut))
    for s in end_slots(FACE_Z[0] - C, Z_CT + 1):
        base = base.cut(s)
    yo = -C - 1.0                                                              # outer face of inner wall
    bead = prism_x([(yo, SKIRT_Z + 1.2), (yo - 0.5, SKIRT_Z + 1.4), (yo - 0.5, SKIRT_Z + 1.8),
                    (yo, SKIRT_Z + 2.4)], X0 + 8, X1 - 8)                      # 0.5 mm snap bead, ramped top
    base = base.fuse(bead).fuse(mirror_y(bead))
    for x, y in holes:                                                         # posts + locating pins
        base = base.fuse(cyl(x, y, 3.0, FLOOR - 0.01, Z_CB))
        base = base.fuse(cyl(x, y, PIN_R, Z_CB - 0.01, pin_top))
    for c in base_cuts:
        base = base.cut(c)
    base = base.removeSplitter()

    # ---------------- Lid ----------------
    lid = box(X0, Y0, Z_CT, X1, Y1, TOP)
    lid = lid.cut(box(-C, -C, Z_CT - 1, BW + C, BH + C, TOP - PLATE))         # hollow
    for s in end_slots(Z_CT - 1, FACE_Z[1] + C):
        lid = lid.cut(s)
    skirt = box(X0, Y0, SKIRT_Z, X1, -C - 1.0 - C, Z_CT + 0.01)
    skirt = skirt.cut(box(X0 - 1, yo - C - 0.55, SKIRT_Z + 1.0, X1 + 1, yo - C + 0.01, SKIRT_Z + 2.6))  # bead groove
    lid = lid.fuse(skirt).fuse(mirror_y(skirt))
    for x in rib_x:                                                            # ribs clamp the board's free top
        lid = lid.fuse(box(x, FACE_Y[0], Z_CT, x + 2.0, FACE_Y[1], TOP - PLATE + 0.01))
    for c in lid_cuts:
        lid = lid.cut(c)
    lid = lid.removeSplitter()

    # ---------------- Self-check ----------------
    board = box(0, 0, Z_CB, BW, BH, Z_CT)
    for x, y in holes:
        board = board.cut(cyl(x, y, 1.6, Z_CB - 1, Z_CT + 1))
    conn = [box(BW - 1.0, FACE_Y[0], FACE_Z[0], X1, FACE_Y[1], FACE_Z[1])]   # female body + rear block
    if male_left:
        conn.append(box(X0, FACE_Y[0], FACE_Z[0], 1.0, FACE_Y[1], FACE_Z[1]))
    for part, pname in ((base, "base"), (lid, "lid")):
        assert part.isValid() and len(part.Solids) == 1, f"{name} {pname}"
        for other in [board] + conn + list(keepouts):
            v = part.common(other).Volume
            assert v < 1e-3, f"{name} {pname} hits a board part: {v:.3f} mm3"
    assert base.common(lid).Volume < 1e-3, f"{name}: lid overlaps base when closed"
    assert abs(lid.BoundBox.XMax - X1) < 1e-6 and abs(base.BoundBox.XMax - X1) < 1e-6, f"{name}: female end not flush"

    for part, pname in ((base, "base"), (lid, "lid")):
        part.exportStl(os.path.join(OUT, f"{name}-{pname}.stl"))
        part.exportStep(os.path.join(OUT, f"{name}-{pname}.step"))
    print(f"OK {name}: outer {X1 - X0:.1f} x {Y1 - Y0:.1f} x {TOP:.1f} mm; "
          f"base {base.Volume / 1000:.1f} cm3, lid {lid.Volume / 1000:.1f} cm3")

# ---------------- modulino-carrier + Modulino ----------------
HDR = 2.5                                 # 2.54 header plastic = Modulino standoff height
Z_MT = Z_CT + HDR + 1.6                   # Modulino top
mx, my, mw, mh = 8.0, 0.82, 41.0, 25.36   # Modulino on the carrier
CH = [(12.5, 5.5), (44.5, 5.5), (12.5, 21.5), (44.5, 21.5)]
modulino = box(mx, my, Z_CT + HDR, mx + mw, my + mh, Z_MT)
for x, y in CH:
    modulino = modulino.cut(cyl(x, y, 1.6, Z_CT, Z_MT + 1))
build("enclosure", 57.0, CH, male_left=True, pin_top=Z_MT - 0.2, rib_x=(4.5, 50.5),
      base_cuts=[box(19.0, 22.5, -1, 38.0, 25.5, FLOOR + 1)],                  # probe window under TP1-TP4
      lid_cuts=[box(mx - 2 * C, my - 2 * C, Z_CT, mx + mw + 2 * C, my + mh + 2 * C, TOP + 1),   # Modulino window
                # open +y side above the Modulino underside for side-facing screw terminals (Motors, Latch Relay)
                box(mx - 2 * C, BH / 2, Z_CT + HDR, mx + mw + 2 * C, Y1 + 1, TOP + 1)],
      keepouts=[modulino])

# ---------------- Qwiic adapter ----------------
# Qwiic socket (JST SH horizontal, 2.95 mm tall) hangs under the board, opening 0.7 mm in from the left edge.
QY, QH = 13.5, 2.95
qwiic = box(0.7, QY - 3.0, Z_CB - QH, 4.95, QY + 3.0, Z_CB)
plug = box(-C - END_WALL - 1, QY - 3.0, Z_CB - QH, 0.7, QY + 3.0, Z_CB)        # cable plug path through the end wall
build("qwiic-adapter-enclosure", 22.0, [(11.0, 4.0), (11.0, 23.0)], male_left=False,
      pin_top=Z_CT + 1.0, rib_x=(4.5, 14.5),
      base_cuts=[box(-C - END_WALL - 1, QY - 4.0, FLOOR - 0.6, -C + 0.01, QY + 4.0, Z_CB + 0.01),  # plug opening
                 box(-C, QY - 4.0, FLOOR - 0.6, 6.0, QY + 4.0, FLOOR + 0.01)],                     # floor relief under the socket
      keepouts=[qwiic, plug])
