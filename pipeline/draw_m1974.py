#!/usr/bin/env python3
"""Generate amps/m1974/schematic.kicad_sch from the stage-template library.

Values per the archived sheet (attributed to Marshall) titled "18 WATT AMPLIFIER" and lettered
"1958, 1973, 1974" — see amps/m1974/meta.yaml. Redrawn from circuit facts;
never a trace of a factory drawing.

The sheet reads left to right. The Normal channel runs along the top: two
input jacks into a paralleled ECC83 (V1), out through its tone and volume
network to the phase inverter. The Tremolo channel (V2: V2B the input gain
stage, V2A the phase-shift oscillator, as the archived sheet letters them)
runs below it, input stage on the left and oscillator on the right, joined by
the two nodes the halves share: V2A's anode and the common cathode. The bottle
is drawn in full but stays out of the DC netlist (a running oscillator has no
static operating point, and the sheet gives its cathode resistor no value).
Both channels arrive at the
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
    "The 6.3 V heater winding is not drawn; on the archived sheet its centre tap "
    "goes to chassis. That sheet draws no pilot lamp, no footswitch, no speaker "
    "jack and no ground on the output secondary: its two leads are left bare "
    "here as there. No factory board-layout drawing was located for this "
    "amplifier."
)
s.note(
    "The Tremolo channel is not simulated: a running oscillator has no static "
    "operating point. RK2 and CA2 are drawn on the archived sheet with no value "
    "lettered, so none is given. That sheet letters no control, channel, switch "
    "or jack names; the names here are functional."
)
s.note(
    "The archived sheet draws the foot of the Speed control, the Tremolo jacks' "
    "frames and the foot of RG2 on one line, and does not join that line to the "
    "chassis line. It is drawn here as chassis, because the jacks mount there. "
    "That is this site's reading."
)
s.note(
    "The archived sheet marks no direction of turn. Each control here has its "
    "clockwise end at pin 1 of the symbol: louder, brighter, faster. For Depth "
    "the direction is not settled. Speed and Depth are drawn there as two-lead "
    "variable resistors."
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
    j = s.jack_sw(jref, "1/4 in", 20, y + 2.54, mirror=True)
    s.wire(j["tip"][0], y, 48, y)
    s.wire(j["sleeve"][0], y + 5.08, 30, y + 5.08)
    s.wire(30, y + 5.08, 30, y + 8.08)
    s.gnd(30, y + 8.08)
    # the contact rests on the tip and grounds it when nothing is plugged in
    s.wire(j["norm"][0], y + 2.54, 30, y + 2.54)
    s.wire(30, y + 2.54, 30, y + 5.08)
    s.junction(30, y + 5.08)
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
# Pin 1 (clockwise) is the RT1 end: there the wiper cuts bass at the volume
# pot. At the CO1 end 0.1 uF shunts the anode to chassis and the sound is dull.
s.sym("POT", "VR1", "500k tone", 122, TY + 3.81, lx=-14.0, ly=4.6, mirror="x")
s.wire(127.08, TY + 3.81, 132, TY + 3.81)   # tone wiper → chassis
s.gnd(132, TY + 3.81)
s.wire(122, TY + 7.62, 122, TY + 14)
s.wire(122, TY + 14, 142, TY + 14)
s.wire(142, TY + 14, 142, TEE_N + 7.62)
s.sym("R", "RT1", "100k", 142, TEE_N + 3.81, lx=-8.6, ly=-1.2)
s.junction(142, TEE_N)

# ================== TREMOLO CHANNEL (drawn, not simulated) =================
s.caption("Tremolo channel — V2B, the input gain stage", 16, 104, 1.6)
TG = 134
jt1 = s.jack_sw("JT1", "1/4 in", 20, TG - 5.46, mirror=True)
jt2 = s.jack_sw("JT2", "1/4 in", 20, TG + 10.54, mirror=True)
ya, yb = jt1["tip"][1], jt2["tip"][1]
for j in (jt1, jt2):
    sx, sy = j["sleeve"]
    s.wire(sx, sy, 30, sy)
    s.wire(30, sy, 30, sy + 3)
    s.gnd(30, sy + 3)
# JT1's contact rests on JT2's tip, JT2's own contact on the jack frames. With
# one plug in JT1 the lower 68k is grounded; with nothing in, both tips are.
nx, ny = jt1["norm"]
s.wire(nx, ny, 34, ny)
s.wire(34, ny, 34, yb)
s.junction(34, yb)
nx, ny = jt2["norm"]
s.wire(nx, ny, 30, ny)
s.wire(30, ny, 30, jt2["sleeve"][1])
s.junction(30, jt2["sleeve"][1])
l, r = s.series_h("R", "RIN1", "68k", 52, ya)
s.wire(jt1["tip"][0], ya, l, ya)
s.wire(r, ya, 62, ya)
l, r = s.series_h("R", "RIN2", "68k", 52, yb)
s.wire(jt2["tip"][0], yb, l, yb)
s.wire(r, yb, 62, yb)
s.junction(41, yb)
s.sym("R", "RG2", "1M", 41, yb + 3.81)
s.gnd(41, yb + 7.62)
s.wire(62, ya, 62, yb)
s.junction(62, TG)
v2b = s.triode("V2B", "ECC83", 84, TG)
s.wire(62, TG, v2b["g"][0], TG)
TEE_T = 120
s.wire(84, v2b["p"][1], 84, TEE_T)
s.junction(84, TEE_T)
s.sym("R", "RL2B", "220k", 84, TEE_T - 3.81)
s.wire(84, TEE_T - 7.62, 84, 110)
s.glabel("V2A ANODE", 84, 110, 90)
s.wire(84, v2b["k"][1], 84, TG + 11)
s.glabel("V2 CATHODE", 84, TG + 11, 270)

# Tone and volume: 5n0 from the anode to a node that feeds the tone pot's top
# through 470p and both wipers through a second 5n0; a third 5n0 is the tone
# pot's foot. The volume pot runs backwards: signal in on its wiper, out at
# the top of the track, straight onto V3A's grid.
l, r = s.series_h("C", "CT2", "5n0", 99, TEE_T)
s.wire(84, TEE_T, l, TEE_T)
s.wire(r, TEE_T, 109, TEE_T)
s.junction(109, TEE_T)
l, r = s.series_h("C", "CT4", "470p", 119, TEE_T)
s.wire(109, TEE_T, l, TEE_T)
s.wire(r, TEE_T, 130, TEE_T)
s.wire(130, TEE_T, 130, 126)
s.sym("POT", "VR3", "500k tone", 130, 129.81, lx=-14.6, ly=-1.6)
s.sym("C", "CT5", "5n0", 130, 137.43)
s.gnd(130, 141.24)
s.wire(109, TEE_T, 109, 151)
l, r = s.series_h("C", "CT3", "5n0", 119, 151)
s.wire(109, 151, l, 151)
s.wire(r, 151, 142, 151)
s.wire(142, 151, 142, 129.81)
s.wire(135.08, 129.81, 142, 129.81)
s.junction(142, 129.81)
s.sym("POT", "VR4", "500k vol", 156, 129.81, mirror="y", lx=4.4, ly=-0.4)
s.wire(142, 129.81, 150.92, 129.81)
s.gnd(156, 133.62)
s.wire(156, 126, 156, TEE_T)
s.wire(156, TEE_T, 162, TEE_T)
s.glabel("TREM VOL", 162, TEE_T, 0)

s.caption("Tremolo oscillator — V2A, three-section phase shift", 188, 124, 1.6)
OY, PY = 158, 146
v2a = s.triode("V2A", "ECC83", 266, OY)
s.wire(266, v2a["p"][1], 266, PY)
s.junction(266, PY)
s.sym("R", "RL2", "100k", 266, PY - 3.81)
s.wire(266, PY - 7.62, 266, PY - 10)
s.glabel("B+N", 266, PY - 10, 90)
s.wire(266, PY, 274, PY)
s.glabel("V2A ANODE", 274, PY, 0)
s.wire(196, PY, 266, PY)
s.wire(196, PY, 196, OY)
s.junction(196, OY)
s.sym("C", "CA2", "C", 196, OY + 3.81, lx=-8.4)
s.gnd(196, OY + 7.62)
prev = 196
for i, cx in enumerate((206, 222, 238), start=1):
    l, r = s.series_h("C", f"CP{i}", "10n", cx, OY)
    s.wire(prev, OY, l, OY)
    prev = cx + 8
    s.wire(r, OY, prev, OY)
    s.junction(prev, OY)
s.wire(prev, OY, v2a["g"][0], OY)
s.sym("R", "RP1", "470k", 214, OY + 3.81)
s.sym("R", "RP2", "1M", 230, OY + 3.81)
s.gnd(230, OY + 7.62)
s.sym("R", "RP3", "2M2", 246, OY + 3.81)
# Speed: pin 1 (clockwise) is the chassis end, so clockwise takes resistance out
s.wire(214, OY + 7.62, 214, 172)
s.sym("POT", "VR5", "2M speed", 219.08, 172, rot=180, lx=3.4, ly=0.4, label_rot=0)
s.gnd(219.08, 175.81)
# common cathode: 25u to chassis, and the unlettered resistor to the node that
# RP3 returns to, with the 1k control from there to chassis
KY = 168
s.wire(266, v2a["k"][1], 266, KY)
s.junction(266, KY)
s.sym("R", "RK2", "R", 266, KY + 3.81, lx=-6.4)
s.wire(266, KY, 278, KY)
s.junction(278, KY)
s.sym("C", "CK2", "25u", 278, KY + 3.81)
s.gnd(278, KY + 7.62)
s.wire(278, KY, 288, KY)
s.glabel("V2 CATHODE", 288, KY, 0)
JY = KY + 7.62
s.wire(246, OY + 7.62, 246, JY)
s.wire(246, JY, 266, JY)
s.junction(266, JY)
s.wire(266, JY, 266, 178)
s.sym("POT", "VR6", "1k depth", 260.92, 178, lx=-13.6, ly=0.4)
s.gnd(260.92, 181.81)

# ================= PHASE INVERTER — ECC83 long-tailed pair =================
s.caption(
    "Phase inverter — long-tailed pair",
    188, 18, 1.6,
)
s.glabel("TREM VOL", 188, 48, 180)
s.wire(188, 48, 224, 48)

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
    16, 184, 1.6,
)
# The sheet's three mains conductors: one through the switch to the primary's
# top end, one through the slow-blow fuse to the tap selector, and the earth
# conductor (earth symbol). A two-way switch puts the 0.05 uF from earth to
# either of the other two, on the primary's side of the switch and the supply's
# side of the fuse. It letters no live or neutral, so neither does this sheet.
YA, YB, YP = 198, 222, 214
s.glabel("MAINS A", 16, YA, 180)
s.wire(16, YA, 20, YA)
l2, r2 = s.switch("SW1", "SPST", 36, YA)
s.wire(20, YA, l2, YA)
t1 = s.pt("T1", "18W PT", 92, YP - 4)
s.wire(r2, YA, 78, YA)
s.wire(78, YA, 78, t1["pri1"][1])
s.wire(78, t1["pri1"][1], t1["pri1"][0], t1["pri1"][1])
s.glabel("MAINS B", 16, YB, 180)
l, r = s.fuse("F1", "slow-blow", 68, YB)
s.wire(16, YB, l, YB)
s.wire(r, YB, 78, YB)
s.wire(78, YB, 78, t1["pri2"][1])
s.wire(78, t1["pri2"][1], t1["pri2"][0], t1["pri2"][1])
s.text(
    "Mains 200-245 V 50/60 Hz; primary taps 200 / 220 / 240 V by selector",
    16, 232, 1.15,
)
sw3 = s.switch_throws("SW3", "SPDT", 48, YP - 2, throws=2)
clm, crm = s.series_h("C", "CM1", "50n 600V", 33, YP - 2)
s.wire(crm, YP - 2, sw3["pole"][0], YP - 2)
s.wire(clm, YP - 2, 26, YP - 2)
s.gnd(26, YP - 2, rot=180)   # the sheet's earth conductor: line to earth
(tx, ty1), (_, ty2) = sw3["throws"]
s.wire(tx, ty1, 57, ty1)
s.wire(57, ty1, 57, YA)
s.junction(57, YA)
s.wire(tx, ty2, 57, ty2)
s.wire(57, ty2, 57, YB)
s.junction(57, YB)

for pin, label in [("ht_a", "HT_A"), ("ht_ct", "GND"), ("ht_b", "HT_B")]:
    x, y = t1[pin]
    s.wire(x, y, x + 6, y)
    s.glabel(label, x + 6, y, 0)

PB = 216    # the HT line's row
for x, ref, ht in [(130, "V6A", "HT_A"), (148, "V6B", "HT_B")]:
    s.glabel(ht, x, PB - 26, 90)
    s.wire(x, PB - 26, x, PB - 20.62)
    s.diode_tube(ref, "EZ81", x, PB - 13, lx=(-11.8 if ref == "V6A" else 6.0))
    s.wire(x, PB - 5.38, x, PB)
# the sheet draws a switch between the EZ81 cathode and the reservoir
l, r = s.switch("SW2", "HT switch", 160, PB)
s.wire(130, PB, l, PB)
s.junction(148, PB)
s.wire(r, PB, 192.19, PB)
s.junction(174, PB)
s.sym("C", "CR1", "32u", 174, PB + 3.81)
s.gnd(174, PB + 7.62)
s.text("+325 V", 176, PB - 6, 1.15)

# 1.5k to B+1 (as drawn it feeds the OT centre tap too — see notes), then 8k2
# to B+N
l, r = s.series_h("R", "RD0", "1k5", 196, PB)
s.wire(r, PB, 230, PB)
s.junction(214, PB)
s.sym("C", "CR2", "C", 214, PB + 3.81)
s.gnd(214, PB + 7.62)
s.text("+300 V (circle soft)", 220, PB - 6, 1.15)
s.wire(230, PB, 230, PB - 12)
s.glabel("B+1", 230, PB - 12, 90)

s.junction(230, PB)
s.wire(230, PB, 250, PB)
l, r = s.series_h("R", "RD1", "8k2", 260, PB)
s.wire(250, PB, l, PB)
s.wire(r, PB, 300, PB)
s.junction(284, PB)
s.sym("C", "CF1", "16u", 284, PB + 3.81)
s.gnd(284, PB + 7.62)
s.text("+280 V", 290, PB - 6, 1.15)
s.glabel("B+N", 300, PB, 0)


s.write(OUT)
print(f"wrote {OUT}")
