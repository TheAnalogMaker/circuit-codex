#!/usr/bin/env python3
"""Generate amps/5b5/schematic.kicad_sch from the stage-template library.

Values and topology per the published Fender "PRO-AMP" schematic (indexed as
Model 5B5; see amps/5b5/meta.yaml sources): four switched input jacks feeding
two grid-leak-biased octal 6SC7 input channels with paralleled plates and
directly grounded common cathodes, wiper-fed 1 M volume mixer and single-knob
tone blend (VR3 wiper on Channel 2's coupler node, CT2 250 pF 600 V mica to
the mixing bus, CT1 0.01 uF 600 V to ground), 6SC7 voltage-divider paraphase
inverter (250 k / 7 k divider, 100 pF 1000 V plate-to-plate cap, no NFB),
cathode-biased 6L6 push-pull pair (listed as 6L6G), OT #2587 wired directly
to the ungrounded loudspeaker secondary, PT #6516 with 2 A fuse, SPST AC
switch, and 0.01 uF 600 V line-to-chassis cap on the transformer side of the
fuse, 5U4 full-wave rectifier (modeled as 5U4G), four 20 uF 450 V filter caps
(two parallel on B+1 for 40 uF reservoir, one on B+2, one on B+3), and two
10 k droppers (no choke, no pilot lamp).

Redrawn from circuit facts — never a trace of a factory drawing.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "5b5" / "schematic.kicad_sch"
s = Sch()

# ============================ NOTES BAND =============================
s.note("No voltage chart: the factory \"PRO-AMP\" sheet prints no DC voltages. "
       "B+1 [370 V] is assumed, borrowed from the later cathode-biased 5D5 Pro "
       "and 5D4 Super layouts; blue figures are simulated.")
s.note("Legend items 1–19: the factory sheet uses shared item numbers rather "
       "than unique designators; functional refs here are ours. Legend item 16 "
       "(Pwr. Trans. #6516) appears in the legend only, not beside the symbol. "
       "Tubes are lettered 6SC7, 6L6 and 5U4 with no pin numbers printed; octal "
       "pins (8S, 7AC, 5T) and upper/lower 6SC7 halves are ours.")
s.note("The 45.7 V at the V1 and V2 plates is too low. The 6SC7 model has no "
       "grid current, so it leaves out the small negative contact bias these "
       "5 MΩ grid-leak stages develop; a real amp should read higher.")
s.note("Controls: the sheet prints no labels, tapers or direction of rotation. "
       "Clockwise = louder on VR1/VR2 and the 250 pF end of VR3 at clockwise are "
       "our reading. VR3's wiper joins Channel 2 only, so clockwise is brighter "
       "on Channel 2 but mostly duller on Channel 1.")
s.note("Output and speaker: T2 (#2587) secondary runs straight to the speaker "
       "(item 15, \"Pro-Amp spkr.\") with two dots on the leads, no speaker "
       "jack and neither secondary lead grounded.")
s.note("Safety note: CGND (0.01 µF · 600 V, item 19) sits on the transformer "
       "side of F1 (2 A) to chassis, with no safety ground drawn. Do not "
       "build that mains arrangement; it predates grounded three-wire practice.")

# ============================ V1 & V2 PREAMPS ========================
s.caption("Two-channel front end — paralleled 6SC7 plates, grid-leak bias", 12, 60, 1.55)

# Channel 1 (top): V1A (y=80) and V1B (y=104) — plates tied, common cathode pin 6 grounded
# Channel 2 (bottom): V2A (y=128) and V2B (y=152)
JX = 14.0
CX = JX + 5.08   # mirrored jack pin column (19.08)

for ch, (ya, yb, ch_lbl, ja_ref, jb_ref, c_a, c_b, rg_a, rg_b, vref, rlref, ccref) in enumerate([
    (80.0, 104.0, "ch. 1", "J1", "J2", "C1", "C2", "RG1", "RG2", "V1", "RL1", "CC1"),
    (128.0, 152.0, "ch. 2", "J3", "J4", "C3", "C4", "RG3", "RG4", "V2", "RL2", "CC2"),
]):
    # Input A: switched jack (tip shorted to ground when unplugged) -> .05u 600V -> grid + 5M leak
    ja = s.jack_sw(ja_ref, f"{ch_lbl} in 1", JX, ya + 2.54, mirror=True, lx=-13.0, ly=-6.6)
    s.wire(CX, ja["norm"][1], CX + 3.0, ja["norm"][1])
    s.wire(CX + 3.0, ja["norm"][1], CX + 3.0, ja["sleeve"][1])
    s.wire(CX, ja["sleeve"][1], CX + 3.0, ja["sleeve"][1])
    s.junction(CX + 3.0, ja["sleeve"][1])
    s.gnd(CX + 3.0, ja["sleeve"][1], 0)

    cl, cr = s.series_h("C", c_a, ".05u 600V", 36.0, ya)
    s.wire(CX, ya, cl, ya)
    ta = s.triode(f"{vref}A", "6SC7", 64.0, ya, unit=1, lx=6.0, ly=-6.4)
    s.wire(cr, ya, ta["g"][0], ya)
    s.junction(47.0, ya)
    s.sym("R", rg_a, "5M", 47.0, ya + 3.81, lx=-6.2, ly=0.0)
    s.gnd(47.0, ya + 7.62)
    s.gnd(ta["k"][0], ta["k"][1])

    # Input B: switched jack (tip shorted to ground when unplugged) -> .05u 600V -> grid + 5M leak
    jb = s.jack_sw(jb_ref, f"{ch_lbl} in 2", JX, yb + 2.54, mirror=True, lx=-13.0, ly=-6.6)
    s.wire(CX, jb["norm"][1], CX + 3.0, jb["norm"][1])
    s.wire(CX + 3.0, jb["norm"][1], CX + 3.0, jb["sleeve"][1])
    s.wire(CX, jb["sleeve"][1], CX + 3.0, jb["sleeve"][1])
    s.junction(CX + 3.0, jb["sleeve"][1])
    s.gnd(CX + 3.0, jb["sleeve"][1], 0)

    cl, cr = s.series_h("C", c_b, ".05u 600V", 36.0, yb)
    s.wire(CX, yb, cl, yb)
    tb = s.triode(f"{vref}B", "6SC7", 64.0, yb, unit=2, lx=6.0, ly=-6.4)
    s.wire(cr, yb, tb["g"][0], yb)
    s.junction(47.0, yb)
    s.sym("R", rg_b, "5M", 47.0, yb + 3.81, lx=-6.2, ly=0.0)
    s.gnd(47.0, yb + 7.62)
    s.gnd(tb["k"][0], tb["k"][1])

    # Tie plates together on the right side of the bottle
    px = 78.0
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
    ccl, ccr = s.series_h("C", ccref, ".05u 600V", 92.0, cy)
    s.wire(px, cy, ccl, cy)
    s.wire(ccr, cy, 108.92, cy)

# ============================ VOLUME MIXER + TONE ====================
s.caption("Wiper-fed mixer & tone blend", 86, 60, 1.55)
vy1 = 69.84
vy2 = 117.84
vy_mix = 93.0
VX = 114.0   # volume pots column (wipers at 108.92)
TX = 136.0   # tone pot column (right of volume pots, matching factory sheet)

# VR1 (Ch 1 volume): rot=180 -> wiper left (108.92), pin 3 top (GND), pin 1 bottom (mix bus)
s.sym("POT", "VR1", "1M vol", VX, vy1, rot=180, lx=2.6, ly=-5.8, label_rot=0)
s.gnd(VX, vy1 - 3.81, 90)
s.wire(VX, vy1 + 3.81, VX, vy_mix)

# VR2 (Ch 2 volume): mirror="y" -> wiper left (108.92), pin 1 top (mix bus), pin 3 bottom (GND)
s.sym("POT", "VR2", "1M vol", VX, vy2, mirror="y", lx=2.6, ly=-5.8, label_rot=0)
s.gnd(VX, vy2 + 3.81)
s.wire(VX, vy2 - 3.81, VX, vy_mix)
s.junction(VX, vy_mix)

# VR3 (1M tone blend): mirror="y" -> pin 1 top (CW = CT2 250p 600V mica to mixing bus G3A),
# pin 2 wiper left (routed cleanly below VR2 ground to CC2 / VR2 wiper junction),
# pin 3 bottom (CCW = CT1 .01u 600V to ground).
vy_tone = 117.0
s.junction(TX, vy_mix)
s.wire(TX, vy_mix, TX, 101.19)
s.sym("C", "CT2", "250p 600V", TX, 105.0, lx=2.4, ly=0.0)
s.wire(TX, 108.81, TX, vy_tone - 3.81)
s.sym("POT", "VR3", "1M tone", TX, vy_tone, mirror="y", lx=2.6, ly=-5.8, label_rot=0)
s.wire(TX, vy_tone + 3.81, TX, 126.19)
s.sym("C", "CT1", ".01u 600V", TX, 130.0, lx=2.4, ly=0.0)
s.gnd(TX, 133.81)

# Tone wiper return to CC2 / VR2 wiper node, passing well below VR2's ground sign (y=121.65)
s.junction(103.0, vy2)
s.wire(103.0, vy2, 103.0, 133.0)
s.wire(103.0, 133.0, 126.0, 133.0)
s.wire(126.0, 133.0, 126.0, vy_tone)
s.wire(126.0, vy_tone, TX - 5.08, vy_tone)

# ============================ V3 PARAPHASE PI ========================
s.caption("Paraphase phase inverter — 6SC7", 156, 60, 1.55)
t3a = s.triode("V3A", "6SC7", 168.0, vy_mix, unit=1, lx=6.0, ly=-6.4)
s.wire(VX, vy_mix, t3a["g"][0], vy_mix)
s.plate_load("RL3", "250k", t3a["p"], "B+3")

t3b = s.triode("V3B", "6SC7", 186.0, 144.0, unit=2, lx=6.0, ly=-6.4)
s.plate_load("RL4", "250k", t3b["p"], "B+3")

# Shared common cathode K3 (6SC7 pin 6) -> RK3 (2.5k) || CK3 (25u 25V) -> ground
# Routed at x=156 so it stays well clear of CT1/VR3 (x=136) and V3B's grid return (x=170)
s.wire(t3a["k"][0], t3a["k"][1], 168.0, 106.0)
s.wire(168.0, 106.0, 156.0, 106.0)
s.wire(156.0, 106.0, 156.0, 156.0)
s.wire(156.0, 156.0, 186.0, 156.0)
s.wire(t3b["k"][0], t3b["k"][1], 186.0, 156.0)
s.junction(186.0, 156.0)
s.sym("R", "RK3", "2.5k", 186.0, 159.81, lx=-7.6, ly=0.0)
s.sym("C", "CK3", "25u 25V", 198.0, 159.81, lx=2.2, ly=0.0)
s.wire(186.0, 156.0, 198.0, 156.0)
s.wire(186.0, 163.62, 198.0, 163.62)
s.gnd(186.0, 163.62)

# Plate-to-plate 100 pF 1000 V capacitor CFP (right of RL4, clear of V3A/V3B)
py3a = t3a["p"][1] - 3.48   # 81.90
py3b = t3b["p"][1] - 3.48   # 132.90
s.junction(168.0, py3a)
s.wire(168.0, py3a, 204.19, py3a)
s.junction(196.0, py3a)
s.wire(196.0, py3a, 196.0, 100.19)
s.sym("C", "CFP", "100p 1000V", 196.0, 104.0, lx=2.0, ly=0.0)
s.wire(196.0, 107.81, 196.0, py3b)
s.wire(186.0, py3b, 204.19, py3b)
s.junction(186.0, py3b)
s.junction(196.0, py3b)

# ============================ COUPLERS + DIVIDER =====================
l3, r3 = s.series_h("C", "CC3", ".05u 600V", 208.0, py3a)
s.wire(r3, py3a, 226.0, py3a)
s.junction(226.0, py3a)

l4, r4 = s.series_h("C", "CC4", ".05u 600V", 208.0, py3b)
s.wire(r4, py3b, 226.0, py3b)
s.wire(226.0, py3b, 226.0, 144.0)
s.junction(226.0, 144.0)

# Paraphase voltage divider at x=226:
# G4 (y=py3a) -> RPA (250k) -> G3B (y=112) -> RPT (7k) -> GND
# G5 (y=144) -> RPB (250k) -> GND
s.sym("R", "RPA", "250k", 226.0, 96.0, lx=-10.0, ly=0.0)
s.wire(226.0, py3a, 226.0, 92.19)
s.wire(226.0, 99.81, 226.0, 112.0)
s.junction(226.0, 112.0)
s.sym("R", "RPT", "7k", 226.0, 119.0, lx=2.2, ly=0.0)
s.wire(226.0, 112.0, 226.0, 115.19)
s.gnd(226.0, 122.81)

# Return G3B tap cleanly back to V3B grid (x=170, clear of K3 bus at x=156)
s.wire(226.0, 112.0, 170.0, 112.0)
s.wire(170.0, 112.0, 170.0, 144.0)
s.wire(170.0, 144.0, t3b["g"][0], 144.0)

# RPB (250k) from G5 (y=144) straight down to GND
s.sym("R", "RPB", "250k", 226.0, 152.0, lx=-10.0, ly=0.0)
s.wire(226.0, 144.0, 226.0, 148.19)
s.gnd(226.0, 155.81)

# ============================ 6L6 OUTPUT + OT 2587 ===================
s.caption("Output — cathode-biased 6L6 pair & OT #2587", 236, 60, 1.55)
kpin = {}
ppin = {}
for g1y, vref in [(py3a, "V4"), (144.0, "V5")]:
    p = s.pentode(vref, "6L6G", 256.0, g1y, lx=6.2, ly=-7.6)
    s.wire(226.0, g1y, p["g1"][0], g1y)
    kpin[vref] = p["k"]
    ppin[vref] = p["p"]
    s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 3.0, p["g2"][1])
    s.glabel("B+2", p["g2"][0] + 3.0, p["g2"][1], 0)

# Shared cathode K66 -> RKO (250 10W) || CKO (25u 25V) -> ground
s.wire(kpin["V4"][0], kpin["V4"][1], 256.0, 94.0)
s.wire(256.0, 94.0, 242.0, 94.0)
s.wire(242.0, 94.0, 242.0, 156.0)
s.wire(242.0, 156.0, 256.0, 156.0)
s.wire(kpin["V5"][0], kpin["V5"][1], 256.0, 156.0)
s.junction(256.0, 156.0)
s.shunt_rc("RKO", "250 10W", "CKO", "25u 25V", 256.0, 156.0, dx=10.0)

# Output transformer #2587 (direct two-wire connection to loudspeaker, neither lead grounded)
ot = s.ot_pp("T2", "2587", 292.0, 112.0)
s.wire(ppin["V4"][0], ppin["V4"][1], 256.0, 68.0)
s.wire(256.0, 68.0, ot["pri_a"][0], 68.0)
s.wire(ot["pri_a"][0], 68.0, ot["pri_a"][0], ot["pri_a"][1])

s.wire(ppin["V5"][0], ppin["V5"][1], 256.0, 132.0)
s.wire(256.0, 132.0, 276.0, 132.0)
s.wire(276.0, 132.0, 276.0, ot["pri_b"][1])
s.wire(276.0, ot["pri_b"][1], ot["pri_b"][0], ot["pri_b"][1])

s.wire(ot["ct"][0], ot["ct"][1], 278.0, 112.0)
s.wire(278.0, 112.0, 278.0, 107.0)
s.glabel("B+1", 278.0, 107.0, 90)

# Direct two-wire speaker leads (no jack, neither secondary lead grounded on sheet)
s.wire(ot["sec_h"][0], ot["sec_h"][1], 308.0, ot["sec_h"][1])
s.glabel("SPKR A", 308.0, ot["sec_h"][1], 0)
s.wire(ot["sec_c"][0], ot["sec_c"][1], 308.0, ot["sec_c"][1])
s.glabel("SPKR B", 308.0, ot["sec_c"][1], 0)

# ============================ POWER SUPPLY ===========================
s.caption("Power supply — PT #6516, 5U4 full-wave, 40 µF reservoir (2×20 µF), two 10 kΩ droppers (no choke)", 14, 176, 1.5)
MY = 196.0
pt = s.pt("T1", "6516", 76.0, MY, lx=-6.35, ly=-11.9)

# Mains side: 110 V AC primary with SPST AC switch (item 18) in one leg, 2 A fuse
# (item 17) in the other, and 0.01 uF 600 V line cap (item 19) on the transformer side of F1.
s.glabel("MAINS A", 20.0, pt["pri1"][1], 180)
swl, swr = s.switch("SW1", "AC switch", 42.0, pt["pri1"][1], lx=-5.2, ly=-5.5)
s.wire(20.0, pt["pri1"][1], swl, pt["pri1"][1])
s.wire(swr, pt["pri1"][1], pt["pri1"][0], pt["pri1"][1])

s.glabel("MAINS B", 20.0, pt["pri2"][1], 180)
fl, fr = s.fuse("F1", "2 A", 42.0, pt["pri2"][1], lx=-2.8, ly=4.5)
s.wire(20.0, pt["pri2"][1], fl, pt["pri2"][1])
s.wire(fr, pt["pri2"][1], pt["pri2"][0], pt["pri2"][1])
s.junction(58.0, pt["pri2"][1])
s.wire(58.0, pt["pri2"][1], 58.0, pt["pri2"][1] + 4.19)
s.sym("C", "CGND", ".01u 600V", 58.0, pt["pri2"][1] + 8.0, lx=-14.2, ly=0.0)
s.gnd(58.0, pt["pri2"][1] + 11.81)

# HT secondary (jog HT_B down 4 mm so HT_CT's ground sign has full vertical clearance)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], 92.0, pt["ht_ct"][1])
s.gnd(92.0, pt["ht_ct"][1])
s.wire(pt["ht_a"][0], pt["ht_a"][1], 98.0, pt["ht_a"][1])
s.glabel("HT_A", 98.0, pt["ht_a"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], 87.0, pt["ht_b"][1])
s.wire(87.0, pt["ht_b"][1], 87.0, pt["ht_b"][1] + 4.0)
s.wire(87.0, pt["ht_b"][1] + 4.0, 98.0, pt["ht_b"][1] + 4.0)
s.glabel("HT_B", 98.0, pt["ht_b"][1] + 4.0, 0)

# 5U4G full-wave rectifier (printed "5U4")
RY = 202.0
for x, ref, ht, lx in [(116.0, "V6A", "HT_A", -11.4), (130.0, "V6B", "HT_B", 6.0)]:
    s.glabel(ht, x, 181.5, 90)
    s.wire(x, 181.5, x, 186.76)
    s.diode_tube(ref, "5U4G", x, 194.38, lx=lx, ly=-6.4)
    s.wire(x, 202.0, x, RY)

# Reservoir: CF1 (20u 450V) || CF2 (20u 450V) on B+1 (two separate symbols, 40 uF total)
l1, r1 = s.series_h("R", "RD1", "10k", 192.0, RY)
s.wire(116.0, RY, l1, RY)
s.junction(130.0, RY)

s.junction(146.0, RY)
s.sym("C", "CF1", "20u 450V", 146.0, RY + 3.81, lx=-9.0, ly=0.0)
s.gnd(146.0, RY + 7.62)

s.junction(164.0, RY)
s.sym("C", "CF2", "20u 450V", 164.0, RY + 3.81, lx=2.0, ly=0.0)
s.gnd(164.0, RY + 7.62)

s.junction(178.0, RY)
s.wire(178.0, RY, 178.0, RY - 6.0)
s.glabel("B+1", 178.0, RY - 6.0, 90)

# RD1 (10k) -> B+2 + CF3 (20u 450V)
s.wire(r1, RY, 218.0, RY)
s.junction(206.0, RY)
s.wire(206.0, RY, 206.0, RY - 6.0)
s.glabel("B+2", 206.0, RY - 6.0, 90)
s.junction(214.0, RY)
s.sym("C", "CF3", "20u 450V", 214.0, RY + 3.81, lx=2.0, ly=0.0)
s.gnd(214.0, RY + 7.62)

# RD2 (10k) -> B+3 + CF4 (20u 450V)
l2, r2 = s.series_h("R", "RD2", "10k", 236.0, RY)
s.wire(218.0, RY, l2, RY)
s.wire(r2, RY, 260.0, RY)
s.junction(252.0, RY)
s.wire(252.0, RY, 252.0, RY - 6.0)
s.glabel("B+3", 252.0, RY - 6.0, 90)
s.sym("C", "CF4", "20u 450V", 260.0, RY + 3.81, lx=2.0, ly=0.0)
s.gnd(260.0, RY + 7.62)

s.write(OUT, [
    "5 V rectifier winding, one-leg-grounded 6.3 V filament bus, and loudspeaker omitted — see parts list",
])
print(f"wrote {OUT}")
