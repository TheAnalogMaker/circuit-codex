#!/usr/bin/env python3
"""Generate amps/5e4a/schematic.kicad_sch from the stage-template library.

Values per the published 5E4-A (G-EE) drawing (see amps/5e4a/meta.yaml), whose
title block reads "MODEL 5E4-A*" with the footnote "*NOTE - (A) WAS 22 K OHMS"
against the bias-supply series resistor. The circuit is redrawn from the
extracted component list, never traced.

The sheet is the 5F4's direct ancestor and the drawing follows the same order,
so this generator is deliberately the 5F4's with this revision's values: a
second 12AY7 where the 5F4 puts a 12AX7, a 6V6GT output pair on a -32 V bias
line, 5 MOhm instead of 4.7 MOhm on the gain stage's grid, an 18 kOhm bias
series resistor (the footnoted change) and a 100 uF bias can.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "5e4a" / "schematic.kicad_sch"
s = Sch()

# ---- V1 12AY7, two channels, shared 820R/25u cathode ---------------------
for ch, (y, jack, gref, pref, plref, cref, vref, mref) in enumerate([
        (82, "CH1", "RG1", "V1A", "RL1", "C1", "VR1", "RM1"),
        (126, "CH2", "RG2", "V1B", "RL2", "C2", "VR2", "RM2")]):
    s.glabel(jack, 26, y, 180)
    s.wire(26, y, 30.48, y)
    l, r = s.series_h("R", f"R{ch + 1}s", "68k", 34.29, y)
    s.wire(30.48, y, l, y)
    t = s.triode(pref, "12AY7", 49.53, y)
    s.wire(r, y, t["g"][0], y)
    # Jack 2 has its own 68k into the same grid: G-EE draws four jacks and
    # four 68 Ks, two per channel, on both pages (schematic 6232x3528, crop
    # 0,820,1900,2600; layout 6210x3501, crop 4800,480,6200,2500). Jack 2's
    # contact rests on jack 1's tip and jack 1's on ground; the labels here do
    # not draw the contacts. Until 2026-10-03 this sheet drew one 68k per
    # channel (V1 audit, 5e4a.md).
    s.glabel(f"{jack} J2", 26, y - 8, 180)
    s.wire(26, y - 8, 30.48, y - 8)
    l2, r2 = s.series_h("R", f"R{ch + 3}s", "68k", 34.29, y - 8)
    s.wire(r2, y - 8, 40.5, y - 8)
    s.wire(40.5, y - 8, 40.5, y)
    s.junction(40.5, y)
    # The 1M grid leak hangs from the JACK-1 tip node, jack side of the 68k
    # stopper, as the factory sheet draws it (jack 1 tip -> 1 MEG -> ground;
    # the stoppers run from the jack tips to the grid). The stopper carries
    # no DC, so the netlist sees one node either way.
    s.junction(l, y)
    s.sym("R", gref, "1M", l, y + 3.81, lx=2.2, ly=0.0)
    s.gnd(l, y + 7.62)
    s.plate_load(plref, "100k", t["p"], "B+4")
    # coupler -> volume pot -> 270k mixer into the shared V2A grid line
    ty = y - 7.62 - 3.48                # plate stub tee
    s.wire(49.53, ty, 60.96, ty)
    s.junction(49.53, ty)
    cl, crr = s.series_h("C", cref, ".02u", 64.77, ty)
    s.wire(crr, ty, 73.66, ty)
    s.sym("POT", vref, "1M vol", 73.66, ty + 3.81)
    s.gnd(73.66, ty + 7.62)         # cold lug: pot centre + 3.81, not + 7.62
    s.wire(78.74, ty + 3.81, 81.28, ty + 3.81)
    ml, mr = s.series_h("R", mref, "270k", 85.09, ty + 3.81)
    s.wire(81.28, ty + 3.81, ml, ty + 3.81)
    s.wire(mr, ty + 3.81, 91.44, ty + 3.81)
    s.wire(91.44, ty + 3.81, 91.44, 109)
s.junction(91.44, 109)
s.text("100 pF bright cap across VR1 omitted (AC only)", 56, 66, 1.1)

# shared cathode
s.wire(49.53, 89.62, 49.53, 93)
s.wire(49.53, 93, 56.13, 93)
s.wire(49.53, 133.62, 49.53, 137)
s.wire(49.53, 137, 56.13, 137)
s.wire(56.13, 93, 56.13, 140)
s.junction(56.13, 137)
s.shunt_rc("RK1", "820", "C3", "25u", 56.13, 140)

# ---- V2A gain + DC-coupled cathode follower ----------------------------
# The factory layout numbers this socket: the gain stage is on pins 1-2-3 and
# the follower on 6-7-8. So V2A is the valve's unit 2 and V2B its unit 1.
t2a = s.triode("V2A", "12AY7", 101.6, 109, unit=2)
s.wire(91.44, 109, t2a["g"][0], 109)
s.wire(101.6, 116.62, 101.6, 118)
s.shunt_rc("RK2", "1.5k", "C4", "25u", 101.6, 118)
s.plate_load("RL3", "100k", t2a["p"], "B+4")
# 5M reference to the V2A grid (≈0 V DC) — the G-EE sheet returns it from
# the tone network's bass-branch node (the far side of the 0.1 µF coupler),
# NOT from the stack output
s.junction(91.44, 74.71)
s.wire(91.44, 74.71, 91.44, 72)
fl, fr = s.series_h("R", "RF1", "5M", 120, 72)
s.wire(91.44, 72, fl, 72)
s.wire(fr, 72, 137, 72)
s.wire(137, 72, 137, 119.5)             # down to node B (crossing = no join)
# direct-coupled CF: grid from the plate stub tee
tee = 109 - 7.62 - 3.48
s.wire(101.6, tee, 108.9, tee)
s.junction(101.6, tee)
tcf = s.triode("V2B", "12AY7 CF", 116.84, 109, unit=1)
s.wire(108.9, tee, 108.9, 109)
s.wire(108.9, 109, tcf["g"][0], 109)
s.wire(116.84, 101.38, 116.84, 98.5)
s.glabel("B+4", 116.84, 98.5, 90)      # CF plate straight to the rail
s.wire(116.84, 116.62, 116.84, 119.5)
s.junction(116.84, 119.5)
s.sym("R", "RKCF", "100k", 116.84, 123.31)
s.gnd(116.84, 127.12)

# ---- tone network (treble/bass, split) ----------------------------------
# Wired as the published 5E4-A (G-EE) schematic draws it — NOT a two-knob cut
# of the Bassman ladder. Two branches leave the cathode follower and
# recombine at the phase inverter's grid:
#   treble: A -> 250 pF -> treble pot; its far end -> .01 -> ground; the
#           wiper is the output;
#   bass:   A -> .1-200 -> node B (220k to ground, the 5M V2A grid return)
#           -> 100k -> the BASS POT'S WIPER (one end lug -> .005 -> ground,
#           the other grounded outright) -> 220k -> the output node.
# No coupling capacitor follows: the output node IS the PI grid.
s.wire(116.84, 119.5, 124.46, 119.5)
s.junction(124.46, 119.5)
s.wire(124.46, 119.5, 124.46, 94)       # node A up to the 250 pF branch
s.wire(124.46, 94, 126.19, 94)
tl, tr = s.series_h("C", "C5", "250p", 130, 94)
s.wire(tr, 94, 140, 94)
s.sym("POT", "VR3", "1M treb", 140, 97.81)
s.sym("C", "C6", ".01u", 140, 105.43)   # treble pot cold end -> .01 -> ground
s.gnd(140, 109.24)
# treble wiper -> the output node (the PI grid), down the right side
s.wire(145.08, 97.81, 163, 97.81)
s.wire(163, 97.81, 163, 132)
# bass branch: A -> C16 .1 -> node B
c16l, c16r = s.series_h("C", "C16", ".1u", 130, 119.5)
s.wire(124.46, 119.5, c16l, 119.5)
s.wire(c16r, 119.5, 137, 119.5)
s.junction(137, 119.5)                  # node B: 220k leak + the 5M V2A grid return
s.sym("R", "RSH", "220k", 137, 123.31)
s.gnd(137, 127.12)
sl, sr = s.series_h("R", "RSL", "100k", 143, 119.5)
s.wire(137, 119.5, sl, 119.5)
s.wire(sr, 119.5, 149, 119.5)
s.junction(149, 119.5)                  # node W: injected at the bass wiper
# Clockwise is more bass: the layout page grounds the Bass pot's left-hand lug,
# as it does both volumes', and takes the .005 to the right-hand one (pin 1 here;
# 6210x3501, crop 2350,640,3050,1180).
s.wire(149, 119.5, 149, 142.5)
s.sym("POT", "VR4", "1M bass", 143.92, 142.5)
s.gnd(143.92, 146.31)                   # one end lug grounded outright
s.sym("C", "C7", ".005u", 143.92, 134.88, lx=-11.0)  # the other end lug -> .005 -> gnd
s.gnd(143.92, 131.07, 90)
# W -> 220k -> the output node
rsl2, rsr2 = s.series_h("R", "RSR", "220k", 156, 119.5)
s.wire(149, 119.5, rsl2, 119.5)
s.wire(rsr2, 119.5, 163, 119.5)
s.junction(163, 119.5)

# ---- phase inverter: driver (V3A) + split-load cathodyne (V3B) ----------
# The G-EE sheet draws no long-tailed pair: V3A is a plain cathode-biased
# gain stage (100k plate, 1.5k cathode at +1.6 V) fed DC-direct from the
# tone network; its plate couples through C8 0.02 µF into the cathodyne
# V3B, whose 1M grid leak returns to the 1.5k/56k cathode junction and
# whose plate and cathode each drive an output grid through 0.1 µF.
# V3's halves sit the opposite way round from the corpus default: the factory
# layout sheet takes the driver's plate off socket pin 1 and the cathodyne's off
# pin 6, so the driver is the valve's unit 2 and the cathodyne its unit 1. The
# letters stay in signal order (A drives B); only the basing is stated.
bt = s.triode("V3A", "12AX7", 188.53, 132, lx=8.8, unit=2)   # driver (drawn below)
s.wire(163, 132, bt["g"][0], 132)
tp = s.triode("V3B", "12AX7", 188.53, 82, unit=1)    # cathodyne (drawn above)
s.plate_load("RLA", "100k", bt["p"], "B+3")
s.plate_load("RLB", "56k", tp["p"], "B+3")
# driver cathode: 1.5k to ground; the 56k NFB + presence land here
s.sym("R", "RK3", "1.5k", 188.53, 143.43)
s.gnd(188.53, 147.24)
# presence (G-EE): a 5k rheostat from the driver's cathode, wiper strapped to
# its far end (as the layout sheet wires the pot), 0.1 µF from there to ground.
# The cathode lead lands on the right-hand, clockwise lug (pin 1 here) and the
# strap and capacitor on the left-hand one (6210x3501, crop 1800,520,2400,1350).
s.junction(188.53, 139.62)
s.wire(188.53, 139.62, 180, 139.62)
s.sym("POT", "VRP", "5k presence", 180, 143.43, mirror="y", lx=-14.0, ly=-1.5)
s.wire(174.92, 143.43, 173, 143.43)
s.wire(173, 143.43, 173, 147.24)
s.wire(173, 147.24, 180, 147.24)
s.junction(180, 147.24)
s.sym("C", "CP", ".1u", 180, 151.05, lx=2.2)
s.gnd(180, 154.86)
# driver plate tee -> C8 0.02 -> cathodyne grid (left side, up to y=82)
s.junction(188.53, 120.9)
c8l, c8r = s.series_h("C", "C8", ".02u", 180, 120.9)
s.wire(c8r, 120.9, 188.53, 120.9)
s.wire(c8l, 120.9, 172, 120.9)
s.wire(172, 120.9, 172, 82)
s.wire(172, 82, tp["g"][0], 82)
# cathodyne grid leak RGB 1M -> the 1.5k/56k junction
s.junction(172, 95)
gbl, gbr = s.series_h("R", "RGB", "1M", 179.5, 95)
s.wire(172, 95, gbl, 95)
s.wire(gbr, 95, 184.5, 95)
s.wire(184.5, 95, 184.5, 99.62)
s.wire(184.5, 99.62, 196.5, 99.62)
# cathodyne cathode chain: 1.5k -> J -> 56k -> gnd (beside the tube)
s.wire(188.53, 89.62, 188.53, 92)
s.wire(188.53, 92, 196.5, 92)
s.sym("R", "RKA", "1.5k", 196.5, 95.81, lx=2.0)
s.junction(196.5, 99.62)
s.sym("R", "RKB", "56k", 196.5, 103.43, lx=2.0)
s.gnd(196.5, 107.24)
# 56k feedback from the speaker jacks' tips onto the driver's cathode (G-EE
# schematic 6232x3528, crop 3500,500,5400,2000)
s.sym("R", "RNF", "56k", 199.0, 139.62, rot=90, lx=-3.2, ly=4.6)
nl, nr = 199.0 - 3.81, 199.0 + 3.81
s.wire(188.53, 139.62, nl, 139.62)
s.wire(nr, 139.62, nr + 1.0, 139.62)
s.glabel("SPKR", nr + 1.0, 139.62, 0)

# ---- 6V6GT pair, fixed bias ----------------------------------------------
# V4 is driven from the cathodyne's PLATE (C9, 0.1-400), V5 from its
# CATHODE (C10, 0.1-200) — the split-load pair of outputs the sheet draws.
for y, pref, cref, glref in [(84, "V4", "C9", "RGL1"), (136, "V5", "C10", "RGL2")]:
    if y == 84:
        s.wire(188.53, 70.9, 206.31, 70.9)     # cathodyne plate tee
        s.junction(188.53, 70.9)
        cl, crr = s.series_h("C", cref, ".1u", 210.12, 70.9)
        s.wire(crr, 70.9, 217.74, 70.9)
        s.wire(217.74, 70.9, 217.74, 84)
        gy = 84
        gstop = "R5s"
    else:
        s.junction(196.5, 92)                  # cathodyne cathode node
        cl, crr = s.series_h("C", cref, ".1u", 203, 92)
        s.wire(196.5, 92, cl, 92)
        s.wire(crr, 92, 213, 92)
        s.wire(213, 92, 213, 136)
        s.wire(213, 136, 217.74, 136)
        gy = 136
        gstop = "R6s"
    # The 220k bias feed joins on the COUPLER side of the 1.5k stopper, as both
    # pages draw it: coupler, 220K, then 1500, then the grid (schematic crop
    # 3500,500,5400,2000; layout crop 1300,1480,3450,2500).
    p = s.pentode(pref, "6V6GT", 245.0, gy)
    gl2, gr2 = s.series_h("R", gstop, "1.5k", 223.81, gy)
    s.wire(217.74, gy, gl2, gy)
    s.wire(gr2, gy, p["g1"][0], gy)
    s.junction(217.74, gy)
    s.sym("R", glref, "220k", 217.74, gy + 3.81, lx=-9.4, ly=1.0)
    s.wire(217.74, gy + 7.62, 217.74, gy + 10.16)
    s.glabel("-32V", 217.74, gy + 10.16, 270)
    # screen straight to B+2 (no screen resistor on the G-EE drawing)
    s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 2.54, p["g2"][1])
    s.glabel("B+2", p["g2"][0] + 2.54, p["g2"][1], 0)
    s.gnd(245.0, p["k"][1] + 0)

# ---- output transformer -------------------------------------------------
s.sym("OT_PP", "T3", "OT", 276.0, 110)
s.wire(245.0, 84 - 0.635 - 7.62, 245.0, 73.5)
s.wire(245.0, 73.5, 267.11, 73.5)
s.wire(267.11, 73.5, 267.11, 104.92)
s.wire(245.0, 136 - 0.635 - 7.62, 245.0, 126.5)
s.wire(245.0, 126.5, 262.2, 126.5)
s.wire(262.2, 126.5, 262.2, 115.08)
s.wire(262.2, 115.08, 267.11, 115.08)
s.wire(267.11, 110, 264.57, 110)
s.wire(264.57, 110, 264.57, 107)
# The centre tap takes B+2, the choke's output, with the screens: G-EE runs
# it into the screen line on the schematic (6232x3528, crop 4900,750,5450,1650)
# and letters its RED lead onto the right 6V6GT's pin 4 on the layout
# (6210x3501, crop 1150,2400,2300,3150). Until 2026-10-03 this sheet put it on
# B+1, the reservoir side (V1 audit, 5e4a.md).
s.glabel("B+2", 264.57, 107, 90)
s.wire(284.89, 107.46, 287.43, 107.46)
s.glabel("SPKR", 287.43, 107.46, 0)
s.wire(284.89, 112.54, 287.43, 112.54)
s.glabel("GND", 287.43, 112.54, 0)

# ---- power supply + bias ------------------------------------------------
s.text("Power — 5U4GA, choke, standby · bias: 18k/56k + selenium rect -> -32V (the sheet's footnote: the 18k was 22k)", 25, 167, 1.4)
for x, ref, ht in [(41.91, "V6A", "HT_A"), (54.61, "V6B", "HT_B")]:
    s.glabel(ht, x, 172.5, 90)
    s.wire(x, 172.5, x, 175.16)
    s.diode_tube(ref, "5U4GA", x, 182.78, lx=(-11.4 if ref == "V6A" else 6.0))
    s.wire(x, 190.4, x, 192.8)
s.wire(41.91, 192.8, 82.55, 192.8)
s.junction(54.61, 192.8)
s.junction(66.04, 192.8)
s.sym("C", "C11", "16u", 66.04, 196.61)
s.gnd(66.04, 200.42)
s.glabel("B+1", 82.55, 192.8, 0)
s.wire(82.55, 192.8, 85.09, 192.8)
s.sym("CHOKE", "L1", "choke", 92.71, 192.8, lx=-4.0, ly=-6.4)
s.wire(100.33, 192.8, 116.69, 192.8)
s.junction(105.41, 192.8)
s.glabel("B+2", 105.41, 190.26, 90)
s.wire(105.41, 190.26, 105.41, 192.8)
s.junction(108.86, 192.8)
s.sym("C", "C12", "16u", 108.86, 196.61)
s.gnd(108.86, 200.42)
l, r = s.series_h("R", "RD1", "10k", 120.5, 192.8)
s.wire(r, 192.8, 142.69, 192.8)
s.junction(131.5, 192.8)
s.glabel("B+3", 131.5, 190.26, 90)
s.wire(131.5, 190.26, 131.5, 192.8)
s.junction(135.0, 192.8)
s.sym("C", "C13", "16u", 135.0, 196.61)
s.gnd(135.0, 200.42)
l, r = s.series_h("R", "RD2", "10k", 146.5, 192.8)
s.wire(r, 192.8, 161.0, 192.8)
s.junction(157.5, 192.8)
s.glabel("B+4", 157.5, 190.26, 90)
s.wire(157.5, 190.26, 157.5, 192.8)
s.sym("C", "C14", "8u", 161.0, 196.61)
s.gnd(161.0, 200.42)
# bias supply: HT tap -> 18k -> selenium -> -32V node, 56k bleeder.
# The G-EE drawing runs the 18K from the winding's bias tap INTO the
# rectifier's + end (crop triage 5e4a-D1-schem.png, 6232x3528); until
# 2026-09-10 this row put the rectifier on the tap and the resistor after it.
# (row lifted 12 mm from y=172.72 so nothing reaches the A4 title-block corner)
s.glabel("HT_TAP", 165.1, 175.72, 180)
l, r = s.series_h("R", "RB1", "18k", 170.0, 175.72)
s.wire(165.1, 175.72, l, 175.72)
s.wire(r, 175.72, 176.92, 175.72)
s.sym("DIODE_SS", "D1", "SEL", 182.0, 175.72, lx=-2.0, ly=4.6, rot=180, label_rot=0)
s.wire(187.08, 175.72, 206.12, 175.72)
s.junction(193.04, 175.72)
s.sym("R", "RB2", "56k", 193.04, 179.53)
s.gnd(193.04, 183.34)
s.junction(201.04, 175.72)
s.sym("C", "C15", "100u", 201.04, 179.53, lx=2.2)
s.gnd(201.04, 183.34)
s.glabel("-32V", 206.12, 175.72, 0)

# ---- power transformer ------------------------------------------------
# The 8087-family transformer brings out a BIAS TAP on the HT winding between
# one end and the centre tap — the lead the layout letters RED-BLUE — and the
# factory sheet draws the bias feed from that fourth winding terminal, never
# from a rectifier plate. Mains switch, fuse and the 5 V / 6.3 V windings are
# not drawn.
pt = s.pt("T1", "PT", 242, 191, tap=True)
s.wire(pt["pri1"][0], pt["pri1"][1], pt["pri1"][0] - 4, pt["pri1"][1])
s.glabel("MAINS", pt["pri1"][0] - 4, pt["pri1"][1], 180)
s.wire(pt["pri2"][0], pt["pri2"][1], pt["pri2"][0] - 4, pt["pri2"][1])
s.glabel("MAINS N", pt["pri2"][0] - 4, pt["pri2"][1], 180)
s.wire(pt["ht_a"][0], pt["ht_a"][1], pt["ht_a"][0] + 12, pt["ht_a"][1])
s.glabel("HT_A", pt["ht_a"][0] + 12, pt["ht_a"][1], 0)
s.wire(pt["tap"][0], pt["tap"][1], pt["tap"][0] + 2, pt["tap"][1])
s.glabel("HT_TAP", pt["tap"][0] + 2, pt["tap"][1], 0)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], pt["ht_ct"][0] + 12, pt["ht_ct"][1])
s.gnd(pt["ht_ct"][0] + 12, pt["ht_ct"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], pt["ht_b"][0] + 4, pt["ht_b"][1])
s.glabel("HT_B", pt["ht_b"][0] + 4, pt["ht_b"][1], 0)

s.write(OUT, [
    "Heaters, mains switch, fuse and standby omitted — see the netlist and the sources list",
])
print(f"wrote {OUT}")
