#!/usr/bin/env python3
"""Generate amps/5f6a/schematic.kicad_sch from the stage-template library.

Values per the published 5F6-A (I-EG) drawing (see amps/5f6a/meta.yaml).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "5f6a" / "schematic.kicad_sch"
s = Sch()

# ---- V1 12AY7, bright + normal channels, shared 820R/250u cathode -------
for ch, (y, jack, gref, pref, plref, cref, vref, mref) in enumerate([
        (92, "BRIGHT", "RG1", "V1A", "RL1", "C1", "VR1", "RM1"),
        (126, "NORMAL", "RG2", "V1B", "RL2", "C2", "VR2", "RM2")]):
    s.glabel(jack, 26, y, 180)
    s.wire(26, y, 30.48, y)
    l, r = s.series_h("R", f"R{ch + 1}s", "68k", 34.29, y)
    s.wire(30.48, y, l, y)
    t = s.triode(pref, "12AY7", 49.53, y)
    s.wire(r, y, t["g"][0], y)
    # Jack 2 has its own 68k into the same grid: I-EG draws four jacks and
    # four 68 Ks, two per channel, on both pages (schematic 6412x3947, crop
    # 0,750,1950,2800; layout 6402x3641, crop 4600,300,6402,2400). Jack 2's
    # contact rests on jack 1's tip and jack 1's on ground; the labels here do
    # not draw the contacts. Until 2026-10-03 this sheet drew one 68k per
    # channel (V1 audit, 5f6a.md).
    s.glabel(f"{jack} 2", 26, y - 8, 180)
    s.wire(26, y - 8, 30.48, y - 8)
    l2, r2 = s.series_h("R", f"R{ch + 3}s", "68k", 34.29, y - 8)
    s.wire(r2, y - 8, 40.5, y - 8)
    s.wire(40.5, y - 8, 40.5, y)
    s.junction(40.5, y)
    # the 1M grid leak hangs at the jack, ahead of the 68k stopper, as the
    # factory schematic and layout both draw it
    s.junction(28.5, y)
    s.sym("R", gref, "1M", 28.5, y + 3.81)
    s.gnd(28.5, y + 7.62)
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
s.text("100 pF bright cap across VR1 omitted (AC only)", 56, 76, 1.1)

# shared cathode
s.wire(49.53, 99.62, 49.53, 103)
s.wire(49.53, 103, 56.13, 103)
s.wire(49.53, 133.62, 49.53, 137)
s.wire(49.53, 137, 56.13, 137)
s.wire(56.13, 103, 56.13, 140)
s.junction(56.13, 137)
s.shunt_rc("RK1", "820", "C3", "250u", 56.13, 140)

# ---- V2A + DC-coupled cathode follower ---------------------------------
# The I-EG layout puts the gain stage on pins 1/2/3 and the follower on 6/7/8
# (6402x3641, crop 4600,2300,5500,3150): V2A is datasheet unit 2, V2B unit 1.
t2a = s.triode("V2A", "12AX7", 101.6, 109, unit=2)
s.wire(91.44, 109, t2a["g"][0], 109)
s.wire(101.6, 116.62, 101.6, 119)
s.sym("R", "RK2", "820", 101.6, 122.81)
s.gnd(101.6, 126.62)
s.plate_load("RL3", "100k", t2a["p"], "B+4")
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

# ---- TMB tone stack -----------------------------------------------------
# Wired as the published 5F6-A (I-EG) schematic draws it — the same ladder
# network as the 5F6, NOT the "canonical FMV" idealisation:
#   node A = cathode-follower output: 250 pF to the treble pot AND the 56k slope;
#   node B = the slope's foot: one 0.02 uF to the treble-bottom/bass node, the
#            other 0.02 uF to the MIDDLE POT'S WIPER;
#   the bass pot is a rheostat (wiper strapped to its hot lug) in series down
#   the ladder, and the stack's output is the TREBLE WIPER ALONE.
# Unlike the 5F6, the middle pot's foot runs straight to ground — the presence
# control moved to the phase-inverter tail. The factory 5F6-A layout sheet
# puts the pots on the same nodes (treble lead on the bass wiper, the bass
# pot's far lug bare; the strap here is the same rheostat, middle wiper fed from the second 0.02 uF, treble wiper out).
s.wire(116.84, 119.5, 124.46, 119.5)
s.junction(124.46, 119.5)
s.wire(124.46, 119.5, 124.46, 94)      # node A up to the 250 pF branch
s.wire(124.46, 94, 140.19, 94)
sl, sr = s.series_h("R", "RSL", "56k", 128.27, 119.5)
s.wire(sr, 119.5, 137, 119.5)
tl, tr = s.series_h("C", "C4", "250p", 144, 94)
s.wire(tr, 94, 152.4, 94)
s.sym("POT", "VR3", "250k treb", 152.4, 97.81)
# node B -> 0.02 uF to the treble-bottom/bass node, 0.02 uF to the mid wiper
s.junction(137, 119.5)
s.wire(137, 119.5, 137, 106)
bl, br = s.series_h("C", "C5", ".02u", 144, 106)
s.wire(137, 106, bl, 106)
s.wire(br, 106, 152.4, 106)
s.wire(137, 119.5, 137, 143)
b2l, b2r = s.series_h("C", "C5b", ".02u", 144, 143)
s.wire(137, 143, b2l, 143)
s.wire(b2r, 143, 161, 143)
s.wire(161, 143, 161, 121.81)
s.wire(161, 121.81, 157.48, 121.81)    # -> middle wiper
# the stack column: treble -> bass -> middle -> ground
s.wire(152.4, 101.62, 152.4, 106)      # treble bottom lug -> bass node
s.sym("POT", "VR4", "1M bass", 152.4, 109.81)
s.wire(157.48, 109.81, 166, 109.81)    # bass wiper strapped to its hot lug (rheostat)
s.wire(166, 109.81, 166, 106)
s.wire(166, 106, 152.4, 106)
s.junction(152.4, 106)
s.wire(152.4, 113.62, 152.4, 118)
s.sym("POT", "VR5", "25k mid", 152.4, 121.81)
s.gnd(152.4, 125.62)
# treble wiper = stack output
s.wire(157.48, 97.81, 157.48, 92)

# ---- long-tailed-pair phase inverter ------------------------------------
ol, orr = s.series_h("C", "C6", ".02u", 162, 92)
s.wire(157.48, 92, ol, 92)
s.wire(orr, 92, 168.91, 92)
# The I-EG layout wires the 82k-plate (input) triode on pins 1/2/3 (+235 V -> 1,
# +22 V -> 2) and the 100k triode on 6/7/8 (crop triage 5f6a-V3-wires-*.png,
# 6402x3641): V3A is datasheet unit 2, V3B unit 1.
tp = s.triode("V3A", "12AX7", 176.53, 92, unit=2)
s.wire(168.91, 92, tp["g"][0], 92)
bt = s.triode("V3B", "12AX7", 176.53, 126, unit=1)
s.plate_load("RLA", "82k 5%", tp["p"], "B+3")
s.plate_load("RLB", "100k 5%", bt["p"], "B+3")
# shared tail: cathodes -> 470 -> J -> 10k -> the tail's foot (NOT ground)
s.wire(176.53, 99.62, 176.53, 102)
s.wire(176.53, 102, 182.88, 102)
s.wire(176.53, 133.62, 176.53, 136)
s.wire(176.53, 136, 182.88, 136)
s.wire(182.88, 102, 182.88, 136)
s.junction(182.88, 109)
s.sym("R", "RTAIL", "470", 187.96, 109 + 3.81, lx=2.0)
s.wire(182.88, 109, 187.96, 109)
s.junction(187.96, 116.62)
s.sym("R", "RT2", "10k", 187.96, 120.43)
# both grid leaks to the junction
s.wire(168.91, 92, 168.91, 99)
s.junction(168.91, 92)
s.sym("R", "RGA", "1M", 168.91, 102.81, lx=-9.4)
s.wire(168.91, 106.62, 168.91, 116.62)
s.wire(168.91, 116.62, 187.96, 116.62)
s.wire(168.91, 126, 168.91, 122)        # bottom grid
s.wire(168.91, 126, bt["g"][0], 126)
s.junction(168.91, 126)
s.sym("R", "RGB", "1M", 168.91, 118.19, lx=-9.4)
# V3B's grid is held to the tail's FOOT by 0.1 uF, not to the junction: the
# I-EG schematic lands it on the vertical the 10k, the 27k and the presence
# pot share, and the layout puts it on the 10k's top eyelet.
s.sym("C", "C7", ".1u", 168.91, 129.81, lx=-5.9)
s.wire(168.91, 133.62, 168.91, 140)
s.wire(168.91, 140, 187.96, 140)
# 47 pF across the two plates
s.junction(190, 80.9)
s.wire(190, 80.9, 190, 93)
s.sym("C", "C17", "47p", 190, 96.81)
s.wire(190, 100.62, 190, 114.9)
s.junction(190, 114.9)

# ---- negative feedback + presence, at the phase-inverter tail's foot ----
# This is the 5F6-A's headline change from the 5F6: the presence pot and the
# feedback return leave the tone stack's ground leg and land at the foot of
# the phase-inverter tail — the 10k's far end, a node of its own that also
# carries C7. The 10k does not return to ground: the 27k to the speaker (DC
# ground through the OT secondary) and the pot's 5k track are its DC returns,
# the pot's lower lug grounded and 0.1 uF on its wiper, as I-EG draws them.
s.wire(187.96, 124.24, 187.96, 147)     # RT2's foot, straight down the node
s.junction(187.96, 140)
s.junction(187.96, 147)
nl, nr = s.series_h("R", "RNF", "27k", 170, 147)
s.wire(nr, 147, 187.96, 147)
s.wire(158, 147, nl, 147)
s.glabel("SPKR", 158, 147, 180)
s.sym("POT", "VR6", "5k pres", 187.96, 150.81)
s.gnd(187.96, 154.62)
s.wire(193.04, 150.81, 196, 150.81)          # presence wiper -> 0.1 uF -> gnd
s.sym("C", "C16", ".1u", 196, 154.62)
s.gnd(196, 158.43)

# ---- 5881 pair, fixed bias ----------------------------------------------
for y, pref, cref, glref, sref in [(84, "V4", "C8", "RGL1", "RS1"), (136, "V5", "C9", "RGL2", "RS2")]:
    ty = 92 - 7.62 - 3.48 if y == 84 else 126 + 7.62 + 3.48
    src_y = 80.9 if y == 84 else 137.1  # PI plate stub tees
    # coupler from PI plate tee
    if y == 84:
        s.wire(176.53, 80.9, 194.31, 80.9)
        s.junction(176.53, 80.9)
        cl, crr = s.series_h("C", cref, ".1u", 198.12, 80.9)
        s.wire(crr, 80.9, 205.74, 80.9)
        s.wire(205.74, 80.9, 205.74, 84)
        gy = 84
    else:
        s.wire(176.53, 114.9, 191.77, 114.9)   # lower PI plate tee (above V)
        s.junction(176.53, 114.9)
        cl, crr = s.series_h("C", cref, ".1u", 195.58, 114.9)
        s.wire(crr, 114.9, 205.74, 114.9)
        s.wire(205.74, 114.9, 205.74, 136)
        gy = 136
    p = s.pentode(pref, "5881", 215.9, gy)
    s.wire(205.74, gy, p["g1"][0], gy)
    s.junction(205.74, gy)
    s.sym("R", glref, "220k", 205.74, gy + 3.81)
    s.wire(205.74, gy + 7.62, 205.74, gy + 10.16)
    s.glabel("-48V", 205.74, gy + 10.16, 270)
    # screen resistor to B+2
    s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 1.9, p["g2"][1])
    sl2, sr2 = s.series_h("R", sref, "470 1W", p["g2"][0] + 5.71, p["g2"][1])
    s.wire(sr2, p["g2"][1], p["g2"][0] + 11.5, p["g2"][1])
    s.glabel("B+2", p["g2"][0] + 11.5, p["g2"][1], 0)
    s.gnd(215.9, p["k"][1] + 0)

# ---- output transformer -------------------------------------------------
s.sym("OT_PP", "T3", "45249", 243.84, 110)
s.wire(215.9, 84 - 0.635 - 7.62, 215.9, 73.5)
s.wire(215.9, 73.5, 234.95, 73.5)
s.wire(234.95, 73.5, 234.95, 104.92)
s.wire(215.9, 136 - 0.635 - 7.62, 215.9, 126.5)
s.wire(215.9, 126.5, 230, 126.5)
s.wire(230, 126.5, 230, 115.08)
s.wire(230, 115.08, 234.95, 115.08)
s.wire(234.95, 110, 232.41, 110)
s.wire(232.41, 110, 232.41, 107)
s.glabel("B+1", 232.41, 107, 90)
s.wire(252.73, 107.46, 255.27, 107.46)
s.glabel("SPKR", 255.27, 107.46, 0)
s.wire(252.73, 112.54, 255.27, 112.54)
s.glabel("GND", 255.27, 112.54, 0)

# ---- power supply + bias ------------------------------------------------
s.text("Power — 325-0-325 (PT 8087), GZ34, choke 14684 · bias: selenium rect, 15k/56k, 8u/150V x2 -> -48V", 25, 158, 1.4)
for x, ref, ht in [(41.91, "V6A", "HT_A"), (54.61, "V6B", "HT_B")]:
    s.glabel(ht, x, 157.5, 90)
    s.wire(x, 157.5, x, 160.16)
    s.diode_tube(ref, "GZ34", x, 167.78, lx=(-11.4 if ref == "V6A" else 6.0))
    s.wire(x, 175.4, x, 177.8)
s.wire(41.91, 177.8, 82.55, 177.8)
s.junction(54.61, 177.8)
s.junction(66.04, 177.8)
s.sym("C", "C11", "20u", 66.04, 181.61)
s.gnd(66.04, 185.42)
# The I-EG schematic hangs TWO 20-600 cans on the +432 V node, right of the
# choke (40 µF of reservoir); until 2026-10-03 this sheet drew one.
s.junction(73.66, 177.8)
s.sym("C", "C11b", "20u", 73.66, 181.61)
s.gnd(73.66, 185.42)
s.glabel("B+1", 82.55, 177.8, 0)
s.wire(82.55, 177.8, 85.09, 177.8)
s.sym("CHOKE", "L1", "14684", 92.71, 177.8, lx=-4.0, ly=-6.4)
s.wire(100.33, 177.8, 111.76, 177.8)
s.junction(105.41, 177.8)
s.glabel("B+2", 105.41, 175.26, 90)
s.wire(105.41, 175.26, 105.41, 177.8)
s.junction(108.86, 177.8)
s.sym("C", "C12", "20u", 108.86, 181.61)
s.gnd(108.86, 185.42)
l, r = s.series_h("R", "RD1", "4.7k", 115.57, 177.8)
s.wire(r, 177.8, 127, 177.8)
s.junction(121.92, 177.8)
s.glabel("B+3", 121.92, 175.26, 90)
s.wire(121.92, 175.26, 121.92, 177.8)
s.junction(124.46, 177.8)
s.sym("C", "C13", "20u", 124.46, 181.61)
s.gnd(124.46, 185.42)
l, r = s.series_h("R", "RD2", "10k", 130.81, 177.8)
s.wire(r, 177.8, 142.24, 177.8)
s.junction(137.16, 177.8)
s.glabel("B+4", 137.16, 175.26, 90)
s.wire(137.16, 175.26, 137.16, 177.8)
s.sym("C", "C14", "8u", 142.24, 181.61)
s.gnd(142.24, 185.42)
# bias supply (compact): HT tap -> diode -> 15k -> -48V node, 56k bleeder
s.glabel("HT_TAP", 138.1, 196.0, 180)   # the bias tap: its own winding terminal, between an HT end and the centre tap
s.wire(138.1, 196.0, 141.91, 196.0)
s.sym("DIODE_SS", "D1", "SEL", 146.99, 196.0, lx=-2.0, ly=-5.4, rot=180, label_rot=0)
s.wire(152.07, 196.0, 155.88, 196.0)
s.junction(154.5, 196.0)
s.sym("C", "C15b", "8u", 154.5, 199.81)
s.gnd(154.5, 203.62)
l, r = s.series_h("R", "RB1", "15k", 159.69, 196.0)
s.wire(155.88, 196.0, l, 196.0)
s.wire(r, 196.0, 171.12, 196.0)
s.junction(166.04, 196.0)
# RB2's lettering is authored into the one clear pocket of this cramped block:
# above the supply wire, right of RB1's vertical lettering, left of the -48V
# flag. The fallback anchor put "RB2"/"56k" in the 2.5 mm channel beside C15,
# where the rendered glyphs (wider than the placer's old estimate) printed
# through RB2's own body and into C15b's designator.
s.sym("R", "RB2", "56k", 166.04, 199.81, lx=-4.2, ly=-9.1)
s.gnd(166.04, 203.62)
s.junction(168.58, 196.0)
s.sym("C", "C15", "8u", 168.58, 199.81, lx=2.2)
s.gnd(168.58, 203.62)
s.glabel("-48V", 171.12, 196.0, 0)

s.write(OUT, [
    "Heaters, PT primary and standby omitted — see the netlist and the sources list",
])
print(f"wrote {OUT}")
