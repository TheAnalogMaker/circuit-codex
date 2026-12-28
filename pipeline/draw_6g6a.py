#!/usr/bin/env python3
"""Generate amps/6g6a/schematic.kicad_sch from the stage-template library.

Values per the published Fender "Bassman" Model 6G6-A drawing (A-FB, P/B),
both layout and schematic pages — see amps/6g6a/meta.yaml. Redrawn from
circuit facts; never reproduced or traced from a factory drawing.

Two full channels (Bass, Normal), each with its own Bass/Treble/Volume tone
network. Both channels are AC-coupled ahead of their 470 kOhm mixing resistors
(0.05 uF after V2B; 0.1 uF after V3B into the 100 kOhm-L Treble pot with
0.02 uF to ground), and the mixing node feeds V4A's grid directly with no
500 pF capacitor. Long-tailed-pair phase inverter (V4) ahead of a fixed-bias
5881 pair (V5/V6) off a solid-state full-wave rectifier (two legs of three
series silicon diodes — no rectifier tube). The mains side (AC switch, 3 A fuse,
ground switch), the standby switch and every jack contact are drawn; the 6.3 V
heater winding and the pilot light are not.

Valve numbering: V1 = Bass channel input + cathode follower, V2 = Normal
channel (both stages), V3 = Bass channel later two stages (0.05 uF + 1 MOhm
interstage), V4 = phase inverter, V5/V6 = output pair. Pin assignments follow
the A-FB layout page.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "6g6a" / "schematic.kicad_sch"
s = Sch()



def input_pair(ch, y, j1, j2, r1, r2, rleak, gx):
    """Two switched jacks, a 68k from each tip to the grid, 1M at jack 1's tip.
    Jack 2's contact rests on jack 1's tip, jack 1's on ground (both pages)."""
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


MIXG_X = 222.0  # vertical bus carrying the Bass Volume's wiper to V3A's grid

# ============================ BASS CHANNEL (V1A/V1B) =========================
BY = 44.0
t1a = s.triode("V1A", "7025", 58, BY, unit=2)
gx = t1a["g"][0]
input_pair("Bass", BY, "JB1", "JB2", "R2s", "R1s", "RG1A", gx)
# V1A cathode: 2700 || 25uF 25V
s.wire(58, BY + 7.62, 58, BY + 10)
s.wire(58, BY + 10, 64, BY + 10)
s.shunt_rc("RK1A", "2.7k", "CK1A", "25u 25V", 64, BY + 10)
# V1A plate -> 220k -> +250V rail
s.plate_load("RL1A", "220k", t1a["p"], "BP250")
P1A_Y = BY - 7.62 - 3.48

# V1A plate -> V1B grid, direct-coupled (no cap, no grid leak on A-FB)
t1b = s.triode("V1B", "7025", 98, BY, unit=1)
gx1b = t1b["g"][0]
s.junction(58, P1A_Y)
s.wire(58, P1A_Y, gx1b - 5.0, P1A_Y)
s.wire(gx1b - 5.0, P1A_Y, gx1b - 5.0, BY)
s.wire(gx1b - 5.0, BY, gx1b, BY)
# V1B plate straight on the +250 V lane
s.wire(98, BY - 7.62, 98, BY - 14)
s.glabel("BP250", 98, BY - 14, 90)
# V1B cathode: 100k load to ground; cathode node feeds the Bass tone network
s.wire(98, BY + 7.62, 98, BY + 10)
s.wire(98, BY + 10, 98, BY + 18)
s.sym("R", "RK1B", "100k", 98, BY + 21.81)
s.gnd(98, BY + 25.62)
NA_Y = BY + 10
s.junction(98, NA_Y)

# --- Bass tone network (A-FB both pages): NA -> 100p -> 27k -> NT (Vol top);
# NA -> 1M -> NX; NX -> .25u -> NB and NX -> .25u -> NC; NT -> 27k -> NB;
# Bass 25k-L rheostat from NB (wiper) to NC (far lug; third lug bare);
# NC -> 820 -> ground.
s.wire(98, NA_Y, 114, NA_Y)
s.junction(114, NA_Y)
# treble branch: NA -> 100p -> 27k -> NT
s.wire(114, NA_Y, 114, NA_Y - 16)
cl2, cr2 = s.series_h("C", "CTN1", "100p", 119, NA_Y - 16)
s.wire(114, NA_Y - 16, cl2, NA_Y - 16)
tl, tr = s.series_h("R", "RTN1", "27k", 130, NA_Y - 16)
s.wire(cr2, NA_Y - 16, tl, NA_Y - 16)
s.wire(tr, NA_Y - 16, 138, NA_Y - 16)
NT = (138, NA_Y - 16)
s.junction(*NT)
# NA -> 1M -> NX
NX_Y = NA_Y + 22
s.sym("R", "RTN2", "1M", 114, NA_Y + 11, lx=-9.4)
s.wire(114, NA_Y, 114, NA_Y + 11 - 3.81)
s.wire(114, NA_Y + 11 + 3.81, 114, NX_Y)
s.junction(114, NX_Y)
# NT -> 27k -> NB
s.sym("R", "RTN3", "27k", 138, NA_Y + 3.0, lx=2.4)
s.wire(138, NA_Y - 16, 138, NA_Y + 3.0 - 3.81)
s.wire(138, NA_Y + 3.0 + 3.81, 138, NX_Y)
NB = (138, NX_Y)
s.junction(*NB)
# NX -> .25u -> NB
bl, br = s.series_h("C", "CTN2", ".25u", 126, NX_Y)
s.wire(114, NX_Y, bl, NX_Y)
s.wire(br, NX_Y, 138, NX_Y)
# NX -> .25u -> NC
NC_Y = NX_Y + 11
s.wire(114, NX_Y, 114, NC_Y)
bl2, br2 = s.series_h("C", "CTN3", ".25u", 126, NC_Y)
s.wire(114, NC_Y, bl2, NC_Y)
s.wire(br2, NC_Y, 148, NC_Y)
NC = (148, NC_Y)
s.junction(*NC)
# Bass rheostat (25k-L): wiper (left) on NB, pin 3 (bottom, counter-clockwise) on NC, pin 1 free
s.sym("POT", "VR1", "25k-L", 148, NX_Y, mirror="y", lx=2.4, ly=-1.5)
s.wire(148 - 5.08, NX_Y, 138, NX_Y)
s.wire(148, NX_Y + 3.81, 148, NC_Y)
# foot: NC -> 820 -> ground
s.wire(148, NC_Y, 148, NC_Y + 8.38)
s.sym("R", "RBF", "820", 148, NC_Y + 12.19)
s.gnd(148, NC_Y + 16)
# Volume pot, top fed from NT, wiper -> MIXG
VOL_Y = NT[1] + 3.81
s.wire(138, NT[1], 168, NT[1])
s.sym("POT", "VR2", "250k-L", 168, VOL_Y)
s.gnd(168, VOL_Y + 7.62)
s.wire(168, VOL_Y + 3.81, 168, VOL_Y + 7.62)
s.wire(173.08, VOL_Y, MIXG_X, VOL_Y)
s.wire(MIXG_X, VOL_Y, MIXG_X, 152)
s.text("Bass ch. tone network (A-FB): driven by V1B cathode.", 168, 82, 1.15)
s.text("Not modelled in the DC netlist (control island).", 168, 85.5, 1.15)

# ============================ NORMAL CHANNEL (V2A/V2B) ========================
NY0 = 136.0
t2a = s.triode("V2A", "7025", 58, NY0, unit=2)
gx2 = t2a["g"][0]
input_pair("Norm.", NY0, "JN1", "JN2", "R4s", "R3s", "RG2A", gx2)
s.wire(58, NY0 + 7.62, 58, NY0 + 10)
s.wire(58, NY0 + 10, 64, NY0 + 10)
s.shunt_rc("RK2A", "1.5k", "CK2A", "25u 25V", 64, NY0 + 10)
s.plate_load("RL2A", "100k", t2a["p"], "BP390")
P2A_Y = NY0 - 7.62 - 3.48
s.junction(58, P2A_Y)

# --- Normal tone network (A-FB both pages): 100k slope, 250p to Treble top,
# 350k-70k tap Treble pot, .1u from slope foot to tap, .05u from slope foot
# to Bass foot, 250k-A Bass rheostat from tap to Bass foot, 6.8k foot to gnd,
# .005u bleed from Treble cold lug to gnd.
TB_Y = P2A_Y - 8
A_Y = P2A_Y + 9.62
C_Y = A_Y + 7.62
s.wire(58, P2A_Y, 102, P2A_Y)
s.junction(102, P2A_Y)
s.wire(102, P2A_Y, 102, TB_Y)
cl3, cr3 = s.series_h("C", "CTN4", "250p", 110, TB_Y)
s.wire(102, TB_Y, cl3, TB_Y)
VR3_CY = TB_Y + 3.81
s.sym("POT_TAP", "VR3", "350k-70k tap", 152, VR3_CY, lx=2.4, ly=-1.5)
s.wire(cr3, TB_Y, 152, TB_Y)
TAP_Y = VR3_CY + 1.524
# slope: IN -> RTN5 -> node A
s.wire(102, P2A_Y, 102, P2A_Y + 2)
s.sym("R", "RTN5", "100k", 102, P2A_Y + 5.81, lx=-9.4)
s.wire(102, A_Y, 110, A_Y)
s.junction(110, A_Y)
s.wire(110, A_Y, 120.19, A_Y)
cl7, cr7 = s.series_h("C", "CTN7", ".1u", 124, A_Y)
s.wire(cr7, A_Y, 131, A_Y)
s.wire(131, A_Y, 131, TAP_Y)
s.wire(131, TAP_Y, 146.92, TAP_Y)
# .05u: node A -> node C
s.sym("C", "CTN5", ".05u", 110, A_Y + 3.81, lx=-8.6, ly=0.0)
# Bass pot, lug for lug as the layout wires it: wiper on the tap node, end lug
# (pin 3) on the 6.8k foot, pin 1 bare (waived in sch_open_pins.yaml)
VR4_CY = A_Y + 3.81
s.sym("POT", "VR4", "250k-A", 134, VR4_CY, lx=2.4, ly=-1.5)
s.wire(139.08, VR4_CY, 141.0, VR4_CY)
s.wire(141.0, VR4_CY, 141.0, TAP_Y)
s.junction(141.0, TAP_Y)
s.wire(110, C_Y, 134, C_Y)
s.junction(122, C_Y)
s.sym("R", "RTN4", "6.8k", 122, C_Y + 3.81, lx=2.4, ly=1.0)
s.gnd(122, C_Y + 7.62)
# Treble cold lug -> .005u -> ground
s.wire(152, VR3_CY + 3.81, 152, P2A_Y + 2)
s.sym("C", "CTN6", ".005u", 152, P2A_Y + 5.81, lx=2.4, ly=0.0)
s.gnd(152, A_Y)
s.note("Normal ch. tone network: 100 kΩ slope; 250 pF into the hot lug of a 350 kΩ "
       "Treble pot with a 70 kΩ tap; 0.1 µF from slope foot to that tap, which "
       "the wiper of the 250 kΩ-A Bass control joins; 0.05 µF from slope foot to Bass foot and "
       "6.8 kΩ to ground; Treble cold lug bled to ground through 0.005 µF. Wiper "
       "into 1 MΩ-A Volume ahead of V2B.")
# Treble wiper -> Volume -> V2B grid (short lead before grid pin)
t2b = s.triode("V2B", "7025", 192, NY0, unit=1)
gx2b = t2b["g"][0]
W_Y = VR3_CY
s.wire(157.08, W_Y, 172, W_Y)
VR5_CY = W_Y + 3.81
s.sym("POT", "VR5", "1M-A", 172, VR5_CY, lx=2.4, ly=-1.5)
s.wire(172, VR5_CY + 3.81, 172, VR5_CY + 7.5)
s.gnd(172, VR5_CY + 7.5)
s.wire(177.08, VR5_CY, gx2b - 5.0, VR5_CY)
s.wire(gx2b - 5.0, VR5_CY, gx2b - 5.0, NY0)
s.wire(gx2b - 5.0, NY0, gx2b, NY0)
# V2B cathode + plate off +390V rail
s.wire(192, NY0 + 7.62, 192, NY0 + 10)
s.wire(192, NY0 + 10, 198, NY0 + 10)
s.shunt_rc("RK2B", "2.7k", "CK2B", "25u 25V", 198, NY0 + 10)
s.plate_load("RL2B", "220k", t2b["p"], "BP390")
P2B_Y = NY0 - 7.62 - 3.48
s.junction(192, P2B_Y)
# V2B plate -> CC2B (.05u) -> RM1 (470k) -> MIX
cln, crn = s.series_h("C", "CC2B", ".05u", 200, P2B_Y)
s.wire(192, P2B_Y, cln, P2B_Y)
ml, mr = s.series_h("R", "RM1", "470k", 211, P2B_Y)
s.wire(crn, P2B_Y, ml, P2B_Y)
s.wire(mr, P2B_Y, mr + 3.5, P2B_Y)
s.glabel("MIX", mr + 3.5, P2B_Y, 0)

# ====================== BASS CHANNEL, LATER STAGES (V3A/V3B) =================
DY = 152.0
t3a = s.triode("V3A", "7025", 242, DY, unit=2)
s.wire(MIXG_X, DY, t3a["g"][0], DY)
s.wire(242, DY + 7.62, 242, DY + 10)
s.wire(242, DY + 10, 248, DY + 10)
s.shunt_rc("RK3A", "1.5k", "CK3A", "25u 25V", 248, DY + 10)
s.plate_load("RL3A", "100k", t3a["p"], "BP250")
P3A_Y = DY - 7.62 - 3.48
# V3A plate -> CC3A (.05u) -> RG3B (1M to gnd) -> V3B grid
cl3a, cr3a = s.series_h("C", "CC3A", ".05u", 256, P3A_Y)
s.wire(242, P3A_Y, cl3a, P3A_Y)
t3b = s.triode("V3B", "7025", 282, DY, unit=1)
gx3b = t3b["g"][0]
G3B_X = 266.0
s.wire(cr3a, P3A_Y, G3B_X, P3A_Y)
s.wire(G3B_X, P3A_Y, G3B_X, DY)
s.junction(G3B_X, DY)
s.sym("R", "RG3B", "1M", G3B_X, DY + 5.0, lx=-8.8, ly=0.0)
s.wire(G3B_X, DY, G3B_X, DY + 1.19)
s.gnd(G3B_X, DY + 8.81)
s.wire(G3B_X, DY, gx3b, DY)
# V3B cathode (1500 unbypassed) + plate (100k off BP250, NO parallel cap)
s.wire(282, DY + 7.62, 282, DY + 10)
s.wire(282, DY + 10, 288, DY + 10)
s.shunt_r("RK3B", "1.5k", 288, DY + 10)
s.plate_load("RL3B", "100k", t3b["p"], "BP250")
P3B_Y = DY - 7.62 - 3.48
# V3B plate -> CDR1 (.1u) -> VR6 (100k-L Treble, foot via .02u to gnd) -> RM2 (470k) -> MIX
cl5, cr5 = s.series_h("C", "CDR1", ".1u", 294, P3B_Y)
s.wire(282, P3B_Y, cl5, P3B_Y)
VR6_X = 310.0
s.sym("POT", "VR6", "100k-L · Bass Treble", VR6_X, P3B_Y + 3.81, lx=2.4, ly=-2.5)
s.wire(cr5, P3B_Y, VR6_X, P3B_Y)
s.wire(VR6_X, P3B_Y + 7.62, VR6_X, P3B_Y + 10.19)
s.sym("C", "CTF", ".02u", VR6_X, P3B_Y + 14.0, lx=2.4, ly=0.0)
s.gnd(VR6_X, P3B_Y + 17.81)
# wiper -> RM2 470k -> MIX (= V4A grid, NO 500p cap)
VR6_WY = P3B_Y + 3.81
ml2, mr2 = s.series_h("R", "RM2", "470k", 326, VR6_WY)
s.wire(VR6_X + 5.08, VR6_WY, ml2, VR6_WY)

# ============================ PHASE INVERTER (V4A/V4B) ========================
GL = 348.0
RC = 334.0
PIY_A = 200.0
PIY_B = 256.0
s.wire(mr2, VR6_WY, GL, VR6_WY)
s.junction(GL, VR6_WY)
s.wire(GL, VR6_WY, GL, VR6_WY - 5.0)
s.glabel("MIX", GL, VR6_WY - 5.0, 90)
s.wire(GL, VR6_WY, GL, PIY_A)
t4a = s.triode("V4A", "7025", 358, PIY_A, unit=2)
s.wire(GL, PIY_A, t4a["g"][0], PIY_A)
s.junction(GL, PIY_A)
t4b = s.triode("V4B", "7025", 358, PIY_B, unit=1)
s.plate_load("RL4A", "82k 5%", t4a["p"], "BP450")
s.plate_load("RL4B", "100k 5%", t4b["p"], "BP450")
# shared tail: cathodes -> 820 -> JPI -> 6.8k -> NFB -> 4.7k -> gnd
s.wire(358, PIY_A + 7.62, 358, PIY_A + 10)
s.wire(358, PIY_A + 10, 374, PIY_A + 10)
s.wire(358, PIY_B + 7.62, 358, PIY_B + 10)
s.wire(358, PIY_B + 10, 374, PIY_B + 10)
s.wire(374, PIY_A + 10, 374, PIY_B + 10)
s.junction(374, PIY_B + 10)
TAIL_X = 266.0
TAIL_Y = 240.0
s.wire(374, PIY_B + 10, 374, 270)
s.sym("R", "RTAIL", "820", 374, 273.81)
s.wire(374, 277.62, 374, 282)
s.wire(374, 282, 326, 282)
s.wire(326, 282, 326, TAIL_Y)
s.junction(326, TAIL_Y)
# tail foot
s.sym("R", "RT2", "6.8k", TAIL_X, TAIL_Y + 3.81)
NFB_Y = TAIL_Y + 7.62
s.junction(TAIL_X, NFB_Y)
s.sym("R", "RPF", "4.7k", TAIL_X, NFB_Y + 8.81)
s.gnd(TAIL_X, NFB_Y + 12.62)
s.wire(TAIL_X, NFB_Y, TAIL_X, NFB_Y + 5)
s.wire(TAIL_X, NFB_Y, TAIL_X - 14, NFB_Y)
fl, fr = s.series_h("R", "RNFB", "56k", TAIL_X - 20, NFB_Y)
s.wire(TAIL_X - 14, NFB_Y, fr, NFB_Y)
s.wire(fl, NFB_Y, TAIL_X - 30, NFB_Y)
s.junction(TAIL_X - 7, NFB_Y)
s.wire(TAIL_X - 7, NFB_Y, TAIL_X - 7, NFB_Y - 4)
s.glabel("NFB", TAIL_X - 7, NFB_Y - 4, 90)
s.glabel("SPKR", TAIL_X - 30, NFB_Y, 180)
# grid leaks returned to tail junction
s.wire(GL, PIY_A, GL, PIY_A + 4)
s.sym("R", "RG4A", "1M", GL, PIY_A + 7.81, lx=-9.4)
s.wire(GL, PIY_A + 11.62, GL, PIY_A + 14)
s.wire(GL, PIY_A + 14, RC, PIY_A + 14)
s.wire(RC, PIY_A + 14, RC, TAIL_Y)
s.wire(GL, PIY_B, GL, PIY_B + 8)
s.sym("R", "RG4B", "1M", GL, PIY_B + 11.81, lx=2.6)
s.wire(GL, PIY_B + 15.62, GL, PIY_B + 20)
s.wire(GL, PIY_B + 20, RC, PIY_B + 20)
s.wire(RC, PIY_B + 20, RC, TAIL_Y)
s.wire(GL, PIY_B, t4b["g"][0], PIY_B)
# V4B grid bypass .1u 200V to NFB
s.wire(GL, PIY_B, GL, 248.81)
s.junction(GL, PIY_B)
s.sym("C", "CG4B", ".1u 200V", GL, 245, lx=2.4, ly=0.0)
s.wire(GL, 241.19, GL, 238.5)
s.glabel("NFB", GL, 238.5, 90)
s.wire(RC, TAIL_Y, TAIL_X, TAIL_Y)
s.junction(RC, TAIL_Y)
s.junction(TAIL_X, TAIL_Y)
# Presence pot (25k-L rheostat) + .1u 200V
PRX = 310.0
s.wire(PRX, NFB_Y, TAIL_X, NFB_Y)
s.sym("POT", "VR7", "25k-L · Presence", PRX, NFB_Y + 3.81, lx=-16, ly=6.5)
s.wire(PRX + 5.08, NFB_Y + 3.81, PRX + 5.08, NFB_Y + 7.62)
s.wire(PRX + 5.08, NFB_Y + 7.62, PRX, NFB_Y + 7.62)
s.junction(PRX, NFB_Y + 7.62)
s.wire(PRX, NFB_Y + 7.62, PRX, NFB_Y + 10)
s.sym("C", "CPR", ".1u 200V", PRX, NFB_Y + 13.81, lx=2.4, ly=0.0)
s.gnd(PRX, NFB_Y + 17.62)
s.text("Presence: 25 kΩ-L rheostat + 0.1 µF · 200 V from feedback node to ground.", 242, 274, 1.15)
s.note("No 500 pF capacitor precedes V4A: both channels are AC-coupled ahead of their 470 kΩ mixing resistors, which meet directly at V4A's grid.")

# ============================ OUTPUT PAIR (5881) ==============================
OX = 432.0
cl7, cr7 = s.series_h("C", "C2", ".05u", OX - 30, PIY_A - 7.62 - 3.48)
s.wire(358, PIY_A - 7.62 - 3.48, cl7, PIY_A - 7.62 - 3.48)
# 100 pF across PI plates
s.wire(390, PIY_A - 7.62 - 3.48, 390, 203.1)
s.junction(390, PIY_A - 7.62 - 3.48)
s.sym("C", "CPI", "100p", 390, 206.91, lx=2.4, ly=0.0)
s.wire(390, 210.72, 390, PIY_B - 7.62 - 3.48)
s.junction(390, PIY_B - 7.62 - 3.48)
t5 = s.pentode("V5", "5881", OX, PIY_A, lx=6.2, ly=-8.5)
s.wire(cr7, PIY_A - 7.62 - 3.48, t5["g1"][0] - 11, PIY_A - 7.62 - 3.48)
s.wire(t5["g1"][0] - 11, PIY_A - 7.62 - 3.48, t5["g1"][0] - 11, PIY_A)
s.sym("R", "RGL5", "220k 5%", t5["g1"][0] - 11, PIY_A + 9, lx=-11.5)
s.wire(t5["g1"][0] - 11, PIY_A, t5["g1"][0], PIY_A)
s.wire(t5["g1"][0] - 11, PIY_A, t5["g1"][0] - 11, PIY_A + 5.19)
s.wire(t5["g1"][0] - 11, PIY_A + 12.81, t5["g1"][0] - 11, PIY_A + 16)
s.glabel("-58V", t5["g1"][0] - 11, PIY_A + 16, 270)
s.wire(t5["g2"][0], t5["g2"][1], t5["g2"][0] + 3, t5["g2"][1])
sc1, sc2 = s.series_h("R", "RS5", "470 1W", t5["g2"][0] + 6.81, t5["g2"][1])
s.wire(sc2, t5["g2"][1], t5["g2"][0] + 12, t5["g2"][1])
s.glabel("BP470B", t5["g2"][0] + 12, t5["g2"][1], 0)
s.gnd(OX, t5["k"][1])

cl8, cr8 = s.series_h("C", "C3", ".05u", OX - 30, PIY_B - 7.62 - 3.48)
s.wire(358, PIY_B - 7.62 - 3.48, cl8, PIY_B - 7.62 - 3.48)
t6 = s.pentode("V6", "5881", OX, PIY_B, lx=6.2, ly=-8.5)
s.wire(cr8, PIY_B - 7.62 - 3.48, t6["g1"][0] - 11, PIY_B - 7.62 - 3.48)
s.wire(t6["g1"][0] - 11, PIY_B - 7.62 - 3.48, t6["g1"][0] - 11, PIY_B)
s.sym("R", "RGL6", "220k 5%", t6["g1"][0] - 11, PIY_B + 9, lx=-11.5)
s.wire(t6["g1"][0] - 11, PIY_B, t6["g1"][0], PIY_B)
s.wire(t6["g1"][0] - 11, PIY_B, t6["g1"][0] - 11, PIY_B + 5.19)
s.wire(t6["g1"][0] - 11, PIY_B + 12.81, t6["g1"][0] - 11, PIY_B + 16)
s.glabel("-58V", t6["g1"][0] - 11, PIY_B + 16, 270)
s.wire(t6["g2"][0], t6["g2"][1], t6["g2"][0] + 3, t6["g2"][1])
sc3, sc4 = s.series_h("R", "RS6", "470 1W", t6["g2"][0] + 6.81, t6["g2"][1])
s.wire(sc4, t6["g2"][1], t6["g2"][0] + 12, t6["g2"][1])
s.glabel("BP470B", t6["g2"][0] + 12, t6["g2"][1], 0)
s.gnd(OX, t6["k"][1])

# ---- output transformer + speaker jacks -------------------------------------
s.sym("OT_PP", "T3", "125A13A", 482, 228, lx=-6.35, ly=-14.0)
s.wire(t5["p"][0], t5["p"][1], t5["p"][0], 186)
s.wire(t5["p"][0], 186, 473.11, 186)
s.wire(473.11, 186, 473.11, 222.92)
s.wire(t6["p"][0], t6["p"][1], t6["p"][0], 233.08)
s.wire(t6["p"][0], 233.08, 473.11, 233.08)
s.wire(473.11, 228, 464, 228)
s.glabel("BP470", 464, 228, 180)
s.wire(490.89, 225.46, 500, 225.46)
s.junction(500, 225.46)
s.glabel("SPKR", 500, 221, 90)
s.wire(500, 221, 500, 225.46)
s.wire(490.89, 230.54, 500, 230.54)
s.gnd(500, 230.54, 0)
# Main jack: its contact rests on the tip and grounds the winding with no plug
# in. Extension jack in parallel, no contact (schematic page).
jspk = s.jack_sw("JSPK", "speaker", 514, 228, lx=3.8, ly=-2.5)
jext = s.jack("JEXT", "ext. speaker", 514, 242, lx=3.8, ly=-2.5)
s.wire(500, 225.46, jspk["tip"][0], 225.46)
s.junction(504, 225.46)
s.wire(504, 225.46, 504, 239.46)
s.wire(504, 239.46, jext["tip"][0], 239.46)
s.wire(jspk["sleeve"][0], 230.54, 506, 230.54)
s.gnd(506, 230.54, 270)
s.wire(jspk["norm"][0], 228, 506, 228)
s.wire(506, 228, 506, 230.54)
s.junction(506, 230.54)
s.wire(jext["sleeve"][0], 244.54, 506, 244.54)
s.gnd(506, 244.54, 270)

# ============================ POWER SUPPLY (solid-state full wave) ===========
PY = 320.0
PX = 50.0   # the supply row starts clear of the mains side at its left
pt = s.pt("T1", "125P7A", 22 + PX, PY - 20, lx=-6.35, ly=-11.9, tap=True)
s.wire(pt["tap"][0], pt["tap"][1], pt["tap"][0] + 2, pt["tap"][1])
s.glabel("HT_TAP", pt["tap"][0] + 2, pt["tap"][1], 0)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], pt["ht_ct"][0] + 4, pt["ht_ct"][1])
s.gnd(pt["ht_ct"][0] + 4, pt["ht_ct"][1])
s.wire(pt["ht_a"][0], pt["ht_a"][1], pt["ht_a"][0] + 3, pt["ht_a"][1])
s.glabel("HT_A", pt["ht_a"][0] + 3, pt["ht_a"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], pt["ht_b"][0] + 3, pt["ht_b"][1])
s.glabel("HT_B", pt["ht_b"][0] + 3, pt["ht_b"][1], 0)
s.note('Power — TR1 (125P7A) centre-tapped HT winding feeding two 3-diode series silicon legs (no rectifier tube), then two 20 µF · 600 V reservoir capacitors in parallel, ahead of the standby switch. Both ends of choke TR2 (125C1A) and both 5881 plates print +470 V on A-FB. Droppers: 4.7 k/1 W to +450 V (PI), 27 k/1 W to +390 V (Normal), 56 k/1 W to +250 V (Bass). Bias: silicon diode off AC tap into 8 uF/150 V (+ to ground), 10 k series, 8 uF/150 V (+ to ground) and 56 k bleeder -> -58 V.')
# Mains side (schematic page): AC switch in one lead, 3 A fuse in the other. The
# ground switch takes the .05-600 to either lead, on the cord side of both, and
# is drawn resting on the switched lead's contact, as the source draws it.
MY = PY - 20
s.glabel("MAINS A", 30, MY - 5.08, 180)
swl, swr = s.switch("SW1", "AC switch", 46, MY - 5.08, lx=-5.2, ly=-5.5)
s.wire(30, MY - 5.08, swl, MY - 5.08)
s.wire(swr, MY - 5.08, pt["pri1"][0], MY - 5.08)
s.glabel("MAINS B", 30, MY + 5.08, 180)
fl1, fr1 = s.fuse("F1", "3 A", 46, MY + 5.08, lx=-2.8, ly=4.5)
s.wire(30, MY + 5.08, fl1, MY + 5.08)
s.wire(fr1, MY + 5.08, pt["pri2"][0], MY + 5.08)
YG = MY + 26.0
s.gnd(38, YG)
cgl, cgr = s.series_h("C", "CGND", ".05u 600V", 45, YG)
s.wire(38, YG, cgl, YG)
s.sym("SWITCH", "SW3", "ground switch", 57, YG, lx=-3.2, ly=-6.0)
s.wire(cgr, YG, 51.92, YG)
s.junction(36, MY - 5.08)
s.wire(36, MY - 5.08, 36, YG - 11)
s.wire(36, YG - 11, 62.08, YG - 11)
s.wire(62.08, YG - 11, 62.08, YG)              # upper contact
s.junction(32, MY + 5.08)
s.wire(32, MY + 5.08, 32, YG + 8)
s.wire(32, YG + 8, 62.08, YG + 8)
s.wire(62.08, YG + 8, 62.08, YG + 4)           # lower contact: an open end

for x, dU, dM, dL, lab in [(44 + PX, "DR1", "DR2", "DR3", "HT_A"),
                            (64 + PX, "DR4", "DR5", "DR6", "HT_B")]:
    s.sym("DIODE_SS", dU, "Si", x, PY + 6, rot=270, lx=2.6, ly=-1.2, label_rot=0)
    s.sym("DIODE_SS", dM, "Si", x, PY + 16, rot=270, lx=2.6, ly=-1.2, label_rot=0)
    s.sym("DIODE_SS", dL, "Si", x, PY + 26, rot=270, lx=2.6, ly=-1.2, label_rot=0)
    s.wire(x, PY, x, PY + 2.175)
    s.wire(x, PY + 9.825, x, PY + 12.175)
    s.wire(x, PY + 19.825, x, PY + 22.175)
    s.wire(x, PY + 29.825, x, PY + 32)
    s.glabel(lab, x, PY - 3, 90)
    s.wire(x, PY, x, PY - 3)
s.wire(94, PY + 32, 114, PY + 32)
s.junction(104, PY + 32)
s.wire(104, PY + 32, 104, PY + 40)
# reservoir: two cans in parallel, ahead of the standby switch
s.wire(104, PY + 40, 132, PY + 40)
for ref, cx in (("C10A", 104), ("C10B", 122)):
    s.sym("C", ref, "20u 600V", cx, PY + 43.81)
    s.gnd(cx, PY + 47.62)
    s.junction(cx, PY + 40)
sbl, sbr = s.switch("SW2", "standby", 137.08, PY + 40, lx=-4.0, ly=-5.5)
s.wire(sbr, PY + 40, 146, PY + 40)
s.junction(146, PY + 40)
s.wire(146, PY + 40, 146, PY + 34)
s.glabel("BP470", 146, PY + 34, 90)
s.sym("CHOKE", "L1", "125C1A", 164, PY + 40)
s.wire(146, PY + 40, 156.38, PY + 40)
s.wire(171.62, PY + 40, 182, PY + 40)
s.sym("C", "C11", "20u 600V", 182, PY + 43.81)
s.gnd(182, PY + 47.62)
s.junction(182, PY + 40)
s.wire(182, PY + 40, 182, PY + 34)
s.glabel("BP470B", 182, PY + 34, 90)
s.wire(182, PY + 40, 188, PY + 40)
dl2, dr2 = s.series_h("R", "RD1", "4.7k 1W", 198, PY + 40)
s.wire(188, PY + 40, dl2, PY + 40)
s.wire(dr2, PY + 40, 212, PY + 40)
s.sym("C", "C12", "20u 600V", 212, PY + 43.81)
s.gnd(212, PY + 47.62)
s.junction(212, PY + 40)
s.wire(212, PY + 40, 212, PY + 34)
s.glabel("BP450", 212, PY + 34, 90)
dl3, dr3 = s.series_h("R", "RD2", "27k 1W", 226, PY + 40)
s.wire(212, PY + 40, dl3, PY + 40)
s.wire(dr3, PY + 40, 240, PY + 40)
s.sym("C", "C15", "20u 600V", 240, PY + 43.81)
s.gnd(240, PY + 47.62)
s.junction(240, PY + 40)
s.wire(240, PY + 40, 240, PY + 34)
s.glabel("BP390", 240, PY + 34, 90)
s.junction(188, PY + 40)
s.wire(188, PY + 40, 188, PY + 56)
dl6, dr6 = s.series_h("R", "RD3", "56k 1W", 226, PY + 56)
s.wire(188, PY + 56, dl6, PY + 56)
s.wire(dr6, PY + 56, 240, PY + 56)
s.sym("C", "C14", "20u 600V", 240, PY + 59.81)
s.gnd(240, PY + 63.62)
s.junction(240, PY + 56)
s.wire(240, PY + 56, 248, PY + 56)
s.glabel("BP250", 248, PY + 56, 0)

# ============================ BIAS SUPPLY =====================================
BSY = 304.0
# A-FB both pages: HT_TAP (red-blue) -> DB1 (cathode + on AC tap, anode -
# on negative node) -> C13 (8u 150V, + to gnd) -> RB1 (10k) -> C16 (8u 150V,
# + to gnd) + RB2 (56k bleeder to gnd) -> -58V bias line (netlist NBIAS).
s.glabel("HT_TAP", 224, BSY, 180)
s.wire(224, BSY, 232.92, BSY)
s.sym("DIODE_SS", "DB1", "Si", 238, BSY, rot=180, lx=-2.4, ly=-5.4, label_rot=0)
s.wire(243.08, BSY, 256, BSY)
s.junction(256, BSY)
s.sym("C", "C13", "8u 150V", 256, BSY + 3.81, lx=2.2)
s.gnd(256, BSY + 7.62)
dl4, dr4 = s.series_h("R", "RB1", "10k", 270, BSY)
s.wire(256, BSY, dl4, BSY)
s.wire(dr4, BSY, 286, BSY)
s.junction(286, BSY)
s.sym("C", "C16", "8u 150V", 286, BSY + 3.81, lx=2.2)
s.gnd(286, BSY + 7.62)
dl5, dr5 = s.series_h("R", "RB2", "56k", 302, BSY)
s.wire(286, BSY, dl5, BSY)
s.wire(dr5, BSY, 314, BSY)
s.gnd(314, BSY)
s.wire(286, BSY, 286, BSY - 8)
s.glabel("-58V", 286, BSY - 8, 90)
s.text("Bias supply (A-FB): Si diode off AC tap -> 8 µF/150 V (+ gnd) -> 10 k -> 8 µF/150 V (+ gnd) || 56 k -> -58 V.", 224, 317, 1.1)

s.write(OUT, [
    "Two full channels (Bass, Normal), AC-coupled ahead of 470k mixing resistors into a long-tailed-pair phase inverter (no 500 pF cap) and fixed-bias 5881 pair off a solid-state rectifier (two 3-diode silicon legs; no rectifier tube).",
    "Omitted: the 6.3 V heater winding (centre tap grounded), the pilot light and the two speakers. Jacks are drawn with nothing plugged in. No board layout has been drawn for this circuit yet.",
])
print(f"wrote {OUT}")
