#!/usr/bin/env python3
"""Generate amps/dr103-ab0309/schematic.kicad_sch from the stage-template library.

The Hiwatt DR103 Two-Input Revision (S/No. AB0309 Onwards) — redrawn from the
circuit facts on the three dated factory schematics in the Biacrown / Audio
Brothers owner's manual (Hiwatt_100w_dr103.pdf, archived at EL34World):
  - "HIWATT DR103 POWER SUPPLY CIRCUIT DIAGRAM"  Drawn 22/11/94  Issue 3.
  - "HIWATT DR103 PREAMPLIFIER CIRCUIT DIAGRAM"  Drawn 19/05/95  Issue 4. S/No. AB0309 Onwards
  - "HIWATT DR103 OUTPUT STAGE CIRCUIT DIAGRAM"  Drawn 25/04/94  Issue 1.

Nothing is traced: this is a clean redraw from the values those sheets letter.
Schematic lettering follows the amp's declared UK idiom (RKM / nanofarad).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "dr103-ab0309" / "schematic.kicad_sch"
s = Sch()

# ============================== NOTES ======================================
s.note(
    "Drawn from three dated Hiwatt DR103 factory sheets (Power Supply Issue 3, 22/11/94; "
    "Preamplifier Issue 4, S/No. AB0309 Onwards, 19/05/95; Output Stage Issue 1, 25/04/94). "
    "British drafting shorthand (2k2, 1k5, 47n). Printed voltages: 160 V at V1A plate, "
    "140 V at shared V2 plate, −38 V fixed bias. HT1 is unprinted (assumed 460 V in simulation)."
)
s.note(
    "V4 is drawn as ECC83 per the Issue 4 preamp schematic (\"VALVES V1,V2,V3,V4 = ECC83\"); "
    "the manual's specification page contradicts it by listing ECC81 for V4. "
    "Page 4 draws open NORMAL INPUT and BRILLIANT INPUT terminals with neither jacks nor grid leaks; "
    "J1 and J2 represent those terminals without inventing unprinted grid-leak resistors."
)
s.note(
    "A narrow vertical scan gap on Page 4 clips the 'p' of C12 (1000p) and the 'K' of RKCF (220k). "
    "Valve pin numbers, preamp resistor wattages, screen-stopper wattages and C21/C22 voltage ratings "
    "are unprinted. C23's positive lead returns to ground (Page 3 draws a generic thick-bar-up symbol)."
)
s.note(
    "Which end of each pot is clockwise and the valve pin numbers are our reading: "
    "the manual has no layout page. Clockwise is taken as more on every control; on Presence that is the C13 end. "
    "Heaters are not drawn (absent from all three sheets)."
)

# ====================== V1 INPUT VALVE — TWO CHANNELS ======================
s.caption("V1 — Normal & Brilliant channels (shared 1k5 / 100u 10V cathode)", 16, 26, 1.55)

v1a = s.triode("V1A", "ECC83", 60, 56)
v1b = s.triode("V1B", "ECC83", 60, 108)

# Normal channel (top): J1 -> V1A grid (no grid leak drawn on Page 4); 22n -> 470k log vol
j1 = s.jack("J1", "1/4 in", 24, 56 + 2.54, mirror=True)
s.wire(j1["tip"][0], 56, v1a["g"][0], 56)
s.wire(j1["sleeve"][0], 61.08, 34, 61.08)
s.wire(34, 61.08, 34, 66)
s.gnd(34, 66)
s.plate_load("RL1", "220k", v1a["p"], "B+5")
ty1 = v1a["p"][1] - 3.48
s.wire(60, ty1, 74, ty1)
s.junction(60, ty1)
cl, cr = s.series_h("C", "C2", "22n", 80, ty1)
s.wire(74, ty1, cl, ty1)
s.wire(cr, ty1, 94, ty1)
s.sym("POT", "VR1", "470k log", 94, ty1 + 3.81, lx=4.2, ly=-4.2)
s.wire(94, ty1 + 7.62, 94, ty1 + 11)
s.gnd(94, ty1 + 11)

# Brilliant channel (bottom): J2 -> V1B grid (no grid leak drawn on Page 4); 1000p -> 470k log vol
j2 = s.jack("J2", "1/4 in", 24, 108 + 2.54, mirror=True)
s.wire(j2["tip"][0], 108, v1b["g"][0], 108)
s.wire(j2["sleeve"][0], 113.08, 34, 113.08)
s.wire(34, 113.08, 34, 118)
s.gnd(34, 118)
s.plate_load("RL2", "220k", v1b["p"], "B+5")
ty2 = v1b["p"][1] - 3.48
s.wire(60, ty2, 74, ty2)
s.junction(60, ty2)
cl2, cr2 = s.series_h("C", "C3", "1000p", 80, ty2)
s.wire(74, ty2, cl2, ty2)
s.wire(cr2, ty2, 94, ty2)
s.sym("POT", "VR2", "470k log", 94, ty2 + 3.81, lx=4.2, ly=-4.2)
s.wire(94, ty2 + 7.62, 94, ty2 + 11)
s.gnd(94, ty2 + 11)

# Shared V1 cathode (linked by Page 4's "From V1a" arrow) -> 1k5 || 100u 10V
s.wire(60, v1a["k"][1], 60, 68)
s.wire(60, 68, 67, 68)
s.wire(67, 68, 67, 120)
s.wire(60, v1b["k"][1], 60, 120)
s.wire(60, 120, 67, 120)
s.junction(67, 120)
s.shunt_rc("RK1", "1k5", "C1", "100u 10V", 67, 120, dx=10.16)

# ================== V2 COMMON-PLATE DUAL-TRIODE MIXER ======================
s.caption("V2 — common-plate mixer (no tone-stack CF)", 112, 26, 1.55)

V2_Y = 76.0
v2a = s.triode("V2A", "ECC83", 122, V2_Y)
v2b = s.triode("V2B", "ECC83", 142, V2_Y)

# Normal wiper -> V2A grid; Brilliant wiper -> V2B grid
s.wire(99.08, ty1 + 3.81, 108, ty1 + 3.81)
s.wire(108, ty1 + 3.81, 108, V2_Y)
s.wire(108, V2_Y, v2a["g"][0], V2_Y)

s.wire(99.08, ty2 + 3.81, 132, ty2 + 3.81)
s.wire(132, ty2 + 3.81, 132, V2_Y)
s.wire(132, V2_Y, v2b["g"][0], V2_Y)

# Common plates -> ONE 100k load to B+4
VP2 = v2a["p"][1] - 3.0
s.wire(122, v2a["p"][1], 122, VP2)
s.wire(142, v2b["p"][1], 142, VP2)
s.wire(122, VP2, 162, VP2)
s.junction(122, VP2)
s.junction(142, VP2)
s.sym("R", "RL3", "100k", 122, VP2 - 3.81, lx=-10.0)
s.wire(122, VP2 - 7.62, 122, VP2 - 11.0)
s.glabel("B+4", 122, VP2 - 11.0, 90)

# V2A (Normal) cathode: 1k unbypassed; V2B (Brilliant) cathode: 1k || 47n
s.wire(122, v2a["k"][1], 122, 90)
s.sym("R", "RK2A", "1k", 122, 93.81, lx=-8.2)
s.gnd(122, 97.62)
s.wire(142, v2b["k"][1], 142, 90)
s.shunt_rc("RK2B", "1k", "C4", "47n", 142, 90, dx=10.16)

# ================= HIWATT PASSIVE PLATE-DRIVEN TONE STACK ==================
s.caption("Passive tone stack & master volume", 160, 26, 1.55)

# Input node = common V2 plate line at y = VP2 (65.38)
TS_IN = 162.0
# Slope branch: RSL 100k -> node S (y=108) -> C5 47n to MB junction (188, 108)
#                                        -> C6 47n to ground
s.junction(TS_IN, VP2)
s.wire(TS_IN, VP2, TS_IN, 80.19)
s.sym("R", "RSL", "100k", TS_IN, 84.0, lx=-10.2)
s.wire(TS_IN, 87.81, TS_IN, 108)
s.junction(TS_IN, 108)
c5l, c5r = s.series_h("C", "C5", "47n", 175, 108)
s.wire(TS_IN, 108, c5l, 108)
s.wire(c5r, 108, 188, 108)
s.wire(TS_IN, 108, TS_IN, 114.19)
s.sym("C", "C6", "47n", TS_IN, 118.0, lx=-8.2)
s.wire(TS_IN, 121.81, TS_IN, 128)
s.wire(TS_IN, 128, 188, 128)

# Treble branch: C7 1000p -> TX (176, VP2) -> C8 220p -> VR3 top (188, VP2)
#                                         -> RTB 220k -> VR3 bot (176, 78)
c7l, c7r = s.series_h("C", "C7", "1000p", 169, VP2)
s.wire(TS_IN, VP2, c7l, VP2)
s.wire(c7r, VP2, 176, VP2)
s.junction(176, VP2)
c8l, c8r = s.series_h("C", "C8", "220p", 182, VP2)
s.wire(176, VP2, c8l, VP2)
s.wire(c8r, VP2, 188, VP2)
s.wire(176, VP2, 176, 68.19)
s.sym("R", "RTB", "220k", 176, 72.0, lx=-10.2)
s.wire(176, 75.81, 176, 78)
s.wire(176, 78, 188, 78)
s.junction(176, 78)
s.junction(188, 78)
s.sym("POT", "VR3", "220k lin treb", 188, 69.19, lx=3.8, ly=-8.0)
s.wire(188, VP2, 188, 65.38)
s.wire(188, 73.0, 188, 78)

# RTM 22k (176, 78 -> 176, 90) -> Middle pot VR4 (188, 94) || C9 1000p (200, 94)
s.wire(176, 78, 176, 80.19)
s.sym("R", "RTM", "22k", 176, 84.0, lx=-9.0)
s.wire(176, 87.81, 176, 90)
s.wire(176, 90, 200, 90)
s.junction(188, 90)
s.sym("POT", "VR4", "100k lin mid", 188, 93.81, lx=-15.0, ly=-0.5)
# Middle wiper strapped to top lug
s.wire(193.08, 93.81, 195, 93.81)
s.wire(195, 93.81, 195, 90)
s.junction(195, 90)
# C9 1000p shunts VR4
s.sym("C", "C9", "1000p", 200, 93.81, lx=2.6, ly=0.0)
s.wire(200, 97.62, 200, 108)
s.wire(188, 97.62, 188, 108)
s.wire(188, 108, 200, 108)
s.junction(188, 108)

# Bass pot VR5 470k log (188, 118) — wiper strapped to top lug (188, 108)
s.wire(188, 108, 188, 114.19)
s.sym("POT", "VR5", "470k log bass", 188, 118.0, lx=-16.0, ly=3.5)
s.wire(193.08, 118.0, 200, 118.0)
s.wire(200, 118.0, 200, 108)
s.junction(200, 108)
s.wire(188, 121.81, 188, 128)
s.gnd(188, 128)
s.junction(188, 128)

# Treble wiper -> RMV1 22k -> Master Volume VR6 220k lin
s.wire(193.08, 69.19, 210, 69.19)
s.wire(210, 69.19, 210, 72.19)
s.sym("R", "RMV1", "22k", 210, 76.0, lx=2.8)
s.wire(210, 79.81, 210, 86.19)
s.sym("POT", "VR6", "220k lin MV", 210, 90.0, lx=2.8, ly=-7.2)
s.wire(210, 93.81, 210, 99)
s.gnd(210, 99)

# ================== V3 DRIVER + DC-REFERENCE CATHODE FOLLOWER ==============
s.caption("V3 — driver & DC-ref CF", 224, 26, 1.55)

V3_Y = 90.0
v3a = s.triode("V3A", "ECC83", 232, V3_Y)
v3b = s.triode("V3B", "ECC83 CF", 262, V3_Y)

# Master volume wiper -> V3A grid
s.wire(215.08, 90.0, v3a["g"][0], V3_Y)
s.plate_load("RL4", "100k", v3a["p"], "B+5")
s.wire(232, v3a["k"][1], 232, 104)
s.sym("R", "RK3", "1k5", 232, 107.81, lx=-9.0)
s.gnd(232, 111.62)

# V3B: plate to B+5; grid biased by RBG1 1M (to B+5) / RBG2 220k (to GND)
# Place RBG1 above P3A_TEE (y=78.90) so the V3A plate wire passes cleanly below RBG1's body.
s.wire(262, v3b["p"][1], 262, 64)
s.junction(262, 64)
s.wire(262, 64, 262, 58)
s.glabel("B+5", 262, 58, 90)
s.wire(262, 64, 246, 64)
s.wire(246, 64, 246, 66.19)
s.sym("R", "RBG1", "1M", 246, 70.0, lx=-8.2)
s.wire(246, 73.81, 246, V3_Y)
s.junction(246, V3_Y)
s.wire(246, V3_Y, v3b["g"][0], V3_Y)
s.wire(246, V3_Y, 246, 104)
s.sym("R", "RBG2", "220k", 246, 107.81, lx=-10.0)
s.gnd(246, 111.62)

# V3B cathode -> RKCF 220k to GND, and right to RS4 and RGB (V4 grid leaks)
CF_Y = 104.0
s.wire(262, v3b["k"][1], 262, CF_Y)
s.junction(262, CF_Y)
s.sym("R", "RKCF", "220k", 262, CF_Y + 3.81, lx=2.6)
s.gnd(262, CF_Y + 7.62)

# V3A plate tee -> C10 47n -> V4A grid; RS4 100k from V4A grid to V3B cathode
# (and C12 1000p to presence)
P3A_TEE = v3a["p"][1] - 3.48
s.junction(232, P3A_TEE)
s.wire(232, P3A_TEE, 276, P3A_TEE)
s.junction(276, P3A_TEE)
c10l, c10r = s.series_h("C", "C10", "47n", 284, P3A_TEE)
s.wire(276, P3A_TEE, c10l, P3A_TEE)
s.wire(c10r, P3A_TEE, 292, P3A_TEE)
s.wire(292, P3A_TEE, 292, 82.0)
s.junction(292, 82.0)
s.wire(292, 82.0, 292, 86.19)
s.sym("R", "RS4", "100k", 292, 90.0, lx=-10.2)
s.wire(292, 93.81, 292, CF_Y)
s.junction(292, CF_Y)

# ================= V4 LONG-TAILED-PAIR PHASE INVERTER ======================
s.caption("V4 — LTP phase inverter", 296, 26, 1.55)

V4A_Y, V4B_Y = 82.0, 128.0
v4a = s.triode("V4A", "ECC83", 312, V4A_Y)
v4b = s.triode("V4B", "ECC83", 312, V4B_Y)

# C10 / RS4 junction -> V4A grid; V3B cathode line -> RS4 foot and RGB
s.wire(292, V4A_Y, v4a["g"][0], V4A_Y)
s.wire(262, CF_Y, 298, CF_Y)

# RGB 1M between V3B cathode and V4B grid
s.wire(298, CF_Y, 298, 110.19)
s.sym("R", "RGB", "1M", 298, 114.0, lx=-8.2)
s.wire(298, 117.81, 298, V4B_Y)
s.junction(298, V4B_Y)
s.wire(298, V4B_Y, v4b["g"][0], V4B_Y)

# Unequal plate loads 82k (V4A -> OUTPUT 1) / 91k (V4B -> OUTPUT 2) off B+3
s.plate_load("RLA", "82k", v4a["p"], "B+3")
s.plate_load("RLB", "91k", v4b["p"], "B+3")
PA_Y = v4a["p"][1] - 3.48
PB_Y = v4b["p"][1] - 3.48
s.junction(312, PA_Y)
s.wire(312, PA_Y, 336, PA_Y)
s.glabel("OUTPUT 1", 336, PA_Y, 0)
s.junction(312, PB_Y)
s.wire(312, PB_Y, 336, PB_Y)
s.glabel("OUTPUT 2", 336, PB_Y, 0)

# Tail: cathodes -> RTAIL 22k -> JPI (y=154) -> RT2 2k2 -> GND
JY = 154.0
s.wire(312, v4a["k"][1], 320, v4a["k"][1])
s.wire(320, v4a["k"][1], 320, 139)
s.wire(312, v4b["k"][1], 312, 139)
s.wire(312, 139, 320, 139)
s.junction(320, 139)
s.wire(320, 139, 320, 141.19)
s.sym("R", "RTAIL", "22k", 320, 145.0, lx=2.8)
s.wire(320, 148.81, 320, JY)
s.junction(320, JY)
s.sym("R", "RT2", "2k2", 320, JY + 3.81, lx=2.8)
s.gnd(320, JY + 7.62)

# C11 100n 160V from V4B grid -> JPI
s.wire(298, V4B_Y, 298, 140.19)
s.sym("C", "C11", "100n 160V", 298, 144.0, lx=-14.2)
s.wire(298, 147.81, 298, JY)
s.junction(298, JY)
s.wire(298, JY, 320, JY)

# ---- Presence & negative feedback ----
s.wire(276, P3A_TEE, 276, 166.19)
s.sym("C", "C12", "1000p", 276, 170.0, lx=-10.8)
s.wire(276, 173.81, 276, 178)
s.wire(276, 178, 282.19, 178)
# Pin 1 (clockwise) at the C13 end: there the wiper shunts the feedback junction's
# treble, about 8 dB more at 3 kHz than at the C12 end, where it shunts V3A's plate.
s.sym("POT", "VR7", "100k lin pres", 286, 178, rot=270, lx=-8.0, ly=-8.5)
s.wire(286, 183.08, 286, 185.19)
s.sym("R", "RPG", "470", 286, 189.0, lx=2.6)
s.gnd(286, 192.81)
c13l, c13r = s.series_h("C", "C13", "100n", 296, 178)
s.wire(289.81, 178, c13l, 178)
s.wire(c13r, 178, 304, 178)
s.wire(304, 178, 304, JY)
s.junction(304, JY)

# Shunt leg at JPI: RPD 470 -> C14 10n -> GND
s.junction(312, JY)
s.wire(312, JY, 312, 159.19)
s.sym("R", "RPD", "470", 312, 163.0, lx=-9.0)
s.wire(312, 166.81, 312, 170.19)
s.sym("C", "C14", "10n", 312, 174.0, lx=-8.2)
s.gnd(312, 177.81)

# RNFB 10k -> SPKR (16 ohm tap)
nl, nr = s.series_h("R", "RNFB", "10k", 332, JY)
s.wire(320, JY, nl, JY)
s.wire(nr, JY, 342, JY)
s.glabel("SPKR", 342, JY, 0)

# ==================== V5–V8 4 × EL34 OUTPUT STAGE ==========================
s.caption("Output — 4 × EL34 (matched), TH7549/2", 372, 26, 1.55)

out_tubes = {}
for in_y, dlab, cref, glref, gcol, pairs in [
    (66.0, "OUTPUT 1", "C15", "RGL1", 398,
     [(48.0, "V5", "RS5", "RSC5"), (84.0, "V6", "RS6", "RSC6")]),
    (156.0, "OUTPUT 2", "C16", "RGL2", 398,
     [(138.0, "V7", "RS7", "RSC7"), (174.0, "V8", "RS8", "RSC8")]),
]:
    s.glabel(dlab, 372, in_y, 180)
    cl3, cr3 = s.series_h("C", cref, "47n 400V", 384, in_y)
    s.wire(372, in_y, cl3, in_y)
    s.wire(cr3, in_y, gcol, in_y)
    s.junction(gcol, in_y)
    # Grid bus spans both control grids + drops to 100k grid leak to -BIAS
    top_y = pairs[0][0]
    bot_y = pairs[-1][0]
    s.wire(gcol, top_y, gcol, bot_y + 10.0)
    s.junction(gcol, bot_y)
    s.sym("R", glref, "100k", gcol, bot_y + 13.81, lx=-10.2)
    s.wire(gcol, bot_y + 17.62, gcol, bot_y + 21.0)
    s.glabel("-BIAS", gcol, bot_y + 21.0, 270)
    for gy, vref, stref, scref in pairs:
        sl, sr = s.series_h("R", stref, "22k", gcol + 10, gy)
        s.wire(gcol, gy, sl, gy)
        p = s.pentode(vref, "EL34", 428, gy, lx=-14.0, ly=4.4)
        s.wire(sr, gy, p["g1"][0], gy)
        s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 2.5, p["g2"][1])
        sc1, sc2 = s.series_h("R", scref, "100", p["g2"][0] + 6.31, p["g2"][1])
        s.wire(sc2, p["g2"][1], p["g2"][0] + 13.0, p["g2"][1])
        s.glabel("B+SCR", p["g2"][0] + 13.0, p["g2"][1], 0)
        s.gnd(428, p["k"][1])
        out_tubes[vref] = p

# Output transformer T2 (TH7549/2)
t2 = s.ot_pp("T2", "TH7549/2", 488, 111, lx=-8.0, ly=-13.0)
# V5 & V6 plates -> T2 pri_a
s.wire(out_tubes["V5"]["p"][0], out_tubes["V5"]["p"][1], 428, 34)
s.wire(428, 34, 468, 34)
s.wire(468, 34, 468, t2["pri_a"][1])
s.wire(468, t2["pri_a"][1], t2["pri_a"][0], t2["pri_a"][1])
s.wire(out_tubes["V6"]["p"][0], out_tubes["V6"]["p"][1], 428, 70)
s.wire(428, 70, 468, 70)
s.junction(468, 70)

# V7 & V8 plates -> T2 pri_b
s.wire(out_tubes["V7"]["p"][0], out_tubes["V7"]["p"][1], 428, 124)
s.wire(428, 124, 468, 124)
s.wire(out_tubes["V8"]["p"][0], out_tubes["V8"]["p"][1], 428, 160)
s.wire(428, 160, 468, 160)
s.wire(468, 160, 468, t2["pri_b"][1])
s.junction(468, 124)
s.wire(468, t2["pri_b"][1], t2["pri_b"][0], t2["pri_b"][1])

# OT primary CT -> B+1; secondary -> SPKR / GND
s.wire(t2["ct"][0], t2["ct"][1], 474, t2["ct"][1])
s.glabel("B+1", 474, t2["ct"][1], 180)
SY = t2["sec_h"][1]
s.wire(t2["sec_h"][0], SY, 504, SY)
s.junction(504, SY)
s.wire(504, SY, 504, SY - 7)
s.glabel("SPKR", 504, SY - 7, 90)
s.wire(t2["sec_c"][0], t2["sec_c"][1], 504, t2["sec_c"][1])
s.gnd(504, t2["sec_c"][1])
# SEL1 (drawn on the 16 ohm end, as Page 5 draws it) -> JO1 and JO2 in parallel.
# JO1's tip contact runs to JO2's sleeve contact (JO2S), so the output is shorted
# to ground only while both jacks are empty.
sel1l, sel1r = s.switch("SEL1", "16/8/4 Ω", 518, SY, lx=-5.0)
s.wire(504, SY, sel1l, SY)
jo1 = s.jack_sw("JO1", "1/4 in", 550, SY + 2.54)
jo2 = s.jack("JO2", "1/4 in", 550, SY + 34.54)
s.wire(sel1r, SY, jo1["tip"][0], SY)
s.junction(530, SY)
s.wire(530, SY, 530, jo2["tip"][1])
s.wire(530, jo2["tip"][1], jo2["tip"][0], jo2["tip"][1])
s.gnd(jo1["sleeve"][0], jo1["sleeve"][1])
s.gnd(jo2["sleeve"][0], jo2["sleeve"][1])
s.wire(jo1["norm"][0], jo1["norm"][1], 537, jo1["norm"][1])
s.wire(537, jo1["norm"][1], 537, SY + 18)
c2l, c2r = s.switch("JO2S", "JO2 contact", 546, SY + 18)
s.wire(537, SY + 18, c2l, SY + 18)
s.wire(c2r, SY + 18, 556, SY + 18)
s.gnd(556, SY + 18)
s.text("SEL1 picks the 16, 8 or 4 Ω tap of T2 (drawn on 16, as on the factory sheet); feedback stays on the 16 Ω end", 460, 150, 1.05)
s.text("JO2S is JO2's sleeve contact: closed with no plug in JO2, so the output is shorted while both jacks are empty", 460, 154, 1.05)

# ======================= POWER SUPPLY ======================================
s.caption("Power — TH7548/5, 4 × 1N5408 bridge, stacked filter cans, bias −38 V (printed)", 16, 214, 1.55)

PY = 240.0
# Mains input: DPST SW1A/SW1B, F1 3.15A/6.3A -> primary tap selector; LP1 neon across 250V & N
s.glabel("MAINS L", 18, PY - 5.08, 180)
l1, r1 = s.switch("SW1A", "DPST", 30, PY - 5.08)
s.wire(18, PY - 5.08, l1, PY - 5.08)
f1l, f1r = s.fuse("F1", "3.15A/6.3A", 44, PY - 5.08)
s.wire(r1, PY - 5.08, f1l, PY - 5.08)
sel2l, sel2r = s.switch("SEL2", "100-250V", 58, PY - 5.08, lx=-5.0)
s.wire(f1r, PY - 5.08, sel2l, PY - 5.08)
s.wire(sel2r, PY - 5.08, 68, PY - 5.08)

t1 = s.pt("T1", "TH7548/5", 84, PY, lx=-6.0, ly=-12.0)
s.glabel("MAINS N", 18, PY + 5.08, 180)
l1b, r1b = s.switch("SW1B", "DPST", 30, PY + 5.08)
s.wire(18, PY + 5.08, l1b, PY + 5.08)
s.wire(r1b, PY + 5.08, t1["pri2"][0], PY + 5.08)

# Neon pilot LP1 across 250 V tap and switched neutral
s.junction(68, PY + 5.08)
s.lamp("LP1", "neon", 68, PY, lx=-9.0, ly=-1.0)
s.junction(68, PY - 5.08)
s.wire(68, PY - 5.08, t1["pri1"][0], PY - 5.08)
s.wire(68, PY - 5.08, 68, PY - 9)
s.glabel("TAP 250V", 68, PY - 9, 90)
s.text("SEL2 picks the 100, 117.5, 225 or 250 V tap of T1 (drawn on 250 V). Fuse: 3.15 A at 225–250 V, 6.3 A at 100–117.5 V. The neon stays on the 250 V tap", 18, PY + 14, 1.05)

# HT secondary (un-tapped; T1.4 waived in sch_open_pins.yaml) -> 4x 1N5408 bridge
ht_a = t1["ht_a"]
ht_b = t1["ht_b"]
BX_L, BX_R = 114.0, 136.0
BY_TOP = PY - 12.0
BY_MID = PY
BY_BOT = PY + 12.0

# Bridge columns: rot=90 puts A at bottom, K at top
s.sym("DIODE_SS", "D1", "1N5408", BX_L, BY_TOP + 6.0, rot=90, lx=-11.5, ly=-0.8)
s.sym("DIODE_SS", "D3", "1N5408", BX_L, BY_MID + 6.0, rot=90, lx=-11.5, ly=-0.8)
s.wire(BX_L, BY_TOP, BX_L, BY_TOP + 0.92)
s.wire(BX_L, BY_TOP + 11.08, BX_L, BY_MID + 0.92)
s.wire(BX_L, BY_MID + 11.08, BX_L, BY_BOT)
s.junction(BX_L, BY_MID)

s.sym("DIODE_SS", "D2", "1N5408", BX_R, BY_TOP + 6.0, rot=90, lx=2.6, ly=-0.8)
s.sym("DIODE_SS", "D4", "1N5408", BX_R, BY_MID + 6.0, rot=90, lx=2.6, ly=-0.8)
s.wire(BX_R, BY_TOP, BX_R, BY_TOP + 0.92)
s.wire(BX_R, BY_TOP + 11.08, BX_R, BY_MID + 0.92)
s.wire(BX_R, BY_MID + 11.08, BX_R, BY_BOT)
s.junction(BX_R, BY_MID)

# Connect T1 HT secondary ends to bridge AC nodes (ht_a -> BX_L mid, ht_b -> BX_R mid)
s.wire(ht_a[0], ht_a[1], 99, ht_a[1])
s.wire(99, ht_a[1], 99, BY_MID)
s.wire(99, BY_MID, BX_L, BY_MID)
s.wire(ht_b[0], ht_b[1], 103, ht_b[1])
s.wire(103, ht_b[1], 103, BY_BOT + 14.0)
s.wire(103, BY_BOT + 14.0, 148, BY_BOT + 14.0)
s.wire(148, BY_BOT + 14.0, 148, BY_MID)
s.wire(148, BY_MID, BX_R, BY_MID)

# Bridge positive rail (top) and negative return through F2 3.15A HT fuse to ground
s.wire(BX_L, BY_TOP, BX_R, BY_TOP)
s.wire(BX_L, BY_BOT, BX_R, BY_BOT)
s.junction(125, BY_BOT)
s.wire(125, BY_BOT, 125, BY_BOT + 6.0)
f2l, f2r = s.fuse("F2", "3.15A", 134, BY_BOT + 6.0)
s.wire(125, BY_BOT + 6.0, f2l, BY_BOT + 6.0)
s.wire(f2r, BY_BOT + 6.0, 143, BY_BOT + 6.0)
s.gnd(143, BY_BOT + 6.0)

# Reservoir series pair (pre-standby): C17/C18 (220u 350V) || RB3/RB4 (220k)
RY = BY_TOP
s.wire(BX_R, RY, 196, RY)
for x, lib, upper, lower, val in [
    (164, "C", "C17", "C18", "220u 350V"),
    (182, "R", "RB3", "RB4", "220k"),
]:
    s.sym(lib, upper, val, x, RY + 4.81, lx=2.4)
    s.wire(x, RY, x, RY + 1.0)
    s.sym(lib, lower, val, x, RY + 14.43, lx=2.4)
    s.wire(x, RY + 8.62, x, RY + 10.62)
    s.junction(x, RY)
    s.junction(x, RY + 9.62)
s.wire(164, RY + 9.62, 182, RY + 9.62)
s.wire(164, RY + 18.24, 182, RY + 18.24)
s.gnd(173, RY + 18.24)
s.junction(173, RY + 18.24)

# Standby switch SW2 -> B+1 (HT1)
sw2l, sw2r = s.switch("SW2", "SPST", 204, RY)
s.wire(196, RY, sw2l, RY)
s.wire(sw2r, RY, 220, RY)
s.junction(220, RY)
s.wire(220, RY, 220, RY - 6)
s.glabel("B+1", 220, RY - 6, 90)

# RD1 100 5W -> B+2 (HT2) -> RSCR 470 10W -> B+SCR
d1l, d1r = s.series_h("R", "RD1", "100 5W", 232, RY)
s.wire(220, RY, d1l, RY)
s.wire(d1r, RY, 246, RY)
s.junction(246, RY)
s.wire(246, RY, 246, RY - 6)
s.glabel("B+2", 246, RY - 6, 90)

# Shared 470R 10W screen dropper branching UP off B+2 so it never crosses the MID stack wire!
s.wire(246, RY, 260, RY)
s.junction(260, RY)
s.wire(260, RY, 260, RY - 4)
s.sym("R", "RSCR", "470 10W", 260, RY - 7.81, lx=2.6)
s.wire(260, RY - 11.62, 260, RY - 16)
s.glabel("B+SCR", 260, RY - 16, 90)

# Stacked HT2/HT3 dual 50u 450V (C19A, C19B) on C20 220u 350V + RB5/RB6 220k
MID = RY + 11.0
s.wire(260, RY, 290, RY)
s.junction(270, RY)
s.sym("C", "C19A", "50u 450V", 270, RY + 4.81, lx=-12.2)
s.wire(270, RY, 270, RY + 1.0)
s.wire(270, RY + 8.62, 270, MID)

s.junction(284, RY)
s.sym("R", "RB5", "220k", 284, RY + 4.81, lx=2.4)
s.wire(284, RY, 284, RY + 1.0)
s.wire(284, RY + 8.62, 284, MID)

s.wire(270, MID, 316, MID)
s.junction(284, MID)
s.sym("R", "RB6", "220k", 284, MID + 4.81, lx=-10.2)
s.wire(284, MID, 284, MID + 1.0)
s.gnd(284, MID + 8.62)

s.junction(300, MID)
s.sym("C", "C20", "220u 350V", 300, MID + 4.81, lx=2.4)
s.wire(300, MID, 300, MID + 1.0)
s.gnd(300, MID + 8.62)

# RD2 1k 1W -> B+3 (HT3) + C19B 50u 450V to MID
d2l, d2r = s.series_h("R", "RD2", "1k 1W", 300, RY)
s.wire(290, RY, d2l, RY)
s.wire(d2r, RY, 316, RY)
s.junction(316, RY)
s.wire(316, RY, 316, RY - 6)
s.glabel("B+3", 316, RY - 6, 90)
s.sym("C", "C19B", "50u 450V", 316, RY + 4.81, lx=2.4)
s.wire(316, RY, 316, RY + 1.0)
s.wire(316, RY + 8.62, 316, MID)

# Preamp droppers (Page 4): RD3 10k -> B+4 (C21 32u) -> RD4 10k -> B+5 (C22 16u)
d3l, d3r = s.series_h("R", "RD3", "10k", 336, RY)
s.wire(316, RY, d3l, RY)
s.wire(d3r, RY, 352, RY)
s.junction(352, RY)
s.wire(352, RY, 352, RY - 6)
s.glabel("B+4", 352, RY - 6, 90)
s.sym("C", "C21", "32u", 352, RY + 4.81, lx=2.4)
s.wire(352, RY, 352, RY + 1.0)
s.gnd(352, RY + 8.62)

d4l, d4r = s.series_h("R", "RD4", "10k", 374, RY)
s.wire(352, RY, d4l, RY)
s.wire(d4r, RY, 390, RY)
s.junction(390, RY)
s.wire(390, RY, 390, RY - 6)
s.glabel("B+5", 390, RY - 6, 90)
s.sym("C", "C22", "16u", 390, RY + 4.81, lx=2.4)
s.wire(390, RY, 390, RY + 1.0)
s.gnd(390, RY + 8.62)

# ======================= NEGATIVE-BIAS SUPPLY ==============================
# Dedicated bias winding on TH7548/5 -> RB1 1k 1W -> D5 1N5408 (rot=180: K left, A right)
# -> C23 100u 63V (+ to ground) || RB2 47k -> -BIAS (-38 V printed)
BY = 274.0
s.glabel("BIAS_AC", 174, BY, 180)
b1l, b1r = s.series_h("R", "RB1", "1k 1W", 188, BY)
s.wire(174, BY, b1l, BY)
s.sym("DIODE_SS", "D5", "1N5408", 204, BY, rot=180, lx=-2.6, ly=-5.0, label_rot=0)
s.wire(b1r, BY, 198.92, BY)
s.wire(209.08, BY, 240, BY)
s.junction(218, BY)
s.sym("C", "C23", "100u 63V", 218, BY + 4.81, lx=-12.2)
s.wire(218, BY, 218, BY + 1.0)
s.gnd(218, BY + 8.62)
s.junction(230, BY)
s.sym("R", "RB2", "47k", 230, BY + 4.81, lx=2.4)
s.wire(230, BY, 230, BY + 1.0)
s.gnd(230, BY + 8.62)
s.glabel("-BIAS", 240, BY, 0)
s.text("Separate bias winding on TH7548/5 (other end grounded); BIAS −38 V printed", 174, BY + 14, 1.05)

s.write(OUT, [
    "Hiwatt DR103 Two-Input (S/No. AB0309) — two channels, shared-cathode ECC83, common-plate mixer, plate-driven Hiwatt tone stack, linear master volume, driver + DC-ref CF, LTP PI and four EL34s.",
    "Redrawn from the 1994–1995 factory schematics (Issues 1/3/4). Board layout not drawn.",
])
print(f"wrote {OUT}")
