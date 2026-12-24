#!/usr/bin/env python3
"""Generate amps/5d8/schematic.kicad_sch from the stage-template library.

Values and topology per Fender "Twin-Amp" Model 5D8 (drawing code F-ED),
both pages (see amps/5d8/meta.yaml). Redrawn from the extracted facts, never
traced.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "5d8" / "schematic.kicad_sch"
s = Sch()


def run(*pts):
    """Orthogonal polyline helper across (x, y) tuples."""
    for a, b in zip(pts, pts[1:]):
        s.wire(a[0], a[1], b[0], b[1])


# ---- Input channels: V1 (Channel 1, bright) + V2 (Channel 2, normal) ------
# Both pages of F-ED pair two shorting jacks directly into the two grids of
# each 12AY7 with 1 MΩ leaks and no stoppers (V1A/V2A on pins 6/7/8 = unit 1;
# V1B/V2B on pins 1/2/3 = unit 2). Jack 1's normalling contact returns to the
# hot lug of its channel's 1 MΩ volume pot (after the 0.02 µF coupler), while
# jack 2's normalling contact goes directly to ground. Each triode has its own
# 100 kΩ plate load to B+4 and its own 100 kΩ summing resistor into the channel
# coupler. Only channel 1 carries a 100 pF bright cap (CB1). All four input
# triodes share RK1 470 Ω ‖ CK1 250 µF · 6 V to ground.
VX = 62.0
YS = [
    (66.0,  "J1", "RG1", "V1A", 1, "RL1", "RM1"),
    (106.0, "J2", "RG2", "V1B", 2, "RL2", "RM2"),
    (162.0, "J3", "RG3", "V2A", 1, "RL3", "RM3"),
    (202.0, "J4", "RG4", "V2B", 2, "RL4", "RM4"),
]

jacks = {}
triodes = {}
for y, jref, gref, vref, unit, rlref, rmref in YS:
    j = s.jack_sw(jref, "", 20.0, y + 2.54, mirror=True, lx=-4.8, ly=-5.8)
    jacks[jref] = j
    gx = 38.0
    run(j["tip"], (gx, y))
    s.junction(gx, y)
    s.sym("R", gref, "1M", gx, y + 3.81, lx=2.0, ly=0.0)
    s.gnd(gx, y + 7.62)
    t = s.triode(vref, "12AY7", VX, y, unit=unit, lx=6.0, ly=-6.8)
    triodes[vref] = t
    run((gx, y), t["g"])
    s.plate_load(rlref, "100k", t["p"], "B+4", gap=4.0)
    tee_y = t["p"][1] - 4.0
    s.junction(VX, tee_y)
    rml, rmr = s.series_h("R", rmref, "100k", 76.0, tee_y)
    run((VX, tee_y), (rml, tee_y))
    run((rmr, tee_y), (86.0, tee_y))

# Jack sleeves & normalling contacts (both pages of F-ED):
#   J1 norm -> VR1 hot lug (top), J2 norm -> GND
#   J3 norm -> VR2 hot lug (top), J4 norm -> GND
for jref in ("J1", "J3"):
    s.gnd(jacks[jref]["sleeve"][0], jacks[jref]["sleeve"][1], rot=270)
for jref in ("J2", "J4"):
    sl = jacks[jref]["sleeve"]
    nm = jacks[jref]["norm"]
    run(nm, (29.0, nm[1]), (29.0, sl[1]))
    run(sl, (29.0, sl[1]))
    s.junction(29.0, sl[1])
    s.gnd(29.0, sl[1], rot=270)

# Shared V1/V2 cathode bus -> RK1 470 Ω ‖ CK1 250u 6V to ground
KBUS_X = 69.0
for vref in ("V1A", "V1B", "V2A", "V2B"):
    kp = triodes[vref]["k"]
    run(kp, (kp[0], kp[1] + 2.5), (KBUS_X, kp[1] + 2.5))
    if vref != "V1A":
        s.junction(KBUS_X, kp[1] + 2.5)
run((KBUS_X, triodes["V1A"]["k"][1] + 2.5), (KBUS_X, 218.0))
s.shunt_rc("RK1", "470", "CK1", "250u 6V", KBUS_X, 218.0, dx=8.89)

# Channel 1 (bright) summing node -> C1 -> VR1 (+ CB1 100p) -> RM5
SUM1_Y = 74.38
run((86.0, triodes["V1A"]["p"][1] - 4.0), (86.0, triodes["V1B"]["p"][1] - 4.0))
s.junction(86.0, SUM1_Y)
cl1, cr1 = s.series_h("C", "C1", ".02u 600V", 96.0, SUM1_Y)
run((86.0, SUM1_Y), (cl1, SUM1_Y))
run((cr1, SUM1_Y), (112.0, SUM1_Y))
s.sym("POT", "VR1", "1M vol", 112.0, SUM1_Y + 3.81, lx=-11.5, ly=1.0)
s.gnd(112.0, SUM1_Y + 7.62)
s.junction(112.0, SUM1_Y)
cbl, cbr = s.series_h("C", "CB1", "100p", 118.0, SUM1_Y - 9.0)
run((112.0, SUM1_Y), (112.0, SUM1_Y - 9.0), (cbl, SUM1_Y - 9.0))
run((cbr, SUM1_Y - 9.0), (124.0, SUM1_Y - 9.0), (124.0, SUM1_Y + 3.81))
s.junction(124.0, SUM1_Y + 3.81)
run((117.08, SUM1_Y + 3.81), (124.0, SUM1_Y + 3.81))
rm5l, rm5r = s.series_h("R", "RM5", "270k", 132.0, SUM1_Y + 3.81)
run((124.0, SUM1_Y + 3.81), (rm5l, SUM1_Y + 3.81))

# J1 normalling return -> VR1 hot lug (routed cleanly above V1A's B+4 flag)
run(jacks["J1"]["norm"], (29.0, jacks["J1"]["norm"][1]), (29.0, 32.0),
    (112.0, 32.0), (112.0, SUM1_Y - 9.0))
s.junction(112.0, SUM1_Y - 9.0)

# Channel 2 (normal) summing node -> C2 -> VR2 -> RM6
SUM2_Y = 170.38
run((86.0, triodes["V2A"]["p"][1] - 4.0), (86.0, triodes["V2B"]["p"][1] - 4.0))
s.junction(86.0, SUM2_Y)
cl2, cr2 = s.series_h("C", "C2", ".02u 600V", 96.0, SUM2_Y)
run((86.0, SUM2_Y), (cl2, SUM2_Y))
run((cr2, SUM2_Y), (112.0, SUM2_Y))
s.sym("POT", "VR2", "1M vol", 112.0, SUM2_Y + 3.81, lx=-11.5, ly=1.0)
s.gnd(112.0, SUM2_Y + 7.62)
rm6l, rm6r = s.series_h("R", "RM6", "270k", 132.0, SUM2_Y + 3.81)
run((117.08, SUM2_Y + 3.81), (rm6l, SUM2_Y + 3.81))

# J3 normalling return -> VR2 hot lug (routed cleanly between channels 1 and 2)
run(jacks["J3"]["norm"], (29.0, jacks["J3"]["norm"][1]), (29.0, 127.0),
    (112.0, 127.0), (112.0, SUM2_Y))
s.junction(112.0, SUM2_Y)

# Mix node -> V3A grid
MIX_X, MIX_Y = 142.0, 122.0
run((rm5r, SUM1_Y + 3.81), (MIX_X, SUM1_Y + 3.81), (MIX_X, MIX_Y))
run((rm6r, SUM2_Y + 3.81), (MIX_X, SUM2_Y + 3.81), (MIX_X, MIX_Y))
s.junction(MIX_X, MIX_Y)


# ---- V3 12AY7: gain stage (V3A, unit=2) + DC-coupled CF (V3B, unit=1) ----
# Factory layout F-ED puts gain stage on pins 1/2/3 (unit 2) and follower on
# pins 6/7/8 (unit 1).
t3a = s.triode("V3A", "12AY7", 158.0, MIX_Y, unit=2, lx=5.8, ly=-7.2)
run((MIX_X, MIX_Y), t3a["g"])
s.plate_load("RL5", "100k", t3a["p"], "B+4", gap=4.0)
run(t3a["k"], (158.0, 134.0))
s.shunt_rc("RK2", "1.5k", "CK2", "25u 25V", 158.0, 134.0, dx=8.89)

# Direct-coupled cathode follower V3B
t3b = s.triode("V3B", "12AY7 CF", 188.0, MIX_Y, unit=1, lx=5.8, ly=-7.2)
v3a_tee = t3a["p"][1] - 4.0
s.junction(158.0, v3a_tee)
run((158.0, v3a_tee), (174.0, v3a_tee), (174.0, MIX_Y), t3b["g"])
run(t3b["p"], (188.0, t3b["p"][1] - 6.0))
s.glabel("B+4", 188.0, t3b["p"][1] - 6.0, 90)
run(t3b["k"], (188.0, 134.0))
s.junction(188.0, 134.0)
s.shunt_r("RKCF", "100k", 188.0, 134.0)


# ---- Tone network (wide-panel tweed cathode-follower TB) -----------------
TS_IN_X = 200.0
run((188.0, 134.0), (TS_IN_X, 134.0))
s.junction(TS_IN_X, 134.0)

# Treble branch (y=98)
TREB_Y = 98.0
c3l, c3r = s.series_h("C", "C3", "220p", 214.0, TREB_Y)
run((TS_IN_X, 134.0), (TS_IN_X, TREB_Y), (c3l, TREB_Y))
run((c3r, TREB_Y), (234.0, TREB_Y))
s.sym("POT", "VR3", "1M treb", 234.0, TREB_Y + 3.81, lx=-11.8, ly=1.0)
s.sym("C", "C4", ".003u 600V", 234.0, TREB_Y + 11.43, lx=2.6, ly=0.0)
s.gnd(234.0, TREB_Y + 15.24)

# Bass branch (y=134)
c5l, c5r = s.series_h("C", "C5", ".1u 200V", 210.0, 134.0)
run((TS_IN_X, 134.0), (c5l, 134.0))
TS_LOW_X = 219.0
run((c5r, 134.0), (TS_LOW_X, 134.0))
s.junction(TS_LOW_X, 134.0)
s.shunt_r("RSH1", "270k", TS_LOW_X, 134.0)
rsl1, rsr1 = s.series_h("R", "RSL1", "270k", 229.0, 134.0)
run((TS_LOW_X, 134.0), (rsl1, 134.0))
BASS_X, BASS_Y = 238.0, 146.0
run((rsr1, 134.0), (BASS_X, 134.0), (BASS_X, BASS_Y - 3.81))
s.junction(BASS_X, 134.0)
s.sym("POT", "VR4", "2M bass", BASS_X, BASS_Y, lx=-11.8, ly=0.0)
s.sym("R", "RBF1", "56k", BASS_X, 158.0, lx=-8.0, ly=0.0)
run((BASS_X, BASS_Y + 3.81), (BASS_X, 154.19))
s.gnd(BASS_X, 161.81)

# C6 100p (bass hot -> wiper) and C7 .0047u (wiper -> bass cold)
s.sym("C", "C6", "100p", 248.0, 139.0, lx=2.6, ly=0.0)
run((BASS_X, 134.0), (248.0, 134.0), (248.0, 135.19))
run((248.0, 142.81), (248.0, BASS_Y))
s.junction(248.0, BASS_Y)
run((BASS_X + 5.08, BASS_Y), (248.0, BASS_Y))

s.sym("C", "C7", ".0047u", 248.0, 150.38, lx=2.6, ly=0.0)
run((248.0, BASS_Y), (248.0, 146.57))
run((248.0, 154.19), (BASS_X, 154.19))
s.junction(BASS_X, 154.19)

# Bass wiper -> RTM1 270k -> treble wiper -> V4A grid
PI_G_Y = 101.81
s.sym("R", "RTM1", "270k", 259.0, 124.0, lx=2.4, ly=0.0)
run((248.0, BASS_Y), (259.0, BASS_Y), (259.0, 127.81))
run((259.0, 120.19), (259.0, PI_G_Y))
s.junction(259.0, PI_G_Y)
run((239.08, TREB_Y + 3.81), (259.0, PI_G_Y))


# ---- V4 12AX7 paraphase phase inverter -----------------------------------
# Factory layout F-ED puts V4A (input, NFB on cathode) on pins 1/2/3 (unit 2)
# and V4B (inverting triode, grid from divider) on pins 6/7/8 (unit 1).
V4_X = 278.0
t4a = s.triode("V4A", "12AX7", V4_X, PI_G_Y, unit=2, lx=5.8, ly=-7.2)
run((259.0, PI_G_Y), t4a["g"])
s.plate_load("RL6", "100k", t4a["p"], "B+3", gap=4.0)
run(t4a["k"], (V4_X, 114.0))
s.junction(V4_X, 114.0)
s.shunt_r("RK3", "1.5k", V4_X, 114.0)

# NFB + Presence node off V4A cathode — pushed right to x=300 for plenty of
# air beside C11 (at x=286) and VR5/C10's GND flag.
NFB_Y = 114.0
PRES_X = 300.0
run((V4_X, NFB_Y), (PRES_X, NFB_Y))
s.junction(PRES_X, NFB_Y)
s.sym("POT", "VR5", "5k pres", PRES_X, NFB_Y + 3.81, lx=-11.2, ly=0.5)
s.sym("C", "C10", ".1u 200V", PRES_X + 5.08, NFB_Y + 7.62, lx=2.6, ly=0.0)
s.gnd(PRES_X + 5.08, NFB_Y + 11.43)
# NFB resistor RNF 27k running up to the top feedback rail
run((PRES_X, NFB_Y), (PRES_X, 52.0))
rnfl, rnfr = s.series_h("R", "RNF", "27k", 326.0, 52.0)
run((PRES_X, 52.0), (rnfl, 52.0))

# V4B (inverting triode)
V4B_Y = 166.0
t4b = s.triode("V4B", "12AX7", V4_X, V4B_Y, unit=1, lx=5.8, ly=-7.2)
s.plate_load("RL7", "100k", t4b["p"], "B+3", gap=4.0)
run(t4b["k"], (V4_X, 178.0))
s.shunt_r("RK4", "1.5k", V4_X, 178.0)

# Coupling caps C8/C9 (.05u 600V) + plate-to-plate C11 (100p)
v4a_tee = t4a["p"][1] - 4.0
v4b_tee = t4b["p"][1] - 4.0
s.junction(V4_X, v4a_tee)
s.junction(V4_X, v4b_tee)
c8l, c8r = s.series_h("C", "C8", ".05u 600V", 316.0, v4a_tee)
c9l, c9r = s.series_h("C", "C9", ".05u 600V", 316.0, v4b_tee)
run((V4_X, v4a_tee), (c8l, v4a_tee))
run((V4_X, v4b_tee), (c9l, v4b_tee))
# C11 100p across V4A and V4B plates — placed cleanly at x=286, clear of VR5/C10
C11_X = 286.0
s.sym("C", "C11", "100p", C11_X, 134.0, lx=-8.2, ly=0.0)
s.junction(C11_X, v4a_tee)
s.junction(C11_X, v4b_tee)
run((C11_X, v4a_tee), (C11_X, 130.19))
run((C11_X, 137.81), (C11_X, v4b_tee))


# ---- V5, V6 6L6G output stage + OT + speaker jacks -----------------------
V5_X = 368.0
t5 = s.pentode("V5", "6L6G", V5_X, v4a_tee, lx=6.2, ly=-7.8)
t6 = s.pentode("V6", "6L6G", V5_X, v4b_tee, lx=6.2, ly=-7.8)

# Paraphase divider junction GPI cleanly separated from V6 grid line:
#   - V5 grid (y = v4a_tee) -> RGL1 220k down to GPI_Y (176)
#   - V6 grid (y = v4b_tee) -> RGL2 270k at x=344 down to GPI_Y (176)
#   - RPT 56k from GPI (344, 176) down to GND
#   - GPI wire returns left below RK4 to V4B.g
RGL1_X = 332.0
RGL2_X = 344.0
GPI_Y = 176.0
run((c8r, v4a_tee), (RGL1_X, v4a_tee), t5["g1"])
s.junction(RGL1_X, v4a_tee)
run((c9r, v4b_tee), (RGL2_X, v4b_tee), t6["g1"])
s.junction(RGL2_X, v4b_tee)

s.sym("R", "RGL1", "220k", RGL1_X, 118.0, lx=-8.2, ly=0.0)
run((RGL1_X, v4a_tee), (RGL1_X, 114.19))
run((RGL1_X, 121.81), (RGL1_X, GPI_Y))

s.sym("R", "RGL2", "270k", RGL2_X, 165.0, lx=2.4, ly=0.0)
run((RGL2_X, v4b_tee), (RGL2_X, 161.19))
run((RGL2_X, 168.81), (RGL2_X, GPI_Y))

run((RGL1_X, GPI_Y), (RGL2_X, GPI_Y))
s.junction(RGL1_X, GPI_Y)
s.sym("R", "RPT", "56k", RGL2_X, 184.0, lx=2.4, ly=0.0)
s.junction(RGL2_X, GPI_Y)
run((RGL2_X, GPI_Y), (RGL2_X, 180.19))
s.gnd(RGL2_X, 187.81)

# GPI -> V4B grid (routed cleanly below RK4 at y=194)
run((RGL1_X, GPI_Y), (RGL1_X, 194.0), (266.0, 194.0), (266.0, V4B_Y), t4b["g"])

# Screens to B+2 (placed cleanly above the midline, away from T2 B+1!)
run(t5["g2"], (382.0, t5["g2"][1]), (382.0, t6["g2"][1]), t6["g2"])
s.junction(382.0, 112.0)
run((382.0, 112.0), (387.0, 112.0))
s.glabel("B+2", 387.0, 112.0, 0)

# Shared output cathode RK5 250 10W ‖ CK5 25u 25V
run(t5["k"], (358.0, t5["k"][1]), (358.0, t6["k"][1] + 5.0))
run(t6["k"], (368.0, t6["k"][1] + 5.0), (358.0, t6["k"][1] + 5.0))
s.junction(368.0, t6["k"][1] + 5.0)
s.shunt_rc("RK5", "250 10W", "CK5", "25u 25V", 368.0, t6["k"][1] + 5.0, dx=9.5)

# Output transformer T2 (shifted right for clean B+1 / B+2 separation)
t2 = s.ot_pp("T2", "OT", 412.0, 122.0, lx=-6.0, ly=-12.2)
run(t5["p"], (t5["p"][0], 70.0), (398.0, 70.0), (398.0, t2["pri_a"][1]), t2["pri_a"])
run(t6["p"], (t6["p"][0], 138.0), (398.0, 138.0), (398.0, t2["pri_b"][1]), t2["pri_b"])
run(t2["ct"], (396.0, t2["ct"][1]))
s.glabel("B+1", 396.0, t2["ct"][1], 180)
s.gnd(t2["sec_c"][0], t2["sec_c"][1], rot=270)

# Speaker jacks J5 (main, shorting) & J6 (extension "EXTRA 8 Ω SPKR.") + NFB loop
SPK_Y = t2["sec_h"][1]
j5 = s.jack_sw("J5", "SPKR", 438.0, SPK_Y + 2.54, lx=3.2, ly=-6.0)
j6 = s.jack("J6", "EXT 8Ω", 438.0, SPK_Y + 18.0, lx=3.2, ly=-6.0)
run(t2["sec_h"], (427.0, SPK_Y), j5["tip"])
s.junction(427.0, SPK_Y)
run((427.0, SPK_Y), (427.0, j6["tip"][1]), j6["tip"])
run(j5["norm"], (430.0, j5["norm"][1]), (430.0, j5["sleeve"][1]))
run(j5["sleeve"], (430.0, j5["sleeve"][1]))
s.junction(430.0, j5["sleeve"][1])
s.gnd(430.0, j5["sleeve"][1], rot=270)
s.gnd(j6["sleeve"][0], j6["sleeve"][1], rot=270)
# NFB loop back to RNF on top rail (y=52)
run((427.0, SPK_Y), (427.0, 52.0), (rnfr, 52.0))


# ---- Power supply (bottom row) -------------------------------------------
PY = 262.0
s.glabel("AC_L", 22.0, PY - 5.08, 180)
s.glabel("AC_N", 22.0, PY + 5.08, 180)
sw1l, sw1r = s.switch("SW1", "AC", 34.0, PY - 5.08)
f1l, f1r = s.fuse("F1", "3A", 34.0, PY + 5.08)
run((22.0, PY - 5.08), (sw1l, PY - 5.08))
run((22.0, PY + 5.08), (f1l, PY + 5.08))

# Fixed ground cap C17 (.05u 600V) from transformer side of fuse to GND
s.junction(43.0, PY + 5.08)
s.shunt_r("C17", ".05u 600V", 43.0, PY + 5.08, lib="C")

t1 = s.pt("T1", "PT", 60.0, PY, lx=-6.0, ly=-12.2)
run((sw1r, PY - 5.08), t1["pri1"])
run((f1r, PY + 5.08), t1["pri2"])

# Standby switch SW2 grounds HT centre tap
sw2l, sw2r = s.switch("SW2", "STBY", 80.0, PY)
run(t1["ht_ct"], (sw2l, PY))
s.gnd(sw2r, PY, rot=0)

# Dual parallel 5Y3GT rectifiers: V7 (A/B) and V8 (A/B)
V7A_X, V7B_X, V8A_X, V8B_X = 104.0, 120.0, 140.0, 156.0
RY = PY
v7a = s.diode_tube("V7A", "5Y3GT", V7A_X, RY, unit=1, lx=-3.0, ly=-11.0)
v7b = s.diode_tube("V7B", "5Y3GT", V7B_X, RY, unit=2, lx=-3.0, ly=-11.0)
v8a = s.diode_tube("V8A", "5Y3GT", V8A_X, RY, unit=1, lx=-3.0, ly=-11.0)
v8b = s.diode_tube("V8B", "5Y3GT", V8B_X, RY, unit=2, lx=-3.0, ly=-11.0)

# HT_A feeds V7A and V8A anodes; HT_B feeds V7B and V8B anodes
HTA_Y = PY - 12.0
HTB_Y = PY - 16.0
run(t1["ht_a"], (72.0, t1["ht_a"][1]), (72.0, HTA_Y), (V8A_X, HTA_Y), v8a["a"])
s.junction(V7A_X, HTA_Y)
run((V7A_X, HTA_Y), v7a["a"])

run(t1["ht_b"], (76.0, t1["ht_b"][1]), (76.0, HTB_Y), (V8B_X, HTB_Y), v8b["a"])
s.junction(V7B_X, HTB_Y)
run((V7B_X, HTB_Y), v7b["a"])

# All four rectifier cathodes tied to B+1 bus
B_Y = PY + 12.0
run(v7a["k"], (V7A_X, B_Y), (178.0, B_Y))
for xp in (V7B_X, V8A_X, V8B_X):
    run((xp, RY + 7.62), (xp, B_Y))
    s.junction(xp, B_Y)

# Rail chain: B+1 (C12 ‖ C13) -> RD1 -> B+2 (C14) -> RD2 -> B+3 (C15) -> RD3 -> B+4 (C16)
s.glabel("B+1", 178.0, B_Y - 6.0, 90)
run((178.0, B_Y), (178.0, B_Y - 6.0))
s.junction(178.0, B_Y)
s.shunt_r("C12", "16u 450V", 178.0, B_Y, lib="C")
run((178.0, B_Y), (196.0, B_Y))
s.junction(196.0, B_Y)
s.shunt_r("C13", "16u 450V", 196.0, B_Y, lib="C")

rd1l, rd1r = s.series_h("R", "RD1", "10k", 214.0, B_Y)
run((196.0, B_Y), (rd1l, B_Y))
run((rd1r, B_Y), (232.0, B_Y))
s.junction(232.0, B_Y)
s.glabel("B+2", 232.0, B_Y - 6.0, 90)
run((232.0, B_Y), (232.0, B_Y - 6.0))
s.shunt_r("C14", "16u 450V", 232.0, B_Y, lib="C")

rd2l, rd2r = s.series_h("R", "RD2", "10k", 250.0, B_Y)
run((232.0, B_Y), (rd2l, B_Y))
run((rd2r, B_Y), (268.0, B_Y))
s.junction(268.0, B_Y)
s.glabel("B+3", 268.0, B_Y - 6.0, 90)
run((268.0, B_Y), (268.0, B_Y - 6.0))
s.shunt_r("C15", "16u 450V", 268.0, B_Y, lib="C")

rd3l, rd3r = s.series_h("R", "RD3", "10k", 286.0, B_Y)
run((268.0, B_Y), (rd3l, B_Y))
run((rd3r, B_Y), (304.0, B_Y))
s.junction(304.0, B_Y)
s.glabel("B+4", 304.0, B_Y - 6.0, 90)
run((304.0, B_Y), (304.0, B_Y - 6.0))
s.shunt_r("C16", "8u 450V", 304.0, B_Y, lib="C")

# Pilot lamp PL1 (6.3 V heater bus, one side grounded; layout page 1 only)
s.glabel("6.3V", 344.0, PY - 2.0, 90)
pl = s.lamp("PL1", "6.3V", 344.0, PY + 8.0, lx=4.2, ly=0.0)
run((344.0, PY - 2.0), pl["hi"])
s.gnd(pl["lo"][0], pl["lo"][1], rot=270)
s.text("to all 6.3 V heaters", 352.0, PY - 1.0, 1.2)

s.note("Fender 'Twin-Amp' Model 5D8 (drawing code F-ED). Redrawn from extracted facts, not traced.")
s.note("Input jack switching (both pages of F-ED): J1's normalling contact returns to VR1's hot lug and J3's to VR2's hot lug; J2 and J4 ground their tips when unplugged.")
s.note("The F-ED schematic notes that earlier units have one 5U4G instead of the two 5Y3GTs.")
s.note("Voltages shown on this sheet come from page 1 (layout) under Fender's notice: ±20 % read to ground with an electronic voltmeter. Page 2 (schematic) prints no voltages.")
s.note("Heaters and pilot lamp: 6.3 V winding has one side grounded (6L6G pin 2 and preamp pin 9); hot leg feeds 6L6G pin 7, preamp pins 4+5 and pilot lamp PL1 (shown on page 1 only). Two 5Y3GT 5 V filaments run in parallel on a separate 5 V winding, one side of which is the B+1 take-off, so the winding sits at B+1.")
s.note("Added here, not on the drawing: grounded sleeves on the input jacks and extension speaker jack, and the names AC_L and AC_N (the drawing does not say which mains leg is which).")
s.note("Channel names, power and output transformer part numbers, primary impedance, potentiometer tapers, resistor/capacitor construction types and resistor wattages other than RK5 (250 Ω · 10 W) are not printed on either page of F-ED.")

s.write(OUT)
print(f"wrote {OUT}")
