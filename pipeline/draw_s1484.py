#!/usr/bin/env python3
"""Generate amps/s1484/schematic.kicad_sch from the stage-template library.

Values and connections per the factory drawing whose title block reads
"SCHEMATIC DIAGRAM OF SILVERTONE CHASSIS 185.11040" — see amps/s1484/meta.yaml.
The sheet reads: the two channels stacked at the top left, each one a 12AX7
half (V1), its own Bass and Treble network, a Volume control and a second
12AX7 half (V2); the two V2 plates summed on one mixer node in the middle; the
6CG7 driver and split-load phase inverter (V3) and the fixed-bias 6L6GC pair
on the right; the reverb send, driver and recovery stages (V4, V5) along the
bottom left; the tremolo oscillator and its lamp driver (V6) with the
light-operated tremolo unit in the bottom middle; and the supply at the bottom
right.

Redrawn from circuit facts — never a trace of a factory drawing. Rails, named
for the order the supply reaches them in: BP1 = the top of the rectifier stack
and the output-transformer centre tap (printed 480 V); BP2 = the node behind
the choke, which is the 6L6GC screen node (printed 340 V) and ALSO feeds V3's
two plate loads, the reverb driver's and the tremolo oscillator's; BP3 = one
68 kΩ dropper below it, feeding the mixer node; BP4 = a second 68 kΩ below
that, feeding V1's plate loads, the reverb send stage and the tremolo lamp. The
drawing prints no figure on BP3 or BP4.

The power transformer is not drawn as a symbol: it has two separate HT windings
and a bias winding, and each is lettered here by its two leads (HT1_A / HT1_B,
HT2_A / HT2_B, BIAS_AC with its other end on the chassis). Heaters, the pilot
lamp, the mains side (power switch, 2 A fuse, ground switch and its 0.05 µF
capacitor, and an unlettered symbol across the line, probably a mains outlet), the input jacks, the footswitch jack and the speakers are omitted
here (annotation layer) — see netlist.cir, bom.yaml, meta.yaml and the board
layout (layout.yaml).

The reverb and tremolo stages ARE drawn: the schematic documents the whole
circuit. Only their DC operating points are left out of netlist.cir — see
amps/s1484/meta.yaml `sections:` and notes.md.

Section letters and the datasheet half each one is: the drawing prints socket
pin numbers on every triode, and `unit=` below states the half those numbers
name (reference/tubes: unit 1 is pins 6-7-8, unit 2 is pins 1-2-3, on both the
12AX7 and the 6CG7).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "s1484" / "schematic.kicad_sch"
s = Sch()

GB = 40          # input grid-bus x
XT = 104         # the tone network's input node column
XV2 = 188        # the V2 column
MIXX = 216       # the mixer bus column


def h(lib, ref, val, x, y):
    """Horizontal series part centred at (x, y); returns its (left, right) x."""
    return s.series_h(lib, ref, val, x, y)


def channel(y, name, v1, u1, v2, u2, rj, rleak, rl, cc, rser,
            rbs, vbass, ctop, cbot, rbot, rw, vtreb, ctreb, cshunt,
            vvol, rk2, rmix):
    """One preamp channel, left to right. `y` is the V1 grid line.

    Two jacks through 68 kΩ each onto one grid node behind a 1 MΩ leak; the V1
    half; its coupler into the tone network's input node T; from T a 100 kΩ
    into the Bass control (0.0015 µF and 0.02 µF across its two halves, 68 kΩ
    to ground below it), a 100 kΩ from the Bass wiper to node N, and a 680 pF
    from T to the TOP of the Treble control, whose wiper is N and whose foot
    goes to ground through 0.01 µF. N is the top of the Volume control; the
    Volume wiper is the V2 half's grid. Returns the points the rest of the
    sheet lands on."""
    tee = y - 11.0
    # ---- inputs ---------------------------------------------------------
    s.glabel(f"{name} IN A", 12, y - 5, 180)
    s.glabel(f"{name} IN B", 12, y + 5, 180)
    l, r = h("R", rj[0], "68k", 26, y - 5)
    s.wire(12, y - 5, l, y - 5)
    s.wire(r, y - 5, GB, y - 5)
    l, r = h("R", rj[1], "68k", 26, y + 5)
    s.wire(12, y + 5, l, y + 5)
    s.wire(r, y + 5, GB, y + 5)
    s.wire(GB, y - 5, GB, y + 5)
    s.junction(GB, y)
    s.junction(GB, y + 5)
    s.sym("R", rleak, "1M", GB, y + 8.81)
    s.gnd(GB, y + 12.62)
    # ---- V1 half ----------------------------------------------------------
    t = s.triode(v1, "12AX7", 54, y, unit=u1)
    s.wire(GB, y, t["g"][0], y)
    s.wire(54, t["p"][1], 54, tee)
    s.junction(54, tee)
    s.sym("R", rl, "220k", 54, tee - 3.81)
    s.wire(54, tee - 7.62, 54, tee - 11)
    s.glabel("BP4", 54, tee - 11, 90)
    s.wire(54, t["k"][1], 54, y + 10)
    s.glabel("K1", 54, y + 10, 270)
    # ---- coupler (and channel 2's series resistor) into node T -----------
    l, r = h("C", cc, ".02u", 70, tee)
    s.wire(54, tee, l, tee)
    if rser:
        l2, r2 = h("R", rser[0], rser[1], 92, tee)
        s.wire(r, tee, l2, tee)
        s.wire(r2, tee, XT, tee)
    else:
        s.wire(r, tee, XT, tee)
    s.junction(XT, tee)
    # ---- Bass: T -> 100k -> control -> 68k -> ground ---------------------
    s.sym("R", rbs, "100k", XT, tee + 5.81)
    s.wire(XT, tee, XT, tee + 2)
    b = tee + 9.62                                   # the control's upper end
    pc = b + 7.62                                    # control centre == wiper level
    s.sym("POT", vbass, "1M bass", XT, pc, lx=-17.0, ly=-1.6)
    s.wire(XT, b, XT, b + 3.81)
    s.junction(XT, b)
    s.wire(XT, pc + 3.81, XT, b + 15.24)
    s.junction(XT, b + 15.24)
    s.sym("R", rbot, "68k", XT, b + 19.05)
    s.gnd(XT, b + 22.86)
    xc = XT + 14
    s.sym("C", ctop, ".0015u", xc, b + 3.81)
    s.sym("C", cbot, ".02u", xc, b + 11.43)
    s.wire(XT, b, xc, b)
    s.wire(XT, b + 15.24, xc, b + 15.24)
    s.wire(XT + 5.08, pc, xc, pc)
    s.junction(xc, pc)
    # ---- Bass wiper -> 100k -> node N ------------------------------------
    l, r = h("R", rw, "100k", XT + 24, pc)
    s.wire(xc, pc, l, pc)
    xn = XT + 31
    xtr = XT + 42
    s.wire(r, pc, xtr - 5.08, pc)
    s.junction(xn, pc)
    # ---- Treble: 680p from T to the control's top, wiper = N, foot -> .01
    s.sym("POT", vtreb, "1M treb", xtr, pc, mirror="y", lx=4.0, ly=-1.6)
    l, r = h("C", ctreb, "680p", XT + 20, tee)
    s.wire(XT, tee, l, tee)
    s.wire(r, tee, xtr, tee)
    s.wire(xtr, tee, xtr, pc - 3.81)
    s.sym("C", cshunt, ".01u", xtr, pc + 8.81)
    s.wire(xtr, pc + 3.81, xtr, pc + 5)
    s.gnd(xtr, pc + 12.62)
    # ---- Volume: N on top, ground below, wiper to the V2 half -------------
    xv = XT + 62
    yv = tee + 5
    s.wire(xn, pc, xn, yv)
    s.wire(xn, yv, xv, yv)
    s.wire(xv, yv, xv, pc - 3.81)
    s.sym("POT", vvol, "1M vol", xv, pc, lx=3.0, ly=-8.6)
    s.gnd(xv, pc + 3.81)
    t2 = s.triode(v2, "12AX7", XV2, pc, unit=u2)
    s.wire(xv + 5.08, pc, t2["g"][0], pc)
    s.wire(XV2, t2["k"][1], XV2, pc + 9)
    s.sym("R", rk2, "4.7k", XV2, pc + 12.81)
    s.gnd(XV2, pc + 16.62)
    # ---- V2 plate -> 68k mixing resistor -> the mixer bus ----------------
    ym = pc - 12
    s.wire(XV2, t2["p"][1], XV2, ym)
    l, r = h("R", rmix, "68k", XV2 + 14, ym)
    s.wire(XV2, ym, l, ym)
    s.wire(r, ym, MIXX, ym)
    return {"T": (XT, tee), "N": (xn, pc), "mix": (MIXX, ym), "gb": (GB, y - 5)}


# ============================ NOTES ==================================
s.note("Rails: BP1 top of the rectifier stack and the output-transformer centre tap (printed 480 V; the 6L6GC plates 475 V) — BP2 behind the choke: the 6L6GC screens (printed 340 V), and also V3's two plate loads, the reverb driver's and the tremolo oscillator's — BP3 one 68 k below it, feeding the mixer node — BP4 a second 68 k below that, feeding V1, the reverb send stage and the tremolo lamp. The drawing prints no figure on BP3 or BP4.")
s.note("Not drawn here: heaters and the No. 47 pilot lamp (one 6.3 V winding, centre tap to chassis), the mains side (power switch, 2 A fuse, ground switch and its .05 capacitor, and an unlettered symbol across the line on the plug side of the switch and the fuse, probably a mains outlet, live whenever the amplifier is plugged in), the four input jacks, the dual footswitch jack and the two 12-inch 8 ohm speakers. The power transformer is drawn by its lettered leads: two separate HT windings (HT1, HT2) and a bias winding whose other end is on the chassis — see the parts list and the board drawing.")
s.note("The two 1 M input grid leaks carry no designator on the factory drawing; they are lettered R0a and R0b here. The spring reverberation unit (CS55) and the light-operated tremolo unit (306-2H) are named on the drawing by part number only; they are TANK1 and OPTO1 here.")
s.note("FS REVERB and FS TREMOLO are the two contacts of the dual footswitch jack: each one grounds its node when the footswitch is closed.")
# The reverb unit's second terminal. Factory scan (4536 x 3052) crop
# 1480, 2260, 1900, 2760; reproduction page 4 turned 90 degrees clockwise
# (6600 x 5100) crop 2330, 3620, 2800, 4300. Both print the chassis line and
# the SW1 lead on the one terminal.
s.note("Reverb unit: the factory drawing shows it as one coil between two terminals. C18 and C19 both meet the first; two lines leave the second, one to the chassis bus and one to SW1. Read literally, V5's two plates would work against each other and the recovery stage (V4B) would have no input. Each terminal is drawn here as two contacts: a push-pull input, and an output with its return. Neither published copy letters this. It is our reading, and the input side is the less certain half.")
s.note("The factory drawing marks no direction of rotation on any control. Clockwise is louder, brighter, deeper and, for TREM SPEED, faster in this drawing: that is our reading. V7 and V8, and the oscillator's plate on pin 6 and cathode on pin 8, follow the reproduction, not the factory sheet.")

# ============================ CHANNEL 1 ==============================
s.caption("Channel 1 — a 1 M feedback resistor from the far side of the coupler back to the grid", 12, 22, 1.6)
c1 = channel(60, "CH1", "V1A", 1, "V2A", 2, ("R1", "R2"), "R0a", "R8", "C3", None,
             "R10", "R11", "C4", "C5", "R12", "R16", "R18", "C8", "C10",
             "R20", "R22", "R24")
# R5: grid node back to the tone network's input node
s.wire(GB, 55, GB, 26)
l, r = h("R", "R5", "1M", 78, 26)
s.wire(GB, 26, l, 26)
s.wire(r, 26, XT, 26)
s.wire(XT, 26, XT, c1["T"][1])
s.junction(GB, 55)

# ============================ CHANNEL 2 ==============================
Y2 = 152
s.caption("Channel 2 — 330 k in series instead; the tremolo photocell and the reverb send both tap this channel", 12, 118, 1.6)
c2 = channel(Y2, "CH2", "V1B", 2, "V2B", 1, ("R3", "R4"), "R0b", "R7", "C2", ("R9", "330k"),
             "R15", "R14", "C7", "C6", "R13", "R17", "R19", "C9", "C11",
             "R21", "R23", "R25")
# the photocell of the tremolo unit shunts node T of this channel to ground
s.wire(XT, c2["T"][1], XT, c2["T"][1] - 9)
s.glabel("TREM", XT, c2["T"][1] - 9, 90)
# the reverb send is taken from node N, the top of this channel's Volume
s.wire(c2["N"][0], c2["N"][1], c2["N"][0], c2["N"][1] + 20)
s.glabel("REV SEND", c2["N"][0], c2["N"][1] + 20, 270)

# V1's ONE cathode resistor, shared by both channels
s.caption("V1's shared cathode: one 1.5 k and one 25 uF for both channels", 12, 188, 1.3)
s.glabel("K1", 20, 198, 180)
s.wire(20, 198, 30, 198)
s.shunt_rc("R6", "1.5k", "C1", "25u 25V", 30, 198)

# ============================ MIXER ==================================
s.caption("Mixer — both V2 plates through 68 k apiece; fed from BP3 through 220 k; the reverb recovery plate returns through 560 k", 226, 22, 1.5)
s.wire(MIXX, c1["mix"][1], MIXX, c2["mix"][1])
YC12 = 80
s.junction(MIXX, YC12)
l, r = h("C", "C12", ".01u", 228, YC12)
s.wire(MIXX, YC12, l, YC12)
s.wire(r, YC12, 252.38, YC12)
s.junction(240, YC12)
s.sym("R", "R28", "1M", 240, YC12 + 3.81)
s.gnd(240, YC12 + 7.62)
s.junction(MIXX, 104)
l, r = h("R", "R27", "220k", 228, 104)
s.wire(MIXX, 104, l, 104)
s.wire(r, 104, 238, 104)
s.glabel("BP3", 238, 104, 0)
s.junction(MIXX, 118)
l, r = h("R", "R26", "560k", 228, 118)
s.wire(MIXX, 118, l, 118)
s.wire(r, 118, 238, 118)
s.glabel("REV RET", 238, 118, 0)

# ============================ V3: DRIVER + CATHODYNE =================
s.caption("V3 — driver, then a split-load phase inverter: 68 k in the plate against 68 k in the cathode", 252, 40, 1.5)
t3a = s.triode("V3A", "6CG7", 260, YC12, unit=1)
TEE3 = 68
s.wire(260, t3a["p"][1], 260, TEE3)
s.junction(260, TEE3)
s.sym("R", "R34", "100k", 260, TEE3 - 3.81)
s.wire(260, TEE3 - 7.62, 260, TEE3 - 11)
s.glabel("BP2", 260, TEE3 - 11, 90)
s.wire(260, t3a["k"][1], 260, 89.19)
s.sym("R", "R29", "1.5k", 260, 93)
s.gnd(260, 96.81)
# V3A plate -> 0.01 -> V3B grid
l, r = h("C", "C13", ".01u", 274, TEE3)
s.wire(260, TEE3, l, TEE3)
XG = 284
s.wire(r, TEE3, XG, TEE3)
s.wire(XG, TEE3, XG, 138)
t3b = s.triode("V3B", "6CG7", 300, 120, unit=2)
s.junction(XG, 120)
s.wire(XG, 120, t3b["g"][0], 120)
TEE4 = 108
s.wire(300, t3b["p"][1], 300, TEE4)
s.junction(300, TEE4)
s.sym("R", "R33", "68k", 300, TEE4 - 3.81)
s.wire(300, TEE4 - 7.62, 300, TEE4 - 11)
s.glabel("BP2", 300, TEE4 - 11, 90)
# cathode: 2.2k down to the tap NA, 68k from the tap to ground, 1M grid return to the tap
s.wire(300, t3b["k"][1], 300, 129.19)
s.sym("R", "R32", "2.2k", 300, 133)
s.wire(300, 136.81, 300, 138)
s.junction(300, 138)
s.wire(300, 138, 300, 139.19)
s.sym("R", "R30", "68k", 300, 143)
s.gnd(300, 146.81)
l, r = h("R", "R31", "1M", 292, 138)
s.wire(XG, 138, l, 138)
s.wire(r, 138, 300, 138)

# ============================ OUTPUT STAGE ===========================
s.caption("6L6GC pair — fixed bias, cathodes to chassis, no feedback loop; STANDBY joins the two grids", 318, 40, 1.5)
G8Y, G7Y = 70, 150
# cathode-side output (the tap) -> 0.02 -> V8 grid; plate-side -> 0.02 -> V7 grid
l, r = h("C", "C14", ".02u", 312, 138)
s.wire(300, 138, l, 138)
s.wire(r, 138, 320, 138)
s.wire(320, 138, 320, G8Y)
l, r = h("C", "C15", ".02u", 312, TEE4)
s.wire(300, TEE4, l, TEE4)
s.wire(r, TEE4, 326, TEE4)
s.wire(326, TEE4, 326, G7Y)
XP = 368
v8 = s.pentode("V8", "6L6GC", XP, G8Y)
v7 = s.pentode("V7", "6L6GC", XP, G7Y)
s.wire(320, G8Y, v8["g1"][0], G8Y)
s.wire(326, G7Y, v7["g1"][0], G7Y)
# STANDBY: a switch across the two grid lines
XS = 334
s.sym("SWITCH", "SW2", "standby", XS, 110, rot=90, lx=2.8, ly=-3.4, label_rot=0)
s.junction(XS, G8Y)
s.junction(XS, G7Y)
s.wire(XS, G8Y, XS, 104.92)
s.wire(XS, 115.08, XS, G7Y)
# the two 330k grid resistors from the bias node
XB = 350
s.junction(XB, G8Y)
s.junction(XB, G7Y)
s.wire(XB, G8Y, XB, 76.19)
s.sym("R", "R35", "330k", XB, 80)
s.wire(XB, 83.81, XB, 126.19)
s.sym("R", "R36", "330k", XB, 130)
s.wire(XB, 133.81, XB, G7Y)
s.junction(XB, 104)
s.wire(XB, 104, 356, 104)
s.glabel("NBIAS", 356, 104, 0)
for v in (v8, v7):
    s.wire(v["g2"][0], v["g2"][1], XP + 14, v["g2"][1])
    s.glabel("BP2", XP + 14, v["g2"][1], 0)
    s.wire(XP, v["k"][1], XP, v["k"][1] + 3)
    s.gnd(XP, v["k"][1] + 3)
# output transformer: the centre tap is the BP1 rail
ot = s.ot_pp("T2", "O50", 420, 112)
XO = 400
s.wire(XP, v8["p"][1], XP, 54)
s.wire(XP, 54, XO, 54)
s.wire(XO, 54, XO, ot["pri_a"][1])
s.wire(XO, ot["pri_a"][1], ot["pri_a"][0], ot["pri_a"][1])
s.wire(XP, v7["p"][1], XP, 136)
s.wire(XP, 136, XO, 136)
s.wire(XO, 136, XO, ot["pri_b"][1])
s.wire(XO, ot["pri_b"][1], ot["pri_b"][0], ot["pri_b"][1])
s.wire(ot["ct"][0], ot["ct"][1], XO + 5, ot["ct"][1])
s.glabel("BP1", XO + 5, ot["ct"][1], 180)
s.wire(ot["sec_h"][0], ot["sec_h"][1], 436, ot["sec_h"][1])
s.glabel("SPKRS", 436, ot["sec_h"][1], 0)
s.wire(ot["sec_c"][0], ot["sec_c"][1], 436, ot["sec_c"][1])
s.glabel("GND", 436, ot["sec_c"][1], 0)

# ============================ REVERB =================================
s.caption("Reverb — REV DEPTH sets the send into V4A; V5 drives the spring unit push-pull through C18 and C19; V4B recovers it into the mixer through 560 k", 12, 230, 1.5)
YR = 278
s.glabel("REV SEND", 12, YR - 3.81, 180)
s.wire(12, YR - 3.81, 26, YR - 3.81)
s.sym("POT", "R37", "1M rev", 26, YR, lx=-12.0, ly=7.0)
s.gnd(26, YR + 3.81)
t4a = s.triode("V4A", "12AX7", 46, YR, unit=1)
s.wire(31.08, YR, t4a["g"][0], YR)
TR = YR - 11
s.wire(46, t4a["p"][1], 46, TR)
s.junction(46, TR)
s.sym("R", "R39", "100k", 46, TR - 3.81)
s.wire(46, TR - 7.62, 46, TR - 11)
s.glabel("BP4", 46, TR - 11, 90)
s.wire(46, t4a["k"][1], 46, YR + 10)
s.shunt_rc("R38", "2.2k", "C17", "25u 25V", 46, YR + 10)
# V4A plate -> 0.01 -> V5A grid, 1M leak
l, r = h("C", "C16", ".01u", 62, TR)
s.wire(46, TR, l, TR)
t5a = s.triode("V5A", "6CG7", 96, TR, unit=1)
s.wire(r, TR, t5a["g"][0], TR)
s.junction(74, TR)
s.sym("R", "R43", "1M", 74, TR + 3.81)
s.gnd(74, TR + 7.62)
T5 = TR - 11
s.wire(96, t5a["p"][1], 96, T5)
s.junction(96, T5)
s.sym("R", "R45", "27k", 96, T5 - 3.81)
s.wire(96, T5 - 7.62, 96, T5 - 11)
s.glabel("BP2", 96, T5 - 11, 90)
# the shared cathode: both V5 halves on one 820 ohm
s.wire(96, t5a["k"][1], 96, TR + 10)
s.junction(96, TR + 10)
s.wire(88, TR + 10, 96, TR + 10)
s.glabel("K5", 88, TR + 10, 180)
s.wire(96, TR + 10, 108, TR + 10)
s.sym("R", "R44", "820", 108, TR + 13.81)
s.gnd(108, TR + 17.62)
# V5A's plate through C18 to one side of the spring unit's input (X1), which also
# feeds R47; V5B's plate through C19 to the other side (X2). The two never meet.
X1 = 124
l, r = h("C", "C18", ".02u", 110, T5)
s.wire(96, T5, l, T5)
s.wire(r, T5, X1, T5)
Y5B = 314
t5b = s.triode("V5B", "6CG7", 96, Y5B, unit=2)
T5B = Y5B - 11
s.wire(96, t5b["p"][1], 96, T5B)
s.junction(96, T5B)
s.sym("R", "R46", "27k", 96, T5B - 3.81)
s.wire(96, T5B - 7.62, 96, T5B - 11)
s.glabel("BP2", 96, T5B - 11, 90)
l, r = h("C", "C19", ".02u", 110, T5B)
s.wire(96, T5B, l, T5B)
X2 = 118
s.wire(X1, T5, X1, Y5B + 22)
s.wire(96, t5b["k"][1], 96, Y5B + 10)
s.glabel("K5", 96, Y5B + 10, 270)
# V5B's grid: 1M from V5A's side of the drive, 68k to ground
XG5 = 72
s.wire(X1, Y5B + 22, XG5, Y5B + 22)
s.wire(XG5, Y5B + 22, XG5, Y5B + 13.81)
s.sym("R", "R47", "1M", XG5, Y5B + 10)
s.wire(XG5, Y5B + 6.19, XG5, Y5B)
s.junction(XG5, Y5B)
s.wire(XG5, Y5B, t5b["g"][0], Y5B)
s.wire(XG5, Y5B, XG5, Y5B - 2.38)
s.sym("R", "R48", "68k", XG5, Y5B - 6.19)
s.gnd(XG5, Y5B - 10, 90)
# the spring unit, the reverb switch on the REV DEPTH control, the footswitch
# contact, and the recovery stage
tk = s.tank("TANK1", "CS55", 142, T5 + 2.54)
s.junction(X1, T5)
s.wire(X1, T5, tk["in_h"][0], tk["in_h"][1])
s.wire(r, T5B, X2, T5B)
s.wire(X2, T5B, X2, T5B - 14)
s.wire(X2, T5B - 14, 130, T5B - 14)
s.wire(130, T5B - 14, 130, tk["in_c"][1])
s.wire(130, tk["in_c"][1], tk["in_c"][0], tk["in_c"][1])
s.wire(tk["out_c"][0], tk["out_c"][1], tk["out_c"][0], tk["out_c"][1] + 3)
s.gnd(tk["out_c"][0], tk["out_c"][1] + 3)
a, b = s.switch("SW1", "on R37", 166, T5)
s.wire(tk["out_h"][0], tk["out_h"][1], a, T5)
XRR = 180
s.wire(b, T5, XRR, T5)
s.junction(XRR, T5)
s.wire(XRR, T5, XRR, T5 - 7)
s.glabel("FS REVERB", XRR, T5 - 7, 90)
l, r = h("R", "R40", "560k", 190, T5)
s.wire(XRR, T5, l, T5)
t4b = s.triode("V4B", "12AX7", 216, T5, unit=2)
s.wire(r, T5, t4b["g"][0], T5)
s.junction(202, T5)
s.sym("R", "R41", "68k", 202, T5 + 3.81)
s.gnd(202, T5 + 7.62)
s.wire(216, t4b["p"][1], 216, T5 - 12)
s.glabel("REV RET", 216, T5 - 12, 90)
s.wire(216, t4b["k"][1], 216, T5 + 9.19)
s.sym("R", "R42", "10k", 216, T5 + 13)
s.gnd(216, T5 + 16.81)

# ============================ TREMOLO ================================
s.caption("Tremolo — a phase-shift oscillator on V6A; V6B lights the neon lamp of the tremolo unit, whose photocell shunts channel 2 to ground", 240, 196, 1.5)
YT = 252
t6a = s.triode("V6A", "12AX7", 310, YT, unit=1)
TT = YT - 12
s.wire(310, t6a["p"][1], 310, TT)
s.junction(310, TT)
s.sym("R", "R53", "330k", 310, TT - 3.81)
s.wire(310, TT - 7.62, 310, TT - 11)
s.glabel("BP2", 310, TT - 11, 90)
s.wire(310, t6a["k"][1], 310, YT + 10)
s.gnd(310, YT + 10)
# the ladder: plate -> .02 -> c -> .01 -> b -> .01 -> a (the grid)
l, r = h("C", "C22", ".02u", 296, TT)
s.wire(r, TT, 310, TT)
XC_, XB_, XA_ = 286, 266, 246
s.wire(l, TT, XC_, TT)
l, r = h("C", "C21", ".01u", 276, TT)
s.wire(r, TT, XC_, TT)
s.wire(l, TT, XB_, TT)
l, r = h("C", "C20", ".01u", 256, TT)
s.wire(r, TT, XB_, TT)
# the printed joints of the ladder
s.junction(XB_, TT)
s.junction(XC_, TT)
s.wire(l, TT, XA_, TT)
s.wire(XA_, TT, XA_, YT)
s.junction(XA_, YT)
s.wire(XA_, YT, t6a["g"][0], YT)
# grid leak to the -1.5 V tap of the bias supply
s.wire(XA_, YT, XA_, YT + 6.19)
s.sym("R", "R49", "2.2M", XA_, YT + 10)
s.wire(XA_, YT + 13.81, XA_, YT + 17)
s.glabel("NB2", XA_, YT + 17, 270)
# node b -> 560k -> ground
s.wire(XB_, TT, XB_, YT + 6.19)
s.sym("R", "R50", "560k", XB_, YT + 10)
s.gnd(XB_, YT + 13.81)
# node c -> Speed (a rheostat: wiper to the node, one lug free) -> 68k -> ground.
# Mirrored, so pin 1 (clockwise) is the lower end, on R52: clockwise takes
# resistance out and the tremolo speeds up. The direction is ours.
s.wire(XC_, TT, XC_, YT + 10)
s.sym("POT", "R51", "1M speed", XC_ - 5.08, YT + 10, mirror="x", lx=-18.0, ly=3.0)
s.wire(XC_ - 5.08, YT + 13.81, XC_ - 5.08, YT + 16.19)
s.sym("R", "R52", "68k", XC_ - 5.08, YT + 20)
s.gnd(XC_ - 5.08, YT + 23.81)
# plate -> .05 -> 560k -> node D -> Strength; .5 from D to ground
XD = 324
s.wire(310, TT, XD, TT)
s.wire(XD, TT, XD, TT + 2.19)
s.sym("C", "C24", ".05u", XD, TT + 6)
s.wire(XD, TT + 9.81, XD, TT + 11.19)
s.sym("R", "R54", "560k", XD, TT + 15)
YD = TT + 21
s.wire(XD, TT + 18.81, XD, YD)
s.junction(XD, YD)
l, r = h("C", "C23", ".5u", 334, YD)
s.wire(XD, YD, l, YD)
s.wire(r, YD, 340, YD)
s.gnd(340, YD)
s.wire(XD, YD, XD, YD + 2.19)
s.sym("POT", "R55", "100k str", XD, YD + 6, lx=-17.0, ly=3.0)
s.gnd(XD, YD + 9.81)
# Strength wiper -> V6B grid, and the footswitch contact
XW = 352
s.wire(XD + 5.08, YD + 6, 332, YD + 6)
s.wire(332, YD + 6, 332, YD + 18)
s.wire(332, YD + 18, XW, YD + 18)
s.junction(XW, YD + 18)
s.wire(XW, YD + 18, XW, YD + 24)
s.glabel("FS TREMOLO", XW, YD + 24, 270)
t6b = s.triode("V6B", "12AX7", 368, YT, unit=2)
s.wire(XW, YD + 18, XW, YT)
s.wire(XW, YT, t6b["g"][0], YT)
s.wire(368, t6b["k"][1], 368, YT + 9.19)
s.sym("R", "R56", "68k", 368, YT + 13)
s.gnd(368, YT + 16.81)
# the tremolo unit: neon lamp between BP4 and V6B's plate, photocell from TREM to ground
op = s.opto("OPTO1", "306-2H", 384, 222)
s.wire(368, t6b["p"][1], 368, op["l2"][1])
s.wire(368, op["l2"][1], op["l2"][0], op["l2"][1])
s.wire(op["l1"][0], op["l1"][1], 368, op["l1"][1])
s.wire(368, op["l1"][1], 368, 212)
s.glabel("BP4", 368, 212, 90)
s.wire(op["p1"][0], op["p1"][1], 396, op["p1"][1])
s.glabel("TREM", 396, op["p1"][1], 0)
s.wire(op["p2"][0], op["p2"][1], 396, op["p2"][1])
s.glabel("GND", 396, op["p2"][1], 0)

# ============================ POWER SUPPLY ===========================
s.caption("Supply — two full-wave doublers stacked; the choke leaves the stack three cans up", 430, 196, 1.5)
XS_ = 520
TOP, M1, M2A, M2B, M3, BOT = 212, 228, 242, 252, 268, 284
s.wire(XS_, TOP, XS_, TOP + 4.19)
s.sym("C", "C26", "100u 150V", XS_, TOP + 8, lx=-19.0, ly=-1.0)
s.wire(XS_, TOP + 11.81, XS_, M1 + 4.19)
s.junction(XS_, M1)
s.sym("C", "C27", "100u 150V", XS_, M1 + 8, lx=-19.0, ly=-1.0)
s.wire(XS_, M1 + 11.81, XS_, M2B + 4.19)
s.junction(XS_, M2A)
s.junction(XS_, M2B)
s.sym("C", "C28", "100u 150V", XS_, M2B + 8, lx=-19.0, ly=-1.0)
s.wire(XS_, M2B + 11.81, XS_, M3 + 4.19)
s.junction(XS_, M3)
s.sym("C", "C29", "100u 150V", XS_, M3 + 8, lx=-19.0, ly=-1.0)
s.wire(XS_, M3 + 11.81, XS_, BOT)
s.junction(XS_, BOT)
s.wire(XS_, BOT, XS_, BOT + 4)
s.gnd(XS_, BOT + 4)
s.junction(XS_, TOP)
s.wire(XS_, TOP, XS_, TOP - 6)
s.glabel("BP1", XS_, TOP - 6, 90)
XD_ = XS_ + 16
XJ = XS_ + 30
# upper doubler: winding end HT1_A on the C26/C27 junction, HT1_B on D1 and D2
s.sym("DIODE_SS", "D1", "1N3194", XD_, TOP, rot=180, lx=-3.0, ly=-5.6, label_rot=0)
s.wire(XS_, TOP, XD_ - 5.08, TOP)
s.wire(XD_ + 5.08, TOP, XJ, TOP)
s.sym("DIODE_SS", "D2", "1N3194", XD_, M2A, lx=-3.0, ly=-5.6)
s.wire(XS_, M2A, XD_ - 5.08, M2A)
s.wire(XD_ + 5.08, M2A, XJ, M2A)
s.wire(XJ, TOP, XJ, M2A)
s.junction(XJ, M1)
s.wire(XJ, M1, XJ + 6, M1)
s.glabel("HT1_B", XJ + 6, M1, 0)
s.wire(XS_, M1, XS_ + 6, M1)
s.glabel("HT1_A", XS_ + 6, M1, 0)
# lower doubler: HT2_A on the C28/C29 junction, HT2_B on D3 and D4
s.sym("DIODE_SS", "D3", "1N3194", XD_, M2B, rot=180, lx=-3.0, ly=3.2, label_rot=0)
s.wire(XS_, M2B, XD_ - 5.08, M2B)
s.wire(XD_ + 5.08, M2B, XJ, M2B)
s.sym("DIODE_SS", "D4", "1N3194", XD_, BOT, lx=-3.0, ly=3.2)
s.wire(XS_, BOT, XD_ - 5.08, BOT)
s.wire(XD_ + 5.08, BOT, XJ, BOT)
s.wire(XJ, M2B, XJ, BOT)
s.junction(XJ, M3)
s.wire(XJ, M3, XJ + 6, M3)
s.glabel("HT2_B", XJ + 6, M3, 0)
s.wire(XS_, M3, XS_ + 6, M3)
s.glabel("HT2_A", XS_ + 6, M3, 0)
# choke from the C26/C27 junction to BP2, then the two 68k droppers and the
# three sections of the one can
a, b = s.choke("CH1", "L480", XS_ - 30, M1, lx=-4.0, ly=4.6)
s.wire(b, M1, XS_, M1)
X2_, X3_, X4_ = XS_ - 44, XS_ - 68, XS_ - 92
s.wire(a, M1, X2_, M1)
for x, lab, cref, cval in ((X2_, "BP2", "C25a", "20u 450V"),
                           (X3_, "BP3", "C25b", "10u 450V"),
                           (X4_, "BP4", "C25c", "5u 450V")):
    s.junction(x, M1)
    s.wire(x, M1, x, M1 - 8)
    s.glabel(lab, x, M1 - 8, 90)
    s.wire(x, M1, x, M1 + 2.19)
    s.sym("C", cref, cval, x, M1 + 6)
    s.gnd(x, M1 + 9.81)
l, r = h("R", "R58", "68k", X2_ - 12, M1)
s.wire(r, M1, X2_, M1)
s.wire(l, M1, X3_, M1)
l, r = h("R", "R59", "68k", X3_ - 12, M1)
s.wire(r, M1, X3_, M1)
s.wire(l, M1, X4_, M1)

# ---- negative bias supply: its own winding, one end on the chassis -------
s.caption("Bias — its own winding, half-wave: -36 V, and the -1.5 V tap for the oscillator grid", 430, 300, 1.5)
YB = 316
XN = 500
s.junction(XN, YB)
s.wire(XN, YB, XN, YB - 7)
s.glabel("NBIAS", XN, YB - 7, 90)
s.sym("C", "C30", "100u 50V", XN, YB + 5, lx=2.6, ly=3.0)
s.wire(XN, YB, XN, YB + 1.19)
s.gnd(XN, YB + 8.81)
s.sym("DIODE_SS", "D5", "1N3754", XN + 16, YB, lx=-3.0, ly=-5.6)
s.wire(XN, YB, XN + 10.92, YB)
s.wire(XN + 21.08, YB, XN + 28, YB)
s.glabel("BIAS_AC", XN + 28, YB, 0)
l, r = h("R", "R60", "100k", XN - 14, YB)
s.wire(r, YB, XN, YB)
s.wire(l, YB, XN - 26, YB)
s.junction(XN - 26, YB)
s.sym("R", "R61", "2.2k", XN - 26, YB + 3.81)
s.gnd(XN - 26, YB + 7.62)
s.wire(XN - 26, YB, XN - 34, YB)
s.glabel("NB2", XN - 34, YB, 180)

s.write(OUT)
print(f"wrote {OUT}")
