#!/usr/bin/env python3
"""Generate amps/j12/schematic.kicad_sch from the stage-template library.

Values per page 1 ONLY of the Ampeg PDF headed "MODEL NO. J-12  JULY 1961"
(tube location: 6SL7 6SL7 6V6 6V6 5Y3) — see amps/j12/meta.yaml.
Page 2 of the PDF (the later 7591 / 12AX7 revision) is NOT used here.

Redrawn from circuit facts — never a trace of a factory drawing.

RAILS: A = 310 V (5Y3GT reservoir / OT centre tap, driven at printed 6V6 Ep);
B = 300 V printed (6V6GT screens, tremolo oscillator); C ~ 250 V (unprinted;
V1A, V2).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "j12" / "schematic.kicad_sch"
s = Sch()

# ==================== ROW 1: INPUTS, V1A, VOL/TONE ====================
Y = 76
s.caption(
    "Signal path — two inputs, V1A (6SL7GT), Volume/Tone blend, "
    "V2 (6SL7GT) floating paraphase with 6–10 kOhm NFB, V3/V4 (6V6GT) push-pull.",
    8, 20, 1.5,
)

# Two plain tip-and-sleeve input jacks into V1A grid (pin 4 = unit 1).
# J1 (upper) carries R2 (47 kOhm) from its tip straight to ground on the jack side of R1.
j1y = Y - 14
j2y = Y + 12

j1 = s.jack("J1", "1/4 in", 10, j1y + 2.54, mirror=True, lx=1.4, ly=-6.4)
s.wire(j1["sleeve"][0], j1["sleeve"][1], 20, j1["sleeve"][1])
s.gnd(20, j1["sleeve"][1], 0)
l1, r1 = s.series_h("R", "R1", "47k", 38, j1y)
s.wire(j1["tip"][0], j1["tip"][1], j1["tip"][0], j1y)
s.wire(j1["tip"][0], j1y, l1, j1y)
# R2 (47k) from J1 tip to ground, jack side of R1
s.junction(26, j1y)
s.wire(26, j1y, 26, j1y + 6)
s.sym("R", "R2", "47k", 26, j1y + 9.81, lx=2.4, ly=-0.8)
s.gnd(26, j1y + 13.62)
s.wire(r1, j1y, 50, j1y)

j2 = s.jack("J2", "1/4 in", 10, j2y + 2.54, mirror=True, lx=1.4, ly=5.0)
s.wire(j2["sleeve"][0], j2["sleeve"][1], 20, j2["sleeve"][1])
s.gnd(20, j2["sleeve"][1], 0)
l3, r3 = s.series_h("R", "R3", "47k", 38, j2y)
s.wire(j2["tip"][0], j2["tip"][1], j2["tip"][0], j2y)
s.wire(j2["tip"][0], j2y, l3, j2y)
s.wire(r3, j2y, 50, j2y)

s.wire(50, j1y, 50, j2y)
s.junction(50, Y)
s.wire(50, j2y, 50, j2y + 4)
s.sym("R", "R4", "5.6M", 50, j2y + 7.81, lx=2.4, ly=-0.8)
s.gnd(50, j2y + 11.62)

# V1A (6SL7GT unit 1: pins 4/5/6)
v1a = s.triode("V1A", "6SL7GT", 70, Y, unit=1)
s.wire(50, Y, v1a["g"][0], Y)
p1a = Y - 16
s.wire(70, v1a["p"][1], 70, p1a)
s.junction(70, p1a)
s.sym("R", "R5", "120k", 70, p1a - 3.81, lx=2.4, ly=-0.8)
s.wire(70, p1a - 7.62, 70, p1a - 12)
s.glabel("C", 70, p1a - 12, 90)
k1a = Y + 14
s.wire(70, v1a["k"][1], 70, k1a)
s.junction(70, k1a)
s.sym("R", "R6", "2.2k", 70, k1a + 3.81, lx=-9.0, ly=-0.6)
s.gnd(70, k1a + 7.62)
s.wire(70, k1a, 82, k1a)
s.sym("C", "C1", "100u", 82, k1a + 3.81, lx=2.4, ly=-0.8)
s.gnd(82, k1a + 7.62)

# C2 (.02u) -> Volume (VR1 1M) & single-knob Tone blend (VR2 500k, C3 .002u, C4 .01u)
# VR1 top = hot node; VR1 wiper -> C3 -> VR2 top; VR2 wiper -> VR1 top;
# VR2 bottom -> C4 -> gnd; output taken from VR1 wiper / C3 node to V2A grid.
l, r = s.series_h("C", "C2", ".02u", 90, p1a)
s.wire(70, p1a, l, p1a)
s.wire(r, p1a, 110, p1a)
s.junction(110, p1a)
s.sym("POT", "VR1", "1M", 110, p1a + 3.81, lx=-8.6, ly=-2.4)
s.gnd(110, p1a + 7.62)

# Tone pot VR2 (mirror="y": wiper faces left at x = 140 - 5.08)
vr2_y = p1a + 22
s.wire(110, p1a, 124, p1a)
s.wire(124, p1a, 124, vr2_y)
s.sym("POT", "VR2", "500k", 140, vr2_y, mirror="y", lx=2.6, ly=2.0)
s.wire(124, vr2_y, 140 - 5.08, vr2_y)
# VR2 top -> C3 (.002u) -> VR1 wiper (y = p1a + 3.81)
wy = p1a + 3.81
s.wire(140, vr2_y - 3.81, 140, wy)
l, r = s.series_h("C", "C3", ".002u", 133, wy)
s.wire(140, wy, r, wy)
s.wire(110 + 5.08, wy, l, wy)
# Signal tap from VR1 wiper / C3 junction -> V2A grid (y = 66), routed below C4 ground
s.junction(118, wy)
s.wire(118, wy, 118, 108)
s.wire(118, 108, 174, 108)
s.wire(174, 108, 174, 66)
# VR2 bottom -> C4 (.01u) -> gnd
s.wire(140, vr2_y + 3.81, 140, vr2_y + 8)
s.sym("C", "C4", ".01u", 140, vr2_y + 11.81, lx=2.4, ly=-0.8)
s.gnd(140, vr2_y + 15.62)

# ==================== V2: 6SL7GT FLOATING PARAPHASE PI ================
v2x = 224
v2a = s.triode("V2A", "6SL7GT", v2x, 66, unit=2)
v2b = s.triode("V2B", "6SL7GT", v2x, 130, unit=1)

# V2A grid (pin 1) directly from Volume wiper
s.wire(174, 66, v2a["g"][0], 66)

# V2A plate (pin 2): R13 (120k -> C), C10 (500p -> gnd)
p2a = 50
s.wire(v2x, v2a["p"][1], v2x, p2a)
s.junction(v2x, p2a)
s.sym("R", "R13", "120k", v2x, p2a - 3.81, lx=2.4, ly=-0.8)
s.wire(v2x, p2a - 7.62, v2x, p2a - 12)
s.glabel("C", v2x, p2a - 12, 90)
s.wire(v2x, p2a, v2x + 16, p2a)
s.junction(v2x + 16, p2a)
s.sym("C", "C10", "500p", v2x + 16, p2a + 3.81, lx=2.4, ly=-0.8)
s.gnd(v2x + 16, p2a + 7.62)

# V2A cathode (pin 3) -> NFB label -> R15 (220) -> shared cathode K2 (y=150)
s.wire(v2x, v2a["k"][1], v2x, 80)
s.junction(v2x, 80)
s.wire(v2x, 80, v2x - 16, 80)
s.glabel("NFB", v2x - 16, 80, 180)
s.sym("R", "R15", "220", v2x, 80 + 3.81, lx=2.4, ly=-0.8)
s.wire(v2x, 80 + 7.62, v2x, 96)
s.wire(v2x, 96, v2x + 22, 96)
s.wire(v2x + 22, 96, v2x + 22, 150)
# V2B cathode (pin 6) -> K2 (y=150) -> R16 (1k) || C11 (100u) -> gnd
s.wire(v2x, v2b["k"][1], v2x, 150)
s.wire(v2x, 150, v2x + 22, 150)
s.junction(v2x + 22, 150)
s.wire(v2x + 22, 150, v2x + 22, 154)
s.junction(v2x + 22, 154)
s.sym("R", "R16", "1k", v2x + 22, 157.81, lx=-8.2, ly=-0.6)
s.gnd(v2x + 22, 161.62)
s.wire(v2x + 22, 154, v2x + 34, 154)
s.sym("C", "C11", "100u", v2x + 34, 157.81, lx=2.4, ly=-0.8)
s.gnd(v2x + 34, 161.62)

# V2B plate (pin 5) -> tap at y=112 -> R14 (120k -> C)
p2b = 112
s.wire(v2x, v2b["p"][1], v2x, p2b)
s.junction(v2x, p2b)
s.sym("R", "R14", "120k", v2x, p2b - 3.81, lx=-9.2, ly=-0.6)
s.wire(v2x, p2b - 7.62, v2x, p2b - 11)
s.glabel("C", v2x, p2b - 11, 90)

# Floating-paraphase divider R17 (470k) / R18 (510k) between p2a and p2b
div_x = v2x + 50
s.wire(v2x + 16, p2a, div_x, p2a)
s.junction(div_x, p2a)
s.wire(div_x, p2a, div_x, 74)
s.sym("R", "R17", "470k", div_x, 77.81, lx=2.4, ly=-0.8)
s.wire(div_x, 81.62, div_x, 87)
s.junction(div_x, 87)
s.wire(div_x, 87, div_x, 94)
s.sym("R", "R18", "510k", div_x, 97.81, lx=2.4, ly=-0.8)
s.wire(div_x, 101.62, div_x, p2b)
s.junction(div_x, p2b)
s.wire(v2x, p2b, div_x, p2b)

# Divider midpoint -> glabel PM -> V2B grid via C12 (.02u), R19 (470k), C13 (500p)
s.wire(div_x, 87, div_x + 8, 87)
s.glabel("PM", div_x + 8, 87, 0)
s.glabel("PM", v2x - 38, 130, 180)
l, r = s.series_h("C", "C12", ".02u", v2x - 28, 130)
s.wire(v2x - 38, 130, l, 130)
s.wire(r, 130, v2x - 18, 130)
s.junction(v2x - 18, 130)
s.wire(v2x - 18, 130, v2b["g"][0], 130)
s.sym("R", "R19", "470k", v2x - 18, 133.81, lx=-9.2, ly=-0.6)
s.gnd(v2x - 18, 137.62)
s.junction(v2x - 12, 130)
s.sym("C", "C13", "500p", v2x - 12, 144, lx=-10.2, ly=-0.6)
s.wire(v2x - 12, 130, v2x - 12, 140.19)
s.gnd(v2x - 12, 147.81)

# ==================== V3 / V4: 6V6GT OUTPUT STAGE =====================
ox = 364
v3 = s.pentode("V3", "6V6GT", ox, 50)
v4 = s.pentode("V4", "6V6GT", ox, 112, ly=-4.6)

# Grid leaks R22/R24 meet at the tremolo bus (TREM), whose sole DC return is R12 (1M).
# V2A plate -> C14 (.02u) -> R22 (270k to TREM) -> R21 (1k) -> V3.g1
l, r = s.series_h("C", "C14", ".02u", div_x + 28, p2a)
s.wire(div_x, p2a, l, p2a)
s.wire(r, p2a, div_x + 48, p2a)
s.junction(div_x + 48, p2a)
s.sym("R", "R22", "270k", div_x + 48, p2a + 3.81, lx=-9.2, ly=-0.6)
s.glabel("TREM", div_x + 48, p2a + 7.62, 270)
l, r = s.series_h("R", "R21", "1k", div_x + 64, p2a)
s.wire(div_x + 48, p2a, l, p2a)
s.wire(r, p2a, v3["g1"][0], p2a)

# V2B plate -> C15 (.02u) -> R24 (270k to TREM) -> R23 (1k) -> V4.g1
l, r = s.series_h("C", "C15", ".02u", div_x + 28, p2b)
s.wire(div_x, p2b, l, p2b)
s.wire(r, p2b, div_x + 48, p2b)
s.junction(div_x + 48, p2b)
s.sym("R", "R24", "270k", div_x + 48, p2b + 3.81, lx=-9.2, ly=-0.6)
s.glabel("TREM", div_x + 48, p2b + 7.62, 270)
l, r = s.series_h("R", "R23", "1k", div_x + 64, p2b)
s.wire(div_x + 48, p2b, l, p2b)
s.wire(r, p2b, v4["g1"][0], p2b)

# Screens -> rail B directly (keep short so cathode bus passes well clear to the right)
s.wire(v3["g2"][0], v3["g2"][1], ox + 18, v3["g2"][1])
s.glabel("B", ox + 18, v3["g2"][1], 0)
s.wire(v4["g2"][0], v4["g2"][1], ox + 18, v4["g2"][1])
s.glabel("B", ox + 18, v4["g2"][1], 0)

# Shared cathode: R25 (250 10W) || C16 (20u) -> gnd (routed at ox + 28, clear of screen labels)
s.wire(ox, v3["k"][1], ox + 28, v3["k"][1])
s.wire(ox, v4["k"][1], ox + 28, v4["k"][1])
s.wire(ox + 28, v3["k"][1], ox + 28, v4["k"][1])
s.junction(ox + 28, 86)
s.wire(ox + 28, 86, ox + 40, 86)
s.sym("R", "R25", "250 10W", ox + 40, 89.81, lx=-11.6, ly=-0.4)
s.sym("C", "C16", "20u", ox + 50, 89.81, lx=2.6, ly=-0.4)
s.wire(ox + 40, 86, ox + 50, 86)
s.wire(ox + 40, 93.62, ox + 50, 93.62)
s.gnd(ox + 40, 93.62)

# Output transformer T2 (unmarked on July 1961 sheet; 8 Ohm secondary)
ot = s.ot_pp("T2", "Unmarked", ox + 82, 84)
s.wire(ox, v3["p"][1], ox, 34)
s.wire(ox, 34, ox + 62, 34)
s.wire(ox + 62, 34, ox + 62, ot["pri_a"][1])
s.wire(ox + 62, ot["pri_a"][1], ot["pri_a"][0], ot["pri_a"][1])
s.wire(ox, v4["p"][1], ox + 62, v4["p"][1])
s.wire(ox + 62, v4["p"][1], ox + 62, ot["pri_b"][1])
s.wire(ox + 62, ot["pri_b"][1], ot["pri_b"][0], ot["pri_b"][1])
s.wire(ot["ct"][0], ot["ct"][1], ox + 66, ot["ct"][1])
s.glabel("A", ox + 66, ot["ct"][1], 180)
s.wire(ot["sec_h"][0], ot["sec_h"][1], ox + 110, ot["sec_h"][1])
s.wire(ot["sec_c"][0], ot["sec_c"][1], ox + 102, ot["sec_c"][1])
s.gnd(ox + 102, ot["sec_c"][1], 0)
s.text("SPEAKER 8 Ohm", ox + 90, 106, 1.2)

# NFB resistor R20 (6-10k) from OT 8 Ohm secondary hot back to V2A cathode (label NFB)
s.wire(ox + 110, ot["sec_h"][1], ox + 110, 150)
l, r = s.series_h("R", "R20", "6-10k", ox + 92, 150)
s.wire(ox + 110, 150, r, 150)
s.wire(l, 150, ox + 78, 150)
s.glabel("NFB", ox + 78, 150, 180)

# ==================== ROW 2A: V1B TREMOLO OSCILLATOR =================
TY = 216
s.caption(
    "Tremolo — V1B (6SL7GT) phase-shift oscillator, bias tremolo on V3/V4 "
    "(no Intensity pot; R12 1 MOhm is output-grid DC return); excluded from DC simulation.",
    8, 174, 1.5,
)
v1bx = 104
v1b = s.triode("V1B", "6SL7GT", v1bx, TY, unit=2)

# Plate load R7 (270k -> B)
pt1b = TY - 16
s.wire(v1bx, v1b["p"][1], v1bx, pt1b)
s.junction(v1bx, pt1b)
s.sym("R", "R7", "270k", v1bx, pt1b - 3.81, lx=2.4, ly=-0.8)
s.wire(v1bx, pt1b - 7.62, v1bx, pt1b - 12)
s.glabel("B", v1bx, pt1b - 12, 90)

# Phase-shift feedback network:
# V1B plate -> C5 (.05u) -> N1 (R8 120k to gnd) -> C6 (.05u) -> N2 (R9 120k -> VR3 500k Speed wiper -> gnd) -> C7 (.05u) -> V1B grid (R10 270k to gnd)
s.wire(v1bx, pt1b, 86, pt1b)
l1, r1 = s.series_h("C", "C5", ".05u", 74, pt1b)
s.wire(86, pt1b, r1, pt1b)
s.wire(l1, pt1b, 20, pt1b)
s.wire(20, pt1b, 20, TY)
s.junction(20, TY)
s.sym("R", "R8", "120k", 20, TY + 3.81, lx=-9.2, ly=-0.6)
s.gnd(20, TY + 7.62)

l2, r2 = s.series_h("C", "C6", ".05u", 34, TY)
s.wire(20, TY, l2, TY)
s.wire(r2, TY, 48, TY)
s.junction(48, TY)
# R9 (120k) -> VR3 (500k Speed rheostat: wiper left, foot (pin 1) grounded, top open).
# The sheet marks no direction; clockwise for faster is our reading.
s.sym("R", "R9", "120k", 48, TY + 3.81, lx=-9.2, ly=-0.6)
s.wire(48, TY + 7.62, 48, TY + 16)
s.sym("POT", "VR3", "500k", 60, TY + 16, rot=180, lx=2.6, ly=2.0)
s.wire(48, TY + 16, 60 - 5.08, TY + 16)
s.gnd(60, TY + 16 + 3.81)

l3, r3 = s.series_h("C", "C7", ".05u", 64, TY)
s.wire(48, TY, l3, TY)
s.wire(r3, TY, 80, TY)
s.junction(80, TY)
s.wire(80, TY, v1b["g"][0], TY)
s.sym("R", "R10", "270k", 80, TY + 3.81, lx=2.4, ly=-0.8)
s.gnd(80, TY + 7.62)

# Cathode: R11 (1k) + SW2 (TREMOLO SW.) to gnd; C8 (25u) direct to gnd
kt1b = TY + 14
s.wire(v1bx, v1b["k"][1], v1bx, kt1b)
s.junction(v1bx, kt1b)
s.sym("R", "R11", "1k", v1bx, kt1b + 3.81, lx=-8.2, ly=-0.6)
s.sym("SWITCH", "SW2", "SPST", v1bx, kt1b + 12.7, rot=90, lx=2.8, ly=-0.8)
s.gnd(v1bx, kt1b + 17.78)
s.wire(v1bx, kt1b, v1bx + 18, kt1b)
s.sym("C", "C8", "25u", v1bx + 18, kt1b + 3.81, lx=2.4, ly=-0.8)
s.gnd(v1bx + 18, kt1b + 7.62)

# Output coupling: C9 (.1u) -> R12 (1M to gnd) + TREM bus to V3/V4 grid leaks
l, r = s.series_h("C", "C9", ".1u", v1bx + 20, pt1b)
s.wire(v1bx, pt1b, l, pt1b)
s.wire(r, pt1b, v1bx + 40, pt1b)
s.junction(v1bx + 40, pt1b)
s.sym("R", "R12", "1M", v1bx + 40, pt1b + 3.81, lx=2.4, ly=-0.8)
s.gnd(v1bx + 40, pt1b + 7.62)
s.wire(v1bx + 40, pt1b, v1bx + 52, pt1b)
s.glabel("TREM", v1bx + 52, pt1b, 0)

# ==================== ROW 2B: POWER SUPPLY =============================
px = 240
s.caption(
    "Power supply — unmarked 117 V AC PT, 3 A fuse, 5Y3GT full-wave rectifier, "
    "three 20 uF filters and R26/R27 droppers (rails A–C).",
    px - 10, 174, 1.5,
)
pt = s.pt("T1", "Unmarked", px + 26, 214, lx=-7.0, ly=-13.4)
# Mains primary: top leg via F1 (3 A), bottom leg via SW1 + C17 (.1u) to gnd
fl, fr = s.fuse("F1", "3A", px + 6, pt["pri1"][1])
s.wire(fr, pt["pri1"][1], pt["pri1"][0], pt["pri1"][1])
s.wire(px - 4, pt["pri1"][1], fl, pt["pri1"][1])
s.glabel("AC_L", px - 4, pt["pri1"][1], 180)
s.sym("SWITCH", "SW1", "SPST", px + 6, pt["pri2"][1], lx=-4.0, ly=-6.5)
s.wire(px - 4, pt["pri2"][1], px + 0.92, pt["pri2"][1])
s.wire(px + 11.08, pt["pri2"][1], pt["pri2"][0], pt["pri2"][1])
s.glabel("AC_N", px - 4, pt["pri2"][1], 180)
s.junction(px + 13, pt["pri2"][1])
s.sym("C", "C17", ".1u", px + 13, pt["pri2"][1] + 7.62, lx=-8.2, ly=-0.4)
s.wire(px + 13, pt["pri2"][1], px + 13, pt["pri2"][1] + 3.81)
s.gnd(px + 13, pt["pri2"][1] + 11.43)

# HT secondary -> 5Y3GT plates (V5A/V5B)
s.wire(pt["ht_a"][0], pt["ht_a"][1], px + 42, pt["ht_a"][1])
s.glabel("HTA", px + 42, pt["ht_a"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], px + 42, pt["ht_b"][1])
s.glabel("HTB", px + 42, pt["ht_b"][1], 0)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], px + 42, pt["ht_ct"][1])
s.gnd(px + 42, pt["ht_ct"][1], 0)

rx = px + 66
s.glabel("HTA", rx, 192, 90)
s.wire(rx, 192, rx, 198.76)
s.diode_tube("V5A", "5Y3GT", rx, 206.38, lx=-13.6)
s.glabel("HTB", rx + 16, 192, 90)
s.wire(rx + 16, 192, rx + 16, 198.76)
s.diode_tube("V5B", "5Y3GT", rx + 16, 206.38, lx=6.4)
s.wire(rx, 214, rx, 224)
s.wire(rx + 16, 214, rx + 16, 224)
s.wire(rx, 224, rx + 16, 224)
s.junction(rx + 8, 224)
s.wire(rx + 8, 224, rx + 8, 234)
s.junction(rx + 8, 234)

# Rail A reservoir (C18 20u) -> R26 (1k 10W) -> Rail B (C19 20u) -> R27 (22k 1W) -> Rail C (C20 20u)
s.sym("C", "C18", "20u", rx + 8, 237.81, lx=2.4, ly=-0.8)
s.gnd(rx + 8, 241.62)
s.wire(rx + 8, 234, rx, 234)
s.glabel("A", rx, 234, 180)

l, r = s.series_h("R", "R26", "1k 10W", rx + 28, 234)
s.wire(rx + 8, 234, l, 234)
s.wire(r, 234, rx + 48, 234)
s.junction(rx + 48, 234)
s.sym("C", "C19", "20u", rx + 48, 237.81, lx=2.4, ly=-0.8)
s.gnd(rx + 48, 241.62)
s.wire(rx + 48, 234, rx + 48, 229)
s.glabel("B", rx + 48, 229, 90)

l, r = s.series_h("R", "R27", "22k 1W", rx + 70, 234)
s.wire(rx + 48, 234, l, 234)
s.wire(r, 234, rx + 92, 234)
s.junction(rx + 92, 234)
s.sym("C", "C20", "20u", rx + 92, 237.81, lx=2.4, ly=-0.8)
s.gnd(rx + 92, 241.62)
s.wire(rx + 92, 234, rx + 102, 234)
s.glabel("C", rx + 102, 234, 0)

# ==================== NOTES BAND =======================================
s.note(
    "Source: Ampeg, 'MODEL NO. J-12', July 1961 (page 1 of a two-page PDF). "
    "Page 2 is the later 7591 / 12AX7 revision and is not mixed in. "
    "The original drawing prints no reference designators, no wattage rating, "
    "no transformer part numbers, no capacitor voltage ratings, no pot tapers, "
    "no meter-loading note and no 5Y3 pin numbers. All sequential designators "
    "(R1–R27, C1–C20, VR1–VR3, V1–V5) are assigned here."
)
s.note(
    "Sheet notations: C10 on V2A's plate is printed '500' without a unit suffix "
    "(500 pF, matching '500 MM' on C13 at V2B's grid). Negative-feedback "
    "resistor R20 is printed as a range ('F.B. 6-10K'). The 5 V rectifier and "
    "grounded-tap 6.3 V heater windings are not wired here. The line from R16 "
    "and C11 stops just short of the V2 cathode wire on the original and is "
    "joined here."
)
s.note(
    "Simulation notes: V1B (tremolo phase-shift oscillator; table prints "
    "Ep2 = 110 V, Ek3 = 1.2 V) is excluded from the DC netlist; rail A is "
    "driven at 310 V (printed 6V6 Ep — no separate rail A or C voltage is "
    "printed) and rails B and C are derived through R26 and R27; R20 is "
    "modelled at its 8 kOhm midpoint; OT winding DCR is omitted. "
    "Redrawn from circuit facts — never a trace."
)

s.write(OUT)
print(f"wrote {OUT}")
