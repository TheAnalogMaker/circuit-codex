#!/usr/bin/env python3
"""Generate amps/aa763-dr/schematic.kicad_sch from the stage-template library.

Values per both pages of Fender "DELUXE REVERB-AMP AA763" (drawing code J-FC,
schematic and layout; see amps/aa763-dr/meta.yaml). Redrawn from circuit facts
— never a trace of a factory drawing.

One connected circuit, read left to right:
  - Top-left: Normal channel (V1 7025) and Vibrato channel (V2 7025) with
    switched input jacks (JN1/JN2, JV1/JV2), two-knob ladder stacks (Bass pot
    clockwise lug bare per layout p. 2), and shared cathode network [A].
  - Middle-left: Reverb driver (V3 paralleled 12AT7), reverb transformer T4
    (125A20B), tank RCA jacks (JRI/JRO), reverb pedal jack (JRP), recovery
    stage (V4A 7025) and mix driver (V4B 7025) with shared cathode network [E].
  - Bottom-left: Tremolo (V5 12AX7, excluded from DC netlist) with vibrato
    pedal jack (JVIB), phase-shift oscillator (V5A), neon-lamp driver (V5B,
    grid tied directly to V5A grid per both J-FC pages) and optocoupler.
  - Top-right: Long-tailed-pair phase inverter (V6 12AT7), fixed-bias 6V6GT
    output pair (V7/V8), output transformer T3 (125A1A) and speaker jacks
    (JSPK shorting main jack + JEXT extension jack).
  - Bottom-right: Mains side (AC switch SW1, 1 A slow-blow fuse F1, two-position
    SPDT ground switch SW3 + CDEATH), power transformer T1 (125P23B), GZ34
    rectifier (V9), two parallel 16 uF 450 V reservoir cans (C10A, C10B) ahead
    of standby switch SW2, choke T2 (125C3A), filter chain and fixed-bias supply.

Rails:
  B+1 = +420 V (post-standby OT centre tap & choke input; 6V6GT plates print +415 V)
  B+2 = +415 V (post-choke node [B]: screens bus, TR4 primary, tremolo, RD1)
  B+3 = +325 V (node [C], after RD1 10k: PI plates)
  B+4 = node [D] (after RD2 10k, unprinted: all six 100k preamp plate loads)
  -35V = fixed-bias feed line from VRBAL wiper to the two 220k 5% grid leaks.

Tube numbering follows the physical J-FC layout page right to left from the
Normal inputs; on every dual triode, A = pins 1-2-3 (unit 2) and B = pins
6-7-8 (unit 1).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "aa763-dr" / "schematic.kicad_sch"
s = Sch()

TEE = 13.5       # valve centre -> plate tee (pin at 7.62, clear horizontal lane below)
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


def input_pair(ch, y, j1, j2, r1, r2, rleak, gx):
    """Two switched input jacks, 68k stoppers to grid, 1M leak at jack 1's tip.
    Jack 2's contact rests on jack 1's tip, jack 1's on ground (both pages)."""
    gb = gx - 6.0
    ja = s.jack_sw(j2, f"{ch} in 2", 14, y - 6.54, mirror=True, lx=-8.5, ly=-7.0)
    jb = s.jack_sw(j1, f"{ch} in 1", 14, y + 6.54, mirror=True, lx=-8.5, ly=-7.0)
    for j in (ja, jb):
        sx, sy = j["sleeve"]
        run((sx, sy), (22, sy), (22, sy + 2.5))
        s.gnd(22, sy + 2.5)
    for j, ref in ((ja, r2), (jb, r1)):
        ty = j["tip"][1]
        left, right = s.series_h("R", ref, "68k", 34, ty)
        run((j["tip"][0], ty), (26, ty), (left, ty))
        run((right, ty), (gb, ty), (gb, y))
    y1 = jb["tip"][1]
    s.junction(26, y1)
    s.sym("R", rleak, "1M", 26, y1 + 3.81, lx=2.4, ly=0.0)
    s.gnd(26, y1 + 7.62)
    run(ja["norm"], (26, ja["norm"][1]), (26, y1))
    run(jb["norm"], (22, jb["norm"][1]), (22, jb["sleeve"][1]))
    s.junction(22, jb["sleeve"][1])
    s.junction(gb, y)
    run((gb, y), (gx, y))


# ============================ NOTES ==================================
s.note('Not drawn: the 5 V rectifier filament winding, the centre-tapped 6.3 V heater winding and pilot light, the unswitched AC convenience outlet across the mains cord, the external spring reverb tank (plugs into JRI/JRO), the reverb and vibrato footswitches (plug into JRP/JVIB), and the loudspeaker on JSPK.')
s.note('Rails: B+1 +420 V at the output transformer centre tap (+415 V at both 6V6GT plates) · B+2 +415 V node [B] (screens bus ahead of 470 Ω · 1 W stoppers, T4 primary, tremolo, RD1) · B+3 +325 V node [C] · B+4 node [D], unprinted · bias −35 V on the feed line (not printed at pin 5).')
s.note('Shared cathodes: V1B and V2B share RKV2/CKV2 (820 Ω / 25 µF · 25 V, boxed [A]); V4A and V4B share RKR1/CKR1 (820 Ω / 25 µF · 25 V, boxed [E]). Both Bass controls (VRBN, VRBV) leave their clockwise lug bare per layout p. 2 (schematic p. 1 draws a plain variable resistor).')
s.note('CDEATH (0.047 µF · 600 V) and two-position ground switch SW3 sit on the cord side of SW1 and F1 (period parts; omitted in modern builds).')

# ============================ THE TWO CHANNELS =======================
YN = 48.0          # Normal row
YV = 108.0         # Vibrato row
XA = 58.0          # input stages
XB = 152.0         # second stages, one above the other


def channel(ch, y, sfx, j1, j2, va, vb, rleak, load1, load2, rk, ck, bright=None):
    """Switched input jacks -> first triode -> two-knob stack -> volume -> second triode."""
    t = y - TEE
    rail = t - RAIL
    a = stage(va, "7025", XA, y, load1, "100k", rail, unit=2)
    input_pair(ch, y, j1, j2, "R1" + sfx, "R2" + sfx, rleak, a["g"][0])
    cathode_rc(rk, "1.5k", ck, "25u 25V", XA, y)

    # Two-knob ladder tone stack + volume, lug-for-lug per J-FC layout p. 2:
    #   plate -> 250p AND 100k slope;
    #   slope foot -> .1u AND .033u (middle leg);
    #   treble pot CCW meets .1u and bass pot wiper;
    #   bass pot clockwise lug (pin 1) is bare on p. 2 (waived in sch_open_pins.yaml),
    #   counter-clockwise lug (pin 3) meets .033u and 6.8k to ground;
    #   treble wiper feeds the 1M-A volume control.
    N = sfx.upper()
    xa, xc, xp, xv = 82.0, 92.0, 106.0, 126.0
    run((XA, t), (88.19, t))
    s.junction(xa, t)
    s.series_h("C", "CT" + N, "250p", xc, t)
    run((95.81, t), (xp, t), (xp, t + 2.19))
    s.sym("POT", "VRT" + N, "250k-A", xp, t + 6.0, lx=2.2, ly=-5.9)
    run((xp, t + 9.81), (xp, t + 12.0))
    s.junction(xp, t + 12.0)
    s.sym("R", "RS" + N, "100k", xa, t + 6.0, lx=-7.4, ly=-1.2)
    run((xa, t), (xa, t + 2.19))
    run((xa, t + 9.81), (xa, t + 27.0), (88.19, t + 27.0))
    s.junction(xa, t + 12.0)
    s.series_h("C", "CB" + N, ".1u", xc, t + 12.0)
    run((xa, t + 12.0), (88.19, t + 12.0))
    run((95.81, t + 12.0), (xp, t + 12.0))
    # Bass pot: pin 1 (top, t+16.69) left bare per layout p. 2;
    # wiper (t+20.5) -> Treble CCW / .1u (t+12.0); pin 3 (t+24.31) -> .033u / 6.8k (t+27.0).
    s.sym("POT", "VRB" + N, "250k-A", xp, t + 20.5, lx=2.6, ly=3.6)
    run((xp + 5.08, t + 20.5), (xp + 8.5, t + 20.5), (xp + 8.5, t + 12.0), (xp, t + 12.0))
    s.series_h("C", "CB" + N + "2", ".033u", xc, t + 27.0)
    run((95.81, t + 27.0), (xp, t + 27.0))
    run((xp, t + 24.31), (xp, t + 27.0))
    s.junction(xp, t + 27.0)
    s.sym("R", "RSL" + N, "6.8k", xp, t + 30.81, ly=-0.6)
    s.gnd(xp, t + 34.62)
    run((xp + 5.08, t + 6.0), (xv, t + 6.0), (xv, y - 3.81))
    s.sym("POT", "VRV" + N, "1M-A", xv, y, lx=2.4, ly=3.6)
    s.gnd(xv, y + 3.81)
    b = stage(vb, "7025", XB, y, load2, "100k", rail, unit=1)
    run((xv + 5.08, y), b["g"])
    if bright:
        s.junction(xv, t + 6.0)
        s.series_h("C", bright, "47p", 132.0, t + 6.0)
        run((xv, t + 6.0), (128.19, t + 6.0))
        run((135.81, t + 6.0), (138.0, t + 6.0), (138.0, y))
        s.junction(138.0, y)
    return t, rail


s.text("Normal channel", 6.0, YN - 22.0, 1.6)
TN, RN = channel("Norm.", YN, "n", "JN1", "JN2", "V1A", "V1B", "RGN1", "RLN1", "RLN2",
                 "RKN1", "CKN1")
s.text("Vibrato channel", 6.0, YV - 22.0, 1.6)
TV, RV = channel("Vib.", YV, "v", "JV1", "JV2", "V2A", "V2B", "RGV1", "RLV1", "RLV2",
                 "RKV1", "CKV1", bright="CBRV")

# B+4 is one drawn line per row
run((XA, RN), (XB, RN))
s.glabel("B+4", XA, RN, 180)

# Cathode network [A], drawn once at V2B; V1B's cathode comes down clear of VRVV/CBRV.
cathode_rc("RKV2", "820", "CKV2", "25u 25V", XB, YV)
s.junction(XB, YV + KDROP)
XKA = 141.0
run((XB, YN + 7.62), (XB, YN + KDROP), (XKA, YN + KDROP), (XKA, YV + KDROP),
    (XB, YV + KDROP))

# ============================ MIX BUS ================================
XBUS = 250.0
s.series_h("C", "CCN2", ".047u", 168.0, TN)
run((XB, TN), (164.19, TN))
s.series_h("R", "RMN2", "220k", 184.0, TN)
run((171.81, TN), (180.19, TN))
run((187.81, TN), (XBUS, TN), (XBUS, TV))

# V2B -> CCV2 .02u -> send node XS -> reverb send (CRS) and dry path (RGD1 4.7M || CBD1 10p).
XS, XM, XD = 178.0, 198.0, 218.0
s.series_h("C", "CCV2", ".02u", 168.0, TV)
run((XB, TV), (164.19, TV))
run((171.81, TV), (184.19, TV))
s.junction(XS, TV)
s.series_h("R", "RGD1", "4.7M", 188.0, TV)
s.series_h("C", "CBD1", "10p", 188.0, TV + 9.0)
run((191.81, TV), (XM, TV), (XM, YV))
run((XS, TV + 9.0), (184.19, TV + 9.0))
run((191.81, TV + 9.0), (XM, TV + 9.0))
s.junction(XS, TV + 9.0)
s.junction(XM, TV + 9.0)

# Mix driver V4B (pins 6-7-8 = unit 1 on J-FC layout)
v4b = stage("V4B", "7025", XD, YV, "RLD1", "100k", RV, unit=1)
run((XM, YV), v4b["g"])
s.junction(XM, YV)
s.junction(204.0, YV)
s.sym("R", "RGD2", "220k", 204.0, YV + 3.81, ly=1.0)
s.gnd(204.0, YV + 7.62)
run((XA, RV), (XD, RV))
s.junction(XB, RV)
s.glabel("B+4", XA, RV, 180)

# V4B -> CCD1 .1u -> RMD1 220k -> mix bus; tremolo opto shunt rises to XT.
XT = 236.0
s.series_h("C", "CCD1", ".1u", 228.0, TV)
run((XD, TV), (224.19, TV))
run((231.81, TV), (238.19, TV))
s.series_h("R", "RMD1", "220k", 242.0, TV)
run((245.81, TV), (XBUS, TV))
s.junction(XT, TV)

# ============================ REVERB ROW =============================
YL = YV + 30.0
YR = YL + 34.0
TR = YR - TEE
s.text("Reverb (V3 driver, V4A recovery)", 6.0, YR - 20.0, 1.6)
run((XS, TV), (XS, YL), (121.81, YL))
reversed_h("C", "CRS", "500p", 118.0, YL)
run((114.19, YL), (28.0, YL), (28.0, YR))

# Paralleled 12AT7 reverb driver V3 (V3A pins 1-2-3 unit=2, V3B pins 6-7-8 unit=1)
X3A, X3B = 42.0, 64.0
t3a = s.triode("V3A", "12AT7", X3A, YR, unit=2)
t3b = s.triode("V3B", "12AT7", X3B, YR, unit=1)
run((28.0, YR), t3a["g"])
s.junction(28.0, YR)
s.sym("R", "RGRD", "1M", 28.0, YR + 3.81, lx=-7.0, ly=-1.2)
s.gnd(28.0, YR + 7.62)
s.junction(54.0, YL)
run((54.0, YL), (54.0, YR), t3b["g"])
run(t3a["p"], (X3A, TR), (X3B, TR), t3b["p"])
s.junction(X3B, TR)
run(t3b["k"], (X3B, YR + KDROP), (X3A, YR + KDROP))
cathode_rc("RKRD", "2.2k", "CKRD", "25u 25V", X3A, YR)
s.junction(X3A + CDX, YR + KDROP)
s.junction(X3A, YR + KDROP)

# Reverb transformer T4 (125A20B) + tank input RCA jack JRI (grounded sleeve)
XT4 = 88.0
s.sym("OT_SE", "T4", "125A20B", XT4, TR + 2.54, lx=-5.4, ly=8.0)
run((X3B, TR), (XT4 - 8.89, TR))
run((XT4 - 8.89, TR + 5.08), (XT4 - 8.89, TR + 9.0))
s.glabel("B+2", XT4 - 8.89, TR + 9.0, 270)
s.gnd(XT4 + 8.89, TR + 5.08, rot=0)
jri = s.jack("JRI", "RCA", XT4 + 21.0, TR + 2.54, lx=3.8, ly=-2.0)
run((XT4 + 8.89, TR), (jri["tip"][0], TR))
run(jri["sleeve"], (XT4 + 13.0, jri["sleeve"][1]), (XT4 + 13.0, jri["sleeve"][1] + 2.5))
s.gnd(XT4 + 13.0, jri["sleeve"][1] + 2.5)

# Recovery V4A (pins 1-2-3 = unit 2 on J-FC layout) + tank output JRO + reverb pedal JRP
X4A = 160.0
jro = s.jack("JRO", "RCA", 124.0, YR - 4.0, mirror=True, lx=-8.2, ly=-2.5)
jrp = s.jack("JRP", "RCA", 124.0, YR + 9.0, mirror=True, lx=-8.2, ly=0.5)
run(jro["sleeve"], (132.0, jro["sleeve"][1]))
s.gnd(132.0, jro["sleeve"][1], 0)
run(jrp["sleeve"], (132.0, jrp["sleeve"][1]))
s.gnd(132.0, jrp["sleeve"][1], 0)
XG4A = 142.0
run(jro["tip"], (XG4A, jro["tip"][1]), (XG4A, jrp["tip"][1]))
run(jrp["tip"], (XG4A, jrp["tip"][1]))
s.junction(XG4A, YR)
s.junction(XG4A, jrp["tip"][1])
s.sym("R", "RGR1", "220k", XG4A, jrp["tip"][1] + 3.81, lx=-9.0, ly=0.0)
s.gnd(XG4A, jrp["tip"][1] + 7.62)

t4a = s.triode("V4A", "7025", X4A, YR, unit=2)
run((XG4A, YR), t4a["g"])
run(t4a["p"], (X4A, TR))
s.junction(X4A, TR)
s.sym("R", "RLR1", "100k", X4A, TR - 3.81)
run((X4A, TR - 7.62), (X4A, TR - 10.0))
s.glabel("B+4", X4A, TR - 10.0, 90)
# Shared cathode network [E], drawn once here; V4B's cathode comes down to it.
cathode_rc("RKR1", "820", "CKR1", "25u 25V", X4A, YR)
run((XD, YV + 7.62), (XD, YR + KDROP), (X4A + CDX, YR + KDROP))
s.junction(X4A, YR + KDROP)
s.junction(X4A + CDX, YR + KDROP)
# V4A plate -> CCR1 .003u -> VRREV 100k-L -> RMR 470k -> V4B grid (XM)
s.series_h("C", "CCR1", ".003u", 172.0, TR)
run((X4A, TR), (168.19, TR))
run((175.81, TR), (180.0, TR), (180.0, TR + 2.19))
s.sym("POT", "VRREV", "100k-L", 180.0, TR + 6.0, lx=2.2, ly=-5.9)
s.gnd(180.0, TR + 9.81)
s.series_h("R", "RMR", "470k", 191.0, TR + 6.0)
run((185.08, TR + 6.0), (187.19, TR + 6.0))
run((194.81, TR + 6.0), (XM, TR + 6.0), (XM, YV))

# ============================ TREMOLO (V5, excluded) =================
YRAW = YR + 30.0
YB2 = YRAW + 8.0
YLD = YB2 + 16.0
TT = YLD + 12.0
YT = TT + TEE
s.text("Tremolo (V5 12AX7, excluded from DC netlist)", 6.0, YT + 20.0, 1.5)
XPED, XO, XMID, X5A, XSP, X5B = 42.0, 64.0, 88.0, 108.0, 134.0, 174.0
# Vibrato pedal RCA jack JVIB (grounded sleeve per layout p. 2)
jvib = s.jack("JVIB", "RCA", 22.0, YLD + 2.54, mirror=True, lx=-8.2, ly=-1.0)
run(jvib["sleeve"], (31.0, jvib["sleeve"][1]))
s.gnd(31.0, jvib["sleeve"][1], 0)
run(jvib["tip"], (49.19, YLD))
s.junction(XPED, YLD)
upended("R", "RTOG", "2.2M", XPED, YRAW + 6.5)
run((XPED, YRAW), (XPED, YRAW + 2.69))
run((XPED, YRAW + 10.31), (XPED, YT), (49.19, YT))
s.series_h("R", "RTOG2", "1M", 53.0, YLD)
run((56.81, YLD), (72.19, YLD))
s.series_h("R", "RTOG3", "1M", 53.0, YT)
s.junction(XO, YLD)
s.junction(XO, YT)
s.sym("C", "CTO1", ".01u", XO, (YLD + YT) / 2, lx=2.8, ly=-1.0)
run((XO, YLD), (XO, (YLD + YT) / 2 - 3.81))
run((XO, (YLD + YT) / 2 + 3.81), (XO, YT))
s.series_h("C", "CTO2", ".01u", 76.0, YLD)
run((79.81, YLD), (XSP, YLD), (XSP, YLD + 2.19))
s.junction(XMID, YLD)

# V5A oscillator (pins 1-2-3 = unit 2)
t5a = stage("V5A", "12AX7", X5A, YT, "RTO2", "220k", YB2, unit=2)
run((56.81, YT), t5a["g"])
s.sym("C", "CTO3", ".02u", XMID, (YLD + TT) / 2, lx=2.8, ly=-1.0)
run((XMID, YLD), (XMID, (YLD + TT) / 2 - 3.81))
run((XMID, (YLD + TT) / 2 + 3.81), (XMID, TT), (X5A, TT))
cathode_rc("RKTO1", "2.7k", "CKTO1", "25u 25V", X5A, YT)

# Speed pot VRSPD (3M-RA): wiper strapped to CCW lug -> RTO1 100k -> ground (lugs per layout p. 2)
s.sym("POT", "VRSPD", "3M-RA", XSP, YLD + 6.0, lx=2.4, ly=-5.9)
run((XSP, YLD + 9.81), (XSP, YLD + 14.0))
run((XSP + 5.08, YLD + 6.0), (XSP + 8.0, YLD + 6.0), (XSP + 8.0, YLD + 12.0), (XSP, YLD + 12.0))
s.junction(XSP, YLD + 12.0)
s.sym("R", "RTO1", "100k", XSP, YLD + 17.81, ly=-0.8)
s.gnd(XSP, YLD + 21.62)

# V5B lamp driver (pins 6-7-8 = unit 1): grid tied DIRECTLY to V5A grid (pins 2 & 7 on J-FC!).
# Route cleanly below V5A (YT + 9.2, clear of V5A body, RTO1, and cathode RC) to X5B - 14, then up to V5B grid.
t5b = stage("V5B", "12AX7", X5B, YT, "RTO10", "10M", YB2, unit=1)
XG5TIE = X5A - 11.0
YG5TIE = YT + 9.2
s.junction(XG5TIE, YT)
run((XG5TIE, YT), (XG5TIE, YG5TIE), (X5B - 14.0, YG5TIE), (X5B - 14.0, YT), t5b["g"])
cathode_rc("RKTO2", "56k", "CKTO2", "25u 25V", X5B, YT)

# Optocoupler + Intensity pot VRINT (50k-RA) -> XT on Vibrato mix bus
op = s.opto("OPTO", "roach", 210.0, TT - 2.54, lx=-3.0, ly=-8.4)
run((X5B, TT), op["l2"])
XL = 196.0
run(op["l1"], (XL, TT - 5.08), (XL, TT - 7.0))
s.sym("R", "RLAMP", "100k", XL, TT - 10.81, lx=-7.6)
run((XL, TT - 14.62), (XL, YB2))
run((X5A, YB2), (XL, YB2))
s.junction(X5B, YB2)
s.glabel("B+2", X5A, YB2, 180)
s.gnd(*op["p2"])
s.sym("POT", "VRINT", "50k-RA", XT, TT - 5.08, mirror="y", lx=-8.4, ly=-5.9)
run(op["p1"], (XT - 5.08, TT - 5.08))
run((XT, TV), (XT, TT - 8.89))
s.gnd(XT, TT - 1.27)

# ============================ PHASE INVERTER (LTP) ===================
XPI = 294.0
YA = YN + 22.0
YJ = YA + 16.0
YB = YA + 32.0
s.text("Phase inverter (V6 12AT7)", XPI - 38.0, YA - 22.0, 1.6)
# V6A hot (pins 1-2-3 = unit 2), V6B cold (pins 6-7-8 = unit 1).
t6a = s.triode("V6A", "12AT7", XPI, YA, unit=2)
s.sym("TRIODE", "V6B", "12AT7", XPI, YB, mirror="x", lx=6.0, ly=4.0, unit=1)
TA, TB = YA - TEE, YB + TEE
run((XPI, YA + 7.62), (XPI, YB - 7.62))
s.junction(XPI, YJ)
XG, XC, XF = XPI - 16.0, XPI - 28.0, XPI - 38.0
s.junction(XBUS, YA)
s.series_h("C", "CPIA", ".001u", XC, YA)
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
s.series_h("R", "RTAIL", "470", XPI - 7.0, YJ)
run((XG, YJ), (XPI - 10.81, YJ))
run((XPI - 3.19, YJ), (XPI, YJ))
# J-FC returns the 27k tail to the 820/47 feedback node, not to ground.
reversed_h("R", "RT2", "27k", XC, YJ)
run((XC + 3.81, YJ), (XG, YJ))
YNF = YB + 29.0
run((XC - 3.81, YJ), (XF, YJ), (XF, YNF + 1.0))
s.junction(XF, YB)
s.junction(XF, YNF)
s.sym("R", "RNF2", "47", XF, YNF + 4.81, ly=-0.8)
s.gnd(XF, YNF + 8.62)
reversed_h("R", "RNFB", "820", XC, YNF)
run((XF, YNF), (XC - 3.81, YNF))
# Both PI plate loads are 100k 5% on J-FC!
for ty, d, ref, val in ((TA, -1, "RLPA", "100k 5%"), (TB, 1, "RLPB", "100k 5%")):
    run((XPI, ty - d * 5.88), (XPI, ty))
    s.junction(XPI, ty)
    (s.sym if d < 0 else upended)("R", ref, val, XPI, ty + d * 3.81, lx=2.2, ly=-1.2)
    run((XPI, ty + d * 7.62), (XPI, ty + d * 10.5))
    s.glabel("B+3", XPI, ty + d * 10.5, 180)

# ============================ OUTPUT STAGE ===========================
# Neither page of J-FC draws 1.5k grid stoppers on the 6V6GT sockets.
XGL, XO6, XS2, XPL = XPI + 26.0, XPI + 52.0, XPI + 78.0, XPI + 84.0
s.text("Output (6V6GT pair, T3 125A1A)", XO6 - 6.0, YA - 30.0, 1.6)
s.pentode("V7", "6V6GT", XO6, TA)
s.sym("PENTODE", "V8", "6V6GT", XO6, TB + 0.635, mirror="x", lx=6.2, ly=5.2)
for ty, d, cref, gref, rref in ((TA, 1, "C1", "RGL1", "RS1"),
                                (TB, -1, "C2", "RGL2", "RS2")):
    s.series_h("C", cref, ".1u", XPI + 15.0, ty)
    run((XPI, ty), (XPI + 11.19, ty))
    run((XPI + 18.81, ty), (XO6 - 7.62, ty))
    s.junction(XGL, ty)
    (s.sym if d > 0 else upended)("R", gref, "220k 5%", XGL, ty + d * 6.5, lx=-7.0, ly=-1.2)
    run((XGL, ty), (XGL, ty + d * 2.69))
    run((XGL, ty + d * 10.31), (XGL, YJ))
    run((XO6, ty + d * 6.985), (XO6, YJ))
    gy = ty - d * 1.27
    s.series_h("R", rref, "470 1W", XO6 + 18.0, gy)
    run((XO6 + 7.62, gy), (XO6 + 14.19, gy))
    run((XO6 + 21.81, gy), (XS2, gy), (XS2, YJ))
    py = ty - d * 8.255
    run((XO6, py), (XO6, py - d * 4.5), (XPL, py - d * 4.5), (XPL, YJ - d * 5.08))
s.junction(XGL, YJ)
run((XGL, YJ), (XGL + 3.0, YJ))
s.glabel("-35V", XGL + 3.0, YJ, 0)
s.junction(XO6, YJ)
run((XO6, YJ), (XO6 + 5.0, YJ))
s.gnd(XO6 + 5.0, YJ, rot=0)
s.junction(XS2, YJ)
run((XS2, YJ), (XS2 - 3.0, YJ))
s.glabel("B+2", XS2 - 3.0, YJ, 180)

# Output transformer T3 + switched main speaker jack JSPK + ext speaker jack JEXT
XOT = XPL + 14.0
s.sym("OT_PP", "T3", "125A1A", XOT, YJ, ly=-13.2)
run((XPL, YJ - 5.08), (XOT - 8.89, YJ - 5.08))
run((XPL, YJ + 5.08), (XOT - 8.89, YJ + 5.08))
s.glabel("B+1", XOT - 8.89, YJ, 180)
XSEC = XOT + 14.0
run((XOT + 8.89, YJ - 2.54), (XSEC, YJ - 2.54))
s.junction(XSEC, YJ - 2.54)
s.gnd(XOT + 8.89, YJ + 2.54)
# Negative feedback return down to RNFB 820
run((XSEC, YJ - 2.54), (XSEC, YNF), (XC + 3.81, YNF))
# Main speaker jack (shorting contact grounds winding with no speaker plugged in) + ext jack
XJ = XSEC + 18.0
jspk = s.jack_sw("JSPK", "1/4 in", XJ, YJ, lx=3.8, ly=-2.5)
jext = s.jack("JEXT", "1/4 in", XJ, YJ + 16.0, lx=3.8, ly=-2.5)
run((XSEC, YJ - 2.54), (jspk["tip"][0], YJ - 2.54))
s.junction(XSEC + 6.0, YJ - 2.54)
run((XSEC + 6.0, YJ - 2.54), (XSEC + 6.0, jext["tip"][1]), jext["tip"])
run(jspk["sleeve"], (XSEC + 9.0, jspk["sleeve"][1]))
s.gnd(XSEC + 9.0, jspk["sleeve"][1], 270)
run(jspk["norm"], (XSEC + 9.0, jspk["norm"][1]), (XSEC + 9.0, jspk["sleeve"][1]))
s.junction(XSEC + 9.0, jspk["sleeve"][1])
run(jext["sleeve"], (XSEC + 9.0, jext["sleeve"][1]))
s.gnd(XSEC + 9.0, jext["sleeve"][1], 270)

# ============================ POWER SUPPLY & MAINS ===================
XPT, YP = 304.0, YRAW + 48.0
s.text("Power supply (T1 125P23B, GZ34, choke T2 125C3A)", XPT + 20.0, YP - 18.0, 1.6)
pt = s.pt("T1", "125P23B", XPT, YP, tap=True)

# Mains side: AC switch SW1 in upper lead, 1 A slo-blo fuse F1 in lower lead,
# two-position SPDT ground switch SW3 + .047u 600V cap CDEATH on cord side of both.
XM_IN = XPT - 46.0
s.glabel("MAINS A", XM_IN, YP - 5.08, 180)
sw1l, sw1r = s.switch("SW1", "SPST", XM_IN + 18.0, YP - 5.08, lx=-3.4, ly=-5.5)
run((XM_IN, YP - 5.08), (sw1l, YP - 5.08))
run((sw1r, YP - 5.08), pt["pri1"])

s.glabel("MAINS B", XM_IN, YP + 5.08, 180)
f1l, f1r = s.fuse("F1", "1A slo-blo", XM_IN + 18.0, YP + 5.08, lx=-3.4, ly=4.5)
run((XM_IN, YP + 5.08), (f1l, YP + 5.08))
run((f1r, YP + 5.08), pt["pri2"])

# Two-position SPDT ground switch SW3 (cord side of SW1 and F1, drawn on MAINS A contact)
YG = YP + 26.0
XGSW = XM_IN + 33.08
s.gnd(XM_IN + 8.0, YG)
cdl, cdr = s.series_h("C", "CDEATH", ".047u 600V", XM_IN + 15.0, YG)
run((XM_IN + 8.0, YG), (cdl, YG))
s.sym("SWITCH", "SW3", "SPDT", XM_IN + 28.0, YG, lx=-3.2, ly=-6.0)
run((cdr, YG), (XM_IN + 22.92, YG))
s.junction(XM_IN + 6.0, YP - 5.08)
run((XM_IN + 6.0, YP - 5.08), (XM_IN + 6.0, YG - 11.0), (XGSW, YG - 11.0), (XGSW, YG))
s.junction(XM_IN + 2.0, YP + 5.08)
run((XM_IN + 2.0, YP + 5.08), (XM_IN + 2.0, YG + 8.0), (XGSW, YG + 8.0), (XGSW, YG + 4.0))

# HT secondary -> GZ34 rectifier V9
run(pt["ht_ct"], (XPT + 16.5, YP))
s.gnd(XPT + 16.5, YP, rot=0)
XVB, XVA = XPT + 34.0, XPT + 48.0
YK = YP + 20.0
yv = YP + 8.0
va = s.diode_tube("V9A", "GZ34", XVA, yv, lx=6.0, ly=-3.4)
vb = s.diode_tube("V9B", "GZ34", XVB, yv, lx=-11.0, ly=1.0)
run(pt["ht_a"], (XVA, YP - 5.08), va["a"])
run(pt["ht_b"], (XPT + 22.0, YP + 5.08), (XPT + 22.0, YP - 2.4), (XVB, YP - 2.4), vb["a"])
run(vb["k"], (XVB, YK))
run(va["k"], (XVA, YK))
s.junction(XVA, YK)

# TWO separate parallel 16 uF 450 V reservoir cans (C10A, C10B) AHEAD of standby switch SW2!
x10a = XVA + 12.0
x10b = x10a + 14.0
run((XVB, YK), (x10b + 6.0, YK))
for ref, cx in (("C10A", x10a), ("C10B", x10b)):
    s.junction(cx, YK)
    s.sym("C", ref, "16u 450V", cx, YK + 3.81, lx=2.6, ly=0.6)
    s.gnd(cx, YK + 7.62)

# Standby switch SW2 -> B+1 (+420 V) -> Choke T2 (125C3A) -> B+2 (+415 V) -> RD1 -> B+3 (+325 V) -> RD2 -> B+4
sw2l, sw2r = s.switch("SW2", "SPST", x10b + 12.0, YK, lx=-3.4, ly=-5.8)
run((x10b + 6.0, YK), (sw2l, YK))
xb1 = x10b + 23.0
run((sw2r, YK), (xb1, YK))
s.junction(xb1, YK)
run((xb1, YK), (xb1, YK - 4.0))
s.glabel("B+1", xb1, YK - 4.0, 90)

xch = xb1 + 14.0
s.sym("CHOKE", "T2", "125C3A", xch, YK, lx=-4.0, ly=-6.4)
run((xb1, YK), (xch - 7.62, YK))

xb2 = xch + 14.0
xb3 = xb2 + 24.0
xb4 = xb3 + 24.0
run((xch + 7.62, YK), (xb2 + 7.19, YK))
s.series_h("R", "RD1", "10k", xb2 + 11.0, YK)
run((xb2 + 14.81, YK), (xb3 + 7.19, YK))
s.series_h("R", "RD2", "10k", xb3 + 11.0, YK)
run((xb3 + 14.81, YK), (xb4, YK))
for cref, rail, x in (("C11", "B+2", xb2), ("C12", "B+3", xb3), ("C13", "B+4", xb4)):
    s.junction(x, YK)
    s.sym("C", cref, "16u 450V", x, YK + 3.81, lx=2.8, ly=0.6)
    s.gnd(x, YK + 7.62)
    run((x, YK), (x, YK - 4.0))
    s.glabel(rail, x, YK - 4.0, 90)

# ============================ BIAS SUPPLY ===========================
s.text("Bias supply (25 uF 50 V, + to ground)", XPT - 34.0, YRAW - 8.0, 1.4)
XTAP = XPT + 19.0
run(pt["tap"], (XPT + 11.0, pt["tap"][1]), (XPT + 11.0, YRAW + 8.0),
    (XTAP, YRAW + 8.0), (XTAP, YRAW), (XTAP - 4.19, YRAW))
reversed_h("R", "RBIAS", "470 1W", XTAP - 8.0, YRAW)
run((XTAP - 11.81, YRAW), (XTAP - 13.92, YRAW))
# rot=0: cathode K (bar) on right toward RBIAS/T1 tap, anode A on left toward negative bias node
s.sym("DIODE_SS", "DBIAS", "Si", XTAP - 19.0, YRAW, lx=-2.0, ly=-5.4)
XCB, XBAL = XPT - 8.0, XPT - 28.0
run((XTAP - 24.08, YRAW), (XPED, YRAW))
s.junction(XCB, YRAW)
s.sym("C", "CB1", "25u 50V", XCB, YRAW + 3.81, lx=2.8, ly=0.6)
s.gnd(XCB, YRAW + 7.62)
s.junction(XBAL, YRAW)
run((XBAL, YRAW), (XBAL, YRAW + 2.19))
s.sym("POT", "VRBAL", "10k-L", XBAL, YRAW + 6.0, lx=2.4, ly=3.6)
run((XBAL, YRAW + 9.81), (XBAL, YRAW + 12.0))
run((XBAL + 5.08, YRAW + 6.0), (XBAL + 9.0, YRAW + 6.0))
s.glabel("-35V", XBAL + 9.0, YRAW + 6.0, 0)
s.sym("R", "RBAL", "10k", XBAL, YRAW + 15.81, ly=0.6)
s.gnd(XBAL, YRAW + 19.62)

s.write(OUT)
print(f"wrote {OUT}")
