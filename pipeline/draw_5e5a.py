#!/usr/bin/env python3
"""Generate amps/5e5a/schematic.kicad_sch from the stage-template library.

Values and topology per the published Fender 5E5-A (J-EE) sheet set: the
schematic page for the circuit, the layout page for what the schematic page
leaves unlettered (the interstage coupler's value, the socket pins each stage
uses). Re-read 2026-09-10 at the PDF's own 1506 x 864: V2 is a gain stage
DC-coupled into a cathode follower, and the tone network hangs off the
follower's cathode (see amps/5e5a/notes.md). The circuit is redrawn from the
extracted component list, not traced.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "5e5a" / "schematic.kicad_sch"
s = Sch()

# ---- V1 12AY7, two channels, shared 820R/25u cathode ----------------
for ch, (y, name, j1, j2, gref, pref, plref, cref, vref, mref) in enumerate([
        (82, "Inst", "JI", "JI2", "RG1", "V1A", "RL1", "C5", "VR1", "RMX1"),
        (126, "Mic", "JM", "JM2", "RG2", "V1B", "RL2", "C6", "VR2", "RMX2")]):
    # Two switched jacks, a 68k from each tip to the grid, 1M at jack 1's tip.
    # Jack 2's contact rests on jack 1's tip and jack 1's on ground (schematic
    # page 20,220-200,630; layout page 1185,120-1430,290).
    ja = s.jack_sw(j2, f"{name} in 2", 14, y - 6.54, mirror=True, lx=-8.5, ly=-7.0)
    jb = s.jack_sw(j1, f"{name} in 1", 14, y + 6.54, mirror=True, lx=-8.5, ly=-7.0)
    for j in (ja, jb):
        sx, sy = j["sleeve"]
        s.wire(sx, sy, 22, sy)
        s.wire(22, sy, 22, sy + 2.5)
        s.gnd(22, sy + 2.5)
    t = s.triode(pref, "12AY7", 49.53, y)
    gb = 39.5
    for j, ref in ((ja, f"R{ch + 3}s"), (jb, f"R{ch + 1}s")):
        jy = j["tip"][1]
        s.wire(j["tip"][0], jy, 26, jy)
        l, r = s.series_h("R", ref, "68k", 32.5, jy)
        s.wire(26, jy, l, jy)
        s.wire(r, jy, gb, jy)
        s.wire(gb, jy, gb, y)
    s.junction(gb, y)
    s.wire(gb, y, t["g"][0], y)
    y1 = jb["tip"][1]
    s.junction(26, y1)
    s.sym("R", gref, "1M", 26, y1 + 3.81, lx=2.2, ly=0.0)
    s.gnd(26, y1 + 7.62)
    nx, ny = ja["norm"]
    s.wire(nx, ny, 26, ny)
    s.wire(26, ny, 26, y1)
    nx, ny = jb["norm"]
    s.wire(nx, ny, 22, ny)
    s.wire(22, ny, 22, jb["sleeve"][1])
    s.junction(22, jb["sleeve"][1])
    s.plate_load(plref, "100k", t["p"], "B+4")
    # coupler -> volume pot -> 270k mixer into the shared V2 grid line
    ty = y - 7.62 - 3.48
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
    if ch == 0:
        # Bright cap: the sheet prints .0001 from the INST volume's hot lug to
        # its wiper, on this channel only — the MIC volume has none. It rides
        # above the pot and drops onto the wiper lead at RMX1's pin.
        s.wire(73.66, ty, 73.66, ty - 3.81)
        s.junction(73.66, ty)
        bl, br = s.series_h("C", "C16", "100p", 77.47, ty - 3.81)
        s.wire(br, ty - 3.81, br, ty + 3.81)
        s.junction(br, ty + 3.81)
s.junction(91.44, 109)

# shared V1 cathode: both triodes' K pins bus together into one 820R and one 25 uF
s.wire(49.53, 89.62, 49.53, 93)
s.wire(49.53, 93, 56.13, 93)
s.wire(49.53, 133.62, 49.53, 137)
s.wire(49.53, 137, 56.13, 137)
s.wire(56.13, 93, 56.13, 140)
s.junction(56.13, 137)
s.shunt_rc("RK1", "820", "C4", "25u", 56.13, 140)

# ---- V2A gain stage + DC-coupled cathode follower V2B, one 12AY7 ----------
# Both sections are used. The layout page puts the gain stage on socket pins
# 1-2-3 (datasheet unit 2) and the follower on 6-7-8 (unit 1): V2A's 100k
# plate load is soldered across the socket from pin 6 — the follower's plate,
# on the rail — to pin 1, with a strap from pin 1 to the follower's grid, pin 7.
t2a = s.triode("V2A", "12AY7", 101.6, 109, unit=2)
s.wire(91.44, 109, t2a["g"][0], 109)
s.wire(101.6, 116.62, 101.6, 118)
s.shunt_rc("RK2", "1.5k", "C4b", "25u", 101.6, 118)
s.plate_load("RL3", "100k", t2a["p"], "B+4")
# direct-coupled follower: grid from the plate stub's top, where RL3 starts
tee = 109 - 7.62 - 3.48
s.junction(101.6, tee)
s.wire(101.6, tee, 112.4, tee)
t2b = s.triode("V2B", "12AY7", 124.46, 109, unit=1)
s.wire(112.4, tee, 112.4, 109)
s.wire(112.4, 109, t2b["g"][0], 109)
s.wire(124.46, 101.38, 124.46, 98.5)
s.glabel("B+4", 124.46, 98.5, 90)      # follower plate straight to the rail
s.wire(124.46, 116.62, 124.46, 119.38)
s.junction(124.46, 119.38)
s.sym("R", "RKCF", "100k", 124.46, 123.19)
s.gnd(124.46, 127.0)

# ---- tone network off the follower's cathode: the 5F4's split circuit ----
# Treble: 250 pF from the follower's cathode to the Treble pot, whose other
# end is bled to ground through 0.01 uF; its wiper is the network's output.
# Bass: a 0.1 uF coupler into the bass branch — 220k to ground, then 100k into
# the Bass pot's WIPER (one end lug grounded, the other through 0.005 uF) —
# and 220k from that wiper to the output. The 5 MEG from V2A's grid returns to
# the bass branch, on the far side of the coupler.
# Clockwise is brighter: the layout page takes the 250 pF to the pot's right-hand
# lug (pin 1 here) and the 0.01 to its left-hand one (720,140-850,310).
s.wire(124.46, 119.38, 147.32, 119.38)     # the follower's cathode bus
s.junction(140, 119.38)
s.wire(140, 119.38, 140, 80)
s.wire(140, 80, 147.32, 80)
s.wire(147.32, 80, 147.32, 83.57)
s.sym("C", "C8", "250p", 147.32, 87.38)                    # pins 83.57 / 91.19
s.sym("POT", "VR4", "1M treble", 147.32, 95, lx=4.4, ly=2.0)
s.sym("C", "C7", ".01u 400V", 147.32, 102.62)              # pins 98.81 / 106.43
s.gnd(147.32, 106.43)
# bass branch
c14l, c14r = s.series_h("C", "C14", ".1u 200V", 156.21, 119.38)
s.wire(147.32, 119.38, c14l, 119.38)
s.wire(c14r, 119.38, 167.64, 119.38)
s.junction(163.83, 119.38)                 # TB: the 5 MEG lands here
s.junction(167.64, 119.38)
s.sym("R", "RSH", "220k", 167.64, 123.19, lx=-6.5, ly=-0.5)
s.gnd(167.64, 127.0)
rsl_l, rsl_r = s.series_h("R", "RSL", "100k", 173.99, 119.38)
s.wire(167.64, 119.38, rsl_l, 119.38)
rsr_l, rsr_r = s.series_h("R", "RSR", "220k", 185.42, 119.38)
s.wire(rsl_r, 119.38, rsr_l, 119.38)
s.junction(rsr_l, 119.38)                  # TW: the Bass pot's wiper node
# Clockwise is more bass: the right-hand lug (pin 1 here) has the .005 and the
# left-hand one is grounded (layout page 570,140-710,310).
s.wire(rsr_l, 119.38, rsr_l, 139)
s.sym("POT", "VR3", "1M bass", rsr_l - 5.08, 139, lx=4.4, ly=2.0)
s.gnd(rsr_l - 5.08, 142.81)                # one end lug grounded outright
s.sym("C", "C15", ".005u 600V", rsr_l - 5.08, 131.38, lx=-11.0)  # the other through .005
s.gnd(rsr_l - 5.08, 127.57, 90)
# output: the Treble wiper and RSR meet, then run to the driver's grid
s.wire(152.4, 95, 194.31, 95)
s.wire(194.31, 95, 194.31, 132)
s.wire(rsr_r, 119.38, 194.31, 119.38)
s.junction(194.31, 119.38)

# RF1, the 5 MEG: from the mixing node (V2A's grid) over the top of the stage
# and down onto the bass branch.
s.wire(91.44, 74.71, 91.44, 64)
s.junction(91.44, 74.71)
rfl, rfr = s.series_h("R", "RF1", "5M", 127.0, 64)
s.wire(91.44, 64, rfl, 64)
s.wire(rfr, 64, 163.83, 64)
s.wire(163.83, 64, 163.83, 119.38)

# ---- driver (V3A) + split-load cathodyne (V3B), one 12AX7 ----------------
# The layout page puts the driver on socket pins 1-2-3 (unit 2) and the
# cathodyne on 6-7-8 (unit 1): the driver's plate eyelet (+190 V) runs to
# pin 1 and the Treble wiper's lead to pin 2.
DX = 20.0                 # this block and everything right of it, as drawn
X3 = 200 + DX
bt = s.triode("V3A", "12AX7", X3, 132, lx=8.8, unit=2)
s.wire(194.31, 132, bt["g"][0], 132)
tp = s.triode("V3B", "12AX7", X3, 82, unit=1)
s.plate_load("RL4", "100k", bt["p"], "B+3")
s.plate_load("RL5", "56k", tp["p"], "B+3")
s.sym("R", "RK3", "1.5k", X3, 143.43)
s.gnd(X3, 147.24)
# driver plate tee -> C1 .02 -> cathodyne grid
s.junction(X3, 120.9)
c1l, c1r = s.series_h("C", "C1", ".02u", 191 + DX, 120.9)
s.wire(c1r, 120.9, X3, 120.9)
s.wire(c1l, 120.9, 184 + DX, 120.9)
s.wire(184 + DX, 120.9, 184 + DX, 82)
s.wire(184 + DX, 82, tp["g"][0], 82)
# cathodyne grid leak RGPI 1M -> the 1.5k/56k junction
s.junction(184 + DX, 95)
gbl, gbr = s.series_h("R", "RGPI", "1M", 191.5 + DX, 95)
s.wire(184 + DX, 95, gbl, 95)
s.wire(gbr, 95, 196.5 + DX, 95)
s.wire(196.5 + DX, 95, 196.5 + DX, 99.62)
s.wire(196.5 + DX, 99.62, 208.5 + DX, 99.62)
# cathodyne cathode chain: RKA 1.5k -> J -> RKB 56k -> gnd
s.wire(X3, 89.62, X3, 92)
s.wire(X3, 92, 208.5 + DX, 92)
s.sym("R", "RKA", "1.5k", 208.5 + DX, 95.81, lx=2.0)
s.junction(208.5 + DX, 99.62)
s.sym("R", "RKB", "56k", 208.5 + DX, 103.43, lx=2.0)
s.gnd(208.5 + DX, 107.24)

# ---- negative feedback + presence, both on the driver's cathode ----------
# The J-EE sheet ties the 100k from the speaker and the 5k Presence pot to
# V3A's cathode dot (+1.6 V), not to its grid; the pot's wiper bleeds to
# ground through 0.1 uF. The schematic page leaves the pot's third lug open;
# the layout page straps it to the wiper, and that is how it is drawn here.
s.junction(X3, 139.62)
s.wire(X3, 139.62, 204, 139.62)
s.wire(204, 139.62, 204, 152)
s.junction(204, 152)
nl, nr = s.series_h("R", "RNF", "100k", 195, 152)
s.wire(nr, 152, 204, 152)
s.wire(186, 152, nl, 152)
s.glabel("SPKR", 186, 152, 180)
s.sym("POT", "VR5", "5k pres", 204, 155.81, lx=-10.5, ly=1.2)   # top pin (204, 152)
c9l, c9r = s.series_h("C", "C9", ".1u 200V", 214.16, 155.81)
s.wire(209.08, 155.81, c9l, 155.81)        # wiper -> C9 -> ground
s.gnd(c9r, 155.81, 0)
s.wire(204, 159.62, 209.08, 159.62)        # free end lug strapped to the wiper
s.wire(209.08, 159.62, 209.08, 155.81)
s.junction(209.08, 155.81)

# ---- 6L6GB pair, fixed bias ----------------------------------------------
for y, pref, cref, glref, gstop in [(84, "V4", "C2", "RGL1", "R5s"),
                                     (136, "V5", "C3", "RGL2", "R6s")]:
    if y == 84:
        cl, crr = s.series_h("C", cref, ".1u", 222 + DX, 70.9)
        s.wire(X3, 70.9, cl, 70.9)     # `218` stopped 0.19 mm short of C2
        s.junction(X3, 70.9)
        s.wire(crr, 70.9, 229.5 + DX, 70.9)
        s.wire(229.5 + DX, 70.9, 229.5 + DX, 84)
        gy = 84
    else:
        s.junction(208.5 + DX, 92)
        cl, crr = s.series_h("C", cref, ".1u", 214.5 + DX, 92)
        s.wire(208.5 + DX, 92, cl, 92)
        s.wire(crr, 92, 219.5 + DX, 92)
        s.wire(219.5 + DX, 92, 219.5 + DX, 136)
        s.wire(219.5 + DX, 136, 229.5 + DX, 136)
        gy = 136
    # The 220k joins the coupler's side of the stopper, as both pages draw it
    # (schematic page 1110,230-1200,390; layout page 745,365-790,480).
    p = s.pentode(pref, "6L6GB", 255.3 + DX, gy)
    gl2, gr2 = s.series_h("R", gstop, "1.5k", p["g1"][0] - 13.81, gy)
    s.wire(229.5 + DX, gy, gl2, gy)
    s.wire(gr2, gy, p["g1"][0], gy)
    s.junction(229.5 + DX, gy)
    s.sym("R", glref, "220k", 229.5 + DX, gy + 3.81, lx=-9.4, ly=1.0)
    s.wire(229.5 + DX, gy + 7.62, 229.5 + DX, gy + 10.16)
    s.glabel("-32V", 229.5 + DX, gy + 10.16, 270)
    # screen straight to B+2 (no screen resistor on the sheet)
    s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 2.54, p["g2"][1])
    s.glabel("B+2", p["g2"][0] + 2.54, p["g2"][1], 0)
    s.gnd(255.3 + DX, p["k"][1])

# ---- output transformer ---------------------------------------------------
# Every OT lead starts on the pin the helper returns. The hand-typed
# 264.3 / 282.1 were 0.01 mm off their pins, which left both 6L6 plates, the
# centre tap and the speaker jack wired to nothing at all.
ot = s.ot_pp("T2", "~4.3k:8", 283.2 + DX, 110)
s.wire(255.3 + DX, 84 - 0.635 - 7.62, 255.3 + DX, 73.5)
s.wire(255.3 + DX, 73.5, ot["pri_a"][0], 73.5)
s.wire(ot["pri_a"][0], 73.5, ot["pri_a"][0], ot["pri_a"][1])
s.wire(255.3 + DX, 136 - 0.635 - 7.62, 255.3 + DX, 126.5)
s.wire(255.3 + DX, 126.5, 269.4 + DX, 126.5)
s.wire(269.4 + DX, 126.5, 269.4 + DX, ot["pri_b"][1])
s.wire(269.4 + DX, ot["pri_b"][1], ot["pri_b"][0], ot["pri_b"][1])
s.wire(ot["ct"][0], ot["ct"][1], 271.77 + DX, 110)
s.wire(271.77 + DX, 110, 271.77 + DX, 107)
s.glabel("B+2", 271.77 + DX, 107, 90)      # after the choke, with both screens
# Both speaker jacks. The main one's contact rests on its tip and shorts the
# winding while it is empty; the extra one has no contact (schematic page
# 1315,150-1480,390). The winding's other end is grounded.
jk = s.jack_sw("JSPK", "speaker", 312 + DX, 110, lx=3.8, ly=-2.5)
jx = s.jack("JEXT", "extra 8 ohm", 312 + DX, 124, lx=3.8, ly=-2.5)
sh, sc = ot["sec_h"], ot["sec_c"]
s.wire(sh[0], sh[1], jk["tip"][0], jk["tip"][1])
s.junction(297 + DX, sh[1])
s.wire(297 + DX, sh[1], 297 + DX, sh[1] - 3)
s.glabel("SPKR", 297 + DX, sh[1] - 3, 90)
s.junction(301 + DX, sh[1])
s.wire(301 + DX, sh[1], 301 + DX, jx["tip"][1])
s.wire(301 + DX, jx["tip"][1], jx["tip"][0], jx["tip"][1])
s.wire(sc[0], sc[1], 294.5 + DX, sc[1])
s.gnd(294.5 + DX, sc[1])
s.wire(jk["sleeve"][0], jk["sleeve"][1], 304.5 + DX, jk["sleeve"][1])
s.gnd(304.5 + DX, jk["sleeve"][1])
s.wire(jk["norm"][0], jk["norm"][1], 304.5 + DX, jk["norm"][1])
s.wire(304.5 + DX, jk["norm"][1], 304.5 + DX, jk["sleeve"][1])
s.junction(304.5 + DX, jk["sleeve"][1])
s.wire(jx["sleeve"][0], jx["sleeve"][1], 304.5 + DX, jx["sleeve"][1])
s.gnd(304.5 + DX, jx["sleeve"][1])

# ---- power supply + bias ---------------------------------------------------
s.text("Power — 5U4GA rectifier; choke resistance ~32 R (est.); bias: 10k + selenium rect, 100uF/56k -> -32V", 25, 170, 1.4)
lp = s.lamp("PL1", "pilot", 30, 190, lx=-9.5, ly=-1)
s.glabel("6.3V", lp["hi"][0], lp["hi"][1] - 2.5, 90)
s.wire(lp["hi"][0], lp["hi"][1] - 2.5, lp["hi"][0], lp["hi"][1])
s.gnd(lp["lo"][0], lp["lo"][1] + 2.5)
s.wire(lp["lo"][0], lp["lo"][1], lp["lo"][0], lp["lo"][1] + 2.5)
for x, ref, ht in [(41.91, "V6A", "HT_A"), (54.61, "V6B", "HT_B")]:
    s.glabel(ht, x, 175.5, 90)
    s.wire(x, 175.5, x, 178.16)
    s.diode_tube(ref, "5U4GA", x, 185.78, lx=(-11.4 if ref == "V6A" else 6.0))
    s.wire(x, 193.4, x, 195.8)
# The standby switch and its .05 are on the layout page only (240,130-360,390):
# rectifier pin 8 and the .05 on one side, the first 16 uF on the other.
sbl, sbr = s.switch("SW2", "standby", 74.5, 195.8, lx=-4.0, ly=-5.5)
s.wire(41.91, 195.8, sbl, 195.8)
s.junction(54.61, 195.8)
s.junction(62, 195.8)
s.sym("C", "CSB", ".05u 600V", 62, 199.61)
s.gnd(62, 203.42)
SX = 16.0                 # everything after the standby switch
s.wire(sbr, 195.8, 85.09 + SX, 195.8)
s.junction(69.85 + SX, 195.8)
s.sym("C", "C17", "16u", 69.85 + SX, 199.61)
s.gnd(69.85 + SX, 203.42)
s.junction(78 + SX, 195.8)
s.wire(78 + SX, 195.8, 78 + SX, 193.26)
s.glabel("B+1", 78 + SX, 193.26, 90)
l, r = s.choke("RCHOKE", "~32 R", 92.71 + SX, 195.8)
s.wire(85.09 + SX, 195.8, l, 195.8)
s.wire(r, 195.8, 116.69 + SX, 195.8)
s.junction(105.41 + SX, 195.8)
s.glabel("B+2", 105.41 + SX, 193.26, 90)
s.wire(105.41 + SX, 193.26, 105.41 + SX, 195.8)
s.junction(108.86 + SX, 195.8)
s.sym("C", "C10", "16u", 108.86 + SX, 199.61)
s.gnd(108.86 + SX, 203.42)
l, r = s.series_h("R", "RD1", "10k", 120.5 + SX, 195.8)
s.wire(r, 195.8, 142.69 + SX, 195.8)
s.junction(131.5 + SX, 195.8)
s.glabel("B+3", 131.5 + SX, 193.26, 90)
s.wire(131.5 + SX, 193.26, 131.5 + SX, 195.8)
s.junction(135.0 + SX, 195.8)
s.sym("C", "C11", "16u", 135.0 + SX, 199.61)
s.gnd(135.0 + SX, 203.42)
l, r = s.series_h("R", "RD2", "10k", 146.5 + SX, 195.8)
s.wire(r, 195.8, 161.0 + SX, 195.8)
s.junction(157.5 + SX, 195.8)
s.glabel("B+4", 157.5 + SX, 193.26, 90)
s.wire(157.5 + SX, 193.26, 157.5 + SX, 195.8)
s.sym("C", "C12", "8u", 161.0 + SX, 199.61)
s.gnd(161.0 + SX, 203.42)
# bias supply: winding bias tap -> 10k -> selenium -> 100uF ‖ 56k -> -32V node
# (the factory sheet: "10 K" from the tap into the cell, "56 K" across the
# "100-25" can; the rectifier hangs on the tap, not on an HT end / plate)
s.glabel("HT_TAP", 165.1, 178.72, 180)
l, r = s.series_h("R", "RB1", "10k", 172.0, 178.72)
s.wire(165.1, 178.72, l, 178.72)
s.wire(r, 178.72, 177.42, 178.72)
s.sym("DIODE_SS", "D1", "SEL", 182.5, 178.72, lx=-2.0, ly=-5.4, rot=180, label_rot=0)
s.wire(187.58, 178.72, 206.12, 178.72)
s.junction(193.04, 178.72)
s.sym("R", "RB2", "56k", 193.04, 182.53)
s.gnd(193.04, 186.34)
s.junction(201.04, 178.72)
s.sym("C", "C13", "100u", 201.04, 182.53, lx=2.2)
s.gnd(201.04, 186.34)
s.glabel("-32V", 206.12, 178.72, 0)

# ---- power transformer ------------------------------------------------
# The 8087-family transformer brings out a BIAS TAP on the HT winding between
# one end and the centre tap — the lead the layout letters RED-BLUE — and the
# factory sheet draws the bias feed from that fourth winding terminal, never
# from a rectifier plate. The 5 V / 6.3 V windings are not drawn.
pt = s.pt("T1", "PT", 278, 194, tap=True)
# Mains side (schematic page 390,640-960,830): the AC switch in one line, the
# 3 A fuse in the other; the ground switch takes the .05 to either line on the
# cord side of both, drawn resting on the AC switch's line as the source has it.
LA, LB = 184.0, 204.0
for name, ly, pin in (("MAINS A", LA, pt["pri1"]), ("MAINS B", LB, pt["pri2"])):
    s.glabel(name, 222, ly, 180)
    if ly == LA:
        a, b = s.switch("SW1", "AC switch", 258, ly, lx=-5.2, ly=-5.5)
    else:
        a, b = s.fuse("F1", "3 A", 258, ly, lx=-2.8, ly=4.5)
    s.wire(222, ly, a, ly)
    s.wire(b, ly, 266, ly)
    s.wire(266, ly, 266, pin[1])
    s.wire(266, pin[1], pin[0], pin[1])
gs = s.switch_throws("SW3", "ground switch", 231, 194, throws=2, mirror=True, lx=-6.5, ly=6.0)
for (tx, ty), ly in zip(gs["throws"], (LA, LB)):
    s.wire(tx, ty, tx, ly)
    s.junction(tx, ly)
cl, crr = s.series_h("C", "CGND", ".05u 600V", 243, 194)
s.wire(gs["pole"][0], 194, cl, 194)
s.wire(crr, 194, 249, 194)
s.gnd(249, 194, 0)
s.wire(pt["ht_a"][0], pt["ht_a"][1], pt["ht_a"][0] + 12, pt["ht_a"][1])
s.glabel("HT_A", pt["ht_a"][0] + 12, pt["ht_a"][1], 0)
s.wire(pt["tap"][0], pt["tap"][1], pt["tap"][0] + 2, pt["tap"][1])
s.glabel("HT_TAP", pt["tap"][0] + 2, pt["tap"][1], 0)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], pt["ht_ct"][0] + 12, pt["ht_ct"][1])
s.gnd(pt["ht_ct"][0] + 12, pt["ht_ct"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], pt["ht_b"][0] + 4, pt["ht_b"][1])
s.glabel("HT_B", pt["ht_b"][0] + 4, pt["ht_b"][1], 0)

s.note("The standby switch and its 0.05 µF are drawn as the layout page wires them; the schematic page has neither. The choke's resistance and the output transformer's load are our estimates")
s.note("The Presence pot's free end lug is drawn strapped to its wiper, as the layout page wires it; the schematic page leaves it open")
s.write(OUT, [
    "Heater wiring omitted — see the board drawing",
])
print(f"wrote {OUT}")
