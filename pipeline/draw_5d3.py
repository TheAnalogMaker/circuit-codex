#!/usr/bin/env python3
"""Generate amps/5d3/schematic.kicad_sch from the stage-template library.

Values per the published 5D3 drawing (see amps/5d3/meta.yaml sources): three
input jacks, 12AY7 front end, 12AX7 driver + self-balancing paraphase inverter,
cathode-biased 6V6GT pair, 5Y3GT rectifier, no feedback loop.

Tube halves follow the layout page's pin numbers, which put channel 1 and the
driver on pins 1-2-3 (datasheet unit 2) and channel 2 and the inverter on pins
6-7-8 (unit 1).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "5d3" / "schematic.kicad_sch"
s = Sch()

s.note("Pin numbers follow the factory layout page. The drawing letters no control directions: clockwise (louder, "
       "brighter) is read from the lugs on that page, where the volumes' left lugs are grounded.")
s.note("The 5D3 drawing prints no voltages. The 18 V at the output cathodes and the 360 V supply are the 5C3 layout "
       "page's figures; the 8 in 18 is filled with ink on the archived copy.")
s.note("The pilot lamp is on the layout page only, with one wire drawn; its chassis return is our reading. Do not "
       "build C10 (mains line to chassis) as drawn. Heaters and the 5 V and 6.3 V windings are left out.")


def grounded_contact(j, dx):
    """Tie a jack's resting contact to its sleeve and ground both."""
    x = j["sleeve"][0]
    s.wire(x, j["norm"][1], x + dx, j["norm"][1])
    s.wire(x + dx, j["norm"][1], x + dx, j["sleeve"][1])
    s.wire(x, j["sleeve"][1], x + dx, j["sleeve"][1])
    s.junction(x + dx, j["sleeve"][1])
    s.gnd(x + dx, j["sleeve"][1])


# ---- V1 12AY7 input stage ------------------------------------------------
# Channel 1: one jack, a bare 1 MΩ leak straight to the grid (no stopper).
# Every input jack rests a grounded contact on its tip, on both pages.
j = s.jack_sw("J1", "ch 1 in", 14, 88.54, mirror=True, lx=-6.2, ly=-6.6)
grounded_contact(j, 3)
s.wire(*j["tip"], 41.72, 86)
s.junction(41.72, 86)
s.sym("R", "RG1", "1M", 41.72, 89.81)
s.gnd(41.72, 93.62)
s.wire(41.72, 86, 45.72, 86)
v1a = s.triode("V1A", "12AY7", 53.34, 86, unit=2)
s.plate_load("RL1", "100k", v1a["p"], "B+3")

# Channel 2: two jacks, each through a 68 kΩ stopper onto its own 1 MΩ leak;
# the two stoppers meet at V1B's grid.
for y, jack, gref, sref in [(118, "J2", "RG2", "R2S"), (138, "J3", "RG3", "R3S")]:
    j = s.jack_sw(jack, "ch 2 in", 14, y + 2.54, mirror=True, lx=-6.2, ly=-6.6)
    grounded_contact(j, 3)
    s.wire(*j["tip"], 32, y)
    s.junction(32, y)
    s.sym("R", gref, "1M", 32, y + 3.81)
    s.gnd(32, y + 7.62)
    l, r = s.series_h("R", sref, "68k", 39.81, y)
    s.wire(32, y, l, y)
    s.wire(r, y, 45.72, y)
s.wire(45.72, 118, 45.72, 138)
s.junction(45.72, 128)
v1b = s.triode("V1B", "12AY7", 53.34, 128, unit=1)
s.plate_load("RL2", "100k", v1b["p"], "B+3")

# shared 820 Ω cathode, bypassed by 25 µF
s.wire(53.34, 93.62, 53.34, 96)
s.wire(53.34, 96, 60.96, 96)
s.wire(53.34, 135.62, 53.34, 138)
s.wire(53.34, 138, 60.96, 138)
s.wire(60.96, 96, 60.96, 141)
s.junction(60.96, 138)
s.shunt_rc("RK1", "820", "C1", "25u", 60.96, 141)

# ---- couplers -> volume controls -----------------------------------------
# Each 0.05 µF coupler feeds its pot's WIPER; one end of every pot is grounded
# and the other lands on the shared grid line that drives V2A.
for y, cref, vref, gnd_top in [(78.38, "C2", "VR1", True), (120.38, "C3", "VR2", False)]:
    s.wire(53.34, y, 66.04, y)
    s.junction(53.34, y)
    l, r = s.series_h("C", cref, ".05u", 69.85, y)
    s.wire(r, y, 84.92, y)               # -> wiper
    # Pin 3 (counter-clockwise) is the grounded end of BOTH volumes: the layout
    # page grounds the left lug of each. VR1 is turned, VR2 is mirrored.
    if gnd_top:                          # channel 1: element top grounded
        s.sym("POT", vref, "1M vol", 90, y, rot=180, lx=2.6, ly=-6.2, label_rot=0)
        s.gnd(90, y - 3.81, 90)
        s.wire(90, y + 3.81, 90, 104)
    else:                                # channel 2: element bottom grounded
        s.sym("POT", vref, "1M vol", 90, y, mirror="y", lx=2.6, ly=2.2)
        s.gnd(90, y + 3.81)
        s.wire(90, y - 3.81, 90, 104)
s.junction(90, 104)

# ---- tone control ---------------------------------------------------------
# 1 MΩ pot: wiper on the grid line, one end through 0.005 µF to ground, the
# other through 500 pF onto the channel-2 coupler node.
s.sym("POT", "VR3", "1M tone", 104, 130, rot=180, lx=2.6, ly=-6.2, label_rot=0)
s.wire(98.92, 130, 98.92, 104)
s.junction(98.92, 104)
s.wire(104, 126.19, 104, 124.5)
s.sym("C", "C6", ".005u", 104, 120.69)
s.gnd(104, 116.88, 90)
s.wire(104, 133.81, 104, 136)
s.sym("C", "C5", "500p", 104, 139.81)
s.wire(104, 143.62, 104, 150)
s.wire(104, 150, 73.66, 150)
s.wire(73.66, 150, 73.66, 120.38)
s.junction(73.66, 120.38)

# ---- V2A 12AX7 driver -----------------------------------------------------
t2a = s.triode("V2A", "12AX7", 126, 104, unit=2)
s.wire(90, 104, t2a["g"][0], 104)
s.plate_load("RL3", "100k", t2a["p"], "B+3")
s.wire(126, 111.62, 126, 118)
s.shunt_rc("RK2", "1.5k", "C4", "25u", 126, 118, dx=-9.0)

# ---- V2B 12AX7 paraphase inverter ----------------------------------------
t2b = s.triode("V2B", "12AX7", 146, 150, unit=1)
s.plate_load("RL4", "100k", t2b["p"], "B+3")
s.wire(146, 157.62, 146, 159.12)
s.sym("R", "RK3", "1.5k", 146, 162.93)   # unbypassed — the deliberate asymmetry
s.gnd(146, 166.74)

# 100 pF across the two inverter plates
s.junction(126, 92.9)
s.wire(126, 92.9, 152.05, 92.9)
s.junction(138, 92.9)
s.wire(138, 92.9, 138, 100)
s.sym("C", "C14", "100p", 138, 103.81)
s.wire(138, 107.62, 138, 138.9)
s.wire(138, 138.9, 152.05, 138.9)
s.junction(146, 138.9)

# ---- output couplers + the self-balancing paraphase network ---------------
l, r = s.series_h("C", "C7", ".05u", 155.86, 92.9)
s.wire(r, 92.9, 171, 92.9)
s.junction(171, 92.9)
s.wire(171, 92.9, 171, 88)
s.wire(171, 88, 183.4, 88)

l, r = s.series_h("C", "C8", ".05u", 155.86, 138.9)
s.wire(r, 138.9, 171, 138.9)
s.junction(171, 138.9)
s.wire(171, 138.9, 171, 150)
s.wire(171, 150, 183.4, 150)

# 220 kΩ / 270 kΩ grid leaks meeting at the junction that feeds V2B's grid,
# and returning to ground through 56 kΩ.
s.sym("R", "RPA", "220k", 171, 96.71, lx=-9.8)
s.wire(171, 100.52, 171, 119)
s.sym("R", "RPB", "270k", 171, 135.09, lx=-9.8)
s.wire(171, 131.28, 171, 119)
s.junction(171, 119)
s.wire(171, 119, 178, 119)
s.sym("R", "RPT", "56k", 178, 122.81)
s.gnd(178, 126.62)
s.wire(171, 119, 132, 119)
s.wire(132, 119, 132, 150)
s.wire(132, 150, t2b["g"][0], 150)

# ---- 6V6GT push-pull pair -------------------------------------------------
kpin = {}
for g1y, vref in [(88, "V3"), (150, "V4")]:
    p = s.pentode(vref, "6V6GT", 191, g1y)
    kpin[vref] = p["k"]
    s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 2.54, p["g2"][1])
    s.glabel("B+2", p["g2"][0] + 2.54, p["g2"][1], 0)

# shared 250 Ω 5 W cathode, bypassed by 25 µF.
# Both drops start on the cathode pin the helper returns — V3's used to start
# at 95.985, a millimetre below its own pin, and carried nothing.
s.wire(kpin["V3"][0], kpin["V3"][1], 191, 100)
s.wire(191, 100, 211, 100)
s.wire(kpin["V4"][0], kpin["V4"][1], 191, 160)
s.wire(191, 160, 211, 160)
s.wire(211, 100, 211, 164)
s.junction(211, 160)
s.shunt_rc("RK66", "250 5W", "C9", "25u", 211, 164)

# ---- output transformer ---------------------------------------------------
s.sym("OT_PP", "T2", "PP : 8", 231, 119)
s.wire(191, 79.745, 191, 76)
s.wire(191, 76, 222.11, 76)
s.wire(222.11, 76, 222.11, 113.92)      # -> PRI_A
s.wire(191, 141.745, 191, 138)
s.wire(191, 138, 216, 138)
s.wire(216, 138, 216, 124.08)
s.wire(216, 124.08, 222.11, 124.08)     # -> PRI_B
s.wire(222.11, 119, 218, 119)
s.wire(218, 119, 218, 115)
s.glabel("B+1", 218, 115, 90)           # centre tap
s.wire(239.89, 121.54, 243, 121.54)
s.gnd(243, 121.54)
# The speaker jack's grounded contact shorts the winding with no plug in; the
# extra-speaker jack beside it has no contact on either page.
jspk = s.jack_sw("JSPK", "speaker", 266, 119, lx=4.2, ly=-2.5)
jext = s.jack("JEXT", "extra 8 Ω", 266, 137, lx=4.2, ly=-2.5)
s.wire(239.89, 116.46, *jspk["tip"])
grounded_contact(jspk, -3)
s.junction(250, 116.46)
s.wire(250, 116.46, 250, jext["tip"][1])
s.wire(250, jext["tip"][1], *jext["tip"])
s.wire(*jext["sleeve"], jext["sleeve"][0] - 3, jext["sleeve"][1])
s.gnd(jext["sleeve"][0] - 3, jext["sleeve"][1])

# ---- power supply ---------------------------------------------------------
# Mains side: the switch in one line, the fuse in the other, and C10 on the
# transformer side of the fuse (both pages).
t1 = s.pt("T1", "PT", 80, 197)
s.glabel("MAINS A", 22, 191.92, 180)
sl, sr = s.switch("SW1", "AC switch", 38, 191.92)
s.wire(22, 191.92, sl, 191.92)
s.wire(sr, 191.92, *t1["pri1"])
s.glabel("MAINS B", 22, 202.08, 180)
fl, fr = s.fuse("F1", "2 A", 38, 202.08)
s.wire(22, 202.08, fl, 202.08)
s.wire(fr, 202.08, *t1["pri2"])
s.junction(56, 202.08)
s.wire(56, 202.08, 56, 205.08)
s.sym("C", "C10", ".05u", 56, 208.89)
s.gnd(56, 212.7)
for pin, label in (("ht_a", "HT_A"), ("ht_ct", "GND"), ("ht_b", "HT_B")):
    s.wire(*t1[pin], t1[pin][0] + 4, t1[pin][1])
    s.glabel(label, t1[pin][0] + 4, t1[pin][1], 0)

X = 76     # the rectifier and filter chain sits this far right of the inputs
for x, ref, ht in [(45.72 + X, "V5A", "HT_A"), (58.42 + X, "V5B", "HT_B")]:
    s.glabel(ht, x, 181.5, 90)
    s.wire(x, 181.5, x, 184.16)
    d = s.diode_tube(ref, "5Y3GT", x, 191.78, lx=(-11.4 if ref == "V5A" else 6.0))
    s.wire(x, 199.4, x, 201.8)
s.wire(45.72 + X, 201.8, 90.17 + X, 201.8)
s.junction(58.42 + X, 201.8)
s.junction(71.12 + X, 201.8)
s.sym("C", "C11", "16u", 71.12 + X, 205.61)
s.gnd(71.12 + X, 209.42)
s.glabel("B+1", 90.17 + X, 201.8, 0)
s.wire(90.17 + X, 201.8, 92.71 + X, 201.8)
l, r = s.series_h("R", "RD1", "10k", 96.52 + X, 201.8)
s.wire(r, 201.8, 109.22 + X, 201.8)
s.junction(102.87 + X, 201.8)
s.glabel("B+2", 102.87 + X, 199.26, 90)
s.wire(102.87 + X, 199.26, 102.87 + X, 201.8)
s.junction(106.68 + X, 201.8)
s.sym("C", "C12", "16u", 106.68 + X, 205.61)
s.gnd(106.68 + X, 209.42)
l, r = s.series_h("R", "RD2", "10k", 113.03 + X, 201.8)
s.wire(r, 201.8, 124.46 + X, 201.8)
s.junction(119.38 + X, 201.8)
s.glabel("B+3", 119.38 + X, 199.26, 90)
s.wire(119.38 + X, 199.26, 119.38 + X, 201.8)
s.sym("C", "C13", "16u", 124.46 + X, 205.61)
s.gnd(124.46 + X, 209.42)

# pilot lamp, on the ungrounded green heater lead (layout page only)
s.glabel("6.3V HTR", 238, 190, 90)
pl = s.lamp("PL1", "pilot", 238, 199)
s.wire(238, 190, *pl["hi"])
s.wire(*pl["lo"], 238, 207)
s.gnd(238, 207)

s.write(OUT)
print(f"wrote {OUT}")
