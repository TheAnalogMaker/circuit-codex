#!/usr/bin/env python3
"""Generate amps/5b2/schematic.kicad_sch from the stage-template library.

Values and topology per the published Fender "FENDER PRINCETON AMP" schematic
(CBS-era Santa Ana reprint, indexed across archives as Model 5B2; see
amps/5b2/meta.yaml). Redrawn from circuit facts — never a trace of a factory
drawing.

The factory sheet prints NO DC voltages and NO tube pin numbers; pin unit
assignments here follow standard octal basings (6SL7GT 8BD, 6V6GT 7AC, 5Y3GT
5T), and choosing unit 1 for V1A and unit 2 for V1B is our own. So is the
direction of both controls: pin 1 is the clockwise end, which is loud on the
Volume pot and bright on the Tone pot.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "5b2" / "schematic.kicad_sch"
s = Sch()

Y = 100.0

# ---- inputs: two switched jacks, 50k series mixers, C1 (.01u) + 5M leak -
# Each jack's normalling contact grounds its own tip when unplugged.
for ref, name, rr, y in (("J1", "input 1", "R1", 92.0), ("J2", "input 2", "R2", 108.0)):
    j = s.jack_sw(ref, name, 8.0, y + 2.54, mirror=True, lx=-17.0, ly=-0.8)
    cx, sy = j["sleeve"]
    s.wire(cx, j["norm"][1], cx + 2.5, j["norm"][1])
    s.wire(cx + 2.5, j["norm"][1], cx + 2.5, sy)
    s.wire(cx, sy, cx + 2.5, sy)
    s.gnd(cx + 2.5, sy, 0)
    left, right = s.series_h("R", rr, "50k", 28.0, y)
    s.wire(cx, y, left, y)
    s.wire(right, y, 38.0, y)

# Vertical mixing bus collects both jacks; tap center at Y into C1
s.wire(38.0, 92.0, 38.0, 108.0)
s.junction(38.0, Y)

c1l, c1r = s.series_h("C", "C1", ".01u", 46.0, Y)
s.wire(38.0, Y, c1l, Y)
s.wire(c1r, Y, 55.0, Y)

# 5M grid leak on V1A grid to ground
s.junction(55.0, Y)
s.sym("R", "R3", "5M", 55.0, Y + 3.81, lx=-8.2)
s.gnd(55.0, Y + 7.62)

# ---- V1A input stage (6SL7GT, grid-leak bias, cathode grounded directly)
# Sheet prints no pin numbers; we assign V1A to 8BD unit 1 (pins 4-5-6).
t1a = s.triode("V1A", "6SL7GT", 70.0, Y, unit=1)
s.wire(55.0, Y, t1a["g"][0], Y)
s.wire(70.0, t1a["k"][1], 70.0, 112.0)
s.gnd(70.0, 112.0)
s.plate_load("R4", "250k", t1a["p"], "B+3")

# ---- coupling C2 (.01u) -> Volume (VR1 1M) & single-knob Tone blend -----
# C2 feeds VR1 top lug and VR2 wiper. VR1 wiper feeds V1B grid directly.
# VR2 bright end feeds C3 (500p) to V1B grid; VR2 dark end feeds C4 (.01u) to GND.
s.wire(70.0, 88.9, 80.0, 88.9)
s.junction(70.0, 88.9)
c2l, c2r = s.series_h("C", "C2", ".01u", 85.0, 88.9)
s.wire(80.0, 88.9, c2l, 88.9)
s.wire(c2r, 88.9, 96.0, 88.9)
s.junction(96.0, 88.9)

# Volume pot VR1 (1M): top from C2 node, bottom to GND, wiper straight to V1B grid
s.wire(96.0, 88.9, 96.0, 96.19)
s.sym("POT", "VR1", "1M vol", 96.0, Y, lx=-11.8, ly=-1.2)
s.wire(96.0, 103.81, 96.0, 110.0)
s.gnd(96.0, 110.0)

# Tone pot VR2 (1M, rot 180: wiper on the left from the C2 node, pin 3 on top,
# pin 1 = clockwise = bright end below)
vr2x, vr2y = 122.0, 80.0
s.wire(96.0, 88.9, 109.0, 88.9)
s.wire(109.0, 88.9, 109.0, vr2y)
s.wire(109.0, vr2y, vr2x - 5.08, vr2y)
s.sym("POT", "VR2", "1M tone", vr2x, vr2y, rot=180, lx=3.2, ly=-1.2)

# VR2 dark end (pin 3, top) -> C4 (.01u) -> GND (routed cleanly right of VR2, above V1B grid)
s.wire(vr2x, vr2y - 3.81, vr2x, 72.0)
s.wire(vr2x, 72.0, 140.0, 72.0)
s.wire(140.0, 72.0, 140.0, 76.19)
s.sym("C", "C4", ".01u", 140.0, 80.0, lx=2.6, ly=-0.8)
s.wire(140.0, 83.81, 140.0, 88.0)
s.gnd(140.0, 88.0)

# VR2 bright end (pin 1, bottom) -> C3 (500p) -> VR1 wiper / V1B grid bus
s.wire(vr2x, vr2y + 3.81, vr2x, 87.19)
s.sym("C", "C3", "500p", vr2x, 91.0, lx=-10.2, ly=-0.8)
s.wire(vr2x, 94.81, vr2x, Y)
s.junction(vr2x, Y)

# ---- V1B driver stage (6SL7GT, unbypassed 5k cathode, no NFB) ----------
# Sheet prints no pin numbers; we assign V1B to 8BD unit 2 (pins 1-2-3).
t1b = s.triode("V1B", "6SL7GT", 162.0, Y, unit=2)
s.wire(96.0 + 5.08, Y, t1b["g"][0], Y)
s.wire(162.0, t1b["k"][1], 162.0, 110.0)
s.sym("R", "R6", "5k", 162.0, 113.81)
s.gnd(162.0, 117.62)
s.plate_load("R5", "250k", t1b["p"], "B+3")

# ---- coupling C5 (.01u) + R7 (1.5M, printed 1½ Meg.) -> V2 6V6GT -------
s.wire(162.0, 88.9, 174.0, 88.9)
s.junction(162.0, 88.9)
c5l, c5r = s.series_h("C", "C5", ".01u", 179.0, 88.9)
s.wire(174.0, 88.9, c5l, 88.9)
s.wire(c5r, 88.9, 190.0, 88.9)
s.wire(190.0, 88.9, 190.0, Y)

s.junction(190.0, Y)
s.sym("R", "R7", "1.5M", 190.0, Y + 3.81, lx=-9.8)
s.gnd(190.0, Y + 7.62)

p6 = s.pentode("V2", "6V6GT", 204.0, Y)
s.wire(190.0, Y, p6["g1"][0], Y)
# cathode: 500 ohm bypassed by 25u
s.wire(204.0, p6["k"][1], 204.0, 110.0)
s.shunt_rc("R8", "500", "C6", "25u", 204.0, 110.0)
# screen -> B+3 (shared with both 6SL7GT plates per factory sheet)
s.wire(p6["g2"][0], p6["g2"][1], 216.0, p6["g2"][1])
s.wire(216.0, p6["g2"][1], 216.0, 105.0)
s.glabel("B+3", 216.0, 105.0, 270)
# plate -> OT #7765 primary
s.wire(204.0, p6["p"][1], 204.0, 85.0)
s.wire(204.0, 85.0, 230.11, 85.0)

# ---- output transformer #7765 (single-ended; hardwired speaker) ---------
s.sym("OT_SE", "T2", "#7765", 239.0, 90.0)
s.wire(230.11, 85.0, 230.11, 87.46)      # 6V6GT plate -> PRI_P
s.wire(230.11, 92.54, 226.0, 92.54)      # PRI_B -> B+2
s.wire(226.0, 92.54, 226.0, 97.0)
s.glabel("B+2", 226.0, 97.0, 270)
# Secondary wired directly to speaker voice coil (item 16): no jack and no ground printed
s.wire(247.89, 87.46, 256.0, 87.46)
s.glabel("SPKR A", 256.0, 87.46, 0)
s.wire(247.89, 92.54, 256.0, 92.54)
s.glabel("SPKR B", 256.0, 92.54, 0)
s.text("Speaker (item 16, hardwired)", 252.0, 79.0, 1.27)

# ---- power supply (#6500 PT, 5Y3GT full-wave, 3x 8u, 500 + 50k) ---------
s.note("Power supply — #6500 PT (110 V AC primary, 2 A fuse on upper lead, AC switch on Tone control in lower lead), 5Y3GT full-wave, three 8 µF · 450 V filters, 500 Ω and 50 kΩ droppers. B+2 feeds OT #7765 primary; B+3 feeds both the 6V6GT screen and both 6SL7GT plate loads. Not drawn: the rectifier filament winding and the 6.3 V heater winding (one 6.3 V leg grounded). No pilot lamp or line capacitor appears on the factory sheet.")
s.note("Unprinted specifications & quirks — the factory 'FENDER PRINCETON AMP' sheet prints no '5B2' code, no date, no DC voltages, no tube pin numbers, no resistor wattages, no pot tapers, no HT voltage, no OT impedance and no speaker size/impedance. Pin basings (6SL7GT 8BD, 6V6GT 7AC, 5Y3GT 5T) and our choice of V1A=unit 1 / V1B=unit 2 are ours, and so is the direction of both controls (clockwise = louder, brighter). R7 (item 7) is printed '1½ Meg.' (1.5 MΩ); the ¼ of item 3 (R4, R5) and the blotted item number 9 at R10 are probable readings. Blue voltages in parentheses are simulated from an assumed 340 V reservoir, not factory figures.")

pt = s.pt("T1", "#6500", 66.0, 162.0)
s.glabel("110V A", 14.0, pt["pri1"][1], 180)
fl, fr = s.fuse("F1", "2 A", 36.0, pt["pri1"][1], lx=-2.8, ly=-5.5)
s.wire(14.0, pt["pri1"][1], fl, pt["pri1"][1])
s.wire(fr, pt["pri1"][1], *pt["pri1"])

s.glabel("110V B", 14.0, pt["pri2"][1], 180)
sl, sr = s.switch("SW1", "AC switch", 36.0, pt["pri2"][1], lx=-5.2, ly=-5.5)
s.wire(14.0, pt["pri2"][1], sl, pt["pri2"][1])
s.wire(sr, pt["pri2"][1], *pt["pri2"])

# HT secondary (jog HT_B down so HT_CT ground has full clearance)
s.wire(*pt["ht_a"], 86.0, pt["ht_a"][1])
s.glabel("HT_A", 86.0, pt["ht_a"][1], 0)
s.wire(*pt["ht_ct"], 82.0, pt["ht_ct"][1])
s.wire(82.0, pt["ht_ct"][1], 82.0, 166.0)
s.gnd(82.0, 166.0)
s.wire(*pt["ht_b"], 78.0, pt["ht_b"][1])
s.wire(78.0, pt["ht_b"][1], 78.0, 174.0)
s.wire(78.0, 174.0, 86.0, 174.0)
s.glabel("HT_B", 86.0, 174.0, 0)

# 5Y3GT full-wave rectifier (V3A unit 2, V3B unit 1)
for x, ref, ht, lx, u in [
    (112.0, "V3A", "HT_A", -11.4, 2),
    (128.0, "V3B", "HT_B",   6.0, 1),
]:
    s.glabel(ht, x, 149.0, 90)
    s.wire(x, 149.0, x, 154.38)
    s.diode_tube(ref, "5Y3GT", x, 162.0, lx=lx, unit=u)
    s.wire(x, 169.62, x, 174.0)
s.wire(112.0, 174.0, 148.0, 174.0)
s.junction(128.0, 174.0)

# B+1 (assumed 340 V): first 8u filter cap
s.junction(148.0, 174.0)
s.sym("C", "C7", "8u", 148.0, 177.81)
s.gnd(148.0, 181.62)
s.glabel("B+1", 148.0, 166.0, 90)
s.wire(148.0, 166.0, 148.0, 174.0)

# 500 ohm dropper (R9) -> B+2: second 8u filter cap
l1, r1 = s.series_h("R", "R9", "500", 168.0, 174.0)
s.wire(148.0, 174.0, l1, 174.0)
s.wire(r1, 174.0, 188.0, 174.0)
s.junction(188.0, 174.0)
s.sym("C", "C8", "8u", 188.0, 177.81)
s.gnd(188.0, 181.62)
s.glabel("B+2", 188.0, 166.0, 90)
s.wire(188.0, 166.0, 188.0, 174.0)

# 50k dropper (R10) -> B+3: third 8u filter cap
l2, r2 = s.series_h("R", "R10", "50k", 208.0, 174.0)
s.wire(188.0, 174.0, l2, 174.0)
s.wire(r2, 174.0, 228.0, 174.0)
s.junction(228.0, 174.0)
s.sym("C", "C9", "8u", 228.0, 177.81)
s.gnd(228.0, 181.62)
s.glabel("B+3", 228.0, 166.0, 90)
s.wire(228.0, 166.0, 228.0, 174.0)

s.write(OUT, [
    "Single-ended 6V6GT; grid-leak 6SL7GT input (5 MΩ, grounded cathode); single-knob tone blend; 50 kΩ shared screen/preamp dropper; no NFB.",
])
print(f"wrote {OUT}")
