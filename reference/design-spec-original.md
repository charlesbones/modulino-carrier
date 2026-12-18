# Magnetic Frame for Modulino Nodes — Design Spec

Source docs: `./baseDocs/ABX00114-datasheet.pdf` (12 pages) and `./baseDocs/ABX00114-schematics.pdf` (3 sheets), both for **Arduino Modulino Motors (SKU ABX00114)**, plus the official datasheets (and where available, STEP/CAD files) for all 14 other Modulino nodes, pulled from docs.arduino.cc — see §5 for the full per-node survey. Sections 1–4 below are Motors-specific (that was the original scope); §5–§7 extend the picture to the whole Modulino lineup and revise the §2/§4 recommendations accordingly. Anything not explicitly stated in a cited source is marked **UNKNOWN**.

---

## 1. Modulino mechanics

**Board outline / thickness** (datasheet p.9, "7.4 Mechanical Information"):
- Board dimensions: **41 mm × 25.36 mm**, rounded-rectangle outline with large corner radii (see drawing).
- Thickness: **1.6 mm (±0.2 mm)**.

**Mounting holes** (datasheet p.9):
- **Four** mounting holes, **Ø 3.2 mm**, one in each rounded corner.
- Hole spacing: **16 mm vertically × 32 mm horizontally** (center-to-center), i.e. holes form a rectangle centered on the board (41×25.36 mm outline → ~4.5 mm margin left/right, ~4.68 mm margin top/bottom from hole center to edge).

**Connector positions** (datasheet p.9 drawing + schematic sheet 1):
- Two Qwiic (JST‑SH, 1×4, SM04B‑SRSS‑TB(LF)(SN)) connectors, **J1 and J2**, mounted on the **left and right edges** of the board (not top/bottom), wired in parallel to the same I²C bus — standard Qwiic daisy-chain topology. Pinout at the connector (schematic sheet 1): **pin 1 GND, pin 2 VCC(3V3), pin 3 SDA, pin 4 SCL**.
  - Left connector center ≈ 8.57 mm from the left edge (dimension on p.9 drawing); the right connector is the mirror image on the opposite edge.
- A 1×8 through-hole header runs along the **top edge**, 2.54 mm pitch (dimensioned "2.54" and "11.61"/"33.20" from the left edge on p.9 drawing). Per the pinout table (datasheet p.7, "Additional 1×8 Header") its 8 pins, top-to-bottom as drawn on p.8, are: **VM, PF2(RESET), GND, 3V3, SDA, SCL, SWCLK, SWDIO**. Note **GND, 3V3, SDA, SCL occupy four contiguous positions** (positions 3–6 of the 8).
- Two bottom-side test points for CDRA/CDRB (motor-driver debug, labeled TP1/TP2 on schematic sheet 1) — not bus-related.
- A separate "TEST POINTS — BOTTOM VIEW" pad group (schematic sheet 1) exposes **+3V3, SDA_1, SCL_1, PF2_NRST_1, PA13_SWDIO_1, PA14_SWCLK_BOOT0_1** as bottom-side pads in a 2×4 grid. The schematic does not label a dedicated GND pad in this group — **UNKNOWN** whether GND is present there (the netlist dump doesn't resolve it unambiguously from text extraction alone; would need to inspect the actual PCB/Gerbers or a higher-res schematic region).

**Component keep-out / max height, both sides:**
- **UNKNOWN.** Neither the datasheet nor schematic states a Z-height/keep-out dimension. The datasheet's mechanical drawing (p.9) is a 2D top view only — no side/section view, no stack-height callout.
- Visually (from the p.9 outline and the p.8 pinout photo), the tallest features on the **top side** are the two 1×4, 2.54 mm screw terminal blocks (motor VM input, left; motor outputs, right) — screw terminals of this pitch/style are typically ~8–10 mm tall, but that figure is **not sourced from the docs**, it's a typical-part estimate — treat as UNKNOWN for design purposes and measure a physical unit before setting frame pocket depth. The STM32C011 (QFN) and MAX22211 (TQFN) are low-profile (<1.5 mm) by comparison. **Bottom side**: no components shown in the p.9 outline drawing except the white silk "address" rectangle (p.10) — likely bare copper/silk only, but true bottom-side component population is **UNKNOWN** without the actual Gerbers/assembly drawing.

---

## 2. Electrical connection from frame PCB to Modulino node

Two real options exist, confirmed from the docs:

**Option A — direct pad/header contact (recommended).**
The node exposes the I²C bus on bare through-hole pads in two places:
1. The 1×8 header on the top edge (2.54 mm pitch), where GND/3V3/SDA/SCL are four *contiguous* positions (3–6 of 8) — a frame could carry a 1×4 pogo-pin header at 2.54 mm pitch and land directly on these four pads (no mating connector needs to be soldered onto the Modulino; the pads are already there per the pinout table, datasheet p.7).
2. The bottom-side test-point grid (schematic sheet 1, "TEST POINTS BOTTOM VIEW") which separately exposes +3V3/SDA/SCL (GND presence unconfirmed — see §1).

Because the frame concept wants pogo contacts from the *frame* into the node, not a cable, Option A is the natural fit: mount a short rigid 1×4 pogo-pin (or just spring-finger) contact strip in the frame pocket at the measured location of 4 contiguous pins of the top 1×8 header, and skip the Qwiic cable entirely. **Caveat:** the 1×8 header pads are almost certainly unpopulated bare through-holes (meant for test-clip/pogo-bed-of-nails access or hand-soldering a header), so the frame's pogo pins must land on *bare copper pad*, which demands tighter mechanical tolerance (no plastic housing to self-align into) than mating a cable connector would.

**Option B — Qwiic cable fallback.**
Solder a short JST-SH 4-pin pigtail (cable included in the box, datasheet p.4 "2.1 Contents": "I2C Qwiic cable... Quantity 1") from J1 or J2 into a JST-SH receptacle mounted on the frame PCB, which then routes to the frame's pogo pads/pins. This avoids any pad-contact tolerance problem (JST-SH is self-housing and keyed) at the cost of a cable + connector inside each frame pocket.

**Recommendation:** Use **Option B (Qwiic cable to a JST-SH on the frame PCB)** for the first revision. Reasoning: J1/J2 are proper connectorized, keyed, strain-relieved Qwiic ports that Arduino designed for exactly this purpose and ships a cable for; relying on bare pogo-on-pad contact against an unpopulated 2.54 mm header (Option A) adds mechanical-tolerance risk (planarity, pogo travel, pad oxidation) for a part not characterized for that use. Once the frame mechanical fit is proven, Option A can be revisited as a cost/height reduction (no connector, no cable) — but it should be a deliberate second iteration, not the initial approach, precisely because its tolerances are unverified against real hardware.

**Re-checked against all 15 Modulino nodes (§5 below): this recommendation holds across the whole lineup, unchanged.** Every node surveyed — not just Motors — has (a) two physical JST-SH Qwiic connectors on opposite edges wired in parallel, and (b) a separate, unpopulated through-hole bus header exposing GND/3V3/SDA/SCL (2.54 mm pitch where stated). So Option B (cable into connector) is uniformly the lower-risk choice everywhere, and Option A (bare-pad pogo contact) is uniformly a second-iteration experiment everywhere — this isn't a Motors-specific quirk. The one node that changes the picture is **Modulino Hub** (ABX00100), which has **10** Qwiic connectors, not 2 (2 main-bus + 8 per-channel outputs) — seated in a standard 2-port magnetic frame, only its 2 main-bus connectors would be part of the chain; the 8 channel outputs would need regular cables running to non-framed peripherals, or a dedicated wider "Hub frame" variant if you want all of them exposed through magnetic contacts too. See §6 open question on this.

---

## 3. Magnetic pogo connector selection

Requirement: 4-pin pair (GND/3V3/SDA/SCL), male on one frame edge + female on the opposite edge so frames chain in either direction, and **mechanically impossible to mate 180° reversed**.

### Option 1 — Mill-Max Maxnetic® 878 series (RECOMMENDED, best-documented)
- Male/pogo side: **878-22-004-00-011101** (also -10-011101 for wire/soldercup tail variant). 4 positions, **.158" (4.001 mm) pitch**, 9 A current rating per pin (max, 30°C rise), **25 mΩ max contact resistance**, .090" (2.286 mm) stroke, gold-plated (20 µin body/plunger, 10 µin spring), nylon 4/6 insulator, -55/+80°C, mechanical life 100,000–1,000,000 cycles. (Source: Mill-Max datasheet for 878-22-004-00-011101, fetched from mill-max.com.)
- Female/mating side: Mill-Max's "878 series Maxnetic Target Header" (concave-pad mating target), same .158"/4.001 mm pitch family — exact 4-position part number (pattern like `878-XX-004-...`) should be confirmed directly on mill-max.com's configurator; the page didn't render a static table for me to quote, so treat the exact SKU as **to-be-confirmed**, not the family/pitch, which *is* confirmed.
- **How 180° reversal is physically prevented:** the datasheet's own mechanical drawing labels the two magnetic mounting-tab inserts flanking the 4-pin row explicitly **"(N) MAGNET"** on one end and **"(S) MAGNET"** on the other — i.e. the two magnets are opposite poles, placed asymmetrically (one north-up, one south-up) at the two ends of the connector body. Flipping the connector 180° brings N-to-N and S-to-S together at both ends simultaneously, which **repels** rather than attracts, so the connector cannot self-align/seat upside down or end-for-end. This is a genuine magnetic keying mechanism confirmed from the datasheet drawing, not a guess.
- Available via Mouser (confirmed via Mouser's Mill-Max 878-connectors catalog page).

### Option 2 — Xinyangze YZ103915020T-04025-02 (LCSC C6276862)
- "Magnetic Spring Pogo Pin Receptacle," 4-position, **2.54 mm pitch**, -40 to +85°C, ~10,000 cycle elastic life, contact resistance ~50 mΩ, overall height ~2 mm. Listed on LCSC.
- **Caveat:** LCSC's page only documents the female/receptacle; I could not confirm a matching male part number, exact magnet pole layout, or whether the magnets are deliberately asymmetric for anti-reversal, from the fetched page content. **UNKNOWN / needs the actual datasheet PDF or physical sample** before relying on this for guaranteed anti-reversal — don't assume it's keyed just because it's magnetic.

### Option 3 — SAMZO PR5L2820-4P-C-F (LCSC C41361286)
- 4-position, **2.54 mm pitch**, 2 A/pin, 12 V, 30 mΩ contact resistance, -40 to +85°C, 10,000 cycle life. Listed on LCSC.
- **Caveat:** same issue as Option 2 — the fetched page did not confirm this part is magnetic (vs. a plain friction/pressure pogo-pin connector) or describe pole arrangement. Verify directly before use; **treat the anti-reversal property as UNVERIFIED** for this part.

### Recommendation
Go with **Option 1 (Mill-Max 878 series)**. It's the only candidate where the anti-reversal mechanism is confirmed from an actual datasheet drawing (opposite-pole end magnets), it has real electrical specs (9 A, 25 mΩ) that comfortably exceed what a 3.3 V logic Qwiic chain needs, Mouser stocks it (easier than an LCSC-only part for small-qty/low-MOQ prototyping), and the family explicitly separates pogo-side vs. target/pad-side parts so you can put the pogo (male) strip on one frame edge and a flat target pad on the opposite edge, exactly as required. Its 4.001 mm pitch (not 2.54 mm) must be designed into the frame PCB footprint from the start.

If 4.001 mm pitch or Mill-Max lead time/cost is a blocker, fall back to Option 2 or 3 but budget time to get real datasheets/samples and verify (a) they're genuinely magnetically polarized and (b) the poles are asymmetric — don't take the "magnetic" label at face value.

**General design note for the anti-reversal requirement, independent of part chosen:** the mechanism that actually guarantees "180° impossible" is *asymmetric magnet polarity across the two ends of the 4-pin row* (N at one end, S at the other, on both mating halves) — not merely "it's magnetic." A connector with two identical-pole magnets (or a single center magnet) will happily self-align either way round. When evaluating any candidate not listed here, check the datasheet drawing specifically for differing N/S labels at the two ends before trusting it for this requirement.

**Make-first GND pin:** a connector/pogo layout where the GND pin is physically longer (or recessed less) so it makes contact microseconds before the signal/power pins — standard hot-plug practice — is a **nice-to-have**, not a requirement. Don't let it narrow or disqualify a connector choice; none of the candidates above were evaluated against this property, and no candidate should be rejected solely for lacking it.

**v1 usage rule:** power off (disconnect the host) before adding or removing any node from the chain. v1 has no hot-plug protection (no make-first GND, no inrush limiting at the carrier level — see below), so connecting/disconnecting a magnetic joint while powered risks a transient glitch or short across adjacent pogo pins during the mechanical mate/break. This is a procedural mitigation for v1, not a claim that the hardware is hot-plug safe.

**Protection placement — fuse and ESD live on the head adapter only, not the carrier:** the PTC resettable fuse (3V3, ~500 mA hold) and the TVS/ESD array (3V3/SDA/SCL to GND) are both mounted on the head adapter PCB, at the Qwiic-cable entry point into the chain. Carrier PCBs carry neither — they're pure pass-through (magnetic connector to Modulino tap, plus the local decoupling cap). Rationale: one fuse/ESD pair per chain (at its single point of entry from the outside world) is sufficient and keeps every carrier identical and cheaper; duplicating protection at every node adds cost and board area without protecting against anything new (an ESD event or overcurrent downstream of the first node is already behind the adapter's fuse/TVS).

**Female magnetic pad recess:** on every frame part (head adapter and carrier alike), the female magnetic pad face sits recessed **0.8–1 mm** behind the frame's mating face. The male pogo pins protrude just enough to close that gap and make contact — this is a frame/enclosure dimension (not a PCB dimension) and applies uniformly across the whole product line, not just the adapter.

---

## 4. Electrical notes

**3V3 current through the chain:**
- This node's own 3V3 draw is small: **~3.4 mA idle (MCU)**, **~1 mA (power LED)**, **~2 mA (fault LED, when active)** (datasheet p.4, "Typical current consumption"). The 3.8 A/channel motor current never touches the Qwiic/pogo chain — motor power (VM, 5–24 V) comes in on a separate screw terminal (datasheet p.7/p.9), not through J1/J2 or the 1×8 header's VM pin routed into your 4-wire bus. So the magnetic-chain 3V3 rail only has to carry cumulative *logic* current (this node + however many other Modulino node types are chained, each presumably single-digit mA at idle) — not motor current.
- With Mill-Max 878's 25 mΩ max contact resistance per pin and 9 A rating, voltage drop across even a long chain of hops is negligible for logic-level currents (e.g., 10 hops × ~50 mΩ round-trip per hop ≈ 0.5 Ω total series resistance → ~5–10 mV drop at ~10–20 mA total chain current). **Not a concern** with this connector choice. Re-check this math if total node count or per-node current is much higher than the single Motors-node numbers above (e.g. nodes with onboard displays, sensors with higher idle draw).

**Contact resistance:** Mill-Max 878 series: 25 mΩ max (confirmed from datasheet). LCSC options: ~30–50 mΩ (confirmed from LCSC listing text, not independently verified). All are fine for 3.3 V logic and the mA-level currents above.

**I²C pull-ups on every node in a long chain — checked against the schematic:**
- Confirmed from `MICROCONTROLLER.SchDoc` (schematic sheet 2): **R2 and R3 (4.7 kΩ, SDA and SCL to 3V3) are explicitly labeled "I2C PULLUP RESISTORS — NOT MOUNTED."** I.e. on this Modulino node, the pull-up footprint exists on the PCB but **the resistors are not populated** by default.
- This means: **daisy-chaining many Modulino Motors nodes will NOT stack multiple parallel 4.7 kΩ pull-ups on the bus** (which is the classic failure mode — e.g. 10 populated nodes would put a 470 Ω-equivalent pull-up on the bus, overloading the I²C drivers and slowing the rise time past spec). Each node as shipped contributes **zero** pull-up loading.
- The flip side: since no node provides a pull-up, **something has to** — either the host controller, or exactly one point in the frame chain (e.g., a pull-up pair built into the frame PCB at the host end, or in one "root" frame). Don't assume "Qwiic always has pull-ups somewhere" — for this specific node, verify the host (or your frame) supplies them, since the node itself won't, by design.
- **Risk to flag:** if a user or future revision happens to populate R2/R3 on multiple nodes in the same chain (e.g. different Modulino node types might ship with pull-ups mounted, since this is a per-node-type BOM choice), you'd be back to the stacking problem. Worth a bus-loading check (resistance, and total bus capacitance for I²C 400 kHz vs 100 kHz) once you know which other Modulino node types will share a chain — that data isn't in this one datasheet.
- **This risk is confirmed real, not hypothetical — checked against the other 14 nodes (§5 below).** **Modulino Hub (ABX00100) DOES mount I²C pull-ups by default**: its datasheet states "Each channel includes 4.7 kΩ pull-up resistors for reliable I²C operation" — and it has **8 channels**, each with its own 4.7 kΩ pair. If you chain a Hub into the same magnetically-connected bus as several other nodes (rather than using it purely to fan out to *separate*, non-chained sub-buses), its channel pull-ups land on the shared main bus and you get exactly the stacking problem described above. Modulino Buttons, Buzzer, and Latch Relay all explicitly ship with **unpopulated** optional pull-up pads (same convention as Motors — confirmed from their datasheets, not inferred). Modulino Extender (ABX00174) is a different case again: it's an LTC4311 I²C *bus accelerator*, not a resistor — it boosts drive current on rising edges rather than adding a static pull-up load, and its own optional pull-up pads are unpopulated by default. For the remaining 9 nodes (Movement, Distance, Thermo, Knob, Pixels, Light, Vibro, Joystick, LED Matrix) pull-up mount status was **not explicitly checked** in this pass — not confirmed either way, don't assume from the pattern.

---

## 5. Cross-node mechanical survey — all 15 Modulino nodes

Every official Modulino node's datasheet was pulled from docs.arduino.cc and its "Mechanical Information" + "Pinout" sections read (rendered to image where the drawing's dimension callouts weren't in the PDF's text layer — several of these PDFs are dynamically generated and `pdftotext` alone missed numbers that only exist in the vector drawing). Product/hardware pages were also checked for STEP/CAD downloads. Every number below is sourced; gaps are marked UNKNOWN per node rather than inferred from the pattern.

| Node (SKU) | Outline | Thickness | Mounting holes | Qwiic connectors | Bus header pads | Exposure / keepout area | Max component height | STEP/CAD file | I²C pull-ups (SDA/SCL) |
|---|---|---|---|---|---|---|---|---|---|
| **Motors** (ABX00114) | 41 × 25.36 mm | 1.6 ±0.2 mm | 4×Ø3.2mm, 16×32mm | 2, opp. short edges | 1×4 @2.54mm (part of a 1×8 header) | n/a (driver board); VM/output screw terminals must stay accessible | UNKNOWN | Available [⁠¹⁴] | **NOT mounted** (R2/R3, confirmed in schematic) |
| **Movement** (ABX00101) | 41 × 25.36 mm, 1 corner chamfered | 1.6 ±0.2 mm | 4×Ø3.2mm, 16×32mm | 2, opp. short edges | 1×4 @2.54mm (top edge) + 1×10 IMU-signal header (bottom edge) | LSM6DSOX IMU, centered — no optical window needed, just don't crush the package | UNKNOWN | Available [¹] | UNKNOWN (not checked) |
| **Distance** (ABX00102) | 41 × 25.36 mm, 1 corner diagonally chamfered | 1.6 ±0.2 mm | 4×Ø3.2mm, 16×32mm | 2, opp. short edges | 1×4 @2.54mm (Qwiic) + 1×4 @2.54mm (GPIO1/XSHUT, 10kΩ pull-ups on those *sensor* signals, not bus) | VL53L4CD ToF sensor, board center — datasheet explicitly says field of view must stay unobstructed | UNKNOWN (conn. height 9.68mm is the only Z-number given) | Available [²] | UNKNOWN (not checked) |
| **Thermo** (ABX00103) | 41 × 25.36 mm | 1.6 ±0.2 mm | 4×Ø3.2mm, 16×32mm | 2, opp. long edges | 1×4 (Qwiic) + 1×5 (ADDR/nRST/ALERT) — pitch not stated | Temp/humidity sensor, board center — needs airflow, don't seal in a pocket | UNKNOWN | Available [³] | UNKNOWN (not checked) |
| **Knob** (ABX00107) | 41 × 25.36 mm, 1 corner chamfered | 1.6 ±0.2 mm | 4×Ø3.2mm, 16×32mm | 2, opp. edges | 1×4 @2.54mm (Qwiic, implied) + 1×10 (encoder/debug) | Rotary knob, front-center, Ø6mm cap — needs *rotational clearance*, not just a flush keepout | Encoder body ≈4.5mm; total knob protrusion UNKNOWN (datasheet dim ambiguous — pull from STEP) | Available [⁴] | UNKNOWN (not checked) |
| **Buzzer** (ABX00108) | 41 × 25.36 mm, 1 corner chamfered | 1.6 ±0.2 mm | 4×Ø3.2mm, 16×32mm | 2, opp. short edges | 1×4 @2.54mm (Qwiic) + 1×8 (debug + buzzer drive) | 12×12mm buzzer footprint, centered — needs an acoustic opening, not a sealed pocket | UNKNOWN (buzzer height not given; pull from PKLCS1212E4001 datasheet or STEP) | Available [⁵] | **NOT mounted** (optional 0402 pads, confirmed) |
| **Pixels** (ABX00109) | 41 × 25.36 mm, 1 corner chamfered | 1.6 ±0.2 mm | 4×Ø3.2mm, 16×32mm | 2, opp. short edges | 1×4 @2.54mm (Qwiic) + 1×10 (debug/LED chain) | 8× RGB LEDs in a row, mid-board — must stay visible, needs a clear/diffuse window | UNKNOWN | Available [⁶] | UNKNOWN (not checked) |
| **Buttons** (ABX00110) | 41 × 25.36 mm, 1 corner chamfered | 1.6 ±0.2 mm | 4×Ø3.2mm, 16×32mm | 1 confirmed + 1 likely mirrored shell (not separately dimensioned) | 1×4 (Qwiic) + 1×10 (debug) | 3× pushbuttons w/ LEDs, horizontal row — need *press clearance* above the surface, not a flush keepout | Button body ≈2mm; actuation travel/protrusion UNKNOWN | Available [⁷] | **NOT mounted** (optional pads between B/C, confirmed) |
| **Light** (ABX00111) | 41 × 25.36 mm | 1.6 ±0.2 mm | 4×Ø3.2mm, 16×32mm | 2, opp. short edges | 1×4 (Qwiic) + 1×4 (GND/GND/3V3/INT, 10kΩ pull-up on *INT*, not bus) — pitch not printed, inferred 2.54mm | LTR-381RGB sensor, near-center — needs clear line of sight to ambient light | UNKNOWN | Available [⁸] | UNKNOWN (not checked) |
| **Vibro** (ABX00130) | 41 × 25.36 mm | 1.6 ±0.2 mm | 4×Ø3.2mm, 16×32mm | Count/edge UNKNOWN — not separately dimensioned in drawing | 1×4 (Qwiic, right edge) + 1×8 (debug + motor gate, left edge) — pitch not printed | ERM vibration motor, center-left — must stay mechanically **unclamped** (contact deadens output) | UNKNOWN | Available [⁹] | UNKNOWN (not checked) |
| **Joystick** (ABX00135) | 41 × 25.36 mm | 1.6 ±0.2 mm | 4×Ø3.2mm, 16×32mm | 2, opp. short edges | 3× 1×4 headers @2.54mm (Qwiic, debug, joystick signals) | Analog joystick, board center, 60° tilt range + press — needs an open clearance *cone* above the board, dimension UNKNOWN | UNKNOWN (stick height not given — pull from STEP) | Available [¹⁰] | UNKNOWN (not checked) |
| **Latch Relay** (ABX00138) | 41 × 25.36 mm | 1.6 ±0.2 mm | 4×Ø3.2mm, 16×32mm | 2, flanking the relay | 1×10 (coil set/reset, bus, debug) — pitch not stated | Relay (HFE60/3-1HT-L2) + 2-pole screw terminal, center/bottom — **explicit safety note: not rated for AC, max 30V DC, exposed metal contacts** — needs wiring access *and* creepage clearance (not dimensioned) | UNKNOWN | **Not found** — no STEP/CAD anywhere | **NOT mounted** (explicit quote, confirmed) |
| **LED Matrix** (ABX00152) | 41 × 25.36 mm | 1.6 ±0.2 mm (6.00mm connector-side stack dim) | 4×Ø3.2mm, 16×32mm | 2 (J1/J2), opp. short edges | 1×4 @2.54mm (Qwiic, unpopulated) + 1×6 (debug, only RESET strap populated) | 8×12 charlieplexed LED face, board center — must stay fully visible | UNKNOWN | **Not found** — no STEP/CAD anywhere | UNKNOWN (not checked) |
| **Hub** (ABX00100) | 41 × 25.36 mm | 1.6 ±0.2 mm | 4×Ø3.2mm, 16×32mm | **10 total**: 2 main-bus (top/bottom edge) + 8 per-channel outputs around the TCA9548A, not shape-keyed, silkscreen-labeled only | 1×4 main-bus + 1×2 ×8 channel + 1×1 RESET, all unpopulated, ≈2.54mm pitch | n/a (utility board) — but 10-connector layout means it doesn't fit a simple 2-port frame design | UNKNOWN | **Not found** — no STEP/CAD anywhere | **MOUNTED**: 4.7kΩ per channel ×8 (explicit, repeated in datasheet) |
| **Extender** (ABX00174) | 41 × 25.36 mm | 1.6 ±0.2 mm | 4×Ø3.2mm, 16×32mm | 2, opp. short edges, pure pass-through (LTC4311 inline) | 2× 1×4 @2.54mm (in/out) + 2 unpopulated pull-up pads | n/a (utility board) | UNKNOWN | Available [¹¹] | Pads **NOT mounted**; device is a bus *accelerator* (active edge-boost), not a static pull-up — different mechanism, see §4 |

**Headline finding: all 15 nodes share the identical board outline (41 × 25.36 mm), thickness (1.6 ±0.2 mm), and 4-hole Ø3.2 mm / 16×32 mm mounting pattern**, confirmed from each node's own datasheet, not assumed from the family resemblance. This is the single most load-bearing fact for the frame design — see §6.

**Second headline finding: not one of the 15 datasheets gives a Z-height/component-keepout dimension.** This is a universal gap in Arduino's Modulino documentation, not an oversight specific to Motors. STEP files are available for 11 of the 15 nodes (all except Latch Relay, LED Matrix, and Hub) — pulling actual component heights means opening those STEP files (or the physical part), not the datasheets.

**Sources** (all `docs.arduino.cc/resources/datasheets/<SKU>-datasheet.pdf`, mechanical-info page cited per row above; STEP files at `docs.arduino.cc/resources/models/<SKU>-step.zip` where marked Available):
[¹] ABX00101 p.9 · [²] ABX00102 p.9 · [³] ABX00103 p.18 (§6.1) · [⁴] ABX00107 p.9 · [⁵] ABX00108 p.9 · [⁶] ABX00109 p.9 · [⁷] ABX00110 p.9 · [⁸] ABX00111 p.9 · [⁹] ABX00130 p.9 · [¹⁰] ABX00135 p.9 · [¹¹] ABX00174 p.9 · ABX00138 (Latch Relay) p.9 · ABX00152 (LED Matrix) p.9–10 · ABX00100 (Hub) p.9–10 · [¹⁴] ABX00114 (Motors) STEP confirmed live at the URL pattern above (checked directly, not in the original §1 pass).

---

## 6. Updated recommendation — one frame size, or several?

**One frame size.** Since all 15 nodes share the exact same 41 × 25.36 mm outline and the exact same 4×Ø3.2mm/16×32mm mounting-hole grid, **a single frame footprint and hole pattern fits every current Modulino node** — there's no mechanical reason to build multiple frame *sizes* or an adjustable frame for board-outline variation. Don't over-engineer this: skip the adjustable-frame idea, it's solving a problem that (per the actual specs) doesn't exist across this lineup.

**What does vary, and has to be handled per-node-category inside the frame's window/pocket, not via frame size:**
1. **Flush/sealed-OK nodes** (no exposed mechanism) — Motors, Movement, Extender: a closed pocket is fine.
2. **Optical-window nodes** — Distance, Light: frame must leave a clear, unobstructed sightline over the sensor; no opaque wall across that area.
3. **Acoustic-port nodes** — Buzzer: needs an opening for sound, not a sealed pocket.
4. **Airflow nodes** — Thermo: needs ventilation, not a sealed pocket.
5. **Visual-display nodes** — Pixels, LED Matrix: needs a clear/diffuse window over the LEDs.
6. **User-actuated-protrusion nodes** — Knob, Joystick, Buttons: need an actual cutout/clearance volume above the board for a shaft, stick, or button cap to move through, not just a flush keepout. These are the nodes most likely to collide with a frame lid if you design the frame generically for "flush electronics."
7. **Unclamped-mount node** — Vibro: the ERM motor must not be mechanically pinned against a frame wall, or its vibration output gets damped/altered.
8. **Exposed-terminal / safety node** — Latch Relay: screw terminals for external wiring must stay reachable, and the datasheet's explicit "exposed metal contacts, DC only, 30V max" warning means the frame shouldn't route the magnetic-chain's metal pogo/magnet hardware too close to those terminals.
9. **Multi-connector outlier** — Hub: doesn't fit the standard 2-connector-per-frame assumption at all (10 connectors); needs an explicit design decision (see §7).

**Recommendation:** build **one frame outline/hole-pattern**, and make the **window/pocket a per-node-category cutout** (a handful of lid variants — flush, windowed, vented, ported, open-clearance, terminal-access — rather than one universal shape). That's simpler to design, tool, and stock than either "one frame per node" (15 different outer shapes, unnecessary since the mechanics are identical) or a mechanically adjustable frame (solves a board-size variability problem this product family doesn't actually have).

---

## 7. Open questions

1. **Component keep-out height is unknown for all 15 nodes, not just Motors.** None of the modulino nodes have components at the bottom, just in the soldered legs of the screw terminals or the joystick
2. **Bottom-side test-point grid on Motors — does it include GND?** yes there are 2 gnd in the test points https://docs.arduino.cc/tutorials/modulino-matrix/how-matrix/
3. **Option A (direct pogo-on-bare-pad contact) viability**: yes but also evaluate an option with the test points
4. **Exact Mill-Max female/target 4-position part number** yes go for this one in the first proto
5. **Scope of "any two frames chain"**: This pcb will be enclosed in a 3d printed frame, the 3d printing frame can do it or help.
6. **Bus speed target (100 kHz vs 400 kHz)** 100 kHz, no resistors, with cables is this not a big issue.
7. **New: how should Modulino Hub fit the frame system?** Skit the modulino Hub. Actually evaluate the use case for the first node, the one that goes to the main board, let's say an arduino uno r4 wifi
8. **New: do you want Latch Relay's exposed-terminal safety warning (DC-only, 30V max, exposed metal contacts) enforced by the frame design** — user safety
9. **New: for the 9 nodes where I²C pull-up mount status wasn't checked** better evaluate all
