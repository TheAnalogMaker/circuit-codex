#!/usr/bin/env python3
"""Generate amps/aa763-deluxe/schematic.kicad_sch from the stage-template library.

Values per the Fender "Deluxe-Amp AA763" (I-FC) schematic and layout (see
amps/aa763-deluxe/meta.yaml). One connected circuit, read left to right:
Normal and Vibrato channels run into the mixer node; the long-tailed-pair
phase inverter, the 6V6GT pair, and the output transformer follow to the right.
The tremolo oscillator and optocoupler sit under the Vibrato row and rise to
the Vibrato output junction. The power supply runs along the bottom right with
the bias supply above its transformer.

Redrawn from circuit facts — never a trace of a factory drawing. Rails:
  B+1 = +420 V at the standby switch / OT centre tap (+410 V at 6V6GT plates)
  B+2 = +410 V, node [A] (post-choke: 6V6GT screens and tremolo)
  B+3 = +340 V (phase-inverter plates)
  B+4 = +230 V, node [B] (all four 7025 plate loads)
  -35 V = fixed-bias wiper; raw bias rail prints -55 V.

Shared cathode network [C] (one 820 Ohm / 25 uF carrying Normal V1B and Vibrato
V2B) is drawn once at V2B with a lead up from V1B. Valve sections follow the
factory layout page (5500x4096): on V1, V2, V3 and V4 pins 1-2-3 are unit 2
(input / oscillator / hot half) and pins 6-7-8 are unit 1 (second / lamp
driver / cold half).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "aa763-deluxe" / "schematic.kicad_sch"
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


# ============================ TITLE ==================================
s.note('Not drawn: the heaters and rectifier filament winding, pilot light, AC switch, ground switch, 1 A slow-blow fuse, AC outlet, standby switch, and input, pedal and speaker jacks. Named flags mark where they connect.')
s.note('Wires that cross without a dot are not joined. Rails: B+1 +420 at OT centre tap (+410 at 6V6 plates) · B+2 +410 node [A] (screens, tremolo) · B+3 +340 (PI) · B+4 +230 node [B] (preamp) · bias -35 V (raw -55 V)')
s.note('V1B and V2B share one 820 / 25u cathode network (boxed [C]), drawn under Normal on the schematic and beside Vibrato on the layout; drawn at V2B here. Tremolo (V3) is excluded from the DC netlist.')

# ============================ THE TWO CHANNELS =======================
YN = 40           # Normal row
YV = 94           # Vibrato row
XA = 54           # input stages
XB = 137          # second stages


def channel(y, sfx, j1, j2, va, vb, rleak, load1, load2, rk, ck, bright=None):
    """Input jacks -> first triode -> two-knob stack -> volume -> second triode."""
    t = y - TEE
    rail = t - RAIL
    for jack, r, yy in ((j2, "R2" + sfx, y - 5), (j1, "R1" + sfx, y + 5)):
        s.glabel(jack, 14, yy, 180)
        l, rr = s.series_h("R", r, "68k", 33, yy)
        run((14, yy), (l, yy))
        run((rr, yy), (42, yy), (42, y))
    s.junction(22, y + 5)
    upended("R", rleak, "1M", 22, y + 8.81, ly=-0.6)
    s.gnd(22, y + 12.62)
    s.junction(42, y)
    a = stage(va, "12AX7", XA, y, load1, "100k", rail, unit=2)
    run((42, y), a["g"])
    cathode_rc(rk, "1.5k", ck, "25u", XA, y)

    # Two-knob blackface tone stack as I-FC draws it (0.033 uF mid-leg cap):
    N = sfx.upper()
    xa, xc, xp, xv = 76, 85, 96, 112
    run((XA, t), (81.19, t))
    s.junction(xa, t)
    s.series_h("C", "CT" + N, "250p", xc, t)
    run((88.81, t), (xp, t), (xp, t + 2.19))
    s.sym("POT", "VRT" + N, "250k treb", xp, t + 6, lx=2.2, ly=-5.9)
    run((xp, t + 9.81), (xp, t + 14.19))
    s.junction(xp, t + 12)
    s.sym("R", "RS" + N, "100k", xa, t + 6, lx=-7.4, ly=-1.2)
    run((xa, t), (xa, t + 2.19))
    run((xa, t + 9.81), (xa, t + 24), (81.19, t + 24))
    s.junction(xa, t + 12)
    s.series_h("C", "CB" + N, ".1u", xc, t + 12)
    run((xa, t + 12), (81.19, t + 12))
    run((88.81, t + 12), (xp, t + 12))
    s.sym("POT", "VRB" + N, "250k bass", xp, t + 18, lx=2.6, ly=3.6)
    run((xp + 5.08, t + 18), (xp + 8, t + 18), (xp + 8, t + 12), (xp, t + 12))
    s.series_h("C", "CB" + N + "2", ".033u", xc, t + 24)
    run((88.81, t + 24), (xp, t + 24))
    run((xp, t + 21.81), (xp, t + 24.69))
    s.junction(xp, t + 24)
    s.sym("R", "RSL" + N, "6.8k", xp, t + 28.5, ly=-0.6)
    s.gnd(xp, t + 32.31)
    # treble wiper -> volume top; volume wiper -> second-stage grid
    run((xp + 5.08, t + 6), (xv, t + 6), (xv, y - 3.81))
    s.sym("POT", "VRV" + N, "1M vol", xv, y, lx=2.4, ly=3.6)
    s.gnd(xv, y + 3.81)
    b = stage(vb, "12AX7", XB, y, load2, "100k", rail, unit=1)
    run((xv + 5.08, y), b["g"])
    if bright:                    # 47 pF across Vibrato VOLUME pot
        s.junction(xv, t + 6)
        s.series_h("C", bright, "47p", 117, t + 6)
        run((xv, t + 6), (113.19, t + 6))
        run((120.81, t + 6), (121.6, t + 6), (121.6, y))
        s.junction(121.6, y)
    return t, rail


s.text("Normal channel", 4.5, YN - 15, 1.6)
TN, RN = channel(YN, "n", "NORM 1", "NORM 2", "V1A", "V1B", "RGN1", "RLN1", "RLN2",
                 "RKN1", "CKN1")
s.text("Vibrato channel", 4.5, YV - 15, 1.6)
TV, RV = channel(YV, "v", "VIB 1", "VIB 2", "V2A", "V2B", "RGV1", "RLV1", "RLV2",
                 "RKV1", "CKV1", bright="CBRV")

# B+4 (node [B], +230 V) feeds all four channel plate loads
run((XA, RN), (XB, RN))
s.glabel("B+4", XA, RN, 180)
run((XA, RV), (XB, RV))
s.glabel("B+4", XA, RV, 180)

# Shared cathode network [C] (820 Ohm / 25 uF), drawn once at V2B; V1B drops to it.
cathode_rc("RKV2", "820", "CKV2", "25u", XB, YV)
s.junction(XB, YV + KDROP)
XKA = 126.5
run((XB, YN + 7.62), (XB, YN + KDROP), (XKA, YN + KDROP), (XKA, YV + KDROP),
    (XB, YV + KDROP))

# ============================ MIX BUS ================================
# Normal: V1B -> CCN2 .047u -> RMN2 220k -> mix bus
# Vibrato: V2B -> CCV2 .1u -> XT (tremolo shunt) -> RMV2 220k -> mix bus
XBUS = 212
s.series_h("C", "CCN2", ".047u", 154, TN)
run((XB, TN), (150.19, TN))
s.series_h("R", "RMN2", "220k", 174, TN)
run((157.81, TN), (170.19, TN))
run((177.81, TN), (XBUS, TN), (XBUS, TV))

XT = 166
s.series_h("C", "CCV2", ".1u", 154, TV)
run((XB, TV), (150.19, TV))
run((157.81, TV), (170.19, TV))
s.series_h("R", "RMV2", "220k", 174, TV)
run((177.81, TV), (XBUS, TV))
s.junction(XT, TV)

# ============================ TREMOLO (V3, excluded) =================
YRAW = YV + 42             # raw -55 V bias lane from bias supply to 2.2M (clear of RNF2/GND)
YB2 = YRAW + 5.2           # tremolo B+2 ([A], +410 V) line
YLD = YB2 + 14.5           # phase-shift ladder line
TT = YLD + 9               # oscillator / driver plate tees
YT = TT + TEE
s.text("Tremolo (V3): running oscillator,", 4.5, YT + 12, 1.4)
s.text("excluded from the DC netlist", 4.5, YT + 15, 1.4)
XPED, XO, XMID, X3A, XSP, X3B = 38, 60, 84, 100, 124, 156
s.glabel("VIB PEDAL", 34, YLD, 180)
run((34, YLD), (45.19, YLD))
s.junction(XPED, YLD)
upended("R", "RTOG", "2.2M", XPED, YRAW + 6.5)
run((XPED, YRAW), (XPED, YRAW + 2.69))
run((XPED, YRAW + 10.31), (XPED, YT), (45.19, YT))
s.series_h("R", "RTOG2", "1M", 49, YLD)
run((52.81, YLD), (68.19, YLD))
s.series_h("R", "RTOG3", "1M", 49, YT)
s.junction(XO, YLD)
s.junction(XO, YT)
s.sym("C", "CTO1", ".01u", XO, (YLD + YT) / 2, lx=2.8, ly=-1.0)
run((XO, YLD), (XO, (YLD + YT) / 2 - 3.81))
run((XO, (YLD + YT) / 2 + 3.81), (XO, YT))
s.series_h("C", "CTO2", ".01u", 72, YLD)
run((75.81, YLD), (XSP, YLD), (XSP, YLD + 2.19))
s.junction(XMID, YLD)
# V3A oscillator (pins 1-2-3 = unit 2): 220k plate load from B+2 ([A])
t3a = stage("V3A", "12AX7", X3A, YT, "RTO2", "220k", YB2, unit=2)
run((52.81, YT), t3a["g"])
s.sym("C", "CTO3", ".02u", XMID, YLD + 4.5, lx=2.8, ly=-1.0)
run((XMID, YLD), (XMID, YLD + 0.69))
run((XMID, YLD + 8.31), (XMID, TT), (X3A, TT))
cathode_rc("RKTO1", "2.7k", "CKTO1", "25u", X3A, YT)
# Speed: 3M-RA rheostat + 100k to ground
s.sym("POT", "VRSPD", "3M speed", XSP, YLD + 6, lx=2.4, ly=-5.9)
run((XSP, YLD + 9.81), (XSP, YLD + 14))
run((XSP + 5.08, YLD + 6), (XSP + 7, YLD + 6), (XSP + 7, YLD + 12), (XSP, YLD + 12))
s.junction(XSP, YLD + 12)
s.sym("R", "RTO1", "100k", XSP, YLD + 17.81, ly=-0.8)
s.gnd(XSP, YLD + 21.62)
# V3B lamp driver (pins 6-7-8 = unit 1): 10M feed from B+2, 56k / 25u cathode
t3b = stage("V3B", "12AX7", X3B, YT, "RTO10", "10M", YB2, unit=1)
run((XO, YLD), (XO, YLD - 9), (141, YLD - 9), (141, YT), t3b["g"])
cathode_rc("RKTO2", "56k", "CKTO2", "25u", X3B, YT)
# Optocoupler: lamp between V3B plate and RLAMP 100k from B+2; photocell from Intensity wiper to ground
op = s.opto("OPTO", "roach", 184, TT - 2.54, lx=-3.0, ly=-8.4)
run((X3B, TT), op["l2"])
XL = 172
run(op["l1"], (XL, TT - 5.08), (XL, TT - 6.5))
s.sym("R", "RLAMP", "100k", XL, TT - 10.31, lx=-7.6)
run((XL, TT - 14.12), (XL, YB2))
run((X3A, YB2), (XL, YB2))
s.junction(X3B, YB2)
s.glabel("B+2", X3A, YB2, 180)
s.gnd(*op["p2"])
# Intensity 50k-RA, mirrored so wiper faces photocell; top rises to Vibrato .1 / 220k junction
s.sym("POT", "VRINT", "50k int", XT, TT - 5.08, mirror="y", lx=-8.0, ly=-5.9)
run(op["p1"], (XT - 5.08, TT - 5.08))
run((XT, TV), (XT, TT - 8.89))
s.gnd(XT, TT - 1.27)

# ============================ PHASE INVERTER (LTP) ===================
XPI = 254
YA = YN + 22                  # hot half (V4A)
YJ = YA + 15                  # tail junction
YB = YA + 30                  # cold half (V4B)
s.text("Phase inverter", XPI - 36, YA - 17, 1.6)
# Layout pins: V4A (hot, .001 input) = unit 2 (pins 1-2-3); V4B (cold) = unit 1 (pins 6-7-8)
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
reversed_h("R", "RT2", "27k", XC, YJ)
run((XC + 3.81, YJ), (XG, YJ))
YNF = YB + 26
run((XC - 3.81, YJ), (XF, YJ), (XF, YNF + 1))
s.junction(XF, YB)
s.junction(XF, YNF)
s.sym("R", "RNF2", "47", XF, YNF + 4.81, ly=-0.8)
s.gnd(XF, YNF + 8.62)
reversed_h("R", "RNFB", "820", XC, YNF)
run((XF, YNF), (XC - 3.81, YNF))
# Matched 100k 5% plate loads to B+3 (+340 V)
for ty, d, ref, val in ((TA, -1, "RLPA", "100k 5%"), (TB, 1, "RLPB", "100k 5%")):
    run((XPI, ty - d * 5), (XPI, ty))
    s.junction(XPI, ty)
    (s.sym if d < 0 else upended)("R", ref, val, XPI, ty + d * 3.81, lx=2.2, ly=-1.2)
    run((XPI, ty + d * 7.62), (XPI, ty + d * 9.8))
    s.glabel("B+3", XPI, ty + d * 9.8, 180)

# ============================ OUTPUT STAGE (no socket grid stoppers) ==
XGL, XO6, XS2, XPL = XPI + 24, XPI + 46, XPI + 71, XPI + 77
s.text("Output", XO6, YA - 28, 1.6)
s.pentode("V5", "6V6GT", XO6, TA)
s.sym("PENTODE", "V6", "6V6GT", XO6, TB + 0.635, mirror="x", lx=6.2, ly=5.2)
for ty, d, cref, gref, rref in ((TA, 1, "C1", "RGL1", "RS1"),
                                (TB, -1, "C2", "RGL2", "RS2")):
    s.series_h("C", cref, ".1u", XPI + 14, ty)
    run((XPI, ty), (XPI + 10.19, ty))
    run((XPI + 17.81, ty), (XO6 - 7.62, ty))
    s.junction(XGL, ty)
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
XOT = XPL + 13
s.sym("OT_PP", "T3", "125A1A", XOT, YJ, ly=-13.2)
run((XPL, YJ - 5.08), (XOT - 8.89, YJ - 5.08))
run((XPL, YJ + 5.08), (XOT - 8.89, YJ + 5.08))
s.glabel("B+1", XOT - 8.89, YJ, 180)
XSEC = XOT + 14.5
run((XOT + 8.89, YJ - 2.54), (XSEC, YJ - 2.54))
s.glabel("SPKR", XSEC, YJ - 2.54, 90)
s.junction(XSEC, YJ - 2.54)
s.gnd(XOT + 8.89, YJ + 2.54)
run((XSEC, YJ - 2.54), (XSEC, YNF), (XC + 3.81, YNF))

# ============================ POWER SUPPLY ===========================
s.note('PT 125P23B 325-0-325 (125P33A on export model), GZ34 full-wave, choke 125C3A. Standby switch sits between C10 and OT centre tap.')
s.note('CDEATH hangs from the ground switch pole ahead of the AC switch and 1 A slow-blow fuse; omitted in modern builds.')
XPT, YP = 236, YRAW + 34
s.text("Power supply", XPT + 32, YP - 13, 1.6)
pt = s.pt("T1", "125P23B", XPT, YP, tap=True)
for key, name in (("pri1", "MAINS"), ("pri2", "MAINS N")):
    x, y = pt[key]
    run((x, y), (x - 2, y))
    s.glabel(name, x - 2, y, 180)
run(pt["ht_ct"], (XPT + 16.5, YP))
s.gnd(XPT + 16.5, YP, rot=0)
XVB, XVA = XPT + 34, XPT + 46
YK = YP + 17
yv = YP + 6.6
va = s.diode_tube("V7A", "GZ34", XVA, yv, lx=6.0, ly=-3.4)
vb = s.diode_tube("V7B", "GZ34", XVB, yv, lx=-10.8, ly=1.0)
run(pt["ht_a"], (XVA, YP - 5.08), va["a"])
run(pt["ht_b"], (XPT + 22, YP + 5.08), (XPT + 22, YP - 2.4), (XVB, YP - 2.4), vb["a"])
run(vb["k"], (XVB, YK))
run(va["k"], (XVA, YK))
s.junction(XVA, YK)
x10 = XVA + 10
nodes = [("C10", "B+1", x10), ("C11", "B+2", x10 + 25), ("C12", "B+3", x10 + 46),
         ("C13", "B+4", x10 + 67)]
s.sym("CHOKE", "T2", "125C3A", x10 + 12.5, YK, lx=-4.0, ly=-6.4)
run((XVB, YK), (x10 + 4.88, YK))
run((x10 + 20.12, YK), (x10 + 31.69, YK))
s.series_h("R", "RD1", "10k", x10 + 35.5, YK)
run((x10 + 39.31, YK), (x10 + 52.69, YK))
s.series_h("R", "RD2", "27k", x10 + 56.5, YK)
run((x10 + 60.31, YK), (x10 + 67, YK))
for cref, rail, x in nodes:
    s.junction(x, YK)
    s.sym("C", cref, "16u", x, YK + 3.81, lx=2.8, ly=0.6)
    s.gnd(x, YK + 7.62)
    run((x, YK), (x, YK - 2.5))
    s.glabel(rail, x, YK - 2.5, 90)

# ============================ BIAS SUPPLY ===========================
# Bias tap -> 470 1W -> diode (cathode toward 470) -> 25u 50 V (+ to ground) -> -55 V
s.text("Bias supply (25u 50 V, + to ground)", XPT - 31, YRAW - 10, 1.4)
XTAP = XPT + 19
run(pt["tap"], (XPT + 11, pt["tap"][1]), (XPT + 11, YRAW + 8), (XTAP, YRAW + 8), (XTAP, YRAW), (XTAP - 4.19, YRAW))
reversed_h("R", "RBIAS", "470 1W", XTAP - 8, YRAW)
run((XTAP - 11.81, YRAW), (XTAP - 13.92, YRAW))
s.sym("DIODE_SS", "DBIAS", "Si", XTAP - 19, YRAW, lx=-2.0, ly=-5.4)
XCB, XBAL = XPT - 8, XPT - 28
run((XTAP - 24.08, YRAW), (XPED, YRAW))
s.junction(XCB, YRAW)
s.sym("C", "CB1", "25u", XCB, YRAW + 3.81, lx=2.8, ly=0.6)
s.gnd(XCB, YRAW + 7.62)
s.junction(XBAL, YRAW)
run((XBAL, YRAW), (XBAL, YRAW + 2.19))
s.sym("POT", "VRBAL", "10k bal", XBAL, YRAW + 6, lx=2.4, ly=3.6)
run((XBAL, YRAW + 9.81), (XBAL, YRAW + 12))
run((XBAL + 5.08, YRAW + 6), (XBAL + 9, YRAW + 6))
s.glabel("-35V", XBAL + 9, YRAW + 6, 0)
s.sym("R", "RBAL", "10k", XBAL, YRAW + 15.81, ly=0.6)
s.gnd(XBAL, YRAW + 19.62)

# ============================ DEATH CAP =============================
XCD, YCD = XPT - 6, YP + 17
s.glabel("GND SW POLE", XCD - 5, YCD, 180)
s.series_h("C", "CDEATH", ".047u", XCD, YCD)
run((XCD - 5, YCD), (XCD - 3.81, YCD))
s.gnd(XCD + 3.81, YCD)

s.write(OUT)
print(f"wrote {OUT}")
