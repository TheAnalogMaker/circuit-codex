#!/usr/bin/env python3
"""Generate amps/5e8a/schematic.kicad_sch from the stage-template library.

Values and topology per both pages of the published Fender "Twin-Amp" Model
5E8-A — see amps/5e8a/meta.yaml. Redrawn from the facts
read there, never traced.

The drawing has ten triode and pentode sections on six bottles plus two parallel 5U4GA
rectifiers:

  - Bright channel (V1, 12AY7): two input jacks with switch contacts (no grid
    stoppers, 1 M leaks to ground), each feeding one triode half: jack 1 the
    pin 6/7/8 half, jack 2 the pin 1/2/3 half, per the layout page. Each half has its own 100 k plate
    load from B+4 and its own 100 k summing resistor into CC1 (.02 uF 600 V) —
    no direct plate-to-plate tie.
  - Normal channel (V2, 12AY7): the same 100 k load / 100 k summing bridge into
    CC2 (.02 uF 600 V).
  - All four input triode cathodes share one 470 R resistor bypassed by
    250 uF 6 V.
  - Third 12AY7: gain stage (V3A, unit 2 from the layout socket wiring)
    direct-coupled to a cathode follower (V3B, unit 1).
  - Split treble/bass tone network off V3B's cathode (same topology as 5E6-A):
    C4 250 pF -> VR3 1 M Treble -> C7 .01 uF 400 V (layout 600 V) to ground,
    plus C8 47 pF (layout only) across VR3; C3 .1 uF 200 V -> RBL 220 k to
    ground and RFB 10 M back to V3A's grid -> RTS 220 k -> VR4 1 M Bass wiper
    (one end grounded, other through CBS .005 uF 600 V to ground) -> RTO 220 k
    -> VR3 wiper (V4A grid).
  - 12AX7: driver (V4A, unit 2) with 56 k NFB and 5 k Presence + .1 uF 200 V on
    its cathode -> CC3 .02 uF 600 V -> split-load cathodyne (V4B, unit 1) with
    56 k plate load, 1.5 k + 56 k cathode, and 1 M grid leak to their junction.
  - Fixed-bias 6L6G pair (V5, V6): C5 .1 uF 400 V (plate) and C6 .1 uF 200 V
    (cathode) into 220 k leaks from -42 V and 1.5 k grid stoppers. No screen
    resistors: screens and OT centre tap share B+2 (+405 V).
  - Power supply: two 5U4GA in parallel -> 16 uF (+415 V B+1) -> choke ->
    two 16 uF (+405 V B+2) -> 10 k -> 16 uF (+300 V B+3) -> 10 k -> 8 uF
    (+235 V B+4). Bias supply: HT tap -> 3.3 k -> selenium rectifier -> -42 V
    with 100 uF 25 V (+ to ground) and 56 k bleeder.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "5e8a" / "schematic.kicad_sch"
s = Sch()


def series_hl(lib, ref, val, x, y, lx, ly):
    """series_h with authored lettering, for a body whose default slot is taken."""
    s.sym(lib, ref, val, x, y, rot=90, lx=lx, ly=ly)
    return (x - 3.81, x + 3.81)


# ---- V1 (Bright) & V2 (Normal) — two 12AY7 input channels ----------------
# Each channel gets a full 12AY7 with two 100 k plate loads and two 100 k
# summing resistors meeting at the coupler node. Short wire leads ahead of
# every grid leave room for voltage labels. All four cathodes share RK1/C1.
CH_SPECS = [
    # (y_a, y_b, jack_a, jack_b, rg_a, rg_b, p_a, p_b, rl_a, rl_b, rs_a, rs_b, cc, vr, rm, bright)
    (40, 84, "JB2", "JB1", "RG1A", "RG1B", "V1A", "V1B",
     "RL1A", "RL1B", "RSUM1A", "RSUM1B", "CC1", "VR1", "RM1", True),
    (128, 172, "JN2", "JN1", "RG2A", "RG2B", "V2A", "V2B",
     "RL2A", "RL2B", "RSUM2A", "RSUM2B", "CC2", "VR2", "RM2", False),
]

JX = 12.0            # input-jack centres (mirrored: contacts face right)
cathode_x = 63.0
cathode_ys = []

for (ya, yb, la, lb, rga, rgb, pa, pb, rla, rlb, rsa, rsb, cc, vr, rm, bright) in CH_SPECS:
    ta = s.triode(pa, "12AY7", 52, ya, lx=-11.5, ly=3.4, unit=2)
    tb = s.triode(pb, "12AY7", 52, yb, lx=-11.5, ly=3.4, unit=1)

    # Inputs: jack -> 1 M leak -> short lead to grid. Both pages draw both
    # switch contacts: jack 1's to ground, jack 2's to jack 1's tip.
    ja = s.jack_sw(la, "input 2", JX, ya + 2.54, mirror=True, lx=-8.5)
    jb = s.jack_sw(lb, "input 1", JX, yb + 2.54, mirror=True, lx=-8.5)
    for j in (ja, jb):
        sx, sy = j["sleeve"]
        s.wire(sx, sy, sx + 2.5, sy)
        s.gnd(sx + 2.5, sy)
    nx, ny = jb["norm"]
    s.wire(nx, ny, nx + 2.5, ny)
    s.wire(nx + 2.5, ny, nx + 2.5, jb["sleeve"][1])
    s.junction(nx + 2.5, jb["sleeve"][1])
    nx, ny = ja["norm"]
    s.wire(nx, ny, 23.0, ny)
    s.wire(23.0, ny, 23.0, yb)
    s.junction(23.0, yb)
    for y, j, rg, t in [(ya, ja, rga, ta), (yb, jb, rgb, tb)]:
        s.wire(j["tip"][0], y, t["g"][0], y)
        s.junction(34, y)
        s.sym("R", rg, "1M", 34, y + 3.81, lx=-9.8, ly=0.0)
        s.gnd(34, y + 7.62)

    # Separate 100 k plate loads to B+4
    s.plate_load(rla, "100k", ta["p"], "B+4")
    s.plate_load(rlb, "100k", tb["p"], "B+4")

    # Separate 100 k summing resistors meeting at mid-y
    tea = ya - 7.62 - 3.48
    teb = yb - 7.62 - 3.48
    ymid = (tea + teb) / 2.0  # ya + 5.9
    sx = 74.0
    s.junction(52, tea)
    s.wire(52, tea, sx, tea)
    s.wire(sx, tea, sx, ymid - 11.43)
    s.sym("R", rsa, "100k", sx, ymid - 7.62, lx=2.2, ly=0.0)
    s.wire(sx, ymid - 3.81, sx, ymid)

    s.junction(52, teb)
    s.wire(52, teb, sx, teb)
    s.wire(sx, teb, sx, ymid + 11.43)
    s.sym("R", rsb, "100k", sx, ymid + 7.62, lx=2.2, ly=0.0)
    s.wire(sx, ymid + 3.81, sx, ymid)
    s.junction(sx, ymid)

    # Coupler -> Volume pot (+ bright cap on Bright) -> 270 k mixer
    cl, cr = s.series_h("C", cc, ".02u 600V", 86, ymid)
    s.wire(sx, ymid, cl, ymid)
    s.wire(cr, ymid, 98, ymid)
    s.sym("POT", vr, "1M vol", 98, ymid + 3.81, lx=2.8, ly=5.6)
    s.gnd(98, ymid + 7.62)
    if bright:
        s.junction(98, ymid)
        s.wire(98, ymid, 98, ymid - 6.0)
        bl, br = s.series_h("C", "CBR", "100p", 102.0, ymid - 6.0)
        s.wire(98, ymid - 6.0, bl, ymid - 6.0)
        s.wire(br, ymid - 6.0, 105.81, ymid - 6.0)
        s.wire(105.81, ymid - 6.0, 105.81, ymid + 3.81)
        s.junction(105.81, ymid + 3.81)
    ml, mr = s.series_h("R", rm, "270k", 112.0, ymid + 3.81)
    s.wire(103.08, ymid + 3.81, ml, ymid + 3.81)
    s.wire(mr, ymid + 3.81, 120.0, ymid + 3.81)
    s.wire(120.0, ymid + 3.81, 120.0, 95.0)

    # Connect cathodes to shared vertical cathode bus (clear of plate tees)
    for t, y in [(ta, ya), (tb, yb)]:
        ky = y + 7.62 + 3.0
        s.wire(52, t["k"][1], 52, ky)
        s.wire(52, ky, cathode_x, ky)
        cathode_ys.append(ky)

# Shared cathode bus for all four input triodes -> RK1 470 / C1 250u
s.wire(cathode_x, min(cathode_ys), cathode_x, 188.0)
for ky in cathode_ys:
    s.junction(cathode_x, ky)
s.shunt_rc("RK1", "470", "C1", "250u 6V", cathode_x, 188.0, dx=11.0)
s.junction(120.0, 95.0)

# ---- V3A gain + DC-coupled cathode follower (12AY7) ----------------------
# Layout socket wiring: V3A plate (+110 V) is pin 1 (unit 2), V3B plate
# (+235 V) is pin 6 (unit 1).
t3a = s.triode("V3A", "12AY7", 136.0, 95.0, lx=-9.8, ly=3.6, unit=2)
s.wire(120.0, 95.0, t3a["g"][0], 95.0)
s.wire(136.0, t3a["k"][1], 136.0, 108.0)
s.shunt_rc("RK2", "1.5k", "C2", "25u 25V", 136.0, 108.0, dx=11.0)
s.plate_load("RL3", "100k", t3a["p"], "B+4")

# RFB 10 M back to V3A grid from tone network's first node (N1)
s.wire(120.0, 95.0, 120.0, 68.0)
s.junction(120.0, 68.0)
fl, fr = s.series_h("R", "RFB", "10M", 154.0, 68.0)
s.wire(120.0, 68.0, fl, 68.0)
s.wire(fr, 68.0, 174.0, 68.0)
s.wire(174.0, 68.0, 174.0, 108.0)

# Direct-coupled cathode follower V3B
tee3 = 95.0 - 7.62 - 3.48
s.wire(136.0, tee3, 145.0, tee3)
s.junction(136.0, tee3)
tcf = s.triode("V3B", "12AY7 CF", 156.0, 95.0, lx=4.2, ly=-1.6, unit=1)
s.wire(145.0, tee3, 145.0, 95.0)
s.wire(145.0, 95.0, tcf["g"][0], 95.0)
s.wire(156.0, tcf["p"][1], 156.0, 82.0)
s.glabel("B+4", 156.0, 82.0, 90)
s.wire(156.0, tcf["k"][1], 156.0, 108.0)
s.junction(156.0, 108.0)
s.sym("R", "RKCF", "100k", 156.0, 111.81, lx=-10.0, ly=0.0)
s.gnd(156.0, 115.62)

# ---- Split treble/bass tone network (same topology as 5E6-A) -------------
s.wire(156.0, 108.0, 162.0, 108.0)
s.junction(162.0, 108.0)
# Treble branch: KCF -> C4 250p -> VR3 1M -> C7 .01u 400V -> GND
s.wire(162.0, 108.0, 162.0, 79.0)
s.wire(162.0, 79.0, 166.19, 79.0)
tl, tr = s.series_h("C", "C4", "250p", 170.0, 79.0)
s.wire(tr, 79.0, 184.0, 79.0)
s.sym("POT", "VR3", "1M treb", 184.0, 82.81, lx=10.2, ly=-4.2)
s.sym("C", "C7", ".01u 400V", 184.0, 90.43, lx=2.6, ly=0.0)
s.gnd(184.0, 94.24)
# C8 47p (layout only) across Treble from wiper to C4 lug
s.junction(184.0, 79.0)
s.wire(184.0, 79.0, 184.0, 74.0)
c8l, c8r = s.series_h("C", "C8", "47p", 189.0, 74.0)
s.wire(184.0, 74.0, c8l, 74.0)
s.wire(c8r, 74.0, 192.81, 74.0)
s.wire(192.81, 74.0, 192.81, 82.81)
s.junction(192.81, 82.81)
# Treble wiper -> driver grid
s.wire(189.08, 82.81, 212.0, 82.81)
s.wire(212.0, 82.81, 212.0, 118.0)

# Bass branch: KCF -> C3 .1u 200V -> N1 (RBL 220k GND + RFB 10M) -> RTS 220k
# -> VR4 1M wiper (end grounded, other end CBS .005u 600V) -> RTO 220k -> out
c3l, c3r = s.series_h("C", "C3", ".1u 200V", 168.0, 108.0)
s.wire(162.0, 108.0, c3l, 108.0)
s.wire(c3r, 108.0, 174.0, 108.0)
s.junction(174.0, 108.0)
s.sym("R", "RBL", "220k", 174.0, 111.81, lx=-9.8, ly=0.0)
s.gnd(174.0, 115.62)
sl, sr = series_hl("R", "RTS", "220k", 183.0, 108.0, lx=-4.0, ly=2.8)
s.wire(174.0, 108.0, sl, 108.0)
s.wire(sr, 108.0, 193.0, 108.0)
s.junction(193.0, 108.0)
s.wire(193.0, 108.0, 193.0, 121.0)
# Mirrored, so pin 1 (clockwise) is the lower end: the layout page grounds the
# left (counter-clockwise) lug and puts the .005 on the right one.
s.sym("POT", "VR4", "1M bass", 187.92, 121.0, lx=7.6, ly=-2.5, mirror="x")
s.wire(187.92, 117.19, 181.0, 117.19)
s.wire(181.0, 117.19, 181.0, 120.0)
s.gnd(181.0, 120.0)
s.sym("C", "CBS", ".005u 600V", 187.92, 128.62, lx=2.6, ly=0.0)
s.gnd(187.92, 132.43)
rol, ror = s.series_h("R", "RTO", "220k", 203.0, 108.0)
s.wire(193.0, 108.0, rol, 108.0)
s.wire(ror, 108.0, 212.0, 108.0)
s.junction(212.0, 108.0)

# ---- V4A driver + V4B split-load cathodyne (12AX7) -----------------------
# Layout socket wiring: V4A driver is pin 1 (unit 2), V4B cathodyne is pin 6 (unit 1).
bt = s.triode("V4A", "12AX7", 230.0, 118.0, lx=4.6, ly=3.6, unit=2)
s.wire(212.0, 118.0, bt["g"][0], 118.0)  # long lead clear for grid label
tp = s.triode("V4B", "12AX7", 230.0, 74.0, lx=-11.5, ly=3.4, unit=1)
s.plate_load("RLD", "100k", bt["p"], "B+3")
s.plate_load("RLA", "56k", tp["p"], "B+3")

# Driver cathode -> 1.5 k -> ground; 56 k NFB and 5 k Presence + .1 uF
s.wire(230.0, bt["k"][1], 230.0, 131.0)
s.junction(230.0, 131.0)
s.sym("R", "RK3", "1.5k", 230.0, 134.81, lx=2.4, ly=0.0)
s.gnd(230.0, 138.62)

# Driver plate tee -> CC3 .02u 600V -> cathodyne grid (with short lead)
tee4a = 118.0 - 7.62 - 3.48  # 106.9
s.junction(230.0, tee4a)
c3cl, c3cr = s.series_h("C", "CC3", ".02u 600V", 221.0, tee4a)
s.wire(c3cr, tee4a, 230.0, tee4a)
s.wire(c3cl, tee4a, 215.0, tee4a)
s.wire(215.0, tee4a, 215.0, 100.0)  # up, clear of RTO's lead to the driver grid
s.wire(215.0, 100.0, 206.0, 100.0)
s.wire(206.0, 100.0, 206.0, 74.0)
s.wire(206.0, 74.0, tp["g"][0], 74.0)  # generous lead for GPI voltage label

# Cathodyne cathode chain: 1.5 k -> JPI -> 56 k -> ground
s.wire(230.0, tp["k"][1], 230.0, 84.0)
s.wire(230.0, 84.0, 244.0, 84.0)
s.sym("R", "RKA", "1.5k", 244.0, 87.81, lx=2.4, ly=0.0)
s.junction(244.0, 91.62)
s.sym("R", "RKB", "56k", 244.0, 95.43, lx=2.4, ly=0.0)
s.gnd(244.0, 99.24)
# Cathodyne grid leak RGPI 1 M -> JPI
s.junction(206.0, 91.62)
gbl, gbr = s.series_h("R", "RGPI", "1M", 220.0, 91.62)
s.wire(206.0, 91.62, gbl, 91.62)
s.wire(gbr, 91.62, 244.0, 91.62)

# NFB (56 k) + Presence (5 k + .1 uF 200 V) on V4A cathode
s.wire(230.0, 131.0, 206.0, 131.0)
s.wire(206.0, 131.0, 206.0, 147.0)
s.junction(206.0, 147.0)
nl, nr = s.series_h("R", "RNF", "56k", 188.0, 147.0)
s.wire(nr, 147.0, 206.0, 147.0)
s.wire(174.0, 147.0, nl, 147.0)
s.glabel("SPKR", 174.0, 147.0, 180)
s.sym("POT", "VR5", "5k pres", 206.0, 150.81, lx=2.6, ly=-6.4)
s.wire(211.08, 150.81, 224.0, 150.81)
s.wire(206.0, 154.62, 206.0, 157.0)
s.wire(206.0, 157.0, 217.0, 157.0)
s.wire(217.0, 157.0, 217.0, 150.81)
s.junction(217.0, 150.81)
s.sym("C", "CPR", ".1u 200V", 224.0, 154.62, lx=2.6, ly=0.0)
s.gnd(224.0, 158.43)

# ---- 6L6G pair (V5, V6), fixed bias -------------------------------------
# Leave a generous wire lead between the 1.5 k stopper and the 6L6G grid pin
# so the grid reads plainly.
tee4b = 74.0 - 7.62 - 3.48  # 62.9
for gy, pref, cref, cval, glref, gstop in [
    (66.0, "V5", "C5", ".1u 400V", "RGL1", "R5S"),
    (128.0, "V6", "C6", ".1u 200V", "RGL2", "R6S"),
]:
    if gy == 66.0:
        s.junction(230.0, tee4b)
        cl, cr = s.series_h("C", cref, cval, 248.0, tee4b)
        s.wire(230.0, tee4b, cl, tee4b)
        s.wire(cr, tee4b, 260.0, tee4b)
        s.wire(260.0, tee4b, 260.0, gy)
    else:
        s.junction(244.0, 84.0)
        cl, cr = s.series_h("C", cref, cval, 254.0, 84.0)
        s.wire(244.0, 84.0, cl, 84.0)
        s.wire(cr, 84.0, 260.0, 84.0)
        s.wire(260.0, 84.0, 260.0, gy)

    p = s.pentode(pref, "6L6G", 288.0, gy, lx=-14.0, ly=-12.0)
    gl, gr = s.series_h("R", gstop, "1.5k", 268.0, gy)
    s.wire(260.0, gy, gl, gy)
    s.wire(gr, gy, p["g1"][0], gy)
    s.junction(260.0, gy)
    s.sym("R", glref, "220k", 260.0, gy + 3.81, lx=-10.2, ly=0.0)
    s.wire(260.0, gy + 7.62, 260.0, gy + 11.0)
    s.glabel("-42V", 260.0, gy + 11.0, 270)
    s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 6.0, p["g2"][1])
    s.glabel("B+2", p["g2"][0] + 6.0, p["g2"][1], 0)
    s.gnd(288.0, p["k"][1])

# ---- Output transformer (T2) ---------------------------------------------
s.sym("OT_PP", "T2", "no number printed", 322.0, 97.0)
s.wire(288.0, 66.0 - 0.635 - 7.62, 288.0, 52.0)
s.wire(288.0, 52.0, 313.11, 52.0)
s.wire(313.11, 52.0, 313.11, 91.92)
s.wire(288.0, 128.0 - 0.635 - 7.62, 288.0, 114.0)
s.wire(288.0, 114.0, 307.0, 114.0)
s.wire(307.0, 114.0, 307.0, 102.08)
s.wire(307.0, 102.08, 313.11, 102.08)
s.wire(313.11, 97.0, 305.0, 97.0)
s.wire(305.0, 97.0, 305.0, 92.0)
s.glabel("B+2", 305.0, 92.0, 90)
s.wire(330.89, 94.46, 336.0, 94.46)
s.glabel("SPKR", 336.0, 94.46, 0)
s.wire(330.89, 99.54, 336.0, 99.54)
s.glabel("GND", 336.0, 99.54, 0)

# ---- Power supply: two 5U4GA in parallel, choke, two 10 k droppers -------
s.text("Two 5U4GA in parallel · choke · bias: 3.3 k + selenium rect → −42 V", 26, 210, 1.4)
for x, ref, ht in [(26, "V7A", "HT_A"), (43, "V7B", "HT_B"),
                   (66, "V8A", "HT_A"), (83, "V8B", "HT_B")]:
    s.glabel(ht, x, 216, 90)
    s.wire(x, 216, x, 218.66)
    s.diode_tube(ref, "5U4GA", x, 226.28, lx=5.5, ly=-1.0)
    s.wire(x, 233.9, x, 238)
s.wire(26, 238, 104, 238)
for x in (43, 66, 83):
    s.junction(x, 238)
s.junction(92, 238)
s.sym("C", "C9", "16u 450V", 92, 241.81, lx=-14.0, ly=0.0)
s.gnd(92, 245.62)
s.junction(99, 238)
s.glabel("B+1", 99, 233, 90)
s.wire(99, 233, 99, 238)
s.sym("CHOKE", "L1", "no number printed", 111.62, 238, lx=-15.0, ly=-7.2)
s.wire(119.24, 238, 146, 238)
s.junction(126, 238)
s.glabel("B+2", 126, 233, 90)
s.wire(126, 233, 126, 238)
s.junction(132, 238)
s.sym("C", "C10", "16u 450V", 132, 241.81, lx=-14.0, ly=0.0)
s.gnd(132, 245.62)
s.junction(142, 238)
s.sym("C", "C11", "16u 450V", 142, 241.81, lx=2.4, ly=0.0)
s.gnd(142, 245.62)

l, r = s.series_h("R", "RD1", "10k", 156, 238)
s.wire(146, 238, l, 238)
s.wire(r, 238, 178, 238)
s.junction(168, 238)
s.glabel("B+3", 168, 233, 90)
s.wire(168, 233, 168, 238)
s.junction(174, 238)
s.sym("C", "C12", "16u 450V", 174, 241.81, lx=2.4, ly=0.0)
s.gnd(174, 245.62)

l, r = s.series_h("R", "RD2", "10k", 188, 238)
s.wire(178, 238, l, 238)
s.wire(r, 238, 208, 238)
s.junction(200, 238)
s.glabel("B+4", 200, 233, 90)
s.wire(200, 233, 200, 238)
s.sym("C", "C13", "8u 450V", 208, 241.81, lx=2.4, ly=0.0)
s.gnd(208, 245.62)

# ---- Bias supply: HT_TAP -> 3.3k -> selenium -> -42V --------------------
s.glabel("HT_TAP", 214, 218, 180)
l, r = series_hl("R", "RB1", "3.3k", 224, 218, lx=-3.6, ly=2.8)
s.wire(214, 218, l, 218)
s.wire(r, 218, 236, 218)
s.sym("DIODE_SS", "D1", "SEL", 241.08, 218, lx=-1.0, ly=-4.2, rot=180, label_rot=0)
s.wire(246.16, 218, 268, 218)
s.junction(254, 218)
s.sym("R", "RB2", "56k", 254, 221.81, lx=-8.2, ly=0.0)
s.gnd(254, 225.62)
s.junction(262, 218)
s.sym("C", "C14", "100u 25V", 262, 221.81, lx=2.6, ly=0.0)
s.gnd(262, 225.62)
s.glabel("-42V", 268, 218, 0)

# ---- Power transformer (T1) ---------------------------------------------
pt = s.pt("T1", "no number printed", 296, 234, tap=True)
s.wire(pt["pri1"][0], pt["pri1"][1], pt["pri1"][0] - 6, pt["pri1"][1])
s.glabel("MAINS", pt["pri1"][0] - 6, pt["pri1"][1], 180)
s.wire(pt["pri2"][0], pt["pri2"][1], pt["pri2"][0] - 6, pt["pri2"][1])
s.glabel("MAINS N", pt["pri2"][0] - 6, pt["pri2"][1], 180)
s.wire(pt["ht_a"][0], pt["ht_a"][1], pt["ht_a"][0] + 10, pt["ht_a"][1])
s.glabel("HT_A", pt["ht_a"][0] + 10, pt["ht_a"][1], 0)
s.wire(pt["tap"][0], pt["tap"][1], pt["tap"][0] + 4, pt["tap"][1])
s.glabel("HT_TAP", pt["tap"][0] + 4, pt["tap"][1], 0)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], pt["ht_ct"][0] + 10, pt["ht_ct"][1])
s.gnd(pt["ht_ct"][0] + 10, pt["ht_ct"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], pt["ht_b"][0] + 4, pt["ht_b"][1])
s.glabel("HT_B", pt["ht_b"][0] + 4, pt["ht_b"][1], 0)

s.note(
    "No grid stoppers on the input jacks; each jack tip feeds its own triode "
    "grid with a 1 MΩ leak to ground. Jack 2's switch contact ties both grids "
    "together when only jack 1 is plugged in; jack 1's grounds its tip when "
    "empty. JB = bright, JN = normal: our names, not the drawing's."
)
s.note(
    "C8 (47 pF) is lettered on the layout page across the Treble control; the "
    "schematic page does not draw it. The layout prints \"5U4G\" for the two "
    "5U4GA rectifiers, \"+385 V.\" on the screen bridge wire and \"−32 V.\" at "
    "both 6L6G pin-6 lugs (see notes)."
)
s.write(OUT, [
    "Heaters, mains switch, fuse, ground and standby switches, pilot lamp, the 5 V and 6.3 V windings, speaker jack, speakers and the two 0.05 µF bypass caps omitted — see the sources list",
])
print(f"wrote {OUT}")
