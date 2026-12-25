#!/usr/bin/env python3
"""Generate amps/b12xt/schematic.kicad_sch from the stage-template library.

Values per the Ampeg factory schematic "MODEL NO. B-12-XT, B-18-X", dated 5-67
(U.S. Patent 3183305, Linden, New Jersey) — see amps/b12xt/meta.yaml.

Redrawn from circuit facts — never a trace of a factory drawing.

RAILS:
  A = 5AR4 cathode / C40 30 uF 600 V reservoir / OT-471 centre tap (500 V)
  B = 7027A screens / V8A reverb driver / V7A Intensity / VM-1 lamp (470 V)
  C = V3B cathodyne inverter (below R68 2.2 kOhm 10 W)
  D = preamps, V6A/V8B vibrato stages, V7B/V4B reverb, V3A driver (below R69 22 kOhm 1 W)
  NBIAS = fixed-bias line from F4 half-wave rectifier (−44 V)
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "b12xt" / "schematic.kicad_sch"
s = Sch()


def james_tone(inn, tee, R):
    """Passive James Bass + Treble network (no Bass-wiper shunt)."""
    tl = tee + 14
    w = tl + 3.81
    bl = tl + 7.62
    s.junction(inn, tee)
    s.sym("R", R["Rbas"], "220k", inn, tee + 3.81, lx=2.4, ly=-0.8)
    s.wire(inn, tee + 7.62, inn, tl)
    s.junction(inn, tl)
    s.sym("POT", R["Bas"], "1M", inn, w, lx=-11.0, ly=6.2)
    s.junction(inn, bl)
    l, r = s.series_h("C", R["Ctop"], ".001u", inn + 15, tl)
    s.wire(inn, tl, l, tl)
    s.wire(r, tl, inn + 27, tl)
    l, r = s.series_h("C", R["Cbot"], ".01u", inn + 15, bl)
    s.wire(inn, bl, l, bl)
    s.wire(r, bl, inn + 27, bl)
    s.wire(inn + 27, tl, inn + 27, bl)
    s.junction(inn + 27, w)
    s.wire(inn + 5.08, w, inn + 27, w)
    s.wire(inn, bl, inn, bl + 4)
    s.sym("R", R["Rft"], "22k", inn, bl + 7.81, lx=2.4, ly=-0.8)
    s.gnd(inn, bl + 11.62)

    tx = inn + 48
    s.wire(inn, tee, tx, tee)
    s.sym("C", R["Ctre"], "470p", tx, tee + 3.81, lx=2.4, ly=-0.8)
    s.wire(tx, tee + 7.62, tx, tl)
    s.sym("POT", R["Tre"], "1M", tx, w, mirror="y", lx=4.6, ly=6.2)
    tw = tx - 5.08
    l, r = s.series_h("R", R["Rlk"], "120k", (inn + 27 + tw) / 2, w)
    s.wire(inn + 27, w, l, w)
    s.wire(r, w, tw, w)
    s.junction(tw, w)
    s.wire(tx, bl, tx, bl + 4)
    s.sym("C", R["Cft"], ".0047u", tx, bl + 7.81, lx=2.4, ly=-0.8)
    s.gnd(tx, bl + 11.62)
    return tw, w


def channel(Y, R):
    """One channel: dual inputs (R1/R2 120k, J_lo shunt R 470k), 12AX7 -> Vol/UH -> 12AX7 -> James."""
    tee1 = Y - 14
    tee2 = Y - 24
    gy = Y - 10.19
    br = Y - 26

    j1 = s.jack(R["J1"], "1/4 in", 8, Y - 5.0, mirror=True, lx=1.4, ly=-11.0)
    j2 = s.jack_sw(R["J2"], "1/4 in", 8, Y + 9.0, mirror=True, lx=1.4, ly=7.2)
    s.wire(j1["sleeve"][0], j1["sleeve"][1], 18, j1["sleeve"][1])
    s.gnd(18, j1["sleeve"][1], 0)
    s.wire(j2["sleeve"][0], j2["sleeve"][1], 18, j2["sleeve"][1])
    s.gnd(18, j2["sleeve"][1], 0)
    # Lower jack normalling contact returns to ground through 470k
    s.wire(j2["norm"][0], j2["norm"][1], 24, j2["norm"][1])
    s.wire(24, j2["norm"][1], 24, Y + 16)
    s.sym("R", R["Rsh"], "470k", 24, Y + 19.81, lx=2.2, ly=-0.6)
    s.gnd(24, Y + 23.62)

    l1, r1 = s.series_h("R", R["Rin1"], "120k", 32, Y - 7.54)
    s.wire(j1["tip"][0], j1["tip"][1], l1, Y - 7.54)
    s.wire(r1, Y - 7.54, 46, Y - 7.54)
    l2, r2 = s.series_h("R", R["Rin2"], "120k", 32, Y + 6.46)
    s.wire(j2["tip"][0], j2["tip"][1], l2, Y + 6.46)
    s.wire(r2, Y + 6.46, 46, Y + 6.46)
    s.wire(46, Y - 7.54, 46, Y + 6.46)
    s.junction(46, Y)
    s.junction(46, Y + 6.46)
    s.wire(46, Y + 6.46, 46, Y + 10)
    s.sym("R", R["Rg"], "5.6M", 46, Y + 13.81, lx=2.2, ly=-0.6)
    s.gnd(46, Y + 17.62)

    ta = s.triode(R["Va"], "12AX7", 62, Y, unit=R["ua"])
    s.wire(46, Y, ta["g"][0], Y)
    s.wire(62, ta["p"][1], 62, tee1)
    s.junction(62, tee1)
    s.sym("R", R["Rla"], "270k", 62, tee1 - 3.81)
    s.wire(62, tee1 - 7.62, 62, tee1 - 10.16)
    s.glabel("D", 62, tee1 - 10.16, 90)
    s.wire(62, ta["k"][1], 62, Y + 10)
    s.sym("R", R["Rka"], "5.6k", 62, Y + 13.81)
    s.gnd(62, Y + 17.62)

    l, r = s.series_h("C", R["Cc1"], ".005u", 78, tee1)
    s.wire(62, tee1, l, tee1)
    s.wire(r, tee1, 94, tee1)
    s.junction(94, tee1)
    s.sym("POT", R["Vol"], "1M", 94, tee1 + 3.81, lx=-11.0, ly=2.4)
    s.gnd(94, tee1 + 7.62)
    s.wire(94, tee1, 94, br)
    l, r = s.series_h("C", R["Cuh"], "500p", 108, br)
    s.wire(94, br, l, br)
    swl, swr = s.switch(R["Swuh"], "SPST", 126, br, lx=-3.4, ly=-6.2)
    s.wire(r, br, swl, br)
    s.wire(swr, br, 140, br)
    s.wire(140, br, 140, gy)
    s.wire(99.08, gy, 140, gy)
    s.junction(140, gy)

    tb = s.triode(R["Vb"], "12AX7", 156, gy, unit=R["ub"])
    s.wire(140, gy, tb["g"][0], gy)
    s.wire(156, tb["p"][1], 156, tee2)
    s.junction(156, tee2)
    s.sym("R", R["Rlb"], "150k", 156, tee2 - 3.81)
    s.wire(156, tee2 - 7.62, 156, tee2 - 10.16)
    s.glabel("D", 156, tee2 - 10.16, 90)
    s.wire(156, tb["k"][1], 156, gy + 12)
    s.shunt_rc(R["Rkb"], "3.3k", R["Ckb"], ".1u", 156, gy + 12)

    l, r = s.series_h("C", R["Cc2"], ".01u", 176, tee2)
    s.wire(156, tee2, l, tee2)
    inn = 198
    s.wire(r, tee2, inn, tee2)
    tw, wy = james_tone(inn, tee2, R)
    return tw, wy


# ============================ NOTES ===========================================
s.note(
    'Shared factory sheet: Ampeg "MODEL NO. B-12-XT, B-18-X", dated 5-67. '
    'Sequential designators (R1..R72, C1..C45, VR1..VR10, J1..J6, SW1..SW8, '
    'D1, F1, PL1..PL2, OPTO1a/OPTO1b, TANK1) match bom.yaml; V1..V9 are the '
    'factory tube numbers. DC readings taken with a 20,000 Ohm/V meter.'
)
s.note(
    'Rails: A = 5AR4 cathode / C40 30 uF 600 V reservoir / OT-471 CT (500 V) '
    '— B = 7027A screens, V8A, V7A Intensity, VM-1 lamp (470 V) '
    '— C = V3B cathodyne rail (after R68 2.2k 10W) '
    '— D = preamp, vibrato, reverb and V3A driver rail (after R69 22k 1W) '
    '— NBIAS = −44 V fixed-bias rail.'
)
s.note(
    'Module VM-1 (OPTO1a, OPTO1b) is a sealed factory assembly: two photocells '
    'illuminated by one shared neon lamp between rail B and node Z. '
    'Echo Selector SW4a/SW4b represents the 3-position grounding selector '
    '(open in BOTH; closing SW4a mutes Ch1 for CH.2 echo; closing SW4b mutes Ch2 for CH.1 echo).'
)
s.note(
    'Speaker interlock (F): the 4-pin cabinet plug jumpers pins 2 and 3 to '
    'chassis ground, returning both OT-471 secondary common and V3A cathode foot '
    '(R57 // C35) to ground. Main B-12-XT cabinet wires two 8 Ohm speakers in '
    'series (16 Ohm); B-18-X inset wires two parallel speakers with a 2 uF 50 V capacitor. '
    'SPEAKER is socket pin 1; pins 2 and 4 are F, pin 3 is chassis. J6 is one jack: its rest contact '
    'joins the speaker to the 16 Ohm end, and J6b, its second contact, joins it to the 8 Ohm tap with a plug in. '
    'SW8 throws C45 to either mains lead.'
)
s.note(
    'VR8 Speed is a rheostat with one end left open, as the source shows. The source prints no pot '
    'rotation: clockwise ends are our reading, chosen so that each control rises clockwise. '
    '6.3 V and 5 V transformer windings and tube heaters (V1..V8 in parallel on HTR A / HTR B) '
    'are omitted from the main signal diagram.'
)

# ============================ ROW 1: CHANNEL 1 + VIBRATO ======================
Y1 = 74
s.caption(
    "Channel 1 — V5A / V4A 12AX7, Ultra High SW1, James Bass/Treble.",
    8, 22, 1.4,
)
CH1 = dict(
    J1="J1", J2="J2", Rsh="R3", Rin1="R1", Rin2="R2", Rg="R4",
    Va="V5A", ua=2, Rla="R5", Rka="R6",
    Cc1="C1", Vol="VR1", Cuh="C2", Swuh="SW1",
    Vb="V4A", ub=2, Rlb="R7", Rkb="R8", Ckb="C3",
    Cc2="C4", Rbas="R9", Bas="VR2", Ctop="C5", Cbot="C6", Rft="R10",
    Ctre="C7", Tre="VR3", Rlk="R11", Cft="C8",
)
tw1, wy1 = channel(Y1, CH1)

# Echo tap off Channel 1 Treble wiper (above the horizontal exit to C17)
s.wire(tw1, wy1, tw1, wy1 - 12)
s.glabel("CH1_ECHO", tw1, wy1 - 12, 90)

# Vibrato phase-shift chain: C17 -> V6A (12AX7) -> OPTO1a -> V8B (6CG7) -> OPTO1b -> R32 -> MIX
s.caption(
    "Optical phase-shift vibrato — V6A (12AX7), Module VM-1 (OPTO1a/OPTO1b), V8B (6CG7).",
    264, 22, 1.4,
)
VBY = wy1  # align cleanly with Channel 1 Treble wiper (~67.81)
# Route from Ch1 Treble wiper right around VR3 body via drop below C8? No, tw1 is LEFT of VR3!
# Route down below VR3 then right clear of C8 (tx=246, bl+11.62 = 50+14+7.62+11.62 = 83.24)
# Better: exit UP to y = wy1 - 6 then right over VR3! Wait: C7 is at tx=246, y=50..64.
# Actually, let's route cleanly at y = 96 (below C8 ground at y=83.24) to x=270 then up to VBY!
s.wire(tw1, wy1, tw1, 96)
s.wire(tw1, 96, 268, 96)
s.wire(268, 96, 268, VBY)
l17, r17 = s.series_h("C", "C17", ".005u", 280, VBY)
s.wire(268, VBY, l17, VBY)
s.wire(r17, VBY, 294, VBY)
s.junction(294, VBY)
s.sym("R", "R24", "5.6M", 294, VBY - 3.81, lx=-9.8, ly=-0.8)
s.wire(294, VBY - 7.62, 294, VBY - 11)
s.glabel("D", 294, VBY - 11, 90)
s.sym("R", "R25", "1.5M", 294, VBY + 3.81, lx=-9.8, ly=-0.8)
s.gnd(294, VBY + 7.62)

v6a = s.triode("V6A", "12AX7", 316, VBY, unit=2)
s.wire(294, VBY, v6a["g"][0], VBY)
v6a_p = v6a["p"][1] - 8
s.wire(316, v6a["p"][1], 316, v6a_p)
s.junction(316, v6a_p)
s.sym("R", "R26", "47k", 316, v6a_p - 3.81)
s.wire(316, v6a_p - 7.62, 316, v6a_p - 11)
s.glabel("D", 316, v6a_p - 11, 90)
v6a_k = v6a["k"][1] + 8
s.wire(316, v6a["k"][1], 316, v6a_k)
s.junction(316, v6a_k)
s.sym("R", "R27", "47k", 316, v6a_k + 3.81)
s.gnd(316, v6a_k + 7.62)

# OPTO1a (Module VM-1 cell 1)
l18, r18 = s.series_h("C", "C18", ".001u", 338, v6a_p)
s.wire(316, v6a_p, l18, v6a_p)
l19, r19 = s.series_h("C", "C19", ".05u", 338, v6a_k)
s.wire(316, v6a_k, l19, v6a_k)

op1 = s.opto("OPTO1a", "VM-1", 376, VBY, lx=-4.0, ly=-8.0)
# Lamp side (left): L1 -> B, L2 -> Z
s.wire(op1["l1"][0], op1["l1"][1], op1["l1"][0] - 5, op1["l1"][1])
s.glabel("B", op1["l1"][0] - 5, op1["l1"][1], 180)
s.wire(op1["l2"][0], op1["l2"][1], op1["l2"][0] - 5, op1["l2"][1])
s.glabel("Z", op1["l2"][0] - 5, op1["l2"][1], 180)
# Photocell side (right): P1 from C18 (and on to V8B grid), P2 from C19
s.wire(r18, v6a_p, 392, v6a_p)
s.wire(392, v6a_p, 392, op1["p1"][1])
s.wire(392, op1["p1"][1], op1["p1"][0], op1["p1"][1])
s.junction(392, op1["p1"][1])
s.wire(r19, v6a_k, 392, v6a_k)
s.wire(392, v6a_k, 392, op1["p2"][1])
s.wire(392, op1["p2"][1], op1["p2"][0], op1["p2"][1])

# Route P1 -> V8B grid at y = VBY (step down from op1["p1"][1] = VBY - 2.54)
s.wire(392, op1["p1"][1], 402, op1["p1"][1])
s.wire(402, op1["p1"][1], 402, VBY)
s.wire(402, VBY, 412, VBY)
s.junction(412, VBY)
s.sym("R", "R28", "5.6M", 412, VBY - 3.81, lx=-9.8, ly=-0.8)
s.wire(412, VBY - 7.62, 412, VBY - 11)
s.glabel("D", 412, VBY - 11, 90)
s.sym("R", "R29", "1.5M", 412, VBY + 3.81, lx=-9.8, ly=-0.8)
s.gnd(412, VBY + 7.62)

v8b = s.triode("V8B", "6CG7", 434, VBY, unit=1)
s.wire(412, VBY, v8b["g"][0], VBY)
v8b_p = v8b["p"][1] - 8
s.wire(434, v8b["p"][1], 434, v8b_p)
s.junction(434, v8b_p)
s.sym("R", "R30", "47k", 434, v8b_p - 3.81)
s.wire(434, v8b_p - 7.62, 434, v8b_p - 11)
s.glabel("D", 434, v8b_p - 11, 90)
v8b_k = v8b["k"][1] + 8
s.wire(434, v8b["k"][1], 434, v8b_k)
s.junction(434, v8b_k)
s.sym("R", "R31", "47k", 434, v8b_k + 3.81)
s.gnd(434, v8b_k + 7.62)

# OPTO1b (Module VM-1 cell 2)
l20, r20 = s.series_h("C", "C20", ".002u", 456, v8b_p)
s.wire(434, v8b_p, l20, v8b_p)
l21, r21 = s.series_h("C", "C21", ".05u", 456, v8b_k)
s.wire(434, v8b_k, l21, v8b_k)

op2 = s.opto("OPTO1b", "VM-1", 494, VBY, lx=-4.0, ly=-8.0)
s.wire(op2["l1"][0], op2["l1"][1], op2["l1"][0] - 5, op2["l1"][1])
s.glabel("B", op2["l1"][0] - 5, op2["l1"][1], 180)
s.wire(op2["l2"][0], op2["l2"][1], op2["l2"][0] - 5, op2["l2"][1])
s.glabel("Z", op2["l2"][0] - 5, op2["l2"][1], 180)
s.wire(r20, v8b_p, 510, v8b_p)
s.wire(510, v8b_p, 510, op2["p1"][1])
s.wire(510, op2["p1"][1], op2["p1"][0], op2["p1"][1])
s.junction(510, op2["p1"][1])
s.wire(r21, v8b_k, 510, v8b_k)
s.wire(510, v8b_k, 510, op2["p2"][1])
s.wire(510, op2["p2"][1], op2["p2"][0], op2["p2"][1])

# Output of VM-1 cell 2 -> R32 470k -> MIX
l32, r32 = s.series_h("R", "R32", "470k", 530, op2["p1"][1])
s.wire(510, op2["p1"][1], l32, op2["p1"][1])
s.wire(r32, op2["p1"][1], 546, op2["p1"][1])
s.glabel("MIX", 546, op2["p1"][1], 0)


# ============================ ROW 2: CHANNEL 2 + V3 7199 + 7027A OUTPUT =======
Y2 = 178
s.caption(
    "Channel 2 — V6B / V5B 12AX7, Ultra High SW2, James Bass/Treble, R23 mix.",
    8, 126, 1.4,
)
CH2 = dict(
    J1="J3", J2="J4", Rsh="R14", Rin1="R12", Rin2="R13", Rg="R15",
    Va="V6B", ua=1, Rla="R16", Rka="R17",
    Cc1="C9", Vol="VR4", Cuh="C10", Swuh="SW2",
    Vb="V5B", ub=1, Rlb="R18", Rkb="R19", Ckb="C11",
    Cc2="C12", Rbas="R20", Bas="VR5", Ctop="C13", Cbot="C14", Rft="R21",
    Ctre="C15", Tre="VR6", Rlk="R22", Cft="C16",
)
tw2, wy2 = channel(Y2, CH2)

# Echo tap off Channel 2 Treble wiper
s.wire(tw2, wy2, tw2, wy2 - 12)
s.glabel("CH2_ECHO", tw2, wy2 - 12, 90)

# Route Ch2 Treble wiper below C16 (y=187.24) to y=198, then R23 470k -> MIX bus at x=306
s.wire(tw2, wy2, tw2, 198)
l23, r23 = s.series_h("R", "R23", "470k", 272, 198)
s.wire(tw2, 198, l23, 198)

GY = 172
s.wire(r23, 198, 306, 198)
s.wire(306, 198, 306, GY)
s.junction(306, GY)

# EXT. AMP. jack J5 tapping MIX node (placed above GY; MIX glabel sits cleanly above J5)
j5 = s.jack("J5", "1/4 in", 290, GY - 20, mirror=True, lx=-2.0, ly=-8.4)
s.wire(j5["tip"][0], j5["tip"][1], 306, j5["tip"][1])
s.wire(306, j5["tip"][1], 306, GY)
s.junction(306, j5["tip"][1])
s.wire(306, j5["tip"][1], 306, GY - 30)
s.glabel("MIX", 306, GY - 30, 90)
s.wire(j5["sleeve"][0], j5["sleeve"][1], 298, j5["sleeve"][1])
s.gnd(298, j5["sleeve"][1], 0)
s.text("EXT. AMP.", 272, GY - 28, 1.15)

# ---- V3 (7199) pentode driver + cathodyne phase inverter ---------------------
s.caption(
    "Driver & cathodyne PI (V3, 7199) — interlock F returns R57 // C35; R58 10k NFB.",
    316, 126, 1.4,
)
v3a = s.pentode("V3A", "7199", 338, GY, unit=1)
s.wire(306, GY, v3a["g1"][0], GY)

p3a_y = v3a["p"][1] - 14
s.wire(338, v3a["p"][1], 338, p3a_y)
s.junction(338, p3a_y)
s.sym("R", "R53", "270k", 338, p3a_y - 3.81)
s.wire(338, p3a_y - 7.62, 338, p3a_y - 11)
s.glabel("D", 338, p3a_y - 11, 90)

# Screen divider R54 470k / R55 150k + C34 .1u to cathode
g2x, g2y = v3a["g2"]
s.wire(g2x, g2y, 358, g2y)
s.junction(358, g2y)
s.sym("R", "R54", "470k", 358, g2y - 3.81)
s.wire(358, g2y - 7.62, 358, g2y - 11)
s.glabel("D", 358, g2y - 11, 90)
s.sym("R", "R55", "150k", 358, g2y + 3.81)
s.gnd(358, g2y + 7.62)

# Cathode: pin 6 -> K3A (receives C34 screen bypass and R58 10k NFB) -> R56 150 -> R57 2.2k // C35 100u 12V -> F // C36 .05u
k3a_y = v3a["k"][1] + 6
s.wire(338, v3a["k"][1], 338, k3a_y)
s.junction(338, k3a_y)
# C34 from screen (x=358, g2y) routed via x=370 clear of R55 to k3a_y
s.wire(358, g2y, 370, g2y)
s.wire(370, g2y, 370, g2y + 12)
s.sym("C", "C34", ".1u", 370, g2y + 15.81, lx=2.2, ly=-0.6)
s.wire(370, g2y + 19.62, 370, k3a_y)
s.wire(370, k3a_y, 338, k3a_y)
# R58 10k NFB arriving from left into K3A
l58, r58 = s.series_h("R", "R58", "10k", 322, k3a_y)
s.wire(r58, k3a_y, 338, k3a_y)
s.wire(l58, k3a_y, 312, k3a_y)
s.glabel("NFB", 312, k3a_y, 180)
# R56 150 Ohm -> K3AM -> R57 2.2k // C35 100u 12V -> F (with C36 .05u to gnd)
s.sym("R", "R56", "150", 338, k3a_y + 3.81, lx=-8.6, ly=-0.6)
k3am_y = k3a_y + 7.62
s.junction(338, k3am_y)
s.sym("R", "R57", "2.2k", 338, k3am_y + 3.81, lx=-9.8, ly=-0.6)
s.wire(338, k3am_y, 352, k3am_y)
s.sym("C", "C35", "100u 12V", 352, k3am_y + 3.81, lx=2.2, ly=-0.6)
f_y = k3am_y + 7.62
s.wire(338, f_y, 352, f_y)
s.junction(338, f_y)
s.wire(338, f_y, 326, f_y)
s.glabel("F", 326, f_y, 180)
s.sym("C", "C36", ".05u", 338, f_y + 3.81, lx=-9.8, ly=-0.6)
s.gnd(338, f_y + 7.62)

# ---- V3B (7199 triode cathodyne) --------------------------------------------
l37, r37 = s.series_h("C", "C37", ".02u", 386, p3a_y)
s.wire(338, p3a_y, l37, p3a_y)
s.wire(r37, p3a_y, 396, p3a_y)
s.wire(396, p3a_y, 396, GY)
s.wire(396, GY, 404, GY)
s.junction(404, GY)
s.sym("R", "R60", "3.3M", 404, GY + 3.81, lx=-9.8, ly=-0.6)
s.gnd(404, GY + 7.62)

v3b = s.triode("V3B", "7199", 426, GY, unit=2)
s.wire(404, GY, v3b["g"][0], GY)
p3b_y = v3b["p"][1] - 8
s.wire(426, v3b["p"][1], 426, p3b_y)
s.junction(426, p3b_y)
s.sym("R", "R61", "47k", 426, p3b_y - 3.81)
s.wire(426, p3b_y - 7.62, 426, p3b_y - 11)
s.glabel("C", 426, p3b_y - 11, 90)
# R59 10M from V3B plate (p3b_y) back to V3B grid (x=404, GY)
s.wire(426, p3b_y, 404, p3b_y)
s.sym("R", "R59", "10M", 404, (p3b_y + GY) / 2, lx=-9.8, ly=-0.6)
s.wire(404, p3b_y, 404, (p3b_y + GY) / 2 - 3.81)
s.wire(404, (p3b_y + GY) / 2 + 3.81, 404, GY)

k3b_y = v3b["k"][1] + 8
s.wire(426, v3b["k"][1], 426, k3b_y)
s.junction(426, k3b_y)
s.sym("R", "R62", "47k", 426, k3b_y + 3.81)
s.gnd(426, k3b_y + 7.62)

# ---- Output stage: V2, V1 (7027A push-pull, fixed bias) + OT-471 + J6 -------
s.caption(
    "Fixed-bias 7027A push-pull — grounded cathodes, screens on B (470 V), OT-471.",
    460, 126, 1.4,
)
v2 = s.pentode("V2", "7027A", 514, 152)
v1 = s.pentode("V1", "7027A", 514, 212)

# V3B plate -> C38 .05u -> R63 100k (to NBIAS) + R64 1k -> V2 grid
l38, r38 = s.series_h("C", "C38", ".05u", 450, p3b_y)
s.wire(426, p3b_y, l38, p3b_y)
s.wire(r38, p3b_y, 464, p3b_y)
s.wire(464, p3b_y, 464, 152)
s.wire(464, 152, 476, 152)
s.junction(476, 152)
s.sym("R", "R63", "100k", 476, 155.81, lx=-10.2, ly=-0.6)
s.wire(476, 159.62, 476, 166)
s.glabel("NBIAS", 476, 166, 270)
l64, r64 = s.series_h("R", "R64", "1k", 492, 152)
s.wire(476, 152, l64, 152)
s.wire(r64, 152, v2["g1"][0], 152)

# V3B cathode -> C39 .05u -> R65 100k (to NBIAS) + R66 1k -> V1 grid
l39, r39 = s.series_h("C", "C39", ".05u", 450, k3b_y)
s.wire(426, k3b_y, l39, k3b_y)
s.wire(r39, k3b_y, 464, k3b_y)
s.wire(464, k3b_y, 464, 212)
s.wire(464, 212, 476, 212)
s.junction(476, 212)
s.sym("R", "R65", "100k", 476, 208.19, lx=-10.2, ly=-0.6)
s.wire(476, 204.38, 476, 198)
s.glabel("NBIAS", 476, 198, 90)
l66, r66 = s.series_h("R", "R66", "1k", 492, 212)
s.wire(476, 212, l66, 212)
s.wire(r66, 212, v1["g1"][0], 212)

# Screens (pin 4 / 1,4) -> rail B
s.wire(v2["g2"][0], v2["g2"][1], 534, v2["g2"][1])
s.glabel("B", 534, v2["g2"][1], 0)
s.wire(v1["g2"][0], v1["g2"][1], 534, v1["g2"][1])
s.glabel("B", 534, v1["g2"][1], 0)

# Cathodes (pin 8) -> chassis ground
s.wire(514, v2["k"][1], 514, v2["k"][1] + 5)
s.gnd(514, v2["k"][1] + 5)
s.wire(514, v1["k"][1], 514, v1["k"][1] + 5)
s.gnd(514, v1["k"][1] + 5)

# Output transformer T2 (OT-471)
ot = s.ot_pp("T2", "OT-471", 574, 180, lx=-6.0, ly=-13.6)
s.wire(514, v2["p"][1], 514, 134)
s.wire(514, 134, 554, 134)
s.wire(554, 134, 554, ot["pri_a"][1])
s.wire(554, ot["pri_a"][1], ot["pri_a"][0], ot["pri_a"][1])
s.wire(514, v1["p"][1], 514, 196)
s.wire(514, 196, 554, 196)
s.wire(554, 196, 554, ot["pri_b"][1])
s.wire(554, ot["pri_b"][1], ot["pri_b"][0], ot["pri_b"][1])
s.wire(ot["ct"][0], ot["ct"][1], 558, ot["ct"][1])
s.glabel("A", 558, ot["ct"][1], 180)

# OT-471 secondary: 16 Ohm GREEN -> NFB + J6 rest contact; 8 Ohm YELLOW -> J6b; 0 Ohm BLACK -> F (interlock)
s.wire(ot["sec_h"][0], ot["sec_h"][1], 600, ot["sec_h"][1])
s.junction(594, ot["sec_h"][1])
s.wire(594, ot["sec_h"][1], 594, ot["sec_h"][1] - 12)
s.glabel("NFB", 594, ot["sec_h"][1] - 12, 90)
s.text("16Ω", 584, ot["sec_h"][1] - 3.2, 1.15)

# J6: sleeve = F, tip = speaker hot lead (socket pin 1), rest contact = 16 Ohm end.
# The source's second contact (8 Ohm tap to tip with a plug in) is drawn as J6b.
j6 = s.jack_sw("J6", "1/4 in", 640, 180, lx=3.2, ly=-10.2)
s.wire(600, ot["sec_h"][1], 612, ot["sec_h"][1])
s.wire(612, ot["sec_h"][1], 612, 180)
s.wire(612, 180, j6["norm"][0], 180)
s.wire(j6["tip"][0], j6["tip"][1], 628, j6["tip"][1])
s.wire(628, j6["tip"][1], 628, 162)
s.junction(628, 168)
s.glabel("SPEAKER", 628, 162, 90)
s.switch("J6b", "SPST", 616, 168, lx=-3.4, ly=-6.0)
s.wire(621.08, 168, 628, 168)
s.wire(610.92, 168, 608, 168)
s.glabel("T2 8Ω TAP", 608, 168, 180)
s.wire(j6["sleeve"][0], j6["sleeve"][1], 630, j6["sleeve"][1])
s.wire(630, j6["sleeve"][1], 630, 192)
s.glabel("F", 630, 192, 270)
s.text("16Ω EXT. SPKR.", 632, 164, 1.15)

s.wire(ot["sec_c"][0], ot["sec_c"][1], 594, ot["sec_c"][1])
s.wire(594, ot["sec_c"][1], 594, 192)
s.glabel("F", 594, 192, 270)
s.text("0Ω", 585, 189, 1.15)


# ============================ ROW 3: REVERB + VIBRATO OSCILLATOR ==============
RY = 278
s.caption(
    'Reverb — Echo Selector SW4a/SW4b, V7B (12AX7), V8A (6CG7), "C" Echo Unit, V4B (12AX7), Dimension.',
    8, 232, 1.4,
)

# Echo Selector 4x 470k + grounding throws SW4a (CH.2, mutes Ch1) and SW4b (CH.1, mutes Ch2)
s.glabel("CH1_ECHO", 12, RY - 10, 180)
l39, r39 = s.series_h("R", "R39", "470k", 24, RY - 10)
s.wire(12, RY - 10, l39, RY - 10)
s.wire(r39, RY - 10, 34, RY - 10)
s.junction(34, RY - 10)
s.sym("SWITCH", "SW4a", "SPST", 34, RY - 22, rot=90, lx=-11.6, ly=-0.6)
s.wire(34, RY - 10, 34, RY - 16.92)
s.gnd(34, RY - 27.08, 90)
l40, r40 = s.series_h("R", "R40", "470k", 46, RY - 10)
s.wire(34, RY - 10, l40, RY - 10)
s.wire(r40, RY - 10, 56, RY - 10)

s.glabel("CH2_ECHO", 12, RY + 10, 180)
l42, r42 = s.series_h("R", "R42", "470k", 24, RY + 10)
s.wire(12, RY + 10, l42, RY + 10)
s.wire(r42, RY + 10, 34, RY + 10)
s.junction(34, RY + 10)
s.sym("SWITCH", "SW4b", "SPST", 34, RY + 22, rot=90, lx=-11.6, ly=-0.6)
s.wire(34, RY + 10, 34, RY + 16.92)
s.gnd(34, RY + 27.08)
l41, r41 = s.series_h("R", "R41", "470k", 46, RY + 10)
s.wire(34, RY + 10, l41, RY + 10)
s.wire(r41, RY + 10, 56, RY + 10)

s.wire(56, RY - 10, 56, RY + 10)
s.junction(56, RY)

v7b = s.triode("V7B", "12AX7", 74, RY, unit=1)
s.wire(56, RY, v7b["g"][0], RY)
s.wire(74, v7b["p"][1], 74, RY - 16)
s.junction(74, RY - 16)
s.sym("R", "R43", "120k", 74, RY - 19.81)
s.wire(74, RY - 23.62, 74, RY - 27)
s.glabel("D", 74, RY - 27, 90)
s.wire(74, v7b["k"][1], 74, RY + 12)
s.shunt_rc("R44", "1k", "C27", "10u 12V", 74, RY + 12)

l28, r28 = s.series_h("C", "C28", ".005u", 92, RY - 16)
s.wire(74, RY - 16, l28, RY - 16)
s.wire(r28, RY - 16, 108, RY - 16)
s.wire(108, RY - 16, 108, RY)
s.junction(108, RY)
s.sym("R", "R45", "220k", 108, RY + 3.81, lx=-9.8, ly=-0.6)
s.gnd(108, RY + 7.62)

v8a = s.triode("V8A", "6CG7", 128, RY, unit=2)
s.wire(108, RY, v8a["g"][0], RY)
s.wire(128, v8a["p"][1], 128, RY - 16)
s.junction(128, RY - 16)
s.sym("R", "R46", "10k 2W", 128, RY - 19.81)
s.wire(128, RY - 23.62, 128, RY - 27)
s.glabel("B", 128, RY - 27, 90)
s.wire(128, v8a["k"][1], 128, RY + 12)
s.junction(128, RY + 12)
s.sym("R", "R47", "1k", 128, RY + 15.81, lx=-7.4, ly=-0.6)
s.gnd(128, RY + 19.62)
# R48 5.6M from V8A cathode to V7A grid (V7A_G)
l48, r48 = s.series_h("R", "R48", "5.6M", 146, RY + 12)
s.wire(128, RY + 12, l48, RY + 12)
s.wire(r48, RY + 12, 158, RY + 12)
s.glabel("V7A_G", 158, RY + 12, 0)

# Direct capacitive drive C29 .47u -> C30 .02u + SW5 Echo Foot Sw -> TANK1
l29, r29 = s.series_h("C", "C29", ".47u", 148, RY - 16)
s.wire(128, RY - 16, l29, RY - 16)
s.wire(r29, RY - 16, 166, RY - 16)
s.junction(166, RY - 16)
s.sym("C", "C30", ".02u", 166, RY - 12.19, lx=-8.0, ly=-0.6)
s.gnd(166, RY - 8.38)
s.wire(166, RY - 16, 182, RY - 16)
s.junction(182, RY - 16)
s.sym("SWITCH", "SW5", "SPST", 182, RY - 6, rot=90, lx=3.2, ly=-1.0)
s.wire(182, RY - 16, 182, RY - 11.08)
s.gnd(182, RY - 0.92)

tk = s.tank("TANK1", '"C" ECHO', 214, RY - 12)
s.wire(182, RY - 16, tk["in_h"][0], RY - 16)
s.wire(tk["in_h"][0], RY - 16, tk["in_h"][0], tk["in_h"][1])
s.wire(tk["in_c"][0], tk["in_c"][1], tk["in_c"][0] - 4, tk["in_c"][1])
s.gnd(tk["in_c"][0] - 4, tk["in_c"][1], 180)
s.wire(tk["out_c"][0], tk["out_c"][1], tk["out_c"][0] + 4, tk["out_c"][1])
s.gnd(tk["out_c"][0] + 4, tk["out_c"][1], 0)
s.wire(tk["out_h"][0], tk["out_h"][1], 240, tk["out_h"][1])
s.wire(240, tk["out_h"][1], 240, RY)
s.junction(240, RY)
s.sym("R", "R49", "22k", 240, RY + 3.81, lx=-8.0, ly=-0.6)
s.gnd(240, RY + 7.62)

v4b = s.triode("V4B", "12AX7", 262, RY, unit=1)
s.wire(240, RY, v4b["g"][0], RY)
s.wire(262, v4b["p"][1], 262, RY - 16)
s.junction(262, RY - 16)
s.sym("R", "R50", "270k", 262, RY - 19.81)
s.wire(262, RY - 23.62, 262, RY - 27)
s.glabel("D", 262, RY - 27, 90)
s.wire(262, v4b["k"][1], 262, RY + 12)
s.shunt_rc("R51", "3.3k", "C31", "2u 25V", 262, RY + 12)

l32r, r32r = s.series_h("C", "C32", ".001u", 280, RY - 16)
s.wire(262, RY - 16, l32r, RY - 16)
# Dimension: C32 feeds the WIPER; the clockwise end feeds R52 // C33, the other end is grounded.
s.wire(r32r, RY - 16, 288, RY - 16)
s.wire(288, RY - 16, 288, RY - 8)
s.wire(288, RY - 8, 294.92, RY - 8)
s.sym("POT", "VR9", "500k", 300, RY - 8, lx=3.0, ly=2.0, mirror="y")
s.gnd(300, RY - 4.19)
s.wire(300, RY - 11.81, 300, RY - 12.19)
s.wire(300, RY - 12.19, 310, RY - 12.19)
s.junction(310, RY - 12.19)
l52, r52 = s.series_h("R", "R52", "2.2M", 326, RY - 12.19)
s.wire(310, RY - 12.19, l52, RY - 12.19)
s.wire(310, RY - 12.19, 310, RY - 22)
l33c, r33c = s.series_h("C", "C33", "250p", 326, RY - 22)
s.wire(310, RY - 22, l33c, RY - 22)
s.wire(r33c, RY - 22, 342, RY - 22)
s.wire(342, RY - 22, 342, RY - 12.19)
s.wire(r52, RY - 12.19, 342, RY - 12.19)
s.junction(342, RY - 12.19)
s.wire(342, RY - 12.19, 350, RY - 12.19)
s.glabel("MIX", 350, RY - 12.19, 0)

# ---- Vibrato oscillator (V7A 12AX7, excluded from DC simulation) -------------
TY = 278
s.caption(
    "Vibrato oscillator (V7A, 12AX7 — excluded from DC netlist) — Intensity VR7, Speed VR8.",
    390, 232, 1.4,
)
v7a = s.triode("V7A", "12AX7", 424, TY, unit=2)
s.wire(424, v7a["k"][1], 424, TY + 12)
s.shunt_rc("R33", "3.3k", "C22", "25u 25V", 424, TY + 12)

# Plate -> VR7 500k Intensity (full track off rail B; wiper -> C23 .1u -> R37 510k -> Z -> R38 3.3M to gnd)
s.wire(424, v7a["p"][1], 424, TY - 14)
s.junction(424, TY - 14)
# Pin 1 (clockwise) at the plate: our reading, so that vibrato rises clockwise.
s.sym("POT", "VR7", "500k", 424, TY - 26, lx=-11.6, ly=-0.6, mirror="x")
s.wire(424, TY - 14, 424, TY - 22.19)
s.wire(424, TY - 29.81, 424, TY - 34)
s.glabel("B", 424, TY - 34, 90)
l23t, r23t = s.series_h("C", "C23", ".1u", 442, TY - 26)
s.wire(429.08, TY - 26, l23t, TY - 26)
l37t, r37t = s.series_h("R", "R37", "510k", 464, TY - 26)
s.wire(r23t, TY - 26, l37t, TY - 26)
s.wire(r37t, TY - 26, 482, TY - 26)
s.junction(482, TY - 26)
s.wire(482, TY - 26, 482, TY - 32)
s.glabel("Z", 482, TY - 32, 90)
s.sym("R", "R38", "3.3M", 482, TY - 22.19, lx=2.2, ly=-0.6)
s.gnd(482, TY - 18.38)

# 3-stage RC phase-shift network: C24 .05u -> R36 120k -> C25 .05u -> R35 120k -> VR8 500k -> C26 .05u -> V7A grid
l24, r24 = s.series_h("C", "C24", ".05u", 446, TY - 10)
s.wire(424, TY - 14, 434, TY - 14)
s.wire(434, TY - 14, 434, TY - 10)
s.wire(434, TY - 10, l24, TY - 10)
s.wire(r24, TY - 10, 464, TY - 10)
s.junction(464, TY - 10)
s.sym("R", "R36", "120k", 464, TY - 6.19, lx=-9.8, ly=-0.6)
s.gnd(464, TY - 2.38)

l25, r25 = s.series_h("C", "C25", ".05u", 484, TY - 10)
s.wire(464, TY - 10, l25, TY - 10)
s.wire(r25, TY - 10, 504, TY - 10)
s.junction(504, TY - 10)
s.sym("R", "R35", "120k", 504, TY - 6.19, lx=-9.8, ly=-0.6)
# VR8 Speed rheostat: wiper fed from R35, one end grounded, the other open
# Pin 1 (clockwise) at ground: our reading, so that speed rises clockwise.
s.sym("POT", "VR8", "500k", 504, TY + 6, lx=-11.6, ly=3.4, mirror="x")
s.wire(504, TY - 2.38, 504, TY)
s.wire(504, TY, 514, TY)
s.wire(514, TY, 514, TY + 6)
s.wire(514, TY + 6, 509.08, TY + 6)
s.gnd(504, TY + 9.81)

# Route C26 feedback wire cleanly below R33/C22 ground (TY + 19.62) at TY + 27
l26, r26 = s.series_h("C", "C26", ".05u", 484, TY + 27)
s.wire(504, TY - 10, 524, TY - 10)
s.wire(524, TY - 10, 524, TY + 27)
s.wire(524, TY + 27, r26, TY + 27)
s.wire(l26, TY + 27, 390, TY + 27)
s.wire(390, TY + 27, 390, TY)
s.wire(390, TY, 404, TY)
s.junction(404, TY)
s.wire(404, TY, v7a["g"][0], TY)
# V7A_G (from R48 5.6M on V8A cathode), R34 270k to gnd, SW3 Vibrato Foot Sw to gnd
s.junction(390, TY)
s.wire(390, TY, 382, TY)
s.glabel("V7A_G", 382, TY, 180)
s.sym("R", "R34", "270k", 404, TY + 3.81, lx=-9.8, ly=-0.6)
s.gnd(404, TY + 7.62)
s.junction(396, TY)
s.sym("SWITCH", "SW3", "SPST", 396, TY - 10, rot=90, lx=-10.0, ly=-0.6)
s.wire(396, TY, 396, TY - 4.92)
s.gnd(396, TY - 15.08, 90)


# ============================ ROW 4: POWER & BIAS SUPPLY, HEATERS =============
PY = 360
s.caption(
    "Power supply — PT-12-XA (800 V AC CT, 200 mA DC), V9 5AR4 (GZ34), B+ ladder, F4 bias (−44 V), 6.3 V heaters.",
    8, 326, 1.4,
)

# Mains side: 117V AC -> F1 4A -> SW7 ON-OFF -> PT primary; SW8 SPDT Ground Sw + C45 .047u 1000V
YA, YB, YG = PY - 5.08, PY + 5.08, PY + 20.0
pt = s.pt("T1", "PT-12-XA", 104, PY, lx=-7.0, ly=-13.4)
s.glabel("117V L", 10, YA, 180)
f1l, f1r = s.fuse("F1", "4A", 30, YA)
s.wire(10, YA, f1l, YA)
sw7l, sw7r = s.switch("SW7", "SPST", 64, YA, lx=-3.4, ly=-6.4)
s.wire(f1r, YA, sw7l, YA)
s.wire(sw7r, YA, pt["pri1"][0], YA)
s.glabel("117V N", 10, YB, 180)
s.wire(10, YB, pt["pri2"][0], YB)

# Ground switch SW8 (SPDT) + C45 .047u 1000V to chassis
s.gnd(26, YG)
c45l, c45r = s.series_h("C", "C45", ".047u 1000V", 36, YG)
s.wire(26, YG, c45l, YG)
s.sym("SWITCH", "SW8", "SPDT", 52, YG, lx=-3.4, ly=-6.2)
s.wire(c45r, YG, 46.92, YG)
s.wire(57.08, YG, 57.08, YA)
s.junction(57.08, YA)
s.junction(18, YB)
s.wire(18, YB, 18, YG + 8)
s.wire(18, YG + 8, 57.08, YG + 8)
s.wire(57.08, YG + 8, 57.08, YG + 4)

# PT-12-XA secondary: HTA, HTB, and STANDBY SW6 in HV CT to ground
s.wire(pt["ht_a"][0], pt["ht_a"][1], 122, pt["ht_a"][1])
s.glabel("HTA", 122, pt["ht_a"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], 122, pt["ht_b"][1])
s.glabel("HTB", 122, pt["ht_b"][1], 0)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], 124.92, pt["ht_ct"][1])
s.sym("SWITCH", "SW6", "SPST", 130, PY, lx=-3.4, ly=6.2)
s.wire(135.08, PY, 142, PY)
s.gnd(142, PY, 0)

# V9 5AR4 full-wave rectifier (unit 1 pin 4, unit 2 pin 6; cathode pin 8 -> rail A)
s.glabel("HTA", 174, PY - 22, 90)
s.wire(174, PY - 22, 174, PY - 15.62)
s.diode_tube("V9A", "5AR4", 174, PY - 8, lx=-13.6)
s.glabel("HTB", 190, PY - 22, 90)
s.wire(190, PY - 22, 190, PY - 15.62)
s.diode_tube("V9B", "5AR4", 190, PY - 8, lx=6.4)
s.wire(174, PY - 0.38, 174, PY + 8)
s.wire(190, PY - 0.38, 190, PY + 8)
s.wire(174, PY + 8, 190, PY + 8)
s.junction(182, PY + 8)
s.wire(182, PY + 8, 182, PY + 14)

# B+ ladder: A (C40 30u 600V) -> R67 1k 10W -> B (C41 40u 500V) -> R68 2.2k 10W -> C (C42 40u 500V) -> R69 22k 1W -> D (C43 40u 500V)
BY = PY + 14
s.wire(182, BY, 212, BY)
s.junction(212, BY)
s.sym("C", "C40", "30u 600V", 212, BY + 3.81, lx=2.2, ly=-0.6)
s.gnd(212, BY + 7.62)
s.wire(212, BY, 212, BY - 6)
s.glabel("A", 212, BY - 6, 90)

l67, r67 = s.series_h("R", "R67", "1k 10W", 238, BY)
s.wire(212, BY, l67, BY)
s.wire(r67, BY, 264, BY)
s.junction(264, BY)
s.sym("C", "C41", "40u 500V", 264, BY + 3.81, lx=2.2, ly=-0.6)
s.gnd(264, BY + 7.62)
s.wire(264, BY, 264, BY - 6)
s.glabel("B", 264, BY - 6, 90)

l68, r68 = s.series_h("R", "R68", "2.2k 10W", 290, BY)
s.wire(264, BY, l68, BY)
s.wire(r68, BY, 316, BY)
s.junction(316, BY)
s.sym("C", "C42", "40u 500V", 316, BY + 3.81, lx=2.2, ly=-0.6)
s.gnd(316, BY + 7.62)
s.wire(316, BY, 316, BY - 6)
s.glabel("C", 316, BY - 6, 90)

l69, r69 = s.series_h("R", "R69", "22k 1W", 342, BY)
s.wire(316, BY, l69, BY)
s.wire(r69, BY, 368, BY)
s.junction(368, BY)
s.sym("C", "C43", "40u 500V", 368, BY + 3.81, lx=2.2, ly=-0.6)
s.gnd(368, BY + 7.62)
s.wire(368, BY, 368, BY - 6)
s.glabel("D", 368, BY - 6, 90)

# Fixed-bias supply off HTB (pin 6 side): R70 100k 2W -> R71 56k to gnd -> D1 F4 (K left, A right) -> C44 100u 100V + R72 39k -> NBIAS
NBY = PY + 6
s.glabel("HTB", 400, NBY, 180)
l70, r70 = s.series_h("R", "R70", "100k 2W", 418, NBY)
s.wire(400, NBY, l70, NBY)
s.wire(r70, NBY, 434, NBY)
s.junction(434, NBY)
s.sym("R", "R71", "56k", 434, NBY + 3.81, lx=-8.4, ly=-0.6)
s.gnd(434, NBY + 7.62)
# D1 F4 at rot=180: cathode (pin 2, bar) on LEFT toward AC feed R70/R71, anode (pin 1) on RIGHT toward −44 V rail
s.sym("DIODE_SS", "D1", "F4", 452, NBY, rot=180, lx=-2.0, ly=-6.4)
s.wire(434, NBY, 446.92, NBY)
s.wire(457.08, NBY, 472, NBY)
s.junction(472, NBY)
s.sym("C", "C44", "100u 100V", 472, NBY + 3.81, lx=-13.8, ly=-0.6)
s.gnd(472, NBY + 7.62)
s.wire(472, NBY, 488, NBY)
s.junction(488, NBY)
s.sym("R", "R72", "39k", 488, NBY + 3.81, lx=2.2, ly=-0.6)
s.gnd(488, NBY + 7.62)
s.wire(488, NBY, 502, NBY)
s.glabel("NBIAS", 502, NBY, 0)

# 6.3 V heaters: PL1 #1847, PL2 #1847, VR10 100 Ohm Hum Control (wiper to ground)
HY = PY + 6
s.glabel("HTR A", 538, HY - 14, 90)
s.wire(538, HY - 14, 538, HY - 10)
s.wire(538, HY - 10, 586, HY - 10)
s.junction(538, HY - 10)
s.junction(560, HY - 10)
s.wire(538, HY - 10, 538, HY - 5.08)
s.lamp("PL1", "#1847", 538, HY)
s.wire(538, HY + 5.08, 538, HY + 10)
s.wire(560, HY - 10, 560, HY - 5.08)
s.lamp("PL2", "#1847", 560, HY)
s.wire(560, HY + 5.08, 560, HY + 10)
s.wire(586, HY - 10, 586, HY - 3.81)
s.sym("POT", "VR10", "100", 586, HY, lx=6.0, ly=-6.4)
s.wire(586, HY + 3.81, 586, HY + 10)
s.wire(591.08, HY, 598, HY)
s.gnd(598, HY, 0)
s.wire(538, HY + 10, 586, HY + 10)
s.junction(560, HY + 10)
s.wire(538, HY + 10, 538, HY + 14)
s.glabel("HTR B", 538, HY + 14, 270)

s.write(OUT)
print(f"wrote {OUT}")
