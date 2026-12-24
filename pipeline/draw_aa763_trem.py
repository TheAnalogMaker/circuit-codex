#!/usr/bin/env python3
"""Generate amps/aa763-trem/schematic.kicad_sch from the stage-template library.

Values per both pages of the published Fender "TREMOLUX-AMP AA763" (drawing
code I-FC) schematic and layout (see amps/aa763-trem/meta.yaml). Redrawn from
circuit facts — never traced from a factory drawing.

One connected circuit, read left to right:
  - Top row: Normal channel (JN1/JN2 switched jacks, V1 7025) -> 2-knob TB
    stack (VRBN clockwise lug bare per layout) -> switched 120 pF bright cap
    -> V1B -> 0.047u -> 220k mixer -> mix bus.
  - Second row: Vibrato channel (JV1/JV2 switched jacks, V2 7025) -> 2-knob TB
    stack (VRBV clockwise lug bare per layout) -> switched 120 pF bright cap
    -> V2B -> 0.1u -> (tremolo shunt) -> 220k mixer -> mix bus.
  - Shared cathode network [C] (RKA 820 / CKA 25u) drawn once at V2B, with
    V1B's cathode wired down to it.
  - Tremolo row (V3, 12AX7, excluded from DC netlist): grounded RCA pedal jack
    JVIB, phase-shift oscillator V3A with its grid tied directly to neon-lamp
    driver V3B's grid (both pages), optocoupler photocell to VRINT (50k-RA).
  - Right: 12AT7 LTP phase inverter (V4, matched 100k 5% plate loads, 27k tail,
    820/100 NFB) -> 6L6GC push-pull output pair (V5/V6, no grid stoppers,
    470 1W screens) -> output transformer T3 (125A6A) -> switched main speaker
    jack JSPK + extension jack JEXT.
  - Bottom right: mains side (SW1 AC switch, F1 2 A slow-blow fuse, SW3
    two-position SPDT ground switch + CDEATH .047u 600V), power transformer T1
    (125P26A 325-0-325, export 125P31A), GZ34 V7, dual parallel 16u 450V
    reservoir caps C10/C11 ahead of standby switch SW2, choke T2 (125C3A),
    10k/10k droppers to +340/+300, and the fixed-bias supply above T1
    (470 1W, bias diode, 25u 50V + to ground, 10k-L pot, 22k to ground -> -45 V).

Socket basing from the factory layout (page 2):
  - V1/V2 (7025): input stage on pins 1-2-3 (unit 2), 2nd stage on pins 6-7-8
    (unit 1), sharing cathode pin 8 (box [C]).
  - V3 (12AX7 tremolo): oscillator on pins 1-2-3 (unit 2), lamp driver on
    pins 6-7-8 (unit 1), grids strapped pin 2 to pin 7.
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


def input_pair(ch, y, j1, j2, r1, r2, rleak, gx):
    """Two switched jacks, a 68k from each tip to the grid, 1M at jack 1's tip.
    Jack 2's contact rests on jack 1's tip, jack 1's on ground (both pages)."""
    gb = gx - 6.0
    ja = s.jack_sw(j2, f"{ch} in 2", 14, y - 6.54, mirror=True, lx=-8.5, ly=-7.0)
    jb = s.jack_sw(j1, f"{ch} in 1", 14, y + 6.54, mirror=True, lx=-8.5, ly=-7.0)
    for j in (ja, jb):
        sx, sy = j["sleeve"]
        s.wire(sx, sy, 22, sy)
        s.wire(22, sy, 22, sy + 2.5)
        s.gnd(22, sy + 2.5)
    for j, ref in ((ja, r2), (jb, r1)):
        ty = j["tip"][1]
        s.wire(j["tip"][0], ty, 26, ty)
        left, right = s.series_h("R", ref, "68k", 35, ty)
        s.wire(26, ty, left, ty)
        s.wire(right, ty, gb, ty)
        s.wire(gb, ty, gb, y)
    y1 = jb["tip"][1]
    s.junction(26, y1)
    s.sym("R", rleak, "1M", 26, y1 + 3.81, lx=2.4, ly=0.0)
    s.gnd(26, y1 + 7.62)
    nx, ny = ja["norm"]
    s.wire(nx, ny, 26, ny)
    s.wire(26, ny, 26, y1)
    nx, ny = jb["norm"]
    s.wire(nx, ny, 22, ny)
    s.wire(22, ny, 22, jb["sleeve"][1])
    s.junction(22, jb["sleeve"][1])
    s.junction(gb, y)
    s.wire(gb, y, gx, y)


# ============================ NOTES ==================================
s.note('Omitted: the 5 V rectifier filament winding, the 6.3 V heater winding (centre tap grounded), the pilot light, the AC convenience outlet across the mains cord, and the twin parallel speakers. Jacks are drawn with nothing plugged in.')
s.note('Wires that cross without a dot are not joined. Rails: B+1 +415 at OT centre tap (post-standby) · B+2 +410 node [A] (screens, tremolo) · B+3 +340 (PI plates, schematic only) · B+4 +300 node [B] (7025 plates) · bias -45 V (raw -55 V).')
s.note('V1B and V2B share one cathode network, RKA 820 / CKA 25u drawn at V2B (boxed [C]). Both 250k-A Bass pots leave their clockwise lug bare per the layout page. Tremolo bottle V3 is a running oscillator, excluded from the DC netlist.')

# ============================ THE TWO CHANNELS =======================
YN = 42           # Normal row
YV = 104          # Vibrato row
XA = 62           # input stages (V1A, V2A)
XB = 166          # second stages (V1B, V2B)


def channel(y, ch, sfx, j1, j2, va, vb, rleak, load1, load2, rk, ck, cbr, swb):
    """Input jacks -> first triode -> two-knob stack -> vol + bright -> 2nd triode."""
    t = y - TEE
    rail = t - RAIL
    a = stage(va, "7025", XA, y, load1, "100k", rail, unit=2)
    input_pair(ch, y, j1, j2, "R1" + sfx, "R2" + sfx, rleak, a["g"][0])
    cathode_rc(rk, "1.5k", ck, "25u 25V", XA, y)

    # Two-knob tone stack + volume + switched 120 pF bright cap.
    # Both 250k-A Bass pots are wired lug for lug as the layout wires them:
    # wiper on the 0.1u / Treble cold-lug node, CCW lug (pin 3) on the 0.047u /
    # 6.8k foot, and CW lug (pin 1) left bare (waived in sch_open_pins.yaml).
    N = sfx.upper()
    xa, xc, xp, xv = 84, 93, 104, 120
    run((XA, t), (89.19, t))
    s.junction(xa, t)
    s.series_h("C", "CT" + N, "250p", xc, t)
    run((96.81, t), (xp, t), (xp, t + 2.19))
    s.sym("POT", "VRT" + N, "250k-A", xp, t + 6, lx=2.2, ly=-5.9)
    run((xp, t + 9.81), (xp, t + 12))
    s.junction(xp, t + 12)
    s.sym("R", "RS" + N, "100k", xa, t + 6, lx=-7.4, ly=-1.2)
    run((xa, t), (xa, t + 2.19))
    run((xa, t + 9.81), (xa, t + 24), (89.19, t + 24))
    s.junction(xa, t + 12)
    s.series_h("C", "CB" + N, ".1u", xc, t + 12)
    run((xa, t + 12), (89.19, t + 12))
    run((96.81, t + 12), (xp, t + 12))
    s.sym("POT", "VRB" + N, "250k-A", xp, t + 18, lx=2.6, ly=3.6)
    run((xp, t + 12), (xp + 8, t + 12), (xp + 8, t + 18), (xp + 5.08, t + 18))
    s.series_h("C", "CB" + N + "2", ".047u", xc, t + 24)
    run((96.81, t + 24), (xp, t + 24))
    run((xp, t + 21.81), (xp, t + 24.69))
    s.junction(xp, t + 24)
    s.sym("R", "RSL" + N, "6.8k", xp, t + 28.5, ly=-0.6)
    s.gnd(xp, t + 32.31)

    # treble wiper -> volume top; wiper -> 2nd stage grid
    run((xp + 5.08, t + 6), (xv, t + 6), (xv, y - 3.81))
    s.sym("POT", "VRV" + N, "1M-A", xv, y, lx=2.4, ly=3.6)
    s.gnd(xv, y + 3.81)
    # switched 120 pF bright cap across volume top lug and wiper
    s.junction(xv, t + 6)
    cl, cr = s.series_h("C", cbr, "120p", xv + 9, t + 6)
    run((xv, t + 6), (cl, t + 6))
    swl, swr = s.switch(swb, "Bright", xv + 21, t + 6)
    run((cr, t + 6), (swl, t + 6))
    run((swr, t + 6), (xv + 28, t + 6), (xv + 28, y))
    s.junction(xv + 28, y)

    b = stage(vb, "7025", XB, y, load2, "100k", rail, unit=1)
    run((xv + 5.08, y), b["g"])
    return t, rail


s.text("Normal channel", 4.5, YN - 17, 1.6)
TN, RN = channel(YN, "Norm.", "n", "JN1", "JN2", "V1A", "V1B", "RGN1", "RLN1", "RLN2",
                 "RKN1", "CKN1", "CBRN", "SWBN")
s.text("Vibrato channel", 4.5, YV - 17, 1.6)
TV, RV = channel(YV, "Vib.", "v", "JV1", "JV2", "V2A", "V2B", "RGV1", "RLV1", "RLV2",
                 "RKV1", "CKV1", "CBRV", "SWBV")

# B+4 ([B], +300 V) rail along both rows
for r_y in (RN, RV):
    run((XA, r_y), (XB, r_y))
    s.glabel("B+4", XA, r_y, 180)

# Shared cathode network [C], drawn once at V2B; V1B drops straight down to it.
cathode_rc("RKA", "820", "CKA", "25u 25V", XB, YV)
s.junction(XB, YV + KDROP)
XKA = XB - 11.5
run((XB, YN + 7.62), (XB, YN + KDROP), (XKA, YN + KDROP), (XKA, YV + KDROP),
    (XB, YV + KDROP))

# ============================ MIX BUS ================================
# Normal: V1B -> CCN2 .047u -> RMN2 220k -> mix bus
# Vibrato: V2B -> CCV2 .1u -> XT (tremolo shunt) -> RMV2 220k -> mix bus
XBUS = 224
s.series_h("C", "CCN2", ".047u", 182, TN)
run((XB, TN), (178.19, TN))
s.series_h("R", "RMN2", "220k", 206, TN)
run((185.81, TN), (202.19, TN))
run((209.81, TN), (XBUS, TN), (XBUS, TV))

XT = 194
s.series_h("C", "CCV2", ".1u", 182, TV)
run((XB, TV), (178.19, TV))
run((185.81, TV), (202.19, TV))
s.junction(XT, TV)
s.series_h("R", "RMV2", "220k", 206, TV)
run((209.81, TV), (XBUS, TV))

# ============================ TREMOLO (V3, excluded) =================
YRAW = YV + 30             # raw bias lane (-55 V), runs from bias supply to 2.2M
YB2 = YRAW + 6             # B+2 (+410 V, node [A]) for tremolo
YLD = YB2 + 16             # phase-shift ladder line
TT = YLD + 9               # plate tees
YT = TT + TEE
s.text("Tremolo (V3, running oscillator — excluded from DC netlist)", 4.5, YT + 28, 1.4)
XPED, XO, XMID, X3A, XSP, X3B = 38, 60, 84, 104, 128, 160

# Grounded RCA vibrato pedal jack (closing the footswitch grounds the pedal node
# to enable the oscillator; open lets RTOG 2.2M to -55 V cut off V3A and V3B).
jvib = s.jack("JVIB", "vib. pedal", 14, YLD + 2.54, mirror=True, lx=-8.5, ly=-2.5)
run(jvib["tip"], (45.19, YLD))
run(jvib["sleeve"], (24, YLD + 5.08))
s.gnd(24, YLD + 5.08, 0)
s.junction(XPED, YLD)
upended("R", "RTOG", "2.2M", XPED, YRAW + 7.0)
run((XPED, YRAW), (XPED, YRAW + 3.19))
run((XPED, YRAW + 10.81), (XPED, YT), (45.19, YT))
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

# V3A oscillator (unit 2, pins 1-2-3): 220k plate load from B+2 (+410 V)
t3a = stage("V3A", "12AX7", X3A, YT, "RTO2", "220k", YB2, unit=2)
run((52.81, YT), t3a["g"])
s.sym("C", "CTO3", ".02u", XMID, YLD + 4.5, lx=2.8, ly=-1.0)
run((XMID, YLD), (XMID, YLD + 0.69))
run((XMID, YLD + 8.31), (XMID, TT), (X3A, TT))
cathode_rc("RKTO1", "2.7k", "CKTO1", "25u 25V", X3A, YT)

# Speed control: 3M-RA rheostat (wiper strapped to CCW lug per layout) + 100k to ground
s.sym("POT", "VRSPD", "3M-RA", XSP, YLD + 6, lx=2.4, ly=-5.9)
run((XSP, YLD + 9.81), (XSP, YLD + 14))
run((XSP + 5.08, YLD + 6), (XSP + 7, YLD + 6), (XSP + 7, YLD + 12), (XSP, YLD + 12))
s.junction(XSP, YLD + 12)
s.sym("R", "RTO1", "100k", XSP, YLD + 17.81, ly=-0.8)
s.gnd(XSP, YLD + 21.62)

# V3B lamp driver (unit 1, pins 6-7-8): grid tied directly to V3A's grid on both
# pages (jumpered pin 2 to pin 7 across the socket on p. 2); routed below V3A's
# cathode network so it crosses no body or ground symbol.
t3b = stage("V3B", "12AX7", X3B, YT, "RTO10", "10M", YB2, unit=1)
XG3 = X3A - 12
s.junction(XG3, YT)
run((XG3, YT), (XG3, YT + 24), (X3B - 12, YT + 24), (X3B - 12, YT), t3b["g"])
cathode_rc("RKTO2", "56k", "CKTO2", "25u 25V", X3B, YT)

# Optocoupler + Intensity (50k-RA) dropping from XT on the Vibrato row
op = s.opto("OPTO", "roach", 182, TT - 2.54, lx=-3.0, ly=-8.4)
run((X3B, TT), op["l2"])
XL = 174
run(op["l1"], (XL, TT - 5.08), (XL, TT - 6.5))
s.sym("R", "RLAMP", "100k", XL, TT - 10.31, lx=-7.6)
run((XL, TT - 14.12), (XL, YB2))
run((X3A, YB2), (XL, YB2))
s.junction(X3B, YB2)
s.glabel("B+2", X3A, YB2, 180)
s.gnd(*op["p2"])
s.sym("POT", "VRINT", "50k-RA", XT, TT - 5.08, mirror="y", lx=-8.0, ly=-5.9)
run(op["p1"], (XT - 5.08, TT - 5.08))
run((XT, TV), (XT, TT - 8.89))
s.gnd(XT, TT - 1.27)

# ============================ PHASE INVERTER (LTP) ===================
XPI = 268
YA = YN + 22                  # hot half (V4A, unit 2, pins 1-2-3)
YJ = YA + 15                  # tail junction
YB = YA + 30                  # cold half (V4B, unit 1, pins 6-7-8)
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
s.series_h("C", "CPIB", ".1u 200V", XC, YB)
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

# Output transformer T3 + main switched speaker jack JSPK + ext jack JEXT
XOT = XPL + 13
s.sym("OT_PP", "T3", "125A6A", XOT, YJ, ly=-13.2)
run((XPL, YJ - 5.08), (XOT - 8.89, YJ - 5.08))
run((XPL, YJ + 5.08), (XOT - 8.89, YJ + 5.08))
s.glabel("B+1", XOT - 8.89, YJ, 180)
XSEC = XOT + 14.5
run((XOT + 8.89, YJ - 2.54), (XSEC, YJ - 2.54))
s.junction(XSEC, YJ - 2.54)
s.gnd(XOT + 8.89, YJ + 2.54)
run((XSEC, YJ - 2.54), (XSEC, YNF), (XC + 3.81, YNF))

# Main speaker jack: its contact rests on the tip and shorts the secondary to
# ground when unplugged. Extension speaker jack in parallel, unswitched.
XJK = XOT + 36
jspk = s.jack_sw("JSPK", "speaker", XJK, YJ, lx=3.8, ly=-2.5)
jext = s.jack("JEXT", "ext. speaker", XJK, YJ + 16, lx=3.8, ly=-2.5)
run((XSEC, YJ - 2.54), jspk["tip"])
s.junction(XSEC + 8, YJ - 2.54)
run((XSEC + 8, YJ - 2.54), (XSEC + 8, YJ + 16 - 2.54), jext["tip"])
XSG = XJK - 9
run(jspk["sleeve"], (XSG, YJ + 2.54))
s.gnd(XSG, YJ + 2.54, 270)
run(jspk["norm"], (XSG, YJ), (XSG, YJ + 2.54))
s.junction(XSG, YJ + 2.54)
run(jext["sleeve"], (XSG, YJ + 18.54))
s.gnd(XSG, YJ + 18.54, 270)

# ============================ POWER SUPPLY ===========================
s.note('PT 125P26A 325-0-325 (125P31A on export model), GZ34 full-wave, dual 16u 450V reservoir caps ahead of standby SW2, choke 125C3A, OT 125A6A. Ground-switch cap CDEATH reads ".047-600V." on schematic, ".05-600" on layout.')
XPT, YP = 272, YRAW + 42
s.text("Power supply", XPT + 34, YP - 13, 1.6)
pt = s.pt("T1", "125P26A", XPT, YP, tap=True)

# Mains side (schematic page): AC switch SW1 in one primary lead, 2 A slow-blow
# fuse F1 in the other. Two-position SPDT ground switch SW3 takes CDEATH
# (.047u 600V) to either mains lead on the cord side of both, drawn resting on
# the upper lead's contact as on p. 1.
s.glabel("MAINS A", XPT - 50, YP - 5.08, 180)
sw1l, sw1r = s.switch("SW1", "AC switch", XPT - 34, YP - 5.08, lx=-5.2, ly=-5.5)
run((XPT - 50, YP - 5.08), (sw1l, YP - 5.08))
run((sw1r, YP - 5.08), pt["pri1"])

s.glabel("MAINS B", XPT - 50, YP + 5.08, 180)
f1l, f1r = s.fuse("F1", "2 A", XPT - 34, YP + 5.08, lx=-2.8, ly=4.5)
run((XPT - 50, YP + 5.08), (f1l, YP + 5.08))
run((f1r, YP + 5.08), pt["pri2"])

YG = YP + 26.0
XGSW = XPT - 23
s.gnd(XPT - 42, YG)
cgl, cgr = s.series_h("C", "CDEATH", ".047u 600V", XPT - 35, YG)
run((XPT - 42, YG), (cgl, YG))
s.sym("SWITCH", "SW3", "ground switch", XGSW, YG, lx=-3.2, ly=-6.0)
run((cgr, YG), (XGSW - 5.08, YG))
XG = XGSW + 5.08
s.junction(XPT - 44, YP - 5.08)
run((XPT - 44, YP - 5.08), (XPT - 44, YG - 11), (XG, YG - 11), (XG, YG))       # upper throw
s.junction(XPT - 48, YP + 5.08)
run((XPT - 48, YP + 5.08), (XPT - 48, YG + 8), (XG, YG + 8), (XG, YG + 4))     # lower throw: open end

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

# Parallel reservoir pair C10 + C11 AHEAD OF standby switch SW2, then B+1
# (+415 V), choke T2 (125C3A), C12 (B+2, +410 V), RD1 10k, C13 (B+3, +340 V),
# RD2 10k, C14 (B+4, +300 V).
x10 = XVA + 10
s.junction(x10, YK)
s.sym("C", "C10", "16u 450V", x10, YK + 3.81, lx=2.8, ly=0.6)
s.gnd(x10, YK + 7.62)
x11 = x10 + 13
s.junction(x11, YK)
s.sym("C", "C11", "16u 450V", x11, YK + 3.81, lx=2.8, ly=0.6)
s.gnd(x11, YK + 7.62)
sw2l, sw2r = s.switch("SW2", "standby", x11 + 13, YK, lx=-4.0, ly=-5.5)
run((XVB, YK), (sw2l, YK))
xb1 = x11 + 23
run((sw2r, YK), (xb1, YK))
s.junction(xb1, YK)
run((xb1, YK), (xb1, YK - 4.5))
s.glabel("B+1", xb1, YK - 4.5, 90)
xt2 = xb1 + 14
s.sym("CHOKE", "T2", "125C3A", xt2, YK, lx=-4.0, ly=-6.4)
run((xb1, YK), (xt2 - 7.62, YK))
x12, x13, x14 = xt2 + 16, xt2 + 38, xt2 + 60
run((xt2 + 7.62, YK), (x12 + 7.19, YK))
s.series_h("R", "RD1", "10k", x12 + 11, YK)
run((x12 + 14.81, YK), (x13 + 7.19, YK))
s.series_h("R", "RD2", "10k", x13 + 11, YK)
run((x13 + 14.81, YK), (x14, YK))
for cref, rail, x in (("C12", "B+2", x12), ("C13", "B+3", x13), ("C14", "B+4", x14)):
    s.junction(x, YK)
    s.sym("C", cref, "16u 450V", x, YK + 3.81, lx=2.8, ly=0.6)
    s.gnd(x, YK + 7.62)
    run((x, YK), (x, YK - 4.5))
    s.glabel(rail, x, YK - 4.5, 90)

# ============================ BIAS SUPPLY ===========================
s.text("Bias supply (25u 50 V, + to ground)", XPT - 42, YRAW - 10, 1.4)
XTAP = XPT + 19
run(pt["tap"], (XPT + 11, pt["tap"][1]), (XPT + 11, YRAW + 8), (XTAP, YRAW + 8),
    (XTAP, YRAW), (XTAP - 4.19, YRAW))
reversed_h("R", "RBIAS", "470 1W", XTAP - 8, YRAW)
run((XTAP - 11.81, YRAW), (XTAP - 13.92, YRAW))
s.sym("DIODE_SS", "DBIAS", "Si", XTAP - 19, YRAW, lx=-2.0, ly=-5.4)
XCB, XBAL = XPT - 14, XPT - 34
run((XTAP - 24.08, YRAW), (XPED, YRAW))
s.junction(XCB, YRAW)
s.sym("C", "CB1", "25u 50V", XCB, YRAW + 3.81, lx=2.8, ly=0.6)
s.gnd(XCB, YRAW + 7.62)
s.junction(XBAL, YRAW)
run((XBAL, YRAW), (XBAL, YRAW + 2.19))
s.sym("POT", "VRBAL", "10k-L", XBAL, YRAW + 6, lx=2.4, ly=3.6)
run((XBAL, YRAW + 9.81), (XBAL, YRAW + 12))
run((XBAL + 5.08, YRAW + 6), (XBAL + 9, YRAW + 6))
s.glabel("-45V", XBAL + 9, YRAW + 6, 0)
s.sym("R", "RBAL", "22k", XBAL, YRAW + 15.81, ly=0.6)
s.gnd(XBAL, YRAW + 19.62)

s.write(OUT)
print(f"wrote {OUT}")
