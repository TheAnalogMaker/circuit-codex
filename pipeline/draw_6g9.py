#!/usr/bin/env python3
"""Generate amps/6g9/schematic.kicad_sch from the stage-template library.

Values per the published Fender "Tremolux" Model 6G9 schematic (drawing code
D-FA, page 1: the 6BQ5 output version) — see amps/6g9/meta.yaml. Page 2 of
the same PDF is a revision layout converting the output tubes from 6BQ5 to
6L6GC and is NOT drawn here.

Redrawn from circuit facts — never a trace of a factory drawing. Rails:
BR = +400 V (reservoir, OT primary centre tap), BY = +398 V (post-choke node
[Y]: both 6BQ5 screens directly with no screen stoppers, tremolo bottle, and
first 10 kOhm dropper), BC (unprinted PI supply between the two 10 kOhm
droppers), BA = +300 V (both 7025 channels); NBIAS = -22.5 V fixed bias.

Heaters, the pilot lamp, mains switch/ground switch/standby switch/fuse/death
cap, the tremolo footswitch jack and the speaker jacks are omitted here
(annotation layer — see bom.yaml and netlist.cir).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "6g9" / "schematic.kicad_sch"
s = Sch()


def cathode_rc(rref, rval, cref, cval, x, ytop, dx=8.0, r_lx=-9.8, c_lx=2.4):
    """Cathode R || C to ground with clear side labels."""
    s.sym("R", rref, rval, x, ytop + 3.81, lx=r_lx, ly=0.0)
    s.sym("C", cref, cval, x + dx, ytop + 3.81, lx=c_lx, ly=0.0)
    s.wire(x, ytop, x + dx, ytop)
    s.wire(x, ytop + 7.62, x + dx, ytop + 7.62)
    s.gnd(x, ytop + 7.62)


def draw_channel(y0, label, j1, j2, r_hi, r_lo, rg1, rk1, ck1, rl1,
                 rs, ct, vrt, ctb, cb, cm, vrb, rf, vrv, cbr,
                 v1ref, v2ref, rl2, cc, rm, mix_x, cb_note=False):
    gb = 40.0

    s.text(label, 12.0, y0 - 25.0, 1.5)
    # Two-jack input: 1M leak on jack 1 tip (jack side of 68k stopper).
    s.glabel(j1, 12.0, y0 - 4.0, 180)
    s.glabel(j2, 12.0, y0 + 4.0, 180)
    hl, hr = s.series_h("R", r_hi, "68k", 30.0, y0 - 4.0)
    s.wire(12.0, y0 - 4.0, hl, y0 - 4.0)
    s.wire(hr, y0 - 4.0, gb, y0 - 4.0)
    ll, lr = s.series_h("R", r_lo, "68k", 30.0, y0 + 4.0)
    s.wire(12.0, y0 + 4.0, ll, y0 + 4.0)
    s.wire(lr, y0 + 4.0, gb, y0 + 4.0)
    s.wire(gb, y0 - 4.0, gb, y0 + 4.0)
    s.junction(gb, y0)
    s.junction(18.0, y0 - 4.0)
    s.sym("R", rg1, "1M", 18.0, y0 - 4.0 - 3.81, lx=2.2, ly=0.0)
    s.gnd(18.0, y0 - 11.62, 90)

    # First triode (V1A / V2A)
    t1 = s.triode(v1ref, "7025", 52.0, y0, unit=1, lx=6.0, ly=-6.4)
    s.wire(gb, y0, t1["g"][0], y0)
    s.wire(52.0, y0 + 7.62, 52.0, y0 + 10.5)
    s.wire(52.0, y0 + 10.5, 58.0, y0 + 10.5)
    cathode_rc(rk1, "1.5k", ck1, "25u", 58.0, y0 + 10.5, r_lx=-9.6, c_lx=2.4)

    # Plate load up to BA (+300 V)
    p1_y = y0 - 7.62 - 3.48
    s.wire(52.0, y0 - 7.62, 52.0, p1_y)
    s.junction(52.0, p1_y)
    s.sym("R", rl1, "100k", 52.0, p1_y - 3.81, lx=2.4, ly=0.0)
    s.wire(52.0, p1_y - 7.62, 52.0, p1_y - 11.0)
    s.glabel("BA", 52.0, p1_y - 11.0, 90)

    # Tapped-ladder tone stack driven directly from first-stage plate
    tb_y = p1_y - 8.5
    a_y = p1_y + 9.62
    c_y = a_y + 7.62
    s.wire(52.0, p1_y, 76.0, p1_y)
    s.junction(76.0, p1_y)
    s.wire(76.0, p1_y, 76.0, tb_y)
    cl, cr = s.series_h("C", ct, "250p", 92.0, tb_y)
    s.wire(76.0, tb_y, cl, tb_y)

    # Treble pot (cx:POT_TAP)
    vr_tx = 128.0
    vr_ty = tb_y + 3.81
    s.sym("POT_TAP", vrt, "350k-70k tap", vr_tx, vr_ty, lx=2.6, ly=-5.8)
    s.wire(cr, tb_y, vr_tx, tb_y)
    tap_y = vr_ty + 1.524

    # Slope resistor
    s.wire(76.0, p1_y, 76.0, p1_y + 2.0)
    s.sym("R", rs, "100k", 76.0, p1_y + 5.81, lx=-9.8, ly=0.0)

    # Bass cap CB (.1u) -> tap / Bass pot hot lug
    s.wire(76.0, a_y, 84.0, a_y)
    s.junction(84.0, a_y)
    s.wire(84.0, a_y, 92.19, a_y)
    bl, br = s.series_h("C", cb, ".1u", 96.0, a_y)
    s.wire(br, a_y, 110.0, a_y)
    s.junction(106.0, a_y)
    s.wire(106.0, a_y, 106.0, tap_y)
    s.wire(106.0, tap_y, vr_tx - 5.08, tap_y)

    # Mid cap CM (.05u)
    s.sym("C", cm, ".05u", 84.0, a_y + 3.81, lx=-9.4, ly=0.0)

    # Bass pot (rheostat): pin 1 on B, pin 3 on C, wiper strapped to pin 3
    vrb_y = a_y + 3.81
    s.sym("POT", vrb, "250k-A", 110.0, vrb_y, lx=2.4, ly=2.8)
    s.wire(115.08, vrb_y, 116.5, vrb_y)
    s.wire(116.5, vrb_y, 116.5, c_y)
    s.wire(116.5, c_y, 110.0, c_y)
    s.junction(110.0, c_y)
    s.wire(84.0, c_y, 110.0, c_y)
    s.junction(97.0, c_y)
    s.sym("R", rf, "6.8k", 97.0, c_y + 3.81, lx=-9.0, ly=0.0)
    s.gnd(97.0, c_y + 7.62)

    # Treble cold lug bleed cap (.003u) to GND
    s.wire(vr_tx, vr_ty + 3.81, vr_tx, p1_y + 3.5)
    s.sym("C", ctb, ".003u", vr_tx, p1_y + 7.31, lx=2.4, ly=0.0)
    s.gnd(vr_tx, p1_y + 11.12)

    # Volume pot (1M-A)
    vrv_x = 158.0
    vrv_y = vr_ty + 3.81
    s.wire(vr_tx + 5.08, vr_ty, vrv_x, vr_ty)
    s.sym("POT", vrv, "1M-A", vrv_x, vrv_y, lx=-11.6, ly=2.8)
    s.wire(vrv_x, vrv_y + 3.81, vrv_x, vrv_y + 7.62)
    s.gnd(vrv_x, vrv_y + 7.62)

    # Second triode (V1B / V2B)
    t2 = s.triode(v2ref, "7025", 190.0, y0, unit=2, lx=6.2, ly=-6.4)
    gx2 = t2["g"][0]
    s.wire(vrv_x + 5.08, vrv_y, gx2 - 4.0, vrv_y)
    s.wire(gx2 - 4.0, vrv_y, gx2 - 4.0, y0)
    s.wire(gx2 - 4.0, y0, gx2, y0)

    # Optional bright cap (Bright channel only: 47p hot lug to wiper)
    if cbr:
        s.junction(vrv_x, vr_ty)
        s.wire(vrv_x, vr_ty, vrv_x + 2.5, vr_ty)
        bcl, bcr = s.series_h("C", cbr, "47p", vrv_x + 6.31, vr_ty)
        s.wire(bcr, vr_ty, vrv_x + 12.0, vr_ty)
        s.wire(vrv_x + 12.0, vr_ty, vrv_x + 12.0, vrv_y)
        s.junction(vrv_x + 12.0, vrv_y)

    # Cathode label K2 — clear stem below cathode voltage readout
    s.wire(190.0, y0 + 7.62, 190.0, y0 + 13.5)
    s.glabel("K2", 190.0, y0 + 13.5, 270)

    # Plate load up to BA (+300 V) — long enough stem for plate voltage + flag
    p2_y = y0 - 7.62 - 6.0
    s.wire(190.0, y0 - 7.62, 190.0, p2_y)
    s.junction(190.0, p2_y)
    s.sym("R", rl2, "220k", 190.0, p2_y - 3.81, lx=2.4, ly=0.0)
    s.wire(190.0, p2_y - 7.62, 190.0, p2_y - 11.5)
    s.glabel("BA", 190.0, p2_y - 11.5, 90)

    # Output coupler (.001u) + mixing resistor (220k) -> mix bus
    ccl, ccr = s.series_h("C", cc, ".001u", 202.0, p2_y)
    s.wire(190.0, p2_y, ccl, p2_y)
    rml, rmr = s.series_h("R", rm, "220k", 218.0, p2_y)
    s.wire(ccr, p2_y, rml, p2_y)
    s.wire(rmr, p2_y, mix_x, p2_y)
    if cb_note:
        s.text("(CB1/CM1 unlabelled on p. 1 Bright; values from p. 1 Normal & p. 2)",
               68.0, y0 + 23.0, 1.08)
    return p2_y


# ============================ SHEET NOTES ============================
s.note('Rails: BR +400 V (reservoir · OT centre tap) · BY +398 V (post-choke [Y]: 6BQ5 screens directly with no stoppers, tremolo bottle) · BC (unprinted PI rail between two 10 kΩ · 1 W droppers) · BA +300 V (7025 channels) · NBIAS −22.5 V fixed bias')
s.note('Heaters, pilot lamp, mains switches/fuse/capacitor, tremolo footswitch jack and speaker jacks are omitted here — see bom.yaml and netlist.cir. Page 2 of the D-FA PDF is a 6L6GC conversion layout; this sheet draws page 1\'s 6BQ5 circuit.')

# ============================ CHANNELS ===============================
MIX_X = 230.0
Y_BR = 64.0
Y_NM = 136.0

p1b_y = draw_channel(
    Y_BR, "Bright channel (V1 · 7025)",
    "BRIGHT 1", "BRIGHT 2", "R1H", "R1N", "RG1A", "RK1A", "CK1A", "RL1A",
    "RS1", "CT1", "VRT1", "CTB1", "CB1", "CM1", "VRB1", "RF1", "VRV1", "CBR1",
    "V1A", "V1B", "RL1B", "CC1", "RM1", MIX_X, cb_note=True,
)
p2b_y = draw_channel(
    Y_NM, "Normal channel (V2 · 7025)",
    "NORMAL 1", "NORMAL 2", "R2H", "R2N", "RG2A", "RK2A", "CK2A", "RL2A",
    "RS2", "CT2", "VRT2", "CTB2", "CB2", "CM2", "VRB2", "RF2", "VRV2", None,
    "V2A", "V2B", "RL2B", "CC2", "RM2", MIX_X, cb_note=False,
)

# Shared second-stage cathode RC [X] (V1B + V2B) — placed cleanly below Normal
s.glabel("K2", 184.0, 162.0, 180)
s.wire(184.0, 162.0, 190.0, 162.0)
cathode_rc("RK2", "1.5k", "CK2", "25u", 190.0, 162.0, r_lx=-9.8, c_lx=2.4)
s.text("Shared V1B + V2B cathode [X]", 206.0, 166.0, 1.15)

# ============================ PHASE INVERTER (V4) ====================
s.text("Phase inverter (V4 · 12AX7) and output stage (V5, V6 · 6BQ5)", 246.0, 36.0, 1.5)
PI_X = 282.0
Y_PIA = 64.0
Y_PIB = 128.0
Y_MID = 96.0

t4a = s.triode("V4A", "12AX7", PI_X, Y_PIA, unit=1, lx=6.0, ly=-6.4)
t4b = s.triode("V4B", "12AX7", PI_X, Y_PIB, unit=2, lx=6.0, ly=5.2)

# Mixing bus -> V4A grid
s.wire(MIX_X, p1b_y, MIX_X, p2b_y)
s.junction(MIX_X, Y_PIA)
s.wire(MIX_X, Y_PIA, t4a["g"][0], Y_PIA)

# Joined cathodes: route V4B.k around V4B on the right (x=291) so it NEVER
# touches V4B's plate! Crosses PPIB horizontal wire (y=114) at 90 deg, no dot.
s.wire(PI_X, t4a["k"][1], PI_X, Y_MID)
s.wire(PI_X, t4b["k"][1], PI_X, t4b["k"][1] + 3.0)
s.wire(PI_X, t4b["k"][1] + 3.0, 291.0, t4b["k"][1] + 3.0)
s.wire(291.0, t4b["k"][1] + 3.0, 291.0, Y_MID)
s.wire(291.0, Y_MID, PI_X, Y_MID)
s.junction(PI_X, Y_MID)

# RTAIL (820) horizontal from KPI (PI_X) to JPI (260)
JPI_X = 260.0
rtl_l, rtl_r = s.series_h("R", "RTAIL", "820", 271.0, Y_MID)
s.wire(rtl_r, Y_MID, PI_X, Y_MID)
s.wire(JPI_X, Y_MID, rtl_l, Y_MID)
s.junction(JPI_X, Y_MID)

# Grid leaks RGA / RGB from grids to JPI
s.junction(JPI_X, Y_PIA)
s.sym("R", "RGA", "1M", JPI_X, 80.0, lx=-8.6, ly=0.0)
s.wire(JPI_X, Y_PIA, JPI_X, 80.0 - 3.81)
s.wire(JPI_X, 80.0 + 3.81, JPI_X, Y_MID)

s.wire(JPI_X, Y_PIB, t4b["g"][0], Y_PIB)
s.junction(JPI_X, Y_PIB)
s.sym("R", "RGB", "1M", JPI_X, 112.0, lx=-8.6, ly=0.0)
s.wire(JPI_X, Y_MID, JPI_X, 112.0 - 3.81)
s.wire(JPI_X, 112.0 + 3.81, JPI_X, Y_PIB)

# Tail RT2 (6.8k) left from JPI to NFT (244)
NFT_X = 244.0
rt2_l, rt2_r = s.series_h("R", "RT2", "6.8k", 252.0, Y_MID)
s.wire(rt2_r, Y_MID, JPI_X, Y_MID)
s.wire(NFT_X, Y_MID, rt2_l, Y_MID)
s.junction(NFT_X, Y_MID)

# Cold-grid bypass CGB (.1u 200V) from NFT down to V4B grid
s.sym("C", "CGB", ".1u 200V", NFT_X, 112.0, lx=-13.8, ly=0.0)
s.wire(NFT_X, Y_MID, NFT_X, 112.0 - 3.81)
s.wire(NFT_X, 112.0 + 3.81, NFT_X, Y_PIB)
s.wire(NFT_X, Y_PIB, JPI_X, Y_PIB)

# Foot resistor RNF (1.5k) down to GND + RNFB (27k) up to NFB off NFT
s.wire(NFT_X, Y_MID, 236.0, Y_MID)
s.junction(236.0, Y_MID)
s.sym("R", "RNF", "1.5k", 236.0, Y_MID + 5.0, lx=-9.8, ly=0.0)
s.wire(236.0, Y_MID, 236.0, Y_MID + 5.0 - 3.81)
s.gnd(236.0, Y_MID + 5.0 + 3.81)
s.sym("R", "RNFB", "27k", 236.0, Y_MID - 6.0, lx=-9.2, ly=0.0)
s.wire(236.0, Y_MID, 236.0, Y_MID - 6.0 + 3.81)
s.wire(236.0, Y_MID - 6.0 - 3.81, 236.0, Y_MID - 13.0)
s.glabel("NFB", 236.0, Y_MID - 13.0, 90)

# PI plate loads off BC between the two plates (x=304)
PPIA_Y = 50.0
PPIB_Y = 114.0
s.wire(PI_X, t4a["p"][1], PI_X, PPIA_Y)
s.wire(PI_X, PPIA_Y, 304.0, PPIA_Y)
s.wire(PI_X, t4b["p"][1], PI_X, PPIB_Y)
s.wire(PI_X, PPIB_Y, 304.0, PPIB_Y)
s.junction(304.0, PPIA_Y)
s.junction(304.0, PPIB_Y)
s.sym("R", "RLA", "82k 5%", 304.0, 74.0, lx=-11.6, ly=0.0)
s.wire(304.0, PPIA_Y, 304.0, 74.0 - 3.81)
s.wire(304.0, 74.0 + 3.81, 304.0, Y_MID)
s.sym("R", "RLB", "100k 5%", 304.0, 105.0, lx=-12.6, ly=0.0)
s.wire(304.0, Y_MID, 304.0, 105.0 - 3.81)
s.wire(304.0, 105.0 + 3.81, 304.0, PPIB_Y)
s.junction(304.0, Y_MID)
s.wire(304.0, Y_MID, 296.0, Y_MID)
s.glabel("BC", 296.0, Y_MID, 180)

# Plate-to-plate cap CPP (47p) across PPIA and PPIB
s.wire(304.0, PPIA_Y, 314.0, PPIA_Y)
s.wire(304.0, PPIB_Y, 314.0, PPIB_Y)
s.junction(314.0, PPIA_Y)
s.junction(314.0, PPIB_Y)
s.sym("C", "CPP", "47p", 314.0, 82.0, lx=2.4, ly=0.0)
s.wire(314.0, PPIA_Y, 314.0, 82.0 - 3.81)
s.wire(314.0, 82.0 + 3.81, 314.0, PPIB_Y)

# ============================ OUTPUT STAGE (V5, V6 = 6BQ5) ===========
v5 = s.pentode("V5", "6BQ5", 356.0, 64.0, lx=6.2, ly=-7.6)
v6 = s.pentode("V6", "6BQ5", 356.0, 128.0, lx=6.2, ly=5.6)

# Output couplers C1 / C2 (.1u)
c1l, c1r = s.series_h("C", "C1", ".1u", 326.0, PPIA_Y)
s.wire(314.0, PPIA_Y, c1l, PPIA_Y)
s.wire(c1r, PPIA_Y, 336.0, PPIA_Y)
s.wire(336.0, PPIA_Y, 336.0, v5["g1"][1])
s.wire(336.0, v5["g1"][1], v5["g1"][0], v5["g1"][1])

c2l, c2r = s.series_h("C", "C2", ".1u", 326.0, PPIB_Y)
s.wire(314.0, PPIB_Y, c2l, PPIB_Y)
s.wire(c2r, PPIB_Y, 336.0, PPIB_Y)
s.wire(336.0, PPIB_Y, 336.0, v6["g1"][1])
s.wire(336.0, v6["g1"][1], v6["g1"][0], v6["g1"][1])

# Fixed-bias grid leaks RGL1 / RGL2 (220k 5%) fed from Intensity wiper DEPTHW
s.junction(336.0, v5["g1"][1])
s.junction(336.0, v6["g1"][1])
s.sym("R", "RGL1", "220k 5%", 336.0, 80.0, lx=-12.6, ly=0.0)
s.wire(336.0, v5["g1"][1], 336.0, 80.0 - 3.81)
s.wire(336.0, 80.0 + 3.81, 336.0, Y_MID)
s.sym("R", "RGL2", "220k 5%", 336.0, 112.0, lx=-12.6, ly=0.0)
s.wire(336.0, Y_MID, 336.0, 112.0 - 3.81)
s.wire(336.0, 112.0 + 3.81, 336.0, v6["g1"][1])
s.junction(336.0, Y_MID)
s.wire(336.0, Y_MID, 329.0, Y_MID)
s.glabel("DEPTHW", 329.0, Y_MID, 180)

# Output cathodes grounded
s.gnd(v5["k"][0], v5["k"][1])
s.gnd(v6["k"][0], v6["k"][1])

# Screens directly to BY (+398 V) — NO screen stopper resistors on D-FA p. 1
s.wire(v5["g2"][0], v5["g2"][1], 370.0, v5["g2"][1])
s.glabel("BY", 370.0, v5["g2"][1], 0)
s.wire(v6["g2"][0], v6["g2"][1], 370.0, v6["g2"][1])
s.glabel("BY", 370.0, v6["g2"][1], 0)

# Output transformer TR3 (45217) — BOTH plate leads go UP from their plates
# (never downward through the grounded cathode!).
ot = s.ot_pp("TR3", "45217", 392.0, Y_MID, lx=-6.35, ly=-12.5)
s.wire(v5["p"][0], v5["p"][1], v5["p"][0], 50.0)
s.wire(v5["p"][0], 50.0, ot["pri_a"][0], 50.0)
s.wire(ot["pri_a"][0], 50.0, ot["pri_a"][0], ot["pri_a"][1])

s.wire(v6["p"][0], v6["p"][1], v6["p"][0], 112.0)
s.wire(v6["p"][0], 112.0, ot["pri_b"][0], 112.0)
s.wire(ot["pri_b"][0], 112.0, ot["pri_b"][0], ot["pri_b"][1])

s.wire(ot["ct"][0], ot["ct"][1], 375.0, ot["ct"][1])
s.glabel("BR", 375.0, ot["ct"][1], 180)

s.wire(ot["sec_h"][0], ot["sec_h"][1], 406.0, ot["sec_h"][1])
s.glabel("NFB", 406.0, ot["sec_h"][1], 0)
s.wire(ot["sec_c"][0], ot["sec_c"][1], 404.0, ot["sec_c"][1])
s.gnd(404.0, ot["sec_c"][1])

# ============================ TREMOLO (V3 · 12AX7) ===================
YT = 228.0
PT_Y = YT - 12.0
s.text("Tremolo (V3 · 12AX7) — phase-shift oscillator direct-coupled to cathode follower (excluded from DC netlist)",
       12.0, 184.0, 1.4)

t3a = s.triode("V3A", "12AX7", 98.0, YT, unit=2, lx=5.8, ly=-6.4)
s.wire(98.0, YT - 7.62, 98.0, PT_Y)
s.junction(98.0, PT_Y)
s.sym("R", "RL3A", "470k", 98.0, PT_Y - 3.81, lx=2.4, ly=0.0)
s.wire(98.0, PT_Y - 7.62, 98.0, PT_Y - 12.0)
s.glabel("BY", 98.0, PT_Y - 12.0, 90)

# Plate shunt cap CTP (.03u) to GND
s.junction(106.0, PT_Y)
s.sym("C", "CTP", ".03u", 106.0, PT_Y + 3.81, lx=-9.2, ly=0.0)
s.gnd(106.0, PT_Y + 7.62)

# Phase-shift ladder
l1l, l1r = s.series_h("C", "CTO1", ".02u", 84.0, PT_Y)
s.wire(l1r, PT_Y, 98.0, PT_Y)
N1_X = 72.0
s.wire(N1_X, PT_Y, l1l, PT_Y)
s.junction(N1_X, PT_Y)

# Speed rheostat (3.5M-RA) + RSPD (100k) to GND off node 1
s.wire(N1_X, PT_Y, N1_X, PT_Y - 6.0)
s.sym("POT", "VRSPD", "3.5M-RA", N1_X, PT_Y - 9.81, lx=3.0, ly=-2.8)
s.wire(N1_X + 5.08, PT_Y - 9.81, N1_X + 7.5, PT_Y - 9.81)
s.wire(N1_X + 7.5, PT_Y - 9.81, N1_X + 7.5, PT_Y - 13.62)
s.wire(N1_X + 7.5, PT_Y - 13.62, N1_X, PT_Y - 13.62)
s.junction(N1_X, PT_Y - 13.62)
s.sym("R", "RSPD", "100k", N1_X, PT_Y - 17.43, lx=-9.8, ly=0.0)
s.gnd(N1_X, PT_Y - 21.24, 90)

# CTO2 (.01u) from node 1 to node 2
l2l, l2r = s.series_h("C", "CTO2", ".01u", 60.0, PT_Y)
s.wire(l2r, PT_Y, N1_X, PT_Y)
N2_X = 48.0
s.wire(N2_X, PT_Y, l2l, PT_Y)
s.junction(N2_X, PT_Y)

# RTOG1 (1M) placed BELOW the G3A horizontal wire (YT=228) so its body never
# sits on another net's wire!
s.sym("R", "RTOG1", "1M", N2_X, YT + 6.5, lx=2.4, ly=0.0)
s.wire(N2_X, PT_Y, N2_X, YT + 6.5 - 3.81)
s.wire(N2_X, YT + 6.5 + 3.81, N2_X, YT + 13.0)
s.wire(N2_X, YT + 13.0, 98.0, YT + 13.0)

# CTO3 (.01u) from node 2 to V3A grid + RTOG2 (1M) to GND
l3l, l3r = s.series_h("C", "CTO3", ".01u", 34.0, PT_Y)
s.wire(l3r, PT_Y, N2_X, PT_Y)
G3A_X = 24.0
s.wire(G3A_X, PT_Y, l3l, PT_Y)
s.junction(G3A_X, PT_Y)
s.sym("R", "RTOG2", "1M", G3A_X, PT_Y - 3.81, lx=-8.8, ly=0.0)
s.gnd(G3A_X, PT_Y - 7.62, 90)
s.wire(G3A_X, PT_Y, G3A_X, YT)
s.wire(G3A_X, YT, t3a["g"][0], YT)

# V3A cathode RC (4.7k || 25u)
s.wire(98.0, YT + 7.62, 98.0, YT + 13.0)
s.junction(98.0, YT + 13.0)
cathode_rc("RK3A", "4.7k", "CK3A", "25u", 98.0, YT + 13.0, r_lx=-9.8, c_lx=2.4)

# V3B cathode follower: direct-coupled to V3A plate, plate straight to BY
t3b = s.triode("V3B", "12AX7", 136.0, YT, unit=1, lx=6.0, ly=-6.4)
s.wire(98.0, PT_Y, 120.0, PT_Y)
s.wire(120.0, PT_Y, 120.0, YT)
s.wire(120.0, YT, t3b["g"][0], YT)
s.wire(136.0, YT - 7.62, 136.0, PT_Y - 12.0)
s.glabel("BY", 136.0, PT_Y - 12.0, 90)

# Follower cathode load RK3B (470k) to GND
s.wire(136.0, YT + 7.62, 136.0, YT + 13.0)
s.junction(136.0, YT + 13.0)
s.sym("R", "RK3B", "470k", 136.0, YT + 16.81, lx=-9.8, ly=0.0)
s.gnd(136.0, YT + 20.62)

# Follower output -> CTO4 (.03u) -> VRINT (250k-A) in -22.5 V bias line
s.wire(136.0, YT + 13.0, 148.0, YT + 13.0)
s.wire(148.0, YT + 13.0, 148.0, YT + 20.0)
c4l, c4r = s.series_h("C", "CTO4", ".03u", 162.0, YT + 20.0)
s.wire(148.0, YT + 20.0, c4l, YT + 20.0)
s.wire(c4r, YT + 20.0, 180.0, YT + 20.0)
s.sym("POT", "VRINT", "250k-A", 180.0, YT + 16.19, lx=-12.8, ly=-2.8)
s.wire(180.0, YT + 12.38, 180.0, YT + 7.5)
s.glabel("NBIAS", 180.0, YT + 7.5, 90)
s.wire(185.08, YT + 16.19, 194.0, YT + 16.19)
s.glabel("DEPTHW", 194.0, YT + 16.19, 0)
s.text("Intensity", 166.0, YT + 1.0, 1.2)

# ============================ POWER SUPPLY ===========================
YPW = 210.0
BUS_Y = YPW + 10.0
s.text("Power supply — TR1 125P6A (335-0-335 V AC · 30 V AC tap) · GZ34 · TR2 125C1A",
       214.0, 182.0, 1.4)

pt = s.pt("TR1", "125P6A", 230.0, YPW, lx=-6.35, ly=-12.8, tap=True)
s.wire(pt["pri1"][0], pt["pri1"][1], pt["pri1"][0] - 4.0, pt["pri1"][1])
s.glabel("MAINS", pt["pri1"][0] - 4.0, pt["pri1"][1], 180)
s.wire(pt["pri2"][0], pt["pri2"][1], pt["pri2"][0] - 4.0, pt["pri2"][1])
s.glabel("MAINS N", pt["pri2"][0] - 4.0, pt["pri2"][1], 180)
s.wire(pt["ht_a"][0], pt["ht_a"][1], pt["ht_a"][0] + 4.0, pt["ht_a"][1])
s.wire(pt["ht_a"][0] + 4.0, pt["ht_a"][1], pt["ht_a"][0] + 4.0, pt["ht_a"][1] - 4.0)
s.glabel("HT_A", pt["ht_a"][0] + 4.0, pt["ht_a"][1] - 4.0, 90)
s.wire(pt["tap"][0], pt["tap"][1], pt["tap"][0] + 6.0, pt["tap"][1])
s.glabel("HT_TAP", pt["tap"][0] + 6.0, pt["tap"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], pt["ht_b"][0] + 6.0, pt["ht_b"][1])
s.glabel("HT_B", pt["ht_b"][0] + 6.0, pt["ht_b"][1], 0)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], pt["ht_ct"][0] + 6.0, pt["ht_ct"][1])
s.gnd(pt["ht_ct"][0] + 6.0, pt["ht_ct"][1])

# GZ34 dual diode rectifier (V7A/V7B)
s.glabel("HT_A", 268.0, YPW - 14.0, 90)
s.wire(268.0, YPW - 14.0, 268.0, YPW - 10.62)
s.diode_tube("V7A", "GZ34", 268.0, YPW - 3.0, lx=-13.4)
s.glabel("HT_B", 282.0, YPW - 14.0, 90)
s.wire(282.0, YPW - 14.0, 282.0, YPW - 10.62)
s.diode_tube("V7B", "GZ34", 282.0, YPW - 3.0, lx=6.2)
s.wire(268.0, YPW + 4.62, 268.0, BUS_Y)
s.wire(282.0, YPW + 4.62, 282.0, BUS_Y)
s.wire(268.0, BUS_Y, 304.0, BUS_Y)
s.junction(282.0, BUS_Y)

# Parallel reservoir cans CF1 / CF2 (16u 450V) on BR (+400 V)
s.junction(289.0, BUS_Y)
s.sym("C", "CF1", "16u 450V", 289.0, BUS_Y + 3.81, lx=-13.0, ly=0.0)
s.gnd(289.0, BUS_Y + 7.62)
s.junction(297.0, BUS_Y)
s.sym("C", "CF2", "16u 450V", 297.0, BUS_Y + 3.81, lx=2.4, ly=0.0)
s.gnd(297.0, BUS_Y + 7.62)
s.junction(304.0, BUS_Y)
s.wire(304.0, BUS_Y - 4.5, 304.0, BUS_Y)
s.glabel("BR", 304.0, BUS_Y - 4.5, 90)

# Choke TR2 (125C1A) -> BY (+398 V) -> RD1 (10k 1W) -> BC -> RD2 (10k 1W) -> BA (+300 V)
lch, rch = s.choke("TR2", "125C1A", 319.0, BUS_Y)
s.wire(304.0, BUS_Y, lch, BUS_Y)
s.wire(rch, BUS_Y, 336.0, BUS_Y)
s.junction(336.0, BUS_Y)
s.sym("C", "CF3", "16u 450V", 336.0, BUS_Y + 3.81, lx=2.4, ly=0.0)
s.gnd(336.0, BUS_Y + 7.62)
s.wire(336.0, BUS_Y - 4.5, 336.0, BUS_Y)
s.glabel("BY", 336.0, BUS_Y - 4.5, 90)

d1l, d1r = s.series_h("R", "RD1", "10k 1W", 352.0, BUS_Y)
s.wire(336.0, BUS_Y, d1l, BUS_Y)
s.wire(d1r, BUS_Y, 368.0, BUS_Y)
s.junction(368.0, BUS_Y)
s.sym("C", "CF4", "16u 450V", 368.0, BUS_Y + 3.81, lx=2.4, ly=0.0)
s.gnd(368.0, BUS_Y + 7.62)
s.wire(368.0, BUS_Y - 4.5, 368.0, BUS_Y)
s.glabel("BC", 368.0, BUS_Y - 4.5, 90)

d2l, d2r = s.series_h("R", "RD2", "10k 1W", 384.0, BUS_Y)
s.wire(368.0, BUS_Y, d2l, BUS_Y)
s.wire(d2r, BUS_Y, 400.0, BUS_Y)
s.junction(400.0, BUS_Y)
s.sym("C", "CF5", "16u 450V", 400.0, BUS_Y + 3.81, lx=2.4, ly=0.0)
s.gnd(400.0, BUS_Y + 7.62)
s.wire(400.0, BUS_Y - 4.5, 400.0, BUS_Y)
s.glabel("BA", 400.0, BUS_Y - 4.5, 90)

# ============================ BIAS SUPPLY ============================
YBI = 256.0
s.text("Bias supply — 30 V AC tap, diode, 39 kΩ / 56 kΩ, two 10 µF · 50 V (+ to ground) → −22.5 V",
       214.0, 240.0, 1.35)
s.glabel("HT_TAP", 232.0, YBI, 180)
s.wire(232.0, YBI, 240.92, YBI)
# rot=180 puts cathode/bar (pin 2) on LEFT (HT_TAP) and anode (pin 1) on RIGHT (negative DC node).
s.sym("DIODE_SS", "DB1", "Si", 246.0, YBI, rot=180, lx=-3.4, ly=-5.8, label_rot=0)
s.wire(251.08, YBI, 260.0, YBI)
s.junction(260.0, YBI)
s.sym("C", "CBF1", "10u 50V", 260.0, YBI + 3.81, lx=2.4, ly=0.0)
s.gnd(260.0, YBI + 7.62)

b2l, b2r = s.series_h("R", "RBIAS2", "39k", 274.0, YBI)
s.wire(260.0, YBI, b2l, YBI)
s.wire(b2r, YBI, 288.0, YBI)
s.junction(288.0, YBI)
s.sym("C", "CBF2", "10u 50V", 288.0, YBI + 3.81, lx=2.4, ly=0.0)
s.gnd(288.0, YBI + 7.62)

s.wire(288.0, YBI, 302.0, YBI)
s.junction(302.0, YBI)
s.sym("R", "RBIAS1", "56k", 302.0, YBI + 3.81, lx=2.4, ly=0.0)
s.gnd(302.0, YBI + 7.62)
s.wire(302.0, YBI, 314.0, YBI)
s.glabel("NBIAS", 314.0, YBI, 0)

s.write(OUT, [
    "Fender 'Tremolux' Model 6G9 (D-FA, page 1): two 7025 channels with tapped-ladder tone stacks, 12AX7 LTP phase inverter, fixed-bias 6BQ5 pair on GZ34 rectifier, direct-coupled bias-vary tremolo.",
    "Heaters, pilot lamp, switches, fuse, death cap and jacks omitted (bom.yaml annotations). Page 2 of D-FA is the 6L6GC conversion layout.",
])
print(f"wrote {OUT}")
