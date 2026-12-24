#!/usr/bin/env python3
"""Generate amps/5c5/schematic.kicad_sch from the stage-template library.

Values and topology per both pages of the published Fender "Pro-Amp" Model 5C5
PDF (see amps/5c5/meta.yaml sources): two grid-leak-biased 6SC7 (12AY7) input
channels with paralleled plates, wiper-fed 1 M volume mixer and single-knob
tone blend, 6SC7 (12AX7) voltage-divider paraphase inverter, cathode-biased
6L6G push-pull pair, 5U4G full-wave rectifier, two 10 k droppers, no choke.

Redrawn from circuit facts — never a trace of a factory drawing.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "5c5" / "schematic.kicad_sch"
s = Sch()

# ============================ NOTES BAND =============================
s.note("Tube markings: both pages letter V1 and V2 \"6SC7 (12AY7)\" and V3 "
       "\"6SC7 (12AX7)\", with the note \"LATEST MODELS USE 12 VOLT GLASS "
       "MINIATURES IN PLACE OF 6SC7s\". \"12 VOLT\" refers to the 12-series "
       "tube prefix; the heater winding is labelled 6.3 V and every tube runs "
       "on 6.3 V with one side grounded.")
s.note("No voltage chart: neither factory page prints any voltage readings. "
       "The layout carries the boilerplate \"VALUES SHOWN + OR - 20%\" notice "
       "with no chart. Transformer numbers 6516 (power) and 1846 (output) "
       "appear on the schematic only; the layout labels lead colors instead.")
s.note("Layout-only notes: early models have only one speaker jack, and later "
       "models add a 1 MΩ feedback resistor from the voice coil to the second "
       "6L6G grid (not drawn on either page). The layout also prints 600 V on "
       "CT1 and mica on CT2.")
s.note("V1 and V2 tie both plates together and ground their shared cathodes; "
       "each input feeds its own grid via 0.1 µF · 200 V and a 5 MΩ leak "
       "(grid-leak bias, no cathode resistor). On the layout, each input jack "
       "grounds its tip when unplugged; the schematic shares one shorting bar "
       "per pair.")
s.note("Omitted here (listed in the parts list): the 6.3 V heater chain, "
       "pilot lamp, mains switch, 2 A fuse, 0.05 µF · 600 V line-to-chassis "
       "capacitor, and external speaker jack. Do not build the line cap; it "
       "predates grounded three-wire practice.")
s.note("Designators are this site's own (the factory sheets print none): RL "
       "plate load, RK cathode resistor, RD dropper, RG grid leak, CC coupler, "
       "CF filter or plate cap, CT tone cap, RP paraphase divider.")

# ============================ V1 & V2 PREAMPS ========================
s.caption("Two-channel front end — paralleled 6SC7 (12AY7) plates, grid-leak bias", 16, 62, 1.55)

# Channel 1 (top): V1A (y=80) and V1B (y=104) — plates tied, cathodes grounded
# Channel 2 (bottom): V2A (y=128) and V2B (y=152)
for ch, (ya, yb, in_lbl, c_a, c_b, rg_a, rg_b, vref, rlref, ccref) in enumerate([
    (80, 104, "CH1", "C1", "C2", "RG1", "RG2", "V1", "RL1", "CC1"),
    (128, 152, "CH2", "C3", "C4", "RG3", "RG4", "V2", "RL2", "CC2"),
]):
    # Input A
    s.glabel(f"{in_lbl} IN1", 16, ya, 180)
    cl, cr = s.series_h("C", c_a, ".1u 200V", 28, ya)
    s.wire(16, ya, cl, ya)
    ta = s.triode(f"{vref}A", "12AY7", 54, ya, lx=6.0, ly=-6.4)
    s.wire(cr, ya, ta["g"][0], ya)
    s.junction(38, ya)
    s.sym("R", rg_a, "5M", 38, ya + 3.81, lx=-6.2, ly=0.0)
    s.gnd(38, ya + 7.62)
    s.gnd(ta["k"][0], ta["k"][1])

    # Input B
    s.glabel(f"{in_lbl} IN2", 16, yb, 180)
    cl, cr = s.series_h("C", c_b, ".1u 200V", 28, yb)
    s.wire(16, yb, cl, yb)
    tb = s.triode(f"{vref}B", "12AY7", 54, yb, lx=6.0, ly=-6.4)
    s.wire(cr, yb, tb["g"][0], yb)
    s.junction(38, yb)
    s.sym("R", rg_b, "5M", 38, yb + 3.81, lx=-6.2, ly=0.0)
    s.gnd(38, yb + 7.62)
    s.gnd(tb["k"][0], tb["k"][1])

    # Tie plates together on the right side of the bottle
    px = 68
    py_a = ya - 10.16
    py_b = yb - 10.16
    s.wire(ta["p"][0], ta["p"][1], ta["p"][0], py_a)
    s.wire(ta["p"][0], py_a, px, py_a)
    s.wire(tb["p"][0], tb["p"][1], tb["p"][0], py_b)
    s.wire(tb["p"][0], py_b, px, py_b)
    s.wire(px, py_a, px, py_b)
    s.junction(px, py_a)

    # Plate load up to B+3
    s.sym("R", rlref, "250k", px, py_a - 3.81, lx=2.0, ly=-0.5)
    s.wire(px, py_a - 7.62, px, py_a - 10.16)
    s.glabel("B+3", px, py_a - 10.16, 90)

    # Coupler off the tied-plate bus
    cy = py_a
    ccl, ccr = s.series_h("C", ccref, ".1u 600V", 80, cy)
    s.wire(px, cy, ccl, cy)
    s.wire(ccr, cy, 94.92, cy)

# ============================ VOLUME MIXER + TONE ====================
s.caption("Wiper-fed mixer & tone blend", 74, 62, 1.55)
# VR1 (Ch 1 volume, wiper at x=94.92, y=71.84) — rot=180 puts wiper on left!
vy1 = 69.84
vy2 = 117.84
vy_mix = 96.0
s.sym("POT", "VR1", "1M vol", 100, vy1, rot=180, lx=2.6, ly=-5.8, label_rot=0)
s.gnd(100, vy1 - 3.81, 90)             # cold lug (top) to ground
s.wire(100, vy1 + 3.81, 100, vy_mix)   # hot lug (bottom) -> mixing bus

# VR2 (Ch 2 volume, wiper at x=94.92, y=117.84)
s.sym("POT", "VR2", "1M vol", 100, vy2, rot=180, lx=2.6, ly=-5.8, label_rot=0)
s.gnd(100, vy2 + 3.81)                 # cold lug (bottom) to ground
s.wire(100, vy2 - 3.81, 100, vy_mix)   # hot lug (top) -> mixing bus
s.junction(100, vy_mix)

# VR3 (1M tone blend): wiper on mixing bus (G3A); top end via CT1 (.005u 600V)
# to ground; bottom end via CT2 (500p mica) to Ch 1 coupler node (x=88, y=71.84).
s.sym("POT", "VR3", "1M tone", 118, 126, rot=180, lx=2.8, ly=-5.8, label_rot=0)
s.wire(112.92, 126, 112.92, vy_mix)
s.junction(112.92, vy_mix)
# Top lug -> CT1 -> ground
s.wire(118, 122.19, 118, 120)
s.sym("C", "CT1", ".005u 600V", 118, 116.19, lx=2.4, ly=0.0)
s.gnd(118, 112.38, 90)
# Bottom lug -> CT2 -> Ch 1 coupler node (x=88, vy1)
s.wire(118, 129.81, 118, 134)
s.sym("C", "CT2", "500p", 118, 137.81, lx=2.4, ly=0.0)
s.wire(118, 141.62, 118, 160)
s.wire(118, 160, 88, 160)
s.wire(88, 160, 88, vy1)
s.junction(88, vy1)

# ============================ V3 PARAPHASE PI ========================
s.caption("Paraphase phase inverter — 6SC7 (12AX7)", 128, 62, 1.55)
t3a = s.triode("V3A", "12AX7", 142, vy_mix, lx=6.0, ly=-6.4)
s.wire(100, vy_mix, t3a["g"][0], vy_mix)
s.plate_load("RL3", "250k", t3a["p"], "B+3")

t3b = s.triode("V3B", "12AX7", 162, 142, lx=6.0, ly=-6.4)
s.plate_load("RL4", "250k", t3b["p"], "B+3")

# Shared cathode K3 -> RK3 (2.5k) || CK3 (25u 25V) -> ground
s.wire(t3a["k"][0], t3a["k"][1], 142, 108)
s.wire(142, 108, 150, 108)
s.wire(150, 108, 150, 154)
s.wire(t3b["k"][0], t3b["k"][1], 162, 154)
s.wire(150, 154, 162, 154)
s.junction(162, 154)
s.sym("R", "RK3", "2.5k", 162, 157.81, lx=-7.6, ly=0.0)
s.sym("C", "CK3", "25u 25V", 174, 157.81, lx=2.2, ly=0.0)
s.wire(162, 154, 174, 154)
s.wire(162, 161.62, 174, 161.62)
s.gnd(162, 161.62)

# Plate-to-plate 100 pF capacitor CFP
py3a = t3a["p"][1] - 3.48
py3b = t3b["p"][1] - 3.48
s.junction(142, py3a)
s.wire(142, py3a, 174.19, py3a)
s.junction(154, py3a)
s.wire(154, py3a, 154, 96)
s.sym("C", "CFP", "100p", 154, 99.81, lx=2.0, ly=0.0)
s.wire(154, 103.62, 154, py3b)
s.wire(154, py3b, 174.19, py3b)
s.junction(162, py3b)

# ============================ COUPLERS + DIVIDER =====================
l3, r3 = s.series_h("C", "CC3", ".05u 600V", 178, py3a)
s.wire(r3, py3a, 194, py3a)
s.junction(194, py3a)
s.wire(194, py3a, 194, 80)

l4, r4 = s.series_h("C", "CC4", ".05u 600V", 178, py3b)
s.wire(r4, py3b, 194, py3b)
s.junction(194, py3b)
s.wire(194, py3b, 194, 144)

# Paraphase voltage divider at x=194:
# G4 (y=py3a) -> RPA (250k) -> G3B (y=114) -> RPT (6.8k) -> GND
# G5 (y=py3b) -> RPB (250k) -> GND
s.sym("R", "RPA", "250k", 194, py3a + 12, lx=-10.0, ly=0.0)
s.wire(194, py3a, 194, py3a + 8.19)
s.wire(194, py3a + 15.81, 194, 114)
s.junction(194, 114)
s.wire(194, 114, 205, 114)
s.sym("R", "RPT", "6.8k", 205, 117.81, lx=2.0, ly=0.0)
s.gnd(205, 121.62)
# Return G3B tap back to V3B grid
s.wire(194, 114, 146, 114)
s.wire(146, 114, 146, 142)
s.wire(146, 142, t3b["g"][0], 142)

# RPB from G5 (y=py3b) down to ground cleanly offset from the y=114 tap
s.sym("R", "RPB", "250k", 194, 123.5, lx=-10.0, ly=0.0)
s.wire(194, 127.31, 194, py3b)
s.wire(194, 119.69, 194, 118.5)
s.wire(194, 118.5, 198.5, 118.5)
s.gnd(198.5, 118.5, 0)

# ============================ 6L6G OUTPUT + OT 1846 ==================
s.caption("Output — cathode-biased 6L6G pair & OT 1846", 206, 62, 1.55)
kpin = {}
ppin = {}
for g1y, vref in [(80, "V4"), (144, "V5")]:
    p = s.pentode(vref, "6L6G", 222, g1y, lx=6.2, ly=-7.6)
    s.wire(194, g1y, p["g1"][0], g1y)
    kpin[vref] = p["k"]
    ppin[vref] = p["p"]
    s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 3.0, p["g2"][1])
    s.glabel("B+2", p["g2"][0] + 3.0, p["g2"][1], 0)

# Shared cathode K66 -> RKO (250 10W) || CKO (25u 25V) -> ground
s.wire(kpin["V4"][0], kpin["V4"][1], 222, 92)
s.wire(222, 92, 210, 92)
s.wire(210, 92, 210, 156)
s.wire(210, 156, 222, 156)
s.wire(kpin["V5"][0], kpin["V5"][1], 222, 156)
s.junction(222, 156)
s.shunt_rc("RKO", "250 10W", "CKO", "25u 25V", 222, 156, dx=9.0)

# Output transformer 1846
ot = s.ot_pp("T2", "1846", 256, 112)
s.wire(ppin["V4"][0], ppin["V4"][1], 222, 68)
s.wire(222, 68, ot["pri_a"][0], 68)
s.wire(ot["pri_a"][0], 68, ot["pri_a"][0], ot["pri_a"][1])

s.wire(ppin["V5"][0], ppin["V5"][1], 222, 132)
s.wire(222, 132, 240, 132)
s.wire(240, 132, 240, ot["pri_b"][1])
s.wire(240, ot["pri_b"][1], ot["pri_b"][0], ot["pri_b"][1])

s.wire(ot["ct"][0], ot["ct"][1], 243, 112)
s.wire(243, 112, 243, 108)
s.glabel("B+1", 243, 108, 90)

# Speaker jack (main shorting jack; ext speaker jack annotation only)
jk = s.jack_sw("SPKR", "15in spkr", 276, 112, lx=3.0, ly=-6.6)
s.wire(ot["sec_h"][0], ot["sec_h"][1], jk["tip"][0], jk["tip"][1])
s.wire(ot["sec_c"][0], ot["sec_c"][1], jk["sleeve"][0], jk["sleeve"][1])
s.wire(jk["norm"][0], jk["norm"][1], jk["sleeve"][0], jk["sleeve"][1])
s.gnd(jk["sleeve"][0], jk["sleeve"][1] + 2.54)
s.wire(jk["sleeve"][0], jk["sleeve"][1], jk["sleeve"][0], jk["sleeve"][1] + 2.54)

# ============================ POWER SUPPLY ===========================
s.caption("Power supply — PT 6516, 5U4G full-wave, 32 µF reservoir, two 10 kΩ droppers (no choke)", 18, 174, 1.5)
pt = s.pt("T1", "6516", 38, 194, lx=-6.35, ly=-11.9)
s.wire(pt["pri1"][0], pt["pri1"][1], 24, pt["pri1"][1])
s.glabel("MAINS", 24, pt["pri1"][1], 180)
s.wire(pt["pri2"][0], pt["pri2"][1], 24, pt["pri2"][1])
s.glabel("MAINS N", 24, pt["pri2"][1], 180)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], 52, pt["ht_ct"][1])
s.gnd(52, pt["ht_ct"][1], 0)
s.wire(pt["ht_a"][0], pt["ht_a"][1], 58, pt["ht_a"][1])
s.glabel("HT_A", 58, pt["ht_a"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], 58, pt["ht_b"][1])
s.glabel("HT_B", 58, pt["ht_b"][1], 0)

RY = 200.0
for x, ref, ht, lx in [(78, "V6A", "HT_A", -11.4), (92, "V6B", "HT_B", 6.0)]:
    s.glabel(ht, x, 179.5, 90)
    s.wire(x, 179.5, x, 184.76)
    s.diode_tube(ref, "5U4G", x, 192.38, lx=lx, ly=-6.4)
    s.wire(x, 200.0, x, RY)

l1, r1 = s.series_h("R", "RD1", "10k", 150, RY)
s.wire(78, RY, l1, RY)
s.junction(92, RY)

# Reservoir: CF1 (16u 450V) || CF2 (16u 450V) on B+1
s.junction(108, RY)
s.sym("C", "CF1", "16u 450V", 108, RY + 3.81, lx=-9.0, ly=0.0)
s.gnd(108, RY + 7.62)

s.junction(124, RY)
s.sym("C", "CF2", "16u 450V", 124, RY + 3.81, lx=2.0, ly=0.0)
s.gnd(124, RY + 7.62)

s.junction(136, RY)
s.wire(136, RY, 136, RY - 6)
s.glabel("B+1", 136, RY - 6, 90)

# RD1 (10k) -> B+2 + CF3 (16u 450V)
s.wire(r1, RY, 172, RY)
s.junction(162, RY)
s.wire(162, RY, 162, RY - 6)
s.glabel("B+2", 162, RY - 6, 90)
s.junction(168, RY)
s.sym("C", "CF3", "16u 450V", 168, RY + 3.81, lx=2.0, ly=0.0)
s.gnd(168, RY + 7.62)

# RD2 (10k) -> B+3 + CF4 (16u 450V)
l2, r2 = s.series_h("R", "RD2", "10k", 184, RY)
s.wire(172, RY, l2, RY)
s.wire(r2, RY, 200, RY)
s.junction(194, RY)
s.wire(194, RY, 194, RY - 6)
s.glabel("B+3", 194, RY - 6, 90)
s.sym("C", "CF4", "16u 450V", 200, RY + 3.81, lx=2.0, ly=0.0)
s.gnd(200, RY + 7.62)

s.write(OUT, [
    "Heaters, pilot lamp, mains switch, 2 A fuse, line cap, and ext. speaker jack omitted — see parts list",
])
print(f"wrote {OUT}")
