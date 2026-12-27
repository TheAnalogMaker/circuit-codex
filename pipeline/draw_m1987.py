#!/usr/bin/env python3
"""Generate amps/m1987/schematic.kicad_sch from the stage-template library.

Values per the published Marshall model 1987 factory drawing (Unicord 70-19-11,
July 1970) — see amps/m1987/meta.yaml. The 1987 is the EL34 evolution of the
JTM45: the same four-input two-channel front end, DC-coupled cathode follower and
long-tailed-pair inverter, but with a pair of EL34 pentodes for the JTM45's KT66
beam tetrodes and a silicon full-wave rectifier for the GZ34.

Valve numbering follows the drawing: V1 input (two channels, one triode each),
V2 second stage + cathode follower, V3 long-tailed-pair phase inverter, V4/V5
EL34 output. The two input channels are deliberately unmatched: one runs an
820R cathode fully bypassed (320uF) into a .022 coupler, the other a colder 2.7k
with a 0.68uF partial bypass into a .0022, with .005 across its volume pot and
500pF across its mixer. The drawing names neither; "normal" and "bright" are ours.

Omitted, and said so on the sheet: heaters, the PT primary, the pilot lamp, the
two-pole standby switch, the HT fuse, the 16 and 4 ohm taps with their selector,
and the input-jack contacts. The power section shows the silicon rectifier,
reservoir, choke, dropper chain and the diode/220k/15k/47k/25k bias supply.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "m1987" / "schematic.kicad_sch"
s = Sch()


def slide(since: int, dx: float, dy: float = 0.0) -> None:
    """Move a finished block, everything drawn since item `since`, as one piece."""
    s.items[since:] = [(k, [(x + dx, y + dy) for x, y in p], e) for k, p, e in s.items[since:]]


# ============================ V1 input — two channels =======================
# Each channel: two input jacks -> 68k stoppers -> grid; 100k plate load to B+5;
# its own cathode bias; plate -> coupler -> 1M volume -> 470k mixer into the
# shared V2A grid line. The 1M leak hangs from the tip of the second jack of each
# pair, ahead of its 68k. The second jack is the high-sensitivity one: with a plug
# in it alone, the first jack's contact puts both 68k in parallel; with a plug in
# the first alone, the second's 68k is grounded and halves the signal. Only the
# .0022 channel has treble parts: .005 across its volume, 500p across its mixer.
MIXLINE_X = 100.0
for (y, lo, hi, sLo, sHi, gref, pref, plref, kref, kval, cbref, cbval,
     cpref, cpval, vref, mref, bright) in [
        (92, "NORMAL LO", "NORMAL HI", "R1s", "R2s", "RG1", "V1A", "RL1",
         "RK1", "820", "C1", "320u", "C3", ".022u", "VR1", "RM1", False),
        (140, "BRIGHT LO", "BRIGHT HI", "R3s", "R4s", "RG2", "V1B", "RL2",
         "RK2", "2.7k", "C2", ".68u", "C4", ".0022u", "VR2", "RM2", True)]:
    t = s.triode(pref, "ECC83", 54, y)
    gx = t["g"][0]
    # first jack (low) -> 68k stopper -> grid
    s.glabel(lo, 20, y - 4, 180)
    s.wire(20, y - 4, 26, y - 4)
    hl, hr = s.series_h("R", sLo, "68k", 31, y - 4)
    s.wire(26, y - 4, hl, y - 4)
    s.wire(hr, y - 4, gx - 5.5, y - 4)
    s.wire(gx - 5.5, y - 4, gx - 5.5, y)
    # second jack (high) -> 68k stopper -> grid
    s.glabel(hi, 20, y + 6, 180)
    s.wire(20, y + 6, 26, y + 6)
    ll, lr = s.series_h("R", sHi, "68k", 31, y + 6)
    s.wire(26, y + 6, ll, y + 6)
    s.wire(lr, y + 6, gx - 5.5, y + 6)
    s.wire(gx - 5.5, y + 6, gx - 5.5, y)
    s.junction(gx - 5.5, y)
    s.wire(gx - 5.5, y, gx, y)
    # 1M from the second jack's tip to ground
    s.sym("R", gref, "1M", 24, y + 9.81, lx=2.2)
    s.junction(24, y + 6)
    s.gnd(24, y + 13.62)
    # plate load 100k to B+5
    s.plate_load(plref, "100k", t["p"], "B+5")
    # cathode bias R + bypass cap
    s.wire(54, y + 7.62, 54, y + 10)
    s.wire(54, y + 10, 60, y + 10)
    s.shunt_rc(kref, kval, cbref, cbval, 60, y + 10)
    s.junction(60, y + 10)
    s.junction(60, y + 17.62)
    # plate stub -> coupler -> volume pot
    ty = y - 7.62 - 3.48
    s.wire(54, ty, 66, ty)
    s.junction(54, ty)
    cl, cr = s.series_h("C", cpref, cpval, 70, ty)
    s.wire(cl, ty, 66, ty)
    s.wire(cr, ty, 80, ty)
    s.sym("POT", vref, "1M vol", 80, ty + 3.81)
    s.wire(80, ty + 7.62, 80, ty + 9.5)
    s.gnd(80, ty + 9.5)
    XA, XB = 80.0, 88.0                      # top-lug riser / wiper-lane riser
    if bright:
        # .005 from the pot's top lug to its wiper, on a row above the pot
        YC = ty - 5.5
        s.junction(XA, ty)
        s.wire(XA, ty, XA, YC)
        s.wire(XB, ty + 3.81, XB, YC)
        s.sym("C", "C5", ".005u", 84, YC, rot=90, lx=-3.2, ly=-4.8)
        s.wire(XA, YC, 80.19, YC)
        s.wire(87.81, YC, XB, YC)
        # 500p across the 470k mixer, wiper to V2A grid line, on a row below it
        YM = ty + 13.0
        s.junction(XB, ty + 3.81)
        s.wire(XB, ty + 3.81, XB, YM)
        s.sym("C", "C6", "500p", 94, YM, rot=90, lx=-3.2, ly=4.8)
        s.wire(XB, YM, 90.19, YM)
        s.wire(97.81, YM, MIXLINE_X, YM)
        s.wire(MIXLINE_X, YM, MIXLINE_X, ty + 3.81)
        s.junction(MIXLINE_X, ty + 3.81)
    # wiper -> 470k mixer -> shared V2A grid line
    s.wire(85.08, ty + 3.81, XB, ty + 3.81)
    ml, mr = s.series_h("R", mref, "470k", 92, ty + 3.81)
    s.wire(88, ty + 3.81, ml, ty + 3.81)
    s.wire(mr, ty + 3.81, MIXLINE_X, ty + 3.81)
    s.wire(MIXLINE_X, ty + 3.81, MIXLINE_X, 110)
s.junction(MIXLINE_X, 110)

# ==================== V2A second stage + V2B cathode follower ================
t2a = s.triode("V2A", "ECC83", 110, 110)
s.wire(MIXLINE_X, 110, t2a["g"][0], 110)
# cathode 820R + 0.68u bypass
s.wire(110, 117.62, 110, 120)
s.wire(110, 120, 116, 120)
s.shunt_rc("RK3", "820", "C7", ".68u", 116, 120)
s.junction(116, 120)
s.junction(116, 127.62)
s.plate_load("RL3", "100k", t2a["p"], "B+4")
# DC-coupled cathode follower: grid from the V2A plate stub tee
tee = 110 - 7.62 - 3.48
CF_DX = 10.0                            # room for C7 and V2A's lettering before the follower
s.wire(110, tee, 118 + CF_DX, tee)
s.junction(110, tee)
cf = len(s.items)
t2b = s.triode("V2B", "ECC83 CF", 126, 110)
s.wire(118, tee, 118, 110)
s.wire(118, 110, t2b["g"][0], 110)
s.wire(126, 102.38, 126, 99.5)
s.glabel("B+4", 126, 99.5, 90)            # CF plate straight to the rail
s.wire(126, 117.62, 126, 120.5)
s.junction(126, 120.5)
s.sym("R", "RKCF", "100k", 126, 124.31)
s.gnd(126, 128.12)

# ======================= TMB tone stack (cathode-follower fed) ===============
# 33k slope; 500p treble / 250k; 0.022 bass / 1M; 0.022 mid / 25k.
# Wired as the published model 1987 drawing (Unicord 70-19-11) draws it — the
# same network as the JTM45 and 5F6-A sheets before it:
#   node A = cathode-follower output: 500 pF to the treble pot AND the 33k slope;
#   node B = the slope's foot: 0.022 uF to the treble-bottom/bass node, 0.022 uF
#            to the MIDDLE POT'S WIPER;
#   the bass pot is a rheostat (the drawing's arrow-through-body variable
#   resistor) in series down the ladder, and the stack's output is the TREBLE
#   WIPER ALONE.
ST_DX = 12.5                            # and for the follower's, before the stack
s.wire(126, 120.5, 133 + ST_DX, 120.5)
stack = len(s.items)
sl, sr = s.series_h("R", "RSL", "33k", 137, 120.5)
s.wire(133, 120.5, sl, 120.5)
s.junction(133, 120.5)
s.wire(133, 120.5, 133, 96)               # node A up to the 500 pF branch
s.wire(sr, 120.5, 145, 120.5)
s.junction(145, 120.5)
s.wire(145, 120.5, 145, 108)              # node B riser, up to the bass cap
s.wire(145, 120.5, 145, 130)              # node B riser, down to the mid cap
# treble branch: 500p -> 250k treble pot
tl, tr = s.series_h("C", "C8", "500p", 149, 96)
s.wire(tr, 96, 156, 96)
s.wire(133, 96, tl, 96)
s.sym("POT", "VR3", "250k treb", 156, 99.81)
# bass branch: node B -> 0.022 -> treble-bottom/bass node
bl, br = s.series_h("C", "C9", ".022u", 149, 108)
s.wire(145, 108, bl, 108)
s.wire(br, 108, 156, 108)
s.wire(156, 103.62, 156, 108)             # treble bottom lug -> bass node
s.junction(156, 108)
s.sym("POT", "VR4", "1M bass", 156, 111.81)
s.wire(161.08, 111.81, 165, 111.81)       # bass wiper strapped to its hot lug (rheostat)
s.wire(165, 111.81, 165, 108)
s.wire(165, 108, 156, 108)
# mid branch: node B -> 0.022 -> the middle pot's wiper
ml, mr = s.series_h("C", "C10", ".022u", 149, 130)
s.wire(145, 130, ml, 130)
s.wire(mr, 130, 163.6, 130)
s.wire(163.6, 130, 163.6, 121.81)
s.wire(163.6, 121.81, 161.08, 121.81)     # -> middle wiper
s.wire(156, 115.62, 156, 118)             # bass foot -> middle top
s.sym("POT", "VR5", "25k mid", 156, 121.81)
s.gnd(156, 125.62)
# treble wiper = stack output
s.wire(161.08, 99.81, 165, 99.81)
s.wire(165, 99.81, 165, 92)
slide(stack, ST_DX)
slide(cf, CF_DX)

# ===================== V3 long-tailed-pair phase inverter ===================
# Laid out like a printed long-tailed pair: the two halves stacked, the shared
# cathode lead dropping past the lower one into the 470 and the 10k in one
# column, and both grid leaks returned along a lane below both bottles, so no
# tail part stands on a plate lead.
PI_DX = 39.5                            # this block and the output stage, as one piece
pi = len(s.items)
RC, CC = 164.0, 158.0                   # V3A grid-leak column, V3B grid-cap column
s.wire(165 + CF_DX + ST_DX - PI_DX, 92, 152.19, 92)
ol, orr = s.series_h("C", "C11", ".022u", 156, 92)
s.wire(orr, 92, RC, 92)
s.wire(RC, 92, 170.4, 92)
t3a = s.triode("V3A", "ECC83", 178, 92)
s.wire(170.4, 92, t3a["g"][0], 92)
t3b = s.triode("V3B", "ECC83", 178, 130)
s.plate_load("RLA", "82k", t3a["p"], "B+3")
s.plate_load("RLB", "100k", t3b["p"], "B+3")
# 47pF plate-to-plate compensation
s.junction(193, 80.9)
s.wire(193, 80.9, 193, 94.19)
s.sym("C", "C12", "47p", 193, 98, lx=2.4)
s.wire(193, 101.81, 193, 118.9)
s.junction(193, 118.9)
# shared tail: cathodes -> 470 -> J -> 10k -> presence/feedback node
s.wire(178, 99.62, 178, 102)
s.wire(178, 102, 184, 102)
s.wire(178, 137.62, 178, 140)
s.wire(178, 140, 184, 140)
JY = 151.12                             # the tail junction's lane
s.wire(184, 102, 184, JY - 7.62)
s.junction(184, 140)
s.sym("R", "RTAIL", "470", 184, JY - 3.81)
s.junction(184, JY)
s.sym("R", "RT2", "10k", 184, JY + 3.81)
s.wire(184, JY + 7.62, 184, JY + 10)
s.glabel("PRES", 184, JY + 10, 270)
# grid leaks to the tail junction
s.junction(RC, 92)
s.wire(RC, 92, RC, 99)
s.sym("R", "RGA", "1M", RC, 102.81)
s.wire(RC, 106.62, RC, JY)
s.wire(RC, JY, 184, JY)
s.wire(170.4, 130, t3b["g"][0], 130)
s.junction(170.4, 130)
s.wire(170.4, 130, 170.4, JY - 7.62)
s.sym("R", "RGB", "1M", 170.4, JY - 3.81, rot=180, label_rot=0)
s.junction(170.4, JY)
# V3B grid coupler, to the presence/feedback node
s.wire(CC, 130, 170.4, 130)
s.wire(CC, 130, CC, 143)
s.sym("C", "C25", ".1u", CC, 146.81, rot=180, label_rot=0)
s.wire(CC, 150.62, CC, 153)
s.glabel("PRES", CC, 153, 270)
# Presence/feedback node: 47k from the 8-ohm tap, 5k track to ground. Drawn
# under the tone stack, in the clear.
s.glabel("SPKR", 91, 148, 180)
s.wire(91, 148, 97.19, 148)
s.sym("R", "RNFB", "47k", 101, 148, rot=90, lx=-3.2, ly=-6.0)
s.wire(104.81, 148, 120, 148)
s.junction(113, 148)
s.wire(113, 148, 113, 145)
s.glabel("PRES", 113, 145, 90)
s.sym("POT", "VR7", "5k pres", 120, 151.81)
s.gnd(120, 155.62)
s.wire(125.08, 151.81, 130, 151.81)
s.sym("C", "C26", ".1u", 130, 155.62)
s.gnd(130, 159.43)
s.text("Feedback: from the 8 Ω tap, ahead of the impedance selector. The drawing also prints 100K.", 91, 168, 1.05)

# ======================= EL34 pair, fixed bias ==============================
plate: dict[str, tuple] = {}
for gy, pref, cref, glref in [(88, "V4", "C13", "RGL1"), (140, "V5", "C14", "RGL2")]:
    if gy == 88:
        s.wire(178, 80.9, 196, 80.9)          # V3A plate tee
        s.junction(178, 80.9)
        cl, cr = s.series_h("C", cref, ".022u", 200, 80.9)
        s.wire(196, 80.9, cl, 80.9)
        s.wire(cr, 80.9, 209, 80.9)
        s.wire(209, 80.9, 209, gy)
    else:
        s.wire(178, 118.9, 196, 118.9)        # V3B plate tee
        s.junction(178, 118.9)
        cl, cr = s.series_h("C", cref, ".022u", 200, 118.9)
        s.wire(196, 118.9, cl, 118.9)
        s.wire(cr, 118.9, 209, 118.9)
        s.wire(209, 118.9, 209, gy)
    p = s.pentode(pref, "EL34", 222, gy)
    plate[pref] = p["p"]
    s.wire(209, gy, p["g1"][0], gy)
    s.junction(209, gy)
    # 220k grid leak to the bias line
    s.sym("R", glref, "220k", 209, gy + 3.81)
    s.wire(209, gy + 7.62, 209, gy + 10.16)
    s.glabel("-BIAS", 209, gy + 10.16, 270)
    # screen straight to B+2
    s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 3, p["g2"][1])
    s.glabel("B+2", p["g2"][0] + 3, p["g2"][1], 0)
    s.gnd(222, p["k"][1])

# ---- output transformer ----------------------------------------------------
# One secondary lead: the 8 ohm tap. The 16 and 4 ohm taps and the selector are
# left out, and the notes say so.
ot = s.ot_pp("T1", "OT", 250, 114)
XPRI = ot["pri_a"][0]                         # 241.11 — the primary pin column
s.wire(*plate["V4"], plate["V4"][0], 77.5)
s.wire(plate["V4"][0], 77.5, XPRI, 77.5)
s.wire(XPRI, 77.5, *ot["pri_a"])
s.wire(*plate["V5"], plate["V5"][0], 130.5)
s.wire(plate["V5"][0], 130.5, 236, 130.5)
s.wire(236, 130.5, 236, ot["pri_b"][1])
s.wire(236, ot["pri_b"][1], *ot["pri_b"])
s.wire(*ot["ct"], 238.5, ot["ct"][1])
s.wire(238.5, 114, 238.5, 111)
s.glabel("B+1", 238.5, 111, 90)
s.wire(*ot["sec_h"], 261.4, ot["sec_h"][1])
s.glabel("SPKR", 261.4, ot["sec_h"][1], 0)
s.wire(*ot["sec_c"], 261.4, ot["sec_c"][1])
s.glabel("GND", 261.4, ot["sec_c"][1], 0)
slide(pi, PI_DX)

# ======================= power supply — silicon rectifier ===================
s.note("Power: transformer with 110/120/200/225/245 V mains taps; silicon full-wave rectifier; two-section reservoir; choke; 20K (two 10K 1W in series), 10K and 10K droppers.")
psu = len(s.items)
# HT winding (global labels) -> two rectifier diodes -> reservoir B+1
s.glabel("HT_A", 26, 170, 180)
s.wire(26, 170, 34.92, 170)
s.sym("DIODE_SS", "D2", "silicon", 40, 170, lx=-2.0, ly=-5.4)
s.glabel("HT_B", 26, 178, 180)
s.wire(26, 178, 34.92, 178)
s.sym("DIODE_SS", "D3", "silicon", 40, 178, lx=-2.0, ly=5.0)
s.wire(45.08, 170, 53, 170)
s.wire(45.08, 178, 53, 178)
s.wire(53, 170, 53, 178)
s.junction(53, 174)
# HT-winding snubbers: 70-19-11 draws a 0.22 µF from each switched HT end to
# the winding's centre tap, which it grounds (the same pair the 1959 draws).
s.junction(28, 170)
s.sym("C", "C23", ".22u", 28, 166.19, lx=2.2)       # HT_A end -> centre tap (ground)
s.gnd(28, 162.38, rot=90)
s.junction(28, 178)
s.sym("C", "C24", ".22u", 28, 181.81, lx=2.2)       # HT_B end -> centre tap (ground)
s.gnd(28, 185.62)
# reservoir: two 50u sections to ground, B+1. The second one's first digit is
# smudged on 70-19-11: 5 is likelier than 8, and the notes say it is in doubt.
s.junction(61, 174)
s.wire(61, 174, 61, 171.46)
s.glabel("B+1", 61, 171.46, 90)
s.junction(70, 174)
s.sym("C", "C17", "50u", 70, 177.81)
s.gnd(70, 181.62)
s.junction(79, 174)
s.sym("C", "C18", "50u", 79, 177.81, lx=2.2)
s.gnd(79, 181.62)
# choke -> B+2 (screens)
chl, chr = s.choke("L1", "choke", 97, 174)
s.wire(53, 174, chl, 174)
# dropper chain, one pitch per rail: flag, can, then the next dropper.
# RD1 aggregates two series 10k/1W -> B+3 (PI); RD2 10k -> B+4 (2nd stage /
# CF); RD3 10k -> B+5 (input)
s.wire(chr, 174, 119, 174)
for x, rail, can, rref, rval in [(114, "B+2", "C19", "RD1", "20k 2W"), (141, "B+3", "C20", "RD2", "10k"),
                                 (168, "B+4", "C21", "RD3", "10k"), (195, "B+5", "C22", None, None)]:
    s.junction(x, 174)
    s.glabel(rail, x, 171.46, 90)
    s.wire(x, 171.46, x, 174)
    s.sym("C", can, "50u", x + 5, 177.81)
    s.gnd(x + 5, 181.62)
    if rref:
        s.junction(x + 5, 174)
        l, r = s.series_h("R", rref, rval, x + 17, 174)
        s.wire(x + 5, 174, l, 174)
        s.wire(r, 174, x + 32, 174)

# ======================= negative-bias supply ===============================
# HT winding end -> 220k(RBA) -> D1 -> C15 8u -> 15k(RBB) -> the -BIAS node with
# C16 8u, bled to ground through 47k(RBC) and the 25k trimmer(VR6). Drawn on the
# power supply's own row.
BY = 174
# 70-19-11: the HT winding's switched top end (HT_A, the upper diode's end)
# runs through the 220k IN SERIES into the bias diode, whose bar faces the
# 220k: the rail it feeds is negative, so the cathode is on the AC side and the
# anode on the first 8 µF. The 15k runs from there to the bias node, which
# carries the second 8 µF, feeds both grid leaks as -BIAS, and is bled to
# ground through the 47k and the 25k trimmer drawn as a variable resistor
# (arrow through the body). The drawing gives it no direction. Ours: the wiper is
# strapped to the counter-clockwise end, which the 47k feeds, so clockwise takes
# resistance out, makes the bias less negative and raises output-valve current.
s.glabel("HT_A", 228, BY, 180)
l, r = s.series_h("R", "RBA", "220k", 235, BY)
s.wire(228, BY, l, BY)
s.wire(r, BY, 244.92, BY)
s.sym("DIODE_SS", "D1", "10D8", 250, BY, rot=180, lx=-2.0, ly=-5.4, label_rot=0)
s.wire(255.08, BY, 260, BY)
s.junction(260, BY)
s.sym("C", "C15", "8u", 260, BY + 3.81)                 # first filter, at the diode's anode
s.gnd(260, BY + 7.62)
lb, rb = s.series_h("R", "RBB", "15k", 268, BY)
s.wire(260, BY, lb, BY)
s.wire(rb, BY, 293, BY)                                     # 15k -> the bias node
s.junction(277, BY)
s.sym("C", "C16", "8u", 277, BY + 3.81, lx=2.2)         # second filter, at the bias node
s.gnd(277, BY + 7.62)
s.junction(293, BY)
s.wire(293, BY, 301, BY)
s.glabel("-BIAS", 301, BY, 0)                             # -> both grid leaks
s.sym("R", "RBC", "47k", 293, BY + 3.81)                 # bleeder: bias node -> trimmer
s.sym("POT", "VR6", "25k adj", 293, BY + 11.43, rot=180, label_rot=0, lx=2.4)  # pin 3 (CCW) up, at the 47k
s.wire(287.92, BY + 11.43, 287.92, BY + 7.62)               # wiper strapped to that end
s.wire(287.92, BY + 7.62, 293, BY + 7.62)
s.junction(293, BY + 7.62)
s.gnd(293, BY + 15.24)
slide(psu, 0, 12.0)                     # the whole row, clear of the preamp above it

s.write(OUT, [
    "Not drawn: heaters, mains side and pilot lamp; the two-pole standby switch in the HT winding's legs, ahead of the rectifier; the ½ A fuse between the reservoir and the feed to choke and output transformer.",
    "Also not drawn: the 16 and 4 Ω taps with the impedance selector; the input-jack contacts, which link the first jack of each pair to the second and ground the second while it is empty.",
    "C18's first digit is smudged on the factory drawing: 50 µF or 80 µF. The channel names are ours: the drawing prints none.",
    "Bias trim: clockwise raises output-valve current. The drawing gives no direction, so this is our reading.",
])
print(f"wrote {OUT}")
