#!/usr/bin/env python3
"""Generate amps/6g16/schematic.kicad_sch from the stage-template library.

Values per pages 1 (schematic) and 3 (layout) of the Fender "Vibroverb-Amp"
Model 6G16 (D-FC) drawing — see amps/6g16/meta.yaml and notes.md. Redrawn from
circuit facts; never a trace of a factory drawing.

Top-left: Normal channel (V1, tapped 350k-A / 70k-tap treble stack).
Middle-left: Bright channel (V2, same tapped stack + 47 pF bright cap on Vol).
Lower-left: Reverb driver (V4, paralleled 12AX7), tank jacks, recovery (V3B),
and Bright/Reverb mix stage (V3A).
Top-right: Long-tailed-pair phase inverter (V6) and fixed-bias 6L6GC output
pair (V7/V8) with output transformer T3 (125A6A).
Bottom-left: Tremolo oscillator (V5A) and cathode-follower modulator (V5B)
feeding the output bias line — excluded from the DC netlist.
Bottom-right: Power supply (T1 125P26A, GZ34 V9, choke T2 125C1A, five 16u/450V
cans) and half-wave fixed-bias supply.

Rails: B+1 = +440 V (6L6GC plates & OT centre tap, ahead of T2), B+B = +440 V
(boxed [B], post-choke screens, reverb driver, tremolo, droppers; layout p. 3 also
prints +420 V there), B+C = +360 V
(boxed [C], layout p. 3, phase inverter), B+D = boxed [D] (unprinted, all
preamp stages), BIAS = -52 V (layout p. 3 bias box; the first digit on page 1 is
smudged and reads 62 or 52).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "6g16" / "schematic.kicad_sch"
s = Sch()

s.note(
    "Rails: B+1 +440 V (plates / OT CT, ahead of choke) · B+B +440 V (boxed [B], "
    "screens, V4, V5, droppers) · B+C +360 V (boxed [C], layout p. 3) · B+D "
    "(boxed [D], unprinted) · layout p. 3 also prints +420 V at the choke output feeding B+B. "
    "Fixed bias: -52 V on p. 3; the first digit on p. 1 is smudged and reads 62 or 52."
)
s.note(
    "V1, V2, V3 and V6 are lettered 7025 (12AX7 equivalent). V4 reverb driver is "
    "a paralleled 12AX7 (not 12AT7). GZ34 5 V filament winding floats at B+ on "
    "pins 2 and 8 (not grounded). Export PT: 125P31A. No OT impedances printed."
)
s.note(
    "Shared cathode KA (boxed [A]): single 820 / 25u drawn at V2B serves both "
    "V1B and V2B. CPP (100p across V6 plates) appears on layout p. 3 only. "
    "RNF1 is 470 on layout p. 3 and 4700 on schematic p. 1; 470 fits the printed 19 V. "
    "Tremolo bottle V5 is excluded from the DC model (running oscillator)."
)


def input_pair(y, j1, j2, r1, r2, rleak, vref, unit):
    """Two-jack input with 68k stoppers and 1M leak at jack-1 tip. Both jacks are
    switched: jack 2's contact returns to jack 1's tip, jack 1's to ground."""
    gb = 44.0
    ja = s.jack_sw(j2, "1/4 in", 14, y - 6.54, mirror=True, lx=-8.5, ly=-7.0)
    jb = s.jack_sw(j1, "1/4 in", 14, y + 6.54, mirror=True, lx=-8.5, ly=-7.0)
    s.wire(ja["sleeve"][0], ja["sleeve"][1], 22, ja["sleeve"][1])
    s.wire(22, ja["sleeve"][1], 22, ja["sleeve"][1] + 2.5)
    s.gnd(22, ja["sleeve"][1] + 2.5)
    s.wire(jb["sleeve"][0], jb["sleeve"][1], 22, jb["sleeve"][1])
    s.wire(22, jb["sleeve"][1], 22, jb["sleeve"][1] + 2.5)
    s.gnd(22, jb["sleeve"][1] + 2.5)

    y_top = ja["tip"][1]
    y_bot = jb["tip"][1]
    s.wire(ja["tip"][0], y_top, 26, y_top)
    l1, r1x = s.series_h("R", r2, "68k", 33, y_top)
    s.wire(26, y_top, l1, y_top)
    s.wire(r1x, y_top, gb, y_top)

    s.wire(jb["tip"][0], y_bot, 26, y_bot)
    s.junction(26, y_bot)
    s.sym("R", rleak, "1M", 26, y_bot + 3.81, lx=2.4, ly=0.0)
    s.gnd(26, y_bot + 7.62)
    l2, r2x = s.series_h("R", r1, "68k", 33, y_bot)
    s.wire(26, y_bot, l2, y_bot)
    s.wire(r2x, y_bot, gb, y_bot)

    # jack 2's contact -> jack 1's tip; jack 1's contact -> ground
    nx, ny = ja["norm"]
    s.wire(nx, ny, 26, ny)
    s.wire(26, ny, 26, y_bot)
    nx, ny = jb["norm"]
    s.wire(nx, ny, 22, ny)
    s.wire(22, ny, 22, jb["sleeve"][1])
    s.junction(22, jb["sleeve"][1])

    s.wire(gb, y_top, gb, y_bot)
    s.junction(gb, y)
    t = s.triode(vref, "7025", 58, y, unit=unit)
    s.wire(gb, y, t["g"][0], y)
    return t


def tapped_stack(y, rslope, ctreb, vtreb, ctbleed, cbass, vbass, cmid, rfoot, vvol,
                 cbright=None):
    """Draw the 6G16 tapped-treble ladder: 100k slope, 250p treble, 350k-A
    70k-tap treble pot bled via .005u, .1u to tap + wiper of the 250k-A bass rheostat,
    .05u + 6.8k foot, and 1M-A volume pot. Returns volume wiper (x, y)."""
    tee = y - 7.62 - 3.48
    tb_y = tee - 8.0
    a_y = tee + 9.62
    c_y = a_y + 7.62

    s.junction(58, tee)
    s.wire(58, tee, 78, tee)
    s.junction(78, tee)
    s.wire(78, tee, 78, tb_y)
    ctl, ctr = s.series_h("C", ctreb, "250p", 88, tb_y)
    s.wire(78, tb_y, ctl, tb_y)

    # cx:POT_TAP — pin 1 hot (top), pin 2 wiper (right), pin 3 cold (bottom),
    # pin 4 tap (left, -1.524 mm below centre -> +1.524 mm in +Y-down).
    vr_cy = tb_y + 3.81
    s.sym("POT_TAP", vtreb, "350k-70k tap", 122, vr_cy, lx=2.6, ly=-6.6)
    s.wire(ctr, tb_y, 122, tb_y)
    tap_y = vr_cy + 1.524

    # Slope resistor to node A
    s.sym("R", rslope, "100k", 78, tee + 4.81, lx=-9.0, ly=0.0)
    s.wire(78, tee, 78, tee + 1.0)
    s.wire(78, tee + 8.62, 78, a_y)
    s.wire(78, a_y, 88, a_y)
    s.junction(88, a_y)

    # .1u from node A to node B (tap + bass wiper)
    cbl, cbr = s.series_h("C", cbass, ".1u", 96, a_y)
    s.wire(88, a_y, cbl, a_y)
    s.wire(cbr, a_y, 105, a_y)
    s.wire(105, a_y, 105, tap_y)
    s.wire(105, tap_y, 116.92, tap_y)

    # .05u from node A to node C
    s.sym("C", cmid, ".05u", 88, a_y + 3.81, lx=-8.4, ly=0.0)

    # Bass rheostat, as the layout wires its lugs: wiper on B, pin 3 on C,
    # pin 1 left free (waived in sch_open_pins.yaml)
    vb_cy = a_y + 3.81
    s.sym("POT", vbass, "250k-A", 108, vb_cy, lx=-8.0, ly=-0.6)
    s.wire(113.08, vb_cy, 115, vb_cy)
    s.wire(115, vb_cy, 115, tap_y)
    s.junction(115, tap_y)
    s.wire(88, c_y, 108, c_y)
    s.junction(98, c_y)
    s.sym("R", rfoot, "6.8k", 98, c_y + 3.81, lx=2.4, ly=0.5)
    s.gnd(98, c_y + 7.62)

    # Treble cold lug -> .005u -> ground
    s.wire(122, vr_cy + 3.81, 122, tee + 2.0)
    s.sym("C", ctbleed, ".005u", 122, tee + 5.81, lx=2.4, ly=0.0)
    s.gnd(122, a_y)

    # Treble wiper -> 1M-A Volume pot
    w_y = vr_cy
    s.wire(127.08, w_y, 144, w_y)
    vol_cy = w_y + 3.81
    s.sym("POT", vvol, "1M-A", 144, vol_cy, lx=-11.6, ly=-6.2)
    s.gnd(144, vol_cy + 3.81)
    if cbright:
        s.junction(144, w_y)
        s.wire(144, w_y, 144, w_y - 6.0)
        bcl, bcr = s.series_h("C", cbright, "47p", 150, w_y - 6.0)
        s.wire(144, w_y - 6.0, bcl, w_y - 6.0)
        s.wire(bcr, w_y - 6.0, 156, w_y - 6.0)
        s.wire(156, w_y - 6.0, 156, vol_cy)
        s.wire(149.08, vol_cy, 156, vol_cy)
        s.junction(156, vol_cy)
        return (156, vol_cy)
    return (149.08, vol_cy)


# ============================== NORMAL CHANNEL ==============================
YN = 58.0
s.caption("Normal channel — V1 (7025 = 12AX7), tapped treble stack", 10, 26, 1.6)
v1a = input_pair(YN, "JN1", "JN2", "R1n", "R2n", "RGN1", "V1A", unit=2)
s.plate_load("RLN1", "100k", v1a["p"], "B+D")
s.wire(58, YN + 7.62, 58, YN + 10)
s.shunt_rc("RKN1", "1.5k", "CKN1", "25u 25V", 58, YN + 10)

wx, wy = tapped_stack(
    YN, "RSN", "CTN", "VRTN", "CTBN", "CBN", "VRBN", "CMN", "RSLN", "VRVN"
)
v1b = s.triode("V1B", "7025", 174, YN, unit=1)
s.wire(wx, wy, 162, wy)
s.wire(162, wy, 162, YN)
s.wire(162, YN, v1b["g"][0], YN)
s.plate_load("RLN2", "220k", v1b["p"], "B+D")
s.wire(174, YN + 7.62, 174, YN + 11)
s.glabel("KA", 174, YN + 11, 270)
teeN2 = YN - 7.62 - 3.48
s.junction(174, teeN2)
ml, mr = s.series_h("R", "RMN2", "220k", 186, teeN2)
s.wire(174, teeN2, ml, teeN2)
s.wire(mr, teeN2, 198, teeN2)
s.glabel("MIXPI", 198, teeN2, 0)

# ============================== BRIGHT CHANNEL ==============================
YB = 122.0
s.caption("Bright channel — V2 (7025 = 12AX7), tapped treble stack + 47p bright cap", 10, 90, 1.6)
v2a = input_pair(YB, "JB1", "JB2", "R1b", "R2b", "RGB1", "V2A", unit=2)
s.plate_load("RLB1", "100k", v2a["p"], "B+D")
s.wire(58, YB + 7.62, 58, YB + 10)
s.shunt_rc("RKB1", "1.5k", "CKB1", "25u 25V", 58, YB + 10)

wx2, wy2 = tapped_stack(
    YB, "RSB", "CTB", "VRTB", "CTBB", "CBB", "VRBB", "CMB", "RSLB", "VRVB",
    cbright="CBRB",
)
v2b = s.triode("V2B", "7025", 174, YB, unit=1)
s.wire(wx2, wy2, 162, wy2)
s.wire(162, wy2, 162, YB)
s.wire(162, YB, v2b["g"][0], YB)
# Shared cathode [A] drawn here once
s.wire(174, YB + 7.62, 174, YB + 10)
s.shunt_rc("RKA", "820", "CKA", "25u 25V", 174, YB + 10)
s.junction(174, YB + 10)
s.wire(174, YB + 10, 165, YB + 10)
s.glabel("KA", 165, YB + 10, 180)
# Bright 2nd plate: 82k -> junction [Z] -> 22k -> B+D
s.wire(174, YB - 7.62, 174, YB - 11.1)
s.junction(174, YB - 11.1)
s.sym("R", "RLB2", "82k", 174, YB - 14.91, lx=-8.6, ly=0.0)
Z_Y = YB - 18.72
s.junction(174, Z_Y)
s.sym("R", "RDB2", "22k", 174, Z_Y - 3.81, lx=-8.6, ly=0.0)
s.wire(174, Z_Y - 7.62, 174, Z_Y - 10.16)
s.glabel("B+D", 174, Z_Y - 10.16, 90)
# Dry send from [Z]: .02u -> 470k -> MIXBG
cl, cr = s.series_h("C", "CCBS", ".02u", 184, Z_Y)
s.wire(174, Z_Y, cl, Z_Y)
ml, mr = s.series_h("R", "RMB", "470k", 196, Z_Y)
s.wire(cr, Z_Y, ml, Z_Y)
s.wire(mr, Z_Y, 206, Z_Y)
s.glabel("MIXBG", 206, Z_Y, 0)
# Reverb send from V2B plate: 500p -> RVSEND
cl2, cr2 = s.series_h("C", "CRS", "500p", 186, YB - 11.1)
s.wire(174, YB - 11.1, cl2, YB - 11.1)
s.wire(cr2, YB - 11.1, 198, YB - 11.1)
s.glabel("RVSEND", 198, YB - 11.1, 0)

# ============================ REVERB + MIX STAGE ============================
YR = 178.0
s.caption("Reverb driver (V4, paralleled 12AX7), recovery (V3B), mix stage (V3A)", 10, 152, 1.6)
s.glabel("RVSEND", 26, YR, 180)
s.wire(26, YR, 40, YR)
s.junction(40, YR)
v4a = s.triode("V4A", "12AX7", 54, YR, unit=2)
v4b = s.triode("V4B", "12AX7", 54, YR + 22, unit=1)
s.wire(40, YR, v4a["g"][0], YR)
s.wire(40, YR, 40, YR + 22)
s.wire(40, YR + 22, v4b["g"][0], YR + 22)
s.junction(40, YR + 22)
s.wire(40, YR + 22, 32, YR + 22)
s.sym("R", "RGRD", "1M", 32, YR + 25.81, lx=-8.6, ly=0.0)
s.gnd(32, YR + 29.62)
# Plates tied -> T4 (125A20A)
s.wire(54, YR - 7.62, 54, YR - 10)
s.wire(54, YR + 14.38, 54, YR + 12)
s.wire(54, YR - 10, 64, YR - 10)
s.wire(54, YR + 12, 64, YR + 12)
s.wire(64, YR - 10, 64, YR + 12)
s.junction(64, YR - 10)
# Shared cathode: 1k 1W || 25u 25V
cy_rd = YR + 33
s.wire(54, YR + 7.62, 46, YR + 7.62)
s.wire(46, YR + 7.62, 46, cy_rd)
s.wire(46, cy_rd, 54, cy_rd)
s.wire(54, YR + 29.62, 54, cy_rd)
s.junction(54, cy_rd)
s.shunt_rc("RKRD", "1k 1W", "CKRD", "25u 25V", 54, cy_rd)
# Reverb driver transformer T4
s.sym("OT_SE", "T4", "125A20A", 78, YR - 4, lx=-6.35, ly=-9.5)
s.wire(64, YR - 10, 69.11, YR - 10)
s.wire(69.11, YR - 10, 69.11, YR - 6.54)
s.wire(69.11, YR - 1.46, 69.11, YR + 2)
s.glabel("B+B", 69.11, YR + 2, 270)
s.wire(86.89, YR - 6.54, 92, YR - 6.54)
s.wire(92, YR - 6.54, 92, YR - 16)
jri = s.jack("JRI", "RCA", 102, YR - 13.46, lx=4.4, ly=-2.0)
s.wire(92, YR - 16, jri["tip"][0], YR - 16)
s.wire(jri["sleeve"][0], jri["sleeve"][1], 95, jri["sleeve"][1])
s.gnd(95, jri["sleeve"][1], 270)
s.wire(86.89, YR - 1.46, 92, YR - 1.46)
s.gnd(92, YR - 1.46, 0)

# Recovery V3B: JRO + JRP + 220k leak
jro = s.jack("JRO", "RCA", 112, YR - 6.54, mirror=True, lx=-8.2, ly=-2.5)
jrp = s.jack("JRP", "RCA", 112, YR + 6.54, mirror=True, lx=-8.2, ly=0.5)
s.wire(jro["sleeve"][0], jro["sleeve"][1], 120, jro["sleeve"][1])
s.gnd(120, jro["sleeve"][1], 0)
s.wire(jrp["sleeve"][0], jrp["sleeve"][1], 120, jrp["sleeve"][1])
s.gnd(120, jrp["sleeve"][1], 0)
s.wire(jro["tip"][0], jro["tip"][1], 128, jro["tip"][1])
s.wire(jrp["tip"][0], jrp["tip"][1], 128, jrp["tip"][1])
s.wire(128, jro["tip"][1], 128, jrp["tip"][1])
s.junction(128, YR)
s.sym("R", "RGR1", "220k", 128, jrp["tip"][1] + 3.81, lx=-9.0, ly=0.0)
s.junction(128, jrp["tip"][1])
s.gnd(128, jrp["tip"][1] + 7.62)
v3b = s.triode("V3B", "7025", 142, YR, unit=2)
s.wire(128, YR, v3b["g"][0], YR)
s.plate_load("RLR1", "100k", v3b["p"], "B+D")
s.wire(142, YR + 7.62, 142, YR + 10)
s.shunt_rc("RKR1", "1.5k", "CKR1", "25u 25V", 142, YR + 10)
teer = YR - 7.62 - 3.48
s.junction(142, teer)
cl, cr = s.series_h("C", "CCR1", ".003u", 154, teer)
s.wire(142, teer, cl, teer)
s.wire(cr, teer, 168, teer)
s.sym("POT", "VRREV", "100k-L", 168, teer + 3.81, lx=-11.6, ly=-6.2)
s.gnd(168, teer + 7.62)
ml, mr = s.series_h("R", "RMR", "470k", 180, teer + 3.81)
s.wire(173.08, teer + 3.81, ml, teer + 3.81)
s.wire(mr, teer + 3.81, 190, teer + 3.81)
s.glabel("MIXBG", 190, teer + 3.81, 0)

# Mix stage V3A (unbypassed 1.5k cathode)
s.glabel("MIXBG", 194, YR + 10, 180)
s.wire(194, YR + 10, 200, YR + 10)
v3a = s.triode("V3A", "7025", 210, YR + 10, unit=1)
s.wire(200, YR + 10, v3a["g"][0], YR + 10)
s.plate_load("RLM1", "100k", v3a["p"], "B+D")
s.wire(210, YR + 17.62, 210, YR + 20)
s.sym("R", "RKM1", "1.5k", 210, YR + 23.81, lx=2.4, ly=0.0)
s.gnd(210, YR + 27.62)
teem = YR + 10 - 7.62 - 3.48
s.junction(210, teem)
ml, mr = s.series_h("R", "RMM1", "1M", 222, teem)
s.wire(210, teem, ml, teem)
s.wire(mr, teem, 232, teem)
s.glabel("MIXPI", 232, teem, 0)

# ============================ PHASE INVERTER (V6) ===========================
XPI = 276.0
YPH = 64.0
YPB = 104.0
s.caption("Long-tailed-pair phase inverter — V6 (7025 = 12AX7)", 242, 26, 1.6)
s.glabel("MIXPI", 242, YPH, 180)
cl, cr = s.series_h("C", "CPIA", "500p", 252, YPH)
s.wire(242, YPH, cl, YPH)
s.wire(cr, YPH, XPI - 7.62, YPH)
v6a = s.triode("V6A", "7025", XPI, YPH, unit=2)
v6b = s.triode("V6B", "7025", XPI, YPB, unit=1)
s.plate_load("RLPA", "82k 5%", v6a["p"], "B+C")
s.plate_load("RLPB", "100k 5%", v6b["p"], "B+C")
# CPP 100p across PI plates (layout p. 3 only)
teea = YPH - 7.62 - 3.48
teeb = YPB - 7.62 - 3.48
s.junction(XPI, teea)
s.junction(XPI, teeb)
s.wire(XPI, teea, XPI + 6, teea)
s.wire(XPI, teeb, XPI + 6, teeb)
s.sym("C", "CPP", "100p", XPI + 6, (teea + teeb) / 2, lx=2.4, ly=0.0)
s.wire(XPI + 6, teea, XPI + 6, (teea + teeb) / 2 - 3.81)
s.wire(XPI + 6, (teea + teeb) / 2 + 3.81, XPI + 6, teeb)

# Shared cathode + 820 -> JPI -> 6.8k -> NFB -> 470
JY = 84.0
s.wire(XPI, YPH + 7.62, XPI, YPH + 10)
s.wire(XPI, YPH + 10, XPI - 8, YPH + 10)
s.wire(XPI - 8, YPH + 10, XPI - 8, 92)
s.wire(XPI - 8, 92, XPI - 14, 92)
s.wire(XPI - 14, 92, XPI - 14, YPB + 11)
s.wire(XPI - 14, YPB + 11, XPI, YPB + 11)
s.wire(XPI, YPB + 11, XPI, YPB + 7.62)
s.junction(XPI - 8, JY)
tl, tr = s.series_h("R", "RTAIL", "820", XPI - 13.5, JY)
s.wire(XPI - 8, JY, tr, JY)
s.wire(XPI - 28, JY, tl, JY)
s.junction(XPI - 22, JY)
s.junction(XPI - 26, JY)
# 6.8k tail -> NFB node
s.sym("R", "RT2", "6.8k", XPI - 26, JY + 3.81, lx=-9.0, ly=0.0)
s.wire(XPI - 26, JY + 7.62, XPI - 26, YPB)
s.junction(XPI - 26, YPB)
# 1M grid leaks
s.sym("R", "RGPA", "1M", XPI - 22, JY - 8, lx=-8.4, ly=0.0)
s.wire(XPI - 22, JY - 4.19, XPI - 22, JY)
s.wire(XPI - 22, JY - 11.81, XPI - 22, YPH - 2)
s.wire(XPI - 22, YPH - 2, XPI - 7.62, YPH - 2)
s.wire(XPI - 7.62, YPH - 2, XPI - 7.62, YPH)
s.junction(XPI - 7.62, YPH)
s.sym("R", "RGPB", "1M", XPI - 28, JY + 8, lx=-8.4, ly=0.0)
s.wire(XPI - 28, JY + 4.19, XPI - 28, JY)
s.wire(XPI - 28, JY + 11.81, XPI - 28, YPB + 2)
s.wire(XPI - 28, YPB + 2, XPI - 7.62, YPB + 2)
s.wire(XPI - 7.62, YPB + 2, XPI - 7.62, YPB)
s.junction(XPI - 7.62, YPB)
# CPIB .1u 200V cold grid -> NFB
cbl, cbr = s.series_h("C", "CPIB", ".1u 200V", XPI - 16, YPB)
s.wire(XPI - 7.62, YPB, cbr, YPB)
s.wire(XPI - 26, YPB, cbl, YPB)
# NFB foot: 470 to ground (layout p. 3; schematic p. 1 letters 4700), 10k from SPKR
s.glabel("SPKR", XPI - 54, YPB + 12, 180)
nl, nr = s.series_h("R", "RNFB", "10k", XPI - 44, YPB + 12)
s.wire(XPI - 54, YPB + 12, nl, YPB + 12)
s.wire(nr, YPB + 12, XPI - 36, YPB + 12)
s.wire(XPI - 36, YPB + 12, XPI - 36, YPB)
s.wire(XPI - 36, YPB, XPI - 26, YPB)
s.junction(XPI - 32, YPB)
s.sym("R", "RNF1", "470", XPI - 32, YPB + 3.81, lx=-9.0, ly=0.0)
s.gnd(XPI - 32, YPB + 7.62)

# ============================ OUTPUT STAGE (V7, V8) =========================
XO = 336.0
s.caption("Output — 6L6GC pair (fixed bias), T3 (125A6A)", 300, 26, 1.6)
s.wire(XPI + 6, teea, XPI + 14, teea)
s.junction(XPI + 6, teea)
cl1, cr1 = s.series_h("C", "C1", ".1u", XPI + 20, teea)
s.wire(XPI + 14, teea, cl1, teea)
s.wire(cr1, teea, XPI + 32, teea)
s.wire(XPI + 32, teea, XPI + 32, 60)

s.wire(XPI + 6, teeb, XPI + 14, teeb)
s.junction(XPI + 6, teeb)
cl2, cr2 = s.series_h("C", "C2", ".1u", XPI + 20, teeb)
s.wire(XPI + 14, teeb, cl2, teeb)
s.wire(cr2, teeb, XPI + 32, teeb)
s.wire(XPI + 32, teeb, XPI + 32, 108)

for y, vref, glref, sref in [(60, "V7", "RGL1", "RS1"), (108, "V8", "RGL2", "RS2")]:
    s.wire(XPI + 32, y, XO - 7.62, y)
    s.junction(XPI + 32, y)
    s.sym("R", glref, "220k 5%", XPI + 32, y + 3.81, lx=2.2, ly=0.0)
    s.wire(XPI + 32, y + 7.62, XPI + 32, y + 10.5)
    s.glabel("BIAS", XPI + 32, y + 10.5, 270)
    p = s.pentode(vref, "6L6GC", XO, y)
    s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 2, p["g2"][1])
    sl, sr = s.series_h("R", sref, "470 1W", p["g2"][0] + 5.81, p["g2"][1])
    s.wire(sr, p["g2"][1], p["g2"][0] + 12, p["g2"][1])
    s.glabel("B+B", p["g2"][0] + 12, p["g2"][1], 0)
    s.gnd(XO, p["k"][1])

# Output transformer T3
s.sym("OT_PP", "T3", "125A6A", 372, 84, lx=-6.35, ly=-12.5)
s.wire(XO, 52.38, XO, 48)
s.wire(XO, 48, 360, 48)
s.wire(360, 48, 360, 78.92)
s.wire(360, 78.92, 363.11, 78.92)
s.wire(XO, 100.38, XO, 96)
s.wire(XO, 96, 356, 96)
s.wire(356, 96, 356, 89.08)
s.wire(356, 89.08, 363.11, 89.08)
s.wire(363.11, 84, 352, 84)
s.wire(352, 84, 352, 80)
s.glabel("B+1", 352, 80, 90)
s.wire(380.89, 81.46, 390, 81.46)
s.junction(390, 81.46)
s.glabel("SPKR", 390, 77, 90)
s.wire(390, 77, 390, 81.46)
s.wire(380.89, 86.54, 390, 86.54)
s.gnd(390, 86.54, 0)
# Speaker & ext speaker jacks
jspk = s.jack_sw("JSPK", "1/4 in", 404, 84, lx=3.8, ly=-2.5)
jext = s.jack("JEXT", "1/4 in", 404, 98, lx=3.8, ly=-2.5)
s.wire(390, 81.46, jspk["tip"][0], 81.46)
s.junction(394, 81.46)
s.wire(394, 81.46, 394, 95.46)
s.wire(394, 95.46, jext["tip"][0], 95.46)
s.wire(jspk["sleeve"][0], jspk["sleeve"][1], 396, jspk["sleeve"][1])
s.gnd(396, jspk["sleeve"][1], 270)
# shorting contact: the output is shorted with no speaker plugged in
s.wire(jspk["norm"][0], jspk["norm"][1], 396, jspk["norm"][1])
s.wire(396, jspk["norm"][1], 396, jspk["sleeve"][1])
s.junction(396, jspk["sleeve"][1])
s.wire(jext["sleeve"][0], jext["sleeve"][1], 396, jext["sleeve"][1])
s.gnd(396, jext["sleeve"][1], 270)

# ============================ TREMOLO (V5, excluded) ========================
YT = 250.0
s.caption("Tremolo — V5 (12AX7), oscillator + follower into bias line (excluded)", 10, 224, 1.5)
jvib = s.jack("JVIB", "RCA", 14, YT - 12, mirror=True, lx=-8.2, ly=-2.5)
s.wire(jvib["sleeve"][0], jvib["sleeve"][1], 22, jvib["sleeve"][1])
s.gnd(22, jvib["sleeve"][1], 0)
s.wire(jvib["tip"][0], jvib["tip"][1], 28, jvib["tip"][1])
s.junction(28, jvib["tip"][1])
s.junction(28, YT)
s.sym("C", "CTO2", ".01u", 28, (jvib["tip"][1] + YT) / 2, lx=-8.6, ly=0.0)
s.wire(28, jvib["tip"][1], 28, (jvib["tip"][1] + YT) / 2 - 3.81)
s.wire(28, (jvib["tip"][1] + YT) / 2 + 3.81, 28, YT)
s.sym("R", "RTOG2", "1M", 28, YT + 3.81, lx=-8.6, ly=0.0)
s.gnd(28, YT + 7.62)

# RTOG1 1M from outer node (above CTO2.1) to V5A cathode
cl, cr = s.series_h("R", "RTOG1", "1M", 36, jvib["tip"][1] + 2.5)
s.wire(28, jvib["tip"][1], 28, jvib["tip"][1] + 2.5)
s.wire(28, jvib["tip"][1] + 2.5, cl, jvib["tip"][1] + 2.5)
s.junction(28, jvib["tip"][1] + 2.5)
s.wire(cr, jvib["tip"][1] + 2.5, 42, jvib["tip"][1] + 2.5)
s.wire(42, jvib["tip"][1] + 2.5, 42, YT + 10)
s.wire(42, YT + 10, 56, YT + 10)

# CTO1 .01u to middle node (x=48)
cl1, cr1 = s.series_h("C", "CTO1", ".01u", 38, jvib["tip"][1])
s.wire(28, jvib["tip"][1], cl1, jvib["tip"][1])
s.wire(cr1, jvib["tip"][1], 48, jvib["tip"][1])
s.junction(48, jvib["tip"][1])
# Speed 3M-RA + 100k to ground
sl, sr = s.series_h("POT", "VRSPD", "3M-RA", 60, jvib["tip"][1])
s.wire(48, jvib["tip"][1], sl, jvib["tip"][1])
# Wait: POT pin 1/3 at top/bottom when rot=0 — place vertically!
# Better: remove that series_h call above — actually let's place VRSPD cleanly.
s.items.pop()
s.items.pop()
s.wire(48, jvib["tip"][1], 68, jvib["tip"][1])
s.sym("POT", "VRSPD", "3M-RA", 68, jvib["tip"][1] + 3.81, lx=6.0, ly=-1.5)
s.wire(73.08, jvib["tip"][1] + 3.81, 76, jvib["tip"][1] + 3.81)
s.wire(76, jvib["tip"][1] + 3.81, 76, jvib["tip"][1] + 7.62)
s.wire(76, jvib["tip"][1] + 7.62, 68, jvib["tip"][1] + 7.62)
s.junction(68, jvib["tip"][1] + 7.62)
s.sym("R", "RSPD", "100k", 68, jvib["tip"][1] + 11.43, lx=2.4, ly=0.0)
s.gnd(68, jvib["tip"][1] + 15.24)

# V5A oscillator
v5a = s.triode("V5A", "12AX7", 56, YT, unit=2)
s.wire(28, YT, v5a["g"][0], YT)
s.plate_load("RTOP", "470k", v5a["p"], "B+B")
tee5 = YT - 7.62 - 3.48
s.junction(56, tee5)
s.wire(56, tee5, 48, tee5)
s.sym("C", "CTO4", ".02u", 48, (jvib["tip"][1] + tee5) / 2, lx=-8.6, ly=0.0)
s.wire(48, jvib["tip"][1], 48, (jvib["tip"][1] + tee5) / 2 - 3.81)
s.wire(48, (jvib["tip"][1] + tee5) / 2 + 3.81, 48, tee5)
# CTO3 .02u plate -> cathode
s.wire(56, tee5, 66, tee5)
s.sym("C", "CTO3", ".02u", 66, (tee5 + YT + 10) / 2, lx=2.4, ly=0.0)
s.wire(66, tee5, 66, (tee5 + YT + 10) / 2 - 3.81)
s.wire(66, (tee5 + YT + 10) / 2 + 3.81, 66, YT + 10)
s.wire(56, YT + 7.62, 56, YT + 10)
s.junction(56, YT + 10)
s.wire(56, YT + 10, 66, YT + 10)
s.shunt_rc("RTOK", "4.7k", "CTOK", "25u 25V", 56, YT + 10)

# V5B cathode-follower modulator (direct-coupled from V5A plate)
v5b = s.triode("V5B", "12AX7", 92, YT, unit=1)
s.wire(66, tee5, 76, tee5)
s.junction(66, tee5)
s.wire(76, tee5, 76, YT)
s.wire(76, YT, v5b["g"][0], YT)
s.wire(v5b["p"][0], v5b["p"][1], v5b["p"][0], v5b["p"][1] - 4)
s.glabel("B+B", v5b["p"][0], v5b["p"][1] - 4, 90)
s.wire(92, YT + 7.62, 92, YT + 10)
s.junction(92, YT + 10)
s.sym("R", "RTM1", "470k", 92, YT + 13.81, lx=-9.0, ly=0.0)
s.gnd(92, YT + 17.62)
rl, rr = s.series_h("R", "RTM2", "470k", 104, YT + 10)
s.wire(92, YT + 10, rl, YT + 10)
s.wire(rr, YT + 10, 114, YT + 10)
s.junction(114, YT + 10)
s.sym("C", "CTM1", ".1u", 114, YT + 13.81, lx=2.4, ly=0.0)
s.gnd(114, YT + 17.62)
cl, cr = s.series_h("C", "CTM2", ".1u", 124, YT + 10)
s.wire(114, YT + 10, cl, YT + 10)
s.wire(cr, YT + 10, 134, YT + 10)
# Intensity pot between LFO coupler and BIAS RAW, wiper -> BIAS
s.sym("POT", "VRINT", "250k-L", 134, YT + 13.81, lx=5.8, ly=-2.0)
s.wire(134, YT + 17.62, 134, YT + 21)
s.glabel("BIAS RAW", 134, YT + 21, 270)
s.wire(139.08, YT + 13.81, 146, YT + 13.81)
s.glabel("BIAS", 146, YT + 13.81, 0)

# ============================ POWER SUPPLY + BIAS ===========================
YPW = 248.0
s.caption("Power supply — T1 (125P26A), GZ34 (V9), choke T2 (125C1A), fixed bias", 180, 224, 1.5)
s.glabel("MAINS A", 182, YPW - 5.08, 180)
sw1l, sw1r = s.switch("SW1", "SPST", 198, YPW - 5.08, lx=-3.2, ly=-5.5)
s.wire(182, YPW - 5.08, sw1l, YPW - 5.08)
s.glabel("MAINS B", 182, YPW + 5.08, 180)
f1l, f1r = s.fuse("F1", "2 A", 198, YPW + 5.08, lx=-2.8, ly=4.5)
s.wire(182, YPW + 5.08, f1l, YPW + 5.08)

pt = s.pt("T1", "125P26A", 224, YPW, tap=True, heater_ct="internal")
s.wire(sw1r, YPW - 5.08, pt["pri1"][0], YPW - 5.08)
s.wire(f1r, YPW + 5.08, pt["pri2"][0], YPW + 5.08)
# Period ground switch + .05u 600V cap. The switch is a changeover on the cord side
# of both the AC switch and the fuse: its arm takes the cap to either mains lead.
# Drawn resting on the MAINS A contact, as the schematic page draws it.
YG = YPW + 26.0
XG = 214.08                                    # the two contacts' column
s.gnd(190, YG)
cdl, cdr = s.series_h("C", "CDEATH", ".05u 600V", 197, YG)
s.wire(190, YG, cdl, YG)
s.sym("SWITCH", "SW3", "SPDT", 209, YG, lx=-3.2, ly=-6.0)
s.wire(cdr, YG, 203.92, YG)
s.junction(188, YPW - 5.08)
s.wire(188, YPW - 5.08, 188, YG - 11)
s.wire(188, YG - 11, XG, YG - 11)
s.wire(XG, YG - 11, XG, YG)                    # upper contact
s.junction(184, YPW + 5.08)
s.wire(184, YPW + 5.08, 184, YG + 8)
s.wire(184, YG + 8, XG, YG + 8)
s.wire(XG, YG + 8, XG, YG + 4)                 # lower contact: an open end

s.wire(pt["ht_a"][0], pt["ht_a"][1], pt["ht_a"][0] + 4, pt["ht_a"][1])
s.glabel("HT_A", pt["ht_a"][0] + 4, pt["ht_a"][1], 0)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], pt["ht_ct"][0] + 4, pt["ht_ct"][1])
s.gnd(pt["ht_ct"][0] + 4, pt["ht_ct"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], pt["ht_b"][0] + 4, pt["ht_b"][1])
s.glabel("HT_B", pt["ht_b"][0] + 4, pt["ht_b"][1], 0)
s.wire(pt["tap"][0], pt["tap"][1], pt["tap"][0] + 4, pt["tap"][1])
s.glabel("BIAS TAP", pt["tap"][0] + 4, pt["tap"][1], 0)

# GZ34 rectifier (V9) + Standby switch SW2
s.glabel("HT_A", 254, YPW - 14, 90)
s.wire(254, YPW - 14, 254, YPW - 9.5)
s.diode_tube("V9A", "GZ34", 254, YPW - 1.88, lx=-11.2)
s.glabel("HT_B", 266, YPW - 14, 90)
s.wire(266, YPW - 14, 266, YPW - 9.5)
s.diode_tube("V9B", "GZ34", 266, YPW - 1.88, lx=5.8)
s.wire(254, YPW + 5.74, 254, YPW + 8)
s.wire(266, YPW + 5.74, 266, YPW + 8)
s.wire(254, YPW + 8, 274, YPW + 8)
s.junction(266, YPW + 8)
sw2l, sw2r = s.switch("SW2", "SPST", 280, YPW + 8, lx=-3.2, ly=-5.5)
s.wire(274, YPW + 8, sw2l, YPW + 8)
s.wire(sw2r, YPW + 8, 304, YPW + 8)
# Two paralleled 16u 450V reservoir cans ahead of choke
s.junction(292, YPW + 8)
s.sym("C", "CF1", "16u 450V", 292, YPW + 11.81, lx=-10.0, ly=0.0)
s.gnd(292, YPW + 15.62)
s.junction(300, YPW + 8)
s.sym("C", "CF2", "16u 450V", 300, YPW + 11.81, lx=2.2, ly=0.0)
s.gnd(300, YPW + 15.62)
s.junction(304, YPW + 8)
s.glabel("B+1", 304, YPW + 4, 90)
s.wire(304, YPW + 4, 304, YPW + 8)
# Choke T2 (125C1A) -> B+B
s.sym("CHOKE", "T2", "125C1A", 316, YPW + 8, lx=-4.0, ly=-6.4)
s.wire(304, YPW + 8, 308.38, YPW + 8)
s.wire(323.62, YPW + 8, 336, YPW + 8)
s.junction(330, YPW + 8)
s.glabel("B+B", 330, YPW + 4, 90)
s.wire(330, YPW + 4, 330, YPW + 8)
s.junction(334, YPW + 8)
s.sym("C", "CF3", "16u 450V", 334, YPW + 11.81, lx=2.2, ly=0.0)
s.gnd(334, YPW + 15.62)
# RD1 10k -> B+C
r1l, r1r = s.series_h("R", "RD1", "10k", 344, YPW + 8)
s.wire(336, YPW + 8, r1l, YPW + 8)
s.wire(r1r, YPW + 8, 360, YPW + 8)
s.junction(354, YPW + 8)
s.glabel("B+C", 354, YPW + 4, 90)
s.wire(354, YPW + 4, 354, YPW + 8)
s.junction(358, YPW + 8)
s.sym("C", "CF4", "16u 450V", 358, YPW + 11.81, lx=2.2, ly=0.0)
s.gnd(358, YPW + 15.62)
# RD2 10k 1W -> B+D
r2l, r2r = s.series_h("R", "RD2", "10k 1W", 368, YPW + 8)
s.wire(360, YPW + 8, r2l, YPW + 8)
s.wire(r2r, YPW + 8, 382, YPW + 8)
s.junction(380, YPW + 8)
s.sym("C", "CF5", "16u 450V", 380, YPW + 11.81, lx=2.2, ly=0.0)
s.gnd(380, YPW + 15.62)
s.glabel("B+D", 382, YPW + 8, 0)

# Fixed bias supply (off HT bias tap)
YBS = YPW + 28.0
s.glabel("BIAS TAP", 286, YBS, 180)
rbl, rbr = s.series_h("R", "RBIAS1", "1k 1W 5%", 298, YBS)
s.wire(286, YBS, rbl, YBS)
s.wire(rbr, YBS, 306.92, YBS)
# rot=180: K on left (toward AC tap), A on right (toward negative bias rail)
s.sym("DIODE_SS", "DBIAS", "bias rect", 312, YBS, rot=180, lx=-2.0, ly=-5.2, label_rot=0)
s.wire(317.08, YBS, 336, YBS)
s.junction(324, YBS)
s.sym("R", "RBIAS2", "33k 5%", 324, YBS + 3.81, lx=-9.8, ly=0.0)
s.gnd(324, YBS + 7.62)
s.junction(332, YBS)
s.sym("C", "CB1", "25u 50V", 332, YBS + 3.81, lx=2.4, ly=0.0)
s.gnd(332, YBS + 7.62)
s.glabel("BIAS RAW", 336, YBS, 0)

s.write(OUT)
print(f"wrote {OUT}")
