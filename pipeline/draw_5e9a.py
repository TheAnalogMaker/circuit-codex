#!/usr/bin/env python3
"""Generate amps/5e9a/schematic.kicad_sch from the stage-template library.

Values per the published 5E9-A 'Tremolux' drawing (D-EE) — see
amps/5e9a/meta.yaml. Redrawn from circuit facts; never a trace of a factory
drawing.

The sheet reads: the two identical channel inputs (12AY7, V1) at top left,
the wiper-fed volume pair and shared single-knob tone control in the middle,
the floating-paraphase phase inverter (12AX7, V2) and cathode-biased 6V6GT
output pair at top right, the tremolo oscillator and cathode follower (12AX7,
V3) at bottom left modulating V2's shared cathode, and the power supply at
bottom right.

Rails: B+1 = +395 V (reservoir, OT centre tap), B+2 = +370 V (post-2.5 kOhm:
6V6GT screens and V3B plate), B+3 = +290 V (post-22 kOhm: 12AY7 plates,
paraphase plates, and the 10 MOhm R10 into the middle of V3A's ladder).

Note on the rectifier: page 2 (layout, D-EE) letters 5U4GA and notes that the
5E9 uses 5Y3GT instead; page 1 (schematic) letters 5Y3GT. This sheet letters
5U4GA, the layout's tube for the 5E9-A.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "5e9a" / "schematic.kicad_sch"
s = Sch()

GB = 40          # input grid-bus x
JX = -6          # input-jack centres (mirrored: contacts face right)
VX = 52          # 12AY7 x
XV = 92          # volume-pot column (and the mixing node)
XT = 78          # tone-pot column


def cathode_rc(rref, rval, cref, cval, x, ytop, dx=7.62):
    """Cathode R || C to ground, resistor label clear of the join wire."""
    s.sym("R", rref, rval, x, ytop + 3.81, lx=-9.2, ly=0.0)
    s.sym("C", cref, cval, x + dx, ytop + 3.81)
    s.wire(x, ytop, x + dx, ytop)
    s.wire(x, ytop + 7.62, x + dx, ytop + 7.62)
    s.gnd(x, ytop + 7.62)


def input_stage(y, j1, j2, r1, r2, rleak, vref, vval):
    """Two-jack channel input: 68k stoppers, 1M leak at jack-1 tip, shared KAY.

    Both D-EE pages draw both shunt contacts: jack 1's to ground, jack 2's to
    jack 1's tip."""
    a = s.jack_sw(j1, "input 1", JX, y - 1.46, mirror=True, lx=-17.0, ly=-0.8)
    b = s.jack_sw(j2, "input 2", JX, y + 6.54, mirror=True, lx=-17.0, ly=-0.8)
    cx = JX + 5.08
    s.wire(cx, a["norm"][1], cx + 2.5, a["norm"][1])
    s.wire(cx + 2.5, a["norm"][1], cx + 2.5, a["sleeve"][1])
    s.wire(cx, a["sleeve"][1], cx + 2.5, a["sleeve"][1])
    s.gnd(cx + 2.5, a["sleeve"][1], 0)
    s.wire(cx, b["norm"][1], 12, b["norm"][1])
    s.wire(12, b["norm"][1], 12, y - 4)
    s.junction(12, y - 4)
    s.wire(cx, b["sleeve"][1], cx + 2.5, b["sleeve"][1])
    s.gnd(cx + 2.5, b["sleeve"][1], 0)
    l, r = s.series_h("R", r1, "68k", 24, y - 4)
    s.wire(cx, y - 4, l, y - 4)
    s.wire(r, y - 4, GB, y - 4)
    l, r = s.series_h("R", r2, "68k", 24, y + 4)
    s.wire(cx, y + 4, l, y + 4)
    s.wire(r, y + 4, GB, y + 4)
    s.wire(GB, y - 4, GB, y + 4)
    s.junction(GB, y)
    s.junction(15, y - 4)
    s.sym("R", rleak, "1M", 15, y - 4 - 3.81, lx=-7.4)
    s.gnd(15, y - 4 - 7.62, 90)
    t = s.triode(vref, vval, VX, y)
    s.wire(GB, y, t["g"][0], y)
    s.wire(VX, y + 7.62, VX, y + 11)
    s.glabel("KAY", VX, y + 11, 270)
    return t


# ============================ TITLE ==================================
s.note(
    "Rails (page 2 layout): B+1 +395 V (reservoir · OT centre tap) · "
    "B+2 +370 V (post-2.5 kΩ: 6V6GT screens and V3B plate) · "
    "B+3 +290 V (post-22 kΩ: 12AY7 plates, V2 plates and R10)"
)
s.note(
    "Wiper-fed volume controls and shared tone blend, straight into V2A's grid "
    "(no extra coupling cap). Floating-paraphase phase inverter (V2), cathode-"
    "biased 6V6GT output, no choke, no screen resistors, no negative feedback."
)
s.note(
    "Rectifier: drawing D-EE's layout (page 2) letters 5U4GA and says the 5E9 uses "
    "5Y3GT instead; its schematic (page 1) letters 5Y3GT. Drawn here as 5U4GA."
)
s.note(
    "V3 tremolo modulates V2's shared cathode through the Depth control (250 kΩ, "
    "100 kΩ from its wiper to the V3B end). V3 is not simulated; heaters, fuse, power "
    "switch, mains cap and pilot lamp are left off this sheet."
)

# ============================ CHANNEL 1 ==============================
Y1 = 62
tee1 = Y1 - 11.10
s.text("Channel 1", 12, 44, 1.6)
t1a = input_stage(Y1, "JI1", "JI2", "R1n", "R2n", "RG1", "V1A", "12AY7")
s.plate_load("RL1", "100k", t1a["p"], "B+3")

# ============================ CHANNEL 2 ==============================
Y2 = 104
tee2 = Y2 - 11.10
s.caption("Channel 2 — electrically identical to channel 1", 12, 122, 1.5)
t1b = input_stage(Y2, "JI3", "JI4", "R3n", "R4n", "RG2", "V1B", "12AY7")
s.plate_load("RL2", "100k", t1b["p"], "B+3")

# --- shared 820 Ω / 25 µF cathode for V1 -----------------------------
s.glabel("KAY", 64, 128, 90)
s.wire(64, 128, 64, 132)
cathode_rc("RK1", "820", "CK1", "25u", 64, 132)
s.text("Both 12AY7 halves share this cathode RC", 80, 133, 1.3)

# ============================ VOLUME + TONE ==========================
# Both 1M volume pots are fed on their wipers; one end grounded, the other on
# the mixing node feeding V2A's grid directly.
s.junction(VX, tee1)
s.wire(VX, tee1, 60, tee1)
cl, cr = s.series_h("C", "C1", ".1u", 66, tee1)
s.wire(60, tee1, cl, tee1)
s.wire(cr, tee1, XV - 5.08, tee1)
s.sym("POT", "VR1", "1M", XV, tee1, rot=180, lx=3.4, ly=-3.4)
s.wire(XV, tee1 - 3.81, XV, tee1 - 7.5)
s.gnd(XV, tee1 - 7.5, 90)
s.wire(XV, tee1 + 3.81, XV, 71.90)

s.junction(VX, tee2)
s.wire(VX, tee2, 60, tee2)
cl, cr = s.series_h("C", "C2", ".1u", 66, tee2)
s.wire(60, tee2, cl, tee2)
s.wire(cr, tee2, XV - 5.08, tee2)
s.sym("POT", "VR2", "1M", XV, tee2, rot=180, lx=3.4, ly=-3.4)
s.wire(XV, tee2 - 3.81, XV, 71.90)
s.wire(XV, tee2 + 3.81, XV, tee2 + 7.5)
s.gnd(XV, tee2 + 7.5)
s.junction(XV, 71.90)
s.text("mixing node", XV + 2.5, 70.4, 1.3)

# Tone: 500p from the Ch.1 coupler node, .005u to ground, wiper on mixing node.
s.sym("POT", "VR3", "1M", XT, 71.90, lx=-10.6, ly=-3.4)
s.wire(XT + 5.08, 71.90, XV, 71.90)
s.wire(XT, 71.90 - 3.81, XT, 64.71)
s.sym("C", "C3", "500p", XT, 60.90, lx=2.8, ly=-3.2)
s.wire(XT, 57.09, XT, tee1)
s.junction(XT, tee1)
s.wire(XT, 71.90 + 3.81, XT, 79.09)
s.sym("C", "C4", ".005u", XT, 82.90, lx=2.8, ly=-3.2)
s.gnd(XT, 86.71)
s.text("Tone", XT - 12.5, 78.0, 1.3)

# mixing node -> DIRECT to V2A grid (no extra coupler on 5E9-A)
s.wire(XV, 71.90, 108, 71.90)
s.wire(108, 71.90, 108, Y1)
s.wire(108, Y1, 134, Y1)

# ============================ PHASE INVERTER (PARAPHASE) =============
XPI = 148
YPA = 62
YPB = 104
s.text("Floating-paraphase phase inverter — V2 (12AX7)", 114, 33, 1.5)
# Layout (page 2): the signal half is pins 1/2/3 (unit 2), the inverted half
# pins 6/7/8 (unit 1).
t2a = s.triode("V2A", "12AX7", XPI, YPA, unit=2)
t2b = s.triode("V2B", "12AX7", XPI, YPB, unit=1)
s.wire(134, YPA, t2a["g"][0], YPA)
s.plate_load("RLA", "220k", t2a["p"], "B+3")
s.plate_load("RLB", "220k", t2b["p"], "B+3")

# 100 pF across V2A and V2B plates
teeA = YPA - 11.10
teeB = YPB - 11.10
s.junction(XPI, teeA)
s.junction(XPI, teeB)
s.wire(XPI, teeA, 158, teeA)
s.wire(XPI, teeB, 158, teeB)
s.sym("C", "C5", "100p", 158, (teeA + teeB) / 2, lx=2.6, ly=-1.0)
s.wire(158, teeA, 158, (teeA + teeB) / 2 - 3.81)
s.wire(158, (teeA + teeB) / 2 + 3.81, 158, teeB)

# Shared V2 cathodes -> KP label (receives Depth pot from V3B) + 1.5k || 25u
s.wire(t2a["k"][0], t2a["k"][1], t2a["k"][0], t2a["k"][1] + 3)
s.glabel("KP", t2a["k"][0], t2a["k"][1] + 3, 270)
s.wire(t2b["k"][0], t2b["k"][1], t2b["k"][0], t2b["k"][1] + 3)
s.glabel("KP", t2b["k"][0], t2b["k"][1] + 3, 270)

s.glabel("KP", 122, 128, 90)
s.wire(122, 128, 122, 132)
cathode_rc("RK2", "1.5k", "CK2", "25u", 122, 132)
s.text("Shared V2 cathode (receives V3B Depth)", 138, 133, 1.3)

# V2B grid label connects to paraphase tap (JPAR)
s.wire(t2b["g"][0], YPB, t2b["g"][0] - 8, YPB)
s.glabel("JPAR", t2b["g"][0] - 8, YPB, 180)

# ============================ OUTPUT COUPLERS + 6V6GT ================
s.junction(158, teeA)
s.wire(158, teeA, 166, teeA)
cl, cr = s.series_h("C", "C6", ".02u", 174, teeA)
s.wire(166, teeA, cl, teeA)
s.wire(cr, teeA, 188, teeA)
s.wire(188, teeA, 188, 44)

s.junction(158, teeB)
s.wire(158, teeB, 166, teeB)
cl, cr = s.series_h("C", "C7", ".02u", 174, teeB)
s.wire(166, teeB, cl, teeB)
s.wire(cr, teeB, 188, teeB)
s.wire(188, teeB, 188, 110)

XO = 214
s.text("Output pair — cathode bias, no screen resistors, no NFB", 190, 26, 1.5)
p4 = s.pentode("V4", "6V6GT", XO, 44)
p5 = s.pentode("V5", "6V6GT", XO, 110)
s.wire(188, 44, p4["g1"][0], 44)
s.wire(188, 110, p5["g1"][0], 110)

# V4 grid leak 220k -> JPAR -> 6.8k -> GND (paraphase feedback tap)
s.junction(192, 44)
s.sym("R", "RG4", "220k", 192, 47.81, lx=2.8, ly=0.0)
s.wire(192, 51.62, 192, 56)
s.junction(192, 56)
s.wire(192, 56, 184, 56)
s.glabel("JPAR", 184, 56, 180)
s.sym("R", "RPB", "6.8k", 192, 59.81, lx=2.8, ly=0.0)
s.gnd(192, 63.62)

# V5 grid leak 220k -> GND
s.junction(192, 110)
s.sym("R", "RG5", "220k", 192, 113.81, lx=2.8, ly=0.0)
s.gnd(192, 117.62)

# Screens straight to B+2 (no screen resistors)
for p in (p4, p5):
    gx, gy = p["g2"]
    s.wire(gx, gy, gx + 10, gy)
    s.glabel("B+2", gx + 10, gy, 0)

# Shared 6V6GT cathodes -> 250 5W || 25u
s.wire(p4["k"][0], p4["k"][1], p4["k"][0], p4["k"][1] + 3)
s.glabel("K66", p4["k"][0], p4["k"][1] + 3, 270)
s.wire(p5["k"][0], p5["k"][1], p5["k"][0], p5["k"][1] + 3)
s.glabel("K66", p5["k"][0], p5["k"][1] + 3, 270)

s.glabel("K66", 206, 130, 90)
s.wire(206, 130, 206, 134)
cathode_rc("RK3", "250 5W", "CK3", "25u", 206, 134)

# Output transformer (unnumbered on drawing D-EE)
ot = s.ot_pp("T2", "OT", 258, 77, lx=-6.35, ly=-14.5)
s.wire(p4["p"][0], p4["p"][1], p4["p"][0], 32)
s.wire(p4["p"][0], 32, ot["pri_a"][0], 32)
s.wire(ot["pri_a"][0], 32, ot["pri_a"][0], ot["pri_a"][1])
s.wire(p5["p"][0], p5["p"][1], p5["p"][0], 106)
s.wire(p5["p"][0], 106, 243, 106)
s.wire(243, 106, 243, ot["pri_b"][1])
s.wire(243, ot["pri_b"][1], ot["pri_b"][0], ot["pri_b"][1])
s.wire(ot["ct"][0], ot["ct"][1], 240, ot["ct"][1])
s.glabel("B+1", 240, ot["ct"][1], 180)
# speaker jack: the shunt contact grounds the tip side with nothing plugged in
jsp = s.jack_sw("JSP", "speaker", 283, 77, lx=6.6, ly=-1.0)
s.wire(ot["sec_h"][0], ot["sec_h"][1], jsp["tip"][0], jsp["tip"][1])
s.wire(ot["sec_c"][0], ot["sec_c"][1], jsp["sleeve"][0], jsp["sleeve"][1])
s.wire(jsp["norm"][0], jsp["norm"][1], 275, jsp["norm"][1])
s.wire(275, jsp["norm"][1], 275, jsp["sleeve"][1])
s.junction(275, jsp["sleeve"][1])
s.wire(275, jsp["sleeve"][1], 275, jsp["sleeve"][1] + 4)
s.gnd(275, jsp["sleeve"][1] + 4)

# ============================ TREMOLO (V3) ===========================
YT = 226
PT_ = YT - 11.10
GRAIL = PT_ - 27
s.text(
    "Tremolo — V3A phase-shift oscillator direct-coupled to V3B cathode follower, "
    "driving V2's cathode via Depth",
    22, 174, 1.5,
)
s.text(
    "V3 is not simulated (running oscillator); the footswitch grounds the middle "
    "of the ladder",
    22, 179, 1.3,
)

# Per layout p.2: V3A oscillator on pins 6/7/8 (unit 1), V3B follower on pins 1/2/3 (unit 2)
t3a = s.triode("V3A", "12AX7", 104, YT, unit=1)
s.wire(104, YT - 7.62, 104, PT_)
s.junction(104, PT_)

# Plate load R6 (220k) from V3A plate to V3B plate (B+2)
l6, r6 = s.series_h("R", "R6", "220k", 118, PT_)
s.wire(104, PT_, l6, PT_)
s.wire(r6, PT_, 144, PT_)
s.junction(144, PT_)

# Phase-shift ladder right to left: plate -> .02 -> .01 -> .01 -> grid
cl, cr = s.series_h("C", "C8", ".02u", 92, PT_)
s.wire(cr, PT_, 104, PT_)
s.wire(82, PT_, cl, PT_)
s.junction(82, PT_)
cl, cr = s.series_h("C", "C9", ".01u", 70, PT_)
s.wire(cr, PT_, 82, PT_)
s.wire(60, PT_, cl, PT_)
s.junction(60, PT_)
cl, cr = s.series_h("C", "C10", ".01u", 36, PT_)
s.wire(cr, PT_, 60, PT_)
s.wire(26, PT_, cl, PT_)
s.junction(26, PT_)

# Speed pot (2M) to ground with 220k from wiper to ground end. The oscillator
# switch on the control sits in series between the track and the ladder.
s.sym("SWITCH", "SW1", "osc. switch", 82, PT_ - 5.08, rot=90, lx=3.6, ly=-1.6)
PY = PT_ - 13.97
s.sym("POT", "VR4", "2M", 82, PY, lx=-9.6, ly=-3.4)
s.wire(82, PY - 3.81, 82, GRAIL)
s.junction(82, GRAIL)
l, r = s.series_h("R", "R7", "220k", 90, GRAIL)
s.wire(82, GRAIL, l, GRAIL)
s.wire(r, GRAIL, 97, GRAIL)
s.wire(97, GRAIL, 97, PY)
s.wire(97, PY, 87.08, PY)
s.wire(82, GRAIL, 76, GRAIL)
s.gnd(76, GRAIL, 180)
s.text("Speed", 72.4, PY + 3.4, 1.3)

# Middle ladder node: 1M to ground, 10M to B+3, and the footswitch jack (both
# D-EE pages; neither draws a shunt contact on that jack).
s.sym("R", "R8", "1M", 60, PT_ - 3.81)
s.wire(60, PT_ - 7.62, 60, PT_ - 10)
s.gnd(60, PT_ - 10, 180)
s.sym("R", "R10", "10M", 50, PT_ - 3.81, lx=-7.6, ly=-7.4)
s.junction(50, PT_)
s.wire(50, PT_ - 7.62, 50, PT_ - 10.5)
s.glabel("B+3", 50, PT_ - 10.5, 90)
s.junction(55, PT_)
s.wire(55, PT_, 55, PT_ + 5.5)
s.glabel("TREM JACK", 55, PT_ + 5.5, 180)

# Grid node: 1M leak to ground, straight to V3A grid
s.sym("R", "R9", "1M", 26, PT_ - 3.81)
s.wire(26, PT_ - 7.62, 26, PT_ - 10)
s.gnd(26, PT_ - 10, 180)
s.wire(26, PT_, 26, YT)
s.wire(26, YT, t3a["g"][0], YT)

# Oscillator cathode 3.3k || 25u
s.wire(104, YT + 7.62, 104, YT + 11)
cathode_rc("RK4", "3.3k", "CK4", "25u", 104, YT + 11)

# V3B cathode follower: grid direct from V3A plate, plate on B+2
t3b = s.triode("V3B", "12AX7", 144, YT, unit=2)
s.wire(104, PT_, 104, PT_ + 3.4)
s.wire(104, PT_ + 3.4, 128, PT_ + 3.4)
s.wire(128, PT_ + 3.4, 128, YT)
s.wire(128, YT, t3b["g"][0], YT)
s.wire(144, YT - 7.62, 144, PT_)
s.wire(144, PT_, 144, PT_ - 5)
s.glabel("B+2", 144, PT_ - 5, 90)
s.text("follower", 154, YT - 12.5, 1.3)

# V3B cathode -> Depth pot (250k) -> KP, with 100k from wiper to the V3B end
s.wire(144, YT + 7.62, 144, YT + 18)
s.wire(144, YT + 18, 174, YT + 18)
s.sym("POT", "VR5", "250k", 174, YT + 14.19, lx=-11.6, ly=-2.4)
s.wire(174, YT + 10.38, 174, YT + 6)
s.glabel("KP", 174, YT + 6, 90)
s.junction(174, YT + 18)
s.wire(179.08, YT + 14.19, 188, YT + 14.19)
s.wire(188, YT + 14.19, 188, YT + 18)
s.sym("R", "R11", "100k", 181, YT + 18, rot=90, lx=-3.2, ly=3.4)
s.wire(174, YT + 18, 177.19, YT + 18)
s.wire(184.81, YT + 18, 188, YT + 18)
s.text("Depth", 162.4, YT + 8.0, 1.3)

# ============================ POWER SUPPLY ===========================
YPW = 204
BY = YPW + 6
s.text(
    "Power supply — unnumbered PT, 5U4GA (layout; the schematic letters 5Y3GT), "
    "3 × 16 µF · 450 V",
    218, 174, 1.5,
)
pt = s.pt("T1", "PT", 224, YPW, lx=-6.35, ly=-12.5)
s.wire(pt["pri1"][0], pt["pri1"][1], pt["pri1"][0] - 4, pt["pri1"][1])
s.glabel("MAINS", pt["pri1"][0] - 4, pt["pri1"][1], 180)
s.wire(pt["pri2"][0], pt["pri2"][1], pt["pri2"][0] - 4, pt["pri2"][1])
s.glabel("MAINS N", pt["pri2"][0] - 4, pt["pri2"][1], 180)
s.wire(pt["ht_a"][0], pt["ht_a"][1], pt["ht_a"][0] + 6, pt["ht_a"][1])
s.glabel("HT_A", pt["ht_a"][0] + 6, pt["ht_a"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], pt["ht_b"][0] + 6, pt["ht_b"][1])
s.glabel("HT_B", pt["ht_b"][0] + 6, pt["ht_b"][1], 0)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], pt["ht_ct"][0] + 8, pt["ht_ct"][1])
s.gnd(pt["ht_ct"][0] + 8, pt["ht_ct"][1], 0)

s.glabel("HT_A", 258, YPW - 14, 90)
s.wire(258, YPW - 14, 258, YPW - 11.5)
s.diode_tube("V6A", "5U4GA", 258, YPW - 3.88, lx=-13.4)
s.glabel("HT_B", 270, YPW - 14, 90)
s.wire(270, YPW - 14, 270, YPW - 11.5)
s.diode_tube("V6B", "5U4GA", 270, YPW - 3.88, lx=6.2)

s.wire(258, YPW + 3.74, 258, BY)
s.wire(270, YPW + 3.74, 270, BY)
s.wire(258, BY, 290, BY)
s.junction(270, BY)

# B+1 reservoir
s.junction(282, BY)
s.sym("C", "C11", "16u", 282, BY + 3.81)
s.gnd(282, BY + 7.62)
s.junction(290, BY)
s.wire(290, BY - 3.5, 290, BY)
s.glabel("B+1", 290, BY - 3.5, 90)

# RD0 2.5k -> B+2
l, r = s.series_h("R", "RD0", "2.5k", 302, BY)
s.wire(290, BY, l, BY)
s.wire(r, BY, 322, BY)
s.junction(314, BY)
s.sym("C", "C12", "16u", 314, BY + 3.81)
s.gnd(314, BY + 7.62)
s.junction(322, BY)
s.wire(322, BY - 3.5, 322, BY)
s.glabel("B+2", 322, BY - 3.5, 90)

# RD1 22k -> B+3
l, r = s.series_h("R", "RD1", "22k", 334, BY)
s.wire(322, BY, l, BY)
s.wire(r, BY, 352, BY)
s.junction(346, BY)
s.sym("C", "C13", "16u", 346, BY + 3.81)
s.gnd(346, BY + 7.62)
s.wire(352, BY - 3.5, 352, BY)
s.glabel("B+3", 352, BY - 3.5, 90)

s.write(OUT)
print(f"wrote {OUT}")
