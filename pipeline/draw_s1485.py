#!/usr/bin/env python3
"""Generate amps/s1485/schematic.kicad_sch from the stage-template library.

Values and connections per the scanned Silvertone Model 1485 schematic archived
at Silvertone World — see amps/s1485/meta.yaml. The sheet reads: the two
channels stacked at the top left (four open input jacks J1a/J1b/J3a/J3b with no
switch contacts, V1, tone networks, V2); the mixer in the middle; the 6CG7
driver and split-load phase inverter (V3) feeding four fixed-bias 6L6GCs
(V8/V10 on the upper grid bus, V7/V9 on the lower) with standby mute switch SW2,
individual 68 Ω screen stoppers (R62–R65) and dual output transformers (T2 for
V8/V7, T3 for V10/V9) on the right; the reverb send, differential driver and
recovery stages (V4, V5, CS55 spring unit, SW1, and dual footswitch jack J2)
along the bottom left; the tremolo oscillator and lamp driver (V6, with R56 at
27 kΩ and R57 at 15 MΩ drawn plate-to-cathode) and the 306-2H optical modulator
in the bottom middle; the stacked doubler supply and negative bias supply at
the bottom right; and the mains side (SW3, 3 A fuse F1, two-position ground
switch SW4 and C31) and #47 pilot lamp PL1 along the bottom.

Redrawn from circuit facts — never a trace of the source scan. Rails, named in
the order the supply reaches them: B+1 = top of the rectifier stack and both
output-transformer centre taps (printed 500 V; no separate 6L6GC plate figure
is printed); B+2 = behind CH1, the 6L6GC screen bus feeding R62–R65 (printed
370 V), plus V3's plate loads, V5's plate loads and V6A's plate load; B+3 = one
68 kΩ dropper below B+2, feeding the mixer node; B+4 = a second 68 kΩ below B+3,
feeding V1's plate loads, V4A's plate load and the tremolo neon lamp. B+3 and
B+4 carry no printed figure.

Power transformer T1 is represented by its lettered leads (T1 PRI A/B,
HT1_A/HT1_B, HT2_A/HT2_B, BIAS_AC, HTR A/B). The ten tube heaters, an
unlettered symbol across MAINS A/B ahead of SW3 and F1 (probably a mains outlet),
and the six 10-inch 8 Ω speakers (three in parallel on T2, three in parallel on
T3) are noted on the sheet and listed in bom.yaml.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "s1485" / "schematic.kicad_sch"
s = Sch()

JX = 14          # input jack column (contacts face right at x = 19.08)
GB = 52          # input grid-bus x
XV1 = 66         # V1 column
XT = 116         # tone network input node column
XV2 = 200        # V2 column
MIXX = 228       # mixer bus column


def h(lib, ref, val, x, y):
    """Horizontal series part centred at (x, y); returns its (left, right) x."""
    return s.series_h(lib, ref, val, x, y)


def channel(y, name, jrefs, v1, u1, v2, u2, rj, rleak, rl, cc, rser,
            rbs, vbass, ctop, cbot, rbot, rw, vtreb, ctreb, cshunt,
            vvol, rk2, rmix):
    """One preamp channel, left to right. `y` is the V1 grid line."""
    tee = y - 11.0
    # ---- open input jacks (no switch contacts printed on scan) -----------
    ja = s.jack(jrefs[0], f"{name} in 1", JX, y - 5.46, mirror=True, lx=-9.0, ly=-6.6)
    jb = s.jack(jrefs[1], f"{name} in 2", JX, y + 10.54, mirror=True, lx=-9.0, ly=-6.6)
    yt_a, yt_b = ja["tip"][1], jb["tip"][1]      # y - 8.0, y + 8.0
    for j in (ja, jb):
        sx, sy = j["sleeve"]
        s.wire(sx, sy, 24, sy)
        s.gnd(24, sy)
    l, r = h("R", rj[0], "68k", 38, yt_a)
    s.wire(ja["tip"][0], yt_a, l, yt_a)
    s.wire(r, yt_a, GB, yt_a)
    l, r = h("R", rj[1], "68k", 38, yt_b)
    s.wire(jb["tip"][0], yt_b, l, yt_b)
    s.wire(r, yt_b, GB, yt_b)
    s.wire(GB, yt_a, GB, yt_b)
    s.junction(GB, y)
    s.junction(GB, yt_b)
    s.sym("R", rleak, "1M", GB, yt_b + 3.81)
    s.gnd(GB, yt_b + 7.62)
    # ---- V1 half ---------------------------------------------------------
    t = s.triode(v1, "12AX7", XV1, y, unit=u1)
    s.wire(GB, y, t["g"][0], y)
    s.wire(XV1, t["p"][1], XV1, tee)
    s.junction(XV1, tee)
    s.sym("R", rl, "220k", XV1, tee - 3.81)
    s.wire(XV1, tee - 7.62, XV1, tee - 11)
    s.glabel("B+4", XV1, tee - 11, 90)
    s.wire(XV1, t["k"][1], XV1, y + 10)
    s.glabel("K1", XV1, y + 10, 270)
    # ---- coupler (and channel 2's series resistor) into node T -----------
    l, r = h("C", cc, ".02u", 82, tee)
    s.wire(XV1, tee, l, tee)
    if rser:
        l2, r2 = h("R", rser[0], rser[1], 104, tee)
        s.wire(r, tee, l2, tee)
        s.wire(r2, tee, XT, tee)
    else:
        s.wire(r, tee, XT, tee)
    s.junction(XT, tee)
    # ---- Bass: T -> 100k -> control -> 68k -> ground ---------------------
    s.sym("R", rbs, "100k", XT, tee + 5.81)
    s.wire(XT, tee, XT, tee + 2)
    b = tee + 9.62
    pc = b + 7.62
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
    return {
        "T": (XT, tee),
        "N": (xn, pc),
        "v2g": (xv + 10.0, pc),
        "mix": (MIXX, ym),
        "gb": (GB, yt_a),
    }


# ============================ NOTES ==================================
s.note("Rails: B+1 top of the rectifier stack and both output-transformer centre taps (printed 500 V; no separate 6L6GC plate voltage is printed) — B+2 behind CH1: the 6L6GC screen bus feeding R62–R65 (printed 370 V), plus V3's plate loads, V5's plate loads and V6A's plate load — B+3 one 68 k below B+2, feeding the mixer node — B+4 a second 68 k below B+3, feeding V1, V4A and the tremolo neon lamp. B+3 and B+4 carry no printed figure.")
s.note("Power transformer T1 is drawn by its lettered leads (primary 2.3 ohm, HT1 3.2 ohm, HT2 3.4 ohm, bias 4.2 ohm, 6.3 V heater winding CT grounded). Not drawn as symbols: the ten tube heaters in parallel with PL1 (#47), an unlettered symbol directly across MAINS A/B on the cord side of SW3 and F1 (probably a mains outlet, live whenever the amplifier is plugged in), and the six 10-inch 8 ohm speakers (three in parallel on T2, three in parallel on T3).")
s.note("Unlettered on the scan: the four open input jacks (assigned J1a/J1b and J3a/J3b — no switch contacts printed), the two 1 M input grid leaks (R0a/R0b), CS55 (TANK1), 306-2H (OPTO1), F1 (3 A fuse), PL1 (#47 pilot lamp) and tube sockets V1–V10. C23's value is not legible: only a trailing '5' is visible against the vertical ground wire (possible readings: 0.5 uF, 0.05 uF or 0.005 uF; the 1484 factory sheet prints 0.5 uF).")
s.note("Scan quirks: V6A prints pin 8 on its plate and pin 6 on its cathode (transposed on a 12AX7; drawn here as pins 6/7/8). A printed 55 V sits in the gap between V4B and R43 (likely V4B's plate, not R43). R60/R61 prints -1.5 V from -40 V (ideal divider gives -0.86 V). T3's upper secondary lead is grounded, opposite to T2's lower lead, with no phase dots printed. R51's upper lug is left unconnected (rheostat). The scan marks no direction of rotation on any control. Clockwise is louder, brighter, deeper and, for TREM SPEED, faster in this drawing: that is our reading.")
s.note("Reverb and footswitch: channel 2 reverb send taps V2B's grid (R21 wiper, post-volume). The scan draws the CS55 with one square at each end; each is read here as two contacts, so C18 and C19 drive the input differentially and the output runs between SW1 and ground. J2 is the dual footswitch jack (sleeve grounded; the scan does not letter tip and ring). SW4 is a two-position SPDT ground switch (C31 0.05 uF to chassis; never fitted in a modern build).")

# ============================ CHANNEL 1 ==============================
s.caption("Channel 1 — open input jacks (no switch contacts); 1 M feedback resistor R5 from coupler output back to grid", 12, 20, 1.6)
c1 = channel(60, "CH1", ("J1a", "J1b"), "V1A", 1, "V2A", 2, ("R1", "R2"), "R0a", "R8", "C3", None,
             "R10", "R11", "C4", "C5", "R12", "R16", "R18", "C8", "C10",
             "R20", "R22", "R24")
s.wire(GB, c1["gb"][1], GB, 28)
l, r = h("R", "R5", "1M", 90, 28)
s.wire(GB, 28, l, 28)
s.wire(r, 28, XT, 28)
s.wire(XT, 28, XT, c1["T"][1])
s.junction(GB, c1["gb"][1])

# ============================ CHANNEL 2 ==============================
Y2 = 152
s.caption("Channel 2 — 220 k series resistor R9; tremolo photocell taps post-R9 and reverb send taps V2B grid (R21 wiper)", 12, 114, 1.6)
c2 = channel(Y2, "CH2", ("J3a", "J3b"), "V1B", 2, "V2B", 1, ("R3", "R4"), "R0b", "R7", "C2", ("R9", "220k"),
             "R15", "R14", "C7", "C6", "R13", "R17", "R19", "C9", "C11",
             "R21", "R23", "R25")
s.wire(XT, c2["T"][1], XT, c2["T"][1] - 9)
s.glabel("TREM", XT, c2["T"][1] - 9, 90)
# Reverb send taps V2B grid = R21 wiper (post-volume), per scan
gx_rev, gy_rev = c2["v2g"]
s.junction(gx_rev, gy_rev)
s.wire(gx_rev, gy_rev, gx_rev, gy_rev + 18)
s.glabel("REV SEND", gx_rev, gy_rev + 18, 270)

s.caption("V1's shared cathode: one 1.5 k and one 25 uF for both channels", 12, 190, 1.3)
s.glabel("K1", 20, 200, 180)
s.wire(20, 200, 30, 200)
s.shunt_rc("R6", "1.5k", "C1", "25u 25V", 30, 200)

# ============================ MIXER ==================================
s.caption("Mixer — both V2 plates through 68 k apiece; fed from B+3 through 220 k; reverb recovery plate returns through 560 k", 238, 20, 1.5)
s.wire(MIXX, c1["mix"][1], MIXX, c2["mix"][1])
YC12 = 80
s.junction(MIXX, YC12)
l, r = h("C", "C12", ".01u", 240, YC12)
s.wire(MIXX, YC12, l, YC12)
s.wire(r, YC12, 264.38, YC12)
s.junction(252, YC12)
s.sym("R", "R28", "1M", 252, YC12 + 3.81)
s.gnd(252, YC12 + 7.62)
s.junction(MIXX, 104)
l, r = h("R", "R27", "220k", 240, 104)
s.wire(MIXX, 104, l, 104)
s.wire(r, 104, 250, 104)
s.glabel("B+3", 250, 104, 0)
s.junction(MIXX, 118)
l, r = h("R", "R26", "560k", 240, 118)
s.wire(MIXX, 118, l, 118)
s.wire(r, 118, 250, 118)
s.glabel("REV RET", 250, 118, 0)

# ============================ V3: DRIVER + CATHODYNE =================
s.caption("V3 — driver, then a split-load phase inverter: 68 k in the plate against 68 k in the cathode", 264, 40, 1.5)
t3a = s.triode("V3A", "6CG7", 272, YC12, unit=1)
TEE3 = 68
s.wire(272, t3a["p"][1], 272, TEE3)
s.junction(272, TEE3)
s.sym("R", "R34", "100k", 272, TEE3 - 3.81)
s.wire(272, TEE3 - 7.62, 272, TEE3 - 11)
s.glabel("B+2", 272, TEE3 - 11, 90)
s.wire(272, t3a["k"][1], 272, 89.19)
s.sym("R", "R29", "1.5k", 272, 93)
s.gnd(272, 96.81)
l, r = h("C", "C13", ".01u", 286, TEE3)
s.wire(272, TEE3, l, TEE3)
XG = 296
s.wire(r, TEE3, XG, TEE3)
s.wire(XG, TEE3, XG, 138)
t3b = s.triode("V3B", "6CG7", 312, 120, unit=2)
s.junction(XG, 120)
s.wire(XG, 120, t3b["g"][0], 120)
TEE4 = 108
s.wire(312, t3b["p"][1], 312, TEE4)
s.junction(312, TEE4)
s.sym("R", "R33", "68k", 312, TEE4 - 3.81)
s.wire(312, TEE4 - 7.62, 312, TEE4 - 11)
s.glabel("B+2", 312, TEE4 - 11, 90)
s.wire(312, t3b["k"][1], 312, 129.19)
s.sym("R", "R32", "2.2k", 312, 133)
s.wire(312, 136.81, 312, 138)
s.junction(312, 138)
s.wire(312, 138, 312, 139.19)
s.sym("R", "R30", "68k", 312, 143)
s.gnd(312, 146.81)
l, r = h("R", "R31", "1M", 304, 138)
s.wire(XG, 138, l, 138)
s.wire(r, 138, 312, 138)

# ============================ OUTPUT STAGE: 4×6L6GC + T2/T3 ==========
s.caption("4 × 6L6GC quad — fixed bias (−40 V), 68 ohm screen stoppers, dual output transformers T2 (V8/V7) and T3 (V10/V9)", 330, 30, 1.5)
G_HI, G_LO = 70, 150
# C14 -> upper grid bus (V8, V10); C15 -> lower grid bus (V7, V9)
l, r = h("C", "C14", ".02u", 324, 138)
s.wire(312, 138, l, 138)
s.wire(r, 138, 332, 138)
s.wire(332, 138, 332, G_HI)
l, r = h("C", "C15", ".02u", 324, TEE4)
s.wire(312, TEE4, l, TEE4)
s.wire(r, TEE4, 338, TEE4)
s.wire(338, TEE4, 338, G_LO)

# STANDBY switch SW2 across the upper and lower grid buses
XS = 346
s.sym("SWITCH", "SW2", "standby", XS, 110, rot=90, lx=2.8, ly=-3.4, label_rot=0)
s.junction(XS, G_HI)
s.junction(XS, G_LO)
s.wire(XS, G_HI, XS, 104.92)
s.wire(XS, 115.08, XS, G_LO)

# Bias resistors R35 (upper grid bus) and R36 (lower grid bus)
XB = 362
s.junction(XB, G_HI)
s.junction(XB, G_LO)
s.wire(XB, G_HI, XB, 76.19)
s.sym("R", "R35", "330k", XB, 80)
s.wire(XB, 83.81, XB, 126.19)
s.sym("R", "R36", "330k", XB, 130)
s.wire(XB, 133.81, XB, G_LO)
s.junction(XB, 104)
s.wire(XB, 104, 368, 104)
s.glabel("-40V", 368, 104, 0)

# T2 pair (left column): V8 upper, V7 lower
XP1 = 394
v8 = s.pentode("V8", "6L6GC", XP1, G_HI)
v7 = s.pentode("V7", "6L6GC", XP1, G_LO)
s.wire(332, G_HI, v8["g1"][0], G_HI)
s.wire(338, G_LO, v7["g1"][0], G_LO)
s.junction(XP1 - 18, G_HI)
s.wire(XP1 - 18, G_HI, XP1 - 18, G_HI - 10)
s.glabel("G_UPPER", XP1 - 18, G_HI - 10, 90)
s.junction(XP1 - 18, G_LO)
s.wire(XP1 - 18, G_LO, XP1 - 18, G_LO + 10)
s.glabel("G_LOWER", XP1 - 18, G_LO + 10, 270)

# Screen stoppers R62 (V8) and R64 (V7)
for v, rref in ((v8, "R62"), (v7, "R64")):
    s.wire(XP1, v["k"][1], XP1, v["k"][1] + 3)
    s.gnd(XP1, v["k"][1] + 3)
    l, r = h("R", rref, "68", XP1 + 16, v["g2"][1])
    s.wire(v["g2"][0], v["g2"][1], l, v["g2"][1])
    s.wire(r, v["g2"][1], XP1 + 24, v["g2"][1])
    s.glabel("B+2", XP1 + 24, v["g2"][1], 0)

# Output transformer T2 (V8 upper, V7 lower)
ot2 = s.ot_pp("T2", "85+85", 450, 110)
XO2 = 430
s.wire(XP1, v8["p"][1], XP1, 52)
s.wire(XP1, 52, XO2, 52)
s.wire(XO2, 52, XO2, ot2["pri_a"][1])
s.wire(XO2, ot2["pri_a"][1], ot2["pri_a"][0], ot2["pri_a"][1])
s.wire(XP1, v7["p"][1], XP1, 134)
s.wire(XP1, 134, XO2, 134)
s.wire(XO2, 134, XO2, ot2["pri_b"][1])
s.wire(XO2, ot2["pri_b"][1], ot2["pri_b"][0], ot2["pri_b"][1])
s.wire(ot2["ct"][0], ot2["ct"][1], XO2 + 5, ot2["ct"][1])
s.glabel("B+1", XO2 + 5, ot2["ct"][1], 180)
s.wire(ot2["sec_h"][0], ot2["sec_h"][1], 466, ot2["sec_h"][1])
s.glabel("SPKRS1", 466, ot2["sec_h"][1], 0)
s.wire(ot2["sec_c"][0], ot2["sec_c"][1], 466, ot2["sec_c"][1])
s.gnd(466, ot2["sec_c"][1])

# T3 pair (right column): V10 upper, V9 lower
XP2 = 508
v10 = s.pentode("V10", "6L6GC", XP2, G_HI)
v9 = s.pentode("V9", "6L6GC", XP2, G_LO)
s.wire(XP2 - 14, G_HI, v10["g1"][0], G_HI)
s.glabel("G_UPPER", XP2 - 14, G_HI, 180)
s.wire(XP2 - 14, G_LO, v9["g1"][0], G_LO)
s.glabel("G_LOWER", XP2 - 14, G_LO, 180)

# Screen stoppers R63 (V10) and R65 (V9)
for v, rref in ((v10, "R63"), (v9, "R65")):
    s.wire(XP2, v["k"][1], XP2, v["k"][1] + 3)
    s.gnd(XP2, v["k"][1] + 3)
    l, r = h("R", rref, "68", XP2 + 16, v["g2"][1])
    s.wire(v["g2"][0], v["g2"][1], l, v["g2"][1])
    s.wire(r, v["g2"][1], XP2 + 24, v["g2"][1])
    s.glabel("B+2", XP2 + 24, v["g2"][1], 0)

# Output transformer T3 (V10 upper, V9 lower)
# Note: scan grounds T3's UPPER secondary lead (opposite to T2's lower lead).
ot3 = s.ot_pp("T3", "85+85", 564, 110)
XO3 = 544
s.wire(XP2, v10["p"][1], XP2, 52)
s.wire(XP2, 52, XO3, 52)
s.wire(XO3, 52, XO3, ot3["pri_a"][1])
s.wire(XO3, ot3["pri_a"][1], ot3["pri_a"][0], ot3["pri_a"][1])
s.wire(XP2, v9["p"][1], XP2, 134)
s.wire(XP2, 134, XO3, 134)
s.wire(XO3, 134, XO3, ot3["pri_b"][1])
s.wire(XO3, ot3["pri_b"][1], ot3["pri_b"][0], ot3["pri_b"][1])
s.wire(ot3["ct"][0], ot3["ct"][1], XO3 + 5, ot3["ct"][1])
s.glabel("B+1", XO3 + 5, ot3["ct"][1], 180)
s.wire(ot3["sec_h"][0], ot3["sec_h"][1], 580, ot3["sec_h"][1])
s.gnd(580, ot3["sec_h"][1], 90)
s.wire(ot3["sec_c"][0], ot3["sec_c"][1], 580, ot3["sec_c"][1])
s.glabel("SPKRS2", 580, ot3["sec_c"][1], 0)
s.text('SPKRS1 & SPKRS2: 3 × 10" 8 ohm each', 446, 136, 1.35)

# ============================ REVERB =================================
s.caption("Reverb — R37 (from V2B grid) into V4A; V5 drives CS55 differentially via C18/C19; V4B recovers through R26", 12, 224, 1.5)
YR = 276
s.glabel("REV SEND", 12, YR - 3.81, 180)
s.wire(12, YR - 3.81, 26, YR - 3.81)
s.sym("POT", "R37", "1M rev", 26, YR, lx=-12.0, ly=7.0)
s.gnd(26, YR + 3.81)
t4a = s.triode("V4A", "12AX7", 48, YR, unit=1)
s.wire(31.08, YR, t4a["g"][0], YR)
TR = YR - 12                   # 264
s.wire(48, t4a["p"][1], 48, TR)
s.junction(48, TR)
s.sym("R", "R39", "100k", 48, TR - 3.81)
s.wire(48, TR - 7.62, 48, TR - 11)
s.glabel("B+4", 48, TR - 11, 90)
s.wire(48, t4a["k"][1], 48, YR + 10)
s.shunt_rc("R38", "2.2k", "C17", "25u 25V", 48, YR + 10)
l, r = h("C", "C16", ".01u", 64, TR)
s.wire(48, TR, l, TR)

# V5A (top half, pins 6-7-8) + V5B (bottom half, pins 1-2-3): push-pull CS55 driver
XV5 = 104
t5a = s.triode("V5A", "6CG7", XV5, TR, unit=1)
s.wire(r, TR, t5a["g"][0], TR)
s.junction(76, TR)
s.sym("R", "R43", "1M", 76, TR + 3.81)
s.gnd(76, TR + 7.62)
T5 = TR - 12                   # 252
s.wire(XV5, t5a["p"][1], XV5, T5)
s.junction(XV5, T5)
s.sym("R", "R45", "27k", XV5, T5 - 3.81)
s.wire(XV5, T5 - 7.62, XV5, T5 - 11)
s.glabel("B+2", XV5, T5 - 11, 90)
# Shared V5 cathode (K5) + R44 820 ohm to ground
s.wire(XV5, t5a["k"][1], XV5, TR + 10)
s.junction(XV5, TR + 10)
s.wire(92, TR + 10, XV5, TR + 10)
s.glabel("K5", 92, TR + 10, 180)
l44, r44 = h("R", "R44", "820", XV5 + 10, TR + 10)
s.wire(XV5, TR + 10, l44, TR + 10)
s.wire(r44, TR + 10, XV5 + 18, TR + 10)
s.gnd(XV5 + 18, TR + 10)

# C18 (.02u) -> TANK1 in_h AND R47 (1M) feedback to V5B grid (NO short to C19!)
X1 = 132
l, r = h("C", "C18", ".02u", 118, T5)
s.wire(XV5, T5, l, T5)
s.wire(r, T5, X1, T5)
s.junction(X1, T5)

# TANK1 (CS55) driven differentially between C18 (in_h) and C19 (in_c)
tk = s.tank("TANK1", "CS55", 156, T5 + 2.54)
s.wire(X1, T5, tk["in_h"][0], tk["in_h"][1])

# R47 (1M) from C18 output down cleanly between V5A and V5B to V5B grid + R48 (68k)
Y5B = 324
T5B = Y5B - 12                 # 312
s.wire(X1, T5, X1, 266.19)
s.sym("R", "R47", "1M", X1, 270)
s.wire(X1, 273.81, X1, 286)
XG5 = 84
s.wire(X1, 286, XG5, 286)
s.wire(XG5, 286, XG5, Y5B)
s.junction(XG5, Y5B)
t5b = s.triode("V5B", "6CG7", XV5, Y5B, unit=2)
s.wire(XG5, Y5B, t5b["g"][0], Y5B)
s.wire(XG5, Y5B, XG5, Y5B + 4.19)
s.sym("R", "R48", "68k", XG5, Y5B + 8)
s.gnd(XG5, Y5B + 11.81)

# V5B plate -> R46 (27k) to B+2 and C19 (.02u) -> TANK1 in_c (differential return)
s.wire(XV5, t5b["p"][1], XV5, T5B)
s.junction(XV5, T5B)
s.sym("R", "R46", "27k", XV5, T5B - 3.81)
s.wire(XV5, T5B - 7.62, XV5, T5B - 11)
s.glabel("B+2", XV5, T5B - 11, 90)
s.wire(XV5, t5b["k"][1], XV5, Y5B + 10)
s.glabel("K5", XV5, Y5B + 10, 270)
l, r = h("C", "C19", ".02u", 122, T5B)
s.wire(XV5, T5B, l, T5B)
s.wire(r, T5B, 140, T5B)
s.wire(140, T5B, 140, tk["in_c"][1])
s.wire(140, tk["in_c"][1], tk["in_c"][0], tk["in_c"][1])

# TANK1 output transducer: out_c grounded; out_h -> SW1 -> FS REVERB / R40 -> V4B
s.wire(tk["out_c"][0], tk["out_c"][1], tk["out_c"][0], tk["out_c"][1] + 5)
s.gnd(tk["out_c"][0], tk["out_c"][1] + 5)
a, b = s.switch("SW1", "on R37", 180, T5)
s.wire(tk["out_h"][0], tk["out_h"][1], a, T5)
XRR = 192
s.wire(b, T5, XRR, T5)
s.junction(XRR, T5)
s.wire(XRR, T5, XRR, T5 - 8)
s.glabel("FS REVERB", XRR, T5 - 8, 90)
l, r = h("R", "R40", "560k", 202, T5)
s.wire(XRR, T5, l, T5)
t4b = s.triode("V4B", "12AX7", 228, T5, unit=2)
s.wire(r, T5, t4b["g"][0], T5)
s.junction(212, T5)
s.sym("R", "R41", "68k", 212, T5 + 3.81)
s.gnd(212, T5 + 7.62)
s.wire(228, t4b["p"][1], 228, T5 - 12)
s.glabel("REV RET", 228, T5 - 12, 90)
s.wire(228, t4b["k"][1], 228, T5 + 9.19)
s.sym("R", "R42", "10k", 228, T5 + 13)
s.gnd(228, T5 + 16.81)

# Dual footswitch jack J2 (contacts FS REVERB and FS TREMOLO, sleeve = GND)
j2 = s.conn3("J2", "dual footswitch", 186, 326, lx=-8.0, ly=4.2)
s.wire(j2["1"][0], j2["1"][1], j2["1"][0] - 8, j2["1"][1])
s.wire(j2["1"][0] - 8, j2["1"][1], j2["1"][0] - 8, j2["1"][1] - 6)
s.glabel("FS REVERB", j2["1"][0] - 8, j2["1"][1] - 6, 90)
s.wire(j2["2"][0], j2["2"][1], j2["2"][0], j2["2"][1] - 10)
s.glabel("FS TREMOLO", j2["2"][0], j2["2"][1] - 10, 90)
s.wire(j2["3"][0], j2["3"][1], j2["3"][0] + 8, j2["3"][1])
s.gnd(j2["3"][0] + 8, j2["3"][1])

# ============================ TREMOLO ================================
s.caption("Tremolo — phase-shift oscillator on V6A; V6B (with R57 15 M plate-to-cathode) lights the 306-2H neon lamp", 252, 196, 1.5)
YT = 252
t6a = s.triode("V6A", "12AX7", 322, YT, unit=1)
TT = YT - 12
s.wire(322, t6a["p"][1], 322, TT)
s.junction(322, TT)
s.sym("R", "R53", "330k", 322, TT - 3.81)
s.wire(322, TT - 7.62, 322, TT - 11)
s.glabel("B+2", 322, TT - 11, 90)
s.wire(322, t6a["k"][1], 322, YT + 10)
s.gnd(322, YT + 10)
l, r = h("C", "C22", ".02u", 308, TT)
s.wire(r, TT, 322, TT)
XC_, XB_, XA_ = 298, 278, 258
s.wire(l, TT, XC_, TT)
l, r = h("C", "C21", ".01u", 288, TT)
s.wire(r, TT, XC_, TT)
s.wire(l, TT, XB_, TT)
l, r = h("C", "C20", ".01u", 268, TT)
s.wire(r, TT, XB_, TT)
# the printed joints of the ladder
s.junction(XB_, TT)
s.junction(XC_, TT)
s.wire(l, TT, XA_, TT)
s.wire(XA_, TT, XA_, YT)
s.junction(XA_, YT)
s.wire(XA_, YT, t6a["g"][0], YT)
s.wire(XA_, YT, XA_, YT + 6.19)
s.sym("R", "R49", "2.2M", XA_, YT + 10)
s.wire(XA_, YT + 13.81, XA_, YT + 17)
s.glabel("NB2", XA_, YT + 17, 270)
s.wire(XB_, TT, XB_, YT + 6.19)
s.sym("R", "R50", "560k", XB_, YT + 10)
s.gnd(XB_, YT + 13.81)
# R51 TREM SPEED rheostat: wiper on C21/C22, bottom -> R52 -> GND, top lug bare.
# Mirrored, so pin 1 (clockwise) is the lower end, on R52: clockwise takes
# resistance out and the tremolo speeds up. The direction is ours.
s.wire(XC_, TT, XC_, YT + 10)
s.sym("POT", "R51", "1M speed", XC_ - 5.08, YT + 10, mirror="x", lx=-18.0, ly=3.0)
s.wire(XC_ - 5.08, YT + 13.81, XC_ - 5.08, YT + 16.19)
s.sym("R", "R52", "68k", XC_ - 5.08, YT + 20)
s.gnd(XC_ - 5.08, YT + 23.81)
XD = 336
s.wire(322, TT, XD, TT)
s.wire(XD, TT, XD, TT + 2.19)
s.sym("C", "C24", ".05u", XD, TT + 6)
s.wire(XD, TT + 9.81, XD, TT + 11.19)
s.sym("R", "R54", "560k", XD, TT + 15)
YD = TT + 21
s.wire(XD, TT + 18.81, XD, YD)
s.junction(XD, YD)
# C23: obscured digits on scan (only trailing '5' legible against wire)
l, r = h("C", "C23", "not legible", 352, YD)
s.wire(XD, YD, l, YD)
s.wire(r, YD, 358, YD)
s.gnd(358, YD)
s.wire(XD, YD, XD, YD + 2.19)
s.sym("POT", "R55", "100k str", XD, YD + 6, lx=-17.0, ly=3.0)
s.gnd(XD, YD + 9.81)
XW = 370
s.wire(XD + 5.08, YD + 6, 344, YD + 6)
s.wire(344, YD + 6, 344, YD + 18)
s.wire(344, YD + 18, XW, YD + 18)
s.junction(XW, YD + 18)
s.wire(XW, YD + 18, XW, YD + 24)
s.glabel("FS TREMOLO", XW, YD + 24, 270)
t6b = s.triode("V6B", "12AX7", 386, YT, unit=2)
s.wire(XW, YD + 18, XW, YT)
s.wire(XW, YT, t6b["g"][0], YT)
s.wire(386, t6b["k"][1], 386, YT + 9.19)
s.sym("R", "R56", "27k", 386, YT + 13)
s.gnd(386, YT + 16.81)
# R57: 15 M from V6B plate (pin 1) to V6B cathode (pin 3) — drawn on the 1485 scan
XR57 = 398
s.junction(386, t6b["p"][1] - 2)
s.wire(386, t6b["p"][1] - 2, XR57, t6b["p"][1] - 2)
s.wire(XR57, t6b["p"][1] - 2, XR57, YT - 1.81)
s.sym("R", "R57", "15M", XR57, YT + 2, lx=2.6, ly=-0.8)
s.wire(XR57, YT + 5.81, XR57, YT + 8)
s.wire(XR57, YT + 8, 386, YT + 8)
s.junction(386, YT + 8)
# 306-2H optical modulator: neon lamp between B+4 and V6B plate; photocell TREM -> GND
op = s.opto("OPTO1", "306-2H", 418, 222)
s.wire(386, t6b["p"][1], 386, op["l2"][1])
s.wire(386, op["l2"][1], op["l2"][0], op["l2"][1])
s.wire(op["l1"][0], op["l1"][1], 386, op["l1"][1])
s.wire(386, op["l1"][1], 386, 212)
s.glabel("B+4", 386, 212, 90)
s.wire(op["p1"][0], op["p1"][1], 430, op["p1"][1])
s.glabel("TREM", 430, op["p1"][1], 0)
s.wire(op["p2"][0], op["p2"][1], 430, op["p2"][1])
s.gnd(430, op["p2"][1])

# ============================ POWER SUPPLY ===========================
s.caption("Supply — two full-wave doublers stacked (500 V); CH1 taps three cans up for 370 V", 460, 196, 1.5)
XS_ = 552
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
s.glabel("B+1", XS_, TOP - 6, 90)
XD_ = XS_ + 16
XJ = XS_ + 30
# upper doubler: HT1_A on C26/C27 junction, HT1_B on D1 and D2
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
# lower doubler: HT2_A on C28/C29 junction, HT2_B on D3 and D4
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
# choke CH1 from C26/C27 junction to B+2, then R58/R59 and C25a/b/c
a, b = s.choke("CH1", "choke", XS_ - 30, M1, lx=-4.0, ly=4.6)
s.wire(b, M1, XS_, M1)
X2_, X3_, X4_ = XS_ - 44, XS_ - 68, XS_ - 92
s.wire(a, M1, X2_, M1)
for x, lab, cref, cval in ((X2_, "B+2", "C25a", "20u 450V"),
                           (X3_, "B+3", "C25b", "10u 450V"),
                           (X4_, "B+4", "C25c", "5u 450V")):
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

# ---- negative bias supply: own 4.2 ohm winding, half-wave: -40 V, -1.5 V tap
s.caption("Bias — own 4.2 ohm winding, half-wave: −40 V, and −1.5 V tap for oscillator grid", 460, 300, 1.5)
YB = 316
XN = 532
s.junction(XN, YB)
s.wire(XN, YB, XN, YB - 7)
s.glabel("-40V", XN, YB - 7, 90)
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

# ============================ MAINS & HEATERS ========================
# Mains side: 117 VAC 60 Hz (175 W, 1.75 A), unlettered symbol, probably an AC
# outlet, directly across MAINS A/B ahead of SW3 and F1, two-position SPDT
# ground switch SW4 + C31 (.05u) to chassis.
s.caption("Mains — 117 VAC 60 Hz (175 W, 1.75 A); SW4 and an unlettered symbol (probably a mains outlet) sit ahead of SW3 & F1", 262, 344, 1.4)
YM_A, YM_B, YG_M = 356, 368, 386
s.glabel("MAINS A", 274, YM_A, 180)
sw3l, sw3r = s.switch("SW3", "AC power", 352, YM_A, lx=-4.5, ly=-5.5)
s.wire(274, YM_A, sw3l, YM_A)
s.wire(sw3r, YM_A, 370, YM_A)
s.glabel("T1 PRI A", 370, YM_A, 0)

s.glabel("MAINS B", 274, YM_B, 180)
f1l, f1r = s.fuse("F1", "3 A", 352, YM_B, lx=-2.8, ly=4.5)
s.wire(274, YM_B, f1l, YM_B)
s.wire(f1r, YM_B, 370, YM_B)
s.glabel("T1 PRI B", 370, YM_B, 0)

# Two-position SPDT ground switch SW4 + C31 (.05u) to chassis (cord side of SW3 & F1)
s.gnd(282, YG_M)
c31l, c31r = h("C", "C31", ".05u", 294, YG_M)
s.wire(282, YG_M, c31l, YG_M)
s.sym("SWITCH", "SW4", "GRD SW", 312, YG_M, lx=-3.6, ly=-6.0)
s.wire(c31r, YG_M, 306.92, YG_M)
XSW4 = 317.08
s.junction(XSW4, YM_A)
s.wire(XSW4, YM_A, XSW4, YG_M)                 # upper contact, made
s.junction(326, YM_B)
s.wire(326, YM_B, 326, YG_M + 8)
s.wire(326, YG_M + 8, XSW4, YG_M + 8)
s.wire(XSW4, YG_M + 8, XSW4, YG_M + 4)         # lower contact: open stub

# Heaters & Pilot lamp PL1 (#47) across 6.3 V centre-tapped winding
s.caption("Heaters — 6.3 V winding (CT to chassis): (4) 12AX7, (2) 6CG7, (4) 6L6GC & PL1 #47", 456, 344, 1.4)
s.glabel("HTR A", 486, 358, 90)
s.wire(486, 358, 486, 362.92)
s.lamp("PL1", "#47", 486, 368)
s.wire(486, 373.08, 486, 378)
s.glabel("HTR B", 486, 378, 270)

s.write(OUT)
print(f"wrote {OUT}")
