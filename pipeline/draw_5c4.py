#!/usr/bin/env python3
"""Generate amps/5c4/schematic.kicad_sch from the stage-template library.

Values per the CBS-era reprint of the Fender "Super-Amp" Model 5C4 schematic
and layout sheets (see amps/5c4/meta.yaml). Redrawn from circuit facts; never
a trace of a factory drawing.

Both pages letter the three preamp sockets "6SC7" with parenthetical glass
miniature replacements "(12AY7)", "(12AY7)", "(12AX7)" and the note:
"NOTE - LATEST MODELS USE 12 VOLT GLASS MINIATURES IN PLACE OF 6SC7s, (SEE
PARENTHESES)". This sheet models the parenthetical miniature revision.

Rails: B+1 = +390 V (assumed — the 5C4 drawing prints no voltage chart; +390 V
is borrowed from the 5E4-A Super chart), B+2 = screens after 10k, B+3 = preamp
and phase inverter after 10k.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "5c4" / "schematic.kicad_sch"
s = Sch()

# ============================== NOTES ======================================
s.note(
    "Parenthetical revision modelled: both pages print 6SC7 sockets with "
    "\"NOTE - LATEST MODELS USE 12 VOLT GLASS MINIATURES IN PLACE OF 6SC7s, "
    "(SEE PARENTHESES)\" — V1 (12AY7), V2 (12AY7), V3 (12AX7). Original octal "
    "complement: 3× 6SC7, 2× 6L6G, 5U4G."
)
s.note(
    "CBS-era reprint (footed Columbia Records Distribution Corp., Santa Ana; "
    "no drawing code). Neither page prints a voltage chart — only Fender's "
    "±20 % voltmeter notice. B+1 (+390 V) is assumed from the 5E4-A Super."
)
s.note(
    "Page 1 notes: early models have only one speaker jack; later models add "
    "a 1 MΩ feedback resistor from voice coil to 2nd 6L6G grid (not drawn on "
    "either page). Pilot lamp shown on layout page 1 only (6.3 V winding)."
)
s.note(
    "Tone control follows schematic page 2 (wiper to mixer, 500 pF from VR1 "
    "CW to VR3 CW, 0.005 µF to ground). Layout page 1 draws VR3 wiper and CW "
    "swapped. Heaters (6.3 V, one side grounded) are not drawn."
)
s.note(
    "Speaker jacks J5 (main, shorting to ground when unplugged) and J6 (external) "
    "feed two 10 in speakers in parallel (impedances not printed). "
    "PT 6516's 6.3 V winding (one side grounded) feeds all filaments and the "
    "pilot lamp drawn on page 1."
)
s.note(
    "No part designators appear on either page; all labels here are functional. "
    "6L6G simulation borrows the 5881 model. V1/V2 are grid-leak biased with "
    "grounded cathodes and 5 MΩ leaks (see notes for zero-grid-current caveat)."
)

# ================= CHANNEL 1 — paralleled 12AY7 (ex-6SC7) ==================
s.caption("Channel 1 — V1 (6SC7 / 12AY7), paralleled, grid-leak biased", 16, 22, 1.5)
for jref, y, cin, rg, vref in [
    ("J1", 44, "CIN1", "RG1A", "V1A"),
    ("J2", 68, "CIN2", "RG1B", "V1B"),
]:
    j = s.jack_sw(jref, "1/4 in", 22, y + 2.54, mirror=True)
    s.wire(j["sleeve"][0], y + 5.08, 32, y + 5.08)
    s.wire(32, y + 5.08, 32, y + 8)
    s.wire(j["norm"][0], y + 2.54, 32, y + 2.54)
    s.wire(32, y + 2.54, 32, y + 5.08)
    s.junction(32, y + 5.08)
    s.gnd(32, y + 8)
    cl, cr = s.series_h("C", cin, ".1u 200V", 41, y)
    s.wire(j["tip"][0], y, cl, y)
    s.wire(cr, y, 54, y)
    s.junction(54, y)
    s.sym("R", rg, "5M", 54, y + 3.81, lx=-10.2)
    s.gnd(54, y + 7.62)
    t = s.triode(vref, "12AY7", 76, y)
    s.wire(54, y, t["g"][0], y)
    if vref == "V1A":
        v1a = t
    else:
        v1b = t

# paralleled plates off axis (x=66) -> 250k to B+3
s.wire(76, v1a["p"][1], 66, v1a["p"][1])
s.wire(76, v1b["p"][1], 66, v1b["p"][1])
s.wire(66, v1a["p"][1], 66, v1b["p"][1])
s.junction(66, v1a["p"][1])
s.junction(66, v1b["p"][1])
s.plate_load("RL1", "250k", (66, v1a["p"][1]), "B+3")
TEE1 = v1a["p"][1] - 3.48

# paralleled cathodes straight to ground (grid-leak bias)
s.wire(76, v1a["k"][1], 88, v1a["k"][1])
s.wire(76, v1b["k"][1], 88, v1b["k"][1])
s.wire(88, v1a["k"][1], 88, v1b["k"][1])
s.junction(88, v1b["k"][1])
s.wire(88, v1b["k"][1], 88, v1b["k"][1] + 4)
s.gnd(88, v1b["k"][1] + 4)

# coupler CC1 -> VR1 CW lug (and CT1 feed)
cl, cr = s.series_h("C", "CC1", ".1u 600V", 104, TEE1)
s.wire(66, TEE1, cl, TEE1)
s.junction(66, TEE1)
s.wire(cr, TEE1, 122, TEE1)
s.junction(122, TEE1)
s.wire(122, TEE1, 122, 48.19)
s.sym("POT", "VR1", "1M vol", 122, 52, rot=0, lx=-13.8, ly=-0.8)
s.gnd(122, 55.81)
s.wire(127.08, 52, 136, 52)

# ================= CHANNEL 2 — paralleled 12AY7 (ex-6SC7) ==================
s.caption("Channel 2 — V2 (6SC7 / 12AY7), paralleled, grid-leak biased", 16, 82, 1.5)
for jref, y, cin, rg, vref in [
    ("J3", 104, "CIN3", "RG2A", "V2A"),
    ("J4", 128, "CIN4", "RG2B", "V2B"),
]:
    j = s.jack_sw(jref, "1/4 in", 22, y + 2.54, mirror=True)
    s.wire(j["sleeve"][0], y + 5.08, 32, y + 5.08)
    s.wire(32, y + 5.08, 32, y + 8)
    s.wire(j["norm"][0], y + 2.54, 32, y + 2.54)
    s.wire(32, y + 2.54, 32, y + 5.08)
    s.junction(32, y + 5.08)
    s.gnd(32, y + 8)
    cl, cr = s.series_h("C", cin, ".1u 200V", 41, y)
    s.wire(j["tip"][0], y, cl, y)
    s.wire(cr, y, 54, y)
    s.junction(54, y)
    s.sym("R", rg, "5M", 54, y + 3.81, lx=-10.2)
    s.gnd(54, y + 7.62)
    t = s.triode(vref, "12AY7", 76, y)
    s.wire(54, y, t["g"][0], y)
    if vref == "V2A":
        v2a = t
    else:
        v2b = t

# paralleled plates off axis (x=66) -> 250k to B+3
s.wire(76, v2a["p"][1], 66, v2a["p"][1])
s.wire(76, v2b["p"][1], 66, v2b["p"][1])
s.wire(66, v2a["p"][1], 66, v2b["p"][1])
s.junction(66, v2a["p"][1])
s.junction(66, v2b["p"][1])
s.plate_load("RL2", "250k", (66, v2a["p"][1]), "B+3")
TEE2 = v2a["p"][1] - 3.48

# paralleled cathodes straight to ground (grid-leak bias)
s.wire(76, v2a["k"][1], 88, v2a["k"][1])
s.wire(76, v2b["k"][1], 88, v2b["k"][1])
s.wire(88, v2a["k"][1], 88, v2b["k"][1])
s.junction(88, v2b["k"][1])
s.wire(88, v2b["k"][1], 88, v2b["k"][1] + 4)
s.gnd(88, v2b["k"][1] + 4)

# coupler CC2 -> VR2 CW lug
cl, cr = s.series_h("C", "CC2", ".1u 600V", 104, TEE2)
s.wire(66, TEE2, cl, TEE2)
s.junction(66, TEE2)
s.wire(cr, TEE2, 122, TEE2)
s.wire(122, TEE2, 122, 108.19)
s.sym("POT", "VR2", "1M vol", 122, 112, rot=0, lx=-13.8, ly=-0.8)
s.gnd(122, 115.81)
s.wire(127.08, 112, 136, 112)

# ================= MIXER + SINGLE-KNOB TONE CONTROL ========================
# Vertical mixer bus joining VR1 wiper, VR2 wiper, VR3 wiper -> V3A grid
s.wire(136, 52, 136, 112)
s.junction(136, 62)
s.junction(136, 82)

# VR3 tone pot (rot=180 -> wiper faces left onto mixer bus)
s.sym("POT", "VR3", "1M tone", 150, 82, rot=180, lx=3.2, ly=-1.4, label_rot=0)
s.wire(144.92, 82, 136, 82)

# CT1 500p from CC1/VR1 CW (y=TEE1) -> VR3 top lug (pin 3, y=78.19)
cl, cr = s.series_h("C", "CT1", "500p", 136, TEE1)
s.wire(122, TEE1, cl, TEE1)
s.wire(cr, TEE1, 150, TEE1)
s.wire(150, TEE1, 150, 78.19)

# CT2 .005u 600V from VR3 bottom lug (pin 1, y=85.81) -> GND
s.wire(150, 85.81, 150, 91.19)
s.sym("C", "CT2", ".005u 600V", 150, 95, lx=2.8, ly=-0.4)
s.gnd(150, 98.81)

# ======== PHASE INVERTER — V3 (6SC7 / 12AX7), grounded-bottom paraphase ===
s.caption("Paraphase inverter — V3 (6SC7 / 12AX7)", 172, 22, 1.5)
v3a = s.triode("V3A", "12AX7", 190, 62)
v3b = s.triode("V3B", "12AX7", 190, 118)
# MIX line -> V3A grid (passes cleanly above VR3 body at y=82)
s.wire(136, 62, v3a["g"][0], 62)

s.plate_load("RLA", "250k", v3a["p"], "B+3")
s.plate_load("RLB", "250k", v3b["p"], "B+3")
TEEA = v3a["p"][1] - 3.48
TEEB = v3b["p"][1] - 3.48

# Shared V3 cathode: 2.5k bypassed by 25u 25V
s.wire(v3a["k"][0], v3a["k"][1], v3a["k"][0], 72)
s.wire(v3a["k"][0], 72, 202, 72)
s.wire(v3b["k"][0], v3b["k"][1], v3b["k"][0], 128)
s.wire(v3b["k"][0], 128, 202, 128)
s.wire(202, 72, 202, 132)
s.junction(202, 128)
s.shunt_rc("RK3", "2.5k", "CK3", "25u 25V", 202, 132, dx=11.0)

# 100 pF stabilizing cap across V3A and V3B plates
s.junction(190, TEEA)
s.wire(190, TEEA, 214, TEEA)
s.junction(214, TEEA)
s.junction(190, TEEB)
s.wire(190, TEEB, 214, TEEB)
s.junction(214, TEEB)
s.wire(214, TEEA, 214, 72)
s.sym("C", "CPB", "100p", 214, 75.81, lx=2.6)
s.wire(214, 79.62, 214, TEEB)

# Output couplers CC3/CC4 -> NG4/NG5
cl, cr = s.series_h("C", "CC3", ".05u 600V", 228, TEEA)
s.wire(214, TEEA, cl, TEEA)
s.wire(cr, TEEA, 248, TEEA)
s.junction(248, TEEA)

cl, cr = s.series_h("C", "CC4", ".05u 600V", 228, TEEB)
s.wire(214, TEEB, cl, TEEB)
s.wire(cr, TEEB, 248, TEEB)
s.junction(248, TEEB)

# Paraphase divider: RGL1 (250k) from NG4 -> G3B tap -> RPP (6.8k) -> GND
s.wire(248, TEEA, 248, 60)
s.sym("R", "RGL1", "250k", 248, 63.81, lx=2.8)
s.wire(248, 67.62, 248, 80)
s.junction(248, 80)
s.sym("R", "RPP", "6.8k", 248, 83.81, lx=2.8)
s.gnd(248, 87.62)

# G3B tap back to V3B grid (clean horizontal run at y=80? Use a flag to avoid
# crossing CPB, RLA/RLB, and RK3 bus cleanly — wait, label or wire?
# A direct wire from (248,80) -> (248,148) -> (172,148) -> (172,118) -> V3B grid
#? Even simpler: route (248,80) down to 148? No, RPP sits right below!
# Use (248,80) -> (238,80) -> (238,146) -> (172,146) -> (172,118) -> V3B grid!
s.wire(248, 80, 238, 80)
s.wire(238, 80, 238, 148)
s.wire(238, 148, 174, 148)
s.wire(174, 148, 174, 118)
s.wire(174, 118, v3b["g"][0], 118)

# RGL2 (250k) from NG5 -> GND
s.wire(248, TEEB, 248, 112)
s.sym("R", "RGL2", "250k", 248, 115.81, lx=2.8)
s.gnd(248, 119.62)

# =================== OUTPUT STAGE — 2x 6L6G, OT 1848 =======================
s.caption("Output — 2× 6L6G cathode-biased, OT 1848", 272, 22, 1.5)
v4 = s.pentode("V4", "6L6G", 278, TEEA, lx=-14.0, ly=-12.8)
v5 = s.pentode("V5", "6L6G", 278, TEEB, lx=-14.0, ly=-12.8)
# Short wire leads before grid pins (248 -> 270.38 = 22.4 mm!)
s.wire(248, TEEA, v4["g1"][0], TEEA)
s.wire(248, TEEB, v5["g1"][0], TEEB)

# Both screens tied directly to B+2
for p in (v4, v5):
    s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 5, p["g2"][1])
    s.glabel("B+2", p["g2"][0] + 5, p["g2"][1], 0)

# Shared cathode: 250 Ω 10 W bypassed by 25 µF 25 V
s.wire(v4["k"][0], v4["k"][1], v4["k"][0], 62)
s.wire(v4["k"][0], 62, 294, 62)
s.wire(v5["k"][0], v5["k"][1], v5["k"][0], 114)
s.wire(v5["k"][0], 114, 294, 114)
s.wire(294, 62, 294, 122)
s.junction(294, 114)
s.shunt_rc("RKOUT", "250 10W", "CKOUT", "25u 25V", 294, 122, dx=12.0)

# Output transformer T2 (1848)
ot = s.ot_pp("T2", "1848", 332, 76.9)
s.wire(v4["p"][0], v4["p"][1], v4["p"][0], 36)
s.wire(v4["p"][0], 36, 314, 36)
s.wire(314, 36, 314, ot["pri_a"][1])
s.wire(314, ot["pri_a"][1], ot["pri_a"][0], ot["pri_a"][1])

s.wire(v5["p"][0], v5["p"][1], v5["p"][0], 90)
s.wire(v5["p"][0], 90, 314, 90)
s.wire(314, 90, 314, ot["pri_b"][1])
s.wire(314, ot["pri_b"][1], ot["pri_b"][0], ot["pri_b"][1])

s.wire(ot["ct"][0], ot["ct"][1], 308, ot["ct"][1])
s.glabel("B+1", 308, ot["ct"][1], 180)

# Secondary -> J5 (SPKR, shorting) and J6 (EXT SPKR)
s.wire(ot["sec_c"][0], ot["sec_c"][1], 346, ot["sec_c"][1])
s.gnd(346, ot["sec_c"][1])

j5 = s.jack_sw("J5", "SPKR", 364, 66.54, lx=3.0, ly=-6.6)
j6 = s.jack("J6", "EXT SPKR", 364, 88.54, lx=3.0, ly=-6.6)
s.wire(ot["sec_h"][0], ot["sec_h"][1], 352, ot["sec_h"][1])
s.wire(352, ot["sec_h"][1], 352, 64)
s.wire(352, 64, j5["tip"][0], 64)
s.junction(352, ot["sec_h"][1])
s.wire(352, ot["sec_h"][1], 352, 86)
s.wire(352, 86, j6["tip"][0], 86)
s.wire(j5["norm"][0], 66.54, 355, 66.54)
s.wire(355, 66.54, 355, 69.08)
s.junction(355, 69.08)
s.wire(j5["sleeve"][0], 69.08, 355, 69.08)
s.wire(355, 69.08, 355, 72)
s.gnd(355, 72)
s.wire(j6["sleeve"][0], 91.08, 355, 91.08)
s.wire(355, 91.08, 355, 94)
s.gnd(355, 94)

# =================== POWER SUPPLY — PT 6516, 5U4G ==========================
s.caption(
    "Power — PT 6516, 5U4G rectifier (B+1 assumed +390 V; no voltage chart on sheet)",
    16, 166, 1.5,
)
s.glabel("MAINS A", 16, 186.92, 180)
s.wire(16, 186.92, 22, 186.92)
sl, sr = s.switch("SW1", "SPST", 40, 186.92)
s.wire(22, 186.92, sl, 186.92)
t1 = s.pt("T1", "6516", 88, 192)
s.wire(sr, 186.92, t1["pri1"][0], 186.92)

s.glabel("MAINS B", 16, 197.08, 180)
s.wire(16, 197.08, 22, 197.08)
fl, fr = s.fuse("F1", "2A", 40, 197.08)
s.wire(22, 197.08, fl, 197.08)
s.wire(fr, 197.08, t1["pri2"][0], 197.08)
s.junction(64, 197.08)
s.wire(64, 197.08, 64, 200.19)
s.sym("C", "CDEATH", ".05u 600V", 64, 204, lx=-14.2, ly=-0.4)
s.gnd(64, 207.81)

for pin, label in [("ht_a", "HT_A"), ("ht_ct", "GND"), ("ht_b", "HT_B")]:
    x, y = t1[pin]
    s.wire(x, y, x + 6, y)
    s.glabel(label, x + 6, y, 0)

for x, ref, ht in [(128, "V6A", "HT_A"), (148, "V6B", "HT_B")]:
    s.glabel(ht, x, 170, 90)
    s.wire(x, 170, x, 175.38)
    s.diode_tube(ref, "5U4G", x, 183, lx=(-12.6 if ref == "V6A" else 6.0))
    s.wire(x, 190.62, x, 196)
s.wire(128, 196, 194, 196)
s.junction(148, 196)

# Parallel reservoir caps CF1A + CF1B (16u 450V each = 32u total at B+1)
s.junction(164, 196)
s.sym("C", "CF1A", "16u 450V", 164, 199.81, lx=2.6)
s.gnd(164, 203.62)
s.junction(184, 196)
s.sym("C", "CF1B", "16u 450V", 184, 199.81, lx=2.6)
s.gnd(184, 203.62)
s.wire(194, 196, 194, 182)
s.glabel("B+1", 194, 182, 90)
s.junction(194, 196)

# RD1 10k -> CF2 (B+2 screens)
s.wire(194, 196, 206, 196)
rl, rr = s.series_h("R", "RD1", "10k", 216, 196)
s.wire(206, 196, rl, 196)
s.wire(rr, 196, 250, 196)
s.junction(240, 196)
s.sym("C", "CF2", "16u 450V", 240, 199.81, lx=2.6)
s.gnd(240, 203.62)
s.wire(250, 196, 250, 182)
s.glabel("B+2", 250, 182, 90)
s.junction(250, 196)

# RD2 10k -> CF3 (B+3 preamp + PI)
s.wire(250, 196, 262, 196)
rl, rr = s.series_h("R", "RD2", "10k", 272, 196)
s.wire(262, 196, rl, 196)
s.wire(rr, 196, 306, 196)
s.junction(296, 196)
s.sym("C", "CF3", "16u 450V", 296, 199.81, lx=2.6)
s.gnd(296, 203.62)
s.wire(306, 196, 306, 182)
s.glabel("B+3", 306, 182, 90)

s.write(OUT)
print(f"wrote {OUT}")
