#!/usr/bin/env python3
"""Generate amps/aa763-dr/schematic.kicad_sch from the stage-template library.

Values per Fender "DELUXE REVERB-AMP AA763" schematic and layout (drawing code
J-FC; see amps/aa763-dr/meta.yaml). One connected circuit, read left to right.
Two preamp rows (Normal, Vibrato) run into the mix bus; the long-tailed pair,
the 6V6GT pair and the output transformer follow it to the right. The reverb
row hangs under the Vibrato row and returns into the mix driver's grid; the
tremolo row lies under that and rises to the mix driver's output. The power
supply runs along the bottom right, rails in order left to right, with the
bias supply above its transformer.

Redrawn from circuit facts — never a trace of a factory drawing. Rails:
B+1 = +420 at the OT centre tap (+415 at the 6V6GT plates), B+2 = +415 node [B]
(post-choke: screens, reverb driver via T4, tremolo), B+3 = +325 node [C] (PI
plates only), B+4 = node [D], no printed voltage (all six 100k preamp stages);
-35 V is the fixed-bias line. Heaters, mains switching, standby switch and jacks
are omitted here (see netlist.cir and meta.yaml).

Key J-FC facts differing from AB763 (C-FD):
  - Tone-stack middle-leg caps CBN2/CBV2 are .033u (AB763: .047u).
  - Dry-path mix resistor RGD1 is 4.7M (AB763: 3.3M).
  - Tremolo lamp-driver cathode RKTO2 is 56k (AB763: 100k), printed +5.0 V.
  - Phase-inverter plate loads RLPA/RLPB are BOTH 100k 5% (AB763: 82k / 100k 5%).
  - Phase-inverter tail resistor RT2 is 27k (AB763: 22k).
  - No output-tube 1.5k grid stoppers on either J-FC page.

Valve sections follow the J-FC layout page: on both channel bottles the input
stage is pins 1-2-3 (unit 2) and the second stage pins 6-7-8 (unit 1). On V3,
recovery (+170 V) is pins 1-2-3 (unit 2) and mix driver (+180 V) pins 6-7-8
(unit 1). On V5, oscillator (+270 V) is pins 1-2-3 (unit 2) and lamp driver
(+345 V, +5.0 V cathode) pins 6-7-8 (unit 1). On V6, the hot half (+170 V) is
pins 1-2-3 (unit 2) and the cold half (+180 V) pins 6-7-8 (unit 1).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "aa763-dr" / "schematic.kicad_sch"
s = Sch()

TEE = 12.62      # valve centre -> plate tee (pin at 7.62, then a 5 mm lead)
RAIL = 10.5      # plate tee -> rail line (the load resistor stands between)
KDROP = 11.5     # valve centre -> cathode network
CDX = 11.0       # cathode resistor -> its bypass capacitor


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
    """series_h with pin 1 on the right, for a lead that runs right to left."""
    s.sym(lib, ref, val, x, y, rot=270, lx=-3.2, ly=-6.2 if lib == "C" else -6.0)


# ============================ TITLE ==================================
s.note('Not drawn: the heaters and the rectifier filament winding, the pilot light, the AC switch, the ground switch, the fuse, the AC outlet, the standby switch, and the input, reverb, pedal and speaker jacks. Named flags mark where they connect. The first speaker jack has a shorting contact on the drawing.')
s.note('Wires that cross without a dot are not joined. Flags carry only the supply rails, the -35 V line, ground and the terminals of parts not drawn. Rails: B+1 +420 at the output transformer centre tap, +415 at the 6V6 plates · B+2 +415 screens · B+3 +325, node [C] · B+4 node [D], no printed voltage · bias -35 V')
s.note('V1B and V2B share one cathode network, the 820 / 25u drawn at V2B (the drawing\'s boxed [A]). V3A and V3B share the one drawn at V3B (boxed [E]).')

# ============================ THE TWO CHANNELS =======================
YN = 40           # Normal row
YV = 91           # Vibrato row
XA = 54           # input stages
XB = 137          # second stages, one above the other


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

    # Two-knob ladder tone stack + volume, wired as J-FC draws it:
    #   plate -> 250p AND 100k slope;
    #   slope foot -> .1u AND .033u (middle leg);
    #   treble pot CCW sits on the far side of .1u with bass pot wiper;
    #   bass pot is a rheostat above the 6.8k fixed leg;
    #   output is the treble wiper alone.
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
    run((xp + 5.08, t + 6), (xv, t + 6), (xv, y - 3.81))
    s.sym("POT", "VRV" + N, "1M vol", xv, y, lx=2.4, ly=3.6)
    s.gnd(xv, y + 3.81)
    b = stage(vb, "12AX7", XB, y, load2, "100k", rail, unit=1)
    run((xv + 5.08, y), b["g"])
    if bright:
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

# B+4 is one drawn line per row
run((XA, RN), (XB, RN))
s.glabel("B+4", XA, RN, 180)

# Cathode network [A], drawn once at V2B; V1B's cathode comes down to it.
cathode_rc("RKV2", "820", "CKV2", "25u", XB, YV)
s.junction(XB, YV + KDROP)
XKA = 125.5
run((XB, YN + 7.62), (XB, YN + KDROP), (XKA, YN + KDROP), (XKA, YV + KDROP),
    (XB, YV + KDROP))

# ============================ MIX BUS ================================
XBUS = 230
s.series_h("C", "CCN2", ".047u", 151, TN)
run((XB, TN), (147.19, TN))
s.series_h("R", "RMN2", "220k", 166, TN)
run((154.81, TN), (162.19, TN))
run((169.81, TN), (XBUS, TN), (XBUS, TV))

# V2B -> CCV2 .02u -> send node (x=160) -> reverb send (CRS) and dry path (RGD1 4.7M || CBD1 10p).
XS, XM, XD = 160, 178, 196
s.series_h("C", "CCV2", ".02u", 151, TV)
run((XB, TV), (147.19, TV))
run((154.81, TV), (165.19, TV))
s.junction(XS, TV)
s.series_h("R", "RGD1", "4.7M", 169, TV)
s.series_h("C", "CBD1", "10p", 169, TV + 9)
run((172.81, TV), (XM, TV), (XM, YV))
run((XS, TV + 9), (165.19, TV + 9))
run((172.81, TV + 9), (XM, TV + 9))
s.junction(XS, TV + 9)
s.junction(XM, TV + 9)
# mix driver V3A (pins 6-7-8 = unit 1 on J-FC layout)
v3a = stage("V3A", "12AX7", XD, YV, "RLD1", "100k", RV, unit=1)
run((XM, YV), v3a["g"])
s.junction(XM, YV)
s.junction(184, YV)
s.sym("R", "RGD2", "220k", 184, YV + 3.81, ly=1.0)
s.gnd(184, YV + 7.62)
run((XA, RV), (XD, RV))
s.junction(XB, RV)
s.glabel("B+4", XA, RV, 180)
# V3A -> CCD1 .1u -> RMD1 220k -> mix bus; tremolo shunt rises to XT.
XT = 216
s.series_h("C", "CCD1", ".1u", 208, TV)
run((XD, TV), (204.19, TV))
run((211.81, TV), (218.19, TV))
s.series_h("R", "RMD1", "220k", 222, TV)
run((225.81, TV), (XBUS, TV))
s.junction(XT, TV)

# ============================ REVERB ROW =============================
YL = YV + 27.5
YR = YL + 27.62
TR = YR - TEE
s.text("Reverb", 4.5, YR - 15, 1.6)
run((XS, TV), (XS, YL), (121.81, YL))
reversed_h("C", "CRS", "500p", 118, YL)
run((114.19, YL), (34, YL), (34, YR))
X4A, X4B = 46, 70
t4a = s.triode("V4A", "12AT7", X4A, YR)
t4b = s.triode("V4B", "12AT7", X4B, YR)
run((34, YR), t4a["g"])
s.junction(34, YR)
s.sym("R", "RGRD", "1M", 34, YR + 3.81, lx=-7.0, ly=-1.2)
s.gnd(34, YR + 7.62)
s.junction(60, YL)
run((60, YL), (60, YR), t4b["g"])
run(t4a["p"], (X4A, TR), (X4B, TR), t4b["p"])
s.junction(X4B, TR)
XT4 = 97
s.sym("OT_SE", "T4", "125A20B", XT4, TR + 2.54, lx=-5.4, ly=8.0)
run((X4B, TR), (XT4 - 8.89, TR))
run((XT4 - 8.89, TR + 5.08), (XT4 - 8.89, TR + 7))
s.glabel("B+2", XT4 - 8.89, TR + 7, 270)
run((XT4 + 8.89, TR), (XT4 + 10.5, TR))
s.glabel("REVERB TANK", XT4 + 10.5, TR, 0)
s.gnd(XT4 + 8.89, TR + 5.08, rot=0)
run(t4b["k"], (X4B, YR + KDROP), (X4A, YR + KDROP))
cathode_rc("RKRD", "2.2k", "CKRD", "25u", X4A, YR)
s.junction(X4A + CDX, YR + KDROP)
s.junction(X4A, YR + KDROP)

# Recovery V3B (pins 1-2-3 = unit 2 on J-FC layout)
X3B = 134
s.glabel("TANK RET", 118, YR, 180)
t3b = s.triode("V3B", "12AX7", X3B, YR, unit=2)
run((118, YR), t3b["g"])
s.junction(121, YR)
s.sym("R", "RGR1", "220k", 121, YR + 3.81, ly=-0.4)
s.gnd(121, YR + 7.62)
run(t3b["p"], (X3B, TR))
s.junction(X3B, TR)
s.sym("R", "RLR1", "100k", X3B, TR - 3.81)
run((X3B, TR - 7.62), (X3B, TR - 9.8))
s.glabel("B+4", X3B, TR - 9.8, 180)
# Cathode network [E], drawn once here; V3A's cathode comes down to it.
cathode_rc("RKR1", "820", "CKR1", "25u", X3B, YR)
run((XD, YV + 7.62), (XD, YR + KDROP), (X3B + CDX, YR + KDROP))
s.junction(X3B, YR + KDROP)
s.junction(X3B + CDX, YR + KDROP)
# recovery plate -> CCR1 .003u -> reverb level -> RMR 470k -> V3A grid
s.series_h("C", "CCR1", ".003u", 146, TR)
run((X3B, TR), (142.19, TR))
run((149.81, TR), (153, TR), (153, TR + 2.19))
s.sym("POT", "VRREV", "100k rev", 153, TR + 6, lx=2.2, ly=-5.9)
s.gnd(153, TR + 9.81)
s.series_h("R", "RMR", "470k", 171, TR + 6)
run((158.08, TR + 6), (167.19, TR + 6))
run((174.81, TR + 6), (XM, TR + 6), (XM, YV))

# ============================ TREMOLO (V5, excluded) =================
YRAW = YR + 27
YB2 = YRAW + 5.2
YLD = YB2 + 14.5
TT = YLD + 9
YT = TT + TEE
s.text("Tremolo: a running oscillator,", 4.5, YT + 12, 1.4)
s.text("excluded from the DC netlist", 4.5, YT + 15, 1.4)
XPED, XO, XMID, X5A, XSP, X5B = 38, 60, 84, 100, 124, 156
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
# V5A oscillator (pins 1-2-3 = unit 2)
t5a = stage("V5A", "12AX7", X5A, YT, "RTO2", "220k", YB2, unit=2)
run((52.81, YT), t5a["g"])
s.sym("C", "CTO3", ".02u", XMID, YLD + 4.5, lx=2.8, ly=-1.0)
run((XMID, YLD), (XMID, YLD + 0.69))
run((XMID, YLD + 8.31), (XMID, TT), (X5A, TT))
cathode_rc("RKTO1", "2.7k", "CKTO1", "25u", X5A, YT)
s.sym("POT", "VRSPD", "3M speed", XSP, YLD + 6, lx=2.4, ly=-5.9)
run((XSP, YLD + 9.81), (XSP, YLD + 14))
run((XSP + 5.08, YLD + 6), (XSP + 7, YLD + 6), (XSP + 7, YLD + 12), (XSP, YLD + 12))
s.junction(XSP, YLD + 12)
s.sym("R", "RTO1", "100k", XSP, YLD + 17.81, ly=-0.8)
s.gnd(XSP, YLD + 21.62)
# V5B lamp driver (pins 6-7-8 = unit 1); cathode is 56k on J-FC!
t5b = stage("V5B", "12AX7", X5B, YT, "RTO10", "10M", YB2, unit=1)
run((XO, YLD), (XO, YLD - 9), (141, YLD - 9), (141, YT), t5b["g"])
cathode_rc("RKTO2", "56k", "CKTO2", "25u", X5B, YT)
op = s.opto("OPTO", "roach", 190, TT - 2.54, lx=-3.0, ly=-8.4)
run((X5B, TT), op["l2"])
XL = 178
run(op["l1"], (XL, TT - 5.08), (XL, TT - 6.5))
s.sym("R", "RLAMP", "100k", XL, TT - 10.31, lx=-7.6)
run((XL, TT - 14.12), (XL, YB2))
run((X5A, YB2), (XL, YB2))
s.junction(X5B, YB2)
s.glabel("B+2", X5A, YB2, 180)
s.gnd(*op["p2"])
s.sym("POT", "VRINT", "50k int", XT, TT - 5.08, mirror="y", lx=-8.0, ly=-5.9)
run(op["p1"], (XT - 5.08, TT - 5.08))
run((XT, TV), (XT, TT - 8.89))
s.gnd(XT, TT - 1.27)

# ============================ PHASE INVERTER (LTP) ===================
XPI = 272
YA = YN + 21
YJ = YA + 15
YB = YA + 30
s.text("Phase inverter", XPI - 36, YA - 17, 1.6)
# V6A hot (pins 1-2-3 = unit 2), V6B cold (pins 6-7-8 = unit 1).
t6a = s.triode("V6A", "12AT7", XPI, YA, unit=2)
s.sym("TRIODE", "V6B", "12AT7", XPI, YB, mirror="x", lx=6.0, ly=4.0, unit=1)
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
# J-FC returns the 27k tail to the 820/47 feedback node, not to ground.
reversed_h("R", "RT2", "27k", XC, YJ)
run((XC + 3.81, YJ), (XG, YJ))
YNF = YB + 28
run((XC - 3.81, YJ), (XF, YJ), (XF, YNF + 1))
s.junction(XF, YB)
s.junction(XF, YNF)
s.sym("R", "RNF2", "47", XF, YNF + 4.81, ly=-0.8)
s.gnd(XF, YNF + 8.62)
reversed_h("R", "RNFB", "820", XC, YNF)
run((XF, YNF), (XC - 3.81, YNF))
# Both PI plate loads are 100k 5% on J-FC!
for ty, d, ref, val in ((TA, -1, "RLPA", "100k 5%"), (TB, 1, "RLPB", "100k 5%")):
    run((XPI, ty - d * 5), (XPI, ty))
    s.junction(XPI, ty)
    (s.sym if d < 0 else upended)("R", ref, val, XPI, ty + d * 3.81, lx=2.2, ly=-1.2)
    run((XPI, ty + d * 7.62), (XPI, ty + d * 9.8))
    s.glabel("B+3", XPI, ty + d * 9.8, 180)

# ============================ OUTPUT STAGE ===========================
# Neither page of J-FC draws 1.5k grid stoppers on the 6V6GT sockets.
XGL, XO6, XS2, XPL = XPI + 24, XPI + 50, XPI + 75, XPI + 81
s.text("Output", XO6, YA - 28, 1.6)
s.pentode("V7", "6V6GT", XO6, TA)
s.sym("PENTODE", "V8", "6V6GT", XO6, TB + 0.635, mirror="x", lx=6.2, ly=5.2)
for ty, d, cref, gref, rref in ((TA, 1, "C1", "RGL1", "RS1"),
                                (TB, -1, "C2", "RGL2", "RS2")):
    s.series_h("C", cref, ".1u", XPI + 14, ty)
    run((XPI, ty), (XPI + 10.19, ty))
    run((XPI + 17.81, ty), (XO6 - 7.62, ty))
    s.junction(XGL, ty)
    (s.sym if d > 0 else upended)("R", gref, "220k 5%", XGL, ty + d * 6, lx=-7.0, ly=-1.2)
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
s.note('PT 125P23B 330-0-330 (125P33A on the export model), GZ34 full-wave, choke 125C3A. The standby switch sits between C10 and the output transformer centre tap.')
s.note('CDEATH hangs from the pole of the ground switch, which joins it to either mains lead ahead of the AC switch and the fuse. Modern builds leave it out.')
XPT, YP = 250, YRAW + 34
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
va = s.diode_tube("V9A", "GZ34", XVA, yv, lx=6.0, ly=-3.4)
vb = s.diode_tube("V9B", "GZ34", XVB, yv, lx=-10.8, ly=1.0)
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
s.series_h("R", "RD2", "10k", x10 + 56.5, YK)
run((x10 + 60.31, YK), (x10 + 67, YK))
for cref, rail, x in nodes:
    s.junction(x, YK)
    s.sym("C", cref, "16u", x, YK + 3.81, lx=2.8, ly=0.6)
    s.gnd(x, YK + 7.62)
    run((x, YK), (x, YK - 2.5))
    s.glabel(rail, x, YK - 2.5, 90)

# ============================ BIAS SUPPLY ===========================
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
