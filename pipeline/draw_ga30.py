#!/usr/bin/env python3
"""Generate amps/ga30/schematic.kicad_sch from the stage-template library.

Values and topology per Gibson's undated "GA-30" factory schematic and
tube-location diagram (see amps/ga30/meta.yaml). Redrawn from circuit facts —
never a trace of a factory drawing.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "ga30" / "schematic.kicad_sch"
s = Sch()

# ============================ CHANNEL 1 (V1, 6SJ7) ============================
# Single switched shorting input jack direct to V1 grid (no grid stopper),
# 1 MΩ grid leak, 2.2 kΩ || 20 µF cathode, 2.2 MΩ + 0.05 µF screen, 470 kΩ
# plate load, 0.01 µF coupler -> 500 kΩ Volume -> 100 kΩ mixing resistor.
Y1 = 56.0
j1 = s.jack_sw("J1", "ch1 in", 12, Y1 + 2.54, mirror=True, lx=-14.0, ly=-0.8)
s.wire(j1["norm"][0], j1["norm"][1], j1["norm"][0] + 2.5, j1["norm"][1])
s.wire(j1["norm"][0] + 2.5, j1["norm"][1], j1["norm"][0] + 2.5, j1["sleeve"][1])
s.wire(j1["sleeve"][0], j1["sleeve"][1], j1["sleeve"][0] + 2.5, j1["sleeve"][1])
s.gnd(j1["sleeve"][0] + 2.5, j1["sleeve"][1], 0)

s.wire(j1["tip"][0], Y1, 52.38, Y1)
s.junction(38, Y1)
s.shunt_r("R1", "1M", 38, Y1)

v1 = s.pentode("V1", "6SJ7", 60, Y1)
# plate load 470k -> B+3; tee at y = 36.745
s.plate_load("R4", "470k", v1["p"], "B+3", gap=11.0)
TEE1 = v1["p"][1] - 11.0
s.junction(60, TEE1)

# screen: 2.2M dropper from B+3, 0.05u bypass to ground
sg1y = v1["g2"][1]
s.wire(v1["g2"][0], sg1y, 76, sg1y)
s.junction(76, sg1y)
s.shunt_r("C2", ".05u", 76, sg1y, lib="C")
r3l, r3r = s.series_h("R", "R3", "2.2M", 86, sg1y)
s.wire(76, sg1y, r3l, sg1y)
s.wire(r3r, sg1y, 94, sg1y)
s.glabel("B+3", 94, sg1y, 0)

# cathode: 2.2k bypassed by 20u (suppressor pin 3 strapped to cathode pin 5)
s.wire(60, v1["k"][1], 60, 66)
s.shunt_rc("R2", "2.2k", "C1", "20u", 60, 66)

# coupler C3 (.01u) -> Channel 1 Volume VR1 (500k) -> R12 (100k) mixer
c3l, c3r = s.series_h("C", "C3", ".01u", 80, TEE1)
s.wire(60, TEE1, c3l, TEE1)
s.wire(c3r, TEE1, 108, TEE1)
s.wire(108, TEE1, 108, 48.19)
s.sym("POT", "VR1", "500k vol", 108, 52, lx=-14.0, ly=-1.2)
s.wire(108, 55.81, 108, 60)
s.gnd(108, 60)
r12l, r12r = s.series_h("R", "R12", "100k", 124, 52)
s.wire(113.08, 52, r12l, 52)
s.wire(r12r, 52, 136, 52)

# ============================ CHANNEL 2 (V2, 6SJ7) ============================
# Three open-circuit input jacks through 47k resistors, 470k grid leak,
# unbypassed 2.2k cathode (NFB return), 2.2M + 0.05u screen, 220k plate load,
# 0.02u coupler -> 500k Volume -> 100k mixing resistor.
Y2 = 128.0
for ref, name, rref, y in (
    ("J2", "ch2 in 1", "R5", 114.0),
    ("J3", "ch2 in 2", "R6", 128.0),
    ("J4", "ch2 in 3", "R7", 142.0),
):
    jk = s.jack(ref, name, 12, y + 2.54, mirror=True, lx=-15.5, ly=-0.8)
    s.wire(jk["sleeve"][0], jk["sleeve"][1], jk["sleeve"][0] + 2.5, jk["sleeve"][1])
    s.gnd(jk["sleeve"][0] + 2.5, jk["sleeve"][1], 0)
    rl, rr = s.series_h("R", rref, "47k", 29, y)
    s.wire(jk["tip"][0], y, rl, y)
    s.wire(rr, y, 38, y)

s.wire(38, 114, 38, 142)
s.junction(38, Y2)
s.wire(38, Y2, 52.38, Y2)
s.junction(45, Y2)
s.shunt_r("R8", "470k", 45, Y2)

v2 = s.pentode("V2", "6SJ7", 60, Y2)
# plate load 220k -> B+3; tee at y = 108.745
s.plate_load("R11", "220k", v2["p"], "B+3", gap=11.0)
TEE2 = v2["p"][1] - 11.0
s.junction(60, TEE2)

# screen: 2.2M dropper from B+3, 0.05u bypass to ground
sg2y = v2["g2"][1]
s.wire(v2["g2"][0], sg2y, 76, sg2y)
s.junction(76, sg2y)
s.shunt_r("C4", ".05u", 76, sg2y, lib="C")
r10l, r10r = s.series_h("R", "R10", "2.2M", 86, sg2y)
s.wire(76, sg2y, r10l, sg2y)
s.wire(r10r, sg2y, 94, sg2y)
s.glabel("B+3", 94, sg2y, 0)

# cathode: unbypassed 2.2k + NFB return from speaker secondary via R21 / C10 || SW2a || SW2b
s.wire(60, v2["k"][1], 60, 138)
s.junction(60, 138)
s.shunt_r("R9", "2.2k", 60, 138)
s.wire(60, 138, 69, 138)
s.wire(69, 138, 69, 154)
r21l, r21r = s.series_h("R", "R21", "470k", 84, 154)
s.wire(69, 154, r21l, 154)
c10l, c10r = s.series_h("C", "C10", "700p", 106, 154)
s.wire(r21r, 154, c10l, 154)
# Two contacts bridge C10, both drawn open, wired in parallel (SW2a, SW2b)
s.junction(98, 154)
s.junction(114, 154)
s.junction(98, 164)
s.junction(114, 164)
s.wire(98, 154, 98, 164)
s.wire(114, 154, 114, 164)
s.wire(98, 164, 98, 175)
s.wire(114, 164, 114, 175)
for ref, y in (("SW2a", 164), ("SW2b", 175)):
    sl, sr = s.switch(ref, "DPST", 106, y, lx=-3.4, ly=4.5)
    s.wire(98, y, sl, y)
    s.wire(sr, y, 114, y)
s.wire(c10r, 154, 124, 154)
s.glabel("SPKR_HOT", 124, 154, 0)

# coupler C5 (.02u) -> Channel 2 Volume VR2 (500k) -> R13 (100k) mixer
c5l, c5r = s.series_h("C", "C5", ".02u", 80, TEE2)
s.wire(60, TEE2, c5l, TEE2)
s.wire(c5r, TEE2, 108, TEE2)
s.wire(108, TEE2, 108, 120.19)
s.sym("POT", "VR2", "500k vol", 108, 124, lx=-14.0, ly=-1.2)
s.wire(108, 127.81, 108, 132)
s.gnd(108, 132)
r13l, r13r = s.series_h("R", "R13", "100k", 124, 124)
s.wire(113.08, 124, r13l, 124)
s.wire(r13r, 124, 136, 124)

# ===================== MIXER & TONE NETWORK (VR3, C6, C7) =====================
# Both 100k mixing resistors join at x=136; tapped at y=80 into C7 (250p) and
# VR3 (2M rheostat: wiper on mixer, CCW lug pin 3 -> C6 0.05u, CW lug pin 1 open).
# Note: the factory drawing omits a DC grid-return resistor on V3A's grid.
s.wire(136, 52, 136, 124)
s.junction(136, 80)

# Fixed treble-bypass capacitor C7 (250p) directly from mixer to V3A grid
c7l, c7r = s.series_h("C", "C7", "250p", 158, 80)
s.wire(136, 80, c7l, 80)
s.wire(c7r, 80, 182.38, 80)

# VR3 (2M tone, rot=180 -> wiper pin 2 LEFT at x-5.08, CCW pin 3 TOP, CW pin 1 BOTTOM open)
s.junction(136, 64)
s.wire(136, 64, 146.92, 64)
s.sym("POT", "VR3", "2M tone", 152, 64, rot=180, lx=3.2, ly=-1.2, label_rot=0)
# Pin 3 (CCW, top) -> C6 (.05u) -> V3A grid junction at (174, 80)
s.wire(152, 60.19, 152, 54)
c6l, c6r = s.series_h("C", "C6", ".05u", 163, 54)
s.wire(152, 54, c6l, 54)
s.wire(c6r, 54, 174, 54)
s.wire(174, 54, 174, 80)
s.junction(174, 80)

# ===================== V3 (6SC7 PARAPHASE PHASE INVERTER) =====================
# Common cathode pin 6 shared by V3A (unit 1: 5-4-6) and V3B (unit 2: 2-3-6)
# over unbypassed 1k (R14). Matched 100k plate loads off B+2.
v3a = s.triode("V3A", "6SC7", 190, 80, unit=1)
s.plate_load("R15", "100k", v3a["p"], "B+2", gap=10.38)
TEEA = v3a["p"][1] - 10.38     # y = 62.0
s.junction(190, TEEA)

v3b = s.triode("V3B", "6SC7", 190, 128, unit=2)
s.plate_load("R16", "100k", v3b["p"], "B+2", gap=6.38)
TEEB = v3b["p"][1] - 6.38      # y = 114.0
s.junction(190, TEEB)

# Shared common cathode bus K3 -> unbypassed R14 (1k) to ground
s.wire(190, v3a["k"][1], 190, 92)
s.wire(190, 92, 202, 92)
s.wire(202, 92, 202, 140)
s.wire(190, v3b["k"][1], 190, 140)
s.wire(190, 140, 202, 140)
s.junction(202, 140)
s.shunt_r("R14", "1k", 202, 140)

# ================== OUTPUT COUPLERS, PARAPHASE DIVIDER, 6V6GT =================
# V3A plate -> C8 (.05u) -> V4 grid + paraphase divider (220k / 4.7k -> V3B grid)
c8l, c8r = s.series_h("C", "C8", ".05u", 220, TEEA)
s.wire(190, TEEA, c8l, TEEA)
s.wire(c8r, TEEA, 256.38, TEEA)
s.junction(242, TEEA)

# Paraphase divider at x=242: R17 (220k) down to NPARA tap (y=88), R18 (4.7k) to GND
s.wire(242, TEEA, 242, 72.19)
s.sym("R", "R17", "220k", 242, 76, lx=2.8)
s.wire(242, 79.81, 242, 88)
s.junction(242, 88)
s.wire(242, 88, 242, 92.19)
s.sym("R", "R18", "4.7k", 242, 96, lx=2.8)
s.gnd(242, 99.81)

# Paraphase feedback line from (242, 88) cleanly under R14 to V3B grid
s.wire(242, 88, 234, 88)
s.wire(234, 88, 234, 158)
s.wire(234, 158, 174, 158)
s.wire(174, 158, 174, 128)
s.wire(174, 128, v3b["g"][0], 128)

# V3B plate -> C9 (.05u) -> V5 grid + R19 (220k) leak to ground
s.wire(190, TEEB, 210, TEEB)
s.wire(210, TEEB, 210, 128)
c9l, c9r = s.series_h("C", "C9", ".05u", 222, 128)
s.wire(210, 128, c9l, 128)
s.wire(c9r, 128, 256.38, 128)
s.junction(244, 128)
s.shunt_r("R19", "220k", 244, 128)

# V4 & V5 6V6GT push-pull pair: screens straight to B+1, shared unbypassed 250 ohm cathode
v4 = s.pentode("V4", "6V6GT", 264, TEEA)
v5 = s.pentode("V5", "6V6GT", 264, 128)

s.wire(v4["g2"][0], v4["g2"][1], 282, v4["g2"][1])
s.glabel("B+1", 282, v4["g2"][1], 0)
s.wire(v5["g2"][0], v5["g2"][1], 282, v5["g2"][1])
s.glabel("B+1", 282, v5["g2"][1], 0)

s.wire(264, v4["k"][1], 264, 74)
s.glabel("KOUT", 264, 74, 270)
s.wire(264, v5["k"][1], 264, 142)
s.junction(264, 142)
s.wire(264, 142, 256, 142)
s.glabel("KOUT", 256, 142, 180)
s.shunt_r("R20", "250", 264, 142)
s.text("6.3 V heater CT ties to KOUT", 274, 146, 1.3)

# ===================== OUTPUT TRANSFORMER & TWIN SPEAKERS =====================
t2 = s.ot_pp("T2", "OT", 316, 95)
s.wire(264, v4["p"][1], 264, 48)
s.wire(264, 48, 300, 48)
s.wire(300, 48, 300, t2["pri_a"][1])
s.wire(300, t2["pri_a"][1], t2["pri_a"][0], t2["pri_a"][1])

s.wire(264, v5["p"][1], 264, 114)
s.wire(264, 114, 298, 114)
s.wire(298, 114, 298, t2["pri_b"][1])
s.wire(298, t2["pri_b"][1], t2["pri_b"][0], t2["pri_b"][1])

s.wire(t2["ct"][0], t2["ct"][1], 292, t2["ct"][1])
s.glabel("B+1", 292, t2["ct"][1], 180)

# Secondary, as the factory sheet has it: the lead at V4's end is grounded and the
# lead at V5's end feeds both speakers and the feedback loop. With like ends in
# phase, V5's end is in phase with V2's grid, so the return to V2's cathode is
# negative feedback; swapping the two leads would draw positive feedback.
s.wire(t2["sec_h"][0], t2["sec_h"][1], 332, t2["sec_h"][1])
s.glabel("GND", 332, t2["sec_h"][1], 0)
s.wire(t2["sec_c"][0], t2["sec_c"][1], 332, t2["sec_c"][1])
s.glabel("SPKR_HOT", 332, t2["sec_c"][1], 0)
s.text("2× speakers in parallel", 326, 105, 1.3)

# ============================ POWER SUPPLY (5Y3GT) ============================
s.note(
    "Power supply — 5Y3GT full-wave, 10 µF reservoir (C11), filter choke (L1), "
    "10 µF post-choke filter (C12, B+1 feeding OT center tap and both 6V6GT screens), "
    "10 kΩ dropper (R22) to 10 µF (C13, B+2 feeding 6SC7 plates), and 47 kΩ dropper "
    "(R23) to 10 µF (C14, B+3 feeding both 6SJ7 plates and screens). The undated "
    "Gibson GA-30 schematic prints no voltage chart (blue figures are simulated from "
    "an assumed 310 V post-choke B+1 matching Gibson's sibling GA-40), no resistor "
    "wattages, no capacitor voltage ratings, no pot tapers or direction of rotation "
    "(CW = louder/brighter is our reading), no fuse rating, no choke inductance, no "
    "transformer part numbers or impedances, no speaker sizes or impedances, no pilot "
    "lamp, and no DC grid-return resistor on V3A's grid. SW2a and SW2b are two "
    "contacts wired in parallel across C10; one two-pole switch is our reading. "
    "Not drawn: the 5 V winding, the grounded PT electrostatic shield, and the 6.3 V "
    "heater winding whose center tap returns to KOUT."
)

PY = 198.0
pt = s.pt("T1", "PT", 60, PY)
s.glabel("MAINS A", 14, pt["pri1"][1], 180)
sw1l, sw1r = s.switch("SW1", "AC switch", 32, pt["pri1"][1], lx=-5.2, ly=-5.5)
s.wire(14, pt["pri1"][1], sw1l, pt["pri1"][1])
s.wire(sw1r, pt["pri1"][1], *pt["pri1"])

s.glabel("MAINS B", 14, pt["pri2"][1], 180)
f1l, f1r = s.fuse("F1", "fuse", 32, pt["pri2"][1], lx=-2.6, ly=-5.5)
s.wire(14, pt["pri2"][1], f1l, pt["pri2"][1])
s.wire(f1r, pt["pri2"][1], *pt["pri2"])

for k, name in (("ht_a", "HT_A"), ("ht_b", "HT_B")):
    s.wire(*pt[k], pt[k][0] + 4, pt[k][1])
    s.glabel(name, pt[k][0] + 4, pt[k][1], 0)
s.wire(*pt["ht_ct"], pt["ht_ct"][0] + 4, pt["ht_ct"][1])
s.gnd(pt["ht_ct"][0] + 4, pt["ht_ct"][1], 0)

for x, ref, ht in [(104, "V6A", "HT_A"), (116.7, "V6B", "HT_B")]:
    s.glabel(ht, x, 186, 90)
    s.wire(x, 186, x, 190.38)
    s.diode_tube(ref, "5Y3GT", x, PY, lx=(-11.4 if ref == "V6A" else 6.0))
    s.wire(x, 205.62, x, 208)

# Cathode bus -> reservoir C11 (10u, B+0) -> choke L1 -> C12 (10u, B+1)
s.wire(104, 208, 134, 208)
s.junction(116.7, 208)
s.junction(134, 208)
s.shunt_r("C11", "10u", 134, 208, lib="C")

l1l, l1r = s.choke("L1", "filter choke", 154, 208)
s.wire(134, 208, l1l, 208)
s.wire(l1r, 208, 174, 208)
s.junction(174, 208)
s.shunt_r("C12", "10u", 174, 208, lib="C")
s.wire(174, 202, 174, 208)
s.glabel("B+1", 174, 202, 90)

# R22 (10k) -> B+2 (C13 10u)
r22l, r22r = s.series_h("R", "R22", "10k", 192, 208)
s.wire(174, 208, r22l, 208)
s.wire(r22r, 208, 210, 208)
s.junction(210, 208)
s.shunt_r("C13", "10u", 210, 208, lib="C")
s.wire(210, 202, 210, 208)
s.glabel("B+2", 210, 202, 90)

# R23 (47k) -> B+3 (C14 10u)
r23l, r23r = s.series_h("R", "R23", "47k", 228, 208)
s.wire(210, 208, r23l, 208)
s.wire(r23r, 208, 246, 208)
s.junction(246, 208)
s.shunt_r("C14", "10u", 246, 208, lib="C")
s.wire(246, 202, 246, 208)
s.glabel("B+3", 246, 202, 90)

s.write(OUT, [
    "Push-pull 2×6V6GT (unbypassed 250 Ω cathode elevating 6.3 V heater CT); dual 6SJ7 pentode channels; 6SC7 paraphase PI; switched 470 kΩ / 700 pF speaker NFB; choke-filtered 5Y3GT supply.",
])
print(f"wrote {OUT}")
