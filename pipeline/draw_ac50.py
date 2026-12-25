#!/usr/bin/env python3
"""Generate amps/ac50/schematic.kicad_sch from the stage-template library.

Vox AC50 Mark 1 (valve-rectified, single channel) — redrawn from the circuit
facts on JMI drawing OS/044 ("AC 50 AMPLIFIER CIRCUIT", archived at
voxac50.org.uk). Nothing is traced: this is a clean redraw from the values
that sheet prints.

Designators R1–R20 and VR1 are handwritten on the archived OS/044; unnumbered parts continue
the same sequential numbering (R21–R30, C1–C18, VR2–VR4, V1–V6, D1, PL1, CH1,
T1, T2, F1, F2, SW1a/SW1b, J1–J2). Decimal component notation matches OS/044.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "ac50" / "schematic.kicad_sch"
s = Sch()

# ============================== NOTES ======================================
s.note(
    "Drawn from JMI OS/044 ('AC 50 AMPLIFIER CIRCUIT'). R1–R20 and VR1 are handwritten on the archived copy; "
    "all other designators are ours. Rails: B+1 (reservoir, assumed 440 V — not printed), B+2 (post-choke), "
    "B+3 (PI), B+4 (V2), B+5 (V1). Fixed bias: −32 to −35 V printed (modelled at −33.5 V)."
)
s.note(
    "No valve pin numbers are printed on OS/044: pin assignments and triode-half order follow standard basing "
    "and are ours. Only one half of the 12AU7 (V1) is drawn on OS/044. No capacitor voltage ratings, no VR1 taper, "
    "and no resistor wattages beyond 22 Ω 6 W (R26) and 800 Ω 5 W (R25) are printed."
)
s.note(
    "No sheet shows which end of a control is clockwise. The Bass control's earthed "
    "end is taken as clockwise, because bass is strongest there."
)
s.note(
    "CH1 is read as 8 H; a dot before the 8 on OS/044 leaves .8 H possible. No type is printed for bias diode D1. "
    "VR4's bottom lug is left open as drawn (fail-safe rheostat via R30). No standby switch is drawn, and no lamp but the neon."
)
s.note(
    "Mains selector takes fused L to the 115, 160, 205, 225 or 245 V tap (T1 primary). "
    "Heater windings (GZ34, voltage not printed; 6.3 V 3 A and 6.3 V 2 A, both centre-tapped to chassis) are omitted from the drawing. "
    "OS/044 draws separate bare 15 Ω and 8 Ω terminals and a common (no speaker jack); one lead stands for both taps here."
)

# ================= INPUTS & V1 (12AU7, ONE HALF DRAWN) =====================
s.caption("Inputs & V1 — 12AU7 (one half drawn)", 16, 28, 1.55)

# Two switched 1/4 in jacks, both normalling contacts tied to sleeve/ground.
# J1 tip -> R1 68k -> V1A grid; J2 tip -> R2/R3 junction -> R2 68k -> V1A grid, R3 1M -> GND.
j1 = s.jack_sw("J1", "1/4 in", 20, 50 + 2.54, mirror=True)
j2 = s.jack_sw("J2", "1/4 in", 20, 74 + 2.54, mirror=True)

# Ground both sleeves and normalling contacts cleanly on separate short stubs
for j, y in [(j1, 50), (j2, 74)]:
    s.wire(j["norm"][0], j["norm"][1], 30, j["norm"][1])
    s.wire(j["sleeve"][0], j["sleeve"][1], 30, j["sleeve"][1])
    s.wire(30, j["norm"][1], 30, j["sleeve"][1] + 4.0)
    s.junction(30, j["sleeve"][1])
    s.gnd(30, j["sleeve"][1] + 4.0)

r1l, r1r = s.series_h("R", "R1", "68k", 44, 50)
s.wire(j1["tip"][0], 50, r1l, 50)
s.wire(r1r, 50, 58, 50)

# J2 tip -> R3 (1M to GND) junction at x=38, then R2 (68k) -> x=58 grid bus
s.wire(j2["tip"][0], 74, 38, 74)
s.junction(38, 74)
s.sym("R", "R3", "1M", 38, 74 + 3.81, lx=2.6)
s.gnd(38, 74 + 7.62)
r2l, r2r = s.series_h("R", "R2", "68k", 48, 74)
s.wire(38, 74, r2l, 74)
s.wire(r2r, 74, 58, 74)

# Grid bus to V1A (y=62)
s.wire(58, 50, 58, 74)
s.junction(58, 62)
v1a = s.triode("V1A", "12AU7", 74, 62)
s.wire(58, 62, v1a["g"][0], 62)

# V1A plate load R5 (100k) to B+5 and cathode R4 (1.5k) || C1 (25u)
s.plate_load("R5", "100k", v1a["p"], "B+5")
P1_TEE = v1a["p"][1] - 3.48   # 50.9
s.wire(74, v1a["k"][1], 74, 74)
s.shunt_rc("R4", "1.5k", "C1", "25u", 74, 74, dx=8.89)

# Interstage coupler C2 (.022u) -> Volume VR1 (500k) with C3 (100p) bright cap
s.junction(74, P1_TEE)
c2l, c2r = s.series_h("C", "C2", ".022u", 92, P1_TEE)
s.wire(74, P1_TEE, c2l, P1_TEE)
s.wire(c2r, P1_TEE, 108, P1_TEE)
s.junction(108, P1_TEE)
# VR1 top lug at (108, 62) -> pot centred at (108, 65.81), bottom at 69.62 -> GND
s.wire(108, P1_TEE, 108, 62)
s.sym("POT", "VR1", "500k", 108, 65.81, lx=-10.0)
s.wire(108, 69.62, 108, 74)
s.gnd(108, 74)
# Bright cap C3 (100p) from VR1 top (108, P1_TEE) over to VR1 wiper line (124, 65.81)
c3l, c3r = s.series_h("C", "C3", "100p", 116, P1_TEE)
s.wire(108, P1_TEE, c3l, P1_TEE)
s.wire(c3r, P1_TEE, 124, P1_TEE)
s.wire(124, P1_TEE, 124, 65.81)
s.wire(113.08, 65.81, 124, 65.81)
s.junction(124, 65.81)

# =========== V2 (12AX7): TOP BOOST GAIN + CATHODE FOLLOWER =================
s.caption("V2 — Top Boost gain stage & cathode follower", 132, 28, 1.55)

v2a = s.triode("V2A", "12AX7", 142, 65.81)
s.wire(124, 65.81, v2a["g"][0], 65.81)
s.plate_load("R7", "100k", v2a["p"], "B+4")
P2_TEE = v2a["p"][1] - 3.48   # 54.71
s.wire(142, v2a["k"][1], 142, 78)
s.shunt_rc("R6", "1.5k", "C4", "25u", 142, 78, dx=8.89)

# Direct-coupled V2B cathode follower: grid from P2_TEE, plate straight to B+4
v2b = s.triode("V2B", "12AX7", 174, 65.81)
s.junction(142, P2_TEE)
s.wire(142, P2_TEE, 160, P2_TEE)
s.wire(160, P2_TEE, 160, 65.81)
s.wire(160, 65.81, v2b["g"][0], 65.81)
s.wire(v2b["p"][0], v2b["p"][1], v2b["p"][0], 46)
s.glabel("B+4", v2b["p"][0], 46, 90)
# V2B cathode load R9 (56k) to GND; tone stack taps off at y=78
s.wire(174, v2b["k"][1], 174, 78)
s.junction(174, 78)
s.sym("R", "R9", "56k", 174, 78 + 3.81, lx=-9.0)
s.gnd(174, 78 + 7.62)

# ============ TONE STACK (3-TERMINAL BASS DIVIDER + R11 10K) ===============
s.caption("Tone stack — 3-terminal Bass divider", 190, 28, 1.55)

# Feed from V2B cathode (174, 78) to TS_X = 192
TS_IN = 192.0
s.wire(174, 78, TS_IN, 78)
s.junction(TS_IN, 78)

# Upper branch: C5 (47p) up at y=58 -> VR2 (1M log Treble) top lug at (216, 58)
s.wire(TS_IN, 78, TS_IN, 58)
c5l, c5r = s.series_h("C", "C5", "47p", 204, 58)
s.wire(TS_IN, 58, c5l, 58)
s.wire(c5r, 58, 216, 58)
s.wire(216, 58, 216, 62)
s.sym("POT", "VR2", "1M log treb", 216, 65.81, lx=6.0, ly=-6.0)
# Treble wiper (221.08, 65.81) -> C8 (.01u) -> V3A grid at y=65.81
s.wire(221.08, 65.81, 240, 65.81)

# N2 (slope foot, (192, 96)): R10, C6, C7.  N4 (216, 96): C6, VR2 bottom, VR3 top.
# N5 (244, 106): C7, VR3 wiper, R11 to ground.  VR3 bottom to ground.
s.wire(TS_IN, 78, TS_IN, 84.19)
s.sym("R", "R10", "100k", TS_IN, 88.0, lx=-10.0)
s.wire(TS_IN, 91.81, TS_IN, 96)
s.junction(TS_IN, 96)

# C6 (.022u) from N2 (192, 96) to N4 (216, 96)
c6l, c6r = s.series_h("C", "C6", ".022u", 204, 96)
s.wire(TS_IN, 96, c6l, 96)
s.wire(c6r, 96, 216, 96)
s.junction(216, 96)
s.wire(216, 69.62, 216, 96)          # VR2 bottom lug -> N4
s.wire(216, 96, 228, 96)             # N4 -> VR3 top lug column
s.wire(228, 96, 228, 102.19)
s.sym("POT", "VR3", "1M log bass", 228, 106.0, mirror="x", lx=-14.0, ly=4.0)  # pin 1 (clockwise) earthed
s.wire(228, 109.81, 228, 114)
s.gnd(228, 114)

# C7 (.022u) from N2 (192, 96) down along y=126 (well below VR3 GND) to N5 (244, 106)
s.wire(TS_IN, 96, TS_IN, 126)
c7l, c7r = s.series_h("C", "C7", ".022u", 218, 126)
s.wire(TS_IN, 126, c7l, 126)
s.wire(c7r, 126, 244, 126)
s.wire(244, 126, 244, 106)
s.wire(233.08, 106, 254, 106)        # VR3 wiper -> N5 -> R11 top
s.junction(244, 106)
s.sym("R", "R11", "10k", 254, 106 + 3.81, lx=2.6)
s.gnd(254, 106 + 7.62)

# ============ V3 (12AX7): LONG-TAILED-PAIR PHASE INVERTER ==================
s.caption("V3 — long-tailed-pair phase inverter (no negative feedback)", 266, 28, 1.55)

# C8 (.01u) from Treble wiper wire (240, 65.81) -> V3A grid at y=65.81
c8l, c8r = s.series_h("C", "C8", ".01u", 252, 65.81)
s.wire(240, 65.81, c8l, 65.81)

GC = 270.0
v3a = s.triode("V3A", "12AX7", 282, 65.81)
v3b = s.triode("V3B", "12AX7", 282, 122.0)

s.wire(c8r, 65.81, GC, 65.81)
s.junction(GC, 65.81)
s.wire(GC, 65.81, v3a["g"][0], 65.81)

# V3B grid AC ground cap C9 (.1u) to GND
s.wire(260, 122.0, GC, 122.0)
s.junction(GC, 122.0)
s.wire(GC, 122.0, v3b["g"][0], 122.0)
s.sym("C", "C9", ".1u", 260, 122.0 + 3.81, lx=-8.4)
s.gnd(260, 122.0 + 7.62)

# Equal 100k anode loads R13 (V3A) and R17 (V3B) to B+3
s.plate_load("R13", "100k", v3a["p"], "B+3")
s.plate_load("R17", "100k", v3b["p"], "B+3")
P3A_TEE = v3a["p"][1] - 3.48         # 54.71
P3B_TEE = v3b["p"][1] - 3.48         # 110.90

# Grid leaks R12 (1M) and R18 (1M) between GC (65.81) and GC (122.0) -> tail junction JPI at y=94
s.wire(GC, 65.81, GC, 74.19)
s.sym("R", "R12", "1M", GC, 78.0, lx=-8.8)
s.wire(GC, 81.81, GC, 102.19)
s.sym("R", "R18", "1M", GC, 106.0, lx=-8.8)
s.wire(GC, 109.81, GC, 122.0)
s.junction(GC, 92.0)
s.wire(GC, 92.0, 298, 92.0)

# Shared cathodes -> R16 (1.2k) -> JPI (298, 92.0) -> R15 (47k) -> GND
s.wire(282, v3a["k"][1], 282, 78)
s.wire(282, 78, 298, 78)
s.wire(282, v3b["k"][1], 282, 134)
s.wire(282, 134, 290, 134)
s.wire(290, 78, 290, 134)
s.junction(290, 78)
s.wire(298, 78, 298, 80.19)
s.sym("R", "R16", "1.2k", 298, 84.0, lx=2.6)
s.wire(298, 87.81, 298, 92.0)
s.junction(298, 92.0)
s.sym("R", "R15", "47k", 298, 92.0 + 3.81, lx=2.6)
s.gnd(298, 92.0 + 7.62)

# Phase-inverter output labels (preserving OS/044 phase pairing: V3A -> V5 lower, V3B -> V4 upper)
s.junction(282, P3A_TEE)
s.wire(282, P3A_TEE, 308, P3A_TEE)
s.glabel("PI-A", 308, P3A_TEE, 0)

s.junction(282, P3B_TEE)
s.wire(282, P3B_TEE, 308, P3B_TEE)
s.glabel("PI-B", 308, P3B_TEE, 0)

# ============ OUTPUT STAGE — 2 × EL34 (FIXED BIAS) & T2 ====================
s.caption("Output — 2 × EL34 (fixed bias), 3.5 kΩ a-a output transformer", 326, 28, 1.55)

# Screen dropper R25 (800 5W) feeding the shared screen bus between V4 and V5
# Place R25 cleanly to the right of the EL34 screens, feeding from B+2!
EL_X = 376.0
for g1_y, dlab, cref, glref, stref, scref, vref in [
    (60.0, "PI-B", "C11", "R20", "R21", "R23", "V4"),
    (114.0, "PI-A", "C10", "R19", "R22", "R24", "V5"),
]:
    s.glabel(dlab, 326, g1_y, 180)
    cl, cr = s.series_h("C", cref, ".1u", 336, g1_y)
    s.wire(326, g1_y, cl, g1_y)
    s.wire(cr, g1_y, 346, g1_y)
    s.junction(346, g1_y)
    s.sym("R", glref, "220k", 346, g1_y + 3.81, lx=-10.0)
    s.wire(346, g1_y + 7.62, 346, g1_y + 11.5)
    s.glabel("-BIAS", 346, g1_y + 11.5, 270)
    sl, sr = s.series_h("R", stref, "47k", 356, g1_y)
    s.wire(346, g1_y, sl, g1_y)
    p = s.pentode(vref, "EL34", EL_X, g1_y, lx=-14.0, ly=4.4)
    s.wire(sr, g1_y, p["g1"][0], g1_y)
    # Screen stopper (100 Ohm) out to shared screen rail SCR at x=402
    s.wire(p["g2"][0], p["g2"][1], 386.19, p["g2"][1])
    sc1, sc2 = s.series_h("R", scref, "100", 390, p["g2"][1])
    s.wire(sc2, p["g2"][1], 402, p["g2"][1])
    # Grounded cathode (suppressor g3 tied to cathode pin 8)
    s.wire(EL_X, p["k"][1], EL_X, p["k"][1] + 4.0)
    s.gnd(EL_X, p["k"][1] + 4.0)
    if vref == "V4":
        p4 = p
    else:
        p5 = p

# Shared screen bus x=402 between V4 screen stopper and V5 screen stopper -> R25 (800 5W) -> B+2
s.wire(402, p4["g2"][1], 402, p5["g2"][1])
SCR_Y = 87.0
s.junction(402, SCR_Y)
s.wire(402, SCR_Y, 408, SCR_Y)
s.wire(408, SCR_Y, 408, 130)
r25l, r25r = s.series_h("R", "R25", "800 5W", 416, 130)
s.wire(408, 130, r25l, 130)
s.wire(r25r, 130, 426, 130)
s.glabel("B+2", 426, 130, 0)

# Output transformer T2 (3.5k a-a, CT on reservoir B+1, bare 15/8/common secondary terminals)
t2 = s.ot_pp("T2", "3.5k a-a", 442, 87.0, lx=-6.0, ly=-12.5)
s.wire(p4["p"][0], p4["p"][1], p4["p"][0], 44)
s.wire(p4["p"][0], 44, 424, 44)
s.wire(424, 44, 424, t2["pri_a"][1])
s.wire(424, t2["pri_a"][1], t2["pri_a"][0], t2["pri_a"][1])

s.wire(p5["p"][0], p5["p"][1], p5["p"][0], 98)
s.wire(p5["p"][0], 98, 424, 98)
s.wire(424, 98, 424, t2["pri_b"][1])
s.wire(424, t2["pri_b"][1], t2["pri_b"][0], t2["pri_b"][1])

s.wire(t2["ct"][0], t2["ct"][1], 426, t2["ct"][1])
s.glabel("B+1", 426, t2["ct"][1], 180)

s.wire(t2["sec_h"][0], t2["sec_h"][1], 460, t2["sec_h"][1])
s.glabel("SPKR 8/15Ω", 460, t2["sec_h"][1], 0)
s.wire(t2["sec_c"][0], t2["sec_c"][1], 460, t2["sec_c"][1])
s.gnd(460, t2["sec_c"][1])

# ======================= POWER SUPPLY (BOTTOM LEFT) ========================
s.caption("Power — 375–0–375 V, GZ34, 22 Ω 6 W surge, 8 H 100 mA choke", 16, 152, 1.55)

PY = 178.0
# Mains L -> SW1a (DPST) -> F1 (3A anti-surge) -> TO SELECTOR; TAP 245V -> T1 pri1
s.glabel("MAINS L", 18, PY - 5.08, 180)
l1a, r1a = s.switch("SW1a", "DPST", 30, PY - 5.08)
s.wire(18, PY - 5.08, l1a, PY - 5.08)
f1l, f1r = s.fuse("F1", "3A", 44, PY - 5.08)
s.wire(r1a, PY - 5.08, f1l, PY - 5.08)
s.wire(f1r, PY - 5.08, 52, PY - 5.08)
s.glabel("TO SELECTOR", 52, PY - 5.08, 0)

# Mains N -> SW1b (DPST) -> T1 pri2
s.glabel("MAINS N", 18, PY + 5.08, 180)
l1b, r1b = s.switch("SW1b", "DPST", 30, PY + 5.08)
s.wire(18, PY + 5.08, l1b, PY + 5.08)

t1 = s.pt("T1", "375-0-375 V", 82, PY, lx=-6.0, ly=-12.0)
s.wire(r1b, PY + 5.08, t1["pri2"][0], PY + 5.08)
s.wire(66, PY - 5.08, t1["pri1"][0], PY - 5.08)
s.wire(66, PY - 5.08, 66, PY - 10.0)
s.glabel("TAP 245V", 66, PY - 10.0, 90)

# HT secondary: ht_a -> HT_A, ht_b -> HT_B, ht_ct -> F2 (750 mA) -> GND
s.wire(t1["ht_a"][0], t1["ht_a"][1], 100, t1["ht_a"][1])
s.glabel("HT_A", 100, t1["ht_a"][1], 0)
s.wire(t1["ht_b"][0], t1["ht_b"][1], 100, t1["ht_b"][1])
s.glabel("HT_B", 100, t1["ht_b"][1], 0)
f2l, f2r = s.fuse("F2", "750mA", 102, PY)
s.wire(t1["ht_ct"][0], t1["ht_ct"][1], f2l, PY)
s.wire(f2r, PY, 112, PY)
s.gnd(112, PY)

# GZ34 rectifier (V6A, V6B) -> R26 (22 6W) -> B+1 (C12 32u) -> CH1 (8H 100mA) -> B+2 (C13 32u)
for x, ref, ht in [(134, "V6A", "HT_A"), (152, "V6B", "HT_B")]:
    s.glabel(ht, x, 162, 90)
    s.wire(x, 162, x, 167.38)
    s.diode_tube(ref, "GZ34", x, 175.0, lx=(-12.0 if ref == "V6A" else 6.0))
    s.wire(x, 182.62, x, 188.0)

s.wire(134, 188.0, 162.19, 188.0)
s.junction(152, 188.0)
r26l, r26r = s.series_h("R", "R26", "22 6W", 166.0, 188.0)
s.wire(r26r, 188.0, 182.0, 188.0)
s.junction(182.0, 188.0)
s.wire(182.0, 188.0, 182.0, 182.0)
s.glabel("B+1", 182.0, 182.0, 90)
s.sym("C", "C12", "32u", 182.0, 188.0 + 3.81, lx=-8.2)
s.gnd(182.0, 188.0 + 7.62)

# Choke CH1 (8H, 100 mA) -> B+2 (C13 32u)
ch_l, ch_r = s.choke("CH1", "8H", 200.0, 188.0, lx=-4.0, ly=-7.2)
s.wire(182.0, 188.0, ch_l, 188.0)
s.wire(ch_r, 188.0, 222.0, 188.0)
s.junction(222.0, 188.0)
s.wire(222.0, 188.0, 222.0, 182.0)
s.glabel("B+2", 222.0, 182.0, 90)
s.sym("C", "C13", "32u", 222.0, 188.0 + 3.81, lx=2.6)
s.gnd(222.0, 188.0 + 7.62)

# Three parallel preamp droppers off B+2 (matching OS/044 top HT bus!)
# B+2 -> R14 (22k) -> B+3 (C16 16u) [PI]
# B+2 -> R8  (10k) -> B+4 (C15 32u) [V2]
# B+2 -> R27 (22k) -> B+5 (C14 16u) [V1]
s.caption("Preamp decoupling — three parallel branches off B+2", 242, 152, 1.55)
for x0, rref, rval, cref, cval, rail in [
    (250.0, "R14", "22k", "C16", "16u", "B+3"),
    (296.0, "R8",  "10k", "C15", "32u", "B+4"),
    (342.0, "R27", "22k", "C14", "16u", "B+5"),
]:
    s.glabel("B+2", x0, 174.0, 180)
    rl, rr = s.series_h("R", rref, rval, x0 + 10.0, 174.0)
    s.wire(x0, 174.0, rl, 174.0)
    s.wire(rr, 174.0, x0 + 28.0, 174.0)
    s.junction(x0 + 20.0, 174.0)
    s.sym("C", cref, cval, x0 + 20.0, 174.0 + 3.81, lx=2.6)
    s.gnd(x0 + 20.0, 174.0 + 7.62)
    s.glabel(rail, x0 + 28.0, 174.0, 0)

# ================= FIXED-BIAS SUPPLY (NEON-CLAMPED) ========================
s.caption("Fixed bias — neon-clamped off 375 V leg (−32 to −35 V printed)", 242, 200, 1.55)

BY = 218.0
s.glabel("HT_A", 250.0, BY, 180)
r28l, r28r = s.series_h("R", "R28", "330k", 262.0, BY)
s.wire(250.0, BY, r28l, BY)
s.wire(r28r, BY, 276.0, BY)
s.junction(276.0, BY)
# Neon shunt clamp PL1 to GND
pl1 = s.lamp("PL1", "neon", 276.0, BY + 7.5, lx=-10.0, ly=-1.0)
s.wire(276.0, BY, pl1["hi"][0], pl1["hi"][1])
s.wire(pl1["lo"][0], pl1["lo"][1], 276.0, BY + 15.0)
s.gnd(276.0, BY + 15.0)

# D1: cathode left (neon side), anode right (C17), as OS/044 draws it = rot=180
s.sym("DIODE_SS", "D1", "diode", 290.0, BY, rot=180, lx=-4.0, ly=-5.0, label_rot=0)
s.wire(276.0, BY, 284.92, BY)
s.wire(295.08, BY, 304.0, BY)
s.junction(304.0, BY)
s.sym("C", "C17", "8u", 304.0, BY + 3.81, lx=2.6)
s.gnd(304.0, BY + 7.62)

# R29 (220k) -> C18 (8u, + to GND) -> VR4 (250k lin, wiper via R30 100k to GND, bottom open) -> -BIAS
r29l, r29r = s.series_h("R", "R29", "220k", 322.0, BY)
s.wire(304.0, BY, r29l, BY)
s.wire(r29r, BY, 338.0, BY)
s.junction(338.0, BY)
s.sym("C", "C18", "8u", 338.0, BY + 3.81, lx=2.6)
s.gnd(338.0, BY + 7.62)

s.wire(338.0, BY, 356.0, BY)
s.junction(356.0, BY)
s.wire(356.0, BY, 356.0, BY + 4.19)
s.sym("POT", "VR4", "250k lin bias", 356.0, BY + 8.0, lx=-14.0, ly=3.5)
# VR4 bottom lug (356, BY + 11.81) intentionally left open as drawn on OS/044 (waived in sch_open_pins.yaml)
# VR4 wiper (361.08, BY + 8.0) -> R30 (100k) -> GND
s.wire(361.08, BY + 8.0, 372.0, BY + 8.0)
s.sym("R", "R30", "100k", 372.0, BY + 8.0 + 3.81, lx=2.6)
s.gnd(372.0, BY + 8.0 + 7.62)

s.wire(356.0, BY, 390.0, BY)
s.glabel("-BIAS", 390.0, BY, 0)

s.write(OUT, [
    "Vox AC50 Mark 1-style (JMI OS/044) — single-channel 12AU7 (one half drawn), 12AX7 Top Boost gain + CF tone stack, 12AX7 LTP PI, 2 × EL34 fixed bias, GZ34.",
    "Board layout not drawn.",
])
print(f"wrote {OUT}")
