#!/usr/bin/env python3
"""Generate amps/aa764-vibro/schematic.kicad_sch from the stage-template library.

Values per the published "VIBRO-CHAMP AMP AA764" drawing (see amps/aa764-vibro/
meta.yaml). The audio path (input jacks, V1A, tone stack, volume, V1B and its
feedback divider, the 0.02 uF coupler and the 6V6GT output stage) duplicates
amps/aa764 component-for-component -- same designators, same values, same
topology -- so this half of the sheet mirrors pipeline/draw_aa764.py exactly.
What is added is a second, dedicated 12AX7 (V4) running the tremolo. V4A
(pins 1-3) is an RC phase-shift oscillator, drawn as the sheet draws it:
plate -> .02 -> Speed node (Speed R24 + 100k to ground) -> .01 -> pedal node
(1M to the cathode; the Vibrato Pedal jack J1) -> .01 -> grid (1M to ground),
cathode 4700 || 25 uF. V4B (pins 6-8) is a cathode follower direct-coupled
from V4A's plate; its cathode feeds the Intensity control's WIPER through 68k,
one end of that pot is grounded, and the other goes straight to V1B's cathode
(K1B). V4 has no static DC operating point (a running oscillator) and is
excluded from netlist.cir; see notes.md and amps/ab763's V5, the same
category of exclusion.

Redrawn from circuit facts -- never a trace of a factory drawing. Rails:
B+1 = +355 (reservoir, output-transformer primary feed), B+2 = +340 (6V6
screen; also V4A's 470k plate load and V4B's plate, tied straight to this
node with no plate resistor), B+3 = +320 (both audio 12AX7 plate loads). The 6.3 V heater
winding, its grounded return leg, the pilot lamp, the AC switch and the mains
fuse are an annotation layer and are not drawn here -- see netlist.cir,
notes.md and layout.yaml.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "aa764-vibro" / "schematic.kicad_sch"
s = Sch()

# ============================ TITLE ==================================
s.note("Heaters (6.3 V, one leg grounded), pilot lamp, AC switch, fuse and the input jacks' switching contacts omitted here — see the netlist, the circuit story and the board drawing. Rails: B+1 +355 · B+2 +340 screen · B+3 +320 preamp. Audio path is component-for-component the AA764 (below); the tremolo oscillator (V4, bottom) is new and excluded from the netlist — no static DC operating point.")
s.note('The factory drawing prints +200 V at V1B\'s plate and +1.5 V at its cathode. The tremolo feeds that cathode and the simulation leaves the tremolo out, so its figures are shown there instead. It draws no ground at the pedal jack; the one here is ours.')

# ============================ INPUT + V1A ============================
YH, YL, GB = 58.0, 66.0, 34.0          # high jack, low jack, grid bus
s.glabel("IN 1", 8, YH, 180)
s.glabel("IN 2", 8, YL, 180)
l, r = s.series_h("R", "R1", "68k", 22, YH)
s.wire(8, YH, l, YH)
s.wire(r, YH, GB, YH)
l, r = s.series_h("R", "R2", "68k", 22, YL)
s.wire(8, YL, l, YL)
s.wire(r, YL, GB, YL)
s.wire(GB, YH, GB, YL)
s.junction(GB, 62)
# R3 1M grid leak stands at JACK 1: tip node to ground, the jack side of the
# 68k stopper, as the factory sheet draws it (jack 1 tip -> 1 MEG -> ground,
# the 68k pair to the grid). Drawn upward off the IN 1 line: IN 2 runs 8 mm
# below it.
s.junction(11.1, YH)
s.sym("R", "R3", "1M", 11.1, YH - 3.81, lx=-6.8)
s.gnd(11.1, YH - 7.62, 90)

# The factory schematic prints its own pin numbers on this socket: the input
# stage's plate is pin 1 at +205 V and its cathode pin 3 at +1.6 V, so the input
# stage is the valve's unit 2 and the second stage its unit 1. It stays V1A —
# a Champ's input stage is not called "V1B".
v1a = s.triode("V1A", "12AX7", 46, 62, unit=2)  # p (46,54.38) g (38.38,62) k (46,69.62)
s.wire(GB, 62, v1a["g"][0], 62)
s.plate_load("R4", "100k", v1a["p"], "B+3")     # tee left at (46, 50.9)
s.wire(46, 69.62, 46, 71)
s.shunt_rc("R5", "1.5k", "C1", "25u", 46, 71)

# ============================ TONE STACK =============================
# Plate → 250 pF → treble pot; plate → 100 kΩ slope → node X; X → 0.1 µF to the
# treble/bass junction, X → 0.047 µF to the bass pot's lower end + 15 kΩ leg.
TEE, XN, TOP = 50.9, 72.0, 41.5                  # plate tee, slope-node x, treble-cap row
s.junction(46, TEE)
s.wire(46, TEE, 58, TEE)
s.wire(58, TOP, 58, 56)
s.junction(58, TEE)
l, r = s.series_h("C", "C2", "250pF", 70, TOP)
s.wire(58, TOP, l, TOP)
s.wire(r, TOP, 86, TOP)                          # → treble pot top (lug 1)
s.wire(86, TOP, 86, 48.38)
l, r = s.series_h("R", "R6", "100k", 64, 56)
s.wire(58, 56, l, 56)
s.wire(r, 56, XN, 56)
s.junction(XN, 56)
l, r = s.series_h("C", "C3", ".1u", 79, 56)
s.wire(XN, 56, l, 56)
s.wire(r, 56, 86, 56)                            # → treble lug 3 / bass lug 1
s.wire(XN, 56, XN, 63.62)
l, r = s.series_h("C", "C4", ".047u", 79, 63.62)
s.wire(XN, 63.62, l, 63.62)
s.wire(r, 63.62, 86, 63.62)                      # → bass pot lug 3
s.sym("POT", "VR2", "250k treb", 86, 52.19)      # lug1 (86,48.38) lug3 (86,56)
s.sym("POT", "VR3", "250k bass", 86, 59.81)      # lug1 (86,56)    lug3 (86,63.62)
s.junction(86, 56)
# bass wiper ties to its upper end, the classic blackface bass-control wiring
s.wire(91.08, 59.81, 94, 59.81)
s.wire(94, 59.81, 94, 56)
s.wire(94, 56, 86, 56)
s.wire(86, 63.62, 86, 66)
s.sym("R", "R7", "15k", 86, 69.81)               # bass leg to ground
s.gnd(86, 73.62)

# ============================ VOLUME + V1B ===========================
s.wire(91.08, 52.19, 105, 52.19)                 # treble wiper → volume top
s.sym("POT", "VR1", "1M vol", 105, 56)           # lug1 (105,52.19) lug3 (105,59.81)
s.wire(105, 59.81, 105, 63.62)
s.gnd(105, 63.62)
v1b = s.triode("V1B", "12AX7", 124, 70, unit=1)  # plate pin 6 at +200 V on the factory sheet
s.wire(110.08, 56, 113, 56)                      # volume wiper → V1B grid
s.wire(113, 56, 113, 70)
s.wire(113, 70, v1b["g"][0], 70)
s.plate_load("R8", "100k", v1b["p"], "B+3")      # tee at (124, 58.9)

# V1B cathode sits above the feedback divider: 1.5 kΩ (bypassed by 2 µF) down to
# node KFB, then 47 Ω to ground; the 2.7 kΩ feedback leg lands on KFB.
s.wire(124, 77.62, 124, 80)
s.sym("R", "R9", "1.5k", 124, 83.81)
s.sym("C", "C5", "2u", 132, 83.81)
s.wire(124, 80, 132, 80)
# K1B — the tremolo's Intensity control lands on this cathode with no
# capacitor in the path (see the tremolo block below).
s.junction(132, 80)
s.wire(132, 80, 136, 80)
s.glabel("K1B", 136, 80, 0)
s.wire(124, 87.62, 132, 87.62)
s.junction(124, 87.62)
s.sym("R", "R10", "47", 124, 91.43)
s.gnd(124, 95.24)
s.wire(112, 87.62, 124, 87.62)
s.sym("R", "R11", "2.7k", 112, 91.43)
s.glabel("SPKR", 112, 95.24, 270)

# ============================ 6V6GT OUTPUT ===========================
s.junction(124, 58.9)
s.wire(124, 58.9, 136, 58.9)
l, r = s.series_h("C", "C6", ".02u", 142, 58.9)
s.wire(136, 58.9, l, 58.9)
s.wire(r, 58.9, 150, 58.9)
s.wire(150, 58.9, 150, 70)
s.junction(150, 70)
s.sym("R", "R12", "220k", 150, 73.81)
s.gnd(150, 77.62)
v2 = s.pentode("V2", "6V6GT", 164, 70)           # p (164,61.745) g2 (171.62,68.73) k (164,76.985)
s.wire(150, 70, v2["g1"][0], 70)
s.wire(v2["g2"][0], v2["g2"][1], 180, v2["g2"][1])
s.glabel("B+2", 180, v2["g2"][1], 0)
s.wire(164, 76.985, 164, 80)
s.shunt_rc("R13", "470 1W", "C7", "25u", 164, 80)
s.junction(164, 80)
s.wire(164, 61.745, 164, 56)
s.sym("OT_SE", "T2", "125A35A", 204, 58.54)      # PRI_P (195.11,56) PRI_B (195.11,61.08)
s.wire(164, 56, 195.11, 56)
s.wire(195.11, 61.08, 191, 61.08)
s.wire(191, 61.08, 191, 64)
s.glabel("B+1", 191, 64, 270)
s.wire(212.89, 56, 217, 56)
s.glabel("SPKR", 217, 56, 0)
s.wire(212.89, 61.08, 217, 61.08)
s.glabel("GND", 217, 61.08, 0)

# ============================ TREMOLO (excluded) =====================
# As the sheet draws it. V4A (pins 1-3): phase-shift oscillator, plate ->
# .02 -> Speed node -> .01 -> pedal node -> .01 -> grid. V4B (pins 6-8):
# cathode follower direct-coupled from V4A's plate, its cathode into the
# Intensity control's wiper through 68k; the pot's far end lands on V1B's
# cathode (K1B). Dynamic, no static DC point (notes.md); excluded from
# netlist.cir, the same category of exclusion as amps/ab763's V5.
YT = 212
RAILY = 236                                    # phase-shift ladder rail
s.caption('Tremolo (V4) — phase-shift oscillator and cathode follower into Intensity; dynamic, DC point excluded from the netlist (see the circuit story)', 8, YT - 26, 1.4)

t4a = s.triode("V4A", "12AX7", 60, YT, unit=2)   # oscillator on pins 1-3
s.plate_load("R22", "470k", t4a["p"], "B+2")
PTEE = YT - 7.62 - 3.48                           # the oscillator's plate node
s.junction(60, PTEE)
s.wire(60, YT + 7.62, 60, YT + 10)
s.shunt_rc("R23", "4.7k", "C18", "25u", 60, YT + 10)
s.junction(60, YT + 10)
# ladder: plate -> .02 -> N2 (Speed) -> .01 -> N1 (pedal node) -> .01 -> grid
s.wire(60, PTEE, 74, PTEE)
cl, cr = s.series_h("C", "C16", ".02u", 84, PTEE)
s.wire(74, PTEE, cl, PTEE)
s.wire(cr, PTEE, 106, PTEE)                         # N2
s.wire(106, PTEE, 110.19, PTEE)
s.sym("POT", "R24", "3M-RA speed", 114, PTEE, rot=90, lx=-3.2, ly=6.4)
s.wire(117.81, PTEE, 122, PTEE)
s.wire(114, PTEE - 5.08, 117.81, PTEE - 5.08)       # rheostat: wiper to lug 3
s.wire(117.81, PTEE - 5.08, 117.81, PTEE)
s.junction(117.81, PTEE)
sl, sr = s.series_h("R", "R25", "100k", 128, PTEE)
s.wire(122, PTEE, sl, PTEE)
s.wire(sr, PTEE, 136, PTEE)
s.gnd(136, PTEE)
s.text("Speed", 110, PTEE - 8, 1.2)
s.wire(106, PTEE, 106, RAILY)
s.junction(106, PTEE)
cl, cr = s.series_h("C", "C15", ".01u", 97, RAILY)
s.wire(106, RAILY, cr, RAILY)
s.wire(cl, RAILY, 88, RAILY)                       # N1, the pedal node
s.junction(88, RAILY)
cl, cr = s.series_h("C", "C17", ".01u", 69, RAILY)
s.wire(88, RAILY, cr, RAILY)
s.wire(cl, RAILY, 48, RAILY)                       # oscillator grid
s.junction(48, RAILY)
s.wire(48, RAILY, 48, YT)
s.wire(48, YT, t4a["g"][0], YT)
s.sym("R", "R21", "1M", 48, RAILY + 3.81, lx=-8.4)   # grid -> ground
s.gnd(48, RAILY + 7.62)
s.sym("R", "R20", "1M", 88, 229)                   # pedal node -> cathode
s.wire(88, 232.81, 88, RAILY)
s.wire(88, 225.19, 88, YT + 10)
s.wire(88, YT + 10, 60, YT + 10)
# Vibrato Pedal jack on the pedal node: its footswitch grounds that node
s.wire(88, RAILY, 88, RAILY + 10)
j1 = s.jack("J1", "vibrato pedal", 96, RAILY + 12.54, lx=3.4, ly=-9.6)
s.wire(88, RAILY + 10, j1["tip"][0], RAILY + 10)
s.wire(*j1["sleeve"], 84, j1["sleeve"][1])
s.wire(84, RAILY + 18, 84, j1["sleeve"][1])
s.gnd(84, RAILY + 18)

# V4B: cathode follower, grid direct-coupled from the oscillator's plate node
t4b = s.triode("V4B", "12AX7", 24, YT, unit=1)    # follower on pins 6-8
s.wire(60, PTEE, 12, PTEE)
s.wire(12, PTEE, 12, YT)
s.wire(12, YT, t4b["g"][0], YT)
s.wire(24, YT - 7.62, 28, YT - 7.62)
s.glabel("B+2", 28, YT - 7.62, 0)                  # plate straight on B+2, no load
s.wire(24, YT + 7.62, 24, YT + 10)
s.sym("R", "R26", "68k", 24, YT + 13.81)           # cathode -> Intensity wiper
s.wire(24, YT + 17.62, 24, YT + 24)
s.sym("POT", "R27", "25k-RA int", 18.92, YT + 24, lx=-12.0, ly=4.0)   # wiper at (24, YT+24)
s.wire(18.92, YT + 27.81, 18.92, YT + 31)
s.gnd(18.92, YT + 31)
s.wire(18.92, YT + 20.19, 18.92, YT + 18)
s.glabel("K1B", 18.92, YT + 18, 90)                # far end -> V1B's cathode

# ============================ POWER SUPPLY ===========================
YPW = 150.0
s.note('Power supply — TR1 125P1B, 315-0-315 V, 5Y3GT full-wave, three 20 µF · 450 V sections')
pt = s.pt("T1", "125P1B", 34, YPW)
s.wire(pt["pri1"][0], pt["pri1"][1], pt["pri1"][0] - 4, pt["pri1"][1])
s.glabel("MAINS", pt["pri1"][0] - 4, pt["pri1"][1], 180)
s.wire(pt["pri2"][0], pt["pri2"][1], pt["pri2"][0] - 4, pt["pri2"][1])
s.glabel("MAINS N", pt["pri2"][0] - 4, pt["pri2"][1], 180)
s.wire(pt["ht_a"][0], pt["ht_a"][1], pt["ht_a"][0] + 4, pt["ht_a"][1])
s.glabel("HT_A", pt["ht_a"][0] + 4, pt["ht_a"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], pt["ht_b"][0] + 4, pt["ht_b"][1])
s.glabel("HT_B", pt["ht_b"][0] + 4, pt["ht_b"][1], 0)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], pt["ht_ct"][0] + 4, pt["ht_ct"][1])
s.gnd(pt["ht_ct"][0] + 4, pt["ht_ct"][1])

s.glabel("HT_A", 70, 138, 90)
s.wire(70, 138, 70, 140.5)
s.diode_tube("V3A", "5Y3GT", 70, 148.12, lx=-11.4)
s.glabel("HT_B", 82, 138, 90)
s.wire(82, 138, 82, 140.5)
s.diode_tube("V3B", "5Y3GT", 82, 148.12, lx=6.0)
s.wire(70, 155.74, 70, 158)
s.wire(82, 155.74, 82, 158)
s.wire(70, 158, 100, 158)
s.junction(82, 158)
s.junction(92, 158)
s.sym("C", "C8", "20u", 92, 161.81)
s.gnd(92, 165.62)
s.glabel("B+1", 100, 153, 90)
s.wire(100, 153, 100, 158)
s.junction(100, 158)
s.wire(100, 158, 106.19, 158)
s.series_h("R", "R14", "1k 1W", 110, 158)
s.wire(113.81, 158, 126, 158)
s.junction(120, 158)
s.glabel("B+2", 120, 153, 90)
s.wire(120, 153, 120, 158)
s.junction(124, 158)
s.sym("C", "C9", "20u", 124, 161.81)
s.gnd(124, 165.62)
s.wire(126, 158, 132.19, 158)
s.series_h("R", "R15", "10k 1W", 136, 158)
s.wire(139.81, 158, 150, 158)
s.junction(146, 158)
s.glabel("B+3", 146, 153, 90)
s.wire(146, 153, 146, 158)
s.sym("C", "C10", "20u", 150, 161.81)
s.gnd(150, 165.62)

# period line-to-chassis capacitor (not fitted in modern builds)
s.text("Period line-to-chassis capacitor (omitted in modern builds)", 170, 136, 1.3)
s.glabel("MAINS", 170, 145, 180)
s.wire(170, 145, 174.19, 145)
s.sym("C", "C11", ".047u 600V", 178, 145, rot=90, lx=-3.2, ly=-6.2)
s.wire(181.81, 145, 186, 145)
s.gnd(186, 145)

s.write(OUT)
print(f"wrote {OUT}")
