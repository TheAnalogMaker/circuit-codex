#!/usr/bin/env python3
"""Generate amps/6g9b/schematic.kicad_sch from the stage-template library.

Values per the published Fender "Tremolux" Model 6G9-B drawing (C-FB, marked
P/B), both schematic and layout pages — see amps/6g9b/meta.yaml. Redrawn from
circuit facts, never a trace of a factory drawing.

Sheet layout:
  Top left      Normal channel (V1, 7025): switched input jacks, tapped-ladder
                tone stack (bare CW lug on Bass pot per layout), Volume, V1B
                with 0.001 µF plate shunt, 220 kΩ mixer to MIX.
  Mid left      Bright channel (V2, 7025): switched input jacks, tapped-ladder
                tone stack (bare CW lug on Bass pot per layout), Volume with
                47 pF bright cap, V2B, 220 kΩ mixer to MIX. Shared V1B/V2B
                cathode RC (node B: 820 Ω ‖ 25 µF) sits below.
  Top right     Long-tailed-pair phase inverter (V4, 12AX7) and fixed-bias
                push-pull 6L6GC output stage (V5/V6) into TR3 (125A6A) and
                SPKR / EXT. SPKR. jacks.
  Bottom left   Bias-vary tremolo (V3, 12AX7): phase-shift oscillator (V3A)
                direct-coupled to cathode follower (V3B), chassis-grounded
                tremolo pedal jack, 3.5 MΩ-RA Speed rheostat in series with
                100 kΩ to ground, 250 kΩ-L Intensity in the −36 V bias line.
  Bottom right  Mains side (AC switch, 2 A fuse, two-position ground switch
                with 0.05 µF · 600 V cap; no standby switch), power supply
                (TR1 68409, GZ34, two parallel 16 µF · 450 V reservoir caps,
                TR2 125C3A choke, 10 kΩ/10 kΩ droppers), fixed bias supply
                (100 kΩ · 5 %, diode, 33 kΩ · 5 %, 25 µF · 50 V with + to
                ground), and 6.3 V pilot lamp.

Rails: B+1 +365 V (reservoir · OT centre tap) · B+2 +364 V (node A,
post-choke: 6L6GC screens through 470 Ω · 1 W and tremolo bottle) · B+3
+310 V (phase inverter) · B+4 +275 V (preamp) · bias line −36 V.
Socket units follow the C-FB layout page (bottom view): pins 1/2/3 = unit 2,
pins 6/7/8 = unit 1.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "6g9b" / "schematic.kicad_sch"
s = Sch()


def cathode_rc(rref, rval, cref, cval, x, ytop, dx=8.0):
    """Cathode R ‖ C to ground with clear label offset."""
    s.sym("R", rref, rval, x, ytop + 3.81, lx=-9.8, ly=0.0)
    s.sym("C", cref, cval, x + dx, ytop + 3.81, lx=2.6, ly=0.0)
    s.wire(x, ytop, x + dx, ytop)
    s.wire(x, ytop + 7.62, x + dx, ytop + 7.62)
    s.gnd(x, ytop + 7.62)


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
        left, right = s.series_h("R", ref, "68k", 33, ty)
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


def draw_channel(
    y0,
    title,
    ch_short,
    j1, j2,
    r_j2, r_j1, r_leak,
    va_ref, vb_ref,
    rl_a, rk_a, ck_a,
    r_slope, c_treb, vr_treb, c_bleed, c_bass, c_mid, vr_bass, r_foot,
    vr_vol,
    rl_b, rm_ref,
    bright_cap=None,
    plate_shunt=None,
):
    """Draw one 7025 channel: switched inputs -> VxA -> tapped-ladder tone stack -> Vol -> VxB -> MIX."""
    s.text(title, 10, y0 - 30, 1.5)

    # --- Switched dual input jacks + VxA (pins 1-2-3 = unit 2 per C-FB layout) ---
    t_a = s.triode(va_ref, "7025", 58, y0, unit=2)
    input_pair(ch_short, y0, j1, j2, r_j1, r_j2, r_leak, t_a["g"][0])

    # --- VxA cathode: 1.5k ‖ 25 µF 25 V ---
    s.wire(58, y0 + 7.62, 58, y0 + 10.5)
    cathode_rc(rk_a, "1.5k", ck_a, "25u 25V", 58, y0 + 10.5)

    # --- VxA plate -> 100k -> B+4 (+275 V) ---
    s.plate_load(rl_a, "100k", t_a["p"], "B+4")
    p_a_y = y0 - 7.62 - 3.48

    # --- Tapped-ladder tone stack ---
    tb_y = p_a_y - 10.0         # treble cap branch
    a_y = p_a_y + 12.0          # slope foot node A
    c_y = a_y + 7.62            # bass rheostat foot node C
    vr_treb_cy = tb_y + 3.81
    tap_y = vr_treb_cy + 1.524

    s.junction(58, p_a_y)
    s.wire(58, p_a_y, 84, p_a_y)
    s.junction(84, p_a_y)
    s.wire(84, p_a_y, 84, tb_y)
    cl_t, cr_t = s.series_h("C", c_treb, "500p", 100, tb_y)
    s.wire(84, tb_y, cl_t, tb_y)

    s.sym("POT_TAP", vr_treb, "350k 70k TAP", 138, vr_treb_cy, lx=2.6, ly=-4.6)
    s.wire(cr_t, tb_y, 138, tb_y)

    # slope: IN -> RTN -> node A
    s.wire(84, p_a_y, 84, p_a_y + 2.19)
    s.sym("R", r_slope, "100k", 84, p_a_y + 6.0, lx=-9.8, ly=0.0)
    s.wire(84, p_a_y + 9.81, 84, a_y)
    s.wire(84, a_y, 92, a_y)
    s.junction(92, a_y)
    cl_b, cr_b = s.series_h("C", c_bass, ".1u", 104, a_y)
    s.wire(92, a_y, cl_b, a_y)
    s.wire(cr_b, a_y, 114, a_y)
    s.wire(114, a_y, 114, tap_y)
    s.wire(114, tap_y, 132.92, tap_y)

    # mid cap: node A -> node C
    s.sym("C", c_mid, ".05u", 92, a_y + 3.81, lx=-9.4, ly=0.0)

    # Bass pot, lug for lug as the C-FB layout wires it: wiper (pin 2) on the
    # Treble 70k tap node, cold end (pin 3) on the 6.8k foot, CW end (pin 1)
    # left bare (waived in sch_open_pins.yaml).
    vr_bass_cy = a_y + 3.81
    s.sym("POT", vr_bass, "250k-A", 120, vr_bass_cy, lx=2.6, ly=-2.0)
    s.wire(125.08, vr_bass_cy, 127.5, vr_bass_cy)
    s.wire(127.5, vr_bass_cy, 127.5, tap_y)
    s.junction(127.5, tap_y)
    s.wire(92, c_y, 120, c_y)
    s.junction(106, c_y)
    s.sym("R", r_foot, "6.8k", 106, c_y + 3.81, lx=2.6, ly=0.0)
    s.gnd(106, c_y + 7.62)

    # Treble cold lug (pin 3) -> .005u bleed -> ground
    s.wire(138, vr_treb_cy + 3.81, 138, p_a_y + 2.0)
    s.sym("C", c_bleed, ".005u", 138, p_a_y + 5.81, lx=2.6, ly=0.0)
    s.gnd(138, p_a_y + 9.62)

    # --- Volume pot + VxB recovery stage (pins 6-7-8 = unit 1 per C-FB layout) ---
    vol_x = 168.0
    vol_cy = vr_treb_cy + 3.81
    s.wire(143.08, vr_treb_cy, vol_x, vr_treb_cy)
    s.sym("POT", vr_vol, "1M-A", vol_x, vol_cy, lx=2.8, ly=-4.6)
    s.wire(vol_x, vol_cy + 3.81, vol_x, vol_cy + 7.5)
    s.gnd(vol_x, vol_cy + 7.5)

    t_b = s.triode(vb_ref, "7025", 194, y0, unit=1)
    gx_b = t_b["g"][0]
    s.wire(vol_x + 5.08, vol_cy, gx_b - 4.0, vol_cy)
    s.wire(gx_b - 4.0, vol_cy, gx_b - 4.0, y0)
    s.wire(gx_b - 4.0, y0, gx_b, y0)

    if bright_cap:
        cb_ref, cb_val = bright_cap
        s.junction(vol_x, vr_treb_cy)
        s.wire(vol_x, vr_treb_cy, vol_x, vr_treb_cy - 6.0)
        cl_c, cr_c = s.series_h("C", cb_ref, cb_val, vol_x + 6.0, vr_treb_cy - 6.0)
        s.wire(vol_x, vr_treb_cy - 6.0, cl_c, vr_treb_cy - 6.0)
        s.wire(cr_c, vr_treb_cy - 6.0, vol_x + 12.0, vr_treb_cy - 6.0)
        s.wire(vol_x + 12.0, vr_treb_cy - 6.0, vol_x + 12.0, vol_cy)
        s.junction(vol_x + 12.0, vol_cy)

    # Shared cathode node B (V1B + V2B)
    s.wire(194, y0 + 7.62, 194, y0 + 11.5)
    s.glabel("KB", 194, y0 + 11.5, 270)

    # VxB plate load -> B+4 (+275 V)
    s.plate_load(rl_b, "100k", t_b["p"], "B+4")
    p_b_y = y0 - 7.62 - 3.48

    if plate_shunt:
        cs_ref, cs_val = plate_shunt
        s.junction(194, p_b_y)
        s.wire(194, p_b_y, 204, p_b_y)
        s.sym("C", cs_ref, cs_val, 204, p_b_y - 3.81, lx=2.6, ly=0.0)
        s.wire(204, p_b_y - 7.62, 194, p_b_y - 7.62)
        s.junction(194, p_b_y - 7.62)
        s.junction(204, p_b_y)
        s.wire(204, p_b_y, 208, p_b_y)
        ml, mr = s.series_h("R", rm_ref, "220k", 216, p_b_y)
        s.wire(208, p_b_y, ml, p_b_y)
    else:
        s.junction(194, p_b_y)
        s.wire(194, p_b_y, 208, p_b_y)
        ml, mr = s.series_h("R", rm_ref, "220k", 216, p_b_y)
        s.wire(208, p_b_y, ml, p_b_y)

    s.wire(mr, p_b_y, mr + 5, p_b_y)
    s.glabel("MIX", mr + 5, p_b_y, 0)


# ============================ TITLE NOTES ====================================
s.note('Fender "Tremolux" Model 6G9-B (drawing code C-FB, marked P/B) · Rails: B+1 +365 V (reservoir · OT centre tap) · B+2 +364 V (node A, post-choke: 6L6GC screens and tremolo) · B+3 +310 V (phase inverter) · B+4 +275 V (preamp) · bias line −36 V. No standby switch.')
s.note('Schematic vs. layout: RNFB is drawn 100 kΩ (schematic page); the layout page prints 56 kΩ. The layout page alone prints 117 V AC mains, 330 V AC per side on the HT secondary (second figure unclear, possibly 350) and +363 V on the 6L6GC screen pins, plus the bare CW lugs on both Bass pots and the Speed wiper strap.')
s.note('Omitted: the 5 V and 6.3 V heater windings, tube filaments and the two parallel speakers on JSPK (size and impedance not printed). Jacks are drawn with nothing plugged in. V3 is drawn; its DC operating point is excluded from the netlist.')

# ============================ NORMAL CHANNEL (V1) ============================
draw_channel(
    y0=58,
    title="Normal channel (V1 · 7025) — 0.001 µF shunt across V1B plate load, no bright cap",
    ch_short="Norm.",
    j1="JN1", j2="JN2",
    r_j2="R1n", r_j1="R2n", r_leak="RG1",
    va_ref="V1A", vb_ref="V1B",
    rl_a="RL1A", rk_a="RK1A", ck_a="CK1A",
    r_slope="RTN1", c_treb="CTN1", vr_treb="VR1", c_bleed="CTN2",
    c_bass="CTN3", c_mid="CTN4", vr_bass="VR2", r_foot="RTN2",
    vr_vol="VR3",
    rl_b="RL1B", rm_ref="RM1",
    plate_shunt=("CL1B", ".001u"),
)

# ============================ BRIGHT CHANNEL (V2) ============================
draw_channel(
    y0=130,
    title="Bright channel (V2 · 7025) — 47 pF bright cap across Volume pot",
    ch_short="Brt.",
    j1="JB1", j2="JB2",
    r_j2="R3n", r_j1="R4n", r_leak="RG2",
    va_ref="V2A", vb_ref="V2B",
    rl_a="RL2A", rk_a="RK2A", ck_a="CK2A",
    r_slope="RTN3", c_treb="CTN5", vr_treb="VR4", c_bleed="CTN6",
    c_bass="CTN7", c_mid="CTN8", vr_bass="VR5", r_foot="RTN4",
    vr_vol="VR6",
    rl_b="RL2B", rm_ref="RM2",
    bright_cap=("CB1", "47p"),
)

# --- Shared V1B/V2B cathode RC (node B) ---
s.glabel("KB", 204, 154, 90)
s.wire(204, 154, 204, 157)
cathode_rc("RKB", "820", "CKB", "25u 25V", 204, 157)
s.text("Node B · V1B/V2B", 220, 160, 1.3)

# ============================ PHASE INVERTER (V4, LTP) =======================
XPI = 306
YPH = 84
YPB = 124
JY = 104
s.text("Long-tailed-pair phase inverter (V4 · 12AX7)", 240, 38, 1.5)

s.glabel("MIX", 240, YPH, 180)
cl1, cr1 = s.series_h("C", "C1", ".001u", 258, YPH)
s.wire(240, YPH, cl1, YPH)
s.wire(cr1, YPH, XPI - 7.62, YPH)

t4a = s.triode("V4A", "12AX7", XPI, YPH, unit=2)
t4b = s.triode("V4B", "12AX7", XPI, YPB, unit=1)
s.plate_load("RLA", "82k 5%", t4a["p"], "B+3")
s.plate_load("RLB", "100k 5%", t4b["p"], "B+3")

# Joined cathodes -> RTAIL 820 -> JPI
s.wire(XPI, YPH + 7.62, XPI, YPH + 10)
s.wire(XPI, YPH + 10, XPI - 8, YPH + 10)
s.wire(XPI, YPB + 7.62, XPI - 14, YPB + 7.62)
s.wire(XPI - 14, YPB + 7.62, XPI - 14, YPB - 10)
s.wire(XPI - 14, YPB - 10, XPI - 8, YPB - 10)
s.wire(XPI - 8, YPH + 10, XPI - 8, YPB - 10)
s.junction(XPI - 8, JY)
tl, tr = s.series_h("R", "RTAIL", "820", XPI - 14, JY)
s.wire(XPI - 8, JY, tr, JY)
s.wire(XPI - 22, JY, tl, JY)
s.junction(XPI - 22, JY)

# JPI -> RT2 6.8k -> NFB -> RPF 4.7k -> GND; RNFB 100k from SPKR
tl, tr = s.series_h("R", "RT2", "6.8k", XPI - 31, JY)
s.wire(tr, JY, XPI - 22, JY)
s.wire(tl, JY, XPI - 40, JY)
s.junction(XPI - 40, JY)
s.sym("R", "RPF", "4.7k", XPI - 40, JY + 3.81, lx=2.8, ly=1.8)
s.gnd(XPI - 40, JY + 7.62)
nl, nr = s.series_h("R", "RNFB", "100k", XPI - 54, JY)
s.wire(nr, JY, XPI - 40, JY)
s.wire(XPI - 66, JY, nl, JY)
s.glabel("SPKR", XPI - 66, JY, 180)

# Hot grid leak RGA 1M (JPI -> V4A grid)
s.sym("R", "RGA", "1M", XPI - 22, JY - 8.5, lx=-9.2, ly=0.0)
s.wire(XPI - 22, JY - 4.69, XPI - 22, JY)
s.wire(XPI - 22, JY - 12.31, XPI - 22, YPH)
s.junction(XPI - 22, YPH)

# Cold grid leak RGB 1M (JPI -> V4B grid)
s.sym("R", "RGB", "1M", XPI - 26, JY + 8.5, lx=2.8, ly=0.0)
s.wire(XPI - 26, JY + 4.69, XPI - 26, JY)
s.junction(XPI - 26, JY)
s.wire(XPI - 26, JY + 12.31, XPI - 26, YPB)
s.wire(XPI - 26, YPB, XPI - 7.62, YPB)
s.junction(XPI - 26, YPB)

# Feedback/bypass cap C2 .1u 200V (NFB -> V4B cold grid)
s.wire(XPI - 40, JY, XPI - 45, JY)
s.wire(XPI - 45, JY, XPI - 45, YPB)
cl2, cr2 = s.series_h("C", "C2", ".1u 200V", XPI - 36, YPB)
s.wire(XPI - 45, YPB, cl2, YPB)
s.wire(cr2, YPB, XPI - 26, YPB)

# ============================ OUTPUT STAGE (V5/V6, 6L6GC) ====================
teeA = YPH - 7.62 - 3.48
teeC = YPB - 7.62 - 3.48
s.junction(XPI, teeA)
s.wire(XPI, teeA, 322, teeA)
s.junction(XPI, teeC)
s.wire(XPI, teeC, 322, teeC)

# 100 pF damping cap across PI plates
s.junction(318, teeA)
s.junction(318, teeC)
s.wire(318, teeA, 318, 89.09)
s.sym("C", "C3", "100p", 318, 92.9, lx=2.6, ly=0.0)
s.wire(318, 96.71, 318, teeC)

cl4, cr4 = s.series_h("C", "C4", ".1u", 334, teeA)
s.wire(322, teeA, cl4, teeA)
s.wire(cr4, teeA, 346, teeA)
s.wire(346, teeA, 346, 68)

cl5, cr5 = s.series_h("C", "C5", ".1u", 334, teeC)
s.wire(322, teeC, cl5, teeC)
s.wire(cr5, teeC, 346, teeC)
s.wire(346, teeC, 346, 134)

XO = 376
s.text("Output pair (6L6GC · fixed bias, no grid stoppers)", 344, 38, 1.5)
for gy, vref, glref, rsref in [(68, "V5", "RG5", "RS5"), (134, "V6", "RG6", "RS6")]:
    s.wire(346, gy, XO - 7.62, gy)
    p = s.pentode(vref, "6L6GC", XO, gy)
    s.junction(352, gy)
    s.sym("R", glref, "220k 5%", 352, gy + 3.81, lx=-11.2, ly=0.0)
    s.wire(352, gy + 7.62, 352, gy + 10.5)
    s.glabel("BIAS GRID", 352, gy + 10.5, 270)
    s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 4, p["g2"][1])
    sl, sr = s.series_h("R", rsref, "470 1W", p["g2"][0] + 9, p["g2"][1])
    s.wire(p["g2"][0] + 4, p["g2"][1], sl, p["g2"][1])
    s.wire(sr, p["g2"][1], sr + 4, p["g2"][1])
    s.glabel("B+2", sr + 4, p["g2"][1], 0)
    s.gnd(XO, p["k"][1])

# Output transformer TR3 (125A6A) + main switched speaker jack + ext. speaker jack
s.sym("OT_PP", "T2", "125A6A", 416, 101, lx=-6.35, ly=-14.5)
s.wire(XO, 68 - 0.635 - 7.62, XO, 56)
s.wire(XO, 56, 407.11, 56)
s.wire(407.11, 56, 407.11, 95.92)
s.wire(XO, 134 - 0.635 - 7.62, XO, 122)
s.wire(XO, 122, 403, 122)
s.wire(403, 122, 403, 106.08)
s.wire(403, 106.08, 407.11, 106.08)
s.wire(407.11, 101, 396, 101)
s.glabel("B+1", 396, 101, 180)

# Secondary hot -> SPKR feedback tap + JSPK (switched) + JEXT (parallel)
s.wire(424.89, 98.46, 434, 98.46)
s.junction(434, 98.46)
s.wire(434, 98.46, 434, 92)
s.glabel("SPKR", 434, 92, 90)
s.wire(424.89, 103.54, 431, 103.54)
s.gnd(431, 103.54, 270)

jspk = s.jack_sw("JSPK", "speaker", 450, 101, lx=3.8, ly=-2.5)
jext = s.jack("JEXT", "ext. speaker", 450, 115, lx=3.8, ly=-2.5)
s.wire(434, 98.46, jspk["tip"][0], 98.46)
s.junction(438, 98.46)
s.wire(438, 98.46, 438, 112.46)
s.wire(438, 112.46, jext["tip"][0], 112.46)
s.wire(jspk["sleeve"][0], 103.54, 442, 103.54)
s.gnd(442, 103.54, 270)
s.wire(jspk["norm"][0], 101, 442, 101)
s.wire(442, 101, 442, 103.54)
s.junction(442, 103.54)
s.wire(jext["sleeve"][0], 117.54, 442, 117.54)
s.gnd(442, 117.54, 270)

# ============================ TREMOLO (V3, 12AX7) ============================
YT = 228
PT_ = YT - 11.1
s.text("Bias-vary tremolo (V3 · 12AX7) — oscillator direct-coupled to cathode follower; excluded from DC netlist",
       10, 180, 1.5)

t3a = s.triode("V3A", "12AX7", 108, YT, unit=2)
s.wire(108, YT - 7.62, 108, PT_)
s.sym("R", "RL3", "470k", 108, PT_ - 3.81, lx=2.6, ly=0.0)
s.wire(108, PT_ - 7.62, 108, PT_ - 10.5)
s.glabel("B+2", 108, PT_ - 10.5, 90)
s.junction(108, PT_)

# Phase-shift ladder: plate -> C6 (.02u) -> N_OSC1 -> C7 (.01u) -> N_OSC2 -> C8 (.01u) -> V3A grid
cl6, cr6 = s.series_h("C", "C6", ".02u", 94, PT_)
s.wire(cr6, PT_, 108, PT_)
s.wire(80, PT_, cl6, PT_)
s.junction(80, PT_)

cl7, cr7 = s.series_h("C", "C7", ".01u", 64, PT_)
s.wire(cr7, PT_, 80, PT_)
s.wire(50, PT_, cl7, PT_)
s.junction(50, PT_)

cl8, cr8 = s.series_h("C", "C8", ".01u", 36, PT_)
s.wire(cr8, PT_, 50, PT_)
s.wire(24, PT_, cl8, PT_)

# Speed pot 3.5M-RA (rheostat: pin 1 CW to N_OSC1, pin 2 wiper strapped to
# pin 3 CCW) in SERIES with R9 100k to ground (both C-FB pages).
s.sym("POT", "VR7", "3.5M-RA", 80, PT_ - 7.0, rot=180, lx=2.8, ly=-2.4)
s.wire(80, PT_, 80, PT_ - 3.19)
s.wire(74.92, PT_ - 7.0, 72.0, PT_ - 7.0)
s.wire(72.0, PT_ - 7.0, 72.0, PT_ - 10.81)
s.wire(72.0, PT_ - 10.81, 80, PT_ - 10.81)
s.junction(80, PT_ - 10.81)
s.wire(80, PT_ - 10.81, 80, PT_ - 15.0)
l9, r9 = s.series_h("R", "R9", "100k", 88, PT_ - 15.0)
s.wire(80, PT_ - 15.0, l9, PT_ - 15.0)
s.wire(r9, PT_ - 15.0, 96, PT_ - 15.0)
s.gnd(96, PT_ - 15.0, 0)
s.text("Speed", 62, PT_ - 17.5, 1.25)

# Tremolo pedal phono jack on N_OSC2 (centre contact to C7/C8/R8 node, shell grounded)
jped = s.jack("JPED", "tremolo pedal", 60, PT_ - 14.0, lx=3.0, ly=-6.4)
s.wire(50, PT_, 50, jped["tip"][1])
s.wire(50, jped["tip"][1], jped["tip"][0], jped["tip"][1])
s.wire(jped["sleeve"][0], jped["sleeve"][1], 53, jped["sleeve"][1])
s.gnd(53, jped["sleeve"][1], 270)

# Middle node N_OSC2: R8 1M down to V3A cathode (above grid wire y=YT, bare wire crosses grid wire)
s.sym("R", "R8", "1M", 50, PT_ + 3.81, lx=-8.2, ly=0.0)
s.wire(50, PT_ + 7.62, 50, YT + 11)
s.wire(50, YT + 11, 108, YT + 11)

# Grid node: C8 -> V3A grid, with R7 1M leak to ground
s.wire(24, PT_, 24, YT)
s.junction(24, YT)
s.wire(24, YT, t3a["g"][0], YT)
s.sym("R", "R7", "1M", 24, YT + 3.81, lx=-8.2, ly=0.0)
s.gnd(24, YT + 7.62)

# V3A cathode: 4.7k ‖ 25 µF 25 V
s.wire(108, YT + 7.62, 108, YT + 11)
s.junction(108, YT + 11)
cathode_rc("RK3", "4.7k", "CK3", "25u 25V", 108, YT + 11)

# V3A plate direct-coupled -> V3B cathode-follower grid (pins 6-7-8 = unit 1)
s.wire(108, PT_, 128, PT_)
s.wire(128, PT_, 128, YT)
t3b = s.triode("V3B", "12AX7", 148, YT, unit=1)
s.wire(128, YT, t3b["g"][0], YT)
s.wire(148, YT - 7.62, 148, 208)
s.glabel("B+2", 148, 208, 90)
s.wire(148, YT + 7.62, 148, YT + 11)
s.junction(148, YT + 11)
s.sym("R", "RK4", "470k", 148, YT + 14.81, lx=-9.8, ly=0.0)
s.gnd(148, YT + 18.62)

# Follower output -> 220k -> .1u -> Intensity (250k-L: pin 1 = -36V CCW,
# pin 3 = tremolo CW, pin 2 wiper = BIAS GRID + C10 .05u 200V to GND)
s.wire(148, YT + 11, 158, YT + 11)
s.wire(158, YT + 11, 158, YT + 22)
l10, r10 = s.series_h("R", "R10", "220k", 166, YT + 22)
s.wire(158, YT + 22, l10, YT + 22)
cl9, cr9 = s.series_h("C", "C9", ".1u", 178, YT + 22)
s.wire(r10, YT + 22, cl9, YT + 22)
s.wire(cr9, YT + 22, 190, YT + 22)

s.sym("POT", "VR8", "250k-L", 190, YT + 18.19, lx=-13.8, ly=2.8)
s.wire(190, YT + 14.38, 190, YT + 11.5)
s.glabel("-36V", 190, YT + 11.5, 90)
s.wire(195.08, YT + 18.19, 203, YT + 18.19)
s.junction(203, YT + 18.19)
s.wire(203, YT + 18.19, 209, YT + 18.19)
s.glabel("BIAS GRID", 209, YT + 18.19, 0)
s.sym("C", "C10", ".05u 200V", 203, YT + 22, lx=2.8, ly=-2.4)
s.gnd(203, YT + 25.81)
s.text("Intensity", 178, YT + 14, 1.25)

# ============================ POWER SUPPLY + MAINS ===========================
YPW = 206
BY = YPW + 6
s.text("Power supply — TR1 68409 (330-0-330 V AC), GZ34 (no standby switch), TR2 125C3A choke, 5× 16 µF · 450 V",
       226, 180, 1.5)

pt = s.pt("T1", "68409", 282, YPW, lx=-6.35, ly=-12.5)

# Mains side (both C-FB pages): AC switch in one lead, 2 A fuse in the other,
# two-position SPDT ground switch taking .05-600 to either lead on cord side.
MY = YPW
s.glabel("MAINS A", 228, MY - 5.08, 180)
swl, swr = s.switch("SW1", "AC switch", 252, MY - 5.08, lx=-5.2, ly=-5.5)
s.wire(228, MY - 5.08, swl, MY - 5.08)
s.wire(swr, MY - 5.08, pt["pri1"][0], MY - 5.08)

s.glabel("MAINS B", 228, MY + 5.08, 180)
fl1, fr1 = s.fuse("F1", "2 A", 252, MY + 5.08, lx=-2.8, ly=4.5)
s.wire(228, MY + 5.08, fl1, MY + 5.08)
s.wire(fr1, MY + 5.08, pt["pri2"][0], MY + 5.08)

YG = MY + 26.0
s.gnd(238, YG)
cgl, cgr = s.series_h("C", "CGND", ".05u 600V", 246, YG)
s.wire(238, YG, cgl, YG)
s.sym("SWITCH", "SW2", "ground switch", 258, YG, lx=-3.2, ly=-6.0)
s.wire(cgr, YG, 252.92, YG)
s.junction(236, MY - 5.08)
s.wire(236, MY - 5.08, 236, YG - 11)
s.wire(236, YG - 11, 263.08, YG - 11)
s.wire(263.08, YG - 11, 263.08, YG)            # upper throw: made
s.junction(232, MY + 5.08)
s.wire(232, MY + 5.08, 232, YG + 8)
s.wire(232, YG + 8, 263.08, YG + 8)
s.wire(263.08, YG + 8, 263.08, YG + 4)         # lower throw: open contact

s.wire(pt["ht_a"][0], pt["ht_a"][1], pt["ht_a"][0] + 5, pt["ht_a"][1])
s.glabel("HT_A", pt["ht_a"][0] + 5, pt["ht_a"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], pt["ht_b"][0] + 5, pt["ht_b"][1])
s.glabel("HT_B", pt["ht_b"][0] + 5, pt["ht_b"][1], 0)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], pt["ht_ct"][0] + 5, pt["ht_ct"][1])
s.gnd(pt["ht_ct"][0] + 5, pt["ht_ct"][1], 0)

s.glabel("HT_A", 314, YPW - 14, 90)
s.wire(314, YPW - 14, 314, YPW - 11.5)
s.diode_tube("V7A", "GZ34", 314, YPW - 3.88, lx=-11.8, unit=1)
s.glabel("HT_B", 326, YPW - 14, 90)
s.wire(326, YPW - 14, 326, YPW - 11.5)
s.diode_tube("V7B", "GZ34", 326, YPW - 3.88, lx=6.0, unit=2)
s.wire(314, YPW + 3.74, 314, BY)
s.wire(326, YPW + 3.74, 326, BY)
s.wire(314, BY, 358, BY)
s.junction(326, BY)

# Two parallel 16 µF · 450 V reservoir caps at B+1 (+365 V) — drawn separately
s.junction(336, BY)
s.sym("C", "C15", "16u 450V", 336, BY + 3.81, lx=-10.2, ly=0.0)
s.gnd(336, BY + 7.62)
s.junction(352, BY)
s.sym("C", "C16", "16u 450V", 352, BY + 3.81, lx=2.2, ly=0.0)
s.gnd(352, BY + 7.62)
s.junction(358, BY)
s.wire(358, BY - 4.0, 358, BY)
s.glabel("B+1", 358, BY - 4.0, 90)

# Choke TR2 (125C3A) -> node A (B+2, +364 V)
lch, rch = s.choke("L1", "125C3A", 374, BY)
s.wire(358, BY, lch, BY)
s.wire(rch, BY, 396, BY)
s.junction(390, BY)
s.sym("C", "C17", "16u 450V", 390, BY + 3.81, lx=2.2, ly=0.0)
s.gnd(390, BY + 7.62)
s.junction(396, BY)
s.wire(396, BY - 4.0, 396, BY)
s.glabel("B+2", 396, BY - 4.0, 90)

# RD1 10k 1W -> B+3 (+310 V)
l_d1, r_d1 = s.series_h("R", "RD1", "10k 1W", 408, BY)
s.wire(396, BY, l_d1, BY)
s.wire(r_d1, BY, 426, BY)
s.junction(420, BY)
s.sym("C", "C18", "16u 450V", 420, BY + 3.81, lx=2.2, ly=0.0)
s.gnd(420, BY + 7.62)
s.junction(426, BY)
s.wire(426, BY - 4.0, 426, BY)
s.glabel("B+3", 426, BY - 4.0, 90)

# RD2 10k 1W -> B+4 (+275 V)
l_d2, r_d2 = s.series_h("R", "RD2", "10k 1W", 438, BY)
s.wire(426, BY, l_d2, BY)
s.wire(r_d2, BY, 456, BY)
s.junction(450, BY)
s.sym("C", "C19", "16u 450V", 450, BY + 3.81, lx=2.2, ly=0.0)
s.gnd(450, BY + 7.62)
s.wire(456, BY - 4.0, 456, BY)
s.glabel("B+4", 456, BY - 4.0, 90)

# ============================ BIAS SUPPLY + PILOT LAMP =======================
YBI = 258
s.text("Bias supply — 100 kΩ · 5 % off HT leg, diode (+ toward AC), 33 kΩ · 5 %, 25 µF · 50 V (+ to ground)",
       284, 246, 1.35)
s.glabel("HT_A", 288, YBI, 180)
l_b1, r_b1 = s.series_h("R", "RB1", "100k 5%", 302, YBI)
s.wire(288, YBI, l_b1, YBI)
s.wire(r_b1, YBI, 312.92, YBI)
s.sym("DIODE_SS", "D1", "diode", 318, YBI, lx=-3.4, ly=-5.6, rot=180, label_rot=0)
s.wire(323.08, YBI, 334, YBI)
s.junction(334, YBI)
s.sym("C", "C20", "25u 50V", 334, YBI + 3.81, lx=-10.2, ly=0.0)
s.gnd(334, YBI + 7.62)
s.wire(334, YBI, 350, YBI)
s.junction(350, YBI)
s.sym("R", "RB2", "33k 5%", 350, YBI + 3.81, lx=2.6, ly=0.0)
s.gnd(350, YBI + 7.62)
s.wire(350, YBI, 362, YBI)
s.glabel("-36V", 362, YBI, 0)

# Pilot lamp across the 6.3 V centre-tapped heater winding (layout page)
lp = s.lamp("PL1", "6.3 V", 418, YBI)
s.wire(lp["hi"][0], lp["hi"][1], lp["hi"][0], YBI - 8)
s.glabel("HTR A", lp["hi"][0], YBI - 8, 90)
s.wire(lp["lo"][0], lp["lo"][1], lp["lo"][0], YBI + 8)
s.glabel("HTR B", lp["lo"][0], YBI + 8, 270)
s.text("6.3 V heaters (CT gnd)", 428, YBI + 5, 1.2)

s.write(OUT)
print(f"wrote {OUT}")
