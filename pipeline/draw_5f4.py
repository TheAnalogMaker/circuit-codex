#!/usr/bin/env python3
"""Generate amps/5f4/schematic.kicad_sch from the stage-template library.

Values per the published 5F4 (C-EG) drawing (see amps/5f4/meta.yaml). The
circuit is redrawn from the extracted component list, not traced.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "5f4" / "schematic.kicad_sch"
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
    # Jack 2 has its own 68k into the same grid: C-EG draws four jacks and
    # four 68 Ks, two per channel, on both pages (schematic 6352x3744, crop
    # 0,850,900,2550; layout 6330x3228, crop 5200,450,6330,2350). Jack 2's
    # contact rests on jack 1's tip and jack 1's on ground; the labels here do
    # not draw the contacts. Until 2026-10-03 this sheet drew one 68k per
    # channel (V1 audit, 5f4.md).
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
# The C-EG layout puts the gain stage on pins 1/2/3 and the follower on 6/7/8
# (6330x3228, crop 4350,2050,5450,3000): V2A is datasheet unit 2, V2B unit 1.
t2a = s.triode("V2A", "12AX7", 101.6, 109, unit=2)
s.wire(91.44, 109, t2a["g"][0], 109)
s.wire(101.6, 116.62, 101.6, 118)
s.shunt_rc("RK2", "1.5k", "C4", "25u", 101.6, 118)
s.plate_load("RL3", "100k", t2a["p"], "B+4")
# 4.7M feedback to the V2A grid (≈0 V DC) — the C-EG sheet returns it from
# the tone network's bass-branch node (the far side of the 0.1 µF coupler),
# NOT from the stack output
s.junction(91.44, 74.71)
s.wire(91.44, 74.71, 91.44, 72)
fl, fr = s.series_h("R", "RF1", "4.7M", 120, 72)
s.wire(91.44, 72, fl, 72)
s.wire(fr, 72, 137, 72)
s.wire(137, 72, 137, 119.5)             # down to node B (crossing = no join)
# direct-coupled CF: grid from the plate stub tee
tee = 109 - 7.62 - 3.48
s.wire(101.6, tee, 108.9, tee)
s.junction(101.6, tee)
tcf = s.triode("V2B", "12AX7 CF", 116.84, 109, unit=1)
s.wire(108.9, tee, 108.9, 109)
s.wire(108.9, 109, tcf["g"][0], 109)
s.wire(116.84, 101.38, 116.84, 98.5)
s.glabel("B+4", 116.84, 98.5, 90)      # CF plate straight to the rail
s.wire(116.84, 116.62, 116.84, 119.5)
s.junction(116.84, 119.5)
s.sym("R", "RKCF", "100k", 116.84, 123.31)
s.gnd(116.84, 127.12)

# ---- tone network (treble/bass, split) ----------------------------------
# Wired as the published 5F4 (C-EG) schematic draws it — NOT a two-knob cut
# of the Bassman ladder. Two branches leave the cathode follower and
# recombine at the phase inverter's grid:
#   treble: A -> 250 pF -> treble pot; its far end -> .01 -> ground; the
#           wiper is the output;
#   bass:   A -> .1-200 -> node B (220k to ground, 4.7M feedback return)
#           -> 100k -> the BASS POT'S WIPER (clockwise lug -> .005 -> ground,
#           counter-clockwise lug grounded outright) -> 220k -> the output node.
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
s.junction(137, 119.5)                  # node B: 220k leak + 4.7M feedback
s.sym("R", "RSH", "220k", 137, 123.31)
s.gnd(137, 127.12)
sl, sr = s.series_h("R", "RSL", "100k", 143, 119.5)
s.wire(137, 119.5, sl, 119.5)
s.wire(sr, 119.5, 149, 119.5)
s.junction(149, 119.5)                  # node W: injected at the bass wiper
s.wire(149, 119.5, 149, 132.5)
# Mirrored, so pin 1 (clockwise) is the lower end: the layout page grounds the
# Bass control's left lug, as on both volumes, and takes the right one to .005.
s.sym("POT", "VR4", "1M bass", 143.92, 132.5, mirror="x")
s.gnd(143.92, 128.69, 90)               # counter-clockwise lug grounded outright
s.sym("C", "C7", ".005u", 143.92, 140.12)  # clockwise lug -> .005 -> gnd
s.gnd(143.92, 143.93)
# W -> 220k -> the output node
rsl2, rsr2 = s.series_h("R", "RSR", "220k", 156, 119.5)
s.wire(149, 119.5, rsl2, 119.5)
s.wire(rsr2, 119.5, 163, 119.5)
s.junction(163, 119.5)

# ---- phase inverter: driver (V3A) + split-load cathodyne (V3B) ----------
# The C-EG sheet draws no long-tailed pair: V3A is a plain cathode-biased
# gain stage (100k plate, 1.5k cathode at +1.7 V) fed DC-direct from the
# tone network; its plate couples through C8 0.02 µF into the cathodyne
# V3B, whose 1M grid leak returns to the 1.5k/56k cathode junction and
# whose plate and cathode each drive an output grid through 0.1 µF.
# Socket basing from the factory layout (6330×3228): the driver's +213 V plate
# lands on socket pin 1 and the cathodyne's +270 V plate on pin 6, so V3A is
# datasheet unit 2 (1/2/3) and V3B unit 1 (6/7/8).
bt = s.triode("V3A", "12AX7", 188.53, 132, lx=8.8, unit=2)   # driver (drawn below)
s.wire(163, 132, bt["g"][0], 132)
tp = s.triode("V3B", "12AX7", 188.53, 82, unit=1)    # cathodyne (drawn above)
s.plate_load("RLA", "100k", bt["p"], "B+3")
s.plate_load("RLB", "56k", tp["p"], "B+3")
# driver cathode: 1.5k to ground; the 56k NFB + presence land here
s.sym("R", "RK3", "1.5k", 188.53, 143.43)
s.gnd(188.53, 147.24)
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

# ---- negative feedback + presence, both on the driver's cathode ---------
# The C-EG sheet returns 56k from the speaker to V3A's cathode and hangs the
# 5k presence pot on that same node, its wiper bleeding to ground through
# 0.1 uF. All three sit at ~0 V DC, so the DC model leaves them out — but the
# drawing carries them, so this schematic draws them rather than naming them
# in a note.
s.junction(188.53, 139.62)
s.wire(188.53, 139.62, 172, 139.62)
s.wire(172, 139.62, 172, 149)
s.junction(172, 149)
nl, nr = s.series_h("R", "RNF", "56k", 160, 149)
s.wire(nr, 149, 172, 149)
s.wire(152, 149, nl, 149)
s.glabel("SPKR", 152, 149, 180)
s.sym("POT", "VR6", "5k pres", 172, 152.81)
# C-EG: the presence track's far end is NOT grounded — the schematic leaves
# it open and the layout page bows that lug to the wiper, so the 5k is a
# rheostat from the cathode into the 0.1 uF. Grounded here until 2026-10-03,
# which drew a 5k DC path from the cathode to ground (V1 audit, 5f4.md).
s.wire(172, 156.62, 177.08, 156.62)
s.wire(177.08, 156.62, 177.08, 152.81)        # far end strapped to the wiper
s.wire(177.08, 152.81, 184, 152.81)           # presence wiper -> 0.1 uF -> gnd
s.sym("C", "C17", ".1u", 184, 156.62)
s.gnd(184, 160.43)

# ---- 6L6G pair, fixed bias ----------------------------------------------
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
    # The 220k leak meets the coupler AHEAD of the 1.5k stopper, on both C-EG
    # pages (schematic 6352x3744, crop 4600,1100,5600,2000; on the layout the
    # leak's eyelet feeds socket pin 6 and the 1500 runs from 6 to pin 5).
    # netlist.cir returns the leak to NG51/NG52 to match.
    p = s.pentode(pref, "6L6G", 245.0, gy)
    gl2, gr2 = s.series_h("R", gstop, "1.5k", 223.81, gy)
    s.wire(217.74, gy, gl2, gy)
    s.wire(gr2, gy, p["g1"][0], gy)
    s.junction(217.74, gy)
    s.sym("R", glref, "220k", 217.74, gy + 3.81, lx=-9.4, ly=1.0)
    s.wire(217.74, gy + 7.62, 217.74, gy + 10.16)
    s.glabel("-40V", 217.74, gy + 10.16, 270)
    # screen straight to B+2 (no screen resistor on the C-EG drawing)
    s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 2.54, p["g2"][1])
    s.glabel("B+2", p["g2"][0] + 2.54, p["g2"][1], 0)
    s.gnd(245.0, p["k"][1] + 0)

# ---- output transformer -------------------------------------------------
s.sym("OT_PP", "T3", "45216", 276.0, 110)
s.wire(245.0, 84 - 0.635 - 7.62, 245.0, 73.5)
s.wire(245.0, 73.5, 267.11, 73.5)
s.wire(267.11, 73.5, 267.11, 104.92)
s.wire(245.0, 136 - 0.635 - 7.62, 245.0, 126.5)
s.wire(245.0, 126.5, 262.2, 126.5)
s.wire(262.2, 126.5, 262.2, 115.08)
s.wire(262.2, 115.08, 267.11, 115.08)
s.wire(267.11, 110, 264.57, 110)
s.wire(264.57, 110, 264.57, 107)
# The centre tap takes B+2, the choke's output, with the screens: C-EG runs
# it into the screen line on the schematic (6352x3744, crop 5250,1100,5750,2450)
# and letters its RED lead onto the right 6L6G's pin 4 on the layout
# (6330x3228, crop 1400,2200,2000,2850). Until 2026-10-03 this sheet put it on
# B+1, the reservoir side (V1 audit, 5f4.md).
s.glabel("B+2", 264.57, 107, 90)
s.wire(284.89, 107.46, 287.43, 107.46)
s.glabel("SPKR", 287.43, 107.46, 0)
s.wire(284.89, 112.54, 287.43, 112.54)
s.glabel("GND", 287.43, 112.54, 0)

# ---- power supply + bias ------------------------------------------------
s.text("Power — PT 8087, 5U4G, choke 14684 · bias: 6.8k/56k + selenium rect -> -40V", 25, 170, 1.4)
for x, ref, ht in [(41.91, "V6A", "HT_A"), (54.61, "V6B", "HT_B")]:
    s.glabel(ht, x, 175.5, 90)
    s.wire(x, 175.5, x, 178.16)
    s.diode_tube(ref, "5U4G", x, 185.78, lx=(-11.4 if ref == "V6A" else 6.0))
    s.wire(x, 193.4, x, 195.8)
s.wire(41.91, 195.8, 82.55, 195.8)
s.junction(54.61, 195.8)
s.junction(66.04, 195.8)
s.sym("C", "C11", "16u", 66.04, 199.61)
s.gnd(66.04, 203.42)
s.glabel("B+1", 82.55, 195.8, 0)
s.wire(82.55, 195.8, 85.09, 195.8)
s.sym("CHOKE", "L1", "14684", 92.71, 195.8, lx=-4.0, ly=-6.4)
s.wire(100.33, 195.8, 116.69, 195.8)
s.junction(105.41, 195.8)
s.glabel("B+2", 105.41, 193.26, 90)
s.wire(105.41, 193.26, 105.41, 195.8)
s.junction(108.86, 195.8)
s.sym("C", "C12", "16u", 108.86, 199.61)
s.gnd(108.86, 203.42)
l, r = s.series_h("R", "RD1", "10k", 120.5, 195.8)
s.wire(r, 195.8, 142.69, 195.8)
s.junction(131.5, 195.8)
s.glabel("B+3", 131.5, 193.26, 90)
s.wire(131.5, 193.26, 131.5, 195.8)
s.junction(135.0, 195.8)
s.sym("C", "C13", "16u", 135.0, 199.61)
s.gnd(135.0, 203.42)
l, r = s.series_h("R", "RD2", "10k", 146.5, 195.8)
s.wire(r, 195.8, 161.0, 195.8)
s.junction(157.5, 195.8)
s.glabel("B+4", 157.5, 193.26, 90)
s.wire(157.5, 193.26, 157.5, 195.8)
s.sym("C", "C14", "8u", 161.0, 199.61)
s.gnd(161.0, 203.42)
# bias supply: HT tap -> 6.8k -> selenium -> -40V node, 56k bleeder.
# The factory drawing runs the 6.8k from the winding's bias tap INTO the
# rectifier's + end (crop triage 5f4-D1-schem.png, 6352x3744); until 2026-09-10 this row put the
# rectifier on the tap and the resistor after it.
# (row lifted 12 mm from y=172.72 so nothing reaches the A4 title-block corner)
s.glabel("HT_TAP", 165.1, 178.72, 180)
l, r = s.series_h("R", "RB1", "6.8k", 170.0, 178.72)
s.wire(165.1, 178.72, l, 178.72)
s.wire(r, 178.72, 180.92, 178.72)          # under C17's ground flag: a wire, not a body
s.sym("DIODE_SS", "D1", "SEL", 186.0, 178.72, lx=-2.0, ly=4.6, rot=180, label_rot=0)
s.wire(191.08, 178.72, 206.12, 178.72)
s.junction(193.04, 178.72)
s.sym("R", "RB2", "56k", 193.04, 182.53)
s.gnd(193.04, 186.34)
s.junction(201.04, 178.72)
s.sym("C", "C15", "100u", 201.04, 182.53, lx=2.2)
s.gnd(201.04, 186.34)
s.glabel("-40V", 206.12, 178.72, 0)

# ---- power transformer ------------------------------------------------
# The 8087-family transformer brings out a BIAS TAP on the HT winding between
# one end and the centre tap — the lead the layout letters RED-BLUE — and the
# factory sheet draws the bias feed from that fourth winding terminal, never
# from a rectifier plate. Mains switch, fuse and the 5 V / 6.3 V windings are
# not drawn.
pt = s.pt("T1", "8087", 242, 194, tap=True)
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
