#!/usr/bin/env python3
"""Generate amps/5b3/schematic.kicad_sch from the stage-template library.

Values and topology per Fender "FENDER MODEL DELUXE AMP 5B3 SCHEMATIC" (page 1)
and "FENDER MODEL DELUXE AMP 5B3 LAYOUT" (page 2; see amps/5b3/meta.yaml):
three switched input jacks (two through 50 kΩ summing resistors, one direct)
into a grid-leak-biased 6SC7 dual-channel front end (5 MΩ grid leaks, shared
grounded cathode pin 6), wiper-fed 1 MΩ volume pair and 500 pF / 0.01 µF tone
blend (ganged with SW1 on page 2), common-cathode 6SC7 driver + 250 kΩ / 7 kΩ
paraphase inverter with page 2's 100 pF · 1000 V plate bridge, cathode-biased
6V6GT pair (250 Ω · 5 W, no negative feedback) feeding a push-pull output
transformer and hard-wired speaker with one secondary lead grounded, 5Y3GT
full-wave rectifier (700 V c.t. · 80 mA PT on page 2), three 20 µF · 450 V
filter caps across two 10 kΩ droppers, and page 2's 6.3 V pilot lamp.

Redrawn from circuit facts — never a trace of a factory drawing.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "5b3" / "schematic.kicad_sch"
s = Sch()

# ============================ NOTES BAND =============================
s.note("Page 1 (schematic) prints no voltages; the eleven eyelet voltages "
       "(+350/+280/+250/+18/+150/+2.1/+92/−0.9 V) come from page 2 (layout, "
       "no tolerance notice). +350 V is printed at the B+1 reservoir eyelet, "
       "not at the 6V6 plates. V1 is grid-leak biased (−0.9 V printed); the "
       "6SC7 model has no grid-current path, so the (65 V) at V1's plates is our "
       "simulation. Page 2 prints +92 V there (partly filled in; 82 is possible).")
s.note("Page 1 vs. page 2 differences: CGND follows page 1 (0.05 µF · 600 V "
       "after F1; page 2 draws 0.01 µF · 600 V on the cord side of F1 — do "
       "not build as drawn). V1 pin pairs follow page 1 (Ch 1 on pins 4/5, "
       "Ch 2 on 3/2; page 2 swaps the two identical halves). CB1 (100 pF · "
       "1000 V across V2 pins 2–5) and pilot lamp PL1 appear on page 2 only; "
       "T2, speaker, 6V6 plate wires and RK66's 5 W rating appear on page 1 only.")
s.note("SW1 is ganged to VR3 on page 2 (\"1 MEG SWITCH\"). Omitted: 5 V "
       "rectifier winding, 6.3 V heater winding (one green leg grounded) and "
       "valve heaters, and page 1's speaker cone symbol (secondary hard-wired "
       "with one lead grounded, no speaker jack). Designators are ours.")

# ============================ V1 6SC7 INPUT STAGE =====================
s.caption("Channels 1 & 2 — 6SC7 grid-leak-biased front end (5 MΩ leaks, shared grounded cathode pin 6)", 10, 36, 1.45)

JX = 14.0
CX = JX + 5.08   # 19.08 mm jack contact column

# Channel 1: two switched jacks -> 50 kΩ summing resistors -> CIN1 (.05u) -> V1A grid (pin 4)
for y, jref, jlbl, rref in [(58.0, "J1", "ch 1 in 1", "RIN1"), (82.0, "J2", "ch 1 in 2", "RIN2")]:
    j = s.jack_sw(jref, jlbl, JX, y + 2.54, mirror=True, lx=-9.5, ly=-6.4)
    s.wire(CX, j["norm"][1], 23.0, j["norm"][1])
    s.wire(23.0, j["norm"][1], 23.0, j["sleeve"][1])
    s.wire(CX, j["sleeve"][1], 23.0, j["sleeve"][1])
    s.junction(23.0, j["sleeve"][1])
    s.gnd(23.0, j["sleeve"][1])
    lr, rr = s.series_h("R", rref, "50k", 34.0, y)
    s.wire(CX, y, lr, y)
    s.wire(rr, y, 42.0, y)

s.wire(42.0, 58.0, 42.0, 82.0)
s.junction(42.0, 70.0)
lc1, rc1 = s.series_h("C", "CIN1", ".05u", 50.0, 70.0)
s.wire(42.0, 70.0, lc1, 70.0)
s.wire(rc1, 70.0, 60.0, 70.0)
s.junction(60.0, 70.0)
s.sym("R", "RG1", "5M", 60.0, 76.0, lx=-8.5)
s.wire(60.0, 70.0, 60.0, 72.19)
s.gnd(60.0, 79.81)

# Channel 2: single switched jack -> CIN2 (.05u) -> V1B grid (pin 3; no 50 kΩ resistor)
j3 = s.jack_sw("J3", "ch 2 in", JX, 124.0 + 2.54, mirror=True, lx=-9.5, ly=-6.4)
s.wire(CX, j3["norm"][1], 23.0, j3["norm"][1])
s.wire(23.0, j3["norm"][1], 23.0, j3["sleeve"][1])
s.wire(CX, j3["sleeve"][1], 23.0, j3["sleeve"][1])
s.junction(23.0, j3["sleeve"][1])
s.gnd(23.0, j3["sleeve"][1])
lc2, rc2 = s.series_h("C", "CIN2", ".05u", 50.0, 124.0)
s.wire(CX, 124.0, lc2, 124.0)
s.wire(rc2, 124.0, 60.0, 124.0)
s.junction(60.0, 124.0)
s.sym("R", "RG2", "5M", 60.0, 130.0, lx=-8.5)
s.wire(60.0, 124.0, 60.0, 126.19)
s.gnd(60.0, 133.81)

# V1A (unit 1: pins 5-4-6) and V1B (unit 2: pins 2-3-6), shared cathode pin 6 grounded
v1a = s.triode("V1A", "6SC7", 76.0, 70.0, lx=6.0, unit=1)
s.wire(60.0, 70.0, v1a["g"][0], 70.0)
s.plate_load("RL1", "250k", v1a["p"], "B+3")
s.wire(v1a["k"][0], v1a["k"][1], 76.0, 82.0)
s.gnd(76.0, 82.0)

v1b = s.triode("V1B", "6SC7", 76.0, 124.0, lx=6.0, unit=2)
s.wire(60.0, 124.0, v1b["g"][0], 124.0)
s.plate_load("RL2", "250k", v1b["p"], "B+3")
s.wire(v1b["k"][0], v1b["k"][1], 76.0, 136.0)
s.gnd(76.0, 136.0)

# ============================ COUPLERS, VOLUME & TONE =================
# Page 2 confirms lug order on all three pots (pin 1 = CW, pin 2 = wiper, pin 3 = CCW):
# VR1 (rot=180): pin 3 top -> GND, pin 1 bottom -> mixing bus, pin 2 left <- CC1.
# VR2 (mirror="y"): pin 1 top -> mixing bus, pin 3 bottom -> GND, pin 2 left <- CC2.
# VR3 (rot=0): pin 1 top <- CT1 (500p) <- CC1/VR1 wiper, pin 2 right -> mixing bus,
#              pin 3 bottom -> CT2 (.01u) -> GND.
YP1 = 70.0 - 7.62 - 3.48    # 58.90
YP2 = 124.0 - 7.62 - 3.48   # 112.90
GX = 132.0
TX = 112.0

s.junction(76.0, YP1)
l1, r1 = s.series_h("C", "CC1", ".05u", 96.0, YP1)
s.wire(76.0, YP1, l1, YP1)
s.wire(r1, YP1, GX - 5.08, YP1)
s.junction(TX, YP1)
s.sym("POT", "VR1", "1M vol", GX, YP1, rot=180, lx=2.6, ly=-2.5, label_rot=0)
s.gnd(GX, YP1 - 3.81, 90)           # pin 3 (CCW, top) -> GND

s.junction(76.0, YP2)
l2, r2 = s.series_h("C", "CC2", ".05u", 96.0, YP2)
s.wire(76.0, YP2, l2, YP2)
s.wire(r2, YP2, GX - 5.08, YP2)
s.sym("POT", "VR2", "1M vol", GX, YP2, mirror="y", lx=2.6, ly=2.5)
s.gnd(GX, YP2 + 3.81)               # pin 3 (CCW, bottom) -> GND

# Mixing bus joining VR1 pin 1 (bottom) and VR2 pin 1 (top)
YMIX = 86.0
s.wire(GX, YP1 + 3.81, GX, YP2 - 3.81)
s.junction(GX, YMIX)

# Tone blend VR3 (upright: pin 1 CW top -> 500p, pin 2 wiper right -> mix bus, pin 3 CCW bottom -> .01u -> GND)
s.wire(TX, YP1, TX, 68.19)
s.sym("C", "CT1", "500p", TX, 72.0, lx=-10.0)
s.wire(TX, 75.81, TX, YMIX - 3.81)
s.sym("POT", "VR3", "1M tone", TX, YMIX, lx=-13.2, ly=0.0)
s.wire(TX + 5.08, YMIX, GX, YMIX)
s.wire(TX, YMIX + 3.81, TX, 95.19)
s.sym("C", "CT2", ".01u", TX, 99.0, lx=-13.8)
s.gnd(TX, 102.81)

# ============================ V2 6SC7 DRIVER & PARAPHASE PI ===========
s.caption("Driver & paraphase inverter (6SC7, shared 2.5 kΩ cathode)", 146, 36, 1.45)

v2a = s.triode("V2A", "6SC7", 156.0, YMIX, lx=6.0, unit=1)
s.wire(GX, YMIX, v2a["g"][0], YMIX)
s.plate_load("RL3", "250k", v2a["p"], "B+3")

v2b = s.triode("V2B", "6SC7", 184.0, 138.0, lx=6.0, unit=2)
s.plate_load("RL4", "250k", v2b["p"], "B+3")

# Shared V2 common cathode (pin 6 of V2A and V2B) -> RK2 (2.5k) || CK2 (25u)
s.wire(v2a["k"][0], v2a["k"][1], 156.0, 152.0)
s.wire(v2b["k"][0], v2b["k"][1], 184.0, 152.0)
s.wire(156.0, 152.0, 184.0, 152.0)
s.junction(170.0, 152.0)
s.shunt_rc("RK2", "2.5k", "CK2", "25u", 170.0, 154.0, dx=-11.43)
s.wire(170.0, 152.0, 170.0, 154.0)

# Page 2's 100 pF · 1000 V bridge CB1 across V2A plate (pin 5) and V2B plate (pin 2)
YP2A = YMIX - 7.62 - 3.48    # 74.90
YP2B = 138.0 - 7.62 - 3.48   # 126.90
s.junction(156.0, YP2A)
s.wire(156.0, YP2A, 198.0, YP2A)
s.junction(170.0, YP2A)
s.wire(170.0, YP2A, 170.0, 86.19)
s.sym("C", "CB1", "100p", 170.0, 90.0, lx=2.4)
s.wire(170.0, 93.81, 170.0, YP2B)
s.wire(170.0, YP2B, 198.0, YP2B)
s.junction(184.0, YP2B)

# Output couplers CC3 / CC4 (.05u 600V) and 250 kΩ / 7 kΩ paraphase divider
lc3, rc3 = s.series_h("C", "CC3", ".05u", 204.0, YP2A)
s.wire(198.0, YP2A, lc3, YP2A)
s.wire(rc3, YP2A, 222.0, YP2A)
s.junction(222.0, YP2A)

lc4, rc4 = s.series_h("C", "CC4", ".05u", 204.0, YP2B)
s.wire(198.0, YP2B, lc4, YP2B)
s.wire(rc4, YP2B, 222.0, YP2B)
s.junction(222.0, YP2B)

# Upper 250 kΩ (RPA) from V3 grid down to paraphase tap at y=108.0 -> 7 kΩ (RPT) to GND
YTAP = 108.0
s.wire(222.0, YP2A, 222.0, 82.19)
s.sym("R", "RPA", "250k", 222.0, 86.0, lx=-11.5)
s.wire(222.0, 89.81, 222.0, YTAP)
s.junction(222.0, YTAP)
s.wire(222.0, YTAP, 232.0, YTAP)
s.wire(232.0, YTAP, 232.0, 110.19)
s.sym("R", "RPT", "7k", 232.0, 114.0, lx=2.4)
s.gnd(232.0, 117.81)

# Paraphase tap -> V2B grid (pin 3), clear of CB1 body (y=86..94) and V2A cathode drop (x=156)
s.wire(222.0, YTAP, 164.0, YTAP)
s.wire(164.0, YTAP, 164.0, 138.0)
s.wire(164.0, 138.0, v2b["g"][0], 138.0)

# Lower 250 kΩ (RPB) V4 grid leak straight to ground
s.wire(222.0, YP2B, 222.0, 133.19)
s.sym("R", "RPB", "250k", 222.0, 137.0, lx=-11.5)
s.gnd(222.0, 140.81)

# ============================ V3/V4 6V6GT OUTPUT STAGE ================
s.caption("Output — 6V6GT pair, 250 Ω · 5 W cathode, hard-wired speaker (no NFB)", 242, 36, 1.45)

v3 = s.pentode("V3", "6V6GT", 256.0, YP2A, lx=6.0)
v4 = s.pentode("V4", "6V6GT", 256.0, YP2B, lx=6.0)
s.wire(222.0, YP2A, v3["g1"][0], YP2A)
s.wire(222.0, YP2B, v4["g1"][0], YP2B)

# Screens straight to B+2
for vp in (v3, v4):
    s.wire(vp["g2"][0], vp["g2"][1], vp["g2"][0] + 4.0, vp["g2"][1])
    s.glabel("B+2", vp["g2"][0] + 4.0, vp["g2"][1], 0)

# Shared cathode 250 Ω · 5 W bypassed by 25 µF · 25 V
s.wire(v3["k"][0], v3["k"][1], 256.0, 92.0)
s.wire(256.0, 92.0, 278.0, 92.0)
s.wire(v4["k"][0], v4["k"][1], 256.0, 144.0)
s.wire(256.0, 144.0, 278.0, 144.0)
s.wire(278.0, 92.0, 278.0, 148.0)
s.junction(278.0, 144.0)
s.shunt_rc("RK66", "250 5W", "CK3", "25u", 278.0, 148.0, dx=-12.7)

# Output transformer T2 (page 1 only; hard-wired speaker with grounded secondary)
t2 = s.ot_pp("T2", "PP (unmarked)", 308.0, 100.0)
s.wire(v3["p"][0], v3["p"][1], 256.0, 58.0)
s.wire(256.0, 58.0, t2["pri_a"][0], 58.0)
s.wire(t2["pri_a"][0], 58.0, t2["pri_a"][0], t2["pri_a"][1])

s.wire(v4["p"][0], v4["p"][1], 256.0, 112.0)
s.wire(256.0, 112.0, 288.0, 112.0)
s.wire(288.0, 112.0, 288.0, t2["pri_b"][1])
s.wire(288.0, t2["pri_b"][1], t2["pri_b"][0], t2["pri_b"][1])

s.wire(t2["ct"][0], t2["ct"][1], 292.0, t2["ct"][1])
s.wire(292.0, t2["ct"][1], 292.0, 94.0)
s.glabel("B+1", 292.0, 94.0, 90)

s.wire(t2["sec_h"][0], t2["sec_h"][1], 324.0, t2["sec_h"][1])
s.glabel("SPKR", 324.0, t2["sec_h"][1], 0)
s.wire(t2["sec_c"][0], t2["sec_c"][1], 320.0, t2["sec_c"][1])
s.gnd(320.0, t2["sec_c"][1])

# ============================ POWER SUPPLY ============================
s.caption("Power supply — 700 V c.t. · 80 mA PT (page 2), 5Y3GT, three 20 µF · 450 V filters, two 10 kΩ droppers", 10, 180, 1.45)

pt = s.pt("T1", "700V CT 80mA", 84.0, 206.0)
s.glabel("MAINS A", 24.0, pt["pri1"][1], 180)
sw1l, sw1r = s.switch("SW1", "AC switch", 44.0, pt["pri1"][1], lx=-3.8, ly=-5.5)
s.wire(24.0, pt["pri1"][1], sw1l, pt["pri1"][1])
s.wire(sw1r, pt["pri1"][1], pt["pri1"][0], pt["pri1"][1])

s.glabel("MAINS B", 24.0, pt["pri2"][1], 180)
f1l, f1r = s.fuse("F1", "2 A", 44.0, pt["pri2"][1], lx=-2.8, ly=-5.5)
s.wire(24.0, pt["pri2"][1], f1l, pt["pri2"][1])
s.wire(f1r, pt["pri2"][1], pt["pri2"][0], pt["pri2"][1])
# Line cap CGND follows page 1 (.05u 600V after F1); page 2 puts .01u on cord side of F1
s.junction(62.0, pt["pri2"][1])
s.wire(62.0, pt["pri2"][1], 62.0, 214.19)
s.sym("C", "CGND", ".05u", 62.0, 218.0, lx=-14.6)
s.gnd(62.0, 221.81)

# HT secondary: ends to rectifier anodes; centre tap grounded
s.wire(pt["ht_a"][0], pt["ht_a"][1], 104.0, pt["ht_a"][1])
s.glabel("HT_A", 104.0, pt["ht_a"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], 104.0, pt["ht_b"][1])
s.glabel("HT_B", 104.0, pt["ht_b"][1], 0)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], 104.0, pt["ht_ct"][1])
s.gnd(104.0, pt["ht_ct"][1])

# 5Y3GT full-wave rectifier
RY = 216.0
for rx, ref, ht, lx in [(144.0, "V5A", "HT_A", -13.0), (162.0, "V5B", "HT_B", 6.2)]:
    s.glabel(ht, rx, 190.0, 90)
    s.wire(rx, 190.0, rx, 195.38)
    s.diode_tube(ref, "5Y3GT", rx, 203.0, lx=lx)
    s.wire(rx, 210.62, rx, RY)

s.wire(144.0, RY, 204.19, RY)
s.junction(162.0, RY)

# Reservoir B+1 (CF1 20u)
s.junction(184.0, RY)
s.sym("C", "CF1", "20u", 184.0, RY + 3.81, lx=2.2)
s.gnd(184.0, RY + 7.62)
s.wire(184.0, RY, 184.0, RY - 7.0)
s.glabel("B+1", 184.0, RY - 7.0, 90)

# First 10 kΩ dropper RD1 -> B+2 (CF2 20u)
ld1, rd1 = s.series_h("R", "RD1", "10k", 208.0, RY)
s.wire(rd1, RY, 246.19, RY)
s.junction(228.0, RY)
s.sym("C", "CF2", "20u", 228.0, RY + 3.81, lx=2.2)
s.gnd(228.0, RY + 7.62)
s.wire(228.0, RY, 228.0, RY - 7.0)
s.glabel("B+2", 228.0, RY - 7.0, 90)

# Second 10 kΩ dropper RD2 -> B+3 (CF3 20u)
ld2, rd2 = s.series_h("R", "RD2", "10k", 250.0, RY)
s.wire(rd2, RY, 270.0, RY)
s.junction(270.0, RY)
s.sym("C", "CF3", "20u", 270.0, RY + 3.81, lx=2.2)
s.gnd(270.0, RY + 7.62)
s.wire(270.0, RY, 270.0, RY - 7.0)
s.glabel("B+3", 270.0, RY - 7.0, 90)

# 6.3 V pilot lamp (drawn on layout page 2 only; one side of 6.3 V winding grounded)
s.caption("Pilot lamp (page 2)", 296, 190, 1.35)
s.glabel("6.3V HTR", 308.0, 198.0, 90)
pl = s.lamp("PL1", "pilot", 308.0, 208.0)
s.wire(308.0, 198.0, pl["hi"][0], pl["hi"][1])
s.wire(pl["lo"][0], pl["lo"][1], 308.0, 218.0)
s.gnd(308.0, 218.0)

s.write(OUT)
print(f"wrote {OUT}")
