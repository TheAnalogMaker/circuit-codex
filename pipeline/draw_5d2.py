#!/usr/bin/env python3
"""Generate amps/5d2/schematic.kicad_sch from the stage-template library.

Values and topology per the published Fender Princeton Model 5D2 (J-ED)
schematic and layout sheets (see amps/5d2/meta.yaml).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "5d2" / "schematic.kicad_sch"
s = Sch()

# ---- input: two shorting jacks, 68k stoppers, C1 (.02u) + 10M grid leak -
s.glabel("INPUT-1", 22, 94, 180)
s.wire(22, 94, 26.48, 94)
la, ra = s.series_h("R", "R1", "68k", 30.29, 94)
s.wire(26.48, 94, la, 94)
s.wire(ra, 94, 40, 94)

s.glabel("INPUT-2", 22, 106, 180)
s.wire(22, 106, 26.48, 106)
lb, rb = s.series_h("R", "R2", "68k", 30.29, 106)
s.wire(26.48, 106, lb, 106)
s.wire(rb, 106, 40, 106)

# Vertical bus collects both jacks; tap center at y=100 into C1
s.wire(40, 94, 40, 106)
s.junction(40, 94)
s.junction(40, 106)
s.junction(40, 100)

c1l, c1r = s.series_h("C", "C1", ".02u", 46.81, 100)
s.wire(40, 100, c1l, 100)
s.wire(c1r, 100, 54, 100)

# 10M grid leak on V1A grid to ground; short lead before V1A grid pin
s.junction(54, 100)
s.sym("R", "R3", "10M", 54, 103.81, lx=-8.2)
s.gnd(54, 107.62)

# ---- V1A input stage (grid-leak bias, cathode grounded directly) --------
# J-ED p2 wires V1A to 12AX7 pins 1-2-3 (unit 2) and V1B to pins 6-7-8 (unit 1).
t1a = s.triode("V1A", "12AX7", 68, 100, unit=2)
s.wire(54, 100, t1a["g"][0], 100)        # grid pin at 60.38 -> 6.38 mm lead
s.wire(68, 107.62, 68, 111)
s.gnd(68, 111)                           # cathode grounded directly
s.plate_load("R4", "220k", t1a["p"], "B+3")

# ---- coupling C2 -> passive dual-wiper tone/volume network --------------
# Node X splits up through C3 (220p) -> VR2 (1M tone) -> C4 (.005u) -> gnd
# and down through R5 (1M) -> VR1 (1M vol) -> gnd. Both wipers tie to V1B grid.
s.wire(68, 88.9, 80, 88.9)
s.junction(68, 88.9)
c2l, c2r = s.series_h("C", "C2", ".02u", 84.81, 88.9)
s.wire(80, 88.9, c2l, 88.9)
s.wire(c2r, 88.9, 94, 88.9)
s.junction(94, 88.9)

# Upper branch: C3 (220p) -> VR2 (1M tone) -> C4 (.005u) -> gnd
s.wire(94, 88.9, 94, 86.81)
s.sym("C", "C3", "220p", 94, 83.0, lx=-8.8)
s.wire(94, 79.19, 94, 77.81)
s.sym("POT", "VR2", "1M tone", 94, 74.0, lx=-11.8, ly=-1.2)
s.wire(94, 70.19, 94, 68.81)
s.sym("C", "C4", ".005u", 94, 65.0, lx=-9.8)
s.gnd(94, 61.19, 90)

# Lower branch: R5 (1M) -> VR1 (1M vol) -> gnd
s.wire(94, 88.9, 94, 90.69)
s.sym("R", "R5", "1M", 94, 94.5, lx=-7.2)
s.wire(94, 98.31, 94, 99.69)
s.sym("POT", "VR1", "1M vol", 94, 103.5, lx=-10.8, ly=-1.2)
s.wire(94, 107.31, 94, 110)
s.gnd(94, 110)

# Both wipers tied together -> node Y -> V1B grid (with clear lead)
s.wire(99.08, 74.0, 108, 74.0)
s.wire(108, 74.0, 108, 103.5)
s.wire(99.08, 103.5, 108, 103.5)
s.junction(108, 100)

# ---- V1B driver stage (unbypassed 1.5k cathode, no NFB) -----------------
t1b = s.triode("V1B", "12AX7", 122, 100, unit=1)
s.wire(108, 100, t1b["g"][0], 100)       # grid pin at 114.38 -> 6.38 mm lead
s.wire(122, 107.62, 122, 110)
s.sym("R", "R7", "1.5k", 122, 113.81)
s.gnd(122, 117.62)
s.plate_load("R6", "100k", t1b["p"], "B+3")

# ---- coupling C5 -> 6V6GT output stage ----------------------------------
s.wire(122, 88.9, 134, 88.9)
s.junction(122, 88.9)
c5l, c5r = s.series_h("C", "C5", ".02u", 139, 88.9)
s.wire(134, 88.9, c5l, 88.9)
s.wire(c5r, 88.9, 150, 88.9)
s.wire(150, 88.9, 150, 100)

s.junction(150, 100)
s.sym("R", "R8", "250k", 150, 103.81, lx=-9.0)
s.gnd(150, 107.62)

p6 = s.pentode("V2", "6V6GT", 164, 100)
s.wire(150, 100, p6["g1"][0], 100)       # grid1 pin at 156.38 -> 6.38 mm lead
# cathode 470 bypassed by 25u
s.wire(164, 106.985, 164, 110)
s.shunt_rc("R9", "470", "C6", "25u", 164, 110)
# screen -> B+3 (shared with preamp rail per J-ED both pages!)
s.wire(p6["g2"][0], p6["g2"][1], 174, p6["g2"][1])
s.wire(174, p6["g2"][1], 174, 104)
s.glabel("B+3", 174, 104, 270)
# plate -> OT primary
s.wire(164, 91.745, 164, 86)
s.wire(164, 86, 189.11, 86)

# ---- output transformer (single-ended; B+2 feeds primary) ---------------
s.sym("OT_SE", "T2", "OT", 198, 90)
s.wire(189.11, 86, 189.11, 87.46)        # 6V6GT plate -> PRI_P
s.wire(189.11, 92.54, 186, 92.54)        # PRI_B -> B+2
s.wire(186, 92.54, 186, 96)
s.glabel("B+2", 186, 96, 270)
s.wire(206.89, 87.46, 211, 87.46)        # SEC_H -> speaker jack
s.glabel("SPKR", 211, 87.46, 0)
s.wire(206.89, 92.54, 211, 92.54)        # SEC_C -> gnd
s.glabel("GND", 211, 92.54, 0)

# ---- power supply (5Y3GT full-wave, 3x 8u, 470 + 20k droppers) ----------
s.note("Power supply — 5Y3GT full-wave, three 8 µF · 450 V filters, 470 Ω and 20 kΩ droppers. B+2 feeds the OT primary; B+3 feeds the 6V6GT screen and both 12AX7 plates. PT part number, HT voltage, OT impedance, resistor wattages and pot tapers are not printed on J-ED. Heaters, PT primary, 2 A fuse and switch on VR2 omitted — see the parts list.")

# 0.05 uF line cap (C10) to chassis on fuse side of PT primary
s.glabel("AC", 32, 156, 90)
s.wire(32, 156, 32, 159)
s.sym("C", "C10", ".05u", 32, 162.81)
s.gnd(32, 166.62)

for x, ref, ht in [(52, "V3A", "HT_A"), (64.7, "V3B", "HT_B")]:
    s.glabel(ht, x, 153, 90)
    s.wire(x, 153, x, 156.38)
    s.diode_tube(ref, "5Y3GT", x, 164, lx=(-11.4 if ref == "V3A" else 6.0))
    s.wire(x, 171.62, x, 174)
s.wire(52, 174, 88, 174)
s.junction(64.7, 174)

# B+1 (340 V): first 8u filter cap
s.junction(78, 174)
s.sym("C", "C7", "8u", 78, 177.81)
s.gnd(78, 181.62)
s.glabel("B+1", 88, 168, 90)
s.wire(88, 168, 88, 174)
s.junction(88, 174)

# 470 ohm dropper -> B+2 (325 V): second 8u filter cap
l1, r1 = s.series_h("R", "R10", "470", 102, 174)
s.wire(88, 174, l1, 174)
s.wire(r1, 174, 126, 174)
s.junction(116, 174)
s.sym("C", "C8", "8u", 116, 177.81)
s.gnd(116, 181.62)
s.glabel("B+2", 126, 168, 90)
s.wire(126, 168, 126, 174)
s.junction(126, 174)

# 20k dropper -> B+3 (250 V): third 8u filter cap
l2, r2 = s.series_h("R", "R11", "20k", 142, 174)
s.wire(126, 174, l2, 174)
s.wire(r2, 174, 168, 174)
s.junction(158, 174)
s.sym("C", "C9", "8u", 158, 177.81)
s.gnd(158, 181.62)
s.glabel("B+3", 168, 168, 90)
s.wire(168, 168, 168, 174)

s.write(OUT, [
    "Single-ended 6V6GT; grid-leak 12AX7 input (10 MΩ, grounded cathode); passive dual-wiper tone/volume blend; no NFB.",
])
print(f"wrote {OUT}")
