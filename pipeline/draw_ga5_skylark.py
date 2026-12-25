#!/usr/bin/env python3
"""Generate amps/ga5-skylark/schematic.kicad_sch from the stage-template library.

Values per Gibson's undated factory "GA-5" schematic and printed PARTS LIST —
see amps/ga5-skylark/meta.yaml. Signal flows left to right across the top row
(switched input jack J1 + open input jack J2, V1A first triode, linear volume
pot R5, V1B driver with 47 kΩ speaker negative feedback on its unbypassed
cathode, single-ended 6V6GT V2, and output transformer T2 #GA5-O); power supply
runs along the bottom (mains switch SW1, 1 A fuse F1, power transformer T1
#GA5P, 5Y3GT V3, and C7/R12/C6/R10/C5 filter chain).

Redrawn from circuit facts — never a trace of a factory drawing.

DESIGNATORS. Every passive and transformer keeps the factory sheet's own
sequential designator (R1–R12, C1–C7, T1, T2), including R5 for the 1 MΩ
linear volume potentiometer. The factory sheet letters the two 12AX7 halves V1
and V2, the 6V6 V3 and the 5Y3 V4; here the three physical sockets are V1
(V1A/V1B), V2 (6V6GT) and V3 (V3A/V3B, 5Y3GT). Input jacks J1/J2, fuse F1 and
switch SW1 carry sequential designators here because the factory sheet draws
them without reference letters.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = (Path(__file__).resolve().parent.parent / "amps" / "ga5-skylark"
       / "schematic.kicad_sch")
s = Sch()

# ============================ NOTES BAND =============================
# Put shorter notes last so they sit neatly beside the lower-right title block.
s.note("Passive and transformer designators (R1–R12, C1–C7, T1, T2) follow "
       "Gibson's factory \"GA-5\" schematic verbatim, including R5 for the "
       "1 MΩ linear-taper volume control. The factory sheet letters the two "
       "12AX7 halves V1 and V2, the 6V6 V3 (misprinted \"6V3\" in its voltage "
       "table) and the 5Y3 V4; here the three sockets are V1 (V1A/V1B), V2 "
       "and V3. The factory drawing prints no tube pin numbers: the pins here "
       "are the tubes' standard ones, and which 12AX7 half comes first is our "
       "choice.")
s.note("Inputs: J1 is a switched jack whose normalling contact grounds its "
       "tip when unplugged, giving V1A's grid a 47 kΩ DC return through R1 "
       "(no 1 MΩ grid leak is fitted). J2 is an open-circuit jack with no "
       "shunt contact. Gibson's sheet tells a lone player to use input 1.")
s.note("Power supply and voltages: B+1 is the 20 µF reservoir C7 (printed "
       "380 V at the 5Y3 cathode; 375 V at the 6V6 plate across T2 primary); "
       "B+2 is the 6V6 screen node C6 after R12 10 kΩ (printed 350 V); B+3 "
       "is the preamp rail C5 after R10 22 kΩ (not printed). Table prints "
       "165 V plate / 1.5 V cathode on both 12AX7 halves and 20 V at the 6V6 "
       "cathode, measured with an 11 MΩ VTVM.")
s.note("Heaters (\"HTRS\" winding + pilot lamp, no voltage or bulb type "
       "printed; one lead of the first triode's heater is drawn to ground), "
       "the 5Y3 filament winding and the 8 in 8 Ω speaker (SP1, "
       "Type 8J11) are omitted from the drawn symbols — see the parts list. "
       "The 5Y3 is directly heated and drawn as two diodes with one cathode.")
s.note("Mains: factory sheet shows a two-prong 117 V 50–60 Hz plug with SW1 "
       "(SPST) in one leg, F1 (1 A, type 3AG) in the other, a grounded shield "
       "in T1 (dashed, unlabelled), and no mains-to-chassis capacitor. Use grounded three-wire "
       "mains wiring on a modern build.")

# ============================ INPUTS + V1A ===========================
s.caption("First stage — half 12AX7 (factory V1)", 14, 58, 1.5)

JX = 22.0
# J1 (Input 1): switched jack (cx:JACK_SW), mirrored so pins face right.
# Tip -> R1 (47k) -> V1A grid. Sleeve and normalling contact -> GND.
j1 = s.jack_sw("J1", "1/4 in", JX, 94.54, mirror=True, lx=-11.2, ly=-1.0)
l, r = s.series_h("R", "R1", "47k", 44.0, 92.0)
s.wire(j1["tip"][0], 92.0, l, 92.0)
s.wire(r, 92.0, 56.0, 92.0)
# Sleeve and normalling shunt contact joined to ground
s.wire(j1["norm"][0], j1["norm"][1], 32.0, j1["norm"][1])
s.wire(j1["sleeve"][0], j1["sleeve"][1], 32.0, j1["sleeve"][1])
s.wire(32.0, j1["norm"][1], 32.0, 100.0)
s.junction(32.0, j1["sleeve"][1])
s.gnd(32.0, 100.0)

# J2 (Input 2): open-circuit jack (cx:JACK), mirrored so pins face right.
# Tip -> R2 (47k) -> V1A grid. Sleeve -> GND. No shunt contact.
j2 = s.jack("J2", "1/4 in", JX, 114.54, mirror=True, lx=-11.2, ly=-1.0)
l, r = s.series_h("R", "R2", "47k", 44.0, 112.0)
s.wire(j2["tip"][0], 112.0, l, 112.0)
s.wire(r, 112.0, 56.0, 112.0)
s.wire(j2["sleeve"][0], j2["sleeve"][1], 32.0, j2["sleeve"][1])
s.wire(32.0, j2["sleeve"][1], 32.0, 120.0)
s.gnd(32.0, 120.0)

# Grid bus joining R1 and R2 into V1A control grid
s.wire(56.0, 92.0, 56.0, 112.0)
s.junction(56.0, 98.0)

v1a = s.triode("V1A", "12AX7", 72.0, 98.0)
s.wire(56.0, 98.0, v1a["g"][0], 98.0)

# V1A cathode: R3 (2.2k) bypassed by C1 (20u)
s.wire(72.0, v1a["k"][1], 72.0, 110.0)
s.shunt_rc("R3", "2.2k", "C1", "20u", 72.0, 110.0)

# V1A plate: R4 (220k) up to B+3, tee to C2
TEE = 84.0
s.wire(72.0, v1a["p"][1], 72.0, TEE)
s.junction(72.0, TEE)
s.sym("R", "R4", "220k", 72.0, TEE - 3.81)
s.wire(72.0, TEE - 7.62, 72.0, 70.0)
s.glabel("B+3", 72.0, 70.0, 90)

# ============================ VOLUME (R5) ============================
s.caption("Volume — 1 MΩ linear", 96, 58, 1.5)
l, r = s.series_h("C", "C2", ".02u", 92.0, TEE)
s.wire(72.0, TEE, l, TEE)
s.wire(r, TEE, 112.0, TEE)
s.sym("POT", "R5", "1M lin", 112.0, 96.0, lx=-13.2, ly=1.2)
s.wire(112.0, TEE, 112.0, 92.19)
s.wire(112.0, 99.81, 112.0, 104.0)
s.gnd(112.0, 104.0)

# ============================ V1B + NFB ==============================
s.caption("Driver — other half (factory V2) + 47 kΩ NFB", 132, 58, 1.5)
v1b = s.triode("V1B", "12AX7", 136.0, 96.0)
s.wire(117.08, 96.0, v1b["g"][0], 96.0)

# V1B cathode: unbypassed R6 (2.2k) + NFB R7 (47k) from SPKR
s.wire(136.0, v1b["k"][1], 136.0, 110.0)
s.junction(136.0, 110.0)
s.sym("R", "R6", "2.2k", 136.0, 113.81)
s.gnd(136.0, 117.62)
s.wire(136.0, 110.0, 152.0, 110.0)
s.sym("R", "R7", "47k NFB", 152.0, 113.81)
s.wire(152.0, 117.62, 152.0, 122.0)
s.glabel("SPKR", 152.0, 122.0, 270)

# V1B plate: R8 (220k) up to B+3, tee to C3
s.wire(136.0, v1b["p"][1], 136.0, TEE)
s.junction(136.0, TEE)
s.sym("R", "R8", "220k", 136.0, TEE - 3.81)
s.wire(136.0, TEE - 7.62, 136.0, 70.0)
s.glabel("B+3", 136.0, 70.0, 90)

# ============================ 6V6 OUTPUT + OT ========================
s.caption("Output — single-ended 6V6GT (factory V3) into #GA5-O", 190, 58, 1.5)
l, r = s.series_h("C", "C3", ".02u", 160.0, TEE)
s.wire(136.0, TEE, l, TEE)
GX2 = 176.0
s.wire(r, TEE, GX2, TEE)
s.wire(GX2, TEE, GX2, 110.0)

v2 = s.pentode("V2", "6V6GT", 196.0, 96.0)
s.wire(GX2, v2["g1"][1], v2["g1"][0], v2["g1"][1])
s.junction(GX2, v2["g1"][1])
s.sym("R", "R9", "220k", GX2, 113.81)
s.gnd(GX2, 117.62)

# V2 cathode: R11 (470 1W) bypassed by C4 (20u)
s.wire(196.0, v2["k"][1], 196.0, 110.0)
s.shunt_rc("R11", "470 1W", "C4", "20u", 196.0, 110.0)

# V2 screen: B+2
s.wire(v2["g2"][0], v2["g2"][1], 210.0, v2["g2"][1])
s.glabel("B+2", 210.0, v2["g2"][1], 0)

# V2 plate -> T2 primary
t2 = s.ot_se("T2", "GA5-O", 244.0, 86.0)
s.wire(196.0, v2["p"][1], 196.0, t2["pri_p"][1])
s.wire(196.0, t2["pri_p"][1], t2["pri_p"][0], t2["pri_p"][1])
s.wire(t2["pri_b"][0], t2["pri_b"][1], 228.0, t2["pri_b"][1])
s.wire(228.0, t2["pri_b"][1], 228.0, 96.0)
s.glabel("B+1", 228.0, 96.0, 270)
s.wire(t2["sec_h"][0], t2["sec_h"][1], 262.0, t2["sec_h"][1])
s.glabel("SPKR", 262.0, t2["sec_h"][1], 0)
s.wire(t2["sec_c"][0], t2["sec_c"][1], 262.0, t2["sec_c"][1])
s.glabel("GND", 262.0, t2["sec_c"][1], 0)

# ============================ POWER SUPPLY ===========================
s.caption("Power supply — #GA5P (300-0-300 V AC) and 5Y3GT (factory V4) into "
          "20 µF reservoir, 10 kΩ and 22 kΩ droppers", 14, 138, 1.5)

pt = s.pt("T1", "GA5P", 64.0, 162.0)
# Mains primary: SW1 (SPST) in upper leg, F1 (1A) in lower leg
sl, sr = s.switch("SW1", "SPST", 40.0, pt["pri1"][1])
s.wire(26.0, pt["pri1"][1], sl, pt["pri1"][1])
s.wire(sr, pt["pri1"][1], pt["pri1"][0], pt["pri1"][1])
s.glabel("MAINS", 26.0, pt["pri1"][1], 180)

fl, fr = s.fuse("F1", "1A", 40.0, pt["pri2"][1])
s.wire(26.0, pt["pri2"][1], fl, pt["pri2"][1])
s.wire(fr, pt["pri2"][1], pt["pri2"][0], pt["pri2"][1])
s.glabel("MAINS N", 26.0, pt["pri2"][1], 180)

# HT secondary
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], 78.0, pt["ht_ct"][1])
s.gnd(78.0, pt["ht_ct"][1], 0)
s.wire(pt["ht_a"][0], pt["ht_a"][1], 88.0, pt["ht_a"][1])
s.glabel("HT_A", 88.0, pt["ht_a"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], 88.0, pt["ht_b"][1])
s.glabel("HT_B", 88.0, pt["ht_b"][1], 0)

# 5Y3GT full-wave rectifier (V3A / V3B)
RY = 180.0
s.glabel("HT_A", 118.0, 150.0, 90)
s.wire(118.0, 150.0, 118.0, 156.76)
s.diode_tube("V3A", "5Y3GT", 118.0, 164.38, lx=-13.0)
s.glabel("HT_B", 136.0, 150.0, 90)
s.wire(136.0, 150.0, 136.0, 156.76)
s.diode_tube("V3B", "5Y3GT", 136.0, 164.38, lx=6.2)
s.wire(118.0, 172.0, 118.0, RY)
s.wire(136.0, 172.0, 136.0, RY)
s.wire(118.0, RY, 163.19, RY)
s.junction(136.0, RY)

# C7 (20u) reservoir — B+1
s.junction(152.0, RY)
s.sym("C", "C7", "20u", 152.0, RY + 3.81)
s.gnd(152.0, RY + 7.62)
s.wire(152.0, RY, 152.0, RY - 8.0)
s.glabel("B+1", 152.0, RY - 8.0, 90)

# R12 (10k 1W) -> C6 (10u) — B+2 (6V6 screen)
s.series_h("R", "R12", "10k 1W", 167.0, RY)
s.wire(170.81, RY, 193.19, RY)
s.junction(182.0, RY)
s.sym("C", "C6", "10u", 182.0, RY + 3.81)
s.gnd(182.0, RY + 7.62)
s.wire(182.0, RY, 182.0, RY - 8.0)
s.glabel("B+2", 182.0, RY - 8.0, 90)

# R10 (22k 1W) -> C5 (10u) — B+3 (preamp plate rail)
s.series_h("R", "R10", "22k 1W", 197.0, RY)
s.wire(200.81, RY, 212.0, RY)
s.sym("C", "C5", "10u", 212.0, RY + 3.81)
s.gnd(212.0, RY + 7.62)
s.wire(212.0, RY, 212.0, RY - 8.0)
s.glabel("B+3", 212.0, RY - 8.0, 90)

s.write(OUT)
print(f"wrote {OUT}")
