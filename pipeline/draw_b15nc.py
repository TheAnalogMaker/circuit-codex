#!/usr/bin/env python3
"""Generate amps/b15nc/schematic.kicad_sch from the stage-template library.

Values per the Ampeg factory schematic marked "1164", headed
"MODEL B-12NC — B-15NC" — see amps/b15nc/meta.yaml. Redrawn from circuit
facts; never a trace of a factory drawing.

The sheet reads left to right: two channels stacked on the left (each a 6SL7
first stage, passive James/Baxandall Bass+Treble network with a 270 kOhm shunt
to ground, second 6SL7 stage, and 1 MOhm Volume pot with 500 pF bright cap);
the two 270 kOhm mixing resistors and EXT. AMP. jack at the driver grid; the
6SL7-GT driver and self-balancing paraphase inverter (V3) with global NFB to
V3A's cathode; the cathode-biased 6L6GC output pair (V4, V5) and OT208 at the
right; and the PT-108 / 5AR4 power supply along the bottom.

Designators are sequential (R1..R40, C1..C24, VR1..VR7, J1..J5, SW1..SW3, F1,
PL1, V1..V6, T1..T2): sheet 1164 letters only valves, transformers and the #1847
pilot lamp.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "b15nc" / "schematic.kicad_sch"
s = Sch()

MIX = 282


def channel(Y, R, has_two_jacks=True):
    """One channel: input jack(s), 6SL7 stage 1, James/Baxandall tone network
    with 270 kOhm bass-wiper shunt, 6SL7 stage 2, and Volume + 500 pF bright cap."""
    TEE1 = Y - 16          # first-stage plate line = tone network input
    TEE2 = Y - 16          # second-stage plate line = volume coupler
    TL = Y - 8             # tone pot top lugs
    W = Y - 4.19           # tone pot wipers = second-stage grid line
    BL = Y - 0.38          # tone pot bottom lugs
    OUTL = Y + 14          # mixing resistor lane to driver grid

    # ---- input jacks ---------------------------------------------------------
    # Channel 1's upper jack has no switch contact. The lower one is drawn as
    # printed: its contact and its sleeve share one node, and that node reaches
    # ground only through the 1 M (see the sheet note). Channel 2's contact and
    # sleeve go straight to ground.
    if has_two_jacks:
        j1 = s.jack(R["J1"], "1/4 in", 10, Y - 6.46, mirror=True, lx=1.6, ly=-11.6)
        j2 = s.jack_sw(R["J2"], "1/4 in", 10, Y + 8.54, mirror=True, lx=1.6, ly=7.2)
        s.wire(j1["sleeve"][0], j1["sleeve"][1], 18, j1["sleeve"][1])
        s.gnd(18, j1["sleeve"][1])

        l1, r1 = s.series_h("R", R["R1"], "120k", 32, Y - 9)
        s.wire(j1["tip"][0], Y - 9, l1, Y - 9)
        s.wire(r1, Y - 9, 41, Y - 9)

        l2, r2 = s.series_h("R", R["R2"], "120k", 32, Y + 6)
        s.wire(j2["tip"][0], Y + 6, l2, Y + 6)
        s.wire(r2, Y + 6, 41, Y + 6)
        sl = j2["sleeve"][1]
        s.wire(j2["norm"][0], j2["norm"][1], 20, j2["norm"][1])
        s.wire(20, j2["norm"][1], 20, sl)
        s.wire(j2["sleeve"][0], sl, 20, sl)
        s.junction(20, sl)
        s.sym("R", R["R3"], "1M", 20, sl + 3.81, lx=2.2, ly=-0.8)
        s.gnd(20, sl + 7.62)

        # The two 120 k meet on the grid line, left of the leak
        s.wire(41, Y - 9, 41, Y + 6)
        s.junction(41, Y)
        s.wire(41, Y, 50, Y)
    else:
        j3 = s.jack_sw(R["J1"], "1/4 in", 10, Y + 2.54, mirror=True, lx=1.6, ly=-11.6)
        sl = j3["sleeve"][1]
        s.wire(j3["norm"][0], j3["norm"][1], 18, j3["norm"][1])
        s.wire(18, j3["norm"][1], 18, sl)
        s.wire(j3["sleeve"][0], sl, 18, sl)
        s.junction(18, sl)
        s.gnd(18, sl)
        s.wire(j3["tip"][0], Y, 50, Y)
    s.junction(50, Y)

    s.sym("R", R["Rg1"], R["Rg1v"], 50, Y + 3.81, lx=2.2, ly=-0.8)
    s.gnd(50, Y + 7.62)

    # ---- first stage: 470k plate, 2.2k unbypassed cathode --------------------
    ta = s.triode(R["Va"], "6SL7", 66, Y, unit=2)   # pins 1/2/3, as printed
    s.wire(50, Y, ta["g"][0], Y)
    s.wire(66, ta["p"][1], 66, TEE1)
    s.junction(66, TEE1)
    s.sym("R", R["Rla"], "470k", 66, TEE1 - 3.81)
    s.wire(66, TEE1 - 7.62, 66, TEE1 - 10.16)
    s.glabel("B+3", 66, TEE1 - 10.16, 90)
    s.wire(66, ta["k"][1], 66, Y + 10.5)
    s.sym("R", R["Rka"], "2.2k", 66, Y + 14.31)
    s.gnd(66, Y + 18.12)

    # ---- James/Baxandall tone network (with 270k bass-wiper shunt) -----------
    lc, rc = s.series_h("C", R["Cc1"], ".022u", 84, TEE1)
    s.wire(66, TEE1, lc, TEE1)
    s.wire(rc, TEE1, 102, TEE1)
    s.junction(102, TEE1)
    s.wire(102, TEE1, 162, TEE1)

    # Bass branch
    s.sym("R", R["Rt1"], "220k", 102, TEE1 + 3.81, lx=-10.2, ly=-0.8)
    s.wire(102, TEE1 + 7.62, 102, TL)
    s.junction(102, TL)
    s.sym("POT", R["Bas"], "1M", 102, W, lx=-10.8, ly=6.2)
    s.junction(102, BL)

    lc1, rc1 = s.series_h("C", R["Ct1"], ".001u", 118, TL)
    s.wire(102, TL, lc1, TL)
    s.wire(rc1, TL, 130, TL)
    lc2, rc2 = s.series_h("C", R["Ct2"], ".01u", 118, BL)
    s.wire(102, BL, lc2, BL)
    s.wire(rc2, BL, 130, BL)
    s.wire(130, TL, 130, BL)
    s.junction(130, W)
    s.wire(107.08, W, 130, W)

    # Bass foot 22k to ground
    s.wire(102, BL, 102, Y + 7)
    s.sym("R", R["Rt2"], "22k", 102, Y + 10.81, lx=-8.8, ly=-0.8)
    s.gnd(102, Y + 14.62)

    # Bass wiper shunt 270k to ground
    s.wire(130, W, 130, Y + 7)
    s.sym("R", R["Rsh"], "270k", 130, Y + 10.81, lx=2.2, ly=-0.8)
    s.gnd(130, Y + 14.62)

    # Link 120k between Bass wiper and Treble wiper
    ll, rl = s.series_h("R", R["Rlk"], "120k", 143, W)
    s.wire(130, W, ll, W)
    s.wire(rl, W, 156.92, W)
    s.junction(156.92, W)

    # Treble branch (mirrored pot so wiper faces left toward 120k link)
    s.sym("C", R["Ct3"], "470p", 162, TEE1 + 3.81, lx=2.2, ly=-0.8)
    s.wire(162, TEE1 + 7.62, 162, TL)
    s.sym("POT", R["Tre"], "1M", 162, W, mirror="y", lx=4.6, ly=6.2)
    s.wire(162, BL, 162, Y + 7)
    s.sym("C", R["Ct4"], ".0047u", 162, Y + 10.81, lx=2.2, ly=-0.8)
    s.gnd(162, Y + 14.62)

    # Route Treble wiper cleanly below the pot to V1B/V2B grid with a clear lead
    s.wire(156.92, W, 156.92, Y + 3)
    s.wire(156.92, Y + 3, 178, Y + 3)
    s.wire(178, Y + 3, 178, W)

    # ---- second stage: 470k plate, 5.6k unbypassed cathode -------------------
    tb = s.triode(R["Vb"], "6SL7", 196, W, unit=1)  # pins 4/5/6, as printed
    s.wire(178, W, tb["g"][0], W)
    s.wire(196, tb["p"][1], 196, TEE2)
    s.junction(196, TEE2)
    s.sym("R", R["Rlb"], "470k", 196, TEE2 - 3.81)
    s.wire(196, TEE2 - 7.62, 196, TEE2 - 10.16)
    s.glabel("B+3", 196, TEE2 - 10.16, 90)
    s.wire(196, tb["k"][1], 196, Y + 7)
    s.sym("R", R["Rkb"], "5.6k", 196, Y + 10.81, lx=2.2, ly=-0.8)
    s.gnd(196, Y + 14.62)

    # ---- Volume pot (1M) + 500 pF bright cap + 270k mixing resistor ----------
    lcv, rcv = s.series_h("C", R["Cv"], ".022u", 214, TEE2)
    s.wire(196, TEE2, lcv, TEE2)
    s.wire(rcv, TEE2, 234, TEE2)
    s.junction(234, TEE2)
    s.sym("POT", R["Vol"], "1M", 234, TEE2 + 3.81, lx=-9.8, ly=5.2)
    s.wire(234, TEE2 + 7.62, 234, Y + 12)
    s.gnd(234, Y + 12)

    # Bright cap 500 pF top-to-wiper
    BR = TEE2 - 8
    s.wire(234, TEE2, 234, BR)
    lb, rb = s.series_h("C", R["Cbr"], "500p", 246, BR)
    s.wire(234, BR, lb, BR)
    s.wire(rb, BR, 256, BR)
    s.wire(256, BR, 256, TEE2 + 3.81)
    s.junction(256, TEE2 + 3.81)

    # Wiper -> 270k mixing resistor -> MIX bus
    s.wire(239.08, TEE2 + 3.81, 256, TEE2 + 3.81)
    s.wire(256, TEE2 + 3.81, 256, OUTL)
    lm, rm = s.series_h("R", R["Rmx"], "270k", 268, OUTL)
    s.wire(256, OUTL, lm, OUTL)
    s.wire(rm, OUTL, MIX, OUTL)


CH1 = dict(
    J1="J1", J2="J2", R1="R1", R2="R2", R3="R3", Rg1="R4", Rg1v="5.6M",
    Va="V1A", Rla="R5", Rka="R6",
    Cc1="C1", Rt1="R7", Bas="VR1", Ct1="C2", Ct2="C3", Rt2="R8",
    Rsh="R9", Rlk="R10", Ct3="C4", Tre="VR2", Ct4="C5",
    Vb="V1B", Rlb="R11", Rkb="R12",
    Cv="C6", Vol="VR3", Cbr="C7", Rmx="R13",
)
CH2 = dict(
    J1="J3", Rg1="R14", Rg1v="2.2M",
    Va="V2A", Rla="R15", Rka="R16",
    Cc1="C8", Rt1="R17", Bas="VR4", Ct1="C9", Ct2="C10", Rt2="R18",
    Rsh="R19", Rlk="R20", Ct3="C11", Tre="VR5", Ct4="C12",
    Vb="V2B", Rlb="R21", Rkb="R22",
    Cv="C13", Vol="VR6", Cbr="C14", Rmx="R23",
)

Y1, Y2 = 62, 134

# ============================ NOTES ===========================================
s.note(
    'Shared drawing: Ampeg schematic marked "1164" ("MODEL B-12NC — B-15NC") covers both the '
    '12-inch B-12NC and 15-inch B-15NC with one schematic. Designators are '
    'sequential (R1..R40, C1..C24, VR1..VR7, J1..J5, SW1..SW3, F1, PL1); the sheet '
    'letters only V1..V6, PT-108, OT208 and #1847.'
)
s.note(
    'Rails: B+1 = 5AR4 cathode / C20 40 uF reservoir / OT208 centre tap '
    '— B+2 = screen supply rail after R38 1k 10W (C21 40 uF) '
    '— G2OUT = shared 6L6GC screens after R36 1.5k — B+4 = '
    'driver rail (22k 1W, C22 20 uF) — B+3 = preamp rail (22k 1W, C23 20 uF).'
)
s.note(
    'J2 is drawn as printed: its sleeve and its switch contact share a node that '
    'reaches ground only through R3 1M. This is probably a drafting slip, '
    'because a cable shield would then not be grounded directly.'
)
s.note(
    'Unclear on the scan: R4 (read as 5.6M), the fuse (read as 3 A) and the middle '
    'digit of R19 (read as 270k, like R9).'
)
s.note(
    'EXT. SPKR.: with nothing plugged in, the contact feeds the internal 8 Ohm speaker '
    '(from the SPEAKER lead, socket pin 1, to ground, pin 4) from the 8 Ohm tap. A plug opens it and puts the external speaker in series with the '
    'internal one across the 16 Ohm winding.'
)
s.note(
    'Speaker-plug interlock, not drawn: SW1 reaches ground through the 4-pin speaker plug '
    '(socket 2, plug link 2-3, socket link 3-4), so unplugging the speaker removes the HT.'
)
s.note(
    'Not drawn: the 6.3 V and 5 V windings and the heaters of V1..V6 (V1..V5 in parallel on HTR A / HTR B).'
)

# ============================ CHANNELS ========================================
s.caption(
    'Channel 1 — tone network between the two stages; unbypassed 2.2 kOhm and '
    '5.6 kOhm cathodes.',
    10, Y1 - 36, 1.5,
)
channel(Y1, CH1, has_two_jacks=True)

s.caption(
    'Channel 2 — single jack direct to grid, its contact to ground (2.2 MOhm leak), otherwise '
    'matching channel 1.',
    10, Y2 - 36, 1.5,
)
channel(Y2, CH2, has_two_jacks=False)

# ============================ MIXING BUS ======================================
s.wire(MIX, Y1 + 14, MIX, Y2 + 14)
s.junction(MIX, Y2 + 14)
s.junction(MIX, 96)
s.wire(MIX, 96, 310, 96)
# EXT. AMP. jack tapping the mixing bus, left of it so that its ground stays
# clear of the C15 lane at x=296. No switch contact is printed.
j4 = s.jack("J4", "1/4 in", 261, 90, mirror=True, lx=-3.0, ly=-8.4)
s.wire(j4["tip"][0], j4["tip"][1], MIX, j4["tip"][1])
s.junction(MIX, j4["tip"][1])
s.wire(j4["sleeve"][0], j4["sleeve"][1], 271, j4["sleeve"][1])
s.gnd(271, j4["sleeve"][1])
s.text("EXT. AMP.", 256, 97, 1.2)

# ============================ DRIVER + PARAPHASE ==============================
s.caption(
    'Self-balancing paraphase (V3, 6SL7GT) — R24 220 Ohm sits on top of '
    'R28 1 kOhm // C16 25 uF; R37 10 kOhm NFB returns to V3A cathode.',
    286, 44, 1.4,
)

# V3A — driver half (pins 1/2/3)
v3a = s.triode("V3A", "6SL7GT", 326, 96, unit=2)
s.wire(310, 96, v3a["g"][0], 96)
s.wire(326, v3a["p"][1], 326, 80)
s.junction(326, 80)
s.sym("R", "R25", "47k", 326, 76.19)
s.wire(326, 72.38, 326, 68)
s.glabel("B+4", 326, 68, 90)

# V3A cathode (pin 3) -> K3A node -> R24 220 Ohm -> K3B (V3B pin 6)
s.wire(326, v3a["k"][1], 326, 116)
s.junction(326, 116)
s.sym("R", "R24", "220", 326, 119.81, lx=-8.6, ly=-0.8)
s.wire(326, 123.62, 326, 134)
s.junction(326, 134)

# V3B — inverted half (pins 4/5/6)
v3b = s.triode("V3B", "6SL7GT", 326, 174, unit=1)
s.wire(296, 174, v3b["g"][0], 174)
s.junction(306, 174)
s.sym("R", "R27", "470k", 306, 177.81, lx=-9.8, ly=-0.8)
s.gnd(306, 181.62)

s.wire(326, v3b["p"][1], 326, 158)
s.junction(326, 158)
s.sym("R", "R26", "47k", 326, 154.19)
s.wire(326, 150.38, 326, 146)
s.glabel("B+4", 326, 146, 90)

# Shared cathode node K3B (join V3A's R24 foot to V3B cathode via right bypass lane)
s.wire(326, 134, 344, 134)
s.wire(344, 134, 344, 188)
s.wire(344, 188, 326, 188)
s.wire(326, v3b["k"][1], 326, 188)
s.junction(326, 188)
s.sym("R", "R28", "1k", 326, 191.81, lx=-7.4, ly=-0.8)
s.wire(326, 195.62, 326, 198)
s.gnd(326, 198)
s.junction(344, 188)
s.sym("C", "C16", "25u 25V", 344, 191.81, lx=2.2, ly=-0.8)
s.wire(344, 195.62, 344, 198)
s.gnd(344, 198)

# Paraphase divider across V3A plate (y=80) and V3B plate (y=158)
s.wire(326, 80, 358, 80)
s.junction(358, 80)
s.sym("R", "R29", "470k", 358, 83.81, lx=2.2, ly=-0.8)
s.wire(358, 87.62, 358, 120)
s.junction(358, 120)
s.sym("R", "R30", "510k", 358, 123.81, lx=2.2, ly=-0.8)
s.wire(358, 127.62, 358, 158)
s.wire(358, 158, 326, 158)
s.junction(358, 158)

# Divider midpoint -> C15 .022u -> V3B grid
s.wire(358, 120, 372, 120)
s.wire(372, 120, 372, 60)
l15, r15 = s.series_h("C", "C15", ".022u", 344, 60)
s.wire(372, 60, r15, 60)
s.wire(l15, 60, 296, 60)
s.wire(296, 60, 296, 174)

# ============================ OUTPUT STAGE ====================================
s.caption(
    'Cathode-biased 6L6GC push-pull — shared 250 Ohm 10 W // 50 uF 50 V. '
    'Screens share R36 1.5 kOhm off B+2.',
    382, 44, 1.4,
)

v4 = s.pentode("V4", "6L6GC", 436, 96)
v5 = s.pentode("V5", "6L6GC", 436, 174)

# V3A plate -> C17 -> V4 grid
s.wire(358, 80, 384, 80)
s.wire(384, 80, 384, 96)
l17, r17 = s.series_h("C", "C17", ".022u", 396, 96)
s.wire(384, 96, l17, 96)
s.wire(r17, 96, 408, 96)
s.junction(408, 96)
s.sym("R", "R32", "270k", 408, 99.81, lx=-9.8, ly=-0.8)
s.gnd(408, 103.62)
l31, r31 = s.series_h("R", "R31", "1k", 418, 96)
s.wire(408, 96, l31, 96)
s.wire(r31, 96, v4["g1"][0], 96)

# V3B plate -> C18 -> V5 grid
s.wire(358, 158, 384, 158)
s.wire(384, 158, 384, 174)
l18, r18 = s.series_h("C", "C18", ".022u", 396, 174)
s.wire(384, 174, l18, 174)
s.wire(r18, 174, 408, 174)
s.junction(408, 174)
s.sym("R", "R34", "270k", 408, 170.19, lx=-9.8, ly=-0.8)
s.wire(408, 166.38, 408, 163)
s.gnd(408, 163, 90)
l33, r33 = s.series_h("R", "R33", "1k", 418, 174)
s.wire(408, 174, l33, 174)
s.wire(r33, 174, v5["g1"][0], 174)

# Shared screens (G2OUT, fed from B+2 through R36 1.5k in PSU)
s.wire(v4["g2"][0], v4["g2"][1], 454, v4["g2"][1])
s.wire(v5["g2"][0], v5["g2"][1], 454, v5["g2"][1])
s.wire(454, v4["g2"][1], 454, v5["g2"][1])
s.junction(454, 134)
s.wire(454, 134, 462, 134)
s.glabel("G2OUT", 462, 134, 0)

# Shared cathodes -> R35 250 Ohm 10 W // C19 50 uF 50 V
s.wire(436, v4["k"][1], 436, 114)
s.wire(436, 114, 444, 114)
s.wire(444, 114, 444, 192)
s.wire(444, 192, 436, 192)
s.wire(436, v5["k"][1], 436, 192)
s.junction(436, 192)
s.wire(436, 192, 436, 196)
s.junction(436, 196)
s.sym("R", "R35", "250 10W", 436, 199.81, lx=-13.8, ly=-0.8)
s.gnd(436, 203.62)
s.wire(436, 196, 452, 196)
s.sym("C", "C19", "50u 50V", 452, 199.81, lx=2.2, ly=-0.8)
s.gnd(452, 203.62)
s.wire(452, 196, 462, 196)
s.glabel("KOUT", 462, 196, 0)

# ---- Output transformer OT208, EXT. SPKR. jack, and global NFB ---------------
s.sym("OT_PP", "T2", "OT208", 504, 130, lx=-6.0, ly=-13.6)
s.wire(436, v4["p"][1], 436, 72)
s.wire(436, 72, 480, 72)
s.wire(480, 72, 480, 124.92)
s.wire(480, 124.92, 495.11, 124.92)
s.wire(436, v5["p"][1], 436, 156)
s.wire(436, 156, 474, 156)
s.wire(474, 156, 474, 135.08)
s.wire(474, 135.08, 495.11, 135.08)
s.wire(495.11, 130, 486, 130)
s.glabel("B+1", 486, 130, 180)

# Secondary. The EXT. SPKR. jack is drawn as printed: barrel on the 16 Ohm end,
# tip to the internal speaker, contact to the 8 Ohm tap; nothing on it is
# grounded. The library's transformer has no secondary tap and there is no
# speaker symbol, so the tap and the speaker's hot lead are named nets.
s.sym("JACK_SW", "J5", "1/4 in", 562, 130, lx=3.2, ly=-10.2, mirror="x")
JP = 556.92
s.wire(512.89, 127.46, JP, 127.46)             # 16 Ohm end -> barrel
s.text("16Ω", 515, 124.2, 1.2)
s.wire(JP, 130, 545, 130)                      # contact -> 8 Ohm tap
s.glabel("T2 8Ω TAP", 545, 130, 180)
s.wire(JP, 132.54, 552, 132.54)                # tip -> speaker (socket pin 1)
s.wire(552, 132.54, 552, 142)
s.glabel("SPEAKER", 552, 142, 270)
s.text("EXT. SPKR. (8Ω)", 554, 121, 1.2)

s.wire(512.89, 132.54, 516, 132.54)
s.wire(516, 132.54, 516, 140)
s.gnd(516, 140)
s.text("0Ω", 519, 140, 1.2)

# Global NFB: 16 Ohm end -> R37 10k -> V3A cathode (K3A, y=116)
s.junction(524, 127.46)
s.wire(524, 127.46, 524, 214)
l37, r37 = s.series_h("R", "R37", "10k", 436, 214)
s.wire(524, 214, r37, 214)
s.wire(l37, 214, 316, 214)
s.wire(316, 214, 316, 116)
s.wire(316, 116, 326, 116)
s.caption(
    'Global NFB: R37 10 kOhm from OT208 16 Ohm tap back to V3A cathode (pin 3).',
    350, 222, 1.35,
)

# ============================ POWER SUPPLY ====================================
s.caption(
    'Power supply — PT-108, 5AR4 (mapped to GZ34), STANDBY SW1 in HT centre-tap '
    'return, 40/40/20/20 uF 500 V filter chain.',
    296, 238, 1.45,
)

pt = s.pt("T1", "PT-108", 346, 266, lx=-7.0, ly=-13.4)
s.wire(pt["ht_a"][0], pt["ht_a"][1], 362, pt["ht_a"][1])
s.glabel("HTA", 362, pt["ht_a"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], 362, pt["ht_b"][1])
s.glabel("HTB", 362, pt["ht_b"][1], 0)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], 366.92, pt["ht_ct"][1])
s.sym("SWITCH", "SW1", "SPST", 372, 266, lx=-3.4, ly=6.4)
s.wire(377.08, 266, 384, 266)
s.gnd(384, 266, 0)


# Mains side, as printed: plug -> on-off switch -> node -> fuse -> primary; the
# other plug lead goes straight to the primary. The anti-hum switch is a
# changeover: its arm takes C24 to the switch/fuse node (the position printed)
# or to the straight lead.
YA, YB, YG, XN = 271.08, 260.92, 290.0, 295.08
s.glabel("MAINS A", 254, YA, 180)
sw2l, sw2r = s.switch("SW2", "SPST", 278, YA, lx=-3.4, ly=-6.4)
s.wire(254, YA, sw2l, YA)
f1l, f1r = s.fuse("F1", "3A", 314, YA)
s.wire(sw2r, YA, f1l, YA)
s.wire(f1r, YA, pt["pri2"][0], YA)
s.glabel("MAINS B", 254, YB, 180)
s.wire(254, YB, pt["pri1"][0], YB)
s.gnd(268, YG)
cl, cr = s.series_h("C", "C24", ".05u", 275, YG)
s.wire(268, YG, cl, YG)
s.sym("SWITCH", "SW3", "SPDT", 290, YG, lx=-3.2, ly=-6.0)
s.wire(cr, YG, 284.92, YG)
s.junction(XN, YA)
s.wire(XN, YA, XN, YG)                         # upper contact, made
s.junction(262, YB)
s.wire(262, YB, 262, YG + 8)
s.wire(262, YG + 8, XN, YG + 8)
s.wire(XN, YG + 8, XN, YG + 4)                 # lower contact: an open end

# 5AR4 full-wave rectifier (shifted right for clear gap past R36/G2OUT)
s.glabel("HTA", 426, 244, 90)
s.wire(426, 244, 426, 250.76)
s.diode_tube("V6A", "5AR4", 426, 258.38, lx=-13.6)
s.glabel("HTB", 442, 244, 90)
s.wire(442, 244, 442, 250.76)
s.diode_tube("V6B", "5AR4", 442, 258.38, lx=6.4)
s.wire(426, 266, 426, 276)
s.wire(442, 266, 442, 276)
s.wire(426, 276, 442, 276)
s.junction(434, 276)
s.wire(434, 276, 434, 284)
s.junction(434, 284)
s.sym("C", "C20", "40u 500V", 434, 287.81, lx=2.2, ly=-0.8)
s.gnd(434, 291.62)
s.wire(434, 284, 452, 284)
s.glabel("B+1", 452, 284, 0)

# B+1 -> R38 1k 10W -> B+2 (C21 40u 500V)
l38, r38 = s.series_h("R", "R38", "1k 10W", 409, 284)
s.wire(434, 284, r38, 284)
s.wire(l38, 284, 384, 284)
s.junction(384, 284)
s.sym("C", "C21", "40u 500V", 384, 287.81, lx=2.2, ly=-0.8)
s.gnd(384, 291.62)

# B+2 -> R36 1.5k -> G2OUT (plenty of clearance before V6 at x=426)
s.wire(384, 284, 384, 272)
l36, r36 = s.series_h("R", "R36", "1.5k", 396, 272)
s.wire(384, 272, l36, 272)
s.wire(r36, 272, 404, 272)
s.glabel("G2OUT", 404, 272, 0)

# B+2 -> R39 22k 1W -> B+4 (C22 20u 500V)
l39, r39 = s.series_h("R", "R39", "22k 1W", 364, 284)
s.wire(384, 284, r39, 284)
s.wire(l39, 284, 348, 284)
s.junction(348, 284)
s.sym("C", "C22", "20u 500V", 348, 287.81, lx=2.2, ly=-0.8)
s.gnd(348, 291.62)
s.wire(340, 284, 348, 284)
s.glabel("B+4", 340, 284, 180)

# B+2 -> R40 22k 1W -> B+3 (C23 20u 500V)
s.junction(376, 284)
s.wire(376, 284, 376, 298)
l40, r40 = s.series_h("R", "R40", "22k 1W", 364, 298)
s.wire(376, 298, r40, 298)
s.wire(l40, 298, 348, 298)
s.junction(348, 298)
s.sym("C", "C23", "20u 500V", 348, 301.81, lx=2.2, ly=-0.8)
s.gnd(348, 305.62)
s.wire(340, 298, 348, 298)
s.glabel("B+3", 340, 298, 180)

# ============================ HEATER HUM BALANCE ==============================
s.caption(
    '6.3 V heater supply: VR7 hum balance, its wiper on the V4/V5 cathodes (circled K), '
    'and the #1847 pilot lamp.',
    466, 256, 1.3,
)
s.glabel("HTR A", 482, 272, 180)
s.wire(482, 272, 494.19, 272)
s.sym("POT", "VR7", "100", 498, 272, rot=270, label_rot=0, lx=-4.0, ly=-7.4)
s.wire(501.81, 272, 514, 272)
s.glabel("HTR B", 514, 272, 0)
s.wire(498, 277.08, 498, 284)
s.glabel("KOUT", 498, 284, 270)

s.glabel("HTR A", 536, 272, 90)
s.wire(536, 272, 536, 273.92)
s.lamp("PL1", "#1847", 536, 279)
s.wire(536, 284.08, 536, 286)
s.glabel("HTR B", 536, 286, 270)

s.write(OUT)
print(f"wrote {OUT}")
