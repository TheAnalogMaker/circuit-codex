#!/usr/bin/env python3
"""Generate amps/m1959/schematic.kicad_sch from the stage-template library.

Values per the published Marshall model 1959 factory drawing (Unicord 70-6-11
marked B, July 1970) — see amps/m1959/meta.yaml. The 1959 is the 100-watt Super
Lead: the model 1987's front end (four inputs into two deliberately unmatched
channels, a DC-coupled cathode follower ahead of the TMB stack, a long-tailed-
pair inverter) driving FOUR EL34 pentodes in parallel push-pull, two per phase,
off a silicon bridge rectifier — there is no rectifier valve at all.

Valve numbering follows the drawing: V1 input (one triode per channel), V2
second stage + cathode follower, V3 long-tailed-pair phase inverter, V4-V7 the
EL34 output quartet. Each output valve carries its own 5.6 k grid stopper and
1 k screen stopper; one 120 k grid leak serves each pair (the first digit is
blotted on the drawing: 120 k or 220 k).

Heaters, the PT primary, the mains switch, the fuses, the standby switch, the
jack contacts and the pilot lamp are left out. The power section shows the silicon
bridge, a series pair of 100 uF capacitors on the output transformer's centre tap,
the choke, a second pair with 56 k sharing resistors on the screen node, the 20 k /
10 k / 10 k dropper chain and the diode / 27 k / 15 k / 47 k negative-bias supply
with its 27 k adjust trimmer.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "m1959" / "schematic.kicad_sch"
s = Sch()


def slide(since: int, dx: float, dy: float = 0.0) -> None:
    """Move a finished block, everything drawn since item `since`, as one piece."""
    s.items[since:] = [(k, [(x + dx, y + dy) for x, y in p], e) for k, p, e in s.items[since:]]


# ============================ V1 input — two channels =======================
# Each channel: two input jacks, each through its own 68k stopper, to the grid; the
# 1M leak is on the second jack's tip line, ahead of that jack's 68k, as drawn.
# 100k plate load to B+4; its own cathode bias; plate -> coupler -> 1M volume ->
# 470k mixer into the shared V2A grid line. The drawing prints no channel names. Its
# upper jacks feed the 2.7k / .0022 triode, and that channel has both extra
# capacitors: .005 from the top of the volume to its wiper, 500 pF across the 470k.
# Pins: this drawing prints none. The 100W volt chart reads 135 V / 1.0 V on V1 pins
# 1 / 3 and 195 V / 1.5 V on pins 6 / 8, without saying which triode is which. Worked
# out: 1.0 V / 820 is 1.2 mA, the lower plate (V1A); 1.5 V / 2.7k is 0.56 mA (V1B).
MIXLINE_X = 100.0
V2_Y = 140.0
for (y, j1, j2, s1, s2, gref, pref, unit, plref, kref, kval, cbref, cbval,
     cpref, cpval, vref, mref, caps) in [
        (60, "UPPER 1", "UPPER 2", "R3s", "R4s", "RG2", "V1B", 1, "RL2",
         "RK2", "2.7k", "C2", ".68u", "C4", ".0022u", "VR2", "RM2", True),
        (106, "LOWER 1", "LOWER 2", "R1s", "R2s", "RG1", "V1A", 2, "RL1",
         "RK1", "820", "C1", "250u", "C3", ".022u", "VR1", "RM1", False)]:
    t = s.triode(pref, "ECC83", 54, y, unit=unit)
    gx = t["g"][0]
    # first jack -> 68k stopper -> grid
    s.glabel(j1, 20, y - 8, 180)
    s.wire(20, y - 8, 26, y - 8)
    hl, hr = s.series_h("R", s1, "68k", 33, y - 8)
    s.wire(26, y - 8, hl, y - 8)
    s.wire(hr, y - 8, 42, y - 8)
    s.wire(42, y - 8, 42, y)
    s.junction(42, y)
    # second jack, with the 1M to ground on its tip line -> 68k stopper -> grid
    s.glabel(j2, 20, y, 180)
    s.wire(20, y, 26, y)
    ll, lr = s.series_h("R", s2, "68k", 33, y)
    s.wire(26, y, ll, y)
    s.wire(lr, y, gx, y)
    s.junction(ll, y)
    s.sym("R", gref, "1M", ll, y + 3.81, lx=2.2, ly=0.0)
    s.gnd(ll, y + 7.62)
    # plate load 100k to B+4
    s.plate_load(plref, "100k", t["p"], "B+4")
    # cathode bias R + bypass cap
    s.wire(54, y + 7.62, 54, y + 10)
    s.wire(54, y + 10, 60, y + 10)
    s.shunt_rc(kref, kval, cbref, cbval, 60, y + 10)
    s.junction(60, y + 10)
    s.junction(60, y + 17.62)
    # plate stub -> coupler -> volume pot
    ty = y - 7.62 - 3.48
    my = ty + 3.81
    s.wire(54, ty, 66, ty)
    s.junction(54, ty)
    cl, cr = s.series_h("C", cpref, cpval, 70, ty)
    s.wire(cl, ty, 66, ty)
    s.wire(cr, ty, 80, ty)
    # Volume-pot lettering anchored below the wiper, clear of the pot body:
    # the default anchor laid "1M vol" across the wiper wire and RM's pin.
    s.sym("POT", vref, "1M vol", 80, my, lx=2.8, ly=2.2 if not caps else 3.4)
    s.wire(80, ty + 7.62, 80, ty + 9.5)
    s.gnd(80, ty + 9.5)
    # wiper -> 470k mixer -> shared V2A grid line
    s.wire(85.08, my, 88, my)
    ml, mr = s.series_h("R", mref, "470k", 92, my)
    s.wire(88, my, ml, my)
    s.wire(mr, my, MIXLINE_X, my)
    s.wire(MIXLINE_X, my, MIXLINE_X, V2_Y)
    if caps:
        # .005 from the top of the volume to its wiper
        s.sym("C", "C5", ".005u", 80, ty - 4.5, lx=2.4)
        s.wire(80, ty, 80, ty - 0.69)
        s.wire(80, ty - 8.31, 88, ty - 8.31)
        s.wire(88, ty - 8.31, 88, my)
        s.junction(80, ty)
        s.junction(88, my)
        # 500 pF across the 470k mixer
        s.sym("C", "C6", "500p", 92, my + 5.08, rot=90, lx=-0.6, ly=4.2)
        s.wire(ml, my, ml, my + 5.08)
        s.wire(mr, my, mr, my + 5.08)
        s.junction(ml, my)
        s.junction(mr, my)
s.junction(MIXLINE_X, 98.71)

# ==================== V2A second stage + V2B cathode follower ================
# Pins from the 100W volt chart: V2 pins 1/3 read 153/1.1 (this stage) and pins
# 6/7/8 read 260/153/153 (the follower).
t2a = s.triode("V2A", "ECC83", 110, V2_Y, unit=2)
s.wire(MIXLINE_X, V2_Y, t2a["g"][0], V2_Y)
# cathode 820R + 0.68u partial bypass (the drawing annotates a 1k variant)
s.wire(110, V2_Y + 7.62, 110, V2_Y + 10)
s.wire(110, V2_Y + 10, 116, V2_Y + 10)
s.shunt_rc("RK3", "820", "C7", ".68u", 116, V2_Y + 10)
s.junction(116, V2_Y + 10)
s.junction(116, V2_Y + 17.62)
s.plate_load("RL3", "100k", t2a["p"], "B+3")
# DC-coupled cathode follower: grid from the V2A plate stub tee
tee = V2_Y - 7.62 - 3.48
CF_DX = 10.0                            # room for C7 and V2A's lettering before the follower
s.wire(110, tee, 118 + CF_DX, tee)
s.junction(110, tee)
cf = len(s.items)
t2b = s.triode("V2B", "ECC83 CF", 126, V2_Y, unit=1)
s.wire(118, tee, 118, V2_Y)
s.wire(118, V2_Y, t2b["g"][0], V2_Y)
s.wire(126, V2_Y - 7.62, 126, V2_Y - 10.5)
s.glabel("B+3", 126, V2_Y - 10.5, 90)      # CF plate straight to the rail
s.wire(126, V2_Y + 7.62, 126, V2_Y + 10.5)
s.junction(126, V2_Y + 10.5)
s.sym("R", "RKCF", "100k", 126, V2_Y + 14.31)
s.gnd(126, V2_Y + 18.12)

# ======================= TMB tone stack (cathode-follower fed) ===============
# 33k slope; 500p treble / 250k; 0.022 bass / 1M; 0.022 mid / 25k.
CF = V2_Y + 10.5                           # cathode-follower output node
# Wired as the published model 1959 drawing (Unicord 70-6-11) draws it — the
# same network as the model 1987, JTM45 and 5F6-A sheets before it:
#   node A = cathode-follower output: 500 pF to the treble pot AND the 33k slope;
#   node B = the slope's foot: 0.022 uF to the treble-bottom/bass node, 0.022 uF
#            to the MIDDLE POT'S WIPER;
#   the bass pot is a rheostat (the drawing's arrow-through-body variable
#   resistor, with no strap drawn: the strapped end is our choice) in series down
#   the ladder, and the stack's output is the TREBLE WIPER ALONE.
ST_DX = 12.5                            # and for the follower's, before the stack
s.wire(126, CF, 133 + ST_DX, CF)
stack = len(s.items)
sl, sr = s.series_h("R", "RSL", "33k", 137, CF)   # second digit blotted: probable
s.wire(133, CF, sl, CF)
s.junction(133, CF)
s.wire(133, CF, 133, 126)                  # node A up to the 500 pF branch
s.wire(sr, CF, 145, CF)
s.junction(145, CF)
s.wire(145, CF, 145, 138)                  # node B riser, up to the bass cap
s.wire(145, CF, 145, 160)                  # node B riser, down to the mid cap
# treble branch: 500p -> 250k treble pot
tl, tr = s.series_h("C", "C8", "500p", 149, 126)
s.wire(133, 126, tl, 126)
s.wire(tr, 126, 156, 126)
s.sym("POT", "VR3", "250k treb", 156, 129.81)
# bass branch: node B -> 0.022 -> treble-bottom/bass node
bl, br = s.series_h("C", "C9", ".022u", 149, 138)
s.wire(145, 138, bl, 138)
s.wire(br, 138, 156, 138)
s.wire(156, 133.62, 156, 138)              # treble bottom lug -> bass node
s.junction(156, 138)
s.sym("POT", "VR4", "1M bass", 156, 141.81)
s.wire(161.08, 141.81, 165, 141.81)        # bass wiper strapped to the bass-cap end
s.wire(165, 141.81, 165, 138)
s.wire(165, 138, 156, 138)
# mid branch: node B -> 0.022 -> the middle pot's wiper
ml, mr = s.series_h("C", "C10", ".022u", 149, 160)
s.wire(145, 160, ml, 160)
s.wire(mr, 160, 163.6, 160)
s.wire(163.6, 160, 163.6, 151.81)
s.wire(163.6, 151.81, 161.08, 151.81)      # -> middle wiper
s.wire(156, 145.62, 156, 148)              # bass foot -> middle top
s.sym("POT", "VR5", "25k mid", 156, 151.81)
s.gnd(156, 155.62)
# treble wiper = stack output
s.wire(161.08, 129.81, 165, 129.81)
s.wire(165, 129.81, 165, 122)
slide(stack, ST_DX)
slide(cf, CF_DX)

# ===================== V3 long-tailed-pair phase inverter ===================
PI_DX = 29.0        # this block and the output stage, as one piece
pi = len(s.items)
GL = 178.4          # grid / grid-leak column
RC = 164.0          # V3A grid-leak return column
JY = 182.0          # tail-junction lane, clear below both bottles
ol, orr = s.series_h("C", "C11", ".022u", 173, 122)
s.wire(165 + CF_DX + ST_DX - PI_DX, 122, ol, 122)
s.wire(orr, 122, GL, 122)
# Pins from the 100W volt chart: V3 pin 1 reads 210, pin 6 195. The
# 82k side is worked out to be on pin 1: that gives two nearly equal currents.
t3a = s.triode("V3A", "ECC83", 186, 122, unit=2)
s.wire(GL, 122, t3a["g"][0], 122)
t3b = s.triode("V3B", "ECC83", 186, 158, unit=1)
s.plate_load("RLA", "82k", t3a["p"], "B+2")      # tone-stack-driven side
s.plate_load("RLB", "100k", t3b["p"], "B+2")
# 47 pF plate-to-plate compensation, drawn between the two plate rows
s.wire(186, 114.38, 201, 114.38)
s.junction(186, 114.38)
s.wire(201, 114.38, 201, 128.57)
s.sym("C", "C12", "47p", 201, 132.38)
s.wire(201, 136.19, 201, 150.38)
s.wire(201, 150.38, 186, 150.38)
s.junction(186, 150.38)
# shared tail: cathodes -> 470 -> J -> 10k -> PRES
s.wire(186, 129.62, 186, 132)
s.wire(186, 132, 192, 132)
s.wire(186, 165.62, 186, 168)
s.wire(186, 168, 192, 168)
s.wire(192, 132, 192, 175)
s.junction(192, 168)
rl, rr = s.series_h("R", "RTAIL", "470", 200, 175)
s.wire(192, 175, rl, 175)
s.wire(rr, 175, 208, 175)
s.wire(208, 175, 208, JY)
s.junction(208, JY)
s.sym("R", "RT2", "10k", 208, JY + 3.81)
s.wire(208, JY + 7.62, 208, 193)
s.glabel("PRES", 208, 193, 270)
# grid leaks, both returned to the tail junction along the JY lane
s.wire(GL, 122, GL, 126)
s.junction(GL, 122)
s.sym("R", "RGA", "1M", GL, 129.81, lx=-9.4)
s.wire(GL, 133.62, GL, 135.5)
s.wire(GL, 135.5, RC, 135.5)
s.wire(RC, 135.5, RC, JY)
s.wire(GL, 158, GL, 162)
s.sym("R", "RGB", "1M", GL, 165.81, lx=-9.4)
s.wire(GL, 169.62, GL, JY)
s.junction(GL, 158)
s.wire(GL, 158, t3b["g"][0], 158)
# 0.1 uF AC coupling from the presence / feedback node up to the V3B grid
s.wire(174, 158, GL, 158)
s.wire(174, 158, 174, 166.19)
s.sym("C", "C14", ".1u", 174, 170, lx=-6.0, ly=3.0)
s.wire(174, 173.81, 174, 176.5)
s.glabel("PRES", 174, 176.5, 270)
# the tail-junction lane itself
s.wire(RC, JY, GL, JY)
s.wire(GL, JY, 208, JY)
s.junction(GL, JY)

# ---- negative feedback + presence, at the tail foot --------------------
slide(pi, PI_DX)
nfb = len(s.items)
nl, nr = s.series_h("R", "RNFB", "47k", 141, JY)
s.wire(nr, JY, 160, JY)
s.wire(154, JY, 154, JY - 3)
s.glabel("PRES", 154, JY - 3, 90)
s.junction(154, JY)
s.wire(nl, JY, 134, JY)
s.glabel("SPKR", 134, JY, 180)
s.wire(160, JY, 160, 188)
s.sym("POT", "VR6", "5k presence", 160, 191.81, lx=-14.0, ly=6.5)
s.gnd(160, 195.62)                       # lower track lug is grounded
s.wire(165.08, 191.81, 170, 191.81)
s.sym("C", "C13", ".1u", 170, 195.62, lx=2.2)
s.gnd(170, 199.43)
slide(nfb, 17.0)                        # under the tone stack


# ======================= EL34 quartet, fixed bias ===========================
# Two valves per phase. Each PI plate drives a 0.022 uF coupler onto a grid
# line carrying one 120 k leak to the bias supply and a 5.6 k stopper per valve.
out = len(s.items)
for plate_y, cref, glref, gcol, pairs in [
        (114.38, "C15", "RGL1", 228,
         [(55, "V4", "RS4", "RSC4"), (90, "V5", "RS5", "RSC5")]),
        (150.38, "C16", "RGL2", 232,
         [(165, "V6", "RS6", "RSC6"), (200, "V7", "RS7", "RSC7")])]:
    gys = [g for g, _, _, _ in pairs]
    top, bot = min(gys + [plate_y]), max(gys + [plate_y])
    s.wire(201, plate_y, 206, plate_y)
    s.junction(201, plate_y)
    cl, cr = s.series_h("C", cref, ".022u", 212, plate_y)
    s.wire(206, plate_y, cl, plate_y)
    s.wire(cr, plate_y, gcol, plate_y)
    s.wire(gcol, top, gcol, bot)
    for gy in gys + [plate_y]:
        if top < gy < bot:
            s.junction(gcol, gy)
    for gy, vref2, stref, scref in pairs:
        sl2, sr2 = s.series_h("R", stref, "5.6k", gcol + 6, gy)
        s.wire(gcol, gy, sl2, gy)
        p = s.pentode(vref2, "EL34", 252, gy, lx=-14.0, ly=4.0)
        s.wire(sr2, gy, p["g1"][0], gy)
        # 1 k screen stopper from the screen node, after the choke
        s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 1.9, p["g2"][1])
        sc1, sc2 = s.series_h("R", scref, "1k", p["g2"][0] + 5.71, p["g2"][1])
        s.wire(sc2, p["g2"][1], p["g2"][0] + 11.5, p["g2"][1])
        s.glabel("SCREENS", p["g2"][0] + 11.5, p["g2"][1], 0)
        s.gnd(252, p["k"][1])
    # 120 k grid leak for the pair -> adjustable bias line
    s.junction(gcol, bot)
    s.wire(gcol, bot, gcol, bot + 5.62)
    s.sym("R", glref, "120k", gcol, bot + 9.43, lx=-9.6)
    s.wire(gcol, bot + 13.24, gcol, bot + 15.78)
    s.glabel("-BIAS", gcol, bot + 15.78, 270)

# ---- output transformer ----------------------------------------------------
s.sym("OT_PP", "T1", "OT", 300, 130, lx=-6.35, ly=-14.0)
s.wire(252, 46.745, 252, 40)               # V4 plate
s.wire(252, 40, 284, 40)
s.wire(284, 40, 284, 124.92)
s.wire(252, 81.745, 252, 75)               # V5 plate joins the same primary end
s.wire(252, 75, 284, 75)
s.junction(284, 75)
s.wire(284, 124.92, 291.11, 124.92)
s.wire(252, 156.745, 252, 150)             # V6 plate
s.wire(252, 150, 288, 150)
s.wire(252, 191.745, 252, 185)             # V7 plate
s.wire(252, 185, 288, 185)
s.wire(288, 185, 288, 135.08)
s.junction(288, 150)
s.wire(288, 135.08, 291.11, 135.08)
s.wire(291.11, 130, 280, 130)              # primary centre tap: ahead of the choke
s.wire(280, 130, 280, 133)
s.glabel("B+1", 280, 133, 270)
s.wire(308.89, 127.46, 313, 127.46)
s.glabel("SPKR", 313, 127.46, 0)
s.wire(308.89, 132.54, 313, 132.54)
s.glabel("GND", 313, 132.54, 0)

slide(out, PI_DX)

# ======================= power supply — silicon bridge ======================
PY = 226.0
psu = len(s.items)
s.text("Power: a centre-tapped HT winding and a silicon bridge; a series pair of 100 µF on the output transformer's centre tap;", 20, 210, 1.4)
s.text("a choke to the screen node, which has a second pair with 56 k sharing resistors; then 20 k and two 10 k droppers.", 20, 214.5, 1.4)
# bridge: two legs, each an upper and a lower arm between the rails
for x, dU, dL, lab, lx_off in [(44, "D2", "D4", "HT_A", -8), (64, "D3", "D5", "HT_B", 8)]:
    s.sym("DIODE_SS", dU, "A10D10", x, 235, rot=90, lx=2.6, ly=-1.2)
    s.wire(x, 229.92, x, PY)
    s.wire(x, 240.08, x, 246)
    s.sym("DIODE_SS", dL, "A10D10", x, 258, rot=90, lx=2.6, ly=-1.2)
    s.wire(x, 252.92, x, 246)
    s.wire(x, 263.08, x, 265)
    s.junction(x, 246)
    if x == 64:
        s.junction(x, PY)
    s.wire(x, 246, x + lx_off, 246)
    s.glabel(lab, x + lx_off, 246, 180 if lx_off < 0 else 0)
s.wire(44, PY, 64, PY)
s.wire(44, 265, 64, 265)
s.gnd(54, 265)
s.junction(54, 265)
# First pair: on the bridge output, which feeds the output transformer's centre tap
# (through the 1 A fuse, not drawn here). Its midpoint goes to the HT winding's centre
# tap. It has no sharing resistors.
s.wire(64, PY, 118.38, PY)
s.sym("C", "C19", "100u", 92, PY + 3.81)
s.sym("C", "C20", "100u", 92, PY + 11.43)
s.junction(92, PY)
s.junction(92, PY + 7.62)
s.wire(92, PY + 7.62, 86, PY + 7.62)
s.glabel("HT_CT", 86, PY + 7.62, 180)
s.gnd(92, PY + 15.24)
s.junction(108, PY)
s.wire(108, PY, 108, PY - 3)
s.glabel("B+1", 108, PY - 3, 90)
# choke, no value printed
s.sym("CHOKE", "L1", "choke", 126, PY, lx=-4.0, ly=-6.4)
# Second pair: on the screen node, with a 56 k resistor across each half.
s.wire(133.62, PY, 163.19, PY)
for x, lib, upper, lower, val in [(140, "C", "C21", "C22", "100u"),
                                  (152, "R", "RB1", "RB2", "56k")]:
    s.sym(lib, upper, val, x, PY + 3.81)
    s.sym(lib, lower, val, x, PY + 11.43)
    s.junction(x, PY)
s.wire(140, PY + 7.62, 152, PY + 7.62)
s.junction(140, PY + 7.62)
s.junction(152, PY + 7.62)
s.wire(140, PY + 15.24, 152, PY + 15.24)
s.gnd(140, PY + 15.24)
s.junction(140, PY + 15.24)
s.junction(158, PY)
s.wire(158, PY, 158, PY - 3)
s.glabel("SCREENS", 158, PY - 3, 90)
# dropper chain: 20k -> B+2 (phase inverter), 10k -> B+3, 10k -> B+4. Four 50 uF:
# two on the phase-inverter rail, one on each of the other two.
for x0, xe, rref, rval, rail, caps in [
        (167, 206.19, "RD1", "20k", "B+2", [(182, "C23"), (195, "C24")]),
        (210, 236.19, "RD2", "10k", "B+3", [(225, "C25")]),
        (240, 255, "RD3", "10k", "B+4", [(255, "C27")])]:
    dl, dr = s.series_h("R", rref, rval, x0, PY)
    s.wire(dr, PY, xe, PY)
    s.junction(x0 + 8, PY)
    s.wire(x0 + 8, PY - 3, x0 + 8, PY)
    s.glabel(rail, x0 + 8, PY - 3, 90)
    for cx, cref2 in caps:
        if cx != xe:                      # the chain ends on its last can
            s.junction(cx, PY)
        s.sym("C", cref2, "50u", cx, PY + 3.81)
        s.gnd(cx, PY + 7.62)

# ======================= negative-bias supply ===============================
BY = 252.0
# The Unicord 70-6-11 drawing feeds the bias supply from a SEPARATE winding,
# not from the HT winding: the drawing grounds one end of it and runs the other
# through the 27k (22k annotated) IN SERIES into the 1008 diode, cathode toward
# the 27k. No PT is drawn on this sheet, so that hot end is the BIAS W label.
# The first 8 µF hangs on the diode's anode; the 15k runs to the bias node,
# which carries the second 8 µF, feeds both grid leaks as -BIAS, and is bled to
# ground through the 47k and the 27k trimmer drawn as a variable resistor.
s.glabel("BIAS W", 116, BY, 180)
ba_l, ba_r = s.series_h("R", "RBA", "27k", 121.5, BY)
s.wire(116, BY, ba_l, BY)
s.wire(ba_r, BY, 125.92, BY)
s.sym("DIODE_SS", "D1", "1008", 131, BY, rot=180, lx=-2.4, ly=-5.4, label_rot=0)
s.wire(136.08, BY, 146, BY)
s.junction(146, BY)
s.sym("C", "C17", "8u", 146, BY + 3.81, lx=2.2)
s.gnd(146, BY + 7.62)
bl2, br2 = s.series_h("R", "RBB", "15k", 156, BY)
s.wire(146, BY, bl2, BY)
s.wire(br2, BY, 166, BY)
s.junction(166, BY)
s.sym("C", "C18", "8u", 166, BY + 3.81, lx=-4.6)
s.gnd(166, BY + 7.62)
cl2, cr2 = s.series_h("R", "RBC", "47k", 176, BY)
s.wire(166, BY, cl2, BY)
s.wire(cr2, BY, 186, BY)
s.sym("POT", "VR7", "27k bias adj", 186, BY + 3.81, lx=6.0, ly=-5.6)
s.gnd(186, BY + 7.62)
s.wire(191.08, BY + 3.81, 191.08, BY)                  # wiper strapped to the end the 47k
s.wire(191.08, BY, 186, BY)                            # feeds: a variable resistor
s.junction(186, BY)
s.junction(169.5, BY)                                  # the bias node -> both grid leaks
s.wire(169.5, BY, 169.5, BY + 12)
s.wire(169.5, BY + 12, 205, BY + 12)
s.glabel("-BIAS", 205, BY + 12, 0)


# ---- 0.22 uF across each half of the HT winding, midpoint on its centre tap ---
SY = 282.0
s.glabel("HT_A", 36, SY, 180)
c1, c2 = s.series_h("C", "C29", ".22u", 44, SY)
s.wire(36, SY, c1, SY)
c3, c4 = s.series_h("C", "C30", ".22u", 64, SY)
s.wire(c2, SY, c3, SY)
s.wire(c4, SY, 72, SY)
s.glabel("HT_B", 72, SY, 0)
s.junction(54, SY)
s.wire(54, SY, 54, SY + 3)
s.glabel("HT_CT", 54, SY + 3, 270)

for note in [
    "The drawing prints no channel names. Its upper pair of jacks feeds the triode with 2.7 k and .0022 µF; its lower pair feeds the triode with 820 ohm and .022 µF.",
    "The drawing prints no pins. V2's come from the published 100 W volt chart (6550 version), V1's and V3's are worked out from its voltages, V4 to V7 follow the EL34 basing.",
    "The choke's value is not printed. The 1 A fuse, between the first capacitor pair and the output transformer's centre tap, is left out here.",
    "Bias W is one end of a separate bias winding; the drawing grounds the other end.",
    "Feedback comes from the 8 ohm tap. The 5 k presence track runs from the foot of the 10 k tail to ground, with 0.1 µF from its wiper to ground.",
    "Also on the drawing and left out here: the heaters; the pilot lamp across them; the switch contacts on the input jacks; the two-pole standby switch between the HT winding and the bridge;",
    "and the mains side (4 A fuse, single-pole switch, 110/120/200/225/245 V selector).",
    "The drawing marks no clockwise end on any control. Clockwise here is our reading: louder, more treble, more bass, more middle, more presence, more negative bias.",
    "Bass and Bias are drawn as variable resistors with no strap; the strapped ends are our choice.",
    "Capacitor voltage ratings are ours: the drawing prints none.",
    "Not certain on the drawing: RGL1 and RGL2 (120 k or 220 k), RSL (33 k probable) and D1's type (1008 or 10D8).",
]:
    s.note(note)

slide(psu, 0, 8.0)                      # the whole section, clear of the output grids above

s.write(OUT, [
    "Four EL34s in parallel push-pull off a silicon bridge: the 100 W head on the model 1987's front end.",
    "The two channels differ at the cathode and at the coupler; the 2.7 k channel also has .005 µF across its volume and 500 pF across its 470 k.",
])
print(f"wrote {OUT}")
