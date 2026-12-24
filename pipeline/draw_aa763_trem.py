#!/usr/bin/env python3
"""Generate amps/aa763-trem/schematic.kicad_sch from the stage-template library.

Values per the published Fender "TREMOLUX-AMP AA763" (drawing code I-FC)
schematic and layout (see amps/aa763-trem/meta.yaml). Redrawn from circuit
facts — never traced from a factory drawing.

One connected circuit, read left to right:
  - Top row: Normal channel (V1, 7025/12AX7) -> 2-knob TB stack -> switched
    120 pF bright cap -> V1B -> 0.047u -> 220k mixer -> mix bus.
  - Second row: Vibrato channel (V2, 7025/12AX7) -> 2-knob TB stack -> switched
    120 pF bright cap -> V2B -> 0.1u -> (tremolo shunt) -> 220k mixer -> mix bus.
  - Shared cathode network [C] (RKA 820 / CKA 25u) drawn once at V2B, with
    V1B's cathode wired down to it.
  - Tremolo row (V3, 12AX7, excluded from DC netlist): phase-shift oscillator
    V3A + neon-lamp driver V3B + optocoupler photocell to VRINT (50k-RA).
  - Right: 12AT7 LTP phase inverter (V4, matched 100k 5% plate loads, 27k tail,
    820/100 NFB) -> 6L6GC push-pull output pair (V5/V6, no grid stoppers,
    470 1W screens) -> output transformer T3 (125A6A).
  - Bottom right: power supply (T1 125P26A 325-0-325, export 125P31A; GZ34 V7;
    dual 16u reservoir; choke T2 125C3A; 10k/10k droppers to +340/+300) with
    the fixed-bias supply above T1 (470 1W, Si diode, 25u 50V + to ground,
    10k-L pot, 22k to ground -> -45 V).

Socket basing from the factory layout (page 2):
  - V1/V2 (7025): input stage on pins 1-2-3 (unit 2), 2nd stage on pins 6-7-8
    (unit 1), sharing cathode pin 8 (box [C]).
  - V3 (12AX7 tremolo): oscillator on pins 1-2-3 (unit 2), lamp driver on
    pins 6-7-8 (unit 1).
  - V4 (12AT7 PI): hot (500p input) on pins 1-2-3 (unit 2), cold (0.1u 200V
    input) on pins 6-7-8 (unit 1).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "aa763-trem" / "schematic.kicad_sch"
s = Sch()

TEE = 12.62      # valve centre -> plate tee
RAIL = 10.5      # plate tee -> rail line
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
    """series_h with pin 1 on the right, for a lead running right to left."""
    s.sym(lib, ref, val, x, y, rot=270, lx=-3.2, ly=-6.2 if lib == "C" else -6.0)


# ============================ NOTES ==================================
s.note('Not drawn: heaters and rectifier filament winding, pilot light, AC switch, ground switch, 2 A slow-blow fuse, AC receptacle, standby switch, and input, pedal and speaker jacks. Named flags mark where they connect.')
s.note('Wires that cross without a dot are not joined. Rails: B+1 +415 at OT centre tap · B+2 +410 node [A] (screens, tremolo) · B+3 +340 (PI plates) · B+4 +300 node [B] (7025 plates) · bias -45 V (raw -55 V).')
s.note('V1B and V2B share one cathode network, RKA 820 / CKA 25u drawn at V2B (boxed [C]). Tremolo bottle V3 is a running oscillator, excluded from the DC netlist.')

# ============================ THE TWO CHANNELS =======================
YN = 42           # Normal row
YV = 104          # Vibrato row
XA = 54           # input stages (V1A, V2A)
XB = 158          # second stages (V1B, V2B)


def channel(y, sfx, j1, j2, va, vb, rleak, load1, load2, rk, ck, cbr, swb):
    """Input jacks -> first triode -> two-knob stack -> vol + bright -> 2nd triode."""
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

    # Two-knob tone stack + volume + switched 120 pF bright cap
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
    s.series_h("C", "CB" + N + "2", ".047u", xc, t + 24)
    run((88.81, t + 24), (xp, t + 24))
    run((xp, t + 21.81), (xp, t + 24.69))
    s.junction(xp, t + 24)
    s.sym("R", "RSL" + N, "6.8k", xp, t + 28.5, ly=-0.6)
    s.gnd(xp, t + 32.31)

    # treble wiper -> volume top; wiper -> 2nd stage grid
    run((xp + 5.08, t + 6), (xv, t + 6), (xv, y - 3.81))
    s.sym("POT", "VRV" + N, "1M vol", xv, y, lx=2.4, ly=3.6)
    s.gnd(xv, y + 3.81)
    # switched 120 pF bright cap across volume top lug and wiper
    s.junction(xv, t + 6)
    cl, cr = s.series_h("C", cbr, "120p", xv + 9, t + 6)
    run((xv, t + 6), (cl, t + 6))
    swl, swr = s.switch(swb, "Bright", xv + 21, t + 6)
    run((cr, t + 6), (swl, t + 6))
    run((swr, t + 6), (xv + 28, t + 6), (xv + 28, y))
    s.junction(xv + 28, y)

    b = stage(vb, "12AX7", XB, y, load2, "100k", rail, unit=1)
    run((xv + 5.08, y), b["g"])
    return t, rail


s.text("Normal channel", 4.5, YN - 17, 1.6)
TN, RN = channel(YN, "n", "NORM 1", "NORM 2", "V1A", "V1B", "RGN1", "RLN1", "RLN2",
                 "RKN1", "CKN1", "CBRN", "SWBN")
s.text("Vibrato channel", 4.5, YV - 17, 1.6)
TV, RV = channel(YV, "v", "VIB 1", "VIB 2", "V2A", "V2B", "RGV1", "RLV1", "RLV2",
                 "RKV1", "CKV1", "CBRV", "SWBV")

# B+4 ([B], +300 V) rail along both rows
for r_y in (RN, RV):
    run((XA, r_y), (XB, r_y))
    s.glabel("B+4", XA, r_y, 180)

# Shared cathode network [C], drawn once at V2B; V1B drops straight down to it.
cathode_rc("RKA", "820", "CKA", "25u", XB, YV)
s.junction(XB, YV + KDROP)
XKA = XB - 11.5
run((XB, YN + 7.62), (XB, YN + KDROP), (XKA, YN + KDROP), (XKA, YV + KDROP),
    (XB, YV + KDROP))

# ============================ MIX BUS ================================
# Normal: V1B -> CCN2 .047u -> RMN2 220k -> mix bus
# Vibrato: V2B -> CCV2 .1u -> XT (tremolo shunt) -> RMV2 220k -> mix bus
XBUS = 216
s.series_h("C", "CCN2", ".047u", 174, TN)
run((XB, TN), (170.19, TN))
s.series_h("R", "RMN2", "220k", 198, TN)
run((177.81, TN), (194.19, TN))
run((201.81, TN), (XBUS, TN), (XBUS, TV))

XT = 186
s.series_h("C", "CCV2", ".1u", 174, TV)
run((XB, TV), (170.19, TV))
run((177.81, TV), (194.19, TV))
s.junction(XT, TV)
s.series_h("R", "RMV2", "220k", 198, TV)
run((201.81, TV), (XBUS, TV))

# ============================ TREMOLO (V3, excluded) =================
YRAW = YV + 30             # raw bias lane (-55 V), runs from bias supply to 2.2M
YB2 = YRAW + 6             # B+2 (+410 V, node [A]) for tremolo
YLD = YB2 + 16             # phase-shift ladder line
TT = YLD + 9               # plate tees
YT = TT + TEE
s.text("Tremolo (V3, running oscillator —", 4.5, YT + 13, 1.4)
s.text("excluded from the DC netlist)", 4.5, YT + 16, 1.4)
XPED, XO, XMID, X3A, XSP, X3B = 34, 56, 80, 96, 120, 152
s.glabel("VIB PEDAL", 30, YLD, 180)
run((30, YLD), (41.19, YLD))
s.junction(XPED, YLD)
upended("R", "RTOG", "2.2M", XPED, YRAW + 7.0)
run((XPED, YRAW), (XPED, YRAW + 3.19))
run((XPED, YRAW + 10.81), (XPED, YT), (41.19, YT))
s.series_h("R", "RTOG2", "1M", 45, YLD)
run((48.81, YLD), (64.19, YLD))
s.series_h("R", "RTOG3", "1M", 45, YT)
s.junction(XO, YLD)
s.junction(XO, YT)
s.sym("C", "CTO1", ".01u", XO, (YLD + YT) / 2, lx=2.8, ly=-1.0)
run((XO, YLD), (XO, (YLD + YT) / 2 - 3.81))
run((XO, (YLD + YT) / 2 + 3.81), (XO, YT))
s.series_h("C", "CTO2", ".01u", 68, YLD)
run((71.81, YLD), (XSP, YLD), (XSP, YLD + 2.19))
s.junction(XMID, YLD)

# V3A oscillator (unit 2): 220k plate load from B+2 (+410 V)
t3a = stage("V3A", "12AX7", X3A, YT, "RTO2", "220k", YB2, unit=2)
run((48.81, YT), t3a["g"])
s.sym("C", "CTO3", ".02u", XMID, YLD + 4.5, lx=2.8, ly=-1.0)
run((XMID, YLD), (XMID, YLD + 0.69))
run((XMID, YLD + 8.31), (XMID, TT), (X3A, TT))
cathode_rc("RKTO1", "2.7k", "CKTO1", "25u", X3A, YT)

# Speed control: 3M-RA rheostat + 100k to ground
s.sym("POT", "VRSPD", "3M speed", XSP, YLD + 6, lx=2.4, ly=-5.9)
run((XSP, YLD + 9.81), (XSP, YLD + 14))
run((XSP + 5.08, YLD + 6), (XSP + 7, YLD + 6), (XSP + 7, YLD + 12), (XSP, YLD + 12))
s.junction(XSP, YLD + 12)
s.sym("R", "RTO1", "100k", XSP, YLD + 17.81, ly=-0.8)
s.gnd(XSP, YLD + 21.62)

# V3B lamp driver (unit 1): 10M feed from B+2, 56k || 25u cathode
t3b = stage("V3B", "12AX7", X3B, YT, "RTO10", "10M", YB2, unit=1)
run((XO, YLD), (XO, YLD - 9), (137, YLD - 9), (137, YT), t3b["g"])
cathode_rc("RKTO2", "56k", "CKTO2", "25u", X3B, YT)

# Optocoupler + Intensity (50k-RA) dropping from XT on the Vibrato row
op = s.opto("OPTO", "roach", 174, TT - 2.54, lx=-3.0, ly=-8.4)
run((X3B, TT), op["l2"])
XL = 166
run(op["l1"], (XL, TT - 5.08), (XL, TT - 6.5))
s.sym("R", "RLAMP", "100k", XL, TT - 10.31, lx=-7.6)
run((XL, TT - 14.12), (XL, YB2))
run((X3A, YB2), (XL, YB2))
s.junction(X3B, YB2)
s.glabel("B+2", X3A, YB2, 180)
s.gnd(*op["p2"])
s.sym("POT", "VRINT", "50k int", XT, TT - 5.08, mirror="y", lx=-8.0, ly=-5.9)
run(op["p1"], (XT - 5.08, TT - 5.08))
run((XT, TV), (XT, TT - 8.89))
s.gnd(XT, TT - 1.27)

# ============================ PHASE INVERTER (LTP) ===================
XPI = 260
YA = YN + 22                  # hot half (V4A, unit 2)
YJ = YA + 15                  # tail junction
YB = YA + 30                  # cold half (V4B, unit 1)
s.text("Phase inverter", XPI - 36, YA - 18, 1.6)
t4a = s.triode("V4A", "12AT7", XPI, YA, unit=2)
s.sym("TRIODE", "V4B", "12AT7", XPI, YB, mirror="x", lx=6.0, ly=4.0, unit=1)
TA, TB = YA - TEE, YB + TEE
run((XPI, YA + 7.62), (XPI, YB - 7.62))
s.junction(XPI, YJ)

XG, XC, XF = XPI - 16, XPI - 26, XPI - 36
s.junction(XBUS, YA)
s.series_h("C", "CPIA", "500p", XC, YA)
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
YNF = YB + 28
run((XC - 3.81, YJ), (XF, YJ), (XF, YNF + 1))
s.junction(XF, YB)
s.junction(XF, YNF)
s.sym("R", "RFB1", "100", XF, YNF + 4.81, ly=-0.8)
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

# ============================ OUTPUT STAGE (6L6GC) ===================
# No series grid stoppers on AA763 Tremolux: couplers feed pin 5 directly.
XGL, XO6, XS2, XPL = XPI + 24, XPI + 46, XPI + 71, XPI + 77
s.text("Output", XO6, YA - 28, 1.6)
s.pentode("V5", "6L6GC", XO6, TA)
s.sym("PENTODE", "V6", "6L6GC", XO6, TB + 0.635, mirror="x", lx=6.2, ly=5.2)
for ty, d, cref, gref, rref in ((TA, 1, "C1", "RGL1", "RS1"),
                                (TB, -1, "C2", "RGL2", "RS2")):
    s.series_h("C", cref, ".1u", XPI + 14, ty)
    run((XPI, ty), (XPI + 10.19, ty))
    run((XPI + 17.81, ty), (XO6 - 7.62, ty))
    s.junction(XGL, ty)
    (s.sym if d > 0 else upended)("R", gref, "220k 5%", XGL, ty + d * 6, lx=-8.2, ly=-1.2)
    run((XGL, ty), (XGL, ty + d * 2.19))
    run((XGL, ty + d * 9.81), (XGL, YJ))
    # cathode to ground
    run((XO6, ty + d * 6.985), (XO6, YJ))
    # screen via 470 1W to B+2 (+410 V)
    gy = ty - d * 1.27
    s.series_h("R", rref, "470 1W", XO6 + 18, gy)
    run((XO6 + 7.62, gy), (XO6 + 14.19, gy))
    run((XO6 + 21.81, gy), (XS2, gy), (XS2, YJ))
    # plate to OT primary
    py = ty - d * 8.255
    run((XO6, py), (XO6, py - d * 4.5), (XPL, py - d * 4.5), (XPL, YJ - d * 5.08))
s.junction(XGL, YJ)
run((XGL, YJ), (XGL + 3, YJ))
s.glabel("-45V", XGL + 3, YJ, 0)
s.junction(XO6, YJ)
run((XO6, YJ), (XO6 + 5, YJ))
s.gnd(XO6 + 5, YJ, rot=0)
s.junction(XS2, YJ)
run((XS2, YJ), (XS2 - 3, YJ))
s.glabel("B+2", XS2 - 3, YJ, 180)
XOT = XPL + 13
s.sym("OT_PP", "T3", "125A6A", XOT, YJ, ly=-13.2)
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
s.note('PT 125P26A 325-0-325 (125P31A on export model), GZ34 full-wave, choke 125C3A, OT 125A6A. Ground-switch cap CDEATH reads ".047-600V" on schematic, ".05-600" on layout.')
XPT, YP = 238, YRAW + 36
s.text("Power supply", XPT + 32, YP - 13, 1.6)
pt = s.pt("T1", "125P26A", XPT, YP, tap=True)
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

# Parallel reservoir pair C10 + C11 (B+1, +415 V), choke T2, C12 (B+2, +410 V),
# RD1 10k, C13 (B+3, +340 V), RD2 10k, C14 (B+4, +300 V)
x10 = XVA + 10
s.junction(x10, YK)
s.sym("C", "C10", "16u", x10, YK + 3.81, lx=2.8, ly=0.6)
s.gnd(x10, YK + 7.62)
run((x10, YK), (x10, YK - 2.5))
s.glabel("B+1", x10, YK - 2.5, 90)
x11 = x10 + 13
s.junction(x11, YK)
s.sym("C", "C11", "16u", x11, YK + 3.81, lx=2.8, ly=0.6)
s.gnd(x11, YK + 7.62)
x12, x13, x14 = x11 + 25, x11 + 46, x11 + 67
s.sym("CHOKE", "T2", "125C3A", x11 + 12.5, YK, lx=-4.0, ly=-6.4)
run((XVB, YK), (x11 + 7.42, YK))
run((x11 + 17.58, YK), (x12 + 6.69, YK))
s.series_h("R", "RD1", "10k", x11 + 35.5, YK)
run((x11 + 39.31, YK), (x11 + 52.69, YK))
s.series_h("R", "RD2", "10k", x11 + 56.5, YK)
run((x11 + 60.31, YK), (x14, YK))
for cref, rail, x in (("C12", "B+2", x12), ("C13", "B+3", x13), ("C14", "B+4", x14)):
    s.junction(x, YK)
    s.sym("C", cref, "16u", x, YK + 3.81, lx=2.8, ly=0.6)
    s.gnd(x, YK + 7.62)
    run((x, YK), (x, YK - 2.5))
    s.glabel(rail, x, YK - 2.5, 90)

# ============================ BIAS SUPPLY ===========================
s.text("Bias supply (25u 50 V, + to ground)", XPT - 31, YRAW - 10, 1.4)
XTAP = XPT + 19
run(pt["tap"], (XPT + 11, pt["tap"][1]), (XPT + 11, YRAW + 8), (XTAP, YRAW + 8),
    (XTAP, YRAW), (XTAP - 4.19, YRAW))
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
s.sym("POT", "VRBAL", "10k bias", XBAL, YRAW + 6, lx=2.4, ly=3.6)
run((XBAL, YRAW + 9.81), (XBAL, YRAW + 12))
run((XBAL + 5.08, YRAW + 6), (XBAL + 9, YRAW + 6))
s.glabel("-45V", XBAL + 9, YRAW + 6, 0)
s.sym("R", "RBAL", "22k", XBAL, YRAW + 15.81, ly=0.6)
s.gnd(XBAL, YRAW + 19.62)

# ============================ DEATH CAP =============================
XCD, YCD = XPT - 6, YP + 17
s.glabel("GND SW POLE", XCD - 5, YCD, 180)
s.series_h("C", "CDEATH", ".047u", XCD, YCD)
run((XCD - 5, YCD), (XCD - 3.81, YCD))
s.gnd(XCD + 3.81, YCD)

s.write(OUT)
print(f"wrote {OUT}")
