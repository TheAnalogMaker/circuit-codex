#!/usr/bin/env python3
"""Generate amps/6g13a/schematic.kicad_sch from the stage-template library.

Values per the published Fender "Vibrasonic" Model 6G13-A drawing (K-FJ,
pages 1 and 2) — see amps/6g13a/meta.yaml and notes.md. Redrawn from circuit
facts, never a trace of a factory drawing.

Layout:
  - Top left: Vibrato channel (J1V/J2V switched jacks -> V2A pins 1-3 ->
    tapped-treble stack with bare CW Bass lug -> V2B pins 6-8 -> RL2B/RLD2B
    decoupled plate with CD2B across both -> CC1D).
  - Mid left: Normal channel (J1N/J2N switched jacks -> V1A pins 1-3 ->
    tapped-treble stack with bare CW Bass lug -> V1B pins 6-8 -> CC2D/RM2 ->
    VMIX). Both second stages share cathode [D] (RKD 820 / CKD 25u 25V).
  - Top mid: Harmonic vibrato band-splitting network (AC-only island) + V5
    mixer pair (V5A high-band pins 6-8, V5B low-band pins 1-3, shared 4.7k /
    4u cathode) -> RMV1/RMV2 -> VMIX.
  - Top right: Long-tailed-pair phase inverter V6 (V6A hot 82k pins 1-3, V6B
    cold 100k pins 6-8, 47p, 0.1u couplers, 100k NFB, 4.7k + 25k-L/.1-200
    Presence) + V7/V8 5881 output pair + TR3 (45550 16 ohm / 45548 8 ohm) +
    parallel speaker jacks JSPK (shorting) and JEXT.
  - Bottom left: V3A vibrato oscillator (pins 1-3) + V3B direct-coupled
    cathode follower (pins 6-8, both excluded from DC model) + V4B LFO
    cathodyne phase splitter (pins 6-8; V4A pins 1-3 unused on both pages;
    RLC 56k to rail C +370 V on both pages).
  - Bottom right: 3+3 silicon HT rectifier (no snubbers), two separate
    parallel 20u 600V reservoir cans (CF1R/CF2R) ahead of standby switch SW2,
    TR2 choke (125C1A), post-choke CFA at rail A (+447 V p. 1 / +448 V p. 2),
    dropper chains to B_PI (+415), B (+300), C (+370), B_OSC (+350), TR1
    (67233) with AC switch SW1 and 3 A fuse F1 on opposite mains leads,
    two-position SPDT ground switch SW3 + .05u 600V cap CGRD, pilot lamp PL1,
    and -55 V bias supply (DBIAS, 8u 150V x2 + to ground, 15k series, 56k
    bleeder).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "6g13a" / "schematic.kicad_sch"
s = Sch()

GB = 42.0   # input grid-bus x
VX = 56.0   # first-stage triode x
XB = 160.0  # second-stage triode x


def inputs(y, j1_ref, j2_ref, tag, r_in2, r_in1, rleak):
    """Two switched jacks, a 68k from each tip to the grid, 1M at jack 1's tip.
    Jack 2's contact rests on jack 1's tip, jack 1's on ground (both pages)."""
    ja = s.jack_sw(j2_ref, f"{tag} 2", 14, y - 6.54, mirror=True, lx=-8.5, ly=-7.0)
    jb = s.jack_sw(j1_ref, f"{tag} 1", 14, y + 6.54, mirror=True, lx=-8.5, ly=-7.0)
    for j in (ja, jb):
        sx, sy = j["sleeve"]
        s.wire(sx, sy, 22, sy)
        s.wire(22, sy, 22, sy + 2.5)
        s.gnd(22, sy + 2.5)
    for j, ref in ((ja, r_in2), (jb, r_in1)):
        ty = j["tip"][1]
        s.wire(j["tip"][0], ty, 26, ty)
        left, right = s.series_h("R", ref, "68k", 33, ty)
        s.wire(26, ty, left, ty)
        s.wire(right, ty, GB, ty)
        s.wire(GB, ty, GB, y)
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
    s.junction(GB, y)


def tapped_tone_stack(y, rs, ct, vrt, ctb, cfa, cfb, vrb, rf, vrv):
    """Tapped-treble ladder as drawn on both channels of K-FJ:
    plate tee -> 250p (CT) -> Treble pin 1 (hot, 350k 70k tap)
              -> 100k (RS) -> slope foot -> .1u (CFA) -> Treble pin 4 (tap) + Bass wiper
                                         -> .02u (CFB) -> Bass pin 3 (CCW) + 6.8k to GND
    Bass pin 1 (CW) left bare as wired on the K-FJ layout (waived in sch_open_pins.yaml).
    Treble pin 3 (cold) -> .003u (CTB) -> GND
    Treble pin 2 (wiper) -> Volume (1M-A) pin 1 (hot), wiper -> second-stage grid."""
    tee = y - 7.62 - 3.48
    tb_y = tee - 8.0
    a_y = tee + 9.62
    c_y = a_y + 7.62

    s.junction(VX, tee)
    s.wire(VX, tee, 74, tee)
    s.junction(74, tee)
    s.wire(74, tee, 74, tb_y)
    ctl, ctr = s.series_h("C", ct, "250p", 84, tb_y)
    s.wire(74, tb_y, ctl, tb_y)

    # cx:POT_TAP — pin 1 hot (top), pin 2 wiper (right), pin 3 cold (bottom),
    # pin 4 tap (left, +1.524 mm below centre in +Y-down).
    vr_cy = tb_y + 3.81
    s.sym("POT_TAP", vrt, "350k-70k tap", 118, vr_cy, lx=2.6, ly=-6.6)
    s.wire(ctr, tb_y, 118, tb_y)
    tap_y = vr_cy + 1.524

    # Slope resistor to node A
    s.sym("R", rs, "100k", 74, tee + 4.81, lx=-9.0, ly=0.0)
    s.wire(74, tee, 74, tee + 1.0)
    s.wire(74, tee + 8.62, 74, a_y)
    s.wire(74, a_y, 84, a_y)
    s.junction(84, a_y)

    # .1u from node A to tap + Bass wiper
    cbl, cbr = s.series_h("C", cfa, ".1u", 92, a_y)
    s.wire(84, a_y, cbl, a_y)
    s.wire(cbr, a_y, 101, a_y)
    s.wire(101, a_y, 101, tap_y)
    s.wire(101, tap_y, 112.92, tap_y)

    # .02u from node A to Bass foot (CCW)
    s.sym("C", cfb, ".02u", 84, a_y + 3.81, lx=-8.4, ly=0.0)

    # Bass pot, lug for lug as the layout wires it: wiper (pin 2) on the tap
    # node, CCW end (pin 3) on the 6.8k foot, CW end (pin 1) bare (waived in
    # pipeline/sch_open_pins.yaml).
    vb_cy = a_y + 3.81
    s.sym("POT", vrb, "250k-A", 104, vb_cy, lx=-8.0, ly=-0.6)
    s.wire(109.08, vb_cy, 111, vb_cy)
    s.wire(111, vb_cy, 111, tap_y)
    s.junction(111, tap_y)
    s.wire(84, c_y, 104, c_y)
    s.junction(94, c_y)
    s.sym("R", rf, "6.8k", 94, c_y + 3.81, lx=2.4, ly=0.5)
    s.gnd(94, c_y + 7.62)

    # Treble cold lug -> .003u -> ground
    s.wire(118, vr_cy + 3.81, 118, tee + 2.0)
    s.sym("C", ctb, ".003u", 118, tee + 5.81, lx=2.4, ly=0.0)
    s.gnd(118, a_y)

    # Treble wiper -> 1M-A Volume pot
    w_y = vr_cy
    s.wire(123.08, w_y, 138, w_y)
    vol_cy = w_y + 3.81
    s.sym("POT", vrv, "1M-A", 138, vol_cy, lx=-7.4, ly=0.2)
    s.gnd(138, vol_cy + 3.81)
    return 143.08, vol_cy


def cathode_pair(x, y, rref, cref, label=None, rval="1.5k", bypass="25u 25V"):
    s.wire(x, y + 7.62, x, y + 10)
    s.shunt_rc(rref, rval, cref, bypass, x, y + 10)
    if label:
        s.wire(x, y + 10, x - 6, y + 10)
        s.junction(x, y + 10)
        s.glabel(label, x - 6, y + 10, 180)


def cathode_label(x, y, name):
    s.wire(x, y + 7.62, x, y + 11)
    s.glabel(name, x, y + 11, 270)


# ============================ NOTES ==================================
s.note('Rails: B_RES +450 V (pre-choke, OT CT) · A +447 V p. 1 / +448 V p. 2 (post-choke, 5881 screen stoppers) · B_PI +415 V (V6 LTP PI) · B +300 V (both channels) · C +370 V (V5 harmonic vibrato & V4B cathodyne) · B_OSC +350 V (V3 osc/CF) · bias -55 V (p. 1 only)')
s.note('V3A (oscillator) and V3B (direct-coupled cathode follower) are drawn in full and excluded from the DC model. V4A (pins 1-3) is unused on both factory pages.')
s.note('Harmonic vibrato band-splitting input network (CC1D, CV2, RLP, CLP, CV1) is purely AC-coupled and omitted from the DC netlist (singular matrix at DC).')
s.note('p. 1 vs p. 2: post-choke node [A] prints +447 V on p. 1 and +448 V on p. 2; RTOF first digit is unclear (ink-filled) on p. 1 and reads 2.2M clearly on p. 2; EXT. SPKR., pilot lamp and bare CW Bass lugs appear on p. 2 only. Omitted: the centre-tapped 6.3 V heater winding and tube heaters.')

# ============================ VIBRATO CHANNEL (V2, top) ==============
Y1 = 58.0
s.caption('Vibrato channel — V2 (7025), tapped-treble tone network, Volume (into harmonic vibrato)', 10, 16, 1.5)
inputs(Y1, "J1V", "J2V", "VIB", "R2N", "R2H", "RG2A")
t2a = s.triode("V2A", "7025", VX, Y1, unit=2)
s.wire(GB, Y1, t2a["g"][0], Y1)
s.plate_load("RL2A", "100k", t2a["p"], "B")
cathode_pair(VX, Y1, "RK2A", "CK2A", rval="1.5k")
wx, wy = tapped_tone_stack(Y1, "RS2T", "CT2", "VRT2", "CTB2", "CF2A", "CF2B", "VRB2", "RF2", "VRV2")
t2b = s.triode("V2B", "7025", XB, Y1, lx=6.0, ly=-6.0, unit=1)
s.wire(wx, wy, 145, wy)
s.wire(145, wy, 145, Y1)
s.wire(145, Y1, t2b["g"][0], Y1)
# V2B plate: 100k -> N2D -> 10k -> B; CD2B (.003u) bypasses BOTH from plate to B
P2B_Y = Y1 - 7.62
s.wire(XB, P2B_Y, XB, P2B_Y - 3.5)
s.junction(XB, P2B_Y - 3.5)
s.sym("R", "RL2B", "100k", XB, P2B_Y - 7.31, lx=2.8, ly=0.0)
N2D_Y = P2B_Y - 11.12
s.junction(XB, N2D_Y)
s.sym("R", "RLD2B", "10k", XB, N2D_Y - 3.81, lx=2.8, ly=0.0)
RB_TOP = N2D_Y - 7.62
s.junction(XB, RB_TOP)
s.wire(XB, RB_TOP, XB, RB_TOP - 3.5)
s.glabel("B", XB, RB_TOP - 3.5, 90)
# CD2B (.003u) on LEFT bridging P2B -> B (clear of V2B grid lead at x=145)
CDX = XB - 10
s.wire(XB, P2B_Y - 3.5, CDX, P2B_Y - 3.5)
s.wire(CDX, P2B_Y - 3.5, CDX, P2B_Y - 7.31)
s.sym("C", "CD2B", ".003u", CDX, P2B_Y - 11.12, lx=-10.2, ly=0.0)
s.wire(CDX, P2B_Y - 14.93, CDX, RB_TOP)
s.wire(CDX, RB_TOP, XB, RB_TOP)
# Shared second-stage cathode [D] (V1B pin 8 + V2B pin 8) -> KD label
cathode_pair(XB, Y1, "RKD", "CKD", label="KD", rval="820")
# CC1D (.05u) output coupler from N2D toward band splitter
cl, cr = s.series_h("C", "CC1D", ".05u", 172, N2D_Y)
s.wire(XB, N2D_Y, cl, N2D_Y)
s.wire(cr, N2D_Y, 182, N2D_Y)

# ============================ NORMAL CHANNEL (V1, mid) ===============
Y2 = 132.0
s.caption('Normal channel — V1 (7025), tapped-treble tone network, Volume (to mixing node)', 10, 92, 1.5)
inputs(Y2, "J1N", "J2N", "NRM", "R1N", "R1H", "RG1A")
t1a = s.triode("V1A", "7025", VX, Y2, unit=2)
s.wire(GB, Y2, t1a["g"][0], Y2)
s.plate_load("RL1A", "100k", t1a["p"], "B")
cathode_pair(VX, Y2, "RK1A", "CK1A", rval="1.5k")
wx, wy = tapped_tone_stack(Y2, "RS1T", "CT1", "VRT1", "CTB1", "CF1A", "CF1B", "VRB1", "RF1", "VRV1")
t1b = s.triode("V1B", "7025", XB, Y2, lx=6.0, ly=-6.0, unit=1)
s.wire(wx, wy, 145, wy)
s.wire(145, wy, 145, Y2)
s.wire(145, Y2, t1b["g"][0], Y2)
s.plate_load("RL1B", "100k", t1b["p"], "B")
cathode_label(XB, Y2, "KD")
tee2 = Y2 - 7.62 - 3.48
s.junction(XB, tee2)
cl, cr = s.series_h("C", "CC2D", ".05u", 170, tee2)
s.wire(XB, tee2, cl, tee2)
ml, mr = s.series_h("R", "RM2", "220k", 182, tee2)
s.wire(cr, tee2, ml, tee2)
s.wire(mr, tee2, 192, tee2)
s.glabel("VMIX", 192, tee2, 0)

# ============================ HARMONIC VIBRATO: SPLITTER + V5 ========
XVIN = 182.0
XV5 = 236.0
YA = 50.0
YB = 104.0
s.caption('Harmonic vibrato — band splitter (AC-only) and V5 mixer pair', 184, 16, 1.5)
s.wire(XVIN, N2D_Y, XVIN, YA)
s.junction(XVIN, YA)
# High-pass branch: 250p directly to V5A grid (pins 6-7-8, unit=1 on layout)
c2l, c2r = s.series_h("C", "CV2", "250p", 198, YA)
s.wire(XVIN, YA, c2l, YA)
t5a = s.triode("V5A", "7025", XV5, YA, unit=1)
s.wire(c2r, YA, t5a["g"][0], YA)
s.junction(212, YA)
s.wire(212, YA, 212, YA - 6)
s.glabel("GV1", 212, YA - 6, 90)
s.junction(220, YA)
# Low-pass branch: 220k down -> node -> .01u to GND, .005u to V5B grid (pins 1-2-3, unit=2)
s.wire(XVIN, YA, XVIN, YA + 12)
s.sym("R", "RLP", "220k", XVIN, YA + 15.81, lx=-9.2, ly=0.0)
LP_Y = YA + 19.62
s.wire(XVIN, LP_Y, XVIN, YB)
s.junction(XVIN, YB)
s.sym("C", "CLP", ".01u", XVIN, YB + 3.81, lx=-8.6, ly=0.0)
s.gnd(XVIN, YB + 7.62)
c1l, c1r = s.series_h("C", "CV1", ".005u", 198, YB)
s.wire(XVIN, YB, c1l, YB)
t5b = s.triode("V5B", "7025", XV5, YB, unit=2)
s.wire(c1r, YB, t5b["g"][0], YB)
s.junction(212, YB)
s.wire(212, YB, 212, YB + 6)
s.glabel("GV2", 212, YB + 6, 270)
s.junction(220, YB)
# Grid leaks RGV1 / RGV2 (1M each) to GND midpoint
GSY = (YA + YB) / 2
s.wire(220, YA, 220, GSY - 11.62)
s.sym("R", "RGV1", "1M", 220, GSY - 7.81, lx=-9.0, ly=0.0)
s.wire(220, GSY - 4.0, 220, GSY)
s.junction(220, GSY)
s.wire(220, GSY, 220, GSY + 4.0)
s.sym("R", "RGV2", "1M", 220, GSY + 7.81, lx=-9.0, ly=0.0)
s.wire(220, GSY + 11.62, 220, YB)
s.wire(220, GSY, 213, GSY)
s.gnd(213, GSY, 180)

# V5 plate loads off C (+370 V) and recombining 470k pair -> VMIX
s.plate_load("RLV1", "100k 5%", t5a["p"], "C")
s.plate_load("RLV2", "100k 5%", t5b["p"], "C")
teeA = YA - 7.62 - 3.48
teeB = YB - 7.62 - 3.48
XM = 252.0
s.junction(XV5, teeA)
s.wire(XV5, teeA, XM, teeA)
s.sym("R", "RMV1", "470k", XM, teeA + 4.81, lx=3.0, ly=0.0)
s.wire(XM, teeA, XM, teeA + 1.0)
s.junction(XV5, teeB)
s.wire(XV5, teeB, XM, teeB)
s.sym("R", "RMV2", "470k", XM, teeB - 4.81, lx=3.0, ly=0.0)
s.wire(XM, teeB, XM, teeB - 1.0)
YMIX = 68.0
s.wire(XM, teeA + 8.62, XM, YMIX)
s.wire(XM, teeB - 8.62, XM, YMIX)
s.junction(XM, YMIX)
s.wire(XM, YMIX, XM + 8, YMIX)
s.junction(XM + 8, YMIX)
s.wire(XM + 8, YMIX, XM + 8, YMIX + 6)
s.glabel("VMIX", XM + 8, YMIX + 6, 270)
# Shared V5 cathode: 4.7k / 4u 25V
cathode_label(XV5, YA, "KV")
s.wire(XV5, YB + 7.62, XV5, YB + 10)
s.shunt_rc("RKV", "4.7k", "CKV", "4u 25V", XV5, YB + 10)
s.wire(XV5 + 7.62, YB + 10, XV5 + 12, YB + 10)
s.glabel("KV", XV5 + 12, YB + 10, 0)

# ============================ V3A/V3B OSC+CF & V4B CATHODYNE =========
XO = 64.0
YO = 218.0
s.caption('Vibrato oscillator V3A and cathode follower V3B (excluded from DC model), plus LFO cathodyne V4B (V4A unused)', 10, 174, 1.45)
t3a = s.triode("V3A", "12AX7", XO, YO, unit=2)
s.plate_load("RTOP", "470k", t3a["p"], "B_OSC")
LAD = YO - 7.62 - 3.48
s.junction(XO, LAD)
l, r = s.series_h("C", "CTO3", ".02u", 54, LAD)
s.wire(r, LAD, XO, LAD)
s.wire(l, LAD, 46, LAD)
s.junction(46, LAD)
l, r = s.series_h("C", "CTO1", ".01u", 38, LAD)
s.wire(r, LAD, 46, LAD)
s.wire(l, LAD, 30, LAD)
s.junction(30, LAD)
l, r = s.series_h("C", "CTO2", ".01u", 22, LAD)
s.wire(r, LAD, 30, LAD)
s.wire(l, LAD, 14, LAD)
s.wire(14, LAD, 14, YO)
s.junction(14, YO)
s.sym("R", "RTOG2", "1M", 14, YO + 3.81, lx=2.8, ly=0.0)
s.gnd(14, YO + 7.62)
s.wire(14, YO, t3a["g"][0], YO)
# Speed rheostat 4M-RA + 100k to GND (layout p. 2: CW lug pin 1 on ladder,
# wiper pin 2 tied to CCW lug pin 3 into RSPD 100k -> GND; rot=180 puts
# pin 1 at bottom, pin 3 at top, wiper at left).
s.wire(46, LAD, 46, LAD - 5.09)
s.sym("POT", "VRSPD", "4M-RA", 46, LAD - 8.9, rot=180, lx=2.6, ly=-2.0)
s.wire(46 - 5.08, LAD - 8.9, 46 - 5.08, LAD - 12.71)
s.wire(46 - 5.08, LAD - 12.71, 46, LAD - 12.71)
s.junction(46, LAD - 12.71)
s.sym("R", "RSPD", "100k", 46, LAD - 16.52, lx=3.0, ly=0.0)
s.gnd(46, LAD - 20.33, 90)
s.text("Speed", 30, LAD - 9.5, 1.1)
# Node B: 1M feedback to cathode + grounded vibrato pedal jack
s.sym("R", "RTOG1", "1M", 30, LAD + 3.81, lx=-8.8, ly=0.0)
s.wire(30, LAD + 7.62, 30, YO + 10)
jv = s.jack("JVIB", "vib pedal", 18, LAD - 15, mirror=True, lx=-4.0, ly=-6.5)
s.wire(jv["tip"][0], jv["tip"][1], 30, jv["tip"][1])
s.wire(30, jv["tip"][1], 30, LAD)
s.wire(jv["sleeve"][0], jv["sleeve"][1], 24, jv["sleeve"][1])
s.gnd(24, jv["sleeve"][1], 0)
# V3A cathode 4.7k / 25u 25V
s.wire(XO, YO + 7.62, XO, YO + 10)
s.junction(XO, YO + 10)
s.shunt_rc("RTOK", "4.7k", "CTOK", "25u 25V", XO, YO + 10)
s.wire(30, YO + 10, XO, YO + 10)
# V3A plate shunt .03u to GND + direct couple to V3B CF
s.wire(XO, LAD, 76, LAD)
s.junction(76, LAD)
s.sym("C", "CTOP", ".03u", 76, LAD + 3.81, lx=2.6, ly=0.0)
s.gnd(76, LAD + 7.62)

XCF = 94.0
YCF = 218.0
t3b = s.triode("V3B", "12AX7", XCF, YCF, unit=1)
s.wire(76, LAD, 80, LAD)
s.wire(80, LAD, 80, YCF)
s.wire(80, YCF, t3b["g"][0], YCF)
s.wire(t3b["p"][0], t3b["p"][1], t3b["p"][0], t3b["p"][1] - 4.0)
s.glabel("B_OSC", t3b["p"][0], t3b["p"][1] - 4.0, 90)
# V3B cathode: 470k to GND + tap to 2.2M (RTOF) + .02u (CTOF) -> Intensity
s.wire(XCF, YCF + 7.62, XCF, YCF + 10)
s.junction(XCF, YCF + 10)
s.sym("R", "RCFK", "470k", XCF, YCF + 13.81, lx=-9.2, ly=0.0)
s.gnd(XCF, YCF + 17.62)
l, r = s.series_h("R", "RTOF", "2.2M", 104, YCF + 10)
s.wire(XCF, YCF + 10, l, YCF + 10)
l2, r2 = s.series_h("C", "CTOF", ".02u", 116, YCF + 10)
s.wire(r, YCF + 10, l2, YCF + 10)
# Intensity (10M-RA, layout p. 2): CW lug pin 1 (top) from oscillator feed +
# CTX .1u 200V to GND; CCW lug pin 3 (bottom) grounded; wiper pin 2 (right) ->
# CTW .1u 200V to GND + CINT .01u -> V4B grid.
YI = YCF + 10
XCTX = 124.0
XI = 134.0
s.wire(r2, YI, XI, YI)
s.junction(XCTX, YI)
s.sym("C", "CTX", ".1u 200V", XCTX, YI + 3.81, lx=-10.8, ly=0.0)
s.gnd(XCTX, YI + 7.62)
s.sym("POT", "VRINT", "10M-RA", XI, YI + 3.81, lx=-5.0, ly=-8.0)
s.gnd(XI, YI + 7.62)
s.text("Intensity", XI - 5, YI - 8.2, 1.1)
WI = YI + 3.81
s.wire(XI + 5.08, WI, XI + 10, WI)
s.junction(XI + 10, WI)
s.sym("C", "CTW", ".1u 200V", XI + 10, WI + 3.81, lx=2.6, ly=0.0)
s.gnd(XI + 10, WI + 7.62)
l, r = s.series_h("C", "CINT", ".01u", XI + 19, WI)
s.wire(XI + 10, WI, l, WI)

# V4B: LFO cathodyne phase splitter (pins 6-8; V4A pins 1-3 unused!)
X4 = 176.0
Y4 = WI
t4b = s.triode("V4B", "12AX7", X4, Y4, unit=1)
s.text("V4A unused", X4 - 22, Y4 - 14, 1.0)
s.wire(r, Y4, t4b["g"][0], Y4)
s.junction(162, Y4)
# Plate load 56k to C (+370 V on both pages)
s.plate_load("RLC", "56k", t4b["p"], "C")
# Cathode: 1.5k (RKC1) -> J4B -> 56k (RKC2) -> GND; RGC (1M) grid to J4B
s.wire(X4, Y4 + 7.62, X4, Y4 + 10)
s.sym("R", "RKC1", "1.5k", X4, Y4 + 13.81, lx=2.8, ly=0.0)
J4Y = Y4 + 17.62
s.junction(X4, J4Y)
s.sym("R", "RKC2", "56k", X4, J4Y + 3.81, lx=2.8, ly=0.0)
s.gnd(X4, J4Y + 7.62)
s.wire(162, Y4, 162, J4Y - 11.81)
s.sym("R", "RGC", "1M", 162, J4Y - 8.0, lx=-8.8, ly=0.0)
s.wire(162, J4Y - 4.19, 162, J4Y)
s.wire(162, J4Y, X4, J4Y)
# V4B plate output -> .1u to GND + .05u + 1M -> GV1
P4T = Y4 - 7.62 - 3.48
s.junction(X4, P4T)
s.wire(X4, P4T, 188, P4T)
s.junction(188, P4T)
s.sym("C", "CP4B", ".1u", 188, P4T + 3.81, lx=-8.2, ly=0.0)
s.gnd(188, P4T + 7.62)
l, r = s.series_h("C", "CC1", ".05u", 196, P4T)
s.wire(188, P4T, l, P4T)
l2, r2 = s.series_h("R", "RC1", "1M", 206, P4T)
s.wire(r, P4T, l2, P4T)
s.wire(r2, P4T, 214, P4T)
s.glabel("GV1", 214, P4T, 0)
# V4B cathode output -> .1u to GND + .05u + 1M -> GV2
K4T = Y4 + 10
s.junction(X4, K4T)
s.wire(X4, K4T, 188, K4T)
s.junction(188, K4T)
s.sym("C", "CK4B", ".1u", 188, K4T + 3.81, lx=-8.2, ly=0.0)
s.gnd(188, K4T + 7.62)
l, r = s.series_h("C", "CC2", ".05u", 196, K4T)
s.wire(188, K4T, l, K4T)
l2, r2 = s.series_h("R", "RC2", "1M", 206, K4T)
s.wire(r, K4T, l2, K4T)
s.wire(r2, K4T, 214, K4T)
s.glabel("GV2", 214, K4T, 0)

# ============================ PHASE INVERTER V6 (LTP) ================
XPI = 316.0
YPH = 68.0
YPB = 118.0
JY = 97.0
XJ = XPI - 20.0
s.caption("Long-tailed-pair phase inverter (V6)", 272, 30, 1.5)
l, r = s.series_h("C", "CPIN", ".001u", XM + 16, YPH)
s.wire(XM + 8, YPH, l, YPH)
t6a = s.triode("V6A", "7025", XPI, YPH, unit=2)
t6b = s.triode("V6B", "7025", XPI, YPB, unit=1)
s.wire(r, YPH, t6a["g"][0], YPH)
s.plate_load("RLA", "82k 5%", t6a["p"], "B_PI")
s.plate_load("RLB", "100k 5%", t6b["p"], "B_PI")
# Joined cathodes -> RTAIL 820 -> JPI
s.wire(XPI, YPH + 7.62, XPI, YPH + 10)
s.wire(XPI, YPH + 10, XPI - 8, YPH + 10)
s.wire(XPI, YPB + 7.62, XPI, YPB + 10)
s.wire(XPI, YPB + 10, XPI - 14, YPB + 10)
s.wire(XPI - 14, YPB + 10, XPI - 14, YPB - 10)
s.wire(XPI - 14, YPB - 10, XPI - 8, YPB - 10)
s.wire(XPI - 8, YPH + 10, XPI - 8, YPB - 10)
s.junction(XPI - 8, JY)
tl, tr = s.series_h("R", "RTAIL", "820", XPI - 13.5, JY)
s.wire(tr, JY, XPI - 8, JY)
s.wire(XJ, JY, tl, JY)
s.junction(XJ, JY)
s.sym("R", "RGA", "1M", XJ, JY - 8, lx=-9.0)
s.wire(XJ, JY - 4.19, XJ, JY)
s.wire(XJ, JY - 11.81, XJ, YPH)
s.junction(XJ, YPH)
s.sym("R", "RGB", "1M", XJ - 4, JY + 8, lx=-9.0)
s.wire(XJ - 4, JY + 4.19, XJ - 4, JY)
s.wire(XJ - 4, JY, XJ, JY)
s.junction(XJ - 4, JY)
s.wire(XJ - 4, JY + 11.81, XJ - 4, YPB)
s.junction(XJ - 4, YPB)
s.wire(XJ - 4, YPB, t6b["g"][0], YPB)
# Tail -> 6.8k -> foot node NFT (100k NFB, 4.7k to GND, 25k-L Presence + .1u 200V)
NFX = XJ - 26.0
tl, tr = s.series_h("R", "RT2", "6.8k", XJ - 14, JY)
s.wire(tr, JY, XJ - 4, JY)
s.wire(tl, JY, NFX, JY)
s.junction(NFX, JY)
l, r = s.series_h("R", "RNFB", "100k", NFX - 8, JY)
s.wire(r, JY, NFX, JY)
s.wire(l, JY, NFX - 16, JY)
s.glabel("SPKR", NFX - 16, JY, 180)
l, r = s.series_h("C", "CGB", ".1u 200V", XJ - 14, YPB)
s.wire(r, YPB, XJ - 4, YPB)
s.wire(NFX, YPB, l, YPB)
s.wire(NFX, JY, NFX, YPB)
s.junction(NFX, YPB)
TAP = YPB + 3.0
FGY = YPB + 21.0
s.wire(NFX, YPB, NFX, TAP)
s.junction(NFX, TAP)
s.wire(NFX, TAP, NFX, TAP + 3.5)
s.sym("R", "RPRES", "4.7k", NFX, TAP + 7.31, lx=2.8, ly=0.0)
s.wire(NFX, TAP + 11.12, NFX, FGY)
s.gnd(NFX, FGY)
# Presence pot (layout p. 2): CW lug pin 1 on feedback node (TAP); wiper pin 2
# tied to CCW lug pin 3 -> CPRES .1u 200V -> GND.
PX = NFX - 12.0
s.wire(NFX, TAP, PX, TAP)
s.sym("POT", "VRPRES", "25k-L", PX, TAP + 3.81, lx=-11.0, ly=0.0)
s.wire(PX + 5.08, TAP + 3.81, PX + 5.08, TAP + 7.62)
s.wire(PX + 5.08, TAP + 7.62, PX, TAP + 7.62)
s.junction(PX, TAP + 7.62)
s.sym("C", "CPRES", ".1u 200V", PX, TAP + 11.43, lx=-10.8, ly=0.0)
s.wire(PX, TAP + 15.24, PX, FGY)
s.gnd(PX, FGY)
s.text("Presence", PX - 6, FGY + 4.5, 1.1)
# 47p across plates + 0.1u output couplers
teeH = YPH - 7.62 - 3.48
teeC = YPB - 7.62 - 3.48
XCP = XPI + 14.0
XC = XPI + 24.0
s.junction(XPI, teeH)
s.wire(XPI, teeH, XC - 3.81, teeH)
s.junction(XPI, teeC)
s.wire(XPI, teeC, XC - 3.81, teeC)
s.junction(XCP, teeH)
s.junction(XCP, teeC)
s.wire(XCP, teeH, XCP, teeH + 7.29)
s.sym("C", "CPP", "47p", XCP, teeH + 11.1, lx=2.6, ly=0.0)
s.wire(XCP, teeH + 14.91, XCP, teeC)
s.series_h("C", "C1", ".1u", XC, teeH)
s.series_h("C", "C2", ".1u", XC, teeC)

# ============================ OUTPUT PAIR V7/V8 (5881) + TR3 =========
XOUT = 376.0
XG = XC + 10.0
s.caption("Output pair — 5881, grounded cathodes, fixed bias", 346, 30, 1.5)
plates = {}
for gy, tee, vref, glref, scref in ((YPH, teeH, "V7", "RGL1", "RSC1"),
                                    (YPB, teeC, "V8", "RGL2", "RSC2")):
    s.wire(XC + 3.81, tee, XG, tee)
    s.wire(XG, tee, XG, gy)
    s.wire(XG, gy, XOUT - 7.62, gy)
    p = s.pentode(vref, "5881", XOUT, gy)
    plates[vref] = p["p"]
    s.junction(XG + 6, gy)
    s.sym("R", glref, "220k 5%", XG + 6, gy + 3.81, lx=3.0, ly=2.4)
    s.wire(XG + 6, gy + 7.62, XG + 6, gy + 10.16)
    s.glabel("-55V", XG + 6, gy + 10.16, 270)
    s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 6, p["g2"][1])
    s.sym("R", scref, "470 1W", p["g2"][0] + 6 + 3.81, p["g2"][1], rot=90, lx=-3.2, ly=-6.2)
    s.wire(p["g2"][0] + 6 + 7.62, p["g2"][1], p["g2"][0] + 6 + 11, p["g2"][1])
    s.glabel("A", p["g2"][0] + 6 + 11, p["g2"][1], 0)
    s.gnd(XOUT, p["k"][1])

XT3 = 424.0
ot = s.ot_pp("TR3", "45550/45548", XT3, 92, lx=-8.0, ly=-14.5)
s.wire(*plates["V7"], XOUT, 54)
s.wire(XOUT, 54, XT3 - 13, 54)
s.wire(XT3 - 13, 54, XT3 - 13, ot["pri_a"][1])
s.wire(XT3 - 13, ot["pri_a"][1], *ot["pri_a"])
s.wire(*plates["V8"], XOUT, 105)
s.wire(XOUT, 105, XT3 - 13, 105)
s.wire(XT3 - 13, 105, XT3 - 13, ot["pri_b"][1])
s.wire(XT3 - 13, ot["pri_b"][1], *ot["pri_b"])
s.wire(*ot["ct"], XT3 - 17, ot["ct"][1])
s.glabel("B_RES", XT3 - 17, ot["ct"][1], 180)
s.wire(*ot["sec_h"], XT3 + 12, ot["sec_h"][1])
s.junction(XT3 + 12, ot["sec_h"][1])
s.wire(XT3 + 12, ot["sec_h"][1] - 4.5, XT3 + 12, ot["sec_h"][1])
s.glabel("SPKR", XT3 + 12, ot["sec_h"][1] - 4.5, 90)
s.wire(*ot["sec_c"], XT3 + 12, ot["sec_c"][1])
s.gnd(XT3 + 12, ot["sec_c"][1], 0)
# Parallel speaker jacks: JSPK (shorting, norm -> sleeve -> GND) + JEXT (layout p. 2)
jk1 = s.jack_sw("JSPK", "spkr", XT3 + 26, 92, lx=3.8, ly=-2.5)
jk2 = s.jack("JEXT", "ext spkr", XT3 + 26, 108, lx=3.8, ly=-2.5)
s.wire(XT3 + 12, ot["sec_h"][1], *jk1["tip"])
s.junction(XT3 + 16, ot["sec_h"][1])
s.wire(XT3 + 16, ot["sec_h"][1], XT3 + 16, jk2["tip"][1])
s.wire(XT3 + 16, jk2["tip"][1], *jk2["tip"])
s.wire(jk1["sleeve"][0], jk1["sleeve"][1], XT3 + 18, jk1["sleeve"][1])
s.gnd(XT3 + 18, jk1["sleeve"][1], 270)
s.wire(jk1["norm"][0], jk1["norm"][1], XT3 + 18, jk1["norm"][1])
s.wire(XT3 + 18, jk1["norm"][1], XT3 + 18, jk1["sleeve"][1])
s.junction(XT3 + 18, jk1["sleeve"][1])
s.wire(jk2["sleeve"][0], jk2["sleeve"][1], XT3 + 18, jk2["sleeve"][1])
s.gnd(XT3 + 18, jk2["sleeve"][1], 270)

# ============================ POWER SUPPLY ============================
BY = 208.0
s.caption("Power supply — 3+3 silicon rectifier (no snubbers), 2×20 µF reservoir, standby SW2, TR2 choke, droppers", 224, 174, 1.4)
for yy, refs, net, ly in ((BY - 16, ("D1", "D2", "D3"), "HT_A", -5.2),
                          (BY - 8, ("D4", "D5", "D6"), "HT_B", 4.8)):
    s.glabel(net, 226, yy, 180)
    s.wire(226, yy, 230.92, yy)
    for k, ref in enumerate(refs):
        s.sym("DIODE_SS", ref, "Si", 236 + 10.16 * k, yy, lx=-2.0, ly=ly)
    s.wire(236 + 10.16 * 2 + 5.08, yy, 268, yy)
s.wire(268, BY - 16, 268, BY)
s.junction(268, BY - 8)
# Two separate parallel reservoir cans (CF1R, CF2R) ahead of standby switch SW2
s.wire(268, BY, 276, BY)
s.junction(276, BY)
s.sym("C", "CF1R", "20u 600V", 276, BY + 3.81, lx=-11.2, ly=1.6)
s.gnd(276, BY + 7.62)
s.wire(276, BY, 288, BY)
s.junction(288, BY)
s.sym("C", "CF2R", "20u 600V", 288, BY + 3.81, lx=2.6, ly=1.6)
s.gnd(288, BY + 7.62)
sbl, sbr = s.switch("SW2", "Standby", 298, BY, lx=-4.2, ly=-6.2)
s.wire(288, BY, sbl, BY)
s.wire(sbr, BY, 308, BY)
s.junction(308, BY)
s.wire(308, BY, 308, BY - 4.0)
s.glabel("B_RES", 308, BY - 4.0, 90)
s.wire(308, BY, 312.38, BY)
s.sym("CHOKE", "TR2", "125C1A", 320, BY)
s.wire(327.62, BY, 336, BY)
# Branch 1: A -> 4.7k 1W -> B_PI -> 27k 1W -> B
for net, x, cref in (("A", 336, "CFA"), ("B_PI", 354, "CFPI"), ("B", 372, "CFB")):
    s.junction(x, BY)
    s.wire(x, BY, x, BY - 4.0)
    s.glabel(net, x, BY - 4.0, 90)
    s.sym("C", cref, "20u 600V", x, BY + 3.81, lx=2.6, ly=1.6)
    s.gnd(x, BY + 7.62)
l, r = s.series_h("R", "RD1", "4.7k 1W", 345, BY)
s.wire(336, BY, l, BY)
s.wire(r, BY, 354, BY)
l, r = s.series_h("R", "RD2", "27k 1W", 363, BY)
s.wire(354, BY, l, BY)
s.wire(r, BY, 372, BY)
# Branch 2: A -> 27k 1W -> C -> 27k 1W -> B_OSC
BY2 = BY + 24.0
s.glabel("A", 326, BY2, 180)
for net, x, cref in (("C", 346, "CFC"), ("B_OSC", 364, "CFOSC")):
    s.junction(x, BY2)
    s.wire(x, BY2, x, BY2 - 4.0)
    s.glabel(net, x, BY2 - 4.0, 90)
    s.sym("C", cref, "20u 600V", x, BY2 + 3.81, lx=2.6, ly=1.6)
    s.gnd(x, BY2 + 7.62)
l, r = s.series_h("R", "RD3", "27k 1W", 336, BY2)
s.wire(326, BY2, l, BY2)
s.wire(r, BY2, 346, BY2)
l, r = s.series_h("R", "RD4", "27k 1W", 355, BY2)
s.wire(346, BY2, l, BY2)
s.wire(r, BY2, 364, BY2)

# TR1 (67233) + mains side: AC switch SW1 in one lead, 3 A fuse F1 in the
# other, and two-position SPDT ground switch SW3 + .05u 600V cap CGRD on the
# cord side of both (drawn resting on the switched lead, as on K-FJ p. 1).
PTX, PTY = 434.0, 212.0
pt = s.pt("TR1", "67233", PTX, PTY, lx=-6.35, ly=-11.9, tap=True)
s.wire(pt["tap"][0], pt["tap"][1], pt["tap"][0] + 4, pt["tap"][1])
s.glabel("HT_TAP", pt["tap"][0] + 4, pt["tap"][1], 0)
s.wire(*pt["ht_a"], PTX + 14, PTY - 5.08)
s.glabel("HT_A", PTX + 14, PTY - 5.08, 0)
s.wire(*pt["ht_b"], PTX + 14, PTY + 5.08)
s.glabel("HT_B", PTX + 14, PTY + 5.08, 0)
s.wire(*pt["ht_ct"], PTX + 14, PTY)
s.gnd(PTX + 14, PTY, 0)

MX0 = 392.0
s.glabel("MAINS A", MX0, PTY - 5.08, 180)
sw_l, sw_r = s.switch("SW1", "AC switch", MX0 + 16, PTY - 5.08, lx=-5.2, ly=-5.5)
s.wire(MX0, PTY - 5.08, sw_l, PTY - 5.08)
s.wire(sw_r, PTY - 5.08, *pt["pri1"])

s.glabel("MAINS B", MX0, PTY + 5.08, 180)
fl, fr = s.fuse("F1", "3 A", MX0 + 16, PTY + 5.08, lx=-2.8, ly=4.5)
s.wire(MX0, PTY + 5.08, fl, PTY + 5.08)
s.wire(fr, PTY + 5.08, *pt["pri2"])

YG = PTY + 26.0
s.gnd(MX0 + 8, YG)
cgl, cgr = s.series_h("C", "CGRD", ".05u 600V", MX0 + 15, YG)
s.wire(MX0 + 8, YG, cgl, YG)
s.sym("SWITCH", "SW3", "ground switch", MX0 + 27, YG, lx=-3.2, ly=-6.0)
s.wire(cgr, YG, MX0 + 21.92, YG)
s.junction(MX0 + 6, PTY - 5.08)
s.wire(MX0 + 6, PTY - 5.08, MX0 + 6, YG - 11)
s.wire(MX0 + 6, YG - 11, MX0 + 32.08, YG - 11)
s.wire(MX0 + 32.08, YG - 11, MX0 + 32.08, YG)         # upper throw contact
s.junction(MX0 + 2, PTY + 5.08)
s.wire(MX0 + 2, PTY + 5.08, MX0 + 2, YG + 8)
s.wire(MX0 + 2, YG + 8, MX0 + 32.08, YG + 8)
s.wire(MX0 + 32.08, YG + 8, MX0 + 32.08, YG + 4)      # lower throw contact (open)

# Pilot lamp (layout p. 2, across the green heater leads)
lp = s.lamp("PL1", "pilot", MX0 + 16, YG + 25)
s.wire(*lp["hi"], lp["hi"][0], YG + 18)
s.glabel("HTR_A", lp["hi"][0], YG + 18, 90)
s.wire(*lp["lo"], lp["lo"][0], YG + 32)
s.glabel("HTR_B", lp["lo"][0], YG + 32, 270)

# Negative fixed-bias supply (-55 V): HT_TAP -> DBIAS (cathode toward tap) ->
# CBIAS1 (8u 150V, + to GND) -> RBIAS2 (15k) -> CBIAS2 (8u 150V, + to GND) &
# RBIAS1 (56k) -> -55V (netlist NBIAS).
YBI = 264.0
s.caption("Bias supply — single diode, 8 µF · 150 V ×2 (+ to ground), 15 kΩ series, 56 kΩ bleeder: −55 V", 226, 252, 1.3)
s.glabel("HT_TAP", 226, YBI, 180)
s.wire(226, YBI, 232.92, YBI)
s.sym("DIODE_SS", "DBIAS", "Si", 238, YBI, lx=-2.0, ly=-5.4, rot=180, label_rot=0)
s.wire(243.08, YBI, 252, YBI)
s.junction(252, YBI)
s.sym("C", "CBIAS1", "8u 150V", 252, YBI + 3.81, lx=-11.2, ly=1.6)
s.gnd(252, YBI + 7.62)
l, r = s.series_h("R", "RBIAS2", "15k", 262, YBI)
s.wire(252, YBI, l, YBI)
s.wire(r, YBI, 294, YBI)
s.junction(274, YBI)
s.sym("C", "CBIAS2", "8u 150V", 274, YBI + 3.81, lx=2.6, ly=1.6)
s.gnd(274, YBI + 7.62)
s.junction(286, YBI)
s.sym("R", "RBIAS1", "56k", 286, YBI + 3.81, lx=2.8, ly=0.0)
s.gnd(286, YBI + 7.62)
s.glabel("-55V", 294, YBI, 0)

s.write(OUT)
print(f"wrote {OUT}")
