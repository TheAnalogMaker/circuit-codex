#!/usr/bin/env python3
"""Generate amps/5d4/schematic.kicad_sch from the stage-template library.

Values per Fender "SUPER-AMP" Model 5D4 (drawing code I-ED), pages 1 (layout)
and 2 (schematic). Redrawn from circuit facts; never a trace of a factory
drawing.

The sheet reads left to right:
  - Channel 1 (top left): two switching input jacks (no stoppers), 1 MΩ grid
    leaks, paralleled 12AY7 (V1A/V1B), 100 kΩ plate load, 0.05 µF coupler to
    VR1 wiper.
  - Channel 2 (bottom left): matching two switching input jacks (no stoppers),
    1 MΩ grid leaks, paralleled 12AY7 (V2A/V2B), 100 kΩ plate load, 0.05 µF
    coupler to VR2 wiper.
  - Shared 470 Ω 1 W cathode resistor bypassed by 25 µF 25 V serves all four
    12AY7 triode sections.
  - Wiper-fed 1 MΩ volume pots (VR1, VR2) and 1 MΩ blend tone pot (VR3: 500 pF
    from VR1 wiper, 0.005 µF to ground, wiper on the V3A mixing node).
  - V3 12AX7: V3A driver (pins 1/2/3, unit=2 per page 1; bypassed 1.5 kΩ) and
    V3B self-balancing paraphase inverter (pins 6/7/8, unit=1 per page 1;
    unbypassed 1.5 kΩ), 100 pF across plates, 220 kΩ / 270 kΩ grid leaks
    meeting at the 50 kΩ return.
  - V4 / V5 6L6G push-pull output pair on a shared 250 Ω 10 W / 25 µF cathode,
    screens straight on B+2, 1 MΩ global NFB from OT secondary hot lead to V4
    grid, main + extension speaker jacks.
  - Bottom: mains fuse (2 A), AC switch, 0.05 µF 600 V line cap, PT with
    standby switch on the HT centre tap to ground, 5U4G full-wave rectifier,
    pilot lamp (page 1 only), two 10 kΩ 1 W droppers and four 16 µF 450 V
    filter caps (page 2 places C11 in parallel with C13 on B+3; page 1 places
    C11 in parallel with C10 on B+1).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "5d4" / "schematic.kicad_sch"
s = Sch()

# ============================== NOTES ======================================
s.note(
    "Fender I-ED notes: \"ALL RESISTORS 1/2 WATT UNLESS OTHERWISE SPECIFIED\" "
    "(page 2); \"VOLTAGES READ TO GROUND WITH ELECTRONIC VOLTMETER. VALUES "
    "SHOWN + OR - 20%\" (page 1)."
)
s.note(
    "Discrepancy between I-ED pages: both draw four 16 µF · 450 V filter cans "
    "(C10–C13). Page 2 (schematic, drawn here) parallels C11 with C13 on B+3 "
    "(+235 V preamp rail); page 1 (layout) parallels C11 with C10 on B+1 "
    "(+370 V reservoir). Page 2 marks 470 Ω and both 10 kΩ resistors 1 W; "
    "page 1 omits those wattage ratings."
)
s.note(
    "Both 12AY7 bottles (V1, V2) wire both halves in parallel (page 1 straps "
    "pins 1–6, 2–7 and 3–8 on both sockets). All four sections share one "
    "470 Ω · 1 W / 25 µF cathode. Neither page prints transformer part "
    "numbers or impedances; 6.3 V heaters are omitted."
)
s.note(
    "Pilot lamp PL1 appears on page 1 (layout) wired to the 6.3 V heater bus "
    "and is omitted on page 2. Twin parallel 10-inch speakers on the main "
    "speaker jack (JS1) are noted here; impedance is not marked on I-ED."
)

# ==================== INPUTS + PARALLELED 12AY7 PREAMPS ====================
s.caption("Channel 1 — paralleled 12AY7 (V1A/V1B), no grid stoppers", 16, 22, 1.6)
s.caption("Channel 2 — paralleled 12AY7 (V2A/V2B), no grid stoppers", 16, 86, 1.6)

# Channel 1: J1/J2 (switching) -> V1A/V1B paralleled (pins 2-7 strapped per p1)
# Channel 2: J3/J4 (switching) -> V2A/V2B paralleled (pins 2-7 strapped per p1)
def draw_ch(j1ref, j2ref, rg1, rg2, va_ref, vb_ref, rl_ref, y_top, y_bot, plate_x=86, grid_x=66):
    y_mid = (y_top + y_bot) / 2
    # Jack 1 (top)
    j1 = s.jack_sw(j1ref, "1/4 in", 22, y_top + 2.54, mirror=True)
    s.wire(j1["tip"][0], y_top, 46, y_top)
    s.junction(46, y_top)
    s.sym("R", rg1, "1M", 46, y_top + 3.81, lx=-8.2)
    s.gnd(46, y_top + 7.62)
    s.wire(j1["sleeve"][0], y_top + 5.08, 31, y_top + 5.08)
    s.gnd(31, y_top + 5.08)
    # J1 normalling contact returns to ground (grounds empty input)
    s.wire(j1["norm"][0], y_top + 2.54, 38, y_top + 2.54)
    s.wire(38, y_top + 2.54, 38, y_top + 7.62)
    s.gnd(38, y_top + 7.62)

    # Jack 2 (bottom)
    j2 = s.jack_sw(j2ref, "1/4 in", 22, y_bot + 2.54, mirror=True)
    s.wire(j2["tip"][0], y_bot, 46, y_bot)
    s.junction(46, y_bot)
    s.sym("R", rg2, "1M", 46, y_bot + 3.81, lx=-8.2)
    s.gnd(46, y_bot + 7.62)
    s.wire(j2["sleeve"][0], y_bot + 5.08, 31, y_bot + 5.08)
    s.gnd(31, y_bot + 5.08)
    # J2 normalling contact links to J1 tip (parallel feed when J2 empty)
    s.wire(j2["norm"][0], y_bot + 2.54, 54, y_bot + 2.54)
    s.wire(54, y_bot + 2.54, 54, y_top)
    s.junction(54, y_top)

    # Parallel grid strap (pins 2-7 tied on p1 sockets)
    s.wire(46, y_top, grid_x, y_top)
    s.wire(46, y_bot, grid_x, y_bot)
    s.wire(grid_x, y_top, grid_x, y_bot)
    s.junction(grid_x, y_top)
    s.junction(grid_x, y_bot)

    # Triode pair (leaves short wire leads before grid pins for pin/voltage labels)
    va = s.triode(va_ref, "12AY7", plate_x, y_top)
    vb = s.triode(vb_ref, "12AY7", plate_x, y_bot)
    s.wire(grid_x, y_top, va["g"][0], y_top)
    s.wire(grid_x, y_bot, vb["g"][0], y_bot)

    # Paralleled plates — tie OFF the bottle axis so vertical wire misses cathodes
    px = plate_x - 10.0
    s.wire(va["p"][0], va["p"][1], px, va["p"][1])
    s.wire(vb["p"][0], vb["p"][1], px, vb["p"][1])
    s.wire(px, va["p"][1], px, vb["p"][1])
    s.junction(px, va["p"][1])
    s.junction(px, vb["p"][1])
    s.plate_load(rl_ref, "100k", (px, va["p"][1]), "B+3")
    plate_tee = va["p"][1] - 3.48
    return va, vb, (px, plate_tee)


v1a, v1b, p1_tee = draw_ch("J1", "J2", "RG1", "RG2", "V1A", "V1B", "RL1", 40, 62)
v2a, v2b, p2_tee = draw_ch("J3", "J4", "RG3", "RG4", "V2A", "V2B", "RL2", 104, 126)

# All four 12AY7 cathodes share ONE 470 Ω 1 W resistor + 25 µF 25 V bypass
KX = 98
for t in (v1a, v1b, v2a, v2b):
    s.wire(t["k"][0], t["k"][1], t["k"][0], t["k"][1] + 2.54)
    s.wire(t["k"][0], t["k"][1] + 2.54, KX, t["k"][1] + 2.54)
s.wire(KX, v1a["k"][1] + 2.54, KX, 144)
for t in (v1b, v2a, v2b):
    s.junction(KX, t["k"][1] + 2.54)
s.shunt_rc("RK1", "470 1W", "C1", "25u 25V", KX, 144, dx=10.16)

# ============ COUPLERS, WIPER-FED VOLUMES & BLEND TONE CONTROL ============
s.caption("Volume + blend tone control", 122, 22, 1.6)

# Ch 1 coupler (C2) -> VR1 wiper (top/CCW grounded, bottom/CW to mixing line)
TY1 = p1_tee[1]
s.junction(p1_tee[0], TY1)
s.wire(p1_tee[0], TY1, 114, TY1)
cl1, cr1 = s.series_h("C", "C2", ".05u 600V", 122, TY1)
s.wire(114, TY1, cl1, TY1)
s.wire(cr1, TY1, 146.92, TY1)
s.sym("POT", "VR1", "1M vol", 152, TY1, rot=180, lx=2.6, ly=-6.2, label_rot=0)
s.gnd(152, TY1 - 3.81, 90)
MIX_Y = 74.0
s.wire(152, TY1 + 3.81, 152, MIX_Y)

# Ch 2 coupler (C3) -> VR2 wiper (bottom/CCW grounded, top/CW to mixing line)
TY2 = p2_tee[1]
s.junction(p2_tee[0], TY2)
s.wire(p2_tee[0], TY2, 114, TY2)
cl2, cr2 = s.series_h("C", "C3", ".05u 600V", 122, TY2)
s.wire(114, TY2, cl2, TY2)
s.wire(cr2, TY2, 146.92, TY2)
s.sym("POT", "VR2", "1M vol", 152, TY2, rot=180, lx=2.6, ly=-6.2, label_rot=0)
s.gnd(152, TY2 + 3.81)
s.wire(152, TY2 - 3.81, 152, MIX_Y)
s.junction(152, MIX_Y)

# Tone control (VR3): wiper -> MIX_Y; top -> C5 (500p) -> VR1 wiper; bottom -> C6 (.005u) -> GND
T_POT_X = 136
s.junction(136, TY1)
s.wire(T_POT_X, TY1, T_POT_X, 41)
s.sym("C", "C5", "500p", T_POT_X, 44.81, lx=-8.6)
s.wire(T_POT_X, 48.62, T_POT_X, 54.19)
s.sym("POT", "VR3", "1M tone", T_POT_X, 58, rot=0, lx=-14.0, ly=-1.0)
s.wire(T_POT_X, 61.81, T_POT_X, 64.0)
s.sym("C", "C6", ".005u 600V", T_POT_X, 67.81, lx=-13.8)
s.gnd(T_POT_X, 71.62)
# Wiper to mixing bus
s.wire(T_POT_X + 5.08, 58, T_POT_X + 9, 58)
s.wire(T_POT_X + 9, 58, T_POT_X + 9, MIX_Y)
s.junction(T_POT_X + 9, MIX_Y)

# ========= V3 12AX7 DRIVER + SELF-BALANCING PARAPHASE INVERTER =============
s.caption("Driver (V3A) + self-balancing paraphase inverter (V3B)", 172, 22, 1.6)

# V3A driver: pins 1/2/3 on page 1 -> datasheet unit=2
# Leave a clear wire lead before V3A's grid pin
v3a = s.triode("V3A", "12AX7", 190, MIX_Y, unit=2)
s.wire(T_POT_X + 9, MIX_Y, v3a["g"][0], MIX_Y)
s.plate_load("RL3", "100k", v3a["p"], "B+3")
s.wire(v3a["k"][0], v3a["k"][1], v3a["k"][0], v3a["k"][1] + 2.54)
s.shunt_rc("RK2", "1.5k", "C4", "25u 25V", v3a["k"][0], v3a["k"][1] + 2.54, dx=-9.0)

# V3B paraphase inverter: pins 6/7/8 on page 1 -> datasheet unit=1 (unbypassed 1.5k)
v3b = s.triode("V3B", "12AX7", 214, 128, unit=1)
s.plate_load("RL4", "100k", v3b["p"], "B+3")
s.wire(v3b["k"][0], v3b["k"][1], v3b["k"][0], v3b["k"][1] + 2.54)
s.sym("R", "RK3", "1.5k", v3b["k"][0], v3b["k"][1] + 6.35)
s.gnd(v3b["k"][0], v3b["k"][1] + 10.16)

TEE_3A = v3a["p"][1] - 3.48
TEE_3B = v3b["p"][1] - 3.48

# 100 pF (C14) across V3A and V3B plates
s.junction(v3a["p"][0], TEE_3A)
s.wire(v3a["p"][0], TEE_3A, 226, TEE_3A)
s.junction(204, TEE_3A)
s.wire(204, TEE_3A, 204, 80)
s.sym("C", "C14", "100p", 204, 83.81, lx=-9.0)
s.wire(204, 87.62, 204, TEE_3B)
s.wire(204, TEE_3B, 226, TEE_3B)
s.junction(v3b["p"][0], TEE_3B)

# Output couplers C7 / C8 (.05u 600V)
l7, r7 = s.series_h("C", "C7", ".05u 600V", 236, TEE_3A)
s.wire(226, TEE_3A, l7, TEE_3A)
s.wire(r7, TEE_3A, 254, TEE_3A)

l8, r8 = s.series_h("C", "C8", ".05u 600V", 236, TEE_3B)
s.wire(226, TEE_3B, l8, TEE_3B)
s.wire(r8, TEE_3B, 254, TEE_3B)

# Paraphase junction: RPA (220k) / RPB (270k) meeting RPT (50k -> GND) + V3B grid
PAR_Y = (TEE_3A + TEE_3B) / 2
s.junction(254, TEE_3A)
s.wire(254, TEE_3A, 254, 72)
s.sym("R", "RPA", "220k", 254, 75.81, lx=-9.8)
s.wire(254, 79.62, 254, PAR_Y)

s.junction(254, TEE_3B)
s.wire(254, TEE_3B, 254, 108)
s.sym("R", "RPB", "270k", 254, 104.19, lx=-9.8)
s.wire(254, 100.38, 254, PAR_Y)

s.junction(254, PAR_Y)
s.wire(254, PAR_Y, 266, PAR_Y)
s.sym("R", "RPT", "50k", 266, PAR_Y + 3.81, lx=2.6)
s.gnd(266, PAR_Y + 7.62)

# Feedback wire from paraphase junction back to V3B grid (leaves lead before pin)
s.wire(254, PAR_Y, 198, PAR_Y)
s.wire(198, PAR_Y, 198, 128)
s.wire(198, 128, v3b["g"][0], 128)

# ============ OUTPUT STAGE — 6L6G PAIR, CATHODE BIAS, 1 MΩ NFB =============
s.caption("Output — 6L6G pair, cathode bias, 1 MΩ global NFB", 282, 22, 1.6)

v4 = s.pentode("V4", "6L6G", 294, TEE_3A)
v5 = s.pentode("V5", "6L6G", 294, TEE_3B)
# Short wire leads from couplers to grid pins (clean room for pin/voltage labels)
s.wire(254, TEE_3A, v4["g1"][0], TEE_3A)
s.wire(254, TEE_3B, v5["g1"][0], TEE_3B)

# Screens directly to B+2 (no screen resistors on I-ED)
for p in (v4, v5):
    s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 6, p["g2"][1])
    s.glabel("B+2", p["g2"][0] + 6, p["g2"][1], 0)

# Shared cathode: 250 Ω 10 W bypassed by 25 µF 25 V
s.wire(v4["k"][0], v4["k"][1], v4["k"][0], v4["k"][1] + 5.0)
s.wire(v4["k"][0], v4["k"][1] + 5.0, 314, v4["k"][1] + 5.0)
s.wire(v5["k"][0], v5["k"][1], v5["k"][0], v5["k"][1] + 5.0)
s.wire(v5["k"][0], v5["k"][1] + 5.0, 314, v5["k"][1] + 5.0)
s.wire(314, v4["k"][1] + 5.0, 314, 144)
s.junction(314, v5["k"][1] + 5.0)
s.shunt_rc("RK66", "250 10W", "C9", "25u 25V", 314, 144, dx=10.16)

# Global NFB: 1 MΩ from OT secondary hot lead / speaker jacks to V4 grid (after C7)
s.junction(274, TEE_3A)
s.wire(274, TEE_3A, 274, 34)
s.wire(274, 34, 314, 34)
nl, nr = s.series_h("R", "RNFB", "1M NFB", 324, 34)
s.wire(314, 34, nl, 34)
s.wire(nr, 34, 356, 34)
s.wire(356, 34, 356, 86.46)

# Output transformer (push-pull; no impedance printed on I-ED)
ot = s.ot_pp("T2", "OT", 344, 89)
s.wire(v4["p"][0], v4["p"][1], v4["p"][0], 46)
s.wire(v4["p"][0], 46, 330, 46)
s.wire(330, 46, 330, ot["pri_a"][1])
s.wire(330, ot["pri_a"][1], ot["pri_a"][0], ot["pri_a"][1])

s.wire(v5["p"][0], v5["p"][1], v5["p"][0], 104)
s.wire(v5["p"][0], 104, 330, 104)
s.wire(330, 104, 330, ot["pri_b"][1])
s.wire(330, ot["pri_b"][1], ot["pri_b"][0], ot["pri_b"][1])

s.wire(ot["ct"][0], ot["ct"][1], 325, ot["ct"][1])
s.glabel("B+1", 325, ot["ct"][1], 180)

# Secondary -> JS1 (main speaker, switching to ground) + JS2 (ext speaker) + NFB
s.wire(ot["sec_h"][0], ot["sec_h"][1], 374, ot["sec_h"][1])
s.junction(356, ot["sec_h"][1])
s.wire(ot["sec_c"][0], ot["sec_c"][1], 362, ot["sec_c"][1])
s.gnd(362, ot["sec_c"][1])

js1 = s.jack_sw("JS1", "SPKR", 380, ot["sec_h"][1] + 2.54)
s.wire(374, ot["sec_h"][1], js1["tip"][0], js1["tip"][1])
s.wire(js1["norm"][0], js1["norm"][1], 368, js1["norm"][1])
s.wire(368, js1["norm"][1], 368, js1["norm"][1] + 6)
s.gnd(368, js1["norm"][1] + 6)
s.wire(js1["sleeve"][0], js1["sleeve"][1], 374, js1["sleeve"][1])
s.gnd(374, js1["sleeve"][1])

# Extension speaker jack in parallel
s.junction(356, ot["sec_h"][1])
s.wire(356, 70, 374, 70)
js2 = s.jack("JS2", "EXT SPKR", 380, 72.54)
s.wire(374, 70, js2["tip"][0], js2["tip"][1])
s.wire(js2["sleeve"][0], js2["sleeve"][1], 374, js2["sleeve"][1])
s.gnd(374, js2["sleeve"][1])

# ================= POWER SUPPLY — 5U4G, 4×16 µF, 2×10 kΩ ===================
s.caption("Power — 5U4G rectifier, standby on HT CT, 10 kΩ droppers", 16, 168, 1.6)

# Mains: AC switch (SW1), 2 A fuse (F1), 0.05 µF 600 V line cap (CM1)
s.glabel("MAINS A", 16, 188.92, 180)
s.wire(16, 188.92, 22, 188.92)
sw1l, sw1r = s.switch("SW1", "SPST", 40, 188.92)
s.wire(22, 188.92, sw1l, 188.92)

s.glabel("MAINS B", 16, 199.08, 180)
s.wire(16, 199.08, 22, 199.08)
fl, fr = s.fuse("F1", "2A", 40, 199.08)
s.wire(22, 199.08, fl, 199.08)

t1 = s.pt("T1", "PT", 84, 194)
s.wire(sw1r, 188.92, t1["pri1"][0], t1["pri1"][1])
s.wire(fr, 199.08, t1["pri2"][0], t1["pri2"][1])

# Line cap CM1 from fused side of mains to ground
s.junction(60, 199.08)
s.wire(60, 199.08, 60, 203.0)
s.sym("C", "CM1", ".05u 600V", 60, 206.81, lx=-13.8)
s.gnd(60, 210.62)

# Standby switch SW2 on HT centre tap to ground (both I-ED pages)
s.wire(t1["ht_ct"][0], t1["ht_ct"][1], 106, t1["ht_ct"][1])
sw2l, sw2r = s.switch("SW2", "STDBY", 111.08, t1["ht_ct"][1], lx=-3.4, ly=-6.0)
s.wire(sw2r, t1["ht_ct"][1], 122, t1["ht_ct"][1])
s.gnd(122, t1["ht_ct"][1])

# HT ends to 5U4G plates
s.wire(t1["ht_a"][0], t1["ht_a"][1], 104, t1["ht_a"][1])
s.glabel("HT_A", 104, t1["ht_a"][1], 0)
s.wire(t1["ht_b"][0], t1["ht_b"][1], 104, t1["ht_b"][1])
s.glabel("HT_B", 104, t1["ht_b"][1], 0)

# Pilot lamp (shown on page 1 layout only, across 6.3 V heater bus)
lp = s.lamp("PL1", "6.3V", 36, 222, lx=4.4, ly=-1.0)
s.glabel("6.3V", lp["hi"][0] - 4, lp["hi"][1], 180)
s.wire(lp["hi"][0] - 4, lp["hi"][1], lp["hi"][0], lp["hi"][1])
s.gnd(lp["lo"][0], lp["lo"][1] + 2.54)
s.wire(lp["lo"][0], lp["lo"][1], lp["lo"][0], lp["lo"][1] + 2.54)

# 5U4G full-wave rectifier
for x, ref, ht in [(142, "V6A", "HT_A"), (158, "V6B", "HT_B")]:
    s.glabel(ht, x, 174, 90)
    s.wire(x, 174, x, 178.38)
    s.diode_tube(ref, "5U4G", x, 186, lx=(-11.6 if ref == "V6A" else 6.0))
    s.wire(x, 193.62, x, 200)
s.wire(142, 200, 186, 200)
s.junction(158, 200)

# B+1 reservoir (+370 V): C10
s.junction(174, 200)
s.sym("C", "C10", "16u 450V", 174, 203.81, lx=2.6)
s.gnd(174, 207.62)
s.wire(186, 200, 186, 188)
s.glabel("B+1", 186, 188, 90)
s.junction(186, 200)

# RD1 (10k 1W) -> B+2 screens (+280 V): C12
r1l, r1r = s.series_h("R", "RD1", "10k 1W", 204, 200)
s.wire(186, 200, r1l, 200)
s.wire(r1r, 200, 236, 200)
s.junction(220, 200)
s.sym("C", "C12", "16u 450V", 220, 203.81, lx=2.6)
s.gnd(220, 207.62)
s.wire(236, 200, 236, 188)
s.glabel("B+2", 236, 188, 90)
s.junction(236, 200)

# RD2 (10k 1W) -> B+3 preamp (+235 V): C13 + C11 (parallel per page 2)
r2l, r2r = s.series_h("R", "RD2", "10k 1W", 254, 200)
s.wire(236, 200, r2l, 200)
s.wire(r2r, 200, 304, 200)
s.junction(272, 200)
s.sym("C", "C13", "16u 450V", 272, 203.81, lx=2.6)
s.gnd(272, 207.62)
s.junction(292, 200)
s.sym("C", "C11", "16u 450V", 292, 203.81, lx=2.6)
s.gnd(292, 207.62)
s.wire(304, 200, 304, 188)
s.glabel("B+3", 304, 188, 90)

s.write(OUT)
print(f"wrote {OUT}")
