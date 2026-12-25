#!/usr/bin/env python3
"""Generate amps/ac50-mk3/schematic.kicad_sch from the stage-template library.

Values per JMI drawing OS/072, "A.C 50/4 AMPLIFIER MK III" (Issue 1 dated
7-1-65, Issue 2 14-10-65 Brimistor added, Issue 3 1-12-65 C17 changed from
100 pF to 150 pF and Brilliant switch added) — see amps/ac50-mk3/meta.yaml for
sources. Redrawn from circuit facts; never a trace of a factory drawing.

Top band: Normal channel (J1/J2, V1A ECC82, RV1, V2A/V2B ECC83 + cathode-
follower Treble/Bass tone stack, R12 mixer).
Middle band: Brilliant channel (J3/J4, V1B ECC82, C15/C17/SW2, RV6, V6A/V6B
ECC83 + cathode-follower Treble/Bass tone stack, R42 mixer).
Right-center: V3 ECC83 floating (self-balancing) paraphase phase inverter.
Top-right: individual 25 kΩ bias presets (RV5/RV4 over R23 12 kΩ), V4/V5 EL34
push-pull output stage with 47 Ω cathode sensing resistors (R27/R28) and T2
3.5 kΩ output transformer with permanent 470 Ω 3 W load R32.
Bottom band: mains input (SW1, F1, SEL1, T1 380 V 250 mA / 6.3 V 4 A CT),
4×BY100 bridge (F2 750 mA in negative return), CZ4 Brimistor, L1 8 H 100 mA
choke, preamp droppers, and capacitive-dropper −200 V / −50 V bias supply.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "ac50-mk3" / "schematic.kicad_sch"
s = Sch()


def input_pair(j1ref, j2ref, r1ref, r2ref, leakref, y, gbx):
    """Two switched 1/4 in jacks (shunt tied to sleeve -> GND) with 68 kΩ
    grid stoppers onto grid bus `gbx`, and 1 MΩ leak at the lower jack tip."""
    ya, yb = y - 7.0, y + 7.0
    j1 = s.jack_sw(j1ref, "1/4 in", 16, ya + 2.54, mirror=True, lx=-7.5, ly=-6.6)
    j2 = s.jack_sw(j2ref, "1/4 in", 16, yb + 2.54, mirror=True, lx=-7.5, ly=5.2)

    # Shunt + sleeve grounded at x=25 for each jack (kept clear of tip wires)
    for j in (j1, j2):
        s.wire(j["norm"][0], j["norm"][1], 25, j["norm"][1])
        s.wire(j["sleeve"][0], j["sleeve"][1], 25, j["sleeve"][1])
        s.wire(25, j["norm"][1], 25, j["sleeve"][1])
        s.junction(25, j["sleeve"][1])
    s.wire(25, j1["sleeve"][1], 25, j2["norm"][1])
    s.wire(25, j2["sleeve"][1], 25, j2["sleeve"][1] + 2.5)
    s.gnd(25, j2["sleeve"][1] + 2.5)

    # Top stopper
    l1, r1 = s.series_h("R", r1ref, "68k", 40, ya)
    s.wire(j1["tip"][0], ya, l1, ya)
    s.wire(r1, ya, gbx, ya)

    # Bottom stopper + 1 MΩ leak on jack side of R2/R34
    l2, r2 = s.series_h("R", r2ref, "68k", 40, yb)
    s.wire(j2["tip"][0], yb, 31, yb)
    s.junction(31, yb)
    s.wire(31, yb, l2, yb)
    s.sym("R", leakref, "1M", 31, yb + 3.81, lx=2.4)
    s.gnd(31, yb + 7.62)
    s.wire(r2, yb, gbx, yb)

    # Vertical grid bus joining both stoppers
    s.wire(gbx, ya, gbx, yb)
    s.junction(gbx, y)


def channel_cf_tonestack(y, rail, va_ref, vb_ref, ra_ref, rk_ref, ck_ref,
                         rcf_ref, ct_ref, rs_ref, cb_ref, cm_ref, rf_ref,
                         bass_ref, treb_ref, mix_ref, mix_x):
    """V2A/V2B or V6A/V6B ECC83 gain stage + cathode follower + Vox Treble/Bass
    tone stack + 470 kΩ mixer resistor into `mix_x`. Returns (grid_in_x, mix_y)."""
    vx = 132.0
    va = s.triode(va_ref, "ECC83", vx, y, unit=2)
    s.plate_load(ra_ref, "100k", va["p"], rail)
    tee = va["p"][1] - 3.48  # y - 11.1

    # Cathode: 1.5 k || 25 u 25 V
    s.wire(vx, va["k"][1], vx, va["k"][1] + 2.0)
    s.shunt_rc(rk_ref, "1.5k", ck_ref, "25u 25V", vx, va["k"][1] + 2.0)

    # Direct-coupled cathode follower (grid at `tee`)
    cfx = 160.0
    vb = s.triode(vb_ref, "ECC83", cfx, tee, unit=1)
    s.junction(vx, tee)
    s.wire(vx, tee, vb["g"][0], tee)
    s.wire(cfx, vb["p"][1], cfx, vb["p"][1] - 4.0)
    s.glabel(rail, cfx, vb["p"][1] - 4.0, 90)

    # Follower cathode -> 56 k to GND + tone stack feed
    cfk_y = y + 3.0
    s.wire(cfx, vb["k"][1], cfx, cfk_y)
    s.junction(cfx, cfk_y)
    s.sym("R", rcf_ref, "56k", cfx, cfk_y + 3.81, lx=-9.2)
    s.gnd(cfx, cfk_y + 7.62)

    # Tone stack geometry (classic Vox Top Boost):
    #   Upper branch (y_tr = y - 9.0): 47 pF S/M -> RV3/RV8 top lug (pin 1)
    #   Slope branch (y_sl = y + 3.0): 100 k -> slope node (x=192, y_sl)
    #     - horizontal 0.022 u -> Treble bottom lug (pin 3) & Bass top lug (pin 1)
    #     - vertical   0.022 u -> Bass wiper (pin 2, facing left) & 10 k to GND
    y_tr = y - 11.0
    y_sl = cfk_y
    sx = 194.0
    px = 216.0
    y_treb = y - 5.0
    y_bass = y + 13.0

    # Feed column at x=170 up to treble cap and right into slope resistor
    s.wire(cfx, y_sl, 170, y_sl)
    s.junction(170, y_sl)
    s.wire(170, y_sl, 170, y_tr)
    ctl, ctr = s.series_h("C", ct_ref, "47p S/M", 184, y_tr)
    s.wire(170, y_tr, ctl, y_tr)
    s.wire(ctr, y_tr, px, y_tr)
    s.wire(px, y_tr, px, y_treb - 3.81)

    rsl, rsr = s.series_h("R", rs_ref, "100k", 181, y_sl)
    s.wire(170, y_sl, rsl, y_sl)
    s.wire(rsr, y_sl, sx, y_sl)
    s.junction(sx, y_sl)

    # C7 / C20 (0.022 u) from slope node to Treble bottom & Bass top
    c7l, c7r = s.series_h("C", cm_ref, ".022u", 205, y_sl)
    s.wire(sx, y_sl, c7l, y_sl)
    s.wire(c7r, y_sl, px, y_sl)
    s.junction(px, y_sl)
    s.wire(px, y_treb + 3.81, px, y_sl)
    s.wire(px, y_sl, px, y_bass - 3.81)

    # C6 / C19 (0.022 u) down from slope node to Bass wiper & R11/R41 (10 k) to GND
    s.wire(sx, y_sl, sx, y_sl + 1.19)
    s.sym("C", cb_ref, ".022u", sx, y_sl + 5.0, lx=-11.0)
    s.wire(sx, y_sl + 8.81, sx, y_bass)
    s.junction(sx, y_bass)
    s.sym("R", rf_ref, "10k", sx, y_bass + 3.81, lx=-9.0)
    s.gnd(sx, y_bass + 7.62)

    # Bass pot (1 M log, mirror="y" so wiper faces left at x = px - 5.08)
    s.sym("POT", bass_ref, "1M log", px, y_bass, rot=180, lx=3.0, label_rot=0)  # pin 1 (clockwise) earthed
    s.wire(sx, y_bass, px - 5.08, y_bass)
    s.wire(px, y_bass + 3.81, px, y_bass + 6.5)
    s.gnd(px, y_bass + 6.5)

    # Treble pot (1 M lin, wiper right -> 470 k mixer resistor to mix_x)
    s.sym("POT", treb_ref, "1M lin", px, y_treb, lx=-11.5, ly=-2.5)
    ml, mr = s.series_h("R", mix_ref, "470k", 232, y_treb)
    s.wire(px + 5.08, y_treb, ml, y_treb)
    s.wire(mr, y_treb, mix_x, y_treb)
    return va["g"][0], y_treb


# ================================ TITLE NOTES ==============================
s.note(
    "No sheet shows which end of a control is clockwise. The Bass control's earthed "
    "end is taken as clockwise, because bass is strongest there."
)
s.note("Rails: B+1 +470 V (C27/T2 CT) · B+2 +460 V (post-choke) · B+N +390 V · B+V1 +300 V · B+B (V6) · B+PI (V3) · −50 V bias (RV4/RV5 set for 2.2 V across 47 Ω).")

# ============================ NORMAL CHANNEL ===============================
Y1 = 56.0
MIX_X = 248.0
s.caption("Normal channel — V1A (ECC82) · RV1 Volume · V2 (ECC83) gain stage & cathode-follower tone stack", 14, 24, 1.55)
input_pair("J1", "J2", "R1", "R2", "R3", Y1, 52.0)

v1a = s.triode("V1A", "ECC82", 68, Y1, unit=2)
s.wire(52, Y1, v1a["g"][0], Y1)
s.plate_load("R5", "47k", v1a["p"], "B+V1")
T1A = v1a["p"][1] - 3.48
s.wire(68, v1a["k"][1], 68, v1a["k"][1] + 2.0)
s.shunt_rc("R4", "4.7k", "C2", "25u 25V", 68, v1a["k"][1] + 2.0)

# C1 .022u -> RV1 470k log -> V2A grid
s.junction(68, T1A)
c1l, c1r = s.series_h("C", "C1", ".022u", 86, T1A)
s.wire(68, T1A, c1l, T1A)
s.wire(c1r, T1A, 102, T1A)
s.wire(102, T1A, 102, Y1 - 3.81)
s.sym("POT", "RV1", "470k log", 102, Y1, lx=-13.0)
s.wire(102, Y1 + 3.81, 102, Y1 + 7.0)
s.gnd(102, Y1 + 7.0)

v2a_gx, mix_y1 = channel_cf_tonestack(
    Y1, "B+N", "V2A", "V2B", "R7", "R8", "C5",
    "R9", "C8", "R10", "C6", "C7", "R11", "RV2", "RV3", "R12", MIX_X,
)
s.wire(102 + 5.08, Y1, v2a_gx, Y1)

# =========================== BRILLIANT CHANNEL =============================
Y2 = 144.0
s.caption("Brilliant channel — V1B (ECC82) · C17/SW2 Bright (Issue 3) · RV6 Volume · V6 (ECC83) & tone stack", 14, 110, 1.55)
input_pair("J3", "J4", "R33", "R34", "R35", Y2, 52.0)

v1b = s.triode("V1B", "ECC82", 68, Y2, unit=1)
s.wire(52, Y2, v1b["g"][0], Y2)
s.plate_load("R36a", "100k", v1b["p"], "B+V1")
T1B = v1b["p"][1] - 3.48
s.wire(68, v1b["k"][1], 68, v1b["k"][1] + 2.0)
s.shunt_rc("R36b", "1.5k", "C14", "25u 25V", 68, v1b["k"][1] + 2.0)

# C15 500p S/M -> RV6 470k log, plus switched bright cap C17 150p S/M + SW2
s.junction(68, T1B)
c15l, c15r = s.series_h("C", "C15", "500p S/M", 84, T1B)
s.wire(68, T1B, c15l, T1B)
s.wire(c15r, T1B, 96, T1B)
s.junction(96, T1B)
s.wire(96, T1B, 96, Y2 - 3.81)
s.sym("POT", "RV6", "470k log", 96, Y2, lx=-13.0)
s.wire(96, Y2 + 3.81, 96, Y2 + 7.0)
s.gnd(96, Y2 + 7.0)

# Bright branch above RV6: C17 150p S/M -> SW2 (BRILL. SW.) -> RV6 wiper / V6A grid
BR_Y = Y2 - 20.0
s.wire(96, T1B, 96, BR_Y)
c17l, c17r = s.series_h("C", "C17", "150p S/M", 104, BR_Y)
s.wire(96, BR_Y, c17l, BR_Y)
sw2l, sw2r = s.switch("SW2", "SPST", 115, BR_Y, lx=-3.6, ly=-5.8)
s.wire(c17r, BR_Y, sw2l, BR_Y)
s.wire(sw2r, BR_Y, 121, BR_Y)
s.wire(121, BR_Y, 121, Y2)

v6a_gx, mix_y2 = channel_cf_tonestack(
    Y2, "B+B", "V6A", "V6B", "R37", "R38", "C18",
    "R39", "C21", "R40", "C19", "C20", "R41", "RV7", "RV8", "R42", MIX_X,
)
s.wire(96 + 5.08, Y2, 121, Y2)
s.junction(121, Y2)
s.wire(121, Y2, v6a_gx, Y2)

# ================= PHASE INVERTER — V3 ECC83 FLOATING PARAPHASE ============
s.caption("Phase inverter — V3 (ECC83) floating paraphase", 252, 24, 1.55)
PI_X = 282.0
Y3A = 76.0
Y3B = 148.0

# Mixing bus from R12 (Normal) and R42 (Brilliant) into V3A grid
s.wire(MIX_X, mix_y1, MIX_X, mix_y2)
s.junction(MIX_X, Y3A)
s.wire(MIX_X, Y3A, 264, Y3A)
s.junction(264, Y3A)
s.sym("R", "R16", "1M", 264, Y3A + 3.81, lx=-8.5)
s.gnd(264, Y3A + 7.62)

v3a = s.triode("V3A", "ECC83", PI_X, Y3A, unit=2)
s.wire(264, Y3A, v3a["g"][0], Y3A)
s.plate_load("R15", "100k", v3a["p"], "B+PI")
PA_Y = v3a["p"][1] - 3.48  # 64.9

v3b = s.triode("V3B", "ECC83", PI_X, Y3B, unit=1)
s.plate_load("R18", "100k", v3b["p"], "B+PI")
PB_Y = v3b["p"][1] - 3.48  # 136.9

# V3B grid leak R19 1M
s.junction(264, Y3B)
s.wire(264, Y3B, v3b["g"][0], Y3B)
s.sym("R", "R19", "1M", 264, Y3B + 3.81, lx=-8.5)
s.gnd(264, Y3B + 7.62)

# Shared V3 cathode (pins 3 & 8 tied) -> R17 820 || C9 25u 25V to GND
# Route along x=298 (clear of V3B grid & plate) down to y=162
s.wire(PI_X, v3a["k"][1], PI_X, v3a["k"][1] + 4.0)
s.wire(PI_X, v3a["k"][1] + 4.0, 298, v3a["k"][1] + 4.0)
s.wire(298, v3a["k"][1] + 4.0, 298, 162)
s.wire(PI_X, v3b["k"][1], PI_X, 162)
s.wire(PI_X, 162, 298, 162)
s.junction(298, 162)
s.shunt_rc("R17", "820", "C9", "25u 25V", 298, 162)

# Floating paraphase divider: R21 (470k) from V3A plate, R20 (470k) from V3B plate,
# summing at (318, PFB_Y) -> C12 (0.1u) -> V3B grid (264, Y3B)
DIV_X = 318.0
PFB_Y = 112.0
s.junction(PI_X, PA_Y)
s.wire(PI_X, PA_Y, DIV_X, PA_Y)
s.junction(DIV_X, PA_Y)
s.wire(DIV_X, PA_Y, DIV_X, 82.19)
s.sym("R", "R21", "470k", DIV_X, 86.0, lx=2.6)
s.wire(DIV_X, 89.81, DIV_X, PFB_Y)

s.junction(PI_X, PB_Y)
s.wire(PI_X, PB_Y, DIV_X, PB_Y)
s.junction(DIV_X, PB_Y)
s.wire(DIV_X, PB_Y, DIV_X, 129.81)
s.sym("R", "R20", "470k", DIV_X, 126.0, lx=2.6)
s.wire(DIV_X, 122.19, DIV_X, PFB_Y)
s.junction(DIV_X, PFB_Y)

# C12 0.1u from PFB -> V3B grid (264, Y3B)
c12l, c12r = s.series_h("C", "C12", ".1u", 282, PFB_Y)
s.wire(DIV_X, PFB_Y, c12r, PFB_Y)
s.wire(c12l, PFB_Y, 256, PFB_Y)
s.wire(256, PFB_Y, 256, Y3B)
s.wire(256, Y3B, 264, Y3B)

# ============== BIAS PRESETS + EL34 OUTPUT STAGE + T2 ======================
s.caption("Output — V4, V5 (EL34) fixed bias (individual presets RV5/RV4, 47 Ω cathodes) · T2 3.5 kΩ", 342, 24, 1.55)

# Couplers C11 (V3A -> V4) and C13 (V3B -> V5)
c11l, c11r = s.series_h("C", "C11", ".1u", 342, PA_Y)
s.wire(DIV_X, PA_Y, c11l, PA_Y)
c13l, c13r = s.series_h("C", "C13", ".1u", 342, PB_Y)
s.wire(DIV_X, PB_Y, c13l, PB_Y)

# Bias preset divider: R23 12k (GND -> BTOP), RV5 & RV4 (25k lin each, BTOP -> -50V)
# RV5 wiper -> R24 220k -> NG4; RV4 wiper -> R22 220k -> NG5
BX_L = 356.0
BX_R = 374.0
Y_BTOP = 94.0
Y_POT = 104.0
Y_BBOT = 114.0

# R23 12k from BTOP to GND (left of RV5/RV4)
s.wire(BX_L - 12.0, Y_BTOP, BX_R, Y_BTOP)
s.junction(BX_L, Y_BTOP)
s.sym("R", "R23", "12k", BX_L - 12.0, Y_BTOP + 3.81, lx=-8.5)
s.gnd(BX_L - 12.0, Y_BTOP + 7.62)

# Bottom rail (-50V)
s.wire(BX_L, Y_BBOT, BX_R, Y_BBOT)
s.junction(BX_L, Y_BBOT)
s.wire(BX_L, Y_BBOT, BX_L, Y_BBOT + 4.5)
s.glabel("-50V", BX_L, Y_BBOT + 4.5, 270)

# RV5 (V4 preset) at BX_L, RV4 (V5 preset) at BX_R
s.sym("POT", "RV5", "25k lin", BX_L, Y_POT, lx=-11.5, ly=1.8)
s.wire(BX_L, Y_BTOP, BX_L, Y_POT - 3.81)
s.wire(BX_L, Y_POT + 3.81, BX_L, Y_BBOT)
# RV5 wiper -> up through R24 220k to NG4 (x=364, PA_Y)
s.wire(BX_L + 5.08, Y_POT, BX_L + 8.0, Y_POT)
s.wire(BX_L + 8.0, Y_POT, BX_L + 8.0, 81.81)
s.sym("R", "R24", "220k", BX_L + 8.0, 78.0, lx=-10.2)
s.wire(BX_L + 8.0, 74.19, BX_L + 8.0, PA_Y)
s.wire(c11r, PA_Y, BX_L + 8.0, PA_Y)
s.junction(BX_L + 8.0, PA_Y)

s.sym("POT", "RV4", "25k lin", BX_R, Y_POT, lx=3.0, ly=-4.2)
s.wire(BX_R, Y_BTOP, BX_R, Y_POT - 3.81)
s.wire(BX_R, Y_POT + 3.81, BX_R, Y_BBOT)
# RV4 wiper -> down through R22 220k to NG5 (x=382, PB_Y)
s.wire(BX_R + 5.08, Y_POT, BX_R + 8.0, Y_POT)
s.wire(BX_R + 8.0, Y_POT, BX_R + 8.0, 120.19)
s.sym("R", "R22", "220k", BX_R + 8.0, 124.0, lx=2.6)
s.wire(BX_R + 8.0, 127.81, BX_R + 8.0, PB_Y)
s.wire(c13r, PB_Y, BX_R + 8.0, PB_Y)
s.junction(BX_R + 8.0, PB_Y)

# Grid stoppers R26 (1k, V4) & R25 (1k, V5) -> V4 & V5 EL34
TUBE_X = 414.0
r26l, r26r = s.series_h("R", "R26", "1k", 392, PA_Y)
s.wire(BX_L + 8.0, PA_Y, r26l, PA_Y)
v4 = s.pentode("V4", "EL34", TUBE_X, PA_Y, lx=-14.0, ly=4.4)
s.wire(r26r, PA_Y, v4["g1"][0], PA_Y)
s.sym("R", "R27", "47", TUBE_X, v4["k"][1] + 3.81, lx=2.6)
s.gnd(TUBE_X, v4["k"][1] + 7.62)

r25l, r25r = s.series_h("R", "R25", "1k", 396, PB_Y)
s.wire(BX_R + 8.0, PB_Y, r25l, PB_Y)
v5 = s.pentode("V5", "EL34", TUBE_X, PB_Y, lx=-14.0, ly=4.4)
s.wire(r25r, PB_Y, v5["g1"][0], PB_Y)
s.sym("R", "R28", "47", TUBE_X, v5["k"][1] + 3.81, lx=2.6)
s.gnd(TUBE_X, v5["k"][1] + 7.62)

# Screen stoppers R31 (100, V4) & R30 (100, V5) -> SG bus -> R29 (750 3W) -> B+2
SG_X = 436.0
r31l, r31r = s.series_h("R", "R31", "100", 426, v4["g2"][1])
s.wire(v4["g2"][0], v4["g2"][1], r31l, v4["g2"][1])
s.wire(r31r, v4["g2"][1], SG_X, v4["g2"][1])

r30l, r30r = s.series_h("R", "R30", "100", 426, v5["g2"][1])
s.wire(v5["g2"][0], v5["g2"][1], r30l, v5["g2"][1])
s.wire(r30r, v5["g2"][1], SG_X, v5["g2"][1])

s.wire(SG_X, v4["g2"][1], SG_X, v5["g2"][1])
s.junction(SG_X, v5["g2"][1])
s.wire(SG_X, v5["g2"][1], SG_X, v5["g2"][1] + 5.0)
s.sym("R", "R29", "750 3W", SG_X, v5["g2"][1] + 8.81, lx=2.8)
s.wire(SG_X, v5["g2"][1] + 12.62, SG_X, v5["g2"][1] + 16.0)
s.glabel("B+2", SG_X, v5["g2"][1] + 16.0, 270)

# Output transformer T2 (3.5k anode-to-anode, 0 / 8 / 15 Ω) + permanent 470 Ω 3 W load R32
OT_X = 468.0
OT_Y = 101.0
t2 = s.ot_pp("T2", "3.5k : 8/15Ω", OT_X, OT_Y, lx=-7.5, ly=-13.0)

# V4 plate -> T2 pri_a
s.wire(v4["p"][0], v4["p"][1], v4["p"][0], 46)
s.wire(v4["p"][0], 46, 448, 46)
s.wire(448, 46, 448, t2["pri_a"][1])
s.wire(448, t2["pri_a"][1], t2["pri_a"][0], t2["pri_a"][1])

# V5 plate -> T2 pri_b
s.wire(v5["p"][0], v5["p"][1], v5["p"][0], 116)
s.wire(v5["p"][0], 116, 448, 116)
s.wire(448, 116, 448, t2["pri_b"][1])
s.wire(448, t2["pri_b"][1], t2["pri_b"][0], t2["pri_b"][1])

# T2 primary CT -> B+1 (+470 V reservoir)
s.wire(t2["ct"][0], t2["ct"][1], 452, t2["ct"][1])
s.glabel("B+1", 452, t2["ct"][1], 180)

# T2 secondary: permanent load R32 470 Ω 3 W across 15 Ω and 0 + speaker outlet SPK1.
# The leads fan out so R32 stands clear between them.
SEC_X = t2["sec_h"][0] + 4.0
Y_H, Y_C = OT_Y - 9.0, OT_Y + 9.0
s.wire(t2["sec_h"][0], t2["sec_h"][1], SEC_X, t2["sec_h"][1])
s.wire(SEC_X, t2["sec_h"][1], SEC_X, Y_H)
s.wire(SEC_X, Y_H, 492, Y_H)
s.junction(492, Y_H)
s.wire(492, Y_H, 492, OT_Y - 3.81)
s.sym("R", "R32", "470 3W", 492, OT_Y, lx=2.6)
s.wire(492, OT_Y + 3.81, 492, Y_C)
s.wire(t2["sec_c"][0], t2["sec_c"][1], SEC_X, t2["sec_c"][1])
s.wire(SEC_X, t2["sec_c"][1], SEC_X, Y_C)
s.wire(SEC_X, Y_C, 492, Y_C)
s.junction(492, Y_C)
s.wire(492, Y_C, 492, Y_C + 5.0)
s.gnd(492, Y_C + 5.0)

spk = s.jack("SPK1", "15/8/0 Ω", 512, OT_Y, lx=-1.0, ly=-6.6)
s.wire(492, Y_H, spk["tip"][0], Y_H)
s.wire(spk["tip"][0], Y_H, spk["tip"][0], spk["tip"][1])
s.wire(492, Y_C, spk["sleeve"][0], Y_C)
s.wire(spk["sleeve"][0], Y_C, spk["sleeve"][0], spk["sleeve"][1])
s.text("L/S on OS/072 is three terminals, 15 Ω, 8 Ω and 0; SPK1 and R32 are drawn across 15 Ω and 0, and the 8 Ω tap is not drawn", 456, 126, 1.05)

# ============================ POWER SUPPLY =================================
PY = 232.0
s.caption("Power supply — T1 (380 V 250 mA · 6.3 V 4 A CT), 4×BY100 bridge, CZ4 Brimistor, L1 8 H 100 mA, −200 V / −50 V bias", 14, 198, 1.55)

# Mains L / N / E -> SW1 (DPST) -> F1 (3A A/S) -> SEL1 (V.S.P.) -> T1
s.glabel("MAINS L", 18, PY - 5.08, 180)
s.glabel("MAINS N", 18, PY + 5.08, 180)
s.glabel("EARTH", 18, PY + 14.0, 180)
s.wire(18, PY + 14.0, 24, PY + 14.0)
s.gnd(24, PY + 14.0)

sw1al, sw1ar = s.switch("SW1a", "DPST", 30, PY - 5.08)
s.wire(18, PY - 5.08, sw1al, PY - 5.08)
sw1bl, sw1br = s.switch("SW1b", "DPST", 30, PY + 5.08)
s.wire(18, PY + 5.08, sw1bl, PY + 5.08)

f1l, f1r = s.fuse("F1", "3A A/S", 46, PY - 5.08)
s.wire(sw1ar, PY - 5.08, f1l, PY - 5.08)
sel1l, sel1r = s.switch("SEL1", "115-245V", 64, PY - 5.08)
s.wire(f1r, PY - 5.08, sel1l, PY - 5.08)

t1 = s.pt("T1", "380V 250mA", 86, PY, lx=-6.5, ly=-12.5, heater_ct="internal")
s.wire(sel1r, PY - 5.08, t1["pri1"][0], PY - 5.08)
s.wire(sw1br, PY + 5.08, t1["pri2"][0], PY + 5.08)
s.text("V.S.P. taps: 115 / 160 / 205 / 225 / 245 V", 28, PY + 18.0, 1.05)
s.text("6.3 V 4 A CT heaters (CT grounded); T1 screen grounded", 28, PY + 22.0, 1.05)

# C26 0.05u 1500V across 380V secondary; HT_A / HT_B into bridge
ht_a = t1["ht_a"]
ht_b = t1["ht_b"]
s.wire(ht_a[0], ht_a[1], 106, ht_a[1])
s.junction(106, ht_a[1])
s.wire(ht_b[0], ht_b[1], 106, ht_b[1])
s.junction(106, ht_b[1])
s.wire(106, ht_a[1], 106, PY - 3.81)
s.sym("C", "C26", ".05u 1500V", 106, PY, lx=2.6)
s.wire(106, PY + 3.81, 106, ht_b[1])

s.wire(106, ht_a[1], 116, ht_a[1])
s.glabel("HT_A", 116, ht_a[1], 0)
s.wire(106, ht_b[1], 116, ht_b[1])
s.glabel("HT_B", 116, ht_b[1], 0)

# 4x BY100 bridge (D1..D4, pointing UP, rot=90)
# Left leg x=146 (HT_A), right leg x=174 (HT_B); top=+HT, bottom=-HT via F2 750mA to GND
BL, BR = 146.0, 174.0
B_TOP = PY - 12.0
B_MID = PY
B_BOT = PY + 12.0

for x, d_hi, d_lo, lab, loff in [
    (BL, "D1", "D3", "HT_A", -8.0),
    (BR, "D2", "D4", "HT_B", 8.0),
]:
    s.sym("DIODE_SS", d_hi, "BY100", x, B_TOP + 6.0, rot=90, lx=2.6, ly=-0.8)
    s.wire(x, B_TOP, x, B_TOP + 0.92)
    s.wire(x, B_TOP + 11.08, x, B_MID)
    s.sym("DIODE_SS", d_lo, "BY100", x, B_MID + 6.0, rot=90, lx=2.6, ly=-0.8)
    s.wire(x, B_MID, x, B_MID + 0.92)
    s.wire(x, B_MID + 11.08, x, B_BOT)
    s.junction(x, B_MID)
    s.wire(x, B_MID, x + loff, B_MID)
    s.glabel(lab, x + loff, B_MID, 180 if loff < 0 else 0)

s.wire(BL, B_TOP, BR, B_TOP)
s.wire(BL, B_BOT, BR, B_BOT)
s.junction(BL, B_BOT)
# F2 750mA HT negative-return fuse to GND
s.wire(BL, B_BOT, BL, B_BOT + 6.0)
f2l, f2r = s.fuse("F2", "750mA", BL + 8.0, B_BOT + 6.0, lx=-3.4, ly=4.5)
s.wire(BL, B_BOT + 6.0, f2l, B_BOT + 6.0)
s.wire(f2r, B_BOT + 6.0, BL + 16.0, B_BOT + 6.0)
s.gnd(BL + 16.0, B_BOT + 6.0)

# Brimistor CZ4 (R48) -> B+1 (+470 V, C27 32u 500V) -> L1 (8H 100mA) -> B+2 (+460 V, C28 32u 500V)
r48l, r48r = s.series_h("R", "R48", "CZ4", 192, B_TOP)
s.wire(BR, B_TOP, r48l, B_TOP)
s.wire(r48r, B_TOP, 206, B_TOP)
s.junction(206, B_TOP)
s.wire(206, B_TOP, 206, B_TOP - 5.0)
s.glabel("B+1", 206, B_TOP - 5.0, 90)
s.sym("C", "C27", "32u 500V", 206, B_TOP + 3.81, lx=-11.5)
s.gnd(206, B_TOP + 7.62)

chl, chr_ = s.choke("L1", "8H", 224, B_TOP, lx=-4.0, ly=-6.4)
s.wire(206, B_TOP, chl, B_TOP)
s.wire(chr_, B_TOP, 242, B_TOP)
s.junction(242, B_TOP)
s.wire(242, B_TOP, 242, B_TOP - 5.0)
s.glabel("B+2", 242, B_TOP - 5.0, 90)
s.sym("C", "C28", "32u 500V", 242, B_TOP + 3.81, lx=-11.5)
s.gnd(242, B_TOP + 7.62)

# Three preamp dropper branches off B+2 (bus at x=254)
s.wire(242, B_TOP, 254, B_TOP)
s.junction(254, B_TOP)
s.wire(254, B_TOP, 254, B_TOP + 44.0)

# Branch 1 (top, y=B_TOP): R13 10k -> B+N (C4 16u 450V, 390V) -> R6 22k -> B+V1 (C3 16u 450V, 300V)
r13l, r13r = s.series_h("R", "R13", "10k", 268, B_TOP)
s.wire(254, B_TOP, r13l, B_TOP)
s.wire(r13r, B_TOP, 282, B_TOP)
s.junction(282, B_TOP)
s.wire(282, B_TOP, 282, B_TOP - 5.0)
s.glabel("B+N", 282, B_TOP - 5.0, 90)
s.sym("C", "C4", "16u 450V", 282, B_TOP + 3.81, lx=2.4)
s.gnd(282, B_TOP + 7.62)

r6l, r6r = s.series_h("R", "R6", "22k", 304, B_TOP)
s.wire(282, B_TOP, r6l, B_TOP)
s.wire(r6r, B_TOP, 318, B_TOP)
s.junction(318, B_TOP)
s.wire(318, B_TOP, 318, B_TOP - 5.0)
s.glabel("B+V1", 318, B_TOP - 5.0, 90)
s.sym("C", "C3", "16u 450V", 318, B_TOP + 3.81, lx=2.4)
s.gnd(318, B_TOP + 7.62)

# Branch 2 (mid, y=B_TOP + 22): R43 10k -> B+B (C16 16u 450V)
Y_BR2 = B_TOP + 22.0
s.junction(254, Y_BR2)
r43l, r43r = s.series_h("R", "R43", "10k", 268, Y_BR2)
s.wire(254, Y_BR2, r43l, Y_BR2)
s.wire(r43r, Y_BR2, 286, Y_BR2)
s.junction(286, Y_BR2)
s.wire(286, Y_BR2, 294, Y_BR2)
s.glabel("B+B", 294, Y_BR2, 0)
s.sym("C", "C16", "16u 450V", 286, Y_BR2 + 3.81, lx=2.4)
s.gnd(286, Y_BR2 + 7.62)

# Branch 3 (bot, y=B_TOP + 44): R14 22k -> B+PI (C10 16u 450V)
Y_BR3 = B_TOP + 44.0
r14l, r14r = s.series_h("R", "R14", "22k", 268, Y_BR3)
s.wire(254, Y_BR3, r14l, Y_BR3)
s.wire(r14r, Y_BR3, 286, Y_BR3)
s.junction(286, Y_BR3)
s.wire(286, Y_BR3, 294, Y_BR3)
s.glabel("B+PI", 294, Y_BR3, 0)
s.sym("C", "C10", "16u 450V", 286, Y_BR3 + 3.81, lx=2.4)
s.gnd(286, Y_BR3 + 7.62)

# Bias supply (capacitive dropper off HT_A -> D5 BY100 -> R45/C23 -> R44/C22 -> -50V)
BS_Y = B_TOP + 12.0
s.glabel("HT_A", 352, BS_Y, 180)
s.wire(352, BS_Y, 360, BS_Y)
s.junction(360, BS_Y)
# Stage 1: C25 (4u 350V) || R47 (220k)
s.wire(360, BS_Y, 360, BS_Y - 6.0)
s.wire(360, BS_Y, 360, BS_Y + 6.0)
c25l, c25r = s.series_h("C", "C25", "4u 350V", 370, BS_Y - 6.0)
s.wire(360, BS_Y - 6.0, c25l, BS_Y - 6.0)
r47l, r47r = s.series_h("R", "R47", "220k", 370, BS_Y + 6.0)
s.wire(360, BS_Y + 6.0, r47l, BS_Y + 6.0)
s.wire(c25r, BS_Y - 6.0, 380, BS_Y - 6.0)
s.wire(r47r, BS_Y + 6.0, 380, BS_Y + 6.0)
s.wire(380, BS_Y - 6.0, 380, BS_Y + 6.0)
s.junction(380, BS_Y - 6.0)
s.junction(380, BS_Y + 6.0)

# Stage 2: C24 (4u 350V) || R46 (220k)
c24l, c24r = s.series_h("C", "C24", "4u 350V", 392, BS_Y - 6.0)
s.wire(380, BS_Y - 6.0, c24l, BS_Y - 6.0)
r46l, r46r = s.series_h("R", "R46", "220k", 392, BS_Y + 6.0)
s.wire(380, BS_Y + 6.0, r46l, BS_Y + 6.0)
s.wire(c24r, BS_Y - 6.0, 404, BS_Y - 6.0)
s.wire(r46r, BS_Y + 6.0, 404, BS_Y + 6.0)
s.wire(404, BS_Y - 6.0, 404, BS_Y + 6.0)
s.junction(404, BS_Y)

# -200V node: D5 BY100 (rot=270: anode at top on -200V, cathode at bottom on GND)
s.wire(404, BS_Y, 414, BS_Y)
s.junction(414, BS_Y)
s.sym("DIODE_SS", "D5", "BY100", 414, BS_Y + 5.08, rot=270, lx=2.6, ly=-0.8)
s.gnd(414, BS_Y + 10.16)
s.text("−200 V", 408, BS_Y - 4.0, 1.05)

# R45 33k -> C23 8u 150V -> R44 33k -> C22 8u 150V -> -50V
r45l, r45r = s.series_h("R", "R45", "33k", 432, BS_Y)
s.wire(414, BS_Y, r45l, BS_Y)
s.wire(r45r, BS_Y, 446, BS_Y)
s.junction(446, BS_Y)
s.sym("C", "C23", "8u 150V", 446, BS_Y + 3.81, lx=2.4)
s.gnd(446, BS_Y + 7.62)

r44l, r44r = s.series_h("R", "R44", "33k", 464, BS_Y)
s.wire(446, BS_Y, r44l, BS_Y)
s.wire(r44r, BS_Y, 478, BS_Y)
s.junction(478, BS_Y)
s.sym("C", "C22", "8u 150V", 478, BS_Y + 3.81, lx=2.4)
s.gnd(478, BS_Y + 7.62)
s.wire(478, BS_Y, 488, BS_Y)
s.glabel("-50V", 488, BS_Y, 0)

s.write(OUT, [
    "Vox AC50/4 Mark III-style (JMI OS/072, Issue 3) — ECC82 twin input, per-channel ECC83 CF Treble/Bass stacks, floating paraphase PI, fixed-bias EL34s.",
    "C3/C4 share a dual 16+16 µF 450 V can. R36 is duplicated on OS/072 (R36a 100 kΩ, R36b 1.5 kΩ). No board layout drawn.",
])
print(f"wrote {OUT}")
