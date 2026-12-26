#!/usr/bin/env python3
"""Generate amps/ac15/schematic.kicad_sch from the stage-template library.

Values and wiring per JMI drawing OA/031, "VOX AC.15 amplifier circuit No. 3"
(29-4-60) — see amps/ac15/meta.yaml for the sources. Redrawn from circuit facts;
never a trace of a factory drawing.

The Normal channel runs along the top: two switched input jacks into an EF86
pentode on Philips' own published application network, out through the Brilliance
switch to the Normal volume. The ECC83 long-tailed pair in the centre takes the
two channels at OPPOSITE grids, which is how this amp mixes them. The Top Cut
control bridges the two EL84 grid lines, after the coupling capacitors. The
cathode-biased EL84 pair and the output transformer sit on the right, the EZ81
supply below the Normal channel, and the whole Vibrato/Tremolo channel along the
bottom.

There is no tone stack, no bias supply and no negative-feedback loop.

OA/031 breaks one of two wires where they cross without joining and prints no dot
where they join. Every wire of the Vibrato/Tremolo channel follows from that rule.
The drawing still shows C17 and R15 (here CLAD5 and RLAD4), which its
modifications box deletes; the sheet draws them and says so.

Which half of each double triode a stage uses is read from the drawing's pin
numbers and passed as `unit` (1 = pins 6-7-8, 2 = pins 1-2-3).

Rails: B+1 = +315 V (after the choke), B+N = Normal channel, B+P = phase
inverter, B+V = Vibrato/Tremolo channel — each behind its own 22 kOhm dropper.
"""
from pathlib import Path

from schematic_lib import Sch
from sheet_ac30 import input_pair_sw

OUT = Path(__file__).resolve().parent.parent / "amps" / "ac15" / "schematic.kicad_sch"
s = Sch()


def path(*pts):
    """Wire through a list of points."""
    for a, b in zip(pts, pts[1:]):
        s.wire(*a, *b)


# ============================== NOTES ======================================
s.note("No tone stack, no bias supply and no negative feedback. Both channels mix INSIDE "
       "the phase inverter, at opposite grids. Rails: B+1 +315 V · B+N Normal · B+P "
       "inverter · B+V vibrato, printed 210 V.")
s.note("CLAD5 and RLAD4 (C17 and R15 on OA/031) are drawn there but deleted in its "
       "modifications box. The box also adds CMX (C42), dated 7-2-61.")
s.note("RLM's second digit is unreadable on OA/031: 12k is the reading of a later redraw, "
       "and 15k or 18k would also fit. CNB3 looks more like 360 pF; 750 pF is the "
       "redraw's figure. CNA3, CNB2, CMX and RLO are the likely readings of unclear figures.")
s.note("OA/031 marks no clockwise end on any control. Clockwise here is our reading: louder "
       "on the volumes, more cut on Top Cut, deeper on Depth.")
s.note("Heaters and the 6.3 V winding are not drawn. OA/031 shows no pilot lamp and no "
       "standby switch. It ends the output in three terminals, 15 ohm, 8 ohm and a grounded "
       "common; one jack stands in for them.")

# ====================== NORMAL CHANNEL — EF86 preamp =======================
s.text('Normal channel', 16, 27.5, 1.6)
input_pair_sw(s, ["JN2", "JN1"], ["Norm 2", "Norm 1"], ["RIN2", "RIN1"], 50, 58, "RG1")

v1 = s.pentode("V1", "EF86", 76, 50, lx=-16.0, ly=-9.2)
s.wire(58, 50, v1["g1"][0], 50)
s.plate_load("RL1", "220k", v1["p"], "B+N")
TEE_N = v1["p"][1] - 3.48                       # 38.265 — the EF86 anode node
# screen: 1 MOhm feed from B+N, 0.1 uF to chassis
s.wire(v1["g2"][0], v1["g2"][1], 92, v1["g2"][1])
s.sym("R", "RS1", "1M", 92, v1["g2"][1] - 3.81)
s.wire(92, v1["g2"][1] - 7.62, 92, 32)
s.glabel("B+N", 92, 32, 90)
s.junction(92, v1["g2"][1])
s.wire(92, v1["g2"][1], 100, v1["g2"][1])
s.sym("C", "CS1", ".1u", 100, v1["g2"][1] + 3.81)
s.gnd(100, v1["g2"][1] + 7.62)
# cathode: 2.2k with a 25 uF bypass
s.wire(76, v1["k"][1], 76, 60)
s.wire(76, 60, 82, 60)
s.shunt_rc("RK1", "2.2k", "CK1", "25u", 82, 60)
s.text("g3 (pin 8) strapped to the cathode", 66, 74, 1.1)

# anode -> 0.01 uF coupler -> Brilliance (250 pF bridged by the switch) -> volume
s.wire(76, TEE_N, 104, TEE_N)
s.junction(76, TEE_N)
cl, cr = s.series_h("C", "CO1", ".01u", 110, TEE_N)
s.wire(104, TEE_N, cl, TEE_N)
s.wire(cr, TEE_N, 120, TEE_N)
swl, swr = s.switch("SWBRIL", "SPST", 131, TEE_N, lx=-3.4, ly=5.6)
s.wire(120, TEE_N, swl, TEE_N)
s.wire(swr, TEE_N, 142, TEE_N)
s.junction(120, TEE_N)
s.junction(142, TEE_N)
s.wire(120, TEE_N, 120, 30)
bl, br = s.series_h("C", "CBR", "250p", 131, 30)
s.wire(120, 30, bl, 30)
s.wire(br, 30, 142, 30)
s.wire(142, 30, 142, TEE_N)
s.text("Brilliance: closed shorts the 250 pF cap (full range); open passes treble only",
       104, 57, 1.1)
s.sym("POT", "VR1", "500k vol", 142, TEE_N + 3.81)
s.wire(142, TEE_N + 7.62, 142, 48.5)
s.gnd(142, 48.5)
s.wire(147.08, TEE_N + 3.81, 156, TEE_N + 3.81)
s.glabel("NORM VOL", 156, TEE_N + 3.81, 0)

# ================= PHASE INVERTER — ECC83 long-tailed pair =================
s.text("Phase inverter — long-tailed pair; both channels enter, at opposite grids",
       196, 31, 1.6)
s.glabel("NORM VOL", 176, 58, 180)
s.wire(176, 58, 182, 58)
cl, cr = s.series_h("C", "CIN1", ".01u", 190, 58)
s.wire(182, 58, cl, 58)
s.wire(cr, 58, 203, 58)
s.glabel("VIB VOL", 176, 104, 180)
s.wire(176, 104, 182, 104)
cl, cr = s.series_h("C", "CIN2", ".01u", 190, 104)
s.wire(182, 104, cl, 104)
s.wire(cr, 104, 203, 104)

v2a = s.triode("V2A", "ECC83", 215, 58, unit=2)
v2b = s.triode("V2B", "ECC83", 215, 104, unit=1)
s.junction(203, 58)
s.wire(203, 58, v2a["g"][0], 58)
s.junction(203, 104)
s.wire(203, 104, v2b["g"][0], 104)
s.plate_load("RLA", "100k", v2a["p"], "B+P")
s.plate_load("RLB", "100k", v2b["p"], "B+P")
TEE_A, TEE_B = v2a["p"][1] - 3.48, v2b["p"][1] - 3.48       # 46.9 / 92.9

# both 1 MOhm grid leaks return to the tail junction, between the two valves
s.wire(203, 58, 203, 65)
s.sym("R", "RGA", "1M", 203, 68.81, lx=-9.4)
s.wire(203, 72.62, 203, 86.62)
s.sym("R", "RGB", "1M", 203, 90.43, lx=-9.4)
s.wire(203, 94.24, 203, 104)
s.junction(203, 76)
s.wire(203, 76, 228, 76)
# shared 1.2k cathode over a 47k tail
s.wire(215, 65.62, 215, 68.38)
s.wire(215, 68.38, 228, 68.38)
s.wire(215, 111.62, 215, 114)
s.wire(215, 114, 222, 114)
s.wire(222, 68.38, 222, 114)
s.junction(222, 68.38)
s.sym("R", "RTAIL", "1.2k", 228, 72.19)
s.junction(228, 76)
s.sym("R", "RT2", "47k", 228, 79.81)
s.gnd(228, 83.62)

# plate runs to the couplers
s.wire(215, TEE_A, 240, TEE_A)
s.junction(215, TEE_A)
s.wire(215, TEE_B, 240, TEE_B)
s.junction(215, TEE_B)

# ==================== OUTPUT — EL84 pair, cathode bias =====================
s.text("Output — EL84 pair, one shared 130 Ohm cathode resistor, no bias supply, "
       "no feedback loop", 268, 24, 1.6)
for tee, cref, vref, glref, stref, scref, g1y in [
        (TEE_A, "CC1", "V3", "RGL1", "RST1", "RSC1", 50),
        (TEE_B, "CC2", "V4", "RGL2", "RST2", "RSC2", 110)]:
    s.wire(240, tee, 246.19, tee)
    cl, cr = s.series_h("C", cref, ".01u", 250, tee)
    s.wire(cr, tee, 282, tee)
    s.wire(282, tee, 282, g1y)
    s.junction(282, g1y)
    s.sym("R", glref, "220k", 282, g1y + 3.81, lx=2.6)
    s.gnd(282, g1y + 7.62)
    l, r = s.series_h("R", stref, "1.5k", 288.57, g1y)
    s.wire(282, g1y, l, g1y)
    p = s.pentode(vref, "EL84", 300, g1y, lx=-15.4, ly=-12.4)
    s.wire(r, g1y, p["g1"][0], g1y)
    # screen through its 100 Ohm stopper, off the same rail as the anodes
    scx = 324 if vref == "V3" else 328
    s.wire(p["g2"][0], p["g2"][1], scx - 6, p["g2"][1])
    l, r = s.series_h("R", scref, "100", scx, p["g2"][1])
    s.wire(scx - 6, p["g2"][1], l, p["g2"][1])
    s.wire(r, p["g2"][1], scx + 7, p["g2"][1])
    s.glabel("B+1", scx + 7, p["g2"][1], 0)

# shared cathode: ONE 130 Ohm / 5 W resistor with a 50 uF bypass — the whole bias
s.wire(300, 56.985, 300, 60)
s.wire(300, 60, 320, 60)
s.wire(300, 116.985, 300, 120)
s.wire(300, 120, 320, 120)
s.wire(320, 60, 320, 126)
s.junction(320, 120)
s.sym("R", "R22", "130 5W", 320, 129.81, lx=-13.6, ly=-0.4)
s.sym("C", "CKO", "50u", 327.62, 129.81, lx=2.6, ly=-0.4)
s.wire(320, 126, 327.62, 126)
s.wire(320, 133.62, 327.62, 133.62)
s.gnd(320, 133.62)

# ---- Top Cut: 250k and .005u in series between the two EL84 grid lines, after
# the couplers. OA/031 straps the wiper to the end on V3's line. rot=180 puts
# pin 3 (counter-clockwise) at that end: clockwise shorts the track, more cut.
CUT = 268.0
s.junction(CUT, TEE_A)
s.wire(CUT, TEE_A, CUT, 58)
s.sym("POT", "VR3", "250k log", CUT, 61.81, rot=180, lx=2.6, ly=-1.2, label_rot=0)
path((CUT - 5.08, 61.81), (CUT - 5.08, 54), (CUT, 54))
s.junction(CUT, 54)
s.wire(CUT, 65.62, CUT, 72)
s.sym("C", "CTC", ".005u", CUT, 75.81)
s.wire(CUT, 79.62, CUT, TEE_B)
s.junction(CUT, TEE_B)
s.text("Top Cut", CUT - 9, 52, 1.1)

# ---- output transformer + speaker outlet ---------------------------------
s.sym("OT_PP", "T2", "8/15 ohm", 352, 66)
s.wire(300, 41.745, 300, 38)
s.wire(300, 38, 338, 38)
s.wire(338, 38, 338, 60.92)
s.wire(338, 60.92, 343.11, 60.92)
s.wire(300, 101.745, 300, 99)
s.wire(300, 99, 334, 99)
s.wire(334, 99, 334, 71.08)
s.wire(334, 71.08, 343.11, 71.08)
s.wire(343.11, 66, 330, 66)
s.wire(330, 66, 330, 58)
s.glabel("B+1", 330, 58, 90)
s.wire(360.89, 63.46, 382.92, 63.46)
s.wire(360.89, 68.54, 382.92, 68.54)
s.jack("JSPK1", "1/4 in", 388, 66, lx=3.0, ly=6.6)
s.junction(372, 68.54)
s.wire(372, 68.54, 372, 76)
s.gnd(372, 76)

# ======================= POWER SUPPLY — EZ81 rectifier =====================
s.text("Power — mains transformer (300-0-300 V, 120 mA), EZ81 rectifier, 10-20 H choke",
       16, 139, 1.6)
s.glabel("MAINS L", 16, 152.92, 180)
sl, sr = s.switch("SW1A", "DPST", 28, 152.92)
s.wire(16, 152.92, sl, 152.92)
l, r = s.fuse("F1", "3A", 46, 152.92)
s.wire(sr, 152.92, l, 152.92)
l3, r3 = s.switch("SW2", "5-pos", 64, 152.92)
s.wire(r, 152.92, l3, 152.92)
t1 = s.pt("T1", "300-0-300 V", 88, 158)
s.wire(r3, 152.92, t1["pri1"][0], 152.92)
s.glabel("MAINS N", 16, 163.08, 180)
sl, sr = s.switch("SW1B", "DPST", 28, 163.08, ly=4.6)
s.wire(16, 163.08, sl, 163.08)
s.wire(sr, 163.08, t1["pri2"][0], 163.08)
s.text("SW2 selects the 115 / 160 / 205 / 225 / 245 V primary taps", 16, 175, 1.15)
s.text("T1 also carries the 6.3 V, 4 A heater winding (heaters not drawn)", 16, 179, 1.15)
for pin, label in [("ht_a", "HT_A"), ("ht_ct", "GND"), ("ht_b", "HT_B")]:
    x, y = t1[pin]
    s.wire(x, y, x + 6, y)
    s.glabel(label, x + 6, y, 0)

for x, ref, ht in [(128, "V8A", "HT_A"), (146, "V8B", "HT_B")]:
    s.glabel(ht, x, 132, 90)
    s.wire(x, 132, x, 137.38)
    s.diode_tube(ref, "EZ81", x, 145, lx=(-11.8 if ref == "V8A" else 6.0))
    s.wire(x, 152.62, x, 158)
s.wire(128, 158, 172.38, 158)
s.junction(146, 158)
s.junction(160, 158)
s.sym("C", "CR1", "16u", 160, 161.81)
s.gnd(160, 165.62)
s.text("+325 V", 162, 152, 1.15)
s.sym("CHOKE", "CH1", "10-20H", 180, 158, lx=-5.6, ly=-7.4)
s.wire(187.62, 158, 240, 158)
s.junction(222, 158)
s.sym("C", "CR2", "16u", 222, 161.81)
s.gnd(222, 165.62)
s.text("+315 V", 228, 152, 1.15)
# The rail flag the output stage reads.
s.wire(240, 158, 240, 150)
s.glabel("B+1", 240, 150, 90)

# three parallel 22k droppers off the +315 V rail — one per channel, one for the PI
s.junction(240, 158)
s.wire(240, 158, 246, 158)
s.wire(246, 158, 246, 190)
s.junction(246, 158)
for y, dref, dval, cref, cval, rail in [
        (158, "RD1", "22k", "CF1", "8u", "B+N"),
        (174, "RD2", "22k", "CF2", "8u", "B+P"),
        (190, "RD3", "22k", "CF3", "32u", "B+V")]:
    if y != 158:
        s.junction(246, y)
    s.wire(246, y, 250, y)
    l, r = s.series_h("R", dref, dval, 256, y)
    s.wire(250, y, l, y)
    s.wire(r, y, 276, y)
    s.junction(268, y)
    s.sym("C", cref, cval, 268, y + 3.81)
    s.gnd(268, y + 7.62)
    s.glabel(rail, 276, y, 0)


# ================== VIBRATO / TREMOLO CHANNEL ==============================
s.text("Vibrato/Tremolo channel", 16, 224, 1.6)

# ---- inputs, V5A (pins 1-2-3), V5B network driver (pins 6-7-8) ------------
YV = 279.0
input_pair_sw(s, ["JV2", "JV1"], ["Vib 2", "Vib 1"], ["RIN4", "RIN3"], YV, 56, "RG2")
v5a = s.triode("V5A", "ECC83", 74, YV, unit=2)
s.wire(56, YV, v5a["g"][0], YV)
s.wire(74, v5a["k"][1], 74, 291)
s.shunt_rc("RKV1", "2.2k", "CKV1", "25u", 74, 291, dx=12.0)
s.plate_load("RLV1", "150k", v5a["p"], "B+V")
YA = v5a["p"][1] - 3.48                          # V5A anode tee
s.junction(74, YA)
cl, cr = s.series_h("C", "CVC", ".01u", 92, YA)
s.wire(74, YA, cl, YA)
path((cr, YA), (108, YA), (108, YV))
v5b = s.triode("V5B", "ECC83", 126, YV, unit=1)
s.wire(108, YV, v5b["g"][0], YV)
s.junction(108, YV)
s.wire(108, YV, 108, 286)
s.sym("R", "RGV", "1M", 108, 289.81)
path((108, 293.62), (108, 301), (126, 301))
s.wire(126, v5b["k"][1], 126, 289.38)
s.sym("R", "RKV2", "1.5k", 126, 293.19)
s.wire(126, 297, 126, 304)
s.junction(126, 301)
s.sym("R", "RTV", "22k", 126, 307.81)
s.gnd(126, 311.62)
s.wire(126, v5b["p"][1], 126, 268)
s.junction(126, 268)
s.sym("R", "RLV2", "22k", 126, 264.19)
s.wire(126, 260.38, 126, 257)
s.glabel("B+V", 126, 257, 90)

# ---- two phase-shift networks: anode through C + R, tail through R || C ----
path((126, 268), (160, 268), (216, 268))
s.junction(160, 268)
path((126, 301), (142, 301), (142, 316), (198, 316), (198, 299.62))
s.wire(142, 301, 142, 299.62)
s.junction(142, 301)
for x0, cs, csv, rs, rt, ct, ctv, rg, cg, cgv in [
        (142, "CNA1", "500p", "RNA1", "RNA2", "CNA2", "100p", "RNA3", "CNA3", "200p"),
        (198, "CNB1", ".002u", "RNB1", "RNB2", "CNB2", "500p", "RNB3", "CNB3", "750p")]:
    xs = x0 + 18
    s.wire(xs, 268, xs, 269.19)
    s.sym("C", cs, csv, xs, 273)
    s.wire(xs, 276.81, xs, 278.19)
    s.sym("R", rs, "68k", xs, 282)
    s.wire(xs, 285.81, xs, 289)
    s.junction(xs, 289)
    s.wire(x0, 289, x0 + 39, 289)
    for dx, lib, ref, val in [(0, "R", rt, "330k"), (13, "C", ct, ctv),
                              (26, "R", rg, "180k"), (39, "C", cg, cgv)]:
        s.wire(x0 + dx, 289, x0 + dx, 292)
        s.sym(lib, ref, val, x0 + dx, 295.81)
        if dx in (13, 26):
            s.junction(x0 + dx, 289)
    s.wire(x0, 299.62, x0 + 13, 299.62)
    s.junction(x0, 299.62)
    s.wire(x0 + 26, 299.62, x0 + 39, 299.62)
    s.junction(x0 + 26, 299.62)
    s.gnd(x0 + 26, 299.62)
    s.junction(x0 + 39, 289)

# ---- V6 ECC82 modulator: network A on pin 7, network B on pin 2 -------------
YM = 258.0
v6a = s.triode("V6A", "ECC82", 296, YM, unit=1)
v6b = s.triode("V6B", "ECC82", 350, YM, unit=2)
path((181, 289), (190, 289), (190, YM), (258.19, YM))
s.series_h("C", "CMA", ".1u", 262, YM)
s.wire(265.81, YM, v6a["g"][0], YM)
path((237, 289), (244, 289), (244, 306), (296.19, 306))
s.series_h("C", "CMB", ".1u", 300, 306)
path((303.81, 306), (320, 306), (320, YM), (v6b["g"][0], YM))
# network B to ground through CTR when the vibrato/tremolo switch is closed
s.junction(252, 306)
s.wire(252, 306, 252, 308.19)
s.sym("C", "CTR", ".1u", 252, 312, lx=-9.4)
s.wire(252, 315.81, 252, 320)
sl, sr = s.switch("SWTR", "trem on/off", 259, 320, lx=-6.0, ly=3.4)
s.wire(252, 320, sl, 320)
s.wire(sr, 320, 265.5, 320)
s.gnd(265.5, 320, 0)
# grid leaks, split where the modulation enters
for gx, ra, rb, tx in [(279, "RGMA", "RTMA", 272), (334, "RGMB", "RTMB", 327)]:
    s.junction(gx, YM)
    s.wire(gx, YM, gx, 262)
    s.sym("R", ra, "470k", gx, 265.81)
    s.wire(gx, 269.62, gx, 276)
    s.junction(gx, 273)
    s.sym("R", rb, "1M", gx, 279.81)
    s.gnd(gx, 283.62)
    s.wire(gx, 273, tx, 273)
path((296, v6a["k"][1]), (296, 293), (350, 293))
s.wire(350, v6b["k"][1], 350, 296)
s.junction(350, 293)
s.sym("R", "RKM", "1.5k", 350, 299.81)
s.gnd(350, 303.62)
# anodes: 10k each -> RMX || CMX -> ladder input, RLM to the supply
for x, ref, v in [(296, "RLMA", v6a), (350, "RLMB", v6b)]:
    s.wire(x, v["p"][1], x, 247)
    s.sym("R", ref, "10k", x, 243.19)
    s.wire(x, 239.38, x, 236)
s.wire(296, 236, 370.19, 236)
s.junction(350, 236)
s.series_h("R", "RMX", "47k", 374, 236)
s.wire(377.81, 236, 396.19, 236)
s.junction(364, 236)
path((364, 236), (364, 248), (370.19, 248))
s.series_h("C", "CMX", ".033u", 374, 248)
path((377.81, 248), (386, 248), (386, 236))
s.junction(386, 236)
s.wire(386, 236, 386, 233)
s.sym("R", "RLM", "12k", 386, 229.19)
s.wire(386, 225.38, 386, 222)
s.glabel("B+V", 386, 222, 90)
# output ladder -> VR2 -> inverter side B
for n in range(5):
    cx = 400 + 21 * n
    s.series_h("C", f"CLAD{n + 1}", ".005u", cx, 236)
    if n < 4:
        tee = cx + 10.5
        s.wire(cx + 3.81, 236, cx + 17.19, 236)
        s.junction(tee, 236)
        s.wire(tee, 236, tee, 240)
        s.shunt_r(f"RLAD{n + 1}", "1M", tee, 240)
s.wire(487.81, 236, 497, 236)
s.sym("POT", "VR2", "500k log", 497, 239.81, lx=2.6, ly=4.0)
s.gnd(497, 243.62)
s.wire(502.08, 239.81, 509, 239.81)
s.glabel("VIB VOL", 509, 239.81, 0)

# ---- V7A oscillator (pins 1-2-3) -------------------------------------------
YO = 362.0
v7a = s.triode("V7A", "ECC83", 120, YO, unit=2)
s.plate_load("RLO", "270k", v7a["p"], "B+V")
YT = YO - 7.62 - 3.48                            # anode tee, 350.9
s.junction(120, YT)
path((120, YT), (34, YT), (34, YO), (42.19, YO))
s.series_h("C", "COS1", ".01u", 46, YO)
s.wire(49.81, YO, 66.19, YO)
s.series_h("C", "COS2", ".01u", 70, YO)
s.wire(73.81, YO, 88.19, YO)
s.series_h("C", "COS3", ".01u", 92, YO)
s.wire(95.81, YO, v7a["g"][0], YO)
for x, ref in [(58, "ROS1"), (104, "ROS2")]:
    s.junction(x, YO)
    s.wire(x, YO, x, 366)
    s.sym("R", ref, "1M", x, 369.81)
    s.wire(x, 373.62, x, 378)
s.wire(58, 378, 104, 378)
s.junction(58, 378)
sl, sr = s.switch("SWFT", "foot sw", 42, 378)
s.wire(sr, 378, 58, 378)
s.wire(sl, 378, 30, 378)
s.wire(30, 378, 30, 381)
s.gnd(30, 381)
s.wire(120, v7a["k"][1], 120, 373)
s.shunt_rc("RKO", "3.9k", "CKOS", "25u", 120, 373, dx=12.0)
# speed: one switch pole takes the COS2/COS3 node to one of three resistors
s.junction(82, YO)
s.wire(82, YO, 82, 402)
sw = s.switch_throws("SWSPD", "speed", 90, 402, lx=-3.4, ly=8.4)
s.wire(82, 402, sw["pole"][0], 402)
for n, ((tx, ty), ref, rv, y) in enumerate(zip(
        sw["throws"], ["RSPD1", "RSPD2", "RSPD3"], ["330k", "560k", "1M"],
        [392, 402, 412])):
    l, r = s.series_h("R", ref, rv, 110, y)
    if y == ty:
        s.wire(tx, ty, l, y)
    else:
        path((tx, ty), (100, ty), (100, y), (l, y))
    s.wire(r, y, 122, y)
path((122, 392), (122, 402), (122, 412))
s.junction(122, 402)
s.gnd(122, 412)

# ---- filter, depth, V7B splitter (pins 6-7-8) -------------------------------
l, r = s.series_h("R", "RFO", "220k", 142, YT)
s.wire(120, YT, l, YT)
s.wire(r, YT, 164.19, YT)
s.junction(154, YT)
s.wire(154, YT, 154, 354)
s.shunt_r("CFO1", ".1u", 154, 354, lib="C")
s.series_h("C", "CFO2", ".1u", 168, YT)
s.wire(171.81, YT, 180.19, YT)
s.series_h("R", "RFD", "1M", 184, YT)
s.wire(187.81, YT, 224.19, YT)
s.junction(196, YT)
s.wire(196, YT, 196, 354)
s.shunt_r("CDP", ".02u", 196, 354, lib="C")
# OA/031 straps VR4's wiper to its RDP end; clockwise = more resistance, deeper
s.junction(212, YT)
s.wire(212, YT, 212, 354)
s.sym("POT", "VR4", "500k depth", 212, 357.81, rot=180, lx=2.6, ly=-1.2, label_rot=0)
path((206.92, 357.81), (206.92, 365), (212, 365))
s.wire(212, 361.62, 212, 368)
s.junction(212, 365)
s.sym("R", "RDP", "150k", 212, 371.81)
s.gnd(212, 375.62)
s.series_h("C", "CSPG", ".1u", 228, YT)
v7b = s.triode("V7B", "ECC83", 254, YO, unit=1)
path((231.81, YT), (238, YT), (238, YO), (v7b["g"][0], YO))
s.junction(238, YO)
s.wire(238, YO, 238, 369)
s.sym("R", "RGSP", "560k", 238, 372.81, lx=-9.4)
path((238, 376.62), (238, 385), (254, 385))
s.wire(254, v7b["k"][1], 254, 373)
s.sym("R", "RKSP", "1.5k", 254, 376.81)
s.wire(254, 380.62, 254, 388)
s.junction(254, 385)
s.sym("R", "RTSP", "22k", 254, 391.81)
s.gnd(254, 395.62)
s.plate_load("RLSP", "22k", v7b["p"], "B+V")
s.junction(254, YT)
# opposite-phase modulation to the two V6 grid leaks
path((254, YT), (272, YT), (272, 343.81))
s.sym("C", "CSPA", ".1u", 272, 340)
s.wire(272, 336.19, 272, 273)
s.wire(254, 385, 286.19, 385)
s.series_h("C", "CSPB", ".1u", 290, 385)
path((293.81, 385), (327, 385), (327, 273))

s.write(OUT)
print(f"wrote {OUT}")
