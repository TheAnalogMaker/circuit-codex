#!/usr/bin/env python3
"""Generate amps/b15s/schematic.kicad_sch from the stage-template library.

Values per Ampeg factory drawing "MODEL B15S" (U.S. Patent Pending, DRN BY S.C.,
DATE 3-71, DWG. NO. 06400, PART NO. 40102580, REV. C) — see amps/b15s/meta.yaml.

Redrawn from circuit facts — never a trace of a factory drawing.

Sheet layout (3 bands, spacious):
  - Top left: Channel 1 — J1/J2, V1A (12AX7, pins 1/2/3), 6-pole 3-position
    Bass/Flat/Guitar voicing switch SW1 (drawn in FLAT), VR1 (1M-L), V1B
    (12AX7, pins 6/7/8), PEC NO. 6470000 passive James tone board, R25 (270k).
  - Middle left: Channel 2 — J3/J4, V2A (12AX7, pins 1/2/3), VR4 (1M-L), V2B
    (12AX7, pins 6/7/8), second PEC NO. 6470000 tone board, R26 (270k).
  - Right (upper/middle): Mixer C18 -> V3A (12DW7 Section #2, medium-mu, pins
    1/2/3, bootstrapped cathode follower) -> C19/R30 -> J5 EXT. AMP. + R31/R32
    -> V3B (12DW7 Section #1, high-mu, pins 6/7/8, NFB driver) -> C20 -> V4
    (12AU7 floating paraphase inverter, R41 820k / R42 1M / C22 .1u, shared
    R37 1.5k) -> V5/V6 (2x7027A fixed bias) -> T2 (OT 8950029) -> SW2 (8/4/2 R)
    -> J6 EXT. SPKR. and 4-pin speaker receptacle SPK1.
  - Bottom: Mains (120/240 V primary, F1 4A, SW5 POWER, PL1 neon, SPDT POLARITY
    SW4 + C32 .047u 600V), T1 (PT 8930076), 4x F-10 bridge (D1-D4), standby
    negative return (SW3, D5 F-10, R54 120k, PL2 neon), stacked reservoir
    C30/C31 || R57/R58 (A 582 V), screen dropper R56 1k 10W (B 580 V, stacked
    C29/C28C), B+ ladder (C 490 V, D 405 V, E 390 V), negative bias supply
    (C26, R51, D6 F-8, R50, C25, R65, C33 -> NBIAS -58 V), and 6.3 V heater
    hum balance VR7 (100 R) referenced to NBIAS (-58 V).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "b15s" / "schematic.kicad_sch"
s = Sch()


def james_pec(x0, tee, y_base, R):
    """Draw one PEC NO. 6470000 passive James Bass+Treble module.

    `x0` is the coupler-out / input column; `tee` is the V*B plate line;
    `y_base` is the reference grid baseline (gnd sits below).
    Returns (mix_out_x, mix_out_y) at the right end of the 270k mixing resistor.
    """
    TL = tee + 14.0          # pot top lugs (CW, pin 1)
    W = TL + 3.81            # pot wipers (pin 2)
    BL = TL + 7.62           # pot bottom lugs (CCW, pin 3)
    OUTL = y_base + 14.0     # output lane to mixer

    s.junction(x0, tee)
    s.wire(x0, tee, x0 + 50.0, tee)

    # Bass leg: 220k -> VR_BASS (1M-A) over 22k, bridged by .001u (top-wiper) and .01u (wiper-bot)
    s.sym("R", R["Rt1"], "220k", x0, tee + 5.81, lx=-10.2, ly=-0.8)
    s.wire(x0, tee, x0, tee + 2.0)
    s.wire(x0, tee + 9.62, x0, TL)
    s.junction(x0, TL)
    s.sym("POT", R["Bas"], "1M-A", x0, W, lx=-12.8, ly=5.8)
    s.junction(x0, BL)
    l1, r1 = s.series_h("C", R["Ct1"], ".001u", x0 + 16.0, TL)
    s.wire(x0, TL, l1, TL)
    s.wire(r1, TL, x0 + 28.0, TL)
    l2, r2 = s.series_h("C", R["Ct2"], ".01u", x0 + 16.0, BL)
    s.wire(x0, BL, l2, BL)
    s.wire(r2, BL, x0 + 28.0, BL)
    s.wire(x0 + 28.0, TL, x0 + 28.0, BL)
    s.junction(x0 + 28.0, W)
    s.wire(x0 + 5.08, W, x0 + 28.0, W)
    s.wire(x0, BL, x0, BL + 3.0)
    s.sym("R", R["Rt2"], "22k", x0, BL + 6.81, lx=-9.8, ly=-0.8)
    s.gnd(x0, BL + 10.62)

    # Treble leg: 470p -> VR_TREB (1M-A, mirrored so wiper faces 120k link) over .0047u
    xt = x0 + 50.0
    s.sym("C", R["Ct3"], "470p", xt, tee + 5.81, lx=2.4, ly=-0.8)
    s.wire(xt, tee, xt, tee + 2.0)
    s.wire(xt, tee + 9.62, xt, TL)
    s.sym("POT", R["Tre"], "1M-A", xt, W, mirror="y", lx=4.6, ly=5.8)
    lr, rr = s.series_h("R", R["Rlk"], "120k", x0 + 36.5, W)
    s.wire(x0 + 28.0, W, lr, W)
    s.wire(rr, W, xt - 5.08, W)
    s.junction(xt - 5.08, W)
    s.wire(xt, BL, xt, BL + 3.0)
    s.sym("C", R["Ct4"], ".0047u", xt, BL + 6.81, lx=2.4, ly=-0.8)
    s.gnd(xt, BL + 10.62)

    # Output from treble wiper -> 270k mixing resistor
    s.wire(xt - 5.08, W, xt - 5.08, OUTL)
    lm, rm = s.series_h("R", R["Rmx"], "270k", xt + 10.0, OUTL)
    s.wire(xt - 5.08, OUTL, lm, OUTL)
    return rm, OUTL


def throw_letters(sw, left):
    """Letter a SW1 pole's throws B, F, G, outside the contacts."""
    for name, (x, y) in zip("BFG", sw["throws"]):
        s.text(name, x + (-1.6 if left else 0.4), y - 2.1, 1.05)


# ============================ NOTES ==========================================
s.note(
    'Ampeg "MODEL B15S" (DWG. NO. 06400, PART NO. 40102580, REV. C, 3-71). '
    'Factory designators R1..R58, R60..R65 (no R59), C1..C33, VR1..VR7, J1..J6, '
    'SW1..SW5, D5..D6, V1..V6 and T1 are kept verbatim; the unlettered parts '
    'inside the two PEC NO. 6470000 tone boards carry RTA*/CTA* and RTB*/CTB*, '
    'can C28 carries C28A/B/C, bridge diodes carry D1..D4, neon lamps PL1/PL2, '
    'fuse F1, OT 8950029 T2 and the 4-pin speaker socket SPK1.'
)
s.note(
    'Rails: A = 582 V (4x F-10 bridge, C30/C31 stacked reservoir, OT CT) — '
    'B = 580 V (7027A screens behind R56 1k 10W, stacked C29/C28C) — '
    'C = 490 V (behind R55 4.7k 2W, C28B) — '
    'D = 405 V (V4 12AU7 PI behind R53 4.7k 2W, C28A, plus PL2/R54) — '
    'E = 390 V (V1, V2, V3 behind R52 2.2k, C27) — '
    'NBIAS = −58 V (half-wave F-8 D6 bias rail, also heater hum-balance reference X).'
)
s.note(
    'V3 is a dissimilar 12DW7 (7247, 9A basing): Section #2 (V3A, pins 1/2/3, '
    'medium-mu) is the bootstrapped mixer cathode follower feeding J5 EXT. AMP.; '
    'Section #1 (V3B, pins 6/7/8, high-mu) is the feedback-loop driver feeding '
    'V4 (12AU7 floating paraphase). DC readings taken with a 20,000 Ohm/V meter.'
)
s.note(
    'SW1 is a 6-pole 3-position rotary switch, B Bass, F Flat, G Guitar, drawn in Flat. '
    'Pole a: G shorts R5. Poles b and c are joined: b takes C2 direct (B, F) or the '
    'R7/R60/R8/C4 divider (G); c feeds one of three lanes and d takes that lane to VR1. '
    'Pole e: B shorts R14, G shorts R13. Pole f: B grounds the foot of C13. '
    'Pots: clockwise is our reading (louder, more bass, more treble); the sheet does not mark it. '
    'J6 is drawn as printed, tip on COMMON and body on the switched output. '
    'PT 8930076 dual-voltage 120/240 V primary is drawn in 120 V service (4 A fuse; '
    '2 A and BLCK-to-BLUE/WH series link for 240 V). Unswitched AC outlet across '
    'mains input and 6.3 V tube heater filaments (V1..V4 pins 4+5 & 9; V5..V6 pins 2 & 7) '
    'are noted rather than drawn.'
)

# =============================================================================
# BAND 1: CHANNEL 1 (V1 12AX7 + SW1 Bass/Flat/Guitar + PEC NO. 6470000)
# =============================================================================
Y1 = 74.0
TEE1 = Y1 - 16.0          # 58.0 — V1A plate line
GY1 = Y1 - 2.0            # 72.0 — V1B grid line
TEE1B = GY1 - 18.0        # 54.0 — V1B plate line
RIGHT_DX = 76.0           # the power-amp half below is written from x = 360
MIX_X = 360.0 + RIGHT_DX

s.caption(
    "Channel 1 — V1 (12AX7), SW1 Bass/Flat/Guitar 6-pole rotary switch (drawn in Flat), VR1 Vol, PEC NO. 6470000",
    10, 12, 1.55,
)

# Input jacks J1 BRIGHT & J2 NORMAL (switching jack grounding tip when unplugged)
j1 = s.jack("J1", "1/4 in", 10, Y1 - 5.46, mirror=True, lx=1.6, ly=-10.2)
j2 = s.jack_sw("J2", "1/4 in", 10, Y1 + 10.54, mirror=True, lx=1.6, ly=7.2)
s.text("BRIGHT", -4, Y1 - 5.0, 1.25)
s.text("NORMAL", -4, Y1 + 11.0, 1.25)
s.wire(j1["sleeve"][0], j1["sleeve"][1], 19, j1["sleeve"][1])
s.gnd(19, j1["sleeve"][1], 0)
s.wire(j2["sleeve"][0], j2["sleeve"][1], 19, j2["sleeve"][1])
s.wire(j2["norm"][0], j2["norm"][1], 19, j2["norm"][1])
s.wire(19, j2["norm"][1], 19, j2["sleeve"][1])
s.junction(19, j2["sleeve"][1])
s.gnd(19, j2["sleeve"][1], 0)

l1, r1 = s.series_h("R", "R1", "100k", 32, Y1 - 8.0)
s.wire(j1["tip"][0], Y1 - 8.0, l1, Y1 - 8.0)
s.wire(r1, Y1 - 8.0, 48, Y1 - 8.0)
s.junction(24, Y1 - 8.0)
s.junction(40, Y1 - 8.0)
lc1, rc1 = s.series_h("C", "C1", ".005u", 32, Y1 - 18.0)
s.wire(24, Y1 - 8.0, 24, Y1 - 18.0)
s.wire(24, Y1 - 18.0, lc1, Y1 - 18.0)
s.wire(rc1, Y1 - 18.0, 40, Y1 - 18.0)
s.wire(40, Y1 - 18.0, 40, Y1 - 8.0)

l2, r2 = s.series_h("R", "R2", "47k", 32, Y1 + 8.0)
s.wire(j2["tip"][0], Y1 + 8.0, l2, Y1 + 8.0)
s.wire(r2, Y1 + 8.0, 48, Y1 + 8.0)
s.wire(48, Y1 - 8.0, 48, Y1 + 8.0)
s.junction(48, Y1)
s.sym("R", "R3", "5.6M", 48, Y1 + 14.81, lx=-10.2, ly=-0.8)
s.wire(48, Y1 + 8.0, 48, Y1 + 11.0)
s.gnd(48, Y1 + 18.62)

# V1A (12AX7, unit=2 -> pins 1/2/3)
v1a = s.triode("V1A", "12AX7", 64, Y1, unit=2, lx=-12.8, ly=-9.0)
s.wire(48, Y1, v1a["g"][0], Y1)
s.wire(64, v1a["p"][1], 64, TEE1)
s.junction(64, TEE1)
s.sym("R", "R6", "390k", 64, TEE1 - 6.81, lx=-10.2, ly=-0.8)
s.wire(64, TEE1, 64, TEE1 - 3.0)
s.wire(64, TEE1 - 10.62, 64, TEE1 - 14.0)
s.glabel("E", 64, TEE1 - 14.0, 90)

# V1A cathode: R4 3.3k to GND; R5 1M || SW1a (Guitar) -> C3 .33u 250V -> GND
K1A_Y = Y1 + 11.0
s.wire(64, v1a["k"][1], 64, K1A_Y)
s.junction(64, K1A_Y)
s.sym("R", "R4", "3.3k", 64, K1A_Y + 5.81, lx=-9.8, ly=-0.8)
s.wire(64, K1A_Y, 64, K1A_Y + 2.0)
s.gnd(64, K1A_Y + 9.62)

# SW1a: the pole is V1A's cathode; only G is used, on the R5/C3 joint
s.wire(64, K1A_Y, 90, K1A_Y)
s.junction(71, K1A_Y)
s.sym("R", "R5", "1M", 90, K1A_Y + 5.81, lx=2.4, ly=-0.8)
s.wire(90, K1A_Y, 90, K1A_Y + 2.0)
SWA_Y = K1A_Y + 11.0
swa = s.switch_throws("SW1a", "B/F/G", 76.08, SWA_Y, lx=-3.4, ly=8.0)
s.wire(71, K1A_Y, 71, SWA_Y)
throw_letters(swa, left=False)
KC_Y = swa["throws"][2][1]
s.wire(swa["throws"][2][0], KC_Y, 90, KC_Y)
s.wire(90, K1A_Y + 9.62, 90, KC_Y)
s.junction(90, KC_Y)
s.sym("C", "C3", ".33u 250V", 90, KC_Y + 5.81, lx=2.4, ly=-0.8)
s.wire(90, KC_Y, 90, KC_Y + 2.0)
s.gnd(90, KC_Y + 9.62)

# --- SW1b, SW1c, SW1d: C2 -> one of three lanes -> top of VR1 ------------------
# SW1b picks C2 itself (B and F) or the R7/R60/R8/C4 divider (G); its pole is
# joined to SW1c's, which feeds the B, F or G lane; SW1d takes that lane to VR1.
# R62, R63 and R64 bridge SW1d's three contacts.
N1_X = 106.0
lc2, rc2 = s.series_h("C", "C2", ".1u", 82, TEE1)
s.wire(64, TEE1, lc2, TEE1)
swb = s.switch_throws("SW1b", "B/F/G", 122, TEE1, ly=8.4, mirror=True)
throw_letters(swb, left=True)
s.wire(rc2, TEE1, swb["throws"][1][0], TEE1)
s.junction(N1_X, TEE1)
s.junction(113, TEE1)
s.wire(113, TEE1, 113, swb["throws"][0][1])
s.wire(113, swb["throws"][0][1], *swb["throws"][0])

# Guitar divider: R7 100k over R60 100k, with R8 10k + C4 .1u to ground
N2_Y = 76.0
s.sym("R", "R7", "100k", N1_X, TEE1 + 9.0, lx=-10.2, ly=-0.8)
s.wire(N1_X, TEE1, N1_X, TEE1 + 5.19)
s.wire(N1_X, TEE1 + 12.81, N1_X, N2_Y)
s.junction(N1_X, N2_Y)
s.sym("R", "R60", "100k", N1_X, N2_Y + 5.81, lx=-10.2, ly=-0.8)
s.wire(N1_X, N2_Y, N1_X, N2_Y + 2.0)
s.gnd(N1_X, N2_Y + 9.62)
s.wire(N1_X, N2_Y, 126, N2_Y)
s.junction(113, N2_Y)
s.wire(113, N2_Y, 113, swb["throws"][2][1])
s.wire(113, swb["throws"][2][1], *swb["throws"][2])
s.sym("R", "R8", "10k", 126, N2_Y + 5.81, lx=2.4, ly=-0.8)
s.wire(126, N2_Y, 126, N2_Y + 2.0)
s.sym("C", "C4", ".1u 250V", 126, N2_Y + 14.81, lx=2.4, ly=-0.8)
s.wire(126, N2_Y + 9.62, 126, N2_Y + 11.0)
s.gnd(126, N2_Y + 18.62)

LANE_X, NODE_X, TOP_X = 150.0, 224.0, 248.0
swc = s.switch_throws("SW1c", "B/F/G", 140, TEE1, ly=8.4)
throw_letters(swc, left=False)
s.wire(*swb["pole"], *swc["pole"])
swd = s.switch_throws("SW1d", "B/F/G", 238, TEE1, ly=8.4, mirror=True)
throw_letters(swd, left=True)

# B lane (y = 30): C10 .015u to ground, then C6/R9, C7/R10, C9
YB = 30.0
s.wire(*swc["throws"][0], LANE_X, swc["throws"][0][1])
s.wire(LANE_X, swc["throws"][0][1], LANE_X, YB)
def shunt_b(lib, ref, val, x, lx):
    s.junction(x, YB)
    s.sym(lib, ref, val, x, YB + 5.81, lx=lx, ly=-0.8)
    s.wire(x, YB, x, YB + 2.0)
    s.gnd(x, YB + 9.62)
shunt_b("C", "C10", ".015u", 157, 2.4)
lc6, rc6 = s.series_h("C", "C6", ".0047u", 170, YB)
s.wire(LANE_X, YB, lc6, YB)
shunt_b("R", "R9", "1.5M", 180, 2.4)
lc7, rc7 = s.series_h("C", "C7", ".0047u", 191, YB)
s.wire(rc6, YB, lc7, YB)
shunt_b("R", "R10", "1.2M", 201, 2.4)
lc9, rc9 = s.series_h("C", "C9", ".0047u", 212, YB)
s.wire(rc7, YB, lc9, YB)
s.junction(NODE_X, YB)
s.wire(NODE_X, YB, NODE_X, swd["throws"][0][1])
s.wire(NODE_X, swd["throws"][0][1], *swd["throws"][0])
lr62, rr62 = s.series_h("R", "R62", "5.6M", 236, YB)
s.wire(rc9, YB, lr62, YB)
s.wire(rr62, YB, TOP_X, YB)
s.wire(TOP_X, YB, TOP_X, TEE1)

# F lane (y = TEE1): straight through; R63 5.6M bridges SW1d's F contact
s.wire(*swc["throws"][1], *swd["throws"][1])
YF = 44.0
s.junction(216, TEE1)
s.wire(216, TEE1, 216, YF)
lr63, rr63 = s.series_h("R", "R63", "5.6M", 236, YF)
s.wire(216, YF, lr63, YF)
s.wire(rr63, YF, TOP_X, YF)
s.junction(TOP_X, YF)

# G lane (y = 84): R61 5.6M to ground, C8 500p; C5 500p on to VR1's wiper
YG1 = 84.0
WIP_X = 272.0
s.wire(*swc["throws"][2], LANE_X, swc["throws"][2][1])
s.wire(LANE_X, swc["throws"][2][1], LANE_X, YG1)
s.junction(LANE_X, YG1)
s.sym("R", "R61", "5.6M", LANE_X, YG1 + 5.81, lx=-9.8, ly=-0.8)
s.wire(LANE_X, YG1, LANE_X, YG1 + 2.0)
s.gnd(LANE_X, YG1 + 9.62)
lc8, rc8 = s.series_h("C", "C8", "500p", 190, YG1)
s.wire(LANE_X, YG1, lc8, YG1)
s.junction(NODE_X, YG1)
s.wire(NODE_X, YG1, NODE_X, swd["throws"][2][1])
s.wire(NODE_X, swd["throws"][2][1], *swd["throws"][2])
lr64, rr64 = s.series_h("R", "R64", "5.6M", 236, YG1)
s.wire(rc8, YG1, lr64, YG1)
s.wire(rr64, YG1, TOP_X, YG1)
s.wire(TOP_X, YG1, TOP_X, TEE1)
s.junction(158, YG1)
lc5, rc5 = s.series_h("C", "C5", "500p", 190, YG1 + 16.0)
s.wire(158, YG1, 158, YG1 + 16.0)
s.wire(158, YG1 + 16.0, lc5, YG1 + 16.0)
s.wire(rc5, YG1 + 16.0, WIP_X, YG1 + 16.0)
s.wire(WIP_X, YG1 + 16.0, WIP_X, GY1)
s.junction(WIP_X, GY1)

# VR1 1M-L Volume pot (pin 1 CW at top y = GY1 - 3.81, pin 2 wiper at GY1, pin 3 CCW to GND)
VR1_X = 262.0
s.wire(*swd["pole"], TOP_X, TEE1)
s.junction(TOP_X, TEE1)
s.wire(TOP_X, TEE1, VR1_X, TEE1)
s.wire(VR1_X, TEE1, VR1_X, GY1 - 3.81)
s.sym("POT", "VR1", "1M-L", VR1_X, GY1, lx=-11.8, ly=5.6)
s.gnd(VR1_X, GY1 + 3.81)

# V1B (12AX7, unit=1 -> pins 6/7/8)
V1B_X = 288.0
v1b = s.triode("V1B", "12AX7", V1B_X, GY1, unit=1, lx=-12.8, ly=-9.0)
s.wire(VR1_X + 5.08, GY1, v1b["g"][0], GY1)
s.wire(V1B_X, v1b["p"][1], V1B_X, TEE1B)
s.junction(V1B_X, TEE1B)
s.sym("R", "R11", "150k", V1B_X, TEE1B - 6.81, lx=-10.2, ly=-0.8)
s.wire(V1B_X, TEE1B, V1B_X, TEE1B - 3.0)
s.wire(V1B_X, TEE1B - 10.62, V1B_X, TEE1B - 14.0)
s.glabel("E", V1B_X, TEE1B - 14.0, 90)

# V1B cathode: R12 3.3k; SW1e's pole is the cathode, B on the R14/C12 joint,
# G on the R13/C11 joint, F open
K1B_Y = GY1 + 11.0
s.wire(V1B_X, v1b["k"][1], V1B_X, K1B_Y)
s.junction(V1B_X, K1B_Y)
s.sym("R", "R12", "3.3k", V1B_X, K1B_Y + 5.81, lx=-9.8, ly=-0.8)
s.wire(V1B_X, K1B_Y, V1B_X, K1B_Y + 2.0)
s.gnd(V1B_X, K1B_Y + 9.62)

SWE_X = V1B_X + 46.0
SWE_Y = K1B_Y + 16.0
swe = s.switch_throws("SW1e", "B/F/G", SWE_X, SWE_Y, ly=8.4, mirror=True)
throw_letters(swe, left=True)
s.wire(V1B_X, K1B_Y, swe["pole"][0], K1B_Y)
s.wire(swe["pole"][0], K1B_Y, *swe["pole"])
KB_Y, KG_Y = swe["throws"][0][1], swe["throws"][2][1]
X14, X13 = V1B_X + 14.0, V1B_X + 28.0
s.junction(X14, K1B_Y)
s.sym("R", "R14", "47k", X14, K1B_Y + 5.81, lx=2.4, ly=-0.8)
s.wire(X14, K1B_Y, X14, K1B_Y + 2.0)
s.wire(X14, K1B_Y + 9.62, X14, KB_Y)
s.junction(X14, KB_Y)
s.wire(X14, KB_Y, *swe["throws"][0])
s.sym("C", "C12", "6.8u 20V", X14, KB_Y + 5.81, lx=-13.6, ly=-0.8)
s.wire(X14, KB_Y, X14, KB_Y + 2.0)
s.gnd(X14, KB_Y + 9.62)
s.junction(X13, K1B_Y)
s.sym("R", "R13", "1M", X13, K1B_Y + 5.81, lx=2.4, ly=-0.8)
s.wire(X13, K1B_Y, X13, K1B_Y + 2.0)
s.wire(X13, K1B_Y + 9.62, X13, KG_Y)
s.junction(X13, KG_Y)
s.wire(X13, KG_Y, *swe["throws"][2])
s.sym("C", "C11", ".33u 250V", X13, KG_Y + 5.81, lx=2.4, ly=-0.8)
s.wire(X13, KG_Y, X13, KG_Y + 2.0)
s.gnd(X13, KG_Y + 9.62)

# V1B plate: C13 .015u over R15 5.6M; SW1f's pole is their joint, B to ground
X13C = V1B_X + 16.0
NF_Y = TEE1B + 11.0
s.wire(V1B_X, TEE1B, X13C, TEE1B)
s.junction(X13C, TEE1B)
s.sym("C", "C13", ".015u", X13C, TEE1B + 5.81, lx=2.4, ly=-0.8)
s.wire(X13C, TEE1B, X13C, TEE1B + 2.0)
s.wire(X13C, TEE1B + 9.62, X13C, NF_Y)
s.junction(X13C, NF_Y)
s.sym("R", "R15", "5.6M", X13C, NF_Y + 5.81, lx=2.4, ly=-0.8)
s.wire(X13C, NF_Y, X13C, NF_Y + 2.0)
s.gnd(X13C, NF_Y + 9.62)
swf = s.switch_throws("SW1f", "B/F/G", X13C + 22.0, NF_Y, ly=7.4)
throw_letters(swf, left=False)
s.wire(X13C, NF_Y, *swf["pole"])
s.wire(*swf["throws"][0], swf["throws"][0][0] + 5.0, swf["throws"][0][1])
s.gnd(swf["throws"][0][0] + 5.0, swf["throws"][0][1], 0)

# C14 .1u -> Channel 1 PEC NO. 6470000 -> R25 270k -> MIX_X
PEC1_X = V1B_X + 78.0
lc14, rc14 = s.series_h("C", "C14", ".1u", PEC1_X - 14.0, TEE1B)
s.wire(X13C, TEE1B, lc14, TEE1B)
s.wire(rc14, TEE1B, PEC1_X, TEE1B)
CH1_PEC = dict(Rt1="RTA1", Bas="VR2", Ct1="CTA1", Ct2="CTA2", Rt2="RTA2",
               Rlk="R24", Ct3="CTA3", Tre="VR3", Ct4="CTA4", Rmx="R25")
mx1_x, mx1_y = james_pec(PEC1_X, TEE1B, Y1 + 14.0, CH1_PEC)
s.wire(mx1_x, mx1_y, MIX_X, mx1_y)

# =============================================================================
# BAND 2: CHANNEL 2 (V2 12AX7 + PEC NO. 6470000)
# =============================================================================
Y2 = 174.0
TEE2 = Y2 - 16.0          # 158.0 — V2A plate line
GY2 = Y2 - 2.0            # 172.0 — V2B grid line
TEE2B = GY2 - 18.0        # 154.0 — V2B plate line

s.caption(
    "Channel 2 — V2 (12AX7), VR4 Vol, second PEC NO. 6470000 tone board (identical to Channel 1 in Flat)",
    10, 128, 1.55,
)

j3 = s.jack("J3", "1/4 in", 10, Y2 - 5.46, mirror=True, lx=1.6, ly=-10.2)
j4 = s.jack_sw("J4", "1/4 in", 10, Y2 + 10.54, mirror=True, lx=1.6, ly=7.2)
s.text("BRIGHT", -4, Y2 - 5.0, 1.25)
s.text("NORMAL", -4, Y2 + 11.0, 1.25)
s.wire(j3["sleeve"][0], j3["sleeve"][1], 19, j3["sleeve"][1])
s.gnd(19, j3["sleeve"][1], 0)
s.wire(j4["sleeve"][0], j4["sleeve"][1], 19, j4["sleeve"][1])
s.wire(j4["norm"][0], j4["norm"][1], 19, j4["norm"][1])
s.wire(19, j4["norm"][1], 19, j4["sleeve"][1])
s.junction(19, j4["sleeve"][1])
s.gnd(19, j4["sleeve"][1], 0)

l17, r17 = s.series_h("R", "R17", "100k", 32, Y2 - 8.0)
s.wire(j3["tip"][0], Y2 - 8.0, l17, Y2 - 8.0)
s.wire(r17, Y2 - 8.0, 48, Y2 - 8.0)
s.junction(24, Y2 - 8.0)
s.junction(40, Y2 - 8.0)
lc15, rc15 = s.series_h("C", "C15", ".005u", 32, Y2 - 18.0)
s.wire(24, Y2 - 8.0, 24, Y2 - 18.0)
s.wire(24, Y2 - 18.0, lc15, Y2 - 18.0)
s.wire(rc15, Y2 - 18.0, 40, Y2 - 18.0)
s.wire(40, Y2 - 18.0, 40, Y2 - 8.0)

l16, r16 = s.series_h("R", "R16", "47k", 32, Y2 + 8.0)
s.wire(j4["tip"][0], Y2 + 8.0, l16, Y2 + 8.0)
s.wire(r16, Y2 + 8.0, 48, Y2 + 8.0)
s.wire(48, Y2 - 8.0, 48, Y2 + 8.0)
s.junction(48, Y2)
s.sym("R", "R18", "5.6M", 48, Y2 + 14.81, lx=-10.2, ly=-0.8)
s.wire(48, Y2 + 8.0, 48, Y2 + 11.0)
s.gnd(48, Y2 + 18.62)

# V2A (12AX7, unit=2 -> pins 1/2/3)
v2a = s.triode("V2A", "12AX7", 64, Y2, unit=2, lx=-12.8, ly=-9.0)
s.wire(48, Y2, v2a["g"][0], Y2)
s.wire(64, v2a["p"][1], 64, TEE2)
s.junction(64, TEE2)
s.sym("R", "R19", "390k", 64, TEE2 - 6.81, lx=-10.2, ly=-0.8)
s.wire(64, TEE2, 64, TEE2 - 3.0)
s.wire(64, TEE2 - 10.62, 64, TEE2 - 14.0)
s.glabel("E", 64, TEE2 - 14.0, 90)
s.wire(64, v2a["k"][1], 64, Y2 + 11.0)
s.sym("R", "R20", "3.3k", 64, Y2 + 14.81, lx=-9.8, ly=-0.8)
s.gnd(64, Y2 + 18.62)

# C16 .1u -> VR4 1M-L -> V2B (12AX7, unit=1 -> pins 6/7/8)
lc16, rc16 = s.series_h("C", "C16", ".1u", 92, TEE2)
s.wire(64, TEE2, lc16, TEE2)
s.wire(rc16, TEE2, 126, TEE2)
s.wire(126, TEE2, 126, GY2 - 3.81)
s.sym("POT", "VR4", "1M-L", 126, GY2, lx=-11.8, ly=5.6)
s.gnd(126, GY2 + 3.81)

v2b = s.triode("V2B", "12AX7", 156, GY2, unit=1, lx=-12.8, ly=-9.0)
s.wire(126 + 5.08, GY2, v2b["g"][0], GY2)
s.wire(156, v2b["p"][1], 156, TEE2B)
s.junction(156, TEE2B)
s.sym("R", "R21", "150k", 156, TEE2B - 6.81, lx=-10.2, ly=-0.8)
s.wire(156, TEE2B, 156, TEE2B - 3.0)
s.wire(156, TEE2B - 10.62, 156, TEE2B - 14.0)
s.glabel("E", 156, TEE2B - 14.0, 90)
s.wire(156, v2b["k"][1], 156, GY2 + 11.0)
s.sym("R", "R22", "3.3k", 156, GY2 + 14.81, lx=-9.8, ly=-0.8)
s.gnd(156, GY2 + 18.62)

# C17 .1u -> Channel 2 PEC NO. 6470000 -> R26 270k -> MIX_X
lc17, rc17 = s.series_h("C", "C17", ".1u", 184, TEE2B)
s.wire(156, TEE2B, lc17, TEE2B)
s.wire(rc17, TEE2B, 212, TEE2B)
CH2_PEC = dict(Rt1="RTB1", Bas="VR5", Ct1="CTB1", Ct2="CTB2", Rt2="RTB2",
               Rlk="R23", Ct3="CTB3", Tre="VR6", Ct4="CTB4", Rmx="R26")
mx2_x, mx2_y = james_pec(212, TEE2B, Y2 + 14.0, CH2_PEC)
s.wire(mx2_x, mx2_y, MIX_X, mx2_y)

# =============================================================================
# RIGHT HALF: V3 (12DW7), V4 (12AU7 PARAPHASE), V5/V6 (7027A), OT 8950029, SW2
# =============================================================================
_right_from = len(s.items)
MIX_X -= RIGHT_DX
s.caption(
    "Power Amp PC Bd No. 64-60-076 — V3 (12DW7: 1/2/3 CF + 6/7/8 driver), V4 (12AU7 floating paraphase)",
    366, 12, 1.55,
)

# Mixing bus from Ch1 (mx1_y=102) and Ch2 (mx2_y=202) -> C18 .01u -> V3A grid (pin 2)
V3_Y = 104.0
s.wire(MIX_X, mx1_y, MIX_X, mx2_y)
s.junction(MIX_X, V3_Y)
lc18, rc18 = s.series_h("C", "C18", ".01u", 374, V3_Y)
s.wire(MIX_X, V3_Y, lc18, V3_Y)
s.wire(rc18, V3_Y, 386, V3_Y)
s.junction(386, V3_Y)

# V3A: 12DW7 Section #2 (medium-mu, unit=2 -> pins 1/2/3) — bootstrapped CF
v3a = s.triode("V3A", "12DW7", 402, V3_Y, unit=2, lx=-13.2, ly=-9.2)
s.wire(386, V3_Y, v3a["g"][0], V3_Y)
s.wire(402, v3a["p"][1], 402, V3_Y - 22.0)
s.glabel("E", 402, V3_Y - 22.0, 90)

# V3A cathode (240 V) -> R28 1k -> bootstrap tap (K3AM) -> R29 47k 1W -> GND; R27 1M from pin 2 to tap
K3A_Y = V3_Y + 12.0
K3AM_Y = K3A_Y + 14.0
s.wire(402, v3a["k"][1], 402, K3A_Y)
s.junction(402, K3A_Y)
s.sym("R", "R28", "1k", 402, K3A_Y + 6.81, lx=2.4, ly=-0.8)
s.wire(402, K3A_Y, 402, K3A_Y + 3.0)
s.wire(402, K3A_Y + 10.62, 402, K3AM_Y)
s.junction(402, K3AM_Y)
s.sym("R", "R29", "47k 1W", 402, K3AM_Y + 6.81, lx=2.4, ly=-0.8)
s.wire(402, K3AM_Y, 402, K3AM_Y + 3.0)
s.gnd(402, K3AM_Y + 10.62)

s.sym("R", "R27", "1M", 386, V3_Y + 14.0, lx=-8.2, ly=-0.8)
s.wire(386, V3_Y, 386, V3_Y + 10.19)
s.wire(386, V3_Y + 17.81, 386, K3AM_Y)
s.wire(386, K3AM_Y, 402, K3AM_Y)

# V3A cathode -> C19 .47u -> R30 10k -> J5 EXT. AMP. (R31 100k to GND) & R32 10k -> V3B grid (pin 7)
lc19, rc19 = s.series_h("C", "C19", ".47u", 416, K3A_Y)
s.wire(402, K3A_Y, lc19, K3A_Y)
lr30, rr30 = s.series_h("R", "R30", "10k", 432, K3A_Y)
s.wire(rc19, K3A_Y, lr30, K3A_Y)
s.wire(rr30, K3A_Y, 444, K3A_Y)
s.junction(444, K3A_Y)

# J5 EXT. AMP. + R31 100k down below K3A_Y
s.wire(444, K3A_Y, 444, K3A_Y + 16.0)
s.junction(444, K3A_Y + 16.0)
s.sym("R", "R31", "100k", 444, K3A_Y + 23.81, lx=-10.2, ly=-0.8)
s.wire(444, K3A_Y + 16.0, 444, K3A_Y + 20.0)
s.gnd(444, K3A_Y + 27.62)

j5 = s.jack("J5", "1/4 in", 458, K3A_Y + 18.54, lx=2.6, ly=-9.0)
s.wire(444, K3A_Y + 16.0, j5["tip"][0], K3A_Y + 16.0)
s.wire(j5["sleeve"][0], j5["sleeve"][1], 450, j5["sleeve"][1])
s.gnd(450, j5["sleeve"][1])
s.text("EXT. AMP.", 452, K3A_Y + 29.0, 1.15)

# R32 10k -> V3B grid (pin 7)
s.wire(444, K3A_Y, 444, V3_Y)
lr32, rr32 = s.series_h("R", "R32", "10k", 458, V3_Y)
s.wire(444, V3_Y, lr32, V3_Y)

# V3B: 12DW7 Section #1 (high-mu, unit=1 -> pins 6/7/8) — voltage-gain driver with NFB
v3b = s.triode("V3B", "12DW7", 482, V3_Y, unit=1, lx=-13.2, ly=-9.2)
s.wire(rr32, V3_Y, v3b["g"][0], V3_Y)
P3B_Y = V3_Y - 16.0
s.wire(482, v3b["p"][1], 482, P3B_Y)
s.junction(482, P3B_Y)
s.sym("R", "R33", "220k", 482, P3B_Y - 6.81, lx=-10.2, ly=-0.8)
s.wire(482, P3B_Y, 482, P3B_Y - 3.0)
s.wire(482, P3B_Y - 10.62, 482, P3B_Y - 14.0)
s.glabel("E", 482, P3B_Y - 14.0, 90)

# V3B cathode (2.4 V): R34 3.3k -> K3BM tap -> R35 33 to GND; R43 4.7k // C24 500p from NFB
K3BM_Y = V3_Y + 26.0
s.wire(482, v3b["k"][1], 482, V3_Y + 12.0)
s.sym("R", "R34", "3.3k", 482, V3_Y + 15.81, lx=-9.8, ly=-0.8)
s.wire(482, V3_Y + 19.62, 482, K3BM_Y)
s.junction(482, K3BM_Y)
s.sym("R", "R35", "33", 482, K3BM_Y + 6.81, lx=-8.2, ly=-0.8)
s.wire(482, K3BM_Y, 482, K3BM_Y + 3.0)
s.gnd(482, K3BM_Y + 10.62)

# Global NFB R43 4.7k || C24 500p into K3BM_Y via clean lower lane (y = 166)
NFB_Y = 166.0
s.wire(482, K3BM_Y, 496, K3BM_Y)
s.wire(496, K3BM_Y, 496, NFB_Y)
s.wire(496, NFB_Y, 502, NFB_Y)
s.junction(502, NFB_Y)
lr43, rr43 = s.series_h("R", "R43", "4.7k", 514, NFB_Y)
s.wire(502, NFB_Y, lr43, NFB_Y)
s.wire(rr43, NFB_Y, 526, NFB_Y)
s.junction(526, NFB_Y)
lc24, rc24 = s.series_h("C", "C24", "500p", 514, NFB_Y + 12.0)
s.wire(502, NFB_Y, 502, NFB_Y + 12.0)
s.wire(502, NFB_Y + 12.0, lc24, NFB_Y + 12.0)
s.wire(rc24, NFB_Y + 12.0, 526, NFB_Y + 12.0)
s.wire(526, NFB_Y + 12.0, 526, NFB_Y)
s.wire(526, NFB_Y, 534, NFB_Y)
s.glabel("NFB", 534, NFB_Y, 0)

# ---- V4 (12AU7) floating paraphase phase inverter ----------------------------
V4A_Y = 78.0
V4B_Y = 148.0
V4_X = 548.0

# C20 .01u from V3B plate -> V4A grid (pin 2), routed at x=512 clear of R36 at x=522
lc20, rc20 = s.series_h("C", "C20", ".01u", 498, P3B_Y)
s.wire(482, P3B_Y, lc20, P3B_Y)
s.wire(rc20, P3B_Y, 510, P3B_Y)
s.wire(510, P3B_Y, 510, V4A_Y)
s.wire(510, V4A_Y, 522, V4A_Y)
s.junction(522, V4A_Y)

v4a = s.triode("V4A", "12AU7", V4_X, V4A_Y, unit=2, lx=-13.2, ly=-9.2)
v4b = s.triode("V4B", "12AU7", V4_X, V4B_Y, unit=1, lx=-13.2, ly=-9.2)
s.wire(522, V4A_Y, v4a["g"][0], V4A_Y)

# Grid leaks R36 1M (V4A pin 2) and R38 1M (V4B pin 7) to GND
s.sym("R", "R36", "1M", 522, V4A_Y + 7.81, lx=-8.2, ly=-0.8)
s.wire(522, V4A_Y, 522, V4A_Y + 4.0)
s.gnd(522, V4A_Y + 11.62)

s.wire(522, V4B_Y, v4b["g"][0], V4B_Y)
s.junction(522, V4B_Y)
s.sym("R", "R38", "1M", 522, V4B_Y + 7.81, lx=-8.2, ly=-0.8)
s.wire(522, V4B_Y, 522, V4B_Y + 4.0)
s.gnd(522, V4B_Y + 11.62)

# Plate loads R40 47k 1W 5% (V4A pin 1) and R39 47k 1W 5% (V4B pin 6) off rail D
P4A_Y = V4A_Y - 16.0
P4B_Y = V4B_Y - 16.0
s.wire(V4_X, v4a["p"][1], V4_X, P4A_Y)
s.junction(V4_X, P4A_Y)
s.sym("R", "R40", "47k 1W 5%", V4_X, P4A_Y - 6.81, lx=-14.2, ly=-0.8)
s.wire(V4_X, P4A_Y, V4_X, P4A_Y - 3.0)
s.wire(V4_X, P4A_Y - 10.62, V4_X, P4A_Y - 14.0)
s.glabel("D", V4_X, P4A_Y - 14.0, 90)

s.wire(V4_X, v4b["p"][1], V4_X, P4B_Y)
s.junction(V4_X, P4B_Y)
s.sym("R", "R39", "47k 1W 5%", V4_X, P4B_Y - 6.81, lx=-14.2, ly=-0.8)
s.wire(V4_X, P4B_Y, V4_X, P4B_Y - 3.0)
s.wire(V4_X, P4B_Y - 10.62, V4_X, P4B_Y - 14.0)
s.glabel("D", V4_X, P4B_Y - 14.0, 90)

# Shared cathodes (pins 3 & 8) -> R37 1.5k -> GND (10.5 V)
K4_X = V4_X + 12.0
K4_Y = V4B_Y + 12.0
s.wire(V4_X, v4a["k"][1], V4_X, V4A_Y + 12.0)
s.wire(V4_X, V4A_Y + 12.0, K4_X, V4A_Y + 12.0)
s.wire(K4_X, V4A_Y + 12.0, K4_X, K4_Y)
s.wire(V4_X, v4b["k"][1], V4_X, K4_Y)
s.wire(V4_X, K4_Y, K4_X, K4_Y)
s.junction(K4_X, K4_Y)
s.sym("R", "R37", "1.5k", K4_X, K4_Y + 6.81, lx=2.4, ly=-0.8)
s.wire(K4_X, K4_Y, K4_X, K4_Y + 3.0)
s.gnd(K4_X, K4_Y + 10.62)

# Floating paraphase summing divider: R41 820k 5% (P4A -> NPP) and R42 1M 5% (NPP -> P4B), C22 .1u -> V4B grid
DIV_X = 576.0
NPP_Y = 104.0
s.wire(V4_X, P4A_Y, DIV_X, P4A_Y)
s.junction(DIV_X, P4A_Y)
s.sym("R", "R41", "820k 5%", DIV_X, 82.0, lx=2.4, ly=-0.8)
s.wire(DIV_X, P4A_Y, DIV_X, 78.19)
s.wire(DIV_X, 85.81, DIV_X, NPP_Y)
s.junction(DIV_X, NPP_Y)
s.sym("R", "R42", "1M 5%", DIV_X, 118.0, lx=2.4, ly=-0.8)
s.wire(DIV_X, NPP_Y, DIV_X, 114.19)
s.wire(DIV_X, 121.81, DIV_X, P4B_Y)
s.wire(V4_X, P4B_Y, DIV_X, P4B_Y)
s.junction(DIV_X, P4B_Y)

# C22 .1u from NPP (DIV_X, NPP_Y) -> V4B grid (522, V4B_Y) via clean lane above V4B
s.wire(DIV_X, NPP_Y, 542, NPP_Y)
lc22, rc22 = s.series_h("C", "C22", ".1u", 532, NPP_Y)
s.wire(542, NPP_Y, rc22, NPP_Y)
s.wire(lc22, NPP_Y, 514, NPP_Y)
s.wire(514, NPP_Y, 514, V4B_Y)
s.wire(514, V4B_Y, 522, V4B_Y)

# =============================================================================
# OUTPUT STAGE: V5, V6 (7027A), OT 8950029, SW2 (8/4/2 R), J6 EXT. SPKR., SPK1
# =============================================================================
s.caption(
    "Output — V5 & V6 (2 × 7027A, fixed bias −58 V), OT 8950029, SW2 (8/4/2 Ω), J6 EXT. SPKR. & 4-pin SPK1",
    592, 12, 1.55,
)

OUT_X = 648.0
v5 = s.pentode("V5", "7027A", OUT_X, V4A_Y, lx=-14.4, ly=-10.2)
v6 = s.pentode("V6", "7027A", OUT_X, V4B_Y, lx=-14.4, ly=-10.2)

# V4A plate -> C23 .33u -> R44 100k 5% (to NBIAS) + R47 47k -> V5 pin 5 (g1)
s.wire(DIV_X, P4A_Y, 592, P4A_Y)
s.wire(592, P4A_Y, 592, V4A_Y)
lc23, rc23 = s.series_h("C", "C23", ".33u", 602, V4A_Y)
s.wire(592, V4A_Y, lc23, V4A_Y)
s.wire(rc23, V4A_Y, 614, V4A_Y)
s.junction(614, V4A_Y)
s.sym("R", "R44", "100k 5%", 614, V4A_Y + 7.81, lx=-12.8, ly=-0.8)
s.wire(614, V4A_Y, 614, V4A_Y + 4.0)
s.wire(614, V4A_Y + 11.62, 614, V4A_Y + 16.0)
s.glabel("NBIAS", 614, V4A_Y + 16.0, 270)
lr47, rr47 = s.series_h("R", "R47", "47k", 626, V4A_Y)
s.wire(614, V4A_Y, lr47, V4A_Y)
s.wire(rr47, V4A_Y, v5["g1"][0], V4A_Y)

# V4B plate -> C21 .33u -> R45 100k 5% (to NBIAS) + R46 47k -> V6 pin 5 (g1)
s.wire(DIV_X, P4B_Y, 592, P4B_Y)
s.wire(592, P4B_Y, 592, V4B_Y)
lc21, rc21 = s.series_h("C", "C21", ".33u", 602, V4B_Y)
s.wire(592, V4B_Y, lc21, V4B_Y)
s.wire(rc21, V4B_Y, 614, V4B_Y)
s.junction(614, V4B_Y)
s.sym("R", "R45", "100k 5%", 614, V4B_Y - 7.81, lx=-12.8, ly=-0.8)
s.wire(614, V4B_Y, 614, V4B_Y - 4.0)
s.wire(614, V4B_Y - 11.62, 614, V4B_Y - 16.0)
s.glabel("NBIAS", 614, V4B_Y - 16.0, 90)
lr46, rr46 = s.series_h("R", "R46", "47k", 626, V4B_Y)
s.wire(614, V4B_Y, lr46, V4B_Y)
s.wire(rr46, V4B_Y, v6["g1"][0], V4B_Y)

# Screens (pins 1,4): R48 470 2W and R49 470 2W -> rail B (580 V)
lr48, rr48 = s.series_h("R", "R48", "470 2W", v5["g2"][0] + 10.0, v5["g2"][1])
s.wire(v5["g2"][0], v5["g2"][1], lr48, v5["g2"][1])
s.wire(rr48, v5["g2"][1], v5["g2"][0] + 20.0, v5["g2"][1])
s.glabel("B", v5["g2"][0] + 20.0, v5["g2"][1], 0)

lr49, rr49 = s.series_h("R", "R49", "470 2W", v6["g2"][0] + 10.0, v6["g2"][1])
s.wire(v6["g2"][0], v6["g2"][1], lr49, v6["g2"][1])
s.wire(rr49, v6["g2"][1], v6["g2"][0] + 20.0, v6["g2"][1])
s.glabel("B", v6["g2"][0] + 20.0, v6["g2"][1], 0)

# Cathodes (pin 8) -> GND
s.wire(OUT_X, v5["k"][1], OUT_X, v5["k"][1] + 5.0)
s.gnd(OUT_X, v5["k"][1] + 5.0)
s.wire(OUT_X, v6["k"][1], OUT_X, v6["k"][1] + 5.0)
s.gnd(OUT_X, v6["k"][1] + 5.0)

# Output transformer T2 (OT 8950029)
ot = s.ot_pp("T2", "OT 8950029", 710, 113, lx=-8.0, ly=-14.0)
s.wire(OUT_X, v5["p"][1], OUT_X, 46.0)
s.wire(OUT_X, 46.0, 690, 46.0)
s.wire(690, 46.0, 690, ot["pri_a"][1])
s.wire(690, ot["pri_a"][1], ot["pri_a"][0], ot["pri_a"][1])
s.text("BROWN", 666, 44.0, 1.1)

s.wire(OUT_X, v6["p"][1], OUT_X, 128.0)
s.wire(OUT_X, 128.0, 690, 128.0)
s.wire(690, 128.0, 690, ot["pri_b"][1])
s.wire(690, ot["pri_b"][1], ot["pri_b"][0], ot["pri_b"][1])
s.text("BLUE", 670, 126.0, 1.1)

s.wire(ot["ct"][0], ot["ct"][1], 694, ot["ct"][1])
s.glabel("A", 694, ot["ct"][1], 180)
s.text("RED", 695, ot["ct"][1] - 2.6, 1.05)

# Secondary: WHITE 8R -> NFB & SW2 (8/4/2 R) -> J6 EXT. SPKR. and 4-pin SPK1; BLCK COMMON -> GND
SY_H = ot["sec_h"][1]
SY_C = ot["sec_c"][1]
s.wire(ot["sec_h"][0], SY_H, 730, SY_H)
s.junction(730, SY_H)
s.wire(730, SY_H, 730, SY_H - 12.0)
s.glabel("NFB", 730, SY_H - 12.0, 90)
s.text("WHITE 8Ω", 718, SY_H - 2.6, 1.05)

# SW2: three throws, drawn at the middle (4 ohm) one as on the sheet. The
# library's transformer has no secondary taps, so the 4 and 2 ohm leads are
# named nets. J6 is drawn as printed: body on the SW2 output (socket pin 1),
# tip spring on COMMON (pin 4).
sw2 = s.switch_throws("SW2", "8/4/2 Ω", 768, SY_H + 5.08, ly=-10.8, mirror=True)
s.wire(730, SY_H, *sw2["throws"][0])
s.glabel("T2 YEL 4Ω", 758, sw2["throws"][1][1], 180)
s.wire(758, sw2["throws"][1][1], *sw2["throws"][1])
s.glabel("T2 RED/WHT 2Ω", 758, sw2["throws"][2][1], 180)
s.wire(758, sw2["throws"][2][1], *sw2["throws"][2])
SP_X = 780.0
s.wire(*sw2["pole"], SP_X, SY_H + 5.08)
s.junction(SP_X, SY_H + 5.08)

j6 = s.jack("J6", "1/4 in", 800, SY_H - 8.0, lx=2.6, ly=-8.8)
s.wire(SP_X, SY_H + 5.08, SP_X, j6["sleeve"][1])
s.wire(SP_X, j6["sleeve"][1], *j6["sleeve"])
s.wire(*j6["tip"], 788, j6["tip"][1])
s.gnd(788, j6["tip"][1], 180)
s.text("EXT. SPKR.", 794, SY_H - 13.5, 1.1)

spk1 = s.jack("SPK1", "4-pin", 800, SY_H + 34.54, lx=2.6, ly=-8.8)
s.wire(SP_X, SY_H + 5.08, SP_X, spk1["tip"][1])
s.wire(SP_X, spk1["tip"][1], *spk1["tip"])
s.wire(*spk1["sleeve"], 790, spk1["sleeve"][1])
s.gnd(790, spk1["sleeve"][1])
s.text("8Ω SPKR (pin 1 hot, pin 4 com)", 776, SY_H + 46.0, 1.05)

s.wire(ot["sec_c"][0], SY_C, 730, SY_C)
s.gnd(730, SY_C)
s.text("BLCK COM", 718, SY_C + 3.2, 1.05)
s.text("SW2 selects 8 Ω (WHITE), 4 Ω (YEL) or 2 Ω (RED/WHT); NFB stays on 8 Ω", 706, SY_C + 24.0, 1.05)

# Move the whole right half clear of Channel 1's switch and tone network
s.items[_right_from:] = [(kind, [(x + RIGHT_DX, y) for x, y in pts], extra)
                         for kind, pts, extra in s.items[_right_from:]]

# =============================================================================
# BAND 3 (BOTTOM): POWER SUPPLY (PT 8930076), BRIDGE, STANDBY, B+, BIAS, VR7
# =============================================================================
PY = 272.0
s.caption(
    "Power supply — PT 8930076, 4×F-10 bridge, standby return (SW3/D5/PL2), B+ ladder, F-8 bias (−58 V) & VR7 hum balance",
    10, 224, 1.55,
)

# Mains input (120 V AC 50/60 Hz): F1 4A -> SW5 POWER -> PT primary; PL1 neon across switched primary;
# SPDT POLARITY SW4 + C32 .047u 600V on both mains legs
YA, YB, YG = PY - 5.08, PY + 5.08, PY + 20.0
pt = s.pt("T1", "PT 8930076", 122, PY, lx=-7.5, ly=-13.8)

s.glabel("120V L", 10, YA, 180)
f1l, f1r = s.fuse("F1", "4A", 28, YA, lx=-2.8, ly=-6.2)
s.wire(10, YA, f1l, YA)
sw5l, sw5r = s.switch("SW5", "SPST", 68, YA, lx=-3.4, ly=-6.2)
s.wire(f1r, YA, sw5l, YA)
s.wire(sw5r, YA, pt["pri1"][0], YA)

s.glabel("120V N", 10, YB, 180)
s.wire(10, YB, pt["pri2"][0], YB)

# Mains pilot lamp PL1 across switched primary (x = 92)
s.junction(92, YA)
s.junction(92, YB)
s.lamp("PL1", "neon", 92, PY, lx=2.6, ly=-1.0)
s.wire(92, YA, 92, PY - 3.81)
s.wire(92, PY + 3.81, 92, YB)

# SPDT POLARITY SW4 + C32 .047u 600V to chassis ground (both throws drawn!)
s.gnd(24, YG)
lc32, rc32 = s.series_h("C", "C32", ".047u 600V", 36, YG)
s.wire(24, YG, lc32, YG)
sw4 = s.switch_throws("SW4", "SPDT", 52, YG, throws=2, lx=-3.4, ly=-8.2)
s.wire(rc32, YG, *sw4["pole"])
s.wire(*sw4["throws"][0], 57.08, YA)     # throw 1: between F1 and SW5 (as drawn)
s.junction(57.08, YA)
s.junction(18, YB)
s.wire(18, YB, 18, YG + 8.0)
s.wire(18, YG + 8.0, 57.08, YG + 8.0)
s.wire(57.08, YG + 8.0, *sw4["throws"][1])  # throw 2: the return side
s.text("240 V models: 2 A fuse & BLCK-to-BLUE/WH series primary; unswitched AC outlet ahead of F1", 10, YG + 13.0, 1.0)

# Un-tapped HV secondary (RED/WH, RED; T1.4 waived in sch_open_pins.yaml) -> 4x F-10 bridge (D1-D4)
ht_a = pt["ht_a"]
ht_b = pt["ht_b"]
BX_L, BX_R = 160.0, 186.0
BY_TOP = PY - 18.0
BY_MID = PY
BY_BOT = PY + 18.0

# Bridge diodes: rot=90 puts A at bottom, K at top
s.sym("DIODE_SS", "D1", "F-10", BX_L, BY_TOP + 9.0, rot=90, lx=-10.2, ly=-0.8)
s.sym("DIODE_SS", "D3", "F-10", BX_L, BY_MID + 9.0, rot=90, lx=-10.2, ly=-0.8)
s.wire(BX_L, BY_TOP, BX_L, BY_TOP + 3.92)
s.wire(BX_L, BY_TOP + 14.08, BX_L, BY_MID + 3.92)
s.wire(BX_L, BY_MID + 14.08, BX_L, BY_BOT)
s.junction(BX_L, BY_MID)

s.sym("DIODE_SS", "D2", "F-10", BX_R, BY_TOP + 9.0, rot=90, lx=-10.6, ly=-0.8)
s.sym("DIODE_SS", "D4", "F-10", BX_R, BY_MID + 9.0, rot=90, lx=-10.6, ly=-0.8)
s.wire(BX_R, BY_TOP, BX_R, BY_TOP + 3.92)
s.wire(BX_R, BY_TOP + 14.08, BX_R, BY_MID + 3.92)
s.wire(BX_R, BY_MID + 14.08, BX_R, BY_BOT)
s.junction(BX_R, BY_MID)

# Connect PT HV secondary to bridge AC midpoints + tap RED/WH for bias supply
s.wire(ht_a[0], ht_a[1], 140, ht_a[1])
s.wire(140, ht_a[1], 140, BY_MID)
s.wire(140, BY_MID, BX_L, BY_MID)
s.junction(140, ht_a[1])
s.wire(140, ht_a[1], 140, BY_TOP - 8.0)
s.glabel("BIAS_AC", 140, BY_TOP - 8.0, 90)
s.text("RED/WH", 136, ht_a[1] - 2.6, 1.0)

s.wire(ht_b[0], ht_b[1], 144, ht_b[1])
s.wire(144, ht_b[1], 144, BY_BOT + 18.0)
s.wire(144, BY_BOT + 18.0, 206, BY_BOT + 18.0)
s.wire(206, BY_BOT + 18.0, 206, BY_MID)
s.wire(206, BY_MID, BX_R, BY_MID)
s.text("RED", 136, ht_b[1] + 2.6, 1.0)

# Bridge positive rail (top = A, 582 V) and bridge negative return (bottom -> C31/R58 -> SW3 -> D5 -> GND)
s.wire(BX_L, BY_TOP, BX_R, BY_TOP)
s.wire(BX_L, BY_BOT, BX_R, BY_BOT)

# Stacked reservoir C30/C31 (80u 450V) || R57/R58 (100k 2W) between A (BY_TOP) and bridge negative (BY_BOT)
RY = BY_TOP
s.wire(BX_R, RY, 272, RY)
s.wire(BX_R, BY_BOT, 248, BY_BOT)
for x, lib, upper, lower, val in [
    (224, "C", "C30", "C31", "80u 450V"),
    (246, "R", "R57", "R58", "100k 2W"),
]:
    s.sym(lib, upper, val, x, RY + 9.0, lx=-12.8 if lib == "C" else 2.4, ly=-0.8)
    s.wire(x, RY, x, RY + 5.19)
    s.wire(x, RY + 12.81, x, BY_MID)
    s.sym(lib, lower, val, x, BY_MID + 9.0, lx=-12.8 if lib == "C" else 2.4, ly=-0.8)
    s.wire(x, BY_MID, x, BY_MID + 5.19)
    s.wire(x, BY_MID + 12.81, x, BY_BOT)
    s.junction(x, RY)
    s.junction(x, BY_MID)
    s.junction(x, BY_BOT)
s.wire(224, BY_MID, 246, BY_MID)

# Negative return: bridge - (x=248, BY_BOT) -> STANDBY SW3 -> PL2/D5 junction -> D5 F-10 (K left, A right -> GND)
SW_Y = BY_BOT + 10.0
s.wire(248, BY_BOT, 248, SW_Y)
sw3l, sw3r = s.switch("SW3", "SPST", 264, SW_Y, lx=-3.4, ly=6.2)
s.wire(248, SW_Y, sw3l, SW_Y)
s.wire(sw3r, SW_Y, 282, SW_Y)
s.junction(282, SW_Y)
# D5 F-10: cathode (pin 2) on LEFT at SW3/PL2 junction, anode (pin 1) on RIGHT to GND -> rot=180!
s.sym("DIODE_SS", "D5", "F-10", 298, SW_Y, rot=180, label_rot=0, lx=-2.6, ly=5.6)
s.wire(282, SW_Y, 292.92, SW_Y)
s.wire(303.08, SW_Y, 312, SW_Y)
s.gnd(312, SW_Y, 0)

# Standby neon pilot lamp PL2 + R54 120k from rail D down to SW3/D5 junction (282, SW_Y)
s.lamp("PL2", "neon", 282, SW_Y - 12.0, lx=2.6, ly=-1.0)
s.wire(282, SW_Y, 282, SW_Y - 8.19)
s.sym("R", "R54", "120k", 282, SW_Y - 24.0, lx=2.6, ly=-0.8)
s.wire(282, SW_Y - 15.81, 282, SW_Y - 20.19)
s.wire(282, SW_Y - 27.81, 282, SW_Y - 31.0)
s.glabel("D", 282, SW_Y - 31.0, 90)

# Rail A glabel (582 V)
s.junction(272, RY)
s.wire(272, RY, 272, RY - 8.0)
s.glabel("A", 272, RY - 8.0, 90)

# Screen supply branch UP off A: R56 1k 10W -> rail B (580 V), stacked filter C29 (40u 450V) + C28C (40u 500V) completely ABOVE RY!
SCR_Y = RY - 32.0
s.wire(272, RY, 312, RY)
s.junction(312, RY)
s.sym("R", "R56", "1k 10W", 312, RY - 16.0, lx=-12.8, ly=-0.8)
s.wire(312, RY, 312, RY - 12.19)
s.wire(312, RY - 19.81, 312, SCR_Y)
s.wire(312, SCR_Y, 348, SCR_Y)
s.junction(326, SCR_Y)
s.wire(326, SCR_Y, 326, SCR_Y - 6.0)
s.glabel("B", 326, SCR_Y - 6.0, 90)
# Stacked C29 (40u 450V) + C28C (40u 500V) from B (348, SCR_Y) to GND (cleanly above RY!)
s.sym("C", "C29", "40u 450V", 348, SCR_Y + 6.0, lx=2.4, ly=-0.8)
s.wire(348, SCR_Y, 348, SCR_Y + 2.19)
s.sym("C", "C28C", "40u 500V", 348, SCR_Y + 17.0, lx=2.4, ly=-0.8)
s.wire(348, SCR_Y + 9.81, 348, SCR_Y + 13.19)
s.gnd(348, SCR_Y + 20.81)

# Main B+ dropper ladder along RY: A -> R55 4.7k 2W -> C (490 V, C28B) -> R53 4.7k 2W -> D (405 V, C28A) -> R52 2.2k -> E (390 V, C27)
s.wire(312, RY, 360, RY)
lr55, rr55 = s.series_h("R", "R55", "4.7k 2W", 372, RY)
s.wire(360, RY, lr55, RY)
s.wire(rr55, RY, 390, RY)
s.junction(390, RY)
s.wire(390, RY, 390, RY - 8.0)
s.glabel("C", 390, RY - 8.0, 90)
s.sym("C", "C28B", "40u 500V", 390, RY + 6.81, lx=2.4, ly=-0.8)
s.wire(390, RY, 390, RY + 3.0)
s.gnd(390, RY + 10.62)

lr53, rr53 = s.series_h("R", "R53", "4.7k 2W", 414, RY)
s.wire(390, RY, lr53, RY)
s.wire(rr53, RY, 432, RY)
s.junction(432, RY)
s.wire(432, RY, 432, RY - 8.0)
s.glabel("D", 432, RY - 8.0, 90)
s.sym("C", "C28A", "40u 500V", 432, RY + 6.81, lx=2.4, ly=-0.8)
s.wire(432, RY, 432, RY + 3.0)
s.gnd(432, RY + 10.62)

lr52, rr52 = s.series_h("R", "R52", "2.2k", 456, RY)
s.wire(432, RY, lr52, RY)
s.wire(rr52, RY, 474, RY)
s.junction(474, RY)
s.wire(474, RY, 474, RY - 8.0)
s.glabel("E", 474, RY - 8.0, 90)
s.sym("C", "C27", "40u 450V", 474, RY + 6.81, lx=2.4, ly=-0.8)
s.wire(474, RY, 474, RY + 3.0)
s.gnd(474, RY + 10.62)

# ---- Negative bias supply (-58 V): BIAS_AC -> C26 .047u 600V -> R51 56k 5% & D6 F-8 (K left, A right)
#      -> R50 68k 5% & C25 10u 100V -> R65 10k -> C33 10u 100V -> NBIAS (-58 V)
BY_N = RY + 8.0
s.glabel("BIAS_AC", 506, BY_N, 180)
lc26, rc26 = s.series_h("C", "C26", ".047u 600V", 520, BY_N)
s.wire(506, BY_N, lc26, BY_N)
s.wire(rc26, BY_N, 534, BY_N)
s.junction(534, BY_N)
s.sym("R", "R51", "56k 5%", 534, BY_N + 7.81, lx=-11.4, ly=-0.8)
s.wire(534, BY_N, 534, BY_N + 4.0)
s.gnd(534, BY_N + 11.62)

# D6 F-8: rot=180 puts cathode (pin 2) on LEFT toward AC (C26/R51) and anode (pin 1) on RIGHT toward -58 V!
s.sym("DIODE_SS", "D6", "F-8", 550, BY_N, rot=180, label_rot=0, lx=-2.6, ly=-5.8)
s.wire(534, BY_N, 544.92, BY_N)
s.wire(555.08, BY_N, 588, BY_N)
s.junction(566, BY_N)
s.sym("R", "R50", "68k 5%", 566, BY_N + 7.81, lx=-11.4, ly=-0.8)
s.wire(566, BY_N, 566, BY_N + 4.0)
s.gnd(566, BY_N + 11.62)

s.junction(582, BY_N)
s.sym("C", "C25", "10u 100V", 582, BY_N + 7.81, lx=2.4, ly=-0.8)
s.wire(582, BY_N, 582, BY_N + 4.0)
s.gnd(582, BY_N + 11.62)

lr65, rr65 = s.series_h("R", "R65", "10k", 602, BY_N)
s.wire(588, BY_N, lr65, BY_N)
s.wire(rr65, BY_N, 622, BY_N)
s.junction(616, BY_N)
s.sym("C", "C33", "10u 100V", 616, BY_N + 7.81, lx=2.4, ly=-0.8)
s.wire(616, BY_N, 616, BY_N + 4.0)
s.gnd(616, BY_N + 11.62)
s.glabel("NBIAS", 622, BY_N, 0)
s.text("Bias caps C25, C33: + to ground, − to −58 V rail", 514, BY_N + 18.0, 1.0)

# ---- 6.3 V AC heater hum balance VR7 (100 R, wiper to NBIAS / -58 V via reference X)
HY = RY + 8.0
s.glabel("6.3V GRN/WHT", 666, HY, 180)
s.wire(666, HY, 680.19, HY)
s.sym("POT", "VR7", "100", 684, HY, rot=270, label_rot=0, lx=-4.2, ly=-7.6)
s.wire(687.81, HY, 702, HY)
s.glabel("6.3V GRN", 702, HY, 0)
s.wire(684, HY + 5.08, 684, HY + 12.0)
s.glabel("NBIAS", 684, HY + 12.0, 270)
s.text("VR7 HUM BAL sits across T1's 6.3 V winding, leads GRN/WHT and GRN (no pins on T1's symbol); wiper to −58 V (X). GRN/WHT feeds V1–V4 pins 4+5 and V5–V6 pin 7, GRN feeds pin 9 and pin 2", 650, HY + 20.0, 1.0)

s.write(OUT, [
    "Ampeg B-15S Portaflex (DWG. NO. 06400, PART NO. 40102580, REV. C, 3-71) — 2×12AX7 channels with SW1 Bass/Flat/Guitar & PEC NO. 6470000 tone boards, 12DW7 CF/driver, 12AU7 floating paraphase, 2×7027A fixed bias, 4×F-10 bridge.",
    "Redrawn from factory schematic facts. Board layout not drawn.",
])
print(f"wrote {OUT}")

