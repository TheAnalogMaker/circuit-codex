#!/usr/bin/env python3
"""Generate amps/5d5/schematic.kicad_sch from the stage-template library.

Values per Fender "Pro-Amp" Model 5D5 drawing code I-ED (both pages; see
amps/5d5/meta.yaml sources): two paralleled 12AY7 input channels on a shared
470 Ω · 1 W cathode, 1 MΩ tone blend (500 pF mica / 0.005 µF · 600 V), 12AX7
driver + self-balancing paraphase inverter (50 kΩ return, 100 pF plate bridge),
cathode-biased 6L6G pair (250 Ω · 10 W), 1 MΩ negative feedback from the OT
secondary to V4's grid, 5U4G rectifier, 4 × 16 µF · 450 V filter cans and two
10 kΩ · 1 W rail droppers.

Redrawn from circuit facts — never a trace of a factory drawing.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "5d5" / "schematic.kicad_sch"
s = Sch()

# ============================ NOTES BAND =============================
s.note("Page 1 (schematic, I-ED) prints no voltages. The eleven tube-pin and "
       "rail voltages on this sheet are from page 2 (layout, I-ED) under "
       "Fender's ±20% electronic-voltmeter notice.")
s.note("Each 12AY7 channel straps both triode halves in parallel (page 2 pins "
       "1+6, 2+7, 3+8); all four cathodes share RK1 (470 Ω · 1 W) and CK1 "
       "(25 µF · 25 V). Page 1 routes jack 1 and jack 2 to separate grids "
       "without drawing a strap; page 2 straps pins 2 and 7 together.")
s.note("RFB (1 MΩ) returns negative feedback from the output transformer "
       "secondary hot lead to V4's grid (the 220 kΩ side). The paraphase "
       "return RPT is 50 kΩ (not 56 kΩ).")
s.note("Mains switch, 2 A fuse, 0.05 µF · 600 V line-to-chassis capacitor, "
       "standby switch (in HT centre tap), input-jack switches, speaker jacks, "
       "heaters and pilot lamp (page 2 only) are omitted here — see the parts list.")
s.note("Page 1 marks 1 W on RD1, RD2 and RK1 and 10 W on RK66; page 2 marks "
       "only RK66 (10 W). Page 2 adds 600 V on CT2, \"MICA\" on CT1 and "
       "\"100 MMF\" on CB1. Do not build the mains line cap as drawn.")
s.note("Designators are this site's own; the factory sheets letter none. "
       "RL = plate load, RK = cathode, RD = dropper, CF = filter, CC = coupler.")

# ============================ V1 & V2 PARALLELED 12AY7 ================
# Channel 1: V1A + V1B strapped in parallel, two jacks, bare 1 MΩ leaks
s.caption("Channels 1 & 2 — two paralleled 12AY7 bottles, shared 470 Ω cathode", 16, 36, 1.5)

for y_in1, y_in2, j1, j2, g1, g2, y_a, y_b, ra, rb, rl, cc, vr in [
    (66, 80, "IN 1", "IN 2", "RG1", "RG2", 66, 86, "V1A", "V1B", "RL1", "CC1", "VR1"),
    (112, 126, "IN 3", "IN 4", "RG3", "RG4", 112, 132, "V2A", "V2B", "RL2", "CC2", "VR2"),
]:
    gx = 46.0
    s.glabel(j1, 18, y_in1, 180)
    s.wire(18, y_in1, 28, y_in1)
    s.junction(28, y_in1)
    s.sym("R", g1, "1M", 28, y_in1 + 3.81, lx=2.0)
    s.gnd(28, y_in1 + 7.62)

    s.glabel(j2, 18, y_in2, 180)
    s.wire(18, y_in2, 38, y_in2)
    s.junction(38, y_in2)
    s.sym("R", g2, "1M", 38, y_in2 + 3.81, lx=2.0)
    s.gnd(38, y_in2 + 7.62)

    # Tie both jacks onto the strapped parallel grid bus
    s.wire(28, y_in1, gx, y_in1)
    s.wire(38, y_in2, gx, y_in2)
    s.wire(gx, y_a, gx, y_b)
    s.junction(gx, y_in2)

    ta = s.triode(ra, "12AY7", 56, y_a, lx=6.0)
    tb = s.triode(rb, "12AY7", 56, y_b, lx=6.0)
    s.wire(gx, y_a, ta["g"][0], y_a)
    s.wire(gx, y_b, tb["g"][0], y_b)

    # Parallel plates -> right bus at x=66 -> plate load to B+3 & coupler
    px = 68.0
    s.wire(ta["p"][0], ta["p"][1], px, ta["p"][1])
    s.wire(tb["p"][0], tb["p"][1], px, tb["p"][1])
    s.wire(px, ta["p"][1], px, tb["p"][1])
    s.junction(px, ta["p"][1])

# Plate loads & couplers for V1 (y_p = 58.38) and V2 (y_p = 104.38)
s.sym("R", "RL1", "100k", 68, 54.57, lx=2.2)
s.wire(68, 50.76, 68, 46)
s.glabel("B+3", 68, 46, 90)

s.sym("R", "RL2", "100k", 68, 100.57, lx=2.2)
s.wire(68, 96.76, 68, 92)
s.glabel("B+3", 68, 92, 90)

# Shared cathode for all four 12AY7 halves (V1A/V1B/V2A/V2B)
kx = 62.0
s.wire(56, 73.62, kx, 73.62)
s.wire(56, 93.62, kx, 93.62)
s.wire(56, 119.62, kx, 119.62)
s.wire(56, 139.62, kx, 139.62)
s.wire(kx, 73.62, kx, 144)
s.junction(kx, 93.62)
s.junction(kx, 119.62)
s.junction(kx, 139.62)
s.shunt_rc("RK1", "470 1W", "CK1", "25u", kx, 144, dx=-10.16)

# ============================ COUPLERS, VOLUME & TONE =================
# Channel 1 coupler at y = 58.38 -> VR1 wiper at x=98
s.wire(68, 58.38, 76, 58.38)
l1, r1 = s.series_h("C", "CC1", ".05u", 80, 58.38)
s.wire(76, 58.38, l1, 58.38)
s.wire(r1, 58.38, 92.92, 58.38)
s.junction(87, 58.38)   # tone treble cap tap (channel 1 coupler node)
s.sym("POT", "VR1", "1M vol", 98, 58.38, rot=180, lx=2.6, ly=-2.5, label_rot=0)
s.gnd(98, 54.57, 90)
s.wire(98, 62.19, 98, 86)

# Channel 2 coupler at y = 104.38 -> VR2 wiper at x=98
s.wire(68, 104.38, 76, 104.38)
l2, r2 = s.series_h("C", "CC2", ".05u", 80, 104.38)
s.wire(76, 104.38, l2, 104.38)
s.wire(r2, 104.38, 92.92, 104.38)
s.sym("POT", "VR2", "1M vol", 98, 104.38, rot=180, lx=2.6, ly=2.5, label_rot=0)
s.gnd(98, 108.19)
s.wire(98, 100.57, 98, 86)
s.junction(98, 86)

# Tone blend pot VR3: wiper on V3A grid bus (y=86), top -> CT1 (500p) -> ch1 coupler,
# bottom -> CT2 (.005u) -> GND
s.sym("POT", "VR3", "1M tone", 116, 106, rot=180, lx=2.6, ly=0.0, label_rot=0)
s.wire(110.92, 106, 110.92, 86)
s.junction(110.92, 86)
# CT1 (500 pF mica) from VR3 top (116, 102.19) to ch 1 coupler node (87, 58.38)
s.wire(116, 102.19, 116, 98)
s.sym("C", "CT1", "500p", 116, 94.19, lx=2.4)
s.wire(116, 90.38, 116, 70)
s.wire(116, 70, 87, 70)
s.wire(87, 70, 87, 58.38)
# CT2 (0.005 uF 600V) from VR3 bottom (116, 109.81) to GND
s.wire(116, 109.81, 116, 114)
s.sym("C", "CT2", ".005u", 116, 117.81, lx=2.4)
s.gnd(116, 121.62)

# ============================ V3 12AX7 DRIVER + PARAPHASE PI ==========
s.caption("Driver & paraphase inverter (12AX7)", 128, 36, 1.5)
v3a = s.triode("V3A", "12AX7", 140, 86, lx=6.0, unit=2)
s.wire(98, 86, v3a["g"][0], 86)
s.plate_load("RL3", "100k", v3a["p"], "B+3")
s.wire(v3a["k"][0], v3a["k"][1], 140, 96)
s.shunt_rc("RK2", "1.5k", "CK2", "25u", 140, 96, dx=-10.16)

v3b = s.triode("V3B", "12AX7", 158, 134, lx=6.0, unit=1)
s.plate_load("RL4", "100k", v3b["p"], "B+3")
s.wire(v3b["k"][0], v3b["k"][1], 158, 144)
s.sym("R", "RK3", "1.5k", 158, 147.81, lx=2.2)   # unbypassed
s.gnd(158, 151.62)

# 100 pF bridge across V3A and V3B plates
s.junction(140, 74.9)
s.wire(140, 74.9, 166, 74.9)
s.junction(152, 74.9)
s.wire(152, 74.9, 152, 92)
s.sym("C", "CB1", "100p", 152, 95.81, lx=-10.0)
s.wire(152, 99.62, 152, 122.9)
s.wire(152, 122.9, 166, 122.9)
s.junction(158, 122.9)

# Output couplers CC3 / CC4 and self-balancing paraphase network
lc3, rc3 = s.series_h("C", "CC3", ".05u", 170, 74.9)
s.wire(166, 74.9, lc3, 74.9)
s.wire(rc3, 74.9, 186, 74.9)
s.junction(186, 74.9)

lc4, rc4 = s.series_h("C", "CC4", ".05u", 170, 122.9)
s.wire(166, 122.9, lc4, 122.9)
s.wire(rc4, 122.9, 186, 122.9)
s.junction(186, 122.9)

# 220 kΩ (upper / V4) and 270 kΩ (lower / V5) meeting at paraphase junction y=102
s.sym("R", "RPA", "220k", 186, 78.71, lx=-11.5)
s.wire(186, 82.52, 186, 102)
s.sym("R", "RPB", "270k", 186, 119.09, lx=-11.5)
s.wire(186, 115.28, 186, 102)
s.junction(186, 102)
# 50 kΩ return to ground (note 50 kΩ, not 56 kΩ)
s.wire(186, 102, 195, 102)
s.sym("R", "RPT", "50k", 195, 105.81, lx=2.2)
s.gnd(195, 109.62)
# Feedback junction -> V3B grid
s.wire(186, 102, 144, 102)
s.wire(144, 102, 144, 134)
s.wire(144, 134, v3b["g"][0], 134)

# ============================ V4/V5 6L6G OUTPUT STAGE =================
s.caption("Output — 6L6G pair, 250 Ω · 10 W cathode, 1 MΩ NFB", 204, 36, 1.5)
v4 = s.pentode("V4", "6L6G", 216, 74.9, lx=6.0)
v5 = s.pentode("V5", "6L6G", 216, 122.9, lx=6.0)
s.wire(186, 74.9, v4["g1"][0], 74.9)
s.wire(186, 122.9, v5["g1"][0], 122.9)

# Screens straight to B+2 (no screen resistors)
for vp in (v4, v5):
    s.wire(vp["g2"][0], vp["g2"][1], vp["g2"][0] + 4, vp["g2"][1])
    s.glabel("B+2", vp["g2"][0] + 4, vp["g2"][1], 0)

# Shared cathode 250 Ω · 10 W bypassed by 25 µF · 25 V
s.wire(v4["k"][0], v4["k"][1], 216, 92)
s.wire(216, 92, 232, 92)
s.wire(v5["k"][0], v5["k"][1], 216, 140)
s.wire(216, 140, 232, 140)
s.wire(232, 92, 232, 144)
s.junction(232, 140)
s.shunt_rc("RK66", "250 10W", "CK3", "25u", 232, 144, dx=-12.7)

# Output transformer T2
t2 = s.ot_pp("T2", "PP (unmarked)", 256, 99)
s.wire(v4["p"][0], v4["p"][1], 216, 62)
s.wire(216, 62, t2["pri_a"][0], 62)
s.wire(t2["pri_a"][0], 62, t2["pri_a"][0], t2["pri_a"][1])

s.wire(v5["p"][0], v5["p"][1], 216, 110)
s.wire(216, 110, 240, 110)
s.wire(240, 110, 240, t2["pri_b"][1])
s.wire(240, t2["pri_b"][1], t2["pri_b"][0], t2["pri_b"][1])

s.wire(t2["ct"][0], t2["ct"][1], 242, t2["ct"][1])
s.wire(242, t2["ct"][1], 242, 94)
s.glabel("B+1", 242, 94, 90)

s.wire(t2["sec_h"][0], t2["sec_h"][1], 274, t2["sec_h"][1])
s.glabel("SPKR", 274, t2["sec_h"][1], 0)
s.wire(t2["sec_c"][0], t2["sec_c"][1], 274, t2["sec_c"][1])
s.glabel("GND", 274, t2["sec_c"][1], 0)

# Negative feedback: 1 MΩ from OT secondary hot lead back to V4 grid (220 kΩ side)
s.junction(270, t2["sec_h"][1])
s.wire(270, t2["sec_h"][1], 270, 56)
s.wire(270, 56, 200, 56)
lfb, rfb = s.series_h("R", "RFB", "1M", 196, 56)
s.wire(200, 56, rfb, 56)
s.wire(lfb, 56, 186, 56)
s.wire(186, 56, 186, 74.9)

# ============================ POWER SUPPLY ============================
s.caption("Power supply — 5U4G, parallel 16 µF reservoir (32 µF), two 10 kΩ · 1 W droppers", 16, 160, 1.5)
pt = s.pt("T1", "unmarked", 38, 184)
s.wire(pt["pri1"][0], pt["pri1"][1], 24, pt["pri1"][1])
s.glabel("MAINS", 24, pt["pri1"][1], 180)
s.wire(pt["pri2"][0], pt["pri2"][1], 24, pt["pri2"][1])
s.glabel("MAINS N", 24, pt["pri2"][1], 180)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], 52, pt["ht_ct"][1])
s.gnd(52, pt["ht_ct"][1], 0)
s.wire(pt["ht_a"][0], pt["ht_a"][1], 62, pt["ht_a"][1])
s.glabel("HT_A", 62, pt["ht_a"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], 62, pt["ht_b"][1])
s.glabel("HT_B", 62, pt["ht_b"][1], 0)

RY = 194.0
for rx, ref, ht, lx in [(88, "V6A", "HT_A", -13.0), (104, "V6B", "HT_B", 6.2)]:
    s.glabel(ht, rx, 168, 90)
    s.wire(rx, 168, rx, 173.38)
    s.diode_tube(ref, "5U4G", rx, 181.0, lx=lx)
    s.wire(rx, 188.62, rx, RY)

s.wire(88, RY, 146.19, RY)
s.junction(104, RY)

# Two 16 µF · 450 V reservoir cans in parallel on B+1 (32 µF total)
for cx, cref in [(116, "CF1"), (130, "CF2")]:
    s.junction(cx, RY)
    s.sym("C", cref, "16u", cx, RY + 3.81, lx=2.2)
    s.gnd(cx, RY + 7.62)
s.wire(123, RY, 123, RY - 6)
s.junction(123, RY)
s.glabel("B+1", 123, RY - 6, 90)

# First 10 kΩ · 1 W dropper -> B+2 (CF3)
ld1, rd1 = s.series_h("R", "RD1", "10k 1W", 150, RY)
s.wire(146.19, RY, ld1, RY)
s.wire(rd1, RY, 170.19, RY)
s.junction(162, RY)
s.sym("C", "CF3", "16u", 162, RY + 3.81, lx=2.2)
s.gnd(162, RY + 7.62)
s.wire(162, RY, 162, RY - 6)
s.glabel("B+2", 162, RY - 6, 90)

# Second 10 kΩ · 1 W dropper -> B+3 (CF4)
ld2, rd2 = s.series_h("R", "RD2", "10k 1W", 174, RY)
s.wire(170.19, RY, ld2, RY)
s.wire(rd2, RY, 190, RY)
s.sym("C", "CF4", "16u", 190, RY + 3.81, lx=2.2)
s.gnd(190, RY + 7.62)
s.wire(190, RY, 190, RY - 6)
s.glabel("B+3", 190, RY - 6, 90)

s.write(OUT)
print(f"wrote {OUT}")
