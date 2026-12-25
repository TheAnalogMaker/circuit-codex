#!/usr/bin/env python3
"""Generate amps/5c2/schematic.kicad_sch from the stage-template library.

Values and topology per the published Fender Princeton Model 5C2 (G-DH)
schematic (see amps/5c2/meta.yaml).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "5c2" / "schematic.kicad_sch"
s = Sch()

# ---- inputs: two switched shorting jacks, 75k series resistors -> V1A grid
# G-DH draws both jacks with grounded tip-shunt contacts and no separate input
# grid-leak resistor; the unused jack's closed contact provides the DC return.
for ref, name, rr, y in (("J1", "input 1", "R1", 94), ("J2", "input 2", "R2", 106)):
    j = s.jack_sw(ref, name, 8, y + 2.54, mirror=True, lx=-17.0, ly=-0.8)
    cx, sy = j["sleeve"]
    s.wire(cx, j["norm"][1], cx + 2.5, j["norm"][1])
    s.wire(cx + 2.5, j["norm"][1], cx + 2.5, sy)
    s.wire(cx, sy, cx + 2.5, sy)
    s.gnd(cx + 2.5, sy, 0)
    left, right = s.series_h("R", rr, "75k", 30.29, y)
    s.wire(cx, y, left, y)
    s.wire(right, y, 40, y)

# Vertical summing bus collects both 75k resistors; tap center at y=100 into V1A grid
s.wire(40, 94, 40, 106)
s.junction(40, 100)

# ---- V1A input stage (6SC7 unit 1: pins 5-4-6, common cathode pin 6) ----
t1a = s.triode("V1A", "6SC7", 54, 100, unit=1)
s.wire(40, 100, t1a["g"][0], 100)        # grid pin at 46.38 -> 6.38 mm lead
s.plate_load("R4", "250k", t1a["p"], "B+3")

# ---- interstage coupling C2 (.02u) + fixed divider R5 (250k) / R6 (75k) -
s.wire(54, 88.9, 63, 88.9)
s.junction(54, 88.9)
c2l, c2r = s.series_h("C", "C2", ".02u", 67.5, 88.9)
s.wire(63, 88.9, c2l, 88.9)
r5l, r5r = s.series_h("R", "R5", "250k", 83.5, 88.9)
s.wire(c2r, 88.9, r5l, 88.9)
s.wire(r5r, 88.9, 96, 88.9)
s.wire(96, 88.9, 96, 100)

# 75k shunt / V1B grid leak to ground at x=96
s.junction(96, 100)
s.sym("R", "R6", "75k", 96, 103.81, lx=-8.2)
s.gnd(96, 107.62)

# ---- V1B second gain stage (6SC7 unit 2: pins 2-3-6, shared pin 6) ------
t1b = s.triode("V1B", "6SC7", 110, 100, unit=2)
s.wire(96, 100, t1b["g"][0], 100)        # grid pin at 102.38 -> 6.38 mm lead
s.plate_load("R7", "250k", t1b["p"], "B+3")

# Shared 6SC7 common cathode (pin 6) bus below R6's ground -> R3 (2.5k) || C1 (25u)
s.wire(54, 107.62, 54, 118)
s.wire(110, 107.62, 110, 118)
s.wire(54, 118, 110, 118)
s.junction(74, 118)
s.shunt_rc("R3", "2.5k", "C1", "25u", 74, 118)

# ---- coupling C3 (.02u) -> Volume (VR1) and single-knob Tone blend (VR2)
# C3 feeds VR1 top lug and VR2 wiper; VR2 upper end -> C4 (.005u) -> gnd,
# VR2 lower end -> C5 (500p) -> VR1 wiper / 6V6GT grid. G-DH marks no direction
# of rotation: the 500p end is pin 1 (clockwise) so the tone brightens clockwise.
s.wire(110, 88.9, 120, 88.9)
s.junction(110, 88.9)
c3l, c3r = s.series_h("C", "C3", ".02u", 125.5, 88.9)
s.wire(120, 88.9, c3l, 88.9)
s.wire(c3r, 88.9, 138, 88.9)
s.junction(138, 88.9)

# Volume pot VR1 (1M; grounded bottom lug, wiper -> 6V6GT grid)
s.wire(138, 88.9, 138, 96.19)
s.sym("POT", "VR1", "1M vol", 138, 100, lx=-11.8, ly=-1.2)
s.wire(138, 103.81, 138, 108)
s.gnd(138, 108)

# Tone pot VR2 (1M; turned over: wiper left, pin 1 at the bottom on C5)
s.wire(138, 88.9, 150, 88.9)
s.wire(150, 88.9, 150, 83)
s.wire(150, 83, 156.92, 83)
s.sym("POT", "VR2", "1M tone", 162, 83, rot=180, lx=3.2, ly=-1.2, label_rot=0)
# Upper end (pin 3) -> C4 (.005u) -> ground (pointing up)
s.wire(162, 79.19, 162, 77.81)
s.sym("C", "C4", ".005u", 162, 74, lx=3.2)
s.gnd(162, 70.19, 90)
# Lower end (pin 1) -> C5 (500p) -> junction on Volume wiper / 6V6GT grid wire
s.wire(162, 86.81, 162, 89.69)
s.sym("C", "C5", "500p", 162, 93.5, lx=3.2)
s.wire(162, 97.31, 162, 100)

# Volume wiper -> C5 junction -> 6V6GT control grid
s.wire(143.08, 100, 162, 100)
s.junction(162, 100)

# ---- V2 6V6GT single-ended output stage ---------------------------------
p6 = s.pentode("V2", "6V6GT", 180, 100)
s.wire(162, 100, p6["g1"][0], 100)       # grid1 pin at 172.38 -> 10.38 mm lead
# cathode 500 ohm bypassed by 25u
s.wire(180, 106.985, 180, 110)
s.shunt_rc("R8", "500", "C6", "25u", 180, 110)
# screen -> B+3 (shared with both 6SC7 plates per G-DH)
s.wire(p6["g2"][0], p6["g2"][1], 192, p6["g2"][1])
s.wire(192, p6["g2"][1], 192, 104)
s.glabel("B+3", 192, 104, 270)
# plate -> OT primary
s.wire(180, 91.745, 180, 86)
s.wire(180, 86, 205.11, 86)

# ---- output transformer (single-ended; B+2 feeds primary; hard-wired speaker)
s.sym("OT_SE", "T2", "OT", 214, 90)
s.wire(205.11, 86, 205.11, 87.46)        # 6V6GT plate -> PRI_P
s.wire(205.11, 92.54, 202, 92.54)        # PRI_B -> B+2
s.wire(202, 92.54, 202, 96)
s.glabel("B+2", 202, 96, 270)
# G-DH wires both secondary leads straight to the voice coil (no jack) and
# grounds the speaker symbol's body (read as its frame), not either lead
s.wire(222.89, 87.46, 228, 87.46)
s.glabel("SPKR A", 228, 87.46, 0)
s.wire(222.89, 92.54, 228, 92.54)
s.glabel("SPKR B", 228, 92.54, 0)

# ---- power supply (5Y3GT full-wave, 8u / 8u / 16u, 500 + 25k droppers) --
s.note("Power supply — 5Y3GT full-wave, 8 µF / 8 µF / 16 µF · 450 V filters, 500 Ω and 25 kΩ droppers. B+2 feeds the OT primary; B+3 feeds the 6V6GT screen and both 6SC7 plates. G-DH prints no voltage chart (blue figures are simulated from an assumed 340 V B+1 matching 5C1 and, on a probable reading, 5D2), no transformer part numbers or impedances, no resistor wattages, no pot tapers or labels, no tube pins and no pilot lamp. No direction of rotation is marked: tone brightening clockwise is our reading. The secondary goes only to the speaker's voice coil; G-DH draws a ground on the speaker symbol's body, read here as its frame. Not drawn: that ground, the 5 V winding and the one-leg-grounded 6.3 V heater bus.")

# Mains side: SPST AC switch in one lead, 2 A fuse in the other; C10 (.05u) on
# the transformer side of the fuse per G-DH
pt = s.pt("T1", "PT", 54, 164)
s.glabel("MAINS A", 12, 158.92, 180)
sl, sr = s.switch("SW1", "AC switch", 26, 158.92, lx=-5.2, ly=-5.5)
s.wire(12, 158.92, sl, 158.92)
s.wire(sr, 158.92, *pt["pri1"])
s.glabel("MAINS B", 12, 169.08, 180)
fl, fr = s.fuse("F1", "2 A", 26, 169.08, lx=-2.8, ly=-5.5)
s.wire(12, 169.08, fl, 169.08)
s.wire(fr, 169.08, *pt["pri2"])
s.junction(38, 169.08)
s.sym("C", "C10", ".05u", 38, 172.89)
s.gnd(38, 176.7)
for k, name in (("ht_a", "HT_A"), ("ht_b", "HT_B")):
    s.wire(*pt[k], pt[k][0] + 3, pt[k][1])
    s.glabel(name, pt[k][0] + 3, pt[k][1], 0)
s.wire(*pt["ht_ct"], pt["ht_ct"][0] + 3, pt["ht_ct"][1])
s.gnd(pt["ht_ct"][0] + 3, pt["ht_ct"][1], 0)

for x, ref, ht in [(96, "V3A", "HT_A"), (108.7, "V3B", "HT_B")]:
    s.glabel(ht, x, 153, 90)
    s.wire(x, 153, x, 156.38)
    s.diode_tube(ref, "5Y3GT", x, 164, lx=(-11.4 if ref == "V3A" else 6.0))
    s.wire(x, 171.62, x, 174)
s.wire(96, 174, 132, 174)
s.junction(108.7, 174)

# B+1 (340 V assumed): first 8u filter cap
s.junction(122, 174)
s.sym("C", "C7", "8u", 122, 177.81)
s.gnd(122, 181.62)
s.glabel("B+1", 132, 168, 90)
s.wire(132, 168, 132, 174)
s.junction(132, 174)

# 500 ohm dropper -> B+2: second 8u filter cap
l1, r1 = s.series_h("R", "R9", "500", 146, 174)
s.wire(132, 174, l1, 174)
s.wire(r1, 174, 170, 174)
s.junction(160, 174)
s.sym("C", "C8", "8u", 160, 177.81)
s.gnd(160, 181.62)
s.glabel("B+2", 170, 168, 90)
s.wire(170, 168, 170, 174)
s.junction(170, 174)

# 25k dropper -> B+3: 16u filter cap
l2, r2 = s.series_h("R", "R10", "25k", 186, 174)
s.wire(170, 174, l2, 174)
s.wire(r2, 174, 212, 174)
s.junction(202, 174)
s.sym("C", "C9", "16u", 202, 177.81)
s.gnd(202, 181.62)
s.glabel("B+3", 212, 168, 90)
s.wire(212, 168, 212, 174)

s.write(OUT, [
    "Single-ended 6V6GT; common-cathode 6SC7 preamp (2.5 kΩ || 25 µF on pin 6); 250 kΩ / 75 kΩ interstage divider; post-V1B Volume & Tone blend; no NFB.",
])
print(f"wrote {OUT}")
