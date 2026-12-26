#!/usr/bin/env python3
"""Generate amps/r12r/schematic.kicad_sch from the stage-template library.

Values per page 2 ONLY of the Ampeg PDF headed "MODEL NO. R-12-R  MAY 1961"
(tube location: 6SL7 6SN7 6SN7 6SL7 6V6 6V6 5Y3) — see amps/r12r/meta.yaml.
Page 1 of the PDF (the later R-12-RM) is NOT used here.

Redrawn from circuit facts — never a trace of a factory drawing.

RAILS: A = 350 V (5Y3GT reservoir / OT centre tap); B = 335 V (6V6GT screens,
tremolo oscillator); C = 280 V (V1A, V4); D = 250 V (V3A reverb driver);
E = 220 V (V2B mixer); F = 160 V (V2A, V3B).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "r12r" / "schematic.kicad_sch"
s = Sch()

# ==================== ROW 1: INPUT, V1A, VOL/TONE, V2A, V2B ==========
Y = 86
s.caption(
    "Signal path — three inputs, V1A (6SL7GT), Volume/Tone blend, "
    "V2 (6SN7GT) reverb send and cathode-coupled mixer.",
    8, 22, 1.5,
)

# Three tip-and-sleeve input jacks into V1A grid (pin 4 = unit 1)
jy = [Y - 18, Y, Y + 18]
for idx, (yy, jr, rr) in enumerate(zip(jy, ["J1", "J2", "J3"], ["R1", "R2", "R3"])):
    j = s.jack(jr, "1/4 in", 10, yy + 2.54, mirror=True,
               lx=1.4, ly=-6.4 if idx == 0 else 5.0)
    s.wire(j["sleeve"][0], j["sleeve"][1], 20, j["sleeve"][1])
    s.gnd(20, j["sleeve"][1], 0)
    l, r = s.series_h("R", rr, "47k", 34, yy)
    s.wire(j["tip"][0], j["tip"][1], j["tip"][0], yy)
    s.wire(j["tip"][0], yy, l, yy)
    if idx == 2:
        # J3 carries 470 kOhm from its tip to ground, jack side of R3
        s.junction(24, yy)
        s.wire(24, yy, 24, yy + 7)
        s.sym("R", "R4", "470k", 24, yy + 10.81, lx=2.4, ly=-0.8)
        s.gnd(24, yy + 14.62)
    s.wire(r, yy, 48, yy)
    if idx == 1:
        s.junction(48, yy)
s.wire(48, jy[0], 48, jy[2])
s.junction(48, Y)
s.wire(48, jy[2], 48, jy[2] + 4)
s.sym("R", "R5", "5.6M", 48, jy[2] + 7.81, lx=2.4, ly=-0.8)
s.gnd(48, jy[2] + 11.62)

# V1A (6SL7GT unit 1: pins 4/5/6)
v1a = s.triode("V1A", "6SL7GT", 68, Y, unit=1)
s.wire(48, Y, v1a["g"][0], Y)
p1a = Y - 16
s.wire(68, v1a["p"][1], 68, p1a)
s.junction(68, p1a)
s.sym("R", "R6", "120k", 68, p1a - 3.81, lx=2.4, ly=-0.8)
s.wire(68, p1a - 7.62, 68, p1a - 12)
s.glabel("C", 68, p1a - 12, 90)
k1a = Y + 14
s.wire(68, v1a["k"][1], 68, k1a)
s.junction(68, k1a)
s.sym("R", "R7", "2.2k", 68, k1a + 3.81, lx=-9.0, ly=-0.6)
s.gnd(68, k1a + 7.62)
s.wire(68, k1a, 80, k1a)
s.sym("C", "C1", "100u", 80, k1a + 3.81, lx=2.4, ly=-0.8)
s.gnd(80, k1a + 7.62)

# C2 -> Volume (VR1 1M) & single-knob Tone blend (VR2 500k, C3 .002u, C4 .01u)
# VR1 top = hot node; VR1 wiper -> C3 -> VR2 top; VR2 wiper -> VR1 top;
# VR2 bottom -> C4 -> gnd; output taken from VR1 wiper / C3 node to V2A grid.
l, r = s.series_h("C", "C2", ".02u", 88, p1a)
s.wire(68, p1a, l, p1a)
s.wire(r, p1a, 108, p1a)
s.junction(108, p1a)
s.sym("POT", "VR1", "1M", 108, p1a + 3.81, lx=-8.6, ly=-2.4)
s.gnd(108, p1a + 7.62)

# Tone pot VR2 (mirror="y": wiper faces left at x=132.92)
vr2_y = p1a + 22
s.wire(108, p1a, 122, p1a)
s.wire(122, p1a, 122, vr2_y)
s.sym("POT", "VR2", "500k", 138, vr2_y, mirror="y", lx=2.6, ly=2.0)
s.wire(122, vr2_y, 138 - 5.08, vr2_y)
# VR2 top -> C3 (.002u) -> VR1 wiper (y = p1a + 3.81)
wy = p1a + 3.81
s.wire(138, vr2_y - 3.81, 138, wy)
l, r = s.series_h("C", "C3", ".002u", 131, wy)
s.wire(138, wy, r, wy)
s.wire(108 + 5.08, wy, l, wy)
# Signal tap from VR1 wiper / C3 junction down-right to V2A grid (y = Y)
s.junction(116, wy)
s.wire(116, wy, 116, Y)
# VR2 bottom -> C4 (.01u) -> gnd
s.wire(138, vr2_y + 3.81, 138, vr2_y + 8)
s.sym("C", "C4", ".01u", 138, vr2_y + 11.81, lx=2.4, ly=-0.8)
s.gnd(138, vr2_y + 15.62)

# V2A (6SN7GT unit 2: pins 1/2/3)
v2a = s.triode("V2A", "6SN7GT", 164, Y, unit=2)
s.wire(116, Y, v2a["g"][0], Y)
p2a = Y - 16
s.wire(164, v2a["p"][1], 164, p2a)
s.junction(164, p2a)
s.sym("R", "R11", "100k", 164, p2a - 3.81, lx=2.4, ly=-0.8)
s.wire(164, p2a - 7.62, 164, p2a - 12)
s.glabel("F", 164, p2a - 12, 90)
# C10 couples V2A plate to V3A grid
l, r = s.series_h("C", "C10", ".01u", 180, p2a)
s.wire(164, p2a, l, p2a)
s.wire(r, p2a, 192, p2a)
s.glabel("TO_V3A", 192, p2a, 0)

# V2A cathode (R12 3.3k) linked via R13 (22k) to V2B cathode (R15 2.2k)
k2 = Y + 14
s.wire(164, v2a["k"][1], 164, k2)
s.junction(164, k2)
s.sym("R", "R12", "3.3k", 164, k2 + 3.81, lx=-9.0, ly=-0.6)
s.gnd(164, k2 + 7.62)
l, r = s.series_h("R", "R13", "22k", 200, k2)
s.wire(164, k2, l, k2)

# V2B (6SN7GT unit 1: pins 4/5/6) — cathode-coupled mixer
v2b = s.triode("V2B", "6SN7GT", 236, Y, unit=1)
s.glabel("TO_V2BG", 220, Y, 180)
s.wire(220, Y, v2b["g"][0], Y)
s.wire(236, v2b["k"][1], 236, k2)
s.junction(236, k2)
s.wire(r, k2, 236, k2)
s.sym("R", "R15", "2.2k", 236, k2 + 3.81, lx=2.4, ly=-0.8)
s.gnd(236, k2 + 7.62)

p2b = Y - 16
s.wire(236, v2b["p"][1], 236, p2b)
s.junction(236, p2b)
s.sym("R", "R14", "100k", 236, p2b - 3.81, lx=2.4, ly=-0.8)
s.wire(236, p2b - 7.62, 236, p2b - 12)
s.glabel("E", 236, p2b - 12, 90)
# C11 (.001u) HF roll-off to ground at V2B plate
s.wire(236, p2b, 250, p2b)
s.junction(250, p2b)
s.sym("C", "C11", ".001u", 250, p2b + 3.81, lx=2.4, ly=-0.8)
s.gnd(250, p2b + 7.62)
# C12 (.01u) to V4A grid node (shared with R16 470k)
l, r = s.series_h("C", "C12", ".01u", 268, p2b)
s.wire(250, p2b, l, p2b)
s.wire(r, p2b, 286, p2b)
s.junction(286, p2b)
s.sym("R", "R16", "470k", 286, p2b + 3.81, lx=2.4, ly=-0.8)
s.gnd(286, p2b + 7.62)
s.wire(286, p2b, 298, p2b)
s.glabel("TO_V4AG", 298, p2b, 0)

# ==================== V4: 6SL7GT FLOATING PARAPHASE PI ===============
s.caption(
    "Phase inverter and output — V4 (6SL7GT) floating paraphase with "
    "10 kOhm NFB, V5/V6 (6V6GT) cathode-biased push-pull.",
    320, 22, 1.5,
)
# Place V4A (upper) and V4B (lower) SIDE BY SIDE or staggered vertically with
# clean wire routing — side-by-side makes cathode, divider and plate wiring
# zero-crossing! Wait: vertical stacked matches classic look if spaced well.
v4a = s.triode("V4A", "6SL7GT", 346, 68, unit=2)
v4b = s.triode("V4B", "6SL7GT", 346, 132, unit=1)

# V4A grid
s.glabel("TO_V4AG", 326, 68, 180)
s.wire(326, 68, v4a["g"][0], 68)

# V4A plate load (R23 120k -> C), C17 500p -> gnd
p4a = 52
s.wire(346, v4a["p"][1], 346, p4a)
s.junction(346, p4a)
s.sym("R", "R23", "120k", 346, p4a - 3.81, lx=2.4, ly=-0.8)
s.wire(346, p4a - 7.62, 346, p4a - 12)
s.glabel("C", 346, p4a - 12, 90)
s.wire(346, p4a, 362, p4a)
s.junction(362, p4a)
s.sym("C", "C17", "500p", 362, p4a + 3.81, lx=2.4, ly=-0.8)
s.gnd(362, p4a + 7.62)

# V4A cathode -> R25 (220) -> shared cathode node K4 (y=152), NFB label on K4A
s.wire(346, v4a["k"][1], 346, 82)
s.junction(346, 82)
s.wire(346, 82, 330, 82)
s.glabel("NFB", 330, 82, 180)
s.sym("R", "R25", "220", 346, 82 + 3.81, lx=2.4, ly=-0.8)
s.wire(346, 82 + 7.62, 346, 98)
s.wire(346, 98, 368, 98)
s.wire(368, 98, 368, 152)
# V4B cathode -> K4 (y=152) -> R26 1k || C18 100u -> gnd
s.wire(346, v4b["k"][1], 346, 152)
s.wire(346, 152, 368, 152)
s.junction(368, 152)
s.wire(368, 152, 368, 156)
s.junction(368, 156)
s.sym("R", "R26", "1k", 368, 159.81, lx=-8.2, ly=-0.6)
s.gnd(368, 163.62)
s.wire(368, 156, 380, 156)
s.sym("C", "C18", "100u", 380, 159.81, lx=2.4, ly=-0.8)
s.gnd(380, 163.62)

# V4B plate (up from v4b["p"]) -> tap at y=114 -> R24 120k -> C
p4b = 114
s.wire(346, v4b["p"][1], 346, p4b)
s.junction(346, p4b)
s.sym("R", "R24", "120k", 346, p4b - 3.81, lx=-9.2, ly=-0.6)
s.wire(346, p4b - 7.62, 346, p4b - 11)
s.glabel("C", 346, p4b - 11, 90)

# Floating-paraphase divider R27 (470k) / R28 (470k) between p4a and p4b
div_x = 396
s.wire(362, p4a, div_x, p4a)
s.junction(div_x, p4a)
s.wire(div_x, p4a, div_x, 76)
s.sym("R", "R27", "470k", div_x, 79.81, lx=2.4, ly=-0.8)
s.wire(div_x, 83.62, div_x, 89)
s.junction(div_x, 89)
s.wire(div_x, 89, div_x, 96)
s.sym("R", "R28", "470k", div_x, 99.81, lx=2.4, ly=-0.8)
s.wire(div_x, 103.62, div_x, p4b)
s.junction(div_x, p4b)
s.wire(346, p4b, div_x, p4b)

# Divider midpoint (div_x, 89) -> glabel PM -> V4B grid via C19, R29, C20
s.wire(div_x, 89, div_x + 8, 89)
s.glabel("PM", div_x + 8, 89, 0)
s.glabel("PM", 308, 132, 180)
l, r = s.series_h("C", "C19", ".02u", 318, 132)
s.wire(308, 132, l, 132)
s.wire(r, 132, 328, 132)
s.junction(328, 132)
s.wire(328, 132, v4b["g"][0], 132)
s.sym("R", "R29", "470k", 328, 135.81, lx=-9.2, ly=-0.6)
s.gnd(328, 139.62)
s.wire(328, 132, 318, 132) if False else None
# C20 (500p) shunt to ground on V4B grid (pin 4; misprinted 9 on May 1961 sheet)
s.junction(334, 132)
s.sym("C", "C20", "500p", 334, 146, lx=-10.2, ly=-0.6)
s.wire(334, 132, 334, 142.19)
s.gnd(334, 149.81)

# ==================== V5 / V6: 6V6GT OUTPUT STAGE =====================
v5 = s.pentode("V5", "6V6GT", 486, 52)
v6 = s.pentode("V6", "6V6GT", 486, 114, ly=-4.6)

# Grid leaks R32/R34 meet at the Intensity (VR4) wiper, not at ground.
# V4A plate -> C21 (.02u) -> R32 (270k to INT) -> R31 (1k) -> V5.g1
l, r = s.series_h("C", "C21", ".02u", 424, p4a)
s.wire(div_x, p4a, l, p4a)
s.wire(r, p4a, 444, p4a)
s.junction(444, p4a)
s.sym("R", "R32", "270k", 444, p4a + 3.81, lx=-9.2, ly=-0.6)
s.glabel("INT", 444, p4a + 7.62, 270)
l, r = s.series_h("R", "R31", "1k", 460, p4a)
s.wire(444, p4a, l, p4a)
s.wire(r, p4a, v5["g1"][0], p4a)

# V4B plate -> C22 (.02u) -> R34 (270k to INT) -> R33 (1k) -> V6.g1
l, r = s.series_h("C", "C22", ".02u", 424, p4b)
s.wire(div_x, p4b, l, p4b)
s.wire(r, p4b, 444, p4b)
s.junction(444, p4b)
s.sym("R", "R34", "270k", 444, p4b + 3.81, lx=-9.2, ly=-0.6)
s.glabel("INT", 444, p4b + 7.62, 270)
l, r = s.series_h("R", "R33", "1k", 460, p4b)
s.wire(444, p4b, l, p4b)
s.wire(r, p4b, v6["g1"][0], p4b)

# Screens -> rail B directly
s.wire(v5["g2"][0], v5["g2"][1], 514, v5["g2"][1])
s.glabel("B", 514, v5["g2"][1], 0)
s.wire(v6["g2"][0], v6["g2"][1], 514, v6["g2"][1])
s.glabel("B", 514, v6["g2"][1], 0)

# Shared cathode: R35 (250 10W) || C23 (20u) -> gnd
s.wire(486, v5["k"][1], 505, v5["k"][1])
s.wire(486, v6["k"][1], 505, v6["k"][1])
s.wire(505, v5["k"][1], 505, v6["k"][1])
s.junction(505, v5["k"][1])
s.junction(505, 92)
s.junction(505, v6["k"][1])
s.wire(505, 92, 520, 92)
s.sym("R", "R35", "250 10W", 520, 95.81, lx=-11.6, ly=-0.4)
s.sym("C", "C23", "20u", 530, 95.81, lx=2.6, ly=-0.4)
s.wire(520, 92, 530, 92)
s.wire(520, 99.62, 530, 99.62)
s.gnd(520, 99.62)

# Output transformer T2 (unmarked on May 1961 sheet)
ot = s.ot_pp("T2", "Unmarked", 562, 86)
s.wire(486, v5["p"][1], 486, 36)
s.wire(486, 36, 542, 36)
s.wire(542, 36, 542, ot["pri_a"][1])
s.wire(542, ot["pri_a"][1], ot["pri_a"][0], ot["pri_a"][1])
s.wire(486, v6["p"][1], 542, v6["p"][1])
s.wire(542, v6["p"][1], 542, ot["pri_b"][1])
s.wire(542, ot["pri_b"][1], ot["pri_b"][0], ot["pri_b"][1])
s.wire(ot["ct"][0], ot["ct"][1], 546, ot["ct"][1])
s.glabel("A", 546, ot["ct"][1], 180)
s.wire(ot["sec_h"][0], ot["sec_h"][1], 590, ot["sec_h"][1])
s.wire(ot["sec_c"][0], ot["sec_c"][1], 582, ot["sec_c"][1])
s.gnd(582, ot["sec_c"][1], 0)
s.text("SPEAKER (imp. unprinted)", 570, 108, 1.2)

# NFB resistor R30 (10k) from OT secondary hot back to V4A cathode (label NFB)
s.wire(590, ot["sec_h"][1], 590, 152)
l, r = s.series_h("R", "R30", "10k", 572, 152)
s.wire(590, 152, r, 152)
s.wire(l, 152, 560, 152)
s.glabel("NFB", 560, 152, 180)

# ==================== ROW 2A: V1B TREMOLO OSCILLATOR =================
TY = 216
s.caption(
    "Tremolo — V1B (6SL7GT), drawn as printed; bias tremolo on V5/V6; "
    "excluded from DC simulation.",
    8, 174, 1.5,
)
v1b = s.triode("V1B", "6SL7GT", 76, TY, unit=2)
# Plate load R8 (270k -> B)
pt1b = TY - 16
s.wire(76, v1b["p"][1], 76, pt1b)
s.junction(76, pt1b)
s.sym("R", "R8", "270k", 76, pt1b - 3.81, lx=2.4, ly=-0.8)
s.wire(76, pt1b - 7.62, 76, pt1b - 12)
s.glabel("B", 76, pt1b - 12, 90)

# Phase-shift capacitors as printed: C5 -> (gnd) -> C6 -> (VR3 Speed) -> C7 -> V1B.g.
# The sheet ties the C5/C6 node straight to ground, which stops oscillation. A
# resistor is evidently missing; its May 1961 value is unknown, so none is drawn.
s.text("Printed tied to ground: cannot oscillate.", 41, 203.4, 1.2)
s.text("A resistor is evidently missing here; value", 41, 206.4, 1.2)
s.text("unknown (later R-12-RM page: 120k).", 41, 209.4, 1.2)
s.wire(76, pt1b, 60, pt1b)
l1, r1 = s.series_h("C", "C5", ".05u", 52, pt1b)
s.wire(60, pt1b, r1, pt1b)
s.wire(l1, pt1b, 38, pt1b)
s.junction(38, pt1b)
s.wire(38, pt1b, 38, pt1b + 4)
s.gnd(38, pt1b + 4)
l2, r2 = s.series_h("C", "C6", ".05u", 28, pt1b)
s.wire(38, pt1b, r2, pt1b)
s.wire(l2, pt1b, 16, pt1b)
s.wire(16, pt1b, 16, TY)
s.junction(16, TY)
# VR3 Speed rheostat: wiper to junction between C6 and C7, foot to gnd, top open
s.sym("POT", "VR3", "500k", 24, TY + 16, mirror="y", lx=2.6, ly=2.0)
s.wire(16, TY, 16, TY + 16)
s.wire(16, TY + 16, 24 - 5.08, TY + 16)
s.gnd(24, TY + 16 + 3.81)
l3, r3 = s.series_h("C", "C7", ".05u", 38, TY)
s.wire(16, TY, l3, TY)
s.wire(r3, TY, 52, TY)
s.junction(52, TY)
s.wire(52, TY, v1b["g"][0], TY)
s.sym("R", "R9", "270k", 52, TY + 3.81, lx=2.4, ly=-0.8)
s.gnd(52, TY + 7.62)

# Cathode: R10 (1k) + SW2 foot switch to gnd, bypassed by C8 (25u) to gnd
kt1b = TY + 14
s.wire(76, v1b["k"][1], 76, kt1b)
s.junction(76, kt1b)
s.sym("R", "R10", "1k", 76, kt1b + 3.81, lx=-8.2, ly=-0.6)
s.sym("SWITCH", "SW2", "SPST", 76, kt1b + 12.7, rot=90, lx=2.8, ly=-0.8)
s.gnd(76, kt1b + 17.78)
s.wire(76, kt1b, 92, kt1b)
s.sym("C", "C8", "25u", 92, kt1b + 3.81, lx=2.4, ly=-0.8)
s.gnd(92, kt1b + 7.62)

# C9 (.1u) -> VR4 (1M Intensity) -> wiper to the R32/R34 junction (INT)
l, r = s.series_h("C", "C9", ".1u", 94, pt1b)
s.wire(76, pt1b, l, pt1b)
s.wire(r, pt1b, 112, pt1b)
s.sym("POT", "VR4", "1M", 112, pt1b + 3.81, lx=-8.6, ly=-2.4)
s.gnd(112, pt1b + 7.62)
s.wire(112 + 5.08, pt1b + 3.81, 126, pt1b + 3.81)
s.glabel("INT", 126, pt1b + 3.81, 0)

# ==================== ROW 2B: V3 REVERB DRIVER & RECOVERY ==============
RY = 216
s.caption(
    "Reverb — V3A (6SN7GT) driver, ECHO tank, SW3 foot switch, "
    "V3B (6SN7GT) recovery and Dimension control.",
    150, 174, 1.5,
)
s.glabel("TO_V3A", 154, RY, 180)
s.wire(154, RY, 166, RY)
s.junction(166, RY)
s.sym("R", "R17", "100k", 166, RY + 3.81, lx=-9.2, ly=-0.6)
s.gnd(166, RY + 7.62)
v3a = s.triode("V3A", "6SN7GT", 184, RY, unit=2)
s.wire(166, RY, v3a["g"][0], RY)
pr3a = RY - 16
s.wire(184, v3a["p"][1], 184, pr3a)
s.junction(184, pr3a)
s.sym("R", "R18", "5.6k", 184, pr3a - 3.81, lx=2.4, ly=-0.8)
s.wire(184, pr3a - 7.62, 184, pr3a - 12)
s.glabel("D", 184, pr3a - 12, 90)
s.wire(184, v3a["k"][1], 184, RY + 14)
s.sym("R", "R19", "1.5k 2W", 184, RY + 17.81, lx=2.4, ly=-0.8)
s.gnd(184, RY + 21.62)

# C13 (.01u) to gnd, C14 (.5u) to TANK1 ("ECHO")
s.wire(184, pr3a, 198, pr3a)
s.junction(198, pr3a)
s.sym("C", "C13", ".01u", 198, pr3a + 3.81, lx=2.4, ly=-0.8)
s.gnd(198, pr3a + 7.62)
l, r = s.series_h("C", "C14", ".5u", 214, pr3a)
s.wire(198, pr3a, l, pr3a)

tk = s.tank("TANK1", "ECHO", 242, pr3a + 4)
s.wire(r, pr3a, tk["in_h"][0], pr3a)
s.wire(tk["in_h"][0], pr3a, tk["in_h"][0], tk["in_h"][1])
s.wire(tk["in_c"][0], tk["in_c"][1], tk["in_c"][0] - 4, tk["in_c"][1])
s.gnd(tk["in_c"][0] - 4, tk["in_c"][1], 180)
s.wire(tk["out_c"][0], tk["out_c"][1], tk["out_c"][0] + 4, tk["out_c"][1])
s.gnd(tk["out_c"][0] + 4, tk["out_c"][1], 0)

# Tank OUT -> R20 (33k gnd), SW3 foot switch to ground (rests open: see
# sch_map.yaml), and V3B grid (unit 1: pins 4/5/6)
v3b = s.triode("V3B", "6SN7GT", 298, RY, unit=1)
s.wire(tk["out_h"][0], tk["out_h"][1], tk["out_h"][0] + 10, tk["out_h"][1])
s.wire(tk["out_h"][0] + 10, tk["out_h"][1], tk["out_h"][0] + 10, RY)
s.wire(tk["out_h"][0] + 10, RY, 266, RY)
s.junction(266, RY)
s.sym("SWITCH", "SW3", "SPST", 266, RY + 7.62, rot=90, lx=2.6, ly=-0.8)
s.wire(266, RY, 266, RY + 2.54)
s.gnd(266, RY + 12.7)
s.wire(266, RY, 278, RY)
s.junction(278, RY)
s.sym("R", "R20", "33k", 278, RY + 3.81, lx=2.4, ly=-0.8)
s.gnd(278, RY + 7.62)
s.wire(278, RY, v3b["g"][0], RY)

pr3b = RY - 16
s.wire(298, v3b["p"][1], 298, pr3b)
s.junction(298, pr3b)
s.sym("R", "R21", "47k", 298, pr3b - 3.81, lx=2.4, ly=-0.8)
s.wire(298, pr3b - 7.62, 298, pr3b - 12)
s.glabel("F", 298, pr3b - 12, 90)
k3b = RY + 14
s.wire(298, v3b["k"][1], 298, k3b)
s.junction(298, k3b)
s.sym("R", "R22", "3.3k", 298, k3b + 3.81, lx=-9.0, ly=-0.6)
s.gnd(298, k3b + 7.62)
s.wire(298, k3b, 310, k3b)
s.sym("C", "C15", "10u", 310, k3b + 3.81, lx=2.4, ly=-0.8)
s.gnd(310, k3b + 7.62)

# C16 (.01u) -> VR5 (15k Dimension) -> wiper to TO_V2BG
l, r = s.series_h("C", "C16", ".01u", 316, pr3b)
s.wire(298, pr3b, l, pr3b)
s.wire(r, pr3b, 334, pr3b)
s.sym("POT", "VR5", "15k", 334, pr3b + 3.81, lx=-8.6, ly=-2.4)
s.gnd(334, pr3b + 7.62)
s.wire(334 + 5.08, pr3b + 3.81, 348, pr3b + 3.81)
s.glabel("TO_V2BG", 348, pr3b + 3.81, 0)

# ==================== ROW 2C: POWER SUPPLY =============================
s.caption(
    "Power supply — unmarked PT, 5Y3GT full-wave rectifier, three 20 uF "
    "filters and five dropper resistors (rails A–F).",
    376, 174, 1.5,
)
pt = s.pt("T1", "Unmarked", 412, 214, lx=-7.0, ly=-13.4)
# Mains primary: top leg via F1 (2 A), bottom leg via SW1 + C24 (.1u) to gnd
fl, fr = s.fuse("F1", "2A", 392, pt["pri1"][1])
s.wire(fr, pt["pri1"][1], pt["pri1"][0], pt["pri1"][1])
s.wire(382, pt["pri1"][1], fl, pt["pri1"][1])
s.glabel("AC_L", 382, pt["pri1"][1], 180)
s.sym("SWITCH", "SW1", "SPST", 392, pt["pri2"][1], lx=-4.0, ly=-6.5)
s.wire(382, pt["pri2"][1], 386.92, pt["pri2"][1])
s.wire(397.08, pt["pri2"][1], pt["pri2"][0], pt["pri2"][1])
s.glabel("AC_N", 382, pt["pri2"][1], 180)
s.junction(399, pt["pri2"][1])
s.sym("C", "C24", ".1u", 399, pt["pri2"][1] + 7.62, lx=-8.2, ly=-0.4)
s.wire(399, pt["pri2"][1], 399, pt["pri2"][1] + 3.81)
s.gnd(399, pt["pri2"][1] + 11.43)

# HT secondary -> 5Y3GT plates (V7A/V7B)
s.wire(pt["ht_a"][0], pt["ht_a"][1], 428, pt["ht_a"][1])
s.glabel("HTA", 428, pt["ht_a"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], 428, pt["ht_b"][1])
s.glabel("HTB", 428, pt["ht_b"][1], 0)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], 428, pt["ht_ct"][1])
s.gnd(428, pt["ht_ct"][1], 0)

s.glabel("HTA", 448, 192, 90)
s.wire(448, 192, 448, 198.76)
s.diode_tube("V7A", "5Y3GT", 448, 206.38, lx=-13.6)
s.glabel("HTB", 464, 192, 90)
s.wire(464, 192, 464, 198.76)
s.diode_tube("V7B", "5Y3GT", 464, 206.38, lx=6.4)
s.wire(448, 214, 448, 224)
s.wire(464, 214, 464, 224)
s.wire(448, 224, 464, 224)
s.junction(456, 224)
s.wire(456, 224, 456, 234)
s.junction(456, 234)

# Rail A reservoir (C25 20u) -> R36 (1k 10W) -> Rail B (C26 20u)
s.sym("C", "C25", "20u", 456, 237.81, lx=2.4, ly=-0.8)
s.gnd(456, 241.62)
s.wire(456, 234, 446, 234)
s.glabel("A", 446, 234, 180)

l, r = s.series_h("R", "R36", "1k 10W", 476, 234)
s.wire(456, 234, l, 234)
s.wire(r, 234, 496, 234)
s.junction(496, 234)
s.sym("C", "C26", "20u", 496, 237.81, lx=2.4, ly=-0.8)
s.gnd(496, 241.62)
s.wire(496, 234, 496, 229)
s.glabel("B", 496, 229, 90)

# Rail B -> R37 (22k 1W) -> Rail C (C27 20u)
l, r = s.series_h("R", "R37", "22k 1W", 518, 234)
s.wire(496, 234, l, 234)
s.wire(r, 234, 540, 234)
s.junction(540, 234)
s.sym("C", "C27", "20u", 540, 237.81, lx=2.4, ly=-0.8)
s.gnd(540, 241.62)
s.wire(540, 234, 550, 234)
s.glabel("C", 550, 234, 0)

# Second ladder off Rail B: R38 (10k 5W) -> D -> R39 (10k) -> E -> R40 (22k) -> F
s.glabel("B", 482, 206, 180)
l, r = s.series_h("R", "R38", "10k 5W", 496, 206)
s.wire(482, 206, l, 206)
s.wire(r, 206, 510, 206)
s.junction(510, 206)
s.wire(510, 206, 510, 200)
s.glabel("D", 510, 200, 90)
l, r = s.series_h("R", "R39", "10k", 524, 206)
s.wire(510, 206, l, 206)
s.wire(r, 206, 538, 206)
s.junction(538, 206)
s.wire(538, 206, 538, 200)
s.glabel("E", 538, 200, 90)
l, r = s.series_h("R", "R40", "22k", 552, 206)
s.wire(538, 206, l, 206)
s.wire(r, 206, 566, 206)
s.glabel("F", 566, 206, 0)

# ==================== NOTES BAND =======================================
s.note(
    "Source: Ampeg, 'MODEL NO. R-12-R', May 1961 (page 2 of a two-page PDF). "
    "Page 1 is the later R-12-RM and is not mixed in. The original drawing "
    "prints no reference designators, no wattage rating, no transformer part "
    "numbers, no capacitor voltage ratings, no pot tapers, no speaker impedance "
    "and no meter-loading note. All sequential designators (R1–R40, C1–C27, "
    "VR1–VR5, V1–V7) are assigned here."
)
s.note(
    "Pin correction: the May 1961 sheet labels the lower inverter grid (V4B) "
    "pin 9 on an 8-pin octal 6SL7. Its plate and cathode are pins 5 and 6, "
    "so the grid is pin 4 (basing 8BD). The "
    " 5 V and 6.3 V heater windings are "
    "not wired here."
)
s.note(
    "Tremolo: the May 1961 sheet ties the C5/C6 node straight to ground, so as "
    "printed the stage cannot oscillate. A resistor is evidently missing. The "
    "later R-12-RM page shows 120 kOhm there; the May 1961 value is unknown, "
    "so none is drawn."
)
s.note(
    "Simulation notes: V1B (tremolo oscillator) is excluded from the DC "
    "netlist; TANK1 ('ECHO') blocks DC at C14; rail A is driven at 350 V "
    "and rails B–F are derived through R36–R40; output-transformer winding "
    "resistance is omitted (both 6V6GT plates sit on 350 V vs 345 V printed). "
    "Redrawn from circuit facts — never a trace."
)

s.write(OUT)
print(f"wrote {OUT}")
