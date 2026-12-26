#!/usr/bin/env python3
"""Generate amps/m1974/schematic.kicad_sch from the stage-template library.

Values per the archived sheet (attributed to Marshall) titled "18 WATT AMPLIFIER" and lettered
"1958, 1973, 1974" — see amps/m1974/meta.yaml. Redrawn from circuit facts;
never a trace of a factory drawing.

The sheet reads left to right. The Normal channel runs along the top: two
input jacks into a paralleled ECC83 (V1), out through its tone and volume
network to the phase inverter. The Tremolo channel (V2: V2B the input gain
stage, V2A the phase-shift oscillator, as the archived sheet letters them)
runs below it as named interfaces — the archived sheet draws that network in
full, and its values are inventoried in the parts list, but the bottle is
excluded from the DC netlist (a running oscillator has no static operating
point), so this sheet does not assert the ladder. Both channels arrive at the
ECC83 long-tailed pair (V3) in the centre: the Tremolo volume on V3A, the
Normal volume on V3B. The cathode-biased EL84 pair and the output transformer
sit on the right; the EZ81 supply runs along the bottom.

There is no shared FMV tone stack, no bias supply and no negative-feedback
loop: all three absences are visible on the sheet.

Rails: B+1 = +300 V (OT centre tap and the shared EL84 screen resistor), B+N =
+280 V preamp rail behind the 8.2 kOhm dropper. Valve designators are the
archived sheet's own lettering; resistor and capacitor designators are this
archive's own (functional), since the sheet letters none. Schematic lettering
follows the amp's declared UK idiom (RKM / nanofarad).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "m1974" / "schematic.kicad_sch"
s = Sch()

# ============================== TITLE ======================================
s.note(
    "No shared FMV tone stack · no bias supply · no negative feedback. "
    "Each channel has its own Tone + Volume. Rails: B+1 +300 V · B+N preamp "
    "(+280 V)."
)
s.note(
    "Heaters and the 6.3 V winding are not drawn. The archived sheet draws no "
    "pilot lamp, no footswitch, no speaker jack and no ground on the output "
    "secondary: its two leads are left bare here as there. No factory "
    "board-layout drawing was located for this amplifier."
)
s.note(
    "The Tremolo channel's phase-shift ladder, cathode network and tone/volume "
    "network are listed in the parts list. A running oscillator has no static "
    "operating point, so that bottle is excluded from the DC netlist and this "
    "sheet names its interfaces rather than asserting the ladder. The archived "
    "sheet letters no control, channel or jack names; the names here are "
    "functional."
)
s.note(
    "The archived sheet draws NO coupling capacitor between the Tremolo volume "
    "and V3A's grid, and it is drawn so here. Taken literally that pot would "
    "return V3A's grid to chassis and cut V3A off; the DC model assumes a "
    "blocking capacitor the sheet omits — a declared inference (the later "
    "redraw letters .01 µF, corroboration only). CIN1 is drawn with no value "
    "lettered, so none is given."
)
s.note(
    "Valve designators are the archived sheet's own; resistor and capacitor "
    "designators are this archive's (RL plate load, RK cathode resistor, RD "
    "rail dropper, CF filter can). The shared EL84 cathode resistor is "
    "lettered 1?0 Ω, middle digit illegible: 130 Ω is a modelling value, not a "
    "reading (bracket in notes). CKO and CR2 values are illegible. The sheet "
    "prints no OT impedance."
)
s.note(
    "As drawn, the 1.5 kΩ dropper feeds the OT centre tap as well as the screen "
    "resistor, which cannot give the circled 325 → 300 V at the amp's current; "
    "the DC model drives the 300 V node, honouring the circle (see notes)."
)

# ====================== NORMAL CHANNEL — paralleled ECC83 ==================
s.caption("Normal channel — both halves of V1 paralleled", 16, 27.5, 1.6)

# Two input jacks, each into its own grid, with its own 1M leak. Plates and
# cathodes are paralleled below; the grids are NOT tied together.
for jref, y, leak, pref in [
    ("JN1", 40, "RG1A", "V1A"),
    ("JN2", 64, "RG1B", "V1B"),
]:
    j = s.jack(jref, "1/4 in", 20, y + 2.54, mirror=True)
    s.wire(j["tip"][0], y, 48, y)
    s.wire(j["sleeve"][0], y + 5.08, 30, y + 5.08)
    s.wire(30, y + 5.08, 30, y + 8.08)
    s.gnd(30, y + 8.08)
    s.junction(48, y)
    s.sym("R", leak, "1M", 48, y + 3.81, lx=-9.4)
    s.gnd(48, y + 7.62)
    t = s.triode(pref, "ECC83", 76, y)
    s.wire(48, y, t["g"][0], y)
    if jref == "JN1":
        v1a = t
    else:
        v1b = t

# paralleled plates → one 100k load. Join OFF the bottle axis so a vertical
# plate wire cannot pass through a cathode pin (x=76 is plate AND cathode).
s.wire(76, v1a["p"][1], 68, v1a["p"][1])
s.wire(76, v1b["p"][1], 68, v1b["p"][1])
s.wire(68, v1a["p"][1], 68, v1b["p"][1])
s.junction(68, v1a["p"][1])
s.junction(68, v1b["p"][1])
s.plate_load("RL1", "100k", (68, v1a["p"][1]), "B+N")
TEE_N = v1a["p"][1] - 3.48  # top of the plate stub, where couplers tee off

# paralleled cathodes → 820 / 25u (join to the right of the bottles)
s.wire(76, v1a["k"][1], 76, v1a["k"][1] + 2)
s.wire(76, v1a["k"][1] + 2, 90, v1a["k"][1] + 2)
s.wire(76, v1b["k"][1], 90, v1b["k"][1])
s.wire(90, v1a["k"][1] + 2, 90, v1b["k"][1])
s.junction(90, v1b["k"][1])
s.wire(90, v1b["k"][1], 90, 80)
s.shunt_rc("RK1", "820", "CK1", "25u", 90, 80, dx=10.16)

# Tone and volume, as the archived sheet wires them: 5n0 from the anode
# straight to the volume pot's top; 100n from the anode into one end of the
# tone pot, whose other end returns to the volume top through 100k and whose
# wiper goes to chassis. The volume wiper leaves for V3B through CIN1.
s.wire(68, TEE_N, 104, TEE_N)
s.junction(68, TEE_N)
cl, cr = s.series_h("C", "CT1", "5n0", 110, TEE_N)
s.wire(104, TEE_N, cl, TEE_N)
s.wire(cr, TEE_N, 150, TEE_N)
s.sym("POT", "VR2", "500k vol", 150, TEE_N + 3.81, lx=4.4, ly=-6.8)
s.wire(150, TEE_N + 7.62, 150, TEE_N + 12)
s.gnd(150, TEE_N + 12)
s.wire(155.08, TEE_N + 3.81, 168, TEE_N + 3.81)
s.glabel("NORM VOL", 168, TEE_N + 3.81, 0)
# 100n branch → tone pot → 100k → volume top
TY = TEE_N + 16
s.junction(104, TEE_N)
s.wire(104, TEE_N, 104, TY)
cl2, cr2 = s.series_h("C", "CO1", "100n", 110, TY)
s.wire(104, TY, cl2, TY)
s.wire(cr2, TY, 122, TY)
s.sym("POT", "VR1", "500k tone", 122, TY + 3.81, lx=-14.0, ly=4.6)
s.wire(127.08, TY + 3.81, 132, TY + 3.81)   # tone wiper → chassis
s.gnd(132, TY + 3.81)
s.wire(122, TY + 7.62, 122, TY + 14)
s.wire(122, TY + 14, 142, TY + 14)
s.wire(142, TY + 14, 142, TEE_N + 7.62)
s.sym("R", "RT1", "100k", 142, TEE_N + 3.81, lx=-8.6, ly=-1.2)
s.junction(142, TEE_N)

# ================== TREMOLO CHANNEL (not asserted) =========================
s.caption("Tremolo channel — V2B gain + V2A phase-shift oscillator", 16, 104, 1.6)
# Each jack tip reaches V2B's grid through its own 68k (parts list); the sheet
# does not tie the tips together, so neither does this one.
j = s.jack("JT1", "1/4 in", 20, 118 + 2.54, mirror=True)
s.wire(j["tip"][0], 118, 40, 118)
s.glabel("TREM IN 1", 40, 118, 0)
s.wire(j["sleeve"][0], 118 + 5.08, 30, 118 + 5.08)
s.wire(30, 118 + 5.08, 30, 118 + 8.08)
s.gnd(30, 118 + 8.08)
j2 = s.jack("JT2", "1/4 in", 20, 132 + 2.54, mirror=True)
s.wire(j2["tip"][0], 132, 40, 132)
s.glabel("TREM IN 2", 40, 132, 0)
s.wire(j2["sleeve"][0], 132 + 5.08, 30, 132 + 5.08)
s.wire(30, 132 + 5.08, 30, 132 + 8.08)
s.gnd(30, 132 + 8.08)

v2b = s.triode("V2B", "ECC83 gain", 76, 124)
s.wire(60, 124, v2b["g"][0], 124)
s.glabel("TREM GRID", 60, 124, 180)
s.wire(76, 116.38, 76, 112)
s.glabel("TREM-NET pB", 76, 112, 90)
s.wire(76, 131.62, 76, 138)
s.glabel("TREM-NET k", 76, 138, 270)

v2a = s.triode("V2A", "ECC83 osc", 132, 124)
s.wire(132, 116.38, 132, 108)
s.glabel("TREM-NET pA", 132, 108, 90)
s.wire(124.38, 124, 116, 124)
s.glabel("TREM-NET gA", 116, 124, 180)
s.wire(132, 131.62, 132, 138)
s.glabel("TREM-NET k", 132, 138, 270)

s.wire(156, 124, 164, 124)
s.glabel("TREM VOL", 164, 124, 0)
s.text(
    "68k ×2 from the jacks · ladder 3 × 10n · rate 2M · depth 1k · tone/volume "
    "500k — parts list; not asserted",
    148, 148, 1.1,
)

# ================= PHASE INVERTER — ECC83 long-tailed pair =================
s.caption(
    "Phase inverter — long-tailed pair",
    188, 18, 1.6,
)
s.glabel("TREM VOL", 188, 48, 180)
s.wire(188, 48, 224, 48)
s.text("(no coupler drawn — see notes)", 190, 42, 1.0)

s.glabel("NORM VOL", 188, 96, 180)
s.wire(188, 96, 194, 96)
cl, cr = s.series_h("C", "CIN1", "C", 202, 96)
s.wire(194, 96, cl, 96)
s.wire(cr, 96, 224, 96)

v3a = s.triode("V3A", "ECC83", 240, 48)
v3b = s.triode("V3B", "ECC83", 240, 96)
s.junction(224, 48)
s.wire(224, 48, v3a["g"][0], 48)
s.junction(224, 96)
s.wire(224, 96, v3b["g"][0], 96)
s.plate_load("RLA", "100k", v3a["p"], "B+N")
s.plate_load("RLB", "100k", v3b["p"], "B+N")
TEE_A, TEE_B = v3a["p"][1] - 3.48, v3b["p"][1] - 3.48

# both 470k grid leaks return to the tail junction
s.wire(224, 48, 224, 56)
s.sym("R", "RGA", "470k", 224, 59.81, lx=-10.2)
s.wire(224, 63.62, 224, 76.62)
s.sym("R", "RGB", "470k", 224, 80.43, lx=-10.2)
s.wire(224, 84.24, 224, 96)
s.junction(224, 68)
s.wire(224, 68, 256, 68)
# shared 820 over a 56k tail — cathodes join above RTAIL
s.wire(240, 55.62, 240, 60)
s.wire(240, 60, 256, 60)
s.wire(240, 103.62, 240, 108)
s.wire(240, 108, 248, 108)
s.wire(248, 60, 248, 108)
s.junction(248, 60)
s.wire(248, 60, 256, 60)
s.junction(256, 60)
s.sym("R", "RTAIL", "820", 256, 63.81)
s.junction(256, 68)
s.wire(256, 67.62, 256, 68)  # close the 0.38 mm gap at the RTAIL/junction node
s.sym("R", "RT2", "56k", 256, 71.81)
s.gnd(256, 75.62)

# ==================== OUTPUT — EL84 pair, cathode bias =====================
s.caption(
    "Output — EL84 pair, shared cathode, no NFB",
    292, 18, 1.6,
)
for tee, cref, vref, glref, stref, g1y in [
    (TEE_A, "CC1", "V4", "RGL1", "RST1", 42),
    (TEE_B, "CC2", "V5", "RGL2", "RST2", 98),
]:
    s.wire(240, tee, 268, tee)
    s.junction(240, tee)
    cl, cr = s.series_h("C", cref, "10n", 274, tee)
    s.wire(268, tee, cl, tee)
    s.wire(cr, tee, 294, tee)
    s.wire(294, tee, 294, g1y)
    s.junction(294, g1y)
    s.sym("R", glref, "470k", 294, g1y + 3.81, lx=-10.2)
    s.gnd(294, g1y + 7.62)
    l, r = s.series_h("R", stref, "8k2", 302, g1y)
    s.wire(294, g1y, l, g1y)
    p = s.pentode(vref, "EL84", 320, g1y, lx=-15.4, ly=-12.4)
    s.wire(r, g1y, p["g1"][0], g1y)
    s.wire(p["g2"][0], p["g2"][1], 338, p["g2"][1])
    if vref == "V4":
        p4 = p
    else:
        p5 = p

# ONE screen resistor for both screens (lettered "10…", tail overdrawn — 100
# is the reading, soft). The two screens are joined by the SCREENS label.
g2y4, g2y5 = p4["g2"][1], p5["g2"][1]
s.junction(338, g2y4)
l, r = s.series_h("R", "RSC", "100", 344, g2y4)
s.wire(338, g2y4, l, g2y4)
s.wire(r, g2y4, 358, g2y4)
s.glabel("B+1", 358, g2y4, 0)
s.wire(338, g2y4, 338, g2y4 + 6)
s.glabel("SCREENS", 338, g2y4 + 6, 270)
s.wire(338, g2y5, 343, g2y5)
s.glabel("SCREENS", 343, g2y5, 0)

# shared cathode: 1?0 Ohm lettered (middle digit illegible); 130 = modelling value; see notes
s.wire(p4["k"][0], p4["k"][1], p4["k"][0], 56)
s.wire(p4["k"][0], 56, 336, 56)
s.wire(p5["k"][0], p5["k"][1], p5["k"][0], 112)
s.wire(p5["k"][0], 112, 336, 112)
s.wire(336, 56, 336, 118)
s.junction(336, 112)
s.sym("R", "RKOUT", "130", 336, 121.81, lx=-14.2, ly=-0.4)
s.sym("C", "CKO", "C", 344.62, 121.81, lx=2.6, ly=-0.4)
s.wire(336, 118, 344.62, 118)
s.wire(336, 125.62, 344.62, 125.62)
s.gnd(336, 125.62)

# output transformer — secondary drawn as two bare leads, as on the sheet
s.sym("OT_PP", "T2", "OT", 386, 64)
s.wire(p4["p"][0], p4["p"][1], p4["p"][0], 30)
s.wire(p4["p"][0], 30, 368, 30)
s.wire(368, 30, 368, 58.92)
s.wire(368, 58.92, 377.11, 58.92)
s.wire(p5["p"][0], p5["p"][1], p5["p"][0], 86)
s.wire(p5["p"][0], 86, 364, 86)
s.wire(364, 86, 364, 69.08)
s.wire(364, 69.08, 377.11, 69.08)
s.wire(377.11, 64, 360, 64)
s.wire(360, 64, 360, 50)
s.glabel("B+1", 360, 50, 90)
s.wire(394.89, 61.46, 402, 61.46)
s.glabel("OT SEC A", 402, 61.46, 0)
s.wire(394.89, 66.54, 402, 66.54)
s.glabel("OT SEC B", 402, 66.54, 0)

# ======================= POWER SUPPLY — EZ81 rectifier =====================
s.caption(
    "Power — HT lettered 300 A.C., EZ81 rectifier; preamp rail after 8k2",
    16, 164, 1.6,
)
# The sheet's three mains conductors: one through the switch to the primary's
# top end, one through the slow-blow fuse to the tap selector, and the earth
# conductor (earth symbol), which takes the 0.05 µF from the switched side.
# It letters no live or neutral, so neither does this sheet.
s.glabel("MAINS A", 16, 182.92, 180)
s.wire(16, 182.92, 20, 182.92)
l2, r2 = s.switch("SW1", "SPST", 40, 182.92)
s.wire(20, 182.92, l2, 182.92)
t1 = s.pt("T1", "18W PT", 88, 188)
s.wire(r2, 182.92, t1["pri1"][0], 182.92)
s.glabel("MAINS B", 16, 193.08, 180)
s.wire(16, 193.08, 20, 193.08)
l, r = s.fuse("F1", "slow-blow", 40, 193.08)
s.wire(20, 193.08, l, 193.08)
s.wire(r, 193.08, t1["pri2"][0], 193.08)
s.text(
    "Mains 200-245 V 50/60 Hz; primary taps 200 / 220 / 240 V by selector; "
    "T1 also carries the 6.3 V heater winding (heaters not drawn)",
    16, 202, 1.15,
)
s.junction(56, 182.92)
s.wire(56, 182.92, 56, 173)
clm, crm = s.series_h("C", "CM1", "50n 600V", 62, 173)
s.wire(56, 173, clm, 173)
s.wire(crm, 173, 68, 173)
s.wire(68, 173, 68, 175.5)
s.gnd(68, 175.5)   # the sheet's earth conductor (earth symbol), line to earth

for pin, label in [("ht_a", "HT_A"), ("ht_ct", "GND"), ("ht_b", "HT_B")]:
    x, y = t1[pin]
    s.wire(x, y, x + 6, y)
    s.glabel(label, x + 6, y, 0)

for x, ref, ht in [(128, "V6A", "HT_A"), (146, "V6B", "HT_B")]:
    s.glabel(ht, x, 162, 90)
    s.wire(x, 162, x, 167.38)
    s.diode_tube(ref, "EZ81", x, 175, lx=(-11.8 if ref == "V6A" else 6.0))
    s.wire(x, 182.62, x, 188)
s.wire(128, 188, 172.38, 188)
s.junction(146, 188)
s.junction(160, 188)
s.sym("C", "CR1", "32u", 160, 191.81)
s.gnd(160, 195.62)
s.text("+325 V", 152, 182, 1.15)

# 1.5k to B+1 (as drawn it feeds the OT centre tap too — see notes), then 8k2
# to B+N
s.wire(172.38, 188, 186, 188)
l, r = s.series_h("R", "RD0", "1k5", 196, 188)
s.wire(186, 188, l, 188)
s.wire(r, 188, 230, 188)
s.junction(214, 188)
s.sym("C", "CR2", "C", 214, 191.81)
s.gnd(214, 195.62)
s.text("+300 V (circle soft)", 220, 182, 1.15)
s.wire(230, 188, 230, 176)
s.glabel("B+1", 230, 176, 90)

s.junction(230, 188)
s.wire(230, 188, 250, 188)
l, r = s.series_h("R", "RD1", "8k2", 260, 188)
s.wire(250, 188, l, 188)
s.wire(r, 188, 300, 188)
s.junction(284, 188)
s.sym("C", "CF1", "16u", 284, 191.81)
s.gnd(284, 195.62)
s.text("+280 V", 290, 182, 1.15)
s.glabel("B+N", 300, 188, 0)


s.write(OUT)
print(f"wrote {OUT}")
