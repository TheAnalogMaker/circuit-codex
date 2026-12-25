#!/usr/bin/env python3
"""Generate amps/ac30-top/schematic.kicad_sch from the stage-template library.

Values per JMI drawing OS/065 ("VOX A.C.30.36 AMPLIFIER CIRCUIT / NORMAL",
29-4-60 through Issue 4 of 11-9-64) combined with JMI drawing OS/010
("OPTIONAL BRILLIANCE UNIT AND CONNECTIONS TO AC30/6", drawn 11-12-61,
Issue 3 dated 15-2-65) — see amps/ac30-top/meta.yaml. Redrawn from circuit
facts; never a trace of a factory drawing.

Sheet reads left to right:
  - Top left: Brilliant (J1/J2 switched) and Normal (J3/J4 switched) inputs
    into shared V1 (ECC83, pins 1-2-3 Brilliant, 6-7-8 Normal, shared 1.5k /
    25u cathode).
  - Top centre-left: Brilliant 500p coupler C3 -> VR2 500k log with CBRI 100p
    100 pF -> Top Boost V11 (ECC83: V11A pins 1-2-3 gain stage, 100k load,
    1.5k || 25u cathode; direct-coupled to V11B pins 6-7-8 cathode follower,
    56k cathode) -> Top Boost Treble/Bass network (50p CTB, 100k RSL, two
    0.022u CB1/CB2, 10k RBF, 1M log VRT, 1M log VRB three-terminal divider to
    ground) -> R9 220k. Normal C2 .047u -> VR1 500k log -> R7 220k. Both mix
    into C5 .047u -> V2A grid.
  - Top centre-right: V2 ECC83 long-tailed-pair phase inverter -> C6/C9 .15u
    and post-inverter differential Cut (VR3 250k + C10 .0047u).
  - Top right: 4x EL84 parallel push-pull on shared 50 Ohm / 250u cathode ->
    T1 4k a-a output transformer (8/15 Ohm taps) -> JSPK1.
  - Middle left: 3-pin mains socket QS, 3A fuse F1, DPST switch SW4A/SW4B,
    voltage selector SEL1 (115-245 V), T2 (280-0-280 V), V10 GZ34,
    C39/CH1/C40 -> B+1 (+320 V), and four rail droppers: R10/C4 -> B+N (+290 V),
    R11/C8 -> B+P, R42/C19 -> B+V, and RDTB/CFTB (10k / 32u) -> B+TB (+290 V).
  - Bottom: the Vibrato/Tremolo channel. J5/J6 -> V7 -> two phase-shift
    networks -> V8 modulator -> ladder C12-C15 -> VR4 -> C7. Below it V9:
    oscillator with SW1 speed and SW2 foot switch -> filter -> VR5 depth ->
    splitter -> C34/C37 to the V8 grid leaks. SW3 grounds C38.
"""
from pathlib import Path

from schematic_lib import Sch
from sheet_ac30 import (front_end, inverter_and_output, plate_load_side,
                        power_supply, vibrato_channel)

OUT = Path(__file__).resolve().parent.parent / "amps" / "ac30-top" / "schematic.kicad_sch"
s = Sch()


# ================================ NOTES ====================================
s.note(
    "JMI AC30/6 Normal (OS/065, through Issue 4 of 11-9-64) with JMI Optional "
    "Brilliance Unit / Top Boost (OS/010, through Issue 3 of 15-2-65). R74 "
    "(150 kOhm) removed per OS/010. OS/010 adds 100 pF (CBRI) from VR2's "
    "wiper to an end lug it does not name. Its figure shows the right-hand "
    "end, and its inset puts C3 on the left, which would make that the "
    "grounded end; the 1971 sheet agrees. OS/013 uses the C3 end, drawn here."
)
s.note(
    "OS/010 earths CKTB, RKTB, RKCF, RBF and VRB's earthed lug on an isolated "
    "earth bus (D) returned to the earth tag at V1 only (CFTB earths locally), "
    "and connects V11 heaters in parallel with V2. Heaters are an annotation "
    "layer; neither OS/065 nor OS/010 draws a pilot lamp."
)
s.note(
    "No sheet shows which end of a control is clockwise. The Bass control's earthed "
    "end is taken as clockwise, because bass is strongest there."
)
s.note(
    "Rails: B+1 +320 V (after choke) · B+N +290 V front end · B+TB +290 V Top "
    "Boost (via RDTB 10 kOhm from R10/R11 junction) · B+P inverter · B+V "
    "vibrato · B+R reservoir: OS/065 prints no voltage, the model sets it equal to B+1. No bias supply and no negative-feedback loop."
)

s.note(
    "Vibrato/Tremolo: SW1 closes one contact at a time; OS/065 draws speed 2. "
    "V9A runs as an oscillator and is left out of the DC model; OS/065 prints "
    "120 V at its pin 1, and at pin 3 a figure that reads 17 V, where 3.9 kOhm "
    "calls for about 1.4 V. C31 is illegible on OS/065 and taken from OS/013. "
    "C41 and R69 are the likely readings of unclear figures."
)

# ===================== BRILLIANT + NORMAL CHANNELS — V1 ====================
TEE_BR, TEE_NO = front_end(s, "Brilliant channel (Top Boost)")

# ================= TOP BOOST STAGE — V11 (OS/010) ==========================
s.text("Top Boost — V11 gain stage + cathode follower & Treble/Bass (OS/010)",
       112, 14, 1.6)

# Brilliant 500p coupler C3 -> VR2 500k log with ADD 100pF (CBRI) across hot-to-wiper
s.wire(74, TEE_BR, 98.19, TEE_BR)
s.junction(74, TEE_BR)
cl, cr = s.series_h("C", "C3", "500p", 102, TEE_BR)
s.wire(cr, TEE_BR, 118, TEE_BR)
s.junction(118, TEE_BR)
s.sym("POT", "VR2", "500k log", 118, TEE_BR + 3.81, lx=-11.5, ly=4.5)
s.wire(118, TEE_BR + 7.62, 118, 49)
s.gnd(118, 49)

# CBRI (100p) bridges VR2 hot lug (pin 1) to VR2 wiper (pin 2) above the pot
s.wire(118, TEE_BR, 118, 28)
cbl, cbr = s.series_h("C", "CBRI", "100p", 126, 28)
s.wire(118, 28, cbl, 28)
s.wire(cbr, 28, 134, 28)
s.wire(134, 28, 134, TEE_BR + 3.81)
s.junction(134, TEE_BR + 3.81)

# VR2 wiper -> (A) IN -> V11A grid (pin 2, unit=2: pins 1-2-3 on OS/010)
V11_Y = TEE_BR + 3.81                           # 40.71
v11a = s.triode("V11A", "ECC83", 156, V11_Y, unit=2)
s.wire(123.08, V11_Y, v11a["g"][0], V11_Y)
TEE_TB = plate_load_side(s, "RLTB", "100k", v11a["p"], "B+TB", -10.0)   # 29.61

# V11A cathode (pin 3): 1.5k || 25u 25V to ground (isolated earth bus D)
s.wire(156, v11a["k"][1], 156, 53)
s.shunt_rc("RKTB", "1.5k", "CKTB", "25u", 156, 53, dx=12.0)

# Direct-coupled cathode follower V11B (unit=1: pins 6-7-8 on OS/010)
v11b = s.triode("V11B", "ECC83", 190, V11_Y, unit=1)
s.junction(156, TEE_TB)
s.wire(156, TEE_TB, 174, TEE_TB)
s.wire(174, TEE_TB, 174, V11_Y)
s.wire(174, V11_Y, v11b["g"][0], V11_Y)
# V11B plate (pin 6) straight to B+TB (+290 V)
s.wire(190, v11b["p"][1], 190, 24)
s.glabel("B+TB", 190, 24, 90)
# V11B cathode (pin 8) -> 56k RKCF to ground; tone stack hangs off cathode
s.wire(190, v11b["k"][1], 190, 53)
s.junction(190, 53)
s.sym("R", "RKCF", "56k", 190, 56.81, lx=-9.0)
s.gnd(190, 60.62)

# ================= TOP BOOST TONE STACK (OS/010) ===========================
# From V11B cathode (190, 53) -> split at x=204:
#   - up to y=36: CTB 50p -> VRT pin 1 (hot, 1M log Treble)
#   - down to y=62: RSL 100k slope -> N2 (222, 62)
#     - up from N2 via CB1 .022u -> N4 (y=49): VRT pin 3 (cold) & VRB pin 1 (hot)
#     - right from N2 via CB2 .022u -> N5 (244, 62): VRB pin 2 (wiper) & RBF 10k -> GND
#   - VRB pin 3 (cold) -> GND (three-terminal divider, exact OS/010 wiring!)
s.wire(190, 53, 204, 53)
s.junction(204, 53)

# Upper treble path: CTB 50p -> VRT (Treble 1M log)
s.wire(204, 53, 204, 36)
ctl, ctr = s.series_h("C", "CTB", "50p", 214, 36)
s.wire(204, 36, ctl, 36)
s.wire(ctr, 36, 236, 36)
s.sym("POT", "VRT", "1M log treb", 236, 39.81, lx=2.6, ly=-7.2)
# Treble cold lug (pin 3) down to N4 (y=49)
s.wire(236, 43.62, 236, 49)

# Lower slope path: RSL 100k -> N2 (222, 62)
s.wire(204, 53, 204, 62)
rsl_l, rsl_r = s.series_h("R", "RSL", "100k", 213, 62)
s.wire(204, 62, rsl_l, 62)
s.wire(rsl_r, 62, 222, 62)
s.junction(222, 62)

# CB1 (.022u) vertical from N2 (222, 62) up to N4 (222, 49)
s.wire(222, 62, 222, 59.31)
s.sym("C", "CB1", ".022u", 222, 55.5, lx=-10.2)
s.wire(222, 51.69, 222, 49)
s.wire(222, 49, 256, 49)
s.junction(236, 49)

# CB2 (.022u) horizontal from N2 (222, 62) to N5 (244, 62)
cb2l, cb2r = s.series_h("C", "CB2", ".022u", 233, 62)
s.wire(222, 62, cb2l, 62)
s.wire(cb2r, 62, 244, 62)
s.junction(244, 62)

# RBF (10k) from N5 (244, 62) to ground
s.sym("R", "RBF", "10k", 244, 65.81, lx=-8.6)
s.gnd(244, 69.62)

# VRB (Bass 1M log, mirrored so wiper points left to N5)
# pin 3 = (256, 49) on N4; pin 2 (wiper) = (250.92, 52.81) -> N5 (244, 62);
# pin 1 (clockwise, most bass) = (256, 56.62) -> GND (256, 69.62)
s.sym("POT", "VRB", "1M log bass", 256, 52.81, rot=180, lx=3.2, ly=0.0, label_rot=0)
s.wire(250.92, 52.81, 244, 52.81)
s.wire(244, 52.81, 244, 62)
s.wire(256, 56.62, 256, 69.62)
s.gnd(256, 69.62)

# ================= NORMAL VOLUME + CHANNEL MIXING ==========================
# Normal: C2 .047u -> VR1 500k log
s.wire(74, TEE_NO, 122.19, TEE_NO)
s.junction(74, TEE_NO)
cl, cr = s.series_h("C", "C2", ".047u", 126, TEE_NO)
s.wire(cr, TEE_NO, 144, TEE_NO)
s.sym("POT", "VR1", "500k log", 144, TEE_NO + 3.81, lx=2.6)
s.wire(144, TEE_NO + 7.62, 144, 90)
s.gnd(144, 90)

# Both channels mix through 220k resistors (R9 from Top Boost Treble wiper,
# R7 from Normal volume wiper) into C5 .047u -> V2A grid
MIX = 286.0
# Top Boost Treble wiper (241.08, 39.81) -> R9 220k -> MIX
r9l, r9r = s.series_h("R", "R9", "220k", 272, 39.81)
s.wire(241.08, 39.81, r9l, 39.81)
s.wire(r9r, 39.81, MIX, 39.81)

# Normal VR1 wiper (149.08, 82.71) -> R7 220k -> MIX
NY_MIX = TEE_NO + 3.81                          # 82.71
r7l, r7r = s.series_h("R", "R7", "220k", 272, NY_MIX)
s.wire(149.08, NY_MIX, r7l, NY_MIX)
s.wire(r7r, NY_MIX, MIX, NY_MIX)

s.wire(MIX, 39.81, MIX, NY_MIX)
s.junction(MIX, 60)
s.wire(MIX, 60, 292.19, 60)
cl, cr = s.series_h("C", "C5", ".047u", 296, 60)

# ============ PHASE INVERTER, OUTPUT, VIBRATO/TREMOLO, SUPPLY ==============
inverter_and_output(s, cr, 114.0)
vibrato_channel(s)
# RDTB 10k / CFTB 32u -> B+TB (+290 V Top Boost, OS/010 terminal C)
power_supply(s, [(212.0, "RDTB", "10k", "CFTB", "32u", "B+TB")])

s.write(OUT)
print(f"wrote {OUT}")
