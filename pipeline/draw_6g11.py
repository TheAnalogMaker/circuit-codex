#!/usr/bin/env python3
"""Generate amps/6g11/schematic.kicad_sch from the stage-template library.

Values per the published Fender "Vibrolux" Model 6G11 schematic and layout
(drawing code I-FA, marked "P/B") — see amps/6g11/meta.yaml. Redrawn from
circuit facts; never a trace of a factory drawing.

Sheet layout:
  - Top left / middle left: Normal (V1A/V1B) and Bright (V2A/V2B) channels,
    each with two switched input jacks (68k stoppers, 1M leak on jack 1's tip),
    a tapped-ladder tone stack (350k with 70k tap, 250k-A Bass rheostat with
    bare CW lug per the layout page, 6.8k foot, .005u cold-lug bleed), a 1M-A
    Volume pot (plus 47p bright cap on Bright), and recovery stages sharing an
    820R || 25u cathode (KR). Normal V1A carries the .003u plate shunt.
  - Top centre-right: long-tailed-pair phase inverter (V4, 12AX7).
  - Top right: push-pull fixed-bias 6L6GC output pair (V5/V6) with 470R 1W
    screen stoppers, output transformer T2 (TR3-45217), and main (shorting)
    + extension speaker jacks.
  - Bottom left: bias-vary tremolo (V3A oscillator + V3B direct-coupled
    cathode follower; both excluded from netlist.cir), grounded tremolo pedal
    jack, 3.5M-RA Speed rheostat (wiper strapped to CCW per layout) + 100k,
    220k -> .1u follower feed into the 250k-A Intensity control in the -45 V
    bias line.
  - Bottom right: mains side (AC switch, 2 A fuse, two-position SPDT ground
    switch + .05u 600V cap; no standby switch), power supply (T1 = TR1-125P6A,
    330-0-330 V AC, GZ34 full-wave, two parallel 16u 450V reservoir
    caps, choke L1 = TR2-125C3A, 10k 1W droppers), -45 V fixed-bias supply
    (100k 5%, diode, 25u 50V + to ground, 43k 5% bleeder), and 6.3 V pilot lamp.

Rails: B+1 = +365 V (reservoir / OT CT), B+2 = +364 V (screens / tremolo),
B+3 = +310 V (phase inverter), B+4 = +275 V (preamp), -45 V (bias supply) and
NBIAS (-45 V bias line feeding the 6L6GC grid leaks). Preamp socket unit
assignments match the I-FA layout page: each bottle's first section (V1A, V2A,
V3A, V4A) sits on pins 1/2/3 (unit=2) and second section (V1B, V2B, V3B, V4B)
on pins 6/7/8 (unit=1).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "6g11" / "schematic.kicad_sch"
s = Sch()

VX = 58.0          # channel input triode x


def cathode_rc(rref, rval, cref, cval, x, ytop, dx=8.0):
    """Cathode R || C to ground with clear label offset."""
    s.sym("R", rref, rval, x, ytop + 3.81, lx=-9.2, ly=0.0)
    s.sym("C", cref, cval, x + dx, ytop + 3.81)
    s.wire(x, ytop, x + dx, ytop)
    s.wire(x, ytop + 7.62, x + dx, ytop + 7.62)
    s.gnd(x, ytop + 7.62)


def input_stage(ch, y, j1, j2, r1, r2, rleak, vref, vval, rkref, ckref, shunt=None):
    """Two switched jacks -> 68k stoppers -> triode (unit=2, pins 1/2/3), with
    1M leak at jack 1's tip. Jack 2's contact rests on jack 1's tip and jack 1's
    contact rests on ground (both I-FA pages)."""
    gb = 44.0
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

    t = s.triode(vref, vval, VX, y, unit=2)
    s.wire(gb, y, t["g"][0], y)

    # Cathode 1.5k || 25u 25V
    s.wire(VX, y + 7.62, VX, y + 10.5)
    cathode_rc(rkref, "1.5k", ckref, "25u", VX, y + 10.5)

    # Plate load 100k up to B+4 (with optional .003u treble shunt on Normal)
    px, py = t["p"]
    tee = py - 3.48
    s.wire(px, py, px, tee)
    rl_ref = "RL1" if vref == "V1A" else "RL3"
    s.sym("R", rl_ref, "100k", px, tee - 3.81, lx=2.4, ly=0.0)
    s.wire(px, tee - 7.62, px, tee - 10.62)
    s.glabel("B+4", px, tee - 10.62, 90)
    if shunt:
        sx = px - 10.0
        s.sym("C", shunt, ".003u", sx, tee - 3.81, lx=-9.0, ly=0.0)
        s.wire(sx, tee, px, tee)
        s.wire(sx, tee - 7.62, px, tee - 7.62)
        s.junction(px, tee)
        s.junction(px, tee - 7.62)
    return t, tee


def channel_tone_and_recovery(
    y, tee,
    rs_ref, ct1_ref, ct2_ref, ct3_ref, ct4_ref,
    vr_bass, rb_ref, vr_treb, vr_vol,
    vref, rl_ref, rm_ref,
    bright_cap=None, share_cathode_here=False,
):
    """Tapped-ladder tone stack (bare CW lug on Bass per layout page) -> 1M-A
    Volume (opt. 47p bright cap) -> recovery triode (unit=1, pins 6/7/8) ->
    220k mixer -> MIX."""
    tb_y = tee - 8.0
    a_y = tee + 9.62          # slope foot node
    c_y = a_y + 7.62          # bass foot node

    s.junction(VX, tee)
    s.wire(VX, tee, 78, tee)
    s.junction(78, tee)
    # Treble branch: IN -> 250p -> Treble pot pin 1 (hot)
    s.wire(78, tee, 78, tb_y)
    cl1, cr1 = s.series_h("C", ct1_ref, "250p", 92, tb_y)
    s.wire(78, tb_y, cl1, tb_y)
    vr_cy = tb_y + 3.81
    treb_x = 132.0
    s.sym("POT_TAP", vr_treb, "350k-70k tap", treb_x, vr_cy, lx=2.6, ly=-3.2)
    s.wire(cr1, tb_y, treb_x, tb_y)
    tap_y = vr_cy + 1.524     # pin 4 at (treb_x - 5.08, tap_y)

    # Slope: IN -> 100k -> node A
    s.wire(78, tee, 78, tee + 1.0)
    s.sym("R", rs_ref, "100k", 78, tee + 4.81, lx=-9.2, ly=0.0)
    s.wire(78, tee + 8.62, 78, a_y)
    s.wire(78, a_y, 88, a_y)
    s.junction(88, a_y)

    # Node A -> .1u -> node B (tap + Bass wiper)
    cl2, cr2 = s.series_h("C", ct2_ref, ".1u", 98, a_y)
    s.wire(88, a_y, cl2, a_y)
    s.wire(cr2, a_y, 108, a_y)
    s.wire(108, a_y, 108, tap_y)
    s.wire(108, tap_y, treb_x - 5.08, tap_y)

    # Node A -> .05u -> node C (Bass foot)
    s.sym("C", ct3_ref, ".05u", 88, a_y + 3.81, lx=-8.4, ly=0.0)

    # Bass rheostat, lug for lug as the layout wires it: wiper (pin 2) on the
    # tap node, CCW lug (pin 3) on the 6.8k foot, CW lug (pin 1) bare (waived
    # in pipeline/sch_open_pins.yaml).
    bass_x = 114.0
    vr_by = a_y + 3.81
    s.sym("POT", vr_bass, "250k-A", bass_x, vr_by, lx=-8.0, ly=-0.6)
    s.wire(bass_x + 5.08, vr_by, 121.0, vr_by)
    s.wire(121.0, vr_by, 121.0, tap_y)
    s.junction(121.0, tap_y)
    s.wire(88, c_y, bass_x, c_y)
    s.junction(101, c_y)
    s.sym("R", rb_ref, "6.8k", 101, c_y + 3.81, lx=2.4, ly=0.6)
    s.gnd(101, c_y + 7.62)

    # Treble cold lug (pin 3) -> .005u -> GND
    s.wire(treb_x, vr_cy + 3.81, treb_x, tee + 2.0)
    s.sym("C", ct4_ref, ".005u", treb_x, tee + 5.81, lx=2.4, ly=0.0)
    s.gnd(treb_x, a_y)

    # Treble wiper -> Volume pot top (1M-A); optional 47p bright cap top-to-wiper
    w_y = vr_cy
    vol_x = 156.0
    vol_cy = w_y + 3.81
    s.wire(treb_x + 5.08, w_y, vol_x, w_y)
    s.sym("POT", vr_vol, "1M-A", vol_x, vol_cy, lx=-10.0, ly=0.6)
    s.wire(vol_x, vol_cy + 3.81, vol_x, vol_cy + 7.5)
    s.gnd(vol_x, vol_cy + 7.5)

    # Recovery triode (unit=1, pins 6/7/8)
    vx2 = 188.0
    t2 = s.triode(vref, "7025", vx2, y, unit=1)
    s.wire(vol_x + 5.08, vol_cy, 174.0, vol_cy)
    s.wire(174.0, vol_cy, 174.0, y)
    s.wire(174.0, y, t2["g"][0], y)

    if bright_cap:
        by = w_y - 6.0
        s.junction(vol_x, w_y)
        s.wire(vol_x, w_y, vol_x, by)
        clb, crb = s.series_h("C", bright_cap, "47p", 163.0, by)
        s.wire(vol_x, by, clb, by)
        s.wire(crb, by, 170.0, by)
        s.wire(170.0, by, 170.0, vol_cy)
        s.junction(170.0, vol_cy)

    # Cathode -> KR (shared 820R || 25u 25V under Bright V2B)
    s.wire(vx2, y + 7.62, vx2, y + 11.0)
    if share_cathode_here:
        cathode_rc("RK3", "820", "CK3", "25u", vx2, y + 11.0)
        s.junction(vx2, y + 11.0)
        s.wire(vx2, y + 11.0, vx2 - 6.0, y + 11.0)
        s.glabel("KR", vx2 - 6.0, y + 11.0, 180)
    else:
        s.glabel("KR", vx2, y + 11.0, 270)

    # Plate load 100k -> B+4; tee -> 220k mixer -> MIX
    px2, py2 = t2["p"]
    tee2 = py2 - 3.48
    s.wire(px2, py2, px2, tee2)
    s.sym("R", rl_ref, "100k", px2, tee2 - 3.81, lx=2.4, ly=0.0)
    s.wire(px2, tee2 - 7.62, px2, tee2 - 10.62)
    s.glabel("B+4", px2, tee2 - 10.62, 90)
    s.junction(px2, tee2)
    ml, mr = s.series_h("R", rm_ref, "220k", 204.0, tee2)
    s.wire(px2, tee2, ml, tee2)
    s.wire(mr, tee2, 214.0, tee2)
    return tee2


# ============================ CHANNELS ============================
s.text("Normal channel — V1 (7025)", 10, 20, 1.5)
_, tee_n = input_stage("Norm.", 54.0, "JN1", "JN2", "R1", "R2", "RG1", "V1A", "7025", "RK1", "CK1", shunt="CS1")
m_n = channel_tone_and_recovery(
    54.0, tee_n,
    "RSN", "CTN1", "CTN2", "CTN3", "CTN4",
    "VR1", "RBN", "VR2", "VR3",
    "V1B", "RL2", "RM1",
    bright_cap=None, share_cathode_here=False,
)

s.text("Bright channel — V2 (7025), 47 pF bright cap across Volume", 10, 98, 1.5)
_, tee_b = input_stage("Bright", 132.0, "JB1", "JB2", "R3", "R4", "RG2", "V2A", "7025", "RK2", "CK2", shunt=None)
m_b = channel_tone_and_recovery(
    132.0, tee_b,
    "RSB", "CTB1", "CTB2", "CTB3", "CTB4",
    "VR4", "RBB", "VR5", "VR6",
    "V2B", "RL4", "RM2",
    bright_cap="CBR1", share_cathode_here=True,
)

# Join both channels' 220k mixers
MIX_Y = m_n
s.wire(214.0, m_n, 214.0, m_b)
s.junction(214.0, MIX_Y)

# ============================ PHASE INVERTER (V4) =================
s.text("Phase inverter — V4 (12AX7) long-tailed pair", 224, 20, 1.5)
XPI = 278.0
YPH = 54.0         # V4A hot (unit=2, pins 1/2/3)
YPB = 114.0        # V4B cold (unit=1, pins 6/7/8)

# .005u coupler from mixer junction to V4A grid
cl, cr = s.series_h("C", "CPI", ".005u", 228.0, MIX_Y)
s.wire(214.0, MIX_Y, cl, MIX_Y)
s.wire(cr, MIX_Y, 240.0, MIX_Y)
s.wire(240.0, MIX_Y, 240.0, YPH)

t4a = s.triode("V4A", "12AX7", XPI, YPH, unit=2)
t4b = s.triode("V4B", "12AX7", XPI, YPB, unit=1)
s.wire(240.0, YPH, t4a["g"][0], YPH)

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
JY = 84.0
s.wire(XPI, t4a["k"][1], XPI, t4a["k"][1] + 2.5)
s.wire(XPI, t4a["k"][1] + 2.5, XPI - 10.0, t4a["k"][1] + 2.5)
s.wire(XPI - 10.0, t4a["k"][1] + 2.5, XPI - 10.0, t4b["k"][1] + 2.5)
s.wire(XPI - 10.0, t4b["k"][1] + 2.5, XPI, t4b["k"][1] + 2.5)
s.wire(XPI, t4b["k"][1], XPI, t4b["k"][1] + 2.5)
s.junction(XPI - 10.0, JY)
l, r = s.series_h("R", "RTAIL", "820", XPI - 16.0, JY)
s.wire(XPI - 10.0, JY, r, JY)
s.wire(l, JY, 250.0, JY)
s.junction(250.0, JY)

# Grid leaks (1M each) from grids to tail junction JPI
s.junction(250.0, YPH)
s.sym("R", "RGA", "1M", 250.0, 69.0, lx=-7.6, ly=0.0)
s.wire(250.0, YPH, 250.0, 65.19)
s.wire(250.0, 72.81, 250.0, JY)
s.sym("R", "RGB", "1M", 250.0, 99.0, lx=-7.6, ly=0.0)
s.wire(250.0, JY, 250.0, 95.19)
s.wire(250.0, 102.81, 250.0, YPB)
s.junction(250.0, YPB)

# Tail 6.8k from JPI left to NFB node (x=230, y=JY)
l, r = s.series_h("R", "RT2", "6.8k", 240.0, JY)
s.wire(250.0, JY, r, JY)
s.wire(l, JY, 230.0, JY)
s.junction(230.0, JY)
# 1.5k foot to ground
s.sym("R", "RNF1", "1.5k", 230.0, JY + 6.5, lx=-8.8, ly=0.0)
s.wire(230.0, JY, 230.0, JY + 2.69)
s.gnd(230.0, JY + 10.31)
# 56k NFB from speaker hot line
s.sym("R", "RNFB", "56k", 230.0, JY - 6.5, lx=-8.2, ly=0.0)
s.wire(230.0, JY, 230.0, JY - 2.69)
s.wire(230.0, JY - 10.31, 230.0, JY - 13.0)
s.glabel("SPKR", 230.0, JY - 13.0, 90)
# .1u 200V feedback coupler from NFB to V4B grid
s.wire(230.0, JY, 222.0, JY)
s.wire(222.0, JY, 222.0, YPB)
cl, cr = s.series_h("C", "CNFB", ".1u", 236.0, YPB)
s.wire(222.0, YPB, cl, YPB)
s.wire(cr, YPB, 250.0, YPB)
s.wire(250.0, YPB, t4b["g"][0], YPB)

# ============================ OUTPUT STAGE (V5/V6) ================
s.text("Output stage — 2× 6L6GC fixed bias (−45 V), 470 Ω 1 W screens", 300, 20, 1.5)
teeA = YPH - 11.1
teeC = YPB - 11.1
s.junction(XPI, teeA)
s.junction(XPI, teeC)
s.wire(XPI, teeA, 298.0, teeA)
s.wire(XPI, teeC, 298.0, teeC)

# 100p cross-plate damping cap
s.junction(294.0, teeA)
s.junction(294.0, teeC)
s.wire(294.0, teeA, 294.0, 69.0)
s.sym("C", "CPP", "100p", 294.0, 72.81, lx=-8.8, ly=0.0)
s.wire(294.0, 76.62, 294.0, teeC)

# .1u couplers to V5/V6 grids
cl, cr = s.series_h("C", "C1", ".1u", 310.0, teeA)
s.wire(298.0, teeA, cl, teeA)
s.wire(cr, teeA, 324.0, teeA)
s.wire(324.0, teeA, 324.0, 60.0)

cl, cr = s.series_h("C", "C2", ".1u", 310.0, teeC)
s.wire(298.0, teeC, cl, teeC)
s.wire(cr, teeC, 324.0, teeC)
s.wire(324.0, teeC, 324.0, 128.0)

XO = 354.0
for gy, vref, glref, scref in [(60.0, "V5", "RG5", "RSC1"), (128.0, "V6", "RG6", "RSC2")]:
    s.wire(324.0, gy, XO - 7.62, gy)
    p = s.pentode(vref, "6L6GC", XO, gy)
    s.junction(332.0, gy)
    s.sym("R", glref, "220k 5%", 332.0, gy + 6.5, lx=2.6, ly=0.6)
    s.wire(332.0, gy, 332.0, gy + 2.69)
    s.wire(332.0, gy + 10.31, 332.0, gy + 13.5)
    s.glabel("NBIAS", 332.0, gy + 13.5, 270)
    # 470R 1W screen stopper to B+2
    sl, sr = s.series_h("R", scref, "470 1W", p["g2"][0] + 10.0, p["g2"][1])
    s.wire(p["g2"][0], p["g2"][1], sl, p["g2"][1])
    s.wire(sr, p["g2"][1], p["g2"][0] + 17.5, p["g2"][1])
    s.glabel("B+2", p["g2"][0] + 17.5, p["g2"][1], 0)
    s.gnd(XO, p["k"][1])

# Output transformer T2 (TR3-45217) + speaker jacks (JSPK shorting, JEXT parallel)
s.sym("OT_PP", "T2", "45217", 404.0, 94.0, lx=-6.35, ly=-14.0)
s.wire(XO, 60.0 - 8.255, XO, 46.0)
s.wire(XO, 46.0, 395.11, 46.0)
s.wire(395.11, 46.0, 395.11, 88.92)
s.wire(XO, 128.0 - 8.255, XO, 114.0)
s.wire(XO, 114.0, 389.0, 114.0)
s.wire(389.0, 114.0, 389.0, 99.08)
s.wire(389.0, 99.08, 395.11, 99.08)
s.wire(395.11, 94.0, 385.0, 94.0)
s.glabel("B+1", 385.0, 94.0, 180)
s.wire(412.89, 91.46, 422.0, 91.46)
s.junction(422.0, 91.46)
s.wire(422.0, 91.46, 422.0, 86.0)
s.glabel("SPKR", 422.0, 86.0, 90)
s.wire(412.89, 96.54, 422.0, 96.54)
s.gnd(422.0, 96.54, 0)

jspk = s.jack_sw("JSPK", "speaker", 438.0, 94.0, lx=3.8, ly=-2.5)
jext = s.jack("JEXT", "ext. speaker", 438.0, 110.0, lx=3.8, ly=-2.5)
s.wire(422.0, 91.46, jspk["tip"][0], 91.46)
s.junction(426.0, 91.46)
s.wire(426.0, 91.46, 426.0, 107.46)
s.wire(426.0, 107.46, jext["tip"][0], 107.46)
s.wire(jspk["sleeve"][0], 96.54, 429.0, 96.54)
s.gnd(429.0, 96.54, 270)
s.wire(jspk["norm"][0], 94.0, 429.0, 94.0)
s.wire(429.0, 94.0, 429.0, 96.54)
s.junction(429.0, 96.54)
s.wire(jext["sleeve"][0], 112.54, 429.0, 112.54)
s.gnd(429.0, 112.54, 270)

# ============================ TREMOLO (V3) ========================
YT = 226.0
PT_ = YT - 11.1
s.text("Bias-vary tremolo — V3 (12AX7): oscillator + direct-coupled follower (excluded from DC model)", 10, 174, 1.5)
t3a = s.triode("V3A", "12AX7", 104.0, YT, unit=2)
s.wire(104.0, t3a["p"][1], 104.0, PT_)
s.sym("R", "RLT", "470k", 104.0, PT_ - 4.5, lx=2.4, ly=0.0)
s.wire(104.0, PT_, 104.0, PT_ - 0.69)
s.wire(104.0, PT_ - 8.31, 104.0, PT_ - 11.5)
s.glabel("B+2", 104.0, PT_ - 11.5, 90)
s.junction(104.0, PT_)

# Phase-shift ladder (right to left): .02 -> .01 -> .01 -> V3A grid
cl, cr = s.series_h("C", "CTO1", ".02u", 90.0, PT_)
s.wire(cr, PT_, 104.0, PT_)
s.wire(78.0, PT_, cl, PT_)
s.junction(78.0, PT_)
cl, cr = s.series_h("C", "CTO2", ".01u", 66.0, PT_)
s.wire(cr, PT_, 78.0, PT_)
s.wire(54.0, PT_, cl, PT_)
s.junction(54.0, PT_)
cl, cr = s.series_h("C", "CTO3", ".01u", 40.0, PT_)
s.wire(cr, PT_, 54.0, PT_)
s.wire(26.0, PT_, cl, PT_)

# Speed control: 3.5M-RA rheostat (CW on OSC2, wiper strapped to CCW per layout)
# in series with 100k (RSPD) to GND
s.sym("POT", "VR7", "3.5M-RA · Speed", 78.0, PT_ - 6.0, rot=180, lx=2.6, ly=-4.0)
s.wire(78.0, PT_, 78.0, PT_ - 2.19)
s.wire(72.92, PT_ - 6.0, 72.92, PT_ - 9.81)
s.wire(72.92, PT_ - 9.81, 78.0, PT_ - 9.81)
s.junction(78.0, PT_ - 9.81)
s.sym("R", "RSPD", "100k", 78.0, PT_ - 16.0, lx=2.6, ly=0.0)
s.wire(78.0, PT_ - 9.81, 78.0, PT_ - 12.19)
s.gnd(78.0, PT_ - 19.81, 90)

# Tremolo pedal jack (chassis-grounded sleeve, tip on OSC1 = CTO2/CTO3/RGT2)
jped = s.jack("JPED", "tremolo pedal", 42.0, PT_ - 13.0, mirror=True, lx=-14.0, ly=-5.5)
s.wire(jped["tip"][0], jped["tip"][1], 54.0, jped["tip"][1])
s.wire(54.0, jped["tip"][1], 54.0, PT_)
s.wire(jped["sleeve"][0], jped["sleeve"][1], 50.0, jped["sleeve"][1])
s.gnd(50.0, jped["sleeve"][1], 0)

# Middle node OSC1 -> 1M (RGT2) down below grid line -> V3A cathode
s.wire(54.0, PT_, 54.0, YT + 4.19)
s.sym("R", "RGT2", "1M", 54.0, YT + 8.0, lx=-7.4, ly=0.0)
s.wire(54.0, YT + 11.81, 54.0, YT + 14.0)
s.wire(54.0, YT + 14.0, 104.0, YT + 14.0)

# Grid node -> V3A grid and 1M (RGT1) to GND
s.wire(26.0, PT_, 26.0, YT)
s.junction(26.0, YT)
s.wire(26.0, YT, t3a["g"][0], YT)
s.sym("R", "RGT1", "1M", 26.0, YT + 6.5, lx=-7.4, ly=0.0)
s.wire(26.0, YT, 26.0, YT + 2.69)
s.gnd(26.0, YT + 10.31)

# V3A cathode: 4.7k || 25u 25V
s.wire(104.0, t3a["k"][1], 104.0, YT + 14.0)
s.junction(104.0, YT + 14.0)
cathode_rc("RKT1", "4.7k", "CKT1", "25u", 104.0, YT + 14.0)

# Direct-coupled cathode follower V3B (unit=1, pins 6/7/8)
t3b = s.triode("V3B", "12AX7", 138.0, YT, unit=1)
s.wire(104.0, PT_, 122.0, PT_)
s.wire(122.0, PT_, 122.0, YT)
s.wire(122.0, YT, t3b["g"][0], YT)
s.wire(138.0, t3b["p"][1], 138.0, PT_ - 11.5)
s.glabel("B+2", 138.0, PT_ - 11.5, 90)
# Cathode load 470k to GND
s.wire(138.0, t3b["k"][1], 138.0, YT + 12.0)
s.junction(138.0, YT + 12.0)
s.sym("R", "RKT2", "470k", 138.0, YT + 15.81, lx=-9.8, ly=0.0)
s.gnd(138.0, YT + 19.62)

# Follower output (both I-FA pages): V3B cathode -> 220k (RINT) -> .1u (CTO4)
# -> Intensity (VR8, 250k-A) CW lug; CCW lug on -45 V supply; wiper -> CINT
# (.05u 200V) to GND and NBIAS to the 6L6GC 220k grid leaks.
rl, rr = s.series_h("R", "RINT", "220k", 154.0, YT + 12.0)
s.wire(138.0, YT + 12.0, rl, YT + 12.0)
cl, cr = s.series_h("C", "CTO4", ".1u", 170.0, YT + 12.0)
s.wire(rr, YT + 12.0, cl, YT + 12.0)
s.wire(cr, YT + 12.0, 186.0, YT + 12.0)
s.sym("POT", "VR8", "250k-A · Intensity", 186.0, YT + 15.81, lx=-14.0, ly=1.6)
s.wire(186.0, YT + 19.62, 186.0, YT + 24.0)
s.glabel("-45V", 186.0, YT + 24.0, 270)
s.wire(191.08, YT + 15.81, 202.0, YT + 15.81)
s.junction(202.0, YT + 15.81)
s.wire(202.0, YT + 15.81, 210.0, YT + 15.81)
s.glabel("NBIAS", 210.0, YT + 15.81, 0)
s.sym("C", "CINT", ".05u", 202.0, YT + 19.62, lx=2.6, ly=0.0)
s.gnd(202.0, YT + 23.43)

# ============================ POWER SUPPLY & MAINS ================
YPW = 212.0
BY = YPW + 8.0
s.text("Power supply — T1 (TR1-125P6A), 330-0-330 V AC, GZ34, L1 (TR2-125C3A)", 236, 174, 1.5)

# Mains side (both I-FA pages): AC switch in one lead, 2 A fuse in the other,
# two-position SPDT ground switch with .05-600 on the cord side of both (no
# standby switch).
pt = s.pt("T1", "125P6A", 296.0, YPW, lx=-6.35, ly=-12.5)
s.glabel("MAINS A", 238.0, YPW - 5.08, 180)
swl, swr = s.switch("SW1", "AC switch", 264.0, YPW - 5.08, lx=-5.2, ly=-5.5)
s.wire(238.0, YPW - 5.08, swl, YPW - 5.08)
s.wire(swr, YPW - 5.08, pt["pri1"][0], YPW - 5.08)

s.glabel("MAINS B", 238.0, YPW + 5.08, 180)
fl1, fr1 = s.fuse("F1", "2 A", 264.0, YPW + 5.08, lx=-2.4, ly=4.5)
s.wire(238.0, YPW + 5.08, fl1, YPW + 5.08)
s.wire(fr1, YPW + 5.08, pt["pri2"][0], YPW + 5.08)

YG = YPW + 24.0
s.gnd(248.0, YG)
cgl, cgr = s.series_h("C", "CGND", ".05u", 256.0, YG)
s.wire(248.0, YG, cgl, YG)
s.sym("SWITCH", "SW2", "ground switch", 270.0, YG, lx=-3.2, ly=-6.0)
s.wire(cgr, YG, 264.92, YG)
s.junction(248.0, YPW - 5.08)
s.wire(248.0, YPW - 5.08, 248.0, YG - 9.0)
s.wire(248.0, YG - 9.0, 275.08, YG - 9.0)
s.wire(275.08, YG - 9.0, 275.08, YG)           # upper contact (made, as drawn)
s.junction(242.0, YPW + 5.08)
s.wire(242.0, YPW + 5.08, 242.0, YG + 8.0)
s.wire(242.0, YG + 8.0, 275.08, YG + 8.0)
s.wire(275.08, YG + 8.0, 275.08, YG + 4.0)     # lower contact: open end

s.wire(pt["ht_a"][0], pt["ht_a"][1], pt["ht_a"][0] + 4, pt["ht_a"][1])
s.glabel("HT_A", pt["ht_a"][0] + 4, pt["ht_a"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], pt["ht_b"][0] + 4, pt["ht_b"][1])
s.glabel("HT_B", pt["ht_b"][0] + 4, pt["ht_b"][1], 0)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], pt["ht_ct"][0] + 4, pt["ht_ct"][1])
s.gnd(pt["ht_ct"][0] + 4, pt["ht_ct"][1])

# GZ34 full-wave rectifier
s.glabel("HT_A", 326.0, YPW - 14.0, 90)
s.wire(326.0, YPW - 14.0, 326.0, YPW - 11.5)
s.diode_tube("V7A", "GZ34", 326.0, YPW - 3.88, lx=-11.8)
s.glabel("HT_B", 340.0, YPW - 14.0, 90)
s.wire(340.0, YPW - 14.0, 340.0, YPW - 11.5)
s.diode_tube("V7B", "GZ34", 340.0, YPW - 3.88, lx=6.0)
s.wire(326.0, YPW + 3.74, 326.0, BY)
s.wire(340.0, YPW + 3.74, 340.0, BY)
s.wire(326.0, BY, 378.0, BY)
s.junction(340.0, BY)

# Two parallel 16u 450V reservoir caps (CF1 + CF2) -> B+1
s.junction(346.0, BY)
s.sym("C", "CF1", "16u", 346.0, BY + 3.81, lx=2.0, ly=0.0)
s.gnd(346.0, BY + 7.62)
s.junction(366.0, BY)
s.sym("C", "CF2", "16u", 366.0, BY + 3.81, lx=2.0, ly=0.0)
s.gnd(366.0, BY + 7.62)
s.junction(356.0, BY)
s.wire(356.0, BY, 356.0, BY - 5.0)
s.glabel("B+1", 356.0, BY - 5.0, 90)

# Choke L1 (125C3A) -> B+2 + CF3 (16u 450V)
l1, r1 = s.choke("L1", "125C3A", 388.0, BY, lx=-6.0, ly=-6.4)
s.wire(378.0, BY, l1, BY)
s.wire(r1, BY, 412.0, BY)
s.junction(402.0, BY)
s.wire(402.0, BY, 402.0, BY - 5.0)
s.glabel("B+2", 402.0, BY - 5.0, 90)
s.junction(408.0, BY)
s.sym("C", "CF3", "16u", 408.0, BY + 3.81, lx=2.0, ly=0.0)
s.gnd(408.0, BY + 7.62)

# RD1 (10k 1W) -> B+3 + CF4 (16u 450V)
l, r = s.series_h("R", "RD1", "10k 1W", 424.0, BY)
s.wire(412.0, BY, l, BY)
s.wire(r, BY, 444.0, BY)
s.junction(436.0, BY)
s.wire(436.0, BY, 436.0, BY - 5.0)
s.glabel("B+3", 436.0, BY - 5.0, 90)
s.junction(442.0, BY)
s.sym("C", "CF4", "16u", 442.0, BY + 3.81, lx=2.0, ly=0.0)
s.gnd(442.0, BY + 7.62)

# RD2 (10k 1W) -> B+4 + CF5 (16u 450V)
l, r = s.series_h("R", "RD2", "10k 1W", 458.0, BY)
s.wire(444.0, BY, l, BY)
s.wire(r, BY, 476.0, BY)
s.junction(470.0, BY)
s.wire(470.0, BY, 470.0, BY - 5.0)
s.glabel("B+4", 470.0, BY - 5.0, 90)
s.sym("C", "CF5", "16u", 476.0, BY + 3.81, lx=2.0, ly=0.0)
s.gnd(476.0, BY + 7.62)

# ============================ BIAS SUPPLY & PILOT LAMP ============
YBI = 266.0
s.text("Bias supply — 100k 5% off HT_A, diode, 25 µF 50 V (+ to ground), 43k 5% bleeder → −45 V", 300, 253, 1.35)
s.glabel("HT_A", 302.0, YBI, 180)
l, r = s.series_h("R", "RB1", "100k 5%", 318.0, YBI)
s.wire(302.0, YBI, l, YBI)
s.wire(r, YBI, 331.0, YBI)
s.sym("DIODE_SS", "D1", "diode", 336.08, YBI, lx=-3.4, ly=-5.6, rot=180, label_rot=0)
s.wire(341.16, YBI, 358.0, YBI)
s.junction(358.0, YBI)
s.sym("C", "CB1", "25u", 358.0, YBI + 3.81, lx=2.2, ly=0.0)
s.gnd(358.0, YBI + 7.62)
s.wire(358.0, YBI, 378.0, YBI)
s.junction(378.0, YBI)
s.sym("R", "RB2", "43k 5%", 378.0, YBI + 3.81, lx=2.2, ly=0.0)
s.gnd(378.0, YBI + 7.62)
s.wire(378.0, YBI, 394.0, YBI)
s.glabel("-45V", 394.0, YBI, 0)

# 6.3 V pilot light across the heater leads
PLX = 434.0
s.glabel("HTR A", PLX, YBI - 7.5, 90)
s.wire(PLX, YBI - 7.5, PLX, YBI - 5.08)
s.lamp("PL1", "6.3 V", PLX, YBI)
s.wire(PLX, YBI + 5.08, PLX, YBI + 7.5)
s.glabel("HTR B", PLX, YBI + 7.5, 270)

s.note(
    "Drawn from the published Fender 'Vibrolux' Model 6G11 (I-FA, marked 'P/B') facts; "
    "not a trace. Both Bass pots (VR1, VR4) leave their CW lug bare as wired on the layout page; "
    "CINT's 200 V rating is printed on the layout only. V3B's plate prints 364 V on the schematic, 365 V on the layout. The pedal jack's ground is inferred. "
    "Omitted: the 6.3 V heater winding (centre tap grounded), the 5 V rectifier filament winding, "
    "tube heaters and the loudspeaker. Jacks are drawn with nothing plugged in."
)

s.write(OUT)
print(f"wrote {OUT}")
