#!/usr/bin/env python3
"""Generate amps/5f2/schematic.kicad_sch from the stage-template library.

Values per the published Princeton 5F2 (A-EF) drawing (see amps/5f2/meta.yaml).
Redrawn from circuit facts; never traced from a factory drawing.

Key differences vs 5F2-A (K-EG):
- Choke-filtered supply with three 8 uF / 450 V cans (+320 / +305 / +260 V);
  both the 6V6GT plate (via OT primary) and screen sit on B+2 (+305 V).
- V1A cathode (1.5 k) is unbypassed.
- Tone/volume blend uses a 250 k Tone pot, a 100 k series resistor after the
  0.02 uF coupler, and 500 pF from V1A's plate to the Tone pot's end lug.
- Resistor wattages, pot tapers, transformer numbers and choke value are not
  printed on either A-EF page and are not invented here.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "5f2" / "schematic.kicad_sch"
s = Sch()

Y = 102.0   # main signal row

# ---- input: two switched jacks, 68k stoppers, 1M leak at jack 1's tip ----
# Both A-EF pages draw both shunt contacts: jack 1's to ground, jack 2's to
# jack 1's tip.
JX = 6.0          # jack centres (mirrored: contacts face right)
CX = JX + 5.08    # jack contact column
j1 = s.jack_sw("J1", "input 1", JX, Y - 3.46, mirror=True, lx=-17.0, ly=-0.8)
j2 = s.jack_sw("J2", "input 2", JX, Y + 8.54, mirror=True, lx=-17.0, ly=-0.8)
s.wire(CX, j1["norm"][1], CX + 2.5, j1["norm"][1])
s.wire(CX + 2.5, j1["norm"][1], CX + 2.5, j1["sleeve"][1])
s.wire(CX, j1["sleeve"][1], CX + 2.5, j1["sleeve"][1])
s.gnd(CX + 2.5, j1["sleeve"][1], 0)
s.wire(CX, j2["norm"][1], 21, j2["norm"][1])
s.wire(21, j2["norm"][1], 21, Y - 6)
s.junction(21, Y - 6)
s.wire(CX, j2["sleeve"][1], CX + 2.5, j2["sleeve"][1])
s.gnd(CX + 2.5, j2["sleeve"][1], 0)

la, ra = s.series_h("R", "R1", "68k", 32.5, Y - 6)
s.wire(CX, Y - 6, la, Y - 6)
s.wire(ra, Y - 6, 44, Y - 6)

lb, rb = s.series_h("R", "R2", "68k", 32.5, Y + 6)
s.wire(CX, Y + 6, lb, Y + 6)
s.wire(rb, Y + 6, 44, Y + 6)

s.wire(44, Y - 6, 44, Y + 6)
s.junction(44, Y)

# 1M grid leak R3 stands at jack 1's tip, jack side of R1 (both A-EF pages)
s.junction(25, Y - 6)
s.sym("R", "R3", "1M", 25, Y - 11.5, lx=-7.6)
s.wire(25, Y - 6, 25, Y - 7.69)
s.gnd(25, Y - 15.31, 90)

# ---- V1A input stage (unbypassed 1.5k cathode) --------------------------
# Layout page 2 wires the input stage to pins 1-2-3 (unit 2) and driver to
# pins 6-7-8 (unit 1), with pins 4-5 strapped and pin 9 grounded.
v1a = s.triode("V1A", "12AX7", 62, Y, unit=2)
s.wire(44, Y, v1a["g"][0], Y)           # 10.38 mm lead before grid
s.wire(62, v1a["k"][1], 62, Y + 10)
s.sym("R", "R5", "1.5k", 62, Y + 13.81)
s.gnd(62, Y + 17.62)
s.plate_load("R4", "100k", v1a["p"], "B+3")

# ---- tone / volume blend (250k tone + 100k series + 500p + .005u) -------
PLATE_TEE = v1a["p"][1] - 3.48          # y = 90.9
s.wire(62, PLATE_TEE, 72, PLATE_TEE)
s.junction(62, PLATE_TEE)
s.junction(72, PLATE_TEE)

# Upper branch: C1 (.02u) -> R6 (100k) -> node X (VR1 top + VR2 wiper)
c1l, c1r = s.series_h("C", "C1", ".02u", 82, PLATE_TEE)
s.wire(72, PLATE_TEE, c1l, PLATE_TEE)
r6l, r6r = s.series_h("R", "R6", "100k", 98, PLATE_TEE)
s.wire(c1r, PLATE_TEE, r6l, PLATE_TEE)
s.wire(r6r, PLATE_TEE, 114, PLATE_TEE)
s.wire(114, PLATE_TEE, 114, Y + 6.19)   # down into VR1 top lug (node X)

# Lower branch: C2 (500p) -> VR2 top end (symbol pin 1)
TY = PLATE_TEE + 7.1                    # y = 98.0
s.wire(72, PLATE_TEE, 72, TY)
c2l, c2r = s.series_h("C", "C2", "500p", 82, TY)
s.wire(72, TY, c2l, TY)
s.wire(c2r, TY, 92, TY)
s.wire(92, TY, 92, Y + 0.19)            # into VR2 pin 1

# VR2 (250k Tone): pin 1 top (C2), wiper right (node X), pin 3 bottom (C3)
s.sym("POT", "VR2", "250k tone", 92, Y + 4, lx=-14.6, ly=-0.6)
s.wire(97.08, Y + 4, 114, Y + 4)        # wiper -> node X
s.junction(114, Y + 4)
s.wire(92, Y + 7.81, 92, Y + 12)
s.sym("C", "C3", ".005u", 92, Y + 15.81, lx=2.8, ly=-0.8)
s.gnd(92, Y + 19.62)

# VR1 (1M Volume): top = node X, bottom = gnd, wiper -> V1B grid
s.sym("POT", "VR1", "1M vol", 114, Y + 10, lx=-10.2, ly=-1.0)
s.wire(114, Y + 13.81, 114, Y + 18)
s.gnd(114, Y + 18)
s.wire(119.08, Y + 10, 128, Y + 10)
s.wire(128, Y + 10, 128, Y)

# ---- V1B driver stage (unbypassed 1.5k cathode, 22k NFB) ----------------
v1b = s.triode("V1B", "12AX7", 146, Y, unit=1)
s.wire(128, Y, v1b["g"][0], Y)          # 10.38 mm lead before grid
s.wire(146, v1b["k"][1], 146, Y + 10)
s.junction(146, Y + 10)
s.sym("R", "R8", "1.5k", 146, Y + 13.81)
s.gnd(146, Y + 17.62)
s.wire(146, Y + 10, 160, Y + 10)
s.sym("R", "R12", "22k", 160, Y + 13.81)
s.wire(160, Y + 17.62, 160, Y + 21)
s.glabel("SPKR", 160, Y + 21, 270)
s.plate_load("R7", "100k", v1b["p"], "B+3")

# ---- coupling C4 -> 6V6GT grid ------------------------------------------
s.wire(146, PLATE_TEE, 158, PLATE_TEE)
s.junction(146, PLATE_TEE)
c4l, c4r = s.series_h("C", "C4", ".02u", 165, PLATE_TEE)
s.wire(158, PLATE_TEE, c4l, PLATE_TEE)
s.wire(c4r, PLATE_TEE, 178, PLATE_TEE)
s.wire(178, PLATE_TEE, 178, Y)
s.junction(178, Y)
s.sym("R", "R9", "220k", 178, Y + 5.81)
s.wire(178, Y, 178, Y + 2.0)
s.gnd(178, Y + 9.62)

# ---- V2 6V6GT single-ended output ---------------------------------------
v2 = s.pentode("V2", "6V6GT", 196, Y)
s.wire(178, Y, v2["g1"][0], Y)          # 10.38 mm lead before grid 1
# cathode: 470 bypassed by 25u
s.wire(196, v2["k"][1], 196, Y + 10)
s.shunt_rc("R10", "470", "C5", "25u", 196, Y + 10)
# screen -> B+2 (same node as OT primary B+)
s.wire(v2["g2"][0], v2["g2"][1], 210, v2["g2"][1])
s.wire(210, v2["g2"][1], 210, Y + 6)
s.glabel("B+2", 210, Y + 6, 270)
# plate -> OT primary
s.wire(196, v2["p"][1], 196, 87.46)
s.wire(196, 87.46, 224.11, 87.46)

# ---- output transformer (single-ended) ----------------------------------
s.sym("OT_SE", "T1", "SE 5k:8 (assumed)", 233, 90)
s.wire(224.11, 92.54, 221, 92.54)
s.wire(221, 92.54, 221, 96.5)
s.glabel("B+2", 221, 96.5, 270)
s.wire(241.89, 87.46, 246, 87.46)
s.glabel("SPKR", 246, 87.46, 0)
s.wire(241.89, 92.54, 246, 92.54)
s.glabel("GND", 246, 92.54, 0)

# ---- power supply: line cap, 5Y3GT, three 8u cans, choke, 22k -----------
s.note('Power supply — 5Y3GT full-wave, choke-filtered (three 8 µF · 450 V cans). Mains side, power transformer (HT centre tap grounded), 5 V and 6.3 V windings, heaters and pilot lamp not drawn — see notes')
s.glabel("AC", 34, 154, 90)
s.wire(34, 154, 34, 158)
s.sym("C", "C9", ".05u", 34, 161.81)
s.gnd(34, 165.62)

for x, ref, ht in [(58, "V3A", "HT_A"), (72, "V3B", "HT_B")]:
    s.glabel(ht, x, 150, 90)
    s.wire(x, 150, x, 154.38)
    s.diode_tube(ref, "5Y3GT", x, 162, lx=(-11.4 if ref == "V3A" else 6.0))
    s.wire(x, 169.62, x, 174)
s.wire(58, 174, 90, 174)
s.junction(72, 174)

# B+1 (+320 V): C6 8u
s.junction(90, 174)
s.sym("C", "C6", "8u", 90, 177.81)
s.gnd(90, 181.62)
s.wire(90, 167, 90, 174)
s.glabel("B+1", 90, 167, 90)

# Filter choke L1: B+1 -> B+2
s.wire(90, 174, 102, 174)
l1l, l1r = s.choke("L1", "choke", 109.62, 174, lx=-4.0, ly=-6.4)
s.wire(l1r, 174, 129, 174)

# B+2 (+305 V): C7 8u
s.junction(129, 174)
s.sym("C", "C7", "8u", 129, 177.81)
s.gnd(129, 181.62)
s.wire(129, 167, 129, 174)
s.glabel("B+2", 129, 167, 90)

# 22k dropper R11: B+2 -> B+3
r11l, r11r = s.series_h("R", "R11", "22k", 145, 174)
s.wire(129, 174, r11l, 174)
s.wire(r11r, 174, 162, 174)

# B+3 (+260 V): C8 8u
s.junction(162, 174)
s.sym("C", "C8", "8u", 162, 177.81)
s.gnd(162, 181.62)
s.wire(162, 167, 162, 174)
s.glabel("B+3", 162, 167, 90)

s.write(OUT, [
    "Single-ended 6V6GT; choke-filtered supply, unbypassed V1A/V1B cathodes, 250 kΩ blend tone, 22 kΩ speaker NFB. 6V6GT grid leak: schematic page 220K, layout page appears to read 270 K",
])
print(f"wrote {OUT}")
