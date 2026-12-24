#!/usr/bin/env python3
"""Generate amps/6g10/schematic.kicad_sch from the stage-template library.

Values per the published 6G10 (D-FB) schematic (see amps/6g10/meta.yaml).
Redrawn from circuit facts; never a trace of a factory drawing.

The 6G10 is a single-ended 6V6GT amplifier reusing the tweed 5F2-A signal path
(12AX7 preamp, single-knob blend tone network, 22 kOhm speaker-to-V1B-cathode
feedback) with 125P1A/125A2A transformers and a printed DC voltage chart.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "6g10" / "schematic.kicad_sch"
s = Sch()

# ---- input: two switched jacks, 68k stoppers, 1M leak at jack 1's tip ---
# Jack 2 sits above jack 1. Jack 2's switch contact returns to jack 1's tip,
# jack 1's to ground; both are closed with nothing plugged in.
j2 = s.jack_sw("J2", "input 2", 6, 93.46, mirror=True, lx=-8.5, ly=-7.0)
j1 = s.jack_sw("J1", "input 1", 6, 106.54, mirror=True, lx=-8.5, ly=-7.0)
for j in (j2, j1):
    sx, sy = j["sleeve"]
    s.wire(sx, sy, 14, sy)
    s.wire(14, sy, 14, sy + 2.5)
    s.gnd(14, sy + 2.5)
y2, y1 = j2["tip"][1], j1["tip"][1]
lb, rb = s.series_h("R", "R2", "68k", 32.29, y2)
s.wire(j2["tip"][0], y2, lb, y2)
s.wire(rb, y2, 44, y2)
la, ra = s.series_h("R", "R1", "68k", 32.29, y1)
s.wire(j1["tip"][0], y1, 21, y1)
s.wire(21, y1, la, y1)
s.wire(ra, y1, 44, y1)

# Jack 2's contact -> jack 1's tip; jack 1's contact -> ground
s.wire(j2["norm"][0], j2["norm"][1], 21, j2["norm"][1])
s.wire(21, j2["norm"][1], 21, y1)
s.wire(j1["norm"][0], j1["norm"][1], 14, j1["norm"][1])
s.wire(14, j1["norm"][1], 14, j1["sleeve"][1])
s.junction(14, j1["sleeve"][1])

# 1M grid leak R3 from jack 1's tip to ground (jack side of R1)
s.junction(21, y1)
s.sym("R", "R3", "1M", 21, y1 + 3.81, lx=2.4, ly=0.0)
s.gnd(21, y1 + 7.62)

# Vertical bus x=44 joins both stoppers; V1A's grid taps it at y=100
s.wire(44, y2, 44, y1)
s.junction(44, 100)

# ---- V1A input stage ---------------------------------------------------
# D-FB prints no 12AX7 pin numbers; unit 2 (pins 1-2-3) for V1A and unit 1
# (pins 6-7-8) for V1B follows the 5F2-A layout convention.
t1a = s.triode("V1A", "12AX7", 64, 100, unit=2)
s.wire(44, 100, t1a["g"][0], 100)       # generous wire lead before grid pin
s.wire(64, 107.62, 64, 110)
s.shunt_rc("R5", "1.5k", "C1", "25u", 64, 110)
s.plate_load("R4", "100k", t1a["p"], "B+3")

# ---- coupling C2 -> tone/volume blend network --------------------------
s.wire(64, 88.9, 76, 88.9)
s.junction(64, 88.9)
cl, cr = s.series_h("C", "C2", ".02u 400V", 80, 88.9)
s.wire(76, 88.9, cl, 88.9)
s.wire(cr, 88.9, 88, 88.9)
s.wire(88, 88.9, 88, 100)               # down into node X (volume top)

# Volume pot VR1: top = X, bottom = ground, wiper -> Y (V1B grid)
s.sym("POT", "VR1", "1M vol", 88, 103.81, lx=-10.6, ly=-1.2)
s.wire(88, 107.62, 88, 110)
s.gnd(88, 110)
s.wire(93.08, 103.81, 108, 103.81)
s.wire(108, 103.81, 108, 100)           # wiper -> Y

# Tone blend pot VR2: X feeds wiper (left, rot=180); end 3 -> C3 (.005u) -> gnd;
# end 1 -> C4 (500p) -> volume wiper (Y).
s.wire(88, 92.38, 92.92, 92.38)         # X -> tone wiper
s.junction(88, 92.38)
s.sym("POT", "VR2", "1M tone", 98, 92.38, rot=180, lx=3.2, ly=-1.2)
s.sym("C", "C3", ".005u", 98, 84.76, lx=2.8, ly=-1.6)
s.gnd(98, 80.95, 90)
s.sym("C", "C4", "500p", 98, 100, lx=2.8, ly=-1.6)
s.junction(98, 103.81)

# ---- V1B driver stage (unbypassed cathode carries the feedback) --------
t1b = s.triode("V1B", "12AX7", 124, 100, unit=1)
s.wire(108, 100, t1b["g"][0], 100)      # short wire lead before grid pin
s.wire(124, 107.62, 124, 110)
s.junction(124, 110)
s.sym("R", "R7", "1.5k", 124, 113.81)
s.gnd(124, 117.62)
# Negative feedback R12 (22k) from speaker line into V1B cathode
s.wire(124, 110, 136, 110)
s.sym("R", "R12", "22k", 136, 113.81, rot=180)
s.wire(136, 117.62, 136, 120.16)
s.glabel("SPKR", 136, 120.16, 270)
s.plate_load("R6", "100k", t1b["p"], "B+3")

# ---- coupling C5 -> 6V6GT grid -----------------------------------------
s.wire(124, 88.9, 138, 88.9)
s.junction(124, 88.9)
c5l, c5r = s.series_h("C", "C5", ".02u 400V", 142, 88.9)
s.wire(138, 88.9, c5l, 88.9)
s.wire(c5r, 88.9, 152, 88.9)
s.wire(152, 88.9, 152, 100)

# ---- 6V6GT output stage ------------------------------------------------
p6 = s.pentode("V2", "6V6GT", 168, 100)
s.wire(152, 100, p6["g1"][0], 100)      # short wire lead before g1 pin
s.junction(152, 100)
s.sym("R", "R8", "220k", 152, 103.81)   # grid leak
s.gnd(152, 107.62)
s.wire(168, 106.985, 168, 110)
s.shunt_rc("R9", "470 1W", "C6", "25u", 168, 110)
# Screen -> B+2
s.wire(p6["g2"][0], p6["g2"][1], 180, p6["g2"][1])
s.wire(180, p6["g2"][1], 180, 106)
s.glabel("B+2", 180, 106, 270)
# Plate -> OT primary
s.wire(168, 91.745, 168, 86)
s.wire(168, 86, 195.11, 86)

# ---- output transformer T2 (125A2A, single-ended) ----------------------
ot = s.ot_se("T2", "125A2A", 204, 90)
s.wire(195.11, 86, ot["pri_p"][0], ot["pri_p"][1])
s.wire(ot["pri_b"][0], ot["pri_b"][1], 192, ot["pri_b"][1])
s.wire(192, ot["pri_b"][1], 192, 98)
s.glabel("B+1", 192, 98, 270)
s.wire(ot["sec_h"][0], ot["sec_h"][1], 218, ot["sec_h"][1])
s.glabel("SPKR", 218, ot["sec_h"][1], 0)
s.wire(ot["sec_c"][0], ot["sec_c"][1], 218, ot["sec_c"][1])
s.gnd(218, ot["sec_c"][1], 0)

# ---- power supply: T1 (125P1A), 5Y3GT full-wave ------------------------
s.note(
    "Single-ended 6V6GT; blend tone control + speaker-to-V1B-cathode feedback. "
    "Not drawn: 6.3 V heaters and pilot lamp, the 5 V rectifier filament "
    "winding, the speaker and its jack. The parts list names them."
)
s.note(
    "The source drawing prints no pin numbers. The 6V6GT and 5Y3GT numbers are "
    "those tubes' standard connections; which 12AX7 half serves which stage "
    "follows the 5F2-A layout."
)
s.glabel("MAINS A", 20, 168.92, 180)
s.wire(20, 168.92, 24, 168.92)
ls, rs = s.switch("S1", "SPST", 34, 168.92)
s.wire(24, 168.92, ls, 168.92)
t1 = s.pt("T1", "125P1A", 64, 174)
s.wire(rs, 168.92, t1["pri1"][0], 168.92)

s.glabel("MAINS B", 20, 179.08, 180)
s.wire(20, 179.08, 24, 179.08)
lf, rf = s.fuse("F1", "3/4A", 34, 179.08)
s.wire(24, 179.08, lf, 179.08)
s.wire(rf, 179.08, t1["pri2"][0], 179.08)

# 0.05 uF 600 V mains line cap C11 on transformer side of fuse to ground
s.junction(48, 179.08)
s.wire(48, 179.08, 48, 182.19)
s.sym("C", "C11", ".05u 600V", 48, 186, lx=-11.5)
s.gnd(48, 189.81)

for pin, label in [("ht_a", "HT_A"), ("ht_ct", "GND"), ("ht_b", "HT_B")]:
    px, py = t1[pin]
    s.wire(px, py, px + 6, py)
    s.glabel(label, px + 6, py, 0)

for x, ref, ht in [(102, "V3A", "HT_A"), (116, "V3B", "HT_B")]:
    s.glabel(ht, x, 153, 90)
    s.wire(x, 153, x, 156.38)
    s.diode_tube(ref, "5Y3GT", x, 164, lx=(-11.4 if ref == "V3A" else 6.0))
    s.wire(x, 171.62, x, 174)

s.wire(102, 174, 164.38, 174)
s.junction(116, 174)

# B+1: two 16u 450V caps in parallel
s.junction(130, 174)
s.sym("C", "C7", "16u 450V", 130, 177.81)
s.gnd(130, 181.62)
s.junction(144, 174)
s.sym("C", "C8", "16u 450V", 144, 177.81)
s.gnd(144, 181.62)
s.glabel("B+1", 154, 166, 90)
s.wire(154, 166, 154, 174)
s.junction(154, 174)

# 10k 1W dropper -> B+2 (8u 450V)
l1, r1 = s.series_h("R", "R10", "10k 1W", 168.19, 174)
s.wire(164.38, 174, l1, 174)
s.wire(r1, 174, 198, 174)
s.junction(180, 174)
s.glabel("B+2", 180, 166, 90)
s.wire(180, 166, 180, 174)
s.junction(188, 174)
s.sym("C", "C9", "8u 450V", 188, 177.81)
s.gnd(188, 181.62)

# 22k dropper -> B+3 (8u 450V)
l2, r2 = s.series_h("R", "R11", "22k", 206, 174)
s.wire(198, 174, l2, 174)
s.wire(r2, 174, 224, 174)
s.junction(218, 174)
s.glabel("B+3", 218, 166, 90)
s.wire(218, 166, 218, 174)
s.sym("C", "C10", "8u 450V", 224, 177.81)
s.gnd(224, 181.62)

s.write(OUT)
print(f"wrote {OUT}")
