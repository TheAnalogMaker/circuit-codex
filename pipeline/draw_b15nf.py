#!/usr/bin/env python3
"""Generate amps/b15nf/schematic.kicad_sch from the stage-template library.

Values per the official Ampeg factory schematic titled "MODEL NOS B-12-NF &
B-15-NF" (U.S. Patent 3183305, manual page -58-) — see amps/b15nf/meta.yaml.

Redrawn from circuit facts — never a trace of a factory drawing.

Key topology notes (and differences from B-15N rev. C):
- No ULTRA HI / ULTRA LO switches and no input/volume bright caps.
- Channel 1 has two input jacks (J1 unswitched, J2 switching with 100 kOhm shunt
  RJ1 to ground), each feeding V1 pin 4 via 120 kOhm over a 5.6 MOhm leak.
- Channel 2 has one switching jack (J3, NC to ground) straight to V2 pin 4 over
  a 2.2 MOhm leak.
- Both stage couplers are .022u (vs .1u/.01u on B-15N rev. C).
- Both passive tone boards add a 270 kOhm shunt from the Bass wiper node to
  ground, and strap the Treble wiper straight to the Treble top lug where the
  270 kOhm mixing resistor leaves.
- V3 cathodes are stacked: pin 3 (2.4 V) -> RK3B 220 -> pin 6 (2.2 V) -> RK3A
  1k (bypassed by CK3A 25u 25V) -> interlock (F) = ground via speaker plug.
- Global NFB RNFB 10k returns from OT-214 16 Ohm green tap to V3 pin 3 cathode
  (NOT pin 1 grid).
- Output plates annotated 430 V, screens 425 V, bias line -50 V. No 250 Ohm
  secondary load resistor.
- Negative-bias supply: 10D6 silicon diode, 100k 2W, 56k, 47k, single 100u 100V
  capacitor (+ to ground). VR7 100 Ohm hum control wiper connects to -50V.
- Mains side: 117 V AC, 3 A fuse (note), ON-OFF SW2, SPDT GROUND SW. SW3 with
  CM1 .05u 1000V to chassis ground.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "b15nf" / "schematic.kicad_sch"
s = Sch()

MIX = 266          # channel mixing bus / V3B grid column


def tone_board_and_mix(Y, R):
    """Passive Bass/Treble P.E.C. board + 270k mixing resistor."""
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

    # Treble leg — wiper strapped straight to top lug
    s.sym("C", R["Ct3"], "470p", 238, TEE2 + 3.81, lx=2.4, ly=-0.8)
    s.wire(238, TEE2 + 7.62, 238, TL)
    s.junction(238, TL)
    s.sym("POT", R["Tre"], "1M", 238, W, mirror="y", lx=4.2, ly=6.2)
    l, r = s.series_h("R", R["Rlk"], "120k", 224, W)
    s.wire(214, W, l, W)
    s.wire(r, W, 232.92, W)
    # Strap Treble wiper straight up to Treble top lug
    s.wire(232.92, W, 230, W)
    s.wire(230, W, 230, TL)
    s.wire(230, TL, 238, TL)
    # Foot capacitor to ground
    s.wire(238, BL, 238, Y + 2.0)
    s.sym("C", R["Ct4"], ".0047u", 238, Y + 5.81, lx=2.4, ly=-0.8)
    s.gnd(238, Y + 9.62)

    # Mixing resistor leaves from Treble top/wiper node
    s.wire(238, TL, 248, TL)
    s.wire(248, TL, 248, OUTL)
    l, r = s.series_h("R", R["Rmx"], "270k", 257, OUTL)
    s.wire(248, OUTL, l, OUTL)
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
    "Rails: BP1 = 5AR4 cathode / CF1 30 µF reservoir / OT-214 centre tap / 6L6GC plates (430 V) · "
    "BP2 = screen node after RD1 1 kΩ 10 W (425 V) · BP3 = preamp rail (RD2 22 kΩ 1 W) · "
    "BP4 = driver rail (RD3 22 kΩ 1 W). Bias line: −50 V."
)
s.note(
    "Model mapping: 5AR4 rectifier is mapped to the site's GZ34 model (same 5DA basing). "
    "6SL7GT 8BD pin convention: unit A = pins 4/5/6, unit B = pins 1/2/3. "
    "Sheet notes: \"Voltage reading with 20,000 Ω/volt meter.\" and "
    "\"D.C. VOLTAGE READINGS WITH NO SIGNAL INSERTED.\""
)
s.note(
    "Speaker-plug interlock (F): OT-214 black common and RK3A (1 kΩ from V3 pin 6) both meet "
    "at the circled (F) node, wired to pin 2 (red) of the 4-pin speaker socket. The mating plug "
    "jumpers pin 2 to pin 3 (white, chassis ground). EXT. SPKR. jack J5 puts the 16 Ω green tap "
    "on its tip and breaks the 8 Ω yellow feed to the internal 8 Ω speaker."
)
s.note(
    "Mains & heater annotations: 117 V AC plug and 3 A fuse feed ON-OFF switch SW2 and PT-108 "
    "primary; SPDT GROUND SW. SW3 feeds CM1 (.05 µF 1000 V) to chassis ground. The 6.3 V winding "
    "powers V1–V5 heaters and two #47 pilot lamps (P.L.) in parallel, referenced to −50 V via "
    "the VR7 100 Ω HUM CONTROL wiper."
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
    "Channel 2 — single jack direct to grid, 2.2 MΩ leak; otherwise identical to Channel 1",
    10, Y2 - 44, 1.5,
)
j3 = s.jack("J3", "1/4 in", 14, Y2 + 2.54, mirror=True, lx=1.4, ly=-10.0)
s.text("CH2 IN", -2, Y2 + 3.2, 1.25)
s.text("(shunts to GND when unplugged)", -2, Y2 + 12.6, 1.05)
s.wire(j3["sleeve"][0], j3["sleeve"][1], 24, j3["sleeve"][1])
s.gnd(24, j3["sleeve"][1], 0)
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
    "Driver & floating paraphase (V3) — stacked cathodes: pin 3 (2.4 V) → 220 Ω → pin 6 (2.2 V) → 1 kΩ to (F)/GND",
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
s.gnd(332, 125.62)
s.wire(332, 118, 344, 118)
s.sym("C", "CK3A", "25u 25V", 344, 121.81, lx=2.4, ly=-0.8)
s.gnd(344, 125.62)
s.text("(F)", 324, 125.6, 1.3)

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
    "Fixed-bias 6L6GC push-pull output — 430 V plates, 425 V screens, −50 V bias",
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

# Secondary: green 16 Ohm tap -> J5 tip + RNFB 10k; black common -> (F) / ground
s.wire(518.89, 137.46, 560.92, 137.46)
j5 = s.jack_sw("J5", "1/4 in", 566, 140, lx=3.2, ly=-10.0)
s.text("EXT. SPKR.", 560, 127.5, 1.25)
s.wire(j5["norm"][0], j5["norm"][1], 550, j5["norm"][1])
s.glabel("SPKR 8", 550, j5["norm"][1], 180)
s.wire(j5["sleeve"][0], j5["sleeve"][1], 556, j5["sleeve"][1])
s.gnd(556, j5["sleeve"][1], 0)
s.wire(518.89, 142.54, 518.89, 156)
s.wire(518.89, 156, 526, 156)
s.gnd(526, 156, 0)
s.text("GRN. 16 Ω", 522, 134.4, 1.2)
s.text("BLK. (F)", 518, 162, 1.2)

# Global NFB: 10k from OT green 16 Ohm tap -> V3B cathode (pin 3, K3B)
# Tapped at x=540, clear of T2.5's ground wire ending at x=526.
s.junction(540, 137.46)
s.wire(540, 137.46, 540, 214)
l, r = s.series_h("R", "RNFB", "10k", 442, 214)
s.wire(540, 214, r, 214)
s.wire(l, 214, 332, 214)
s.wire(332, 214, 332, 198)
s.caption(
    "Global NFB: 10 kΩ from OT-214 green 16 Ω tap to V3B cathode (pin 3, stacked over 220 Ω)",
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
    "6.3 V HUM CONTROL — wiper tied to −50 V bias line (two #47 P.L. lamps on 6.3 V)",
    450, 290, 1.25,
)
s.glabel("HTR A", 470, 298, 180)
s.wire(470, 298, 484.19, 298)
s.sym("POT", "VR7", "100", 488, 298, rot=270, label_rot=0, lx=-4.0, ly=-7.2)
s.wire(491.81, 298, 506, 298)
s.glabel("HTR B", 506, 298, 0)
s.wire(488, 303.08, 488, 306)
s.glabel("-50V", 488, 306, 270)

# ============================ MAINS SIDE =============================
s.glabel("AC L", 282, 260.92, 180)
s.wire(282, 260.92, 320.92, 260.92)
s.junction(302, 260.92)
s.switch("SW2", "SPST", 326, 260.92, lx=-3.6, ly=-6.4)
s.wire(331.08, 260.92, pt["pri1"][0], 260.92)
s.glabel("AC N", 282, 271.08, 180)
s.wire(282, 271.08, pt["pri2"][0], 271.08)
s.sym("SWITCH", "SW3", "SPDT", 302, 277, rot=90, label_rot=0, lx=2.8, ly=-1.4)
s.wire(302, 260.92, 302, 271.92)
s.wire(302, 282.08, 302, 286)
s.sym("C", "CM1", ".05u 1000V", 302, 289.81, lx=2.4, ly=-0.8)
s.gnd(302, 293.62)
s.text("(SPDT: AC L or AC N; 3 A fuse in AC L)", 272, 284, 1.05)

s.write(OUT)
print(f"wrote {OUT}")
