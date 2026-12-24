#!/usr/bin/env python3
"""Generate amps/6g6/schematic.kicad_sch from the stage-template library.

Values per the published Fender "Bassman" Model 6G6 drawing (B-FA), both pages
(schematic p. 1 and layout p. 2) — see amps/6g6/meta.yaml.

Two full channels (Bass, Normal) mix through 470 kOhm resistors directly at
the long-tailed-pair phase inverter's grid (V4A, no separate 500 pF mixing
capacitor), ahead of a fixed-bias 5881 pair (V5/V6) fed by a GZ34 full-wave
tube rectifier (V7).

Both B-FA pages literally flag V2A and V2B (Bass second tube) with boxed "A"
(the +375 V lane, BPA) alongside Normal V3A/V3B rather than the +250 V lane
(BP250); this drawing reproduces B-FA literally and voltages.yaml marks the
affected nodes disputed.

Heaters, the GZ34 filament winding, the PT primary, the ground switch, the
3 A fuse, and the standby switch are omitted here (see netlist.cir, bom.yaml,
and notes.md).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "6g6" / "schematic.kicad_sch"
s = Sch()

# ============================ BASS CHANNEL (V1A/V1B + V2A/V2B) ===============
BY = 48.0
t1a = s.triode("V1A", "7025", 56, BY, unit=1)
gx = t1a["g"][0]
s.glabel("BASS2", 18, BY - 4, 180)
s.wire(18, BY - 4, 26, BY - 4)
hl, hr = s.series_h("R", "R1s", "68k", 32, BY - 4)
s.wire(26, BY - 4, hl, BY - 4)
s.wire(hr, BY - 4, gx - 3.81, BY - 4)
s.wire(gx - 3.81, BY - 4, gx - 3.81, BY)

s.glabel("BASS1", 18, BY + 6, 180)
s.wire(18, BY + 6, 26, BY + 6)
ll, lr = s.series_h("R", "R2s", "68k", 32, BY + 6)
s.wire(26, BY + 6, ll, BY + 6)
s.wire(lr, BY + 6, gx - 3.81, BY + 6)
s.wire(gx - 3.81, BY + 6, gx - 3.81, BY)
s.junction(gx - 3.81, BY)
s.wire(gx - 3.81, BY, gx, BY)

# 1 M input grid leak at jack 1's tip (jack side of R2s), as both B-FA pages draw it
s.junction(22, BY + 6)
s.sym("R", "RG1A", "1M", 22, BY + 6 + 3.81, lx=2.2, ly=0.0)
s.gnd(22, BY + 6 + 7.62)

# V1A cathode: 2.7k || 25uF 25V
s.wire(56, BY + 7.62, 56, BY + 11)
s.wire(56, BY + 11, 63, BY + 11)
s.shunt_rc("RK1A", "2.7k", "CK1A", "25u", 63, BY + 11)

# V1A plate -> 220k -> BP250 (+250 V lane)
s.plate_load("RL1A", "220k", t1a["p"], "BP250")
P1A_Y = BY - 7.62 - 3.48

# V1B direct-coupled cathode follower (plate straight on BP250, 100k cathode load)
t1b = s.triode("V1B", "7025", 98, BY, unit=2)
gx1b = t1b["g"][0]
s.junction(56, P1A_Y)
s.wire(56, P1A_Y, gx1b - 4.5, P1A_Y)
s.wire(gx1b - 4.5, P1A_Y, gx1b - 4.5, BY)
s.wire(gx1b - 4.5, BY, gx1b, BY)
s.wire(98, BY - 7.62, 98, BY - 14)
s.glabel("BP250", 98, BY - 14, 90)
s.wire(98, BY + 7.62, 98, BY + 11)
s.wire(98, BY + 11, 98, BY + 20)
s.sym("R", "RK1B", "100k", 98, BY + 23.81, lx=2.4)
s.gnd(98, BY + 27.62)
NA_Y = BY + 11
s.junction(98, NA_Y)

# --- Bass tone network (B-FA):
# NA -> 100p (CTN1) -> NT (Volume top)
# NT -> 56k (RTN1) -> NB (Bass pot wiper/top)
# NA -> 1M (RTN2) -> NX
# NX -> 0.25u (CTN2) -> NB
# NX -> 0.25u (CTN3) -> NC (Bass pot foot)
# VR1 25k-L rheostat: wiper on NB, lug 1 on NC, lug 3 bare
# NC -> 820 (RBF) -> ground
s.wire(98, NA_Y, 118, NA_Y)
s.junction(118, NA_Y)
s.wire(118, NA_Y, 118, NA_Y - 16)
cl1, cr1 = s.series_h("C", "CTN1", "100p", 129, NA_Y - 16)
s.wire(118, NA_Y - 16, cl1, NA_Y - 16)
s.wire(cr1, NA_Y - 16, 144, NA_Y - 16)
NT = (144, NA_Y - 16)
s.junction(*NT)

NX_Y = NA_Y + 18
s.sym("R", "RTN2", "1M", 118, NA_Y + 9, lx=-9.8)
s.wire(118, NA_Y, 118, NA_Y + 9 - 3.81)
s.wire(118, NA_Y + 9 + 3.81, 118, NX_Y)
s.junction(118, NX_Y)

s.sym("R", "RTN1", "56k", 144, NA_Y + 1, lx=2.4)
s.wire(144, NA_Y - 16, 144, NA_Y + 1 - 3.81)
s.wire(144, NA_Y + 1 + 3.81, 144, NX_Y)
NB = (144, NX_Y)
s.junction(*NB)

bl1, br1 = s.series_h("C", "CTN2", ".25u", 131, NX_Y)
s.wire(118, NX_Y, bl1, NX_Y)
s.wire(br1, NX_Y, 144, NX_Y)

NC_Y = NX_Y + 14
s.wire(118, NX_Y, 118, NC_Y)
bl2, br2 = s.series_h("C", "CTN3", ".25u", 131, NC_Y)
s.wire(118, NC_Y, bl2, NC_Y)
s.wire(br2, NC_Y, 158, NC_Y)
NC = (158, NC_Y)
s.junction(*NC)

# Bass rheostat 25k-L: wiper (left, rot=180) on NB, lug 1 (bottom) on NC, lug 3 (top) bare
s.sym("POT", "VR1", "25k-L", 158, NX_Y, rot=180, lx=2.6, ly=-1.5)
s.wire(158 - 5.08, NX_Y, 144, NX_Y)
s.wire(158, NX_Y + 3.81, 158, NC_Y)
s.wire(158, NC_Y, 158, NC_Y + 7.19)
s.sym("R", "RBF", "820", 158, NC_Y + 11, lx=2.4)
s.gnd(158, NC_Y + 14.81)

# Bass Volume 250k-A: top fed from NT, wiper straight to V2A grid
VOL_Y = NT[1] + 3.81
s.wire(144, NT[1], 178, NT[1])
s.sym("POT", "VR2", "250k-A", 178, VOL_Y, lx=2.4, ly=-4.2)
s.gnd(178, VOL_Y + 7.62)
s.wire(178, VOL_Y + 3.81, 178, VOL_Y + 7.62)

# --- V2A/V2B (7025) — Bass second tube, 1M plate-to-plate feedback, flagged A
t2a = s.triode("V2A", "7025", 206, BY, unit=1)
s.wire(178 + 5.08, VOL_Y, 193, VOL_Y)
s.wire(193, VOL_Y, 193, BY)
s.wire(193, BY, t2a["g"][0], BY)
s.wire(206, BY + 7.62, 206, BY + 11)
s.wire(206, BY + 11, 213, BY + 11)
s.shunt_rc("RK2A", "1.5k", "CK2A", "25u", 213, BY + 11)
s.plate_load("RL2A", "100k", t2a["p"], "BPA")
P2A_Y = BY - 7.62 - 3.48
s.junction(206, P2A_Y)

# Coupling cap 0.05u + 1M grid leak into V2B
t2b = s.triode("V2B", "7025", 252, BY, unit=2)
c2l, c2r = s.series_h("C", "C2A", ".05u", 224, P2A_Y)
s.wire(206, P2A_Y, c2l, P2A_Y)
s.wire(c2r, P2A_Y, 238, P2A_Y)
s.wire(238, P2A_Y, 238, BY)
s.junction(238, BY)
s.wire(238, BY, t2b["g"][0], BY)
s.sym("R", "RG2B", "1M", 238, BY + 10, lx=-9.8)
s.wire(238, BY, 238, BY + 6.19)
s.gnd(238, BY + 13.81)

# V2B cathode: 1.5k unbypassed; plate: 100k -> BPA
s.wire(252, BY + 7.62, 252, BY + 11)
s.wire(252, BY + 11, 259, BY + 11)
s.shunt_r("RK2B", "1.5k", 259, BY + 11)
s.plate_load("RL2B", "100k", t2b["p"], "BPA")
P2B_Y = BY - 7.62 - 3.48
s.junction(252, P2B_Y)

# 1M local plate-to-plate feedback resistor between V2A plate and V2B plate
FB_Y = P2A_Y - 23.0
s.wire(206, P2A_Y, 200, P2A_Y)
s.wire(200, P2A_Y, 200, FB_Y)
fbl, fbr = s.series_h("R", "RFB2", "1M", 229, FB_Y)
s.wire(200, FB_Y, fbl, FB_Y)
s.wire(fbr, FB_Y, 260, FB_Y)
s.wire(260, FB_Y, 260, P2B_Y)
s.wire(260, P2B_Y, 252, P2B_Y)

# Bass Treble control (after V2B plate): 0.1u -> 100k-L top, 0.02u cold lug -> gnd, wiper -> 470k -> MIX
tb1l, tb1r = s.series_h("C", "CTB1", ".1u", 272, P2B_Y)
s.wire(252, P2B_Y, tb1l, P2B_Y)
s.wire(tb1r, P2B_Y, 286, P2B_Y)
VR6_CY = P2B_Y + 3.81
s.sym("POT", "VR6", "100k-L", 286, VR6_CY, lx=2.6, ly=-4.2)
s.wire(286, VR6_CY + 3.81, 286, VR6_CY + 7.5)
s.sym("C", "CTB2", ".02u", 286, VR6_CY + 11.31, lx=2.4)
s.gnd(286, VR6_CY + 15.12)
rm2l, rm2r = s.series_h("R", "RM2", "470k", 304, VR6_CY)
s.wire(286 + 5.08, VR6_CY, rm2l, VR6_CY)
s.wire(rm2r, VR6_CY, 314, VR6_CY)
s.glabel("MIX", 314, VR6_CY, 0)

s.text("Bass ch. (V1A/V1B, V2A/V2B): 1 MΩ plate-to-plate feedback across V2; "
       "both B-FA pages flag V2 with boxed A (+375 V).",
       18, 16, 1.35)

# ============================ NORMAL CHANNEL (V3A/V3B) =======================
NY0 = 148.0
t3a = s.triode("V3A", "7025", 56, NY0, unit=2)
gx3 = t3a["g"][0]
s.glabel("NORM2", 18, NY0 - 4, 180)
s.wire(18, NY0 - 4, 26, NY0 - 4)
hl, hr = s.series_h("R", "R3s", "68k", 32, NY0 - 4)
s.wire(26, NY0 - 4, hl, NY0 - 4)
s.wire(hr, NY0 - 4, gx3 - 3.81, NY0 - 4)
s.wire(gx3 - 3.81, NY0 - 4, gx3 - 3.81, NY0)

s.glabel("NORM1", 18, NY0 + 6, 180)
s.wire(18, NY0 + 6, 26, NY0 + 6)
ll, lr = s.series_h("R", "R4s", "68k", 32, NY0 + 6)
s.wire(26, NY0 + 6, ll, NY0 + 6)
s.wire(lr, NY0 + 6, gx3 - 3.81, NY0 + 6)
s.wire(gx3 - 3.81, NY0 + 6, gx3 - 3.81, NY0)
s.junction(gx3 - 3.81, NY0)
s.wire(gx3 - 3.81, NY0, gx3, NY0)

# 1 M input grid leak at jack 1's tip (jack side of R4s)
s.junction(22, NY0 + 6)
s.sym("R", "RG3A", "1M", 22, NY0 + 6 + 3.81, lx=2.2, ly=0.0)
s.gnd(22, NY0 + 6 + 7.62)

# V3A cathode: 1.5k || 25uF 25V; plate: 100k -> BPA
s.wire(56, NY0 + 7.62, 56, NY0 + 11)
s.wire(56, NY0 + 11, 63, NY0 + 11)
s.shunt_rc("RK3A", "1.5k", "CK3A", "25u", 63, NY0 + 11)
s.plate_load("RL3A", "100k", t3a["p"], "BPA")
P3A_Y = NY0 - 7.62 - 3.48
s.junction(56, P3A_Y)

# --- Normal tone network (B-FA): tapped-treble ladder (0.02u mid cap)
TB_Y = P3A_Y - 10
A_Y = P3A_Y + 9.62
C_Y = A_Y + 9.62
s.wire(56, P3A_Y, 102, P3A_Y)
s.junction(102, P3A_Y)
s.wire(102, P3A_Y, 102, TB_Y)
cl3, cr3 = s.series_h("C", "CTN4", "250p", 114, TB_Y)
s.wire(102, TB_Y, cl3, TB_Y)

VR3_CY = TB_Y + 3.81
s.sym("POT_TAP", "VR3", "350k-70k tap", 158, VR3_CY, lx=2.4, ly=-4.2)
s.wire(cr3, TB_Y, 158, TB_Y)
TAP_Y = VR3_CY + 1.524

# Slope: 100k down to node A
s.wire(102, P3A_Y, 102, P3A_Y + 2)
s.sym("R", "RTN5", "100k", 102, P3A_Y + 5.81, lx=-10.2)
s.wire(102, A_Y, 112, A_Y)
s.junction(112, A_Y)
s.wire(112, A_Y, 122.19, A_Y)
cl7, cr7 = s.series_h("C", "CTN7", ".1u", 126, A_Y)
s.wire(cr7, A_Y, 140, A_Y)
s.junction(136, A_Y)
s.wire(136, A_Y, 136, TAP_Y)
s.wire(136, TAP_Y, 152.92, TAP_Y)

# Mid cap: 0.02u node A -> node C
s.wire(112, A_Y, 112, A_Y + 1.0)
s.sym("C", "CTN5", ".02u", 112, A_Y + 4.81, lx=-9.2, ly=0.0)
s.wire(112, A_Y + 8.62, 112, C_Y)

# Bass rheostat: 250k-A
VR4_CY = A_Y + 4.81
s.wire(140, A_Y, 140, VR4_CY - 3.81)
s.sym("POT", "VR4", "250k-A", 140, VR4_CY, lx=2.4, ly=-1.5)
s.wire(140, VR4_CY + 3.81, 140, C_Y)
s.wire(145.08, VR4_CY, 146.5, VR4_CY)
s.wire(146.5, VR4_CY, 146.5, C_Y)
s.wire(146.5, C_Y, 140, C_Y)
s.junction(140, C_Y)
s.wire(112, C_Y, 140, C_Y)
s.junction(126, C_Y)
s.sym("R", "RTN4", "6.8k", 126, C_Y + 3.81, lx=2.4, ly=0.0)
s.gnd(126, C_Y + 7.62)

# Treble cold lug -> 0.005u -> ground
s.wire(158, VR3_CY + 3.81, 158, P3A_Y + 2.0)
s.sym("C", "CTN6", ".005u", 158, P3A_Y + 5.81, lx=2.4, ly=0.0)
s.gnd(158, A_Y)

# Treble wiper -> Volume 1M-A -> V3B grid
W_Y = VR3_CY
s.wire(163.08, W_Y, 180, W_Y)
VR5_CY = W_Y + 3.81
s.sym("POT", "VR5", "1M-A", 180, VR5_CY, lx=2.4, ly=-1.5)
s.wire(180, VR5_CY + 3.81, 180, VR5_CY + 7.62)
s.gnd(180, VR5_CY + 7.62)

t3b = s.triode("V3B", "7025", 206, NY0, unit=1)
s.wire(185.08, VR5_CY, 193, VR5_CY)
s.wire(193, VR5_CY, 193, NY0)
s.wire(193, NY0, t3b["g"][0], NY0)

# V3B cathode: 2.7k || 0.1u (film); plate: 220k -> BPA
s.wire(206, NY0 + 7.62, 206, NY0 + 11)
s.wire(206, NY0 + 11, 213, NY0 + 11)
s.shunt_rc("RK3B", "2.7k", "CK3B", ".1u", 213, NY0 + 11)
s.plate_load("RL3B", "220k", t3b["p"], "BPA")
P3B_Y = NY0 - 7.62 - 3.48
s.junction(206, P3B_Y)

# V3B plate -> 0.05u (C3B) -> 470k (RM1) -> MIX
c3bl, c3br = s.series_h("C", "C3B", ".05u", 222, P3B_Y)
s.wire(206, P3B_Y, c3bl, P3B_Y)
rm1l, rm1r = s.series_h("R", "RM1", "470k", 240, P3B_Y)
s.wire(c3br, P3B_Y, rm1l, P3B_Y)
s.wire(rm1r, P3B_Y, 252, P3B_Y)
s.glabel("MIX", 252, P3B_Y, 0)

s.text("Normal ch. (V3A/V3B): tapped-treble ladder (0.02 µF mid cap), "
       "0.1 µF film cathode bypass on V3B.",
       18, 122, 1.35)

# ============================ PHASE INVERTER (V4A/V4B) =======================
GL = 304.0
RC = 288.0
PIY_A = 128.0
PIY_B = 186.0
TAIL_X = 288.0
TAIL_Y = 216.0

t4a = s.triode("V4A", "7025", 322, PIY_A, unit=2)
t4b = s.triode("V4B", "7025", 322, PIY_B, unit=1)
s.wire(GL, PIY_A, t4a["g"][0], PIY_A)
s.wire(GL - 8, PIY_A, GL, PIY_A)
s.glabel("MIX", GL - 8, PIY_A, 180)
s.junction(GL, PIY_A)

s.plate_load("RL4A", "82k 5%", t4a["p"], "BP425")
s.plate_load("RL4B", "100k 5%", t4b["p"], "BP425")

# Shared cathodes -> 820 (RTAIL) -> tail junction JPI
s.wire(322, PIY_A + 7.62, 322, PIY_A + 11)
s.wire(322, PIY_A + 11, 340, PIY_A + 11)
s.wire(322, PIY_B + 7.62, 322, PIY_B + 11)
s.wire(322, PIY_B + 11, 340, PIY_B + 11)
s.wire(340, PIY_A + 11, 340, PIY_B + 11)
s.junction(340, PIY_B + 11)
s.wire(340, PIY_B + 11, 340, 204)
s.sym("R", "RTAIL", "820", 340, 207.81, lx=2.4)
s.wire(340, 211.62, 340, TAIL_Y)
s.wire(340, TAIL_Y, TAIL_X, TAIL_Y)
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

# Presence: 25k-L rheostat + 0.1u 200V from NFB node to ground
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
OX = 398.0
P4A_Y = PIY_A - 7.62 - 3.48
P4B_Y = PIY_B - 7.62 - 3.48
s.junction(322, P4A_Y)
s.junction(322, P4B_Y)

# 47 pF inter-plate cap between V4A plate and V4B plate
s.wire(356, P4A_Y, 356, 140.0)
s.junction(356, P4A_Y)
s.sym("C", "CPI", "47p", 356, 143.81, lx=2.4)
s.wire(356, 147.62, 356, P4B_Y)
s.junction(356, P4B_Y)

# V5 (upper 5881)
c2l, c2r = s.series_h("C", "C2", ".05u", 369, P4A_Y)
s.wire(322, P4A_Y, c2l, P4A_Y)
t5 = s.pentode("V5", "5881", OX, PIY_A, lx=6.2, ly=-8.5)
s.wire(c2r, P4A_Y, t5["g1"][0] - 10, P4A_Y)
s.wire(t5["g1"][0] - 10, P4A_Y, t5["g1"][0] - 10, PIY_A)
s.junction(t5["g1"][0] - 10, PIY_A)
s.wire(t5["g1"][0] - 10, PIY_A, t5["g1"][0], PIY_A)
s.wire(t5["g1"][0] - 10, PIY_A, t5["g1"][0] - 10, PIY_A + 5.19)
s.sym("R", "RGL5", "220k 5%", t5["g1"][0] - 10, PIY_A + 9, lx=-12.8)
s.wire(t5["g1"][0] - 10, PIY_A + 12.81, t5["g1"][0] - 10, PIY_A + 17)
s.glabel("NBIAS", t5["g1"][0] - 10, PIY_A + 17, 270)
s.wire(t5["g2"][0], t5["g2"][1], t5["g2"][0] + 4, t5["g2"][1])
rs5l, rs5r = s.series_h("R", "RS5", "470 1W", t5["g2"][0] + 7.81, t5["g2"][1])
s.wire(rs5r, t5["g2"][1], t5["g2"][0] + 14, t5["g2"][1])
s.glabel("BPB", t5["g2"][0] + 14, t5["g2"][1], 0)
s.gnd(OX, t5["k"][1])

# V6 (lower 5881)
c3l, c3r = s.series_h("C", "C3", ".05u", 369, P4B_Y)
s.wire(322, P4B_Y, c3l, P4B_Y)
t6 = s.pentode("V6", "5881", OX, PIY_B, lx=6.2, ly=-8.5)
s.wire(c3r, P4B_Y, t6["g1"][0] - 10, P4B_Y)
s.wire(t6["g1"][0] - 10, P4B_Y, t6["g1"][0] - 10, PIY_B)
s.junction(t6["g1"][0] - 10, PIY_B)
s.wire(t6["g1"][0] - 10, PIY_B, t6["g1"][0], PIY_B)
s.wire(t6["g1"][0] - 10, PIY_B, t6["g1"][0] - 10, PIY_B + 5.19)
s.sym("R", "RGL6", "220k 5%", t6["g1"][0] - 10, PIY_B + 9, lx=-12.8)
s.wire(t6["g1"][0] - 10, PIY_B + 12.81, t6["g1"][0] - 10, PIY_B + 17)
s.glabel("NBIAS", t6["g1"][0] - 10, PIY_B + 17, 270)
s.wire(t6["g2"][0], t6["g2"][1], t6["g2"][0] + 4, t6["g2"][1])
rs6l, rs6r = s.series_h("R", "RS6", "470 1W", t6["g2"][0] + 7.81, t6["g2"][1])
s.wire(rs6r, t6["g2"][1], t6["g2"][0] + 14, t6["g2"][1])
s.glabel("BPB", t6["g2"][0] + 14, t6["g2"][1], 0)
s.gnd(OX, t6["k"][1])

# Output transformer T3 (125A5A)
s.sym("OT_PP", "T3", "125A5A", 452, 157, lx=-6.35, ly=-14.0)
s.wire(t5["p"][0], t5["p"][1], t5["p"][0], 112)
s.wire(t5["p"][0], 112, 443.11, 112)
s.wire(443.11, 112, 443.11, 151.92)
s.wire(t6["p"][0], t6["p"][1], t6["p"][0], 162.08)
s.wire(t6["p"][0], 162.08, 443.11, 162.08)
s.wire(443.11, 157, 434, 157)
s.glabel("BP450", 434, 157, 180)
s.wire(460.89, 154.46, 470, 154.46)
s.glabel("SPKR", 470, 154.46, 0)
s.wire(460.89, 159.54, 470, 159.54)
s.glabel("GND", 470, 159.54, 0)

# ============================ POWER SUPPLY (GZ34) ============================
PY = 266.0
pt = s.pt("T1", "125P5A", 24, PY, lx=-6.35, ly=-13.0, tap=True)
s.wire(pt["tap"][0], pt["tap"][1], pt["tap"][0] + 3, pt["tap"][1])
s.glabel("HT_TAP", pt["tap"][0] + 3, pt["tap"][1], 0)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], pt["ht_ct"][0] + 5, pt["ht_ct"][1])
s.gnd(pt["ht_ct"][0] + 5, pt["ht_ct"][1])
s.wire(pt["ht_a"][0], pt["ht_a"][1], pt["ht_a"][0] + 3, pt["ht_a"][1])
s.glabel("HT_A", pt["ht_a"][0] + 3, pt["ht_a"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], pt["ht_b"][0] + 3, pt["ht_b"][1])
s.glabel("HT_B", pt["ht_b"][0] + 3, pt["ht_b"][1], 0)

# GZ34 full-wave rectifier (V7A/V7B)
for x, ref, ht in [(62, "V7A", "HT_A"), (78, "V7B", "HT_B")]:
    s.glabel(ht, x, PY - 18, 90)
    s.wire(x, PY - 18, x, PY - 15.12)
    s.diode_tube(ref, "GZ34", x, PY - 7.5, lx=(-11.6 if ref == "V7A" else 6.0))
    s.wire(x, PY + 0.12, x, PY + 6)
s.wire(62, PY + 6, 118, PY + 6)
s.junction(78, PY + 6)

# Parallel reservoir caps 20u 600V x2 (C10, C10b)
for cx, cref in [(92, "C10"), (106, "C10b")]:
    s.junction(cx, PY + 6)
    s.sym("C", cref, "20u 600V", cx, PY + 9.81, lx=2.2)
    s.gnd(cx, PY + 13.62)

s.junction(118, PY + 6)
s.wire(118, PY + 6, 118, PY - 2)
s.glabel("BP450", 118, PY - 2, 90)

# Choke L1 (125C1A) -> node B (BPB, +450 V)
s.wire(118, PY + 6, 128.38, PY + 6)
s.sym("CHOKE", "L1", "125C1A", 136, PY + 6, lx=-4.5, ly=-6.5)
s.wire(143.62, PY + 6, 156, PY + 6)
s.junction(156, PY + 6)
s.wire(156, PY + 6, 156, PY - 2)
s.glabel("BPB", 156, PY - 2, 90)
s.sym("C", "C11", "20u 600V", 156, PY + 9.81, lx=2.2)
s.gnd(156, PY + 13.62)

# RD1 4.7k 1W -> BP425 (PI)
rd1l, rd1r = s.series_h("R", "RD1", "4.7k 1W", 174, PY + 6)
s.wire(156, PY + 6, rd1l, PY + 6)
s.wire(rd1r, PY + 6, 192, PY + 6)
s.junction(192, PY + 6)
s.wire(192, PY + 6, 192, PY - 2)
s.glabel("BP425", 192, PY - 2, 90)
s.sym("C", "C12", "20u 600V", 192, PY + 9.81, lx=2.2)
s.gnd(192, PY + 13.62)

# RD2 27k 1W -> BPA (node A, +375 V)
rd2l, rd2r = s.series_h("R", "RD2", "27k 1W", 210, PY + 6)
s.wire(192, PY + 6, rd2l, PY + 6)
s.wire(rd2r, PY + 6, 228, PY + 6)
s.junction(228, PY + 6)
s.wire(228, PY + 6, 228, PY - 2)
s.glabel("BPA", 228, PY - 2, 90)
s.sym("C", "C13", "20u 600V", 228, PY + 9.81, lx=2.2)
s.gnd(228, PY + 13.62)

# RD3 56k 1W off node B -> BP250 (+250 V)
s.junction(164, PY + 6)
s.wire(164, PY + 6, 164, PY + 26)
rd3l, rd3r = s.series_h("R", "RD3", "56k 1W", 204, PY + 26)
s.wire(164, PY + 26, rd3l, PY + 26)
s.wire(rd3r, PY + 26, 228, PY + 26)
s.junction(228, PY + 26)
s.sym("C", "C14", "20u 600V", 228, PY + 29.81, lx=2.2)
s.gnd(228, PY + 33.62)
s.wire(228, PY + 26, 238, PY + 26)
s.glabel("BP250", 238, PY + 26, 0)

# ============================ BIAS SUPPLY (-56 V) ============================
# Cathode bar left toward HT_TAP, anode right toward -56 V (electrical orientation;
# B-FA marks + on the tap side and - on the bias side).
BSY = 272.0
s.glabel("HT_TAP", 282, BSY, 180)
s.wire(282, BSY, 290.92, BSY)
s.sym("DIODE_SS", "DB1", "Si", 296, BSY, rot=180, lx=-2.0, ly=-5.4, label_rot=0)
s.wire(301.08, BSY, 314, BSY)
s.junction(314, BSY)
s.sym("C", "CB1", "8u 150V", 314, BSY + 3.81, lx=2.2)
s.gnd(314, BSY + 7.62)
rb1l, rb1r = s.series_h("R", "RB1", "10k", 332, BSY)
s.wire(314, BSY, rb1l, BSY)
s.wire(rb1r, BSY, 350, BSY)
s.junction(350, BSY)
s.sym("C", "CB2", "8u 150V", 350, BSY + 3.81, lx=2.2)
s.gnd(350, BSY + 7.62)
rb2l, rb2r = s.series_h("R", "RB2", "56k", 368, BSY)
s.wire(350, BSY, rb2l, BSY)
s.wire(rb2r, BSY, 382, BSY)
s.gnd(382, BSY)
s.wire(350, BSY, 350, BSY - 9)
s.glabel("NBIAS", 350, BSY - 9, 90)
s.text("Bias supply (−56 V): single diode off HV tap, 8 µF · 150 V × 2 (+ to ground), 10 kΩ, 56 kΩ bleeder.",
       282, 292, 1.25)

s.write(OUT, [
    "Model 6G6 (B-FA) — GZ34 rectifier, 4×7025, 2×5881, TR1-125P5A, TR2-125C1A, TR3-125A5A.",
    "Both B-FA pages flag V2A/V2B with boxed A (+375 V) rather than +250 V; drawn literally here. Mains/heaters/standby omitted.",
])
print(f"wrote {OUT}")
