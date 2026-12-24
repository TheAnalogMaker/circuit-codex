#!/usr/bin/env python3
"""Generate amps/5e2/schematic.kicad_sch from the stage-template library.

Values and topology per Fender "Princeton" Model 5E2 (drawing code E-EE,
schematic and layout sheets — see amps/5e2/meta.yaml). Redrawn from circuit
facts; never traced from a factory drawing.

Key E-EE details captured here:
- Two switched input jacks, contacts drawn, with 1M leak R3 at jack 1's tip
  (jack side of R1).
- 12AX7 socket pins per E-EE layout: V1A = pins 1-2-3 (unit 2), V1B = pins
  6-7-8 (unit 1).
- Pre-volume tone network (identical on both E-EE pages):
    * C2 (500p) from V1A plate -> VR2 (250k tone) top lug
    * C4 (.005u) from VR2 bottom lug -> GND
    * C3 (.02u) -> R6 (100k) -> VOL_TOP junction
    * VR2 wiper -> VOL_TOP junction
    * VR1 (1M vol) top = VOL_TOP, bottom = GND, wiper -> V1B grid
- 6V6GT grid leak R9 = 220k per schematic (layout prints 270k; noted).
- Choke-filtered B+ supply: 3x 8u/450V, choke L1 (+320 -> +305 V), 22k dropper
  R11 (+305 -> +260 V). 6V6GT plate (via OT) and screen both on B+2 (+305 V).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "5e2" / "schematic.kicad_sch"
s = Sch()

Y = 100.0   # main signal row

# ---- input: two switched jacks, 68k stoppers, 1M leak at jack 1's tip ----
# Both E-EE pages draw both shunt contacts: jack 1's to ground, jack 2's to
# jack 1's tip.
JX = 14.0         # jack centres (mirrored: contacts face right)
CX = JX + 5.08    # jack contact column
j1 = s.jack_sw("J1", "input 1", JX, 96.54, mirror=True, lx=-17.0, ly=-0.8)
j2 = s.jack_sw("J2", "input 2", JX, 108.54, mirror=True, lx=-17.0, ly=-0.8)
s.wire(CX, j1["norm"][1], CX + 2.5, j1["norm"][1])
s.wire(CX + 2.5, j1["norm"][1], CX + 2.5, j1["sleeve"][1])
s.wire(CX, j1["sleeve"][1], CX + 2.5, j1["sleeve"][1])
s.gnd(CX + 2.5, j1["sleeve"][1], 0)
s.wire(CX, j2["norm"][1], 29, j2["norm"][1])
s.wire(29, j2["norm"][1], 29, 94.0)
s.junction(29, 94.0)
s.wire(CX, j2["sleeve"][1], CX + 2.5, j2["sleeve"][1])
s.gnd(CX + 2.5, j2["sleeve"][1], 0)

# 1M grid leak R3 stands at jack 1's tip (jack side of R1), as both E-EE pages draw it
s.junction(34, 94.0)
s.wire(34, 94.0, 34, 90.0)
s.sym("R", "R3", "1M", 34, 86.19, lx=-7.4, ly=-0.8)
s.gnd(34, 82.38, 90)

# 68k grid stoppers meeting at the V1A grid bus (x=54)
l1, r1 = s.series_h("R", "R1", "68k", 44, 94.0)
s.wire(CX, 94.0, l1, 94.0)
s.wire(r1, 94.0, 54, 94.0)

l2, r2 = s.series_h("R", "R2", "68k", 44, 106.0)
s.wire(CX, 106.0, l2, 106.0)
s.wire(r2, 106.0, 54, 106.0)

s.wire(54, 94.0, 54, 106.0)
s.junction(54, Y)

# ---- V1A input stage (pins 1-2-3 = unit 2 per E-EE layout) --------------
v1a = s.triode("V1A", "12AX7", 70, Y, unit=2)
s.wire(54, Y, v1a["g"][0], Y)           # short wire lead before grid pin
s.wire(70, v1a["k"][1], 70, Y + 11)
s.shunt_rc("R5", "1.5k", "C1", "25u", 70, Y + 11)
s.plate_load("R4", "100k", v1a["p"], "B+3")

# ---- tone and volume network (exact E-EE p1 & p2 wiring) ----------------
# Plate stub meets at y = 88.9; two AC-coupled branches leave V1A plate:
#   1. Upper branch: C3 (.02u) -> R6 (100k) -> VOL_TOP (x=122, y=88.9 -> 100)
#   2. Lower branch: C2 (500p) -> VR2 (250k tone) top; bottom -> C4 (.005u) -> GND
#   VR2 wiper -> VOL_TOP; VR1 (1M vol) top = VOL_TOP, bottom = GND, wiper -> V1B grid
PY = v1a["p"][1] - 3.48                 # 88.9
s.junction(70, PY)

# Upper branch: C3 (.02u) -> R6 (100k) -> VOL_TOP
c3l, c3r = s.series_h("C", "C3", ".02u", 96, PY)
s.wire(70, PY, c3l, PY)
r6l, r6r = s.series_h("R", "R6", "100k", 112, PY)
s.wire(c3r, PY, r6l, PY)
s.wire(r6r, PY, 122, PY)
s.wire(122, PY, 122, 100)               # down into VOL_TOP (VR1 top)

# Lower branch off plate stub: C2 (500p) -> VR2 (250k tone) -> C4 (.005u) -> GND
TX = 86.0
s.junction(TX, PY)
s.wire(TX, PY, TX, 93.19)
s.sym("C", "C2", "500p", TX, 97.0, lx=-9.8, ly=-0.6)
s.wire(TX, 100.81, TX, 104.0)
s.wire(TX, 104.0, 96, 104.0)
s.wire(96, 104.0, 96, 104.0)            # clean elbow
s.sym("POT", "VR2", "250k tone", 96, 107.81, lx=-13.8, ly=-0.8)
# VR2 bottom lug -> C4 (.005u) -> GND
s.wire(96, 111.62, 96, 114.5)
s.sym("C", "C4", ".005u", 96, 118.31, lx=2.6, ly=-0.6)
s.gnd(96, 122.12)
# VR2 wiper -> VOL_TOP (122, 100)
s.wire(101.08, 107.81, 114, 107.81)
s.wire(114, 107.81, 114, 98)
s.wire(114, 98, 122, 98)
s.junction(122, 98)

# VR1 (1M vol): top at (122, 100), bottom grounded, wiper -> V1B grid (y=100? offset down!)
# Place VR1 top at (122, 100) so wiper is at (127.08, 103.81) -> wire up to V1B grid at y=100
s.sym("POT", "VR1", "1M vol", 122, 103.81, lx=2.6, ly=2.8)
s.wire(122, 107.62, 122, 111.5)
s.gnd(122, 111.5)
s.wire(127.08, 103.81, 134, 103.81)
s.wire(134, 103.81, 134, Y)

# ---- V1B driver stage (pins 6-7-8 = unit 1; unbypassed cathode + NFB) ---
v1b = s.triode("V1B", "12AX7", 146, Y, unit=1)
s.wire(134, Y, v1b["g"][0], Y)          # short wire lead before grid pin
# cathode 1.5k, UNbypassed
s.wire(146, v1b["k"][1], 146, Y + 11)
s.junction(146, Y + 11)
s.sym("R", "R8", "1.5k", 146, Y + 14.81, lx=-9.0, ly=-0.6)
s.gnd(146, Y + 18.62)
# negative feedback R12 (22k) from the speaker into V1B's cathode
s.wire(146, Y + 11, 160, Y + 11)
s.sym("R", "R12", "22k NFB", 160, Y + 14.81, lx=2.6, ly=-0.6)
s.wire(160, Y + 18.62, 160, Y + 21.5)
s.glabel("SPKR", 160, Y + 21.5, 270)
# plate load 100k -> B+3
s.plate_load("R7", "100k", v1b["p"], "B+3")

# ---- coupling C5 -> 6V6GT grid ------------------------------------------
s.wire(146, PY, 160, PY)
s.junction(146, PY)
c5l, c5r = s.series_h("C", "C5", ".02u", 166, PY)
s.wire(160, PY, c5l, PY)
s.wire(c5r, PY, 178, PY)
s.wire(178, PY, 178, Y)
s.junction(178, Y)
# R9 grid leak: 220k per E-EE schematic (layout prints 270k)
s.sym("R", "R9", "220k", 178, Y + 3.81, lx=-9.6, ly=-0.6)
s.gnd(178, Y + 7.62)

# ---- V2 6V6GT single-ended output ---------------------------------------
v2 = s.pentode("V2", "6V6GT", 192, Y)
s.wire(178, Y, v2["g1"][0], Y)          # short wire lead before grid pin
# screen -> B+2 (same post-choke node as OT primary B+)
s.wire(v2["g2"][0], v2["g2"][1], 204, v2["g2"][1])
s.glabel("B+2", 204, v2["g2"][1], 0)
# cathode 470 bypassed by 25u
s.wire(192, v2["k"][1], 192, v2["k"][1] + 3)
s.shunt_rc("R10", "470", "C6", "25u", 192, v2["k"][1] + 3)
# plate -> OT primary
s.wire(192, v2["p"][1], 192, 87.46)
s.wire(192, 87.46, 223.11, 87.46)

# ---- output transformer (single-ended) + speaker jack -------------------
s.sym("OT_SE", "T2", "SE 5k:8 (assumed)", 232, 90)
s.wire(223.11, 92.54, 219, 92.54)
s.wire(219, 92.54, 219, 96.5)
s.glabel("B+2", 219, 96.5, 270)
s.wire(240.89, 87.46, 248, 87.46)
s.junction(248, 87.46)
s.glabel("SPKR", 248, 84, 90)
s.wire(248, 84, 248, 87.46)
j3 = s.jack("J3", "1/4 in", 260, 90, lx=-4.0, ly=-6.6)
s.wire(248, 87.46, j3["tip"][0], j3["tip"][1])
s.wire(240.89, 92.54, j3["sleeve"][0], j3["sleeve"][1])
s.junction(248, 92.54)
s.gnd(248, 92.54)

# ---- power supply: AC primary, 5Y3GT, choke, 3x 8u/450V, 22k dropper ----
s.caption("Power supply — 5Y3GT full-wave, choke-filtered (heaters not drawn)", 20, 146, 1.5)
s.glabel("AC A", 20, 160.92, 180)
s.wire(20, 160.92, 26, 160.92)
swl, swr = s.switch("SW1", "SPST", 40, 160.92)
s.wire(26, 160.92, swl, 160.92)

s.glabel("AC B", 20, 171.08, 180)
s.wire(20, 171.08, 26, 171.08)
fl, fr = s.fuse("F1", "2A", 40, 171.08)
s.wire(26, 171.08, fl, 171.08)

# 0.05u / 600V line cap from transformer side of fuse to chassis
s.junction(56, 171.08)
s.wire(56, 171.08, 56, 175)
s.sym("C", "C10", ".05u", 56, 178.81, lx=2.6, ly=-0.6)
s.gnd(56, 182.62)

t1 = s.pt("T1", "PT", 80, 166)
s.wire(swr, 160.92, t1["pri1"][0], 160.92)
s.wire(fr, 171.08, t1["pri2"][0], 171.08)
for pin, label in [("ht_a", "HT_A"), ("ht_ct", "GND"), ("ht_b", "HT_B")]:
    px, py = t1[pin]
    s.wire(px, py, px + 6, py)
    s.glabel(label, px + 6, py, 0)

# 5Y3GT full-wave rectifier (unit 1 = pin 6, unit 2 = pin 4)
for x, ref, ht in [(116, "V3A", "HT_A"), (130, "V3B", "HT_B")]:
    s.glabel(ht, x, 152, 90)
    s.wire(x, 152, x, 156.38)
    s.diode_tube(ref, "5Y3GT", x, 164, lx=(-11.4 if ref == "V3A" else 6.0))
    s.wire(x, 171.62, x, 174)
s.wire(116, 174, 152, 174)
s.junction(130, 174)

# B+1 (+320 V): 8u / 450V reservoir
s.junction(146, 174)
s.sym("C", "C7", "8u", 146, 177.81, lx=2.6, ly=-0.6)
s.gnd(146, 181.62)
s.wire(146, 168, 146, 174)
s.glabel("B+1", 146, 168, 90)

# Filter choke L1 (B+1 -> B+2, no inductance/DCR marked on E-EE)
cl, cr = s.choke("L1", "choke", 164, 174, lx=-4.4, ly=-6.2)
s.wire(152, 174, cl, 174)
s.wire(cr, 174, 182, 174)

# B+2 (+305 V): 8u / 450V filter cap
s.junction(182, 174)
s.sym("C", "C8", "8u", 182, 177.81, lx=2.6, ly=-0.6)
s.gnd(182, 181.62)
s.wire(182, 168, 182, 174)
s.glabel("B+2", 182, 168, 90)

# 22k dropper R11 (B+2 -> B+3)
rl, rr = s.series_h("R", "R11", "22k", 198, 174)
s.wire(182, 174, rl, 174)
s.wire(rr, 174, 214, 174)

# B+3 (+260 V): 8u / 450V filter cap
s.junction(214, 174)
s.sym("C", "C9", "8u", 214, 177.81, lx=2.6, ly=-0.6)
s.gnd(214, 181.62)
s.wire(214, 168, 214, 174)
s.glabel("B+3", 214, 168, 90)

s.write(OUT, [
    "Princeton 5E2 (E-EE): single-ended 6V6GT, pre-volume tone control, choke supply. 6.3 V heater winding, pilot lamp and 5 V rectifier winding not drawn — see notes.",
    "Grid leak R9: the schematic page prints 220K, the layout page 270 K. SW1 is on the back of VR2.",
])
print(f"wrote {OUT}")
