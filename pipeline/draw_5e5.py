#!/usr/bin/env python3
"""Generate amps/5e5/schematic.kicad_sch from the stage-template library.

Values and topology per the published Fender "PRO-AMP" Model 5E5 schematic and
layout (no drawing code printed; see amps/5e5/meta.yaml sources). Redrawn from
extracted facts, never traced.

Every input jack (JI1/JI2, JM1/JM2), both speaker jacks (JSPK switched, JEXT
unswitched), the mains side (AC switch SW1, 3 A fuse F1, two-position SPDT
ground switch SW3 + 0.05 uF 600 V cap CGND), the HT centre-tap standby switch
SW2, the pilot lamp PL1 and both parallel 16 uF 450 V reservoir cans (C11/C12)
are drawn. Only the 6.3 V and rectifier-filament windings and tube heater chains
are omitted (documented in the sheet note).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "5e5" / "schematic.kicad_sch"
s = Sch()

# ---- V1 & V2: two full 12AY7 bottles, halves paralleled at P and K --------
# Dual 1 M resistors on each pair of input jacks (no 68 k stoppers). Grids
# stay separate: jack 1 (grounded normalling contact on layout page) feeds
# unit 2 (pin 2); jack 2 (contact to jack 1's tip) feeds unit 1 (pin 7).
# Layout page labels upper jack "1" (grounded contact) and lower jack "2";
# schematic page omits the 1/2 labels and reverses the vertical order.
JX = 14.0
CX = JX + 5.08          # 19.08
X_GND = 22.5
X_NORM = 29.0
X_RG1 = 37.0
X_RG2 = 47.0
X_V1 = 62.0
KBUS_PRE = 70.0
PBUS_PRE = 78.0
TX = 102.0
GX = 118.0

channels = [
    (62,  "Inst", "JI1", "JI2", "V1", "RG1", "RG2", "RL1", "C1", "VR1", 66,
     dict(rot=180, lx=2.6, ly=-6.2, label_rot=0)),
    (128, "Mic",  "JM1", "JM2", "V2", "RG3", "RG4", "RL2", "C2", "VR2", 138,
     dict(mirror="y", lx=2.6, ly=6.0)),
]

for idx, (ya, jack, j1ref, j2ref, vref, gref1, gref2, plref, cref, vpot, vy, pkw) in enumerate(channels):
    yb = ya + 26
    ymid = (ya + yb) / 2

    # Switched input jack 1 (tip -> ya, norm -> gnd, sleeve -> gnd)
    j1 = s.jack_sw(j1ref, f"{jack} in 1", JX, ya + 2.54, mirror=True, lx=-8.5, ly=-6.5)
    s.wire(CX, j1["norm"][1], X_GND, j1["norm"][1])
    s.wire(X_GND, j1["norm"][1], X_GND, j1["sleeve"][1])
    s.wire(CX, j1["sleeve"][1], X_GND, j1["sleeve"][1])
    s.junction(X_GND, j1["sleeve"][1])
    s.gnd(X_GND, j1["sleeve"][1])

    # Switched input jack 2 (tip -> yb, norm -> jack 1 tip, sleeve -> gnd)
    j2 = s.jack_sw(j2ref, f"{jack} in 2", JX, yb + 2.54, mirror=True, lx=-8.5, ly=-6.5)
    s.wire(CX, j2["sleeve"][1], X_GND, j2["sleeve"][1])
    s.gnd(X_GND, j2["sleeve"][1])
    s.wire(CX, j2["norm"][1], X_NORM, j2["norm"][1])
    s.wire(X_NORM, j2["norm"][1], X_NORM, ya)
    s.junction(X_NORM, ya)

    # Tip wires straight to split grids (no 68 k stoppers)
    ta = s.triode(f"{vref}A", "12AY7", X_V1, ya, lx=-11.6, ly=-6.6, unit=2)
    tb = s.triode(f"{vref}B", "12AY7", X_V1, yb, lx=-11.6, ly=6.6, unit=1)
    s.wire(CX, ya, ta["g"][0], ya)
    s.wire(CX, yb, tb["g"][0], yb)

    # 1 M leak from jack 1 tip to ground
    s.junction(X_RG1, ya)
    s.sym("R", gref1, "1M", X_RG1, ya + 3.81, lx=-6.8, ly=0.6)
    s.gnd(X_RG1, ya + 7.62)

    # 1 M link between jack 1 tip and jack 2 tip
    s.junction(X_RG2, ya)
    s.junction(X_RG2, yb)
    s.wire(X_RG2, ya, X_RG2, ymid - 3.81)
    s.sym("R", gref2, "1M", X_RG2, ymid, lx=-6.8, ly=0.6)
    s.wire(X_RG2, ymid + 3.81, X_RG2, yb)

    # Parallel plates bus on x = PBUS_PRE (right of cathode bus)
    pa_top = ta["p"][1] - 2.54
    pb_top = tb["p"][1] - 2.54
    s.wire(ta["p"][0], ta["p"][1], ta["p"][0], pa_top)
    s.wire(ta["p"][0], pa_top, PBUS_PRE, pa_top)
    s.wire(tb["p"][0], tb["p"][1], tb["p"][0], pb_top)
    s.wire(tb["p"][0], pb_top, PBUS_PRE, pb_top)
    s.wire(PBUS_PRE, pa_top, PBUS_PRE, pb_top)
    s.junction(PBUS_PRE, pa_top)
    s.plate_load(plref, "100k", (PBUS_PRE, pa_top), "B+3")

    # Parallel cathodes onto shared preamp cathode bus x = KBUS_PRE
    ka_y = ta["k"][1] + 2.54
    kb_y = tb["k"][1] + 2.54
    s.wire(ta["k"][0], ta["k"][1], ta["k"][0], ka_y)
    s.wire(ta["k"][0], ka_y, KBUS_PRE, ka_y)
    s.wire(tb["k"][0], tb["k"][1], tb["k"][0], kb_y)
    s.wire(tb["k"][0], kb_y, KBUS_PRE, kb_y)
    if idx == 0:
        s.junction(KBUS_PRE, kb_y)
    else:
        s.junction(KBUS_PRE, ka_y)
        s.junction(KBUS_PRE, kb_y)

    # Coupling capacitor from plate bus -> volume pot WIPER
    s.junction(PBUS_PRE, vy)
    cl, cr = s.series_h("C", cref, ".1u 400V", 88.0, vy)
    s.wire(PBUS_PRE, vy, cl, vy)
    s.wire(cr, vy, GX - 5.08, vy)
    s.sym("POT", vpot, "1M vol", GX, vy, **pkw)

# Connect V1 and V2 cathode buses together -> shared 470 R / 25 uF bypass
s.wire(KBUS_PRE, 72.16, KBUS_PRE, 166.5)
s.shunt_rc("RK1", "470", "C8", "25u 25V", KBUS_PRE, 166.5)

# Volume pot grounds and common driver-grid mixing line
s.gnd(GX, 66 - 3.81, 90)
s.gnd(GX, 138 + 3.81)
s.wire(GX, 66 + 3.81, GX, 138 - 3.81)
s.junction(GX, 102)

# Single-knob Tone blend off Instrument volume wiper (TX = 102)
s.junction(TX, 66)
s.wire(TX, 66, TX, 73.66)
s.sym("C", "C3", "500p", TX, 77.47, lx=-7.6, ly=0.8)
s.wire(TX, 81.28, TX, 91.44)
s.sym("POT", "VR3", "1M tone", TX, 95.25, lx=-12.8, ly=0.8)
s.wire(TX + 5.08, 95.25, GX, 95.25)
s.junction(GX, 95.25)
s.wire(TX, 99.06, TX, 104.14)
s.sym("C", "C4", ".005u 600V", TX, 107.95, lx=-11.6, ly=0.8)
s.gnd(TX, 111.76)

# ---- V3A: 12AX7 driver (unit 2, pins 1-2-3) -----------------------------
t3a = s.triode("V3A", "12AX7", 134.0, 102, lx=6.0, ly=-6.6, unit=2)
s.wire(GX, 102, t3a["g"][0], 102)
s.plate_load("RL3", "100k", t3a["p"], "B+3")
s.wire(t3a["k"][0], t3a["k"][1], t3a["k"][0], t3a["k"][1] + 2.54)
s.shunt_rc("RK2", "1.5k", "C9", "25u 25V", t3a["k"][0], t3a["k"][1] + 2.54)

# ---- V3B: 12AX7 split-load cathodyne PI (unit 1, pins 6-7-8) ------------
pty3 = t3a["p"][1] - 3.48
s.junction(t3a["p"][0], pty3)
c5l, c5r = s.series_h("C", "C5", ".02u 600V", 150.5, pty3)
s.wire(t3a["p"][0], pty3, c5l, pty3)
s.wire(c5r, pty3, 163.5, pty3)
s.wire(163.5, pty3, 163.5, 102)
tpi = s.triode("V3B", "12AX7", 174.0, 102, lx=6.0, ly=-6.6, unit=1)
s.wire(163.5, 102, tpi["g"][0], 102)
s.plate_load("RL4", "56k", tpi["p"], "B+3")

# Cathodyne bias stack: K -> 1.5k -> J -> 56k -> gnd; 1 M leak to J
s.wire(174.0, tpi["k"][1], 174.0, 113.03)
s.sym("R", "RKA", "1.5k", 174.0, 116.84, lx=2.0)
s.junction(174.0, 120.65)
s.sym("R", "RKB", "56k", 174.0, 124.46, lx=-8.8, ly=0.8)
s.gnd(174.0, 128.27)
s.junction(163.5, 102)
s.wire(163.5, 102, 163.5, 113.03)
s.sym("R", "RGPI", "1M", 163.5, 116.84, lx=-7.8, ly=0.6)
s.wire(163.5, 120.65, 174.0, 120.65)

# ---- Output couplers + 6L6GB pair (cathode-biased, no NFB/Presence) -----
pty_pi = tpi["p"][1]
s.junction(tpi["p"][0], pty_pi)
c6l, c6r = s.series_h("C", "C6", ".1u 400V", 187.0, pty_pi)
s.wire(tpi["p"][0], pty_pi, c6l, pty_pi)
s.wire(c6r, pty_pi, 195.0, pty_pi)
s.wire(195.0, pty_pi, 195.0, 82)

s.junction(174.0, 113.03)
c7l, c7r = s.series_h("C", "C7", ".1u 200V", 187.0, 113.03)
s.wire(174.0, 113.03, c7l, 113.03)
s.wire(c7r, 113.03, 195.0, 113.03)
s.wire(195.0, 113.03, 195.0, 126)

kpin6 = {}
for y, vref, gl, st in [(82, "V4", "RG6A", "R1s"), (126, "V5", "RG6B", "R2s")]:
    s.wire(195.0, y, 199.0, y)
    s.junction(199.0, y)
    s.sym("R", gl, "220k", 199.0, y + 3.81, lx=-9.2, ly=0.8)
    s.gnd(199.0, y + 7.62)
    sl, sr = s.series_h("R", st, "1.5k", 207.0, y)
    s.wire(199.0, y, sl, y)
    p = s.pentode(vref, "6L6GB", 220.0, y)
    kpin6[vref] = p["k"]
    s.wire(sr, y, p["g1"][0], y)
    s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 3.81, p["g2"][1])
    s.glabel("B+2", p["g2"][0] + 3.81, p["g2"][1], 0)

# Shared 250 R / 10 W cathode bias bypassed by 25 uF / 25 V
KBUS = 242.0
s.wire(kpin6["V4"][0], kpin6["V4"][1], 220.0, 93)
s.wire(220.0, 93, KBUS, 93)
s.wire(kpin6["V5"][0], kpin6["V5"][1], 220.0, 137)
s.wire(220.0, 137, KBUS, 137)
s.wire(KBUS, 93, KBUS, 141)
s.junction(KBUS, 137)
s.shunt_rc("RK66", "250 10W", "C10", "25u 25V", KBUS, 141)

# ---- Output transformer + speaker jacks ---------------------------------
# Neither page prints the OT primary impedance or part number; only "8 Ω" is
# printed at the extra-speaker jack on the schematic. Layout page draws JSPK
# with a grounded normalling contact (shorts the secondary when unplugged);
# JEXT sits in parallel with no switch contact.
X_OT = 264.0
ot = s.ot_pp("T2", "OT", X_OT, 104)
s.wire(220.0, 82 - 0.635 - 7.62, 220.0, 71.12)
s.wire(220.0, 71.12, ot["pri_a"][0], 71.12)
s.wire(ot["pri_a"][0], 71.12, ot["pri_a"][0], ot["pri_a"][1])
s.wire(220.0, 126 - 0.635 - 7.62, 220.0, 115.57)
s.wire(220.0, 115.57, 250.0, 115.57)
s.wire(250.0, 115.57, 250.0, ot["pri_b"][1])
s.wire(250.0, ot["pri_b"][1], ot["pri_b"][0], ot["pri_b"][1])
s.wire(ot["ct"][0], ot["ct"][1], 252.5, 104)
s.wire(252.5, 104, 252.5, 99.5)
s.glabel("B+1", 252.5, 99.5, 90)

jspk = s.jack_sw("JSPK", "speaker", 296.0, 104, lx=3.8, ly=-2.5)
jext = s.jack("JEXT", "ext. 8Ω spkr", 296.0, 120, lx=3.8, ly=-2.5)
s.wire(ot["sec_h"][0], ot["sec_h"][1], jspk["tip"][0], jspk["tip"][1])
s.junction(280.0, ot["sec_h"][1])
s.wire(280.0, ot["sec_h"][1], 280.0, jext["tip"][1])
s.wire(280.0, jext["tip"][1], jext["tip"][0], jext["tip"][1])
s.wire(ot["sec_c"][0], ot["sec_c"][1], 276.0, ot["sec_c"][1])
s.wire(276.0, ot["sec_c"][1], 276.0, 109.5)
s.gnd(276.0, 109.5)
s.wire(jspk["norm"][0], jspk["norm"][1], 286.0, jspk["norm"][1])
s.wire(286.0, jspk["norm"][1], 286.0, jspk["sleeve"][1])
s.wire(jspk["sleeve"][0], jspk["sleeve"][1], 286.0, jspk["sleeve"][1])
s.junction(286.0, jspk["sleeve"][1])
s.wire(286.0, jspk["sleeve"][1], 286.0, 110.0)
s.gnd(286.0, 110.0)
s.wire(jext["sleeve"][0], jext["sleeve"][1], 286.0, jext["sleeve"][1])
s.wire(286.0, jext["sleeve"][1], 286.0, 125.5)
s.gnd(286.0, 125.5)

# ---- Power supply (mains side, 5U4GA, standby, two parallel 16 uF cans) -
MY = 212.0
s.text("Power supply — 5U4GA full-wave rectifier, no choke, RC droppers 2.5k / 10k", 24, 188, 1.5)

pt = s.pt("T1", "PT", 84.0, MY)

# Mains side (both pages): AC switch in one lead, 3 A fuse in the other.
# Two-position SPDT ground switch throws CGND (.05 uF 600 V) to either mains
# lead on the cord side of both SW1 and F1.
s.glabel("MAINS A", 20.0, MY - 5.08, 180)
sw1l, sw1r = s.switch("SW1", "AC switch", 54.0, MY - 5.08, lx=-5.2, ly=-5.5)
s.wire(20.0, MY - 5.08, sw1l, MY - 5.08)
s.wire(sw1r, MY - 5.08, pt["pri1"][0], MY - 5.08)

s.glabel("MAINS B", 20.0, MY + 5.08, 180)
f1l, f1r = s.fuse("F1", "3 A", 54.0, MY + 5.08, lx=-2.8, ly=4.5)
s.wire(20.0, MY + 5.08, f1l, MY + 5.08)
s.wire(f1r, MY + 5.08, pt["pri2"][0], MY + 5.08)

YG = MY + 26.0          # 238.0
s.gnd(34.0, YG)
cgl, cgr = s.series_h("C", "CGND", ".05u 600V", 42.0, YG)
s.wire(34.0, YG, cgl, YG)
s.sym("SWITCH", "SW3", "ground switch", 56.0, YG, lx=-5.0, ly=-6.0)
s.wire(cgr, YG, 50.92, YG)
# Closed contact -> MAINS B (cord side of F1), where the schematic page rests it
s.junction(30.0, MY + 5.08)
s.wire(30.0, MY + 5.08, 30.0, YG - 11.0)
s.wire(30.0, YG - 11.0, 61.08, YG - 11.0)
s.wire(61.08, YG - 11.0, 61.08, YG)
# Open throw, 4 mm below pin 2 -> MAINS A (cord side of SW1)
s.junction(24.0, MY - 5.08)
s.wire(24.0, MY - 5.08, 24.0, YG + 9.0)
s.wire(24.0, YG + 9.0, 61.08, YG + 9.0)
s.wire(61.08, YG + 9.0, 61.08, YG + 4.0)

# HT secondary + SPST standby switch in HT centre tap to ground
s.wire(pt["ht_a"][0], pt["ht_a"][1], 99.0, pt["ht_a"][1])
s.glabel("HT_A", 99.0, pt["ht_a"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], 99.0, pt["ht_b"][1])
s.glabel("HT_B", 99.0, pt["ht_b"][1], 0)
sw2l, sw2r = s.switch("SW2", "standby", 107.0, MY, lx=-4.0, ly=5.5)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], sw2l, MY)
s.wire(sw2r, MY, 117.0, MY)
s.gnd(117.0, MY)

# 5U4GA full-wave rectifier
for x, ref, ht in [(136.0, "V6A", "HT_A"), (150.0, "V6B", "HT_B")]:
    s.glabel(ht, x, 198.0, 90)
    s.wire(x, 198.0, x, 200.38)
    s.diode_tube(ref, "5U4GA", x, 208.0, lx=(-11.6 if ref == "V6A" else 6.0))
    s.wire(x, 215.62, x, 218.0)

s.wire(136.0, 218.0, 200.0, 218.0)
s.junction(150.0, 218.0)

# Two parallel 16 uF 450 V reservoir cans on B+1 (+395 V)
for cx, cref in [(166.0, "C11"), (184.0, "C12")]:
    s.junction(cx, 218.0)
    s.sym("C", cref, "16u 450V", cx, 221.81, lx=2.0, ly=0.6)
    s.gnd(cx, 225.62)

s.junction(198.0, 218.0)
s.wire(198.0, 212.0, 198.0, 218.0)
s.glabel("B+1", 198.0, 212.0, 90)

rd1l, rd1r = s.series_h("R", "RD1", "2.5k", 210.0, 218.0)
rd2l, rd2r = s.series_h("R", "RD2", "10k", 250.0, 218.0)
s.wire(198.0, 218.0, rd1l, 218.0)
s.wire(rd1r, 218.0, rd2l, 218.0)
s.junction(224.0, 218.0)
s.wire(224.0, 212.0, 224.0, 218.0)
s.glabel("B+2", 224.0, 212.0, 90)
s.junction(232.0, 218.0)
s.sym("C", "C13", "16u 450V", 232.0, 221.81, lx=2.0, ly=0.6)
s.gnd(232.0, 225.62)

s.wire(rd2r, 218.0, 274.0, 218.0)
s.junction(264.0, 218.0)
s.wire(264.0, 212.0, 264.0, 218.0)
s.glabel("B+3", 264.0, 212.0, 90)
s.sym("C", "C14", "16u 450V", 274.0, 221.81, lx=2.0, ly=0.6)
s.gnd(274.0, 225.62)

# Pilot lamp on the 6.3 V heater supply (one winding leg grounded)
lp = s.lamp("PL1", "pilot", 296.0, 212.0, lx=4.4, ly=-2.0)
s.glabel("6.3V", lp["hi"][0], lp["hi"][1] - 3.0, 90)
s.wire(lp["hi"][0], lp["hi"][1] - 3.0, lp["hi"][0], lp["hi"][1])
s.wire(lp["lo"][0], lp["lo"][1], lp["lo"][0], lp["lo"][1] + 3.0)
s.gnd(lp["lo"][0], lp["lo"][1] + 3.0)

s.note("Omitted: the rectifier-filament winding, the 6.3 V heater winding (one leg grounded) and the tube heaters, plus the internal speaker plugged into JSPK. Jacks are drawn with nothing plugged in. The ground switch has two throws, one to each mains lead.")
s.note("Page differences: layout labels upper input jack 1 (grounded contact) and lower jack 2 (contact to jack 1 tip), while schematic omits 1/2 and reverses the vertical order; layout draws JSPK with a grounded shorting contact and \"EXT. SPKR.\", while schematic draws a plugged speaker with no shorting contact and \"EXTRA 8 Ω SPKR.\".")
s.write(OUT, [
    "Fender \"PRO-AMP\" Model 5E5 — redrawn from published facts, never traced",
])
print(f"wrote {OUT}")
