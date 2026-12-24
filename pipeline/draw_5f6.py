#!/usr/bin/env python3
"""Generate amps/5f6/schematic.kicad_sch from the stage-template library.

Values per the published 5F6 (F-EG) drawing (see amps/5f6/meta.yaml). The 5F6
differs from its 5F6-A revision in four places, all drawn here: the 83
mercury-vapour rectifier, the 5 kΩ presence control sitting in the tone stack's
ground leg (with the 27 kΩ feedback resistor landing on that same junction and a
0.1 µF cap from the presence wiper to ground), the 1.5 kΩ output grid stoppers,
and 100 Ω screen resistors.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "5f6" / "schematic.kicad_sch"
s = Sch()


def slide(since: int, dx: float, dy: float = 0.0) -> None:
    """Move a finished block, everything drawn since item `since`, as one piece."""
    s.items[since:] = [(k, [(x + dx, y + dy) for x, y in p], e) for k, p, e in s.items[since:]]


# ---- V1 12AY7, bright + normal channels, shared 820R/250u cathode -------
for ch, (y, jack, sref, gref, pref, plref, cref, vref, mref) in enumerate([
        (92, "BRIGHT", "R1s", "RG1", "V1A", "RL1", "C1", "VR1", "RM1"),
        (132, "NORMAL", "R2s", "RG2", "V1B", "RL2", "C2", "VR2", "RM2")]):
    s.glabel(jack, 26, y, 180)
    s.wire(26, y, 30.48, y)
    l, r = s.series_h("R", sref, "68k", 34.29, y)
    s.wire(30.48, y, l, y)
    t = s.triode(pref, "12AY7", 49.53, y)
    s.wire(r, y, t["g"][0], y)
    # Jack 2 has its own 68k into the same grid: F-EG draws four jacks and
    # four 68 Ks, two per channel, on both pages (schematic 6039x3508, crop
    # 0,850,1300,2550; layout 6286x3564, crop 4950,450,6000,2250). Jack 2's
    # contact rests on jack 1's tip and jack 1's on ground; the labels here do
    # not draw the contacts. Until 2026-10-03 this sheet drew one 68k per
    # channel (V1 audit, 5f6.md).
    s.glabel(f"{jack} 2", 26, y - 8, 180)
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
s.note("100 pF bright cap across VR1 omitted (AC only) ")# shared cathode
s.wire(49.53, 99.62, 49.53, 103)
s.wire(49.53, 103, 56.13, 103)
s.wire(49.53, 139.62, 49.53, 143)
s.wire(49.53, 143, 56.13, 143)
s.wire(56.13, 103, 56.13, 146)
s.junction(56.13, 143)
s.shunt_rc("RK1", "820", "C3", "250u", 56.13, 146)
s.junction(56.13, 146)
s.junction(56.13, 153.62)

# ---- V2A + DC-coupled cathode follower ---------------------------------
# The factory layout sheet wires this stage to socket pins 1/2/3, so the second
# gain stage is the valve's unit 2 and the cathode follower it feeds is unit 1 —
# the reverse of the corpus default. The letters keep signal order.
t2a = s.triode("V2A", "12AX7", 101.6, 109, unit=2)
s.wire(91.44, 109, t2a["g"][0], 109)
s.wire(101.6, 116.62, 101.6, 119)
s.sym("R", "RK2", "820", 101.6, 122.81)
s.sym("C", "C4", "25u", 109.22, 122.81)
s.wire(101.6, 119, 109.22, 119)
s.wire(101.6, 126.62, 109.22, 126.62)
s.junction(101.6, 119)
s.junction(101.6, 126.62)
s.gnd(101.6, 126.62)
s.plate_load("RL3", "100k", t2a["p"], "B+4")
# direct-coupled CF: grid from the plate stub tee
tee = 109 - 7.62 - 3.48
CF_DX = 8.0                             # room for V2A's lettering before the follower
s.wire(101.6, tee, 108.9 + CF_DX, tee)
s.junction(101.6, tee)
cf = len(s.items)
tcf = s.triode("V2B", "12AX7 CF", 116.84, 109, unit=1)   # the other half of V2A's bottle
s.wire(108.9, tee, 108.9, 109)
s.wire(108.9, 109, tcf["g"][0], 109)
s.wire(116.84, 101.38, 116.84, 98.5)
s.glabel("B+4", 116.84, 98.5, 90)      # CF plate straight to the rail
s.wire(116.84, 116.62, 116.84, 119.5)
s.junction(116.84, 119.5)
s.sym("R", "RKCF", "100k", 116.84, 123.31)
s.gnd(116.84, 127.12)

# ---- TMB tone stack, presence in the ground leg -------------------------
# Wired as the published 5F6 (F-EG) schematic draws it — NOT the later
# "canonical FMV" idealisation:
#   node A = cathode-follower output: 250 pF to the treble pot AND the 56k slope;
#   node B = the slope's foot: one 0.02 uF to the treble-bottom/bass node, the
#            other 0.02 uF to the MIDDLE POT'S WIPER;
#   the bass pot is a rheostat (wiper strapped to its hot lug) in series down
#   the ladder, and the stack's output is the TREBLE WIPER ALONE.
# The factory 5F6 layout sheet puts the pots on the same nodes (treble lead on the
# bass wiper, the bass pot's far lug bare; the strap here is the same rheostat,
# middle wiper fed by the second 0.02 uF, treble wiper out).
ST_DX = 11.0                            # and for the follower's, before the stack
s.wire(116.84, 119.5, 124.46 + ST_DX, 119.5)
stack = len(s.items)
s.junction(124.46, 119.5)
s.wire(124.46, 119.5, 124.46, 94)      # node A up to the 250 pF branch
s.wire(124.46, 94, 140.19, 94)
sl, sr = s.series_h("R", "RSL", "56k", 128.27, 119.5)
s.wire(sr, 119.5, 137, 119.5)
tl, tr = s.series_h("C", "C5", "250p", 144, 94)
s.wire(tr, 94, 152.4, 94)
s.sym("POT", "VR3", "250k treb", 152.4, 97.81)
# node B -> 0.02 uF to the treble-bottom/bass node, 0.02 uF to the mid wiper
s.junction(137, 119.5)
s.wire(137, 119.5, 137, 106)
bl, br = s.series_h("C", "C6", ".02u", 144, 106)
s.wire(137, 106, bl, 106)
s.wire(br, 106, 152.4, 106)
s.wire(137, 119.5, 137, 147)
b2l, b2r = s.series_h("C", "C7", ".02u", 156.5, 147)
s.wire(137, 147, b2l, 147)
s.wire(b2r, 147, 163, 147)
s.wire(163, 147, 163, 121.81)
s.wire(163, 121.81, 157.48, 121.81)    # -> middle wiper
# the stack column: treble -> bass -> middle -> presence -> ground
s.wire(152.4, 101.62, 152.4, 106)      # treble bottom lug -> bass node
s.sym("POT", "VR4", "1M bass", 152.4, 109.81)
s.wire(157.48, 109.81, 166, 109.81)    # bass wiper strapped to its hot lug (rheostat)
s.wire(166, 109.81, 166, 106)
s.wire(166, 106, 152.4, 106)
s.junction(152.4, 106)
s.wire(152.4, 113.62, 152.4, 118)
s.sym("POT", "VR5", "25k mid", 152.4, 121.81)
s.wire(152.4, 125.62, 152.4, 130)
s.junction(152.4, 128)
s.sym("POT", "VR6", "5k pres", 152.4, 133.81)
s.gnd(152.4, 137.62)
s.wire(157.48, 133.81, 169, 133.81)    # presence wiper -> 0.1 uF -> ground
s.sym("C", "C13", ".1u", 169, 137.62)
s.gnd(169, 141.43)
# 27k negative feedback: speaker node -> the middle/presence junction
s.wire(152.4, 128, 149.9, 128)
s.wire(149.9, 128, 149.9, 153)
s.sym("R", "RNF", "27k", 138, 153, rot=270, label_rot=0, lx=-3.2, ly=-6.0)
s.wire(141.81, 153, 149.9, 153)
s.wire(134.19, 153, 128, 153)
s.glabel("SPKR", 128, 153, 180)
# treble wiper = stack output
s.wire(157.48, 97.81, 157.48, 92)
slide(stack, ST_DX)
slide(cf, CF_DX)

# ---- long-tailed-pair phase inverter ------------------------------------
# Laid out like a printed long-tailed pair: the two halves stacked, the shared
# cathode lead dropping past the lower one into the 470 and the 10k in one
# column, and both grid leaks returned along a lane below both bottles, so no
# tail part stands on a plate lead.
PI_DX = 38.0                            # this block and the output stage, as one piece
pi = len(s.items)
RC, CC = 162.5, 156.5                   # upper grid-leak column, lower grid's cap column
s.wire(157.48 + CF_DX + ST_DX - PI_DX, 92, 147.5, 92)
ol, orr = s.series_h("C", "C10", ".02u", 151.31, 92)
s.wire(orr, 92, RC, 92)
s.wire(RC, 92, 168.91, 92)
# V3's halves run the opposite way round from the corpus default: the factory
# layout sheet takes the driven half off socket pins 1/2/3 and the tail half off
# 6/7/8, so they are units 2 and 1 respectively. Letters stay in signal order.
tp = s.triode("V3A", "12AX7", 176.53, 92, unit=2)
s.wire(168.91, 92, tp["g"][0], 92)
bt = s.triode("V3B", "12AX7", 176.53, 130, unit=1)
s.plate_load("RLA", "82k 5%", tp["p"], "B+3")
s.plate_load("RLB", "100k 5%", bt["p"], "B+3")
# shared tail: cathodes -> 470 -> J -> 10k -> gnd
s.wire(176.53, 99.62, 176.53, 102)
s.wire(176.53, 102, 182.88, 102)
s.wire(176.53, 137.62, 176.53, 140)
s.wire(176.53, 140, 182.88, 140)
s.wire(182.88, 102, 182.88, 141)
s.junction(182.88, 140)
s.sym("R", "RTAIL", "470", 182.88, 144.81)
JY = 148.62                             # the tail junction's lane
s.junction(182.88, JY)
s.sym("R", "RT2", "10k", 182.88, JY + 3.81)
s.gnd(182.88, JY + 7.62)
# both grid leaks to the junction
s.junction(RC, 92)
s.wire(RC, 92, RC, 99)
s.sym("R", "RGA", "1M", RC, 102.81)
s.wire(RC, 106.62, RC, JY)
s.wire(RC, JY, 182.88, JY)
s.wire(168.91, 130, bt["g"][0], 130)
s.junction(168.91, 130)
s.wire(168.91, 130, 168.91, 137)
s.sym("R", "RGB", "1M", 168.91, 140.81, rot=180, label_rot=0)
s.wire(168.91, 144.62, 168.91, JY)
s.junction(168.91, JY)
s.wire(CC, 130, 168.91, 130)
s.wire(CC, 130, CC, 148.2)
s.sym("C", "C11", ".1u", CC, 152.01, rot=180, label_rot=0)
s.gnd(CC, 155.82)                       # V3B grid AC-grounded (0.1 uF, 200 V)
# 47 pF across the two plates
s.junction(191.5, 80.9)
s.wire(191.5, 80.9, 191.5, 93)
s.sym("C", "C12", "47p", 191.5, 96.81)
s.wire(191.5, 100.62, 191.5, 118.9)
s.junction(191.5, 118.9)

# ---- 5881 pair, fixed bias ----------------------------------------------
for y, pref, cref, glref, gsref, sref in [(84, "V4", "C8", "RGL1", "RGS1", "RS1"),
                                          (136, "V5", "C9", "RGL2", "RGS2", "RS2")]:
    if y == 84:
        s.wire(176.53, 80.9, 194.31, 80.9)
        s.junction(176.53, 80.9)
        cl, crr = s.series_h("C", cref, ".1u", 198.12, 80.9)
        s.wire(crr, 80.9, 205.74, 80.9)
        s.wire(205.74, 80.9, 205.74, 84)
        gy = 84
    else:
        s.wire(176.53, 118.9, 194.31, 118.9)   # lower PI plate tee (above V)
        s.junction(176.53, 118.9)
        cl, crr = s.series_h("C", cref, ".1u", 198.12, 118.9)
        s.wire(crr, 118.9, 205.74, 118.9)
        s.wire(205.74, 118.9, 205.74, 136)
        gy = 136
    p = s.pentode(pref, "5881", 230, gy)
    s.junction(205.74, gy)
    gl2, gr2 = s.series_h("R", gsref, "1.5k", 211, gy)
    s.wire(205.74, gy, gl2, gy)
    s.wire(gr2, gy, p["g1"][0], gy)
    s.sym("R", glref, "220k", 205.74, gy + 3.81)
    s.wire(205.74, gy + 7.62, 205.74, gy + 10.16)
    s.glabel("-48V", 205.74, gy + 10.16, 270)
    # screen resistor to B+2
    s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 1.9, p["g2"][1])
    sl2, sr2 = s.series_h("R", sref, "100", p["g2"][0] + 5.71, p["g2"][1])
    s.wire(sr2, p["g2"][1], p["g2"][0] + 11.5, p["g2"][1])
    s.glabel("B+2", p["g2"][0] + 11.5, p["g2"][1], 0)
    s.gnd(230, p["k"][1] + 0)

# ---- output transformer -------------------------------------------------
OX = 260.0                              # primary lead column, clear of the B+2 flags
s.sym("OT_PP", "T3", "45249", OX + 8.89, 110)
s.wire(230, 84 - 0.635 - 7.62, 230, 73.5)
s.wire(230, 73.5, OX, 73.5)
s.wire(OX, 73.5, OX, 104.92)
s.wire(230, 136 - 0.635 - 7.62, 230, 124)
s.wire(230, 124, OX - 4, 124)
s.wire(OX - 4, 124, OX - 4, 115.08)
s.wire(OX - 4, 115.08, OX, 115.08)
s.wire(OX, 110, OX - 6, 110)
s.wire(OX - 6, 110, OX - 6, 107)
s.glabel("B+1", OX - 6, 107, 90)
s.wire(OX + 17.78, 107.46, OX + 20.32, 107.46)
s.glabel("SPKR", OX + 20.32, 107.46, 0)
s.wire(OX + 17.78, 112.54, OX + 20.32, 112.54)
s.glabel("GND", OX + 20.32, 112.54, 0)
slide(pi, PI_DX)

# ---- power supply + bias ------------------------------------------------
s.text("Power — 325-0-325 (PT 8087), 83 mercury-vapour rectifier, choke 14684 · bias: selenium rect, 15k/56k, 8 µF/150 V pair -> -48 V", 25, 160.5, 1.4)
psu = len(s.items)
for x, ref, ht in [(41.91, "V6A", "HT_A"), (54.61, "V6B", "HT_B")]:
    s.glabel(ht, x, 157.5, 90)
    s.wire(x, 157.5, x, 160.16)
    s.diode_tube(ref, "83", x, 167.78, lx=(-11.4 if ref == "V6A" else 6.0))
    s.wire(x, 175.4, x, 177.8)
s.wire(41.91, 177.8, 82.55, 177.8)
s.junction(54.61, 177.8)
s.junction(66.04, 177.8)
s.sym("C", "C14", "20u", 66.04, 181.61)
s.gnd(66.04, 185.42)
s.junction(73.66, 177.8)
s.sym("C", "C15", "20u", 73.66, 181.61)
s.gnd(73.66, 185.42)
s.junction(82.55, 177.8)
s.glabel("B+1", 82.55, 175.26, 90)
s.wire(82.55, 175.26, 82.55, 177.8)
s.wire(82.55, 177.8, 88.9, 177.8)
s.sym("CHOKE", "L1", "14684", 96.52, 177.8, lx=-4.0, ly=-6.4)
s.wire(104.14, 177.8, 124, 177.8)
# choke and dropper chain: each rail's flag, then its can, one pitch apart
for x, rail, can, val in [(112, "B+2", "C16", "20u"), (139, "B+3", "C17", "20u"), (166, "B+4", "C18", "8u")]:
    s.glabel(rail, x, 175.26, 90)
    s.wire(x, 175.26, x, 177.8)
    s.junction(x, 177.8)
    s.sym("C", can, val, x + 5, 181.61)
    s.gnd(x + 5, 185.42)
    if rail != "B+4":
        s.junction(x + 5, 177.8)
l, r = s.series_h("R", "RD1", "4.7k 1W", 129, 177.8)
s.wire(124, 177.8, l, 177.8)
s.wire(r, 177.8, 151, 177.8)
l, r = s.series_h("R", "RD2", "10k 1W", 156, 177.8)
s.wire(151, 177.8, l, 177.8)
s.wire(r, 177.8, 171, 177.8)
# bias supply, on the same row: HT tap -> diode -> 15k -> -48V node, 56k bleeder
s.glabel("HT_TAP", 200, 177.8, 180)   # the bias tap: its own winding terminal, between an HT end and the centre tap
s.wire(200, 177.8, 203.92, 177.8)
s.sym("DIODE_SS", "D1", "SEL", 209, 177.8, lx=-2.0, ly=-5.4, rot=180, label_rot=0)
s.wire(214.08, 177.8, 220, 177.8)
s.junction(220, 177.8)
s.sym("C", "C19", "8u", 220, 181.61)
s.gnd(220, 185.42)
l, r = s.series_h("R", "RB1", "15k", 228, 177.8)
s.wire(220, 177.8, l, 177.8)
s.wire(r, 177.8, 258, 177.8)
s.junction(238, 177.8)
s.sym("R", "RB2", "56k", 238, 181.61)
s.gnd(238, 185.42)
s.junction(248, 177.8)
s.sym("C", "C20", "8u", 248, 181.61, lx=2.2)
s.gnd(248, 185.42)
s.glabel("-48V", 258, 177.8, 0)
slide(psu, 0, 10.0)                     # the whole row, clear of the preamp above it

s.write(OUT, [
    "Heaters, PT primary and standby omitted — see the netlist and the sources list",
])
print(f"wrote {OUT}")
