#!/usr/bin/env python3
"""Generate amps/5e5/schematic.kicad_sch from the stage-template library.

Values and topology per the published Fender "PRO-AMP" Model 5E5 schematic and
layout (no drawing code printed; see amps/5e5/meta.yaml sources). Redrawn from
extracted facts, never traced.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "5e5" / "schematic.kicad_sch"
s = Sch()

# ---- V1 & V2: two full 12AY7 bottles, halves paralleled at P and K --------
# Dual 1 M resistors on each pair of input jacks (no 68 k stoppers). Grids
# stay separate: jack 1 (grounded normalling contact on layout page) feeds
# unit 2 (pin 2); jack 2 (contact to jack 1's tip) feeds unit 1 (pin 7).
# Normalling contacts are omitted on the labels (documented in bom/notes).
KBUS_PRE = 60.96
PBUS_PRE = 68.58
GX = 109.22
TX = 92.71

channels = [
    (62,  "INST", "V1", "RG1", "RG2", "RL1", "C1", "VR1", 66,
     dict(rot=180, lx=2.6, ly=-6.2, label_rot=0)),
    (128, "MIC",  "V2", "RG3", "RG4", "RL2", "C2", "VR2", 138,
     dict(mirror="y", lx=2.6, ly=6.0)),
]

for idx, (ya, jack, vref, gref1, gref2, plref, cref, vpot, vy, pkw) in enumerate(channels):
    yb = ya + 26
    ymid = (ya + yb) / 2
    # Input jack 1 -> upper triode (unit 2, pins 1-2-3)
    s.glabel(f"{jack} 1", 24, ya, 180)
    s.wire(24, ya, 45.72, ya)
    s.junction(31.75, ya)
    s.sym("R", gref1, "1M", 31.75, ya + 3.81, lx=-6.8, ly=0.6)
    s.gnd(31.75, ya + 7.62)

    # Input jack 2 -> lower triode (unit 1, pins 6-7-8) + 1 M link to jack 1
    s.glabel(f"{jack} 2", 24, yb, 180)
    s.wire(24, yb, 45.72, yb)
    s.junction(38.1, ya)
    s.junction(38.1, yb)
    s.wire(38.1, ya, 38.1, ymid - 3.81)
    s.sym("R", gref2, "1M", 38.1, ymid, lx=-6.8, ly=0.6)
    s.wire(38.1, ymid + 3.81, 38.1, yb)

    ta = s.triode(f"{vref}A", "12AY7", 53.34, ya, lx=-11.6, ly=-6.6, unit=2)
    tb = s.triode(f"{vref}B", "12AY7", 53.34, yb, lx=-11.6, ly=6.6, unit=1)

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
    cl, cr = s.series_h("C", cref, ".1u 400V", 78.74, vy)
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

# Single-knob Tone blend off Instrument volume wiper (TX = 92.71)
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
t3a = s.triode("V3A", "12AX7", 125.73, 102, lx=6.0, ly=-6.6, unit=2)
s.wire(GX, 102, t3a["g"][0], 102)
s.plate_load("RL3", "100k", t3a["p"], "B+3")
s.wire(t3a["k"][0], t3a["k"][1], t3a["k"][0], t3a["k"][1] + 2.54)
s.shunt_rc("RK2", "1.5k", "C9", "25u 25V", t3a["k"][0], t3a["k"][1] + 2.54)

# ---- V3B: 12AX7 split-load cathodyne PI (unit 1, pins 6-7-8) ------------
pty3 = t3a["p"][1] - 3.48
s.junction(t3a["p"][0], pty3)
c5l, c5r = s.series_h("C", "C5", ".02u 600V", 142.24, pty3)
s.wire(t3a["p"][0], pty3, c5l, pty3)
s.wire(c5r, pty3, 154.94, pty3)
s.wire(154.94, pty3, 154.94, 102)
tpi = s.triode("V3B", "12AX7", 165.1, 102, lx=6.0, ly=-6.6, unit=1)
s.wire(154.94, 102, tpi["g"][0], 102)
s.plate_load("RL4", "56k", tpi["p"], "B+3")

# Cathodyne bias stack: K -> 1.5k -> J -> 56k -> gnd; 1 M leak to J
s.wire(165.1, tpi["k"][1], 165.1, 113.03)
s.sym("R", "RKA", "1.5k", 165.1, 116.84, lx=2.0)
s.junction(165.1, 120.65)
s.sym("R", "RKB", "56k", 165.1, 124.46, lx=-8.8, ly=0.8)
s.gnd(165.1, 128.27)
s.junction(154.94, 102)
s.wire(154.94, 102, 154.94, 113.03)
s.sym("R", "RGPI", "1M", 154.94, 116.84, lx=-7.8, ly=0.6)
s.wire(154.94, 120.65, 165.1, 120.65)

# ---- Output couplers + 6L6GB pair (cathode-biased, no NFB/Presence) -----
pty_pi = tpi["p"][1]
s.junction(tpi["p"][0], pty_pi)
c6l, c6r = s.series_h("C", "C6", ".1u 400V", 177.8, pty_pi)
s.wire(tpi["p"][0], pty_pi, c6l, pty_pi)
s.wire(c6r, pty_pi, 185.42, pty_pi)
s.wire(185.42, pty_pi, 185.42, 82)

s.junction(165.1, 113.03)
c7l, c7r = s.series_h("C", "C7", ".1u 200V", 177.8, 113.03)
s.wire(165.1, 113.03, c7l, 113.03)
s.wire(c7r, 113.03, 185.42, 113.03)
s.wire(185.42, 113.03, 185.42, 126)

kpin6 = {}
for y, vref, gl, st in [(82, "V4", "RG6A", "R1s"), (126, "V5", "RG6B", "R2s")]:
    s.wire(185.42, y, 189.23, y)
    s.junction(189.23, y)
    s.sym("R", gl, "220k", 189.23, y + 3.81, lx=-9.2, ly=0.8)
    s.gnd(189.23, y + 7.62)
    sl, sr = s.series_h("R", st, "1.5k", 196.85, y)
    s.wire(189.23, y, sl, y)
    p = s.pentode(vref, "6L6GB", 209.55, y)
    kpin6[vref] = p["k"]
    s.wire(sr, y, p["g1"][0], y)
    s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 3.81, p["g2"][1])
    s.glabel("B+2", p["g2"][0] + 3.81, p["g2"][1], 0)

# Shared 250 R / 10 W cathode bias bypassed by 25 uF / 25 V
KBUS = 231.14
s.wire(kpin6["V4"][0], kpin6["V4"][1], 209.55, 93)
s.wire(209.55, 93, KBUS, 93)
s.wire(kpin6["V5"][0], kpin6["V5"][1], 209.55, 137)
s.wire(209.55, 137, KBUS, 137)
s.wire(KBUS, 93, KBUS, 141)
s.junction(KBUS, 137)
s.shunt_rc("RK66", "250 10W", "C10", "25u 25V", KBUS, 141)

# ---- Output transformer + speaker ---------------------------------------
ot = s.ot_pp("T2", "~4.3k:8", 252.73, 104)
s.wire(209.55, 82 - 0.635 - 7.62, 209.55, 71.12)
s.wire(209.55, 71.12, ot["pri_a"][0], 71.12)
s.wire(ot["pri_a"][0], 71.12, ot["pri_a"][0], ot["pri_a"][1])
s.wire(209.55, 126 - 0.635 - 7.62, 209.55, 115.57)
s.wire(209.55, 115.57, 238.76, 115.57)
s.wire(238.76, 115.57, 238.76, ot["pri_b"][1])
s.wire(238.76, ot["pri_b"][1], ot["pri_b"][0], ot["pri_b"][1])
s.wire(ot["ct"][0], ot["ct"][1], 241.3, 104)
s.wire(241.3, 104, 241.3, 99.5)
s.glabel("B+1", 241.3, 99.5, 90)
jk = s.jack("SPKR", "15in 8R", 270.51, 104, lx=-2.0, ly=-6.6)
s.wire(ot["sec_h"][0], ot["sec_h"][1], jk["tip"][0], jk["tip"][1])
s.wire(ot["sec_c"][0], ot["sec_c"][1], jk["sleeve"][0], jk["sleeve"][1])
s.gnd(jk["sleeve"][0], jk["sleeve"][1], 0) if False else s.gnd(ot["sec_c"][0], ot["sec_c"][1] + 2.54)
s.wire(ot["sec_c"][0], ot["sec_c"][1], ot["sec_c"][0], ot["sec_c"][1] + 2.54)
s.text("Extra 8R speaker jack (parallel) omitted", 242, 116, 1.0)

# ---- Power supply (5U4GA, no choke, two parallel 16 uF cans on B+1) -----
s.text("Power supply — 5U4GA full-wave rectifier, no choke, RC droppers 2.5k / 10k", 24, 182, 1.5)
pt = s.pt("T1", "PT", 35.56, 204)
s.wire(pt["pri1"][0], pt["pri1"][1], pt["pri1"][0] - 5, pt["pri1"][1])
s.glabel("MAINS", pt["pri1"][0] - 5, pt["pri1"][1], 180)
s.wire(pt["pri2"][0], pt["pri2"][1], pt["pri2"][0] - 5, pt["pri2"][1])
s.glabel("MAINS N", pt["pri2"][0] - 5, pt["pri2"][1], 180)
s.wire(pt["ht_a"][0], pt["ht_a"][1], pt["ht_a"][0] + 6, pt["ht_a"][1])
s.glabel("HT_A", pt["ht_a"][0] + 6, pt["ht_a"][1], 0)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], pt["ht_ct"][0] + 6, pt["ht_ct"][1])
s.gnd(pt["ht_ct"][0] + 6, pt["ht_ct"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], pt["ht_b"][0] + 6, pt["ht_b"][1])
s.glabel("HT_B", pt["ht_b"][0] + 6, pt["ht_b"][1], 0)

for x, ref, ht in [(78.74, "V6A", "HT_A"), (91.44, "V6B", "HT_B")]:
    s.glabel(ht, x, 189.23, 90)
    s.wire(x, 189.23, x, 192.04)
    s.diode_tube(ref, "5U4GA", x, 199.66, lx=(-11.6 if ref == "V6A" else 6.0))
    s.wire(x, 207.28, x, 209.55)

s.wire(78.74, 209.55, 134.62, 209.55)
s.junction(91.44, 209.55)

# Two parallel 16 uF 450 V filter cans on B+1 (+395 V)
for cx, cref in [(105.41, "C11"), (116.84, "C12")]:
    s.junction(cx, 209.55)
    s.sym("C", cref, "16u 450V", cx, 213.36, lx=2.0, ly=0.6)
    s.gnd(cx, 217.17)

s.junction(128.27, 209.55)
s.wire(128.27, 206.5, 128.27, 209.55)
s.glabel("B+1", 128.27, 206.5, 90)

rd1l, rd1r = s.series_h("R", "RD1", "2.5k", 138.43, 209.55)
s.wire(128.27, 209.55, rd1l, 209.55)
s.wire(rd1r, 209.55, 167.64, 209.55)
s.junction(151.13, 209.55)
s.wire(151.13, 206.5, 151.13, 209.55)
s.glabel("B+2", 151.13, 206.5, 90)
s.junction(157.48, 209.55)
s.sym("C", "C13", "16u 450V", 157.48, 213.36, lx=2.0, ly=0.6)
s.gnd(157.48, 217.17)

rd2l, rd2r = s.series_h("R", "RD2", "10k", 171.45, 209.55)
s.wire(rd2r, 209.55, 190.5, 209.55)
s.junction(184.15, 209.55)
s.wire(184.15, 206.5, 184.15, 209.55)
s.glabel("B+3", 184.15, 206.5, 90)
s.sym("C", "C14", "16u 450V", 190.5, 213.36, lx=2.0, ly=0.6)
s.gnd(190.5, 217.17)

s.note("Heaters (6.3 V, grounded leg), pilot lamp, mains fuse/switches, ground switch/cap and HT-CT standby switch omitted — see parts list and notes")
s.note("Input jack normalling contacts omitted: layout labels upper jack 1 (grounded contact) and lower jack 2 (contact to jack 1 tip); schematic reverses the vertical order")
s.write(OUT, [
    "Fender \"PRO-AMP\" Model 5E5 — redrawn from published facts, never traced",
])
print(f"wrote {OUT}")
