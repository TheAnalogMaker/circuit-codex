#!/usr/bin/env python3
"""Generate amps/6g6b/schematic.kicad_sch from the stage-template library.

Values per the published Fender "Bassman" Model 6G6-B drawing (E-FB), schematic
page — see amps/6g6b/meta.yaml. Re-read from the source PDF at 800 dpi for this
pass (the meta.yaml citation covers the original chart-reading pass; the values
below match it). Two full channels (Bass, Normal), each with its own
Bass/Treble/Volume tone network, mix through a 470k from each (V3B's plate,
V2B's plate) at one node, which a .0005 couples into a long-tailed-pair phase
inverter (V4) ahead of a fixed-bias 5881 pair (V5/V6) off a solid-state
full-wave rectifier (centre-tapped winding, two legs of three diodes) — there
is no rectifier tube.

The drawing prints no valve numbers; the numbering here is ours: V1 = Bass channel input + cathode
follower, V2 = Normal channel (both stages), V3 = the Bass channel's later two
stages with its own Treble control between them, V4 = phase inverter, V5/V6 =
output pair.

No engineering estimates are drawn. V1B is a cathode follower — plate straight
on the Bass row's +230 V lane, grid taken directly off V1A's plate, 100 kOhm
cathode load feeding the tone network — so it has no plate-load resistor, no
interstage coupler and no grid leak; V2A's 100 kOhm plate load climbs to the
+355 V lane (the sheet's "+230 V." at that plate is a plate voltage, not a
rail); and the phase-inverter tail's foot is drawn from the sheet's own
lettering (RT2 6.8k -> the presence/feedback node, RPF 4.7k to ground, RNFB
56k back from the speaker line, VR7 in series with CPR from that node to ground). Heaters, the PT primary, the
AC switch, the 3 A fuse, the ground switch, the standby switch, the speaker
jacks and the input jacks' switch contacts are omitted (see the sheet's note).

Normal-channel tone network re-read from the E-FB schematic page on
2026-09-10: it is the blackface ladder on a tapped Treble pot (100k slope,
.00025 treble, .1 to the pot's 70k tap, .05 to the Bass foot, 6800 foot,
.005 bleed on the Treble cold lug), drawn on the four-terminal cx:POT_TAP.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "6g6b" / "schematic.kicad_sch"
s = Sch()

MIXG_X = 225.0  # vertical bus carrying the Bass Volume's wiper to V3A's grid

# ============================ BASS CHANNEL (V1A/V1B) =========================
BY = 40.0
t1a = s.triode("V1A", "7025", 54, BY, unit=2)   # E-FB layout: input stage on pins 1/2/3
gx = t1a["g"][0]
s.glabel("BASS2", 20, BY - 4, 180)
s.wire(20, BY - 4, 26, BY - 4)
hl, hr = s.series_h("R", "R1s", "68k", 31, BY - 4)
s.wire(26, BY - 4, hl, BY - 4)
s.wire(hr, BY - 4, gx - 3.81, BY - 4)
s.wire(gx - 3.81, BY - 4, gx - 3.81, BY)
s.glabel("BASS1", 20, BY + 6, 180)
s.wire(20, BY + 6, 26, BY + 6)
ll, lr = s.series_h("R", "R2s", "68k", 31, BY + 6)
s.wire(26, BY + 6, ll, BY + 6)
s.wire(lr, BY + 6, gx - 3.81, BY + 6)
s.wire(gx - 3.81, BY + 6, gx - 3.81, BY)
s.junction(gx - 3.81, BY)
s.wire(gx - 3.81, BY, gx, BY)
# The 1M leak hangs from jack 1's TIP, the jack side of R2s, as both E-FB
# pages draw it (schematic crop (0,600)-(1750,1900): jack 1 tip -> 1M ->
# ground, jack 2's contact -> jack 1's tip, jack 1's contact -> ground; the
# layout page draws the 1M inside jack 1's ring). Until 2026-12-09 this sheet
# hung it on the grid bus. R2s carries no DC grid current, so the netlist's
# RG1A G1A 0 sees one node either way (sch_map series_bridge).
s.junction(24, BY + 6)
s.sym("R", "RG1A", "1M", 24, BY + 6 + 3.81, lx=2.2, ly=0.0)
s.gnd(24, BY + 6 + 7.62)
# V1A cathode: 2700 || 25 uF, 25 V (lettered 25-25)
s.wire(54, BY + 7.62, 54, BY + 10)
s.wire(54, BY + 10, 60, BY + 10)
s.shunt_rc("RK1A", "2.7k", "CK1A", "25u 25V", 60, BY + 10)
# V1A plate -> 220k -> shared +230V rail
s.plate_load("RL1A", "220k", t1a["p"], "BP230")
P1A_Y = BY - 7.62 - 3.48

# V1A plate -> V1B grid, DIRECT-COUPLED (no cap, no grid leak on the sheet)
t1b = s.triode("V1B", "7025", 92, BY, unit=1)   # E-FB layout: follower on pins 6/7/8
gx1b = t1b["g"][0]
s.junction(54, P1A_Y)
s.wire(54, P1A_Y, gx1b - 3.81, P1A_Y)
s.wire(gx1b - 3.81, P1A_Y, gx1b - 3.81, BY)
s.wire(gx1b - 3.81, BY, gx1b, BY)
# V1B plate straight on the +230 V lane — no plate-load resistor is drawn
s.wire(92, BY - 7.62, 92, BY - 13)
s.glabel("BP230", 92, BY - 13, 90)
# V1B cathode: 100k load to ground; the cathode node IS the stage output
s.wire(92, BY + 7.62, 92, BY + 10)
s.wire(92, BY + 10, 92, BY + 18)          # NA -> the cathode load's own top pin
s.sym("R", "RK1B", "100k", 92, BY + 21.81)
s.gnd(92, BY + 25.62)
NA_Y = BY + 10
s.junction(92, NA_Y)

# --- Bass tone network, as both E-FB pages draw it. NA (V1B's cathode) feeds
# the .00025 + 47k branch up to NT, the Volume pot's top, and the 1M down to NX;
# from NX one .25 climbs to NB and the other to NC. The 10k joins NT to NB; the
# Bass control is a 25k rheostat from NB (wiper) to NC (its counter-clockwise
# lug; the clockwise lug is free on the layout page); NC -> 820 -> ground.
s.wire(92, NA_Y, 108, NA_Y)
s.junction(108, NA_Y)
# treble branch: NA -> 250p -> 47k -> NT
s.wire(108, NA_Y, 108, NA_Y - 15)
cl2, cr2 = s.series_h("C", "CTN1", "250p", 111.81, NA_Y - 15)
tl, tr = s.series_h("R", "RTN1", "47k", 122, NA_Y - 15)
s.wire(cr2, NA_Y - 15, tl, NA_Y - 15)      # 250p in SERIES with the 47k slope
s.wire(tr, NA_Y - 15, 128, NA_Y - 15)
NT = (128, NA_Y - 15)
s.junction(*NT)
# NA -> 1M -> NX
NX_Y = NA_Y + 22
s.sym("R", "RTN2", "1M", 108, NA_Y + 11, lx=-9.4)
s.wire(108, NA_Y, 108, NA_Y + 11 - 3.81)
s.wire(108, NA_Y + 11 + 3.81, 108, NX_Y)
s.junction(108, NX_Y)
# NT -> 10k -> NB
s.sym("R", "RTN3", "10k", 128, NA_Y + 3.5, lx=2.4)
s.wire(128, NA_Y - 15, 128, NA_Y + 3.5 - 3.81)
s.wire(128, NA_Y + 3.5 + 3.81, 128, NX_Y)
NB = (128, NX_Y)
s.junction(*NB)
# NX -> .25 -> NB
bl, br = s.series_h("C", "CTN2", ".25u", 118, NX_Y)
s.wire(108, NX_Y, bl, NX_Y)
s.wire(br, NX_Y, 128, NX_Y)
# NX -> .25 -> NC
NC_Y = NX_Y + 11
s.wire(108, NX_Y, 108, NC_Y)
bl2, br2 = s.series_h("C", "CTN3", ".25u", 118, NC_Y)
s.wire(108, NC_Y, bl2, NC_Y)
s.wire(br2, NC_Y, 138, NC_Y)
NC = (138, NC_Y)
s.junction(*NC)
# Bass rheostat (25k-L), mirrored: its wiper (left) on NB, pin 3 (bottom,
# counter-clockwise) on NC, pin 1 (top, clockwise) free, as the layout page
# wires the lugs. Clockwise adds resistance, and bass.
s.sym("POT", "VR1", "25k-L", 138, NX_Y, mirror="y", lx=2.4, ly=-1.5)
s.wire(138 - 5.08, NX_Y, 128, NX_Y)
s.wire(138, NX_Y + 3.81, 138, NC_Y)
# foot: NC -> 820 -> ground
s.wire(138, NC_Y, 138, NC_Y + 8.38)
s.sym("R", "RBF", "820", 138, NC_Y + 12.19)
s.gnd(138, NC_Y + 16)
# Volume pot, top fed from NT, wiper -> MIXG
VOL_Y = NT[1] + 3.81
s.wire(128, NT[1], 156, NT[1])
s.sym("POT", "VR2", "250k-L", 156, VOL_Y)
s.gnd(156, VOL_Y + 7.62)
s.wire(156, VOL_Y + 3.81, 156, VOL_Y + 7.62)
s.wire(161.08, VOL_Y, MIXG_X, VOL_Y)   # WIPER, not lug 1
s.wire(MIXG_X, VOL_Y, MIXG_X, 152)
s.text("Bass ch. tone network: redrawn from the E-FB", 160, 78, 1.15)
s.text("schematic page, driven by V1B's cathode. Not", 160, 81.5, 1.15)
s.text("modelled in the netlist (control island).", 160, 85, 1.15)

# ============================ NORMAL CHANNEL (V2A/V2B) ========================
NY0 = 130.0
t2a = s.triode("V2A", "7025", 54, NY0, unit=2)   # E-FB layout: input stage on pins 1/2/3
gx2 = t2a["g"][0]
s.glabel("NORM2", 20, NY0 - 4, 180)
s.wire(20, NY0 - 4, 26, NY0 - 4)
hl, hr = s.series_h("R", "R3s", "68k", 31, NY0 - 4)
s.wire(26, NY0 - 4, hl, NY0 - 4)
s.wire(hr, NY0 - 4, gx2 - 3.81, NY0 - 4)
s.wire(gx2 - 3.81, NY0 - 4, gx2 - 3.81, NY0)
s.glabel("NORM1", 20, NY0 + 6, 180)
s.wire(20, NY0 + 6, 26, NY0 + 6)
ll, lr = s.series_h("R", "R4s", "68k", 31, NY0 + 6)
s.wire(26, NY0 + 6, ll, NY0 + 6)
s.wire(lr, NY0 + 6, gx2 - 3.81, NY0 + 6)
s.wire(gx2 - 3.81, NY0 + 6, gx2 - 3.81, NY0)
s.junction(gx2 - 3.81, NY0)
s.wire(gx2 - 3.81, NY0, gx2, NY0)
# The 1M leak at jack 1's tip, jack side of R4s, as for the Bass channel
# (schematic crop (0,1950)-(2400,3250)).
s.junction(24, NY0 + 6)
s.sym("R", "RG2A", "1M", 24, NY0 + 6 + 3.81, lx=2.2, ly=0.0)
s.gnd(24, NY0 + 6 + 7.62)
s.wire(54, NY0 + 7.62, 54, NY0 + 10)
s.wire(54, NY0 + 10, 60, NY0 + 10)
s.shunt_rc("RK2A", "1.5k", "CK2A", "25u 25V", 60, NY0 + 10)
s.plate_load("RL2A", "100k", t2a["p"], "BP355")
P2A_Y = NY0 - 7.62 - 3.48
s.junction(54, P2A_Y)

# --- Normal tone network, as the E-FB schematic page draws it: the blackface
# ladder on a TAPPED Treble pot. From the V2A plate node (IN): RTN5 100k slope
# down to node A; CTN4 .00025 to the Treble pot's hot lug. From A: CTN7 .1 to
# node B, which is the Treble pot's 70k TAP and the Bass pot's wiper; CTN5
# .05 to node C, the Bass pot's counter-clockwise lug, with RTN4 6800 from C to
# ground. The Bass pot is a rheostat: its clockwise lug is free on the layout
# page, so clockwise adds resistance, and bass. The Treble pot's cold
# lug is bled to ground through CTN6 .005 — it is NOT node B. Wiper -> Volume.
#
# Until 2026-09-10 this sheet had no slope resistor and no .1, ran the .05
# from the plate, and collapsed the slope foot, the tap and the Bass foot
# into one node; the parts list was missing RTN5 and CTN7.
TB_Y = P2A_Y - 8                  # treble branch
A_Y = P2A_Y + 9.62                # node A: the slope foot
C_Y = A_Y + 7.62                  # node C: the Bass foot
s.wire(54, P2A_Y, 100, P2A_Y)
s.junction(100, P2A_Y)
s.wire(100, P2A_Y, 100, TB_Y)
cl3, cr3 = s.series_h("C", "CTN4", "250p", 108, TB_Y)
s.wire(100, TB_Y, cl3, TB_Y)
# Treble pot: cx:POT_TAP — pin 1 hot (top), 2 wiper (right), 3 cold (bottom),
# 4 the tap (left, below centre). Centre so that pin 1 sits on the treble branch.
VR3_CY = TB_Y + 3.81
s.sym("POT_TAP", "VR3", "350k-70k tap", 152, VR3_CY, lx=2.4, ly=-1.5)
s.wire(cr3, TB_Y, 152, TB_Y)                     # -> pin 1 (hot lug)
TAP_Y = VR3_CY + 1.524                           # pin 4, at (146.92, TAP_Y)
# slope: IN -> RTN5 -> node A
s.wire(100, P2A_Y, 100, P2A_Y + 2)
s.sym("R", "RTN5", "100k", 100, P2A_Y + 5.81, lx=-9.4)
s.wire(100, A_Y, 108, A_Y)                       # node A line, out to the .05 and the .1
s.junction(108, A_Y)
s.wire(108, A_Y, 119.19, A_Y)
cl7, cr7 = s.series_h("C", "CTN7", ".1u", 123, A_Y)
s.wire(cr7, A_Y, 134.92, A_Y)                    # -> node B: the Bass pot's wiper
s.junction(131, A_Y)
s.wire(131, A_Y, 131, TAP_Y)                     # node B riser to the Treble TAP
s.wire(131, TAP_Y, 146.92, TAP_Y)
# .05: node A -> node C
s.sym("C", "CTN5", ".05u", 108, A_Y + 3.81, lx=-8.6, ly=0.0)
# Bass pot (rheostat), mirrored: wiper (left) on B, pin 3 (bottom) on C, pin 1
# (top) free
s.sym("POT", "VR4", "250k-A", 140, A_Y, mirror="y", lx=2.4, ly=-1.5)
s.wire(140, A_Y + 3.81, 140, C_Y)
s.wire(108, C_Y, 140, C_Y)                       # node C line
s.junction(121, C_Y)
s.sym("R", "RTN4", "6.8k", 121, C_Y + 3.81, lx=2.4, ly=1.0)
s.gnd(121, C_Y + 7.62)
# Treble cold lug (pin 3) -> CTN6 .005 -> ground
s.wire(152, VR3_CY + 3.81, 152, P2A_Y + 2)
s.sym("C", "CTN6", ".005u", 152, P2A_Y + 5.81, lx=2.4, ly=0.0)
s.gnd(152, A_Y)
s.note("Normal ch. tone network: 100 kΩ slope; 250 pF into the hot lug of a 350 kΩ "
       "Treble pot with a 70 kΩ tap; 0.1 µF from the slope foot to that tap, where the "
       "wiper of the 250 kΩ-A Bass rheostat sits; 0.05 µF from the slope foot to the Bass foot and "
       "6.8 kΩ from there to ground; the Treble pot's cold lug bled to ground through "
       "0.005 µF. Wiper into a 1 MΩ-A Volume pot ahead of V2B. Not modelled in the "
       "netlist (control island).")
# Treble wiper -> Volume pot top; Volume wiper -> V2B grid
t2b = s.triode("V2B", "7025", 190, NY0, unit=1)   # E-FB layout: second stage on pins 6/7/8
gx2b = t2b["g"][0]
W_Y = VR3_CY                                     # the Treble wiper's y
s.wire(157.08, W_Y, 172, W_Y)                    # -> Volume pin 1
VR5_CY = W_Y + 3.81
s.sym("POT", "VR5", "1M-A", 172, VR5_CY, lx=2.4, ly=-1.5)
s.wire(172, VR5_CY + 3.81, 172, VR5_CY + 7.5)
s.gnd(172, VR5_CY + 7.5)
s.wire(177.08, VR5_CY, gx2b - 3.81, VR5_CY)      # wiper -> the grid riser
s.wire(gx2b - 3.81, VR5_CY, gx2b - 3.81, NY0)
s.wire(gx2b - 3.81, NY0, gx2b, NY0)
# No grid leak is drawn at V2B: its grid returns to ground through the Volume
# pot (sch_map element_pins RG2B), as both E-FB pages show.
# V2B cathode + plate off dedicated +355V rail
s.wire(190, NY0 + 7.62, 190, NY0 + 10)
s.wire(190, NY0 + 10, 196, NY0 + 10)
s.shunt_rc("RK2B", "2.7k", "CK2B", "25u 25V", 196, NY0 + 10)
s.plate_load("RL2B", "220k", t2b["p"], "BP355")
P2B_Y = NY0 - 7.62 - 3.48
s.junction(190, P2B_Y)
s.wire(190, P2B_Y, 200, P2B_Y)
ml, mr = s.series_h("R", "RM1", "470k", 206, P2B_Y)
s.wire(200, P2B_Y, ml, P2B_Y)
# RM1 does NOT land on V3A's grid: it joins RM2 at the mixing node after V3B,
# the node C1 couples into the phase inverter (label MIX, below).
s.wire(mr, P2B_Y, mr + 4, P2B_Y)
s.glabel("MIX", mr + 4, P2B_Y, 0)

# ====================== BASS CHANNEL, LATER STAGES (V3A/V3B) + ITS TREBLE ======
DY = 152.0
t3a = s.triode("V3A", "7025", 240, DY, unit=2)   # E-FB layout: V3A on pins 1/2/3
s.wire(MIXG_X, DY, t3a["g"][0], DY)
# No grid leak at V3A either: the Bass Volume's wiper is its DC return
# (sch_map element_pins RG3A). Its cathode is 1500 bypassed by 25 uF, 25 V,
# "+1.2 V" (schematic crop (1650,600)-(3350,1900); layout right end).
s.wire(240, DY + 7.62, 240, DY + 10)
s.wire(240, DY + 10, 246, DY + 10)
s.shunt_rc("RK3A", "1.5k", "CK3A", "25u 25V", 246, DY + 10)
s.plate_load("RL3A", "100k", t3a["p"], "BP230")
P3A_Y = DY - 7.62 - 3.48
s.wire(240, P3A_Y, 250, P3A_Y)
cl5, cr5 = s.series_h("C", "CDR1", ".1u", 254, P3A_Y)
s.wire(250, P3A_Y, cl5, P3A_Y)
s.sym("POT", "VR6", "250k-A · Bass Treble", 272, P3A_Y + 3.81, lx=2.4, ly=-1.5)
s.wire(cr5, P3A_Y, 272, P3A_Y)
# The Treble pot's cold end does not go to ground directly: both E-FB pages
# return it through 1M paralleled by .01 (schematic crop (1650,600)-(3350,1900);
# layout crop (4350,480)-(5700,1000), both mounted inside the pot's outline).
# Its wiper is V3B's grid, which has no leak of its own.
s.wire(272, P3A_Y + 7.62, 272, P3A_Y + 10)
s.shunt_rc("RTF", "1M", "CTF", ".01u", 272, P3A_Y + 10, dx=-7.62)
t3b = s.triode("V3B", "7025", 296, DY, unit=1)   # E-FB layout: V3B (the .002 plate) on pins 6/7/8
s.wire(277.08, P3A_Y + 3.81, 284, P3A_Y + 3.81)
s.wire(284, P3A_Y + 3.81, 284, DY)
s.wire(284, DY, t3b["g"][0], DY)
s.wire(296, DY + 7.62, 296, DY + 10)
s.wire(296, DY + 10, 302, DY + 10)
s.shunt_r("RK3B", "1.5k", 302, DY + 10)
s.plate_load("RL3B", "100k", t3b["p"], "BP230")
P3B_Y = DY - 7.62 - 3.48
s.wire(296, P3B_Y, 306, P3B_Y)
# V3B's 100k plate load is paralleled by .002 on both E-FB pages (schematic
# crop (1650,600)-(3350,1900); layout crop (4950,1750)-(6250,2800)).
s.wire(296, P3B_Y, 289, P3B_Y)
s.junction(296, P3B_Y)
s.sym("C", "CL3B", ".002u", 289, P3B_Y - 3.81, lx=-8.6, ly=0.0)
s.wire(289, P3B_Y - 7.62, 296, P3B_Y - 7.62)
s.junction(296, P3B_Y - 7.62)
ml2, mr2 = s.series_h("R", "RM2", "470k", 310, P3B_Y)
s.wire(306, P3B_Y, ml2, P3B_Y)

# ============================ PHASE INVERTER (V4A/V4B) ========================
GL = 340.0
RC = 326.0
JY = 200.0
PIY_A = 200.0
PIY_B = 256.0
cl6, cr6 = s.series_h("C", "C1", "500p", 322, P3B_Y)
# the mixing node: RM2 from V3B's plate meets RM1 from V2B's plate (MIX)
s.wire(mr2, P3B_Y, 316, P3B_Y)
s.wire(316, P3B_Y, cl6, P3B_Y)
s.junction(316, P3B_Y)
s.wire(316, P3B_Y, 316, P3B_Y + 5)
s.glabel("MIX", 316, P3B_Y + 5, 270)
s.wire(cr6, P3B_Y, GL, P3B_Y)
t4a = s.triode("V4A", "7025", 348, PIY_A, unit=2)   # E-FB layout: the 82k (+300 V) plate is pin 1, C1 on pin 2
s.wire(GL, P3B_Y, GL, PIY_A)
s.wire(GL, PIY_A, t4a["g"][0], PIY_A)
s.junction(GL, PIY_A)
t4b = s.triode("V4B", "7025", 348, PIY_B, unit=1)
s.plate_load("RL4A", "82k 5%", t4a["p"], "BP410")
s.plate_load("RL4B", "100k 5%", t4b["p"], "BP410")
# shared tail: cathodes -> 820 -> J -> 6.8k -> 4.7k -> ground
s.wire(348, PIY_A + 7.62, 348, PIY_A + 10)
s.wire(348, PIY_A + 10, 364, PIY_A + 10)
s.wire(348, PIY_B + 7.62, 348, PIY_B + 10)
s.wire(348, PIY_B + 10, 364, PIY_B + 10)
s.wire(364, PIY_A + 10, 364, PIY_B + 10)
s.junction(364, PIY_B + 10)
TAIL_X = JY + 60
TAIL_Y = PIY_A + 10 + 30
s.wire(364, PIY_B + 10, 364, 270)
s.sym("R", "RTAIL", "820", 364, 273.81)
s.wire(364, 277.62, 364, 282)
s.wire(364, 282, 320, 282)
s.wire(320, 282, 320, TAIL_Y)
s.junction(320, TAIL_Y)
# tail foot, lettered in full on the sheet: JPI -> 6.8k -> presence/feedback
# node -> 4.7k -> ground, with the 56k speaker feedback returning to the same
# node and the Presence rheostat, in series with .1-200, beside the 4.7k.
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
# grid leaks, both returned to the tail junction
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
# V4B's grid is bypassed to the feedback node by .1-200, not to ground (E-FB
# schematic crop (3250,650)-(6000,2000): the .1-200 runs from the lower 1M's
# grid end to the node the 6800, the 56K and the 4700 share; the layout page
# stands it between those two eyelets, crop (2700,1750)-(4000,2800)).
s.wire(GL, PIY_B, GL, 248.81)
s.junction(GL, PIY_B)
s.sym("C", "CG4B", ".1u 200V", GL, 245, lx=2.4, ly=0.0)
s.wire(GL, 241.19, GL, 238.5)
s.glabel("NFB", GL, 238.5, 90)
s.wire(RC, TAIL_Y, TAIL_X, TAIL_Y)
s.junction(RC, TAIL_Y)
s.junction(TAIL_X, TAIL_Y)
# presence: a 25k-L rheostat in series with .1-200 from the feedback node to
# ground, beside the 4700 (schematic crop (3250,1650)-(4500,2350); the layout
# page, crop (1650,480)-(2350,1000), straps the left lug to the wiper and
# hangs the .1-200 from it to ground, with the 4700 from the right lug, which
# takes the board lead, to ground). No DC path runs through it.
s.wire(RC - 24, NFB_Y, TAIL_X, NFB_Y)
s.sym("POT", "VR7", "25k-L · Presence", RC - 24, NFB_Y + 3.81, lx=-16, ly=6.5)
s.wire(RC - 24 + 5.08, NFB_Y + 3.81, RC - 24 + 5.08, NFB_Y + 7.62)   # wiper strapped
s.wire(RC - 24 + 5.08, NFB_Y + 7.62, RC - 24, NFB_Y + 7.62)          #   to the lower end
s.junction(RC - 24, NFB_Y + 7.62)
s.wire(RC - 24, NFB_Y + 7.62, RC - 24, NFB_Y + 10)
s.sym("C", "CPR", ".1u 200V", RC - 24, NFB_Y + 13.81, lx=2.4, ly=0.0)
s.gnd(RC - 24, NFB_Y + 17.62)
s.text("Presence control: front-panel 25 kΩ-L rheostat in series with "
       "0.1 µF · 200 V from the feedback node to ground, beside the 4.7 kΩ foot.",
       300, 300, 1.15)
s.note("The 56 kΩ speaker feedback returns to the same foot node, so it is a second DC path to ground through the output transformer's secondary.")

# ============================ OUTPUT PAIR (5881) ==============================
OX = 420.0
cl7, cr7 = s.series_h("C", "C2", ".1u", OX - 29, PIY_A - 7.62 - 3.48)
s.wire(348, PIY_A - 7.62 - 3.48, cl7, PIY_A - 7.62 - 3.48)
# 100 pF across the two inverter plates, on both E-FB pages (schematic
# ".0001" between the +300 V and +280 V plate nodes, crop (3250,650)-(6000,2000);
# layout "100 PF." between the 82K's and the 100K's plate eyelets, crop
# (2700,1750)-(4000,2800)).
s.wire(380, PIY_A - 7.62 - 3.48, 380, 203.1)
s.junction(380, PIY_A - 7.62 - 3.48)
s.sym("C", "CPI", "100p", 380, 206.91, lx=2.4, ly=0.0)
s.wire(380, 210.72, 380, PIY_B - 7.62 - 3.48)
s.junction(380, PIY_B - 7.62 - 3.48)
t5 = s.pentode("V5", "5881", OX, PIY_A, lx=6.2, ly=-8.5)
s.wire(cr7, PIY_A - 7.62 - 3.48, t5["g1"][0] - 11, PIY_A - 7.62 - 3.48)
s.wire(t5["g1"][0] - 11, PIY_A - 7.62 - 3.48, t5["g1"][0] - 11, PIY_A)
s.sym("R", "RGL5", "220k", t5["g1"][0] - 11, PIY_A + 9, lx=-9.4)
s.wire(t5["g1"][0] - 11, PIY_A, t5["g1"][0], PIY_A)
s.wire(t5["g1"][0] - 11, PIY_A, t5["g1"][0] - 11, PIY_A + 5.19)
s.wire(t5["g1"][0] - 11, PIY_A + 12.81, t5["g1"][0] - 11, PIY_A + 16)
s.glabel("NBIAS", t5["g1"][0] - 11, PIY_A + 16, 270)
s.wire(t5["g2"][0], t5["g2"][1], t5["g2"][0] + 3, t5["g2"][1])
sc1, sc2 = s.series_h("R", "RS5", "470 1W", t5["g2"][0] + 6.81, t5["g2"][1])
s.wire(sc2, t5["g2"][1], t5["g2"][0] + 12, t5["g2"][1])
s.glabel("BP428", t5["g2"][0] + 12, t5["g2"][1], 0)
s.gnd(OX, t5["k"][1])

cl8, cr8 = s.series_h("C", "C3", ".1u", OX - 29, PIY_B - 7.62 - 3.48)
s.wire(348, PIY_B - 7.62 - 3.48, cl8, PIY_B - 7.62 - 3.48)
t6 = s.pentode("V6", "5881", OX, PIY_B, lx=6.2, ly=-8.5)
s.wire(cr8, PIY_B - 7.62 - 3.48, t6["g1"][0] - 11, PIY_B - 7.62 - 3.48)
s.wire(t6["g1"][0] - 11, PIY_B - 7.62 - 3.48, t6["g1"][0] - 11, PIY_B)
s.sym("R", "RGL6", "220k", t6["g1"][0] - 11, PIY_B + 9, lx=-9.4)
s.wire(t6["g1"][0] - 11, PIY_B, t6["g1"][0], PIY_B)
s.wire(t6["g1"][0] - 11, PIY_B, t6["g1"][0] - 11, PIY_B + 5.19)
s.wire(t6["g1"][0] - 11, PIY_B + 12.81, t6["g1"][0] - 11, PIY_B + 16)
s.glabel("NBIAS", t6["g1"][0] - 11, PIY_B + 16, 270)
s.wire(t6["g2"][0], t6["g2"][1], t6["g2"][0] + 3, t6["g2"][1])
sc3, sc4 = s.series_h("R", "RS6", "470 1W", t6["g2"][0] + 6.81, t6["g2"][1])
s.wire(sc4, t6["g2"][1], t6["g2"][0] + 12, t6["g2"][1])
s.glabel("BP428", t6["g2"][0] + 12, t6["g2"][1], 0)
s.gnd(OX, t6["k"][1])

# ---- output transformer + speaker jacks -------------------------------------
s.sym("OT_PP", "T3", "125A13A", 470, 228, lx=-6.35, ly=-14.0)
s.wire(t5["p"][0], t5["p"][1], t5["p"][0], 186)
s.wire(t5["p"][0], 186, 461.11, 186)
s.wire(461.11, 186, 461.11, 222.92)
s.wire(t6["p"][0], t6["p"][1], t6["p"][0], 233.08)
s.wire(t6["p"][0], 233.08, 461.11, 233.08)
s.wire(461.11, 228, 452, 228)
s.glabel("BP430", 452, 228, 180)
s.wire(478.89, 225.46, 486, 225.46)
s.glabel("SPKR", 486, 225.46, 0)
s.wire(478.89, 230.54, 486, 230.54)
s.glabel("GND", 486, 230.54, 0)

# ============================ POWER SUPPLY (solid-state full-wave) ===========
PY = 320.0
pt = s.pt("T1", "125P7A", 22, PY - 20, lx=-6.35, ly=-11.9, tap=True)
s.wire(pt["tap"][0], pt["tap"][1], pt["tap"][0] + 2, pt["tap"][1])
s.glabel("HT_TAP", pt["tap"][0] + 2, pt["tap"][1], 0)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], pt["ht_ct"][0] + 4, pt["ht_ct"][1])
s.gnd(pt["ht_ct"][0] + 4, pt["ht_ct"][1])
s.wire(pt["ht_a"][0], pt["ht_a"][1], pt["ht_a"][0] + 3, pt["ht_a"][1])
s.glabel("HT_A", pt["ht_a"][0] + 3, pt["ht_a"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], pt["ht_b"][0] + 3, pt["ht_b"][1])
s.glabel("HT_B", pt["ht_b"][0] + 3, pt["ht_b"][1], 0)
s.note('Power: a centre-tapped HT winding and two legs of three silicon diodes make a full-wave rectifier; there is no rectifier tube. Every node of the chain has a 20 µF · 600 V filter, and the reservoir has two in parallel. The reservoir node also feeds the output transformer primary centre tap, so the 5881 plates hang on it. The choke (TR2, 125C1A) carries it on to node B, where the two 470 Ω screen stoppers and the 4.7 kΩ and 56 kΩ droppers begin; the 27 kΩ follows the 4.7 kΩ.')
# Each leg: HT_A (or HT_B) at top -> 3 series diodes -> joins the other leg's
# output at the bottom = B+1 (first filter node). The PT's HT centre tap
# (grounded) is the rectifier's return path, not the diode string itself.
# Each leg's three diodes point from its HT lead DOWN to the reservoir: E-FB
# draws "- |>+ - |>+ - |>+" with every + (bar, cathode) toward the +430 V node.
# Until 2026-09-10 the six were drawn cathode-up, toward the HT leads.
for x, dU, dM, dL, lab in [(44, "DR1", "DR2", "DR3", "HT_A"),
                            (64, "DR4", "DR5", "DR6", "HT_B")]:
    s.sym("DIODE_SS", dU, "Si", x, PY + 6, rot=270, lx=2.6, ly=-1.2, label_rot=0)
    s.sym("DIODE_SS", dM, "Si", x, PY + 16, rot=270, lx=2.6, ly=-1.2, label_rot=0)
    s.sym("DIODE_SS", dL, "Si", x, PY + 26, rot=270, lx=2.6, ly=-1.2, label_rot=0)
    s.wire(x, PY, x, PY + 2.175)
    s.wire(x, PY + 9.825, x, PY + 12.175)
    s.wire(x, PY + 19.825, x, PY + 22.175)
    s.wire(x, PY + 29.825, x, PY + 32)
    s.glabel(lab, x, PY - 3, 90)
    s.wire(x, PY, x, PY - 3)
# HT_A / HT_B legs meet at the reservoir. The E-FB schematic page runs the
# chain reservoir (+430 V, two 20 uF cans) -> CHOKE -> node B (+428 V) ->
# 4.7k -> +410 V -> 27k -> +355 V, with the 56k to the Bass row's +230 V lane
# hanging off node B. The reservoir node is also the OT primary centre tap
# (the 5881 plates), and node B feeds the two 470 ohm screen stoppers — the
# page letters "+430 V." on the one and "+428 V." on the other.
# Until 2026-09-15 this row drew the 4.7k BEFORE the choke and ran the 27k
# from node B to +410 V, which put two droppers in the wrong places and left
# the +355 V lane off the chain altogether.
s.wire(44, PY + 32, 64, PY + 32)
s.junction(54, PY + 32)
s.wire(54, PY + 32, 54, PY + 40)
s.wire(54, PY + 40, 90, PY + 40)
s.sym("C", "C10", "20u 600V (×2)", 96, PY + 43.81)
s.gnd(96, PY + 47.62)
s.junction(96, PY + 40)
s.wire(90, PY + 40, 96, PY + 40)
s.wire(96, PY + 40, 96, PY + 34)
s.glabel("BP430", 96, PY + 34, 90)
s.sym("CHOKE", "L1", "125C1A", 114, PY + 40)
s.wire(96, PY + 40, 106.38, PY + 40)
s.wire(121.62, PY + 40, 132, PY + 40)
s.sym("C", "C11", "20u 600V", 132, PY + 43.81)
s.gnd(132, PY + 47.62)
s.junction(132, PY + 40)
s.wire(132, PY + 40, 132, PY + 34)
s.glabel("BP428", 132, PY + 34, 90)
s.wire(132, PY + 40, 138, PY + 40)
dl2, dr2 = s.series_h("R", "RD1", "4.7k 1W", 146, PY + 40)
s.wire(138, PY + 40, dl2, PY + 40)
s.wire(dr2, PY + 40, 158, PY + 40)
s.sym("C", "C12", "20u 600V", 158, PY + 43.81)
s.gnd(158, PY + 47.62)
s.junction(158, PY + 40)
s.wire(158, PY + 40, 158, PY + 34)
s.glabel("BP410", 158, PY + 34, 90)
dl3, dr3 = s.series_h("R", "RD2", "27k 1W", 172, PY + 40)
s.wire(158, PY + 40, dl3, PY + 40)
s.wire(dr3, PY + 40, 184, PY + 40)
s.sym("C", "C15", "20u 600V", 184, PY + 43.81)
s.gnd(184, PY + 47.62)
s.junction(184, PY + 40)
s.wire(184, PY + 40, 184, PY + 34)
s.glabel("BP355", 184, PY + 34, 90)
s.junction(138, PY + 40)
s.wire(138, PY + 40, 138, PY + 52)   # not down x=132: that lane runs through C11
dl6, dr6 = s.series_h("R", "RD3", "56k 1W", 172, PY + 52)
s.wire(138, PY + 52, dl6, PY + 52)
s.wire(dr6, PY + 52, 184, PY + 52)
s.sym("C", "C14", "20u 600V", 184, PY + 55.81)
s.gnd(184, PY + 59.62)
s.junction(184, PY + 52)
s.wire(184, PY + 52, 192, PY + 52)
s.glabel("BP230", 192, PY + 52, 0)
s.note("Both ends of the choke are driven at their printed figures — the +430 V reservoir, which is also the output transformer's primary centre tap, and node B at +428 V, which feeds the 5881 screen stoppers; the +410 V, +355 V and +230 V lanes are derived through the droppers drawn here and checked against the printed chart. The standby switch between the rectifier and the +430 V node is omitted, so the reservoir drawn here is that whole lane.")

# ============================ BIAS SUPPLY =====================================
BSY = 300.0
# E-FB (6431x3364): the 1K 1W-5% rises from TR1's SECOND secondary terminal — a
# bias tap between the upper HT end and the grounded centre tap, not the HT end —
# to the diode's + (cathode) end; the diode's - end is the -54 V node. Until
# 2026-09-10 this row fed the diode from the HT end with the 1K after it.
s.glabel("HT_TAP", 220, BSY, 180)
dl4, dr4 = s.series_h("R", "RB1", "1k 1W 5%", 226, BSY)
s.wire(220, BSY, dl4, BSY)
s.wire(dr4, BSY, 239.92, BSY)
s.sym("DIODE_SS", "DB1", "Si", 245, BSY, rot=180, lx=-2.4, ly=-5.4, label_rot=0)
s.wire(250.08, BSY, 270, BSY)
s.junction(270, BSY)
s.sym("C", "C13", "25u 50V", 270, BSY + 3.81, lx=2.2)
s.gnd(270, BSY + 7.62)
dl5, dr5 = s.series_h("R", "RB2", "27k 1W 5%", 280, BSY)
s.wire(270, BSY, dl5, BSY)
s.wire(dr5, BSY, 292, BSY)
s.gnd(292, BSY)
s.wire(270, BSY, 270, BSY - 8)
s.glabel("NBIAS", 270, BSY - 8, 90)
s.text("Bias supply: silicon diode off an AC tap through a 1 k/1 W, with a "
       "27 k bleeder and a 25 µF · 50 V filter: −54 V.", 220, 312, 1.15)

s.write(OUT, [
    "Two full channels (Bass, Normal), each with its own Bass/Treble/Volume tone network, mixing through a 470k from each at the node that feeds a long-tailed-pair phase inverter, ahead of a fixed-bias 5881 pair off a solid-state full-wave supply with no rectifier tube.",
    "The Bass channel runs on through V3 (V3A -> its own Treble control VR6 -> V3B) before it meets the Normal channel at MIX. The factory drawing also shows these, left out here: the heaters, the mains side with its AC switch, 3 A fuse and ground switch with 0.05 µF · 600 V, the standby switch, the SPKR. jack (whose contact shorts the secondary when the jack is empty), the EXT. SPKR. jack, and the switch contacts on the input jacks.",
])
print(f"wrote {OUT}")
