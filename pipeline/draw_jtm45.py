#!/usr/bin/env python3
"""Generate amps/jtm45/schematic.kicad_sch from the stage-template library.

Values per the published Marshall JTM45 factory drawing (tremolo variant,
types 1961/1962/1987T) — see amps/jtm45/meta.yaml. This head is the plain
(non-tremolo) core: the drawing's V2 is the tremolo valve and is omitted, so
the valve numbering follows the drawing (V1 input, V3 second stage + cathode
follower, V4 phase inverter, V5/V6 KT66, V7 GZ34).

The circuit is Marshall's copy of the tweed 5F6-A, so the layout mirrors
draw_5f6a.py with British-supply values (ECC83 input, KT66 output, 1 kohm
screen feed (one shared 1k 2W, then 470R per screen), 20 H choke with the
OT centre tap after it, 8.2 kohm dropper, diode / 16k / RC bias network).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "jtm45" / "schematic.kicad_sch"
s = Sch()


def slide(since: int, dx: float, dy: float = 0.0) -> None:
    """Move a finished block, everything drawn since item `since`, as one piece."""
    s.items[since:] = [(k, [(x + dx, y + dy) for x, y in p], e) for k, p, e in s.items[since:]]


# ---- V1 ECC83, normal + bright channels, shared 820R/250u cathode ---------
# The drawing letters the sections: V1A's plate feeds the plain volume and
# V1B's plate feeds the volume carrying the 100 pF, so V1B is the bright
# channel. (Until 2026-10-03 this sheet called V1A bright; that swap moved
# only the channel names, not the jack -> grid wiring.)
for ch, (y, jack, gref, pref, plref, cref, vref, mref) in enumerate([
        (92, "NORMAL", "RG1", "V1A", "RL1", "C1", "VR1", "RM1"),
        (132, "BRIGHT", "RG2", "V1B", "RL2", "C2", "VR2", "RM2")]):
    s.glabel(jack, 26, y, 180)
    s.wire(26, y, 30.48, y)
    l, r = s.series_h("R", f"R{ch + 1}s", "68k", 34.29, y)
    s.wire(30.48, y, l, y)
    t = s.triode(pref, "ECC83", 49.53, y)
    s.wire(r, y, t["g"][0], y)
    # Jack 2 has its own 68k into the same grid: the drawing (2194x1539) draws
    # four jacks and four 68 Ks, two per channel (normal pair crop
    # 90,350,420,500 into V1A; bright pair crop 90,570,420,720, its junction
    # running round to V1B's grid, crop 380,330,680,680). Jack 1 here is the
    # jack carrying the 1M at its tip: the LOWER jack of each pair on the
    # drawing. The drawing also shows a switch contact on each jack, as an
    # arrowhead onto a tip line: the upper jack's contact goes to the lower
    # jack's tip, the lower jack's contact goes to ground. The labels here do
    # not draw the contacts; the notes under the drawing say so.
    s.glabel(f"{jack} 2", 26, y - 8, 180)
    s.wire(26, y - 8, 30.48, y - 8)
    l2, r2 = s.series_h("R", f"R{ch + 3}s", "68k", 34.29, y - 8)
    s.wire(r2, y - 8, 40.5, y - 8)
    s.wire(40.5, y - 8, 40.5, y)
    s.junction(40.5, y)
    # The 1M grid leak hangs from the JACK-1 tip, jack side of its 68k: the
    # drawing runs it from the lower jack's tip line, left of that jack's 68K,
    # to the ground line. Until 2026-10-03 this sheet hung it on the grid side
    # of the stopper. The stopper carries no DC (sch_map series_bridge), so the
    # netlist sees one node either way.
    s.junction(l, y)
    s.sym("R", gref, "1M", l, y + 3.81, lx=2.2, ly=0.0)
    s.gnd(l, y + 7.62)
    s.plate_load(plref, "100k", t["p"], "B+4")
    # coupler -> volume pot -> 270k mixer into the shared V3A grid line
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
    if vref == "VR2":
        # The drawing hangs a capacitor across the bright channel's 270k, its
        # value printed "56pF". The cap's lead passes between the two digits, so
        # a decimal point under it cannot be ruled out.
        my = ty + 3.81
        s.sym("C", "C19", "56p", 85.09, my + 5.08, rot=90, lx=-3.2, ly=4.2)
        s.wire(ml, my, ml, my + 5.08)
        s.wire(mr, my, mr, my + 5.08)
        s.junction(ml, my)
        s.junction(mr, my)
        # The 100 pF bright capacitor, from the top of this volume to its wiper
        # (printed "100pF", crop 720,500,960,660 of the 2194x1539 scan).
        s.sym("C", "C21", "100p", 73.66, ty - 4.5, lx=2.4)
        s.wire(73.66, ty, 73.66, ty - 0.69)
        s.wire(73.66, ty - 8.31, 80, ty - 8.31)
        s.wire(80, ty - 8.31, 80, my)
        s.junction(73.66, ty)
        s.junction(80, my)
s.junction(91.44, 109)

# shared cathode
s.wire(49.53, 99.62, 49.53, 103)
s.wire(49.53, 103, 56.13, 103)
s.wire(49.53, 139.62, 49.53, 143)
s.wire(49.53, 143, 56.13, 143)
s.wire(56.13, 103, 56.13, 146)
s.junction(56.13, 143)
s.shunt_rc("RK1", "820", "C3", "250u", 56.13, 146)
s.junction(56.13, 146)
s.junction(56.13, 153.62)

# ---- V3A + DC-coupled cathode follower ---------------------------------
# Pins from the drawing's valve chart: V3 pins 1/2/3 read 190/0/1.1 (this stage)
# and pins 6/7/8 read 310/190/190 (the follower).
t3a = s.triode("V3A", "ECC83", 101.6, 109, unit=2)
s.wire(91.44, 109, t3a["g"][0], 109)
s.wire(101.6, 116.62, 101.6, 119)
s.sym("R", "RK2", "820", 101.6, 122.81)
s.gnd(101.6, 126.62)
s.plate_load("RL3", "100k", t3a["p"], "B+4")
# direct-coupled CF: grid from the plate stub tee
tee = 109 - 7.62 - 3.48
CF_DX = 8.0                             # room for V3A's lettering before the follower
s.wire(101.6, tee, 108.9 + CF_DX, tee)
s.junction(101.6, tee)
cf = len(s.items)
tcf = s.triode("V3B", "ECC83 CF", 116.84, 109, unit=1)
s.wire(108.9, tee, 108.9, 109)
s.wire(108.9, 109, tcf["g"][0], 109)
s.wire(116.84, 101.38, 116.84, 98.5)
s.glabel("B+4", 116.84, 98.5, 90)      # CF plate straight to the rail
s.wire(116.84, 116.62, 116.84, 119.5)
s.junction(116.84, 119.5)
s.sym("R", "RKCF", "100k", 116.84, 123.31)
s.gnd(116.84, 127.12)

# ---- TMB tone stack (cathode-follower fed) -------------------------------
# Wired as the published JTM45 drawing ('Basic schematic for Marshall trem
# amps') draws it — the same network as the Fender 5F6-A sheet it copies:
#   node A = cathode-follower output: 270 pF to the treble pot AND the 56k slope;
#   node B = the slope's foot: 0.02 uF to the treble-bottom/bass node, 0.02 uF
#            to the MIDDLE POT'S WIPER;
#   the bass pot is a rheostat in series down the ladder, its wiper strapped to
#            the end at the middle control. The drawing marks no direction; that
#            end is the clockwise one here (pin 1, so the symbol is flipped),
#            because more resistance there is more bass; and
#   the stack's output is the TREBLE WIPER ALONE.
ST_DX = 11.0                            # and for the follower's, before the stack
s.wire(116.84, 119.5, 124.46 + ST_DX, 119.5)
stack = len(s.items)
s.junction(124.46, 119.5)
s.wire(124.46, 119.5, 124.46, 96)       # node A up to the 270 pF branch
s.wire(124.46, 96, 135.89, 96)
sl, sr = s.series_h("R", "RSL", "56k", 128.27, 119.5)
s.wire(sr, 119.5, 135.89, 119.5)
s.junction(135.89, 119.5)
s.wire(135.89, 119.5, 135.89, 108)      # node B riser, up to the bass cap
s.wire(135.89, 119.5, 135.89, 130)      # node B riser, down to the mid cap
# treble branch
tl, tr = s.series_h("C", "C4", "270p", 139.7, 96)
s.wire(tr, 96, 147.32, 96)
s.sym("POT", "VR3", "250k treb", 147.32, 99.81)
# bass branch: node B -> 0.02 uF -> treble-bottom/bass node
bl, br = s.series_h("C", "C5", ".02u", 139.7, 108)
s.wire(135.89, 108, bl, 108)
s.wire(br, 108, 147.32, 108)
s.wire(147.32, 103.62, 147.32, 108)     # treble bottom lug -> bass node
s.junction(147.32, 108)
s.sym("POT", "VR4", "1M bass", 147.32, 111.81, mirror="x")
s.wire(152.4, 111.81, 156.21, 111.81)   # bass wiper strapped to its foot, as
s.wire(156.21, 111.81, 156.21, 118)     # the published drawing loops it (rheostat)
s.wire(156.21, 118, 147.32, 118)
s.junction(147.32, 118)
# mid branch: node B -> 0.02 uF -> the middle pot's wiper
ml, mr = s.series_h("C", "C6", ".02u", 139.7, 130)
s.wire(135.89, 130, ml, 130)
s.wire(mr, 130, 154.94, 130)
s.wire(154.94, 130, 154.94, 121.81)
s.wire(154.94, 121.81, 152.4, 121.81)   # -> middle wiper
s.wire(147.32, 115.62, 147.32, 118)     # bass foot -> middle top
s.sym("POT", "VR5", "25k mid", 147.32, 121.81)
s.gnd(147.32, 125.62)
# treble wiper = stack output
s.wire(152.4, 99.81, 156.21, 99.81)
s.wire(156.21, 99.81, 156.21, 92)
slide(stack, ST_DX)
slide(cf, CF_DX)

# ---- V4 long-tailed-pair phase inverter ---------------------------------
# Laid out like a printed long-tailed pair: the two halves stacked, the shared
# cathode lead dropping past the lower one into the 470 and the 10k in one
# column, and both grid leaks returned along a lane below both bottles, so no
# tail part stands on a plate lead.
PI_DX = 33.0                            # this block and the output stage, as one piece
pi = len(s.items)
RC, CC = 162.5, 156.5                   # upper grid-leak column, lower grid's cap column
s.wire(156.21 + CF_DX + ST_DX - PI_DX, 92, 147.5, 92)
ol, orr = s.series_h("C", "C7", ".02u", 151.31, 92)
s.wire(orr, 92, RC, 92)
s.wire(RC, 92, 168.91, 92)
tp = s.triode("V4A", "ECC83", 176.53, 92)
s.wire(168.91, 92, tp["g"][0], 92)
bt = s.triode("V4B", "ECC83", 176.53, 130)
s.plate_load("RLA", "82k", tp["p"], "B+3")
s.plate_load("RLB", "100k", bt["p"], "B+3")
# shared tail: cathodes -> 470 -> J -> 10k -> presence/feedback node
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
s.wire(182.88, JY + 7.62, 182.88, JY + 10)
s.glabel("PRES", 182.88, JY + 10, 270)
# PI plate-to-plate capacitor: drawn between the V4A and V4B plate lines on the
# factory sheet. Its value is blotted (crop 1530,420,1680,480): a 4, then a
# mark that runs into the unit, so 4 or 47 pF.
s.wire(191.77, 80.9, 191.77, 94.09)
s.junction(191.77, 80.9)
s.sym("C", "C20", "4 or 47 pF", 191.77, 97.9, lx=1.6, ly=-1.2)
s.wire(191.77, 101.71, 191.77, 118.9)
s.junction(191.77, 118.9)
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
s.wire(CC, 130, CC, 143)
s.sym("C", "C8", ".1u", CC, 146.81, rot=180, label_rot=0)
s.wire(CC, 150.62, CC, 153)
s.glabel("PRES", CC, 153, 270)
# Feedback and presence: separate tail foot, 5k track to ground, wiper cap.
# (drawn under the tone stack, in the clear)
s.glabel("SPKR", 99, 147, 180)
s.wire(99, 147, 105.19, 147)
s.series_h("R", "RNFB", "27k", 109, 147)
s.wire(112.81, 147, 128, 147)
s.junction(121, 147)
s.wire(121, 147, 121, 144)
s.glabel("PRES", 121, 144, 90)
s.sym("POT", "VR6", "5k pres", 128, 150.81)
s.gnd(128, 154.62)
s.wire(133.08, 150.81, 138, 150.81)
s.sym("C", "C17", ".1u", 138, 154.62, lx=2.2)
s.gnd(138, 158.43)

# ---- KT66 pair, fixed bias ----------------------------------------------
# Each 0.1 coupler lands straight on its grid node, as the factory drawing draws
# it: no grid stopper. (Until 2026-10-03 this sheet drew 33k stoppers here; the
# drawing's only 33K is in the tremolo depth network.)
for y, pref, cref, sref, glref in [
        (84, "V5", "C9", "RS1", "RGL1"),
        (136, "V6", "C10", "RS2", "RGL2")]:
    if y == 84:
        s.wire(176.53, 80.9, 194.31, 80.9)
        s.junction(176.53, 80.9)
        cl, crr = s.series_h("C", cref, ".1u", 198.12, 80.9)
        s.wire(crr, 80.9, 210.62, 80.9)
        s.wire(210.62, 80.9, 210.62, 84)
        gy = 84
    else:
        s.wire(176.53, 118.9, 194.31, 118.9)   # lower PI plate tee
        s.junction(176.53, 118.9)
        cl, crr = s.series_h("C", cref, ".1u", 198.12, 118.9)
        s.wire(crr, 118.9, 210.62, 118.9)
        s.wire(210.62, 118.9, 210.62, 136)
        gy = 136
    p = s.pentode(pref, "KT66", 220.98, gy)
    s.wire(210.62, gy, p["g1"][0], gy)
    s.junction(210.62, gy)
    s.sym("R", glref, "220k", 210.62, gy + 3.81)
    s.wire(210.62, gy + 7.62, 210.62, gy + 10.16)
    s.glabel("-BIAS", 210.62, gy + 10.16, 270)
    # each screen's own 470R 1W, from the shared screen junction SCR
    s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 1.9, p["g2"][1])
    sl2, sr2 = s.series_h("R", sref, "470 1W", p["g2"][0] + 5.71, p["g2"][1])
    s.wire(sr2, p["g2"][1], p["g2"][0] + 11.5, p["g2"][1])
    s.glabel("SCR", p["g2"][0] + 11.5, p["g2"][1], 0)
    s.gnd(220.98, p["k"][1] + 0)

# ---- output transformer -------------------------------------------------
OX = 252.0                              # primary lead column, clear of the SCR flags
s.sym("OT_PP", "T3", "OT", OX + 8.89, 110)
s.wire(220.98, 84 - 0.635 - 7.62, 220.98, 73.5)
s.wire(220.98, 73.5, OX, 73.5)
s.wire(OX, 73.5, OX, 104.92)
s.wire(220.98, 136 - 0.635 - 7.62, 220.98, 124)
s.wire(220.98, 124, OX - 4, 124)
s.wire(OX - 4, 124, OX - 4, 115.08)
s.wire(OX - 4, 115.08, OX, 115.08)
s.wire(OX, 110, OX - 6, 110)
s.wire(OX - 6, 110, OX - 6, 107)
s.glabel("B+2", OX - 6, 107, 90)     # the drawing's CT sits after the choke
s.wire(OX + 17.78, 107.46, OX + 20.32, 107.46)
s.glabel("SPKR", OX + 20.32, 107.46, 0)
s.wire(OX + 17.78, 112.54, OX + 20.32, 112.54)
s.glabel("GND", OX + 20.32, 112.54, 0)

# ---- shared screen feed: ONE 1k 2W from B+2 to the screen junction --------
s.glabel("B+2", 236, 150, 180)
s.wire(236, 150, 241.19, 150)
s.series_h("R", "RS3", "1k 2W", 245, 150)
s.wire(248.81, 150, 254, 150)
s.glabel("SCR", 254, 150, 0)
slide(pi, PI_DX)

# ---- power supply + bias ------------------------------------------------
s.text("Power — 360-0-360 HT, GZ34, 20H choke (OT centre tap after it)", 25, 160.5, 1.4)
psu = len(s.items)
for x, ref, ht in [(41.91, "V7A", "HT_A"), (54.61, "V7B", "HT_B")]:
    s.glabel(ht, x, 157.5, 90)
    s.wire(x, 157.5, x, 160.16)
    s.diode_tube(ref, "GZ34", x, 167.78, lx=(-11.4 if ref == "V7A" else 6.0))
    s.wire(x, 175.4, x, 177.8)
s.wire(41.91, 177.8, 82.55, 177.8)
s.junction(54.61, 177.8)
s.junction(48.26, 177.8)
s.sym("C", "C15", ".05u", 48.26, 181.61)    # HT bypass at the GZ34 cathode
s.gnd(48.26, 185.42)
s.junction(66.04, 177.8)
s.sym("C", "C11", "32u", 66.04, 181.61)
s.gnd(66.04, 185.42)
s.junction(82.55, 177.8)
s.glabel("B+1", 82.55, 175.26, 90)
s.wire(82.55, 175.26, 82.55, 177.8)
s.wire(82.55, 177.8, 88.9, 177.8)
s.sym("CHOKE", "L1", "20H", 96.52, 177.8, lx=-4.0, ly=-6.4)
s.wire(104.14, 177.8, 124, 177.8)
# choke and dropper chain: each rail's flag, then its can, one pitch apart
for x, rail, can, val in [(112, "B+2", "C12", "32u"), (139, "B+3", "C13", "16u"), (166, "B+4", "C14", "16u")]:
    s.glabel(rail, x, 175.26, 90)
    s.wire(x, 175.26, x, 177.8)
    s.junction(x, 177.8)
    s.sym("C", can, val, x + 5, 181.61)
    s.gnd(x + 5, 185.42)
    if rail != "B+4":
        s.junction(x + 5, 177.8)
l, r = s.series_h("R", "RD1", "8.2k", 129, 177.8)
s.wire(124, 177.8, l, 177.8)
s.wire(r, 177.8, 151, 177.8)
l, r = s.series_h("R", "RD2", "10k", 156, 177.8)
s.wire(151, 177.8, l, 177.8)
s.wire(r, 177.8, 171, 177.8)
# bias supply, as the drawing chains it: the HT winding end (shared with a
# GZ34 anode) -> series R (printed 1?0K, 150k probable) -> diode, cathode toward
# the R -> node A ("8" can) -> 16k -> node B (shunt "5?K", 56k probable, and an
# electrolytic whose one digit is filled in, 8 probable) -> -BIAS, the 220k leaks. Node B is the netlist's
# NBIAS, an ASSUMED ideal source: the drawing's only figure there, "10 5V", is
# disputed (voltages.yaml).
s.glabel("HT_B", 196, 177.8, 180)
l, r = s.series_h("R", "RB1", "150k", 203, 177.8)
s.wire(196, 177.8, l, 177.8)
s.wire(r, 177.8, 212.92, 177.8)
s.sym("DIODE_SS", "D1", "diode", 218, 177.8, lx=-2.0, ly=-5.4, rot=180, label_rot=0)
s.wire(223.08, 177.8, 228, 177.8)
s.junction(228, 177.8)
s.sym("C", "C18", "8u", 228, 181.61, lx=2.2)
s.gnd(228, 185.42)
l, r = s.series_h("R", "RB3", "16k", 236, 177.8)
s.wire(228, 177.8, l, 177.8)
s.wire(r, 177.8, 262, 177.8)
s.junction(245, 177.8)
s.sym("R", "RB2", "56k", 245, 181.61, lx=2.2)
s.gnd(245, 185.42)
s.junction(254, 177.8)
s.sym("C", "C16", "8u", 254, 181.61, lx=2.2)
s.gnd(254, 185.42)
s.glabel("-BIAS", 262, 177.8, 0)
slide(psu, 0, 10.0)                     # the whole row, clear of the preamp above it
s.note("Not drawn: the heaters; the switch contacts on the input jacks; "
       "the 500 mA slow-blow fuse between the HT centre tap and ground; the standby switch between the GZ34 cathode "
       "(C15 side) and the +450 V reservoir B+1; and the mains side (2 A slow-blow fuse, single-pole switch, four-tap voltage selector).")
s.note("Feedback (SPKR) leaves the second of the output transformer's three live taps, probably 16 Ω. "
       "The 100 V tap above it and the tap below it, probably 8 Ω, are not drawn.")
s.note("The factory drawing marks no clockwise end on any control. Clockwise here is our reading: louder, more treble, "
       "more bass, more middle, more presence.")
s.note("V3's pins follow the factory voltage chart. The chart reads the same for both halves of V1 and of V4, "
       "so which half takes which pins there is our choice.")
s.note("Probable, not certain, on the factory drawing: RB1 150 k (could be 160 or 180), RB2 56 k (58), RB3 16 k (15), C16 and C18 8 µF (6), "
       "C11 and C12 32 µF (22), C19 56 pF (5.6). C20 reads 4 or 47 pF: not certain.")
s.note("Capacitor voltage ratings are ours; none is printed.")

s.write(OUT, [
    "The tremolo section of the factory drawing is left out, so the valve numbering skips V2.",
])
print(f"wrote {OUT}")
