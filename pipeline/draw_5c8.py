#!/usr/bin/env python3
"""Generate amps/5c8/schematic.kicad_sch from the stage-template library.

Values and topology per Fender "Twin-Amp" Model 5C8, both pages (page 1
schematic, page 2 layout; see amps/5c8/meta.yaml). Redrawn from the extracted
facts, never traced.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "5c8" / "schematic.kicad_sch"
s = Sch()


def run(*pts):
    """Orthogonal polyline helper across (x, y) tuples."""
    for a, b in zip(pts, pts[1:]):
        s.wire(a[0], a[1], b[0], b[1])


# ---- Input channels: V1 (Instrument) + V2 (Microphone), 2 x 6SC7 -----------
# Both pages draw two shorting jacks per channel -> 0.1 uF · 200 V couplers ->
# 5 MOhm grid leaks to ground -> 6SC7 grids (unit 1 = pin 4, unit 2 = pin 3).
# Common cathodes (pin 6) go directly to ground. Inside each bottle, plates
# (pins 5 and 2) tie together under a single 250 kOhm load to B+3.
VX = 66.0
CH_ROWS = [
    (62.0,  "J1", "INST 1", "C1", "RG1", "V1A", 1),
    (100.0, "J2", "INST 2", "C2", "RG2", "V1B", 2),
    (152.0, "J3", "MIC 1",  "C3", "RG3", "V2A", 1),
    (190.0, "J4", "MIC 2",  "C4", "RG4", "V2B", 2),
]

triodes = {}
for y, jref, jval, cref, gref, vref, unit in CH_ROWS:
    j = s.jack_sw(jref, jval, 16.0, y + 2.54, mirror=True, lx=-5.0, ly=-6.2)
    sl = j["sleeve"]
    nm = j["norm"]
    run(nm, (25.0, nm[1]), (25.0, sl[1]))
    run(sl, (25.0, sl[1]))
    s.junction(25.0, sl[1])
    s.gnd(25.0, sl[1], rot=270)

    cl, cr = s.series_h("C", cref, ".1u 200V", 36.0, y)
    run(j["tip"], (cl, y))
    gx = 48.0
    run((cr, y), (gx, y))
    s.junction(gx, y)
    s.sym("R", gref, "5M", gx, y + 5.5, lx=2.2, ly=0.0)
    run((gx, y), (gx, y + 1.69))
    s.gnd(gx, y + 9.31)

    t = s.triode(vref, "6SC7", VX, y, unit=unit, lx=5.8, ly=-6.8)
    triodes[vref] = t
    run((gx, y), t["g"])
    # Common cathode pin 6 grounded directly (grid-leak bias)
    s.gnd(t["k"][0], t["k"][1], rot=270)

# Tied plates & shared 250 kOhm loads (RL1 on V1, RL2 on V2)
PBUS_X = 82.0
for va, vb, rlref, cref, vrref, vrval, has_bright, rmref, vry in (
    ("V1A", "V1B", "RL1", "C5", "VR1", "1M vol", True,  "RM1", 72.0),
    ("V2A", "V2B", "RL2", "C6", "VR2", "1M vol", False, "RM2", 162.0),
):
    pa = triodes[va]["p"]
    pb = triodes[vb]["p"]
    ya = pa[1] - 4.0
    yb = pb[1] - 4.0
    run(pa, (pa[0], ya), (PBUS_X, ya))
    run(pb, (pb[0], yb), (PBUS_X, yb))
    run((PBUS_X, ya), (PBUS_X, yb))
    s.junction(PBUS_X, ya)
    # Shared plate load to B+3 above upper plate bus
    s.sym("R", rlref, "250k", PBUS_X, ya - 7.81, lx=2.4, ly=0.0)
    run((PBUS_X, ya), (PBUS_X, ya - 4.0))
    run((PBUS_X, ya - 11.62), (PBUS_X, ya - 15.0))
    s.glabel("B+3", PBUS_X, ya - 15.0, 90)

    # Coupling cap -> Volume pot -> 75 kOhm mixer
    s.junction(PBUS_X, vry)
    c5l, c5r = s.series_h("C", cref, ".05u 600V", 95.0, vry)
    run((PBUS_X, vry), (c5l, vry))
    run((c5r, vry), (112.0, vry))
    s.sym("POT", vrref, vrval, 112.0, vry + 3.81, lx=-11.6, ly=1.0)
    s.gnd(112.0, vry + 7.62)
    if has_bright:
        s.junction(112.0, vry)
        cbl, cbr = s.series_h("C", "CB1", "100p", 118.0, vry - 8.5)
        run((112.0, vry), (112.0, vry - 8.5), (cbl, vry - 8.5))
        run((cbr, vry - 8.5), (124.0, vry - 8.5), (124.0, vry + 3.81))
        s.junction(124.0, vry + 3.81)
        run((117.08, vry + 3.81), (124.0, vry + 3.81))
        rm_start = 124.0
    else:
        rm_start = 117.08
    rml, rmr = s.series_h("R", rmref, "75k", 132.0, vry + 3.81)
    run((rm_start, vry + 3.81), (rml, vry + 3.81))
    triodes[rmref + "_r"] = (rmr, vry + 3.81)

# Mix junction -> V3 (6J5) grid
MIX_X, MIX_Y = 142.0, 120.0
run(triodes["RM1_r"], (MIX_X, triodes["RM1_r"][1]), (MIX_X, MIX_Y))
run(triodes["RM2_r"], (MIX_X, triodes["RM2_r"][1]), (MIX_X, MIX_Y))
s.junction(MIX_X, MIX_Y)


# ---- V3 (6J5 single triode: plate=3, grid=5, cathode=8) --------------------
V3_X = 158.0
t3 = s.triode("V3", "6J5", V3_X, MIX_Y, lx=5.8, ly=-6.8)
run((MIX_X, MIX_Y), t3["g"])
s.plate_load("RL3", "100k", t3["p"], "B+3", gap=4.0)
run(t3["k"], (V3_X, 134.0))
s.shunt_rc("RK1", "1.5k", "CK1", "250u 6V", V3_X, 134.0, dx=9.5)


# ---- Plate-driven two-knob Tone network (between V3 plate and V4A grid) ----
v3_tee = t3["p"][1] - 4.0
TS_IN_X = 172.0
s.junction(V3_X, v3_tee)
run((V3_X, v3_tee), (TS_IN_X, v3_tee))
s.junction(TS_IN_X, v3_tee)

# Treble branch (y=74): C7 (250p) -> VR3 (1M treb, pin 1 CW top, pin 3 CCW -> C8 -> GND)
TREB_Y = 74.0
c7l, c7r = s.series_h("C", "C7", "250p", 190.0, TREB_Y)
run((TS_IN_X, v3_tee), (TS_IN_X, TREB_Y), (c7l, TREB_Y))
VR3_X = 216.0
run((c7r, TREB_Y), (VR3_X, TREB_Y))
s.sym("POT", "VR3", "1M treb", VR3_X, TREB_Y + 3.81, lx=-12.2, ly=0.8)
s.sym("C", "C8", ".005u 600V", VR3_X, TREB_Y + 11.43, lx=2.6, ly=0.0)
s.gnd(VR3_X, TREB_Y + 15.24)

# Bass / main branch (y=v3_tee = 107.745): C9 (.05u 600V) -> RT1 (1M to GND)
# -> RT2 (250k) -> node Y (RT4 47k down to Bass rheostat VR4 || C10 .005u 600V)
# -> RT3 (250k) -> recombines with VR3 wiper at OUT_X -> V4A grid.
c9l, c9r = s.series_h("C", "C9", ".05u 600V", 184.0, v3_tee)
run((TS_IN_X, v3_tee), (c9l, v3_tee))
NX = 195.0
run((c9r, v3_tee), (NX, v3_tee))
s.junction(NX, v3_tee)
s.shunt_r("RT1", "1M", NX, v3_tee)

rt2l, rt2r = s.series_h("R", "RT2", "250k", 209.0, v3_tee)
run((NX, v3_tee), (rt2l, v3_tee))
NY_X = 224.0
run((rt2r, v3_tee), (NY_X, v3_tee))
s.junction(NY_X, v3_tee)

rt3l, rt3r = s.series_h("R", "RT3", "250k", 238.0, v3_tee)
run((NY_X, v3_tee), (rt3l, v3_tee))

# Bass shunt leg off NY_X: RT4 (47k) -> node Z (y=134) -> C10 (.005u 600V) || VR4 (2M bass, pin 1 open)
s.sym("R", "RT4", "47k", NY_X, 121.0, lx=2.4, ly=0.0)
run((NY_X, v3_tee), (NY_X, 117.19))
NZ_Y = 134.0
run((NY_X, 124.81), (NY_X, NZ_Y))
s.junction(NY_X, NZ_Y)
# C10 (.005u 600V) straight down from node Z to GND
s.sym("C", "C10", ".005u 600V", NY_X, NZ_Y + 7.5, lx=2.6, ly=0.0)
run((NY_X, NZ_Y), (NY_X, NZ_Y + 3.69))
s.gnd(NY_X, NZ_Y + 11.31)
# VR4 (2M bass) on the left of node Z: rot=0 -> wiper (pin 2) on RIGHT meets node Z,
# pin 3 (CCW) on BOTTOM grounded, pin 1 (CW) on TOP left open (waived VR4.1).
VR4_X = 212.0
s.sym("POT", "VR4", "2M bass", VR4_X, NZ_Y, lx=-12.2, ly=0.5)
run((VR4_X + 5.08, NZ_Y), (NY_X, NZ_Y))
s.gnd(VR4_X, NZ_Y + 3.81)

# Recombination node: VR3 wiper (y=TREB_Y+3.81) + RT3 right -> V4A grid
OUT_X = 250.0
PI_G_Y = TREB_Y + 3.81
run((VR3_X + 5.08, PI_G_Y), (OUT_X, PI_G_Y))
run((rt3r, v3_tee), (OUT_X, v3_tee), (OUT_X, PI_G_Y))
s.junction(OUT_X, PI_G_Y)


# ---- V4 (6SC7 paraphase phase inverter: unit 1=V4A, unit 2=V4B) ------------
# Page 2 puts driven stage on pins 5/4/6 (unit 1) and inverting stage on
# pins 2/3/6 (unit 2), sharing common cathode pin 6 across RK2 2.5k || CK2 25u.
V4_X = 268.0
t4a = s.triode("V4A", "6SC7", V4_X, PI_G_Y, unit=1, lx=5.8, ly=-6.8)
run((OUT_X, PI_G_Y), t4a["g"])
s.plate_load("RL4", "250k", t4a["p"], "B+3", gap=4.0)

V4B_Y = 152.0
t4b = s.triode("V4B", "6SC7", V4_X, V4B_Y, unit=2, lx=5.8, ly=-6.8)
s.plate_load("RL5", "250k", t4b["p"], "B+3", gap=4.0)

# Shared 6SC7 common cathode (pin 6) bus at x=278 -> RK2 2.5k || CK2 25u 25V
K4_X = 278.0
run(t4a["k"], (V4_X, t4a["k"][1] + 2.5), (K4_X, t4a["k"][1] + 2.5), (K4_X, 166.0))
run(t4b["k"], (V4_X, t4b["k"][1] + 2.5), (K4_X, t4b["k"][1] + 2.5))
s.junction(K4_X, t4b["k"][1] + 2.5)
s.shunt_rc("RK2", "2.5k", "CK2", "25u 25V", K4_X, 166.0, dx=9.0)

# Coupling caps C11 & C12 (.05u 600V) to output grids
v4a_tee = t4a["p"][1] - 4.0
v4b_tee = t4b["p"][1] - 4.0
s.junction(V4_X, v4a_tee)
s.junction(V4_X, v4b_tee)
c11l, c11r = s.series_h("C", "C11", ".05u 600V", 300.0, v4a_tee)
c12l, c12r = s.series_h("C", "C12", ".05u 600V", 300.0, v4b_tee)
run((V4_X, v4a_tee), (c11l, v4a_tee))
run((V4_X, v4b_tee), (c12l, v4b_tee))


# ---- V5, V6 (5881, lettered "6L6 / 5881") output stage + OT + speakers -----
V5_X = 352.0
t5 = s.pentode("V5", "5881", V5_X, v4a_tee, lx=6.2, ly=-7.6)
t6 = s.pentode("V6", "5881", V5_X, v4b_tee, lx=6.2, ly=-7.6)

# Paraphase divider (RGL1 250k + RPP 6.8k) + RNF (1M) on V5 grid; RGL2 (250k) on V6 grid
G5_X = 324.0
run((c11r, v4a_tee), (G5_X, v4a_tee), t5["g1"])
s.junction(G5_X, v4a_tee)
# RNF (1M) up to top NFB rail (y=42)
NFB_Y = 42.0
s.sym("R", "RNF", "1M", G5_X, 53.0, lx=2.4, ly=0.0)
run((G5_X, v4a_tee), (G5_X, 56.81))
run((G5_X, 49.19), (G5_X, NFB_Y))

# RGL1 (250k) down to paraphase tap (y=102) -> RPP (6.8k) to GND; tap -> V4B grid
TAP_Y = 102.0
s.sym("R", "RGL1", "250k", G5_X, 84.0, lx=2.4, ly=0.0)
run((G5_X, v4a_tee), (G5_X, 80.19))
run((G5_X, 87.81), (G5_X, TAP_Y))
s.junction(G5_X, TAP_Y)
s.sym("R", "RPP", "6.8k", G5_X, 112.0, lx=2.4, ly=0.0)
run((G5_X, TAP_Y), (G5_X, 108.19))
s.gnd(G5_X, 115.81)

# Route paraphase tap cleanly left through the open corridor between V4A & V4B to V4B.g
run((G5_X, TAP_Y), (254.0, TAP_Y), (254.0, V4B_Y), t4b["g"])

# V6 grid leak RGL2 (250k) to GND
G6_X = 324.0
run((c12r, v4b_tee), (G6_X, v4b_tee), t6["g1"])
s.junction(G6_X, v4b_tee)
s.sym("R", "RGL2", "250k", G6_X, v4b_tee + 8.0, lx=2.4, ly=0.0)
run((G6_X, v4b_tee), (G6_X, v4b_tee + 4.19))
s.gnd(G6_X, v4b_tee + 11.81)

# Screens tied together -> B+2
run(t5["g2"], (366.0, t5["g2"][1]), (366.0, t6["g2"][1]), t6["g2"])
s.junction(366.0, 96.0)
run((366.0, 96.0), (371.0, 96.0))
s.glabel("B+2", 371.0, 96.0, 0)

# Shared output cathode RK3 250 10W || CK3 25u 25V
run(t5["k"], (342.0, t5["k"][1]), (342.0, t6["k"][1] + 5.0))
run(t6["k"], (352.0, t6["k"][1] + 5.0), (342.0, t6["k"][1] + 5.0))
s.junction(352.0, t6["k"][1] + 5.0)
s.shunt_rc("RK3", "250 10W", "CK3", "25u 25V", 352.0, t6["k"][1] + 5.0, dx=9.5)

# Output transformer T2
t2 = s.ot_pp("T2", "OT", 398.0, 108.0, lx=-6.0, ly=-12.2)
run(t5["p"], (t5["p"][0], 54.0), (382.0, 54.0), (382.0, t2["pri_a"][1]), t2["pri_a"])
run(t6["p"], (t6["p"][0], 124.0), (382.0, 124.0), (382.0, t2["pri_b"][1]), t2["pri_b"])
run(t2["ct"], (380.0, t2["ct"][1]))
s.glabel("B+1", 380.0, t2["ct"][1], 180)
s.gnd(t2["sec_c"][0], t2["sec_c"][1], rot=270)

# Speaker jacks J5 (main shorting, two parallel internal speakers) & J6 (EXTENSION SPEAKER) + NFB
SPK_Y = t2["sec_h"][1]
j5 = s.jack_sw("J5", "SPKR", 424.0, SPK_Y + 2.54, lx=3.2, ly=-6.0)
j6 = s.jack("J6", "EXT SPKR", 424.0, SPK_Y + 18.0, lx=3.2, ly=-6.0)
run(t2["sec_h"], (413.0, SPK_Y), j5["tip"])
s.junction(413.0, SPK_Y)
run((413.0, SPK_Y), (413.0, j6["tip"][1]), j6["tip"])
run(j5["norm"], (416.0, j5["norm"][1]), (416.0, j5["sleeve"][1]))
run(j5["sleeve"], (416.0, j5["sleeve"][1]))
s.junction(416.0, j5["sleeve"][1])
s.gnd(416.0, j5["sleeve"][1], rot=270)
s.gnd(j6["sleeve"][0], j6["sleeve"][1], rot=270)
# NFB loop back to RNF top rail (y=42)
run((413.0, SPK_Y), (413.0, NFB_Y), (G5_X, NFB_Y))


# ---- Power supply (bottom row): 5U4G, 4 x 16u 450V, 2 x 10k ----------------
PY = 248.0
s.glabel("AC_L", 22.0, PY - 5.08, 180)
s.glabel("AC_N", 22.0, PY + 5.08, 180)
sw1l, sw1r = s.switch("SW1", "AC", 34.0, PY - 5.08)
f1l, f1r = s.fuse("F1", "2A", 34.0, PY + 5.08)
run((22.0, PY - 5.08), (sw1l, PY - 5.08))
run((22.0, PY + 5.08), (f1l, PY + 5.08))

# Fixed mains line cap C17 (.05u 600V) from transformer side of fuse to GND
s.junction(43.0, PY + 5.08)
s.shunt_r("C17", ".05u 600V", 43.0, PY + 5.08, lib="C")

t1 = s.pt("T1", "PT", 60.0, PY, lx=-6.0, ly=-12.2)
run((sw1r, PY - 5.08), t1["pri1"])
run((f1r, PY + 5.08), t1["pri2"])

# Standby switch SW2 grounds HT centre tap
sw2l, sw2r = s.switch("SW2", "STBY", 80.0, PY)
run(t1["ht_ct"], (sw2l, PY))
s.gnd(sw2r, PY, rot=0)

# Single 5U4G full-wave rectifier (V7A unit 1 pin 6, V7B unit 2 pin 4; cathode pins 2,8)
V7A_X, V7B_X = 108.0, 126.0
RY = PY
v7a = s.diode_tube("V7A", "5U4G", V7A_X, RY, unit=1, lx=-3.0, ly=-11.0)
v7b = s.diode_tube("V7B", "5U4G", V7B_X, RY, unit=2, lx=-3.0, ly=-11.0)

HTA_Y = PY - 12.0
HTB_Y = PY - 16.0
run(t1["ht_a"], (72.0, t1["ht_a"][1]), (72.0, HTA_Y), (V7A_X, HTA_Y), v7a["a"])
run(t1["ht_b"], (76.0, t1["ht_b"][1]), (76.0, HTB_Y), (V7B_X, HTB_Y), v7b["a"])

B_Y = PY + 12.0
run(v7a["k"], (V7A_X, B_Y), (150.0, B_Y))
run(v7b["k"], (V7B_X, B_Y))
s.junction(V7B_X, B_Y)

# B+1 (C13 || C14 = two parallel 16u 450V) -> RD1 (10k) -> B+2 (C15) -> RD2 (10k) -> B+3 (C16)
s.glabel("B+1", 150.0, B_Y - 6.0, 90)
run((150.0, B_Y), (150.0, B_Y - 6.0))
s.junction(150.0, B_Y)
s.shunt_r("C13", "16u 450V", 150.0, B_Y, lib="C")
run((150.0, B_Y), (168.0, B_Y))
s.junction(168.0, B_Y)
s.shunt_r("C14", "16u 450V", 168.0, B_Y, lib="C")

rd1l, rd1r = s.series_h("R", "RD1", "10k", 186.0, B_Y)
run((168.0, B_Y), (rd1l, B_Y))
run((rd1r, B_Y), (204.0, B_Y))
s.junction(204.0, B_Y)
s.glabel("B+2", 204.0, B_Y - 6.0, 90)
run((204.0, B_Y), (204.0, B_Y - 6.0))
s.shunt_r("C15", "16u 450V", 204.0, B_Y, lib="C")

rd2l, rd2r = s.series_h("R", "RD2", "10k", 222.0, B_Y)
run((204.0, B_Y), (rd2l, B_Y))
run((rd2r, B_Y), (240.0, B_Y))
s.junction(240.0, B_Y)
s.glabel("B+3", 240.0, B_Y - 6.0, 90)
run((240.0, B_Y), (240.0, B_Y - 6.0))
s.shunt_r("C16", "16u 450V", 240.0, B_Y, lib="C")

# Pilot lamp PL1 (6.3 V heater bus, one side grounded; layout page 2 only)
s.glabel("6.3V", 288.0, PY - 2.0, 90)
pl = s.lamp("PL1", "6.3V", 288.0, PY + 8.0, lx=4.2, ly=0.0)
run((288.0, PY - 2.0), pl["hi"])
s.gnd(pl["lo"][0], pl["lo"][1], rot=270)
s.text("to all 6.3 V heaters", 296.0, PY - 1.0, 1.2)

s.note("Fender 'Twin-Amp' Model 5C8 (schematic page 1, layout page 2; no drawing code or date). Redrawn from extracted facts, not traced.")
s.note("Output tubes are lettered '6L6 / 5881' on both pages (bound to 5881 here). Main jack J5 feeds two parallel internal speakers on page 1; J6 is 'EXTENSION SPEAKER'.")
s.note("Printed DC voltages come from page 2 under Fender's ±20 % electronic-voltmeter notice; page 1 prints no voltages. V3 plate (+160 V printed) does not fit K3 (+2.7 V across 1.5 kΩ -> 1.80 mA -> ~90 V plate), so the simulated figure is shown.")
s.note("V1 and V2 use grid-leak bias (5 MΩ leaks, grounded pin 6 cathodes; page 2 prints −0.7 V grids and +65 V plates). The blue 43.5 V is simulated and reads low because our 6SC7 model has no grid-current bias.")
s.note("Heaters & shells (page 2): one 6.3 V leg grounded; hot bus feeds pin 7 of V1–V6 and PL1 ('PILOT LITE', page 2 only). Pin 1 shells ground with pin 8 (V1/V2/V4 6SC7) or pin 2 (V3 6J5); V5/V6 ground pins 1 and 2. 5U4G 5 V filament floats at B+1.")
s.note("Not printed on either page: date, output power, transformer part numbers or impedances, speaker sizes/impedance, pot tapers, CB1/C7 voltage ratings, or resistor wattages other than RK3 (250 Ω · 10 W). Input/extension jack sleeves grounded here by convention.")

s.write(OUT)
print(f"wrote {OUT}")
