#!/usr/bin/env python3
"""Generate amps/6g13a/schematic.kicad_sch from the stage-template library.

Values per the published Fender "Vibrasonic" Model 6G13-A drawing (K-FJ,
pages 1 and 2) — see amps/6g13a/meta.yaml and notes.md. Redrawn from circuit
facts, never a trace of a factory drawing.

Layout:
  - Top left: Vibrato channel (J1V/J2V -> V1A -> tapped-treble stack -> V2A ->
    RL2A/RLD2A decoupled plate with CD2A across both -> CC1D).
  - Mid left: Normal channel (J1N/J2N -> V1B -> tapped-treble stack -> V2B ->
    CC2D/RM2 -> VMIX).
  - Top mid: Harmonic vibrato band-splitting network (AC-only island) + V5
    mixer pair (4.7k / 4u shared cathode) -> RMV1/RMV2 -> VMIX.
  - Top right: Long-tailed-pair phase inverter V6 (82k/100k 5%, 47p, 0.1u
    couplers, 100k NFB, 4.7k + 25k-L/.1-200 Presence) + V7/V8 5881 output pair
    + TR3 (45550 16 ohm / 45548 8 ohm) + parallel speaker jacks JSPK/JEXT.
  - Bottom left: V3A vibrato oscillator + V3B direct-coupled cathode follower
    (both excluded from DC model) + V4B LFO cathodyne phase splitter (V4A
    unused on both factory pages).
  - Bottom right: 3+3 silicon HT rectifier (no snubbers), 20u 600V x2
    reservoir, standby switch SWSB, TR2 choke (125C1A), dropper chain to
    B_PI (+415), B (+300), C (+370), B_OSC (+350), TR1 (67233) with mains
    switch/fuse/ground switch/death cap/pilot lamp, and -55 V bias supply
    (DBIAS, 8u 150V x2 with + to ground, 15k series, 56k bleeder).

Note on p. 1 vs p. 2: K-FJ page 1 returns V4B's 56k plate load (RLC) to rail C
(+370 V); page 2 jumps it under the board to the +350 V oscillator rail. This
sheet follows page 1. Also, RTOF reads 2.2M clearly on page 2 (slightly
smudged on page 1).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "6g13a" / "schematic.kicad_sch"
s = Sch()

GB = 42    # input grid-bus x
VX = 56    # first-stage triode x
XB = 148   # second-stage triode x


def inputs(y, j1_ref, j2_ref, tag, r_in2, r_in1, rleak):
    """Two-input front end: input 1 carries a shorting jack (norm grounded)
    and the 1M leak at its tip end; both inputs feed 68k stoppers to GB."""
    j2 = s.jack(j2_ref, f"{tag} 2", 14, y + 6, mirror=True, lx=-6.0, ly=5.0)
    s.wire(j2["sleeve"][0], j2["sleeve"][1], 22, j2["sleeve"][1])
    s.gnd(22, j2["sleeve"][1])
    l, r = s.series_h("R", r_in2, "68k", 30, j2["tip"][1])
    s.wire(j2["tip"][0], j2["tip"][1], l, j2["tip"][1])
    s.wire(r, j2["tip"][1], GB, j2["tip"][1])
    s.wire(GB, j2["tip"][1], GB, y)

    j1 = s.jack_sw(j1_ref, f"{tag} 1", 14, y - 6, mirror=True, lx=-6.0, ly=-8.0)
    s.wire(j1["sleeve"][0], j1["sleeve"][1], 21, j1["sleeve"][1])
    s.wire(j1["norm"][0], j1["norm"][1], 21, j1["norm"][1])
    s.wire(21, j1["norm"][1], 21, j1["sleeve"][1])
    s.junction(21, j1["sleeve"][1])
    s.gnd(21, j1["sleeve"][1])
    s.wire(j1["tip"][0], j1["tip"][1], 24, j1["tip"][1])
    s.junction(24, j1["tip"][1])
    s.sym("R", rleak, "1M", 24, j1["tip"][1] - 3.81, lx=-8.6, ly=0.0)
    s.gnd(24, j1["tip"][1] - 7.62, 90)
    l, r = s.series_h("R", r_in1, "68k", 32, j1["tip"][1])
    s.wire(24, j1["tip"][1], l, j1["tip"][1])
    s.wire(r, j1["tip"][1], GB, j1["tip"][1])
    s.wire(GB, j1["tip"][1], GB, y)
    s.junction(GB, y)


def tapped_tone_stack(y, rs, ct, vrt, ctb, cfa, cfb, vrb, rf, vrv):
    """Tapped-treble ladder as drawn on both channels of K-FJ:
    plate tee -> 250p (CT) -> Treble pin 1 (hot, 350k 70k tap)
              -> 100k (RS) -> slope foot -> .1u (CFA) -> Treble pin 4 (tap) + Bass top
                                         -> .02u (CFB) -> Bass foot (wiper strapped) + 6.8k to GND
    Treble pin 3 (cold) -> .003u (CTB) -> GND
    Treble pin 2 (wiper) -> Volume (1M-A) pin 1 (hot), wiper -> V2 grid."""
    tee = y - 7.62 - 3.48
    s.junction(VX, tee)

    # Treble cap branch (top)
    ty = tee - 11
    s.wire(VX, tee, 66, tee)
    s.junction(66, tee)
    s.wire(66, tee, 66, ty - 3.81)
    cl, cr = s.series_h("C", ct, "250p", 78, ty - 3.81)
    s.wire(66, ty - 3.81, cl, ty - 3.81)
    vrt_x = 104
    s.wire(cr, ty - 3.81, vrt_x, ty - 3.81)
    s.sym("POT_TAP", vrt, "350k-70k", vrt_x, ty, lx=3.0, ly=-8.5)
    # Cold lug bleed: pin 3 -> .003u -> GND
    s.wire(vrt_x, ty + 3.81, vrt_x, ty + 6.0)
    s.sym("C", ctb, ".003u", vrt_x, ty + 9.81, lx=2.8, ly=0.0)
    s.gnd(vrt_x, ty + 13.62)

    # Slope resistor: IN -> RS -> slope foot
    s.wire(66, tee, 66, tee + 2.5)
    s.sym("R", rs, "100k", 66, tee + 6.31, lx=-9.0, ly=0.0)
    foot_y = tee + 10.12
    s.wire(66, foot_y, 66, foot_y + 2.5)
    s.junction(66, foot_y + 2.5)
    # Bass cap (.1u) to Treble tap (pin 4 at vrt_x - 5.08, ty + 1.524)
    tap_y = ty + 1.524
    s.wire(66, foot_y + 2.5, 76, foot_y + 2.5)
    s.wire(76, foot_y + 2.5, 76, tap_y)
    c1l, c1r = s.series_h("C", cfa, ".1u", 84, tap_y)
    s.wire(76, tap_y, c1l, tap_y)
    s.wire(c1r, tap_y, 92, tap_y)
    s.junction(92, tap_y)
    s.wire(92, tap_y, vrt_x - 5.08, tap_y)

    # Mid/bass-lower cap (.02u) from slope foot down to Bass foot (VRB bottom)
    by_mid = foot_y + 12.0
    s.wire(66, foot_y + 2.5, 66, by_mid)
    c2l, c2r = s.series_h("C", cfb, ".02u", 78, by_mid)
    s.wire(66, by_mid, c2l, by_mid)
    s.wire(c2r, by_mid, 92, by_mid)
    s.junction(92, by_mid)

    # Bass pot (rheostat): top pin 1 at node 92/tap_y, bottom pin 3 at 92/by_mid,
    # wiper (pin 2, left/mirrored) strapped to pin 3.
    vrb_y = (tap_y + by_mid) / 2
    s.wire(92, tap_y, 92, vrb_y - 3.81)
    s.sym("POT", vrb, "250k-A", 92, vrb_y, mirror="y", lx=-12.8, ly=-2.0)
    s.wire(92, vrb_y + 3.81, 92, by_mid)
    s.wire(92 - 5.08, vrb_y, 86, vrb_y)
    s.wire(86, vrb_y, 86, by_mid)
    s.junction(86, by_mid)
    # Bass foot resistor 6.8k to GND
    s.sym("R", rf, "6.8k", 92, by_mid + 3.81, lx=2.8, ly=0.0)
    s.gnd(92, by_mid + 7.62)

    # Volume pot 1M-A fed from Treble wiper (vrt_x + 5.08, ty)
    vol_x = 122
    s.wire(vrt_x + 5.08, ty, vol_x, ty)
    s.sym("POT", vrv, "1M-A", vol_x, ty + 3.81, lx=-10.2, ly=-9.2)
    s.gnd(vol_x, ty + 7.62)
    return vol_x + 5.08, ty + 3.81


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
s.note('Rails: B_RES +450 (pre-choke, OT CT) · A +448 (post-choke, 5881 screens) · B_PI +415 (V6 LTP PI) · B +300 (both channels) · C +370 (V5 harmonic vibrato; V4B on p. 1) · B_OSC +350 (V3 osc/CF; V4B on p. 2) · bias -55 V')
s.note('V3A (oscillator) and V3B (direct-coupled cathode follower) are drawn in full and excluded from the DC model. V4A (pins 1-3) is unused on both factory pages.')
s.note('Harmonic vibrato band-splitting input network (CC1D, CV2, RLP, CLP, CV1) is purely AC-coupled and omitted from the DC netlist (singular matrix at DC).')
s.note('p. 1 vs p. 2: RLC (56k, V4B plate load) returns to rail C (+370 V) on p. 1 and jumps to +350 V on p. 2; this sheet follows p. 1. RTOF reads 2.2M clearly on p. 2.')

# ============================ CHANNEL 1: VIBRATO (top) ===============
Y1 = 58
s.caption('Vibrato channel — V1A, tapped-treble tone network, Volume, V2A (into harmonic vibrato)', 10, 16, 1.6)
inputs(Y1, "J1V", "J2V", "VIB", "R1N", "R1H", "RG1A")
t1a = s.triode("V1A", "7025", VX, Y1, unit=1)
s.wire(GB, Y1, t1a["g"][0], Y1)
s.plate_load("RL1A", "100k", t1a["p"], "B")
cathode_pair(VX, Y1, "RK1A", "CK1A", rval="1.5k")
wx, wy = tapped_tone_stack(Y1, "RS1T", "CT1", "VRT1", "CTB1", "CF1A", "CF1B", "VRB1", "RF1", "VRV1")
t2a = s.triode("V2A", "7025", XB, Y1, lx=6.0, ly=-6.0, unit=1)
s.wire(wx, wy, 134, wy)
s.wire(134, wy, 134, Y1)
s.wire(134, Y1, t2a["g"][0], Y1)
# V2A plate: 100k -> N2D -> 10k -> B; CD2A (.003u) bypasses BOTH from plate to B
P2A_Y = Y1 - 7.62
s.wire(XB, P2A_Y, XB, P2A_Y - 3.5)
s.junction(XB, P2A_Y - 3.5)
s.sym("R", "RL2A", "100k", XB, P2A_Y - 7.31, lx=2.8, ly=0.0)
N2D_Y = P2A_Y - 11.12
s.junction(XB, N2D_Y)
s.sym("R", "RLD2A", "10k", XB, N2D_Y - 3.81, lx=2.8, ly=0.0)
RB_TOP = N2D_Y - 7.62
s.junction(XB, RB_TOP)
s.wire(XB, RB_TOP, XB, RB_TOP - 3.5)
s.glabel("B", XB, RB_TOP - 3.5, 90)
# CD2A (.003u) on LEFT bridging P2A -> B (never crossing CC1D on the right!)
CDX = XB - 10
s.wire(XB, P2A_Y - 3.5, CDX, P2A_Y - 3.5)
s.wire(CDX, P2A_Y - 3.5, CDX, P2A_Y - 7.31)
s.sym("C", "CD2A", ".003u", CDX, P2A_Y - 11.12, lx=-10.2, ly=0.0)
s.wire(CDX, P2A_Y - 14.93, CDX, RB_TOP)
s.wire(CDX, RB_TOP, XB, RB_TOP)
# Shared V2 cathode [D] -> K2 label
cathode_pair(XB, Y1, "RK2", "CK2", label="K2", rval="820")
# CC1D (.05u) output coupler from N2D toward band splitter
cl, cr = s.series_h("C", "CC1D", ".05u", 162, N2D_Y)
s.wire(XB, N2D_Y, cl, N2D_Y)
s.wire(cr, N2D_Y, 174, N2D_Y)

# ============================ CHANNEL 2: NORMAL ======================
Y2 = 132
s.caption('Normal channel — V1B, tapped-treble tone network, Volume, V2B (to mixing node)', 10, 92, 1.6)
inputs(Y2, "J1N", "J2N", "NRM", "R2N", "R2H", "RG1B")
t1b = s.triode("V1B", "7025", VX, Y2, unit=2)
s.wire(GB, Y2, t1b["g"][0], Y2)
s.plate_load("RL1B", "100k", t1b["p"], "B")
cathode_pair(VX, Y2, "RK1B", "CK1B", rval="1.5k")
wx, wy = tapped_tone_stack(Y2, "RS2T", "CT2", "VRT2", "CTB2", "CF2A", "CF2B", "VRB2", "RF2", "VRV2")
t2b = s.triode("V2B", "7025", XB, Y2, lx=6.0, ly=-6.0, unit=2)
s.wire(wx, wy, 134, wy)
s.wire(134, wy, 134, Y2)
s.wire(134, Y2, t2b["g"][0], Y2)
s.plate_load("RL2B", "100k", t2b["p"], "B")
cathode_label(XB, Y2, "K2")
tee2 = Y2 - 7.62 - 3.48
s.junction(XB, tee2)
cl, cr = s.series_h("C", "CC2D", ".05u", 158, tee2)
s.wire(XB, tee2, cl, tee2)
ml, mr = s.series_h("R", "RM2", "220k", 170, tee2)
s.wire(cr, tee2, ml, tee2)
s.wire(mr, tee2, 180, tee2)
s.glabel("VMIX", 180, tee2, 0)

# ============================ HARMONIC VIBRATO: SPLITTER + V5 ========
XVIN = 174
XV5 = 228
YA = 50
YB = 104
s.caption('Harmonic vibrato — band splitter (AC-only) and V5 mixer pair', 176, 16, 1.5)
s.wire(XVIN, N2D_Y, XVIN, YA)
s.junction(XVIN, YA)
# High-pass branch: 250p directly to V5A grid
c2l, c2r = s.series_h("C", "CV2", "250p", 190, YA)
s.wire(XVIN, YA, c2l, YA)
t5a = s.triode("V5A", "7025", XV5, YA, unit=2)
s.wire(c2r, YA, t5a["g"][0], YA)
s.junction(204, YA)
s.wire(204, YA, 204, YA - 6)
s.glabel("GV1", 204, YA - 6, 90)
s.junction(212, YA)
# Low-pass branch: 220k down -> node -> .01u to GND, .005u to V5B grid
s.wire(XVIN, YA, XVIN, YA + 12)
s.sym("R", "RLP", "220k", XVIN, YA + 15.81, lx=-9.2, ly=0.0)
LP_Y = YA + 19.62
s.wire(XVIN, LP_Y, XVIN, YB)
s.junction(XVIN, YB)
s.sym("C", "CLP", ".01u", XVIN, YB + 3.81, lx=-8.6, ly=0.0)
s.gnd(XVIN, YB + 7.62)
c1l, c1r = s.series_h("C", "CV1", ".005u", 190, YB)
s.wire(XVIN, YB, c1l, YB)
t5b = s.triode("V5B", "7025", XV5, YB, unit=1)
s.wire(c1r, YB, t5b["g"][0], YB)
s.junction(204, YB)
s.wire(204, YB, 204, YB + 6)
s.glabel("GV2", 204, YB + 6, 270)
s.junction(212, YB)
# Grid leaks RGV1 / RGV2 (1M each) to GND midpoint
GSY = (YA + YB) / 2
s.wire(212, YA, 212, GSY - 11.62)
s.sym("R", "RGV1", "1M", 212, GSY - 7.81, lx=-9.0, ly=0.0)
s.wire(212, GSY - 4.0, 212, GSY)
s.junction(212, GSY)
s.wire(212, GSY, 212, GSY + 4.0)
s.sym("R", "RGV2", "1M", 212, GSY + 7.81, lx=-9.0, ly=0.0)
s.wire(212, GSY + 11.62, 212, YB)
s.gnd(212, GSY)   # Wait: check vertical orientation — move stub left!

# Actually remove that vertical stub conflict: let's redo GSY ground cleanly
s.items.pop()
s.wire(212, GSY, 205, GSY)
s.gnd(205, GSY, 270)

# V5 plate loads off C (+370 V) and recombining 470k pair -> VMIX
s.plate_load("RLV1", "100k 5%", t5a["p"], "C")
s.plate_load("RLV2", "100k 5%", t5b["p"], "C")
teeA = YA - 7.62 - 3.48
teeB = YB - 7.62 - 3.48
XM = 244
s.junction(XV5, teeA)
s.wire(XV5, teeA, XM, teeA)
s.sym("R", "RMV1", "470k", XM, teeA + 4.81, lx=3.0, ly=0.0)
s.wire(XM, teeA, XM, teeA + 1.0)
s.junction(XV5, teeB)
s.wire(XV5, teeB, XM, teeB)
s.sym("R", "RMV2", "470k", XM, teeB - 4.81, lx=3.0, ly=0.0)
s.wire(XM, teeB, XM, teeB - 1.0)
YMIX = 68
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
XO = 64
YO = 222
s.caption('Vibrato oscillator V3A and cathode follower V3B (excluded from DC model), plus LFO cathodyne V4B (V4A unused)', 10, 174, 1.5)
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
# Speed rheostat 4M-RA + 100k to GND
s.wire(46, LAD, 46, LAD - 5.09)
s.sym("POT", "VRSPD", "4M-RA", 46, LAD - 8.9, lx=6.2, ly=-2.0)
s.wire(51.08, LAD - 8.9, 51.08, LAD - 12.71)
s.wire(51.08, LAD - 12.71, 46, LAD - 12.71)
s.junction(46, LAD - 12.71)
s.sym("R", "RSPD", "100k", 46, LAD - 16.52, lx=3.0, ly=0.0)
s.gnd(46, LAD - 20.33, 90)
s.text("Speed", 35, LAD - 9.5, 1.1)
# Node B: 1M feedback to cathode + vibrato pedal jack
s.sym("R", "RTOG1", "1M", 30, LAD + 3.81, lx=-8.8, ly=0.0)
s.wire(30, LAD + 7.62, 30, YO + 10)
jv = s.jack("JVIB", "vib pedal", 18, LAD - 15, mirror=True, lx=-4.0, ly=-6.5)
s.wire(jv["tip"][0], jv["tip"][1], 30, jv["tip"][1])
s.wire(30, jv["tip"][1], 30, LAD)
s.wire(jv["sleeve"][0], jv["sleeve"][1], 23, jv["sleeve"][1])
s.gnd(23, jv["sleeve"][1])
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

XCF = 94
YCF = 222
t3b = s.triode("V3B", "12AX7", XCF, YCF, unit=1)
s.wire(76, LAD, 80, LAD)
s.wire(80, LAD, 80, YCF)
s.wire(80, YCF, t3b["g"][0], YCF)
s.wire(t3b["p"][0], t3b["p"][1], t3b["p"][0], t3b["p"][1] - 4.0)
s.glabel("B_OSC", t3b["p"][0], t3b["p"][1] - 4.0, 90)
# V3B cathode: 470k to GND + tap to 2.2M + .02u -> Intensity
s.wire(XCF, YCF + 7.62, XCF, YCF + 10)
s.junction(XCF, YCF + 10)
s.sym("R", "RCFK", "470k", XCF, YCF + 13.81, lx=-9.2, ly=0.0)
s.gnd(XCF, YCF + 17.62)
l, r = s.series_h("R", "RTOF", "2.2M", 104, YCF + 10)
s.wire(XCF, YCF + 10, l, YCF + 10)
l2, r2 = s.series_h("C", "CTOF", ".02u", 116, YCF + 10)
s.wire(r, YCF + 10, l2, YCF + 10)
XI = 126
YI = YCF + 10
s.wire(r2, YI, XI, YI)
s.junction(XI, YI)
s.sym("C", "CTX", ".1u 200V", XI, YI + 3.81, lx=-10.8, ly=0.0)
s.gnd(XI, YI + 7.62)
s.wire(XI, YI, XI, YI - 4.0)
s.sym("POT", "VRINT", "10M-RA", XI, YI - 7.81, lx=-11.6, ly=-2.0)
s.gnd(XI, YI - 11.62, 90)
s.text("Intensity", XI - 3, YI - 17, 1.1)
WI = YI - 7.81
s.wire(XI + 5.08, WI, XI + 10, WI)
s.junction(XI + 10, WI)
s.sym("C", "CTW", ".1u 200V", XI + 10, WI + 3.81, lx=2.6, ly=0.0)
s.gnd(XI + 10, WI + 7.62)
l, r = s.series_h("C", "CINT", ".01u", XI + 19, WI)
s.wire(XI + 10, WI, l, WI)

# V4B: LFO cathodyne phase splitter (V4A unused!)
X4 = 166
Y4 = WI
t4b = s.triode("V4B", "12AX7", X4, Y4, unit=1)
s.text("V4A unused", X4 - 20, Y4 - 14, 1.0)
s.wire(r, Y4, t4b["g"][0], Y4)
s.junction(152, Y4)
# Plate load 56k to C (+370 V on p. 1)
s.plate_load("RLC", "56k", t4b["p"], "C")
# Cathode: 1.5k (RKC1) -> J4B -> 56k (RKC2) -> GND; RGC (1M) grid to J4B
s.wire(X4, Y4 + 7.62, X4, Y4 + 10)
s.sym("R", "RKC1", "1.5k", X4, Y4 + 13.81, lx=2.8, ly=0.0)
J4Y = Y4 + 17.62
s.junction(X4, J4Y)
s.sym("R", "RKC2", "56k", X4, J4Y + 3.81, lx=2.8, ly=0.0)
s.gnd(X4, J4Y + 7.62)
s.wire(152, Y4, 152, J4Y - 11.81)
s.sym("R", "RGC", "1M", 152, J4Y - 8.0, lx=-8.8, ly=0.0)
s.wire(152, J4Y - 4.19, 152, J4Y)
s.wire(152, J4Y, X4, J4Y)
# V4B plate output -> .1u to GND + .05u + 1M -> GV1
P4T = Y4 - 7.62 - 3.48
s.junction(X4, P4T)
s.wire(X4, P4T, 178, P4T)
s.junction(178, P4T)
s.sym("C", "CP4B", ".1u", 178, P4T + 3.81, lx=-8.2, ly=0.0)
s.gnd(178, P4T + 7.62)
l, r = s.series_h("C", "CC1", ".05u", 186, P4T)
s.wire(178, P4T, l, P4T)
l2, r2 = s.series_h("R", "RC1", "1M", 196, P4T)
s.wire(r, P4T, l2, P4T)
s.wire(r2, P4T, 204, P4T)
s.glabel("GV1", 204, P4T, 0)
# V4B cathode output -> .1u to GND + .05u + 1M -> GV2
K4T = Y4 + 10
s.junction(X4, K4T)
s.wire(X4, K4T, 178, K4T)
s.junction(178, K4T)
s.sym("C", "CK4B", ".1u", 178, K4T + 3.81, lx=-8.2, ly=0.0)
s.gnd(178, K4T + 7.62)
l, r = s.series_h("C", "CC2", ".05u", 186, K4T)
s.wire(178, K4T, l, K4T)
l2, r2 = s.series_h("R", "RC2", "1M", 196, K4T)
s.wire(r, K4T, l2, K4T)
s.wire(r2, K4T, 204, K4T)
s.glabel("GV2", 204, K4T, 0)

# ============================ PHASE INVERTER V6 (LTP) ================
XPI = 308
YPH = 68
YPB = 118
JY = 97
XJ = XPI - 20
s.caption("Long-tailed-pair phase inverter (V6)", 264, 30, 1.5)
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
NFX = XJ - 26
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
TAP = YPB + 3
FGY = YPB + 21
s.wire(NFX, YPB, NFX, TAP)
s.junction(NFX, TAP)
s.wire(NFX, TAP, NFX, TAP + 3.5)
s.sym("R", "RPRES", "4.7k", NFX, TAP + 7.31, lx=2.8, ly=0.0)
s.wire(NFX, TAP + 11.12, NFX, FGY)
s.gnd(NFX, FGY)
PX = NFX - 10
s.wire(NFX, TAP, PX + 5.08, TAP)
s.wire(PX + 5.08, TAP, PX, TAP)
s.sym("POT", "VRPRES", "25k-L", PX, TAP + 3.81, lx=-11.0, ly=0.0)
s.wire(PX + 5.08, TAP + 3.81, PX + 5.08, TAP)
s.junction(PX + 5.08, TAP)
s.sym("C", "CPRES", ".1u 200V", PX, TAP + 11.43, lx=-10.8, ly=0.0)
s.wire(PX, TAP + 15.24, PX, FGY)
s.wire(PX, FGY, NFX, FGY)
s.junction(NFX, FGY)
s.text("Presence", PX - 6, FGY + 3.5, 1.1)
# 47p across plates + 0.1u output couplers
teeH = YPH - 7.62 - 3.48
teeC = YPB - 7.62 - 3.48
XCP = XPI + 14
XC = XPI + 24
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
XOUT = 368
XG = XC + 10
s.caption("Output pair — 5881, grounded cathodes, fixed bias", 338, 30, 1.5)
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

XT3 = 416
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
s.glabel("SPKR", XT3 + 12, ot["sec_h"][1], 90)
# Parallel speaker jacks JSPK (shorting) + JEXT
jk1 = s.jack_sw("JSPK", "spkr", XT3 + 22, 92, lx=3.0, ly=-7.2)
s.wire(XT3 + 12, ot["sec_h"][1], *jk1["tip"])
s.wire(*ot["sec_c"], *jk1["sleeve"])
s.wire(XT3 + 14, ot["sec_c"][1], XT3 + 14, ot["sec_c"][1] + 5)
s.junction(XT3 + 14, ot["sec_c"][1])
s.gnd(XT3 + 14, ot["sec_c"][1] + 5)
s.wire(jk1["norm"][0], jk1["norm"][1], XT3 + 14, jk1["norm"][1])
s.wire(XT3 + 14, jk1["norm"][1], XT3 + 14, ot["sec_c"][1])
jk2 = s.jack("JEXT", "ext spkr", XT3 + 22, 106, lx=3.0, ly=5.0)
s.wire(XT3 + 12, ot["sec_h"][1], XT3 + 12, jk2["tip"][1])
s.wire(XT3 + 12, jk2["tip"][1], *jk2["tip"])
s.wire(XT3 + 14, ot["sec_c"][1] + 5, XT3 + 14, jk2["sleeve"][1])
s.wire(XT3 + 14, jk2["sleeve"][1], *jk2["sleeve"])

# ============================ POWER SUPPLY ============================
BY = 212
s.caption("Power supply — 3+3 silicon rectifier (no snubbers), 2×20 µF reservoir, standby, TR2 choke, droppers", 216, 178, 1.4)
for yy, refs, net, ly in ((BY - 16, ("D1", "D2", "D3"), "HT_A", -5.2),
                          (BY - 8, ("D4", "D5", "D6"), "HT_B", 4.8)):
    s.glabel(net, 218, yy, 180)
    s.wire(218, yy, 222.92, yy)
    for k, ref in enumerate(refs):
        s.sym("DIODE_SS", ref, "1N4007", 228 + 10.16 * k, yy, lx=-2.0, ly=ly)
    s.wire(228 + 10.16 * 2 + 5.08, yy, 260, yy)
s.wire(260, BY - 16, 260, BY)
s.junction(260, BY - 8)
# Two parallel reservoir cans (CF1R, CF2R) before standby switch SWSB
s.wire(260, BY, 268, BY)
s.junction(268, BY)
s.sym("C", "CF1R", "20u 600V", 268, BY + 3.81, lx=-11.2, ly=1.6)
s.gnd(268, BY + 7.62)
s.wire(268, BY, 278, BY)
s.junction(278, BY)
s.sym("C", "CF2R", "20u 600V", 278, BY + 3.81, lx=2.6, ly=1.6)
s.gnd(278, BY + 7.62)
sbl, sbr = s.switch("SWSB", "Standby", 288, BY, lx=-4.2, ly=-6.2)
s.wire(278, BY, sbl, BY)
s.wire(sbr, BY, 298, BY)
s.junction(298, BY)
s.wire(298, BY, 298, BY - 4.0)
s.glabel("B_RES", 298, BY - 4.0, 90)
s.wire(298, BY, 302.38, BY)
s.sym("CHOKE", "TR2", "125C1A", 310, BY)
s.wire(317.62, BY, 326, BY)
# Branch 1: A -> 4.7k 1W -> B_PI -> 27k 1W -> B
for net, x, cref in (("A", 326, "CFA"), ("B_PI", 344, "CFPI"), ("B", 362, "CFB")):
    s.junction(x, BY)
    s.wire(x, BY, x, BY - 4.0)
    s.glabel(net, x, BY - 4.0, 90)
    s.sym("C", cref, "20u 600V", x, BY + 3.81, lx=2.6, ly=1.6)
    s.gnd(x, BY + 7.62)
l, r = s.series_h("R", "RD1", "4.7k 1W", 335, BY)
s.wire(326, BY, l, BY)
s.wire(r, BY, 344, BY)
l, r = s.series_h("R", "RD2", "27k 1W", 353, BY)
s.wire(344, BY, l, BY)
s.wire(r, BY, 362, BY)
# Branch 2: A -> 27k 1W -> C -> 27k 1W -> B_OSC
BY2 = BY + 24
s.glabel("A", 318, BY2, 180)
for net, x, cref in (("C", 336, "CFC"), ("B_OSC", 354, "CFOSC")):
    s.junction(x, BY2)
    s.wire(x, BY2, x, BY2 - 4.0)
    s.glabel(net, x, BY2 - 4.0, 90)
    s.sym("C", cref, "20u 600V", x, BY2 + 3.81, lx=2.6, ly=1.6)
    s.gnd(x, BY2 + 7.62)
l, r = s.series_h("R", "RD3", "27k 1W", 327, BY2)
s.wire(318, BY2, l, BY2)
s.wire(r, BY2, 336, BY2)
l, r = s.series_h("R", "RD4", "27k 1W", 345, BY2)
s.wire(336, BY2, l, BY2)
s.wire(r, BY2, 354, BY2)

# TR1 (67233) + mains switch + 3A fuse + ground switch/death cap + pilot lamp
PTX, PTY = 414, 222
pt = s.pt("TR1", "67233", PTX, PTY, lx=-6.35, ly=-11.9, tap=True)
s.wire(pt["tap"][0], pt["tap"][1], pt["tap"][0] + 4, pt["tap"][1])
s.glabel("HT_TAP", pt["tap"][0] + 4, pt["tap"][1], 0)
sw_l, sw_r = s.switch("SW1", "AC", 386, PTY - 5.08)
s.wire(374, PTY - 5.08, sw_l, PTY - 5.08)
s.glabel("MAINS", 374, PTY - 5.08, 180)
fl, fr = s.fuse("F1", "3A", 398, PTY - 5.08)
s.wire(sw_r, PTY - 5.08, fl, PTY - 5.08)
s.wire(fr, PTY - 5.08, *pt["pri1"])
s.wire(*pt["pri2"], 374, PTY + 5.08)
s.glabel("MAINS N", 374, PTY + 5.08, 180)
s.wire(*pt["ht_a"], PTX + 18, PTY - 5.08)
s.glabel("HT_A", PTX + 18, PTY - 5.08, 0)
s.wire(*pt["ht_b"], PTX + 18, PTY + 5.08)
s.glabel("HT_B", PTX + 18, PTY + 5.08, 0)
s.wire(*pt["ht_ct"], PTX + 18, PTY)
s.glabel("GND", PTX + 18, PTY, 0)
# Ground switch + .05u 600V death cap
s.glabel("MAINS", 374, 240, 180)
gl, gr = s.switch("SWG", "Ground", 386, 240, lx=-4.0, ly=5.2)
s.wire(374, 240, gl, 240)
cdl, cdr = s.series_h("C", "CGRD", ".05u 600V", 398, 240)
s.wire(gr, 240, cdl, 240)
s.wire(cdr, 240, 406, 240)
s.gnd(406, 240)
# Pilot lamp
lp = s.lamp("PL1", "6.3V pilot", 386, 258)
s.wire(*lp["hi"], lp["hi"][0], 251)
s.glabel("HTR_A", lp["hi"][0], 251, 90)
s.wire(*lp["lo"], lp["lo"][0], 266)
s.glabel("HTR_B", lp["lo"][0], 266, 270)

# Negative fixed-bias supply (-55 V): HT_TAP -> DBIAS (bar toward tap) ->
# CBIAS1 (8u 150V, + to GND) -> RBIAS2 (15k) -> CBIAS2 (8u 150V, + to GND) & RBIAS1 (56k) -> -55V
YBI = 262
s.caption("Bias supply — single diode, 8 µF · 150 V ×2 (+ to ground), 15 kΩ series, 56 kΩ bleeder: −55 V", 218, 250, 1.3)
s.glabel("HT_TAP", 218, YBI, 180)
s.wire(218, YBI, 224.92, YBI)
s.sym("DIODE_SS", "DBIAS", "Si", 230, YBI, lx=-2.0, ly=-5.4, rot=180, label_rot=0)
s.wire(235.08, YBI, 244, YBI)
s.junction(244, YBI)
s.sym("C", "CBIAS1", "8u 150V", 244, YBI + 3.81, lx=-11.2, ly=1.6)
s.gnd(244, YBI + 7.62)
l, r = s.series_h("R", "RBIAS2", "15k", 254, YBI)
s.wire(244, YBI, l, YBI)
s.wire(r, YBI, 286, YBI)
s.junction(266, YBI)
s.sym("C", "CBIAS2", "8u 150V", 266, YBI + 3.81, lx=2.6, ly=1.6)
s.gnd(266, YBI + 7.62)
s.junction(278, YBI)
s.sym("R", "RBIAS1", "56k", 278, YBI + 3.81, lx=2.8, ly=0.0)
s.gnd(278, YBI + 7.62)
s.glabel("-55V", 286, YBI, 0)

s.write(OUT)
print(f"wrote {OUT}")
