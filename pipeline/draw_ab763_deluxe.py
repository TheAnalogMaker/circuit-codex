#!/usr/bin/env python3
"""Generate amps/ab763-deluxe/schematic.kicad_sch from the stage-template library.

Values per the Fender "Deluxe-Amp AB763" (C-FD) schematic and layout (see
amps/ab763-deluxe/meta.yaml). One connected circuit, read left to right:
Normal and Vibrato channels run into the mixer node; the long-tailed-pair
phase inverter (82k / 100k plate loads, 22k tail), the 6V6GT pair (with 1.5k
socket grid stoppers), the output transformer and both speaker jacks follow
to the right. The tremolo oscillator, lamp driver (grid tapped from the outer
phase-shift ladder node, 100k cathode), pedal jack and optocoupler sit under
the Vibrato row and rise to the Vibrato output junction. The power supply
(with mains switch, 1 A slow-blow fuse, two-position SPDT ground switch +
0.047 uF cap, standby switch, choke and pilot lamp) and the fixed-bias supply
run along the bottom.

Redrawn from circuit facts — never a trace of a factory drawing. Rails:
  B+1 = +420 V after the standby switch / OT centre tap (+410 V at 6V6GT plates)
  B+2 = +410 V, node [A] (post-choke: 6V6GT screens and tremolo)
  B+3 = +340 V (phase-inverter plates)
  B+4 = +230 V, node [B] (all four 7025 plate loads)
  -35 V = fixed-bias adjust wiper; raw bias rail prints -55 V.

Shared cathode network [C] (one 820 Ohm / 25 uF carrying Normal V1B and Vibrato
V2B) is drawn once at V2B with a lead from V1B. Valve sections follow the C-FD
layout page: on V1, V2, V3 and V4 pins 1-2-3 are unit 2 (input / oscillator /
hot half) and pins 6-7-8 are unit 1 (second stage / lamp driver / cold half).
Rectifier GZ34 plates follow C-FD: upper HT half to V7A (pin 4, unit 1),
lower HT half to V7B (pin 6, unit 2).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "ab763-deluxe" / "schematic.kicad_sch"
s = Sch()

TEE = 12.62      # valve centre -> plate tee
RAIL = 10.5      # plate tee -> rail line
KDROP = 11.5     # valve centre -> cathode network
CDX = 11.0       # cathode resistor -> bypass capacitor


def run(*pts):
    """One lead through the given corners."""
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        s.wire(x1, y1, x2, y2)


def stage(ref, val, x, y, load, loadval, rail_y, unit=None):
    """Upright triode with its plate load standing up to a drawn rail line."""
    t = s.triode(ref, val, x, y, unit=unit)
    tee = y - TEE
    run(t["p"], (x, tee))
    s.junction(x, tee)
    s.sym("R", load, loadval, x, tee - 3.81)
    run((x, tee - 7.62), (x, rail_y))
    return t


def cathode_rc(rref, rval, cref, cval, x, y):
    top = y + KDROP
    run((x, y + 7.62), (x, top), (x + CDX, top))
    s.sym("R", rref, rval, x, top + 3.81, lx=2.0, ly=-1.2)
    s.sym("C", cref, cval, x + CDX, top + 3.81, lx=2.8, ly=-1.2)
    run((x, top + 7.62), (x + CDX, top + 7.62))
    s.gnd(x, top + 7.62)


def upended(lib, ref, val, x, y, **kw):
    """A standing part whose pin 1 is at the foot (mirrored, not rotated 180)."""
    s.sym(lib, ref, val, x, y, mirror="x", **kw)


def reversed_h(lib, ref, val, x, y):
    """Horizontal series part with pin 1 on the right."""
    s.sym(lib, ref, val, x, y, rot=270, lx=-3.2, ly=-6.2 if lib == "C" else -6.0)


# ============================ NOTES ==================================
s.note('Not drawn: the 5 V rectifier filament winding, the 6.3 V heater winding (centre tap grounded) and tube heaters, the unswitched rear AC outlet across MAINS A / MAINS B ahead of SW1 and F1, and the loudspeaker. Jacks are drawn with nothing plugged in.')
s.note('Rails: B+1 +420 V after SW2 / OT centre tap (+410 V at both 6V6GT plates) · B+2 +410 V node [A] (screens, tremolo) · B+3 +340 V (PI) · B+4 +230 V node [B] (preamp) · bias -35 V at VRBIAS wiper (raw -55 V at CB1).')
s.note('V1B and V2B share one 820 Ohm / 25 uF cathode network (boxed [C]), drawn under Normal on the schematic and beside Vibrato on the layout; drawn at V2B here. Bass pots VRBN and VRBV follow the layout page (CW lug bare); the schematic draws a two-terminal variable resistor. Tremolo (V3) is excluded from the DC netlist.')

# ============================ THE TWO CHANNELS =======================
YN = 44           # Normal row
YV = 104          # Vibrato row
XA = 62           # input stages
XB = 148          # second stages


def channel(y, sfx, j1, j2, jlabel, va, vb, rleak, load1, load2, rk, ck, bright=None):
    """Two switched input jacks -> first 7025 -> two-knob stack -> volume -> second 7025."""
    t = y - TEE
    rail = t - RAIL
    gb = 49.0

    # Input jacks: jack 2 on top, jack 1 below; jack 2's shunt contact ties to
    # jack 1's tip, jack 1's shunt contact goes to ground, 1M leak at jack 1 tip.
    ja = s.jack_sw(j2, f"{jlabel} 2", 14, y - 6.54, mirror=True, lx=-8.5, ly=-7.0)
    jb = s.jack_sw(j1, f"{jlabel} 1", 14, y + 6.54, mirror=True, lx=-8.5, ly=-7.0)
    for j in (ja, jb):
        sx, sy = j["sleeve"]
        run((sx, sy), (22, sy), (22, sy + 2.5))
        s.gnd(22, sy + 2.5)
    for j, ref in ((ja, "R2" + sfx), (jb, "R1" + sfx)):
        ty = j["tip"][1]
        run(j["tip"], (27, ty))
        l, rr = s.series_h("R", ref, "68k", 36, ty)
        run((27, ty), (l, ty))
        run((rr, ty), (gb, ty), (gb, y))
    y1 = jb["tip"][1]
    s.junction(27, y1)
    s.sym("R", rleak, "1M", 27, y1 + 3.81, lx=2.4, ly=0.0)
    s.gnd(27, y1 + 7.62)
    # Normalling contacts: jack 2 -> jack 1 tip; jack 1 -> ground
    nx, ny = ja["norm"]
    run((nx, ny), (27, ny), (27, y1))
    nx, ny = jb["norm"]
    run((nx, ny), (22, ny), (22, jb["sleeve"][1]))
    s.junction(22, jb["sleeve"][1])
    s.junction(gb, y)

    a = stage(va, "7025", XA, y, load1, "100k", rail, unit=2)
    run((gb, y), a["g"])
    cathode_rc(rk, "1.5k", ck, "25u", XA, y)

    # Two-knob blackface tone stack (0.047 uF mid-leg cap on AB763 C-FD).
    # Bass pot wired lug-for-lug as the layout page wires it: wiper on the
    # 0.1 uF / Treble CCW node, pin 3 (CCW) on the 0.047 uF / 6.8k foot,
    # pin 1 (CW) bare (waived in sch_open_pins.yaml).
    N = sfx.upper()
    xa, xc, xp, xv = 84, 93, 105, 123
    run((XA, t), (xc - 3.81, t))
    s.junction(xa, t)
    s.series_h("C", "CT" + N, "250p", xc, t)
    run((xc + 3.81, t), (xp, t), (xp, t + 2.19))
    s.sym("POT", "VRT" + N, "250k-A treb", xp, t + 6, lx=2.2, ly=-5.9)
    # Slope resistor
    s.sym("R", "RS" + N, "100k", xa, t + 6, lx=-7.4, ly=-1.2)
    run((xa, t), (xa, t + 2.19))
    run((xa, t + 9.81), (xa, t + 26), (xc - 3.81, t + 26))
    s.junction(xa, t + 12)
    # 0.1 uF bass cap -> Treble CCW + Bass wiper (pin 2); Bass pin 1 (CW) bare
    s.series_h("C", "CB" + N, ".1u", xc, t + 12)
    run((xa, t + 12), (xc - 3.81, t + 12))
    run((xc + 3.81, t + 12), (xp, t + 12))
    run((xp, t + 9.81), (xp, t + 12))
    s.junction(xp, t + 12)
    s.sym("POT", "VRB" + N, "250k-A bass", xp, t + 20, lx=2.6, ly=3.6)
    run((xp + 5.08, t + 20), (xp + 8, t + 20), (xp + 8, t + 12), (xp, t + 12))
    # 0.047 uF mid-leg cap -> Bass pin 3 (CCW) + 6.8k to ground
    s.series_h("C", "CB" + N + "2", ".047u", xc, t + 26)
    run((xc + 3.81, t + 26), (xp, t + 26))
    run((xp, t + 23.81), (xp, t + 26.69))
    s.junction(xp, t + 26)
    s.sym("R", "RSL" + N, "6.8k", xp, t + 30.5, ly=-0.6)
    s.gnd(xp, t + 34.31)

    # Treble wiper -> Volume top; Volume wiper -> second-stage grid
    run((xp + 5.08, t + 6), (xv, t + 6), (xv, y - 3.81))
    s.sym("POT", "VRV" + N, "1M-A vol", xv, y, lx=2.4, ly=3.6)
    s.gnd(xv, y + 3.81)
    b = stage(vb, "7025", XB, y, load2, "100k", rail, unit=1)
    run((xv + 5.08, y), b["g"])
    if bright:                    # 47 pF across Vibrato VOLUME pot (top to wiper)
        s.junction(xv, t + 6)
        s.series_h("C", bright, "47p", xv + 5, t + 6)
        run((xv, t + 6), (xv + 1.19, t + 6))
        run((xv + 8.81, t + 6), (xv + 10.0, t + 6), (xv + 10.0, y))
        s.junction(xv + 10.0, y)
    return t, rail


s.text("Normal channel", 4.5, YN - 17, 1.6)
TN, RN = channel(YN, "n", "JN1", "JN2", "Norm", "V1A", "V1B", "RGN1", "RLN1", "RLN2",
                 "RKN1", "CKN1")
s.text("Vibrato channel", 4.5, YV - 17, 1.6)
TV, RV = channel(YV, "v", "JV1", "JV2", "Vib", "V2A", "V2B", "RGV1", "RLV1", "RLV2",
                 "RKV1", "CKV1", bright="CBRV")

# B+4 (node [B], +230 V) feeds all four 7025 channel plate loads
run((XA, RN), (XB, RN))
s.glabel("B+4", XA, RN, 180)
run((XA, RV), (XB, RV))
s.glabel("B+4", XA, RV, 180)

# Shared cathode network [C] (820 Ohm / 25 uF), drawn once at V2B; V1B drops to it.
cathode_rc("RKV2", "820", "CKV2", "25u", XB, YV)
s.junction(XB, YV + KDROP)
XKA = 136.5
run((XB, YN + 7.62), (XB, YN + KDROP), (XKA, YN + KDROP), (XKA, YV + KDROP),
    (XB, YV + KDROP))

# ============================ MIX BUS ================================
# Normal: V1B -> CCN2 .047u -> RMN2 220k -> mix bus
# Vibrato: V2B -> CCV2 .1u -> XT (tremolo shunt) -> RMV2 220k -> mix bus
XBUS = 222
s.series_h("C", "CCN2", ".047u", 174, TN)
run((XB, TN), (170.19, TN))
s.series_h("R", "RMN2", "220k", 206, TN)
run((177.81, TN), (202.19, TN))
run((209.81, TN), (XBUS, TN), (XBUS, TV))

XT = 196
s.series_h("C", "CCV2", ".1u", 174, TV)
run((XB, TV), (170.19, TV))
run((177.81, TV), (202.19, TV))
s.series_h("R", "RMV2", "220k", 206, TV)
run((209.81, TV), (XBUS, TV))
s.junction(XT, TV)

# ============================ TREMOLO (V3, excluded) =================
# On AB763 (C-FD), V3B's grid (pin 7) taps the outer ladder node (XO, YLD),
# between CTO1 .01u, CTO2 .01u and RTOG2 1M, and V3B's cathode is 100k.
# Speed 3M-RA + 100k run along the top ladder line (YLD), matching p. 1,
# with wiper strapped to the 100k lug as on p. 2.
YLD = YV + 44              # phase-shift ladder top line (148)
YT = YLD + 38              # V3A / V3B triode centre line (186)
TT = YT - TEE              # oscillator / driver plate tees (173.38)
YB2 = TT - 14.5            # tremolo B+2 ([A], +410 V) line (158.88)

s.text("Tremolo (V3): running oscillator,", 4.5, YT + 18, 1.4)
s.text("excluded from the DC netlist", 4.5, YT + 21, 1.4)

# Vibrato pedal jack (grounded sleeve, tip to pedal / 2.2M / 1M / 1M node)
XPED, XO, XMID, X3A, X3B = 42, 66, 86, 108, 148
jped = s.jack("JPED", "Vib pedal", 18, YLD + 2.54, mirror=True, lx=-6.0, ly=-7.5)
run(jped["sleeve"], (28, jped["sleeve"][1]), (28, jped["sleeve"][1] + 2.5))
s.gnd(28, jped["sleeve"][1] + 2.5)
run(jped["tip"], (XPED, YLD), (49.19, YLD))
s.junction(XPED, YLD)

# 2.2M return to raw -55 V bias rail (above XPED)
s.sym("R", "RTOG", "2.2M", XPED, YLD - 7.5, lx=-8.0, ly=-1.0)
run((XPED, YLD), (XPED, YLD - 3.69))
run((XPED, YLD - 11.31), (XPED, YLD - 13.5))
s.glabel("-55V", XPED, YLD - 13.5, 90)

# Two 1M ladder resistors from pedal node
run((XPED, YLD), (XPED, YT), (49.19, YT))
s.series_h("R", "RTOG2", "1M", 53, YLD)
run((56.81, YLD), (72.19, YLD))
s.series_h("R", "RTOG3", "1M", 53, YT)
s.junction(XO, YLD)
s.junction(XO, YT)

# Phase-shift ladder caps: .01u (XO vertical), .01u (YLD horizontal), .02u (XMID vertical)
s.sym("C", "CTO1", ".01u", XO, (YLD + YT) / 2, lx=2.8, ly=-1.0)
run((XO, YLD), (XO, (YLD + YT) / 2 - 3.81))
run((XO, (YLD + YT) / 2 + 3.81), (XO, YT))
s.series_h("C", "CTO2", ".01u", 76, YLD)
run((79.81, YLD), (XMID, YLD))
s.junction(XMID, YLD)
s.sym("C", "CTO3", ".02u", XMID, (YLD + TT) / 2, lx=-8.2, ly=-1.0)
run((XMID, YLD), (XMID, (YLD + TT) / 2 - 3.81))
run((XMID, (YLD + TT) / 2 + 3.81), (XMID, TT), (X3A, TT))

# Speed control along YLD: 3M-RA rheostat (wiper strapped to 100k side) + 100k -> GND
XSPD = 102
s.sym("POT", "VRSPD", "3M-RA speed", XSPD, YLD, rot=90, lx=-4.6, ly=6.4)
run((XMID, YLD), (XSPD - 3.81, YLD))
# Pin 1 (CW, left) on the ladder; wiper strapped to pin 3 (CCW, right) and RTO1,
# lug for lug as the layout page wires it.
run((XSPD, YLD - 5.08), (XSPD + 6.5, YLD - 5.08), (XSPD + 6.5, YLD))
s.junction(XSPD + 6.5, YLD)
s.series_h("R", "RTO1", "100k", 119, YLD)
run((XSPD + 3.81, YLD), (115.19, YLD))
run((122.81, YLD), (128, YLD))
s.gnd(128, YLD, rot=0)

# V3A oscillator (pins 1-2-3 = unit 2): 220k plate load from B+2 ([A]), 2.7k / 25u cathode
t3a = stage("V3A", "12AX7", X3A, YT, "RTO2", "220k", YB2, unit=2)
run((56.81, YT), t3a["g"])
cathode_rc("RKTO1", "2.7k", "CKTO1", "25u", X3A, YT)

# V3B lamp driver (pins 6-7-8 = unit 1): 10M feed from B+2, 100k / 25u cathode.
# Grid (pin 7) taps the outer ladder node (XO, YLD) and routes above VRSPD / RTO1
# (y = YLD - 11.5 = 136.5), then drops at x = 136.5 (clear of RTO1 ground at 128)
# straight into t3b["g"].
t3b = stage("V3B", "12AX7", X3B, YT, "RTO10", "10M", YB2, unit=1)
run((XO, YLD), (XO, YLD - 11.5), (136.5, YLD - 11.5), (136.5, YT), t3b["g"])
cathode_rc("RKTO2", "100k", "CKTO2", "25u", X3B, YT)

# Optocoupler: lamp (left pins) between V3B plate and RLAMP 100k from B+2;
# photocell (right pins) from Intensity wiper (further right, at XT) to ground.
XOP = 176
op = s.opto("OPTO", "opto", XOP, TT - 2.54, lx=-3.0, ly=-8.4)
run((X3B, TT), op["l2"])
XL = 160
run(op["l1"], (XL, TT - 5.08), (XL, TT - 5.99))
s.sym("R", "RLAMP", "100k", XL, TT - 9.80, lx=-7.6)
run((XL, TT - 13.61), (XL, YB2))
run((X3A, YB2), (XL, YB2))
s.junction(X3B, YB2)
s.glabel("B+2", X3A, YB2, 180)
run(op["p2"], (op["p2"][0] + 2.5, op["p2"][1]), (op["p2"][0] + 2.5, op["p2"][1] + 2.5))
s.gnd(op["p2"][0] + 2.5, op["p2"][1] + 2.5)

# Intensity 50k-RA at XT, mirrored so wiper faces left straight into OPTO p1;
# top lug rises straight up to Vibrato .1u / 220k junction.
s.sym("POT", "VRINT", "50k-RA int", XT, TT - 5.08, mirror="y", lx=2.4, ly=-5.9)
run(op["p1"], (XT - 5.08, TT - 5.08))
run((XT, TV), (XT, TT - 8.89))
s.gnd(XT, TT - 1.27)

# ============================ PHASE INVERTER (LTP) ===================
XPI = 264
YA = YN + 22                  # hot half (V4A)
YJ = YA + 15                  # tail junction
YB = YA + 30                  # cold half (V4B)
s.text("Phase inverter", XPI - 36, YA - 17, 1.6)
# Layout pins: V4A (hot, .001 input, 82k) = unit 2 (pins 1-2-3);
# V4B (cold, 100k) = unit 1 (pins 6-7-8).
s.triode("V4A", "12AT7", XPI, YA, unit=2)
s.sym("TRIODE", "V4B", "12AT7", XPI, YB, mirror="x", lx=6.0, ly=4.0, unit=1)
TA, TB = YA - TEE, YB + TEE
run((XPI, YA + 7.62), (XPI, YB - 7.62))
s.junction(XPI, YJ)
XG, XC, XF = XPI - 16, XPI - 26, XPI - 36
s.junction(XBUS, YA)
s.series_h("C", "CPIA", ".001u", XC, YA)
run((XBUS, YA), (XC - 3.81, YA))
run((XC + 3.81, YA), (XPI - 7.62, YA))
s.series_h("C", "CPIB", ".1u", XC, YB)
run((XC + 3.81, YB), (XPI - 7.62, YB))
run((XF, YB), (XC - 3.81, YB))
for g, ref in ((YA, "RGPA"), (YB, "RGPB")):
    mid = (g + YJ) / 2
    s.junction(XG, g)
    s.sym("R", ref, "1M", XG, mid, lx=-6.6 if ref == "RGPA" else 2.2, ly=-1.2)
    run((XG, min(g, YJ)), (XG, mid - 3.81))
    run((XG, mid + 3.81), (XG, max(g, YJ)))
s.junction(XG, YJ)
s.series_h("R", "RTAIL", "470", XPI - 7, YJ)
run((XG, YJ), (XPI - 10.81, YJ))
run((XPI - 3.19, YJ), (XPI, YJ))
reversed_h("R", "RT2", "22k", XC, YJ)
run((XC + 3.81, YJ), (XG, YJ))
YNF = YB + 28
run((XC - 3.81, YJ), (XF, YJ), (XF, YNF + 1))
s.junction(XF, YB)
s.junction(XF, YNF)
s.sym("R", "RNF2", "47", XF, YNF + 4.81, ly=-0.8)
s.gnd(XF, YNF + 8.62)
reversed_h("R", "RNFB", "820", XC, YNF)
run((XF, YNF), (XC - 3.81, YNF))
# Unbalanced 82k 5% (hot) / 100k 5% (cold) plate loads to B+3 (+340 V)
for ty, d, ref, val in ((TA, -1, "RLPA", "82k 5%"), (TB, 1, "RLPB", "100k 5%")):
    run((XPI, ty - d * 5), (XPI, ty))
    s.junction(XPI, ty)
    (s.sym if d < 0 else upended)("R", ref, val, XPI, ty + d * 3.81, lx=2.2, ly=-1.2)
    run((XPI, ty + d * 7.62), (XPI, ty + d * 9.8))
    s.glabel("B+3", XPI, ty + d * 9.8, 180)

# ============================ OUTPUT STAGE (1.5k socket grid stoppers) ==
XGL, XGS, XO6 = XPI + 24, XPI + 35, XPI + 56
XS2, XPL = XO6 + 26, XO6 + 32
s.text("Output", XO6, YA - 28, 1.6)
s.pentode("V5", "6V6GT", XO6, TA)
s.sym("PENTODE", "V6", "6V6GT", XO6, TB + 0.635, mirror="x", lx=6.2, ly=5.2)
for ty, d, cref, gref, gsref, rref in (
    (TA, 1, "C1", "RGL1", "R5s", "RS1"),
    (TB, -1, "C2", "RGL2", "R6s", "RS2"),
):
    s.series_h("C", cref, ".1u", XPI + 14, ty)
    run((XPI, ty), (XPI + 10.19, ty))
    run((XPI + 17.81, ty), (XGL, ty))
    s.junction(XGL, ty)
    gsl, gsr = s.series_h("R", gsref, "1.5k", XGS, ty)
    run((XGL, ty), (gsl, ty))
    run((gsr, ty), (XO6 - 7.62, ty))
    (s.sym if d > 0 else upended)("R", gref, "220k 5%", XGL, ty + d * 6, lx=-8.2, ly=-1.2)
    run((XGL, ty), (XGL, ty + d * 2.19))
    run((XGL, ty + d * 9.81), (XGL, YJ))
    run((XO6, ty + d * 6.985), (XO6, YJ))
    gy = ty - d * 1.27
    s.series_h("R", rref, "470 1W", XO6 + 18, gy)
    run((XO6 + 7.62, gy), (XO6 + 14.19, gy))
    run((XO6 + 21.81, gy), (XS2, gy), (XS2, YJ))
    py = ty - d * 8.255
    run((XO6, py), (XO6, py - d * 4.5), (XPL, py - d * 4.5), (XPL, YJ - d * 5.08))
s.junction(XGL, YJ)
run((XGL, YJ), (XGL + 3, YJ))
s.glabel("-35V", XGL + 3, YJ, 0)
s.junction(XO6, YJ)
run((XO6, YJ), (XO6 + 5, YJ))
s.gnd(XO6 + 5, YJ, rot=0)
s.junction(XS2, YJ)
run((XS2, YJ), (XS2 - 3, YJ))
s.glabel("B+2", XS2 - 3, YJ, 180)

# Output transformer T3 + main switched speaker jack + ext speaker jack
XOT = XPL + 13
s.sym("OT_PP", "T3", "125A1A", XOT, YJ, ly=-13.2)
run((XPL, YJ - 5.08), (XOT - 8.89, YJ - 5.08))
run((XPL, YJ + 5.08), (XOT - 8.89, YJ + 5.08))
s.glabel("B+1", XOT - 8.89, YJ, 180)
XSEC = XOT + 14.5
run((XOT + 8.89, YJ - 2.54), (XSEC, YJ - 2.54))
s.junction(XSEC, YJ - 2.54)
s.gnd(XOT + 8.89, YJ + 2.54)
# Feedback line returns from OT secondary hot to RNFB 820
run((XSEC, YJ - 2.54), (XSEC, YNF), (XC + 3.81, YNF))

# Speaker jacks: JSPK (switched, shorts secondary to ground with no plug in) + JEXT
jspk = s.jack_sw("JSPK", "speaker", XSEC + 18, YJ, lx=3.8, ly=-2.5)
jext = s.jack("JEXT", "ext. speaker", XSEC + 18, YJ + 16, lx=3.8, ly=-2.5)
run((XSEC, YJ - 2.54), jspk["tip"])
s.junction(XSEC + 4, YJ - 2.54)
run((XSEC + 4, YJ - 2.54), (XSEC + 4, jext["tip"][1]), jext["tip"])
run(jspk["sleeve"], (XSEC + 8, jspk["sleeve"][1]))
s.gnd(XSEC + 8, jspk["sleeve"][1], rot=270)
run(jspk["norm"], (XSEC + 8, jspk["norm"][1]), (XSEC + 8, jspk["sleeve"][1]))
s.junction(XSEC + 8, jspk["sleeve"][1])
run(jext["sleeve"], (XSEC + 8, jext["sleeve"][1]))
s.gnd(XSEC + 8, jext["sleeve"][1], rot=270)

# ============================ POWER SUPPLY ===========================
s.note('PT 125P23B 325-0-325 V (export 125P33A), GZ34 full-wave, single 16 uF 450 V reservoir C10 ahead of standby SW2, choke 125C3A, three 16 uF 450 V filters (C11..C13).')
XPT, YP = 288, YLD + 28
s.text("Power supply", XPT + 28, YP - 15, 1.6)

# Mains side: AC switch SW1 in upper lead, 1 A slow-blow fuse F1 in lower lead,
# two-position SPDT ground switch SW3 + CDEATH 0.047 uF 600 V on cord side of both.
pt = s.pt("T1", "125P23B", XPT, YP, tap=True)
MX = XPT - 42
s.glabel("MAINS A", MX, YP - 5.08, 180)
sw1l, sw1r = s.switch("SW1", "AC switch", MX + 18, YP - 5.08, lx=-5.0, ly=-5.5)
run((MX, YP - 5.08), (sw1l, YP - 5.08))
run((sw1r, YP - 5.08), pt["pri1"])

s.glabel("MAINS B", MX, YP + 5.08, 180)
f1l, f1r = s.fuse("F1", "1A slo-blo", MX + 18, YP + 5.08, lx=-4.8, ly=4.5)
run((MX, YP + 5.08), (f1l, YP + 5.08))
run((f1r, YP + 5.08), pt["pri2"])

YG = YP + 26.0
XG = MX + 34.08
s.gnd(MX + 10, YG)
cdl, cdr = s.series_h("C", "CDEATH", ".047u", MX + 17, YG)
run((MX + 10, YG), (cdl, YG))
s.sym("SWITCH", "SW3", "ground sw", MX + 29, YG, lx=-4.0, ly=-6.0)
run((cdr, YG), (MX + 23.92, YG))
s.junction(MX + 6, YP - 5.08)
run((MX + 6, YP - 5.08), (MX + 6, YG - 11), (XG, YG - 11), (XG, YG))  # upper contact
s.junction(MX + 2, YP + 5.08)
run((MX + 2, YP + 5.08), (MX + 2, YG + 8), (XG, YG + 8), (XG, YG + 4))  # lower contact (open end)

# Pilot lamp across 6.3 V heater supply
XPLM = MX - 14
lp = s.lamp("PL1", "pilot", XPLM, YP + 2)
run(lp["hi"], (XPLM, YP - 6))
s.glabel("HTR A", XPLM, YP - 6, 90)
run(lp["lo"], (XPLM, YP + 10))
s.glabel("HTR B", XPLM, YP + 10, 270)

# HT centre tap -> GND; upper HT_A -> GZ34 V7A (pin 4, unit 1),
# lower HT_B -> GZ34 V7B (pin 6, unit 2).
run(pt["ht_ct"], (XPT + 16.5, YP))
s.gnd(XPT + 16.5, YP, rot=0)
XVB, XVA = XPT + 38, XPT + 50
YK = YP + 18
yv = YP + 6.6
va = s.diode_tube("V7A", "GZ34", XVA, yv, lx=6.0, ly=-3.4, unit=1)
vb = s.diode_tube("V7B", "GZ34", XVB, yv, lx=-10.8, ly=1.0, unit=2)
run(pt["ht_a"], (XVA, YP - 5.08), va["a"])
run(pt["ht_b"], (XPT + 26, YP + 5.08), (XPT + 26, YP - 2.4), (XVB, YP - 2.4), vb["a"])
run(vb["k"], (XVB, YK))
run(va["k"], (XVA, YK))
s.junction(XVA, YK)

# Single 16 uF 450 V reservoir C10 -> Standby switch SW2 -> B+1 (+420 V) ->
# Choke T2 (125C3A) -> B+2 ([A], +410 V, C11) -> RD1 10k -> B+3 (+340 V, C12)
# -> RD2 27k -> B+4 ([B], +230 V, C13).
x10 = XVA + 10
s.junction(x10, YK)
s.sym("C", "C10", "16u", x10, YK + 3.81, lx=2.8, ly=0.6)
s.gnd(x10, YK + 7.62)
sw2l, sw2r = s.switch("SW2", "standby", x10 + 12, YK, lx=-4.0, ly=-5.5)
run((XVB, YK), (sw2l, YK))
x_b1 = x10 + 22
run((sw2r, YK), (x_b1, YK))
s.junction(x_b1, YK)
run((x_b1, YK), (x_b1, YK - 4))
s.glabel("B+1", x_b1, YK - 4, 90)

x_ch = x_b1 + 13
s.sym("CHOKE", "T2", "125C3A", x_ch, YK, lx=-4.0, ly=-6.4)
run((x_b1, YK), (x_ch - 7.62, YK))
x11 = x_ch + 13
x12 = x11 + 24
x13 = x12 + 24
run((x_ch + 7.62, YK), (x11 + 7.19, YK))
s.series_h("R", "RD1", "10k", x11 + 11, YK)
run((x11 + 14.81, YK), (x12 + 7.19, YK))
s.series_h("R", "RD2", "27k", x12 + 11, YK)
run((x12 + 14.81, YK), (x13, YK))
for cref, rail, x in (("C11", "B+2", x11), ("C12", "B+3", x12), ("C13", "B+4", x13)):
    s.junction(x, YK)
    s.sym("C", cref, "16u", x, YK + 3.81, lx=2.8, ly=0.6)
    s.gnd(x, YK + 7.62)
    run((x, YK), (x, YK - 3))
    s.glabel(rail, x, YK - 3, 90)

# ============================ BIAS SUPPLY ===========================
# HT bias tap -> 470 1W -> diode (cathode toward 470, anode toward -55V)
# -> 25u 50V (+ to ground) & -55V raw rail & 10k-L bias adjust pot -> 10k -> GND;
# wiper -> -35V bias line.
YBI = YK + 24
s.text("Bias supply (25u 50 V, + to ground)", XPT + 6, YBI - 9, 1.4)
s.glabel("HT_TAP", XPT + 14, pt["tap"][1], 0)
run(pt["tap"], (XPT + 14, pt["tap"][1]))

XB0 = XPT + 12
s.glabel("HT_TAP", XB0, YBI, 180)
rbl, rbr = s.series_h("R", "RBIAS", "470 1W", XB0 + 10, YBI)
run((XB0, YBI), (rbl, YBI))
# rot=180: K (bar) on left toward RBIAS/HT_TAP, A (triangle) on right toward -55V
s.sym("DIODE_SS", "DBIAS", "diode", XB0 + 25, YBI, rot=180, lx=-2.0, ly=-5.4, label_rot=0)
run((rbr, YBI), (XB0 + 19.92, YBI))
XCB = XB0 + 38
XADJ = XB0 + 54
run((XB0 + 30.08, YBI), (XADJ, YBI))
s.junction(XCB, YBI)
s.sym("C", "CB1", "25u", XCB, YBI + 3.81, lx=2.8, ly=0.6)
s.gnd(XCB, YBI + 7.62)
s.junction(XCB + 8, YBI)
run((XCB + 8, YBI), (XCB + 8, YBI - 5))
s.glabel("-55V", XCB + 8, YBI - 5, 90)

run((XADJ, YBI), (XADJ, YBI + 2.19))
s.sym("POT", "VRBIAS", "10k-L bias", XADJ, YBI + 6, lx=2.4, ly=3.6)
run((XADJ, YBI + 9.81), (XADJ, YBI + 12))
run((XADJ + 5.08, YBI + 6), (XADJ + 11, YBI + 6))
s.glabel("-35V", XADJ + 11, YBI + 6, 0)
s.sym("R", "RBIAS2", "10k", XADJ, YBI + 15.81, ly=0.6)
s.gnd(XADJ, YBI + 19.62)

s.write(OUT)
print(f"wrote {OUT}")
