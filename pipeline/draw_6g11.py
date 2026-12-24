#!/usr/bin/env python3
"""Generate amps/6g11/schematic.kicad_sch from the stage-template library.

Values per the published Fender "Vibrolux" Model 6G11 schematic and layout
(drawing code I-FA, marked "P/B") — see amps/6g11/meta.yaml. Redrawn from
circuit facts; never a trace of a factory drawing.

Sheet layout (A3):
  - Top left / middle left: Normal (V1A/V1B) and Bright (V2A/V2B) channels,
    each with two input jacks (68k stoppers, 1M leak on jack 1's tip), a
    tapped-ladder tone stack (350k with 70k tap, 250k-A Bass rheostat, 6.8k
    foot, .005u cold-lug bleed), a 1M-A Volume pot (plus 47p bright cap on
    Bright), and recovery stages sharing an 820R || 25u cathode (KR).
  - Top centre-right: long-tailed-pair phase inverter (V4, 12AX7).
  - Top right: push-pull fixed-bias 6L6GC output pair (V5/V6) with 470R 1W
    screen stoppers and output transformer T2 (TR3-45217).
  - Bottom left: bias-vary tremolo (V3A oscillator + V3B direct-coupled
    cathode follower; both excluded from netlist.cir) feeding the 250k-A
    Intensity control in the -45 V bias line.
  - Bottom right: power supply (T1 = TR1-125P6A, 330-0-330 V AC, GZ34
    full-wave, dual 16u reservoir, choke L1 = TR2-125C3A, 10k 1W droppers)
    and -45 V fixed-bias supply (100k 5%, diode, 25u 50V + to ground,
    43k 5% bleeder).

Rails: B+1 = +365 V (reservoir / OT CT), B+2 = +364 V (screens / tremolo),
B+3 = +310 V (phase inverter), B+4 = +275 V (preamp), -45 V (fixed bias).
Preamp socket unit assignments match the I-FA layout page: each bottle's
first section (V1A, V2A, V3A, V4A) sits on pins 1/2/3 (unit=2) and second
section (V1B, V2B, V3B, V4B) on pins 6/7/8 (unit=1).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "6g11" / "schematic.kicad_sch"
s = Sch()

GB = 38.0          # input grid-bus x
VX = 50.0          # channel input triode x


def cathode_rc(rref, rval, cref, cval, x, ytop, dx=7.62):
    """Cathode R || C to ground with clear label offset."""
    s.sym("R", rref, rval, x, ytop + 3.81, lx=-9.2, ly=0.0)
    s.sym("C", cref, cval, x + dx, ytop + 3.81)
    s.wire(x, ytop, x + dx, ytop)
    s.wire(x, ytop + 7.62, x + dx, ytop + 7.62)
    s.gnd(x, ytop + 7.62)


def input_stage(y, j1, j2, r1, r2, rleak, vref, vval, rkref, ckref, shunt=None):
    """Two-jack input -> 68k stoppers -> triode (unit=2, pins 1/2/3) with 1M
    leak hung from jack 1's tip, jack side of its stopper."""
    s.glabel(j1, 10, y - 4, 180)
    s.glabel(j2, 10, y + 4, 180)
    l, r = s.series_h("R", r1, "68k", 28, y - 4)
    s.wire(10, y - 4, l, y - 4)
    s.wire(r, y - 4, GB, y - 4)
    s.junction(16, y - 4)
    s.sym("R", rleak, "1M", 16, y - 4 - 3.81, lx=2.2, ly=0.0)
    s.gnd(16, y - 11.62, rot=90)
    l, r = s.series_h("R", r2, "68k", 28, y + 4)
    s.wire(10, y + 4, l, y + 4)
    s.wire(r, y + 4, GB, y + 4)
    s.wire(GB, y - 4, GB, y + 4)
    s.junction(GB, y)

    t = s.triode(vref, vval, VX, y, unit=2)
    s.wire(GB, y, t["g"][0], y)

    # Cathode 1.5k || 25u
    s.wire(VX, y + 7.62, VX, y + 11.0)
    cathode_rc(rkref, "1.5k", ckref, "25u", VX, y + 11.0)

    # Plate load 100k up to B+4 (with optional .003u treble shunt on Normal)
    px, py = t["p"]
    tee = py - 3.48
    s.wire(px, py, px, tee)
    rl_ref = "RL1" if vref == "V1A" else "RL3"
    s.sym("R", rl_ref, "100k", px, tee - 3.81, lx=2.4, ly=0.0)
    s.wire(px, tee - 7.62, px, tee - 10.62)
    s.glabel("B+4", px, tee - 10.62, 90)
    if shunt:
        sx = px - 9.0
        s.sym("C", shunt, ".003u", sx, tee - 3.81, lx=-9.0, ly=0.0)
        s.wire(sx, tee, px, tee)
        s.wire(sx, tee - 7.62, px, tee - 7.62)
        s.junction(px, tee)
        s.junction(px, tee - 7.62)
    return t, tee


def channel_tone_and_recovery(
    y, tee, prefix,
    rs_ref, ct1_ref, ct2_ref, ct3_ref, ct4_ref,
    vr_bass, rb_ref, vr_treb, vr_vol,
    vref, rl_ref, rm_ref,
    bright_cap=None, share_cathode_here=False,
):
    """Tapped-ladder tone stack -> 1M-A Volume (opt. 47p bright cap) ->
    recovery triode (unit=1, pins 6/7/8) -> 220k mixer -> MIX."""
    tb_y = tee - 8.0
    a_y = tee + 10.0          # slope foot node
    c_y = a_y + 10.0          # bass foot node

    s.junction(VX, tee)
    s.wire(VX, tee, 72, tee)
    s.junction(72, tee)
    # Treble branch: IN -> 250p -> Treble pot pin 1 (hot)
    s.wire(72, tee, 72, tb_y)
    cl1, cr1 = s.series_h("C", ct1_ref, "250p", 86, tb_y)
    s.wire(72, tb_y, cl1, tb_y)
    vr_cy = tb_y + 3.81
    treb_x = 126.0
    s.sym("POT_TAP", vr_treb, "350k-70k tap", treb_x, vr_cy, lx=2.6, ly=-3.2)
    s.wire(cr1, tb_y, treb_x, tb_y)
    tap_y = vr_cy + 1.524     # pin 4 at (treb_x - 5.08, tap_y)

    # Slope: IN -> 100k -> node A
    s.wire(72, tee, 72, tee + 1.19)
    s.sym("R", rs_ref, "100k", 72, tee + 5.0, lx=-9.2, ly=0.0)
    s.wire(72, tee + 8.81, 72, a_y)
    s.wire(72, a_y, 82, a_y)
    s.junction(82, a_y)

    # Node A -> .1u -> node B (tap + Bass pot hot lug)
    cl2, cr2 = s.series_h("C", ct2_ref, ".1u", 95, a_y)
    s.wire(82, a_y, cl2, a_y)
    bass_x = 109.0
    s.wire(cr2, a_y, bass_x, a_y)
    s.junction(bass_x - 3.0, a_y)
    s.wire(bass_x - 3.0, a_y, bass_x - 3.0, tap_y)
    s.wire(bass_x - 3.0, tap_y, treb_x - 5.08, tap_y)

    # Node A -> .05u -> node C (Bass foot)
    s.wire(82, a_y, 82, a_y + 1.19)
    s.sym("C", ct3_ref, ".05u", 82, a_y + 5.0, lx=-8.4, ly=0.0)
    s.wire(82, a_y + 8.81, 82, c_y)

    # Bass pot rheostat (pin 1 on B, pin 3 on C, wiper tied to pin 3)
    s.wire(bass_x, a_y, bass_x, a_y + 1.19)
    vr_by = a_y + 5.0
    s.sym("POT", vr_bass, "250k-A", bass_x, vr_by, lx=2.4, ly=-2.8)
    s.wire(bass_x, vr_by + 3.81, bass_x, c_y)
    s.wire(bass_x + 5.08, vr_by, bass_x + 8.0, vr_by)
    s.wire(bass_x + 8.0, vr_by, bass_x + 8.0, c_y)
    s.wire(bass_x + 8.0, c_y, bass_x, c_y)
    s.junction(bass_x, c_y)
    s.wire(82, c_y, bass_x, c_y)
    s.junction(95, c_y)
    s.sym("R", rb_ref, "6.8k", 95, c_y + 3.81, lx=2.4, ly=0.6)
    s.gnd(95, c_y + 7.62)

    # Treble cold lug (pin 3) -> .005u -> GND
    s.wire(treb_x, vr_cy + 3.81, treb_x, tee + 1.19)
    s.sym("C", ct4_ref, ".005u", treb_x, tee + 5.0, lx=2.4, ly=0.0)
    s.gnd(treb_x, tee + 8.81)

    # Treble wiper -> Volume pot top (1M-A); optional 47p bright cap across top-to-wiper
    w_y = vr_cy
    vol_x = 152.0
    vol_cy = w_y + 3.81
    s.wire(treb_x + 5.08, w_y, vol_x, w_y)
    s.sym("POT", vr_vol, "1M-A", vol_x, vol_cy, lx=-10.0, ly=0.6)
    s.gnd(vol_x, vol_cy + 3.81)

    # Recovery triode (unit=1, pins 6/7/8)
    vx2 = 180.0
    t2 = s.triode(vref, "7025", vx2, vol_cy, unit=1)
    s.wire(vol_x + 5.08, vol_cy, t2["g"][0], vol_cy)

    if bright_cap:
        bx = vol_x + 5.08
        by = w_y - 6.0
        s.junction(vol_x, w_y)
        s.wire(vol_x, w_y, vol_x, by)
        clb, crb = s.series_h("C", bright_cap, "47p", 159.0, by)
        s.wire(vol_x, by, clb, by)
        s.wire(crb, by, 165.0, by)
        s.wire(165.0, by, 165.0, vol_cy)
        s.junction(165.0, vol_cy)

    # Cathode -> KR (shared 820R || 25u under Bright V2B)
    s.wire(vx2, vol_cy + 7.62, vx2, vol_cy + 12.0)
    if share_cathode_here:
        cathode_rc("RK3", "820", "CK3", "25u", vx2, vol_cy + 12.0)
        s.junction(vx2, vol_cy + 12.0)
        s.wire(vx2, vol_cy + 12.0, vx2 - 6.0, vol_cy + 12.0)
        s.glabel("KR", vx2 - 6.0, vol_cy + 12.0, 180)
    else:
        s.glabel("KR", vx2, vol_cy + 12.0, 270)

    # Plate load 100k -> B+4; tee -> 220k mixer -> MIX
    px2, py2 = t2["p"]
    tee2 = py2 - 3.48
    s.wire(px2, py2, px2, tee2)
    s.sym("R", rl_ref, "100k", px2, tee2 - 3.81, lx=2.4, ly=0.0)
    s.wire(px2, tee2 - 7.62, px2, tee2 - 10.62)
    s.glabel("B+4", px2, tee2 - 10.62, 90)
    s.junction(px2, tee2)
    ml, mr = s.series_h("R", rm_ref, "220k", 196.0, tee2)
    s.wire(px2, tee2, ml, tee2)
    s.wire(mr, tee2, 206.0, tee2)
    return tee2


# ============================ CHANNELS ============================
s.text("6G11 (Brown Vibrolux-style) — schematic redrawn from I-FA facts", 10, 14, 2.2)
s.text("Normal channel — V1 (7025)", 10, 26, 1.5)
_, tee_n = input_stage(56.0, "NORM1", "NORM2", "R1", "R2", "RG1", "V1A", "7025", "RK1", "CK1", shunt="CS1")
m_n = channel_tone_and_recovery(
    56.0, tee_n, "N",
    "RSN", "CTN1", "CTN2", "CTN3", "CTN4",
    "VR1", "RBN", "VR2", "VR3",
    "V1B", "RL2", "RM1",
    bright_cap=None, share_cathode_here=False,
)

s.text("Bright channel — V2 (7025), 47 pF bright cap across Volume", 10, 100, 1.5)
_, tee_b = input_stage(130.0, "BRT1", "BRT2", "R3", "R4", "RG2", "V2A", "7025", "RK2", "CK2", shunt=None)
m_b = channel_tone_and_recovery(
    130.0, tee_b, "B",
    "RSB", "CTB1", "CTB2", "CTB3", "CTB4",
    "VR4", "RBB", "VR5", "VR6",
    "V2B", "RL4", "RM2",
    bright_cap="CBR1", share_cathode_here=True,
)

# Join both channels' 220k mixers
MIX_Y = m_n
s.wire(206.0, m_n, 206.0, m_b)
s.junction(206.0, MIX_Y)

# ============================ PHASE INVERTER (V4) =================
s.text("Phase inverter — V4 (12AX7) long-tailed pair", 214, 26, 1.5)
XPI = 266.0
YPH = 56.0         # V4A hot (unit=2, pins 1/2/3)
YPB = 114.0        # V4B cold (unit=1, pins 6/7/8)

# .005u coupler from mixer junction to V4A grid
cl, cr = s.series_h("C", "CPI", ".005u", 220.0, MIX_Y)
s.wire(206.0, MIX_Y, cl, MIX_Y)
s.wire(cr, MIX_Y, 232.0, MIX_Y)
s.wire(232.0, MIX_Y, 232.0, YPH)

t4a = s.triode("V4A", "12AX7", XPI, YPH, unit=2)
t4b = s.triode("V4B", "12AX7", XPI, YPB, unit=1)
s.wire(232.0, YPH, t4a["g"][0], YPH)

# Plate loads: 82k 5% (hot, top) and 100k 5% (cold, bottom) to B+3
s.wire(XPI, t4a["p"][1], XPI, YPH - 11.1)
s.sym("R", "RLA", "82k 5%", XPI, YPH - 14.91, lx=2.6, ly=0.0)
s.wire(XPI, YPH - 18.72, XPI, YPH - 21.5)
s.glabel("B+3", XPI, YPH - 21.5, 90)

s.wire(XPI, t4b["p"][1], XPI, YPB - 11.1)
s.sym("R", "RLB", "100k 5%", XPI, YPB - 14.91, lx=2.6, ly=0.0)
s.wire(XPI, YPB - 18.72, XPI, YPB - 21.5)
s.glabel("B+3", XPI, YPB - 21.5, 90)

# Joined cathodes -> 820R -> tail junction JPI -> 6.8k -> NFB -> 1.5k -> GND
JY = 85.0
s.wire(XPI, t4a["k"][1], XPI, t4a["k"][1] + 2.5)
s.wire(XPI, t4a["k"][1] + 2.5, XPI - 10.0, t4a["k"][1] + 2.5)
s.wire(XPI - 10.0, t4a["k"][1] + 2.5, XPI - 10.0, t4b["k"][1] + 2.5)
s.wire(XPI - 10.0, t4b["k"][1] + 2.5, XPI, t4b["k"][1] + 2.5)
s.wire(XPI, t4b["k"][1], XPI, t4b["k"][1] + 2.5)
s.junction(XPI - 10.0, JY)
l, r = s.series_h("R", "RTAIL", "820", XPI - 16.0, JY)
s.wire(XPI - 10.0, JY, r, JY)
s.wire(l, JY, 240.0, JY)
s.junction(240.0, JY)

# Grid leaks (1M each) from grids to tail junction JPI
s.junction(240.0, YPH)
s.sym("R", "RGA", "1M", 240.0, 70.5, lx=-7.6, ly=0.0)
s.wire(240.0, YPH, 240.0, 66.69)
s.wire(240.0, 74.31, 240.0, JY)
s.sym("R", "RGB", "1M", 240.0, 99.5, lx=-7.6, ly=0.0)
s.wire(240.0, JY, 240.0, 95.69)
s.wire(240.0, 103.31, 240.0, YPB)
s.junction(240.0, YPB)

# Tail 6.8k from JPI left to NFB node (x=220, y=JY)
l, r = s.series_h("R", "RT2", "6.8k", 230.0, JY)
s.wire(240.0, JY, r, JY)
s.wire(l, JY, 220.0, JY)
s.junction(220.0, JY)
# 1.5k foot to ground
s.sym("R", "RNF1", "1.5k", 220.0, JY + 6.0, lx=-8.8, ly=0.0)
s.wire(220.0, JY, 220.0, JY + 2.19)
s.gnd(220.0, JY + 9.81)
# 56k NFB from speaker hot line
s.sym("R", "RNFB", "56k", 220.0, JY - 6.0, lx=-8.2, ly=0.0)
s.wire(220.0, JY, 220.0, JY - 2.19)
s.wire(220.0, JY - 9.81, 220.0, JY - 12.5)
s.glabel("SPKR", 220.0, JY - 12.5, 90)
# .1u 200V feedback coupler from NFB to V4B grid
s.wire(220.0, JY, 214.0, JY)
s.wire(214.0, JY, 214.0, YPB)
cl, cr = s.series_h("C", "CNFB", ".1u", 227.0, YPB)
s.wire(214.0, YPB, cl, YPB)
s.wire(cr, YPB, 240.0, YPB)
s.wire(240.0, YPB, t4b["g"][0], YPB)

# ============================ OUTPUT STAGE (V5/V6) ================
s.text("Output stage — 2× 6L6GC fixed bias (−45 V), 470 Ω 1 W screens", 286, 26, 1.5)
teeA = YPH - 11.1
teeC = YPB - 11.1
s.junction(XPI, teeA)
s.junction(XPI, teeC)
s.wire(XPI, teeA, 286.0, teeA)
s.wire(XPI, teeC, 286.0, teeC)

# 100p cross-plate damping cap
s.junction(282.0, teeA)
s.junction(282.0, teeC)
s.wire(282.0, teeA, 282.0, 70.0)
s.sym("C", "CPP", "100p", 282.0, 73.81, lx=-8.8, ly=0.0)
s.wire(282.0, 77.62, 282.0, teeC)

# .1u couplers to V5/V6 grids
cl, cr = s.series_h("C", "C1", ".1u", 296.0, teeA)
s.wire(286.0, teeA, cl, teeA)
s.wire(cr, teeA, 310.0, teeA)
s.wire(310.0, teeA, 310.0, 62.0)

cl, cr = s.series_h("C", "C2", ".1u", 296.0, teeC)
s.wire(286.0, teeC, cl, teeC)
s.wire(cr, teeC, 310.0, teeC)
s.wire(310.0, teeC, 310.0, 128.0)

XO = 338.0
for gy, vref, glref, scref in [(62.0, "V5", "RG5", "RSC1"), (128.0, "V6", "RG6", "RSC2")]:
    s.wire(310.0, gy, XO - 7.62, gy)
    p = s.pentode(vref, "6L6GC", XO, gy)
    s.junction(316.0, gy)
    s.sym("R", glref, "220k 5%", 316.0, gy + 5.0, lx=2.6, ly=0.6)
    s.wire(316.0, gy, 316.0, gy + 1.19)
    s.wire(316.0, gy + 8.81, 316.0, gy + 11.5)
    s.glabel("BIAS GRID", 316.0, gy + 11.5, 270)
    # 470R 1W screen stopper to B+2
    sl, sr = s.series_h("R", scref, "470 1W", p["g2"][0] + 10.0, p["g2"][1])
    s.wire(p["g2"][0], p["g2"][1], sl, p["g2"][1])
    s.wire(sr, p["g2"][1], p["g2"][0] + 17.0, p["g2"][1])
    s.glabel("B+2", p["g2"][0] + 17.0, p["g2"][1], 0)
    s.gnd(XO, p["k"][1])

# Output transformer T2 (TR3-45217)
s.sym("OT_PP", "T2", "45217", 384.0, 95.0, lx=-6.35, ly=-14.0)
s.wire(XO, 62.0 - 8.255, XO, 48.0)
s.wire(XO, 48.0, 375.11, 48.0)
s.wire(375.11, 48.0, 375.11, 89.92)
s.wire(XO, 128.0 - 8.255, XO, 114.0)
s.wire(XO, 114.0, 369.0, 114.0)
s.wire(369.0, 114.0, 369.0, 100.08)
s.wire(369.0, 100.08, 375.11, 100.08)
s.wire(375.11, 95.0, 365.0, 95.0)
s.glabel("B+1", 365.0, 95.0, 180)
s.wire(392.89, 92.46, 398.0, 92.46)
s.glabel("SPKR", 398.0, 92.46, 0)
s.wire(392.89, 97.54, 398.0, 97.54)
s.glabel("GND", 398.0, 97.54, 0)

# ============================ TREMOLO (V3) ========================
YT = 224.0
PT_ = YT - 11.1
s.text("Bias-vary tremolo — V3 (12AX7): oscillator + direct-coupled follower (excluded from DC model)", 12, 176, 1.5)
t3a = s.triode("V3A", "12AX7", 92.0, YT, unit=2)
s.wire(92.0, t3a["p"][1], 92.0, PT_)
s.sym("R", "RLT", "470k", 92.0, PT_ - 4.5, lx=2.4, ly=0.0)
s.wire(92.0, PT_, 92.0, PT_ - 0.69)
s.wire(92.0, PT_ - 8.31, 92.0, PT_ - 11.5)
s.glabel("B+2", 92.0, PT_ - 11.5, 90)
s.junction(92.0, PT_)

# Phase-shift ladder (right to left): .02 -> .01 -> .01 -> V3A grid
cl, cr = s.series_h("C", "CTO1", ".02u", 80.0, PT_)
s.wire(cr, PT_, 92.0, PT_)
s.wire(68.0, PT_, cl, PT_)
s.junction(68.0, PT_)
cl, cr = s.series_h("C", "CTO2", ".01u", 56.0, PT_)
s.wire(cr, PT_, 68.0, PT_)
s.wire(44.0, PT_, cl, PT_)
s.junction(44.0, PT_)
cl, cr = s.series_h("C", "CTO3", ".01u", 32.0, PT_)
s.wire(cr, PT_, 44.0, PT_)
s.wire(20.0, PT_, cl, PT_)
s.junction(20.0, PT_)

# Speed control (3.5M-RA rheostat + 100k to GND) at node between .02 and .01
s.sym("POT", "VR7", "3.5M-RA", 68.0, PT_ - 5.0, mirror="x", lx=7.6, ly=-8.4)
s.wire(68.0, PT_, 68.0, PT_ - 1.19)
s.wire(73.08, PT_ - 5.0, 73.08, PT_ - 8.81)
s.wire(73.08, PT_ - 8.81, 68.0, PT_ - 8.81)
s.junction(68.0, PT_ - 8.81)
s.sym("R", "RSPD", "100k", 68.0, PT_ - 14.0, lx=-9.2, ly=0.0)
s.wire(68.0, PT_ - 8.81, 68.0, PT_ - 10.19)
s.glabel("GND", 68.0, PT_ - 17.81, 90)
s.text("Speed", 60.0, PT_ - 20.5, 1.3)

# Middle node -> 1M back to V3A cathode
s.sym("R", "RGT2", "1M", 44.0, PT_ - 4.5, lx=-7.4, ly=0.0)
s.wire(44.0, PT_, 44.0, PT_ - 0.69)
s.wire(44.0, PT_ - 8.31, 44.0, PT_ - 22.0)
s.wire(44.0, PT_ - 22.0, 12.0, PT_ - 22.0)
s.wire(12.0, PT_ - 22.0, 12.0, YT + 12.0)
s.wire(12.0, YT + 12.0, 92.0, YT + 12.0)

# Grid node -> 1M to GND, and to V3A grid
s.sym("R", "RGT1", "1M", 20.0, PT_ - 4.5, lx=-7.4, ly=0.0)
s.wire(20.0, PT_, 20.0, PT_ - 0.69)
s.glabel("GND", 20.0, PT_ - 8.31, 90)
s.wire(20.0, PT_, 16.0, PT_)
s.wire(16.0, PT_, 16.0, YT)
s.wire(16.0, YT, t3a["g"][0], YT)

# V3A cathode: 4.7k || 25u
s.wire(92.0, t3a["k"][1], 92.0, YT + 12.0)
s.junction(92.0, YT + 12.0)
cathode_rc("RKT1", "4.7k", "CKT1", "25u", 92.0, YT + 12.0)

# Direct-coupled cathode follower V3B (unit=1, pins 6/7/8)
t3b = s.triode("V3B", "12AX7", 122.0, YT, unit=1)
s.wire(92.0, PT_, 108.0, PT_)
s.wire(108.0, PT_, 108.0, YT)
s.wire(108.0, YT, t3b["g"][0], YT)
s.wire(122.0, t3b["p"][1], 122.0, PT_ - 11.5)
s.glabel("B+2", 122.0, PT_ - 11.5, 90)
# Cathode load 470k to GND
s.wire(122.0, t3b["k"][1], 122.0, YT + 12.0)
s.junction(122.0, YT + 12.0)
s.sym("R", "RKT2", "470k", 122.0, YT + 15.81, lx=2.4, ly=0.0)
s.gnd(122.0, YT + 19.62)

# Follower output: .1u -> 220k -> Intensity (250k-A) in -45 V bias line
cl, cr = s.series_h("C", "CTO4", ".1u", 136.0, YT + 12.0)
s.wire(122.0, YT + 12.0, cl, YT + 12.0)
rl, rr = s.series_h("R", "RINT", "220k", 152.0, YT + 12.0)
s.wire(cr, YT + 12.0, rl, YT + 12.0)
s.wire(rr, YT + 12.0, 166.0, YT + 12.0)
s.sym("POT", "VR8", "250k-A", 166.0, YT + 15.81, lx=-11.6, ly=1.2)
s.wire(166.0, YT + 19.62, 166.0, YT + 23.0)
s.glabel("-45V", 166.0, YT + 23.0, 270)
s.wire(171.08, YT + 15.81, 180.0, YT + 15.81)
s.junction(180.0, YT + 15.81)
s.wire(180.0, YT + 15.81, 188.0, YT + 15.81)
s.glabel("BIAS GRID", 188.0, YT + 15.81, 0)
s.sym("C", "CINT", ".05u", 180.0, YT + 19.62, lx=2.6, ly=0.0)
s.gnd(180.0, YT + 23.43)
s.text("Intensity", 158.0, YT + 6.5, 1.3)

# ============================ POWER SUPPLY ========================
YPW = 216.0
BY = YPW + 6.0
s.text("Power supply — T1 (TR1-125P6A), 330-0-330 V AC, GZ34, L1 (TR2-125C3A)", 214, 176, 1.5)
pt = s.pt("T1", "125P6A", 224.0, YPW, lx=-6.35, ly=-12.5)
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

s.glabel("HT_A", 258.0, YPW - 14.0, 90)
s.wire(258.0, YPW - 14.0, 258.0, YPW - 11.5)
s.diode_tube("V7A", "GZ34", 258.0, YPW - 3.88, lx=-11.8)
s.glabel("HT_B", 270.0, YPW - 14.0, 90)
s.wire(270.0, YPW - 14.0, 270.0, YPW - 11.5)
s.diode_tube("V7B", "GZ34", 270.0, YPW - 3.88, lx=6.0)
s.wire(258.0, YPW + 3.74, 258.0, BY)
s.wire(270.0, YPW + 3.74, 270.0, BY)
s.wire(258.0, BY, 304.0, BY)
s.junction(270.0, BY)

# Parallel reservoir caps CF1 + CF2 (16u + 16u) -> B+1
s.junction(275.0, BY)
s.sym("C", "CF1", "16u", 275.0, BY + 3.81, lx=2.0, ly=0.0)
s.gnd(275.0, BY + 7.62)
s.junction(292.0, BY)
s.sym("C", "CF2", "16u", 292.0, BY + 3.81, lx=2.0, ly=0.0)
s.gnd(292.0, BY + 7.62)
s.junction(298.0, BY)
s.wire(298.0, BY, 298.0, BY - 4.0)
s.glabel("B+1", 298.0, BY - 4.0, 90)

# Choke L1 (125C3A) -> B+2 + CF3 (16u)
l1, r1 = s.choke("L1", "125C3A", 314.0, BY, lx=-6.0, ly=-6.4)
s.wire(304.0, BY, l1, BY)
s.wire(r1, BY, 336.0, BY)
s.junction(328.0, BY)
s.wire(328.0, BY, 328.0, BY - 4.0)
s.glabel("B+2", 328.0, BY - 4.0, 90)
s.junction(332.0, BY)
s.sym("C", "CF3", "16u", 332.0, BY + 3.81, lx=2.0, ly=0.0)
s.gnd(332.0, BY + 7.62)

# RD1 (10k 1W) -> B+3 + CF4 (16u)
l, r = s.series_h("R", "RD1", "10k 1W", 346.0, BY)
s.wire(336.0, BY, l, BY)
s.wire(r, BY, 362.0, BY)
s.junction(356.0, BY)
s.wire(356.0, BY, 356.0, BY - 4.0)
s.glabel("B+3", 356.0, BY - 4.0, 90)
s.junction(360.0, BY)
s.sym("C", "CF4", "16u", 360.0, BY + 3.81, lx=2.0, ly=0.0)
s.gnd(360.0, BY + 7.62)

# RD2 (10k 1W) -> B+4 + CF5 (16u)
l, r = s.series_h("R", "RD2", "10k 1W", 374.0, BY)
s.wire(362.0, BY, l, BY)
s.wire(r, BY, 390.0, BY)
s.junction(384.0, BY)
s.wire(384.0, BY, 384.0, BY - 4.0)
s.glabel("B+4", 384.0, BY - 4.0, 90)
s.sym("C", "CF5", "16u", 390.0, BY + 3.81, lx=2.0, ly=0.0)
s.gnd(390.0, BY + 7.62)

# ============================ BIAS SUPPLY =========================
YBI = 260.0
s.text("Bias supply — 100k 5% off HT_A, diode, 25 µF 50 V (+ to ground), 43k 5% bleeder → −45 V", 214, 250, 1.4)
s.glabel("HT_A", 214.0, YBI, 180)
l, r = s.series_h("R", "RB1", "100k 5%", 228.0, YBI)
s.wire(214.0, YBI, l, YBI)
s.wire(r, YBI, 240.0, YBI)
s.sym("DIODE_SS", "D1", "diode", 245.08, YBI, lx=-3.4, ly=-5.6, rot=180, label_rot=0)
s.wire(250.16, YBI, 264.0, YBI)
s.junction(264.0, YBI)
s.sym("C", "CB1", "25u", 264.0, YBI + 3.81, lx=2.2, ly=0.0)
s.gnd(264.0, YBI + 7.62)
s.wire(264.0, YBI, 276.0, YBI)
s.junction(276.0, YBI)
s.sym("R", "RB2", "43k 5%", 276.0, YBI + 3.81, lx=2.2, ly=0.0)
s.gnd(276.0, YBI + 7.62)
s.wire(276.0, YBI, 290.0, YBI)
s.glabel("-45V", 290.0, YBI, 0)

s.note(
    "Drawn from the published Fender 'Vibrolux' Model 6G11 (I-FA, marked 'P/B') facts; "
    "not a trace. Heaters, mains cord (117 V AC), 2 A fuse, AC/ground switches, pilot lamp "
    "and tremolo pedal jack are omitted here (listed in bom.yaml)."
)

s.write(OUT)
print(f"wrote {OUT}")
