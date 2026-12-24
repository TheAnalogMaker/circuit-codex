#!/usr/bin/env python3
"""Generate amps/6g9b/schematic.kicad_sch from the stage-template library.

Values per the published Fender "Tremolux" Model 6G9-B drawing (C-FB), both
pages — see amps/6g9b/meta.yaml. Redrawn from circuit facts, never a trace of
a factory drawing.

Sheet layout:
  Top left      Normal channel (V1, 7025): input, tapped-ladder tone stack,
                volume, V1B with 0.001 µF plate shunt, 220 kΩ mixer to MIX.
  Mid left      Bright channel (V2, 7025): input, tapped-ladder tone stack,
                volume with 47 pF bright cap, V2B, 220 kΩ mixer to MIX.
                Shared V1B/V2B cathode RC (node B: 820 Ω ‖ 25 µF) sits below.
  Top right     Long-tailed-pair phase inverter (V4, 12AX7) and fixed-bias
                push-pull 6L6GC output stage (V5/V6) into TR3 (125A6A).
  Bottom left   Bias-vary tremolo (V3, 12AX7): phase-shift oscillator (V3A)
                direct-coupled to cathode follower (V3B), 3.5 MΩ-RA Speed,
                250 kΩ-L Intensity in the −36 V bias line.
  Bottom right  Power supply (TR1 68409, GZ34, 5× 16 µF · 450 V, TR2 125C3A,
                10 kΩ/10 kΩ droppers) and fixed bias supply (100 kΩ · 5 %,
                diode, 33 kΩ · 5 %, 25 µF · 50 V with + to ground).

Rails: B+1 +365 V (reservoir · OT centre tap) · B+2 +364 V (node A,
post-choke: 6L6GC screens through 470 Ω · 1 W and tremolo bottle) · B+3
+310 V (phase inverter) · B+4 +275 V (preamp) · bias line −36 V.
Socket units follow the C-FB layout page (bottom view): pins 1/2/3 = unit 2,
pins 6/7/8 = unit 1.

Heaters, pilot lamp, mains switch, ground switch, 0.05 µF mains cap, 2 A fuse
and tremolo footswitch jack are omitted here (annotation layer).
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


def draw_channel(
    y0,
    title,
    j2, j1,
    r_j2, r_j1, r_leak,
    va_ref, vb_ref,
    rl_a, rk_a, ck_a,
    r_slope, c_treb, vr_treb, c_bleed, c_bass, c_mid, vr_bass, r_foot,
    vr_vol,
    rl_b, rm_ref,
    bright_cap=None,
    plate_shunt=None,
):
    """Draw one 7025 channel: inputs -> VxA -> tapped-ladder tone stack -> Vol -> VxB -> MIX."""
    s.text(title, 10, y0 - 30, 1.5)

    # --- Dual input jacks: 68k stoppers, 1M leak on jack-1 tip ---
    t_a = s.triode(va_ref, "7025", 50, y0, unit=2)
    gx = t_a["g"][0]
    gb_x = gx - 4.0

    s.glabel(j2, 14, y0 - 4, 180)
    s.wire(14, y0 - 4, 21, y0 - 4)
    hl, hr = s.series_h("R", r_j2, "68k", 26, y0 - 4)
    s.wire(21, y0 - 4, hl, y0 - 4)
    s.wire(hr, y0 - 4, gb_x, y0 - 4)
    s.wire(gb_x, y0 - 4, gb_x, y0)

    s.glabel(j1, 14, y0 + 5, 180)
    s.wire(14, y0 + 5, 21, y0 + 5)
    ll, lr = s.series_h("R", r_j1, "68k", 26, y0 + 5)
    s.wire(21, y0 + 5, ll, y0 + 5)
    s.wire(lr, y0 + 5, gb_x, y0 + 5)
    s.wire(gb_x, y0 + 5, gb_x, y0)

    s.junction(gb_x, y0)
    s.wire(gb_x, y0, gx, y0)

    s.junction(18, y0 + 5)
    s.sym("R", r_leak, "1M", 18, y0 + 5 + 3.81, lx=-8.6, ly=0.0)
    s.gnd(18, y0 + 5 + 7.62)

    # --- VxA cathode: 1.5k ‖ 25 µF ---
    s.wire(50, y0 + 7.62, 50, y0 + 10.5)
    cathode_rc(rk_a, "1.5k", ck_a, "25u", 50, y0 + 10.5)

    # --- VxA plate -> 100k -> B+4 (+275 V) ---
    s.plate_load(rl_a, "100k", t_a["p"], "B+4")
    p_a_y = y0 - 7.62 - 3.48

    # --- Tapped-ladder tone stack ---
    tb_y = p_a_y - 10.0         # treble cap branch
    a_y = p_a_y + 12.0          # slope foot node A
    c_y = a_y + 7.62            # bass rheostat foot node C
    vr_treb_cy = tb_y + 3.81
    tap_y = vr_treb_cy + 1.524

    s.junction(50, p_a_y)
    s.wire(50, p_a_y, 76, p_a_y)
    s.junction(76, p_a_y)
    s.wire(76, p_a_y, 76, tb_y)
    cl_t, cr_t = s.series_h("C", c_treb, "500p", 90, tb_y)
    s.wire(76, tb_y, cl_t, tb_y)

    s.sym("POT_TAP", vr_treb, "350k 70k TAP", 128, vr_treb_cy, lx=2.6, ly=-4.6)
    s.wire(cr_t, tb_y, 128, tb_y)

    # slope: IN -> RTN -> node A
    s.wire(76, p_a_y, 76, p_a_y + 2.19)
    s.sym("R", r_slope, "100k", 76, p_a_y + 6.0, lx=-9.8, ly=0.0)
    s.wire(76, p_a_y + 9.81, 76, a_y)
    s.wire(76, a_y, 84, a_y)
    s.junction(84, a_y)
    cl_b, cr_b = s.series_h("C", c_bass, ".1u", 97, a_y)
    s.wire(84, a_y, cl_b, a_y)
    s.wire(cr_b, a_y, 110, a_y)
    s.junction(106, a_y)
    s.wire(106, a_y, 106, tap_y)
    s.wire(106, tap_y, 122.92, tap_y)

    # mid cap: node A -> node C
    s.sym("C", c_mid, ".05u", 84, a_y + 3.81, lx=-9.4, ly=0.0)

    # Bass rheostat: pin 1 on node B (a_y), pin 3 on node C (c_y), wiper strapped to pin 3
    vr_bass_cy = a_y + 3.81
    s.sym("POT", vr_bass, "250k-A", 110, vr_bass_cy, lx=2.8, ly=-2.0)
    s.wire(115.08, vr_bass_cy, 117.5, vr_bass_cy)
    s.wire(117.5, vr_bass_cy, 117.5, c_y)
    s.wire(117.5, c_y, 110, c_y)
    s.junction(110, c_y)
    s.wire(84, c_y, 110, c_y)
    s.junction(97, c_y)
    s.sym("R", r_foot, "6.8k", 97, c_y + 3.81, lx=2.6, ly=0.0)
    s.gnd(97, c_y + 7.62)

    # Treble cold lug (pin 3) -> .005u bleed -> ground
    s.wire(128, vr_treb_cy + 3.81, 128, p_a_y + 2.0)
    s.sym("C", c_bleed, ".005u", 128, p_a_y + 5.81, lx=2.6, ly=0.0)
    s.gnd(128, p_a_y + 9.62)

    # --- Volume pot + VxB recovery stage ---
    vol_x = 158.0
    vol_cy = vr_treb_cy + 3.81
    s.wire(133.08, vr_treb_cy, vol_x, vr_treb_cy)
    s.sym("POT", vr_vol, "1M-A", vol_x, vol_cy, lx=2.8, ly=-4.6)
    s.wire(vol_x, vol_cy + 3.81, vol_x, vol_cy + 7.5)
    s.gnd(vol_x, vol_cy + 7.5)

    t_b = s.triode(vb_ref, "7025", 184, y0, unit=1)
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
    s.wire(184, y0 + 7.62, 184, y0 + 11.5)
    s.glabel("KB", 184, y0 + 11.5, 270)

    # VxB plate load -> B+4 (+275 V)
    s.plate_load(rl_b, "100k", t_b["p"], "B+4")
    p_b_y = y0 - 7.62 - 3.48

    if plate_shunt:
        cs_ref, cs_val = plate_shunt
        s.junction(184, p_b_y)
        s.wire(184, p_b_y, 194, p_b_y)
        s.sym("C", cs_ref, cs_val, 194, p_b_y - 3.81, lx=2.6, ly=0.0)
        s.wire(194, p_b_y - 7.62, 184, p_b_y - 7.62)
        s.junction(184, p_b_y - 7.62)
        s.junction(194, p_b_y)
        s.wire(194, p_b_y, 198, p_b_y)
        ml, mr = s.series_h("R", rm_ref, "220k", 206, p_b_y)
        s.wire(198, p_b_y, ml, p_b_y)
    else:
        s.junction(184, p_b_y)
        s.wire(184, p_b_y, 198, p_b_y)
        ml, mr = s.series_h("R", rm_ref, "220k", 206, p_b_y)
        s.wire(198, p_b_y, ml, p_b_y)

    s.wire(mr, p_b_y, mr + 5, p_b_y)
    s.glabel("MIX", mr + 5, p_b_y, 0)


# ============================ TITLE NOTES ====================================
s.note('Fender "Tremolux" Model 6G9-B (drawing code C-FB) · Rails: B+1 +365 V (reservoir · OT centre tap) · B+2 +364 V (node A, post-choke: 6L6GC screens and tremolo) · B+3 +310 V (phase inverter) · B+4 +275 V (preamp) · bias line −36 V')
s.note('Schematic vs. layout: RNFB is drawn 100 kΩ (schematic page); the layout page prints 56 kΩ. The layout page alone prints 330 V AC on the HT secondary and +363 V on the 6L6GC screen pins.')
s.note('Heaters, pilot lamp, mains switch, ground switch, 0.05 µF mains cap, 2 A fuse and tremolo footswitch jack are omitted here (annotation layer). V3 is drawn; its DC operating point is excluded from the netlist.')

# ============================ NORMAL CHANNEL (V1) ============================
draw_channel(
    y0=58,
    title="Normal channel (V1 · 7025) — 0.001 µF shunt across V1B plate load, no bright cap",
    j2="NORM 2", j1="NORM 1",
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
    y0=126,
    title="Bright channel (V2 · 7025) — 47 pF bright cap across Volume pot",
    j2="BRT 2", j1="BRT 1",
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
s.glabel("KB", 196, 150, 90)
s.wire(196, 150, 196, 153)
cathode_rc("RKB", "820", "CKB", "25u", 196, 153)
s.text("Node B · shared V1B/V2B cathode", 210, 156, 1.25)

# ============================ PHASE INVERTER (V4, LTP) =======================
XPI = 290
YPH = 84
YPB = 124
JY = 104
s.text("Long-tailed-pair phase inverter (V4 · 12AX7)", 224, 38, 1.5)

s.glabel("MIX", 224, YPH, 180)
cl1, cr1 = s.series_h("C", "C1", ".001u", 242, YPH)
s.wire(224, YPH, cl1, YPH)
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
s.wire(XPI, teeA, 306, teeA)
s.junction(XPI, teeC)
s.wire(XPI, teeC, 306, teeC)

# 100 pF damping cap across PI plates
s.junction(302, teeA)
s.junction(302, teeC)
s.wire(302, teeA, 302, 89.09)
s.sym("C", "C3", "100p", 302, 92.9, lx=2.6, ly=0.0)
s.wire(302, 96.71, 302, teeC)

cl4, cr4 = s.series_h("C", "C4", ".1u", 318, teeA)
s.wire(306, teeA, cl4, teeA)
s.wire(cr4, teeA, 330, teeA)
s.wire(330, teeA, 330, 68)

cl5, cr5 = s.series_h("C", "C5", ".1u", 318, teeC)
s.wire(306, teeC, cl5, teeC)
s.wire(cr5, teeC, 330, teeC)
s.wire(330, teeC, 330, 134)

XO = 360
s.text("Output pair (6L6GC · fixed bias, no grid stoppers)", 328, 38, 1.5)
for gy, vref, glref, rsref in [(68, "V5", "RG5", "RS5"), (134, "V6", "RG6", "RS6")]:
    s.wire(330, gy, XO - 7.62, gy)
    p = s.pentode(vref, "6L6GC", XO, gy)
    s.junction(336, gy)
    s.sym("R", glref, "220k 5%", 336, gy + 3.81, lx=-11.2, ly=0.0)
    s.wire(336, gy + 7.62, 336, gy + 10.5)
    s.glabel("BIAS GRID", 336, gy + 10.5, 270)
    s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 4, p["g2"][1])
    sl, sr = s.series_h("R", rsref, "470 1W", p["g2"][0] + 9, p["g2"][1])
    s.wire(p["g2"][0] + 4, p["g2"][1], sl, p["g2"][1])
    s.wire(sr, p["g2"][1], sr + 4, p["g2"][1])
    s.glabel("B+2", sr + 4, p["g2"][1], 0)
    s.gnd(XO, p["k"][1])

# Output transformer TR3 (125A6A)
s.sym("OT_PP", "T2", "125A6A", 400, 101, lx=-6.35, ly=-14.5)
s.wire(XO, 68 - 0.635 - 7.62, XO, 56)
s.wire(XO, 56, 391.11, 56)
s.wire(391.11, 56, 391.11, 95.92)
s.wire(XO, 134 - 0.635 - 7.62, XO, 122)
s.wire(XO, 122, 387, 122)
s.wire(387, 122, 387, 106.08)
s.wire(387, 106.08, 391.11, 106.08)
s.wire(391.11, 101, 380, 101)
s.glabel("B+1", 380, 101, 180)
s.wire(408.89, 98.46, 414, 98.46)
s.glabel("SPKR", 414, 98.46, 0)
s.wire(408.89, 103.54, 414, 103.54)
s.glabel("GND", 414, 103.54, 0)

# ============================ TREMOLO (V3, 12AX7) ============================
YT = 218
PT_ = YT - 11.1
GRAIL = PT_ - 16
s.text("Bias-vary tremolo (V3 · 12AX7) — oscillator direct-coupled to cathode follower; excluded from DC netlist",
       12, 174, 1.5)

t3a = s.triode("V3A", "12AX7", 92, YT, unit=2)
s.wire(92, YT - 7.62, 92, PT_)
s.sym("R", "RL3", "470k", 92, PT_ - 3.81, lx=2.6, ly=0.0)
s.wire(92, PT_ - 7.62, 92, PT_ - 10.5)
s.glabel("B+2", 92, PT_ - 10.5, 90)
s.junction(92, PT_)

# Phase-shift ladder: plate -> .02 -> .01 -> .01 -> grid
cl6, cr6 = s.series_h("C", "C6", ".02u", 80, PT_)
s.wire(cr6, PT_, 92, PT_)
s.wire(68, PT_, cl6, PT_)
s.junction(68, PT_)

cl7, cr7 = s.series_h("C", "C7", ".01u", 56, PT_)
s.wire(cr7, PT_, 68, PT_)
s.wire(44, PT_, cl7, PT_)
s.junction(44, PT_)

cl8, cr8 = s.series_h("C", "C8", ".01u", 32, PT_)
s.wire(cr8, PT_, 44, PT_)
s.wire(22, PT_, cl8, PT_)
s.junction(22, PT_)

# Speed pot 3.5M-RA (rheostat) + 100k to GND
s.sym("POT", "VR7", "3.5M-RA", 68, PT_ - 3.81, lx=-14.2, ly=-3.4)
s.wire(68, PT_ - 7.62, 68, GRAIL)
s.junction(68, GRAIL)
l9, r9 = s.series_h("R", "R9", "100k", 76, GRAIL)
s.wire(68, GRAIL, l9, GRAIL)
s.wire(r9, GRAIL, 84, GRAIL)
s.wire(84, GRAIL, 84, PT_ - 3.81)
s.wire(84, PT_ - 3.81, 73.08, PT_ - 3.81)
s.wire(68, GRAIL, 62, GRAIL)
s.gnd(62, GRAIL, 180)
s.text("Speed", 53, PT_ - 17.5, 1.25)

# Middle node: 1M return to V3A cathode
s.sym("R", "R8", "1M", 44, PT_ - 3.81, lx=-8.2, ly=0.0)
s.wire(44, PT_ - 7.62, 44, PT_ - 12.5)
s.wire(44, PT_ - 12.5, 12, PT_ - 12.5)
s.wire(12, PT_ - 12.5, 12, YT + 11)
s.wire(12, YT + 11, 92, YT + 11)

# Grid node: 1M leak to GND
s.sym("R", "R7", "1M", 22, PT_ - 3.81, lx=-8.2, ly=0.0)
s.wire(22, PT_ - 7.62, 22, PT_ - 10)
s.gnd(22, PT_ - 10, 180)
s.wire(22, PT_, 18, PT_)
s.wire(18, PT_, 18, YT)
s.wire(18, YT, t3a["g"][0], YT)

# V3A cathode: 4.7k ‖ 25 µF
s.wire(92, YT + 7.62, 92, YT + 11)
s.junction(92, YT + 11)
cathode_rc("RK3", "4.7k", "CK3", "25u", 92, YT + 11)

# V3A plate direct-coupled -> V3B cathode-follower grid
s.wire(92, PT_, 112, PT_)
s.wire(112, PT_, 112, YT)
t3b = s.triode("V3B", "12AX7", 132, YT, unit=1)
s.wire(112, YT, t3b["g"][0], YT)
s.wire(132, YT - 7.62, 132, 198)
s.glabel("B+2", 132, 198, 90)
s.wire(132, YT + 7.62, 132, YT + 11)
s.junction(132, YT + 11)
s.sym("R", "RK4", "470k", 132, YT + 14.81, lx=-9.8, ly=0.0)
s.gnd(132, YT + 18.62)

# Follower output -> 220k -> .1u -> Intensity (250k-L, pin 1 = -36V, pin 2 wiper = BIAS GRID)
s.wire(132, YT + 11, 142, YT + 11)
s.wire(142, YT + 11, 142, YT + 22)
l10, r10 = s.series_h("R", "R10", "220k", 150, YT + 22)
s.wire(142, YT + 22, l10, YT + 22)
cl9, cr9 = s.series_h("C", "C9", ".1u", 162, YT + 22)
s.wire(r10, YT + 22, cl9, YT + 22)
s.wire(cr9, YT + 22, 174, YT + 22)

s.sym("POT", "VR8", "250k-L", 174, YT + 18.19, lx=-13.8, ly=2.8)
s.wire(174, YT + 14.38, 174, YT + 11.5)
s.glabel("-36V", 174, YT + 11.5, 90)
s.wire(179.08, YT + 18.19, 187, YT + 18.19)
s.junction(187, YT + 18.19)
s.wire(187, YT + 18.19, 193, YT + 18.19)
s.glabel("BIAS GRID", 193, YT + 18.19, 0)
s.sym("C", "C10", ".05u 200V", 187, YT + 22, lx=2.8, ly=-2.4)
s.gnd(187, YT + 25.81)
s.text("Intensity", 162, YT + 14, 1.25)

# ============================ POWER SUPPLY ===================================
YPW = 204
BY = YPW + 6
s.text("Power supply — TR1 68409 (330-0-330 V AC), GZ34, TR2 125C3A choke, 5× 16 µF · 450 V",
       220, 174, 1.5)

pt = s.pt("T1", "68409", 228, YPW, lx=-6.35, ly=-12.5)
s.wire(pt["pri1"][0], pt["pri1"][1], pt["pri1"][0] - 4, pt["pri1"][1])
s.glabel("MAINS", pt["pri1"][0] - 4, pt["pri1"][1], 180)
s.wire(pt["pri2"][0], pt["pri2"][1], pt["pri2"][0] - 4, pt["pri2"][1])
s.glabel("MAINS N", pt["pri2"][0] - 4, pt["pri2"][1], 180)
s.wire(pt["ht_a"][0], pt["ht_a"][1], pt["ht_a"][0] + 6, pt["ht_a"][1])
s.glabel("HT_A", pt["ht_a"][0] + 6, pt["ht_a"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], pt["ht_b"][0] + 6, pt["ht_b"][1])
s.glabel("HT_B", pt["ht_b"][0] + 6, pt["ht_b"][1], 0)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], pt["ht_ct"][0] + 6, pt["ht_ct"][1])
s.gnd(pt["ht_ct"][0] + 6, pt["ht_ct"][1], 0)

s.glabel("HT_A", 262, YPW - 14, 90)
s.wire(262, YPW - 14, 262, YPW - 11.5)
s.diode_tube("V7A", "GZ34", 262, YPW - 3.88, lx=-11.8)
s.glabel("HT_B", 274, YPW - 14, 90)
s.wire(274, YPW - 14, 274, YPW - 11.5)
s.diode_tube("V7B", "GZ34", 274, YPW - 3.88, lx=6.0)
s.wire(262, YPW + 3.74, 262, BY)
s.wire(274, YPW + 3.74, 274, BY)
s.wire(262, BY, 298, BY)
s.junction(274, BY)

# Two parallel 16 µF reservoir caps at B+1 (+365 V)
s.junction(280, BY)
s.sym("C", "C15", "16u 450V", 280, BY + 3.81, lx=-9.8, ly=0.0)
s.gnd(280, BY + 7.62)
s.junction(290, BY)
s.sym("C", "C16", "16u 450V", 290, BY + 3.81, lx=2.2, ly=0.0)
s.gnd(290, BY + 7.62)
s.junction(298, BY)
s.wire(298, BY - 3.5, 298, BY)
s.glabel("B+1", 298, BY - 3.5, 90)

# Choke TR2 (125C3A) -> node A (B+2, +364 V)
lch, rch = s.choke("L1", "125C3A", 312, BY)
s.wire(298, BY, lch, BY)
s.wire(rch, BY, 332, BY)
s.junction(326, BY)
s.sym("C", "C17", "16u 450V", 326, BY + 3.81, lx=2.2, ly=0.0)
s.gnd(326, BY + 7.62)
s.junction(332, BY)
s.wire(332, BY - 3.5, 332, BY)
s.glabel("B+2", 332, BY - 3.5, 90)

# RD1 10k 1W -> B+3 (+310 V)
l_d1, r_d1 = s.series_h("R", "RD1", "10k 1W", 342, BY)
s.wire(332, BY, l_d1, BY)
s.wire(r_d1, BY, 358, BY)
s.junction(352, BY)
s.sym("C", "C18", "16u 450V", 352, BY + 3.81, lx=2.2, ly=0.0)
s.gnd(352, BY + 7.62)
s.junction(358, BY)
s.wire(358, BY - 3.5, 358, BY)
s.glabel("B+3", 358, BY - 3.5, 90)

# RD2 10k 1W -> B+4 (+275 V)
l_d2, r_d2 = s.series_h("R", "RD2", "10k 1W", 368, BY)
s.wire(358, BY, l_d2, BY)
s.wire(r_d2, BY, 384, BY)
s.junction(378, BY)
s.sym("C", "C19", "16u 450V", 378, BY + 3.81, lx=2.2, ly=0.0)
s.gnd(378, BY + 7.62)
s.wire(384, BY - 3.5, 384, BY)
s.glabel("B+4", 384, BY - 3.5, 90)

# ============================ BIAS SUPPLY ====================================
YBI = 248
s.text("Bias supply — 100 kΩ · 5 % off HT leg, diode (+ toward AC), 33 kΩ · 5 %, 25 µF · 50 V (+ to ground)",
       220, 238, 1.4)
s.glabel("HT_A", 224, YBI, 180)
l_b1, r_b1 = s.series_h("R", "RB1", "100k 5%", 238, YBI)
s.wire(224, YBI, l_b1, YBI)
s.wire(r_b1, YBI, 248.92, YBI)
s.sym("DIODE_SS", "D1", "diode", 254, YBI, lx=-3.4, ly=-5.6, rot=180, label_rot=0)
s.wire(259.08, YBI, 268, YBI)
s.junction(268, YBI)
s.sym("C", "C20", "25u 50V", 268, YBI + 3.81, lx=-10.2, ly=0.0)
s.gnd(268, YBI + 7.62)
s.wire(268, YBI, 282, YBI)
s.junction(282, YBI)
s.sym("R", "RB2", "33k 5%", 282, YBI + 3.81, lx=2.6, ly=0.0)
s.gnd(282, YBI + 7.62)
s.wire(282, YBI, 294, YBI)
s.glabel("-36V", 294, YBI, 0)

s.write(OUT)
print(f"wrote {OUT}")
