#!/usr/bin/env python3
"""Generate amps/5f10/schematic.kicad_sch from the stage-template library.

Values per the published Harvard 5F10 (F-EF) drawing (see amps/5f10/meta.yaml).
Signal flows left->right on the upper rows; power supply + bias sit below.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "5f10" / "schematic.kicad_sch"
s = Sch()

# ---- input: three jacks, each a 68k stopper, merged to the 6AT6 grid ------
# The chassis has three jacks (1/2/3) and no grid leak. The F-EF sheet draws
# each jack's normalling (shunt) contact as an arrow up onto its tip line and
# chains them: jack 3's contact to jack 2's tip, jack 2's to jack 1's tip,
# jack 1's to ground. With nothing plugged in every contact is closed, so the
# 6AT6 grid's DC path is grid bus -> R1s -> jack-1 tip -> jack-1 contact ->
# ground (R2s and R3s reach the same ground through the chain). The sheet
# draws the jacks' tip and contact only, no sleeve, so the sleeve pins stay
# unwired (sch_open_pins.yaml). netlist.cir models the closed state as
# `RGAT GAT 0 68k`, which sch_map.yaml binds to R1s; verify_schematic_nets.py
# joins each cx:JACK_SW's tip and contact, so that binding holds only through
# the drawn contact chain.
#
# History: before cx:JACK_SW the ground was a bare symbol at R1s's foot with a
# caption saying which contact it stood for, and until 2026-09-09 that
# grounded node was also lettered IN1 — the drawing said input jack 1 is
# shorted to ground, on a page carrying schematic_claim: verified. No gate
# could see it: the equivalence gate began at the grid and the netlist models
# no input node.
GB = 44          # grid-bus x
JX = 20          # jack centres (mirrored: contacts face right, at JX + 5.08)
jk = {}
for n, ref, y in [(3, "R3s", 86), (2, "R2s", 96), (1, "R1s", 112)]:
    j = jk[n] = s.jack_sw(f"JI{n}", f"input {n}", JX, y + 2.54, mirror=True,
                          lx=-14.0, ly=-0.8)
    l, r = s.series_h("R", ref, "68k", 36, y)
    s.wire(j["tip"][0], y, l, y)
    s.wire(r, y, GB, y)
    s.junction(GB, y)
# normalling chain, as F-EF draws it: contact 3 -> tip 2, contact 2 -> tip 1,
# contact 1 -> ground
for n, cx in [(3, 28), (2, 30)]:
    nx, ny = jk[n]["norm"]
    ty = jk[n - 1]["tip"][1]
    s.wire(nx, ny, cx, ny)
    s.wire(cx, ny, cx, ty)
    s.junction(cx, ty)
nx, ny = jk[1]["norm"]
s.wire(nx, ny, 28, ny)
s.wire(28, ny, 28, ny + 6)
s.gnd(28, ny + 6)
s.wire(GB, 86, GB, 112)        # grid bus
s.caption('Inputs: an unplugged jack\'s shunt contact closes on its tip (3 > 2 > 1 > gnd)', 6, 79, 1.1)

# ---- V1 6AT6 first stage ------------------------------------------------
t1 = s.triode("V1", "6AT6", 54, 100)
s.wire(GB, 100, t1["g"][0], 100)
s.junction(GB, 100)
s.plate_load("RL1", "100k", t1["p"], "B+3")
s.wire(54, 107.62, 54, 109)
s.shunt_rc("RK1", "1.5k", "C1", "25u", 54, 109)

# ---- volume + tone ------------------------------------------------------
# 6AT6 plate -> .02u -> volume(1M) top = node A. The F-EF sheet (and its
# layout page, lug for lug) hangs the TONE pot's WIPER on node A: one end of
# the tone track bleeds to ground through .005u, the other reaches the volume
# WIPER (node W, the driver grid) through .0005u — a single-knob blend between
# a cut path and a treble path, not a bright cap across the volume plus a
# separate cut rheostat (the drawing until 2026-10-03; V1 audit, 5f10.md).
tee = 100 - 7.62 - 3.48        # plate-stub tee y
s.wire(54, tee, 63, tee)
s.junction(54, tee)
cl, cr = s.series_h("C", "C2", ".02u", 67, tee)
s.wire(63, tee, cl, tee)
s.wire(cr, tee, 74, tee)       # node A (volume top)
s.sym("POT", "VR1", "1M vol", 74, tee + 3.81)
s.gnd(74, tee + 7.62)          # cold lug: pot centre + 3.81, not + 7.62
s.wire(79.08, tee + 3.81, 92, tee + 3.81)   # volume wiper = node W
s.junction(79.08, tee + 3.81)
# tone pot: wiper -> node A (up and over), pin 3 -> .005u -> ground,
# pin 1 (clockwise, brighter) -> .0005u -> node W
s.sym("POT", "VR2", "1M tone", 96, tee - 6, mirror="x", lx=-12.5)
s.wire(101.08, tee - 6, 104, tee - 6)
s.wire(104, tee - 6, 104, tee - 22)
s.wire(104, tee - 22, 74, tee - 22)
s.wire(74, tee - 22, 74, tee)
s.junction(74, tee)
s.sym("C", "C4", ".005u", 96, tee - 13.62)
s.gnd(96, tee - 17.43, rot=90)
s.sym("C", "C3", "500p", 96, tee + 1.62)
s.wire(96, tee + 5.43, 96, tee + 8)
s.wire(96, tee + 8, 92, tee + 8)
s.junction(92, tee + 8)
# node W -> 12AX7 driver grid
s.wire(92, tee + 3.81, 92, tee + 8)
s.wire(92, tee + 8, 92, 110)
s.wire(92, 110, 106.38, 110)

# ---- V2A 12AX7 driver ---------------------------------------------------
# The factory layout numbers this socket: the driver is on pins 1-2-3 and the
# cathodyne on 6-7-8. So V2A is the valve's unit 2 and V2B its unit 1.
t2a = s.triode("V2A", "12AX7", 114, 110, unit=2)
s.wire(106.38, 110, t2a["g"][0], 110)
s.plate_load("RL2", "100k", t2a["p"], "B+3")
# unbypassed 1.5k cathode; 56k NFB from the speaker returns here
s.wire(114, 117.62, 114, 120)
s.junction(114, 120)
# RK2 label lifted so its reference clears the 56k NFB wire at y=120
s.sym("R", "RK2", "1.5k", 114, 123.81, ly=-5.0)
s.gnd(114, 127.62)
nl, nr = s.series_h("R", "RNFB", "56k", 122, 120)
s.wire(114, 120, nl, 120)
s.wire(nr, 120, 128, 120)
s.wire(128, 120, 128, 123.5)
s.glabel("SPKR", 128, 123.5, 270)

# ---- V2B 12AX7 cathodyne phase inverter --------------------------------
# driver plate -> .02u -> PI grid; 1M leak to the 1.5k/56k cathode junction
ptee = 110 - 7.62 - 3.48
s.wire(114, ptee, 124, ptee)
s.junction(114, ptee)
dl, dr = s.series_h("C", "C5", ".02u", 128, ptee)
s.wire(124, ptee, dl, ptee)
s.wire(dr, ptee, 132.38, ptee)
s.wire(132.38, ptee, 132.38, 110)
t2b = s.triode("V2B", "12AX7", 140, 110, unit=1)
s.wire(132.38, 110, t2b["g"][0], 110)
s.plate_load("RL3", "56k", t2b["p"], "B+3")
# cathode stack: K -> 1.5k -> J -> 56k -> gnd; grid leak 1M to J
s.wire(140, 117.62, 140, 120)
s.sym("R", "RKA", "1.5k", 140, 123.81)
s.junction(140, 127.62)
s.sym("R", "RKB", "56k", 140, 131.43, lx=-9.4, ly=1.0)  # top pin == RKA's foot
                                        # at 127.62; lettering clear of the tap
s.gnd(140, 135.24)
# grid leak from PI grid down to the junction J (140,127.62)
# Down to RGPI's head only: taken to 127.62 the run swallowed the resistor,
# shorting the leak and tying the PI grid to the tail junction.
s.wire(132.38, 110, 132.38, 120)
s.junction(132.38, 110)
# RGPI label moved to the clear gap on the right (was overlapping the 56k NFB R)
s.sym("R", "RGPI", "1M", 132.38, 123.81)
s.wire(132.38, 127.62, 140, 127.62)

# ---- couplers from the PI to the 6V6 grids ------------------------------
# plate (top) -> C6 .1u/400 -> upper 6V6 grid (approached horizontally at y=92,
# clear of the grid-leak RG1 that drops from that node); cathode -> C7 -> lower
s.wire(140, ptee, 146.19, ptee)       # plate-side tap
s.junction(140, ptee)
al, ar = s.series_h("C", "C6", ".1u", 150, ptee)
s.wire(ar, ptee, 155, ptee)
s.wire(155, ptee, 155, 92)
s.wire(155, 92, 158.75, 92)
# Cathode-side tap ON the cathode pin, the top of the 1.5k: F-EF's schematic
# runs the .1-200 from the +44.3 V dot and its layout puts the cap's eyelet on
# the 1500's cathode end. (11e9875 had moved it to the 1.5k/56k junction to
# agree with a netlist that read C7 on JPI; the netlist was the misreading.)
s.junction(140, 120)
s.wire(140, 120, 146.19, 120)
kl, kr = s.series_h("C", "C7", ".1u", 150, 120)
s.wire(kr, 120, 158.75, 120)
s.wire(158.75, 120, 158.75, 132)

# ---- 6V6GT pair, fixed bias --------------------------------------------
# Shift V3/V4 and T1 right by +7 mm to leave a clear wire lead between
# Rs1/Rs2 and the g1 pin so V3's grid voltage label belongs plainly to it.
PX = 182.26
for y, vref, gl, st in [(92, "V3", "RG1", "Rs1"), (132, "V4", "RG2", "Rs2")]:
    l, r = s.series_h("R", st, "1.5k", 163.83, y)
    s.wire(158.75, y, l, y)
    p = s.pentode(vref, "6V6GT", PX, y)
    s.wire(r, y, p["g1"][0], y)
    s.junction(158.75, y)
    s.sym("R", gl, "220k", 158.75, y + 3.81)
    s.wire(158.75, y + 7.62, 158.75, y + 10.16)
    s.glabel("-27V", 158.75, y + 10.16, 270)
    s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 2.54, p["g2"][1])
    s.glabel("B+2", p["g2"][0] + 2.54, p["g2"][1], 0)
    s.gnd(PX, p["k"][1])               # cathode to ground (fixed bias)

# ---- output transformer -------------------------------------------------
TX = 7.0
s.sym("OT_PP", "T1", "PP OT", 203.2 + TX, 112)
s.wire(PX, 83.745, PX, 81.28)
s.wire(PX, 81.28, 194.31 + TX, 81.28)
s.wire(194.31 + TX, 81.28, 194.31 + TX, 106.92)   # upper plate -> PRI_A
s.wire(PX, 123.745, PX, 121.3)
s.wire(PX, 121.3, 190 + TX, 121.3)
s.wire(190 + TX, 121.3, 190 + TX, 117.08)
s.wire(190 + TX, 117.08, 194.31 + TX, 117.08)     # lower plate -> PRI_B
s.wire(194.31 + TX, 112, 191.77 + TX, 112)
s.wire(191.77 + TX, 112, 191.77 + TX, 109)
s.glabel("B+1", 191.77 + TX, 109, 90)             # center tap
s.wire(212.09 + TX, 109.46, 214.63 + TX, 109.46)
s.glabel("SPKR", 214.63 + TX, 109.46, 0)          # NFB taps this node
s.wire(212.09 + TX, 114.54, 214.63 + TX, 114.54)
s.glabel("GND", 214.63 + TX, 114.54, 0)

# ---- power supply -------------------------------------------------------
s.text("Power supply — HT winding, 5Y3GT full-wave (heaters, AC switch/fuse omitted)", 22, 158, 1.5)
for x, ref, ht in [(45.72, "V5A", "HT_A"), (58.42, "V5B", "HT_B")]:
    s.glabel(ht, x, 157.5, 90)
    s.wire(x, 157.5, x, 160.16)
    s.diode_tube(ref, "5Y3GT", x, 167.78, lx=(-11.4 if ref == "V5A" else 6.0))
    s.wire(x, 175.4, x, 177.8)
s.wire(45.72, 177.8, 90.17, 177.8)
s.junction(58.42, 177.8)
s.junction(71.12, 177.8)
s.sym("C", "C8", "16u", 71.12, 181.61)
s.gnd(71.12, 185.42)
s.glabel("B+1", 90.17, 177.8, 0)
s.wire(90.17, 177.8, 92.71, 177.8)
l, r = s.series_h("R", "RD1", "470", 96.52, 177.8)
s.wire(r, 177.8, 109.22, 177.8)
s.junction(102.87, 177.8)
s.glabel("B+2", 102.87, 175.26, 90)
s.wire(102.87, 175.26, 102.87, 177.8)
s.junction(106.68, 177.8)
s.sym("C", "C9", "16u", 106.68, 181.61)
s.gnd(106.68, 185.42)
l, r = s.series_h("R", "RD2", "22k", 113.03, 177.8)
s.wire(r, 177.8, 124.46, 177.8)
s.junction(119.38, 177.8)
s.glabel("B+3", 119.38, 175.26, 90)
s.wire(119.38, 175.26, 119.38, 177.8)
s.sym("C", "C10", "16u", 124.46, 181.61)
s.gnd(124.46, 185.42)

# ---- bias supply --------------------------------------------------------
# F-EF (schematic page 6378x3898; crop tmp/boards2/crops/5f10-schem-bias.png)
# draws the bias feed from the HT winding's own tap between the top end and the
# centre tap, through the 6800 INTO the selenium rectifier's "+" end, with the
# 56K bleeder and the one 25 uF can on the -27 V side. Until 2026-09-10 this
# row hung the rectifier on a 5Y3GT plate (HT_B) and put the resistor after it.
s.text("Bias supply — HT tap -> 6.8k -> selenium rectifier -> -27 V (25u)", 138, 160, 1.3)
s.glabel("HT_TAP", 138, 168, 180)
l, r = s.series_h("R", "RB1", "6.8k", 145.5, 168)
s.wire(138, 168, l, 168)
s.wire(r, 168, 151.92, 168)
s.sym("DIODE_SS", "D1", "SEL", 157, 168, lx=-2.0, ly=-5.4, rot=180, label_rot=0)
s.wire(162.08, 168, 180.0, 168)
s.junction(165.0, 168)
s.sym("R", "RB2", "56k", 165.0, 171.81)
s.gnd(165.0, 175.62)
s.junction(175.0, 168)
s.sym("C", "C11", "25u", 175.0, 171.81, lx=2.2)
s.gnd(175.0, 175.62)
s.glabel("-27V", 180.0, 168, 0)

# ---- power transformer (HT winding + bias tap) -------------------------
# Drawn so the bias feed starts where F-EF starts it: a fourth terminal on the
# HT winding between one end and the centre tap (the lead the layout page
# letters WHITE). The 5 V and 6.3 V windings, mains switch and fuse are not drawn.
pt = s.pt("T2", "n/a", 188, 188, tap=True)
s.wire(pt["pri1"][0], pt["pri1"][1], pt["pri1"][0] - 3, pt["pri1"][1])
s.glabel("MAINS", pt["pri1"][0] - 3, pt["pri1"][1], 180)
s.wire(pt["pri2"][0], pt["pri2"][1], pt["pri2"][0] - 3, pt["pri2"][1])
s.glabel("MAINS N", pt["pri2"][0] - 3, pt["pri2"][1], 180)
s.wire(pt["ht_a"][0], pt["ht_a"][1], pt["ht_a"][0] + 12, pt["ht_a"][1])
s.glabel("HT_A", pt["ht_a"][0] + 12, pt["ht_a"][1], 0)
s.wire(pt["tap"][0], pt["tap"][1], pt["tap"][0] + 2, pt["tap"][1])
s.glabel("HT_TAP", pt["tap"][0] + 2, pt["tap"][1], 0)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], pt["ht_ct"][0] + 12, pt["ht_ct"][1])
s.gnd(pt["ht_ct"][0] + 12, pt["ht_ct"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], pt["ht_b"][0] + 4, pt["ht_b"][1])
s.glabel("HT_B", pt["ht_b"][0] + 4, pt["ht_b"][1], 0)

s.write(OUT, [
    "Heaters, AC switch/fuse/pilot omitted — see the netlist and the sources list",
])
print(f"wrote {OUT}")
