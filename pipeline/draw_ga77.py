#!/usr/bin/env python3
"""Generate amps/ga77/schematic.kicad_sch from the stage-template library.

Values per the undated Gibson drawing captioned "Gibson GA-77 Vanguard" (see
amps/ga77/meta.yaml). The circuit is redrawn from the extracted component list,
not traced.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "ga77" / "schematic.kicad_sch"
s = Sch()

# ---- V1 12AY7: two channels, 4 switched input jacks, shared 820R / 20u -----
# Each channel uses two switched 1/4 in jacks (J1/J2 Ch1, J3/J4 Ch2): the lower
# jack's normalling contact grounds its tip (shorting the 1 MΩ leak when
# unplugged) and the upper jack's normalling contact ties to the lower jack's
# tip (giving full 1 MΩ impedance on the lower jack and a −6 dB pad on the
# upper jack). Both 68 kΩ stoppers sum into the grid.
for y_top, y_bot, y_tri, j_hi, j_lo, rs_a, rs_b, rg, vref, rl in [
    (44.0, 60.0, 52.0, "J1", "J2", "R1s", "R2s", "RG1", "V1A", "RL1"),
    (102.0, 118.0, 110.0, "J3", "J4", "R3s", "R4s", "RG2", "V1B", "RL2"),
]:
    # Switched jacks mirrored across Y so pins face right: T=(+5.08,-2.54), N=(+5.08,0), S=(+5.08,+2.54)
    s.sym("JACK_SW", j_hi, "1/4 in", 18.0, y_top, mirror="y", lx=-6.0, ly=-4.0)
    s.sym("JACK_SW", j_lo, "1/4 in", 18.0, y_bot, mirror="y", lx=-6.0, ly=-4.0)
    # Sleeves grounded (j_hi sleeve goes left/down cleanly without crossing j_hi.N wire)
    s.wire(23.08, y_top + 2.54, 25.0, y_top + 2.54)
    s.gnd(25.0, y_top + 2.54, 0)
    # j_lo normalling contact ties to its grounded sleeve
    s.wire(23.08, y_bot, 25.5, y_bot)
    s.wire(25.5, y_bot, 25.5, y_bot + 2.54)
    s.wire(23.08, y_bot + 2.54, 25.5, y_bot + 2.54)
    s.junction(25.5, y_bot + 2.54)
    s.gnd(25.5, y_bot + 5.5)
    s.wire(25.5, y_bot + 2.54, 25.5, y_bot + 5.5)
    # j_hi normalling contact routes right to x=29.5 then down to j_lo tip + RG leak
    s.wire(23.08, y_top, 29.5, y_top)
    s.wire(29.5, y_top, 29.5, y_bot - 2.54)
    s.junction(29.5, y_bot - 2.54)
    s.wire(23.08, y_bot - 2.54, 29.5, y_bot - 2.54)
    # 1 MΩ grid leak from the j_lo tip / j_hi shunt node to ground
    s.wire(29.5, y_bot - 2.54, 33.5, y_bot - 2.54)
    s.junction(33.5, y_bot - 2.54)
    s.sym("R", rg, "1M", 33.5, y_bot + 4.5)
    s.wire(33.5, y_bot - 2.54, 33.5, y_bot + 0.69)
    s.gnd(33.5, y_bot + 8.31)
    # Two 68 kΩ stoppers summing into V1 grid
    la, ra = s.series_h("R", rs_a, "68k", 41.0, y_top - 2.54)
    s.wire(23.08, y_top - 2.54, la, y_top - 2.54)
    lb, rb = s.series_h("R", rs_b, "68k", 41.0, y_bot - 2.54)
    s.wire(33.5, y_bot - 2.54, lb, y_bot - 2.54)
    s.wire(ra, y_top - 2.54, 49.0, y_top - 2.54)
    s.wire(rb, y_bot - 2.54, 49.0, y_bot - 2.54)
    s.wire(49.0, y_top - 2.54, 49.0, y_bot - 2.54)
    s.junction(49.0, y_tri)
    t = s.triode(vref, "12AY7", 62.0, y_tri)
    s.wire(49.0, y_tri, t["g"][0], y_tri)
    s.plate_load(rl, "100k", t["p"], "B+C")

# Shared V1A/V1B cathode: 820 Ω || 20 µF
s.wire(62.0, 59.62, 62.0, 64.0)
s.wire(62.0, 64.0, 54.0, 64.0)
s.wire(54.0, 64.0, 54.0, 121.0)
s.wire(62.0, 117.62, 62.0, 121.0)
s.wire(54.0, 121.0, 62.0, 121.0)
s.junction(58.0, 121.0)
s.shunt_rc("RK1", "820", "CK1", "20u", 58.0, 121.0)

# ---- Channel 1 Volume + 270k mixer -----------------------------------------
ty1 = 52.0 - 7.62 - 3.48  # 40.90
s.junction(62.0, ty1)
cl1, cr1 = s.series_h("C", "CC1", ".02u", 74.0, ty1)
s.wire(62.0, ty1, cl1, ty1)
s.wire(cr1, ty1, 88.0, ty1)
s.wire(88.0, ty1, 88.0, 44.19)
s.sym("POT", "VR1", "1M", 88.0, 48.0)
s.gnd(88.0, 51.81)
ml1, mr1 = s.series_h("R", "RM1", "270k", 103.0, 48.0)
s.wire(93.08, 48.0, ml1, 48.0)
s.wire(mr1, 48.0, 116.0, 48.0)
s.wire(116.0, 48.0, 116.0, 72.0)

# ---- Channel 2 Volume + 2 MΩ blend Tone + 270k mixer -----------------------
ty2 = 110.0 - 7.62 - 3.48  # 98.90
s.junction(62.0, ty2)
cl2, cr2 = s.series_h("C", "CC2", ".02u", 73.0, ty2)
s.wire(62.0, ty2, cl2, ty2)
s.wire(cr2, ty2, 82.0, ty2)
s.junction(82.0, ty2)
# Tone branch: CT1 500p -> VR2 2M -> CT2 .005u -> GND
s.wire(82.0, ty2, 82.0, 102.19)
s.sym("C", "CT1", "500p", 82.0, 106.0)
s.wire(82.0, 109.81, 82.0, 114.19)
s.sym("POT", "VR2", "2M", 82.0, 118.0)
s.wire(82.0, 121.81, 82.0, 125.19)
s.sym("C", "CT2", ".005u", 82.0, 129.0)
s.gnd(82.0, 132.81)
# Volume branch: CC2 output -> VR3 1M top; wiper joins VR2 wiper -> RM2 270k
s.wire(82.0, ty2, 100.0, ty2)
s.wire(100.0, ty2, 100.0, 114.19)
s.sym("POT", "VR3", "1M", 100.0, 118.0)
s.gnd(100.0, 121.81)
# Join VR2 wiper (87.08, 118) cleanly underneath VR3 ground flag to VR3 wiper (105.08, 118)
s.wire(87.08, 118.0, 91.0, 118.0)
s.wire(91.0, 118.0, 91.0, 129.0)
s.wire(91.0, 129.0, 108.0, 129.0)
s.wire(108.0, 129.0, 108.0, 118.0)
s.wire(105.08, 118.0, 108.0, 118.0)
s.junction(108.0, 118.0)
# Joined wipers up to RM2 270k -> V2A grid bus
s.wire(108.0, 118.0, 108.0, 88.0)
ml2, mr2 = s.series_h("R", "RM2", "270k", 116.0, 88.0)
s.wire(108.0, 88.0, ml2, 88.0)
s.wire(mr2, 88.0, 122.0, 88.0)
s.wire(122.0, 88.0, 122.0, 72.0)
s.wire(116.0, 72.0, 122.0, 72.0)
s.junction(122.0, 72.0)

# ---- V2A 12AX7 mixer + V2B 12AX7 direct-coupled cathode follower -----------
t2a = s.triode("V2A", "12AX7", 134.0, 72.0)
s.wire(122.0, 72.0, t2a["g"][0], 72.0)
s.plate_load("RL3", "100k", t2a["p"], "B+C")
s.wire(134.0, 79.62, 134.0, 84.0)
s.shunt_rc("RK2", "1.5k", "CK2", "not printed", 134.0, 84.0)

# Direct-coupled plate -> V2B grid
tee2 = 72.0 - 7.62 - 3.48  # 60.90
s.junction(134.0, tee2)
s.wire(134.0, tee2, 152.0, tee2)
s.wire(152.0, tee2, 152.0, 72.0)
t2b = s.triode("V2B", "12AX7", 164.0, 72.0)
s.wire(152.0, 72.0, t2b["g"][0], 72.0)
s.wire(164.0, 64.38, 164.0, 57.0)
s.glabel("B+C", 164.0, 57.0, 90)
s.wire(164.0, 79.62, 164.0, 86.0)
s.junction(164.0, 86.0)
s.wire(164.0, 86.0, 164.0, 98.19)
s.sym("R", "RKCF", "56k", 164.0, 102.0)
s.gnd(164.0, 105.81)

# ---- Cathode-follower Treble/Bass tone stack (AC30 Top Boost precursor) ----
# Treble branch: CT3 50p -> VR4 1M Treble; wiper straight to V3A grid
s.wire(164.0, 86.0, 174.0, 86.0)
s.junction(174.0, 86.0)
s.wire(174.0, 86.0, 174.0, 64.0)
ctl, ctr = s.series_h("C", "CT3", "50p", 183.0, 64.0)
s.wire(174.0, 64.0, ctl, 64.0)
s.wire(ctr, 64.0, 196.0, 64.0)
s.wire(196.0, 64.0, 196.0, 68.19)
s.sym("POT", "VR4", "1M", 196.0, 72.0)
# Slope branch: RS1 100k -> junction between CB1 (.02u) and CB2 (.02u)
rsl, rsr = s.series_h("R", "RS1", "100k", 184.0, 94.0)
s.wire(174.0, 86.0, 174.0, 94.0)
s.wire(174.0, 94.0, rsl, 94.0)
s.wire(rsr, 94.0, 210.0, 94.0)
s.junction(210.0, 94.0)
# Bass capacitor column at x=210, Bass pot VR5 (turned over, wiper left) at x=228
s.wire(196.0, 75.81, 196.0, 79.0)
s.wire(196.0, 79.0, 228.0, 79.0)
s.junction(210.0, 79.0)
s.wire(210.0, 79.0, 210.0, 82.19)
s.sym("C", "CB1", ".02u", 210.0, 86.0)
s.wire(210.0, 89.81, 210.0, 94.0)
s.wire(210.0, 94.0, 210.0, 98.19)
s.sym("C", "CB2", ".02u", 210.0, 102.0)
s.wire(210.0, 105.81, 210.0, 109.0)
s.junction(210.0, 109.0)
s.wire(210.0, 109.0, 210.0, 113.19)
s.sym("R", "RF1", "10k", 210.0, 117.0)
s.gnd(210.0, 120.81)
# VR5 1M Bass, rot=180: wiper on the left at (222.92, 109), pin 1 (clockwise) at
# the bottom on ground, pin 3 at the top on CB1. Bass rises as the wiper nears the
# grounded end (at 60 Hz about -3 dB there, -22 dB at the CB1 end), so clockwise =
# more bass puts pin 1 on ground. The source prints no direction.
s.wire(228.0, 79.0, 228.0, 105.19)
s.sym("POT", "VR5", "1M", 228.0, 109.0, rot=180, label_rot=0)
s.wire(210.0, 109.0, 222.92, 109.0)
s.gnd(228.0, 112.81)

# ---- V3A 12AU7 driver + 100k NFB + 50 Ω / 0.1 µF fidelity control ----------
t3a = s.triode("V3A", "12AU7", 256.0, 72.0)
s.wire(201.08, 72.0, t3a["g"][0], 72.0)
s.plate_load("RL4", "100k", t3a["p"], "B+B")
# V3A cathode node at (256, 86): RK3 1.5k down, VR6 50R + CP1 .1u right, RNF 100k below
s.wire(256.0, 79.62, 256.0, 86.0)
s.junction(256.0, 86.0)
s.wire(256.0, 86.0, 256.0, 92.19)
s.sym("R", "RK3", "1.5k", 256.0, 96.0)
s.gnd(256.0, 99.81)
# Presence / fidelity control: 50 Ω rheostat (wiper tied to lower lug) -> 0.1 µF -> GND
s.wire(256.0, 86.0, 272.0, 86.0)
s.wire(272.0, 86.0, 272.0, 92.19)
s.sym("POT", "VR6", "50", 272.0, 96.0)
s.wire(277.08, 96.0, 280.0, 96.0)
s.wire(280.0, 96.0, 280.0, 102.0)
s.wire(272.0, 99.81, 272.0, 102.0)
s.wire(272.0, 102.0, 280.0, 102.0)
s.junction(272.0, 102.0)
s.wire(272.0, 102.0, 272.0, 106.19)
s.sym("C", "CP1", ".1u", 272.0, 110.0)
s.gnd(272.0, 113.81)
# 100 kΩ negative feedback from OT 8 Ω secondary hot into V3A cathode
s.wire(256.0, 86.0, 244.0, 86.0)
s.wire(244.0, 86.0, 244.0, 126.0)
nfl, nfr = s.series_h("R", "RNF", "100k", 256.0, 126.0)
s.wire(244.0, 126.0, nfl, 126.0)
s.wire(nfr, 126.0, 268.0, 126.0)
s.glabel("SPKR_NFB", 268.0, 126.0, 0)

# ---- V3B 12AU7 split-load cathodyne phase inverter -------------------------
tee3 = 72.0 - 7.62 - 3.48  # 60.90
s.junction(256.0, tee3)
c3l, c3r = s.series_h("C", "CC3", ".02u", 274.0, tee3)
s.wire(256.0, tee3, c3l, tee3)
s.wire(c3r, tee3, 292.0, tee3)
s.wire(292.0, tee3, 292.0, 72.0)
t3b = s.triode("V3B", "12AU7", 308.0, 72.0)
s.wire(292.0, 72.0, t3b["g"][0], 72.0)
s.plate_load("RL5", "56k", t3b["p"], "B+B")
# Cathodyne cathode chain: V3B K -> RKA (unprinted) -> J3B -> RKB 56k -> GND
s.wire(308.0, 79.62, 308.0, 86.0)
s.junction(308.0, 86.0)
s.wire(308.0, 86.0, 308.0, 92.19)
s.sym("R", "RKA", "not printed", 308.0, 96.0)
s.wire(308.0, 99.81, 308.0, 105.0)
s.junction(308.0, 105.0)
s.wire(308.0, 105.0, 308.0, 110.19)
s.sym("R", "RKB", "56k", 308.0, 114.0)
s.gnd(308.0, 117.81)
# Unprinted grid leak RGPI returning from V3B grid to the RKA/RKB junction J3B
s.junction(292.0, 72.0)
s.wire(292.0, 72.0, 292.0, 88.19)
s.sym("R", "RGPI", "not printed", 292.0, 92.0)
s.wire(292.0, 95.81, 292.0, 105.0)
s.wire(292.0, 105.0, 308.0, 105.0)

# ---- Phase-inverter output couplers + S1B standby-mute switch --------------
s.junction(308.0, tee3)
c4l, c4r = s.series_h("C", "CC4", ".1u", 326.0, tee3)
s.wire(308.0, tee3, c4l, tee3)
s.wire(c4r, tee3, 358.0, tee3)

c5l, c5r = s.series_h("C", "CC5", ".1u", 326.0, 86.0)
s.wire(308.0, 86.0, c5l, 86.0)
s.wire(c5r, 86.0, 336.0, 86.0)
s.wire(336.0, 86.0, 336.0, 116.0)
s.wire(336.0, 116.0, 358.0, 116.0)

# S1B standby mute (vertical, rot=90: pins at (x, y+5.08) and (x, y-5.08))
s.junction(346.0, tee3)
s.junction(346.0, 116.0)
s.sym("SWITCH", "S1B", "3-position (section B)", 346.0, 88.0, rot=90, label_rot=0, lx=4.5, ly=0.0)
s.wire(346.0, tee3, 346.0, 82.92)
s.wire(346.0, 93.08, 346.0, 116.0)

# ---- V4, V5 5881 push-pull fixed-bias output pair --------------------------
for gy, vref, rgl, rs, py_turn in [
    (tee3, "V4", "RGL4", "RS4", 46.0),
    (116.0, "V5", "RGL5", "RS5", 100.0),
]:
    p = s.pentode(vref, "5881", 390.0, gy)
    # 220 kΩ grid leak to −50 V rail ahead of 1.5 kΩ grid stopper
    s.junction(358.0, gy)
    s.wire(358.0, gy, 358.0, gy + 5.19)
    s.sym("R", rgl, "220k", 358.0, gy + 9.0)
    s.wire(358.0, gy + 12.81, 358.0, gy + 16.0)
    s.glabel("-50V", 358.0, gy + 16.0, 270)
    rsl, rsr = s.series_h("R", rs, "1.5k", 371.0, gy)
    s.wire(358.0, gy, rsl, gy)
    s.wire(rsr, gy, p["g1"][0], gy)
    # Screen straight to post-choke node "A" (no screen resistors)
    s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 4.0, p["g2"][1])
    s.glabel("B+A", p["g2"][0] + 4.0, p["g2"][1], 0)
    # Grounded cathode (fixed bias)
    s.wire(390.0, p["k"][1], 390.0, p["k"][1] + 3.0)
    s.gnd(390.0, p["k"][1] + 3.0)

# ---- Output transformer T2 + extension speaker jacks J5/J6 -----------------
s.sym("OT_PP", "T2", "PP OT (8 Ω sec)", 424.0, 88.0)
# V4 plate -> T2 PRI_A (415.11, 82.92)
s.wire(390.0, tee3 - 0.635 - 7.62, 390.0, 46.0)
s.wire(390.0, 46.0, 412.0, 46.0)
s.wire(412.0, 46.0, 412.0, 82.92)
s.wire(412.0, 82.92, 415.11, 82.92)
# V5 plate -> T2 PRI_B (415.11, 93.08)
s.wire(390.0, 116.0 - 0.635 - 7.62, 390.0, 100.0)
s.wire(390.0, 100.0, 412.0, 100.0)
s.wire(412.0, 100.0, 412.0, 93.08)
s.wire(412.0, 93.08, 415.11, 93.08)
# Centre tap -> node "A" (with screens)
s.wire(415.11, 88.0, 408.0, 88.0)
s.glabel("B+A", 408.0, 88.0, 180)
# Secondary cold -> GND
s.wire(432.89, 90.54, 437.0, 90.54)
s.wire(437.0, 90.54, 437.0, 95.0)
s.gnd(437.0, 95.0)
# Secondary hot (432.89, 85.46) -> NFB label + lower switching jack J6
s.wire(432.89, 85.46, 444.0, 85.46)
s.junction(444.0, 85.46)
s.wire(444.0, 85.46, 444.0, 74.0)
s.glabel("SPKR_NFB", 444.0, 74.0, 90)
# J6 (disconnecting extension speaker jack, pins left) at (462, 88)
s.sym("JACK_SW", "J6", "1/4 in", 462.0, 88.0)
s.wire(444.0, 85.46, 456.92, 85.46)  # SEC_H -> J6.T
s.wire(456.92, 90.54, 454.5, 90.54)
s.wire(454.5, 90.54, 454.5, 96.0)
s.gnd(454.5, 96.0)                   # J6.S -> GND
# J6.N (normalling contact) -> J5 (parallel extension jack) + internal 15" 8Ω speaker
s.wire(456.92, 88.0, 448.0, 88.0)
s.wire(448.0, 88.0, 448.0, 114.0)
s.junction(448.0, 105.46)
s.sym("JACK", "J5", "1/4 in", 462.0, 108.0)
s.wire(448.0, 105.46, 456.92, 105.46)  # J6.N -> J5.T
s.wire(456.92, 110.54, 454.5, 110.54)
s.wire(454.5, 110.54, 454.5, 116.0)
s.gnd(454.5, 116.0)                    # J5.S -> GND
s.glabel("INT SPKR 8R", 448.0, 114.0, 270)

# ---- Power supply + negative bias supply -----------------------------------
# Mains primary: S1A (3-position mains section) in upper leg, F1 (3A Slo-Blo) in lower leg
pt = s.pt("T1", "360-0-360 V · 5 V · 6.3 V", 64.0, 174.0, tap=True)
s.sym("SWITCH", "S1A", "3-position (section A)", 38.0, pt["pri1"][1])
s.wire(24.0, pt["pri1"][1], 32.92, pt["pri1"][1])
s.glabel("MAINS", 24.0, pt["pri1"][1], 180)
s.wire(43.08, pt["pri1"][1], pt["pri1"][0], pt["pri1"][1])

s.sym("FUSE", "F1", "3A", 38.0, pt["pri2"][1])
s.wire(24.0, pt["pri2"][1], 32.92, pt["pri2"][1])
s.glabel("MAINS N", 24.0, pt["pri2"][1], 180)
s.wire(43.08, pt["pri2"][1], pt["pri2"][0], pt["pri2"][1])

# PT secondary terminals (staggered so labels stay clear)
s.wire(pt["ht_a"][0], pt["ht_a"][1], pt["ht_a"][0] + 10.0, pt["ht_a"][1])
s.glabel("HT_A", pt["ht_a"][0] + 10.0, pt["ht_a"][1], 0)
s.wire(pt["tap"][0], pt["tap"][1], pt["tap"][0] + 14.0, pt["tap"][1])
s.glabel("HT_TAP", pt["tap"][0] + 14.0, pt["tap"][1], 0)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], pt["ht_ct"][0] + 6.0, pt["ht_ct"][1])
s.wire(pt["ht_ct"][0] + 6.0, pt["ht_ct"][1], pt["ht_ct"][0] + 6.0, pt["ht_ct"][1] + 2.5)
s.gnd(pt["ht_ct"][0] + 6.0, pt["ht_ct"][1] + 2.5)
# Drop ht_b slightly before running right so ht_ct's ground symbol has generous clearance
s.wire(pt["ht_b"][0], pt["ht_b"][1], pt["ht_b"][0] + 2.0, pt["ht_b"][1])
s.wire(pt["ht_b"][0] + 2.0, pt["ht_b"][1], pt["ht_b"][0] + 2.0, pt["ht_b"][1] + 4.0)
s.wire(pt["ht_b"][0] + 2.0, pt["ht_b"][1] + 4.0, pt["ht_b"][0] + 10.0, pt["ht_b"][1] + 4.0)
s.glabel("HT_B", pt["ht_b"][0] + 10.0, pt["ht_b"][1] + 4.0, 0)

# V6 5V4G full-wave rectifier (two plate units; add_envelopes draws the shared bottle)
for x, ref, ht in [(116.0, "V6A", "HT_A"), (130.0, "V6B", "HT_B")]:
    s.glabel(ht, x, 152.0, 90)
    s.wire(x, 152.0, x, 158.38)
    s.diode_tube(ref, "5V4G", x, 166.0)
    s.wire(x, 173.62, x, 178.0)

# B+ filter ladder: V6 K (B+0, 20u) -> L1 3H -> B+A (10u) -> RD1 10k -> B+B (10u) -> RD2 10k -> B+C (10u)
s.wire(116.0, 178.0, 160.38, 178.0)
s.junction(130.0, 178.0)
s.junction(142.0, 178.0)
s.wire(142.0, 178.0, 142.0, 184.19)
s.sym("C", "CF1", "20u", 142.0, 188.0)
s.gnd(142.0, 191.81)
s.junction(152.0, 178.0)
s.wire(152.0, 178.0, 152.0, 172.0)
s.glabel("B+0", 152.0, 172.0, 90)

s.sym("CHOKE", "L1", "3H", 168.0, 178.0)
s.wire(175.62, 178.0, 206.19, 178.0)
s.junction(184.0, 178.0)
s.wire(184.0, 178.0, 184.0, 172.0)
s.glabel("B+A", 184.0, 172.0, 90)
s.junction(194.0, 178.0)
s.wire(194.0, 178.0, 194.0, 184.19)
s.sym("C", "CF2", "10u", 194.0, 188.0)
s.gnd(194.0, 191.81)

rd1l, rd1r = s.series_h("R", "RD1", "10k", 210.0, 178.0)
s.wire(rd1r, 178.0, 244.19, 178.0)
s.junction(222.0, 178.0)
s.wire(222.0, 178.0, 222.0, 172.0)
s.glabel("B+B", 222.0, 172.0, 90)
s.junction(232.0, 178.0)
s.wire(232.0, 178.0, 232.0, 184.19)
s.sym("C", "CF3", "10u", 232.0, 188.0)
s.gnd(232.0, 191.81)

rd2l, rd2r = s.series_h("R", "RD2", "10k", 248.0, 178.0)
s.wire(rd2r, 178.0, 272.0, 178.0)
s.junction(262.0, 178.0)
s.wire(262.0, 178.0, 262.0, 172.0)
s.glabel("B+C", 262.0, 172.0, 90)
s.wire(272.0, 178.0, 272.0, 184.19)
s.sym("C", "CF4", "10u", 272.0, 188.0)
s.gnd(272.0, 191.81)

# Negative bias supply: HT_TAP -> RB1 5.6k -> D1 (cathode left, anode right) -> CB3 100u (+ to GND) || RB2 56k -> -50V
s.glabel("HT_TAP", 296.0, 178.0, 180)
rb1l, rb1r = s.series_h("R", "RB1", "5.6k", 308.0, 178.0)
s.wire(296.0, 178.0, rb1l, 178.0)
s.wire(rb1r, 178.0, 322.92, 178.0)
s.sym("DIODE_SS", "D1", "no type marked", 328.0, 178.0, rot=180, label_rot=0)
s.wire(333.08, 178.0, 376.0, 178.0)
s.junction(346.0, 178.0)
s.wire(346.0, 178.0, 346.0, 184.19)
s.sym("C", "CB3", "100u", 346.0, 188.0)
s.gnd(346.0, 191.81)
s.junction(362.0, 178.0)
s.wire(362.0, 178.0, 362.0, 184.19)
s.sym("R", "RB2", "56k", 362.0, 188.0)
s.gnd(362.0, 191.81)
s.glabel("-50V", 376.0, 178.0, 0)

s.write(OUT, [
    "Unprinted values on the archived sheet: CK2 (V2A cathode bypass), RKA (V3B cathodyne self-bias, estimated 1.5 kΩ in DC model), RGPI (V3B grid leak), D1 diode type, L1 choke DCR (estimated 80 Ω), and OT primary impedance and winding resistance (estimated 110 Ω, both halves lumped).",
    "Three-position switch S1 (1 OFF, 2 STANDBY, 3 ON): S1A energises T1 in positions 2 & 3; S1B closes in position 2 (STANDBY) to short the two 0.1 µF PI outputs and mute push-pull drive while B+ remains live.",
    "5 V rectifier heater (5V4G pins 2 & 8) and 6.3 V heater/pilot winding omitted; the archived sheet ties the 6.3 V heater centre tap to the −50 V bias rail.",
    "Control names, pin numbers and the clockwise end of each control are our reading: the sheet prints none. VR6 is printed 50 Ω, which gives almost no audible range with 0.1 µF.",
])
print(f"wrote {OUT}")
