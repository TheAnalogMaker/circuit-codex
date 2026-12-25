#!/usr/bin/env python3
"""Generate amps/s6424/schematic.kicad_sch from the stage-template library.

Values, reference designators, pin numbers and DC voltages per the
factory drawing titled "Supro Model S6424" (see amps/s6424/meta.yaml).

Redrawn from circuit facts — never a trace of a factory drawing.

RAILS:
  BP1 = 352 V (5Y3 reservoir C22c, T1 output-transformer primary CT)
  BP2 = 350 V (6973 screen node C22b, below R40 1 kOhm 1 W)
  B1  = 290 V (preamp, inverter and tremolo rail C22a, below R39 15 kOhm)

FACTORY DESIGNATORS:
  R1–R40 (including pots R14, R22, R25–R28), C1–C25 (filter can C22a/b/c),
  J1–J5, SW1 (SW-1), SW2 (SW-2), T1 (6487 OT), T2 (3693 PT), V1–V6.
  F1 (2 A fuse) and PL1 (neon pilot) are assigned sequential refs for the
  two unmarked mains-side symbols drawn on the factory sheet.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "s6424" / "schematic.kicad_sch"
s = Sch()


def input_pair(y: float, jh_ref: str, jl_ref: str, cin_ref: str, rmx_ref: str,
               rleak_ref: str, rgs_ref: str) -> float:
    """Draw one channel's HIGH (unswitched) + LOW (switched, normalling shunt
    tied to grounded sleeve) input pair, mixing into a grid bus with a 470 kOhm
    leak and 2.2 kOhm grid stopper. Returns the right-hand x of the grid stopper."""
    y_hi = y - 10
    y_lo = y + 10
    # HIGH jack (unswitched, contacts facing right via mirror=True)
    jh = s.jack(jh_ref, "1/4 in", 10, y_hi + 2.54, mirror=True, lx=-6.0, ly=-6.4)
    s.text("HIGH", 2, y_hi + 7.2, 1.2)
    s.wire(jh["sleeve"][0], jh["sleeve"][1], 20, jh["sleeve"][1])
    s.gnd(20, jh["sleeve"][1], 0)
    l, r = s.series_h("C", cin_ref, ".005u", 32, y_hi)
    s.wire(jh["tip"][0], jh["tip"][1], l, y_hi)
    s.wire(r, y_hi, 46, y_hi)

    # LOW jack (switched: normalling contact tied to sleeve and grounded)
    jl = s.jack_sw(jl_ref, "1/4 in", 10, y_lo + 2.54, mirror=True, lx=-6.0, ly=5.6)
    s.text("LOW", 2, y_lo + 11.2, 1.2)
    s.wire(jl["norm"][0], jl["norm"][1], 20, jl["norm"][1])
    s.wire(jl["sleeve"][0], jl["sleeve"][1], 20, jl["sleeve"][1])
    s.wire(20, jl["norm"][1], 20, jl["sleeve"][1])
    s.junction(20, jl["sleeve"][1])
    s.gnd(20, jl["sleeve"][1], 0)
    l, r = s.series_h("R", rmx_ref, "100k", 32, y_lo)
    s.wire(jl["tip"][0], jl["tip"][1], l, y_lo)
    s.wire(r, y_lo, 46, y_lo)

    # Vertical summing bus, 470k grid leak to ground, 2.2k grid stopper right
    s.wire(46, y_hi, 46, y_lo)
    s.junction(46, y)
    s.junction(46, y_lo)
    s.sym("R", rleak_ref, "470k", 46, y_lo + 7.62, lx=2.4, ly=-0.8)
    s.wire(46, y_lo, 46, y_lo + 3.81)
    s.gnd(46, y_lo + 11.43)

    lg, rg = s.series_h("R", rgs_ref, "2.2k", 56, y)
    s.wire(46, y, lg, y)
    return rg


def vol_tone(x_vol: float, y_top: float, vol_ref: str, bright_ref: str,
             tone_ref: str, tcap_ref: str, mix_ref: str, y_mix: float,
             x_mix: float) -> None:
    """Draw one channel's Volume (500k + 500p bright cap top-to-wiper),
    independent Tone divider (500k over .0033u to GND), and 270k mixing
    resistor into the shared mixer bus at (x_mix, y_mix)."""
    # Volume pot (top at y_top, wiper at y_top + 3.81, bottom grounded)
    s.sym("POT", vol_ref, "500k", x_vol, y_top + 3.81, lx=-10.2, ly=0.8)
    s.junction(x_vol, y_top)
    s.gnd(x_vol, y_top + 7.62)
    wy = y_top + 3.81
    wx = x_vol + 5.08

    # Bright cap (500p) from Volume top to Volume wiper, routed cleanly above wiper
    s.wire(x_vol, y_top, x_vol + 14, y_top)
    s.wire(x_vol + 14, y_top, x_vol + 14, y_top - 4)
    l, r = s.series_h("C", bright_ref, "500p", x_vol + 18, y_top - 4)
    s.wire(x_vol + 14, y_top - 4, l, y_top - 4)
    s.wire(r, y_top - 4, x_vol + 24, y_top - 4)
    s.wire(x_vol + 24, y_top - 4, x_vol + 24, wy)
    s.wire(wx, wy, x_vol + 24, wy)
    s.junction(x_vol + 24, wy)

    # Independent three-terminal Tone pot (top fed from Volume wiper)
    x_tone = x_vol + 34
    s.wire(x_vol + 24, wy, x_tone, wy)
    s.sym("POT", tone_ref, "500k", x_tone, wy + 3.81, lx=-10.2, ly=0.8)
    # Tone bottom -> .0033u -> GND
    s.wire(x_tone, wy + 7.62, x_tone, wy + 10)
    s.sym("C", tcap_ref, ".0033u", x_tone, wy + 13.81, lx=2.4, ly=-0.8)
    s.gnd(x_tone, wy + 17.62)

    # Tone wiper -> 270k mixing resistor -> mixer bus
    twx = x_tone + 5.08
    twy = wy + 3.81
    lm, rm = s.series_h("R", mix_ref, "270k", x_tone + 15, twy)
    s.wire(twx, twy, lm, twy)
    s.wire(rm, twy, x_mix, twy)
    s.wire(x_mix, twy, x_mix, y_mix)


# ============================ CHANNEL 1 (V1A, pins 6/7/8) ============
Y1 = 56
s.caption(
    "Channel 1 — HIGH/LOW inputs, V1A (12AX7 pins 6/7/8, unbypassed 2.2 kOhm cathode), "
    "independent Volume and Tone.",
    8, 22, 1.5,
)
rg1 = input_pair(Y1, "J1", "J2", "C1", "R1", "R2", "R3")
v1a = s.triode("V1A", "12AX7", 74, Y1, unit=1)
s.wire(rg1, Y1, v1a["g"][0], Y1)

# V1A plate -> R5 (270k) -> BC1 (C2 .05u to GND) -> R6 (100k) -> B1
p1a = Y1 - 14
s.wire(74, v1a["p"][1], 74, p1a)
s.junction(74, p1a)
s.sym("R", "R5", "270k", 74, p1a - 3.81, lx=-9.6, ly=-0.6)
s.wire(74, p1a - 7.62, 74, p1a - 12)
s.junction(74, p1a - 12)
s.sym("R", "R6", "100k", 74, p1a - 15.81, lx=-9.6, ly=-0.6)
s.wire(74, p1a - 19.62, 74, p1a - 20)
s.glabel("B1", 74, p1a - 20, 90)
s.wire(74, p1a - 12, 88, p1a - 12)
s.sym("C", "C2", ".05u", 88, p1a - 8.19, lx=2.4, ly=-0.8)
s.gnd(88, p1a - 4.38)

# V1A cathode (unbypassed R4 2.2k)
s.wire(74, v1a["k"][1], 74, Y1 + 10)
s.sym("R", "R4", "2.2k", 74, Y1 + 13.81, lx=2.4, ly=-0.8)
s.gnd(74, Y1 + 17.62)

# C11 (.005u) -> Ch. 1 Volume (R25) + Tone (R27, C15) -> R29 -> Mixer
MIXX = 204
MIXY = 74
l, r = s.series_h("C", "C11", ".005u", 118, p1a)
s.wire(74, p1a, l, p1a)
s.wire(r, p1a, 144, p1a)
vol_tone(144, p1a, "R25", "C12", "R27", "C15", "R29", MIXY, MIXX)
s.text("VOL 1", 132, p1a + 10.4, 1.2)
s.text("TONE 1", 166, p1a + 14.2, 1.2)

# ============================ CHANNEL 2 (V1B, pins 1/2/3) ============
Y2 = 132
s.caption(
    "Channel 2 — tremolo-modulated via shared cathode node C (R9 1.5 kOhm || C4 35 uF), "
    "double high-pass LFO filter (C13/R24/C14), independent Volume and Tone.",
    8, 92, 1.5,
)
rg2 = input_pair(Y2, "J3", "J4", "C5", "R12", "R11", "R10")
v1b = s.triode("V1B", "12AX7", 74, Y2, unit=2)
s.wire(rg2, Y2, v1b["g"][0], Y2)

# V1B plate -> R7 (270k) -> BC2 (C3 .05u to GND) -> R8 (100k) -> B1
p1b = Y2 - 14
s.wire(74, v1b["p"][1], 74, p1b)
s.junction(74, p1b)
s.sym("R", "R7", "270k", 74, p1b - 3.81, lx=-9.6, ly=-0.6)
s.wire(74, p1b - 7.62, 74, p1b - 12)
s.junction(74, p1b - 12)
s.sym("R", "R8", "100k", 74, p1b - 15.81, lx=-9.6, ly=-0.6)
s.wire(74, p1b - 19.62, 74, p1b - 20)
s.glabel("B1", 74, p1b - 20, 90)
s.wire(74, p1b - 12, 88, p1b - 12)
s.sym("C", "C3", ".05u", 88, p1b - 8.19, lx=2.4, ly=-0.8)
s.gnd(88, p1b - 4.38)

# V1B cathode: shared node C with V3B cathode, R9 (1.5k) || C4 (35u)
k1b = Y2 + 12
s.wire(74, v1b["k"][1], 74, k1b)
s.junction(74, k1b)
s.wire(74, k1b, 62, k1b)
s.glabel("C", 62, k1b, 180)
s.shunt_rc("R9", "1.5k", "C4", "35u", 74, k1b, dx=10.16)

# Double high-pass LFO filter: C13 (.005u) -> R24 (270k to GND) -> C14 (.005u)
l1, r1 = s.series_h("C", "C13", ".005u", 104, p1b)
s.wire(74, p1b, l1, p1b)
s.wire(r1, p1b, 114, p1b)
s.junction(114, p1b)
s.sym("R", "R24", "270k", 114, p1b + 3.81, lx=2.4, ly=-0.8)
s.gnd(114, p1b + 7.62)
l2, r2 = s.series_h("C", "C14", ".005u", 128, p1b)
s.wire(114, p1b, l2, p1b)
s.wire(r2, p1b, 144, p1b)

vol_tone(144, p1b, "R26", "C16", "R28", "C25", "R30", MIXY, MIXX)
s.text("VOL 2", 132, p1b + 10.4, 1.2)
s.text("TONE 2", 166, p1b + 14.2, 1.2)

# ============================ MIXER & PARAPHASE PI (V2) ==============
s.caption(
    "Paraphase inverter — V2A (1/2/3) drives V4; V2B (6/7/8, 3.9 kOhm) taps R35/R36 to drive V5.",
    218, 22, 1.5,
)
s.junction(MIXX, MIXY)
s.wire(MIXX, MIXY, 214, MIXY)
s.junction(214, MIXY)
s.sym("C", "C17", "500p", 214, MIXY + 3.81, lx=-9.8, ly=-0.6)
s.gnd(214, MIXY + 7.62)

# V2A (driver, pins 1/2/3 = unit 2)
v2a = s.triode("V2A", "12AX7", 236, MIXY, unit=2)
s.wire(214, MIXY, v2a["g"][0], MIXY)
p2a = MIXY - 14
s.wire(236, v2a["p"][1], 236, p2a)
s.junction(236, p2a)
s.sym("R", "R33", "270k", 236, p2a - 3.81, lx=-9.6, ly=-0.6)
s.wire(236, p2a - 7.62, 236, p2a - 12)
s.glabel("B1", 236, p2a - 12, 90)
k2a = MIXY + 12
s.wire(236, v2a["k"][1], 236, k2a)
s.shunt_rc("R31", "2.2k", "C18", ".05u", 236, k2a, dx=10.16)

# V2B (inverter, pins 6/7/8 = unit 1)
Y2B = 148
v2b = s.triode("V2B", "12AX7", 236, Y2B, unit=1)
p2b = Y2B - 14
s.wire(236, v2b["p"][1], 236, p2b)
s.junction(236, p2b)
s.sym("R", "R34", "270k", 236, p2b - 3.81, lx=-9.6, ly=-0.6)
s.wire(236, p2b - 7.62, 236, p2b - 12)
s.glabel("B1", 236, p2b - 12, 90)
s.wire(236, v2b["k"][1], 236, Y2B + 10)
s.sym("R", "R32", "3.9k", 236, Y2B + 13.81, lx=2.4, ly=-0.8)
s.gnd(236, Y2B + 17.62)

# ============================ OUTPUT STAGE (V4, V5 6973, T1 6487) ====
s.caption(
    "Output stage — V4/V5 (6973) push-pull on shared R38 (250 Ohm 7 W) || C21 (35 uF), "
    "screens on BP2, T1 (6487) into 12-inch 8 Ohm speaker (no NFB).",
    316, 22, 1.5,
)
v4 = s.pentode("V4", "6973", 326, p2a)
v5 = s.pentode("V5", "6973", 326, p2b)

# V2A plate -> C19 (.01u) -> V4 grid, tapped by paraphase divider R35 (270k) / R36 (12k)
l, r = s.series_h("C", "C19", ".01u", 268, p2a)
s.wire(236, p2a, l, p2a)
s.wire(r, p2a, v4["g1"][0], p2a)

# Paraphase divider at x=292 (cleanly between C19 and V4, zero wire crossings)
s.junction(292, p2a)
s.wire(292, p2a, 292, p2a + 14)
s.sym("R", "R35", "270k", 292, p2a + 17.81, lx=2.4, ly=-0.8)
s.wire(292, p2a + 21.62, 292, 96)
s.junction(292, 96)
s.sym("R", "R36", "12k", 292, 99.81, lx=2.4, ly=-0.8)
s.gnd(292, 103.62)
# Divider tap (292, 96) -> horizontal left to x=216 -> down to V2B grid (y=148)
s.wire(292, 96, 266, 96)
s.wire(266, 96, 266, 112)
s.wire(266, 112, 216, 112)
s.wire(216, 112, 216, Y2B)
s.wire(216, Y2B, v2b["g"][0], Y2B)

# V2B plate -> C20 (.01u) -> R37 (470k to GND) -> V5 grid
l, r = s.series_h("C", "C20", ".01u", 268, p2b)
s.wire(236, p2b, l, p2b)
s.wire(r, p2b, v5["g1"][0], p2b)
s.junction(298, p2b)
s.sym("R", "R37", "470k", 298, p2b + 3.81, lx=2.4, ly=-0.8)
s.gnd(298, p2b + 7.62)

# Screens -> BP2
s.wire(v4["g2"][0], v4["g2"][1], 344, v4["g2"][1])
s.glabel("BP2", 344, v4["g2"][1], 0)
s.wire(v5["g2"][0], v5["g2"][1], 344, v5["g2"][1])
s.glabel("BP2", 344, v5["g2"][1], 0)

# Shared cathode KOUT -> R38 (250 7W) || C21 (35u) -> GND
s.wire(326, v4["k"][1], 326, p2a + 14)
s.glabel("KOUT", 326, p2a + 14, 270)
s.wire(326, v5["k"][1], 326, p2b + 14)
s.glabel("KOUT", 326, p2b + 14, 270)

s.glabel("KOUT", 308, 168, 180)
s.wire(308, 168, 326, 168)
s.shunt_rc("R38", "250 7W", "C21", "35u", 326, 168, dx=12.7)

# Output transformer T1 (Valco 6487)
ot = s.ot_pp("T1", "6487", 386, 98, lx=-6.35, ly=-13.0)
s.wire(326, v4["p"][1], 326, 40)
s.wire(326, 40, 366, 40)
s.wire(366, 40, 366, ot["pri_a"][1])
s.wire(366, ot["pri_a"][1], ot["pri_a"][0], ot["pri_a"][1])

s.wire(326, v5["p"][1], 326, 118)
s.wire(326, 118, 366, 118)
s.wire(366, 118, 366, ot["pri_b"][1])
s.wire(366, ot["pri_b"][1], ot["pri_b"][0], ot["pri_b"][1])

s.wire(ot["ct"][0], ot["ct"][1], 369, ot["ct"][1])
s.glabel("BP1", 369, ot["ct"][1], 180)

s.wire(ot["sec_h"][0], ot["sec_h"][1], 404, ot["sec_h"][1])
s.glabel("SPK_1", 404, ot["sec_h"][1], 0)
s.wire(ot["sec_c"][0], ot["sec_c"][1], 404, ot["sec_c"][1])
s.glabel("SPK_2", 404, ot["sec_c"][1], 0)
s.text('550-29 12" 8 Ohm', 392, 112, 1.2)
s.text("SPEAKER (no gnd)", 392, 115.2, 1.2)

# ============================ ROW 2A: TREMOLO (V3A, V3B) =============
YT = 224
s.caption(
    "Tremolo — V3A (pins 6/7/8) phase-shift oscillator (excluded from DC netlist), "
    "insulated footswitch jack J5 + SW2, Intensity R22, and cathode follower V3B (pins 1/2/3) onto node C.",
    8, 190, 1.5,
)
# Phase-shift ladder left of V3A (x=96)
v3a = s.triode("V3A", "12AX7", 104, YT, unit=1)
pt3a = YT - 16
s.wire(104, v3a["p"][1], 104, pt3a)
s.junction(104, pt3a)
s.sym("R", "R19", "270k", 104, pt3a - 3.81, lx=2.4, ly=-0.8)
s.wire(104, pt3a - 7.62, 104, pt3a - 11)
s.glabel("B1", 104, pt3a - 11, 90)

# Feedback from V3A plate -> C6 (.03u) -> ladder node 1 (x=22)
l, r = s.series_h("C", "C6", ".03u", 62, pt3a)
s.wire(r, pt3a, 104, pt3a)
s.wire(l, pt3a, 22, pt3a)
s.wire(22, pt3a, 22, YT)
s.junction(22, YT)

# Speed leg: R13 (100k) -> R14 (500k SPEED, wiper tied to bottom lug and GND)
s.sym("R", "R13", "100k", 22, YT + 3.81, lx=-9.6, ly=-0.6)
s.wire(22, YT + 7.62, 22, YT + 12)
s.sym("POT", "R14", "500k", 22, YT + 15.81, lx=-10.2, ly=0.6)
s.wire(22 + 5.08, YT + 15.81, 30, YT + 15.81)
s.wire(30, YT + 15.81, 30, YT + 19.62)
s.wire(22, YT + 19.62, 30, YT + 19.62)
s.junction(22, YT + 19.62)
s.gnd(22, YT + 19.62)
s.text("SPEED", 10, YT + 25.0, 1.2)

# C7 (.02u) -> R15 (1M to GND) -> C8 (.01u) -> R17 (1.5M to GND) -> R16 (2.2k) -> V3A.g
l, r = s.series_h("C", "C7", ".02u", 36, YT)
s.wire(22, YT, l, YT)
s.wire(r, YT, 48, YT)
s.junction(48, YT)
s.sym("R", "R15", "1M", 48, YT + 3.81, lx=2.4, ly=-0.8)
s.gnd(48, YT + 7.62)

l, r = s.series_h("C", "C8", ".01u", 62, YT)
s.wire(48, YT, l, YT)
s.wire(r, YT, 74, YT)
s.junction(74, YT)
s.sym("R", "R17", "1.5M", 74, YT + 3.81, lx=2.4, ly=-0.8)
s.gnd(74, YT + 7.62)

l, r = s.series_h("R", "R16", "2.2k", 86, YT)
s.wire(74, YT, l, YT)
s.wire(r, YT, v3a["g"][0], YT)

# V3A cathode R18 (1k -> GND)
s.wire(104, v3a["k"][1], 104, YT + 11)
s.sym("R", "R18", "1k", 104, YT + 14.81, lx=2.4, ly=-0.8)
s.gnd(104, YT + 18.62)

# Tremolo output chain: V3A plate -> C9 (.005u) -> R20 (1M) -> node (C24 .02u to GND)
# -> J5 insulated closed-circuit footswitch jack (sleeve+norm on R20/C24 node; tip -> SW2)
# -> R23 (2.2M) -> NTI (C10 .05u, R22 500k INTENSITY, R21 2.2k) -> V3B grid
l, r = s.series_h("C", "C9", ".005u", 122, pt3a)
s.wire(104, pt3a, l, pt3a)
l2, r2 = s.series_h("R", "R20", "1M", 138, pt3a)
s.wire(r, pt3a, l2, pt3a)
s.wire(r2, pt3a, 150, pt3a)
s.junction(150, pt3a)
# C24 (.02u) to GND at R20/J5 node
s.sym("C", "C24", ".02u", 150, pt3a + 5.81, lx=-9.8, ly=-0.6)
s.wire(150, pt3a, 150, pt3a + 2)
s.gnd(150, pt3a + 9.62)

# Insulated J5 (TREMOLO FOOT SWITCH): contacts face left; norm & sleeve tied to (150, pt3a)
j5 = s.jack_sw("J5", "1/4 in", 164, pt3a - 2.54, lx=3.0, ly=-7.2)
s.text("TREMOLO FT SW (insulated)", 152, pt3a - 11.8, 1.2)
s.wire(150, pt3a, j5["sleeve"][0], pt3a)
s.junction(j5["sleeve"][0], pt3a)
s.wire(j5["sleeve"][0], pt3a, j5["norm"][0], j5["norm"][1])
# J5 tip -> up-right and down cleanly to SW2 (y = YT)
s.wire(j5["tip"][0], j5["tip"][1], 155, j5["tip"][1])
s.wire(155, j5["tip"][1], 155, pt3a - 9)
s.wire(155, pt3a - 9, 178, pt3a - 9)
s.wire(178, pt3a - 9, 178, YT)

# SW2 (SPST) -> R23 (2.2M) -> NTI (x=214, YT)
swl, swr = s.switch("SW2", "SPST", 186, YT)
s.wire(178, YT, swl, YT)
l3, r3 = s.series_h("R", "R23", "2.2M", 202, YT)
s.wire(swr, YT, l3, YT)
s.wire(r3, YT, 214, YT)
s.junction(214, YT)

# Intensity node NTI: R22 (500k rheostat, wiper tied to grounded bottom lug) || C10 (.05u)
s.sym("POT", "R22", "500k", 214, YT + 7.62, lx=-10.2, ly=0.6)
s.wire(214, YT, 214, YT + 3.81)
s.wire(214 + 5.08, YT + 7.62, 222, YT + 7.62)
s.wire(222, YT + 7.62, 222, YT + 11.43)
s.wire(214, YT + 11.43, 222, YT + 11.43)
s.junction(214, YT + 11.43)
s.gnd(214, YT + 11.43)
s.text("INTENSITY", 202, YT + 17.6, 1.2)

s.wire(214, YT, 228, YT)
s.junction(228, YT)
s.sym("C", "C10", ".05u", 228, YT + 7.62, lx=2.4, ly=-0.8)
s.wire(228, YT, 228, YT + 3.81)
s.gnd(228, YT + 11.43)

# R21 (2.2k) -> V3B grid (pins 1/2/3 = unit 2)
l4, r4 = s.series_h("R", "R21", "2.2k", 242, YT)
s.wire(228, YT, l4, YT)
v3b = s.triode("V3B", "12AX7", 260, YT, unit=2)
s.wire(r4, YT, v3b["g"][0], YT)
s.wire(260, v3b["p"][1], 260, YT - 12)
s.glabel("B1", 260, YT - 12, 90)
s.wire(260, v3b["k"][1], 260, YT + 12)
s.glabel("C", 260, YT + 12, 270)

# ============================ ROW 2B: POWER SUPPLY (T2 3693, V6 5Y3) =
YP = 216
s.caption(
    "Power supply — T2 (3693), SW1, 2 A fuse, neon pilot, C23 (.01 uF), "
    "V6 (5Y3GT) and filter can C22a/b/c (rails BP1, BP2, B1).",
    284, 190, 1.5,
)
pt = s.pt("T2", "3693", 334, YP, lx=-6.35, ly=-13.2, heater_ct="internal")
s.text("6.3 V (CT gnd)", 336, YP + 16.5, 1.1)

# Mains primary: AC_L -> SW1 -> PL1.hi & T2.pri1; AC_N -> F1 (2A) -> C23 (.01u gnd) -> PL1.lo & T2.pri2
sw1_l, sw1_r = s.switch("SW1", "SPST", 298, pt["pri1"][1])
s.wire(288, pt["pri1"][1], sw1_l, pt["pri1"][1])
s.glabel("AC_L", 288, pt["pri1"][1], 180)
s.wire(sw1_r, pt["pri1"][1], pt["pri1"][0], pt["pri1"][1])

f1_l, f1_r = s.fuse("F1", "2A", 298, pt["pri2"][1])
s.wire(288, pt["pri2"][1], f1_l, pt["pri2"][1])
s.glabel("AC_N", 288, pt["pri2"][1], 180)
s.wire(f1_r, pt["pri2"][1], pt["pri2"][0], pt["pri2"][1])

# Neon pilot lamp PL1 across T2 primary behind SW1 and F1
pl1 = s.lamp("PL1", "neon", 316, YP, lx=-10.2, ly=-0.6)
s.junction(316, pt["pri1"][1])
s.junction(316, pt["pri2"][1])
s.wire(316, pt["pri1"][1], pl1["hi"][0], pl1["hi"][1])
s.wire(316, pt["pri2"][1], pl1["lo"][0], pl1["lo"][1])

# C23 (.01u) line-to-chassis capacitor from transformer side of F1 to GND
s.junction(308, pt["pri2"][1])
s.sym("C", "C23", ".01u", 308, pt["pri2"][1] + 7.62, lx=-8.8, ly=-0.6)
s.wire(308, pt["pri2"][1], 308, pt["pri2"][1] + 3.81)
s.gnd(308, pt["pri2"][1] + 11.43)

# HT secondary -> 5Y3GT (V6A/V6B)
s.wire(pt["ht_a"][0], pt["ht_a"][1], 350, pt["ht_a"][1])
s.glabel("HT_A", 350, pt["ht_a"][1], 0)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], 350, pt["ht_ct"][1])
s.gnd(350, pt["ht_ct"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], 350, pt["ht_b"][1])
s.glabel("HT_B", 350, pt["ht_b"][1], 0)

s.glabel("HT_B", 374, 198, 90)
s.wire(374, 198, 374, 204.76)
s.diode_tube("V6A", "5Y3GT", 374, 212.38, lx=-13.6)
s.glabel("HT_A", 390, 198, 90)
s.wire(390, 198, 390, 204.76)
s.diode_tube("V6B", "5Y3GT", 390, 212.38, lx=6.4)
s.wire(374, 220, 374, 228)
s.wire(390, 220, 390, 228)
s.wire(374, 228, 390, 228)
s.junction(382, 228)
s.wire(382, 228, 382, 238)

# Filter ladder: BP1 (C22c 20u) -> R40 (1k 1W) -> BP2 (C22b 10u) -> R39 (15k) -> B1 (C22a 10u)
YRAIL = 238
s.junction(382, YRAIL)
s.sym("C", "C22c", "20u", 382, YRAIL + 3.81, lx=2.4, ly=-0.8)
s.gnd(382, YRAIL + 7.62)
s.wire(382, YRAIL, 370, YRAIL)
s.glabel("BP1", 370, YRAIL, 180)

l, r = s.series_h("R", "R40", "1k 1W", 398, YRAIL)
s.wire(382, YRAIL, l, YRAIL)
s.wire(r, YRAIL, 414, YRAIL)
s.junction(414, YRAIL)
s.sym("C", "C22b", "10u", 414, YRAIL + 3.81, lx=2.4, ly=-0.8)
s.gnd(414, YRAIL + 7.62)
s.wire(414, YRAIL, 414, YRAIL - 6)
s.glabel("BP2", 414, YRAIL - 6, 90)

l, r = s.series_h("R", "R39", "15k", 430, YRAIL)
s.wire(414, YRAIL, l, YRAIL)
s.wire(r, YRAIL, 444, YRAIL)
s.junction(444, YRAIL)
s.sym("C", "C22a", "10u", 444, YRAIL + 3.81, lx=2.4, ly=-0.8)
s.gnd(444, YRAIL + 7.62)
s.wire(444, YRAIL, 452, YRAIL)
s.glabel("B1", 452, YRAIL, 0)

# ============================ NOTES BAND =============================
s.note(
    "Source: Valco factory schematic 'Supro Model S6424' (no date, pot tapers, "
    "resistor tolerances or meter-loading note). Factory sequential designators "
    "R1-R40, C1-C25, J1-J5, SW1 (SW-1), SW2 (SW-2), T1 (6487 OT), T2 (3693 PT) "
    "and V1-V6 are preserved; multi-section filter can C22A/B/C uses lowercase "
    "suffixes (C22a-C22c) and unmarked mains parts take F1 (2 A) and PL1 (neon)."
)
s.note(
    "Rails: BP1 = 352 V (reservoir C22c and T1 primary CT; plates printed 350 V), "
    "BP2 = 350 V (6973 screens C22b), B1 = 290 V (preamp, inverter and tremolo C22a). "
    "The 6.3 V heater winding on T2 has its centre tap grounded to chassis (unlike the "
    "Valco 6161, which elevates it to the 6973 cathode); heater runs and 5 V filament "
    "leads are not wired here."
)
s.note(
    "Tremolo: V3A (pins 6/7/8, printed 140 V plate / 0.6 V cathode) is a running "
    "phase-shift oscillator excluded from DC simulation. V3B (pins 1/2/3) is DC-coupled "
    "onto V1B's cathode (node C, R9 1.5 kOhm || C4 35 uF, printed 2.4 V) and is simulated. "
    "SW2's other position is a bare contact on the factory drawing. "
    "Redrawn from circuit facts — never a trace."
)

s.write(OUT)
print(f"wrote {OUT}")
