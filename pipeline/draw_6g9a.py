#!/usr/bin/env python3
"""Generate amps/6g9a/schematic.kicad_sch from the stage-template library.

Values per the published Fender "Tremolux" Model 6G9-A drawing (H-FA),
schematic page and layout page — see amps/6g9a/meta.yaml and notes.md.
Redrawn from circuit facts — never a trace of a factory drawing.

Rails:
  BP365 = +365 V (GZ34 reservoir 2x16u/450V, OT primary CT, 6L6GC plates)
  BP364 = +364 V (node A post-choke 125C3A: 6L6GC screens via 470 1W, tremolo, droppers)
  BP310 = +310 V (10k 1W below node A: LTP phase inverter plates)
  BP275 = +275 V (10k 1W below BP310: all four 7025 plate loads)
  -45V  = -45 V  (fixed bias off HT_A: 100k 5%, diode, 43k 5% || 25u/50V + to ground)

All input jacks (JN1/JN2, JB1/JB2), speaker jacks (JSPK/JEXT), the grounded
tremolo pedal jack (JPED), the mains side (AC switch SW1, 2 A fuse F1,
two-position SPDT ground switch SW2 + 0.05 uF 600 V cap CGND — no standby
switch on 6G9-A), and the 6.3 V pilot lamp (PL1) are drawn. The 6.3 V heater
winding (centre-tapped to ground), the 5 V rectifier filament winding (floating
at B+ on GZ34 pins 2 and 8), and the loudspeaker are omitted. Tube pin
assignments follow the H-FA layout page: V1A..V4A = pins 1-2-3 (unit=2),
V1B..V4B = pins 6-7-8 (unit=1).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "6g9a" / "schematic.kicad_sch"
s = Sch()


def cathode_rc(rref, rval, cref, cval, x, ytop, dx=8.5):
    """Cathode R || C to ground with clear label spacing."""
    s.sym("R", rref, rval, x, ytop + 3.81, lx=-9.0, ly=0.0)
    s.sym("C", cref, cval, x + dx, ytop + 3.81, lx=2.6, ly=0.0)
    s.wire(x, ytop, x + dx, ytop)
    s.wire(x, ytop + 7.62, x + dx, ytop + 7.62)
    s.gnd(x, ytop + 7.62)


def input_pair(ch, y, j1, j2, r1, r2, rleak, gx):
    """Two switched jacks, a 68k from each tip to the grid, 1M at jack 1's tip.
    Jack 2's contact rests on jack 1's tip, jack 1's on ground (both H-FA pages)."""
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
        s.wire(j["tip"][0], ty, 28, ty)
        left, right = s.series_h("R", ref, "68k", 36, ty)
        s.wire(28, ty, left, ty)
        s.wire(right, ty, gb, ty)
        s.wire(gb, ty, gb, y)
    y1 = jb["tip"][1]
    s.junction(28, y1)
    s.sym("R", rleak, "1M", 28, y1 + 3.81, lx=2.4, ly=0.0)
    s.gnd(28, y1 + 7.62)
    nx, ny = ja["norm"]
    s.wire(nx, ny, 28, ny)
    s.wire(28, ny, 28, y1)
    nx, ny = jb["norm"]
    s.wire(nx, ny, 22, ny)
    s.wire(22, ny, 22, jb["sleeve"][1])
    s.junction(22, jb["sleeve"][1])
    s.junction(gb, y)
    s.wire(gb, y, gx, y)


def draw_channel(y0, ch_short, label, j1, j2, rj1, rj2, rg, v_in, rl_in, rk_in, ck_in,
                 slope_r, tc_c, tr_pot, bleed_c, bc_c, mc_c, bass_pot, foot_r,
                 vol_pot, v_rec, rl_rec, mix_r,
                 plate_shunt=None, bright_cap=None):
    """Draw one complete 6G9-A channel: 2 switched jacks -> V*A (unit=2) ->
    tapped-ladder tone stack -> Volume -> V*B (unit=1) -> 220k mixer into MIX."""
    s.text(label, 12, y0 - 34, 1.55)
    t_in = s.triode(v_in, "7025", 60, y0, unit=2)
    input_pair(ch_short, y0, j1, j2, rj1, rj2, rg, t_in["g"][0])

    # Input cathode RC (1.5k || 25u/25V)
    s.wire(60, y0 + 7.62, 60, y0 + 11)
    cathode_rc(rk_in, "1.5k", ck_in, "25u 25V", 60, y0 + 11)

    # Input plate load (100k to BP275), with optional 0.003 uF shunt (Normal only)
    py = y0 - 11.10
    s.wire(60, y0 - 7.62, 60, py)
    s.junction(60, py)
    s.sym("R", rl_in, "100k", 60, py - 3.81, lx=-9.8, ly=0.0)
    s.wire(60, py - 7.62, 60, py - 11.0)
    s.glabel("BP275", 60, py - 11.0, 90)
    if plate_shunt is not None:
        s.wire(60, py, 70, py)
        s.wire(60, py - 7.62, 70, py - 7.62)
        s.junction(60, py - 7.62)
        s.sym("C", plate_shunt, ".003u", 70, py - 3.81, lx=2.6, ly=0.0)

    # Tapped-ladder tone stack (H-FA both pages; Bass pot lugs per the layout page):
    # IN -> slope (100k) -> node A; IN -> 250p -> Treble pin 1 (CW)
    # node A -> 0.1u -> node B (Treble tap pin 4 & Bass wiper pin 2)
    # node A -> 0.1u -> node C (Bass CCW pin 3 & 6.8k to GND); Bass CW pin 1 bare
    # Treble pin 3 (CCW) -> 0.005u -> GND
    # Treble pin 2 (wiper) -> Volume pin 1 (CW); Volume pin 3 -> GND; wiper -> V*B grid
    in_x = 84
    tb_y = py - 8.5
    a_y = py + 9.62
    c_y = a_y + 8.5
    s.wire(60, py, in_x, py)
    s.junction(in_x, py)
    s.wire(in_x, py, in_x, tb_y)
    cl_t, cr_t = s.series_h("C", tc_c, "250p", 98, tb_y)
    s.wire(in_x, tb_y, cl_t, tb_y)

    # Treble POT_TAP: pin 1 hot (top), 2 wiper (right), 3 cold (bottom), 4 tap (left)
    tp_x = 140
    tp_cy = tb_y + 3.81
    s.sym("POT_TAP", tr_pot, "350k-70k tap", tp_x, tp_cy, lx=2.4, ly=-4.4)
    s.wire(cr_t, tb_y, tp_x, tb_y)
    tap_y = tp_cy + 1.524

    # Slope 100k down to node A
    s.wire(in_x, py, in_x, py + 2)
    s.sym("R", slope_r, "100k", in_x, py + 5.81, lx=-9.8, ly=0.0)
    s.wire(in_x, a_y, 94, a_y)
    s.junction(94, a_y)

    # bassCap .1u from node A to node B (Treble tap + Bass wiper)
    cl_b, cr_b = s.series_h("C", bc_c, ".1u", 104, a_y)
    s.wire(94, a_y, cl_b, a_y)
    s.wire(cr_b, a_y, 114, a_y)
    s.wire(114, a_y, 114, tap_y)
    s.wire(114, tap_y, tp_x - 5.08, tap_y)

    # midCap .1u from node A to node C
    s.wire(94, a_y, 94, a_y + 0.44)
    s.sym("C", mc_c, ".1u", 94, a_y + 4.25, lx=-7.8, ly=0.0)
    s.wire(94, a_y + 8.06, 94, c_y)

    # Bass pot 250k-A, lug for lug as the H-FA layout page wires it:
    # wiper (pin 2) on tap node B, CCW (pin 3) on 6.8k foot C, CW (pin 1) bare
    # (waived in sch_open_pins.yaml).
    bp_x = 122
    bp_cy = c_y - 3.81
    s.sym("POT", bass_pot, "250k-A", bp_x, bp_cy, lx=-8.2, ly=0.0)
    s.wire(bp_x + 5.08, bp_cy, bp_x + 7.0, bp_cy)
    s.wire(bp_x + 7.0, bp_cy, bp_x + 7.0, tap_y)
    s.junction(bp_x + 7.0, tap_y)
    s.wire(94, c_y, bp_x, c_y)
    s.junction(108, c_y)
    s.sym("R", foot_r, "6.8k", 108, c_y + 3.81, lx=2.4, ly=0.0)
    s.gnd(108, c_y + 7.62)

    # Treble cold lug (pin 3) -> .005u -> GND
    s.wire(tp_x, tp_cy + 3.81, tp_x, tp_cy + 5.0)
    s.sym("C", bleed_c, ".005u", tp_x, tp_cy + 8.81, lx=2.6, ly=0.0)
    s.gnd(tp_x, tp_cy + 12.62)

    # Treble wiper -> Volume pot (1M-A) pin 1
    vp_x = 166
    vp_cy = tp_cy + 3.81
    s.wire(tp_x + 5.08, tp_cy, vp_x, tp_cy)
    s.sym("POT", vol_pot, "1M-A", vp_x, vp_cy, lx=-7.6, ly=0.0)
    s.wire(vp_x, vp_cy + 3.81, vp_x, vp_cy + 7.5)
    s.gnd(vp_x, vp_cy + 7.5)

    # Recovery triode (V1B / V2B, unit=1 -> pins 6-7-8)
    t_rec = s.triode(v_rec, "7025", 200, y0, unit=1)
    grx = t_rec["g"][0]
    x_drop = 184.0
    s.wire(vp_x + 5.08, vp_cy, x_drop, vp_cy)
    s.wire(x_drop, vp_cy, x_drop, y0)
    s.wire(x_drop, y0, grx, y0)

    # Bright cap (47 pF) across Volume hot lug (pin 1) and wiper (pin 2) on Bright ch. only
    if bright_cap is not None:
        s.junction(vp_x, tp_cy)
        br_y = tp_cy - 6.0
        s.wire(vp_x, tp_cy, vp_x, br_y)
        cl_br, cr_br = s.series_h("C", bright_cap, "47p", (vp_x + x_drop) / 2, br_y)
        s.wire(vp_x, br_y, cl_br, br_y)
        s.wire(cr_br, br_y, x_drop, br_y)
        s.wire(x_drop, br_y, x_drop, vp_cy)
        s.junction(x_drop, vp_cy)

    # Recovery cathode -> shared node B
    s.wire(200, y0 + 7.62, 200, y0 + 11.2)
    s.glabel("B", 200, y0 + 11.2, 270)

    # Recovery plate load (100k to BP275) + 220k mixer to MIX
    s.wire(200, y0 - 7.62, 200, py)
    s.junction(200, py)
    s.sym("R", rl_rec, "100k", 200, py - 3.81, lx=-9.8, ly=0.0)
    s.wire(200, py - 7.62, 200, py - 11.0)
    s.glabel("BP275", 200, py - 11.0, 90)
    ml, mr = s.series_h("R", mix_r, "220k", 214, py)
    s.wire(200, py, ml, py)
    s.wire(mr, py, 224, py)
    s.glabel("MIX", 224, py, 0)


# ============================ NOTES / LEGEND =========================
s.note('6G9-A (H-FA): BP365 +365 V (reservoir 2×16 µF · 450 V · OT CT · 6L6GC plates) · BP364 +364 V (node A post-choke: screens · tremolo) · BP310 +310 V (PI) · BP275 +275 V (preamp) · −45 V fixed bias.')
s.note('Tapped-ladder tone stacks on both channels (350 kΩ w/ 70 kΩ tap). Bass pots VR2/VR5 follow the layout page (wiper to tap, CCW to 6.8 kΩ foot, CW lug bare). V1B/V2B grids return through their 1 MΩ-A Volume pots. Bright ch. adds 47 pF across VR6; Normal adds 0.003 µF across RL1A.')
s.note('No standby switch on 6G9-A. Omitted: the 6.3 V heater winding (centre-tapped to ground), the 5 V rectifier filament winding (floating at B+ on GZ34 pins 2 and 8), and the loudspeaker. Jacks are drawn with nothing plugged in. Tube pin assignments follow the layout page.')

# ============================ NORMAL CHANNEL (V1) ====================
draw_channel(
    y0=58, ch_short="Norm.", label="Normal channel (V1, 7025) — 0.003 µF plate shunt on V1A",
    j1="JN1", j2="JN2", rj1="R2n", rj2="R1n", rg="RG1A",
    v_in="V1A", rl_in="RL1A", rk_in="RK1A", ck_in="CK1A",
    slope_r="RTN1", tc_c="CTN1", tr_pot="VR1", bleed_c="CTN2",
    bc_c="CTN3", mc_c="CTN4", bass_pot="VR2", foot_r="RTN2",
    vol_pot="VR3", v_rec="V1B", rl_rec="RL1B", mix_r="RM1",
    plate_shunt="CS1A", bright_cap=None,
)

# ============================ BRIGHT CHANNEL (V2) ====================
draw_channel(
    y0=152, ch_short="Bright", label="Bright channel (V2, 7025) — 47 pF bright cap on VR6",
    j1="JB1", j2="JB2", rj1="R4n", rj2="R3n", rg="RG2A",
    v_in="V2A", rl_in="RL2A", rk_in="RK2A", ck_in="CK2A",
    slope_r="RTB1", tc_c="CTB1", tr_pot="VR4", bleed_c="CTB2",
    bc_c="CTB3", mc_c="CTB4", bass_pot="VR5", foot_r="RTB2",
    vol_pot="VR6", v_rec="V2B", rl_rec="RL2B", mix_r="RM2",
    plate_shunt=None, bright_cap="CB1",
)

# Shared V1B/V2B cathode RC (node B)
s.glabel("B", 208, 176, 90)
s.wire(208, 176, 208, 179.5)
cathode_rc("RKB", "820", "CKB", "25u 25V", 208, 179.5)
s.text("Shared V1B/V2B cathode", 220, 184, 1.2)

# ============================ PHASE INVERTER (V4) ====================
s.text("Long-tailed-pair phase inverter (V4, 12AX7)", 240, 36, 1.55)
YP_A = 74
YP_B = 126
XPI = 286
t4a = s.triode("V4A", "12AX7", XPI, YP_A, unit=2)
t4b = s.triode("V4B", "12AX7", XPI, YP_B, unit=1)

# Input from MIX -> C1 (250p) -> V4A grid
s.glabel("MIX", 236, YP_A, 180)
cl1, cr1 = s.series_h("C", "C1", "250p", 254, YP_A)
s.wire(236, YP_A, cl1, YP_A)
s.wire(cr1, YP_A, t4a["g"][0], YP_A)
s.junction(268, YP_A)

# Grid leaks (1M each) to tail junction JPI (y = 100)
JPI_Y = 100
s.sym("R", "RG4A", "1M", 268, YP_A + 13, lx=-8.2, ly=0.0)
s.wire(268, YP_A, 268, YP_A + 9.19)
s.wire(268, YP_A + 16.81, 268, JPI_Y)
s.junction(268, JPI_Y)

s.sym("R", "RG4B", "1M", 268, YP_B - 13, lx=-8.2, ly=0.0)
s.wire(268, JPI_Y, 268, YP_B - 16.81)
s.wire(268, YP_B - 9.19, 268, YP_B)
s.junction(268, YP_B)
s.wire(268, YP_B, t4b["g"][0], YP_B)

# Joined cathodes -> RTAIL (820) -> JPI
s.wire(t4a["k"][0], t4a["k"][1], 292, t4a["k"][1])
s.wire(292, t4a["k"][1], 292, t4b["k"][1])
s.wire(292, t4b["k"][1], t4b["k"][0], t4b["k"][1])
s.junction(292, JPI_Y)
rl_t, rr_t = s.series_h("R", "RTAIL", "820", 280, JPI_Y)
s.wire(268, JPI_Y, rl_t, JPI_Y)
s.wire(rr_t, JPI_Y, 292, JPI_Y)

# Tail resistor RTPI (6.8k) -> NFB node (x=250) -> RPF (1.5k) to GND & RNFB (56k) to SPKR
rl_tp, rr_tp = s.series_h("R", "RTPI", "6.8k", 259, JPI_Y)
s.wire(rr_tp, JPI_Y, 268, JPI_Y)
s.wire(250, JPI_Y, rl_tp, JPI_Y)
s.junction(250, JPI_Y)
s.wire(250, JPI_Y, 250, YP_B)
s.junction(250, YP_B)

# Cold-grid bypass CG4B (.1u 200V) from V4B grid to NFB node
s.sym("C", "CG4B", ".1u 200V", 259, YP_B, rot=90, lx=-4.8, ly=2.8)
cl_cg, cr_cg = 259 - 3.81, 259 + 3.81
s.wire(250, YP_B, cl_cg, YP_B)
s.wire(cr_cg, YP_B, 268, YP_B)

# RPF 1.5k to GND from NFB node
s.wire(250, YP_B, 250, YP_B + 4.19)
s.sym("R", "RPF", "1.5k", 250, YP_B + 8.0, lx=-9.2, ly=0.0)
s.gnd(250, YP_B + 11.81)

# RNFB 56k from SPKR label to NFB node (routed at x=242, left of C1)
s.wire(250, JPI_Y, 242, JPI_Y)
s.wire(242, JPI_Y, 242, 50)
rl_fb, rr_fb = s.series_h("R", "RNFB", "56k", 260, 50)
s.wire(242, 50, rl_fb, 50)
s.wire(rr_fb, 50, 274, 50)
s.glabel("SPKR", 274, 50, 0)

# PI plate loads: RL4A 82k 5%, RL4B 100k 5%, fed at midpoint BP310; CPI 100p across plates
P4A_Y = t4a["p"][1] - 4.38
P4B_Y = t4b["p"][1] - 4.38
s.wire(t4a["p"][0], t4a["p"][1], XPI, P4A_Y)
s.wire(t4b["p"][0], t4b["p"][1], XPI, P4B_Y)
s.junction(XPI, P4A_Y)
s.junction(XPI, P4B_Y)
s.wire(XPI, P4A_Y, 308, P4A_Y)
s.wire(XPI, P4B_Y, 308, P4B_Y)
s.junction(308, P4A_Y)
s.junction(308, P4B_Y)
s.sym("R", "RL4A", "82k 5%", 308, P4A_Y + 14.0, lx=2.4, ly=0.0)
s.wire(308, P4A_Y, 308, P4A_Y + 10.19)
s.wire(308, P4A_Y + 17.81, 308, 92)
s.sym("R", "RL4B", "100k 5%", 308, 100.0, lx=2.4, ly=0.0)
s.wire(308, 92, 308, 96.19)
s.wire(308, 103.81, 308, P4B_Y)
s.junction(308, 92)
s.wire(308, 92, 318, 92)
s.glabel("BP310", 318, 92, 0)

# CPI 100p across V4A and V4B plates
s.wire(298, P4A_Y, 298, 84.19)
s.junction(298, P4A_Y)
s.sym("C", "CPI", "100p", 298, 88.0, lx=-8.2, ly=0.0)
s.wire(298, 91.81, 298, P4B_Y)
s.junction(298, P4B_Y)

# ============================ OUTPUT STAGE (V5, V6, T3, JSPK, JEXT) ==
s.text("Output stage — 2×6L6GC fixed bias (−45 V), TR3 45217", 328, 36, 1.55)
XO = 364
ot_x, ot_y = 416, 100
plates = {}
for ref, g1_y, py_src, cref, glref, rsref in (
    ("V5", 72.0, P4A_Y, "C2", "RG5", "RS5"),
    ("V6", 126.0, P4B_Y, "C3", "RG6", "RS6"),
):
    p = s.pentode(ref, "6L6GC", XO, g1_y)
    plates[ref] = p["p"]
    gy = p["g1"][1]
    # Coupling cap from PI plate to 6L6GC grid
    cl_c, cr_c = s.series_h("C", cref, ".1u", 326, py_src)
    s.wire(308, py_src, cl_c, py_src)
    s.wire(cr_c, py_src, 340, py_src)
    s.wire(340, py_src, 340, gy)
    s.junction(340, gy)
    s.wire(340, gy, p["g1"][0], gy)
    # 220k 5% grid leak down to BIAS GRID
    s.sym("R", glref, "220k 5%", 340, gy + 7.81, lx=2.4, ly=0.0)
    s.wire(340, gy, 340, gy + 4.0)
    s.wire(340, gy + 11.62, 340, gy + 14.5)
    s.glabel("BIAS GRID", 340, gy + 14.5, 270)
    # Screen resistor 470 1W -> BP364
    s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 4.0, p["g2"][1])
    rl_s, rr_s = s.series_h("R", rsref, "470 1W", 380, p["g2"][1])
    s.wire(p["g2"][0] + 4.0, p["g2"][1], rl_s, p["g2"][1])
    s.wire(rr_s, p["g2"][1], 392, p["g2"][1])
    s.glabel("BP364", 392, p["g2"][1], 0)
    # Cathode grounded
    s.gnd(XO, p["k"][1])

# Output transformer T3 (45217) + main switched speaker jack + ext. speaker jack
s.sym("OT_PP", "T3", "45217", ot_x, ot_y, lx=-6.35, ly=-14.5)
s.wire(plates["V5"][0], plates["V5"][1], XO, 56)
s.wire(XO, 56, ot_x - 8.89, 56)
s.wire(ot_x - 8.89, 56, ot_x - 8.89, ot_y - 5.08)
s.wire(plates["V6"][0], plates["V6"][1], XO, 112)
s.wire(XO, 112, ot_x - 16, 112)
s.wire(ot_x - 16, 112, ot_x - 16, ot_y + 5.08)
s.wire(ot_x - 16, ot_y + 5.08, ot_x - 8.89, ot_y + 5.08)
s.wire(ot_x - 8.89, ot_y, ot_x - 16, ot_y)
s.glabel("BP365", ot_x - 16, ot_y, 180)

sec_h = ot_y - 2.54
sec_c = ot_y + 2.54
s.wire(ot_x + 8.89, sec_h, ot_x + 18, sec_h)
s.junction(ot_x + 18, sec_h)
s.wire(ot_x + 18, sec_h, ot_x + 18, sec_h - 6.0)
s.glabel("SPKR", ot_x + 18, sec_h - 6.0, 90)
s.wire(ot_x + 8.89, sec_c, ot_x + 18, sec_c)
s.gnd(ot_x + 18, sec_c)

# Main speaker jack (shorting contact to ground when unplugged) + ext. speaker jack
jspk = s.jack_sw("JSPK", "speaker", ot_x + 36, ot_y, lx=3.8, ly=-2.5)
jext = s.jack("JEXT", "ext. speaker", ot_x + 36, ot_y + 18, lx=3.8, ly=-2.5)
s.wire(ot_x + 18, sec_h, jspk["tip"][0], sec_h)
s.junction(ot_x + 22, sec_h)
s.wire(ot_x + 22, sec_h, ot_x + 22, jext["tip"][1])
s.wire(ot_x + 22, jext["tip"][1], jext["tip"][0], jext["tip"][1])
s.wire(jspk["sleeve"][0], jspk["sleeve"][1], ot_x + 27, jspk["sleeve"][1])
s.wire(jspk["norm"][0], jspk["norm"][1], ot_x + 27, jspk["norm"][1])
s.wire(ot_x + 27, jspk["norm"][1], ot_x + 27, jspk["sleeve"][1] + 2.5)
s.junction(ot_x + 27, jspk["sleeve"][1])
s.gnd(ot_x + 27, jspk["sleeve"][1] + 2.5)
s.wire(jext["sleeve"][0], jext["sleeve"][1], ot_x + 27, jext["sleeve"][1])
s.wire(ot_x + 27, jext["sleeve"][1], ot_x + 27, jext["sleeve"][1] + 2.5)
s.gnd(ot_x + 27, jext["sleeve"][1] + 2.5)

# ============================ TREMOLO (V3, 12AX7) ====================
YT = 256
PT_Y = YT - 12.0
s.text("Tremolo (V3, 12AX7) — oscillator direct-coupled to cathode follower; excluded from DC netlist", 14, 208, 1.45)

t3a = s.triode("V3A", "12AX7", 108, YT, unit=2)
t3b = s.triode("V3B", "12AX7", 148, YT, unit=1)

# V3A plate load 470k to BP364 + direct coupling to V3B grid
s.wire(108, YT - 7.62, 108, PT_Y)
s.junction(108, PT_Y)
s.sym("R", "RL3A", "470k", 108, PT_Y - 3.81, lx=-9.8, ly=0.0)
s.wire(108, PT_Y - 7.62, 108, PT_Y - 11.0)
s.glabel("BP364", 108, PT_Y - 11.0, 90)
s.wire(108, PT_Y, 134, PT_Y)
s.wire(134, PT_Y, 134, YT)
s.wire(134, YT, t3b["g"][0], YT)

# Phase-shift ladder left of V3A: plate -> .02 -> .01 -> .01 -> grid
cl_t1, cr_t1 = s.series_h("C", "CT1", ".02u", 94, PT_Y)
s.wire(cr_t1, PT_Y, 108, PT_Y)
s.wire(80, PT_Y, cl_t1, PT_Y)
s.junction(80, PT_Y)

cl_t2, cr_t2 = s.series_h("C", "CT2", ".01u", 66, PT_Y)
s.wire(cr_t2, PT_Y, 80, PT_Y)
s.wire(52, PT_Y, cl_t2, PT_Y)
s.junction(52, PT_Y)

cl_t3, cr_t3 = s.series_h("C", "CT3", ".01u", 38, PT_Y)
s.wire(cr_t3, PT_Y, 52, PT_Y)
s.wire(24, PT_Y, cl_t3, PT_Y)
s.junction(24, PT_Y)

# Speed pot (3.5M-RA rheostat) + 100k to GND at node N1 (x=80)
# Layout page: CW (pin 1) on CT1/CT2 junction, CCW (pin 3) strapped to wiper (pin 2) -> 100k -> GND.
s.sym("POT", "VR7", "3.5M-RA", 80, PT_Y - 3.81, mirror="x", lx=6.0, ly=-8.0)
s.wire(85.08, PT_Y - 3.81, 85.08, PT_Y - 7.62)
s.wire(85.08, PT_Y - 7.62, 80, PT_Y - 7.62)
s.junction(80, PT_Y - 7.62)
s.sym("R", "RT3", "100k", 80, PT_Y - 11.43, lx=2.4, ly=0.0)
s.gnd(80, PT_Y - 15.24, 90)
s.text("Speed", 84, PT_Y - 17.5, 1.2)

# Tremolo pedal RCA jack (JPED) on middle node N2 (x=52): grounded sleeve,
# tip on N2 (closing external footswitch shorts N2 to ground to stop oscillation).
jped = s.jack("JPED", "tremolo pedal", 38, PT_Y - 14.0, mirror=True, lx=-14.0, ly=-7.5)
s.wire(jped["tip"][0], jped["tip"][1], 52, jped["tip"][1])
s.wire(52, jped["tip"][1], 52, PT_Y)
s.wire(jped["sleeve"][0], jped["sleeve"][1], 46, jped["sleeve"][1])
s.wire(46, jped["sleeve"][1], 46, jped["sleeve"][1] + 2.5)
s.gnd(46, jped["sleeve"][1] + 2.5)

# RT2 1M from middle node N2 (x=52) down to V3A cathode (clean wire crossing at y=YT)
s.wire(52, PT_Y, 52, YT + 11.0)
rl_t2, rr_t2 = s.series_h("R", "RT2", "1M", 76, YT + 11.0)
s.wire(52, YT + 11.0, rl_t2, YT + 11.0)
s.wire(rr_t2, YT + 11.0, 108, YT + 11.0)

# RT1 1M grid leak to GND at x=24, then to V3A grid
s.sym("R", "RT1", "1M", 24, PT_Y - 3.81, lx=-8.2, ly=0.0)
s.gnd(24, PT_Y - 7.62, 90)
s.wire(24, PT_Y, 24, YT)
s.wire(24, YT, t3a["g"][0], YT)

# V3A cathode: 4.7k || 25u/25V
s.wire(108, YT + 7.62, 108, YT + 11.0)
s.junction(108, YT + 11.0)
cathode_rc("RK3A", "4.7k", "CK3A", "25u 25V", 108, YT + 11.0)

# V3B cathode follower: plate -> BP364 (schematic page +364 V, layout page +365 V), cathode -> 470k to GND
s.wire(148, YT - 7.62, 148, YT - 12.0)
s.glabel("BP364", 148, YT - 12.0, 90)
s.wire(148, YT + 7.62, 148, YT + 11.0)
s.junction(148, YT + 11.0)
s.sym("R", "RK3B", "470k", 148, YT + 14.81, lx=-9.8, ly=0.0)
s.gnd(148, YT + 18.62)

# Tremolo output: 220k -> .1u -> Intensity 250k-A (-45V CCW end, wiper -> BIAS GRID & .05u 200V to GND)
rl_o, rr_o = s.series_h("R", "RT4", "220k", 164, YT + 11.0)
s.wire(148, YT + 11.0, rl_o, YT + 11.0)
cl_o, cr_o = s.series_h("C", "CT4", ".1u", 178, YT + 11.0)
s.wire(rr_o, YT + 11.0, cl_o, YT + 11.0)
s.wire(cr_o, YT + 11.0, 194, YT + 11.0)
s.sym("POT", "VR8", "250k-A", 194, YT + 14.81, lx=2.4, ly=-4.2)
s.wire(194, YT + 18.62, 194, YT + 23.0)
s.glabel("-45V", 194, YT + 23.0, 270)
s.wire(199.08, YT + 14.81, 212, YT + 14.81)
s.junction(212, YT + 14.81)
s.wire(212, YT + 14.81, 222, YT + 14.81)
s.glabel("BIAS GRID", 222, YT + 14.81, 0)
s.sym("C", "CT5", ".05u 200V", 212, YT + 18.62, lx=2.6, ly=0.0)
s.gnd(212, YT + 22.43)
s.text("Intensity", 186, YT + 5.5, 1.2)

# ============================ POWER SUPPLY (MAINS, T1, V7, L1) =======
YPW = 234
BY = YPW + 8
s.text("Power supply — TR1 125P6A (330-0-330 V AC), GZ34, TR2 125C3A choke (no standby switch)", 246, 208, 1.45)

pt = s.pt("T1", "125P6A", 296, YPW, lx=-6.35, ly=-12.5)
s.wire(pt["ht_a"][0], pt["ht_a"][1], pt["ht_a"][0] + 4, pt["ht_a"][1])
s.glabel("HT_A", pt["ht_a"][0] + 4, pt["ht_a"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], pt["ht_b"][0] + 4, pt["ht_b"][1])
s.glabel("HT_B", pt["ht_b"][0] + 4, pt["ht_b"][1], 0)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], pt["ht_ct"][0] + 4, pt["ht_ct"][1])
s.gnd(pt["ht_ct"][0] + 4, pt["ht_ct"][1])

# Mains side (H-FA both pages): AC switch SW1 in upper lead, 2 A fuse F1 in lower lead;
# two-position SPDT ground switch SW2 takes CGND (.05u 600V to chassis) to either mains
# lead on the cord side of SW1 and F1 (drawn resting on the upper lead as on the schematic page).
MY = YPW
s.glabel("MAINS A", 246, MY - 5.08, 180)
swl, swr = s.switch("SW1", "AC switch", 268, MY - 5.08, lx=-5.2, ly=-5.5)
s.wire(246, MY - 5.08, swl, MY - 5.08)
s.wire(swr, MY - 5.08, pt["pri1"][0], MY - 5.08)
s.glabel("MAINS B", 246, MY + 5.08, 180)
fl1, fr1 = s.fuse("F1", "2 A", 268, MY + 5.08, lx=-2.8, ly=4.5)
s.wire(246, MY + 5.08, fl1, MY + 5.08)
s.wire(fr1, MY + 5.08, pt["pri2"][0], MY + 5.08)

YG = MY + 24.0
s.gnd(256, YG)
cgl, cgr = s.series_h("C", "CGND", ".05u 600V", 264, YG)
s.wire(256, YG, cgl, YG)
s.sym("SWITCH", "SW2", "ground switch", 278, YG, lx=-3.2, ly=-6.0)
s.wire(cgr, YG, 272.92, YG)
s.junction(253, MY - 5.08)
s.wire(253, MY - 5.08, 253, YG - 10)
s.wire(253, YG - 10, 283.08, YG - 10)
s.wire(283.08, YG - 10, 283.08, YG)           # upper contact (made)
s.junction(249, MY + 5.08)
s.wire(249, MY + 5.08, 249, YG + 8)
s.wire(249, YG + 8, 283.08, YG + 8)
s.wire(283.08, YG + 8, 283.08, YG + 4)        # lower contact (open end)

# GZ34 full-wave rectifier (V7A/V7B)
s.glabel("HT_A", 334, YPW - 14, 90)
s.wire(334, YPW - 14, 334, YPW - 11.5)
s.diode_tube("V7A", "GZ34", 334, YPW - 3.88, lx=-11.8)
s.glabel("HT_B", 346, YPW - 14, 90)
s.wire(346, YPW - 14, 346, YPW - 11.5)
s.diode_tube("V7B", "GZ34", 346, YPW - 3.88, lx=5.8)
s.wire(334, YPW + 3.74, 334, BY)
s.wire(346, YPW + 3.74, 346, BY)
s.wire(334, BY, 374, BY)
s.junction(346, BY)

# Reservoir: BOTH parallel 16u 450V caps (CF1 & CF2) drawn separately -> BP365
s.junction(354, BY)
s.sym("C", "CF1", "16u 450V", 354, BY + 3.81, lx=-11.2, ly=0.0)
s.gnd(354, BY + 7.62)
s.junction(366, BY)
s.sym("C", "CF2", "16u 450V", 366, BY + 3.81, lx=2.4, ly=0.0)
s.gnd(366, BY + 7.62)
s.junction(374, BY)
s.wire(374, BY - 5.0, 374, BY)
s.glabel("BP365", 374, BY - 5.0, 90)

# Choke L1 (125C3A) -> BP364 (node A)
l_ch, r_ch = s.choke("L1", "125C3A", 390, BY, lx=-5.08, ly=-5.4)
s.wire(374, BY, l_ch, BY)
s.wire(r_ch, BY, 412, BY)
s.junction(404, BY)
s.wire(404, BY - 5.0, 404, BY)
s.glabel("BP364", 404, BY - 5.0, 90)
s.junction(408, BY)
s.sym("C", "CF3", "16u 450V", 408, BY + 3.81, lx=2.4, ly=0.0)
s.gnd(408, BY + 7.62)

# RD1 (10k 1W) -> BP310
rl_d1, rr_d1 = s.series_h("R", "RD1", "10k 1W", 422, BY)
s.wire(408, BY, rl_d1, BY)
s.wire(rr_d1, BY, 442, BY)
s.junction(436, BY)
s.wire(436, BY - 5.0, 436, BY)
s.glabel("BP310", 436, BY - 5.0, 90)
s.junction(440, BY)
s.sym("C", "CF4", "16u 450V", 440, BY + 3.81, lx=2.4, ly=0.0)
s.gnd(440, BY + 7.62)

# RD2 (10k 1W) -> BP275
rl_d2, rr_d2 = s.series_h("R", "RD2", "10k 1W", 454, BY)
s.wire(440, BY, rl_d2, BY)
s.wire(rr_d2, BY, 474, BY)
s.junction(468, BY)
s.wire(468, BY - 5.0, 468, BY)
s.glabel("BP275", 468, BY - 5.0, 90)
s.sym("C", "CF5", "16u 450V", 474, BY + 3.81, lx=2.4, ly=0.0)
s.gnd(474, BY + 7.62)

# ============================ BIAS SUPPLY & PILOT LAMP ===============
YBI = 280
s.text("Bias supply — 100 kΩ 5% off HT_A (GZ34 pin 4), diode (bar to RB1), 43 kΩ 5% || 25 µF 50 V (+ to GND): −45 V", 296, 268, 1.3)
s.glabel("HT_A", 304, YBI, 180)
rl_b1, rr_b1 = s.series_h("R", "RB1", "100k 5%", 320, YBI)
s.wire(304, YBI, rl_b1, YBI)
s.wire(rr_b1, YBI, 334.92, YBI)
# rot=180 puts cathode (bar, pin 2) LEFT facing RB1/HT_A, anode (pin 1) RIGHT facing -45V.
s.sym("DIODE_SS", "DB1", "diode", 340, YBI, lx=-3.4, ly=-5.4, rot=180, label_rot=0)
s.wire(345.08, YBI, 356, YBI)
s.junction(356, YBI)
s.sym("C", "CF6", "25u 50V", 356, YBI + 3.81, lx=-11.6, ly=0.0)
s.gnd(356, YBI + 7.62)
s.wire(356, YBI, 372, YBI)
s.junction(372, YBI)
s.sym("R", "RB2", "43k 5%", 372, YBI + 3.81, lx=2.4, ly=0.0)
s.gnd(372, YBI + 7.62)
s.wire(372, YBI, 386, YBI)
s.glabel("-45V", 386, YBI, 0)

# Pilot lamp PL1 across 6.3 V heater bus
s.glabel("HTR A", 436, YBI - 4, 90)
s.wire(436, YBI - 4, 436, YBI - 1.08)
s.lamp("PL1", "6.3 V", 436, YBI + 4)
s.wire(436, YBI + 9.08, 436, YBI + 12)
s.glabel("HTR B", 436, YBI + 12, 270)
s.text("6.3 V pilot light", 444, YBI + 4, 1.2)

s.write(OUT)
print(f"wrote {OUT}")
