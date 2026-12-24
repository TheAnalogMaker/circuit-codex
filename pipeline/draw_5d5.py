#!/usr/bin/env python3
"""Generate amps/5d5/schematic.kicad_sch from the stage-template library.

Values per Fender "Pro-Amp" Model 5D5 drawing code I-ED (both pages; see
amps/5d5/meta.yaml sources): two 12AY7 input channels (plates and cathodes
strapped, separate grids fed by switched input jacks) on a shared 470 Ω · 1 W
cathode, 1 MΩ tone blend (500 pF mica / 0.005 µF · 600 V), 12AX7 driver (pins
1-2-3) + self-balancing paraphase inverter (pins 6-7-8, 50 kΩ return, 100 pF
plate bridge), cathode-biased 6L6G pair (250 Ω · 10 W), 1 MΩ negative feedback
from the OT secondary to V4's grid, main and extension speaker jacks, mains
switch, 2 A fuse, fixed 0.05 µF · 600 V line cap, HT-centre-tap standby switch,
5U4G rectifier, 4 × 16 µF · 450 V filter cans (two in parallel on B+1), two
10 kΩ · 1 W rail droppers, and page 2's 6.3 V pilot lamp.

Redrawn from circuit facts — never a trace of a factory drawing.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "5d5" / "schematic.kicad_sch"
s = Sch()

# ============================ NOTES BAND =============================
s.note("Page 1 (schematic, I-ED) prints no voltages. The eleven eyelet "
       "voltages on this sheet are from page 2 (layout, I-ED) under Fender's "
       "±20% electronic-voltmeter notice; 370 V is printed beside the parallel "
       "16 µF reservoir eyelet, not at the 6L6G plates.")
s.note("Each 12AY7 straps plates (pins 1+6) and cathodes (pins 3+8) together "
       "with separate grids (input 1 to pin 7, input 2 to pin 2; no 68 kΩ "
       "stoppers). Input 1's contact grounds its tip when unplugged and input "
       "2's bridges to input 1, so plugging into input 1 alone drives both "
       "halves in parallel; all four cathodes share RK1 (470 Ω · 1 W) and CK1 "
       "(25 µF · 25 V).")
s.note("RFB (1 MΩ) returns negative feedback from the output transformer "
       "secondary hot lead to V4's grid (the 220 kΩ side). The paraphase "
       "return RPT is 50 kΩ (not 56 kΩ). Page 2 takes V4's plate to the brown "
       "OT lead and V5's to the green; neither page marks the secondary's phase.")
s.note("Page 1 marks 1 W on RD1, RD2 and RK1 and 10 W on RK66; page 2 marks "
       "only RK66 (10 W), adds 600 V on CT2, labels CT1 \"MICA\", letters CB1 "
       "\"100 MMF\", and draws the 6.3 V pilot lamp PL1 (one wire "
       "only; its ground return is our reading). Do not build CGND "
       "(fixed 0.05 µF · 600 V mains line-to-chassis cap) as drawn.")
s.note("Omitted: the 5 V rectifier winding, the 6.3 V heater winding (one end "
       "grounded) and valve heaters, and page 1's loudspeaker symbol. Jacks "
       "are drawn with nothing plugged in. Designators are this site's own; "
       "the factory sheets letter none.")

# ============================ V1 & V2 12AY7 CHANNELS ==================
s.caption("Channels 1 & 2 — two 12AY7 bottles (plates & cathodes strapped, separate grids), shared 470 Ω cathode", 10, 34, 1.45)

JX = 14.0
CX = JX + 5.08   # 19.08 mm jack contact column

for y_a, y_b, j1ref, j2ref, j1lbl, j2lbl, g1, g2, ra, rb, rl in [
    (62.0, 88.0, "J1", "J2", "ch 1 in 1", "ch 1 in 2", "RG1", "RG2", "V1A", "V1B", "RL1"),
    (122.0, 148.0, "J3", "J4", "ch 2 in 1", "ch 2 in 2", "RG3", "RG4", "V2A", "V2B", "RL2"),
]:
    # Switched input jacks: jack 1 norm -> GND, jack 2 norm -> jack 1 tip.
    # Both pages wire input 1 to pin 7 (unit 1) and input 2 to pin 2 (unit 2).
    ja = s.jack_sw(j1ref, j1lbl, JX, y_a + 2.54, mirror=True, lx=-9.0, ly=-6.4)
    jb = s.jack_sw(j2ref, j2lbl, JX, y_b + 2.54, mirror=True, lx=-9.0, ly=-6.4)

    # Jack 1 sleeve & normalling contact to ground
    s.wire(CX, ja["norm"][1], 23.0, ja["norm"][1])
    s.wire(23.0, ja["norm"][1], 23.0, ja["sleeve"][1])
    s.wire(CX, ja["sleeve"][1], 23.0, ja["sleeve"][1])
    s.junction(23.0, ja["sleeve"][1])
    s.gnd(23.0, ja["sleeve"][1])

    # Jack 2 sleeve to ground; normalling contact up to jack 1 tip
    s.wire(CX, jb["sleeve"][1], 23.0, jb["sleeve"][1])
    s.gnd(23.0, jb["sleeve"][1])
    s.wire(CX, jb["norm"][1], 30.0, jb["norm"][1])
    s.wire(30.0, jb["norm"][1], 30.0, y_a)
    s.junction(30.0, y_a)

    # Bare 1 MΩ grid leaks at each jack tip (no 68 kΩ stoppers)
    s.junction(42.0, y_a)
    s.sym("R", g1, "1M", 42.0, y_a + 3.81, lx=2.2)
    s.gnd(42.0, y_a + 7.62)

    s.junction(42.0, y_b)
    s.sym("R", g2, "1M", 42.0, y_b + 3.81, lx=2.2)
    s.gnd(42.0, y_b + 7.62)

    # Triode halves: input 1 -> unit=1 (pins 6-7-8), input 2 -> unit=2 (pins 1-2-3)
    ta = s.triode(ra, "12AY7", 64.0, y_a, lx=6.0, unit=1)
    tb = s.triode(rb, "12AY7", 64.0, y_b, lx=6.0, unit=2)
    s.wire(CX, y_a, ta["g"][0], y_a)
    s.wire(CX, y_b, tb["g"][0], y_b)

    # Parallel plates strapped at px = 82 -> 100 kΩ load to B+3
    px = 82.0
    s.wire(ta["p"][0], ta["p"][1], px, ta["p"][1])
    s.wire(tb["p"][0], tb["p"][1], px, tb["p"][1])
    s.wire(px, ta["p"][1], px, tb["p"][1])
    s.junction(px, ta["p"][1])
    s.sym("R", rl, "100k", px, ta["p"][1] - 3.81, lx=2.2)
    s.wire(px, ta["p"][1] - 7.62, px, ta["p"][1] - 11.38)
    s.glabel("B+3", px, ta["p"][1] - 11.38, 90)

# Shared cathode bus for all four 12AY7 cathodes (V1A/V1B/V2A/V2B)
kx = 73.0
for yk in (62.0 + 7.62, 88.0 + 7.62, 122.0 + 7.62, 148.0 + 7.62):
    s.wire(64.0, yk, kx, yk)
s.wire(kx, 62.0 + 7.62, kx, 160.0)
for yk in (88.0 + 7.62, 122.0 + 7.62, 148.0 + 7.62):
    s.junction(kx, yk)
s.shunt_rc("RK1", "470 1W", "CK1", "25u", kx, 160.0, dx=-12.7)

# ============================ COUPLERS, VOLUME & TONE =================
# Pin 1 = CW (hot/bright), pin 2 = wiper, pin 3 = CCW (ground/dark) on all three pots.
# VR1 (rot=180): pin 3 top -> GND, pin 1 bottom -> mixing bus, pin 2 left <- CC1.
# VR2 (mirror="y"): pin 1 top -> mixing bus, pin 3 bottom -> GND, pin 2 left <- CC2.
# VR3 (rot=0): pin 1 top <- CT1 (500p) <- CC1/VR1 wiper node, pin 2 right -> mixing bus,
#              pin 3 bottom -> CT2 (.005u) -> GND.
YP1 = 62.0 - 7.62   # 54.38
YP2 = 122.0 - 7.62  # 114.38
GX = 132.0
TX = 112.0

# Channel 1 coupler CC1 (.05u 600V) -> VR1 wiper
l1, r1 = s.series_h("C", "CC1", ".05u", 97.0, YP1)
s.wire(82.0, YP1, l1, YP1)
s.wire(r1, YP1, GX - 5.08, YP1)
s.junction(TX, YP1)
s.sym("POT", "VR1", "1M vol", GX, YP1, rot=180, lx=2.6, ly=-2.5, label_rot=0)
s.gnd(GX, YP1 - 3.81, 90)           # pin 3 (CCW, top) -> GND

# Channel 2 coupler CC2 (.05u 600V) -> VR2 wiper
l2, r2 = s.series_h("C", "CC2", ".05u", 97.0, YP2)
s.wire(82.0, YP2, l2, YP2)
s.wire(r2, YP2, GX - 5.08, YP2)
s.sym("POT", "VR2", "1M vol", GX, YP2, mirror="y", lx=2.6, ly=2.5)
s.gnd(GX, YP2 + 3.81)               # pin 3 (CCW, bottom) -> GND

# Mixing bus joining VR1 pin 1 (bottom) and VR2 pin 1 (top)
s.wire(GX, YP1 + 3.81, GX, YP2 - 3.81)
s.junction(GX, 84.0)

# Tone blend VR3 (upright: pin 1 CW top, pin 2 wiper right, pin 3 CCW bottom)
s.wire(TX, YP1, TX, 62.19)
s.sym("C", "CT1", "500p", TX, 66.0, lx=-9.8)
s.wire(TX, 69.81, TX, 84.0 - 3.81)
s.sym("POT", "VR3", "1M tone", TX, 84.0, lx=-12.8, ly=0.0)
s.wire(TX + 5.08, 84.0, GX, 84.0)
s.wire(TX, 84.0 + 3.81, TX, 92.19)
s.sym("C", "CT2", ".005u", TX, 96.0, lx=-14.6)
s.gnd(TX, 99.81)

# ============================ V3 12AX7 DRIVER + PARAPHASE PI ==========
s.caption("Driver & paraphase inverter (12AX7)", 146, 34, 1.45)
# Layout page 2 wires driver to pins 1-2-3 (unit 2) and inverter to pins 6-7-8 (unit 1).
v3a = s.triode("V3A", "12AX7", 158.0, 84.0, lx=6.0, unit=2)
s.wire(GX, 84.0, v3a["g"][0], 84.0)
s.plate_load("RL3", "100k", v3a["p"], "B+3")
s.wire(v3a["k"][0], v3a["k"][1], 158.0, 96.0)
s.shunt_rc("RK2", "1.5k", "CK2", "25u", 158.0, 96.0, dx=-11.43)

v3b = s.triode("V3B", "12AX7", 180.0, 138.0, lx=6.0, unit=1)
s.plate_load("RL4", "100k", v3b["p"], "B+3")
s.wire(v3b["k"][0], v3b["k"][1], 180.0, 149.0)
s.sym("R", "RK3", "1.5k", 180.0, 152.81, lx=2.2)   # unbypassed
s.gnd(180.0, 156.62)

# 100 pF bridge across V3A plate (y=72.9) and V3B plate (y=126.9)
YP3A = 84.0 - 7.62 - 3.48    # 72.90
YP3B = 138.0 - 7.62 - 3.48   # 126.90
s.junction(158.0, YP3A)
s.wire(158.0, YP3A, 194.0, YP3A)
s.junction(170.0, YP3A)
s.wire(170.0, YP3A, 170.0, 92.19)
s.sym("C", "CB1", "100p", 170.0, 96.0, lx=2.4)
s.wire(170.0, 99.81, 170.0, YP3B)
s.wire(170.0, YP3B, 194.0, YP3B)
s.junction(180.0, YP3B)

# Output couplers CC3 / CC4 (.05u 600V) and self-balancing paraphase network
lc3, rc3 = s.series_h("C", "CC3", ".05u", 200.0, YP3A)
s.wire(194.0, YP3A, lc3, YP3A)
s.wire(rc3, YP3A, 218.0, YP3A)
s.junction(218.0, YP3A)

lc4, rc4 = s.series_h("C", "CC4", ".05u", 200.0, YP3B)
s.wire(194.0, YP3B, lc4, YP3B)
s.wire(rc4, YP3B, 218.0, YP3B)
s.junction(218.0, YP3B)

# 220 kΩ (upper / V4) and 270 kΩ (lower / V5) meeting at paraphase junction y=106
s.wire(218.0, YP3A, 218.0, 78.19)
s.sym("R", "RPA", "220k", 218.0, 82.0, lx=-11.5)
s.wire(218.0, 85.81, 218.0, 106.0)
s.wire(218.0, YP3B, 218.0, 121.81)
s.sym("R", "RPB", "270k", 218.0, 118.0, lx=-11.5)
s.wire(218.0, 114.19, 218.0, 106.0)
s.junction(218.0, 106.0)

# 50 kΩ return to ground (note 50 kΩ, not 56 kΩ)
s.wire(218.0, 106.0, 230.0, 106.0)
s.wire(230.0, 106.0, 230.0, 108.19)
s.sym("R", "RPT", "50k", 230.0, 112.0, lx=2.2)
s.gnd(230.0, 115.81)

# Feedback junction -> V3B grid (clear of RK2 ground and CB1 body)
s.wire(218.0, 106.0, 164.0, 106.0)
s.wire(164.0, 106.0, 164.0, 138.0)
s.wire(164.0, 138.0, v3b["g"][0], 138.0)

# ============================ V4/V5 6L6G OUTPUT STAGE =================
s.caption("Output — 6L6G pair, 250 Ω · 10 W cathode, 1 MΩ NFB & speaker jacks", 236, 34, 1.45)
v4 = s.pentode("V4", "6L6G", 252.0, YP3A, lx=6.0)
v5 = s.pentode("V5", "6L6G", 252.0, YP3B, lx=6.0)
s.wire(218.0, YP3A, v4["g1"][0], YP3A)
s.wire(218.0, YP3B, v5["g1"][0], YP3B)

# Screens straight to B+2 (no screen resistors)
for vp in (v4, v5):
    s.wire(vp["g2"][0], vp["g2"][1], vp["g2"][0] + 4.0, vp["g2"][1])
    s.glabel("B+2", vp["g2"][0] + 4.0, vp["g2"][1], 0)

# Shared cathode 250 Ω · 10 W bypassed by 25 µF · 25 V (bus clear of B+2 flags)
s.wire(v4["k"][0], v4["k"][1], 252.0, 92.0)
s.wire(252.0, 92.0, 276.0, 92.0)
s.wire(v5["k"][0], v5["k"][1], 252.0, 144.0)
s.wire(252.0, 144.0, 276.0, 144.0)
s.wire(276.0, 92.0, 276.0, 148.0)
s.junction(276.0, 144.0)
s.shunt_rc("RK66", "250 10W", "CK3", "25u", 276.0, 148.0, dx=-12.7)

# Output transformer T2 & main / extension speaker jacks
t2 = s.ot_pp("T2", "PP (unmarked)", 300.0, 100.0)
s.wire(v4["p"][0], v4["p"][1], 252.0, 58.0)
s.wire(252.0, 58.0, t2["pri_a"][0], 58.0)
s.wire(t2["pri_a"][0], 58.0, t2["pri_a"][0], t2["pri_a"][1])

s.wire(v5["p"][0], v5["p"][1], 252.0, 112.0)
s.wire(252.0, 112.0, 283.0, 112.0)
s.wire(283.0, 112.0, 283.0, t2["pri_b"][1])
s.wire(283.0, t2["pri_b"][1], t2["pri_b"][0], t2["pri_b"][1])

s.wire(t2["ct"][0], t2["ct"][1], 284.0, t2["ct"][1])
s.wire(284.0, t2["ct"][1], 284.0, 94.0)
s.glabel("B+1", 284.0, 94.0, 90)

# OT secondary -> JSPK (main, tip-grounding when unplugged) || JEXT (unswitched)
s.wire(t2["sec_c"][0], t2["sec_c"][1], 312.0, t2["sec_c"][1])
s.gnd(312.0, t2["sec_c"][1])

jspk = s.jack_sw("JSPK", "speaker", 336.0, 100.0, lx=3.8, ly=-2.5)
jext = s.jack("JEXT", "ext. speaker", 336.0, 118.0, lx=3.8, ly=-2.5)

s.wire(t2["sec_h"][0], t2["sec_h"][1], jspk["tip"][0], t2["sec_h"][1])
s.junction(320.0, t2["sec_h"][1])
s.wire(320.0, t2["sec_h"][1], 320.0, jext["tip"][1])
s.wire(320.0, jext["tip"][1], jext["tip"][0], jext["tip"][1])

s.wire(jspk["norm"][0], jspk["norm"][1], 326.0, jspk["norm"][1])
s.wire(326.0, jspk["norm"][1], 326.0, jspk["sleeve"][1])
s.wire(jspk["sleeve"][0], jspk["sleeve"][1], 326.0, jspk["sleeve"][1])
s.junction(326.0, jspk["sleeve"][1])
s.gnd(326.0, jspk["sleeve"][1])

s.wire(jext["sleeve"][0], jext["sleeve"][1], 326.0, jext["sleeve"][1])
s.gnd(326.0, jext["sleeve"][1])

# Negative feedback: 1 MΩ from OT secondary hot lead back to V4 grid (220 kΩ side)
s.junction(326.0, t2["sec_h"][1])
s.wire(326.0, t2["sec_h"][1], 326.0, 48.0)
lfb, rfb = s.series_h("R", "RFB", "1M", 236.0, 48.0)
s.wire(326.0, 48.0, rfb, 48.0)
s.wire(lfb, 48.0, 218.0, 48.0)
s.wire(218.0, 48.0, 218.0, YP3A)

# ============================ POWER SUPPLY ============================
s.caption("Power supply — mains switch, 2 A fuse, fixed line cap, HT-CT standby, 5U4G, parallel 16 µF reservoir (32 µF), two 10 kΩ · 1 W droppers", 10, 180, 1.45)

pt = s.pt("T1", "unmarked", 84.0, 206.0)
# Mains side (both pages): AC switch in one lead, 2 A fuse in the other, fixed
# 0.05 µF · 600 V cap on the transformer side of the fuse to ground (no ground switch).
s.glabel("MAINS A", 24.0, pt["pri1"][1], 180)
sw1l, sw1r = s.switch("SW1", "AC switch", 44.0, pt["pri1"][1], lx=-3.8, ly=-5.5)
s.wire(24.0, pt["pri1"][1], sw1l, pt["pri1"][1])
s.wire(sw1r, pt["pri1"][1], pt["pri1"][0], pt["pri1"][1])

s.glabel("MAINS B", 24.0, pt["pri2"][1], 180)
f1l, f1r = s.fuse("F1", "2 A", 44.0, pt["pri2"][1], lx=-2.8, ly=-5.5)
s.wire(24.0, pt["pri2"][1], f1l, pt["pri2"][1])
s.wire(f1r, pt["pri2"][1], pt["pri2"][0], pt["pri2"][1])
s.junction(62.0, pt["pri2"][1])
s.wire(62.0, pt["pri2"][1], 62.0, 214.19)
s.sym("C", "CGND", ".05u", 62.0, 218.0, lx=-14.6)
s.gnd(62.0, 221.81)

# HT secondary: ends to rectifier anodes; centre tap via standby switch SW2 to ground
s.wire(pt["ht_a"][0], pt["ht_a"][1], 102.0, pt["ht_a"][1])
s.glabel("HT_A", 102.0, pt["ht_a"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], 102.0, pt["ht_b"][1])
s.glabel("HT_B", 102.0, pt["ht_b"][1], 0)
sw2l, sw2r = s.switch("SW2", "standby", 118.0, pt["ht_ct"][1], lx=-3.8, ly=-5.5)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], sw2l, pt["ht_ct"][1])
s.wire(sw2r, pt["ht_ct"][1], 128.0, pt["ht_ct"][1])
s.gnd(128.0, pt["ht_ct"][1])

# 5U4G full-wave rectifier
RY = 216.0
for rx, ref, ht, lx in [(148.0, "V6A", "HT_A", -13.0), (166.0, "V6B", "HT_B", 6.2)]:
    s.glabel(ht, rx, 190.0, 90)
    s.wire(rx, 190.0, rx, 195.38)
    s.diode_tube(ref, "5U4G", rx, 203.0, lx=lx)
    s.wire(rx, 210.62, rx, RY)

s.wire(148.0, RY, 222.19, RY)
s.junction(166.0, RY)

# Two SEPARATE 16 µF · 450 V reservoir cans in parallel on B+1 (32 µF total)
for cx, cref in [(184.0, "CF1"), (204.0, "CF2")]:
    s.junction(cx, RY)
    s.sym("C", cref, "16u", cx, RY + 3.81, lx=2.2)
    s.gnd(cx, RY + 7.62)
s.wire(194.0, RY, 194.0, RY - 7.0)
s.junction(194.0, RY)
s.glabel("B+1", 194.0, RY - 7.0, 90)

# First 10 kΩ · 1 W dropper -> B+2 (CF3)
ld1, rd1 = s.series_h("R", "RD1", "10k 1W", 226.0, RY)
s.wire(rd1, RY, 260.19, RY)
s.junction(244.0, RY)
s.sym("C", "CF3", "16u", 244.0, RY + 3.81, lx=2.2)
s.gnd(244.0, RY + 7.62)
s.wire(244.0, RY, 244.0, RY - 7.0)
s.glabel("B+2", 244.0, RY - 7.0, 90)

# Second 10 kΩ · 1 W dropper -> B+3 (CF4)
ld2, rd2 = s.series_h("R", "RD2", "10k 1W", 264.0, RY)
s.wire(rd2, RY, 282.0, RY)
s.sym("C", "CF4", "16u", 282.0, RY + 3.81, lx=2.2)
s.gnd(282.0, RY + 7.62)
s.wire(282.0, RY, 282.0, RY - 7.0)
s.glabel("B+3", 282.0, RY - 7.0, 90)

# 6.3 V pilot lamp (drawn on layout page 2 only; one side of 6.3 V winding grounded)
s.caption("Pilot lamp (page 2)", 306, 190, 1.35)
s.glabel("6.3V HTR", 318.0, 198.0, 90)
pl = s.lamp("PL1", "pilot", 318.0, 208.0)
s.wire(318.0, 198.0, pl["hi"][0], pl["hi"][1])
s.wire(pl["lo"][0], pl["lo"][1], 318.0, 218.0)
s.gnd(318.0, 218.0)

s.write(OUT)
print(f"wrote {OUT}")
