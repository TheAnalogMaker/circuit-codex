#!/usr/bin/env python3
"""Generate amps/s1483/schematic.kicad_sch from the stage-template library.

Values, reference designators, pin numbers and DC voltages per the factory
drawing "SILVERTONE MUSICAL INSTRUMENT AMPLIFIER MODEL 1483 (CH. 185.11030)"
courtesy of Sears, Roebuck & Co. (see amps/s1483/meta.yaml).

Redrawn from circuit facts — never a trace of a factory drawing.

RAILS:
  B1 = 360 V (5Y3GT filament pin 2, C16 16 uF reservoir, T1 primary centre tap)
  B2 = 345 V (C15c 20 uF, below R37 1.5 kOhm 1 W; V4/V5 6L6GC screens)
  B3 = unprinted (~276 V sim; C15b 10 uF, below R36 15 kOhm; V3 6CG7 plates)
  B4 = unprinted (~148 V sim; C15a 5 uF, below R35 68 kOhm; V1/V2 plates)

FACTORY DESIGNATORS:
  R1–R41, C1–C20 (triple filter can C15a/b/c), SW1, SW2, T1, T2, CH1.
  Unlettered sockets, open input jacks, fuse and pilot lamp take sequential
  refs V1–V6, J1a/J1b, J2a/J2b, F1 and PL1.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "s1483" / "schematic.kicad_sch"
s = Sch()


def h(lib: str, ref: str, val: str, x: float, y: float) -> tuple:
    """Horizontal series part centred at (x, y); returns (left, right) x."""
    return s.series_h(lib, ref, val, x, y)


def channel(
    y: float,
    name: str,
    jrefs: tuple[str, str],
    vref: str,
    unit: int,
    rj: tuple[str, str],
    rleak: str,
    rk: str,
    ck: str,
    rl: str,
    cc: str,
    rs1: str,
    rs2: str,
    ct1: str,
    ct2: str,
    vtreb: str,
    cb1: str,
    cb2: str,
    vbass: str,
    rfoot: str,
    vvol: str,
    rmix: str,
    mixx: float,
) -> float:
    """Draw one preamp channel from open two-contact input jacks through V1,
    per-channel Treble/Bass/Volume network and 330 kOhm mixing resistor into
    the vertical mixer bus at `mixx`. Returns the y coordinate on `mixx`."""
    jx = 14.0
    gb = 50.0
    xv1 = 68.0
    tee = y - 12.0

    # ---- open two-contact input jacks (no switch contacts on factory sheet) -
    ja = s.jack(jrefs[0], f"{name} in 1", jx, y - 7.46, mirror=True, lx=-9.5, ly=-6.6)
    jb = s.jack(jrefs[1], f"{name} in 2", jx, y + 12.54, mirror=True, lx=-9.5, ly=-6.6)
    yt_a, yt_b = ja["tip"][1], jb["tip"][1]      # y - 10, y + 10
    for j in (ja, jb):
        sx, sy = j["sleeve"]
        s.wire(sx, sy, 24, sy)
        s.gnd(24, sy, 0)

    l, r = h("R", rj[0], "68k", 36, yt_a)
    s.wire(ja["tip"][0], yt_a, l, yt_a)
    s.wire(r, yt_a, gb, yt_a)
    l, r = h("R", rj[1], "68k", 36, yt_b)
    s.wire(jb["tip"][0], yt_b, l, yt_b)
    s.wire(r, yt_b, gb, yt_b)

    s.wire(gb, yt_a, gb, yt_b)
    s.junction(gb, y)
    s.junction(gb, yt_b)
    s.sym("R", rleak, "1M", gb, yt_b + 3.81, lx=-9.4, ly=-0.8)
    s.gnd(gb, yt_b + 7.62)

    # ---- V1 triode ----------------------------------------------------------
    t = s.triode(vref, "12AX7", xv1, y, unit=unit)
    s.wire(gb, y, t["g"][0], y)
    s.wire(xv1, t["p"][1], xv1, tee)
    s.junction(xv1, tee)
    s.sym("R", rl, "100k", xv1, tee - 3.81, lx=-10.2, ly=-0.8)
    s.wire(xv1, tee - 7.62, xv1, tee - 11)
    s.glabel("B4", xv1, tee - 11, 90)

    ky = y + 10.0
    s.wire(xv1, t["k"][1], xv1, ky)
    s.shunt_rc(rk, "2.2k", ck, "25u 25V", xv1, ky, dx=10.16)

    # ---- plate coupler -> two-pole treble-cut section -----------------------
    xin = 100.0
    xmr = 124.0
    xmid = 148.0
    l, r = h("C", cc, ".02u", 86, tee)
    s.wire(xv1, tee, l, tee)
    s.wire(r, tee, xin, tee)
    s.junction(xin, tee)

    l, r = h("R", rs1, "220k", 112, tee)
    s.wire(xin, tee, l, tee)
    s.wire(r, tee, xmr, tee)
    s.junction(xmr, tee)

    l, r = h("R", rs2, "220k", 136, tee)
    s.wire(xmr, tee, l, tee)
    s.wire(r, tee, xmid, tee)
    s.junction(xmid, tee)

    # Shunt treble capacitors C5/C6 (or C3/C4) into 1 MOhm TREBLE rheostat
    s.wire(xin, tee, xin, tee + 4)
    s.sym("C", ct1, ".0022u", xin, tee + 7.81, lx=-11.2, ly=-0.8)
    s.wire(xmr, tee, xmr, tee + 4)
    s.sym("C", ct2, ".0022u", xmr, tee + 7.81, lx=2.6, ly=-0.8)
    y_tie = tee + 14.0
    s.wire(xin, tee + 11.62, xin, y_tie)
    s.wire(xmr, tee + 11.62, xmr, y_tie)
    s.wire(xin, y_tie, xmr, y_tie)

    # TREBLE rheostat (pin 1 open per factory sheet, wiper on tie bar, pin 3 GND)
    xtrb = 112.0
    ytrb = tee + 24.0
    s.sym("POT", vtreb, "1M treb", xtrb, ytrb, lx=-15.5, ly=-1.0)
    s.wire(xmr, y_tie, xmr, ytrb)
    s.junction(xmr, y_tie)
    s.wire(xtrb + 5.08, ytrb, xmr, ytrb)
    s.gnd(xtrb, ytrb + 3.81)

    # ---- bridged-capacitor Bass divider -------------------------------------
    xout = 176.0
    l, r = h("C", cb1, ".0015u", 162, tee)
    s.wire(xmid, tee, l, tee)
    s.wire(r, tee, xout, tee)
    s.junction(xout, tee)

    ybass = tee + 14.0
    s.wire(xmid, tee, xmid, ybass - 3.81)
    s.sym("POT", vbass, "1M bass", xmid, ybass, lx=-15.8, ly=-1.0)
    # Wiper -> xout bus
    s.wire(xmid + 5.08, ybass, xout, ybass)
    s.junction(xout, ybass)
    s.wire(xout, tee, xout, ybass)

    # C10 / C12 (.006u) from xout down to bass foot bus (ybf)
    s.wire(xout, ybass, xout, ybass + 4)
    s.sym("C", cb2, ".006u", xout, ybass + 7.81, lx=2.6, ly=-0.8)
    ybf = ybass + 14.0
    s.wire(xout, ybass + 11.62, xout, ybf)
    s.wire(xmid, ybass + 3.81, xmid, ybf)
    s.wire(xmid, ybf, xout, ybf)
    s.junction(xmid, ybf)
    s.sym("R", rfoot, "100k", xmid, ybf + 3.81, lx=-10.2, ly=-0.8)
    s.gnd(xmid, ybf + 7.62)

    # ---- Volume control & 330 kOhm mixing resistor --------------------------
    xvol = 200.0
    yvol = tee + 12.0
    s.wire(xout, tee, xvol, tee)
    s.wire(xvol, tee, xvol, yvol - 3.81)
    s.sym("POT", vvol, "1M vol", xvol, yvol, lx=-13.8, ly=-1.0)
    s.gnd(xvol, yvol + 3.81)

    lm, rm = h("R", rmix, "330k", xvol + 14.0, yvol)
    s.wire(xvol + 5.08, yvol, lm, yvol)
    s.wire(rm, yvol, mixx, yvol)
    return yvol


# ============================ CHANNELS 1 & 2 ================================
MIXX = 228.0
s.caption(
    "Channel One — open two-contact inputs, V1A (pins 6/7/8), passive Treble/Bass/Volume, 330 kOhm mix",
    8, 18, 1.5,
)
ymix1 = channel(
    56.0, "CH1", ("J1a", "J1b"), "V1A", 1, ("R1", "R2"), "R5", "R7", "C1",
    "R10", "C7", "R13", "R14", "C5", "C6", "R15", "C9", "C10", "R22", "R21",
    "R26", "R28", MIXX,
)

s.caption(
    "Channel Two — open two-contact inputs, V1B (pins 1/2/3), identical Treble/Bass/Volume, 330 kOhm mix",
    8, 114, 1.5,
)
ymix2 = channel(
    152.0, "CH2", ("J2a", "J2b"), "V1B", 2, ("R3", "R4"), "R6", "R8", "C20",
    "R11", "C2", "R17", "R18", "C3", "C4", "R16", "C11", "C12", "R19", "R20",
    "R27", "R29", MIXX,
)

# ============================ MIXER (V2A) & CATHODYNE (V2B) =================
YV2 = 86.0
s.caption(
    "V2 (12AX7) — mixer amp V2A (pins 6/7/8, unbypassed 2.2 kOhm) and cathodyne PI V2B (pins 1/2/3, 68 kOhm split load)",
    236, 18, 1.5,
)
s.wire(MIXX, ymix1, MIXX, ymix2)
s.junction(MIXX, YV2)

XV2A = 248.0
v2a = s.triode("V2A", "12AX7", XV2A, YV2, unit=1)
s.wire(MIXX, YV2, v2a["g"][0], YV2)
TEE2A = 68.0
s.wire(XV2A, v2a["p"][1], XV2A, TEE2A)
s.junction(XV2A, TEE2A)
s.sym("R", "R9", "68k", XV2A, TEE2A - 3.81, lx=-9.4, ly=-0.8)
s.wire(XV2A, TEE2A - 7.62, XV2A, TEE2A - 11)
s.glabel("B4", XV2A, TEE2A - 11, 90)
s.wire(XV2A, v2a["k"][1], XV2A, YV2 + 10)
s.sym("R", "R41", "2.2k", XV2A, YV2 + 13.81, lx=2.6, ly=-0.8)
s.gnd(XV2A, YV2 + 17.62)

# C8 (.01u) -> V2B cathodyne (pins 1/2/3 = unit 2)
XG2B = 278.0
XV2B = 298.0
YTAP = 114.0
l, r = h("C", "C8", ".01u", 264, TEE2A)
s.wire(XV2A, TEE2A, l, TEE2A)
s.wire(r, TEE2A, XG2B, TEE2A)
s.wire(XG2B, TEE2A, XG2B, YTAP)
s.junction(XG2B, YV2)

v2b = s.triode("V2B", "12AX7", XV2B, YV2, unit=2)
s.wire(XG2B, YV2, v2b["g"][0], YV2)
s.wire(XV2B, v2b["p"][1], XV2B, TEE2A)
s.junction(XV2B, TEE2A)
s.sym("R", "R25", "68k", XV2B, TEE2A - 3.81, lx=-9.4, ly=-0.8)
s.wire(XV2B, TEE2A - 7.62, XV2B, TEE2A - 11)
s.glabel("B4", XV2B, TEE2A - 11, 90)

# Cathodyne cathode: R24 (2.2k) -> K2BTAP (YTAP) -> R23 (68k) -> GND; R12 (1M) grid return
s.wire(XV2B, v2b["k"][1], XV2B, YV2 + 11)
s.sym("R", "R24", "2.2k", XV2B, YV2 + 14.81, lx=2.6, ly=-0.8)
s.wire(XV2B, YV2 + 18.62, XV2B, YTAP)
s.junction(XV2B, YTAP)
l, r = h("R", "R12", "1M", 288, YTAP)
s.wire(XG2B, YTAP, l, YTAP)
s.wire(r, YTAP, XV2B, YTAP)
s.wire(XV2B, YTAP, XV2B, YTAP + 4)
s.sym("R", "R23", "68k", XV2B, YTAP + 7.81, lx=-9.4, ly=-0.8)
s.gnd(XV2B, YTAP + 11.62)

# ============================ PUSH-PULL DRIVER (V3 6CG7) ====================
XV3 = 348.0
Y3A = 68.0
Y3B = 140.0
XG3 = 330.0
s.caption(
    "V3 (6FQ7/6CG7) — balanced push-pull driver (V3A pins 1/2/3, V3B pins 6/7/8) on shared R32 (2.2 kOhm)",
    322, 34, 1.5,
)
# Upper half V3A (pins 1/2/3 = unit 2) fed from V2B plate via C13 (.01u)
l, r = h("C", "C13", ".01u", 316, TEE2A)
s.wire(XV2B, TEE2A, l, TEE2A)
s.wire(r, TEE2A, XG3, Y3A)
s.junction(XG3, Y3A)
s.sym("R", "R30", "1M", XG3, Y3A + 5.81, lx=-9.4, ly=-0.8)
s.wire(XG3, Y3A, XG3, Y3A + 2)
s.gnd(XG3, Y3A + 9.62)

v3a = s.triode("V3A", "6CG7", XV3, Y3A, unit=2)
s.wire(XG3, Y3A, v3a["g"][0], Y3A)
P3A_Y = 54.0
s.wire(XV3, v3a["p"][1], XV3, P3A_Y)
s.junction(XV3, P3A_Y)
s.sym("R", "R33", "100k", XV3, P3A_Y - 3.81, lx=-10.2, ly=-0.8)
s.wire(XV3, P3A_Y - 7.62, XV3, P3A_Y - 11)
s.glabel("B3", XV3, P3A_Y - 11, 90)
s.wire(XV3, v3a["k"][1], XV3, Y3A + 12)
s.glabel("K3", XV3, Y3A + 12, 270)

# Lower half V3B (pins 6/7/8 = unit 1) fed from K2BTAP via C14 (.01u)
l, r = h("C", "C14", ".01u", 316, YTAP)
s.wire(XV2B, YTAP, l, YTAP)
s.wire(r, YTAP, XG3, YTAP)
s.wire(XG3, YTAP, XG3, Y3B)
s.junction(XG3, Y3B)
s.sym("R", "R31", "1M", XG3, Y3B + 5.81, lx=-9.4, ly=-0.8)
s.wire(XG3, Y3B, XG3, Y3B + 2)
s.gnd(XG3, Y3B + 9.62)

v3b = s.triode("V3B", "6CG7", XV3, Y3B, unit=1)
s.wire(XG3, Y3B, v3b["g"][0], Y3B)
P3B_Y = 126.0
s.wire(XV3, v3b["p"][1], XV3, P3B_Y)
s.junction(XV3, P3B_Y)
s.sym("R", "R34", "100k", XV3, P3B_Y - 3.81, lx=-10.2, ly=-0.8)
s.wire(XV3, P3B_Y - 7.62, XV3, P3B_Y - 11)
s.glabel("B3", XV3, P3B_Y - 11, 90)
s.wire(XV3, v3b["k"][1], XV3, Y3B + 12)
s.junction(XV3, Y3B + 12)
s.wire(XV3 - 10, Y3B + 12, XV3, Y3B + 12)
s.glabel("K3", XV3 - 10, Y3B + 12, 180)
s.sym("R", "R32", "2.2k", XV3, Y3B + 15.81, lx=2.6, ly=-0.8)
s.gnd(XV3, Y3B + 19.62)

# ============================ OUTPUT STAGE (V4/V5 6L6GC, SW2, T1, CH1) ======
s.caption(
    "Output stage — grid-mute switch SW2, V4/V5 (6L6GC) on unbypassed R40 (270 Ohm 5 W), T1 (230+230 Ohm) and shunt choke CH1",
    414, 18, 1.5,
)
G4_Y = P3A_Y
G5_Y = P3B_Y
XOUTT = 432.0
v4 = s.pentode("V4", "6L6GC", XOUTT, G4_Y)
v5 = s.pentode("V5", "6L6GC", XOUTT, G5_Y)

l, r = h("C", "C17", ".01u", 368, G4_Y)
s.wire(XV3, G4_Y, l, G4_Y)
s.wire(r, G4_Y, v4["g1"][0], G4_Y)

l, r = h("C", "C18", ".01u", 368, G5_Y)
s.wire(XV3, G5_Y, l, G5_Y)
s.wire(r, G5_Y, v5["g1"][0], G5_Y)

# SW2 mute/standby switch bridging V4 and V5 grids
XSW2 = 382.0
YMID_O = 90.0
s.sym("SWITCH", "SW2", "mute/stby", XSW2, YMID_O, rot=90, lx=-14.0, ly=-1.8, label_rot=0)
s.junction(XSW2, G4_Y)
s.junction(XSW2, G5_Y)
s.wire(XSW2, G4_Y, XSW2, YMID_O - 5.08)
s.wire(XSW2, YMID_O + 5.08, XSW2, G5_Y)

# Grid leaks R38 (560k) and R39 (560k) meeting at grounded midpoint
XGL = 400.0
s.junction(XGL, G4_Y)
s.junction(XGL, G5_Y)
s.wire(XGL, G4_Y, XGL, 66.19)
s.sym("R", "R38", "560k", XGL, 70.0, lx=2.6, ly=-0.8)
s.wire(XGL, 73.81, XGL, YMID_O)
s.wire(XGL, YMID_O, XGL, 106.19)
s.sym("R", "R39", "560k", XGL, 110.0, lx=2.6, ly=-0.8)
s.wire(XGL, 113.81, XGL, G5_Y)
s.junction(XGL, YMID_O)
s.wire(XGL, YMID_O, XGL + 8, YMID_O)
s.gnd(XGL + 8, YMID_O, 0)

# Screens directly on B2 (345 V)
s.wire(v4["g2"][0], v4["g2"][1], XOUTT + 16, v4["g2"][1])
s.glabel("B2", XOUTT + 16, v4["g2"][1], 0)
s.wire(v5["g2"][0], v5["g2"][1], XOUTT + 16, v5["g2"][1])
s.glabel("B2", XOUTT + 16, v5["g2"][1], 0)

# Shared unbypassed cathode resistor R40 (270 Ohm 5 W)
s.wire(XOUTT, v4["k"][1], XOUTT, G4_Y + 13)
s.glabel("KOUT", XOUTT, G4_Y + 13, 270)
s.wire(XOUTT, v5["k"][1], XOUTT, G5_Y + 14)
s.junction(XOUTT, G5_Y + 14)
s.wire(XOUTT - 12, G5_Y + 14, XOUTT, G5_Y + 14)
s.glabel("KOUT", XOUTT - 12, G5_Y + 14, 180)
s.sym("R", "R40", "270 5W", XOUTT, G5_Y + 17.81, lx=2.6, ly=-0.8)
s.gnd(XOUTT, G5_Y + 21.62)

# Output transformer T1 (230+230 Ohm primary, 8 Ohm secondary) & shunt choke CH1
XOT = 492.0
ot = s.ot_pp("T1", "DCR 230+230", XOT, YMID_O, lx=-7.0, ly=-13.2)
XOP = 470.0
s.wire(XOUTT, v4["p"][1], XOUTT, 38)
s.wire(XOUTT, 38, XOP, 38)
s.wire(XOP, 38, XOP, ot["pri_a"][1])
s.wire(XOP, ot["pri_a"][1], ot["pri_a"][0], ot["pri_a"][1])

s.wire(XOUTT, v5["p"][1], XOUTT, 110)
s.wire(XOUTT, 110, XOP, 110)
s.wire(XOP, 110, XOP, ot["pri_b"][1])
s.wire(XOP, ot["pri_b"][1], ot["pri_b"][0], ot["pri_b"][1])

s.wire(ot["ct"][0], ot["ct"][1], XOP + 4, ot["ct"][1])
s.glabel("B1", XOP + 4, ot["ct"][1], 180)

# T1 secondary (V.C. 8 Ohm) + parallel shunt choke CH1
sec_hy = ot["sec_h"][1]
sec_cy = ot["sec_c"][1]
s.wire(ot["sec_h"][0], sec_hy, 536, sec_hy)
s.glabel("SPK+", 536, sec_hy, 0)
s.text("V.C. 8 Ohm", 522, sec_hy - 6.0, 1.2)

# Grounded lower secondary lead drops cleanly left of CH1
s.wire(ot["sec_c"][0], sec_cy, 508, sec_cy)
s.wire(508, sec_cy, 508, 120)
s.junction(508, 120)
s.gnd(508, 120)

# Vertical shunt choke CH1 across secondary (SPK+ to grounded return)
XCH = 522.0
YCH = 104.0
s.sym("CHOKE", "CH1", "choke", XCH, YCH, rot=90, lx=4.0, ly=-2.4, label_rot=0)
s.junction(XCH, sec_hy)
s.wire(XCH, sec_hy, XCH, YCH - 7.62)
s.wire(XCH, YCH + 7.62, XCH, 120)
s.wire(508, 120, XCH, 120)

# ============================ POWER SUPPLY & MAINS ==========================
YP = 240.0
s.caption(
    "Power supply — T2 (117 VAC 60 Hz 95 W; 360-0-360 VAC), SW1, 2 A fuse F1, C19 (.05 uF), "
    "V6 (5Y3GT) and filter chain C16 / C15c / C15b / C15a",
    20, 206, 1.5,
)
XPT = 112.0
pt = s.pt("T2", "360-0-360 V", XPT, YP, lx=-7.0, ly=-13.2, heater_ct="internal")
s.text("6.3 V (CT gnd)", 114, YP + 16.5, 1.1)

# Mains upper leg: AC_L -> F1 (2A) -> C19 (.05u to chassis) -> T2.pri1
f1l, f1r = s.fuse("F1", "2A", 64, pt["pri1"][1], lx=-3.2, ly=-5.8)
s.wire(44, pt["pri1"][1], f1l, pt["pri1"][1])
s.glabel("AC_L", 44, pt["pri1"][1], 180)
s.wire(f1r, pt["pri1"][1], pt["pri1"][0], pt["pri1"][1])

# C19 (.05u) line-to-chassis cap from transformer side of F1 upward to GND
XC19 = 84.0
s.junction(XC19, pt["pri1"][1])
s.sym("C", "C19", ".05u", XC19, pt["pri1"][1] - 7.62, lx=-9.8, ly=-0.8)
s.wire(XC19, pt["pri1"][1], XC19, pt["pri1"][1] - 3.81)
s.gnd(XC19, pt["pri1"][1] - 11.43, 90)

# Mains lower leg: AC_N -> SW1 -> T2.pri2
sw1l, sw1r = s.switch("SW1", "AC power", 64, pt["pri2"][1], lx=-4.8, ly=5.2)
s.wire(44, pt["pri2"][1], sw1l, pt["pri2"][1])
s.glabel("AC_N", 44, pt["pri2"][1], 180)
s.wire(sw1r, pt["pri2"][1], pt["pri2"][0], pt["pri2"][1])

# HT secondary -> 5Y3GT (V6A pin 4 = unit 2, V6B pin 6 = unit 1)
s.wire(pt["ht_a"][0], pt["ht_a"][1], 132, pt["ht_a"][1])
s.glabel("HT_A", 132, pt["ht_a"][1], 0)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], 132, pt["ht_ct"][1])
s.gnd(132, pt["ht_ct"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], 132, pt["ht_b"][1])
s.glabel("HT_B", 132, pt["ht_b"][1], 0)

XV6A, XV6B = 166.0, 184.0
s.glabel("HT_A", XV6A, YP - 18, 90)
s.wire(XV6A, YP - 18, XV6A, YP - 7.62)
s.diode_tube("V6A", "5Y3GT", XV6A, YP, lx=-14.0, unit=2)
s.glabel("HT_B", XV6B, YP - 18, 90)
s.wire(XV6B, YP - 18, XV6B, YP - 7.62)
s.diode_tube("V6B", "5Y3GT", XV6B, YP, lx=6.2, unit=1)

# Rectifier cathode junction -> filter ladder
s.wire(XV6A, YP + 7.62, XV6A, YP + 16)
s.wire(XV6B, YP + 7.62, XV6B, YP + 16)
s.wire(XV6A, YP + 16, XV6B, YP + 16)
XRECT = 175.0
YRAIL = YP + 26.0
s.junction(XRECT, YP + 16)
s.wire(XRECT, YP + 16, XRECT, YRAIL)
s.wire(XRECT, YRAIL, 206, YRAIL)

# B1 (C16 16u 450V) -> R37 (1.5k 1W) -> B2 (C15c 20u 450V)
# -> R36 (15k) -> B3 (C15b 10u 450V) -> R35 (68k) -> B4 (C15a 5u 450V)
XB1, XB2, XB3, XB4 = 206.0, 248.0, 290.0, 332.0
for xb, cref, cval, rname in (
    (XB1, "C16", "16u 450V", "B1"),
    (XB2, "C15c", "20u 450V", "B2"),
    (XB3, "C15b", "10u 450V", "B3"),
    (XB4, "C15a", "5u 450V", "B4"),
):
    s.junction(xb, YRAIL)
    s.sym("C", cref, cval, xb, YRAIL + 5.81, lx=2.6, ly=-0.8)
    s.wire(xb, YRAIL, xb, YRAIL + 2)
    s.gnd(xb, YRAIL + 9.62)
    s.wire(xb, YRAIL, xb, YRAIL - 8)
    s.glabel(rname, xb, YRAIL - 8, 90)

l, r = h("R", "R37", "1.5k 1W", 227, YRAIL)
s.wire(XB1, YRAIL, l, YRAIL)
s.wire(r, YRAIL, XB2, YRAIL)

l, r = h("R", "R36", "15k", 269, YRAIL)
s.wire(XB2, YRAIL, l, YRAIL)
s.wire(r, YRAIL, XB3, YRAIL)

l, r = h("R", "R35", "68k", 311, YRAIL)
s.wire(XB3, YRAIL, l, YRAIL)
s.wire(r, YRAIL, XB4, YRAIL)

# Pilot lamp PL1 (#147) across 6.3 V heater bus
s.caption(
    "Heaters — 6.3 V CT grounded: V1/V2 (12AX7), V3 (6CG7), V4/V5 (6L6GC) & PL1 #147",
    378, 220, 1.4,
)
XPL = 406.0
YPL = 248.0
s.glabel("HTR A", XPL, YPL - 12, 90)
s.wire(XPL, YPL - 12, XPL, YPL - 5.08)
s.lamp("PL1", "#147", XPL, YPL)
s.wire(XPL, YPL + 5.08, XPL, YPL + 12)
s.glabel("HTR B", XPL, YPL + 12, 270)

# ============================ NOTES BAND ====================================
s.note(
    "Source: Sears, Roebuck & Co. schematic 'SILVERTONE MUSICAL INSTRUMENT AMPLIFIER MODEL 1483 (CH. 185.11030)' "
    "(no date, resistor tolerances, potentiometer tapers, film-capacitor voltage ratings or output-power rating printed; "
    "mains rating 117 VAC 60 Hz 95 W 0.95 A). Factory sequential refs R1-R41, C1-C20 (triple filter can C15a/b/c), "
    "SW1, SW2, T1, T2 and CH1 are preserved; unlettered sockets, open input jacks, fuse and pilot lamp take V1-V6, "
    "J1a/J1b, J2a/J2b, F1 and PL1."
)
s.note(
    "Rails: B1 = 360 V (taken from 5Y3GT filament pin 2; the 5 V filament winding is not drawn here; C16 16 uF reservoir and T1 centre tap; 6L6GC plates printed 350 V across "
    "230 Ohm winding resistance per half-primary), B2 = 345 V (C15c 20 uF and 6L6GC screens), B3 (C15b 10 uF, unprinted, V3 6CG7 plates), "
    "B4 (C15a 5 uF, unprinted, V1/V2 plates). R15 and R16 (Treble rheostats) leave pin 1 bare per the factory drawing."
)
s.note(
    "Controls: the drawing marks no rotation; clockwise (pin 1) on every control is our reading. "
    "C19 (0.05 uF line-to-chassis cap) is period practice and is never fitted in a modern three-wire build."
)
s.note(
    "Output stage: V4/V5 (6L6GC) share unbypassed R40 (270 Ohm, printed 29 V; rating looks like 'SW', read as 5 W) with no negative feedback. "
    "SW2 (our name: mute/standby) shorts the two output grids together to mute push-pull drive while leaving DC voltages up. Shunt choke CH1 "
    "sits directly across T1's 8 Ohm secondary with neither inductance nor DC resistance printed. T2's second 70 Ohm "
    "winding-resistance label is lettered beside the 5 V winding; reading it as the lower 360 V half is ours. Redrawn from facts."
)

s.write(OUT)
print(f"wrote {OUT}")
