#!/usr/bin/env python3
"""Generate amps/m1974/schematic.kicad_sch from the stage-template library.

Values per the archived sheet (attributed to Marshall) titled "18 WATT AMPLIFIER" and lettered
"1958, 1973, 1974" — see amps/m1974/meta.yaml. Redrawn from circuit facts;
never a trace of a factory drawing.

The sheet reads left to right. The Normal channel runs along the top: two
input jacks into a paralleled ECC83 (V1), out through Tone and Volume to the
phase inverter. The Tremolo channel (V2) runs below it as named interfaces —
its oscillator and gain stage are inventoried in the parts list but not
asserted here, matching the AC15 treatment of an unscanned tremolo network.
Both channels arrive at the ECC83 long-tailed pair (V3) in the centre. The
cathode-biased EL84 pair and the output transformer sit on the right; the
EZ81 supply runs along the bottom.

There is no shared FMV tone stack, no bias supply and no negative-feedback
loop: all three absences are visible on the sheet.

Rails: B+1 = +300 V (OT centre tap and EL84 screens), B+N = +280 V preamp rail
behind the 8.2 kOhm dropper. Designators are this archive's own (functional).
Schematic lettering follows the amp's declared UK idiom (RKM / nanofarad).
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
    "Heaters, the 6.3 V winding and the pilot-lamp wiring are an annotation "
    "layer — see the netlist, the parts list and the circuit story. No factory "
    "board-layout drawing was located for this amplifier."
)
s.note(
    "The Tremolo channel's phase-shift oscillator, intensity network and "
    "footswitch are listed in the parts list. A running oscillator has no "
    "static operating point, so that bottle is excluded from the DC netlist "
    "and this sheet names its interfaces rather than asserting the ladder."
)
s.note(
    "Designators are this archive's own; the archived sheet letters none "
    "reliably. RL is a plate load, RK a cathode resistor, RD a rail dropper, "
    "CF a filter can. The shared EL84 cathode resistor is lettered 1?0 Ω, "
    "middle digit illegible: 130 Ω is a modelling value, not a reading "
    "(bracket in notes). The sheet prints no OT impedance."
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

# anode → coupler → volume (tone hangs off the volume hot end)
s.wire(68, TEE_N, 104, TEE_N)
s.junction(68, TEE_N)
cl, cr = s.series_h("C", "CO1", "100n", 110, TEE_N)
s.wire(104, TEE_N, cl, TEE_N)
s.wire(cr, TEE_N, 128, TEE_N)
s.junction(128, TEE_N)
s.sym("POT", "VR2", "500k vol", 128, TEE_N + 3.81)
s.wire(128, TEE_N + 7.62, 128, TEE_N + 12)
s.gnd(128, TEE_N + 12)
s.wire(133.08, TEE_N + 3.81, 168, TEE_N + 3.81)
s.glabel("NORM VOL", 168, TEE_N + 3.81, 0)
# tone: from the volume hot end through 5n0 to the tone pot, 100k to ground
TX, TY = 148, TEE_N + 16
s.wire(128, TEE_N, 128, TY)
s.junction(128, TEE_N)
cl2, cr2 = s.series_h("C", "CT1", "5n0", 136, TY)
s.wire(128, TY, cl2, TY)
s.wire(cr2, TY, 148, TY)
s.sym("POT", "VR1", "500k tone", 148, TY + 3.81, lx=-2.0, ly=5.2)
s.wire(148, TY + 7.62, 148, TY + 12)
s.sym("R", "RT1", "100k", 148, TY + 15.81, lx=2.4)
s.gnd(148, TY + 19.62)
s.wire(153.08, TY + 3.81, 153.08, TY)  # wiper returned to the tone hot (variable R)
s.wire(153.08, TY, 148, TY)
s.junction(148, TY)

# ================== TREMOLO CHANNEL (not asserted) =========================
s.caption("Tremolo channel — gain + phase-shift oscillator (V2)", 16, 104, 1.6)
j = s.jack("JT1", "1/4 in", 20, 118 + 2.54, mirror=True)
s.wire(j["tip"][0], 118, 48, 118)
s.wire(j["sleeve"][0], 118 + 5.08, 30, 118 + 5.08)
s.wire(30, 118 + 5.08, 30, 118 + 8.08)
s.gnd(30, 118 + 8.08)
j2 = s.jack("JT2", "1/4 in", 20, 132 + 2.54, mirror=True)
s.wire(j2["tip"][0], 132, 48, 132)
s.wire(j2["sleeve"][0], 132 + 5.08, 30, 132 + 5.08)
s.wire(30, 132 + 5.08, 30, 132 + 8.08)
s.gnd(30, 132 + 8.08)
s.wire(48, 118, 48, 132)
s.junction(48, 132)
s.glabel("TREM IN", 48, 118, 90)

v2a = s.triode("V2A", "ECC83", 76, 124)
s.wire(48, 124, v2a["g"][0], 124)
s.junction(48, 124)
s.wire(76, 116.38, 76, 112)
s.glabel("OSC-NET a", 76, 112, 90)
s.wire(76, 131.62, 76, 138)
s.glabel("OSC-NET k", 76, 138, 270)

v2b = s.triode("V2B", "ECC83 osc", 120, 124)
s.wire(120, 116.38, 120, 108)
s.glabel("OSC-NET a2", 120, 108, 90)
s.wire(112.38, 124, 104, 124)
s.glabel("OSC-NET g", 104, 124, 180)
s.wire(120, 131.62, 120, 138)
s.glabel("OSC-NET k2", 120, 138, 270)

s.glabel("TREM VOL", 160, 124, 0)
s.wire(160, 124, 168, 124)
s.text(
    "Speed 2M · Intensity 1k · Tone 500k · Volume 500k · footswitch — "
    "parts list; oscillator network not asserted",
    148, 148, 1.1,
)

# ================= PHASE INVERTER — ECC83 long-tailed pair =================
s.caption(
    "Phase inverter — long-tailed pair",
    188, 18, 1.6,
)
s.glabel("NORM VOL", 188, 48, 180)
s.wire(188, 48, 194, 48)
cl, cr = s.series_h("C", "CIN1", "10n", 202, 48)
s.wire(194, 48, cl, 48)
s.wire(cr, 48, 224, 48)

s.glabel("TREM VOL", 188, 96, 180)
s.wire(188, 96, 224, 96)
s.text("(tremolo coupler — see parts list)", 190, 90, 1.0)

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
for tee, cref, vref, glref, stref, scref, g1y in [
    (TEE_A, "CC1", "V4", "RGL1", "RST1", "RSC1", 42),
    (TEE_B, "CC2", "V5", "RGL2", "RST2", "RSC2", 98),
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
    l, r = s.series_h("R", scref, "100", 344, p["g2"][1])
    s.wire(338, p["g2"][1], l, p["g2"][1])
    s.wire(r, p["g2"][1], 358, p["g2"][1])
    s.glabel("B+1", 358, p["g2"][1], 0)
    if vref == "V4":
        p4 = p
    else:
        p5 = p

# shared cathode: 1?0 Ohm lettered (middle digit illegible); 130 = modelling value; see notes
s.wire(p4["k"][0], p4["k"][1], p4["k"][0], 56)
s.wire(p4["k"][0], 56, 336, 56)
s.wire(p5["k"][0], p5["k"][1], p5["k"][0], 112)
s.wire(p5["k"][0], 112, 336, 112)
s.wire(336, 56, 336, 118)
s.junction(336, 112)
s.sym("R", "RKOUT", "130", 336, 121.81, lx=-14.2, ly=-0.4)
s.sym("C", "CKO", "50u", 344.62, 121.81, lx=2.6, ly=-0.4)
s.wire(336, 118, 344.62, 118)
s.wire(336, 125.62, 344.62, 125.62)
s.gnd(336, 125.62)

# output transformer + speaker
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
s.wire(394.89, 66.54, 404, 66.54)
s.wire(404, 66.54, 404, 74)
s.gnd(404, 74)
s.wire(394.89, 61.46, 420, 61.46)
j = s.jack("JSPK1", "1/4 in", 406, 84 + 2.54, lx=-12.0, ly=-8.4, mirror=True)
s.wire(420, 61.46, 420, 84)
s.wire(420, 84, j["tip"][0], 84)
s.wire(j["sleeve"][0], 84 + 5.08, 414, 84 + 5.08)
s.wire(414, 84 + 5.08, 414, 84 + 9)
s.gnd(414, 84 + 9)

# ======================= POWER SUPPLY — EZ81 rectifier =====================
s.caption(
    "Power — 300-0-300 V HT, EZ81 rectifier; preamp rail after 8k2",
    16, 164, 1.6,
)
s.glabel("MAINS L", 16, 182.92, 180)
s.wire(16, 182.92, 20, 182.92)
l, r = s.fuse("F1", "slow-blow", 28, 182.92)
s.wire(20, 182.92, l, 182.92)
l2, r2 = s.switch("SW1", "SPST", 50, 182.92)
s.wire(r, 182.92, l2, 182.92)
t1 = s.pt("T1", "18W PT", 88, 188)
s.wire(r2, 182.92, t1["pri1"][0], 182.92)
s.glabel("MAINS N", 16, 193.08, 180)
s.wire(16, 193.08, t1["pri2"][0], 193.08)
s.text(
    "Primary taps 200 / 220 / 240 V, 50/60 Hz; T1 also carries the 6.3 V "
    "heater winding (heaters not drawn)",
    16, 202, 1.15,
)
s.junction(64, 182.92)
s.wire(64, 182.92, 64, 186.81 - 3.81)  # land on CM1's top pin
s.sym("C", "CM1", "50n 600V", 64, 186.81, lx=-4.0)
s.gnd(64, 190.62)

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

# 1.5k to B+1, then 8k2 to B+N
s.wire(172.38, 188, 186, 188)
l, r = s.series_h("R", "RD0", "1k5", 196, 188)
s.wire(186, 188, l, 188)
s.wire(r, 188, 230, 188)
s.junction(214, 188)
s.sym("C", "CR2", "16u", 214, 191.81)
s.gnd(214, 195.62)
s.text("+300 V", 220, 182, 1.15)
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

s.glabel("6.3V", 320, 168, 180)
s.wire(320, 168, 334, 168)
s.lamp("PL1", "6.3 V", 334, 173.08)
s.gnd(334, 178.16)

s.write(OUT)
print(f"wrote {OUT}")
