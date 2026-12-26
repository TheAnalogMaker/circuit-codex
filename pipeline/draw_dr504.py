#!/usr/bin/env python3
"""Generate amps/dr504/schematic.kicad_sch from the stage-template library.

The Hiwatt DR504 "Custom 50" — redrawn from the circuit facts on the three
hand-drawn Hiwatt pages (Hiwatt_50w_dr504.pdf, archived at EL34World; the
last two are signed "HIWATT JULY 79"):
  - "HIWATT / PREAMP AND DRIVE" ("PAGE. 2", DR504 / DR405 / DR103 / DR201)
  - "OUTPUT STAGE" (DR504 / SA112 / SA115 / SA212)
  - "POWER SUPPLY" (DR504 / SA212 / SA112 / SA115)

Nothing is traced: this is a clean redraw from the values those sheets letter.
Schematic lettering follows the amp's declared UK idiom (RKM / nanofarad).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "dr504" / "schematic.kicad_sch"
s = Sch()

# ============================== NOTES ======================================
s.note(
    "Drawn from three hand-drawn Hiwatt pages; the output-stage and power-supply pages are signed "
    "HIWATT JULY 79, the preamp page shows no date. British drafting shorthand (2k2, 1k5, 47n). "
    "Rails: B+1 (+460 V printed), B+2 (screens), B+3 (PI), B+4 (V2), B+5 (rail A: V1, V3). "
    "Bias: −36 V printed, non-adjustable."
)
s.note(
    "ASSUMED: RNFB 10k, from the DR103 S/N 903 drawing. Only a '1' and part of a round digit survive "
    "at the page edge. The drive-line subscripts are cut off too: 91k = D1 and 82k = D2 follow their "
    "position on the page, so the feedback phase is not proven."
)
s.note(
    "The pages print no valve pin numbers: the pin assignment, and which triode half does which job, is ours. "
    "V4 is ECC83 as boxed on the sheet; the DR103 documents give ECC81 (see the notes)."
)
s.note(
    "C21 and C22 share one label (16-32u 450V: a range, or a 16 + 32 pair). A '47K?' query stands beside "
    "the Master Volume label. One open terminal per channel is drawn; the input jacks are ours. "
    "Preamp wattages are unprinted except the two 10k 1W droppers. C23's positive lead goes to ground."
)
s.note(
    "Not drawn here: the voltage selector (fused L goes to one of the 245 / 225 / 117 / 105 V taps), the 8 / 16 Ω "
    "selector and output jacks, heaters, and the extras marked for the SA212 combo only."
)

# ====================== V1 INPUT VALVE — TWO CHANNELS ======================
s.caption("V1 — Brilliant & Normal channels (shared 1k5 / 100u 6.3V cathode)", 16, 26, 1.55)

v1a = s.triode("V1A", "ECC83", 60, 56)
v1b = s.triode("V1B", "ECC83", 60, 108)

# Brilliant channel (top): J1 -> 1M leak -> V1A grid; 1000p -> 470k log vol
j1 = s.jack("J1", "1/4 in", 20, 56 + 2.54, mirror=True)
s.wire(j1["tip"][0], 56, 46, 56)
s.wire(j1["sleeve"][0], 61.08, 30, 61.08)
s.wire(30, 61.08, 30, 65)
s.gnd(30, 65)
s.junction(46, 56)
s.sym("R", "RG1", "1M", 46, 59.81, lx=-9.0)
s.gnd(46, 63.62)
s.wire(46, 56, v1a["g"][0], 56)
s.plate_load("RL1", "220k", v1a["p"], "B+5")
ty1 = v1a["p"][1] - 3.48
s.wire(60, ty1, 74, ty1)
s.junction(60, ty1)
cl, cr = s.series_h("C", "C2", "1000p", 80, ty1)
s.wire(74, ty1, cl, ty1)
s.wire(cr, ty1, 94, ty1)
s.sym("POT", "VR1", "470k log", 94, ty1 + 3.81, lx=4.2, ly=-4.2)
s.wire(94, ty1 + 7.62, 94, ty1 + 10)
s.gnd(94, ty1 + 10)

# Normal channel (bottom): J2 -> 1M leak -> V1B grid; 22n -> 470k log vol
j2 = s.jack("J2", "1/4 in", 20, 108 + 2.54, mirror=True)
s.wire(j2["tip"][0], 108, 46, 108)
s.wire(j2["sleeve"][0], 113.08, 30, 113.08)
s.wire(30, 113.08, 30, 117)
s.gnd(30, 117)
s.junction(46, 108)
s.sym("R", "RG2", "1M", 46, 111.81, lx=-9.0)
s.gnd(46, 115.62)
s.wire(46, 108, v1b["g"][0], 108)
s.plate_load("RL2", "220k", v1b["p"], "B+5")
ty2 = v1b["p"][1] - 3.48
s.wire(60, ty2, 74, ty2)
s.junction(60, ty2)
cl2, cr2 = s.series_h("C", "C3", "22n", 80, ty2)
s.wire(74, ty2, cl2, ty2)
s.wire(cr2, ty2, 94, ty2)
s.sym("POT", "VR2", "470k log", 94, ty2 + 3.81, lx=4.2, ly=-4.2)
s.wire(94, ty2 + 7.62, 94, ty2 + 10)
s.gnd(94, ty2 + 10)

# Shared V1 cathode (linked by sheet's "C1" arrow) -> 1k5 || 100u 6.3V
s.wire(60, v1a["k"][1], 60, 68)
s.wire(60, 68, 67, 68)
s.wire(67, 68, 67, 120)
s.wire(60, v1b["k"][1], 60, 120)
s.wire(60, 120, 67, 120)
s.junction(67, 120)
s.shunt_rc("RK1", "1k5", "C1", "100u 6.3V", 67, 120, dx=10.16)

# ================== V2 COMMON-PLATE DUAL-TRIODE MIXER ======================
s.caption("V2 — common-plate mixer (no tone-stack CF)", 112, 26, 1.55)

V2_Y = 76.0
v2a = s.triode("V2A", "ECC83", 122, V2_Y)
v2b = s.triode("V2B", "ECC83", 142, V2_Y)

# Brilliant wiper -> V2A grid; Normal wiper -> V2B grid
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
s.wire(122, VP2, 160, VP2)
s.junction(122, VP2)
s.junction(142, VP2)
s.sym("R", "RL3", "100k", 122, VP2 - 3.81, lx=-10.0)
s.wire(122, VP2 - 7.62, 122, VP2 - 11.0)
s.glabel("B+4", 122, VP2 - 11.0, 90)

# V2A cathode: 1k || 47n 160V; V2B cathode: 1k unbypassed
s.wire(122, v2a["k"][1], 122, 90)
s.shunt_rc("RK2A", "1k", "C4", "47n 160V", 122, 90, dx=-10.16)
s.wire(142, v2b["k"][1], 142, 90)
s.sym("R", "RK2B", "1k", 142, 93.81, lx=2.6)
s.gnd(142, 97.62)

# ================= HIWATT PASSIVE PLATE-DRIVEN TONE STACK ==================
s.caption("Passive tone stack & master volume", 156, 26, 1.55)

# Input node = common V2 plate line at y = VP2 (65.38)
TS_IN = 160.0
# Slope branch: RSL 100k -> node S (y=108) -> C5 47n to MB junction (186, 108)
#                                        -> C6 47n to ground
s.junction(TS_IN, VP2)
s.wire(TS_IN, VP2, TS_IN, 80.19)
s.sym("R", "RSL", "100k", TS_IN, 84.0, lx=-10.2)
s.wire(TS_IN, 87.81, TS_IN, 108)
s.junction(TS_IN, 108)
c5l, c5r = s.series_h("C", "C5", "47n", 173, 108)
s.wire(TS_IN, 108, c5l, 108)
s.wire(c5r, 108, 186, 108)
s.wire(TS_IN, 108, TS_IN, 114.19)
s.sym("C", "C6", "47n", TS_IN, 118.0, lx=-8.2)
s.wire(TS_IN, 121.81, TS_IN, 126)
s.wire(TS_IN, 126, 186, 126)

# Treble branch: C7 1000p -> TX (174, VP2) -> C8 220p -> VR3 top (186, VP2)
#                                         -> RTB 220k -> VR3 bot (174, 78)
c7l, c7r = s.series_h("C", "C7", "1000p", 167, VP2)
s.wire(TS_IN, VP2, c7l, VP2)
s.wire(c7r, VP2, 174, VP2)
s.junction(174, VP2)
c8l, c8r = s.series_h("C", "C8", "220p", 180, VP2)
s.wire(174, VP2, c8l, VP2)
s.wire(c8r, VP2, 186, VP2)
s.wire(174, VP2, 174, 68.19)
s.sym("R", "RTB", "220k", 174, 72.0, lx=-10.2)
s.wire(174, 75.81, 174, 78)
s.wire(174, 78, 186, 78)
s.junction(174, 78)
s.junction(186, 78)
s.sym("POT", "VR3", "220k lin treb", 186, 69.19, lx=3.8, ly=-8.0)
s.wire(186, VP2, 186, 65.38)
s.wire(186, 73.0, 186, 78)

# RTM 22k (174, 78 -> 174, 90) -> Middle pot VR4 (186, 94) || C9 1000p (198, 94)
s.wire(174, 78, 174, 80.19)
s.sym("R", "RTM", "22k", 174, 84.0, lx=-9.0)
s.wire(174, 87.81, 174, 90)
s.wire(174, 90, 198, 90)
s.junction(186, 90)
s.sym("POT", "VR4", "100k lin mid", 186, 93.81, lx=-15.0, ly=-0.5)
# Middle wiper strapped to top lug
s.wire(191.08, 93.81, 193, 93.81)
s.wire(193, 93.81, 193, 90)
s.junction(193, 90)
# C9 1000p shunts VR4
s.wire(198, 90, 198, 90.0)
s.sym("C", "C9", "1000p", 198, 93.81, lx=2.6, ly=0.0)
s.wire(198, 97.62, 198, 108)
s.wire(186, 97.62, 186, 108)
s.wire(186, 108, 198, 108)
s.junction(186, 108)

# Bass pot VR5 470k log (186, 118) — wiper strapped to top lug (186, 108)
s.wire(186, 108, 186, 114.19)
s.sym("POT", "VR5", "470k log bass", 186, 118.0, lx=-16.0, ly=3.5)
s.wire(191.08, 118.0, 198, 118.0)
s.wire(198, 118.0, 198, 108)
s.junction(198, 108)
s.wire(186, 121.81, 186, 126)
s.gnd(186, 126)
s.junction(186, 126)

# Treble wiper -> RMV1 22k -> Master Volume VR6 220k log
s.wire(191.08, 69.19, 206, 69.19)
s.wire(206, 69.19, 206, 72.19)
s.sym("R", "RMV1", "22k", 206, 76.0, lx=2.8)
s.wire(206, 79.81, 206, 86.19)
s.sym("POT", "VR6", "220k log MV", 206, 90.0, lx=2.8, ly=-7.2)
s.wire(206, 93.81, 206, 98)
s.gnd(206, 98)

# ================== V3 DRIVER + DC-REFERENCE CATHODE FOLLOWER ==============
s.caption("V3 — driver & DC-ref CF", 220, 26, 1.55)

V3_Y = 90.0
v3a = s.triode("V3A", "ECC83", 228, V3_Y)
v3b = s.triode("V3B", "ECC83 CF", 248, V3_Y)

# Master volume wiper -> V3A grid
s.wire(211.08, 90.0, v3a["g"][0], V3_Y)
s.plate_load("RL4", "100k", v3a["p"], "B+5")
s.wire(228, v3a["k"][1], 228, 104)
s.sym("R", "RK3", "1k5", 228, 107.81, lx=-9.0)
s.gnd(228, 111.62)

# V3B: plate to B+5; grid biased by R18 1M (to B+5) / R1 220k (to GND)
s.wire(248, v3b["p"][1], 248, 65)
s.junction(248, 65)
s.wire(248, 65, 248, 61)
s.glabel("B+5", 248, 61, 90)
s.wire(248, 65, 238, 65)
s.wire(238, 65, 238, 67.19)
s.sym("R", "R18", "1M", 238, 71.0, lx=-8.2)
s.wire(238, 74.81, 238, V3_Y)
s.junction(238, V3_Y)
s.wire(238, V3_Y, v3b["g"][0], V3_Y)
s.wire(238, V3_Y, 238, 104)
s.sym("R", "R1", "220k", 238, 107.81, lx=-10.0)
s.gnd(238, 111.62)
s.text("R1: 180k on DR405", 216, 118, 1.05)

# V3B cathode -> RKCF 220k to GND, and right to RS4 and RGB (V4 grid leaks)
CF_Y = 104.0
s.wire(248, v3b["k"][1], 248, CF_Y)
s.junction(248, CF_Y)
s.sym("R", "RKCF", "220k", 248, CF_Y + 3.81, lx=2.6)
s.gnd(248, CF_Y + 7.62)

# V3A plate tee -> C10 47n -> V4A grid; RS4 100k from that grid to V3B cathode
# (and C12 1000p to presence)
P3A_TEE = v3a["p"][1] - 3.48
s.junction(228, P3A_TEE)
s.wire(228, P3A_TEE, 268, P3A_TEE)
s.junction(268, P3A_TEE)
c10l, c10r = s.series_h("C", "C10", "47n", 275, P3A_TEE)
s.wire(268, P3A_TEE, c10l, P3A_TEE)
s.wire(c10r, P3A_TEE, 282, P3A_TEE)
s.wire(282, P3A_TEE, 282, 82.0)
s.junction(282, 82.0)
s.wire(282, 82.0, 282, 86.19)
s.sym("R", "RS4", "100k", 282, 90.0, lx=-10.2)
s.wire(282, 93.81, 282, CF_Y)
s.junction(282, CF_Y)

# ================= V4 LONG-TAILED-PAIR PHASE INVERTER ======================
s.caption("V4 — LTP phase inverter", 280, 26, 1.55)

V4A_Y, V4B_Y = 82.0, 128.0
v4a = s.triode("V4A", "ECC83", 296, V4A_Y)
v4b = s.triode("V4B", "ECC83", 296, V4B_Y)

# C10 / RS4 junction -> V4A grid; V3B cathode line -> RS4 foot and RGB
s.wire(282, V4A_Y, v4a["g"][0], V4A_Y)
s.wire(248, CF_Y, 282, CF_Y)

# RGB 1M between V3B cathode and V4B grid
s.wire(282, CF_Y, 282, 110.19)
s.sym("R", "RGB", "1M", 282, 114.0, lx=-8.2)
s.wire(282, 117.81, 282, V4B_Y)
s.junction(282, V4B_Y)
s.wire(282, V4B_Y, v4b["g"][0], V4B_Y)

# Unequal plate loads 82k / 91k off B+3. The page runs the 91k plate to the
# upper output line and the 82k plate to the lower; subscripts are cut off.
s.plate_load("RLA", "82k", v4a["p"], "B+3")
s.plate_load("RLB", "91k", v4b["p"], "B+3")
PA_Y = v4a["p"][1] - 3.48
PB_Y = v4b["p"][1] - 3.48
s.junction(296, PA_Y)
s.wire(296, PA_Y, 316, PA_Y)
s.glabel("LINE D2", 316, PA_Y, 0)
s.junction(296, PB_Y)
s.wire(296, PB_Y, 316, PB_Y)
s.glabel("LINE D1", 316, PB_Y, 0)

# Tail: cathodes -> RTAIL 22k -> JPI (y=154) -> RT2 2k2 -> GND
JY = 154.0
s.wire(296, v4a["k"][1], 304, v4a["k"][1])
s.wire(304, v4a["k"][1], 304, 139)
s.wire(296, v4b["k"][1], 296, 139)
s.wire(296, 139, 304, 139)
s.junction(304, 139)
s.wire(304, 139, 304, 141.19)
s.sym("R", "RTAIL", "22k", 304, 145.0, lx=2.8)
s.wire(304, 148.81, 304, JY)
s.junction(304, JY)
s.sym("R", "RT2", "2k2", 304, JY + 3.81, lx=2.8)
s.gnd(304, JY + 7.62)

# C11 100n (160V clipped on scan) from V4B grid -> JPI
s.wire(282, V4B_Y, 282, 140.19)
s.sym("C", "C11", "100n 160V", 282, 144.0, lx=-14.2)
s.wire(282, 147.81, 282, JY)
s.junction(282, JY)
s.wire(282, JY, 304, JY)

# ---- Presence & negative feedback ----
s.wire(268, P3A_TEE, 268, 160)
s.wire(268, 160, 260, 160)
s.wire(260, 160, 260, 166.19)
s.sym("C", "C12", "1000p", 260, 170.0, lx=-10.8)
s.wire(260, 173.81, 260, 178)
s.wire(260, 178, 266.19, 178)
# Clockwise (pin 1) is the 100n end. The page prints no direction; shunting the feedback
# through 100n is what adds highs, the 1000p end takes them off V3A's plate.
s.sym("POT", "VR7", "100k lin pres", 270, 178, rot=270, lx=-8.0, ly=-8.5)
s.wire(270, 183.08, 270, 185.19)
s.sym("R", "RPG", "470", 270, 189.0, lx=2.6)
s.gnd(270, 192.81)
c13l, c13r = s.series_h("C", "C13", "100n", 280, 178)
s.wire(273.81, 178, c13l, 178)
s.wire(c13r, 178, 288, 178)
s.wire(288, 178, 288, JY)
s.junction(288, JY)

# Shunt leg at JPI: RPD 470 -> C14 10n -> GND
s.junction(296, JY)
s.wire(296, JY, 296, 159.19)
s.sym("R", "RPD", "470", 296, 163.0, lx=-9.0)
s.wire(296, 166.81, 296, 170.19)
s.sym("C", "C14", "10n", 296, 174.0, lx=-8.2)
s.gnd(296, 177.81)

# RNFB 10k (assumed; the printed value is cut off) -> SPKR (16 ohm tap)
nl, nr = s.series_h("R", "RNFB", "10k", 316, JY)
s.wire(304, JY, nl, JY)
s.wire(nr, JY, 326, JY)
s.glabel("SPKR", 326, JY, 0)

# ==================== V5, V6 EL34 OUTPUT STAGE =============================
s.caption("Output — 2 × EL34, Partridge TG 6556 / TH 7551", 336, 26, 1.55)

for g1_y, dlab, cref, glref, stref, scref, vref in [
    (60.0, "LINE D1", "C15", "RGL1", "RS5", "RSC5", "V5"),
    (112.0, "LINE D2", "C16", "RGL2", "RS6", "RSC6", "V6"),
]:
    s.glabel(dlab, 336, g1_y, 180)
    cl3, cr3 = s.series_h("C", cref, "47n", 344, g1_y)
    s.wire(336, g1_y, cl3, g1_y)
    s.wire(cr3, g1_y, 352, g1_y)
    s.junction(352, g1_y)
    s.sym("R", glref, "100k", 352, g1_y + 3.81, lx=-10.2)
    s.wire(352, g1_y + 7.62, 352, g1_y + 10.5)
    s.glabel("-BIAS", 352, g1_y + 10.5, 270)
    sl, sr = s.series_h("R", stref, "22k", 360, g1_y)
    s.wire(352, g1_y, sl, g1_y)
    p = s.pentode(vref, "EL34", 380, g1_y, lx=-14.0, ly=4.4)
    s.wire(sr, g1_y, p["g1"][0], g1_y)
    s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 1.9, p["g2"][1])
    sc1, sc2 = s.series_h("R", scref, "1k 5W", p["g2"][0] + 5.71, p["g2"][1])
    s.wire(sc2, p["g2"][1], p["g2"][0] + 11.5, p["g2"][1])
    s.glabel("B+2", p["g2"][0] + 11.5, p["g2"][1], 0)
    s.gnd(380, p["k"][1])
    if vref == "V5":
        p5 = p
    else:
        p6 = p

# Output transformer T2
t2 = s.ot_pp("T2", "TG 6556 / TH 7551", 422, 86, lx=-8.0, ly=-13.0)
s.wire(p5["p"][0], p5["p"][1], p5["p"][0], 46)
s.wire(p5["p"][0], 46, 404, 46)
s.wire(404, 46, 404, t2["pri_a"][1])
s.wire(404, t2["pri_a"][1], t2["pri_a"][0], t2["pri_a"][1])
s.wire(p6["p"][0], p6["p"][1], p6["p"][0], 96)
s.wire(p6["p"][0], 96, 404, 96)
s.wire(404, 96, 404, t2["pri_b"][1])
s.wire(404, t2["pri_b"][1], t2["pri_b"][0], t2["pri_b"][1])
s.wire(t2["ct"][0], t2["ct"][1], 408, t2["ct"][1])
s.glabel("B+1", 408, t2["ct"][1], 180)
s.wire(t2["sec_h"][0], t2["sec_h"][1], 438, t2["sec_h"][1])
s.glabel("SPKR", 438, t2["sec_h"][1], 0)
s.wire(t2["sec_c"][0], t2["sec_c"][1], 438, t2["sec_c"][1])
s.glabel("GND", 438, t2["sec_c"][1], 0)
s.text("8 / 16 Ω taps via selector; feedback from 16 Ω", 398, 108, 1.05)

# ======================= POWER SUPPLY ======================================
s.caption("Power — Partridge TH 7550, 2 × BYX94, HT1 +460 V, bias −36 V", 16, 206, 1.55)

PY = 230.0
# Mains input: both lines through the ganged switch SW1; fused L then goes to
# the voltage selector, which picks one primary tap. The library has no tapped
# primary, so the selector is lettered, not drawn; T1's upper lead is the 245 V end.
s.glabel("MAINS L", 18, PY - 5.08, 180)
l1, r1 = s.switch("SW1A", "DPST", 30, PY - 5.08)
s.wire(18, PY - 5.08, l1, PY - 5.08)
f1l, f1r = s.fuse("F1", "3A", 42, PY - 5.08)
s.wire(r1, PY - 5.08, f1l, PY - 5.08)
s.wire(f1r, PY - 5.08, 49, PY - 5.08)
s.glabel("TO SELECTOR", 49, PY - 5.08, 0)
t1 = s.pt("T1", "TH 7550", 78, PY, lx=-6.0, ly=-12.0)
s.glabel("MAINS N", 18, PY + 5.08, 180)
l1b, r1b = s.switch("SW1B", "DPST", 30, PY + 5.08)
s.wire(18, PY + 5.08, l1b, PY + 5.08)
s.wire(r1b, PY + 5.08, t1["pri2"][0], PY + 5.08)
# Neon pilot LP1 from the 245 V end to neutral
s.junction(63, PY + 5.08)
lp = s.lamp("LP1", "neon", 63, PY, lx=-9.0, ly=-1.0)
s.junction(63, PY - 5.08)
s.wire(63, PY - 5.08, t1["pri1"][0], PY - 5.08)
s.wire(63, PY - 5.08, 63, PY - 8)
s.glabel("TAP 245V", 63, PY - 8, 90)
s.text("Selector takes L to the 245, 225, 117 or 105 V tap (3 A slo-blo at 105–117 V)", 18, PY + 14, 1.05)

# Secondary: 350-0-350 V -> D1, D2 (BYX94) -> reservoir; CT -> F2 1A -> GND
ht_a = t1["ht_a"]
ht_b = t1["ht_b"]
ht_ct = t1["ht_ct"]
s.wire(ht_a[0], ht_a[1], 102, ht_a[1])
s.sym("DIODE_SS", "D1", "BYX94", 107.08, ht_a[1], rot=0, lx=-2.4, ly=-4.2)
s.wire(112.16, ht_a[1], 118, ht_a[1])
s.wire(118, ht_a[1], 118, PY)

s.wire(ht_b[0], ht_b[1], 102, ht_b[1])
s.sym("DIODE_SS", "D2", "BYX94", 107.08, ht_b[1], rot=0, lx=-2.4, ly=4.2)
s.wire(112.16, ht_b[1], 118, ht_b[1])
s.wire(118, ht_b[1], 118, PY)
s.junction(118, PY)

# F2 1A HT fuse on centre tap to ground
f2l, f2r = s.fuse("F2", "1A", 98, PY)
s.wire(ht_ct[0], ht_ct[1], f2l, PY)
s.wire(f2r, PY, 106, PY)
s.gnd(106, PY)

# Bias tap off lower 350 V AC leg: RB1 110k 1W -> D3 BYX94 (reversed) -> RB2 27k || C23 100u 63V -> -BIAS
BY = 266.0
s.junction(98, ht_b[1])
s.wire(98, ht_b[1], 98, BY)
b1l, b1r = s.series_h("R", "RB1", "110k 1W", 108, BY)
s.wire(98, BY, b1l, BY)
s.sym("DIODE_SS", "D3", "BYX94", 122, BY, rot=180, lx=-2.6, ly=-4.6, label_rot=0)
s.wire(b1r, BY, 116.92, BY)
s.wire(127.08, BY, 146, BY)
s.junction(132, BY)
s.sym("R", "RB2", "27k", 132, BY + 3.81, lx=-8.2)
s.gnd(132, BY + 7.62)
s.junction(140, BY)
s.sym("C", "C23", "100u 63V", 140, BY + 3.81, lx=2.6)
s.gnd(140, BY + 7.62)
s.glabel("-BIAS", 146, BY, 0)
s.text("BIAS −36 V (printed)", 148, BY + 4, 1.05)

# Reservoir series pair: C17/C18 (220u 350V) || RB3/RB4 (220k) -> SW2 standby -> B+1
s.wire(118, PY, 152, PY)
for x, lib, upper, lower, val in [
    (128, "C", "C17", "C18", "220u 350V"),
    (142, "R", "RB3", "RB4", "220k"),
]:
    s.sym(lib, upper, val, x, PY + 3.81, lx=2.4)
    s.sym(lib, lower, val, x, PY + 11.43, lx=2.4)
    s.junction(x, PY)
    s.junction(x, PY + 7.62)
s.wire(128, PY + 7.62, 142, PY + 7.62)
s.wire(128, PY + 15.24, 142, PY + 15.24)
s.gnd(135, PY + 15.24)
s.junction(135, PY + 15.24)

sw2l, sw2r = s.switch("SW2", "SPST", 160, PY)
s.wire(152, PY, sw2l, PY)
s.wire(sw2r, PY, 174, PY)
s.junction(174, PY)
s.wire(174, PY, 174, PY - 5)
s.glabel("B+1", 174, PY - 5, 90)
s.text("+460 V (printed)", 168, PY - 10, 1.05)

# Dropper chain: RD1 100 5W -> B+2; RD2 1k 1W -> B+3; RD3 10k 1W -> B+4; RD4 10k 1W -> B+5
d1l, d1r = s.series_h("R", "RD1", "100 5W", 184, PY)
s.wire(174, PY, d1l, PY)
s.wire(d1r, PY, 198, PY)
s.junction(198, PY)
s.wire(198, PY, 198, PY - 5)
s.glabel("B+2", 198, PY - 5, 90)

# Stacked HT2/HT3 dual 50+50u 450V can (C19A, C19B) on C20 220u 350V + RB5/RB6 220k
MID = PY + 9.0
s.wire(198, PY, 224, PY)
s.junction(204, PY)
s.sym("C", "C19A", "50u 450V", 204, PY + 3.81, lx=-11.6)
s.wire(204, PY + 7.62, 204, MID)
s.junction(216, PY)
s.sym("R", "RB5", "220k", 216, PY + 3.81, lx=2.2)
s.wire(216, PY + 7.62, 216, MID)
s.wire(204, MID, 244, MID)
s.junction(216, MID)
s.sym("R", "RB6", "220k", 216, MID + 3.81, lx=2.2)
s.gnd(216, MID + 7.62)
s.junction(230, MID)
s.sym("C", "C20", "220u 350V", 230, MID + 3.81, lx=2.2)
s.gnd(230, MID + 7.62)

d2l, d2r = s.series_h("R", "RD2", "1k 1W", 230, PY)
s.wire(224, PY, d2l, PY)
s.wire(d2r, PY, 244, PY)
s.junction(244, PY)
s.wire(244, PY, 244, PY - 5)
s.glabel("B+3", 244, PY - 5, 90)
s.sym("C", "C19B", "50u 450V", 244, PY + 3.81, lx=2.2)
s.wire(244, PY + 7.62, 244, MID)

d3l, d3r = s.series_h("R", "RD3", "10k 1W", 262, PY)
s.wire(244, PY, d3l, PY)
s.wire(d3r, PY, 276, PY)
s.junction(276, PY)
s.wire(276, PY, 276, PY - 5)
s.glabel("B+4", 276, PY - 5, 90)
s.sym("C", "C21", "16-32u 450V", 276, PY + 3.81, lx=2.4)
s.gnd(276, PY + 7.62)

d4l, d4r = s.series_h("R", "RD4", "10k 1W", 296, PY)
s.wire(276, PY, d4l, PY)
s.wire(d4r, PY, 310, PY)
s.junction(310, PY)
s.wire(310, PY, 310, PY - 5)
s.glabel("B+5", 310, PY - 5, 90)
s.sym("C", "C22", "16-32u 450V", 310, PY + 3.81, lx=2.4)
s.gnd(310, PY + 7.62)

s.write(OUT, [
    "Hiwatt DR504 Custom 50-style — two inputs, shared-cathode ECC83, common-plate mixer, passive plate-driven tone stack, master volume, driver + DC-ref CF, LTP PI and two EL34s.",
    "DR504 head only. Board layout not drawn.",
])
print(f"wrote {OUT}")
