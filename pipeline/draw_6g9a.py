#!/usr/bin/env python3
"""Generate amps/6g9a/schematic.kicad_sch from the stage-template library.

Values per the published Fender "Tremolux" Model 6G9-A drawing (H-FA),
schematic p.1 and layout p.2 — see amps/6g9a/meta.yaml and notes.md.
Redrawn from circuit facts — never a trace of a factory drawing.

Rails:
  BP365 = +365 V (GZ34 reservoir 2x16u/450V, OT primary CT, 6L6GC plates)
  BP364 = +364 V (node A post-choke 125C3A: 6L6GC screens via 470 1W, tremolo, droppers)
  BP310 = +310 V (10k 1W below node A: LTP phase inverter plates)
  BP275 = +275 V (10k 1W below BP310: all four 7025 plate loads)
  -45V  = -45 V  (fixed bias off HT_B: 100k 5%, diode, 43k 5% || 25u/50V + to ground)

Heaters, PT primary/mains switch/fuse/ground switch/mains cap, pilot lamp,
and the tremolo pedal jack are omitted here (annotation layer — see bom.yaml
and notes.md). The tremolo bottle (V3) IS drawn; only its DC operating point
is excluded from netlist.cir.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "6g9a" / "schematic.kicad_sch"
s = Sch()


def cathode_rc(rref, rval, cref, cval, x, ytop, dx=7.62):
    """Cathode R || C to ground with clear label spacing."""
    s.sym("R", rref, rval, x, ytop + 3.81, lx=-9.0, ly=0.0)
    s.sym("C", cref, cval, x + dx, ytop + 3.81, lx=2.6, ly=0.0)
    s.wire(x, ytop, x + dx, ytop)
    s.wire(x, ytop + 7.62, x + dx, ytop + 7.62)
    s.gnd(x, ytop + 7.62)


def draw_channel(y0, label, j1, j2, rj1, rj2, rg, v_in, rl_in, rk_in, ck_in,
                 slope_r, tc_c, tr_pot, bleed_c, bc_c, mc_c, bass_pot, foot_r,
                 vol_pot, v_rec, rl_rec, mix_r,
                 plate_shunt=None, bright_cap=None):
    """Draw one complete 6G9-A channel: 2-jack input -> V*A -> tapped-ladder
    tone stack -> Volume -> V*B -> 220k mixer into MIX."""
    s.text(label, 12, y0 - 20, 1.55)
    t_in = s.triode(v_in, "7025", 50, y0)
    gx = t_in["g"][0]
    gbus = gx - 3.81

    # Two-jack input: 68k stoppers, 1M leak hung from jack 1's tip (H-FA both pages)
    s.glabel(j2, 12, y0 - 4, 180)
    s.glabel(j1, 12, y0 + 5, 180)
    l, r = s.series_h("R", rj2, "68k", 26, y0 - 4)
    s.wire(12, y0 - 4, l, y0 - 4)
    s.wire(r, y0 - 4, gbus, y0 - 4)
    s.sym("R", rj1, "68k", 26, y0 + 5, rot=90, lx=-3.2, ly=2.8)
    l, r = 26 - 3.81, 26 + 3.81
    s.wire(12, y0 + 5, l, y0 + 5)
    s.wire(r, y0 + 5, gbus, y0 + 5)
    s.wire(gbus, y0 - 4, gbus, y0 + 5)
    s.junction(gbus, y0)
    s.wire(gbus, y0, gx, y0)
    s.junction(17, y0 + 5)
    s.sym("R", rg, "1M", 17, y0 + 8.81, lx=-8.2, ly=0.0)
    s.gnd(17, y0 + 12.62)

    # Input cathode RC (1.5k || 25u/25V)
    s.wire(50, y0 + 7.62, 50, y0 + 11)
    cathode_rc(rk_in, "1.5k", ck_in, "25u 25V", 50, y0 + 11)

    # Input plate load (100k to BP275), with optional 0.003 uF shunt (Normal only)
    py = y0 - 11.10
    s.wire(50, y0 - 7.62, 50, py)
    s.junction(50, py)
    s.sym("R", rl_in, "100k", 50, py - 3.81, lx=-9.8, ly=0.0)
    s.wire(50, py - 7.62, 50, py - 10.6)
    s.glabel("BP275", 50, py - 10.6, 90)
    if plate_shunt is not None:
        s.wire(50, py, 60, py)
        s.wire(50, py - 7.62, 60, py - 7.62)
        s.junction(50, py - 7.62)
        s.sym("C", plate_shunt, ".003u", 60, py - 3.81, lx=2.6, ly=0.0)

    # Tapped-ladder tone stack (identical topology to 6G6-B Normal channel)
    # IN -> slope (100k) -> node A; IN -> 250p -> Treble pin 1 (hot)
    # node A -> 0.1u (bassCap) -> node B (Treble tap pin 4 & Bass pin 1)
    # node A -> 0.1u (midCap) -> node C (Bass pin 3 + wiper, 6.8k to GND)
    # Treble pin 3 (cold) -> 0.005u -> GND
    # Treble pin 2 (wiper) -> Volume pin 1 (hot); Volume pin 3 -> GND; wiper -> V*B grid
    in_x = 76
    tb_y = py - 8.5
    a_y = py + 9.62
    c_y = a_y + 8.5
    s.wire(50, py, in_x, py)
    s.junction(in_x, py)
    s.wire(in_x, py, in_x, tb_y)
    cl_t, cr_t = s.series_h("C", tc_c, "250p", 90, tb_y)
    s.wire(in_x, tb_y, cl_t, tb_y)

    # Treble POT_TAP: pin 1 hot (top), 2 wiper (right), 3 cold (bottom), 4 tap (left)
    tp_x = 132
    tp_cy = tb_y + 3.81
    s.sym("POT_TAP", tr_pot, "350k-70k tap", tp_x, tp_cy, lx=2.4, ly=-4.4)
    s.wire(cr_t, tb_y, tp_x, tb_y)
    tap_y = tp_cy + 1.524

    # Slope 100k down to node A
    s.wire(in_x, py, in_x, py + 2)
    s.sym("R", slope_r, "100k", in_x, py + 5.81, lx=-9.8, ly=0.0)
    s.wire(in_x, a_y, 88, a_y)
    s.junction(88, a_y)

    # bassCap .1u from node A to node B (Bass pin 1 & Treble tap)
    cl_b, cr_b = s.series_h("C", bc_c, ".1u", 99, a_y)
    s.wire(88, a_y, cl_b, a_y)
    s.wire(cr_b, a_y, 114, a_y)
    s.junction(110, a_y)
    s.wire(110, a_y, 110, tap_y)
    s.wire(110, tap_y, tp_x - 5.08, tap_y)

    # midCap .1u from node A to node C
    s.wire(88, a_y, 88, a_y + 0.44)
    s.sym("C", mc_c, ".1u", 88, a_y + 4.25, lx=-7.8, ly=0.0)
    s.wire(88, a_y + 8.06, 88, c_y)

    # Bass pot 250k-A (rheostat, wiper strapped to foot lug pin 3)
    bp_x = 114
    bp_cy = a_y + 4.25
    s.wire(114, a_y, 114, bp_cy - 3.81)
    s.sym("POT", bass_pot, "250k-A", bp_x, bp_cy, lx=2.6, ly=2.8)
    s.wire(bp_x + 5.08, bp_cy, bp_x + 6.4, bp_cy)
    s.wire(bp_x + 6.4, bp_cy, bp_x + 6.4, c_y)
    s.wire(bp_x + 6.4, c_y, bp_x, c_y)
    s.wire(bp_x, bp_cy + 3.81, bp_x, c_y)
    s.junction(bp_x, c_y)
    s.wire(88, c_y, bp_x, c_y)
    s.junction(101, c_y)
    s.sym("R", foot_r, "6.8k", 101, c_y + 3.81, lx=2.4, ly=0.0)
    s.gnd(101, c_y + 7.62)

    # Treble cold lug (pin 3) -> .005u -> GND
    s.wire(tp_x, tp_cy + 3.81, tp_x, tp_cy + 5.0)
    s.sym("C", bleed_c, ".005u", tp_x, tp_cy + 8.81, lx=2.6, ly=0.0)
    s.gnd(tp_x, tp_cy + 12.62)

    # Treble wiper -> Volume pot (1M-A) pin 1
    vp_x = 158
    vp_cy = tp_cy + 3.81
    s.wire(tp_x + 5.08, tp_cy, vp_x, tp_cy)
    s.sym("POT", vol_pot, "1M-A", vp_x, vp_cy, lx=2.4, ly=-4.2)
    s.wire(vp_x, vp_cy + 3.81, vp_x, vp_cy + 7.2)
    s.gnd(vp_x, vp_cy + 7.2)

    # Recovery triode (V1B / V2B)
    t_rec = s.triode(v_rec, "7025", 184, y0)
    grx = t_rec["g"][0]
    s.wire(vp_x + 5.08, vp_cy, grx - 4.0, vp_cy)
    s.wire(grx - 4.0, vp_cy, grx - 4.0, y0)
    s.wire(grx - 4.0, y0, grx, y0)

    # Bright cap (47 pF) across Volume hot lug (pin 1) and wiper (pin 2) on Bright ch. only
    if bright_cap is not None:
        s.junction(vp_x, tp_cy)
        x_drop = grx - 4.0
        cb_cx = (vp_x + x_drop) / 2
        cl_br, cr_br = s.series_h("C", bright_cap, "47p", cb_cx, tp_cy)
        s.wire(vp_x, tp_cy, cl_br, tp_cy)
        s.wire(cr_br, tp_cy, x_drop, tp_cy)
        s.wire(x_drop, tp_cy, x_drop, vp_cy)
        s.junction(x_drop, vp_cy)

    # Recovery cathode -> shared node B
    s.wire(184, y0 + 7.62, 184, y0 + 11.2)
    s.glabel("B", 184, y0 + 11.2, 270)

    # Recovery plate load (100k to BP275) + 220k mixer to MIX
    s.wire(184, y0 - 7.62, 184, py)
    s.junction(184, py)
    s.sym("R", rl_rec, "100k", 184, py - 3.81, lx=-9.8, ly=0.0)
    s.wire(184, py - 7.62, 184, py - 10.6)
    s.glabel("BP275", 184, py - 10.6, 90)
    ml, mr = s.series_h("R", mix_r, "220k", 200, py)
    s.wire(184, py, ml, py)
    s.wire(mr, py, 212, py)
    s.glabel("MIX", 212, py, 0)


# ============================ NOTES / LEGEND =========================
s.note('6G9-A (H-FA): BP365 +365 V (reservoir · OT CT) · BP364 +364 V (node A post-choke: screens · tremolo) · BP310 +310 V (PI) · BP275 +275 V (preamp) · −45 V fixed bias.')
s.note('Tapped-ladder tone stacks on both channels (350 kΩ w/ 70 kΩ tap). V1B/V2B grids return through their 1 MΩ-A Volume pots. Bright ch. adds 47 pF across VR6; Normal adds 0.003 µF across RL1A.')
s.note('Heaters, PT primary/mains/fuse/switches, pilot lamp, speaker jacks and tremolo pedal jack are omitted (annotation layer — see bom.yaml and notes.md).')

# ============================ NORMAL CHANNEL (V1) ====================
draw_channel(
    y0=58, label="Normal channel (V1, 7025) — 0.003 µF plate shunt on V1A",
    j1="NORM 1", j2="NORM 2", rj1="R2n", rj2="R1n", rg="RG1A",
    v_in="V1A", rl_in="RL1A", rk_in="RK1A", ck_in="CK1A",
    slope_r="RTN1", tc_c="CTN1", tr_pot="VR1", bleed_c="CTN2",
    bc_c="CTN3", mc_c="CTN4", bass_pot="VR2", foot_r="RTN2",
    vol_pot="VR3", v_rec="V1B", rl_rec="RL1B", mix_r="RM1",
    plate_shunt="CS1A", bright_cap=None,
)

# ============================ BRIGHT CHANNEL (V2) ====================
draw_channel(
    y0=132, label="Bright channel (V2, 7025) — 47 pF bright cap on VR6",
    j1="BRIGHT 1", j2="BRIGHT 2", rj1="R4n", rj2="R3n", rg="RG2A",
    v_in="V2A", rl_in="RL2A", rk_in="RK2A", ck_in="CK2A",
    slope_r="RTB1", tc_c="CTB1", tr_pot="VR4", bleed_c="CTB2",
    bc_c="CTB3", mc_c="CTB4", bass_pot="VR5", foot_r="RTB2",
    vol_pot="VR6", v_rec="V2B", rl_rec="RL2B", mix_r="RM2",
    plate_shunt=None, bright_cap="CB1",
)

# Shared V1B/V2B cathode RC (node B)
s.glabel("B", 198, 154, 90)
s.wire(198, 154, 198, 157.5)
cathode_rc("RKB", "820", "CKB", "25u 25V", 198, 157.5)
s.text("Shared V1B/V2B cathode", 210, 162, 1.2)

# ============================ PHASE INVERTER (V4) ====================
s.text("Long-tailed-pair phase inverter (V4, 12AX7)", 224, 38, 1.55)
YP_A = 74
YP_B = 122
XPI = 268
t4a = s.triode("V4A", "12AX7", XPI, YP_A)
t4b = s.triode("V4B", "12AX7", XPI, YP_B)

# Input from MIX -> C1 (250p) -> V4A grid
s.glabel("MIX", 218, YP_A, 180)
cl1, cr1 = s.series_h("C", "C1", "250p", 240, YP_A)
s.wire(218, YP_A, cl1, YP_A)
s.wire(cr1, YP_A, t4a["g"][0], YP_A)
s.junction(252, YP_A)

# Grid leaks (1M each) to tail junction JPI (y = 98)
JPI_Y = 98
s.sym("R", "RG4A", "1M", 252, YP_A + 12, lx=-8.2, ly=0.0)
s.wire(252, YP_A, 252, YP_A + 8.19)
s.wire(252, YP_A + 15.81, 252, JPI_Y)
s.junction(252, JPI_Y)

s.sym("R", "RG4B", "1M", 252, YP_B - 12, lx=-8.2, ly=0.0)
s.wire(252, JPI_Y, 252, YP_B - 15.81)
s.wire(252, YP_B - 8.19, 252, YP_B)
s.junction(252, YP_B)
s.wire(252, YP_B, t4b["g"][0], YP_B)

# Joined cathodes (V4A.k -> JPI bus at x=272 -> V4B.k) -> RTAIL (820) -> JPI
s.wire(t4a["k"][0], t4a["k"][1], 274, t4a["k"][1])
s.wire(274, t4a["k"][1], 274, t4b["k"][1])
s.wire(274, t4b["k"][1], t4b["k"][0], t4b["k"][1])
s.junction(274, JPI_Y)
rl_t, rr_t = s.series_h("R", "RTAIL", "820", 263, JPI_Y)
s.wire(252, JPI_Y, rl_t, JPI_Y)
s.wire(rr_t, JPI_Y, 274, JPI_Y)

# Tail resistor RTPI (6.8k) -> NFB node (x=236) -> RPF (1.5k) to GND & RNFB (56k) to SPKR
rl_tp, rr_tp = s.series_h("R", "RTPI", "6.8k", 244, JPI_Y)
s.wire(rr_tp, JPI_Y, 252, JPI_Y)
s.wire(236, JPI_Y, rl_tp, JPI_Y)
s.junction(236, JPI_Y)
s.wire(236, JPI_Y, 236, YP_B)
s.junction(236, YP_B)

# Cold-grid bypass CG4B (.1u 200V) from V4B grid to NFB node
s.sym("C", "CG4B", ".1u 200V", 244, YP_B, rot=90, lx=-4.8, ly=2.8)
cl_cg, cr_cg = 244 - 3.81, 244 + 3.81
s.wire(236, YP_B, cl_cg, YP_B)
s.wire(cr_cg, YP_B, 252, YP_B)

# RPF 1.5k to GND from NFB node
s.wire(236, YP_B, 236, YP_B + 4.19)
s.sym("R", "RPF", "1.5k", 236, YP_B + 8.0, lx=-9.2, ly=0.0)
s.gnd(236, YP_B + 11.81)

# RNFB 56k from SPKR label to NFB node (routed at x=226, left of C1)
s.wire(236, JPI_Y, 226, JPI_Y)
s.wire(226, JPI_Y, 226, 52)
rl_fb, rr_fb = s.series_h("R", "RNFB", "56k", 244, 52)
s.wire(226, 52, rl_fb, 52)
s.wire(rr_fb, 52, 258, 52)
s.glabel("SPKR", 258, 52, 0)

# PI plate loads: RL4A 82k 5%, RL4B 100k 5%, fed at midpoint BP310; CPI 100p across plates
P4A_Y = t4a["p"][1] - 4.38
P4B_Y = t4b["p"][1] - 4.38
s.wire(t4a["p"][0], t4a["p"][1], XPI, P4A_Y)
s.wire(t4b["p"][0], t4b["p"][1], XPI, P4B_Y)
s.junction(XPI, P4A_Y)
s.junction(XPI, P4B_Y)
s.wire(XPI, P4A_Y, 290, P4A_Y)
s.wire(XPI, P4B_Y, 290, P4B_Y)
s.junction(290, P4A_Y)
s.junction(290, P4B_Y)
s.sym("R", "RL4A", "82k 5%", 290, P4A_Y + 14.0, lx=2.4, ly=0.0)
s.wire(290, P4A_Y, 290, P4A_Y + 10.19)
s.wire(290, P4A_Y + 17.81, 290, 90)
s.sym("R", "RL4B", "100k 5%", 290, 98.0, lx=2.4, ly=0.0)
s.wire(290, 90, 290, 94.19)
s.wire(290, 101.81, 290, P4B_Y)
s.junction(290, 90)
s.wire(290, 90, 298, 90)
s.glabel("BP310", 298, 90, 0)

# CPI 100p across V4A and V4B plates
s.wire(280, P4A_Y, 280, 82.19)
s.junction(280, P4A_Y)
s.sym("C", "CPI", "100p", 280, 86.0, lx=-8.2, ly=0.0)
s.wire(280, 89.81, 280, P4B_Y)
s.junction(280, P4B_Y)

# ============================ OUTPUT STAGE (V5, V6, T3) ==============
s.text("Output stage — 2×6L6GC fixed bias (−45 V), TR3 45217", 308, 38, 1.55)
XO = 342
ot_x, ot_y = 388, 98
plates = {}
for ref, g1_y, py_src, cref, glref, rsref in (
    ("V5", 72.0, P4A_Y, "C2", "RG5", "RS5"),
    ("V6", 122.0, P4B_Y, "C3", "RG6", "RS6"),
):
    p = s.pentode(ref, "6L6GC", XO, g1_y)
    plates[ref] = p["p"]
    gy = p["g1"][1]
    # Coupling cap from PI plate to 6L6GC grid
    cl_c, cr_c = s.series_h("C", cref, ".1u", 306, py_src)
    s.wire(290, py_src, cl_c, py_src)
    s.wire(cr_c, py_src, 318, py_src)
    s.wire(318, py_src, 318, gy)
    s.junction(318, gy)
    s.wire(318, gy, p["g1"][0], gy)
    # 220k 5% grid leak down to BIAS GRID
    s.sym("R", glref, "220k 5%", 318, gy + 7.81, lx=2.4, ly=0.0)
    s.wire(318, gy, 318, gy + 4.0)
    s.wire(318, gy + 11.62, 318, gy + 14.2)
    s.glabel("BIAS GRID", 318, gy + 14.2, 270)
    # Screen resistor 470 1W -> BP364
    s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 4.0, p["g2"][1])
    rl_s, rr_s = s.series_h("R", rsref, "470 1W", 358, p["g2"][1])
    s.wire(p["g2"][0] + 4.0, p["g2"][1], rl_s, p["g2"][1])
    s.wire(rr_s, p["g2"][1], 368, p["g2"][1])
    s.glabel("BP364", 368, p["g2"][1], 0)
    # Cathode grounded
    s.gnd(XO, p["k"][1])

# Output transformer T3 (45217)
s.sym("OT_PP", "T3", "45217", ot_x, ot_y, lx=-6.35, ly=-14.5)
s.wire(plates["V5"][0], plates["V5"][1], XO, 56)
s.wire(XO, 56, 379.11, 56)
s.wire(379.11, 56, 379.11, ot_y - 5.08)
s.wire(plates["V6"][0], plates["V6"][1], XO, 108)
s.wire(XO, 108, 372, 108)
s.wire(372, 108, 372, ot_y + 5.08)
s.wire(372, ot_y + 5.08, 379.11, ot_y + 5.08)
s.wire(379.11, ot_y, 372, ot_y)
s.glabel("BP365", 372, ot_y, 180)
s.wire(ot_x + 8.89, ot_y - 2.54, ot_x + 14, ot_y - 2.54)
s.glabel("SPKR", ot_x + 14, ot_y - 2.54, 0)
s.wire(ot_x + 8.89, ot_y + 2.54, ot_x + 14, ot_y + 2.54)
s.gnd(ot_x + 14, ot_y + 2.54)

# ============================ TREMOLO (V3, 12AX7) ====================
YT = 228
PT_Y = YT - 12.0
s.text("Tremolo (V3, 12AX7) — oscillator direct-coupled to cathode follower; excluded from DC netlist", 14, 188, 1.45)

t3a = s.triode("V3A", "12AX7", 94, YT)
t3b = s.triode("V3B", "12AX7", 132, YT)

# V3A plate load 470k to BP364 + direct coupling to V3B grid
s.wire(94, YT - 7.62, 94, PT_Y)
s.junction(94, PT_Y)
s.sym("R", "RL3A", "470k", 94, PT_Y - 3.81, lx=-9.8, ly=0.0)
s.wire(94, PT_Y - 7.62, 94, PT_Y - 10.6)
s.glabel("BP364", 94, PT_Y - 10.6, 90)
s.wire(94, PT_Y, 120, PT_Y)
s.wire(120, PT_Y, 120, YT)
s.wire(120, YT, t3b["g"][0], YT)

# Phase-shift ladder left of V3A: plate -> .02 -> .01 -> .01 -> grid
cl_t1, cr_t1 = s.series_h("C", "CT1", ".02u", 82, PT_Y)
s.wire(cr_t1, PT_Y, 94, PT_Y)
s.wire(70, PT_Y, cl_t1, PT_Y)
s.junction(70, PT_Y)

cl_t2, cr_t2 = s.series_h("C", "CT2", ".01u", 58, PT_Y)
s.wire(cr_t2, PT_Y, 70, PT_Y)
s.wire(46, PT_Y, cl_t2, PT_Y)
s.junction(46, PT_Y)

cl_t3, cr_t3 = s.series_h("C", "CT3", ".01u", 34, PT_Y)
s.wire(cr_t3, PT_Y, 46, PT_Y)
s.wire(22, PT_Y, cl_t3, PT_Y)
s.junction(22, PT_Y)

# Speed pot (3.5M-RA rheostat) + 100k to GND at node N1 (x=70)
s.sym("POT", "VR7", "3.5M-RA", 70, PT_Y - 3.81, mirror="x", lx=6.0, ly=-8.0)
s.wire(75.08, PT_Y - 3.81, 75.08, PT_Y - 7.62)
s.wire(75.08, PT_Y - 7.62, 70, PT_Y - 7.62)
s.junction(70, PT_Y - 7.62)
s.sym("R", "RT3", "100k", 70, PT_Y - 11.43, lx=2.4, ly=0.0)
s.gnd(70, PT_Y - 15.24, 90)
s.text("Speed", 52, PT_Y - 17.5, 1.2)

# RT2 1M from middle node (x=46) to V3A cathode
s.sym("R", "RT2", "1M", 46, PT_Y - 3.81, lx=-8.2, ly=0.0)
s.wire(46, PT_Y - 7.62, 46, PT_Y - 15.0)
s.wire(46, PT_Y - 15.0, 14, PT_Y - 15.0)
s.wire(14, PT_Y - 15.0, 14, YT + 11.0)
s.wire(14, YT + 11.0, 94, YT + 11.0)

# RT1 1M grid leak to GND at x=22, then to V3A grid
s.sym("R", "RT1", "1M", 22, PT_Y - 3.81, lx=-8.2, ly=0.0)
s.gnd(22, PT_Y - 7.62, 90)
s.wire(22, PT_Y, 22, YT)
s.wire(22, YT, t3a["g"][0], YT)

# V3A cathode: 4.7k || 25u/25V
s.wire(94, YT + 7.62, 94, YT + 11.0)
s.junction(94, YT + 11.0)
cathode_rc("RK3A", "4.7k", "CK3A", "25u 25V", 94, YT + 11.0)

# V3B cathode follower: plate -> BP364 (p.1 +364 V / p.2 +365 V), cathode -> 470k to GND
s.wire(132, YT - 7.62, 132, YT - 12.0)
s.glabel("BP364", 132, YT - 12.0, 90)
s.wire(132, YT + 7.62, 132, YT + 11.0)
s.junction(132, YT + 11.0)
s.sym("R", "RK3B", "470k", 132, YT + 14.81, lx=-9.8, ly=0.0)
s.gnd(132, YT + 18.62)

# Tremolo output: 220k -> .1u -> Intensity 250k-A (-45V cold end, wiper -> BIAS GRID & .05u 200V to GND)
rl_o, rr_o = s.series_h("R", "RT4", "220k", 148, YT + 11.0)
s.wire(132, YT + 11.0, rl_o, YT + 11.0)
cl_o, cr_o = s.series_h("C", "CT4", ".1u", 162, YT + 11.0)
s.wire(rr_o, YT + 11.0, cl_o, YT + 11.0)
s.wire(cr_o, YT + 11.0, 178, YT + 11.0)
s.sym("POT", "VR8", "250k-A", 178, YT + 14.81, lx=2.4, ly=-4.2)
s.wire(178, YT + 18.62, 178, YT + 22.0)
s.glabel("-45V", 178, YT + 22.0, 270)
s.wire(183.08, YT + 14.81, 195, YT + 14.81)
s.junction(195, YT + 14.81)
s.wire(195, YT + 14.81, 202, YT + 14.81)
s.glabel("BIAS GRID", 202, YT + 14.81, 0)
s.sym("C", "CT5", ".05u 200V", 195, YT + 18.62, lx=2.6, ly=0.0)
s.gnd(195, YT + 22.43)
s.text("Intensity", 170, YT + 6.0, 1.2)

# ============================ POWER SUPPLY (T1, V7, L1) ==============
YPW = 216
BY = YPW + 8
s.text("Power supply — TR1 125P6A (330-0-330 V AC), GZ34, TR2 125C3A choke", 216, 188, 1.45)

pt = s.pt("T1", "125P6A", 236, YPW, lx=-6.35, ly=-12.5)
s.wire(pt["pri1"][0], pt["pri1"][1], pt["pri1"][0] - 4, pt["pri1"][1])
s.glabel("MAINS", pt["pri1"][0] - 4, pt["pri1"][1], 180)
s.wire(pt["pri2"][0], pt["pri2"][1], pt["pri2"][0] - 4, pt["pri2"][1])
s.glabel("MAINS N", pt["pri2"][0] - 4, pt["pri2"][1], 180)
s.wire(pt["ht_a"][0], pt["ht_a"][1], pt["ht_a"][0] + 4, pt["ht_a"][1])
s.glabel("HT_A", pt["ht_a"][0] + 4, pt["ht_a"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], pt["ht_b"][0] + 4, pt["ht_b"][1])
s.glabel("HT_B", pt["ht_b"][0] + 4, pt["ht_b"][1], 0)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], pt["ht_ct"][0] + 4, pt["ht_ct"][1])
s.gnd(pt["ht_ct"][0] + 4, pt["ht_ct"][1])

# GZ34 full-wave rectifier (V7A/V7B)
s.glabel("HT_A", 272, YPW - 14, 90)
s.wire(272, YPW - 14, 272, YPW - 11.5)
s.diode_tube("V7A", "GZ34", 272, YPW - 3.88, lx=-11.8)
s.glabel("HT_B", 284, YPW - 14, 90)
s.wire(284, YPW - 14, 284, YPW - 11.5)
s.diode_tube("V7B", "GZ34", 284, YPW - 3.88, lx=5.8)
s.wire(272, YPW + 3.74, 272, BY)
s.wire(284, YPW + 3.74, 284, BY)
s.wire(272, BY, 308, BY)
s.junction(284, BY)

# Reservoir: CF1 & CF2 (16u 450V in parallel) -> BP365
s.junction(292, BY)
s.sym("C", "CF1", "16u 450V", 292, BY + 3.81, lx=-11.2, ly=0.0)
s.gnd(292, BY + 7.62)
s.junction(302, BY)
s.sym("C", "CF2", "16u 450V", 302, BY + 3.81, lx=2.4, ly=0.0)
s.gnd(302, BY + 7.62)
s.junction(308, BY)
s.wire(308, BY - 4.0, 308, BY)
s.glabel("BP365", 308, BY - 4.0, 90)

# Choke L1 (125C3A) -> BP364 (node A)
l_ch, r_ch = s.choke("L1", "125C3A", 322, BY, lx=-5.08, ly=-5.4)
s.wire(308, BY, l_ch, BY)
s.wire(r_ch, BY, 344, BY)
s.junction(336, BY)
s.wire(336, BY - 4.0, 336, BY)
s.glabel("BP364", 336, BY - 4.0, 90)
s.junction(340, BY)
s.sym("C", "CF3", "16u 450V", 340, BY + 3.81, lx=2.4, ly=0.0)
s.gnd(340, BY + 7.62)

# RD1 (10k 1W) -> BP310
rl_d1, rr_d1 = s.series_h("R", "RD1", "10k 1W", 352, BY)
s.wire(340, BY, rl_d1, BY)
s.wire(rr_d1, BY, 370, BY)
s.junction(364, BY)
s.wire(364, BY - 4.0, 364, BY)
s.glabel("BP310", 364, BY - 4.0, 90)
s.junction(368, BY)
s.sym("C", "CF4", "16u 450V", 368, BY + 3.81, lx=2.4, ly=0.0)
s.gnd(368, BY + 7.62)

# RD2 (10k 1W) -> BP275
rl_d2, rr_d2 = s.series_h("R", "RD2", "10k 1W", 380, BY)
s.wire(368, BY, rl_d2, BY)
s.wire(rr_d2, BY, 398, BY)
s.junction(392, BY)
s.wire(392, BY - 4.0, 392, BY)
s.glabel("BP275", 392, BY - 4.0, 90)
s.sym("C", "CF5", "16u 450V", 398, BY + 3.81, lx=2.4, ly=0.0)
s.gnd(398, BY + 7.62)

# ============================ BIAS SUPPLY ============================
YBI = 262
s.text("Bias supply — 100 kΩ 5% off HT_B, diode (bar to RB1), 43 kΩ 5% || 25 µF 50 V (+ to GND): −45 V", 216, 251, 1.35)
s.glabel("HT_B", 224, YBI, 180)
rl_b1, rr_b1 = s.series_h("R", "RB1", "100k 5%", 240, YBI)
s.wire(224, YBI, rl_b1, YBI)
s.wire(rr_b1, YBI, 254.92, YBI)
# rot=180 puts cathode (bar, pin 2) LEFT facing RB1/HT_B, anode (pin 1) RIGHT facing -45V!
s.sym("DIODE_SS", "DB1", "diode", 260, YBI, lx=-3.4, ly=-5.4, rot=180, label_rot=0)
s.wire(265.08, YBI, 274, YBI)
s.junction(274, YBI)
s.sym("C", "CF6", "25u 50V", 274, YBI + 3.81, lx=-11.6, ly=0.0)
s.gnd(274, YBI + 7.62)
s.wire(274, YBI, 286, YBI)
s.junction(286, YBI)
s.sym("R", "RB2", "43k 5%", 286, YBI + 3.81, lx=2.4, ly=0.0)
s.gnd(286, YBI + 7.62)
s.wire(286, YBI, 300, YBI)
s.glabel("-45V", 300, YBI, 0)

s.write(OUT)
print(f"wrote {OUT}")
