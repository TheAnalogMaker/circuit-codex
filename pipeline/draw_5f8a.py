#!/usr/bin/env python3
"""Generate amps/5f8a/schematic.kicad_sch from the stage-template library.

Values per the published 5F8-A (I-EG) drawing (see amps/5f8a/meta.yaml).

Rails, in the netlist's names and the drawing's printed figures:
  B+1 = +397 V   reservoir, 5881 plates, output-transformer centre tap
  B+2 = +395 V   screens, after the 14684 choke
  B+3 = +355 V   phase-inverter plate supply, after the 4.7 kΩ
  B+4 = +295 V   every preamp plate load and the cathode-follower plate
  -41 V          the fixed-bias grid line

The output stage is four 5881s in two PARALLEL PAIRS, which is the whole point
of this circuit and the thing that must not be flattened into a plain push-pull
pair: each phase drives two bottles whose plates, and whose cathodes, are
common, and the 1500 Ω stopper sits BETWEEN the pair's two grids rather than in
series with the coupler (on the factory board it bridges socket to socket).

The heaters and pilot light are omitted here; the board layout draws them. The
mains parts and the standby switch are drawn from both I-EG pages.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "5f8a" / "schematic.kicad_sch"
s = Sch()


def slide(since: int, dx: float, dy: float = 0.0) -> None:
    """Move a finished block, everything drawn since item `since`, as one piece."""
    s.items[since:] = [(k, [(x + dx, y + dy) for x, y in p], e) for k, p, e in s.items[since:]]


# ---- V1 12AY7, bright + normal channels, shared 820R/250u cathode -------
# Two switched jacks a channel, a 68k from each tip to the grid, 1M at jack 1's
# tip. Jack 2's contact rests on jack 1's tip and jack 1's on ground, as both
# I-EG pages draw them.
for y, ch, j1, j2, r1, r2, gref, pref, plref, cref, vref, mref in [
        (92,  "bright", "J1", "J2", "R1s", "R2s", "RG1", "V1A", "RL1", "C1", "VR1", "RM1"),
        (132, "normal", "J3", "J4", "R3s", "R4s", "RG2", "V1B", "RL2", "C2", "VR2", "RM2")]:
    gb = 39.5                            # grid-bus x
    ja = s.jack_sw(j2, f"{ch} 2", 14, y - 6.54, mirror=True, lx=-8.5, ly=-7.0)
    jb = s.jack_sw(j1, f"{ch} 1", 14, y + 6.54, mirror=True, lx=-8.5, ly=-7.0)
    for j in (ja, jb):
        sx, sy = j["sleeve"]
        s.wire(sx, sy, 22, sy)
        s.wire(22, sy, 22, sy + 2.5)
        s.gnd(22, sy + 2.5)
    for j, rref in ((ja, r2), (jb, r1)):
        jy = j["tip"][1]
        s.wire(j["tip"][0], jy, 26, jy)
        l, r = s.series_h("R", rref, "68k", 32.5, jy)
        s.wire(26, jy, l, jy)
        s.wire(r, jy, gb, jy)
        s.wire(gb, jy, gb, y)
    s.junction(gb, y)
    y1 = jb["tip"][1]
    s.junction(26, y1)
    s.sym("R", gref, "1M", 26, y1 + 3.81, lx=2.2, ly=0.0)
    s.gnd(26, y1 + 7.62)
    nx, ny = ja["norm"]
    s.wire(nx, ny, 26, ny)
    s.wire(26, ny, 26, y1)
    nx, ny = jb["norm"]
    s.wire(nx, ny, 22, ny)
    s.wire(22, ny, 22, jb["sleeve"][1])
    s.junction(22, jb["sleeve"][1])
    # V1B's caption goes to the LEFT: the shared-cathode column runs down the
    # right of both bottles and would print through it on the lower one.
    t = s.triode(pref, "12AY7", 49.53, y, lx=(6.0 if y == 92 else -14.2))
    s.wire(gb, y, t["g"][0], y)
    s.plate_load(plref, "100k", t["p"], "B+4")
    # coupler -> volume pot -> 270k mixer into the shared V2A grid line
    ty = y - 7.62 - 3.48                 # plate stub tee
    s.wire(49.53, ty, 60.96, ty)
    s.junction(49.53, ty)
    cl, crr = s.series_h("C", cref, ".02u", 64.77, ty)
    s.wire(crr, ty, 73.66, ty)
    s.sym("POT", vref, "1M vol", 73.66, ty + 3.81)
    s.gnd(73.66, ty + 7.62)          # cold lug: pot centre + 3.81, not + 7.62
    s.wire(78.74, ty + 3.81, 81.28, ty + 3.81)
    ml, mr = s.series_h("R", mref, "270k", 85.09, ty + 3.81)
    s.wire(81.28, ty + 3.81, ml, ty + 3.81)
    s.wire(mr, ty + 3.81, 91.44, ty + 3.81)
    s.wire(91.44, ty + 3.81, 91.44, 109)
s.junction(91.44, 109)

# shared cathode
s.wire(49.53, 99.62, 49.53, 103)
s.wire(49.53, 103, 56.13, 103)
s.wire(49.53, 139.62, 49.53, 143)
s.wire(49.53, 143, 56.13, 143)
s.wire(56.13, 103, 56.13, 146)
s.junction(56.13, 143)
s.shunt_rc("RK1", "820", "C3", "250u", 56.13, 146)
s.junction(56.13, 146)
s.junction(56.13, 153.62)

# ---- V2A + DC-coupled cathode follower ---------------------------------
# Socket basing from the layout page: gain stage on 1-2-3, follower on 6-7-8.
t2a = s.triode("V2A", "12AX7", 101.6, 109, unit=2)
s.wire(91.44, 109, t2a["g"][0], 109)
s.wire(101.6, 116.62, 101.6, 119)
s.sym("R", "RK2", "820", 101.6, 122.81)
s.gnd(101.6, 126.62)
s.plate_load("RL3", "100k", t2a["p"], "B+4")
# direct-coupled CF: grid from the plate stub tee
tee = 109 - 7.62 - 3.48
CF_DX = 8.0                             # room for V2A's lettering before the follower
s.wire(101.6, tee, 108.9 + CF_DX, tee)
s.junction(101.6, tee)
cf = len(s.items)
tcf = s.triode("V2B", "12AX7 CF", 116.84, 109, unit=1)
s.wire(108.9, tee, 108.9, 109)
s.wire(108.9, 109, tcf["g"][0], 109)
s.wire(116.84, 101.38, 116.84, 98.5)
s.glabel("B+4", 116.84, 98.5, 90)      # CF plate straight to the rail
s.wire(116.84, 116.62, 116.84, 119.5)
s.junction(116.84, 119.5)
s.sym("R", "RKCF", "100k", 116.84, 123.31)
s.gnd(116.84, 127.12)

# ---- TMB tone stack -----------------------------------------------------
# Wired as the published 5F8-A (I-EG) schematic draws it — the same ladder the
# 5F6 and 5F6-A sheets print, NOT the "canonical FMV" idealisation:
#   node A = cathode-follower output: 250 pF to the treble pot AND the 56k slope;
#   node B = the slope's foot: one 0.02 uF to the treble-bottom/bass node, the
#            other 0.02 uF to the MIDDLE POT'S WIPER;
#   the bass pot is a variable resistance in series down the ladder (the strap
#   from its wiper to its hot lug is ours; the layout leaves that lug bare), and the stack's output is the TREBLE WIPER ALONE.
# The middle pot's foot runs straight to ground; the presence control sits at
# the phase-inverter tail foot instead.
ST_DX = 11.0                            # and for the follower's, before the stack
s.wire(116.84, 119.5, 124.46 + ST_DX, 119.5)
stack = len(s.items)
s.junction(124.46, 119.5)
s.wire(124.46, 119.5, 124.46, 94)      # node A up to the 250 pF branch
s.wire(124.46, 94, 140.19, 94)
sl, sr = s.series_h("R", "RSL", "56k", 128.27, 119.5)
s.wire(sr, 119.5, 137, 119.5)
tl, tr = s.series_h("C", "C4", "250p", 144, 94)
s.wire(tr, 94, 152.4, 94)
s.sym("POT", "VR3", "250k treb", 152.4, 97.81)
# node B -> 0.02 uF to the treble-bottom/bass node, 0.02 uF to the mid wiper
s.junction(137, 119.5)
s.wire(137, 119.5, 137, 106)
bl, br = s.series_h("C", "C5", ".02u", 144, 106)
s.wire(137, 106, bl, 106)
s.wire(br, 106, 152.4, 106)
s.wire(137, 119.5, 137, 143)
b2l, b2r = s.series_h("C", "C5b", ".02u", 144, 143)
s.wire(137, 143, b2l, 143)
s.wire(b2r, 143, 161, 143)
s.wire(161, 143, 161, 121.81)
s.wire(161, 121.81, 157.48, 121.81)    # -> middle wiper
# the stack column: treble -> bass -> middle -> ground
s.wire(152.4, 101.62, 152.4, 106)      # treble bottom lug -> bass node
s.sym("POT", "VR4", "1M bass", 152.4, 109.81)
s.wire(157.48, 109.81, 166, 109.81)    # bass wiper strapped to its hot lug (rheostat)
s.wire(166, 109.81, 166, 106)
s.wire(166, 106, 152.4, 106)
s.junction(152.4, 106)
s.wire(152.4, 113.62, 152.4, 118)
s.sym("POT", "VR5", "25k mid", 152.4, 121.81)
s.gnd(152.4, 125.62)
# treble wiper = stack output
s.wire(157.48, 97.81, 157.48, 92)
slide(stack, ST_DX)
slide(cf, CF_DX)

# ---- long-tailed-pair phase inverter ------------------------------------
# Laid out like a printed long-tailed pair: the two halves stacked, the shared
# cathode lead dropping past the lower one into the 470 and the 10k in one
# column, and both grid leaks returned along a lane below both bottles, so no
# tail part stands on a plate lead.
PI_DX = 33.0                            # this block and the output stage, as one piece
pi = len(s.items)
RC, CC = 162.5, 156.5                   # upper grid-leak column, lower grid's cap column
s.wire(157.48 + CF_DX + ST_DX - PI_DX, 92, 147.5, 92)
ol, orr = s.series_h("C", "C6", ".02u", 151.31, 92)
s.wire(orr, 92, RC, 92)
s.wire(RC, 92, 168.91, 92)
# Socket basing from the factory layout (6368×3218): the 82k half's +230 V
# plate lands on pin 1 (+19 V grid on 2), the 100k half's +225 V on pin 6
# (+20 V on 7), +28.5 V tail on 8 — V3A is unit 2, V3B unit 1.
tp = s.triode("V3A", "12AX7", 176.53, 92, unit=2)
s.wire(168.91, 92, tp["g"][0], 92)
bt = s.triode("V3B", "12AX7", 176.53, 130, unit=1)
s.plate_load("RLA", "82k 5%", tp["p"], "B+3")
s.plate_load("RLB", "100k 5%", bt["p"], "B+3")
# shared tail: cathodes -> 470 -> J -> 10k -> the tail's foot (NOT ground)
s.wire(176.53, 99.62, 176.53, 102)
s.wire(176.53, 102, 182.88, 102)
s.wire(176.53, 137.62, 176.53, 140)
s.wire(176.53, 140, 182.88, 140)
s.wire(182.88, 102, 182.88, 141)
s.junction(182.88, 140)
s.sym("R", "RTAIL", "470", 182.88, 144.81)
JY = 148.62                             # the tail junction's lane
s.junction(182.88, JY)
s.sym("R", "RT2", "10k", 182.88, JY + 3.81)
# both grid leaks to the junction
s.junction(RC, 92)
s.wire(RC, 92, RC, 99)
s.sym("R", "RGA", "1M", RC, 102.81)
s.wire(RC, 106.62, RC, JY)
s.wire(RC, JY, 182.88, JY)
s.wire(168.91, 130, bt["g"][0], 130)
s.junction(168.91, 130)
s.wire(168.91, 130, 168.91, 137)
s.sym("R", "RGB", "1M", 168.91, 140.81, rot=180, label_rot=0)
s.wire(168.91, 144.62, 168.91, JY)
s.junction(168.91, JY)
s.wire(CC, 130, 168.91, 130)
# V3B's grid is held to the tail's FOOT by 0.1 uF, not to the junction: the
# I-EG schematic lands it on the vertical the 10k, the 56k and the presence
# pot share, and the layout puts it on the 10k's top eyelet.
FOOT = 158.0
s.wire(CC, 130, CC, 143)
s.sym("C", "C7", ".1u", CC, 146.81, lx=-5.9)
s.wire(CC, 150.62, CC, FOOT)
s.junction(CC, FOOT)

# ---- negative feedback + presence, at the phase-inverter tail's foot ----
# The 10k's far end is a node of its own that also carries C7, and it does not
# return to ground: 56 kΩ back to the speaker (DC ground through the OT
# secondary) and the 5 kΩ presence pot's track are its DC returns, the pot's
# lower lug grounded and 0.1 µF on its wiper, as I-EG draws them.
s.wire(182.88, JY + 7.62, 182.88, FOOT)  # RT2's foot, straight down the node
s.junction(182.88, FOOT)
nl, nr = s.series_h("R", "RNF", "56k", 145, FOOT)
s.wire(nr, FOOT, 182.88, FOOT)
s.wire(136, FOOT, nl, FOOT)
s.glabel("SPKR", 136, FOOT, 180)
s.sym("POT", "VR6", "5k pres", 182.88, FOOT + 3.81)
s.gnd(182.88, FOOT + 7.62)
s.wire(187.96, FOOT + 3.81, 193, FOOT + 3.81)   # presence wiper -> 0.1 uF -> gnd
s.sym("C", "C16", ".1u", 193, FOOT + 7.62)
s.gnd(193, FOOT + 11.43)

# ---- 47 pF across the two phase-inverter plates -------------------------
TEE_A, TEE_B = 80.9, 118.9              # the two PI plate-stub tees
s.wire(176.53, TEE_A, 200, TEE_A)
s.junction(176.53, TEE_A)
s.wire(176.53, TEE_B, 200, TEE_B)
s.junction(176.53, TEE_B)
s.junction(198, TEE_A)
s.junction(198, TEE_B)
s.wire(198, TEE_A, 198, 91)
s.sym("C", "C10", "47p", 198, 94.81, lx=2.6)
s.wire(198, 98.62, 198, TEE_B)

# ---- output quartet: four 5881s in two parallel pairs -------------------
# One 0.1 uF coupler and one 220k leak per PAIR; the 1500 ohm stopper stands
# BETWEEN the pair's two grids, so the coupler node is the first grid and the
# second grid sits behind the stopper. The 82k side drives the pair on the
# transformer's BROWN lead, the right-hand sockets on the layout page (V6, V7);
# the 100k side drives the left-hand pair on BLUE (V4, V5).
GX, XO = 224, 240                       # grid column, bottle column
for tee, cref, glref, gsref, gy_hi, gy_lo, v_hi, v_lo, s_hi, s_lo in [
        (TEE_A, "C8", "RGL2", "RGS2", 66, 96, "V6", "V7", "RS3", "RS4"),
        (TEE_B, "C9", "RGL1", "RGS1", 140, 170, "V4", "V5", "RS1", "RS2")]:
    cl, crr = s.series_h("C", cref, ".1u", 206, tee)
    s.wire(200, tee, cl, tee)
    s.wire(crr, tee, 216, tee)
    s.wire(216, tee, 216, gy_hi)
    s.wire(216, gy_hi, GX, gy_hi)
    s.junction(GX, gy_hi)
    # The 220k leak hangs off the COUPLER node — which is the first grid of the
    # pair, on the near side of the stopper — exactly as the sheet draws it.
    s.wire(GX, gy_hi, GX, gy_hi - 8)
    s.sym("R", glref, "220k", GX, gy_hi - 11.81)
    s.wire(GX, gy_hi - 15.62, GX, gy_hi - 19.62)
    s.glabel("-41V", GX, gy_hi - 19.62, 90)
    # the 1500 stopper between the pair's two grids
    s.wire(GX, gy_hi, GX, (gy_hi + gy_lo) / 2 - 3.81)
    s.sym("R", gsref, "1.5k", GX, (gy_hi + gy_lo) / 2)
    s.wire(GX, (gy_hi + gy_lo) / 2 + 3.81, GX, gy_lo)
    for gy, vref, sref in ((gy_hi, v_hi, s_hi), (gy_lo, v_lo, s_lo)):
        p = s.pentode(vref, "5881", XO, gy)
        s.wire(GX, gy, p["g1"][0], gy)
        sl2, sr2 = s.series_h("R", sref, "470 1W", p["g2"][0] + 5.71, p["g2"][1])
        s.wire(p["g2"][0], p["g2"][1], sl2, p["g2"][1])
        s.wire(sr2, p["g2"][1], p["g2"][0] + 11.5, p["g2"][1])
        s.glabel("B+2", p["g2"][0] + 11.5, p["g2"][1], 0)
        s.gnd(XO, p["k"][1])

# ---- output transformer -------------------------------------------------
# Parallel push-pull: both plates of a pair land on the same primary end.
OX = 271.0                              # primary lead column, clear of the B+2 flags
s.sym("OT_PP", "T3", "45268", OX + 8.89, 118)
s.wire(XO, 66 - 0.635 - 7.62, XO, 52)
s.wire(XO, 52, OX, 52)
s.wire(OX, 52, OX, 112.92)                      # V6/V7 plates -> primary, BROWN
s.wire(XO, 96 - 0.635 - 7.62, XO, 82)
s.wire(XO, 82, OX, 82)
s.junction(OX, 82)
s.wire(XO, 140 - 0.635 - 7.62, XO, 128)
s.wire(XO, 128, OX, 128)
s.wire(OX, 156, OX, 123.08)                     # V4/V5 plates -> primary, BLUE
s.junction(OX, 128)
s.wire(XO, 170 - 0.635 - 7.62, XO, 156)
s.wire(XO, 156, OX, 156)
s.wire(OX, 118, OX - 6, 118)
s.glabel("B+1", OX - 6, 118, 180)
s.wire(OX + 17.78, 115.46, OX + 23.89, 115.46)
s.glabel("SPKR", OX + 23.89, 115.46, 0)
s.wire(OX + 17.78, 120.54, OX + 23.89, 120.54)
s.glabel("GND", OX + 23.89, 120.54, 0)
slide(pi, PI_DX)

# ---- power supply + bias ------------------------------------------------
# The caption sits to the RIGHT of the two rectifier stubs: at x=25 it would
# print straight through the HT_A / HT_B flags standing over them.
s.text("Power — 300-0-300 (PT 7993), GZ34, choke 14684 · bias: selenium rect, "
       "15k/56k, 8u/150V x2 -> -41V", 74, 162, 1.4)
psu = len(s.items)
for x, ref, ht in [(41.91, "V8A", "HT_A"), (54.61, "V8B", "HT_B")]:
    s.glabel(ht, x, 157.5, 90)
    s.wire(x, 157.5, x, 160.16)
    s.diode_tube(ref, "GZ34", x, 167.78, lx=(-11.4 if ref == "V8A" else 6.0))
    s.wire(x, 175.4, x, 177.8)
# standby switch between the rectifier and the reservoir, .05 on its rectifier side
s.wire(41.91, 177.8, 63, 177.8)
s.junction(54.61, 177.8)
s.junction(63, 177.8)
s.sym("C", "CSB", ".05u", 63, 181.61)
s.gnd(63, 185.42)
sbl, sbr = s.switch("SW2", "standby", 74, 177.8, lx=-4.0, ly=-5.5)
s.wire(63, 177.8, sbl, 177.8)
SBX = 20.0                              # everything after the standby switch
s.wire(sbr, 177.8, 66.04 + SBX, 177.8)
after = len(s.items)
s.wire(66.04, 177.8, 82.55, 177.8)
s.junction(66.04, 177.8)
s.sym("C", "C11", "20u", 66.04, 181.61)
s.gnd(66.04, 185.42)
s.junction(73.66, 177.8)
s.sym("C", "C11b", "20u", 73.66, 181.61)
s.gnd(73.66, 185.42)
s.junction(82.55, 177.8)
s.glabel("B+1", 82.55, 175.26, 90)
s.wire(82.55, 175.26, 82.55, 177.8)
s.wire(82.55, 177.8, 88.9, 177.8)
s.sym("CHOKE", "L1", "14684", 96.52, 177.8, lx=-4.0, ly=-6.4)
s.wire(104.14, 177.8, 124, 177.8)
# choke and dropper chain: each rail's flag, then its can, one pitch apart
for x, rail, can, val in [(112, "B+2", "C12", "20u"), (139, "B+3", "C13", "20u"), (166, "B+4", "C14", "8u")]:
    s.glabel(rail, x, 175.26, 90)
    s.wire(x, 175.26, x, 177.8)
    s.junction(x, 177.8)
    s.sym("C", can, val, x + 5, 181.61)
    s.gnd(x + 5, 185.42)
    if rail != "B+4":
        s.junction(x + 5, 177.8)
l, r = s.series_h("R", "RD1", "4.7k 1W", 129, 177.8)
s.wire(124, 177.8, l, 177.8)
s.wire(r, 177.8, 151, 177.8)
l, r = s.series_h("R", "RD2", "10k 1W", 156, 177.8)
s.wire(151, 177.8, l, 177.8)
s.wire(r, 177.8, 171, 177.8)
# bias supply, on the same row: HT tap -> diode -> 15k -> -41V node, 56k bleeder
s.glabel("HT_TAP", 200, 177.8, 180)   # the bias tap: its own winding terminal, between an HT end and the centre tap
s.wire(200, 177.8, 203.92, 177.8)
s.sym("DIODE_SS", "D1", "SEL", 209, 177.8, lx=-2.0, ly=-5.4, rot=180, label_rot=0)
s.wire(214.08, 177.8, 220, 177.8)
s.junction(220, 177.8)
s.sym("C", "C15b", "8u", 220, 181.61)
s.gnd(220, 185.42)
l, r = s.series_h("R", "RB1", "15k", 228, 177.8)
s.wire(220, 177.8, l, 177.8)
s.wire(r, 177.8, 258, 177.8)
s.junction(238, 177.8)
s.sym("R", "RB2", "56k", 238, 181.61)
s.gnd(238, 185.42)
s.junction(248, 177.8)
s.sym("C", "C15", "8u", 248, 181.61, lx=2.2)
s.gnd(248, 185.42)
s.glabel("-41V", 258, 177.8, 0)
slide(after, SBX)
# mains side, ahead of the transformer: 3 A fuse in one lead, AC switch in the
# other, and a ground switch taking .05 to either lead on the cord side of both
PY = 177.8
pt = s.pt("T1", "7993", 380, PY, tap=True)
LA, LB = PY - 10, PY + 10
for name, ly, pin in (("MAINS A", LA, pt["pri1"]), ("MAINS B", LB, pt["pri2"])):
    s.glabel(name, 318, ly, 180)
    if ly == LA:
        a, b = s.fuse("F1", "3 A", 354, ly, lx=-2.8, ly=-5.5)
    else:
        a, b = s.switch("SW1", "AC switch", 354, ly, lx=-5.2, ly=4.5)
    s.wire(318, ly, a, ly)
    s.wire(b, ly, 366, ly)
    s.wire(366, ly, 366, pin[1])
    s.wire(366, pin[1], *pin)
gs = s.switch_throws("SW3", "ground switch", 327, PY, throws=2, mirror=True, lx=-6.5, ly=6.0)
for (tx, ty), ly in zip(gs["throws"], (LA, LB)):
    s.wire(tx, ty, tx, ly)
    s.junction(tx, ly)
cl, crr = s.series_h("C", "CGND", ".05u", 339, PY)
s.wire(gs["pole"][0], PY, cl, PY)
s.wire(crr, PY, 345, PY)
s.gnd(345, PY, 0)
for key, lab, reach in (("ht_a", "HT_A", 12), ("tap", "HT_TAP", 2), ("ht_b", "HT_B", 4)):
    x, y = pt[key]
    s.wire(x, y, x + reach, y)
    s.glabel(lab, x + reach, y, 0)
s.wire(*pt["ht_ct"], pt["ht_ct"][0] + 12, pt["ht_ct"][1])
s.gnd(pt["ht_ct"][0] + 12, pt["ht_ct"][1], 0)
slide(psu, 0, 10.0)                     # the whole row, clear of the preamp above it

s.write(OUT, [
    "Four 5881s in two parallel pairs: each phase drives two bottles on common "
    "plates and common cathodes, with the 1500 Ω stopper between the pair's grids",
    "The 100 pF bright capacitor from the hot end of VR1 to its wiper is not drawn",
    "The 82 kΩ side drives the pair on the output transformer's brown lead, the 100 kΩ side the pair on the blue lead",
    "The strap from the Bass wiper to its end lug is this site's; the layout page leaves that lug bare. The jack contacts are shown with nothing plugged in",
    "Not drawn: the 6.3 V heaters and pilot light, the GZ34's 5 V winding, and the two speaker jacks, which are in parallel",
])
print(f"wrote {OUT}")
