#!/usr/bin/env python3
"""Generate amps/ab763/schematic.kicad_sch from the stage-template library.

Values per the published AB763 Deluxe Reverb-Amp drawing (see amps/ab763/meta.yaml).
The largest sheet in the corpus: two preamp channel rows (Normal, Vibrato) at the
top, the reverb + tremolo block below them, the long-tailed-pair phase inverter and
6V6 output on the right, and the power / bias supply along the bottom. Drawn on A3
to keep every block clear of its neighbours and of the title block (bottom-right).

Redrawn from circuit facts — never a trace of a factory drawing. Rails: B+1 = +420
at the OT centre tap (+415 at the 6V6 plates), B+2 = +415 the drawing's node [B] (post-choke: screens,
the reverb driver via T4, the tremolo),
B+3 = +325, the drawing's node [C] (the PI plates only), B+4 = the drawing's node
[D], which the chart gives no voltage (every 100k preamp stage: both channel
inputs, both second stages, the reverb recovery and the mix driver); -35 V is the
fixed-bias line. Heaters, the mains
switching, the standby switch and the jacks are omitted here (annotation layer) — see netlist.cir, meta.yaml, and the
board layout (layout.yaml).

Two cathode networks are SHARED, and the sheet draws each of them once, under the
boxed letter the source drawing gives it. KA (boxed [A]) is one 820 Ohm / 25 uF
carrying both second stages, drawn at V2B; KE (boxed [E]) is one 820 Ohm / 25 uF
carrying the mix driver and the reverb recovery, drawn at V3B. The stage that
does not carry the parts reaches its network by that global label — the
drawing's own boxed connection, redrawn as a label rather than invented as a
second resistor.

Valve sections follow the factory layout page (6026x3650): on both channel
bottles the input stage's plate lead leaves pin 1 for the tone-stack eyelet and
the second stage's leaves pin 6 for its coupler's eyelet, so V1A/V2A are unit 2
and V1B/V2B unit 1.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "ab763" / "schematic.kicad_sch"
s = Sch()


def input_stage(y, j1, j2, r1, r2, rleak, vref, vval, rload, rk, ck, ckval, rail,
                unit=None):
    """Two-jack input: 68k stoppers -> grid -> triode -> plate load + RC cathode,
    with the 1M leak at jack 1's tip. Returns the triode pin dict."""
    gb = 40  # grid-bus x
    s.glabel(j1, 12, y - 4, 180)
    s.glabel(j2, 12, y + 4, 180)
    l, r = s.series_h("R", r1, "68k", 30, y - 4)
    s.wire(12, y - 4, l, y - 4)          # the lead must REACH the jack label
    s.wire(r, y - 4, gb, y - 4)
    # The 1M leak hangs from the jack-1 TIP, jack side of its 68k, as C-FD
    # draws it (schematic 6070x4274, crop 200,780,800,1500: jack 1 tip -> 1M
    # -> ground; jack 2's contact -> jack 1's tip; jack 1's contact ->
    # ground; the Vibrato pair the same at 200,1900,800,2600). Until
    # 2026-10-03 this sheet hung it on the grid bus (V1 audit, ab763.md
    # carry-over). r1 carries no DC, so the netlist's RGN1 GN1 0 sees one
    # node either way (sch_map.yaml series_bridge, the AA1164 idiom).
    s.junction(18, y - 4)
    s.sym("R", rleak, "1M", 18, y - 4 - 3.81, lx=2.2, ly=0.0)
    s.gnd(18, y - 11.62, rot=90)
    l, r = s.series_h("R", r2, "68k", 30, y + 4)
    s.wire(12, y + 4, l, y + 4)
    s.wire(r, y + 4, gb, y + 4)
    s.wire(gb, y - 4, gb, y + 4)
    s.junction(gb, y)
    t = s.triode(vref, vval, 52, y, unit=unit)
    s.wire(gb, y, t["g"][0], y)
    s.plate_load(rload, "100k", t["p"], rail)
    # cathode RC on its own stub: kept off the tube's own column so the next
    # channel's plate-load rail flag has a clear run past it
    s.wire(52, y + 7.62, 52, y + 9)
    s.wire(52, y + 9, 62, y + 9)
    s.shunt_rc(rk, "1.5k", ck, ckval, 62, y + 9)
    return t


# ============================ TITLE ==================================
s.note('Not drawn: the heaters and the rectifier filament winding, the pilot light, the AC switch, the ground switch, the fuse, the AC outlet and the standby switch.')
s.note('Also not drawn: the input, reverb, pedal and speaker jacks. Labels mark where they connect. The first speaker jack has a shorting contact on the drawing.')
s.note('Rails: B+1 +420 at the output transformer centre tap, +415 at the 6V6 plates · B+2 +415 screens · B+3 +325, node [C] · B+4 node [D], no printed voltage · bias -35 V')
s.note('KA / KE are the drawing\'s boxed [A] / [E]: V1B and V2B share the one 820 / 25u drawn at V2B, V3A and V3B the one drawn at V3B')

# ============================ NORMAL CHANNEL (top row) ================
YN = 62
s.text("Normal channel", 12, 45, 1.6)
t1 = input_stage(YN, "NORM 1", "NORM 2", "R1n", "R2n", "RGN1", "V1A", "12AX7",
                 "RLN1", "RKN1", "CKN1", "25u", "B+4", unit=2)

# normal two-knob tone stack + volume, wired as the C-FD sheet draws it — the
# two channels alike. The plate feeds the network directly:
# nothing blocks DC ahead of it, so the slope resistor's foot sits at plate
# potential and the three capacitors do all the blocking.
#   node A: plate -> CTN 250 pF AND RSN 100k;
#   node B (slope foot): CBN 0.1 and CBN2 0.047 both leave it;
#   the treble pot's LOWER lug sits on the far side of CBN, sharing a node
#   with the bass pot; the bass pot is a rheostat (wiper strapped to its hot
#   lug) above the 6.8k fixed leg; the output is the TREBLE WIPER ALONE.
tee = YN - 7.62 - 3.48
s.wire(52, tee, 78, tee)                      # node A (stack input)
s.junction(52, tee)
# treble: A -> CTN 250p -> VRTN 250k, wiper = the stack's output
tl, tr = s.series_h("C", "CTN", "250p", 84, tee - 6)
s.wire(78, tee, 78, tee - 6)
s.wire(78, tee - 6, tl, tee - 6)
s.wire(tr, tee - 6, 96, tee - 6)
s.sym("POT", "VRTN", "250k treb", 96, tee - 6 + 3.81)
# slope: A -> RSN 100k -> node B
sl, sr = s.series_h("R", "RSN", "100k", 83, tee + 6)
s.wire(78, tee, 78, tee + 6)
s.junction(78, tee)
s.wire(78, tee + 6, sl, tee + 6)
s.wire(sr, tee + 6, 87, tee + 6)
s.junction(87, tee + 6)                       # node B
# node B -> CBN 0.1u -> the treble-bottom/bass node
bl, br = s.series_h("C", "CBN", ".1u", 92, tee + 6)
s.wire(87, tee + 6, bl, tee + 6)
s.wire(br, tee + 6, 96, tee + 6)
s.wire(96, tee + 1.62, 96, tee + 6)           # treble bottom lug -> bass node
s.sym("POT", "VRBN", "250k bass", 96, tee + 6 + 3.81)
# bass wired as a rheostat: wiper strapped to its hot lug
s.wire(101.08, tee + 9.81, 108, tee + 9.81)
s.wire(108, tee + 9.81, 108, tee + 6)
s.wire(108, tee + 6, 96, tee + 6)
s.junction(96, tee + 6)
# node B -> CBN2 0.047u -> the bass-rheostat foot -> RSLN 6.8k bleed -> ground
s.wire(87, tee + 6, 87, tee + 13.62)
ml, mr = s.series_h("C", "CBN2", ".047u", 92, tee + 13.62)
s.wire(87, tee + 13.62, ml, tee + 13.62)
s.wire(mr, tee + 13.62, 96, tee + 13.62)
s.junction(96, tee + 13.62)
s.sym("R", "RSLN", "6.8k", 96, tee + 17.43)
s.gnd(96, tee + 21.24)
# treble wiper -> volume top
s.wire(101.08, tee - 2.19, 114, tee - 2.19)
s.wire(114, tee - 2.19, 114, tee)
s.sym("POT", "VRVN", "1M vol", 114, tee + 3.81)
s.gnd(114, tee + 7.62)
# volume wiper -> V1B second-stage grid. The pot's own ground end is the DC
# grid return (netlist RGN2, declared in sch_map.yaml) — no discrete leak drawn.
XV1B = 134
s.wire(119.08, tee + 3.81, 122, tee + 3.81)
s.wire(122, tee + 3.81, 122, YN)
t1b = s.triode("V1B", "12AX7", XV1B, YN, unit=1)
s.wire(122, YN, t1b["g"][0], YN)
s.plate_load("RLN2", "100k", t1b["p"], "B+4")
# Its cathode carries NO resistor: the drawing boxes the pin [A] and returns it
# to the 820 Ohm / 25 uF drawn once at V2B, so the label is the connection.
s.wire(XV1B, YN + 7.62, XV1B, YN + 11)
s.glabel("KA", XV1B, YN + 11, 270)
# V1B plate -> CCN2 0.047u -> RMN2 220k -> the PI-grid bus: the mix node the
# mix driver's RMD1 lands on too (block C below), coupled on by CPIA.
teeN2 = YN - 7.62 - 3.48
s.wire(XV1B, teeN2, 142, teeN2)
s.junction(XV1B, teeN2)
cl, cr = s.series_h("C", "CCN2", ".047u", 146, teeN2)
s.wire(142, teeN2, cl, teeN2)
s.wire(cr, teeN2, 154, teeN2)
ml, mr = s.series_h("R", "RMN2", "220k", 158, teeN2)
s.wire(154, teeN2, ml, teeN2)
s.wire(mr, teeN2, 230, teeN2)                 # long run to the PI hot grid
s.glabel("PIG", 230, teeN2, 0)

# ============================ VIBRATO CHANNEL (second row) ============
YV = 100
s.text("Vibrato channel (reverb + tremolo)", 12, 83, 1.6)
t2 = input_stage(YV, "VIB 1", "VIB 2", "R1v", "R2v", "RGV1", "V2A", "12AX7",
                 "RLV1", "RKV1", "CKV1", "25u", "B+4", unit=2)

# vibrato tone stack — the C-FD sheet draws the SAME two-knob ladder as the
# normal channel, part for part (100k slope, 250p treble, 0.1 and 0.047 caps,
# 6.8k leg), and puts the 47 pF bright cap across the VOLUME pot (top lug to
# wiper), not across the treble pot.
teev = YV - 7.62 - 3.48
s.wire(52, teev, 72, teev)                    # node A (stack input)
s.junction(52, teev)
# treble: A -> CTV 250p -> VRTV 250k, wiper = the stack's output
tl, tr = s.series_h("C", "CTV", "250p", 78, teev - 6)
s.wire(72, teev, 72, teev - 6)
s.wire(72, teev - 6, tl, teev - 6)
s.wire(tr, teev - 6, 90, teev - 6)
s.sym("POT", "VRTV", "250k treb", 90, teev - 6 + 3.81)
# slope: A -> RSV 100k -> node B
sl, sr = s.series_h("R", "RSV", "100k", 77, teev + 6)
s.wire(72, teev, 72, teev + 6)
s.junction(72, teev)
s.wire(72, teev + 6, sl, teev + 6)
s.wire(sr, teev + 6, 81, teev + 6)
s.junction(81, teev + 6)                      # node B
# node B -> CBV 0.1u -> the treble-bottom/bass node
bl, br = s.series_h("C", "CBV", ".1u", 86, teev + 6)
s.wire(81, teev + 6, bl, teev + 6)
s.wire(br, teev + 6, 90, teev + 6)
s.wire(90, teev + 1.62, 90, teev + 6)         # treble bottom lug -> bass node
s.sym("POT", "VRBV", "250k bass", 90, teev + 6 + 3.81)
# bass wired as a rheostat: wiper strapped to its hot lug
s.wire(95.08, teev + 9.81, 100, teev + 9.81)
s.wire(100, teev + 9.81, 100, teev + 6)
s.wire(100, teev + 6, 90, teev + 6)
s.junction(90, teev + 6)
# node B -> CBV2 0.047u -> the bass-rheostat foot -> RSLV 6.8k bleed -> ground
s.wire(81, teev + 6, 81, teev + 13.62)
ml, mr = s.series_h("C", "CBV2", ".047u", 86, teev + 13.62)
s.wire(81, teev + 13.62, ml, teev + 13.62)
s.wire(mr, teev + 13.62, 90, teev + 13.62)
s.junction(90, teev + 13.62)
s.sym("R", "RSLV", "6.8k", 90, teev + 17.43)
s.gnd(90, teev + 21.24)
# treble wiper -> vibrato volume top, with the 47p bright cap to the wiper
s.wire(95.08, teev - 2.19, 104, teev - 2.19)
s.wire(104, teev - 2.19, 104, teev)
s.sym("POT", "VRVV", "1M vol", 104, teev + 3.81)
s.gnd(104, teev + 7.62)
s.junction(104, teev - 2.19)
s.wire(104, teev - 2.19, 104, teev - 6.9)     # bright cap: vol top -> vol wiper
cbl, cbr = s.series_h("C", "CBRV", "47p", 108, teev - 6.9)
s.wire(104, teev - 6.9, cbl, teev - 6.9)
s.wire(cbr, teev - 6.9, 112, teev - 6.9)
s.wire(112, teev - 6.9, 112, teev + 3.81)
s.wire(109.08, teev + 3.81, 112, teev + 3.81)
s.junction(112, teev + 3.81)
# vol wiper -> V2B second-stage grid
s.wire(112, teev + 3.81, 112, YV)
t2b = s.triode("V2B", "12AX7", 118, YV, unit=1)
s.wire(112, YV, t2b["g"][0], YV)
s.plate_load("RLV2", "100k", t2b["p"], "B+4")
s.wire(118, YV + 7.62, 118, YV + 9)
# Cathode network [A] — drawn HERE, once, and carrying V1B's current too: the
# label stub is the drawing's boxed [A], not a second network. It leaves to the
# left, clear of the network's own lettering.
s.shunt_rc("RKV2", "820", "CKV2", "25u", 118, YV + 9)
s.junction(118, YV + 9)
s.wire(118, YV + 9, 108, YV + 9)
s.glabel("KA", 108, YV + 9, 180)
# V2B plate -> CCV2 0.02u -> reverb send (to reverb driver grid, down to block C)
teeb = YV - 7.62 - 3.48
s.wire(118, teeb, 126, teeb)
s.junction(118, teeb)
cl, cr = s.series_h("C", "CCV2", ".02u", 130, teeb)
s.wire(126, teeb, cl, teeb)
s.wire(cr, teeb, 138, teeb)
s.glabel("RVSEND", 138, teeb, 0)

# ============================ REVERB + TREMOLO BLOCK (third row) ======
YR = 152
s.text("Reverb driver / recovery / mixer", 60, 138, 1.6)
# reverb send coupling CRS 500p into paralleled 12AT7 driver grid
s.glabel("RVSEND", 40, YR, 180)
rl, rr = s.series_h("C", "CRS", "500p", 50, YR)
s.wire(40, YR, rl, YR)
s.wire(rr, YR, 60, YR)
s.junction(60, YR)
# V4A + V4B paralleled reverb driver
t4a = s.triode("V4A", "12AT7", 72, YR)
t4b = s.triode("V4B", "12AT7", 72, YR + 22)
s.wire(60, YR, t4a["g"][0], YR)
s.wire(60, YR, 60, YR + 22)                   # the paralleled grid bus
s.wire(60, YR + 22, t4b["g"][0], YR + 22)
# The 1 MOhm leak hangs off the FOOT of the grid bus. Drawn on the bus itself
# the bus ran through the resistor body and out its far pin, shorting the leak
# out and tying both driver grids to ground.
s.junction(60, YR + 22)
s.wire(60, YR + 22, 52, YR + 22)
s.sym("R", "RGRD", "1M", 52, YR + 25.81, lx=-9.4)
s.gnd(52, YR + 29.62)
# plates tied
s.wire(72, YR - 7.62, 72, YR - 10)
s.wire(72, YR + 22 - 7.62, 72, YR + 22 - 10)
s.wire(72, YR - 10, 82, YR - 10)
s.wire(72, YR + 12, 82, YR + 12)
s.wire(82, YR - 10, 82, YR + 12)
s.junction(82, YR - 10)
# shared cathode RKRD 2.2k || CKRD 25u — tied below V4B, clear of both tubes
cy = YR + 33                                   # common cathode node, below V4B
s.wire(72, YR + 7.62, 64, YR + 7.62)           # V4A K left, then down the gap (x=64)
s.wire(64, YR + 7.62, 64, cy)
s.wire(64, cy, 72, cy)
s.wire(72, YR + 22 + 7.62, 72, cy)             # V4B K straight down to node
s.junction(72, cy)
s.shunt_rc("RKRD", "2.2k", "CKRD", "25u", 72, cy)
# reverb transformer T4 (driver -> tank)
s.sym("OT_SE", "T4", "125A20B", 96, YR - 4)
s.wire(82, YR - 10, 87.11, YR - 10)
s.wire(87.11, YR - 10, 87.11, YR - 6.54)      # plates -> PRI_P
s.wire(87.11, YR - 1.46, 87.11, YR + 2)
s.glabel("B+2", 87.11, YR + 2, 90)            # PRI_B -> B+2: C-FD runs TR4's B+ lead to box [B], the post-choke node
s.wire(104.89, YR - 6.54, 110, YR - 6.54)
s.wire(110, YR - 6.54, 110, YR - 16)
s.glabel("REVERB TANK", 110, YR - 16, 90)
s.wire(104.89, YR - 1.46, 110, YR - 1.46)
s.gnd(110, YR - 1.46)

# reverb recovery V3B: the tank return lands ON the grid, and RGR1 220k is the
# grid's return to ground — the C-FD sheet draws the tank plug, the 220k to
# ground and the reverb-pedal switch all on the grid node (the layout mounts
# the 220k at the pedal jack). RLR1 100k -> B+4; RKR1 820 || CKR1 is the shared
# [E] network, carrying the mix driver V3A's current too.
s.glabel("TANK RET", 118, YR - 6, 180)
s.wire(118, YR - 6, 138, YR - 6)
s.junction(126, YR - 6)
s.sym("R", "RGR1", "220k", 126, YR - 6 + 3.81)
s.gnd(126, YR - 6 + 7.62)
s.wire(138, YR - 6, 138, YR)
t3b = s.triode("V3B", "12AX7", 148, YR)
s.wire(138, YR, t3b["g"][0], YR)
s.plate_load("RLR1", "100k", t3b["p"], "B+4")
s.wire(148, YR + 7.62, 148, YR + 9)
s.shunt_rc("RKR1", "820", "CKR1", "25u", 148, YR + 9)
s.junction(148, YR + 9)
s.wire(148, YR + 9, 140, YR + 9)
s.glabel("KE", 140, YR + 9, 180)
# recovery plate -> CCR1 0.003u -> reverb level pot VRREV 100k -> RMR 470k mixer
teer = YR - 7.62 - 3.48
s.wire(148, teer, 156, teer)
s.junction(148, teer)
cl, cr = s.series_h("C", "CCR1", ".003u", 160, teer)
s.wire(156, teer, cl, teer)
s.wire(cr, teer, 168, teer)
s.sym("POT", "VRREV", "100k rev", 168, teer + 3.81)
s.gnd(168, teer + 7.62)
s.wire(173.08, teer + 3.81, 178, teer + 3.81)  # reverb wiper -> mix
ml2, mr2 = s.series_h("R", "RMR", "470k", 182, teer + 3.81)
s.wire(178, teer + 3.81, ml2, teer + 3.81)
s.wire(mr2, teer + 3.81, 190, teer + 3.81)
s.wire(190, teer + 3.81, 190, YR + 12)
s.glabel("MIXG", 190, YR + 12, 0)             # dry+reverb mix -> mix-driver grid

# mix driver V3A: its grid is the mix node. The reverb arrives through RMR 470k
# (label MIXG), the dry signal from the vibrato channel's .02 coupler (the
# RVSEND net, which also feeds the reverb send) through RGD1 3.3M with CBD1 10p
# across it, and RGD2 220k is the grid's return to ground — as the C-FD sheet
# draws it: the 3.3M is in series, not a grid leak. RLD1 100k -> B+4. Its
# cathode has NO resistor: the drawing boxes the pin [E] and returns it to the
# 820 Ohm / 25 uF drawn at V3B, so the label is the connection.
YM = YR + 22
# The label must TOUCH the grid lead: set 4 mm short of it (x=196 against a
# wire starting at 200) the reverb mix RMR and the photocell drew on a net of
# their own, and the mix driver's grid on another — a break no netlist gate
# sees, because both parts sit in the abstracted mix network.
s.glabel("MIXG", 196, YM, 180)
s.wire(196, YM, 204, YM)
s.junction(200, YM)
s.junction(204, YM)
s.sym("R", "RGD2", "220k", 204, YM + 3.81, lx=2.6)   # grid return to ground
s.gnd(204, YM + 7.62)
# RGD1 3.3M || CBD1 10p, grid node -> RVSEND (the .02's far side), hung below-left
s.wire(200, YM, 200, YM + 17)
rl, rr = s.series_h("R", "RGD1", "3.3M", 192, YM + 11)
s.wire(200, YM + 11, rr, YM + 11)
s.wire(rl, YM + 11, 184, YM + 11)
cl, cr = s.series_h("C", "CBD1", "10p", 192, YM + 17)
s.wire(200, YM + 17, cr, YM + 17)
s.wire(cl, YM + 17, 184, YM + 17)
s.wire(184, YM + 11, 184, YM + 17)
s.junction(184, YM + 11)
s.junction(200, YM + 11)
s.glabel("RVSEND", 184, YM + 11, 180)
t3a = s.triode("V3A", "12AX7", 216, YM)
s.wire(204, YM, t3a["g"][0], YM)
s.plate_load("RLD1", "100k", t3a["p"], "B+4")
s.wire(216, YM + 7.62, 216, YM + 11)
s.glabel("KE", 216, YM + 11, 270)
# mix-driver plate -> CCD1 0.1u -> RMD1 220k -> the PI-grid bus (PIG): the mix
# node the Normal channel's RMN2 lands on too, coupled into the PI's hot grid by
# CPIA 0.001u. The C-FD sheet letters this coupler .1 and puts the 220k between
# it and the node.
teem = YM - 7.62 - 3.48
s.wire(216, teem, 222, teem)
s.junction(216, teem)
cl, cr = s.series_h("C", "CCD1", ".1u", 226, teem)
s.wire(222, teem, cl, teem)
s.wire(cr, teem, 232, teem)
# the node between the .1 and the 220k is the tremolo's shunt point: Intensity's
# top lands here (TREM), and the photocell pulls it toward ground
s.junction(231, teem)
s.wire(231, teem, 231, teem + 6)
s.glabel("TREM", 231, teem + 6, 270)
ml, mr = s.series_h("R", "RMD1", "220k", 236, teem)
s.wire(232, teem, ml, teem)
s.wire(mr, teem, 242, teem)
s.wire(242, teem, 242, YM - 20)
s.glabel("PIG", 242, YM - 20, 0)

# ============================ TREMOLO (V5, excluded) =================
# As the C-FD sheet draws it. V5A is a phase-shift oscillator: its plate feeds a
# .02 / .01 / .01 ladder back to its own grid; the ladder's middle node is tuned
# to ground through the Speed rheostat and a 100k; its outer node and the grid
# each reach the vibrato-pedal node through a 1M, and a 2.2M returns that node
# to the raw negative bias supply (the footswitch grounds it and stops the
# oscillation). V5B's grid
# is DC-coupled to the ladder's outer node; its plate (+345 V) is fed from
# +415 V through a 10M, and through the neon lamp and a 100k in series, so the
# lamp flashes with the oscillation. The photocell sits in the Intensity
# control's wiper, and Intensity's top takes the mix output (TREM, the node
# between the mix driver's .1 coupler and its 220k): each flash shunts that
# node toward ground. A running oscillator has no static operating point, so V5
# is excluded from the DC netlist and none of this wiring is DC-checked.
YT = 226
s.caption('Tremolo (V5) + optocoupler — a running oscillator, excluded from the DC netlist', 86, 196, 1.4)
# pedal node (x=21): the footswitch above, the 2.2M to the raw bias supply below
s.glabel("VIB PEDAL", 21, 200, 90)
s.wire(21, 200, 21, YT)
s.junction(21, 204)
s.junction(21, YT)
s.sym("R", "RTOG", "2.2M", 21, YT + 3.81, lx=-9.4)
s.glabel("BIAS RAW", 21, YT + 7.62, 270)
# RTOG2 1M: pedal node -> the ladder's outer node (36, 204)
rl, rr = s.series_h("R", "RTOG2", "1M", 28.5, 204)
s.wire(21, 204, rl, 204)
s.wire(rr, 204, 36, 204)
s.junction(36, 204)
# RTOG3 1M: pedal node -> the oscillator grid node (36, YT)
rl, rr = s.series_h("R", "RTOG3", "1M", 28.5, YT)
s.wire(21, YT, rl, YT)
s.wire(rr, YT, 36, YT)
s.junction(36, YT)
# CTO1 .01: outer node -> grid
s.sym("C", "CTO1", ".01u", 36, 215, lx=2.6)
s.wire(36, 204, 36, 211.19)
s.wire(36, 218.81, 36, YT)
# the outer node drives V5B's grid, by label
s.wire(36, 204, 36, 200)
s.glabel("LFO", 36, 200, 90)
# CTO2 .01: outer node -> middle node (52, 204)
cl, cr = s.series_h("C", "CTO2", ".01u", 44, 204)
s.wire(36, 204, cl, 204)
s.wire(cr, 204, 52, 204)
s.junction(52, 204)
# the middle node goes to the Speed rheostat, by label
s.wire(52, 204, 52, 200)
s.glabel("SPEED", 52, 200, 90)
# V5A oscillator: 220k plate load from +415 V ([B])
# Sections per the factory layout page: the +270 V oscillator plate is pin 1
# (+2.1 V on pin 3), the +345 V lamp-driver plate pin 6 — V5A unit 2, V5B unit 1.
t5a = s.triode("V5A", "12AX7", 60, YT, unit=2)
s.wire(36, YT, t5a["g"][0], YT)
s.plate_load("RTO2", "220k", t5a["p"], "B+2")
tee5 = YT - 7.62 - 3.48
# CTO3 .02: middle node -> the oscillator plate
s.sym("C", "CTO3", ".02u", 52, 207.81, lx=-9.4)
s.wire(52, 211.62, 52, tee5)
s.wire(52, tee5, 60, tee5)
s.junction(60, tee5)
# oscillator cathode: 2.7k || 25u (+2.1 V on the chart)
s.wire(60, YT + 7.62, 60, YT + 9)
s.shunt_rc("RKTO1", "2.7k", "CKTO1", "25u", 60, YT + 9, dx=-7.62)
# V5B lamp driver: grid on the ladder, plate fed through the 10M and the lamp
s.glabel("LFO", 86, YT, 180)
t5b = s.triode("V5B", "12AX7", 100, YT, unit=1)
s.wire(86, YT, t5b["g"][0], YT)
s.plate_load("RTO10", "10M", t5b["p"], "B+2")
teeL = YT - 7.62 - 3.48
s.junction(100, teeL)
s.wire(100, YT + 7.62, 100, YT + 9)
s.shunt_rc("RKTO2", "100k", "CKTO2", "25u", 100, YT + 9)
# optocoupler: the lamp between V5B's plate and RLAMP 100k from +415 V; the
# photocell from Intensity's wiper to ground
op = s.opto("OPTO", "roach", 134, 210)
s.wire(100, teeL, 122, teeL)
s.wire(122, teeL, 122, op["l2"][1])
s.wire(122, op["l2"][1], op["l2"][0], op["l2"][1])
s.wire(op["l1"][0], op["l1"][1], 118, op["l1"][1])
s.sym("R", "RLAMP", "100k", 118, op["l1"][1] - 3.81, lx=2.6)
s.glabel("B+2", 118, op["l1"][1] - 7.62, 90)
s.wire(op["p2"][0], op["p2"][1], op["p2"][0], op["p2"][1] + 3.5)
s.gnd(op["p2"][0], op["p2"][1] + 3.5)
# Intensity 50K-RA, mirrored so its wiper faces the photocell: top (the
# clockwise end) takes the mix output, wiper to the photocell, bottom to ground
s.sym("POT", "VRINT", "50k int", 152, 212, mirror="y", lx=4.4, ly=-2.0)
s.wire(op["p1"][0], op["p1"][1], 143.5, op["p1"][1])
s.wire(143.5, op["p1"][1], 143.5, 212)
s.wire(143.5, 212, 146.92, 212)
s.wire(152, 208.19, 152, 204)
s.glabel("TREM", 152, 204, 90)
s.gnd(152, 215.81)
# Speed: a 3M rheostat from the ladder's middle node, then 100k to ground
s.glabel("SPEED", 162, 206, 180)
s.wire(162, 206, 168, 206)
s.sym("POT", "VRSPD", "3M speed", 168, 209.81, lx=6.6, ly=-1.0)
s.wire(173.08, 209.81, 173.08, 213.62)
s.wire(173.08, 213.62, 168, 213.62)
s.junction(168, 213.62)
s.sym("R", "RTO1", "100k", 168, 217.43, lx=2.6)
s.gnd(168, 221.24)

# ============================ PHASE INVERTER (LTP) ===================
XPI = 258
YPH = 100  # hot
YPB = 132  # cold
s.text("Long-tailed-pair phase inverter", 244, 70, 1.6)
# hot grid input from PIG (the mix node) through CPIA 0.001u. The coupler sits
# LEFT of the RGPA riser (x=236) and its lead starts AT the label: drawn with the
# label at x=232 and the wire from x=236, the label touched nothing and CPIA's
# left pin tapped the RGPA riser, so the coupler sat with both ends on the hot
# grid and the mix node never reached the inverter.
s.glabel("PIG", 218, YPH, 180)
cl, cr = s.series_h("C", "CPIA", ".001u", 226, YPH)
s.wire(218, YPH, cl, YPH)
s.wire(cr, YPH, XPI - 7.62, YPH)
# Sections per the factory layout page: the +170 V (82k, hot) plate is pin 1 and
# the +180 V (100k, cold) plate pin 6, with +77 V on the joined cathodes — so the
# .001-fed hot half V6A is unit 2 and the cold half V6B unit 1.
t6a = s.triode("V6A", "12AT7", XPI, YPH, unit=2)
t6b = s.triode("V6B", "12AT7", XPI, YPB, unit=1)
s.plate_load("RLPA", "82k 5%", t6a["p"], "B+3")
s.plate_load("RLPB", "100k 5%", t6b["p"], "B+3")
# Shared tail. The cold half's lead is taken from V6B's CATHODE (YPB + 7.62)
# and routed UNDER the bottle: it drops the common lane to x=244 at y=128, clear
# of the cold grid's own horizontals, and comes back up into the cathode pin.
# Until 2026-09-02 it was drawn from YPB - 7.62, which on an upright cx:TRIODE is
# the PLATE: RTAIL sat on V6B's plate node beside V6A's cathode, C2 with it, and
# V6B's cathode floated.
JY = 116
s.wire(XPI, YPH + 7.62, XPI, YPH + 10)
s.wire(XPI, YPH + 10, 250, YPH + 10)
s.wire(250, YPH + 10, 250, 124)                # cathode common (x=250)
s.wire(250, 124, 244, 124)
s.wire(244, 124, 244, 146)
s.wire(244, 146, XPI, 146)
s.wire(XPI, 146, XPI, YPB + 7.62)
s.junction(250, JY)
tl, tr = s.series_h("R", "RTAIL", "470", 244.5, JY)   # 240.69..248.31
s.wire(250, JY, tr, JY)
s.wire(239, JY, tl, JY)
s.wire(228, JY, 239, JY)                        # tail-junction rail (y=116)
s.junction(232, JY)
s.junction(236, JY)
# RT2 22k tail -> the feedback node (x=232). C-FD returns the tail to the
# 820/47 junction, not to ground: its foot drops onto CPIB's far-side wire.
s.sym("R", "RT2", "22k", 232, JY + 3.81)
s.wire(232, JY + 7.62, 232, YPB)
s.junction(232, YPB)
# hot grid leak RGPA (x=236) up to the hot grid via a y=98 detour clear of CPIA
s.sym("R", "RGPA", "1M", 236, JY - 8, lx=-9.4)  # pins 104.19 / 111.81
s.wire(236, 111.81, 236, JY)
s.wire(236, 104.19, 236, YPH - 2)
s.wire(236, YPH - 2, 250.38, YPH - 2)
s.wire(250.38, YPH - 2, 250.38, YPH)
s.junction(250.38, YPH)
# cold grid leak RGPB (x=228) down to the cold grid via a y=134 detour
s.sym("R", "RGPB", "1M", 228, JY + 8, lx=-9.4)  # pins 120.19 / 127.81
s.wire(228, 120.19, 228, JY)
s.wire(228, 127.81, 228, YPB + 2)
s.wire(228, YPB + 2, 250.38, YPB + 2)
s.wire(250.38, YPB + 2, 250.38, YPB)
s.junction(250.38, YPB)
# CPIB 0.1u/200 cold grid -> NFB node (AC ground)
cbl, cbr = s.series_h("C", "CPIB", ".1u", 238, YPB)   # 234.19..241.81
s.wire(250.38, YPB, cbr, YPB)
s.junction(250.38, YPB)
s.wire(cbl, YPB, 224, YPB)
# NFB from speaker: SPKR -> RNFB 820 -> the feedback node (CPIB's far side,
# the tail's foot); RNF2 47 to gnd
s.glabel("SPKR", XPI - 60, YPB + 12, 180)
nl, nr = s.series_h("R", "RNFB", "820", XPI - 50, YPB + 12)
s.wire(XPI - 60, YPB + 12, nl, YPB + 12)
# The feedback return rises on its OWN column: run up the RNF2 column it was
# drawn straight through the 47 Ohm's body, which prints a resistor with a wire
# ruled through it.
s.wire(nr, YPB + 12, XPI - 40, YPB + 12)
s.wire(XPI - 40, YPB + 12, XPI - 40, YPB)
s.wire(XPI - 40, YPB, XPI - 34, YPB)
s.junction(XPI - 34, YPB)
s.sym("R", "RNF2", "47", XPI - 34, YPB + 3.81, lx=2.6, ly=3.2)
s.gnd(XPI - 34, YPB + 7.62)

# ============================ OUTPUT couplers + 6V6 ==================
# PI plates -> C1/C2 0.1u -> 6V6 grids
teea = YPH - 7.62 - 3.48
s.wire(XPI, teea, XPI + 10, teea)
s.junction(XPI, teea)
al, ar = s.series_h("C", "C1", ".1u", XPI + 16, teea)
s.wire(XPI + 10, teea, al, teea)
s.wire(ar, teea, XPI + 26, teea)
s.wire(XPI + 26, teea, XPI + 26, 92)
teec = YPB - 7.62 - 3.48
s.wire(XPI, teec, XPI + 10, teec)
s.junction(XPI, teec)
kl, kr = s.series_h("C", "C2", ".1u", XPI + 16, teec)
s.wire(XPI + 10, teec, kl, teec)
s.wire(kr, teec, XPI + 26, teec)
s.wire(XPI + 26, teec, XPI + 26, 140)

XO = 320
# Each 6V6 grid takes a 1500 stopper from the leak/coupler node: the C-FD
# schematic letters "1500" in both grid leads, and the layout mounts one on each
# 6V6 socket, pin 5 to the pin-1 tie lug. DC-transparent (sch_map series_bridge).
for y, vref, glref, sref, stref, gnode in [(92, "V7", "RGL1", "RS1", "R7s", XPI + 26),
                                           (140, "V8", "RGL2", "RS2", "R8s", XPI + 26)]:
    stl, str_ = s.series_h("R", stref, "1.5k", 300, y)
    s.wire(gnode, y, stl, y)
    s.wire(str_, y, XO - 7.62, y)
    p = s.pentode(vref, "6V6GT", XO, y)
    s.junction(gnode, y)
    s.sym("R", glref, "220k", gnode, y + 3.81)
    s.wire(gnode, y + 7.62, gnode, y + 10.16)
    s.glabel("-35V", gnode, y + 10.16, 270)
    # screen -> RS 470 1W -> B+2
    s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 2, p["g2"][1])
    sl2, sr2 = s.series_h("R", sref, "470 1W", p["g2"][0] + 5.81, p["g2"][1])
    s.wire(sr2, p["g2"][1], p["g2"][0] + 11.5, p["g2"][1])
    s.glabel("B+2", p["g2"][0] + 11.5, p["g2"][1], 0)
    s.gnd(XO, p["k"][1])

# output transformer T3
s.sym("OT_PP", "T3", "125A1A", 352, 116)
s.wire(XO, 84.38, XO, 80)
s.wire(XO, 80, 343.11, 80)
s.wire(343.11, 80, 343.11, 110.92)     # V7 plate -> PRI_A
s.wire(XO, 132.38, XO, 128)
s.wire(XO, 128, 338, 128)
s.wire(338, 128, 338, 121.08)
s.wire(338, 121.08, 343.11, 121.08)    # V8 plate -> PRI_B
s.wire(343.11, 116, 340.57, 116)
s.wire(340.57, 116, 340.57, 113)
s.glabel("B+1", 340.57, 113, 90)       # centre tap
s.wire(360.89, 113.46, 363.43, 113.46)
s.glabel("SPKR", 363.43, 113.46, 0)
s.wire(360.89, 118.54, 363.43, 118.54)
s.glabel("GND", 363.43, 118.54, 0)

# ============================ POWER SUPPLY (bottom) ==================
YPW = 250
s.note('Power supply: PT 125P23B 330-0-330 (125P33A on the export model), GZ34 full-wave, choke 125C3A. The standby switch sits between C10 and the output transformer centre tap.')
pt = s.pt("T1", "125P23B", 40, YPW, tap=True)   # pin 6 = the bias tap (see BIAS SUPPLY)
s.wire(pt["tap"][0], pt["tap"][1], pt["tap"][0] + 2, pt["tap"][1])
s.glabel("HT_TAP", pt["tap"][0] + 2, pt["tap"][1], 0)
s.wire(pt["pri1"][0], pt["pri1"][1], pt["pri1"][0] - 4, pt["pri1"][1])
s.glabel("MAINS", pt["pri1"][0] - 4, pt["pri1"][1], 180)
s.wire(pt["pri2"][0], pt["pri2"][1], pt["pri2"][0] - 4, pt["pri2"][1])
s.glabel("MAINS N", pt["pri2"][0] - 4, pt["pri2"][1], 180)
# HT -> GZ34 plates
s.wire(pt["ht_a"][0], pt["ht_a"][1], pt["ht_a"][0] + 4, pt["ht_a"][1])
s.glabel("HT_A", pt["ht_a"][0] + 4, pt["ht_a"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], pt["ht_b"][0] + 4, pt["ht_b"][1])
s.glabel("HT_B", pt["ht_b"][0] + 4, pt["ht_b"][1], 0)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], pt["ht_ct"][0] + 4, pt["ht_ct"][1])
s.gnd(pt["ht_ct"][0] + 4, pt["ht_ct"][1])
# GZ34 rectifier
s.glabel("HT_A", 74, YPW - 12, 90)
s.wire(74, YPW - 12, 74, YPW - 9.5)
va = s.diode_tube("V9A", "GZ34", 74, YPW - 1.88, lx=-11.4)
s.glabel("HT_B", 86, YPW - 12, 90)
s.wire(86, YPW - 12, 86, YPW - 9.5)
vb = s.diode_tube("V9B", "GZ34", 86, YPW - 1.88, lx=6.0)
s.wire(74, YPW + 5.74, 74, YPW + 8)
s.wire(86, YPW + 5.74, 86, YPW + 8)
s.wire(74, YPW + 8, 100, YPW + 8)
s.junction(86, YPW + 8)
# reservoir C10 -> B+1
s.junction(90, YPW + 8)
s.sym("C", "C10", "16u", 90, YPW + 11.81)
s.gnd(90, YPW + 11.81 + 3.81)
s.glabel("B+1", 100, YPW + 8, 0)
s.wire(100, YPW + 8, 103, YPW + 8)
# choke T2 -> B+2 node (screens) with C11
s.sym("CHOKE", "T2", "125C3A", 110.62, YPW + 8, lx=-4.0, ly=-6.4)
s.wire(118.24, YPW + 8, 128, YPW + 8)
s.junction(122, YPW + 8)
s.glabel("B+2", 122, YPW + 5.46, 90)
s.wire(122, YPW + 5.46, 122, YPW + 8)
s.junction(126, YPW + 8)
s.sym("C", "C11", "16u", 126, YPW + 11.81)
s.gnd(126, YPW + 11.81 + 3.81)
# RD1 10k -> B+3 node C12
l, r = s.series_h("R", "RD1", "10k", 132, YPW + 8)
s.wire(128, YPW + 8, l, YPW + 8)
s.wire(r, YPW + 8, 146, YPW + 8)
s.junction(140, YPW + 8)
s.glabel("B+3", 140, YPW + 5.46, 90)
s.wire(140, YPW + 5.46, 140, YPW + 8)
s.junction(144, YPW + 8)
s.sym("C", "C12", "16u", 144, YPW + 11.81)
s.gnd(144, YPW + 11.81 + 3.81)
# RD2 10k -> B+4 node C13
l, r = s.series_h("R", "RD2", "10k", 150, YPW + 8)
s.wire(146, YPW + 8, l, YPW + 8)
s.wire(r, YPW + 8, 164, YPW + 8)
s.junction(158, YPW + 8)
s.glabel("B+4", 158, YPW + 5.46, 90)
s.wire(158, YPW + 5.46, 158, YPW + 8)
s.sym("C", "C13", "16u", 164, YPW + 11.81)
s.gnd(164, YPW + 11.81 + 3.81)

# ============================ BIAS SUPPLY ===========================
YB = YPW - 6
s.text("Bias supply, from its own tap on the HT winding, to -35 V (25u 50 V, + to ground; 10k-L divider)", 190, 229, 1.3)
# C-FD order: the tap (the layout's RED-WHITE lead, between one HT end and the
# centre tap), then the 470 1W, then the diode, cathode toward the 470.
s.glabel("HT_TAP", 190, YB, 180)
l, r = s.series_h("R", "RBIAS", "470 1W", 197, YB)
s.wire(190, YB, l, YB)
s.wire(r, YB, 203.92, YB)
s.sym("DIODE_SS", "DBIAS", "Si", 209, YB, lx=-2.0, ly=-5.4, rot=180, label_rot=0)
s.wire(214.08, YB, 224, YB)
s.junction(218, YB)
s.sym("C", "CB1", "25u", 218, YB + 3.81)
s.gnd(218, YB + 7.62)
# One filter cap: the C-FD sheet letters it "-25 / +50" (25 µF, 50 V) on a single
# symbol, and the layout's bias sub-box draws one can, "25 50". Until 2026-10-03
# this sheet split that pair into a 25u and a phantom 50u.
# Bias divider, as the C-FD sheet draws it: the 10K-L control runs from the raw
# supply (the rectifier / 470 / 25u node) to RBAL 10k, which returns to
# ground, and the -35 V line is the control's WIPER. The raw end is labelled
# BIAS RAW. The sheet used to draw the control as a rheostat in series with
# RBAL and take -35 V off RBAL's far end, with no path to ground.
s.wire(224, YB, 230.19, YB)
s.sym("POT", "VRBAL", "10k bal", 234, YB, rot=90, lx=-3.2, ly=6.4)
s.wire(234, YB - 5.08, 234, YB - 8)
s.wire(234, YB - 8, 254, YB - 8)
s.glabel("-35V", 254, YB - 8, 0)
l, r = s.series_h("R", "RBAL", "10k", 244, YB)
s.wire(237.81, YB, l, YB)
s.wire(r, YB, 252, YB)
s.gnd(252, YB)
s.junction(227, YB)
s.wire(227, YB, 227, YB - 6)
s.glabel("BIAS RAW", 227, YB - 6, 90)

# ============================ DEATH CAP =============================
s.note('CDEATH hangs from the pole of the ground switch, which joins it to either mains lead ahead of the AC switch and the fuse. Modern builds leave it out.')
s.glabel("GND SW POLE", 190, YB + 16, 180)
s.wire(190, YB + 16, 194.19, YB + 16)
s.sym("C", "CDEATH", ".047u", 198, YB + 16, rot=90, lx=-3.2, ly=-6.2)
s.wire(201.81, YB + 16, 206, YB + 16)
s.gnd(206, YB + 16)

s.write(OUT)
print(f"wrote {OUT}")
