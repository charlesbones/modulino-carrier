# Modulino magnetic chain

Arduino Modulino nodes on carriers that join edge to edge with 4-pin magnetic connectors (shared I²C + 3V3). A Qwiic adapter connects the chain to any Qwiic host.

```
[Qwiic host] -- cable -- [adapter >F] [M< carrier >F] [M< carrier >F] ...
                                       (Modulino on top)
```

## Folder map

| Folder | Contents |
|---|---|
| `carrier/` | KiCad project for the 57 × 27 mm carrier, its footprint library and build scripts |
| `qwiic-adapter/` | KiCad project for the 22 × 27 mm Qwiic adapter and its build script |
| `enclosure/` | `enclosure.py` (FreeCAD) and the generated STEP/STL for both enclosures |
| `production/` | Files to upload to JLCPCB: Gerber zips, BOM, CPL, enclosure STEP files |
| `reference/` | Modulino datasheet/schematics, magnetic connector drawings, ESD datasheet, original design spec |
| `ORDERING.md` | JLCPCB settings for both PCBs, assembly and 3D printing |

## Boards

### Carrier (`carrier/modulino-carrier.kicad_pcb`)
- 57 × 27 mm, 2 layers, 1.6 mm, 1 mm corner radius, GND pour both sides.
- **J1** male magnetic (left edge), **J2** female (right edge), Adafruit 5358 / MG04254, 2.50 mm pitch.
  Rows top to bottom: **SCL 9.75, SDA 12.25, 3V3 14.75, GND 17.25** (identical on both, and on the adapter).
  GND sits at the female's N end and the male's S end, so the magnets attract in the right orientation.
- **P1** 1x4 2.54 mm header at y 2.05 into the Modulino's GND/3V3/SDA/SCL holes (x 24.69..32.31).
- **U1/U2** SLESD3324P ESD arrays (bottom), one per magnetic connector. Pins: 1 SDA, 2 SCL, 4 3V3, 3+8 GND.
- **C1** 0.1 µF on 3V3 (bottom). **TP1–TP4** bare test pads GND/3V3/SDA/SCL (bottom, y 24).
- **H1–H4** NPTH 3.2 mm at (12.5, 5.5), (44.5, 5.5), (12.5, 21.5), (44.5, 21.5), aligned with the Modulino's holes.

### Qwiic adapter (`qwiic-adapter/qwiic-adapter.kicad_pcb`)
- 22 × 27 mm, 2 layers, 1.6 mm.
- **J1** Qwiic socket SM04B-SRSS-TB (bottom, opening on the left edge). **J2** female magnetic (right edge), same rows as the carrier.
- **U1** SLESD3324P, **C1** 0.1 µF, **H1/H2** NPTH 3.2 mm. All SMD parts on the bottom.
- No I²C pull-ups: the Qwiic host or the Modulinos provide them.

### Enclosures (`enclosure/enclosure.py`)
- Base + snap-on lid for each board; magnet ends flush with the connector faces so closed units still mate.
- Carrier lid: open window over the whole Modulino (fits any node) and an open long side for screw terminals.
- Adapter: closed lid, opening for the Qwiic plug on the left end.
- Same z stack for both, so magnet faces line up on a table. Print/order in MJF nylon (PA12) for the snap-fit.

## Status

| Item | Status |
|---|---|
| Carrier: placement checks, DRC | PASS, 0 violations, 0 unconnected |
| Adapter: placement checks, DRC | PASS, 0 violations, 0 unconnected |
| Enclosures: collision self-check | PASS |
| Modulino header position (y 2.05) | Checked on a real Modulino |
| Magnet N/S orientation | **Open**: check with real connectors (GND ends must attract) |
| Magnet cut-outs in the enclosures | **Open**: vendor-drawing sizes; measure real connectors (`FACE_Y`, `FACE_Z` in `enclosure.py`) |
| Qwiic plug opening (8 × 3.6 mm) | **Open**: measure a real cable plug |

## Rebuilding

KiCad Python: `/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3`

1. Carrier: `build_modulino_carrier.py` (placement), then `route_modulino_carrier.py` (routing + pour fill), then `check_placement.py` (report + checks).
2. Adapter: `build_qwiic_adapter.py` (places, routes, fills and checks in one run).
3. DRC: `kicad-cli pcb drc --severity-all <board>.kicad_pcb`
4. Enclosures: `/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd enclosure/enclosure.py`
5. Production files: re-export Gerbers/drill/positions with `kicad-cli pcb export gerbers|drill|pos` (settings in `ORDERING.md`).

The build scripts regenerate the boards from scratch: edits made by hand in KiCad are lost on the next run.

## References
- Modulino Motors (ABX00114) datasheet, schematics, user manual: `reference/modulino/`
- Magnetic connector drawings: `reference/magnetic-connector/`. Datasheet: https://cdn-shop.adafruit.com/product-files/5358/C17000-001_datasheet_MG04254F-RA-1S1N.pdf
- SLESD3324P (Slkor) datasheet: `reference/esd/`
- Original design spec and per-node survey: `reference/design-spec-original.md`
