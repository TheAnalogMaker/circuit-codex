#!/usr/bin/env python3
"""Generate amps/6g6/schematic.kicad_sch from the stage-template library.

Values per the published Fender "Bassman" Model 6G6 drawing (B-FA, P/B), both
pages (schematic p. 1 and layout p. 2) — see amps/6g6/meta.yaml. Redrawn from
circuit facts; never reproduced or traced from a factory drawing.

Two full channels (Bass, Normal) mix through 470 kOhm resistors directly at
the long-tailed-pair phase inverter's grid (V4A, no separate 500 pF mixing
capacitor), ahead of a fixed-bias 5881 pair (V5/V6) fed by a GZ34 full-wave
tube rectifier (V7).

Both B-FA pages literally flag V2A and V2B (Bass second tube) with boxed "A"
(the +375 V lane, BPA) alongside Normal V3A/V3B rather than the +250 V lane
(BP250); this drawing reproduces B-FA literally and voltages.yaml marks the
affected nodes disputed.

The mains side (AC switch, 3 A fuse, two-position SPDT ground switch with
0.05 uF / 600 V capacitor), the standby switch after the two parallel 20 uF
reservoir capacitors, every input and speaker jack contact, and the 6.3 V
pilot lamp are drawn. The 5 V and 6.3 V windings, tube heaters, and the
external loudspeaker are omitted.

Pin assignments follow the B-FA layout page wire-for-wire: on all four 7025
sockets (V1..V4), section A uses pins 1-2-3 (unit=2) and section B uses pins
6-7-8 (unit=1).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "6g6" / "schematic.kicad_sch"
s = Sch()


def input_pair(ch, y, j1, j2, r1, r2, rleak, gx):
    """Two switched jacks, a 68k from each tip to the grid, 1M at jack 1's tip.
    Jack 2's contact rests on jack 1's tip, jack 1's on ground (both B-FA pages)."""
    gb = gx - 6.0
    ja = s.jack_sw(j2, f"{ch} in 2", 14, y - 6.54, mirror=True, lx=-8.5, ly=-7.0)
    jb = s.jack_sw(j1, f"{ch} in 1", 14, y + 6.54, mirror=True, lx=-8.5, ly=-7.0)
    for j in (ja, jb):
        sx, sy = j["sleeve"]
        s.wire(sx, sy, 22, sy)
        s.wire(22, sy, 22, sy + 2.5)
        s.gnd(22, sy + 2.5)
    for j, ref in ((ja, r2), (jb, r1)):
        ty = j["tip"][1]
        s.wire(j["tip"][0], ty, 26, ty)
        left, right = s.series_h("R", ref, "68k", 33, ty)
        s.wire(26, ty, left, ty)
        s.wire(right, ty, gb, ty)
        s.wire(gb, ty, gb, y)
    y1 = jb["tip"][1]
    s.junction(26, y1)
    s.sym("R", rleak, "1M", 26, y1 + 3.81, lx=2.4, ly=0.0)
    s.gnd(26, y1 + 7.62)
    nx, ny = ja["norm"]
    s.wire(nx, ny, 26, ny)
    s.wire(26, ny, 26, y1)
    nx, ny = jb["norm"]
    s.wire(nx, ny, 22, ny)
    s.wire(22, ny, 22, jb["sleeve"][1])
    s.junction(22, jb["sleeve"][1])
    s.junction(gb, y)
    s.wire(gb, y, gx, y)


# ============================ BASS CHANNEL (V1A/V1B + V2A/V2B) ===============
BY = 48.0
t1a = s.triode("V1A", "7025", 58, BY, unit=2)
input_pair("Bass", BY, "JB1", "JB2", "R2s", "R1s", "RG1A", t1a["g"][0])

# V1A cathode: 2.7k || 25uF 25V
s.wire(58, BY + 7.62, 58, BY + 11)
s.wire(58, BY + 11, 65, BY + 11)
s.shunt_rc("RK1A", "2.7k", "CK1A", "25u 25V", 65, BY + 11)

# V1A plate -> 220k -> BP250 (+250 V lane)
s.plate_load("RL1A", "220k", t1a["p"], "BP250")
P1A_Y = BY - 7.62 - 3.48

# V1B direct-coupled cathode follower (pins 6-7-8, plate straight on BP250, 100k cathode load)
t1b = s.triode("V1B", "7025", 100, BY, unit=1)
gx1b = t1b["g"][0]
s.junction(58, P1A_Y)
s.wire(58, P1A_Y, gx1b - 4.5, P1A_Y)
s.wire(gx1b - 4.5, P1A_Y, gx1b - 4.5, BY)
s.wire(gx1b - 4.5, BY, gx1b, BY)
s.wire(100, BY - 7.62, 100, BY - 14)
s.glabel("BP250", 100, BY - 14, 90)
s.wire(100, BY + 7.62, 100, BY + 11)
s.wire(100, BY + 11, 100, BY + 20)
s.sym("R", "RK1B", "100k", 100, BY + 23.81, lx=2.4)
s.gnd(100, BY + 27.62)
NA_Y = BY + 11
s.junction(100, NA_Y)

# --- Bass tone network (B-FA):
# NA -> 100p (CTN1) -> NT (Volume top)
# NT -> 56k (RTN1) -> NB (Bass pot wiper)
# NA -> 1M (RTN2) -> NX
# NX -> 0.25u (CTN2) -> NB
# NX -> 0.25u (CTN3) -> NC (Bass pot foot)
# VR1 25k-L rheostat: wiper on NB, pin 3 (counter-clockwise) on NC, pin 1 bare (waived in sch_open_pins.yaml)
# NC -> 820 (RBF) -> ground
s.wire(100, NA_Y, 120, NA_Y)
s.junction(120, NA_Y)
s.wire(120, NA_Y, 120, NA_Y - 16)
cl1, cr1 = s.series_h("C", "CTN1", "100p", 131, NA_Y - 16)
s.wire(120, NA_Y - 16, cl1, NA_Y - 16)
s.wire(cr1, NA_Y - 16, 146, NA_Y - 16)
NT = (146, NA_Y - 16)
s.junction(*NT)

NX_Y = NA_Y + 18
s.sym("R", "RTN2", "1M", 120, NA_Y + 9, lx=-9.8)
s.wire(120, NA_Y, 120, NA_Y + 9 - 3.81)
s.wire(120, NA_Y + 9 + 3.81, 120, NX_Y)
s.junction(120, NX_Y)

s.sym("R", "RTN1", "56k", 146, NA_Y + 1, lx=2.4)
s.wire(146, NA_Y - 16, 146, NA_Y + 1 - 3.81)
s.wire(146, NA_Y + 1 + 3.81, 146, NX_Y)
NB = (146, NX_Y)
s.junction(*NB)

bl1, br1 = s.series_h("C", "CTN2", ".25u", 133, NX_Y)
s.wire(120, NX_Y, bl1, NX_Y)
s.wire(br1, NX_Y, 146, NX_Y)

NC_Y = NX_Y + 14
s.wire(120, NX_Y, 120, NC_Y)
bl2, br2 = s.series_h("C", "CTN3", ".25u", 133, NC_Y)
s.wire(120, NC_Y, bl2, NC_Y)
s.wire(br2, NC_Y, 160, NC_Y)
NC = (160, NC_Y)
s.junction(*NC)

# Bass rheostat 25k-L: wiper (left) on NB, pin 3 (bottom) on NC, pin 1 (top) bare
s.sym("POT", "VR1", "25k-L", 160, NX_Y, mirror="y", lx=2.6, ly=-1.5)
s.wire(160 - 5.08, NX_Y, 146, NX_Y)
s.wire(160, NX_Y + 3.81, 160, NC_Y)
s.wire(160, NC_Y, 160, NC_Y + 7.19)
s.sym("R", "RBF", "820", 160, NC_Y + 11, lx=2.4)
s.gnd(160, NC_Y + 14.81)

# Bass Volume 250k-A: top fed from NT, wiper straight to V2A grid
VOL_Y = NT[1] + 3.81
s.wire(146, NT[1], 180, NT[1])
s.sym("POT", "VR2", "250k-A", 180, VOL_Y, lx=2.4, ly=-4.2)
s.gnd(180, VOL_Y + 7.62)
s.wire(180, VOL_Y + 3.81, 180, VOL_Y + 7.62)

# --- V2A/V2B (7025) — Bass second tube, 1M plate-to-plate feedback, flagged A
# Layout p. 2: V2A (Volume -> grid, bypassed 1.5k/25u cathode) = pins 1-2-3 (unit=2),
# V2B (0.05u + 1M grid, unbypassed 1.5k cathode, 0.1u -> Treble) = pins 6-7-8 (unit=1).
t2a = s.triode("V2A", "7025", 208, BY, unit=2)
s.wire(180 + 5.08, VOL_Y, 195, VOL_Y)
s.wire(195, VOL_Y, 195, BY)
s.wire(195, BY, t2a["g"][0], BY)
s.wire(208, BY + 7.62, 208, BY + 11)
s.wire(208, BY + 11, 215, BY + 11)
s.shunt_rc("RK2A", "1.5k", "CK2A", "25u 25V", 215, BY + 11)
s.plate_load("RL2A", "100k", t2a["p"], "BPA")
P2A_Y = BY - 7.62 - 3.48
s.junction(208, P2A_Y)

# Coupling cap 0.05u + 1M grid leak into V2B
t2b = s.triode("V2B", "7025", 254, BY, unit=1)
c2l, c2r = s.series_h("C", "C2A", ".05u", 226, P2A_Y)
s.wire(208, P2A_Y, c2l, P2A_Y)
s.wire(c2r, P2A_Y, 240, P2A_Y)
s.wire(240, P2A_Y, 240, BY)
s.junction(240, BY)
s.wire(240, BY, t2b["g"][0], BY)
s.sym("R", "RG2B", "1M", 240, BY + 10, lx=-9.8)
s.wire(240, BY, 240, BY + 6.19)
s.gnd(240, BY + 13.81)

# V2B cathode: 1.5k unbypassed; plate: 100k -> BPA
s.wire(254, BY + 7.62, 254, BY + 11)
s.wire(254, BY + 11, 261, BY + 11)
s.shunt_r("RK2B", "1.5k", 261, BY + 11)
s.plate_load("RL2B", "100k", t2b["p"], "BPA")
P2B_Y = BY - 7.62 - 3.48
s.junction(254, P2B_Y)

# 1M local plate-to-plate feedback resistor between V2A plate and V2B plate
FB_Y = P2A_Y - 23.0
s.wire(208, P2A_Y, 202, P2A_Y)
s.wire(202, P2A_Y, 202, FB_Y)
fbl, fbr = s.series_h("R", "RFB2", "1M", 231, FB_Y)
s.wire(202, FB_Y, fbl, FB_Y)
s.wire(fbr, FB_Y, 262, FB_Y)
s.wire(262, FB_Y, 262, P2B_Y)
s.wire(262, P2B_Y, 254, P2B_Y)

# Bass Treble control (after V2B plate): 0.1u -> 100k-L top, 0.02u cold lug -> gnd, wiper -> 470k -> MIX
tb1l, tb1r = s.series_h("C", "CTB1", ".1u", 274, P2B_Y)
s.wire(254, P2B_Y, tb1l, P2B_Y)
s.wire(tb1r, P2B_Y, 288, P2B_Y)
VR6_CY = P2B_Y + 3.81
s.sym("POT", "VR6", "100k-L", 288, VR6_CY, lx=2.6, ly=-4.2)
s.wire(288, VR6_CY + 3.81, 288, VR6_CY + 7.5)
s.sym("C", "CTB2", ".02u", 288, VR6_CY + 11.31, lx=2.4)
s.gnd(288, VR6_CY + 15.12)
rm2l, rm2r = s.series_h("R", "RM2", "470k", 306, VR6_CY)
s.wire(288 + 5.08, VR6_CY, rm2l, VR6_CY)
s.wire(rm2r, VR6_CY, 316, VR6_CY)
s.glabel("MIX", 316, VR6_CY, 0)

s.text("Bass ch. (V1A/V1B, V2A/V2B): 1 MΩ plate-to-plate feedback across V2; "
       "both B-FA pages flag V2 with boxed A (+375 V).",
       14, 16, 1.35)

# ============================ NORMAL CHANNEL (V3A/V3B) =======================
NY0 = 150.0
t3a = s.triode("V3A", "7025", 58, NY0, unit=2)
input_pair("Norm.", NY0, "JN1", "JN2", "R4s", "R3s", "RG3A", t3a["g"][0])

# V3A cathode: 1.5k || 25uF 25V; plate: 100k -> BPA
s.wire(58, NY0 + 7.62, 58, NY0 + 11)
s.wire(58, NY0 + 11, 65, NY0 + 11)
s.shunt_rc("RK3A", "1.5k", "CK3A", "25u 25V", 65, NY0 + 11)
s.plate_load("RL3A", "100k", t3a["p"], "BPA")
P3A_Y = NY0 - 7.62 - 3.48
s.junction(58, P3A_Y)

# --- Normal tone network (B-FA): tapped-treble ladder (0.02u mid cap).
# Bass pot VR4 (250k-A) wired lug-for-lug as on the B-FA layout page: wiper on
# the Treble 70k tap node, end lug (pin 3) on the 6.8k foot, pin 1 bare (waived
# in sch_open_pins.yaml).
TB_Y = P3A_Y - 10
A_Y = P3A_Y + 9.62
C_Y = A_Y + 9.62
s.wire(58, P3A_Y, 104, P3A_Y)
s.junction(104, P3A_Y)
s.wire(104, P3A_Y, 104, TB_Y)
cl3, cr3 = s.series_h("C", "CTN4", "250p", 116, TB_Y)
s.wire(104, TB_Y, cl3, TB_Y)

VR3_CY = TB_Y + 3.81
s.sym("POT_TAP", "VR3", "350k-70k tap", 160, VR3_CY, lx=2.4, ly=-4.2)
s.wire(cr3, TB_Y, 160, TB_Y)
TAP_Y = VR3_CY + 1.524

# Slope: 100k down to node A
s.wire(104, P3A_Y, 104, P3A_Y + 2)
s.sym("R", "RTN5", "100k", 104, P3A_Y + 5.81, lx=-10.2)
s.wire(104, A_Y, 114, A_Y)
s.junction(114, A_Y)
s.wire(114, A_Y, 124.19, A_Y)
cl7, cr7 = s.series_h("C", "CTN7", ".1u", 128, A_Y)
s.wire(cr7, A_Y, 136, A_Y)
s.wire(136, A_Y, 136, TAP_Y)
s.wire(136, TAP_Y, 154.92, TAP_Y)

# Mid cap: 0.02u node A -> node C
s.wire(114, A_Y, 114, A_Y + 1.0)
s.sym("C", "CTN5", ".02u", 114, A_Y + 4.81, lx=-9.2, ly=0.0)
s.wire(114, A_Y + 8.62, 114, C_Y)

# Bass rheostat: 250k-A, wiper -> TAP_Y, lug 3 -> C_Y, lug 1 bare
VR4_CY = A_Y + 4.81
s.sym("POT", "VR4", "250k-A", 142, VR4_CY, lx=2.4, ly=-1.5)
s.wire(142, VR4_CY + 3.81, 142, C_Y)
s.wire(147.08, VR4_CY, 149.0, VR4_CY)
s.wire(149.0, VR4_CY, 149.0, TAP_Y)
s.junction(149.0, TAP_Y)
s.wire(114, C_Y, 142, C_Y)
s.junction(128, C_Y)
s.sym("R", "RTN4", "6.8k", 128, C_Y + 3.81, lx=2.4, ly=0.0)
s.gnd(128, C_Y + 7.62)

# Treble cold lug -> 0.005u -> ground
s.wire(160, VR3_CY + 3.81, 160, P3A_Y + 2.0)
s.sym("C", "CTN6", ".005u", 160, P3A_Y + 5.81, lx=2.4, ly=0.0)
s.gnd(160, A_Y)

# Treble wiper -> Volume 1M-A -> V3B grid
W_Y = VR3_CY
s.wire(165.08, W_Y, 182, W_Y)
VR5_CY = W_Y + 3.81
s.sym("POT", "VR5", "1M-A", 182, VR5_CY, lx=2.4, ly=-1.5)
s.wire(182, VR5_CY + 3.81, 182, VR5_CY + 7.62)
s.gnd(182, VR5_CY + 7.62)

t3b = s.triode("V3B", "7025", 208, NY0, unit=1)
s.wire(187.08, VR5_CY, 195, VR5_CY)
s.wire(195, VR5_CY, 195, NY0)
s.wire(195, NY0, t3b["g"][0], NY0)

# V3B cathode: 2.7k || 0.1u; plate: 220k -> BPA
s.wire(208, NY0 + 7.62, 208, NY0 + 11)
s.wire(208, NY0 + 11, 215, NY0 + 11)
s.shunt_rc("RK3B", "2.7k", "CK3B", ".1u", 215, NY0 + 11)
s.plate_load("RL3B", "220k", t3b["p"], "BPA")
P3B_Y = NY0 - 7.62 - 3.48
s.junction(208, P3B_Y)

# V3B plate -> 0.05u (C3B) -> 470k (RM1) -> MIX
c3bl, c3br = s.series_h("C", "C3B", ".05u", 224, P3B_Y)
s.wire(208, P3B_Y, c3bl, P3B_Y)
rm1l, rm1r = s.series_h("R", "RM1", "470k", 242, P3B_Y)
s.wire(c3br, P3B_Y, rm1l, P3B_Y)
s.wire(rm1r, P3B_Y, 254, P3B_Y)
s.glabel("MIX", 254, P3B_Y, 0)

s.text("Normal ch. (V3A/V3B): tapped-treble ladder (0.02 µF mid cap), "
       "0.1 µF cathode bypass on V3B.",
       14, 122, 1.35)

# ============================ PHASE INVERTER (V4A/V4B) =======================
GL = 306.0
RC = 290.0
PIY_A = 128.0
PIY_B = 186.0
TAIL_X = 290.0
TAIL_Y = 216.0

t4a = s.triode("V4A", "7025", 324, PIY_A, unit=2)
t4b = s.triode("V4B", "7025", 324, PIY_B, unit=1)
s.wire(GL, PIY_A, t4a["g"][0], PIY_A)
s.wire(GL - 8, PIY_A, GL, PIY_A)
s.glabel("MIX", GL - 8, PIY_A, 180)
s.junction(GL, PIY_A)

s.plate_load("RL4A", "82k 5%", t4a["p"], "BP425")
s.plate_load("RL4B", "100k 5%", t4b["p"], "BP425")

# Shared cathodes -> 820 (RTAIL) -> tail junction JPI
s.wire(324, PIY_A + 7.62, 324, PIY_A + 11)
s.wire(324, PIY_A + 11, 342, PIY_A + 11)
s.wire(324, PIY_B + 7.62, 324, PIY_B + 11)
s.wire(324, PIY_B + 11, 342, PIY_B + 11)
s.wire(342, PIY_A + 11, 342, PIY_B + 11)
s.junction(342, PIY_B + 11)
s.wire(342, PIY_B + 11, 342, 204)
s.sym("R", "RTAIL", "820", 342, 207.81, lx=2.4)
s.wire(342, 211.62, 342, TAIL_Y)
s.wire(342, TAIL_Y, TAIL_X, TAIL_Y)
s.junction(TAIL_X, TAIL_Y)

# Tail foot: JPI -> 6.8k (RT2) -> NFB node -> 4.7k (RPF) -> ground
s.sym("R", "RT2", "6.8k", TAIL_X, TAIL_Y + 3.81, lx=2.4)
NFB_Y = TAIL_Y + 7.62
s.junction(TAIL_X, NFB_Y)
s.wire(TAIL_X, NFB_Y, TAIL_X, NFB_Y + 4)
s.sym("R", "RPF", "4.7k", TAIL_X, NFB_Y + 7.81, lx=2.4)
s.gnd(TAIL_X, NFB_Y + 11.62)

# NFB 100k from speaker output
s.wire(TAIL_X, NFB_Y, TAIL_X - 10, NFB_Y)
fl, fr = s.series_h("R", "RNFB", "100k", TAIL_X - 18, NFB_Y)
s.wire(TAIL_X - 10, NFB_Y, fr, NFB_Y)
s.wire(fl, NFB_Y, TAIL_X - 28, NFB_Y)
s.glabel("SPKR", TAIL_X - 28, NFB_Y, 180)
s.junction(TAIL_X - 8, NFB_Y)
s.wire(TAIL_X - 8, NFB_Y, TAIL_X - 8, NFB_Y - 5)
s.glabel("NFB", TAIL_X - 8, NFB_Y - 5, 90)

# Presence: 25k-L rheostat (wiper strapped to the capacitor lug on p. 2) + 0.1u 200V from NFB to ground
PRES_X = TAIL_X + 20
s.wire(TAIL_X, NFB_Y, PRES_X, NFB_Y)
s.sym("POT", "VR7", "25k-L · Presence", PRES_X, NFB_Y + 3.81, lx=6.5, ly=-1.0)
s.wire(PRES_X + 5.08, NFB_Y + 3.81, PRES_X + 5.08, NFB_Y + 7.62)
s.wire(PRES_X + 5.08, NFB_Y + 7.62, PRES_X, NFB_Y + 7.62)
s.junction(PRES_X, NFB_Y + 7.62)
s.wire(PRES_X, NFB_Y + 7.62, PRES_X, NFB_Y + 10)
s.sym("C", "CPR", ".1u 200V", PRES_X, NFB_Y + 13.81, lx=2.6)
s.gnd(PRES_X, NFB_Y + 17.62)

# Grid leaks returning to JPI
s.wire(GL, PIY_A, GL, PIY_A + 5)
s.sym("R", "RG4A", "1M", GL, PIY_A + 8.81, lx=-9.8)
s.wire(GL, PIY_A + 12.62, GL, PIY_A + 16)
s.wire(GL, PIY_A + 16, RC, PIY_A + 16)
s.wire(RC, PIY_A + 16, RC, TAIL_Y)

s.wire(GL, PIY_B, GL, PIY_B + 5)
s.sym("R", "RG4B", "1M", GL, PIY_B + 8.81, lx=2.4)
s.wire(GL, PIY_B + 12.62, GL, PIY_B + 16)
s.wire(GL, PIY_B + 16, RC, PIY_B + 16)
s.wire(RC, PIY_B + 16, RC, TAIL_Y)
s.wire(GL, PIY_B, t4b["g"][0], PIY_B)

# V4B grid bypassed to NFB node through 0.1u 200V
s.junction(GL, PIY_B)
s.wire(GL, PIY_B, GL, PIY_B - 6.19)
s.sym("C", "CG4B", ".1u 200V", GL, PIY_B - 10, lx=2.4)
s.wire(GL, PIY_B - 13.81, GL, PIY_B - 17)
s.glabel("NFB", GL, PIY_B - 17, 90)

# ============================ OUTPUT PAIR (5881) =============================
OX = 400.0
P4A_Y = PIY_A - 7.62 - 3.48
P4B_Y = PIY_B - 7.62 - 3.48
s.junction(324, P4A_Y)
s.junction(324, P4B_Y)

# 47 pF inter-plate cap between V4A plate and V4B plate
s.wire(358, P4A_Y, 358, 140.0)
s.junction(358, P4A_Y)
s.sym("C", "CPI", "47p", 358, 143.81, lx=2.4)
s.wire(358, 147.62, 358, P4B_Y)
s.junction(358, P4B_Y)

# V5 (upper 5881)
c2l, c2r = s.series_h("C", "C2", ".05u", 371, P4A_Y)
s.wire(324, P4A_Y, c2l, P4A_Y)
t5 = s.pentode("V5", "5881", OX, PIY_A, lx=6.2, ly=-8.5)
s.wire(c2r, P4A_Y, t5["g1"][0] - 10, P4A_Y)
s.wire(t5["g1"][0] - 10, P4A_Y, t5["g1"][0] - 10, PIY_A)
s.junction(t5["g1"][0] - 10, PIY_A)
s.wire(t5["g1"][0] - 10, PIY_A, t5["g1"][0], PIY_A)
s.wire(t5["g1"][0] - 10, PIY_A, t5["g1"][0] - 10, PIY_A + 5.19)
s.sym("R", "RGL5", "220k 5%", t5["g1"][0] - 10, PIY_A + 9, lx=-12.8)
s.wire(t5["g1"][0] - 10, PIY_A + 12.81, t5["g1"][0] - 10, PIY_A + 17)
s.glabel("-56V", t5["g1"][0] - 10, PIY_A + 17, 270)
s.wire(t5["g2"][0], t5["g2"][1], t5["g2"][0] + 4, t5["g2"][1])
rs5l, rs5r = s.series_h("R", "RS5", "470 1W", t5["g2"][0] + 7.81, t5["g2"][1])
s.wire(rs5r, t5["g2"][1], t5["g2"][0] + 14, t5["g2"][1])
s.glabel("BPB", t5["g2"][0] + 14, t5["g2"][1], 0)
s.gnd(OX, t5["k"][1])

# V6 (lower 5881)
c3l, c3r = s.series_h("C", "C3", ".05u", 371, P4B_Y)
s.wire(324, P4B_Y, c3l, P4B_Y)
t6 = s.pentode("V6", "5881", OX, PIY_B, lx=6.2, ly=-8.5)
s.wire(c3r, P4B_Y, t6["g1"][0] - 10, P4B_Y)
s.wire(t6["g1"][0] - 10, P4B_Y, t6["g1"][0] - 10, PIY_B)
s.junction(t6["g1"][0] - 10, PIY_B)
s.wire(t6["g1"][0] - 10, PIY_B, t6["g1"][0], PIY_B)
s.wire(t6["g1"][0] - 10, PIY_B, t6["g1"][0] - 10, PIY_B + 5.19)
s.sym("R", "RGL6", "220k 5%", t6["g1"][0] - 10, PIY_B + 9, lx=-12.8)
s.wire(t6["g1"][0] - 10, PIY_B + 12.81, t6["g1"][0] - 10, PIY_B + 17)
s.glabel("-56V", t6["g1"][0] - 10, PIY_B + 17, 270)
s.wire(t6["g2"][0], t6["g2"][1], t6["g2"][0] + 4, t6["g2"][1])
rs6l, rs6r = s.series_h("R", "RS6", "470 1W", t6["g2"][0] + 7.81, t6["g2"][1])
s.wire(rs6r, t6["g2"][1], t6["g2"][0] + 14, t6["g2"][1])
s.glabel("BPB", t6["g2"][0] + 14, t6["g2"][1], 0)
s.gnd(OX, t6["k"][1])

# Output transformer T3 (125A5A) + main switched speaker jack + ext. speaker jack
OT_Y = 157.0
s.sym("OT_PP", "T3", "125A5A", 454, OT_Y, lx=-6.35, ly=-14.0)
s.wire(t5["p"][0], t5["p"][1], t5["p"][0], 112)
s.wire(t5["p"][0], 112, 445.11, 112)
s.wire(445.11, 112, 445.11, OT_Y - 5.08)
s.wire(t6["p"][0], t6["p"][1], t6["p"][0], OT_Y + 5.08)
s.wire(t6["p"][0], OT_Y + 5.08, 445.11, OT_Y + 5.08)
s.wire(445.11, OT_Y, 436, OT_Y)
s.glabel("BP450", 436, OT_Y, 180)
s.wire(462.89, OT_Y - 2.54, 472, OT_Y - 2.54)
s.junction(472, OT_Y - 2.54)
s.glabel("SPKR", 472, OT_Y - 7.0, 90)
s.wire(472, OT_Y - 7.0, 472, OT_Y - 2.54)
s.wire(462.89, OT_Y + 2.54, 472, OT_Y + 2.54)
s.gnd(472, OT_Y + 2.54, 0)

# Main speaker jack: norm contact shorts OT secondary to ground with nothing plugged in.
# Extension speaker jack in parallel, no contact (B-FA both pages).
jspk = s.jack_sw("JSPK", "speaker", 486, OT_Y, lx=3.8, ly=-2.5)
jext = s.jack("JEXT", "ext. speaker", 486, OT_Y + 14.0, lx=3.8, ly=-2.5)
s.wire(472, OT_Y - 2.54, jspk["tip"][0], OT_Y - 2.54)
s.junction(476, OT_Y - 2.54)
s.wire(476, OT_Y - 2.54, 476, OT_Y + 14.0 - 2.54)
s.wire(476, OT_Y + 14.0 - 2.54, jext["tip"][0], OT_Y + 14.0 - 2.54)
s.wire(jspk["sleeve"][0], OT_Y + 2.54, 478, OT_Y + 2.54)
s.gnd(478, OT_Y + 2.54, 270)
s.wire(jspk["norm"][0], OT_Y, 478, OT_Y)
s.wire(478, OT_Y, 478, OT_Y + 2.54)
s.junction(478, OT_Y + 2.54)
s.wire(jext["sleeve"][0], OT_Y + 14.0 + 2.54, 478, OT_Y + 14.0 + 2.54)
s.gnd(478, OT_Y + 14.0 + 2.54, 270)

# ============================ POWER SUPPLY (GZ34 + FULL MAINS) ===============
PY = 276.0
PX = 50.0  # space left of T1 for mains switch, fuse and ground switch
pt = s.pt("T1", "125P5A", 22 + PX, PY, lx=-6.35, ly=-13.0, tap=True)
s.wire(pt["tap"][0], pt["tap"][1], pt["tap"][0] + 3, pt["tap"][1])
s.glabel("HT_TAP", pt["tap"][0] + 3, pt["tap"][1], 0)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], pt["ht_ct"][0] + 5, pt["ht_ct"][1])
s.gnd(pt["ht_ct"][0] + 5, pt["ht_ct"][1])
s.wire(pt["ht_a"][0], pt["ht_a"][1], pt["ht_a"][0] + 3, pt["ht_a"][1])
s.glabel("HT_A", pt["ht_a"][0] + 3, pt["ht_a"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], pt["ht_b"][0] + 3, pt["ht_b"][1])
s.glabel("HT_B", pt["ht_b"][0] + 3, pt["ht_b"][1], 0)

# Mains side (both B-FA pages): AC switch in one lead, 3 A fuse in the other.
# Two-position SPDT ground switch takes .05u 600V from chassis to either lead
# on the cord side of switch and fuse; drawn resting on the switched lead's
# contact, as B-FA p. 1 draws it.
MY = PY
s.glabel("MAINS A", 26, MY - 5.08, 180)
swl, swr = s.switch("SW1", "AC switch", 44, MY - 5.08, lx=-5.2, ly=-5.5)
s.wire(26, MY - 5.08, swl, MY - 5.08)
s.wire(swr, MY - 5.08, pt["pri1"][0], MY - 5.08)
s.glabel("MAINS B", 26, MY + 5.08, 180)
fl1, fr1 = s.fuse("F1", "3 A", 44, MY + 5.08, lx=-2.8, ly=4.5)
s.wire(26, MY + 5.08, fl1, MY + 5.08)
s.wire(fr1, MY + 5.08, pt["pri2"][0], MY + 5.08)
YG = MY + 26.0
s.gnd(34, YG)
cgl, cgr = s.series_h("C", "CGND", ".05u 600V", 42, YG)
s.wire(34, YG, cgl, YG)
s.sym("SWITCH", "SW3", "ground switch", 55, YG, lx=-3.2, ly=-6.0)
s.wire(cgr, YG, 49.92, YG)
s.junction(34, MY - 5.08)
s.wire(34, MY - 5.08, 34, YG - 11)
s.wire(34, YG - 11, 60.08, YG - 11)
s.wire(60.08, YG - 11, 60.08, YG)               # upper contact (made)
s.junction(30, MY + 5.08)
s.wire(30, MY + 5.08, 30, YG + 8)
s.wire(30, YG + 8, 60.08, YG + 8)
s.wire(60.08, YG + 8, 60.08, YG + 4)            # lower contact (open throw)

# GZ34 full-wave rectifier (V7A/V7B)
for x, ref, ht in [(108, "V7A", "HT_A"), (124, "V7B", "HT_B")]:
    s.glabel(ht, x, PY - 18, 90)
    s.wire(x, PY - 18, x, PY - 15.12)
    s.diode_tube(ref, "GZ34", x, PY - 7.5, lx=(-11.6 if ref == "V7A" else 6.0))
    s.wire(x, PY + 0.12, x, PY + 6)
s.wire(108, PY + 6, 168, PY + 6)
s.junction(124, PY + 6)

# Two parallel 20u 600V reservoir capacitors (C10A, C10B) AHEAD of standby switch
for cx, cref in [(140, "C10A"), (156, "C10B")]:
    s.junction(cx, PY + 6)
    s.sym("C", cref, "20u 600V", cx, PY + 9.81, lx=2.2)
    s.gnd(cx, PY + 13.62)

# Standby switch (SW2) between reservoir caps and pre-choke / OT CT (BP450)
sbl, sbr = s.switch("SW2", "standby", 173.08, PY + 6, lx=-4.0, ly=-5.5)
s.wire(sbr, PY + 6, 186, PY + 6)
s.junction(186, PY + 6)
s.wire(186, PY + 6, 186, PY - 2)
s.glabel("BP450", 186, PY - 2, 90)

# Choke L1 (125C1A) -> node B (BPB, +450 V)
s.wire(186, PY + 6, 196.38, PY + 6)
s.sym("CHOKE", "L1", "125C1A", 204, PY + 6, lx=-4.5, ly=-6.5)
s.wire(211.62, PY + 6, 224, PY + 6)
s.junction(224, PY + 6)
s.wire(224, PY + 6, 224, PY - 2)
s.glabel("BPB", 224, PY - 2, 90)
s.sym("C", "C11", "20u 600V", 224, PY + 9.81, lx=2.2)
s.gnd(224, PY + 13.62)

# RD1 4.7k 1W -> BP425 (PI)
rd1l, rd1r = s.series_h("R", "RD1", "4.7k 1W", 242, PY + 6)
s.wire(224, PY + 6, rd1l, PY + 6)
s.wire(rd1r, PY + 6, 260, PY + 6)
s.junction(260, PY + 6)
s.wire(260, PY + 6, 260, PY - 2)
s.glabel("BP425", 260, PY - 2, 90)
s.sym("C", "C12", "20u 600V", 260, PY + 9.81, lx=2.2)
s.gnd(260, PY + 13.62)

# RD2 27k 1W -> BPA (node A, +375 V)
rd2l, rd2r = s.series_h("R", "RD2", "27k 1W", 278, PY + 6)
s.wire(260, PY + 6, rd2l, PY + 6)
s.wire(rd2r, PY + 6, 296, PY + 6)
s.junction(296, PY + 6)
s.wire(296, PY + 6, 296, PY - 2)
s.glabel("BPA", 296, PY - 2, 90)
s.sym("C", "C13", "20u 600V", 296, PY + 9.81, lx=2.2)
s.gnd(296, PY + 13.62)

# RD3 56k 1W off node B -> BP250 (+250 V)
s.junction(232, PY + 6)
s.wire(232, PY + 6, 232, PY + 26)
rd3l, rd3r = s.series_h("R", "RD3", "56k 1W", 272, PY + 26)
s.wire(232, PY + 26, rd3l, PY + 26)
s.wire(rd3r, PY + 26, 296, PY + 26)
s.junction(296, PY + 26)
s.sym("C", "C14", "20u 600V", 296, PY + 29.81, lx=2.2)
s.gnd(296, PY + 33.62)
s.wire(296, PY + 26, 306, PY + 26)
s.glabel("BP250", 306, PY + 26, 0)

# ============================ BIAS SUPPLY (-56 V) ============================
# Cathode bar left toward HT_TAP, anode right toward -56 V (electrical orientation;
# B-FA marks + on the tap side and - on the bias side; diode type not printed).
BSY = 282.0
s.glabel("HT_TAP", 342, BSY, 180)
s.wire(342, BSY, 350.92, BSY)
s.sym("DIODE_SS", "DB1", "diode", 356, BSY, rot=180, lx=-2.0, ly=-5.4, label_rot=0)
s.wire(361.08, BSY, 374, BSY)
s.junction(374, BSY)
s.sym("C", "CB1", "8u 150V", 374, BSY + 3.81, lx=2.2)
s.gnd(374, BSY + 7.62)
rb1l, rb1r = s.series_h("R", "RB1", "10k", 392, BSY)
s.wire(374, BSY, rb1l, BSY)
s.wire(rb1r, BSY, 410, BSY)
s.junction(410, BSY)
s.sym("C", "CB2", "8u 150V", 410, BSY + 3.81, lx=2.2)
s.gnd(410, BSY + 7.62)
rb2l, rb2r = s.series_h("R", "RB2", "56k", 428, BSY)
s.wire(410, BSY, rb2l, BSY)
s.wire(rb2r, BSY, 442, BSY)
s.gnd(442, BSY)
s.wire(410, BSY, 410, BSY - 9)
s.glabel("-56V", 410, BSY - 9, 90)
s.text("Bias supply (−56 V): rectifier off HV tap, 8 µF · 150 V × 2 (+ to ground), 10 kΩ, 56 kΩ bleeder.",
       342, 302, 1.15)

# ============================ PILOT LAMP (6.3 V HEATERS) =====================
lp = s.lamp("PL1", "pilot", 472, BSY, lx=4.0, ly=-1.0)
s.wire(*lp["hi"], lp["hi"][0], BSY - 8)
s.glabel("HTR_A", lp["hi"][0], BSY - 8, 90)
s.wire(*lp["lo"], lp["lo"][0], BSY + 8)
s.glabel("HTR_B", lp["lo"][0], BSY + 8, 270)

s.note(
    "Normal ch. tone network: 100 kOhm slope; 250 pF into the hot lug of a 350 kOhm "
    "Treble pot with a 70 kOhm tap (no taper printed); 0.1 uF from slope foot to that tap, "
    "which the wiper of the 250 kOhm-A Bass rheostat joins; 0.02 uF from slope foot to the "
    "Bass foot and 6.8 kOhm to ground; Treble cold lug bled to ground through 0.005 uF."
)
s.note(
    "Both B-FA pages literally flag V2A and V2B with boxed A (+375 V) rather than +250 V; "
    "drawn literally here, and the blue figures follow from that. Fender's own printed voltages "
    "(160 V and 1.3 V at V2, 375 V and 250 V at the supply) fit only with V2 on the +250 V point, "
    "where the later 6G6-A and 6G6-B also put it; see the circuit page."
)
s.note(
    "All six 20 uF filter caps visually "
    "read '20-600 P.' on p. 1 (interpreted as 20 uF / 600 V); the pre-choke voltage beside TR2 "
    "on p. 1 and V3A's cathode digit on both pages are partly filled (read as +450 V and +1.8 V)."
)

s.write(OUT, [
    "Model 6G6 (B-FA) — GZ34 rectifier, 4x7025, 2x5881, TR1-125P5A, TR2-125C1A, TR3-125A5A.",
    "Omitted: the 5 V rectifier filament winding, the 6.3 V heater winding (centre tap grounded) and the external speaker. Jacks are drawn with nothing plugged in. The open lead below the ground switch is its second position. No board layout has been drawn yet.",
])
print(f"wrote {OUT}")
