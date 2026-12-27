#!/usr/bin/env python3
"""Generate amps/b15nf/schematic.kicad_sch from the stage-template library.

Values per the official Ampeg factory schematic titled "MODEL NOS B-12-NF &
B-15-NF" (U.S. Patent 3183305, manual page -58-) — see amps/b15nf/meta.yaml.

Redrawn from circuit facts — never a trace of a factory drawing.

Key topology notes, with some comparisons to B-15N rev. C:
- No ULTRA HI / ULTRA LO switches and no input/volume bright caps.
- Channel 1 has two input jacks (J1 unswitched, J2 switching with 100 kOhm shunt
  RJ1 to ground), each feeding V1 pin 4 via 120 kOhm over a 5.6 MOhm leak.
- Channel 2 has one switching jack (J3, contact to ground) straight to V2 pin 4 over
  a 2.2 MOhm leak.
- Both stage couplers are .022u (vs .1u/.01u on B-15N rev. C).
- Both passive tone boards add a 270 kOhm shunt from the Bass wiper node to
  ground. The 120 kOhm link meets the Treble wiper, and the 270 kOhm mixing
  resistor leaves from that same node; the Treble top lug takes only the 470 pF.
- V3 cathodes are stacked: pin 3 (2.4 V) -> RK3B 220 -> pin 6 (2.2 V) -> RK3A
  1k (bypassed by CK3A 25u 25V) -> interlock (F) = ground via speaker plug.
  B-15N rev. C has the same stack, with its 1k straight to ground.
- Global NFB RNFB 10k returns from OT-214 16 Ohm green tap to V3 pin 3 cathode
  (NOT pin 1 grid), as on B-15N rev. C.
- Output plates annotated 430 V, screens 425 V (middle digit clogged), bias
  line -50 V (first digit unclear). No secondary load resistor.
- Negative-bias supply: 10D6 silicon diode, 100k 2W, 56k, 47k, single 100u 100V
  capacitor (+ to ground). VR7 100 Ohm hum control wiper connects to -50V.
- EXT. SPKR. jack J5: barrel on the 16 Ohm end, tip to the internal speaker,
  contact to the 8 Ohm tap; nothing on it is grounded.
- Mains side: plug -> ON-OFF SW2 -> 3 A fuse F1 -> primary; GROUND SW. SW3
  takes CM1 .05u 1000V to the switch/fuse node or to the other plug lead.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "b15nf" / "schematic.kicad_sch"
s = Sch()

MIX = 266          # channel mixing bus / V3B grid column


def tone_board_and_mix(Y, R):
    """Passive Bass/Treble network + 270k mixing resistor."""
    TEE2 = Y - 24
    TL = Y - 8
    W = Y - 4.19
    BL = Y - 0.38
    OUTL = Y + 14

    l, r = s.series_h("C", R["Cc2"], ".022u", 174, TEE2)
    s.wire(158, TEE2, l, TEE2)
    s.wire(r, TEE2, 190, TEE2)
    s.junction(190, TEE2)
    s.wire(190, TEE2, 238, TEE2)

    # Bass leg
    s.sym("R", R["Rt1"], "220k", 190, TEE2 + 3.81, lx=2.4, ly=-0.8)
    s.wire(190, TEE2 + 7.62, 190, TL)
    s.junction(190, TL)
    s.sym("POT", R["Bas"], "1M", 190, W, lx=-11.2, ly=6.2)
    s.junction(190, BL)
    l, r = s.series_h("C", R["Ct1"], ".001u", 204, TL)
    s.wire(190, TL, l, TL)
    s.wire(r, TL, 214, TL)
    l, r = s.series_h("C", R["Ct2"], ".01u", 204, BL)
    s.wire(190, BL, l, BL)
    s.wire(r, BL, 214, BL)
    s.wire(214, TL, 214, BL)
    s.junction(214, W)
    s.wire(195.08, W, 214, W)
    # 270k shunt to ground from Bass wiper node (unique to B-15NF)
    s.sym("R", R["Rt3"], "270k", 214, Y + 5.81, lx=2.4, ly=-0.8)
    s.wire(214, W, 214, Y + 2.0)
    s.gnd(214, Y + 9.62)
    # 22k foot to ground
    s.wire(190, BL, 190, Y + 2.0)
    s.sym("R", R["Rt2"], "22k", 190, Y + 5.81, lx=-9.0, ly=-0.8)
    s.gnd(190, Y + 9.62)

    # Treble leg
    s.sym("C", R["Ct3"], "470p", 238, TEE2 + 3.81, lx=2.4, ly=-0.8)
    s.wire(238, TEE2 + 7.62, 238, TL)
    s.sym("POT", R["Tre"], "1M", 238, W, mirror="y", lx=4.2, ly=6.2)
    l, r = s.series_h("R", R["Rlk"], "120k", 224, W)
    s.wire(214, W, l, W)
    s.wire(r, W, 232.92, W)
    # Foot capacitor to ground
    s.wire(238, BL, 238, Y + 2.0)
    s.sym("C", R["Ct4"], ".0047u", 238, Y + 5.81, lx=2.4, ly=-0.8)
    s.gnd(238, Y + 9.62)

    # Mixing resistor leaves from the Treble wiper / 120k node, passing under
    # the pot's foot
    s.junction(230, W)
    s.wire(230, W, 230, OUTL)
    l, r = s.series_h("R", R["Rmx"], "270k", 257, OUTL)
    s.wire(230, OUTL, l, OUTL)
    s.wire(r, OUTL, MIX, OUTL)


def channel_common(Y, R):
    """Shared stages from V*A grid onward through volume, V*B, tone board, and mix."""
    TEE1 = Y - 14
    TEE2 = Y - 24
    GY = Y - 10.19

    # First stage: 470k plate load, 5.6k unbypassed cathode
    ta = s.triode(R["Va"], "6SL7", 72, Y)
    s.wire(54, Y, ta["g"][0], Y)  # short lead before grid
    s.wire(72, ta["p"][1], 72, TEE1)
    s.junction(72, TEE1)
    s.sym("R", R["Rla"], "470k", 72, TEE1 - 3.81)
    s.wire(72, TEE1 - 7.62, 72, TEE1 - 10.16)
    s.glabel("BP3", 72, TEE1 - 10.16, 90)
    s.wire(72, ta["k"][1], 72, Y + 11)
    s.sym("R", R["Rka"], "5.6k", 72, Y + 14.81)
    s.gnd(72, Y + 18.62)

    # Coupler .022u straight into 1M volume pot (no ULTRA switches)
    l, r = s.series_h("C", R["Cc1"], ".022u", 92, TEE1)
    s.wire(72, TEE1, l, TEE1)
    s.wire(r, TEE1, 114, TEE1)
    s.sym("POT", R["Vol"], "1M", 114, TEE1 + 3.81, lx=-10.2, ly=2.4)
    s.gnd(114, TEE1 + 7.62)

    # Second stage: 220k plate load, 2.2k unbypassed cathode
    tb = s.triode(R["Vb"], "6SL7", 158, GY)
    s.wire(119.08, GY, tb["g"][0], GY)
    s.wire(158, tb["p"][1], 158, TEE2)
    s.junction(158, TEE2)
    s.sym("R", R["Rlb"], "220k", 158, TEE2 - 3.81)
    s.wire(158, TEE2 - 7.62, 158, TEE2 - 10.16)
    s.glabel("BP3", 158, TEE2 - 10.16, 90)
    s.wire(158, tb["k"][1], 158, Y + 1)
    s.sym("R", R["Rkb"], "2.2k", 158, Y + 4.81)
    s.gnd(158, Y + 8.62)

    tone_board_and_mix(Y, R)


Y1, Y2 = 66, 148

# ============================ NOTES ==================================
s.note(
    "One factory drawing covers the B-12NF and B-15NF. It letters only V1–V6, PT-108 and OT-214; "
    "the other designators are ours. Readings were taken with a 20,000 Ω/volt meter and no signal."
)
s.note(
    "Rails: BP1 = 5AR4 cathode, CF1, OT-214 centre tap (no figure printed there; 430 V is printed at the plates) · "
    "BP2 = screen node after RD1 · BP3 = preamp rail (RD2) · BP4 = driver rail (RD3)."
)
s.note(
    "Unclear on the scan: the first digit of the bias voltage (read as −50 V), the middle digit of the "
    "screen voltage (read as 425 V) and the middle digit of RP2 (read as 510k)."
)
s.note(
    "EXT. SPKR.: with nothing plugged in, the contact feeds the internal 8 Ω speaker (socket pin 1 to pin 4) "
    "from the 8 Ω tap. A plug opens it and puts the external speaker in series with the internal one across "
    "the 16 Ω winding."
)
s.note(
    "Speaker-plug interlock (F): the secondary's black lead and RK3A reach ground only through a link between "
    "pins 2 and 3 inside the 4-pin speaker plug. It is drawn here with the plug in."
)
s.note(
    "SW3 is a changeover, printed with its arm between the two contacts; it is drawn here on the upper one. "
    "Not drawn: the 5 V and 6.3 V windings and the heaters of V1–V6 (V1–V5 in parallel on HTR A / HTR B)."
)

# ============================ CHANNEL 1 ==============================
s.caption(
    "Channel 1 — two jacks (120 kΩ each; J2 shunts 100 kΩ when unplugged), 5.6 MΩ leak, "
    "no ULTRA switches, .022 µF couplers",
    10, Y1 - 44, 1.5,
)
j1 = s.jack("J1", "1/4 in", 14, Y1 - 5.46, mirror=True, lx=1.4, ly=-10.0)
j2 = s.jack_sw("J2", "1/4 in", 14, Y1 + 8.54, mirror=True, lx=1.4, ly=7.6)
s.text("CH1 IN 1", -4, Y1 - 4.8, 1.25)
s.text("CH1 IN 2", -4, Y1 + 9.2, 1.25)
s.wire(j1["sleeve"][0], j1["sleeve"][1], 24, j1["sleeve"][1])
s.gnd(24, j1["sleeve"][1], 0)
s.wire(j2["sleeve"][0], j2["sleeve"][1], 24, j2["sleeve"][1])
s.gnd(24, j2["sleeve"][1], 0)
s.wire(j2["norm"][0], j2["norm"][1], 30, j2["norm"][1])
s.sym("R", "RJ1", "100k", 30, j2["norm"][1] + 3.81, lx=2.4, ly=-0.8)
s.gnd(30, j2["norm"][1] + 7.62)
l, r = s.series_h("R", "RIN1", "120k", 38, Y1 - 8)
s.wire(j1["tip"][0], Y1 - 8, l, Y1 - 8)
s.wire(r, Y1 - 8, 54, Y1 - 8)
l, r = s.series_h("R", "RIN2", "120k", 38, Y1 + 6)
s.wire(j2["tip"][0], Y1 + 6, l, Y1 + 6)
s.wire(r, Y1 + 6, 54, Y1 + 6)
s.wire(54, Y1 - 8, 54, Y1 + 6)
s.junction(54, Y1)
s.junction(54, Y1 + 6)
s.sym("R", "RG1A", "5.6M", 54, Y1 + 9.81, lx=2.4, ly=-0.8)
s.gnd(54, Y1 + 13.62)

CH1 = dict(
    Va="V1A", Rla="RL1A", Rka="RK1A", Cc1="CC1A", Vol="VR1",
    Vb="V1B", Rlb="RL1B", Rkb="RK1B", Cc2="CC1B",
    Rt1="RTA1", Bas="VR2", Ct1="CTA1", Ct2="CTA2", Rt2="RTA2",
    Rt3="RTA3", Rlk="RTA4", Ct3="CTA3", Tre="VR3", Ct4="CTA4",
    Rmx="RM1",
)
channel_common(Y1, CH1)

# ============================ CHANNEL 2 ==============================
s.caption(
    "Channel 2 — single jack direct to grid, its contact to ground, 2.2 MΩ leak; otherwise identical to Channel 1",
    10, Y2 - 44, 1.5,
)
j3 = s.jack_sw("J3", "1/4 in", 14, Y2 + 2.54, mirror=True, lx=1.4, ly=-10.0)
s.text("CH2 IN", -2, Y2 + 3.2, 1.25)
s.wire(j3["sleeve"][0], j3["sleeve"][1], 24, j3["sleeve"][1])
s.wire(j3["norm"][0], j3["norm"][1], 24, j3["norm"][1])
s.wire(24, j3["norm"][1], 24, j3["sleeve"][1])
s.gnd(24, j3["sleeve"][1])
s.wire(j3["tip"][0], Y2, 54, Y2)
s.junction(54, Y2)
s.sym("R", "RG2A", "2.2M", 54, Y2 + 3.81, lx=2.4, ly=-0.8)
s.gnd(54, Y2 + 7.62)

CH2 = dict(
    Va="V2A", Rla="RL2A", Rka="RK2A", Cc1="CC2A", Vol="VR4",
    Vb="V2B", Rlb="RL2B", Rkb="RK2B", Cc2="CC2B",
    Rt1="RTB1", Bas="VR5", Ct1="CTB1", Ct2="CTB2", Rt2="RTB2",
    Rt3="RTB3", Rlk="RTB4", Ct3="CTB3", Tre="VR6", Ct4="CTB4",
    Rmx="RM2",
)
channel_common(Y2, CH2)

# ============================ MIXING BUS =============================
s.wire(MIX, Y1 + 14, MIX, 184)
s.junction(MIX, Y2 + 14)
s.junction(MIX, 120)
s.wire(MIX, 184, 316, 184)

# EXT. AMP. jack J4 (unswitched output tap on the mixing bus)
j4 = s.jack("J4", "1/4 in", 292, 122.54, lx=3.2, ly=-8.4)
s.text("EXT. AMP.", 286, 111.5, 1.25)
s.wire(MIX, 120, j4["tip"][0], 120)
s.wire(j4["sleeve"][0], j4["sleeve"][1], 282, j4["sleeve"][1])
s.wire(282, j4["sleeve"][1], 282, 129)
s.gnd(282, 129)

# ============================ DRIVER + PARAPHASE =====================
s.caption(
    "Driver & floating paraphase (V3) — stacked cathodes: pin 3 (2.4 V) → 220 Ω → pin 6 (2.2 V) → 1 kΩ to F",
    274, 42, 1.45,
)

# V3A — inverted half (pins 4/5/6)
v3a = s.triode("V3A", "6SL7", 332, 96)
s.wire(286, 96, v3a["g"][0], 96)  # short lead before grid
s.junction(302, 96)
s.sym("R", "RG3A", "470k", 302, 99.81, lx=-9.8, ly=-0.8)
s.gnd(302, 103.62)
s.wire(332, v3a["p"][1], 332, 82)
s.junction(332, 82)
s.sym("R", "RL3A", "120k", 332, 78.19)
s.wire(332, 74.38, 332, 70)
s.glabel("BP4", 332, 70, 90)
# V3A cathode (pin 6) -> RK3A 1k to ground (interlock F) || CK3A 25u 25V to ground
s.wire(332, v3a["k"][1], 332, 118)
s.junction(332, 118)
s.sym("R", "RK3A", "1k", 332, 121.81, lx=-7.4, ly=-0.8)
s.wire(332, 125.62, 332, 127)
s.glabel("F", 332, 127, 270)
s.wire(332, 118, 344, 118)
s.sym("C", "CK3A", "25u 25V", 344, 121.81, lx=2.4, ly=-0.8)
s.gnd(344, 125.62)

# V3B — driver half (pins 1/2/3), grid on mixing bus
v3b = s.triode("V3B", "6SL7", 332, 184)
s.wire(316, 184, v3b["g"][0], 184)  # short lead before grid
s.wire(332, v3b["p"][1], 332, 170)
s.junction(332, 170)
s.sym("R", "RL3B", "120k", 332, 166.19)
s.wire(332, 162.38, 332, 158)
s.glabel("BP4", 332, 158, 90)

# Stacked cathode: V3B pin 3 -> RK3B 220 -> V3A pin 6 (K3A node at (332, 118))
s.wire(332, v3b["k"][1], 332, 198)
s.junction(332, 198)
s.wire(332, 198, 314, 198)
s.wire(314, 198, 314, 146)
s.sym("R", "RK3B", "220", 314, 142.19, lx=-8.6, ly=-0.8)
s.wire(314, 138.38, 314, 114)
s.wire(314, 114, 332, 114)
s.junction(332, 114)

# Paraphase divider across V3 plates
s.wire(332, 82, 360, 82)
s.junction(360, 82)
s.sym("R", "RP2", "510k", 360, 85.81, lx=2.4, ly=-0.8)
s.wire(360, 89.62, 360, 126)
s.junction(360, 126)
s.sym("R", "RP1", "470k", 360, 129.81, lx=2.4, ly=-0.8)
s.wire(360, 133.62, 360, 170)
s.wire(360, 170, 332, 170)
s.junction(360, 170)
s.wire(360, 126, 374, 126)
s.wire(374, 126, 374, 60)
l, r = s.series_h("C", "CP1", ".022u", 332, 60)
s.wire(374, 60, r, 60)
s.wire(l, 60, 286, 60)
s.wire(286, 60, 286, 96)

# ============================ OUTPUT STAGE ===========================
s.caption(
    "Fixed-bias 6L6GC push-pull output — plates printed 430 V",
    392, 42, 1.45,
)

v4 = s.pentode("V4", "6L6GC", 442, 96)
v5 = s.pentode("V5", "6L6GC", 442, 184)

# V3A plate -> CC4 -> V4 grid
s.wire(360, 82, 392, 82)
s.wire(392, 82, 392, 96)
l, r = s.series_h("C", "CC4", ".022u", 404, 96)
s.wire(392, 96, l, 96)
s.wire(r, 96, 414, 96)
s.junction(414, 96)
s.sym("R", "RG4", "270k", 414, 99.81, lx=2.4, ly=-0.8)
s.wire(414, 103.62, 414, 108)
s.glabel("-50V", 414, 108, 270)
l, r = s.series_h("R", "RS4", "1k", 424, 96)
s.wire(414, 96, l, 96)
s.wire(r, 96, v4["g1"][0], 96)

# V3B plate -> CC3 -> V5 grid
s.wire(360, 170, 392, 170)
s.wire(392, 170, 392, 184)
l, r = s.series_h("C", "CC3", ".022u", 404, 184)
s.wire(392, 184, l, 184)
s.wire(r, 184, 414, 184)
s.junction(414, 184)
s.sym("R", "RG5", "270k", 414, 180.19)
s.wire(414, 176.38, 414, 172)
s.glabel("-50V", 414, 172, 90)
l, r = s.series_h("R", "RS5", "1k", 424, 184)
s.wire(414, 184, l, 184)
s.wire(r, 184, v5["g1"][0], 184)

s.wire(v4["g2"][0], v4["g2"][1], 464, v4["g2"][1])
s.glabel("BP2", 464, v4["g2"][1], 0)
s.wire(v5["g2"][0], v5["g2"][1], 464, v5["g2"][1])
s.glabel("BP2", 464, v5["g2"][1], 0)
s.wire(442, v4["k"][1], 442, 108)
s.gnd(442, 108)
s.wire(442, v5["k"][1], 442, 200)
s.gnd(442, 200)

# OT-214, EXT. SPKR. jack J5, and NFB back to V3B cathode (pin 3)
s.sym("OT_PP", "T2", "OT-214", 510, 140, lx=-6.35, ly=-13.6)
s.wire(442, v4["p"][1], 442, 72)
s.wire(442, 72, 482, 72)
s.wire(482, 72, 482, 134.92)
s.wire(482, 134.92, 501.11, 134.92)
s.text("BRN.", 468, 70, 1.2)
s.wire(442, v5["p"][1], 442, 166)
s.wire(442, 166, 474, 166)
s.wire(474, 166, 474, 145.08)
s.wire(474, 145.08, 501.11, 145.08)
s.text("BLU.", 460, 164, 1.2)
s.wire(501.11, 140, 490, 140)
s.glabel("BP1", 490, 140, 180)

# Secondary. The EXT. SPKR. jack is drawn as printed: barrel on the 16 Ohm end,
# tip to the internal speaker, contact to the 8 Ohm tap; nothing on it is
# grounded. The library's transformer has no secondary tap and there is no
# speaker symbol, so the tap and the speaker's hot lead are named nets.
s.sym("JACK_SW", "J5", "1/4 in", 568, 140, lx=3.2, ly=-10.2, mirror="x")
JP = 562.92
s.wire(518.89, 137.46, JP, 137.46)             # 16 Ohm end -> barrel
s.wire(JP, 140, 551, 140)                      # contact -> 8 Ohm tap
s.glabel("T2 8Ω TAP", 551, 140, 180)
s.wire(JP, 142.54, 558, 142.54)                # tip -> speaker (socket pin 1)
s.wire(558, 142.54, 558, 152)
s.glabel("SPEAKER", 558, 152, 270)
s.text("EXT. SPKR.", 560, 127.5, 1.25)
s.text("GRN. 16 Ω", 520, 134.4, 1.2)

# Black common -> F, and F -> ground through the speaker plug's 2-3 link
s.wire(518.89, 142.54, 518.89, 156)
s.wire(518.89, 156, 526, 156)
s.wire(518.89, 156, 510, 156)
s.junction(518.89, 156)
s.glabel("F", 510, 156, 180)
s.wire(526, 156, 526, 160)
s.gnd(526, 160)
s.text("BLK.", 512, 148, 1.2)
s.text("plug link 2–3", 498, 162, 1.1)

# Global NFB: 10k from OT green 16 Ohm tap -> V3B cathode (pin 3, K3B)
# Tapped at x=532, clear of T2.5's ground wire ending at x=526.
s.junction(532, 137.46)
s.wire(532, 137.46, 532, 214)
l, r = s.series_h("R", "RNFB", "10k", 442, 214)
s.wire(532, 214, r, 214)
s.wire(l, 214, 332, 214)
s.wire(332, 214, 332, 198)
s.caption(
    "Global NFB: 10 kΩ from OT-214 green 16 Ω end to V3B cathode (pin 3, stacked over 220 Ω)",
    368, 222, 1.35,
)

# ============================ POWER SUPPLY ===========================
s.caption(
    "Power supply — PT-108, 5AR4 (GZ34 model), STANDBY SW1 in HT centre tap, 30 µF + 3×40 µF filters",
    296, 240, 1.45,
)
pt = s.pt("T1", "PT-108", 352, 266, lx=-7.0, ly=-13.4)
s.wire(pt["ht_a"][0], pt["ht_a"][1], 368, pt["ht_a"][1])
s.glabel("HTA", 368, pt["ht_a"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], 368, pt["ht_b"][1])
s.glabel("HTB", 368, pt["ht_b"][1], 0)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], 372.92, pt["ht_ct"][1])
s.sym("SWITCH", "SW1", "SPST", 378, 266, lx=-3.6, ly=6.4)
s.wire(383.08, 266, 390, 266)
s.gnd(390, 266, 0)

s.glabel("HTA", 408, 244, 90)
s.wire(408, 244, 408, 250.76)
s.diode_tube("V6A", "5AR4", 408, 258.38, lx=-13.6)
s.glabel("HTB", 424, 244, 90)
s.wire(424, 244, 424, 250.76)
s.diode_tube("V6B", "5AR4", 424, 258.38, lx=6.4)
s.wire(408, 266, 408, 276)
s.wire(424, 266, 424, 276)
s.wire(408, 276, 424, 276)
s.junction(416, 276)
s.wire(416, 276, 416, 284)
s.junction(416, 284)
s.sym("C", "CF1", "30u 600V", 416, 287.81, lx=2.4, ly=-0.8)
s.gnd(416, 291.62)
s.wire(416, 284, 434, 284)
s.glabel("BP1", 434, 284, 0)

l, r = s.series_h("R", "RD1", "1k 10W", 400, 284)
s.wire(416, 284, r, 284)
s.wire(l, 284, 382, 284)
s.junction(382, 284)
s.sym("C", "CF2", "40u 500V", 382, 287.81, lx=2.4, ly=-0.8)
s.gnd(382, 291.62)
s.wire(382, 278, 382, 284)
s.glabel("BP2", 382, 278, 90)

l, r = s.series_h("R", "RD2", "22k 1W", 362, 284)
s.wire(382, 284, r, 284)
s.wire(l, 284, 346, 284)
s.junction(346, 284)
s.sym("C", "CF3", "40u 500V", 346, 287.81, lx=2.4, ly=-0.8)
s.gnd(346, 291.62)
s.wire(338, 284, 346, 284)
s.glabel("BP3", 338, 284, 180)

l, r = s.series_h("R", "RD3", "22k 1W", 362, 298)
s.junction(374, 284)
s.wire(374, 284, 374, 298)
s.wire(374, 298, r, 298)
s.wire(l, 298, 346, 298)
s.junction(346, 298)
s.sym("C", "CF4", "40u 500V", 346, 301.81, lx=2.4, ly=-0.8)
s.gnd(346, 305.62)
s.wire(338, 298, 346, 298)
s.glabel("BP4", 338, 298, 180)

# ============================ BIAS SUPPLY ============================
s.caption(
    "Fixed negative-bias supply — 10D6 diode off HTA (5AR4 pin 4); CB1 + to ground",
    454, 240, 1.35,
)
s.glabel("HTA", 458, 250.76, 180)
l, r = s.series_h("R", "RB1", "100k 2W", 476, 250.76)
s.wire(458, 250.76, l, 250.76)
s.wire(r, 250.76, 498, 250.76)
s.junction(498, 250.76)
s.sym("R", "RB2", "56k", 498, 254.57, lx=2.4, ly=-0.8)
s.gnd(498, 258.38)
s.wire(498, 250.76, 514, 250.76)
s.sym("DIODE_SS", "D1", "10D6", 522, 250.76, rot=180, label_rot=0, lx=-4.0, ly=-6.4)
s.wire(514, 250.76, 516.92, 250.76)
s.wire(527.08, 250.76, 536, 250.76)
s.wire(536, 250.76, 536, 272)
s.wire(536, 272, 502, 272)
s.junction(502, 272)
s.sym("R", "RB3", "47k", 502, 275.81, lx=2.4, ly=-0.8)
s.gnd(502, 279.62)
s.wire(502, 272, 480, 272)
s.junction(480, 272)
s.sym("C", "CB1", "100u 100V", 480, 275.81, lx=-13.8, ly=-0.8)
s.gnd(480, 279.62)
s.wire(468, 272, 480, 272)
s.glabel("-50V", 468, 272, 180)

# ============================ HEATER HUM BALANCE =====================
s.caption(
    "6.3 V heater supply: HUM CONTROL, its wiper on the bias line, and the two #47 pilot lamps",
    450, 290, 1.25,
)
s.glabel("HTR A", 470, 298, 180)
s.wire(470, 298, 484.19, 298)
s.sym("POT", "VR7", "100", 488, 298, rot=270, label_rot=0, lx=-4.0, ly=-7.2)
s.wire(491.81, 298, 506, 298)
s.glabel("HTR B", 506, 298, 0)
s.wire(488, 303.08, 488, 306)
s.glabel("-50V", 488, 306, 270)

for i, x in enumerate((530, 546), 1):
    s.glabel("HTR A", x, 298, 90)
    s.wire(x, 298, x, 299.92)
    s.lamp(f"PL{i}", "#47", x, 305)
    s.wire(x, 310.08, x, 312)
    s.glabel("HTR B", x, 312, 270)

# ============================ MAINS SIDE =============================
# As printed: plug -> on-off switch -> node -> fuse -> primary; the other plug
# lead goes straight to the primary. The ground switch is a changeover between
# the switch/fuse node and that straight lead; the page prints its arm between.
YA, YB, YG, XN = 271.08, 260.92, 290.0, 301.08
s.glabel("MAINS A", 260, YA, 180)
sw2l, sw2r = s.switch("SW2", "SPST", 284, YA, lx=-3.4, ly=-6.4)
s.wire(260, YA, sw2l, YA)
f1l, f1r = s.fuse("F1", "3A", 320, YA)
s.wire(sw2r, YA, f1l, YA)
s.wire(f1r, YA, pt["pri2"][0], YA)
s.glabel("MAINS B", 260, YB, 180)
s.wire(260, YB, pt["pri1"][0], YB)
s.gnd(274, YG)
cl, cr = s.series_h("C", "CM1", ".05u 1000V", 281, YG)
s.wire(274, YG, cl, YG)
s.sym("SWITCH", "SW3", "SPDT", 296, YG, lx=-3.2, ly=-6.0)
s.wire(cr, YG, 290.92, YG)
s.junction(XN, YA)
s.wire(XN, YA, XN, YG)                         # upper contact, drawn made
s.junction(268, YB)
s.wire(268, YB, 268, YG + 8)
s.wire(268, YG + 8, XN, YG + 8)
s.wire(XN, YG + 8, XN, YG + 4)                 # lower contact: an open end

s.write(OUT)
print(f"wrote {OUT}")
