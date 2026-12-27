#!/usr/bin/env python3
"""Generate amps/g12/schematic.kicad_sch from the stage-template library.

Values per the Ampeg factory drawing whose title block reads "MODEL G 12 /
U.S. PATENT 3388257 / TUBE LOCATION / 7591 7591 7199 12AX7 12AX7 / 6CG7 12AX7",
date box 668 — see amps/g12/meta.yaml. The other official G-12 sheet, marked
267, is a different revision and is not mixed in here.

Redrawn from circuit facts — never a trace of a factory drawing.

RAILS. A = bridge + / OT centre tap (365 V). B = 7591 screens (355 V).
C = 345 V. D = 280 V. E = 260 V.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "g12" / "schematic.kicad_sch"
s = Sch()


def pec(inn, tee, R):
    """PEC-UNIT 6470000: James board, bass and treble joined at the wipers."""
    tl = tee + 16
    w = tl + 3.81
    bl = tl + 7.62
    s.junction(inn, tee)
    s.sym("R", R["Rbas"], "220k", inn, tee + 3.81, lx=2.4, ly=-0.8)
    s.wire(inn, tee + 7.62, inn, tl)
    s.junction(inn, tl)
    s.sym("POT", R["Bas"], "1M-A", inn, w, lx=-12.0, ly=6.6)
    s.junction(inn, bl)
    l, r = s.series_h("C", R["Ctop"], ".001u", inn + 16, tl)
    s.wire(inn, tl, l, tl)
    s.wire(r, tl, inn + 28, tl)
    l, r = s.series_h("C", R["Cbot"], ".01u", inn + 16, bl)
    s.wire(inn, bl, l, bl)
    s.wire(r, bl, inn + 28, bl)
    s.wire(inn + 28, tl, inn + 28, bl)
    s.junction(inn + 28, w)
    s.wire(inn + 5.08, w, inn + 28, w)
    s.wire(inn, bl, inn, bl + 4)
    s.sym("R", R["Rft"], "22k", inn, bl + 7.81, lx=2.4, ly=-0.8)
    s.gnd(inn, bl + 11.62)
    tx = inn + 48
    s.wire(inn, tee, tx, tee)
    s.junction(tx, tee)
    s.sym("C", R["Ctre"], "470p", tx, tee + 3.81, lx=2.4, ly=-0.8)
    s.wire(tx, tee + 7.62, tx, tl)
    s.sym("POT", R["Tre"], "1M-A", tx, w, mirror="y", lx=4.6, ly=6.6)
    tw = tx - 5.08
    l, r = s.series_h("R", R["Rlk"], "120k", (inn + 28 + tw) / 2, w)
    s.wire(inn + 28, w, l, w)
    s.wire(r, w, tw, w)
    s.junction(tw, w)
    s.wire(tx, bl, tx, bl + 4)
    s.sym("C", R["Cft"], ".0047u", tx, bl + 7.81, lx=2.4, ly=-0.8)
    s.gnd(tx, bl + 11.62)
    return tw, w


def channel(Y, R, tremolo=False):
    """One channel: two 12AX7 stages, Volume, Ultra High, optional Intensity, PEC."""
    tee1 = Y - 14
    tee2 = Y - 24
    gy = Y - 10.19
    br = Y - 26

    jb = s.jack(R["Jb"], "1/4 in", 8, Y - 4.46, mirror=True, lx=1.6, ly=-11.6)
    # Normal jack: switched, as on the sheet. With nothing plugged in the
    # normalling contact rests on the tip and returns it to the grounded sleeve.
    jn = s.jack_sw(R["Jn"], "1/4 in", 8, Y + 9.54, mirror=True, lx=1.6, ly=7.2)
    s.wire(jb["sleeve"][0], jb["sleeve"][1], 18, Y - 1.92)
    s.gnd(18, Y - 1.92, 0)
    s.wire(jn["sleeve"][0], jn["sleeve"][1], 18, Y + 12.08)
    s.gnd(18, Y + 12.08, 0)
    s.wire(jn["norm"][0], jn["norm"][1], 15.54, jn["norm"][1])
    s.wire(15.54, jn["norm"][1], 15.54, jn["sleeve"][1])
    s.junction(15.54, jn["sleeve"][1])
    l, r = s.series_h("R", R["Rb"], "100k", 30, Y - 7)
    s.wire(jb["tip"][0], Y - 7, l, Y - 7)
    s.wire(jb["tip"][0], jb["tip"][1], jb["tip"][0], Y - 7)
    s.wire(r, Y - 7, 46, Y - 7)
    s.junction(22, Y - 7)
    s.junction(38, Y - 7)
    lc, rc = s.series_h("C", R["Cb"], ".005u", 30, Y - 17)
    s.wire(22, Y - 7, 22, Y - 17)
    s.wire(22, Y - 17, lc, Y - 17)
    s.wire(rc, Y - 17, 38, Y - 17)
    s.wire(38, Y - 17, 38, Y - 7)
    l, r = s.series_h("R", R["Rn"], "47k", 30, Y + 7)
    s.wire(jn["tip"][0], Y + 7, l, Y + 7)
    s.wire(jn["tip"][0], jn["tip"][1], jn["tip"][0], Y + 7)
    s.wire(r, Y + 7, 46, Y + 7)
    s.wire(46, Y - 7, 46, Y + 7)
    s.junction(46, Y - 7)
    s.junction(46, Y)
    s.junction(46, Y + 7)
    s.wire(46, Y, 46, Y + 7)
    s.sym("R", R["Rg"], "5.6M", 46, Y + 10.81, lx=2.4, ly=-0.8)
    s.gnd(46, Y + 14.62)

    ta = s.triode(R["Va"], "12AX7", 62, Y, unit=2)
    s.wire(46, Y, ta["g"][0], Y)
    s.wire(62, ta["p"][1], 62, tee1)
    s.junction(62, tee1)
    s.sym("R", R["Rla"], "270k", 62, tee1 - 3.81)
    s.wire(62, tee1 - 7.62, 62, tee1 - 10.16)
    s.glabel("E", 62, tee1 - 10.16, 90)
    s.wire(62, ta["k"][1], 62, Y + 11)
    s.sym("R", R["Rka"], "5.6k", 62, Y + 14.81)
    s.gnd(62, Y + 18.62)

    l, r = s.series_h("C", R["Cc"], ".1u", 78, tee1)
    s.wire(62, tee1, l, tee1)
    s.wire(r, tee1, 94, tee1)
    s.junction(94, tee1)
    s.sym("POT", R["Vol"], "1M-L", 94, tee1 + 3.81, lx=-11.6, ly=2.6)
    s.gnd(94, tee1 + 7.62)
    s.wire(94, tee1, 94, br)
    l, r = s.series_h("C", R["Cbr"], "500p", 108, br)
    s.wire(94, br, l, br)
    swl, swr = s.switch(R["Swh"], "SPST", 126, br, lx=-3.4, ly=-6.2)
    s.wire(r, br, swl, br)
    s.wire(swr, br, 140, br)
    s.wire(140, br, 140, gy)
    s.wire(99.08, gy, 140, gy)
    s.junction(140, gy)

    tb = s.triode(R["Vb"], "12AX7", 156, gy, unit=1)
    s.wire(140, gy, tb["g"][0], gy)
    s.wire(156, tb["p"][1], 156, tee2)
    s.junction(156, tee2)
    s.sym("R", R["Rlb"], "150k", 156, tee2 - 3.81)
    s.wire(156, tee2 - 7.62, 156, tee2 - 10.16)
    s.glabel("E", 156, tee2 - 10.16, 90)
    s.wire(156, tb["k"][1], 156, gy + 12)
    s.shunt_rc(R["Rkb"], "3.3k", R["Ckb"], ".1u 250V", 156, gy + 12)

    l, r = s.series_h("C", R["Cc2"], ".1u", 176, tee2)
    s.wire(156, tee2, l, tee2)
    inn = 214
    if tremolo:
        # Intensity is a rheostat: H/X in, wiper strapped to I/Y, LDR across X–Y.
        s.wire(r, tee2, 196, tee2)
        s.junction(196, tee2)
        s.glabel("X", 196, tee2 - 6, 90)
        s.wire(196, tee2, 196, tee2 - 6)
        # The sheet marks no clockwise end. Pin 1 (clockwise) is the strapped I/Y
        # end, so turning up leaves more track across the LDR: deeper tremolo.
        s.sym("POT", "VR7", "4M-L", 196, tee2 + 3.81, mirror="x", lx=-12.0, ly=6.6)
        iy = tee2 + 7.62
        s.junction(196, iy)
        # Wiper strapped to the I/Y lug, routed clear of the pot body.
        s.wire(201.08, tee2 + 3.81, 208, tee2 + 3.81)
        s.wire(208, tee2 + 3.81, 208, iy)
        s.wire(208, iy, 196, iy)
        s.glabel("Y", 190, iy, 180)
        s.wire(196, iy, 190, iy)
        # LDR across X–Y. Each lead leaves sideways so the X column is not
        # carried down through the Y lug.
        opt = s.opto("OPTO1", "CL1110-M", 240, tee2 + 22)
        # LDR leads arrive from the right, clear of the lamp pins on the left.
        s.wire(196, tee2, 196, tee2 - 8)
        s.wire(196, tee2 - 8, opt["p1"][0] + 8, tee2 - 8)
        s.wire(opt["p1"][0] + 8, tee2 - 8, opt["p1"][0] + 8, opt["p1"][1])
        s.wire(opt["p1"][0] + 8, opt["p1"][1], opt["p1"][0], opt["p1"][1])
        s.wire(196, iy, 196, iy + 6)
        s.wire(196, iy + 6, opt["p2"][0] + 4, iy + 6)
        s.wire(opt["p2"][0] + 4, iy + 6, opt["p2"][0] + 4, opt["p2"][1])
        s.wire(opt["p2"][0] + 4, opt["p2"][1], opt["p2"][0], opt["p2"][1])
        s.wire(opt["l1"][0], opt["l1"][1], opt["l1"][0] - 5, opt["l1"][1])
        s.glabel("TR", opt["l1"][0] - 5, opt["l1"][1], 180)
        s.wire(opt["l2"][0], opt["l2"][1], opt["l2"][0] - 5, opt["l2"][1])
        s.gnd(opt["l2"][0] - 5, opt["l2"][1], 180)
        inn = 292
        # Arrive at the PEC input from the side. A drop down the input
        # column runs through the 220 kΩ bass resistor and shorts it.
        s.wire(196, iy, 196, iy + 10)
        s.wire(196, iy + 10, inn - 8, iy + 10)
        s.wire(inn - 8, iy + 10, inn - 8, tee2)
        s.wire(inn - 8, tee2, inn, tee2)
        s.junction(inn, tee2)
    else:
        s.wire(r, tee2, inn, tee2)

    tw, wy = pec(inn, tee2, R)
    outl = Y + 18
    s.wire(tw, wy, tw, outl)
    l, r = s.series_h("R", R["Rmx"], "270k", tw + 16, outl)
    s.wire(tw, outl, l, outl)
    return {"mix_r": r, "out_y": outl, "tone_out": (tw, wy)}


CH1 = dict(Jb="J1", Jn="J2", Rb="R1", Cb="C1", Rn="R2", Rg="R3",
           Va="V5A", Rla="R4", Rka="R5", Cc="C2", Vol="VR1", Cbr="C5", Swh="SW1",
           Vb="V5B", Rlb="R8", Rkb="R9", Ckb="C7", Cc2="C6",
           Rbas="R65", Bas="VR2", Ctop="C41", Cbot="C42", Rft="R66",
           Ctre="C40", Tre="VR3", Rlk="R10", Cft="C43", Rmx="R22")
CH2 = dict(Jb="J3", Jn="J4", Rb="R11", Cb="C8", Rn="R12", Rg="R13",
           Va="V4A", Rla="R14", Rka="R15", Cc="C9", Vol="VR4", Cbr="C12", Swh="SW2",
           Vb="V4B", Rlb="R18", Rkb="R19", Ckb="C14", Cc2="C13",
           Rbas="R67", Bas="VR5", Ctop="C45", Cbot="C46", Rft="R68",
           Ctre="C44", Tre="VR6", Rlk="R20", Cft="C47", Rmx="R21")

s.note("Rails: A bridge + and OT centre tap 365 V; B screens 355 V; C 345 V; D 280 V; E 260 V. Factory DC readings: no signal, 20 000 Ohm/V meter.")
s.note("Channel-1 Intensity VR7 is a rheostat: the wiper is strapped to the I/Y end, and the CL1110-M LDR sits across X–Y. The lamp returns to ground. Channel-1 Ultra High capacitor C5: the factory designator is washed out. PEC internals carry sequential numbers; the factory sheet letters values and pins only. Sheet 267 is a different revision and is not used.")
s.note("The HT winding is two red leads into the bridge, with no centre tap. T1 pin 4 is the library centre-tap and is left unwired. Echo foot switch SW3 is drawn open, as on the factory sheet; closed, it grounds the tank send. Speed VR8 is a rheostat; its unused lug is left open.")

Y1, Y2 = 72, 188
s.caption("Channel 1 — V5 12AX7, Intensity, CL1110-M, PEC-UNIT 6470000.", 8, 28, 1.4)
ch1 = channel(Y1, CH1, tremolo=True)
s.caption("Channel 2 — V4 12AX7 and the same PEC network, no Intensity.", 8, 144, 1.4)
ch2 = channel(Y2, CH2, tremolo=False)

MIX = 366
s.wire(ch1["mix_r"], ch1["out_y"], MIX, ch1["out_y"])
s.wire(ch2["mix_r"], ch2["out_y"], MIX, ch2["out_y"])
s.wire(MIX, ch1["out_y"], MIX, ch2["out_y"])
s.junction(MIX, ch1["out_y"])
s.junction(MIX, ch2["out_y"])

s.junction(*ch1["tone_out"])
s.glabel("TO", ch1["tone_out"][0], ch1["tone_out"][1] - 6, 90)
s.wire(ch1["tone_out"][0], ch1["tone_out"][1], ch1["tone_out"][0], ch1["tone_out"][1] - 6)

# ===================== 7199 + output =================================
GY = 118
v3a = s.pentode("V3A", "7199", 414, GY, unit=1)
s.wire(MIX, ch2["out_y"], MIX, GY)
s.wire(MIX, GY, v3a["g1"][0], GY)
s.junction(MIX, GY)
plate_a = v3a["p"][1] - 8
s.wire(414, v3a["p"][1], 414, plate_a)
s.junction(414, plate_a)
s.sym("R", "R23", "270k", 414, plate_a - 3.81)
s.wire(414, plate_a - 7.62, 414, plate_a - 10.16)
s.glabel("D", 414, plate_a - 10.16, 90)
s.sym("C", "C18", "500p", 402, plate_a + 3.81, lx=-8, ly=-0.6)
s.wire(414, plate_a, 402, plate_a)
s.gnd(402, plate_a + 7.62)

g2x, g2y = v3a["g2"]
s.wire(g2x, g2y, 434, g2y)
s.junction(434, g2y)
s.sym("R", "R24", "470k", 434, g2y - 3.81)
s.wire(434, g2y - 7.62, 434, g2y - 10.16)
s.glabel("D", 434, g2y - 10.16, 90)
s.sym("R", "R29", "150k", 434, g2y + 3.81)
s.gnd(434, g2y + 7.62)
# screen bypass to the cathode, clear of the screen-to-ground column
kx = 414
ky = v3a["k"][1] + 16
s.wire(414, v3a["k"][1], 414, ky)
s.junction(414, ky)
s.sym("C", "C16", ".1u", 422, g2y + 17.81, lx=4.2, ly=-1.0)
s.wire(434, g2y, 446, g2y)
s.wire(446, g2y, 446, g2y + 14)
s.wire(446, g2y + 14, 422, g2y + 14)
s.wire(422, g2y + 21.62, 422, ky)
s.wire(422, ky, 414, ky)
s.sym("R", "R28", "2.2k", 414, ky + 3.81)
s.gnd(414, ky + 7.62)
l, r = s.series_h("R", "R36", "270k", 390, ky)
s.wire(r, ky, 414, ky)
s.glabel("N", l - 4, ky, 180)
s.wire(l, ky, l - 4, ky)

l, r = s.series_h("C", "C17", ".02u", 458, plate_a)
s.wire(414, plate_a, l, plate_a)
s.wire(r, plate_a, 466, plate_a)
s.wire(466, plate_a, 466, GY)
s.wire(466, GY, 474, GY)
v3b = s.triode("V3B", "7199", 498, GY, unit=2)
s.wire(474, GY, v3b["g"][0], GY)
s.junction(474, GY)
s.sym("R", "R25", "3.9M 5%", 474, GY - 3.81)
s.wire(474, GY - 7.62, 474, GY - 11)
s.glabel("D", 474, GY - 11, 90)
s.sym("R", "R30", "1.5M 5%", 474, GY + 3.81)
s.gnd(474, GY + 7.62)
plate_b = v3b["p"][1] - 8
s.wire(498, v3b["p"][1], 498, plate_b)
s.junction(498, plate_b)
s.sym("R", "R26", "47k 5%", 498, plate_b - 3.81)
s.wire(498, plate_b - 7.62, 498, plate_b - 10.16)
s.glabel("D", 498, plate_b - 10.16, 90)
cath_b = v3b["k"][1] + 8
s.wire(498, v3b["k"][1], 498, cath_b)
s.junction(498, cath_b)
s.sym("R", "R31", "47k 5%", 498, cath_b + 3.81)
s.gnd(498, cath_b + 7.62)

v2 = s.pentode("V2", "7591", 576, 100)
v1 = s.pentode("V1", "7591", 576, 176)
l, r = s.series_h("C", "C19", ".1u", 522, plate_b)
s.wire(498, plate_b, l, plate_b)
s.wire(r, plate_b, 532, plate_b)
s.wire(532, plate_b, 532, 100)
s.wire(532, 100, 542, 100)
s.junction(542, 100)
s.sym("R", "R34", "150k 5%", 542, 103.81)
s.gnd(542, 107.62)
l, r = s.series_h("R", "R35", "1k", 558, 100)
s.wire(542, 100, l, 100)
s.wire(r, 100, v2["g1"][0], 100)

l, r = s.series_h("C", "C20", ".1u", 522, cath_b)
s.wire(498, cath_b, l, cath_b)
s.wire(r, cath_b, 542, cath_b)
s.wire(542, cath_b, 542, 176)
s.junction(542, 176)
s.sym("R", "R33", "150k 5%", 542, 179.81)
s.gnd(542, 183.62)
l, r = s.series_h("R", "R32", "1k", 558, 176)
s.wire(542, 176, l, 176)
s.wire(r, 176, v1["g1"][0], 176)

s.wire(v2["g2"][0], v2["g2"][1], 604, v2["g2"][1])
s.glabel("B", 604, v2["g2"][1], 0)
s.wire(v1["g2"][0], v1["g2"][1], 604, v1["g2"][1])
s.glabel("B", 604, v1["g2"][1], 0)
s.wire(576, v2["k"][1], 596, v2["k"][1])
s.wire(576, v1["k"][1], 596, v1["k"][1])
s.wire(596, v2["k"][1], 596, v1["k"][1])
s.junction(596, v2["k"][1])
s.junction(596, 150)
s.junction(596, v1["k"][1])
s.wire(596, 150, 608, 150)
s.sym("R", "R37", "140 10W", 608, 153.81, lx=-9.2, ly=-0.4)
s.sym("C", "C21", "25u 25V", 615.62, 153.81, lx=3.4, ly=0.2)
s.wire(608, 150, 615.62, 150)
s.wire(608, 157.62, 615.62, 157.62)
s.gnd(608, 157.62)

ot = s.ot_pp("T2", "OT 151A", 648, 140)
s.wire(576, v2["p"][1], 576, 84)
s.wire(576, 84, 628, 84)
s.wire(628, 84, 628, ot["pri_a"][1])
s.wire(628, ot["pri_a"][1], ot["pri_a"][0], ot["pri_a"][1])
s.wire(576, v1["p"][1], 576, 168)
s.wire(576, 168, 628, 168)
s.wire(628, 168, 628, ot["pri_b"][1])
s.wire(628, ot["pri_b"][1], ot["pri_b"][0], ot["pri_b"][1])
s.wire(ot["ct"][0], ot["ct"][1], 635, ot["ct"][1])
s.glabel("A", 635, ot["ct"][1], 180)
s.wire(ot["sec_h"][0], ot["sec_h"][1], 668, ot["sec_h"][1])
s.glabel("N", 668, ot["sec_h"][1], 0)
s.wire(ot["sec_c"][0], ot["sec_c"][1], 668, ot["sec_c"][1])
s.gnd(668, ot["sec_c"][1], 0)
s.text("SPEAKER 8 Ohm", 640, 156, 1.2)

# ===================== reverb ========================================
RY = 268
s.caption("Reverb — V6 6CG7 from channel 1, tank, V7A recovery.", 8, 232, 1.4)
s.glabel("TO", 16, RY, 180)
s.wire(16, RY, 28.38, RY)
v6a = s.triode("V6A", "6CG7", 36, RY, unit=2)
s.wire(28.38, RY, v6a["g"][0], RY)
s.wire(36, v6a["p"][1], 36, RY - 16)
s.junction(36, RY - 16)
s.sym("R", "R45", "120k", 36, RY - 19.81)
s.wire(36, RY - 23.62, 36, RY - 27)
s.glabel("D", 36, RY - 27, 90)
s.wire(36, v6a["k"][1], 36, RY + 12)
s.sym("R", "R46", "2.2k", 36, RY + 15.81)
s.gnd(36, RY + 19.62)
l, r = s.series_h("C", "C28", ".047u", 52, RY - 16)
s.wire(36, RY - 16, l, RY - 16)
s.wire(r, RY - 16, 68, RY - 16)
s.wire(68, RY - 16, 68, RY)
s.junction(68, RY)
s.sym("R", "R47", "47k", 68, RY + 3.81)
s.gnd(68, RY + 7.62)
v6b = s.triode("V6B", "6CG7", 84, RY, unit=1)
s.wire(68, RY, v6b["g"][0], RY)
s.wire(84, v6b["p"][1], 84, RY - 16)
s.junction(84, RY - 16)
s.sym("R", "R49", "10k 5W", 84, RY - 19.81)
s.wire(84, RY - 23.62, 84, RY - 27)
s.glabel("C", 84, RY - 27, 90)
s.wire(84, v6b["k"][1], 84, RY + 12)
s.sym("R", "R48", "330 2W", 84, RY + 15.81)
s.gnd(84, RY + 19.62)
s.sym("C", "C29", ".02u", 100, RY - 12.19, lx=2.2)
s.wire(84, RY - 16, 100, RY - 16)
s.gnd(100, RY - 8.38, 0)
l, r = s.series_h("C", "C30", ".47u", 116, RY - 16)
s.wire(100, RY - 16, l, RY - 16)
s.wire(r, RY - 16, 136, RY - 16)
s.junction(136, RY - 16)
# SW3: the sheet draws it open, one terminal on the send and the other wired to
# ground (sch_map.yaml open_switches).
s.sym("SWITCH", "SW3", "SPST", 136, RY - 6, rot=90, lx=3.2, ly=-1)
s.wire(136, RY - 16, 136, RY - 11.08)
s.gnd(136, RY - 0.92)

tk = s.tank("TANK1", "'C' UNIT", 164, RY - 12)
s.wire(136, RY - 16, tk["in_h"][0], RY - 16)
s.wire(tk["in_h"][0], RY - 16, tk["in_h"][0], tk["in_h"][1])
s.wire(tk["in_c"][0], tk["in_c"][1], tk["in_c"][0] - 4, tk["in_c"][1])
s.gnd(tk["in_c"][0] - 4, tk["in_c"][1], 180)
s.wire(tk["out_c"][0], tk["out_c"][1], tk["out_c"][0] + 4, tk["out_c"][1])
s.gnd(tk["out_c"][0] + 4, tk["out_c"][1], 0)
s.wire(tk["out_h"][0], tk["out_h"][1], 188, tk["out_h"][1])
s.wire(188, tk["out_h"][1], 188, RY)
s.junction(188, RY)
s.sym("R", "R51", "22k", 188, RY + 3.81, lx=-7.4)
s.gnd(188, RY + 7.62)
s.wire(188, RY, 200, RY)
s.junction(200, RY)
l, r = s.series_h("R", "R50", "10k", 208, RY)
s.wire(200, RY, l, RY)
v7a = s.triode("V7A", "12AX7", 220, RY, unit=1)
s.wire(r, RY, v7a["g"][0], RY)
s.wire(220, v7a["k"][1], 220, RY + 12)
s.junction(220, RY + 12)
s.shunt_rc("R52", "1k", "C32", "10u 12V", 220, RY + 12)
# C31 runs from the tank-out node to the cathode junction (pin 8, top of R52,
# C32 +), as the sheet draws it, not to R52's grounded foot.
s.sym("C", "C31", ".005u", 200, RY + 3.81, lx=2.2, ly=0.8)
s.wire(200, RY + 7.62, 200, RY + 12)
s.wire(200, RY + 12, 220, RY + 12)
s.wire(220, v7a["p"][1], 220, RY - 16)
s.junction(220, RY - 16)
s.sym("R", "R53", "270k", 220, RY - 19.81)
s.wire(220, RY - 23.62, 220, RY - 27)
s.glabel("E", 220, RY - 27, 90)
l, r = s.series_h("C", "C33", ".005u", 236, RY - 16)
s.wire(220, RY - 16, l, RY - 16)
# Dim: C33's lead lands on the wiper; the top lug goes on to C34; the foot
# is grounded. Mirrored so the wiper faces the incoming lead.
s.sym("POT", "VR9", "500k-L", 252, RY - 8, mirror="y", lx=4.6, ly=4)
s.wire(r, RY - 16, 244, RY - 16)
s.wire(244, RY - 16, 244, RY - 8)
s.wire(244, RY - 8, 246.92, RY - 8)
s.gnd(252, RY - 4.19)
s.wire(252, RY - 11.81, 252, RY - 16)
l, r = s.series_h("C", "C34", ".002u", 280, RY - 16)
s.wire(252, RY - 16, l, RY - 16)
s.wire(r, RY - 16, 296, RY - 16)
s.junction(296, RY - 16)
s.sym("R", "R55", "150k", 296, RY - 12.19)
s.gnd(296, RY - 8.38)
l, r = s.series_h("R", "R54", "150k", 312, RY - 16)
s.wire(296, RY - 16, l, RY - 16)
# Reverb returns on a row below the tremolo plate coupler. The old
# row ran through C35 and joined the mix bus to rail C.
s.wire(r, RY - 16, r, RY - 4)
s.wire(r, RY - 4, MIX, RY - 4)
s.wire(MIX, RY - 4, MIX, GY)
s.junction(MIX, GY)

# ===================== tremolo =======================================
TY = 268
s.caption("Tremolo — V7B oscillator, CL1110-M lamp, after-beat.", 390, TY - 44, 1.4)
v7b = s.triode("V7B", "12AX7", 410, TY, unit=2)
s.wire(410, v7b["p"][1], 410, TY - 16)
s.junction(410, TY - 16)
s.sym("R", "R56", "470k", 410, TY - 19.81)
s.wire(410, TY - 23.62, 410, TY - 27)
s.glabel("C", 410, TY - 27, 90)
s.wire(410, v7b["k"][1], 410, TY + 16)
s.junction(410, TY + 16)
# C38 bypasses the cathode straight to ground; only R58 returns through
# terminal M and the tremolo foot switch, as the sheet draws it.
s.sym("R", "R58", "3.3k", 410, TY + 19.81, lx=-8.6, ly=-0.4)
s.sym("C", "C38", "25u 25V", 417.62, TY + 19.81, lx=4.6, ly=0.4)
s.wire(410, TY + 16, 417.62, TY + 16)
s.gnd(417.62, TY + 23.62)
s.wire(410, TY + 23.62, 410, TY + 28)
s.sym("SWITCH", "SW4", "SPST", 410, TY + 33.08, rot=90)
s.gnd(410, TY + 38.16)

l, r = s.series_h("C", "C35", ".047u", 426, TY - 16)
s.wire(410, TY - 16, l, TY - 16)
s.wire(r, TY - 16, 442, TY - 16)
s.junction(442, TY - 16)
s.sym("R", "R60", "120k", 442, TY - 12.19)
s.gnd(442, TY - 8.38)
l, r = s.series_h("C", "C37", ".047u 250V", 458, TY - 16)
s.wire(442, TY - 16, l, TY - 16)
s.wire(r, TY - 16, 474, TY - 16)
s.junction(474, TY - 16)
s.sym("R", "R61", "120k", 474, TY - 12.19)
s.wire(474, TY - 8.38, 474, TY - 4)
# Speed rheostat: wiper from R61, foot grounded, top lug open. The sheet marks
# no clockwise end; pin 1 (clockwise) is the grounded foot, so turning up is faster.
s.sym("POT", "VR8", "500k-L", 474, TY, mirror="x", lx=-11, ly=4)
# Wiper feed stays off the pot column so it cannot land on the open top lug.
s.wire(474, TY - 8.38, 474, TY - 6)
s.wire(474, TY - 6, 484, TY - 6)
s.wire(484, TY - 6, 484, TY)
s.wire(484, TY, 479.08, TY)
s.gnd(474, TY + 3.81)

l, r = s.series_h("C", "C36", ".047u 250V", 458, TY + 13)
s.wire(474, TY - 16, 490, TY - 16)
s.wire(490, TY - 16, 490, TY + 13)
s.wire(490, TY + 13, r, TY + 13)
# Feedback returns beside the grid leak. A drop on the leak's own column
# runs through both of its pins and grounds the grid.
s.wire(l, TY + 13, 386, TY + 13)
s.wire(386, TY + 13, 386, TY)
s.wire(386, TY, 394, TY)
s.junction(394, TY)
s.wire(394, TY, v7b["g"][0], TY)
s.sym("R", "R59", "270k", 394, TY + 3.81)
s.gnd(394, TY + 7.62)

l, r = s.series_h("R", "R57", "390k", 456, TY - 36)
# Lamp feed leaves the plate beside the plate resistor, not up through it.
s.wire(410, TY - 16, 398, TY - 16)
s.wire(398, TY - 16, 398, TY - 36)
s.wire(398, TY - 36, l, TY - 36)
s.wire(r, TY - 36, 506, TY - 36)
s.junction(506, TY - 36)
s.glabel("TR", 506, TY - 40, 90)
s.wire(506, TY - 36, 506, TY - 40)
s.sym("R", "R62", "1.5M", 506, TY - 32.19)
s.sym("C", "C39", ".22u 250V", 514, TY - 32.19, lx=2.2)
s.wire(506, TY - 36, 514, TY - 36)
s.wire(506, TY - 28.38, 514, TY - 28.38)
s.junction(506, TY - 28.38)
s.sym("R", "R63", "22k", 506, TY - 24.57)
s.wire(506, TY - 28.38, 506, TY - 28.38)
s.sym("SWITCH", "SW5", "SPST", 506, TY - 16.5, rot=90)
s.wire(506, TY - 20.76, 506, TY - 21.58)
s.gnd(506, TY - 11.42)
s.sym("R", "R64", "1M", 532, TY - 32.19)
s.wire(514, TY - 36, 532, TY - 36)
s.gnd(532, TY - 28.38)

# ===================== supply ========================================
PY = 330
s.caption("Supply — PT, bridge, filter cans, droppers.", 8, PY - 32, 1.4)
s.glabel("AC L", 4, PY, 180)
fl, fr = s.fuse("F1", "3A", 28, PY)
s.wire(4, PY, fl, PY)
swl, swr = s.switch("SW7", "SPST", 48, PY)
s.wire(fr, PY, swl, PY)
s.junction(38, PY)
s.wire(38, PY, 38, PY - 5)
s.glabel("AC FUSED", 38, PY - 5, 90)
pt = s.pt("T1", "PT", 84, PY + 6)
s.wire(swr, PY, pt["pri1"][0], PY)
s.wire(pt["pri1"][0], PY, pt["pri1"][0], pt["pri1"][1])
s.glabel("AC N", 4, pt["pri2"][1], 180)
s.wire(4, pt["pri2"][1], pt["pri2"][0], pt["pri2"][1])
pl = s.lamp("PL1", "P.L.", 64, PY - 16)
s.wire(swr, PY, 64, PY)
s.junction(64, PY)
s.wire(64, PY, 64, pl["lo"][1])
s.wire(64, pl["hi"][1], 64, PY - 28)
s.wire(64, PY - 28, 14, PY - 28)
s.wire(14, PY - 28, 14, pt["pri2"][1])
s.junction(14, pt["pri2"][1])

s.wire(pt["ht_a"][0], pt["ht_a"][1], pt["ht_a"][0] + 6, pt["ht_a"][1])
s.glabel("HTA", pt["ht_a"][0] + 6, pt["ht_a"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], pt["ht_b"][0] + 6, pt["ht_b"][1])
s.glabel("HTB", pt["ht_b"][0] + 6, pt["ht_b"][1], 0)

# Bridge. rot=90 puts the cathode on the upper pin.
for x, dU, dL, lab, lx_off in [(128, "D1", "D3", "HTA", -8),
                               (156, "D2", "D4", "HTB", 8)]:
    s.sym("DIODE_SS", dU, "800 PIV", x, PY + 10, rot=90, lx=2.6, ly=-1.2)
    s.wire(x, PY + 4.92, x, PY)
    s.wire(x, PY + 15.08, x, PY + 18)
    s.sym("DIODE_SS", dL, "800 PIV", x, PY + 30, rot=90, lx=2.6, ly=-1.2)
    s.wire(x, PY + 24.92, x, PY + 18)
    s.wire(x, PY + 35.08, x, PY + 36)
    s.junction(x, PY + 18)
    s.junction(x, PY)
    s.wire(x, PY + 18, x + lx_off, PY + 18)
    s.glabel(lab, x + lx_off, PY + 18, 180 if lx_off < 0 else 0)
s.wire(128, PY, 156, PY)
s.junction(142, PY)
s.wire(142, PY, 142, PY - 6)
s.glabel("A", 142, PY - 6, 90)
s.wire(128, PY + 36, 156, PY + 36)
s.junction(142, PY + 36)
s.wire(142, PY + 36, 142, PY + 44)
swl, swr = s.switch("SW8", "SPST", 154, PY + 44, lx=-1.2, ly=-6.4)
s.wire(142, PY + 44, swl, PY + 44)
s.wire(swr, PY + 44, 166, PY + 44)
s.gnd(166, PY + 44, 0)

s.wire(156, PY, 184, PY)
s.junction(184, PY)
s.sym("C", "C23A", "70u 450V", 184, PY + 3.81)
s.gnd(184, PY + 7.62)
s.glabel("A", 184, PY - 5, 90)
s.wire(184, PY - 5, 184, PY)
l, r = s.series_h("R", "R41", "470 2W", 200, PY)
s.wire(184, PY, l, PY)
s.wire(r, PY, 216, PY)
s.junction(216, PY)
s.sym("C", "C23B", "40u 450V", 216, PY + 3.81)
s.gnd(216, PY + 7.62)
s.glabel("B", 216, PY - 5, 90)
s.wire(216, PY - 5, 216, PY)

# Drop to the C branch clear of C23A: a wire down the can's own column
# runs through its grounded pin and shorts rail A to chassis.
s.wire(184, PY, 176, PY)
s.wire(176, PY, 176, PY + 16)
l, r = s.series_h("R", "R42", "1k 10W", 200, PY + 16)
s.wire(176, PY + 16, l, PY + 16)
s.wire(r, PY + 16, 216, PY + 16)
s.junction(216, PY + 16)
s.sym("C", "C23C", "40u 450V", 216, PY + 19.81)
s.gnd(216, PY + 23.62)
s.glabel("C", 200, PY + 28, 180)
s.wire(216, PY + 16, 208, PY + 16)
s.wire(208, PY + 16, 208, PY + 28)
s.wire(208, PY + 28, 200, PY + 28)
l, r = s.series_h("R", "R43", "10k 2W", 232, PY + 16)
s.wire(216, PY + 16, l, PY + 16)
s.wire(r, PY + 16, 248, PY + 16)
s.junction(248, PY + 16)
s.sym("C", "C22A", "20u 450V", 248, PY + 19.81)
s.gnd(248, PY + 23.62)
s.glabel("D", 248, PY + 11, 90)
s.wire(248, PY + 11, 248, PY + 16)
l, r = s.series_h("R", "R44", "10k 1W", 264, PY + 16)
s.wire(248, PY + 16, l, PY + 16)
s.wire(r, PY + 16, 280, PY + 16)
s.junction(280, PY + 16)
s.sym("C", "C22B", "20u 450V", 280, PY + 19.81)
s.gnd(280, PY + 23.62)
s.glabel("E", 280, PY + 11, 90)
s.wire(280, PY + 11, 280, PY + 16)

# Polarity: the pole goes to C24. One throw is the RED/BLK mains lead, where the
# sheet draws the blade resting; the other is the joint between the fuse and SW7.
sw6 = s.switch_throws("SW6", "SPDT", 28, PY + 28, throws=2, mirror=True)
for lab, (tx_, ty_) in zip(("AC N", "AC FUSED"), sw6["throws"]):
    s.wire(tx_, ty_, 16, ty_)
    s.glabel(lab, 16, ty_, 180)
s.wire(sw6["pole"][0], PY + 28, 44, PY + 28)
s.sym("C", "C24", ".047u 1000V", 44, PY + 31.81)
s.gnd(44, PY + 35.62)

s.glabel("HTR A", 200, PY + 36, 180)
s.wire(200, PY + 36, 218, PY + 36)
s.wire(218, PY + 36, 218, PY + 38.19)
s.sym("POT", "VR10", "100", 218, PY + 42, lx=-12, ly=-1.2)
s.wire(218, PY + 45.81, 218, PY + 50)
s.wire(218, PY + 50, 236, PY + 50)
s.glabel("HTR B", 236, PY + 50, 0)
s.wire(223.08, PY + 42, 230, PY + 42)
s.gnd(230, PY + 42, 0)

s.write(OUT)
print(f"wrote {OUT}")
