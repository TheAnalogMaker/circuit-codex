#!/usr/bin/env python3
"""Generate amps/5f2a/schematic.kicad_sch from the stage-template library.

Values per the published 5F2-A (K-EG) drawing (see amps/5f2a/meta.yaml).
The 5F2-A is the tweed Champ signal path plus a single tone control and a
speaker-to-cathode feedback loop around the driver stage.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "5f2a" / "schematic.kicad_sch"
s = Sch()

# ---- input: two switched jacks, 68k resistors, shared 1M leak ------------
# Both contacts as the K-EG schematic page draws them (crop (0,800)-(1200,2500)):
# jack 2's rests on jack 1's tip and jack 1's on ground. The layout page draws the
# same lead from jack 2 to jack 1's tip but leaves jack 1's switch lug bare.
j2 = s.jack_sw("J2", "input 2", 18, 93.46, mirror=True, lx=-8.5, ly=-7.0)
j1 = s.jack_sw("J1", "input 1", 18, 106.54, mirror=True, lx=-8.5, ly=-7.0)
for j in (j2, j1):
    sx, sy = j["sleeve"]
    s.wire(sx, sy, 26, sy)
    s.wire(26, sy, 26, sy + 2.5)
    s.gnd(26, sy + 2.5)
for j, ref in ((j2, "R2"), (j1, "R1")):
    jy = j["tip"][1]
    s.wire(j["tip"][0], jy, 30, jy)
    l, r = s.series_h("R", ref, "68k", 36.5, jy)
    s.wire(30, jy, l, jy)
    s.wire(r, jy, 44, jy)
    s.wire(44, jy, 44, 100)
s.junction(44, 100)
# 1M grid leak R3 at JACK 1, tip node to ground: the jack side of the 68k, as
# the factory sheet draws it (and as the board mounts it).
y1 = j1["tip"][1]
s.junction(30, y1)
s.sym("R", "R3", "1M", 30, y1 + 3.81, lx=2.2, ly=0.0)
s.gnd(30, y1 + 7.62)
nx, ny = j2["norm"]
s.wire(nx, ny, 30, ny)
s.wire(30, ny, 30, y1)
nx, ny = j1["norm"]
s.wire(nx, ny, 26, ny)
s.wire(26, ny, 26, j1["sleeve"][1])
s.junction(26, j1["sleeve"][1])

# ---- V1A input stage ----------------------------------------------------
# The factory layout wires the input stage to this socket's pins 1-2-3 and the
# driver to 6-7-8 (its pin 4-5 strap and grounded pin 9 identify the dots). So
# V1A is the valve's unit 2 and V1B its unit 1.
t1a = s.triode("V1A", "12AX7", 62, 100, unit=2)
s.wire(44, 100, t1a["g"][0], 100)     # grid tee -> V1A grid
# cathode 1.5k bypassed by 25u
s.wire(62, 107.62, 62, 110)
s.shunt_rc("R5", "1.5k", "C1", "25u", 62, 110)
# plate load 100k -> B+3
s.plate_load("R4", "100k", t1a["p"], "B+3")

# ---- coupling C2 -> tone/volume network ---------------------------------
s.wire(62, 88.9, 74, 88.9)
s.junction(62, 88.9)
cl, cr = s.series_h("C", "C2", ".02u", 77.81, 88.9)
s.wire(74, 88.9, cl, 88.9)
s.wire(cr, 88.9, 84, 88.9)
s.wire(84, 88.9, 84, 100)             # down into node X

# volume pot VR1: top = X, bottom = gnd, wiper -> node Y (V1B grid)
# label set to the left, clear of the tone caps hung off its wiper wire
s.sym("POT", "VR1", "1M vol", 84, 103.81, lx=-10.4, ly=-1.2)
s.wire(84, 107.62, 84, 110)
s.gnd(84, 110)
s.wire(89.08, 103.81, 102, 103.81)
s.wire(102, 103.81, 102, 100)         # wiper -> Y

# tone, as both K-EG pages draw it: node X feeds the Tone pot's WIPER; one
# track end returns through C3 (.005) to ground, the other through C4 (500p)
# to the volume wiper (Y). The schematic page (crop (1500,850)-(2100,1750))
# arrows X into the pot's side; the layout page (crop (1900,620)-(3250,1300))
# lands the coupler lead and the arc from the Tone pot's middle lug on the
# Volume pot's right lug, the .005 on the Tone pot's left lug and the .0005
# from its right lug to the Volume pot's middle lug. rot 180 puts the wiper
# on the left (from X), lug 3 on top (C3) and lug 1 below (C4).
s.wire(84, 92.38, 86.92, 92.38)       # X -> tone wiper
s.junction(84, 92.38)
s.sym("POT", "VR2", "1M tone", 92, 92.38, rot=180, lx=3.2, ly=-1.2)
s.sym("C", "C3", ".005u", 92, 84.76, lx=2.8, ly=-1.6)   # lug 3 -> C3 -> gnd
s.gnd(92, 80.95, 90)
s.sym("C", "C4", "500p", 92, 100, lx=2.8, ly=-1.6)      # lug 1 -> C4 -> Y
s.junction(92, 103.81)

# ---- V1B driver stage (unbypassed cathode carries the feedback) ---------
t1b = s.triode("V1B", "12AX7", 110, 100, unit=1)
s.wire(102, 100, t1b["g"][0], 100)    # Y -> V1B grid (102.38,100)
# cathode 1.5k, UNbypassed
s.wire(110, 107.62, 110, 110)
s.junction(110, 110)
s.sym("R", "R7", "1.5k", 110, 113.81)
s.gnd(110, 117.62)
# negative feedback R12 (22k) from the speaker into this cathode
s.wire(110, 110, 122, 110)
s.sym("R", "R12", "22k", 122, 113.81, rot=180)   # stands beside R7
s.wire(122, 117.62, 122, 120.16)
s.glabel("SPKR", 122, 120.16, 270)
# plate load 100k -> B+3
s.plate_load("R6", "100k", t1b["p"], "B+3")

# ---- coupling C5 -> 6V6 grid --------------------------------------------
s.wire(110, 88.9, 122, 88.9)
s.junction(110, 88.9)
c5l, c5r = s.series_h("C", "C5", ".02u", 127, 88.9)
s.wire(122, 88.9, c5l, 88.9)
s.wire(c5r, 88.9, 138, 88.9)
s.wire(138, 88.9, 138, 100)

# ---- 6V6GT output stage -------------------------------------------------
p6 = s.pentode("V2", "6V6GT", 148, 100)
s.wire(138, 100, p6["g1"][0], 100)    # -> grid1 (140.38,100)
s.junction(138, 100)
s.sym("R", "R8", "220k", 138, 103.81)  # grid leak
s.gnd(138, 107.62)
# cathode 470/1W bypassed by 25u
s.wire(148, 106.985, 148, 110)
s.shunt_rc("R9", "470 1W", "C6", "25u", 148, 110)
# screen -> B+2
s.wire(p6["g2"][0], p6["g2"][1], 158, p6["g2"][1])
s.wire(158, p6["g2"][1], 158, 104)
s.glabel("B+2", 158, 104, 270)
# plate -> OT primary
s.wire(148, 91.745, 148, 86)
s.wire(148, 86, 173.11, 86)

# ---- output transformer (single-ended) ----------------------------------
s.sym("OT_SE", "T2", "SE 5k:8", 182, 90)
s.wire(173.11, 86, 173.11, 87.46)     # 6V6 plate -> PRI_P
s.wire(173.11, 92.54, 170, 92.54)     # PRI_B -> B+1
s.wire(170, 92.54, 170, 96)
s.glabel("B+1", 170, 96, 270)
s.wire(190.89, 87.46, 195, 87.46)     # SEC_H -> speaker (+ feedback tap)
s.glabel("SPKR", 195, 87.46, 0)
s.wire(190.89, 92.54, 195, 92.54)     # SEC_C -> gnd
s.glabel("GND", 195, 92.54, 0)

# ---- power supply -------------------------------------------------------
s.note('Power supply: 66079 power transformer, 5Y3GT full-wave rectifier. Not drawn: the transformer itself, whose HT centre tap goes to ground and whose separate 5 V winding heats the 5Y3GT; the 6.3 V heaters and pilot light; the 3/4 A fuse in one mains lead and the on-off switch in the other.')
s.note('The output transformer is part 265. The drawing prints no impedance: 5 kΩ to 8 Ω is a typical figure for one 6V6, chosen by this site.')
# 0.05 uF line cap (C11) to chassis, from the transformer side of the fuse. The
# switch is in the other mains lead.
s.glabel("AC", 32, 156, 90)
s.wire(32, 156, 32, 159)
s.sym("C", "C11", ".05u", 32, 162.81)
s.gnd(32, 166.62)

for x, ref, ht in [(52, "V3A", "HT_A"), (64.7, "V3B", "HT_B")]:
    s.glabel(ht, x, 153, 90)
    s.wire(x, 153, x, 156.38)
    s.diode_tube(ref, "5Y3GT", x, 164, lx=(-11.4 if ref == "V3A" else 6.0))
    s.wire(x, 171.62, x, 174)
s.wire(52, 174, 111, 174)
s.junction(64.7, 174)
# B+1 first node: two 16u caps in parallel
s.junction(77, 174)
s.sym("C", "C7", "16u", 77, 177.81)
s.gnd(77, 181.62)
s.junction(91, 174)
s.sym("C", "C8", "16u", 91, 177.81)
s.gnd(91, 181.62)
s.glabel("B+1", 100, 168, 90)
s.wire(100, 168, 100, 174)
s.junction(100, 174)
l, r = s.series_h("R", "R10", "10k 1W", 114.81, 174)
s.junction(124, 174)
s.glabel("B+2", 124, 168, 90)
s.wire(124, 168, 124, 174)
s.junction(129, 174)
s.sym("C", "C9", "8u", 129, 177.81)
s.gnd(129, 181.62)
l2, r2 = s.series_h("R", "R11", "22k", 142, 174)
s.wire(r, 174, l2, 174)       # R10 foot -> R11 head; `115` stopped 0.30 mm short
s.wire(r2, 174, 157, 174)
s.junction(152, 174)
s.glabel("B+3", 152, 168, 90)
s.wire(152, 168, 152, 174)
s.sym("C", "C10", "8u", 157, 177.81)
s.gnd(157, 181.62)

s.write(OUT, [
    "Single-ended 6V6 with a tone control and feedback from the speaker to V1B's cathode. The jack contacts are shown with nothing plugged in.",
])
print(f"wrote {OUT}")
