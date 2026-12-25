#!/usr/bin/env python3
"""Generate amps/ac80/schematic.kicad_sch from the stage-template library.

Values per JMI drawing OS/036 ("80-100 WATT AMPLIFIER CIRCUIT", dated
26 September 1963) — see amps/ac80/meta.yaml. Redrawn from circuit facts;
never a trace of a factory drawing.

Sheet reads left to right (top row: signal path; bottom row: power supply):
  - Top left: two inputs J1 (JK.A) and switched J2 (JK.B) through 68k stoppers
    R2/R3 and 1M leak R1 into V1A (ECC82, pins 6-7-8; V1B not drawn on OS/036).
  - Top centre-left: C3 (.047u) -> RV1 (500k log Volume) -> V2 (ECC83: V2A gain
    stage pins 6-7-8 direct-coupled to V2B cathode follower pins 1-2-3) -> Top
    Boost Treble/Bass network (50p C6, 100k R11, .022u C7/C8, 10k R12, 1M log
    RV2 Treble, 1M log RV3 Bass wired as a three-terminal divider to ground).
  - Top centre-right: C9 (.047u) -> V3 (ECC82 floating paraphase PI: V3A pins
    1-2-3, V3B pins 6-7-8, shared unbypassed 1.5k R16, 220k anode loads R14/R15,
    .1u couplers C11/C12, 1M/1M summing bridge R18/R19 into V3B grid pin 7).
  - Top right: four EL34s (V4-V7) in parallel push-pull with 330k leaks
    R20/R21, 47k grid stoppers R22/R29/R23/R30, 100 Ohm anode stoppers
    R25/R36/R24/R31, pair-shared 470 Ohm screen stoppers R32/R28, and four
    individual 270 Ohm || 100u cathode networks (R26/C13, R33/C15, R27/C14,
    R34/C16) into T2 (1.7k a-a output transformer, 15 Ohm and grounded COM
    terminals; 8 Ohm tap omitted as the library symbol has no secondary tap).
  - Bottom: QS1 mains inlet, SW1a/SW1b DPST switch, F1 3A mains fuse, SEL1
    115-245 V tap selector, T1 (350 V HT secondary), C17 (.1u 1000 V across the HT winding),
    D1-D4 (4xBY100 bridge), F2 1A HT fuse, C18 100u reservoir (+430 V -> B+1),
    L1 10H 250mA choke, C19 100u + R35 18k bleeder (-> B+2), three rail
    droppers (R17/C10 -> B+V3, R9/C5 -> B+V2, R6/C1 -> B+V1), and pilot lamp
    PL1 (drawn across the x/y heater winding, our reading; annotation).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "ac80" / "schematic.kicad_sch"
s = Sch()


# ================================ NOTES ====================================
s.note(
    "JMI OS/036 (26-9-63, '80-100 WATT AMPLIFIER CIRCUIT'). Single channel: "
    "V1A ECC82 (only pins 6-8 drawn; V1B is not drawn on OS/036), V2 ECC83 "
    "gain stage + cathode follower into three-terminal Bass divider tone "
    "network, V3 ECC82 floating paraphase PI (R18/R19 1M summing bridge to V3 "
    "pin 7, R16 1.5k shared cathode), and 4xEL34 with four individual 270 Ohm "
    "/ 100 uF cathode bias networks (25 V; blotted at V4 and V6)."
)
s.note(
    "Rails: B+1 +430 V reservoir at C18 (feeds T2 primary CT) -> L1 (10 H "
    "250 mA, DCR unprinted; bridged to B+1 in DC model) -> B+2 post-choke rail "
    "(C19 100 uF, R35 18 kOhm bleeder, screens via R32/R28 470 Ohm -> 410 V "
    "printed) -> B+V3 (R17 2.2 kOhm / C10 50 uF), B+V2 (R9 10 kOhm / C5 32 uF, "
    "360 V printed) and B+V1 (R6 22 kOhm / C1 8 uF). No bias supply and no NFB."
)
s.note(
    "OS/036 designators normalized to sequential classes where needed: "
    "J1/J2 (JK.A/JK.B), T1/T2 (TR1/TR2), D1-D4 (MR1-MR4 4xBY100), F1/F2 "
    "(FS1/FS2), SW1a/SW1b (SW.1 DPST), PL1 (LP.L). The last figure of BY100 is "
    "clotted on the scan. T2 secondary carries bare COM., 8 Ohm and 15 Ohm "
    "terminals on OS/036; 15 Ohm and COM are drawn here."
)
s.note(
    "Our readings: OS/036 does not show which end of a control is clockwise. RV3's "
    "earthed end is taken as clockwise because bass is strongest there. OS/036 "
    "joins the pilot lamp's foot to the heater centre tap as well as pointing it "
    "at y; it is drawn here from x to y."
)


def plate_load_side(ref, val, plate, rail, lx=-10.0, stub=6.0, top_y=20.0):
    """Vertical plate load with label to the side and wire up to rail."""
    x, py = plate
    tee_y = round(py - stub, 3)
    s.wire(x, py, x, tee_y)
    ry = round(tee_y - 6.0, 3)
    s.wire(x, tee_y, x, round(ry + 3.81, 3))
    s.sym("R", ref, val, x, ry, lx=lx)
    s.wire(x, round(ry - 3.81, 3), x, top_y)
    s.glabel(rail, x, top_y, 90)
    return tee_y


# ==================== INPUTS + V1A (ECC82, pins 6-7-8) =====================
s.text("Inputs & V1A (ECC82; V1B not drawn)", 14, 12, 1.6)

# J1 (JK.A): tip -> R2 (68k) and R1 (1M) to GND; sleeve -> GND
j1 = s.jack("J1", "1/4 in", 18, 44, mirror=True, lx=-6.0, ly=-6.5)
s.wire(j1["sleeve"][0], j1["sleeve"][1], 26, j1["sleeve"][1])
s.wire(26, j1["sleeve"][1], 26, 50)
s.gnd(26, 50)

s.wire(j1["tip"][0], j1["tip"][1], 32, j1["tip"][1])
s.junction(32, j1["tip"][1])
s.wire(32, j1["tip"][1], 32, 47.19)
s.sym("R", "R1", "1M", 32, 51, lx=2.6)
s.gnd(32, 54.81)

r2l, r2r = s.series_h("R", "R2", "68k", 46, j1["tip"][1])
s.wire(32, j1["tip"][1], r2l, j1["tip"][1])
s.wire(r2r, j1["tip"][1], 58, j1["tip"][1])

# J2 (JK.B, switched): normalling contact grounds tip when unplugged; sleeve -> GND
j2 = s.jack_sw("J2", "1/4 in", 18, 72, mirror=True, lx=-6.0, ly=-6.5)
s.wire(j2["norm"][0], j2["norm"][1], 28, j2["norm"][1])
s.wire(28, j2["norm"][1], 28, j2["sleeve"][1])
s.wire(j2["sleeve"][0], j2["sleeve"][1], 28, j2["sleeve"][1])
s.junction(28, j2["sleeve"][1])
s.wire(28, j2["sleeve"][1], 28, 79)
s.gnd(28, 79)

r3l, r3r = s.series_h("R", "R3", "68k", 46, j2["tip"][1])
s.wire(j2["tip"][0], j2["tip"][1], r3l, j2["tip"][1])
s.wire(r3r, j2["tip"][1], 58, j2["tip"][1])

# Mixing bus -> V1A grid (pin 7)
V1_Y = 58.0
s.wire(58, j1["tip"][1], 58, j2["tip"][1])
s.junction(58, V1_Y)
v1a = s.triode("V1A", "ECC82", 76, V1_Y, unit=1, lx=4.0, ly=-5.5)
s.wire(58, V1_Y, v1a["g"][0], V1_Y)

TEE_V1 = plate_load_side("R5", "100k", v1a["p"], "B+V1", lx=-10.2, stub=6.0, top_y=18.0)
s.wire(76, v1a["k"][1], 76, 72)
s.shunt_rc("R4", "1.5k", "C2", "25u", 76, 72, dx=12.0)

# C3 (.047u) -> RV1 (500k log Volume)
s.junction(76, TEE_V1)
c3l, c3r = s.series_h("C", "C3", ".047u", 94, TEE_V1)
s.wire(76, TEE_V1, c3l, TEE_V1)
s.wire(c3r, TEE_V1, 110, TEE_V1)
s.sym("POT", "RV1", "500k log", 110, TEE_V1 + 3.81, lx=-11.2, ly=4.8)
s.wire(110, TEE_V1 + 7.62, 110, 62)
s.gnd(110, 62)


# ============ V2 (ECC83 gain + CF) & TOP BOOST TONE NETWORK ================
s.text("V2 (ECC83) & Treble / Bass network", 132, 10, 1.6)

V2_Y = round(TEE_V1 + 3.81, 3)                    # 48.19
v2a = s.triode("V2A", "ECC83", 138, V2_Y, unit=1, lx=4.0, ly=-5.5)
s.wire(115.08, V2_Y, v2a["g"][0], V2_Y)

TEE_V2A = plate_load_side("R7", "100k", v2a["p"], "B+V2", lx=-10.2, stub=5.6, top_y=18.0)
s.wire(138, v2a["k"][1], 138, 72)
s.shunt_rc("R8", "1.5k", "C4", "25u", 138, 72, dx=12.0)

# Direct-coupled cathode follower V2B (unit=2: pins 1-2-3 on OS/036)
v2b = s.triode("V2B", "ECC83", 172, V2_Y, unit=2, lx=4.0, ly=-5.5)
s.junction(138, TEE_V2A)
s.wire(138, TEE_V2A, 156, TEE_V2A)
s.wire(156, TEE_V2A, 156, V2_Y)
s.wire(156, V2_Y, v2b["g"][0], V2_Y)
s.wire(172, v2b["p"][1], 172, 18.0)
s.glabel("B+V2", 172, 18.0, 90)

# V2B cathode (pin 3) -> 56k R10 -> GND, with tone-stack tee at y=60
s.wire(172, v2b["k"][1], 172, 60)
s.junction(172, 60)
s.wire(172, 60, 172, 64.19)
s.sym("R", "R10", "56k", 172, 68, lx=-9.2)
s.gnd(172, 71.81)

# Top Boost Treble/Bass network (exact OS/036 / OS/010 three-terminal Bass divider)
s.wire(172, 60, 186, 60)
s.junction(186, 60)

# Upper branch: C6 50p -> RV2 (1M log Treble)
s.wire(186, 60, 186, 40)
c6l, c6r = s.series_h("C", "C6", "50p", 196, 40)
s.wire(186, 40, c6l, 40)
s.wire(c6r, 40, 218, 40)
s.sym("POT", "RV2", "1M log treb", 218, 43.81, lx=2.6, ly=-7.2)
s.wire(218, 47.62, 218, 54)

# Lower slope branch: R11 100k -> N2 (204, 68)
s.wire(186, 60, 186, 68)
r11l, r11r = s.series_h("R", "R11", "100k", 195, 68)
s.wire(186, 68, r11l, 68)
s.wire(r11r, 68, 204, 68)
s.junction(204, 68)

# C7 (.022u) vertical from N2 (204, 68) up to N4 (204, 54)
s.wire(204, 68, 204, 64.81)
s.sym("C", "C7", ".022u", 204, 61, lx=-10.4)
s.wire(204, 57.19, 204, 54)
s.wire(204, 54, 238, 54)
s.junction(218, 54)

# C8 (.022u) horizontal from N2 (204, 68) to N5 (226, 68)
c8l, c8r = s.series_h("C", "C8", ".022u", 215, 68)
s.wire(204, 68, c8l, 68)
s.wire(c8r, 68, 226, 68)
s.junction(226, 68)

# R12 (10k) from N5 (226, 68) to GND
s.wire(226, 68, 226, 71.19)
s.sym("R", "R12", "10k", 226, 75, lx=-8.8)
s.gnd(226, 78.81)

# RV3 (1M log Bass): three-terminal divider, wiper left to N5. Turned end for end so
# that pin 1 (clockwise) is the earthed end: bass is strongest with the wiper there.
s.sym("POT", "RV3", "1M log bass", 238, 57.81, rot=180, lx=3.2, ly=0.0, label_rot=0)
s.wire(232.92, 57.81, 226, 57.81)
s.wire(226, 57.81, 226, 68)
s.wire(238, 61.62, 238, 78.81)
s.gnd(238, 78.81)


# ============== V3 (ECC82) FLOATING PARAPHASE PHASE INVERTER ===============
s.text("Phase inverter — V3 (ECC82 floating paraphase)", 264, 12, 1.6)

# RV2 wiper (223.08, 43.81) -> C9 (.047u) -> V3A grid (pin 2)
c9l, c9r = s.series_h("C", "C9", ".047u", 256, 43.81)
s.wire(223.08, 43.81, c9l, 43.81)
s.wire(c9r, 43.81, 268, 43.81)

V3_Y = 58.0
s.wire(268, 43.81, 268, V3_Y)
s.junction(268, V3_Y)
s.wire(268, V3_Y, 268, 63.19)
s.sym("R", "R13", "1M", 268, 67, lx=-8.8)
s.gnd(268, 70.81)

# V3A (unit=2: pins 1-2-3 on OS/036), V3B (unit=1: pins 6-7-8, mirrored so grid faces right)
v3a = s.triode("V3A", "ECC82", 284, V3_Y, unit=2, lx=-12.0, ly=-6.0)
s.sym("TRIODE", "V3B", "ECC82", 316, V3_Y, mirror="y", lx=4.0, ly=-6.0, unit=1)
v3b = {"p": (316.0, round(V3_Y - 7.62, 3)),
       "g": (323.62, V3_Y),
       "k": (316.0, round(V3_Y + 7.62, 3))}
s.wire(268, V3_Y, v3a["g"][0], V3_Y)

# Shared unbypassed 1.5k cathode resistor R16
s.wire(284, v3a["k"][1], 284, 70)
s.wire(316, v3b["k"][1], 316, 70)
s.wire(284, 70, 316, 70)
s.junction(300, 70)
s.wire(300, 70, 300, 73.19)
s.sym("R", "R16", "1.5k", 300, 77, lx=2.6)
s.gnd(300, 80.81)

# Plate loads R14, R15 (220k) up to B+V3
# Put V3A tee at y=42 and V3B tee at y=48 so C11 and C12 run horizontally in parallel
TEE_V3A = 42.0
TEE_V3B = 48.0
s.wire(284, v3a["p"][1], 284, TEE_V3A)
s.junction(284, TEE_V3A)
s.wire(284, TEE_V3A, 284, 34.81)
s.sym("R", "R14", "220k", 284, 31, lx=-10.2)
s.wire(284, 27.19, 284, 20.0)
s.glabel("B+V3", 284, 20.0, 90)

s.wire(316, v3b["p"][1], 316, TEE_V3B)
s.junction(316, TEE_V3B)
s.wire(316, TEE_V3B, 316, 34.81)
s.sym("R", "R15", "220k", 316, 31, lx=2.6)
s.wire(316, 27.19, 316, 20.0)
s.glabel("B+V3", 316, 20.0, 90)

# Coupling caps C11 (.1u) -> NGA (y=42) and C12 (.1u) -> NGB (y=138)
c11l, c11r = s.series_h("C", "C11", ".1u", 334, TEE_V3A)
s.wire(284, TEE_V3A, c11l, TEE_V3A)
s.wire(c11r, TEE_V3A, 376, TEE_V3A)

c12l, c12r = s.series_h("C", "C12", ".1u", 334, TEE_V3B)
s.wire(316, TEE_V3B, c12l, TEE_V3B)
s.wire(c12r, TEE_V3B, 344, TEE_V3B)
s.wire(344, TEE_V3B, 344, 138)
s.wire(344, 138, 376, 138)

# Floating paraphase summing bridge R18 (1M) + R19 (1M) at x=356 between NGA (42) and NGB (138)
s.junction(356, TEE_V3A)
s.wire(356, TEE_V3A, 356, 54.19)
s.sym("R", "R18", "1M", 356, 58, lx=2.6)
s.wire(356, 61.81, 356, 76)
s.junction(356, 76)
s.wire(356, 76, 356, 94.19)
s.sym("R", "R19", "1M", 356, 98, lx=2.6)
s.wire(356, 101.81, 356, 138)
s.junction(356, 138)

# Midpoint (356, 76) -> V3B grid (323.62, 58)
s.wire(356, 76, 330, 76)
s.wire(330, 76, 330, V3_Y)
s.wire(330, V3_Y, v3b["g"][0], V3_Y)


# ============== OUTPUT — 4×EL34, CATHODE-BIASED PUSH-PULL ==================
s.text("Output — 4x EL34, individual 270 Ohm / 100 uF cathode bias (no NFB)",
       372, 12, 1.6)

TUBE_X = 414.0
G_BUS = 376.0
STOP_X = 394.0

# Upper pair (V4, V5) on NGA; lower pair (V6, V7) on NGB
# Grid leaks R20 (330k) on NGA and R21 (330k) on NGB
s.wire(G_BUS, 42, G_BUS, 94)
s.junction(G_BUS, 42)
s.junction(G_BUS, 88)
s.sym("R", "R20", "330k", G_BUS, 97.81, lx=-10.2)
s.gnd(G_BUS, 101.62)

s.wire(G_BUS, 138, G_BUS, 190)
s.junction(G_BUS, 138)
s.junction(G_BUS, 184)
s.sym("R", "R21", "330k", G_BUS, 193.81, lx=-10.2)
s.gnd(G_BUS, 197.62)

pentodes = {}
for gy, vref, gref, pref, rkref, ckref in [
    (42.0,  "V4", "R22", "R25", "R26", "C13"),
    (88.0,  "V5", "R29", "R36", "R33", "C15"),
    (138.0, "V6", "R23", "R24", "R27", "C14"),
    (184.0, "V7", "R30", "R31", "R34", "C16"),
]:
    sl, sr = s.series_h("R", gref, "47k", STOP_X, gy)
    s.wire(G_BUS, gy, sl, gy)
    p = s.pentode(vref, "EL34", TUBE_X, gy, lx=-14.0, ly=5.0)
    pentodes[vref] = p
    s.wire(sr, gy, p["g1"][0], gy)

    # Individual 270 Ohm || 100u cathode network below each EL34 (cap to the left, clear of screen bus)
    ky = round(p["k"][1] + 2.0, 3)
    s.wire(TUBE_X, p["k"][1], TUBE_X, ky)
    s.shunt_rc(rkref, "270", ckref, "100u", TUBE_X, ky, dx=-11.0)

    # Individual 100 Ohm anode stopper to the right (x=444, clear of screen bus at x=428)
    py_bus = round(p["p"][1] - 4.5, 3)
    s.wire(TUBE_X, p["p"][1], TUBE_X, py_bus)
    pl, pr = s.series_h("R", pref, "100", 444.0, py_bus)
    s.wire(TUBE_X, py_bus, pl, py_bus)
    pentodes[vref + "_p_out"] = (pr, py_bus)

# Pair-shared screen resistors: R32 (470) for V4+V5, R28 (470) for V6+V7 -> B+2
for va, vb, sref in [("V4", "V5", "R32"), ("V6", "V7", "R28")]:
    ya = pentodes[va]["g2"][1]
    yb = pentodes[vb]["g2"][1]
    ym = round((ya + yb) / 2.0, 3)
    s.wire(pentodes[va]["g2"][0], ya, 428.0, ya)
    s.wire(pentodes[vb]["g2"][0], yb, 428.0, yb)
    s.wire(428.0, ya, 428.0, yb)
    s.junction(428.0, ym)
    rl, rr = s.series_h("R", sref, "470", 444.0, ym)
    s.wire(428.0, ym, rl, ym)
    s.wire(rr, ym, 458.0, ym)
    s.glabel("B+2", 458.0, ym, 0)

# Output transformer T2 (1.7k a-a, 430 V)
OT_X, OT_Y = 504.0, 114.0
ot = s.ot_pp("T2", "1.7k a-a", OT_X, OT_Y, lx=-5.0, ly=-12.5)

# Upper anodes (V4 R25 + V5 R36) -> T2 pri_a
p4x, p4y = pentodes["V4_p_out"]
p5x, p5y = pentodes["V5_p_out"]
s.wire(p4x, p4y, 474.0, p4y)
s.wire(p5x, p5y, 474.0, p5y)
s.wire(474.0, p4y, 474.0, ot["pri_a"][1])
s.junction(474.0, p5y)
s.wire(474.0, ot["pri_a"][1], ot["pri_a"][0], ot["pri_a"][1])

# Lower anodes (V6 R24 + V7 R31) -> T2 pri_b
p6x, p6y = pentodes["V6_p_out"]
p7x, p7y = pentodes["V7_p_out"]
s.wire(p6x, p6y, 482.0, p6y)
s.wire(p7x, p7y, 482.0, p7y)
s.wire(482.0, ot["pri_b"][1], 482.0, p7y)
s.junction(482.0, p6y)
s.wire(482.0, ot["pri_b"][1], ot["pri_b"][0], ot["pri_b"][1])

# T2 primary centre tap -> B+1 (+430 V reservoir, ahead of choke L1)
s.wire(ot["ct"][0], ot["ct"][1], 490.0, ot["ct"][1])
s.wire(490.0, ot["ct"][1], 490.0, 96.0)
s.glabel("B+1", 490.0, 96.0, 90)

# T2 secondary: bare 15 Ohm terminal and grounded COM (8 Ohm tap omitted)
s.wire(ot["sec_h"][0], ot["sec_h"][1], 522.0, ot["sec_h"][1])
s.glabel("LS_15R", 522.0, ot["sec_h"][1], 0)
s.wire(ot["sec_c"][0], ot["sec_c"][1], 518.0, ot["sec_c"][1])
s.wire(518.0, ot["sec_c"][1], 518.0, 126.0)
s.gnd(518.0, 126.0)
s.text("T2: 1.7 kOhm a-a, 430 V", 492.0, 136.0, 1.1)
s.text("L/S: 15 Ohm, COM (8 Ohm tap not drawn)", 492.0, 141.0, 1.1)


# ==================== POWER SUPPLY — 4×BY100 BRIDGE ========================
PY = 232.0
s.text("Power supply — T1 (350 V), 4xBY100 bridge, L1 (10 H 250 mA), R35 (18 kOhm bleeder)",
       14, 206, 1.6)

# Mains input QS1 (L, E, N), DPST switch SW1a/SW1b, F1 3A, SEL1 115-245V -> T1
s.sym("CONN3", "QS1", "3-pin", 22, PY, rot=180, lx=-4.0, ly=-8.5)
# Pin 2 (earth, middle at x=22, y=PY+5.08) -> GND
s.wire(22, PY + 5.08, 22, PY + 14.0)
s.gnd(22, PY + 14.0)

# Pin 3 (live, x=18.19, y=PY+5.08) -> around left up to PY-5.08 -> SW1a -> F1 3A -> SEL1 -> T1 pri1
s.wire(18.19, PY + 5.08, 18.19, PY + 9.0)
s.wire(18.19, PY + 9.0, 12.0, PY + 9.0)
s.wire(12.0, PY + 9.0, 12.0, PY - 5.08)
sw1a_l, sw1a_r = s.switch("SW1a", "DPST", 34.0, PY - 5.08)
s.wire(12.0, PY - 5.08, sw1a_l, PY - 5.08)
f1l, f1r = s.fuse("F1", "3A", 52.0, PY - 5.08)
s.wire(sw1a_r, PY - 5.08, f1l, PY - 5.08)
sel_l, sel_r = s.switch("SEL1", "115-245V", 70.0, PY - 5.08)
s.wire(f1r, PY - 5.08, sel_l, PY - 5.08)

# Pin 1 (neutral, x=25.81, y=PY+5.08) -> SW1b -> T1 pri2
sw1b_l, sw1b_r = s.switch("SW1b", "DPST", 44.0, PY + 5.08)
s.wire(25.81, PY + 5.08, sw1b_l, PY + 5.08)

# Power transformer T1 (350 V bridge secondary; T1.4 CT unwired per sch_open_pins.yaml)
t1 = s.pt("T1", "350V", 96.0, PY, lx=-5.0, ly=-12.5)
s.wire(sel_r, PY - 5.08, t1["pri1"][0], t1["pri1"][1])
s.wire(sw1b_r, PY + 5.08, t1["pri2"][0], t1["pri2"][1])
s.text("SEL1 taps: 115 / 160 / 205 / 225 / 245 V", 28.0, PY + 18.0, 1.05)

# C17 (.1u, 1000 V) across T1 350 V secondary
s.wire(t1["ht_a"][0], t1["ht_a"][1], 116.0, t1["ht_a"][1])
s.wire(t1["ht_b"][0], t1["ht_b"][1], 116.0, t1["ht_b"][1])
s.junction(116.0, t1["ht_a"][1])
s.junction(116.0, t1["ht_b"][1])
s.wire(116.0, t1["ht_a"][1], 116.0, PY - 3.81)
s.sym("C", "C17", ".1u 1000V", 116.0, PY, lx=2.6, ly=-1.0)
s.wire(116.0, PY + 3.81, 116.0, t1["ht_b"][1])

# Route HT_A (top) and HT_B (bottom) to bridge rectifier D1-D4 (4xBY100)
# D1/D3 left column at x=150 (fed by HT_A), D2/D4 right column at x=174 (fed by HT_B)
# rot=90: anode at bottom (+5.08), cathode at top (-5.08) -> top bus = DC+, bottom bus = GND
BR_TOP = 216.0
BR_MID = 232.0
BR_BOT = 248.0
s.wire(116.0, t1["ht_a"][1], 138.0, t1["ht_a"][1])
s.wire(138.0, t1["ht_a"][1], 138.0, BR_MID)
s.wire(138.0, BR_MID, 150.0, BR_MID)

s.wire(116.0, t1["ht_b"][1], 134.0, t1["ht_b"][1])
s.wire(134.0, t1["ht_b"][1], 134.0, 264.0)
s.wire(134.0, 264.0, 186.0, 264.0)
s.wire(186.0, 264.0, 186.0, BR_MID)
s.wire(186.0, BR_MID, 174.0, BR_MID)

for x, dU, dL in [(150.0, "D2", "D1"), (174.0, "D4", "D3")]:
    s.sym("DIODE_SS", dU, "BY100", x, 224.0, rot=90, lx=2.6, ly=-1.0)
    s.wire(x, 218.92, x, BR_TOP)
    s.wire(x, 229.08, x, BR_MID)
    s.sym("DIODE_SS", dL, "BY100", x, 240.0, rot=90, lx=2.6, ly=-1.0)
    s.wire(x, 234.92, x, BR_MID)
    s.wire(x, 245.08, x, BR_BOT)
    s.junction(x, BR_MID)

# Bridge negative bus -> GND
s.wire(150.0, BR_BOT, 174.0, BR_BOT)
s.junction(162.0, BR_BOT)
s.wire(162.0, BR_BOT, 162.0, 254.0)
s.gnd(162.0, 254.0)

# Bridge positive bus -> F2 (1A HT fuse) -> C18 (100u, B+1 +430 V) -> L1 -> C19 + R35 -> B+2
s.wire(150.0, BR_TOP, 174.0, BR_TOP)
s.junction(174.0, BR_TOP)
f2l, f2r = s.fuse("F2", "1A", 194.0, BR_TOP)
s.wire(174.0, BR_TOP, f2l, BR_TOP)
s.wire(f2r, BR_TOP, 214.0, BR_TOP)
s.junction(214.0, BR_TOP)

# B+1 (+430 V reservoir) take-off upward + C18 (100u) downward
s.wire(214.0, BR_TOP, 214.0, 206.0)
s.glabel("B+1", 214.0, 206.0, 90)
s.wire(214.0, BR_TOP, 214.0, 225.19)
s.sym("C", "C18", "100u", 214.0, 229.0, lx=2.6)
s.gnd(214.0, 232.81)

# Choke L1 (10 H 250 mA)
l1l, l1r = s.choke("L1", "10H", 238.0, BR_TOP)
s.wire(214.0, BR_TOP, l1l, BR_TOP)
s.wire(l1r, BR_TOP, 260.0, BR_TOP)
s.junction(260.0, BR_TOP)

# C19 (100u) and R35 (18k bleeder) on post-choke rail B+2
s.wire(260.0, BR_TOP, 260.0, 225.19)
s.sym("C", "C19", "100u", 260.0, 229.0, lx=2.6)
s.gnd(260.0, 232.81)

s.wire(260.0, BR_TOP, 280.0, BR_TOP)
s.junction(280.0, BR_TOP)
s.wire(280.0, BR_TOP, 280.0, 225.19)
s.sym("R", "R35", "18k", 280.0, 229.0, lx=2.6)
s.gnd(280.0, 232.81)

# B+2 take-off upward, plus three parallel rail droppers (R17/C10, R9/C5, R6/C1)
s.wire(280.0, BR_TOP, 296.0, BR_TOP)
s.junction(296.0, BR_TOP)
s.wire(296.0, BR_TOP, 296.0, 206.0)
s.glabel("B+2", 296.0, 206.0, 90)

# Three parallel droppers off B+2 (y = 216, 236, 256)
s.wire(296.0, BR_TOP, 312.0, BR_TOP)
s.wire(312.0, BR_TOP, 312.0, 256.0)
s.junction(312.0, 236.0)
for dy, rref, rval, cref, cval, rail in [
    (216.0, "R17", "2.2k", "C10", "50u", "B+V3"),
    (236.0, "R9",  "10k",  "C5",  "32u", "B+V2"),
    (256.0, "R6",  "22k",  "C1",  "8u",  "B+V1"),
]:
    rl, rr = s.series_h("R", rref, rval, 326.0, dy)
    s.wire(312.0, dy, rl, dy)
    s.wire(rr, dy, 344.0, dy)
    s.junction(344.0, dy)
    s.wire(344.0, dy, 360.0, dy)
    s.glabel(rail, 360.0, dy, 0)
    s.wire(344.0, dy, 344.0, dy + 4.19)
    s.sym("C", cref, cval, 344.0, dy + 8.0, lx=2.6)
    s.gnd(344.0, dy + 11.81)

# Heaters & pilot lamp PL1 (annotation layer — cleanly below V7 cathode ground)
s.text("Heaters & pilot lamp (annotation)", 400.0, 222.0, 1.5)
pl1 = s.lamp("PL1", "6.3V", 422.0, 242.0, lx=4.5, ly=-3.5)
s.wire(pl1["hi"][0], pl1["hi"][1], 422.0, 232.0)
s.glabel("HEAT_X", 422.0, 232.0, 90)
s.wire(pl1["lo"][0], pl1["lo"][1], 422.0, 252.0)
s.glabel("HEAT_Y", 422.0, 252.0, 270)
s.text("T1: 3.15-0-3.15 V x/y (V1-V3 + PL1) and 3.15-0-3.15 V unlabelled (V4-V7 inferred), CTs grounded",
       400.0, 264.0, 1.05)


s.write(OUT)
print(f"wrote {OUT}")
