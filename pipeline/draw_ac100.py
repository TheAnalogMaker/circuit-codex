#!/usr/bin/env python3
"""Generate amps/ac100/schematic.kicad_sch from the stage-template library.

Values per JMI factory drawing OS/036 ("AC 100/2 AMPLIFIER", Issue 4,
3 September 1965) — see amps/ac100/meta.yaml. Redrawn from
circuit facts; never a trace of a published drawing.

Sheet reads left to right:
  Top row: Switched inputs (Jack A high, Jack B padded) -> V1A (ECC82, only
           half drawn on OS/036) -> RV1 Volume -> V2A (ECC83) -> direct-coupled
           V2B cathode follower -> Vox Top Boost Treble/Bass network (RV3 Bass
           as a 3-terminal divider) -> V3 (ECC82) self-balancing paraphase phase
           inverter (R19/R20/C13) -> 4x EL34 with 100 Ohm anode stoppers
           (R26-R29) and direct 450 V screens -> T2 (1.75 kOhm a-a) + R32a.
  Bottom row: Mains (DPST SW1, F1 3A, SEL1 115-245 V) -> T1 (360 V 585 mA HT,
              C18 0.1u 1kV snubber) -> 4x BY100 bridge -> F2 1A A/S -> BPP
              (T2 CT take-off) -> R34 Brimistor CZ4 -> C17 (100u 500V) -> L1
              (19H 100mA) -> BPS (450 V, C16, R23 18k bleeder) -> parallel
              droppers (R17 -> BPPI 430 V; R7 -> BPV2 310 V -> R6 -> BPV1
              270 V), plus the capacitive Zener-regulated -35 V bias supply
              off HT_B (C15, D5, R33, C14, R32b, D6/D7).

Designators are sequential per OS/036. Duplicate factory R32 is split into
R32a (470 Ohm speaker load) and R32b (10 kOhm bias resistor).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "ac100" / "schematic.kicad_sch"
s = Sch()

# ============================== NOTES ======================================
s.note(
    "Redrawn from the facts of JMI factory drawing OS/036 (\"AC 100/2 "
    "AMPLIFIER\", Issue 4, 3 September 1965). Only V1a (pins "
    "6, 7 and 8 of the first ECC82) is drawn on OS/036; V1b does not "
    "appear."
)
s.note(
    "Designators follow OS/036 sequentially (R1-R33, C1-C18, RV1-RV3, V1-V7, "
    "T1, T2). OS/036 assigns R32 twice: R32a is the 470 Ohm speaker secondary "
    "resistor and R32b is the 10 kOhm bias-supply resistor. Unnumbered parts "
    "carry sequential labels (R34 Brimistor, L1 choke, F1/F2 fuses, D1-D7 "
    "diodes, SEL1 voltage selector, J1/J2 input jacks). SEL1 is drawn as one "
    "contact; it joins F1 to one of T1's 115, 160, 205, 225 or 245 V taps."
)
s.note(
    "Heaters and the 6.3 V pilot lamp are omitted here. OS/036 draws two "
    "centre-tapped 6.3 V windings on T1 (6.5 A for the EL34s on S/T, and 2 A "
    "for V1-V3 plus the pilot lamp on X/Y), both centre taps grounded with "
    "the HT bridge negative."
)
s.note(
    "OS/036 places the T2 primary centre-tap take-off (BPP, 470 V) on the "
    "fuse side of Brimistor CZ4 (R34), with 470 V printed both above the "
    "Brimistor and on the T2 primary leads. EL34 anodes print 466 V behind "
    "their 100 Ohm anode stoppers (R26-R29); screens tie straight to BPS (450 V). "
    "Suppressors (pin 1) join the cathodes (pin 8). T2 also has an 8 Ohm "
    "speaker tap, not drawn: the symbol has no secondary tap."
)
s.note(
    "No sheet shows which end of a control is clockwise. The Bass control's earthed "
    "end is taken as clockwise, because bass is strongest there."
)
s.note(
    "Bias supply: HT_B (marked 210 V ref. to earth on OS/036) feeds C15 "
    "(0.25u 750V) into shunt clamping diode D5 (BY100 or OA211), R33 (10k), "
    "C14 (8u 150V, + to ground), R32b (10k), and two series Zener diodes "
    "(D6/D7, 35 V total, drawn with standard diode glyphs). OS/036 annotates "
    "-37 V at D5/R33, -65 V at C14 and -35 V at the Zener rail."
)

# ======================= INPUTS + V1A (ECC82) ==============================
s.caption("Inputs, V1a (ECC82), Volume, V2 (ECC83) and Top Boost tone network", 16, 16, 1.6)

# Jack A (high sensitivity, shunt grounded) and Jack B (low pad, shunt -> R3 1M -> GND)
j1 = s.jack_sw("J1", "1/4 in", 20, 48, mirror=True)
j2 = s.jack_sw("J2", "1/4 in", 20, 70, mirror=True)

# J1 sleeve and norm -> ground (x=30)
s.wire(j1["sleeve"][0], j1["sleeve"][1], 30, j1["sleeve"][1])
s.wire(j1["norm"][0], j1["norm"][1], 30, j1["norm"][1])
s.wire(30, j1["norm"][1], 30, j1["sleeve"][1] + 4)
s.junction(30, j1["sleeve"][1])
s.gnd(30, j1["sleeve"][1] + 4)

# J2 sleeve -> ground (x=28); J2 norm -> R3 (1M) -> ground (x=36)
s.wire(j2["sleeve"][0], j2["sleeve"][1], 28, j2["sleeve"][1])
s.wire(28, j2["sleeve"][1], 28, j2["sleeve"][1] + 5)
s.gnd(28, j2["sleeve"][1] + 5)
s.wire(j2["norm"][0], j2["norm"][1], 36, j2["norm"][1])
s.wire(36, j2["norm"][1], 36, j2["norm"][1] + 6)
s.sym("R", "R3", "1M", 36, j2["norm"][1] + 9.81, lx=2.4)
s.gnd(36, j2["norm"][1] + 13.62)

# 68k stoppers R1, R2 -> shared V1A grid bus (x=56)
r1l, r1r = s.series_h("R", "R1", "68k", 44, j1["tip"][1])
s.wire(j1["tip"][0], j1["tip"][1], r1l, j1["tip"][1])
r2l, r2r = s.series_h("R", "R2", "68k", 44, j2["tip"][1])
s.wire(j2["tip"][0], j2["tip"][1], r2l, j2["tip"][1])

GY = 60.0
s.wire(r1r, j1["tip"][1], 56, j1["tip"][1])
s.wire(r2r, j2["tip"][1], 56, j2["tip"][1])
s.wire(56, j1["tip"][1], 56, j2["tip"][1])
s.junction(56, GY)

# V1A (ECC82, unit 1 = pins 6/7/8)
v1a = s.triode("V1A", "ECC82", 72, GY, unit=1)
s.wire(56, GY, v1a["g"][0], GY)
s.plate_load("R5", "100k", v1a["p"], "BPV1")
s.wire(v1a["k"][0], v1a["k"][1], v1a["k"][0], 76)
s.shunt_rc("R4", "1.5k", "C3", "25u", 72, 76, dx=10.16)

# Coupler C2 (.047u) -> Volume pot RV1 (500k log)
TEE1 = v1a["p"][1] - 3.48
s.junction(72, TEE1)
c2l, c2r = s.series_h("C", "C2", ".047u", 92, TEE1)
s.wire(72, TEE1, c2l, TEE1)
s.wire(c2r, TEE1, 108, TEE1)
s.wire(108, TEE1, 108, GY - 3.81)
s.sym("POT", "RV1", "500k log vol", 108, GY, lx=-14.0, ly=-0.5)
s.wire(108, GY + 3.81, 108, GY + 12)
s.gnd(108, GY + 12)

# ======================= V2 (ECC83): GAIN + CATHODE FOLLOWER ===============
v2a = s.triode("V2A", "ECC83", 130, GY, unit=1)
s.wire(113.08, GY, v2a["g"][0], GY)
s.plate_load("R8", "100k", v2a["p"], "BPV2")
s.wire(v2a["k"][0], v2a["k"][1], v2a["k"][0], 76)
s.shunt_rc("R9", "1.5k", "C4", "25u", 130, 76, dx=10.16)

# Direct coupling V2A plate (pin 6) -> V2B grid (pin 2)
v2b = s.triode("V2B", "ECC83", 168, GY, unit=2)
TEE2 = v2a["p"][1] - 3.48
s.junction(130, TEE2)
s.wire(130, TEE2, 150, TEE2)
s.wire(150, TEE2, 150, GY)
s.wire(150, GY, v2b["g"][0], GY)
# V2B plate straight to BPV2
s.wire(v2b["p"][0], v2b["p"][1], v2b["p"][0], 34)
s.glabel("BPV2", v2b["p"][0], 34, 90)
# V2B cathode -> R10 (56k) to GND + tone-stack feed
CF_Y = 76.0
s.wire(v2b["k"][0], v2b["k"][1], v2b["k"][0], CF_Y)
s.junction(168, CF_Y)
s.wire(168, CF_Y, 168, CF_Y + 4)
s.sym("R", "R10", "56k", 168, CF_Y + 7.81, lx=-9.2)
s.gnd(168, CF_Y + 11.62)

# ======================= TOP BOOST TONE STACK ==============================
# Feed from V2B cathode (168, 76) -> node (182, 76)
s.wire(168, CF_Y, 182, CF_Y)
s.junction(182, CF_Y)

# Upper treble path: C7 (50p) -> RV2 (1M log treble) top lug
TY = 56.0
s.wire(182, CF_Y, 182, TY)
c7l, c7r = s.series_h("C", "C7", "50p", 200, TY)
s.wire(182, TY, c7l, TY)
s.wire(c7r, TY, 226, TY)
s.wire(226, TY, 226, 66 - 3.81)

# Slope path: R12 (100k) -> (206, 76) -> C6 (.022u) -> (226, 76) and C5 (.022u) down
r12l, r12r = s.series_h("R", "R12", "100k", 194, CF_Y)
s.wire(182, CF_Y, r12l, CF_Y)
s.wire(r12r, CF_Y, 206, CF_Y)
s.junction(206, CF_Y)

c6l, c6r = s.series_h("C", "C6", ".022u", 216, CF_Y)
s.wire(206, CF_Y, c6l, CF_Y)
s.wire(c6r, CF_Y, 226, CF_Y)
s.junction(226, CF_Y)

# Treble pot RV2 (wiper faces right at y=66)
s.sym("POT", "RV2", "1M log treble", 226, 66, lx=-16.0, ly=-0.5)
s.wire(226, 66 + 3.81, 226, CF_Y)

# Bass branch: C5 (.022u) down to (206, 94) -> R11 (10k) to GND, and right to RV3 wiper
BASS_Y = 94.0
s.wire(206, CF_Y, 206, CF_Y + 4)
s.sym("C", "C5", ".022u", 206, CF_Y + 7.81, lx=-10.2)
s.wire(206, CF_Y + 11.62, 206, BASS_Y)
s.junction(206, BASS_Y)
s.wire(206, BASS_Y, 206, BASS_Y + 4)
s.sym("R", "R11", "10k", 206, BASS_Y + 7.81, lx=-8.4)
s.gnd(206, BASS_Y + 11.62)

# Bass pot RV3 (3-terminal divider, mirrored so wiper faces left at (220.92, 94))
s.sym("POT", "RV3", "1M log bass", 226, BASS_Y, rot=180, lx=3.0, ly=-0.5, label_rot=0)  # pin 1 (clockwise) earthed
s.wire(226, CF_Y, 226, BASS_Y - 3.81)
s.wire(206, BASS_Y, 226 - 5.08, BASS_Y)
s.wire(226, BASS_Y + 3.81, 226, BASS_Y + 11.62)
s.gnd(226, BASS_Y + 11.62)

# ======================= V3 (ECC82) SELF-BALANCING PARAPHASE PI ==================
s.caption("V3 (ECC82) self-balancing phase inverter and 4× EL34 output stage", 254, 16, 1.6)

# C8 (.047u) from RV2 wiper (231.08, 66) -> V3A grid (y=76)
PI_Y = 76.0
c8l, c8r = s.series_h("C", "C8", ".047u", 244, 66)
s.wire(226 + 5.08, 66, c8l, 66)
s.wire(c8r, 66, 256, 66)
s.wire(256, 66, 256, PI_Y)
s.junction(256, PI_Y)
s.wire(256, PI_Y, 256, PI_Y + 4)
s.sym("R", "R13", "1M", 256, PI_Y + 7.81, lx=-8.0)
s.gnd(256, PI_Y + 11.62)

# V3A (signal input, factory pins 1/2/3 = unit 2) and V3B (balancing grid, pins 6/7/8 = unit 1)
v3a = s.triode("V3A", "ECC82", 274, PI_Y, unit=2)
s.sym("TRIODE", "V3B", "ECC82", 316, PI_Y, mirror="y", lx=-14.0, ly=-6.4, unit=1)
v3b = {"p": (316, PI_Y - 7.62), "g": (316 + 7.62, PI_Y), "k": (316, PI_Y + 7.62)}
s.wire(256, PI_Y, v3a["g"][0], PI_Y)

# Shared cathode tail: pins 3 & 8 -> R14 (1.5k) -> GND
PI_KY = 92.0
s.wire(v3a["k"][0], v3a["k"][1], v3a["k"][0], PI_KY)
s.wire(v3b["k"][0], v3b["k"][1], v3b["k"][0], PI_KY)
s.wire(274, PI_KY, 316, PI_KY)
s.junction(295, PI_KY)
s.wire(295, PI_KY, 295, PI_KY + 4)
s.sym("R", "R14", "1.5k", 295, PI_KY + 7.81, lx=2.4)
s.gnd(295, PI_KY + 11.62)

# Matched 47k 5% plate loads R16 (V3A) and R18 (V3B) -> BPPI (+430 V)
# Plate tees at y=46 (V3A -> C11) and y=56 (V3B -> C12), cleanly below R16/R18 bodies (y=36)
TEE_3A, TEE_3B = 46.0, 56.0
s.wire(v3a["p"][0], v3a["p"][1], 274, 36 + 3.81)
s.sym("R", "R16", "47k 5%", 274, 36, lx=-11.6)
s.wire(274, 36 - 3.81, 274, 26)
s.glabel("BPPI", 274, 26, 90)
s.junction(274, TEE_3A)

s.wire(v3b["p"][0], v3b["p"][1], 316, 36 + 3.81)
s.sym("R", "R18", "47k 5%", 316, 36, lx=2.4)
s.wire(316, 36 - 3.81, 316, 26)
s.glabel("BPPI", 316, 26, 90)
s.junction(316, TEE_3B)

# V3B grid leak R15 (1M) -> GND, and balancing feedback coupler C13 (.1u) from NBAL
s.wire(v3b["g"][0], PI_Y, 332, PI_Y)
s.junction(332, PI_Y)
s.wire(332, PI_Y, 332, PI_Y + 4)
s.sym("R", "R15", "1M", 332, PI_Y + 7.81, lx=-8.0)
s.gnd(332, PI_Y + 11.62)

c13l, c13r = s.series_h("C", "C13", ".1u", 344, PI_Y)
s.wire(332, PI_Y, c13l, PI_Y)
s.wire(c13r, PI_Y, 356, PI_Y)
s.junction(356, PI_Y)

# PI coupling caps C11 (.1u -> NGA) and C12 (.1u -> NGB)
c11l, c11r = s.series_h("C", "C11", ".1u", 342, TEE_3A)
s.wire(274, TEE_3A, c11l, TEE_3A)
s.wire(c11r, TEE_3A, 382, TEE_3A)

c12l, c12r = s.series_h("C", "C12", ".1u", 342, TEE_3B)
s.wire(316, TEE_3B, c12l, TEE_3B)
s.wire(c12r, TEE_3B, 370, TEE_3B)

# Self-balancing divider R19 (1M, NGA -> NBAL) & R20 (1M, NBAL -> NGB) at x=356
s.junction(356, TEE_3A)
s.wire(356, TEE_3A, 356, 65 - 3.81)
s.sym("R", "R19", "1M", 356, 65, lx=-8.2)
s.wire(356, 65 + 3.81, 356, PI_Y)

s.wire(356, PI_Y, 356, 86 - 3.81)
s.sym("R", "R20", "1M", 356, 86, lx=-8.2)
s.wire(356, 86 + 3.81, 356, 98)
s.wire(356, 98, 370, 98)
s.junction(370, 98)

# ======================= 4× EL34 OUTPUT STAGE + T2 =========================
v4_y, v5_y, v6_y, v7_y = 36.0, 62.0, 98.0, 124.0

# Upper drive bus NGA (x=382): feeds V4 (y=36), V5 (y=62), and R21 (330k) -> BIAS
s.wire(382, v4_y, 382, v5_y)
s.junction(382, TEE_3A)
s.junction(382, v5_y)
s.wire(382, v5_y, 382, v5_y + 4)
s.sym("R", "R21", "330k", 382, v5_y + 7.81, lx=-10.2)
s.wire(382, v5_y + 11.62, 382, v5_y + 15.0)
s.glabel("BIAS", 382, v5_y + 15.0, 270)

# Lower drive bus NGB (x=370): runs from TEE_3B (y=58) down to V6 (y=98), V7 (y=124), and R22 (330k) -> BIAS
s.wire(370, TEE_3B, 370, v7_y)
s.junction(370, v7_y)
s.wire(370, v7_y, 370, v7_y + 4)
s.sym("R", "R22", "330k", 370, v7_y + 7.81, lx=-10.2)
s.wire(370, v7_y + 11.62, 370, v7_y + 15.0)
s.glabel("BIAS", 370, v7_y + 15.0, 270)

# Four EL34 pentodes: 47k grid stoppers, grounded cathodes, screens straight to BPS,
# 100 Ohm anode stoppers (R28/R29 upper, R26/R27 lower) to T2 primary ends
p_tubes = {}
for vref, gy, rsref, raref, bus_x, py_top in [
    ("V4", v4_y, "R24", "R28", 382, 24.0),
    ("V5", v5_y, "R30", "R29", 382, 50.0),
    ("V6", v6_y, "R25", "R26", 370, 86.0),
    ("V7", v7_y, "R31", "R27", 370, 112.0),
]:
    sl, sr = s.series_h("R", rsref, "47k", 394, gy)
    s.wire(bus_x, gy, sl, gy)
    p = s.pentode(vref, "EL34", 412, gy, lx=-14.0, ly=-10.4)
    s.wire(sr, gy, p["g1"][0], gy)
    s.gnd(p["k"][0], p["k"][1])
    # Screen straight to BPS (+450 V) — no screen stoppers on OS/036
    s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 6.0, p["g2"][1])
    s.glabel("BPS", p["g2"][0] + 6.0, p["g2"][1], 0)
    # Plate -> 100 Ohm anode stopper -> OT primary vertical bus (x=446)
    s.wire(p["p"][0], p["p"][1], p["p"][0], py_top)
    al, ar = s.series_h("R", raref, "100", 428, py_top)
    s.wire(p["p"][0], py_top, al, py_top)
    s.wire(ar, py_top, 446, py_top)
    p_tubes[vref] = p

# Output transformer T2 (1.75 kOhm a-a, 8/15 Ohm secondary, R32a 470 Ohm load)
T2_X, T2_Y = 472.0, 74.0
t2 = s.ot_pp("T2", "1.75k a-a", T2_X, T2_Y, lx=-6.0, ly=-13.6, spec="8 Ω tap not shown")

# Upper primary bus (x=446, y=24..68.92) -> T2.1 (never crosses lower bus!)
s.wire(446, 24.0, 446, t2["pri_a"][1])
s.junction(446, 50.0)
s.wire(446, t2["pri_a"][1], t2["pri_a"][0], t2["pri_a"][1])

# Lower primary bus (x=446, y=79.08..112) -> T2.3
s.wire(446, t2["pri_b"][1], 446, 112.0)
s.junction(446, 86.0)
s.wire(446, t2["pri_b"][1], t2["pri_b"][0], t2["pri_b"][1])

# Primary CT -> BPP (+470 V)
s.wire(t2["ct"][0], t2["ct"][1], 452, t2["ct"][1])
s.glabel("BPP", 452, t2["ct"][1], 180)

# Secondary: R32a (470 Ohm) across 15 Ohm and COM (grounded); 15 Ohm and COM speaker terminals
s.wire(t2["sec_h"][0], t2["sec_h"][1], 492, t2["sec_h"][1])
s.wire(492, t2["sec_h"][1], 492, T2_Y - 6.0)
s.wire(492, T2_Y - 6.0, 498, T2_Y - 6.0)
s.wire(498, T2_Y - 6.0, 498, T2_Y - 3.81)
s.sym("R", "R32a", "470", 498, T2_Y, lx=2.6)
s.wire(498, T2_Y + 3.81, 498, T2_Y + 6.0)
s.wire(498, T2_Y + 6.0, 492, T2_Y + 6.0)
s.wire(492, T2_Y + 6.0, 492, t2["sec_c"][1])
s.wire(t2["sec_c"][0], t2["sec_c"][1], 492, t2["sec_c"][1])
s.junction(498, T2_Y - 6.0)
s.wire(498, T2_Y - 6.0, 508, T2_Y - 6.0)
s.glabel("L/S 15Ω", 508, T2_Y - 6.0, 0)
s.junction(498, T2_Y + 6.0)
s.wire(498, T2_Y + 6.0, 508, T2_Y + 6.0)
s.glabel("L/S COM", 508, T2_Y + 6.0, 0)
s.junction(486, t2["sec_c"][1])
s.wire(486, t2["sec_c"][1], 486, t2["sec_c"][1] + 5)
s.gnd(486, t2["sec_c"][1] + 5)

# ======================= POWER SUPPLY + NEGATIVE BIAS ======================
PY = 176.0
s.caption(
    "Power supply — mains, 4× BY100 bridge, Brimistor CZ4, 19 H choke, droppers and −35 V Zener bias",
    16, 150, 1.55,
)

# Mains L / N / E -> DPST SW1a/SW1b -> F1 (3A) -> SEL1 (115-245 V) -> T1 primary
s.glabel("MAINS_L", 16, PY - 5.08, 180)
s.glabel("MAINS_N", 16, PY + 5.08, 180)
s.glabel("EARTH", 16, PY + 14, 180)
s.wire(16, PY + 14, 24, PY + 14)
s.gnd(24, PY + 14)

sw1l, sw1r = s.switch("SW1a", "DPST", 30, PY - 5.08)
s.wire(16, PY - 5.08, sw1l, PY - 5.08)
sw2l, sw2r = s.switch("SW1b", "DPST", 30, PY + 5.08)
s.wire(16, PY + 5.08, sw2l, PY + 5.08)

f1l, f1r = s.fuse("F1", "3A", 48, PY - 5.08)
s.wire(sw1r, PY - 5.08, f1l, PY - 5.08)
sel1l, sel1r = s.switch("SEL1", "115-245V", 66, PY - 5.08)
s.wire(f1r, PY - 5.08, sel1l, PY - 5.08)

t1 = s.pt("T1", "AC100 PT", 90, PY)
s.wire(sel1r, PY - 5.08, t1["pri1"][0], PY - 5.08)
s.wire(sw2r, PY + 5.08, t1["pri2"][0], PY + 5.08)

# 360 V 585 mA HT secondary (no centre tap; T1.4 waived in sch_open_pins.yaml) + C18 (.1u 1000V)
s.wire(t1["ht_a"][0], t1["ht_a"][1], 112, t1["ht_a"][1])
s.wire(t1["ht_b"][0], t1["ht_b"][1], 112, t1["ht_b"][1])
s.junction(108, t1["ht_a"][1])
s.junction(108, t1["ht_b"][1])
s.wire(108, t1["ht_a"][1], 108, PY - 3.81)
s.sym("C", "C18", ".1u 1000V", 108, PY, lx=2.6)
s.wire(108, PY + 3.81, 108, t1["ht_b"][1])
s.glabel("HT_A", 112, t1["ht_a"][1], 0)
s.glabel("HT_B", 112, t1["ht_b"][1], 0)

# 4x BY100 full-wave bridge (D1/D2 upper -> positive, D3/D4 lower -> GND)
BX_L, BX_R = 148.0, 174.0
BY_TOP, BY_MID, BY_BOT = PY - 12.0, PY, PY + 12.0
for x, d_hi, d_lo, lab, off in [
    (BX_L, "D1", "D3", "HT_A", -8),
    (BX_R, "D2", "D4", "HT_B", 8),
]:
    s.sym("DIODE_SS", d_hi, "BY100", x, BY_TOP + 5.08, rot=90, lx=2.6, ly=-0.8)
    s.wire(x, BY_TOP + 10.16, x, BY_MID)
    s.sym("DIODE_SS", d_lo, "BY100", x, BY_MID + 5.08, rot=90, lx=2.6, ly=-0.8)
    s.wire(x, BY_MID + 10.16, x, BY_BOT)
    s.junction(x, BY_MID)
    s.wire(x, BY_MID, x + off, BY_MID)
    s.glabel(lab, x + off, BY_MID, 180 if off < 0 else 0)

s.wire(BX_L, BY_TOP, BX_R, BY_TOP)
s.wire(BX_L, BY_BOT, BX_R, BY_BOT)
s.junction((BX_L + BX_R) / 2.0, BY_BOT)
s.gnd((BX_L + BX_R) / 2.0, BY_BOT)

# F2 (1A anti-surge) -> BPP take-off -> R34 (Brimistor CZ4) -> C17 (100u 500V) -> L1 (19H 100mA) -> BPS (450 V)
f2l, f2r = s.fuse("F2", "1A A/S", 192, BY_TOP)
s.wire(BX_R, BY_TOP, f2l, BY_TOP)
s.wire(f2r, BY_TOP, 208, BY_TOP)
s.junction(208, BY_TOP)
s.wire(208, BY_TOP, 208, BY_TOP - 7)
s.glabel("BPP", 208, BY_TOP - 7, 90)

r34l, r34r = s.series_h("R", "R34", "Brimistor CZ4", 224, BY_TOP)
s.wire(208, BY_TOP, r34l, BY_TOP)
s.wire(r34r, BY_TOP, 242, BY_TOP)
s.junction(242, BY_TOP)
s.sym("C", "C17", "100u 500V", 242, BY_TOP + 6.0, lx=2.6)
s.wire(242, BY_TOP, 242, BY_TOP + 6.0 - 3.81)
s.gnd(242, BY_TOP + 6.0 + 3.81)

l1l, l1r = s.choke("L1", "19H", 264, BY_TOP, spec="100 mA")
s.wire(242, BY_TOP, l1l, BY_TOP)
s.wire(l1r, BY_TOP, 294, BY_TOP)

# Post-choke BPS rail (+450 V): C16 (100u 500V), R23 (18k bleeder), BPS flag
s.junction(282, BY_TOP)
s.sym("C", "C16", "100u 500V", 282, BY_TOP + 6.0, lx=2.6)
s.wire(282, BY_TOP, 282, BY_TOP + 6.0 - 3.81)
s.gnd(282, BY_TOP + 6.0 + 3.81)

s.junction(294, BY_TOP)
s.wire(294, BY_TOP, 294, BY_TOP - 7)
s.glabel("BPS", 294, BY_TOP - 7, 90)

s.wire(294, BY_TOP, 314, BY_TOP)
s.junction(314, BY_TOP)
s.sym("R", "R23", "18k", 314, BY_TOP + 6.0, lx=2.6)
s.wire(314, BY_TOP, 314, BY_TOP + 6.0 - 3.81)
s.gnd(314, BY_TOP + 6.0 + 3.81)

# Parallel dropper branch 1 (upper, y=BY_TOP): R17 (2.2k) -> BPPI (+430 V, C10 32u 450V)
s.wire(314, BY_TOP, 332, BY_TOP)
s.junction(332, BY_TOP)
r17l, r17r = s.series_h("R", "R17", "2.2k", 346, BY_TOP)
s.wire(332, BY_TOP, r17l, BY_TOP)
s.wire(r17r, BY_TOP, 372, BY_TOP)
s.junction(364, BY_TOP)
s.sym("C", "C10", "32u 450V", 364, BY_TOP + 6.0, lx=2.6)
s.wire(364, BY_TOP, 364, BY_TOP + 6.0 - 3.81)
s.gnd(364, BY_TOP + 6.0 + 3.81)
s.wire(372, BY_TOP, 372, BY_TOP - 7)
s.glabel("BPPI", 372, BY_TOP - 7, 90)

# Parallel dropper branch 2 (lower, y=BY_TOP+24): R7 (22k 2W) -> BPV2 (+310 V, C9 32u 350V) -> R6 (22k) -> BPV1 (+270 V, C1 16u 350V)
D2_Y = BY_TOP + 24.0
s.wire(332, BY_TOP, 332, D2_Y)
r7l, r7r = s.series_h("R", "R7", "22k 2W", 348, D2_Y)
s.wire(332, D2_Y, r7l, D2_Y)
s.wire(r7r, D2_Y, 396, D2_Y)
s.junction(384, D2_Y)
s.sym("C", "C9", "32u 350V", 384, D2_Y + 6.0, lx=2.6)
s.wire(384, D2_Y, 384, D2_Y + 6.0 - 3.81)
s.gnd(384, D2_Y + 6.0 + 3.81)
s.junction(396, D2_Y)
s.wire(396, D2_Y, 396, D2_Y - 7)
s.glabel("BPV2", 396, D2_Y - 7, 90)

r6l, r6r = s.series_h("R", "R6", "22k", 412, D2_Y)
s.wire(396, D2_Y, r6l, D2_Y)
s.wire(r6r, D2_Y, 444, D2_Y)
s.junction(434, D2_Y)
s.sym("C", "C1", "16u 350V", 434, D2_Y + 6.0, lx=2.6)
s.wire(434, D2_Y, 434, D2_Y + 6.0 - 3.81)
s.gnd(434, D2_Y + 6.0 + 3.81)
s.wire(444, D2_Y, 444, D2_Y - 7)
s.glabel("BPV1", 444, D2_Y - 7, 90)

# ======================= CAPACITIVE ZENER BIAS SUPPLY ======================
# Runs left-to-right at y=222: BIAS (-35 V) <- D6/D7 <- R32b (10k) <- C14 (-65 V) <- R33 (10k) <- D5 (-37 V) <- C15 (.25u 750V) <- HT_B
NBY = 224.0
s.glabel("BIAS", 196, NBY, 180)
s.wire(196, NBY, 214, NBY)
s.junction(214, NBY)

# Two series Zener diodes D7 (bottom, anode on BIAS) and D6 (top, cathode on GND)
s.sym("DIODE_SS", "D7", "zener", 214, NBY - 5.08, rot=90, lx=2.6, ly=-0.8)
s.sym("DIODE_SS", "D6", "zener", 214, NBY - 15.24, rot=90, lx=2.6, ly=-0.8)
s.text("35 V total", 196, NBY - 11.0, 1.05)
s.wire(214, NBY - 20.32, 214, NBY - 23.0)
s.gnd(214, NBY - 23.0, rot=90)

# R32b (10k) -> C14 (8u 150V, + to ground) -> R33 (10k) -> D5 (BY100/OA211, cathode to ground) -> C15 (.25u 750V) -> HT_B
r32l, r32r = s.series_h("R", "R32b", "10k", 236, NBY)
s.wire(214, NBY, r32l, NBY)
s.wire(r32r, NBY, 256, NBY)
s.junction(256, NBY)
s.sym("C", "C14", "8u 150V", 256, NBY - 6.0, lx=2.6)
s.wire(256, NBY, 256, NBY - 6.0 + 3.81)
s.wire(256, NBY - 6.0 - 3.81, 256, NBY - 13.0)
s.gnd(256, NBY - 13.0, rot=90)

r33l, r33r = s.series_h("R", "R33", "10k", 278, NBY)
s.wire(256, NBY, r33l, NBY)
s.wire(r33r, NBY, 298, NBY)
s.junction(298, NBY)
s.sym("DIODE_SS", "D5", "BY100/OA211", 298, NBY - 5.08, rot=90, lx=2.6, ly=-0.8)
s.wire(298, NBY - 10.16, 298, NBY - 13.0)
s.gnd(298, NBY - 13.0, rot=90)

c15l, c15r = s.series_h("C", "C15", ".25u 750V", 322, NBY)
s.wire(298, NBY, c15l, NBY)
s.wire(c15r, NBY, 342, NBY)
s.glabel("HT_B", 342, NBY, 0)

s.write(OUT)
print(f"wrote {OUT}")
