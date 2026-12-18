# Ordering at JLCPCB

Two PCB items and one 3D-printing item, all in the same cart.

## PCB settings (both boards)

| Option | Carrier | Qwiic adapter |
|---|---|---|
| Gerber file | `production/carrier/modulino-carrier-gerbers.zip` | `production/qwiic-adapter/qwiic-adapter-gerbers.zip` |
| Size | 57 × 27 mm | 22 × 27 mm |
| Layers | 2 | 2 |
| Thickness | 1.6 mm (must match: magnets sit at the same height) | 1.6 mm |
| Colour / silkscreen | Green / white | Green / white |
| Surface finish | ENIG (fine-pitch ESD chips) | ENIG |
| Outer copper | 1 oz | 1 oz |
| Via covering | Tented | Tented |
| Min via hole / diameter | 0.3 mm / (0.4/0.45 mm) | 0.3 mm / (0.4/0.45 mm) |
| Outline tolerance | ±0.2 mm | ±0.2 mm |
| Order number | Remove | Remove |
| Gold fingers, castellated, edge plating, 4-wire Kelvin | No | No |

## Assembly (both boards)

| Option | Value |
|---|---|
| PCBA type | Economic |
| Assembly side | **Bottom Side** (all SMD parts are on the bottom) |
| Tooling holes | Added by JLCPCB |
| Confirm parts placement | Yes |
| BOM / CPL | `bom.csv` / `cpl.csv` in each `production/<board>/` folder |

Parts to pick in the BOM step:

| Part | Search | Note |
|---|---|---|
| C1 (both boards) | `100nF 0402 X7R` | Pick a Basic part |
| U1/U2 carrier, U1 adapter | `SLESD3324P` | Likely Extended (~$3 per order) |
| J1 adapter (Qwiic) | `SM04B-SRSS-TB(LF)(SN)` | Genuine JST; likely Extended |

In the placement preview check: pin-1 dot of each SLESD3324P, and the Qwiic opening facing the adapter's left edge.

Hand-soldered, not in the BOM: magnetic connectors (Adafruit 5358, 2 per carrier, 1 female per adapter) and the 1x4 2.54 mm header on the carrier.

## 3D printing (JLC3DP tab)

| Option | Value |
|---|---|
| Files | `production/enclosure/*.step` (base + lid for each board; STEP, not STL) |
| Material | MJF nylon PA12 (flexes, so the snap-fit doesn't crack; resin is brittle) |
| Quantity | One base + one lid per board you build |

Order the enclosures after checking the real magnetic connectors against `FACE_Y` / `FACE_Z` in `enclosure/enclosure.py`.
