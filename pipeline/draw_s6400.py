#!/usr/bin/env python3
"""Generate amps/s6400/schematic.kicad_sch from the stage-template library.

Values per the undated factory drawing titled "Valco Model 6400" — see
amps/s6400/meta.yaml. The sheet reads left to right: the three non-switching
input jacks (Treble, Bass, Bass) and the single drawn half of V1 (pins 1/2/3,
grid-leak biased with its cathode grounded directly); the tone rheostat and
volume potentiometer; the V2 paraphase phase inverter; the pair of 6973 beam
power tubes on their unbypassed 250 Ω · 7 W shared cathode resistor and the
E-6487 output transformer; and the E-3693A mains side, 5Y3GT rectifier, filter
chain and pilot lamp along the bottom.

Redrawn from circuit facts — never a trace of a factory drawing.

Rails: BP1 = the 5Y3GT 20 µF reservoir and output-transformer centre tap;
BP2 = the 6973 screen rail behind the 1 kΩ dropper (screens sit on their own
node, not tapped on the output-transformer primary); BP3 = the preamp and
inverter rail behind the 15 kΩ dropper; B1A = V1A's local supply behind its
100 kΩ dropper and 0.05 µF decoupling capacitor. The Valco Model 6400 drawing
prints NO DC voltages, so no factory voltage is claimed anywhere on
this sheet.

The second triode half of V1 (pins 6, 7 and 8) does not appear anywhere on the
factory drawing and is declared in amps/s6400/meta.yaml (`sections:`).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "s6400" / "schematic.kicad_sch"
s = Sch()

# ============================ NOTES BAND =============================
s.note('Rails: BP1 reservoir and output-transformer centre tap — BP2 6973 screens on their own node behind 1 kΩ (not tapped on the output transformer) — BP3 preamp and inverter rail behind 15 kΩ — B1A local decoupled V1A supply behind 100 kΩ. The Valco Model 6400 drawing prints no DC voltages; figures in parentheses are simulated from an assumed 369 V supply, borrowed from a different amplifier (see notes).')
s.note('V1B (pins 6, 7 and 8 of V1) is not drawn anywhere on the Valco Model 6400 schematic. V1A (pins 1, 2 and 3) runs on grid-leak bias: 6.8 MΩ grid leak with cathode pin 3 tied directly to ground.')
s.note('Neither 500 kΩ control prints a panel label, taper or rotation direction. The tone control (VR2) is drawn as a two-terminal variable resistor on the factory sheet (shown here with wiper strapped to the hot lug so clockwise is brighter); the volume control (VR1) supplies V2A\'s DC grid return.')
s.note('V3 and V4 share one unbypassed 250 Ω · 7 W cathode resistor with no bias supply and no negative-feedback loop. On the factory sheet only V4 carries a 2.2 kΩ grid stopper (RGS4); V3 connects directly to its 0.01 µF coupler and 270 kΩ leak. The 10-inch 8 Ω speaker (550-3, marked "+" on its hot lead) is hardwired with no speaker jack drawn.')
s.note('The factory sheet prints only pins 3, 7, 8 and 9 on the 6973s; pins 1 and 6 here come from the RCA basing.')
s.note('Mains side and heaters: the 5 V rectifier filament winding (to V5 pins 2 and 8) and the centre-tapped 6.3 V heater winding (centre tap grounded) are omitted here — see the parts list. The factory drawing places PL1 across the 6.3 V heater winding and letters it "NE." (see notes). Do not build the 0.01 µF line-to-chassis capacitor (CGND): it predates grounded three-wire practice.')
s.note('Designators are this site\'s own (functional: RL plate load, RK cathode bias, RD rail dropper, CF filter/decoupling cap); the factory drawing numbers only V1–V5, F1, E-3693A and E-6487.')

# ============================ INPUTS + V1A ===========================
s.caption("Inputs & grid-leak preamp — V1A (pins 1/2/3; V1B not drawn)", 14, 34, 1.5)

JX = 22.0
for jref, jlbl, y, lib, cref, cval in [
    ("J1", "TREBLE", 56.0, "C", "CIN1", ".005u"),
    ("J2", "BASS",   76.0, "R", "RMX1", "47k"),
    ("J3", "BASS",   96.0, "R", "RMX2", "47k"),
]:
    j = s.jack(jref, jlbl, JX, y + 2.54, mirror=True, lx=-14.0, ly=-1.5)
    l, r = s.series_h(lib, cref, cval, 40.0, y)
    s.wire(j["tip"][0], j["tip"][1], l, y)
    s.wire(r, y, 52.0, y)
    # Local sleeve ground below each jack (no crossings across tip leads)
    s.wire(j["sleeve"][0], j["sleeve"][1], 30.0, j["sleeve"][1])
    s.wire(30.0, j["sleeve"][1], 30.0, y + 7.0)
    s.gnd(30.0, y + 7.0)

# Mixing bus and 47 kΩ shunt to ground
s.wire(52.0, 56.0, 52.0, 96.0)
s.junction(52.0, 76.0)
s.junction(52.0, 96.0)
s.wire(52.0, 96.0, 52.0, 99.0)
s.sym("R", "RMXG", "47k", 52.0, 102.81)
s.gnd(52.0, 106.62)

# 0.05 µF DC-blocking coupler -> V1A grid + 6.8 MΩ grid leak
l, r = s.series_h("C", "CIN2", ".05u", 64.0, 76.0)
s.wire(52.0, 76.0, l, 76.0)
s.wire(r, 76.0, 76.0, 76.0)
s.junction(76.0, 76.0)
s.wire(76.0, 76.0, 76.0, 84.0)
s.sym("R", "RG1", "6.8M", 76.0, 87.81)
s.gnd(76.0, 91.62)

# V1A (12AX7 unit 2 = pins 1, 2, 3 per Valco Model 6400; cathode pin 3 grounded)
t1a = s.triode("V1A", "12AX7", 92.0, 76.0, unit=2)
s.wire(76.0, 76.0, t1a["g"][0], 76.0)
s.wire(92.0, t1a["k"][1], 92.0, 90.0)
s.gnd(92.0, 90.0)

# V1A plate load (270 kΩ) -> B1A decoupled node (0.05 µF to GND, 100 kΩ to BP3)
TEE1 = 62.0
s.wire(92.0, t1a["p"][1], 92.0, TEE1)
s.junction(92.0, TEE1)
s.sym("R", "RL1", "270k", 92.0, TEE1 - 3.81)
s.wire(92.0, TEE1 - 7.62, 92.0, 50.0)
s.junction(92.0, 50.0)
s.sym("R", "RD3", "100k", 92.0, 46.19)
s.wire(92.0, 42.38, 92.0, 38.0)
s.glabel("BP3", 92.0, 38.0, 90)
# Local 0.05 µF decoupling capacitor to the left of RL1
s.wire(92.0, 50.0, 76.0, 50.0)
s.sym("C", "CF4", ".05u", 76.0, 53.81)
s.gnd(76.0, 57.62)

# ============================ TONE & VOLUME ==========================
s.caption("Tone & Volume — both 500 kΩ", 116, 48, 1.5)
s.wire(92.0, TEE1, 126.0, TEE1)
s.junction(126.0, TEE1)

# Tone branch: 0.01 µF -> junction -> (0.001 µF to GND) || (500 kΩ rheostat to GND)
s.sym("C", "CT1", ".01u", 126.0, TEE1 + 3.81)
TONE_Y = 74.0
s.wire(126.0, TEE1 + 7.62, 126.0, TONE_Y)
s.junction(126.0, TONE_Y)
# Fixed 0.001 µF shunt left of VR2
s.wire(126.0, TONE_Y, 112.0, TONE_Y)
s.sym("C", "CT2", ".001u", 112.0, TONE_Y + 3.81, lx=-12.5, ly=-1.0)
s.gnd(112.0, TONE_Y + 7.62)
# Tone rheostat VR2: pin 1 + wiper (pin 2) tied to TONE_Y, pin 3 grounded
s.sym("POT", "VR2", "500k", 126.0, 86.0, lx=-12.0, ly=1.5)
s.wire(126.0, TONE_Y, 126.0, 82.19)
s.wire(131.08, 86.0, 136.0, 86.0)
s.wire(136.0, 86.0, 136.0, TONE_Y)
s.wire(136.0, TONE_Y, 126.0, TONE_Y)
s.wire(126.0, 89.81, 126.0, 95.0)
s.gnd(126.0, 95.0)
s.text("Tone", 112.0, 95.0, 1.3)

# Volume branch: 0.005 µF -> 500 kΩ pot (wiper straight to V2A grid)
l, r = s.series_h("C", "CV1", ".005u", 148.0, TEE1)
s.wire(126.0, TEE1, l, TEE1)
s.wire(r, TEE1, 166.0, TEE1)
s.sym("POT", "VR1", "500k", 166.0, 76.0, lx=-12.0, ly=1.5)
s.wire(166.0, TEE1, 166.0, 72.19)
s.wire(166.0, 79.81, 166.0, 86.0)
s.gnd(166.0, 86.0)
s.text("Volume", 150.0, 86.0, 1.3)

# ============================ PARAPHASE INVERTER =====================
s.caption("Paraphase inverter — V2A (1/2/3) drives V4; 270 kΩ/12 kΩ feeds V2B (6/7/8) on unbypassed 3.9 kΩ", 184, 34, 1.5)

# V2A driver (pins 1, 2, 3 = unit 2)
t2a = s.triode("V2A", "12AX7", 196.0, 76.0, unit=2)
s.wire(171.08, 76.0, t2a["g"][0], 76.0)
TEE2A = 54.0
s.wire(196.0, t2a["p"][1], 196.0, TEE2A)
s.junction(196.0, TEE2A)
s.sym("R", "RL2", "270k", 196.0, TEE2A - 3.81)
s.wire(196.0, TEE2A - 7.62, 196.0, 44.0)
s.glabel("BP3", 196.0, 44.0, 90)
# 500 pF plate-to-ground shunt left of RL2
s.wire(196.0, TEE2A, 180.0, TEE2A)
s.sym("C", "CP2", "500p", 180.0, TEE2A - 3.81, lx=-11.0, ly=-1.0)
s.wire(180.0, TEE2A - 7.62, 180.0, 47.0)
s.wire(180.0, 47.0, 174.0, 47.0)
s.wire(174.0, 47.0, 174.0, 51.0)
s.gnd(174.0, 51.0)
# V2A cathode: 6.8 kΩ bypassed by 0.05 µF
s.wire(196.0, t2a["k"][1], 196.0, 90.0)
s.shunt_rc("RK2", "6.8k", "CK2", ".05u", 196.0, 90.0, dx=11.0)

# V2A plate coupler (0.005 µF) -> N4 -> paraphase divider (270 kΩ / 12 kΩ) + RGS4 (2.2 kΩ) -> V4
l, r = s.series_h("C", "CC1", ".005u", 216.0, TEE2A)
s.wire(196.0, TEE2A, l, TEE2A)
s.wire(r, TEE2A, 232.0, TEE2A)
s.junction(232.0, TEE2A)
# Paraphase divider vertically down at x = 232 (zero wire crossings!)
s.wire(232.0, TEE2A, 232.0, 82.0)
s.sym("R", "RPA", "270k", 232.0, 85.81)
s.wire(232.0, 89.62, 232.0, 104.0)
s.junction(232.0, 104.0)
s.wire(232.0, 104.0, 232.0, 110.0)
s.sym("R", "RPB", "12k", 232.0, 113.81)
s.gnd(232.0, 117.62)

# V2B inverted-side triode (pins 6, 7, 8 = unit 1) at (260, 104)
t2b = s.triode("V2B", "12AX7", 260.0, 104.0, unit=1)
s.wire(232.0, 104.0, t2b["g"][0], 104.0)
TEE2B = 90.0
s.wire(260.0, t2b["p"][1], 260.0, TEE2B)
s.junction(260.0, TEE2B)
s.sym("R", "RL3", "270k", 260.0, TEE2B - 3.81)
s.wire(260.0, TEE2B - 7.62, 260.0, 76.0)
s.glabel("BP3", 260.0, 76.0, 90)
# V2B cathode: 3.9 kΩ UNBYPASSED
s.wire(260.0, t2b["k"][1], 260.0, 116.0)
s.sym("R", "RK3", "3.9k", 260.0, 119.81)
s.gnd(260.0, 123.62)

# ============================ 6973 OUTPUT PAIR & OT ==================
s.caption("6973 push-pull output — unbypassed 250 Ω · 7 W cathode, no NFB", 296, 34, 1.5)

v4 = s.pentode("V4", "6973", 324.0, 54.0)
v3 = s.pentode("V3", "6973", 324.0, 114.0)

# Upper drive: N4 -> 2.2 kΩ grid stopper (RGS4) -> V4 grid
l, r = s.series_h("R", "RGS4", "2.2k", 282.0, TEE2A)
s.wire(232.0, TEE2A, l, TEE2A)
s.wire(r, TEE2A, v4["g1"][0], TEE2A)

# Lower drive: V2B plate -> 0.01 µF (CC2) -> 270 kΩ leak (RGL3) -> V3 grid (no grid stopper)
l, r = s.series_h("C", "CC2", ".01u", 280.0, TEE2B)
s.wire(260.0, TEE2B, l, TEE2B)
s.wire(r, TEE2B, 294.0, TEE2B)
s.wire(294.0, TEE2B, 294.0, 114.0)
s.junction(294.0, 114.0)
s.wire(294.0, 114.0, v3["g1"][0], 114.0)
s.wire(294.0, 114.0, 294.0, 118.0)
s.sym("R", "RGL3", "270k", 294.0, 121.81)
s.gnd(294.0, 125.62)

# Screens -> BP2
s.wire(v4["g2"][0], v4["g2"][1], 342.0, v4["g2"][1])
s.glabel("BP2", 342.0, v4["g2"][1], 0)
s.wire(v3["g2"][0], v3["g2"][1], 342.0, v3["g2"][1])
s.glabel("BP2", 342.0, v3["g2"][1], 0)

# Shared cathode -> unbypassed 250 Ω · 7 W resistor
s.wire(324.0, v4["k"][1], 324.0, 69.0)
s.glabel("KOUT", 324.0, 69.0, 270)
s.wire(324.0, v3["k"][1], 324.0, 129.0)
s.junction(324.0, 129.0)
s.wire(312.0, 129.0, 324.0, 129.0)
s.glabel("KOUT", 312.0, 129.0, 180)
s.wire(324.0, 129.0, 324.0, 132.0)
s.sym("R", "RKO", "250 7W", 324.0, 135.81)
s.gnd(324.0, 139.62)

# Output transformer E-6487 + hardwired 10-in 8 Ω speaker (550-3)
t2 = s.ot_pp("T2", "E-6487", 386.0, 84.0, lx=-6.35, ly=-12.5)
s.wire(324.0, v4["p"][1], 324.0, 40.0)
s.wire(324.0, 40.0, 368.0, 40.0)
s.wire(368.0, 40.0, 368.0, t2["pri_a"][1])
s.wire(368.0, t2["pri_a"][1], t2["pri_a"][0], t2["pri_a"][1])

s.wire(324.0, v3["p"][1], 324.0, 96.0)
s.wire(324.0, 96.0, 368.0, 96.0)
s.wire(368.0, 96.0, 368.0, t2["pri_b"][1])
s.wire(368.0, t2["pri_b"][1], t2["pri_b"][0], t2["pri_b"][1])

s.wire(t2["ct"][0], t2["ct"][1], 360.0, t2["ct"][1])
s.glabel("BP1", 360.0, t2["ct"][1], 180)

s.wire(t2["sec_h"][0], t2["sec_h"][1], 404.0, t2["sec_h"][1])
s.glabel("SPKR+", 404.0, t2["sec_h"][1], 0)
s.wire(t2["sec_c"][0], t2["sec_c"][1], 402.0, t2["sec_c"][1])
s.wire(402.0, t2["sec_c"][1], 402.0, 93.0)
s.gnd(402.0, 93.0)
s.text("10 in · 8 Ω · 550-3", 398.0, 74.0, 1.3)

# ============================ POWER SUPPLY ===========================
s.caption("Power supply — E-3693A PT, 5Y3GT full-wave, 20 µF / 1 kΩ / 10 µF / 15 kΩ / 10 µF (no choke, no standby)", 14, 160, 1.5)

MY = 186.0
pt = s.pt("T1", "E-3693A", 118.0, MY, lx=-6.35, ly=-12.5)

# Mains side: 117 V -> top lead direct; bottom lead -> AC SWITCH -> F1 2A -> (.01 to GND) -> PT primary
s.glabel("117V A", 20.0, pt["pri1"][1], 180)
s.wire(20.0, pt["pri1"][1], pt["pri1"][0], pt["pri1"][1])

s.glabel("117V B", 20.0, pt["pri2"][1], 180)
swl, swr = s.switch("SW1", "AC switch", 42.0, pt["pri2"][1], lx=-5.2, ly=-5.8)
s.wire(20.0, pt["pri2"][1], swl, pt["pri2"][1])
fl, fr = s.fuse("F1", "2 A", 68.0, pt["pri2"][1], lx=-2.8, ly=-5.8)
s.wire(swr, pt["pri2"][1], fl, pt["pri2"][1])
s.wire(fr, pt["pri2"][1], pt["pri2"][0], pt["pri2"][1])
s.junction(88.0, pt["pri2"][1])
s.wire(88.0, pt["pri2"][1], 88.0, pt["pri2"][1] + 5.0)
s.sym("C", "CGND", ".01u", 88.0, pt["pri2"][1] + 8.81, lx=-11.5, ly=0.0)
s.gnd(88.0, pt["pri2"][1] + 12.62)

# HT secondary (jog HT_B down so HT_CT ground has full clearance)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], 138.0, pt["ht_ct"][1])
s.wire(138.0, pt["ht_ct"][1], 138.0, 191.0)
s.gnd(138.0, 191.0)
s.wire(pt["ht_a"][0], pt["ht_a"][1], 148.0, pt["ht_a"][1])
s.glabel("HT_A", 148.0, pt["ht_a"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], 132.0, pt["ht_b"][1])
s.wire(132.0, pt["ht_b"][1], 132.0, 200.0)
s.wire(132.0, 200.0, 148.0, 200.0)
s.glabel("HT_B", 148.0, 200.0, 0)

# 5Y3GT full-wave rectifier (V5A pin 4 = unit 2, V5B pin 6 = unit 1)
RY = 200.0
for x, ref, ht, lx, u in [
    (176.0, "V5A", "HT_A", -12.0, 2),
    (192.0, "V5B", "HT_B",   6.2, 1),
]:
    s.glabel(ht, x, 173.0, 90)
    s.wire(x, 173.0, x, 178.76)
    s.diode_tube(ref, "5Y3GT", x, 186.38, lx=lx, ly=-6.4, unit=u)
    s.wire(x, 194.0, x, RY)

# Filter chain: BP1 (20u 450V) -1k-> BP2 (10u 450V) -15k-> BP3 (10u 450V)
l1, r1 = s.series_h("R", "RD1", "1k", 242.0, RY)
s.wire(176.0, RY, l1, RY)
s.junction(192.0, RY)

s.junction(216.0, RY)
s.sym("C", "CF1", "20u", 216.0, RY + 3.81, lx=-13.0, ly=0.0)
s.gnd(216.0, RY + 7.62)
s.wire(216.0, RY, 216.0, RY - 8.0)
s.glabel("BP1", 216.0, RY - 8.0, 90)

l2, r2 = s.series_h("R", "RD2", "15k", 290.0, RY)
s.wire(r1, RY, l2, RY)
s.junction(266.0, RY)
s.sym("C", "CF2", "10u", 266.0, RY + 3.81, lx=2.5, ly=0.0)
s.gnd(266.0, RY + 7.62)
s.wire(266.0, RY, 266.0, RY - 8.0)
s.glabel("BP2", 266.0, RY - 8.0, 90)

s.wire(r2, RY, 316.0, RY)
s.junction(316.0, RY)
s.sym("C", "CF3", "10u", 316.0, RY + 3.81, lx=2.5, ly=0.0)
s.gnd(316.0, RY + 7.62)
s.wire(316.0, RY, 316.0, RY - 8.0)
s.glabel("BP3", 316.0, RY - 8.0, 90)

# Pilot lamp drawn across the 6.3 V heater winding and lettered "NE." per factory sheet
s.glabel("6.3V A", 360.0, 178.0, 90)
s.wire(360.0, 178.0, 360.0, 184.92)
pl = s.lamp("PL1", "NE.", 360.0, 190.0, lx=4.4, ly=-2.0)
s.wire(pl["lo"][0], pl["lo"][1], 360.0, 202.0)
s.glabel("6.3V B", 360.0, 202.0, 270)

s.write(OUT)
print(f"wrote {OUT}")
