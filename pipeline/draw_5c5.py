#!/usr/bin/env python3
"""Generate amps/5c5/schematic.kicad_sch from the stage-template library.

Values and topology per both pages of the published Fender "Pro-Amp" Model 5C5
PDF (see amps/5c5/meta.yaml sources): four switched input jacks feeding two
grid-leak-biased 6SC7 (12AY7) input channels with paralleled plates, wiper-fed
1 M volume mixer and single-knob tone blend, 6SC7 (12AX7) voltage-divider
paraphase inverter, cathode-biased 6L6G push-pull pair, OT 1846 with main
shorting and parallel extension speaker jacks, PT 6516 with mains AC switch,
2 A fuse, and 0.05 uF 600 V line-to-chassis cap, 5U4G full-wave rectifier, two
parallel 16 uF reservoir cans, two 10 k droppers (no choke), and 6.3 V pilot
lamp from layout page 2.

Redrawn from circuit facts — never a trace of a factory drawing.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "5c5" / "schematic.kicad_sch"
s = Sch()

# ============================ NOTES BAND =============================
s.note("Version drawn: the latest one, with miniature preamp tubes (V1, V2 "
       "12AY7; V3 12AX7). Both Fender pages draw 6SC7 octals and give these "
       "types in parentheses. The pins numbered here on V1–V3 are the "
       "miniatures' own; Fender's layout numbers only the octal sockets. The "
       "heaters run at 6.3 V with one side grounded.")
s.note("No voltage chart: neither factory page prints any voltage readings. "
       "B+1 (390 V) is assumed, borrowed from the 5E5-A Pro, a different "
       "circuit. Transformer numbers 6516 (power) and 1846 "
       "(output) appear on page 1 only; page 2 labels power-transformer lead colors instead.")
s.note("Page 1 vs page 2 differences: page 1 draws only one shorting speaker "
       "jack with a mated speaker plug and omits the pilot lamp; page 2 draws "
       "both JSPK (shorting) and parallel JEXT (open), draws PL1 (\"PILOT "
       "LITE\") on the ungrounded 6.3 V heater lead, specifies 600 V on CT1 "
       "and MICA on CT2, and adds two production notes: early models have only "
       "one speaker jack, and later models add a 1 MΩ feedback resistor from "
       "the voice coil to the second 6L6G grid (not drawn on either page, "
       "which do not say which tube is the second). The grounds on JEXT and "
       "PL1 are ours; page 2 does not draw them.")
s.note("The 26.8 V at the V1 and V2 plates is too low. The simulation has no grid current, "
       "so it leaves out the small negative bias these grids develop; a real amp reads much higher.")
s.note("V1 and V2 tie both plates together and ground their shared cathodes; "
       "each input feeds its own grid via 0.1 µF · 200 V and a 5 MΩ leak "
       "(grid-leak bias, no cathode resistor). Each input jack shorts its tip "
       "to ground when unplugged (page 1 shares one vertical ground bar per "
       "pair; page 2 draws individual ground arrows).")
s.note("Safety note: CGND (0.05 µF · 600 V) sits on the fused side of the "
       "mains primary to chassis with a two-wire cord, as printed on both "
       "pages. Do not build that arrangement; it predates grounded three-wire "
       "practice. Omitted here: the 5 V and 6.3 V heater windings (other than "
       "PL1) and the loudspeaker.")
s.note("Designators are this site's own (the factory sheets print none): RL "
       "plate load, RK cathode resistor, RD dropper, RG grid leak, CC coupler, "
       "CF filter or plate cap, CT tone cap, RP paraphase divider.")

# ============================ V1 & V2 PREAMPS ========================
s.caption("Two-channel front end — paralleled 6SC7 (12AY7) plates, grid-leak bias", 12, 60, 1.55)

# Channel 1 (top): V1A (y=80) and V1B (y=104) — plates tied, cathodes grounded
# Channel 2 (bottom): V2A (y=128) and V2B (y=152)
JX = 14.0
CX = JX + 5.08   # mirrored jack pin column (19.08)

for ch, (ya, yb, ch_lbl, ja_ref, jb_ref, c_a, c_b, rg_a, rg_b, vref, rlref, ccref) in enumerate([
    (80.0, 104.0, "ch. 1", "J1", "J2", "C1", "C2", "RG1", "RG2", "V1", "RL1", "CC1"),
    (128.0, 152.0, "ch. 2", "J3", "J4", "C3", "C4", "RG3", "RG4", "V2", "RL2", "CC2"),
]):
    # Input A: switched jack (tip shorted to ground when unplugged) -> C -> grid + 5M leak
    ja = s.jack_sw(ja_ref, f"{ch_lbl} in 1", JX, ya + 2.54, mirror=True, lx=-13.0, ly=-6.6)
    s.wire(CX, ja["norm"][1], CX + 3.0, ja["norm"][1])
    s.wire(CX + 3.0, ja["norm"][1], CX + 3.0, ja["sleeve"][1])
    s.wire(CX, ja["sleeve"][1], CX + 3.0, ja["sleeve"][1])
    s.junction(CX + 3.0, ja["sleeve"][1])
    s.gnd(CX + 3.0, ja["sleeve"][1], 0)

    cl, cr = s.series_h("C", c_a, ".1u 200V", 36.0, ya)
    s.wire(CX, ya, cl, ya)
    ta = s.triode(f"{vref}A", "12AY7", 64.0, ya, unit=1, lx=6.0, ly=-6.4)
    s.wire(cr, ya, ta["g"][0], ya)
    s.junction(47.0, ya)
    s.sym("R", rg_a, "5M", 47.0, ya + 3.81, lx=-6.2, ly=0.0)
    s.gnd(47.0, ya + 7.62)
    s.gnd(ta["k"][0], ta["k"][1])

    # Input B: switched jack (tip shorted to ground when unplugged) -> C -> grid + 5M leak
    jb = s.jack_sw(jb_ref, f"{ch_lbl} in 2", JX, yb + 2.54, mirror=True, lx=-13.0, ly=-6.6)
    s.wire(CX, jb["norm"][1], CX + 3.0, jb["norm"][1])
    s.wire(CX + 3.0, jb["norm"][1], CX + 3.0, jb["sleeve"][1])
    s.wire(CX, jb["sleeve"][1], CX + 3.0, jb["sleeve"][1])
    s.junction(CX + 3.0, jb["sleeve"][1])
    s.gnd(CX + 3.0, jb["sleeve"][1], 0)

    cl, cr = s.series_h("C", c_b, ".1u 200V", 36.0, yb)
    s.wire(CX, yb, cl, yb)
    tb = s.triode(f"{vref}B", "12AY7", 64.0, yb, unit=2, lx=6.0, ly=-6.4)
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
    ccl, ccr = s.series_h("C", ccref, ".1u 600V", 92.0, cy)
    s.wire(px, cy, ccl, cy)
    s.wire(ccr, cy, 118.92, cy)

# ============================ VOLUME MIXER + TONE ====================
s.caption("Wiper-fed mixer & tone blend", 86, 60, 1.55)
vy1 = 69.84
vy2 = 117.84
vy_mix = 93.0
VX = 124.0   # volume pots column (wipers at 118.92)
TX = 106.0   # tone pot column (between couplers and volume pots, matching p. 1)

# VR1 (Ch 1 volume): rot=180 -> wiper left (118.92), pin 3 top (GND), pin 1 bottom (mix bus)
s.sym("POT", "VR1", "1M vol", VX, vy1, rot=180, lx=2.6, ly=-5.8, label_rot=0)
s.gnd(VX, vy1 - 3.81, 90)
s.wire(VX, vy1 + 3.81, VX, vy_mix)

# VR2 (Ch 2 volume): mirror="y" -> wiper left (118.92), pin 1 top (mix bus), pin 3 bottom (GND)
s.sym("POT", "VR2", "1M vol", VX, vy2, mirror="y", lx=2.6, ly=-5.8, label_rot=0)
s.gnd(VX, vy2 + 3.81)
s.wire(VX, vy2 - 3.81, VX, vy_mix)
s.junction(VX, vy_mix)

# VR3 (1M tone blend): rot=0 -> pin 1 top (CW = CT2 500p to Ch 1 coupler node),
# wiper right (to mixing bus G3A), pin 3 bottom (CCW = CT1 .005u 600V to ground).
s.junction(TX, vy1)
s.wire(TX, vy1, TX, 77.19)
s.sym("C", "CT2", "500p", TX, 81.0, lx=-8.6, ly=0.0)
s.wire(TX, 84.81, TX, vy_mix - 3.81)
s.sym("POT", "VR3", "1M tone", TX, vy_mix, lx=-12.8, ly=-0.8)
s.wire(TX + 5.08, vy_mix, VX, vy_mix)
s.wire(TX, vy_mix + 3.81, TX, 100.19)
s.sym("C", "CT1", ".005u 600V", TX, 104.0, lx=-14.2, ly=0.0)
s.gnd(TX, 107.81)

# ============================ V3 PARAPHASE PI ========================
s.caption("Paraphase phase inverter — 6SC7 (12AX7)", 142, 60, 1.55)
t3a = s.triode("V3A", "12AX7", 156.0, vy_mix, unit=1, lx=6.0, ly=-6.4)
s.wire(VX, vy_mix, t3a["g"][0], vy_mix)
s.plate_load("RL3", "250k", t3a["p"], "B+3")

t3b = s.triode("V3B", "12AX7", 174.0, 144.0, unit=2, lx=6.0, ly=-6.4)
s.plate_load("RL4", "250k", t3b["p"], "B+3")

# Shared cathode K3 -> RK3 (2.5k) || CK3 (25u 25V) -> ground
# Routed left of V3B (x=144) so it stays completely clear of V3B's grid lead
s.wire(t3a["k"][0], t3a["k"][1], 156.0, 106.0)
s.wire(156.0, 106.0, 144.0, 106.0)
s.wire(144.0, 106.0, 144.0, 156.0)
s.wire(144.0, 156.0, 174.0, 156.0)
s.wire(t3b["k"][0], t3b["k"][1], 174.0, 156.0)
s.junction(174.0, 156.0)
s.sym("R", "RK3", "2.5k", 174.0, 159.81, lx=-7.6, ly=0.0)
s.sym("C", "CK3", "25u 25V", 186.0, 159.81, lx=2.2, ly=0.0)
s.wire(174.0, 156.0, 186.0, 156.0)
s.wire(174.0, 163.62, 186.0, 163.62)
s.gnd(174.0, 163.62)

# Plate-to-plate 100 pF capacitor CFP (placed right of RL4 so no wires cross V3A/V3B)
py3a = t3a["p"][1] - 3.48   # 81.90
py3b = t3b["p"][1] - 3.48   # 132.90
s.junction(156.0, py3a)
s.wire(156.0, py3a, 192.19, py3a)
s.junction(184.0, py3a)
s.wire(184.0, py3a, 184.0, 100.19)
s.sym("C", "CFP", "100p", 184.0, 104.0, lx=2.0, ly=0.0)
s.wire(184.0, 107.81, 184.0, py3b)
s.wire(174.0, py3b, 192.19, py3b)
s.junction(174.0, py3b)
s.junction(184.0, py3b)

# ============================ COUPLERS + DIVIDER =====================
l3, r3 = s.series_h("C", "CC3", ".05u 600V", 196.0, py3a)
s.wire(r3, py3a, 214.0, py3a)
s.junction(214.0, py3a)

l4, r4 = s.series_h("C", "CC4", ".05u 600V", 196.0, py3b)
s.wire(r4, py3b, 214.0, py3b)
s.wire(214.0, py3b, 214.0, 144.0)
s.junction(214.0, 144.0)

# Paraphase voltage divider at x=214:
# G4 (y=py3a) -> RPA (250k) -> G3B (y=112) -> RPT (6.8k) -> GND
# G5 (y=144) -> RPB (250k) -> GND
s.sym("R", "RPA", "250k", 214.0, 96.0, lx=-10.0, ly=0.0)
s.wire(214.0, py3a, 214.0, 92.19)
s.wire(214.0, 99.81, 214.0, 112.0)
s.junction(214.0, 112.0)
s.sym("R", "RPT", "6.8k", 214.0, 119.0, lx=2.2, ly=0.0)
s.wire(214.0, 112.0, 214.0, 115.19)
s.gnd(214.0, 122.81)

# Return G3B tap cleanly back to V3B grid (x=158, clear of K3 bus at x=144)
s.wire(214.0, 112.0, 158.0, 112.0)
s.wire(158.0, 112.0, 158.0, 144.0)
s.wire(158.0, 144.0, t3b["g"][0], 144.0)

# RPB (250k) from G5 (y=144) straight down to GND
s.sym("R", "RPB", "250k", 214.0, 152.0, lx=-10.0, ly=0.0)
s.wire(214.0, 144.0, 214.0, 148.19)
s.gnd(214.0, 155.81)

# ============================ 6L6G OUTPUT + OT 1846 ==================
s.caption("Output — cathode-biased 6L6G pair & OT 1846", 224, 60, 1.55)
kpin = {}
ppin = {}
for g1y, vref in [(py3a, "V4"), (144.0, "V5")]:
    p = s.pentode(vref, "6L6G", 244.0, g1y, lx=6.2, ly=-7.6)
    s.wire(214.0, g1y, p["g1"][0], g1y)
    kpin[vref] = p["k"]
    ppin[vref] = p["p"]
    s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 3.0, p["g2"][1])
    s.glabel("B+2", p["g2"][0] + 3.0, p["g2"][1], 0)

# Shared cathode K66 -> RKO (250 10W) || CKO (25u 25V) -> ground
s.wire(kpin["V4"][0], kpin["V4"][1], 244.0, 94.0)
s.wire(244.0, 94.0, 230.0, 94.0)
s.wire(230.0, 94.0, 230.0, 156.0)
s.wire(230.0, 156.0, 244.0, 156.0)
s.wire(kpin["V5"][0], kpin["V5"][1], 244.0, 156.0)
s.junction(244.0, 156.0)
s.shunt_rc("RKO", "250 10W", "CKO", "25u 25V", 244.0, 156.0, dx=10.0)

# Output transformer 1846
ot = s.ot_pp("T2", "1846", 280.0, 112.0)
s.wire(ppin["V4"][0], ppin["V4"][1], 244.0, 68.0)
s.wire(244.0, 68.0, ot["pri_a"][0], 68.0)
s.wire(ot["pri_a"][0], 68.0, ot["pri_a"][0], ot["pri_a"][1])

s.wire(ppin["V5"][0], ppin["V5"][1], 244.0, 132.0)
s.wire(244.0, 132.0, 264.0, 132.0)
s.wire(264.0, 132.0, 264.0, ot["pri_b"][1])
s.wire(264.0, ot["pri_b"][1], ot["pri_b"][0], ot["pri_b"][1])

s.wire(ot["ct"][0], ot["ct"][1], 266.0, 112.0)
s.wire(266.0, 112.0, 266.0, 107.0)
s.glabel("B+1", 266.0, 107.0, 90)

# Speaker jacks (main shorting jack JSPK + parallel open ext. speaker jack JEXT per layout p. 2)
jspk = s.jack_sw("JSPK", "speaker", 308.0, 112.0, lx=3.8, ly=-2.5)
jext = s.jack("JEXT", "ext. speaker", 308.0, 128.0, lx=3.8, ly=-2.5)
s.wire(ot["sec_h"][0], ot["sec_h"][1], jspk["tip"][0], jspk["tip"][1])
s.junction(296.0, ot["sec_h"][1])
s.wire(296.0, ot["sec_h"][1], 296.0, jext["tip"][1])
s.wire(296.0, jext["tip"][1], jext["tip"][0], jext["tip"][1])

s.wire(ot["sec_c"][0], ot["sec_c"][1], jspk["sleeve"][0], jspk["sleeve"][1])
s.wire(jspk["norm"][0], jspk["norm"][1], 300.0, jspk["norm"][1])
s.wire(300.0, jspk["norm"][1], 300.0, jspk["sleeve"][1])
s.junction(300.0, jspk["sleeve"][1])
s.wire(300.0, jspk["sleeve"][1], 300.0, 118.0)
s.gnd(300.0, 118.0)

s.wire(jext["sleeve"][0], jext["sleeve"][1], 300.0, jext["sleeve"][1])
s.wire(300.0, jext["sleeve"][1], 300.0, 134.0)
s.gnd(300.0, 134.0)

# ============================ POWER SUPPLY ===========================
s.caption("Power supply — PT 6516, 5U4G full-wave, 32 µF reservoir, two 10 kΩ droppers (no choke)", 14, 176, 1.5)
MY = 196.0
pt = s.pt("T1", "6516", 76.0, MY, lx=-6.35, ly=-11.9)

# Mains side (both pages): AC switch in one leg, 2 A fuse in the other,
# fixed 0.05 uF 600 V cap from fused primary side to chassis ground (no ground switch).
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
s.sym("C", "CGND", ".05u 600V", 58.0, pt["pri2"][1] + 8.0, lx=-14.2, ly=0.0)
s.gnd(58.0, pt["pri2"][1] + 11.81)

# HT secondary (jog HT_B down 4 mm so HT_CT's ground symbol has full vertical clearance)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], 92.0, pt["ht_ct"][1])
s.gnd(92.0, pt["ht_ct"][1])
s.wire(pt["ht_a"][0], pt["ht_a"][1], 98.0, pt["ht_a"][1])
s.glabel("HT_A", 98.0, pt["ht_a"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], 87.0, pt["ht_b"][1])
s.wire(87.0, pt["ht_b"][1], 87.0, pt["ht_b"][1] + 4.0)
s.wire(87.0, pt["ht_b"][1] + 4.0, 98.0, pt["ht_b"][1] + 4.0)
s.glabel("HT_B", 98.0, pt["ht_b"][1] + 4.0, 0)

# 5U4G full-wave rectifier
RY = 202.0
for x, ref, ht, lx in [(116.0, "V6A", "HT_A", -11.4), (130.0, "V6B", "HT_B", 6.0)]:
    s.glabel(ht, x, 181.5, 90)
    s.wire(x, 181.5, x, 186.76)
    s.diode_tube(ref, "5U4G", x, 194.38, lx=lx, ly=-6.4)
    s.wire(x, 202.0, x, RY)

# Reservoir: CF1 (16u 450V) || CF2 (16u 450V) on B+1 (drawn as two separate symbols)
l1, r1 = s.series_h("R", "RD1", "10k", 192.0, RY)
s.wire(116.0, RY, l1, RY)
s.junction(130.0, RY)

s.junction(146.0, RY)
s.sym("C", "CF1", "16u 450V", 146.0, RY + 3.81, lx=-9.0, ly=0.0)
s.gnd(146.0, RY + 7.62)

s.junction(164.0, RY)
s.sym("C", "CF2", "16u 450V", 164.0, RY + 3.81, lx=2.0, ly=0.0)
s.gnd(164.0, RY + 7.62)

s.junction(178.0, RY)
s.wire(178.0, RY, 178.0, RY - 6.0)
s.glabel("B+1", 178.0, RY - 6.0, 90)

# RD1 (10k) -> B+2 + CF3 (16u 450V)
s.wire(r1, RY, 218.0, RY)
s.junction(206.0, RY)
s.wire(206.0, RY, 206.0, RY - 6.0)
s.glabel("B+2", 206.0, RY - 6.0, 90)
s.junction(214.0, RY)
s.sym("C", "CF3", "16u 450V", 214.0, RY + 3.81, lx=2.0, ly=0.0)
s.gnd(214.0, RY + 7.62)

# RD2 (10k) -> B+3 + CF4 (16u 450V)
l2, r2 = s.series_h("R", "RD2", "10k", 236.0, RY)
s.wire(218.0, RY, l2, RY)
s.wire(r2, RY, 260.0, RY)
s.junction(252.0, RY)
s.wire(252.0, RY, 252.0, RY - 6.0)
s.glabel("B+3", 252.0, RY - 6.0, 90)
s.sym("C", "CF4", "16u 450V", 260.0, RY + 3.81, lx=2.0, ly=0.0)
s.gnd(260.0, RY + 7.62)

# Pilot lamp (layout page 2: "PILOT LITE" on ungrounded 6.3 V heater lead, chassis ground return)
s.glabel("6.3V HTR", 294.0, 186.0, 90)
s.wire(294.0, 186.0, 294.0, 190.92)
s.lamp("PL1", "6.3V", 294.0, 196.0)
s.wire(294.0, 201.08, 294.0, 204.0)
s.gnd(294.0, 204.0)

s.write(OUT, [
    "5 V and 6.3 V heater windings (other than PL1) and loudspeaker omitted — see parts list",
])
print(f"wrote {OUT}")
