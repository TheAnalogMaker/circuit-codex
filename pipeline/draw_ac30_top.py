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

OUT = Path(__file__).resolve().parent.parent / "amps" / "ac30-top" / "schematic.kicad_sch"
s = Sch()


def input_pair_sw(jrefs, labels, srefs, y, gbx, leakref):
    """Two switched 1/4 in jacks (J1/J3 = input 2 upper, J2/J4 = input 1 lower)
    matching OS/065 (confirmed on OS/013 and VSL 1971):
      - Input 2 tip -> 68k stopper -> grid bus; norm -> Input 1 tip + 1M leak.
      - Input 1 tip -> 68k stopper -> grid bus; norm -> ground with sleeve.
      - Sleeves -> ground."""
    ja = s.jack_sw(jrefs[0], labels[0], 18, y - 7.5, mirror=True, lx=-8.5, ly=-7.0)
    jb = s.jack_sw(jrefs[1], labels[1], 18, y + 7.5, mirror=True, lx=-8.5, ly=-7.0)

    # Upper jack (input 2): sleeve to ground at x=26, well left of norm drop at x=32
    s.wire(ja["sleeve"][0], ja["sleeve"][1], 26, ja["sleeve"][1])
    s.wire(26, ja["sleeve"][1], 26, ja["sleeve"][1] + 2.5)
    s.gnd(26, ja["sleeve"][1] + 2.5)

    # Lower jack (input 1): norm joins sleeve to ground at x=26
    s.wire(jb["sleeve"][0], jb["sleeve"][1], 26, jb["sleeve"][1])
    s.wire(jb["norm"][0], jb["norm"][1], 26, jb["norm"][1])
    s.wire(26, jb["norm"][1], 26, jb["sleeve"][1] + 2.5)
    s.junction(26, jb["sleeve"][1])
    s.gnd(26, jb["sleeve"][1] + 2.5)

    # Both tips through 68k stoppers into grid bus at x=gbx
    y_top = ja["tip"][1]
    y_bot = jb["tip"][1]
    l1, r1 = s.series_h("R", srefs[0], "68k", 43, y_top)
    s.wire(ja["tip"][0], y_top, l1, y_top)
    s.wire(r1, y_top, gbx, y_top)

    l2, r2 = s.series_h("R", srefs[1], "68k", 43, y_bot)
    s.wire(jb["tip"][0], y_bot, 32, y_bot)
    s.wire(32, y_bot, l2, y_bot)
    s.wire(r2, y_bot, gbx, y_bot)

    # Input 2 norm -> Input 1 tip junction (x=32, y_bot) -> 1M leak to ground
    s.wire(ja["norm"][0], ja["norm"][1], 32, ja["norm"][1])
    s.wire(32, ja["norm"][1], 32, y_bot)
    s.junction(32, y_bot)
    s.sym("R", leakref, "1M", 32, y_bot + 3.81, lx=2.6)
    s.gnd(32, y_bot + 7.62)

    s.wire(gbx, y_top, gbx, y_bot)
    s.junction(gbx, y)


def plate_load_side(ref, val, plate, rail, out, up=3.48, rise=3.28):
    """Plate load up to a rail label drawn to the side."""
    x, py = plate
    tee = py - up
    s.wire(x, py, x, tee)
    s.sym("R", ref, val, x, tee - 3.81)
    s.wire(x, tee - 7.62, x, tee - 7.62 - rise)
    s.wire(x, tee - 7.62 - rise, x + out, tee - 7.62 - rise)
    s.glabel(rail, x + out, tee - 7.62 - rise, 180 if out < 0 else 0)
    return tee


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
    "OS/010 earths CKTB, RKTB, RKCF, RBF and VRB's cold lug on an isolated "
    "earth bus (D) returned to the earth tag at V1 only (CFTB earths locally), "
    "and connects V11 heaters in parallel with V2. Heaters are an annotation "
    "layer; neither OS/065 nor OS/010 draws a pilot lamp."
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
s.text("Brilliant channel (Top Boost)", 16, 26, 1.6)
input_pair_sw(["J1", "J2"], ["Brill 2", "Brill 1"], ["R1", "R2"], 48, 56, "R3")
# OS/065: Brilliant = pins 1-2-3 (unit=2), Normal = pins 6-7-8 (unit=1)
v1a = s.triode("V1A", "ECC83", 74, 48, unit=2)
s.wire(56, 48, v1a["g"][0], 48)
TEE_BR = plate_load_side("R5", "220k", v1a["p"], "B+N", -10.0)   # 36.9

s.text("Normal channel", 16, 72, 1.6)
input_pair_sw(["J3", "J4"], ["Norm 2", "Norm 1"], ["R12", "R13"], 90, 56, "R14")
v1b = s.triode("V1B", "ECC83", 74, 90, unit=1)
s.wire(56, 90, v1b["g"][0], 90)
TEE_NO = plate_load_side("R6", "220k", v1b["p"], "B+N", -10.0)   # 78.9

# ONE shared cathode network for both halves of V1 — R4 1.5k || C1 25u 25V
s.wire(74, v1a["k"][1], 86, v1a["k"][1])
s.wire(74, v1b["k"][1], 86, v1b["k"][1])
s.wire(86, v1a["k"][1], 86, 108)
s.junction(86, v1b["k"][1])
s.wire(86, 108, 94, 108)
s.shunt_rc("R4", "1.5k", "C1", "25u", 94, 108, dx=11.5)
s.text("V1 pins 3 & 8 tied: shared 1.5k / 25u cathode", 66, 123, 1.1)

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
TEE_TB = plate_load_side("RLTB", "100k", v11a["p"], "B+TB", -10.0)   # 29.61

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
# pin 1 (hot) = (256, 49) on N4; pin 2 (wiper) = (250.92, 52.81) -> N5 (244, 62);
# pin 3 (cold) = (256, 56.62) -> GND (256, 69.62)
s.sym("POT", "VRB", "1M log bass", 256, 52.81, mirror="y", lx=3.2, ly=0.0)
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

# ================= PHASE INVERTER — ECC83 long-tailed pair =================
DX = 114.0                                      # x shift vs ac30
s.text("Phase inverter — long-tailed pair", 300, 26, 1.6)
GC = 189.0 + DX                                 # 303.0
v2a = s.triode("V2A", "ECC83", 200 + DX, 60, unit=2)
v2b = s.triode("V2B", "ECC83", 200 + DX, 120, unit=1)
s.wire(cr, 60, GC, 60)
s.junction(GC, 60)
s.wire(GC, 60, v2a["g"][0], 60)

s.glabel("VIB VOL", 170 + DX, 120, 180)
s.wire(170 + DX, 120, 178.19 + DX, 120)
cl, cr = s.series_h("C", "C7", ".047u", 182 + DX, 120)
s.wire(cr, 120, GC, 120)
s.junction(GC, 120)
s.wire(GC, 120, v2b["g"][0], 120)

s.plate_load("R18", "100k", v2a["p"], "B+P")
s.plate_load("R19", "100k", v2b["p"], "B+P")
TEE_A = v2a["p"][1] - 3.48                      # 48.9
TEE_B = v2b["p"][1] - 3.48                      # 108.9

# 1M grid leaks returned to tail junction
s.wire(GC, 60, GC, 68)
s.sym("R", "R8", "1M", GC, 71.81, lx=-9.4)
s.wire(GC, 75.62, GC, 101.19)
s.sym("R", "R17", "1M", GC, 105, lx=-9.4)
s.wire(GC, 108.81, GC, 120)
s.junction(GC, 79.62)
s.wire(GC, 79.62, 216 + DX, 79.62)

# Shared 1.2k cathode over 47k tail
s.wire(200 + DX, v2a["k"][1], 200 + DX, 72)
s.wire(200 + DX, 72, 216 + DX, 72)
s.wire(200 + DX, v2b["k"][1], 200 + DX, 132)
s.wire(200 + DX, 132, 208 + DX, 132)
s.wire(208 + DX, 72, 208 + DX, 132)
s.junction(208 + DX, 72)
s.sym("R", "R16", "1.2k", 216 + DX, 75.81)
s.junction(216 + DX, 79.62)
s.sym("R", "R15", "47k", 216 + DX, 83.43)
s.gnd(216 + DX, 87.24)

# Anode tees -> 0.15u couplers
s.wire(200 + DX, TEE_A, 236.19 + DX, TEE_A)
s.junction(200 + DX, TEE_A)
s.wire(200 + DX, TEE_B, 236.19 + DX, TEE_B)
s.junction(200 + DX, TEE_B)

# ============ OUTPUT — four EL84s, parallel push-pull, cathode bias ========
s.text("Output — four EL84s, cathode-biased on 50 Ohm / 250 uF. No bias "
       "supply, no negative feedback.", 236 + DX, 18, 1.6)
CATH = 322.0 + DX
TUBE_X = 282.0 + DX
for tee, cref, gcol, stx, glref, glval, pairs in [
        (TEE_A, "C6", 252.0 + DX, 262.0 + DX, "R21", "220k",
         [(46, "V3", "R22", "R25"), (82, "V5", "R27", "R29")]),
        (TEE_B, "C9", 256.0 + DX, 266.0 + DX, "R20", "220k",
         [(118, "V4", "R23", "R26"), (154, "V6", "R28", "R30")])]:
    gys = [g for g, _, _, _ in pairs]
    top, bot = min(gys + [tee]), max(gys + [tee])
    cl, cr = s.series_h("C", cref, ".15u", 240 + DX, tee)
    s.wire(cr, tee, gcol, tee)
    s.wire(gcol, top, gcol, bot + 5.62)
    for gy in gys + [tee]:
        if top < gy < bot:
            s.junction(gcol, gy)
    s.junction(gcol, bot)
    s.sym("R", glref, glval, gcol, bot + 9.43, lx=-9.6)
    s.gnd(gcol, bot + 13.24)
    for gy, vref, stref, scref in pairs:
        sl, sr = s.series_h("R", stref, "1.5k", stx, gy)
        s.wire(gcol, gy, sl, gy)
        p = s.pentode(vref, "EL84", TUBE_X, gy, lx=-15.0, ly=5.0)
        s.wire(sr, gy, p["g1"][0], gy)
        c1, c2 = s.series_h("R", scref, "100", 298 + DX, p["g2"][1])
        s.wire(p["g2"][0], p["g2"][1], c1, p["g2"][1])
        s.wire(c2, p["g2"][1], 306 + DX, p["g2"][1])
        s.glabel("B+1", 306 + DX, p["g2"][1], 0)
        s.wire(TUBE_X, p["k"][1], CATH, p["k"][1])

# Post-inverter differential Cut control: VR3 250k + C10 .0047u between EL84 grid lines
s.wire(252 + DX, 64, 244 + DX, 64)
s.junction(252 + DX, 64)
s.wire(244 + DX, 64, 244 + DX, 66.19)
s.sym("POT", "VR3", "250k cut", 244 + DX, 70, lx=-9.6)
s.wire(249.08 + DX, 70, 249.08 + DX, 64)
s.junction(249.08 + DX, 64)
s.wire(244 + DX, 73.81, 244 + DX, 80.19)
s.sym("C", "C10", ".0047u", 244 + DX, 84, lx=-9.6)
s.wire(244 + DX, 87.81, 244 + DX, 102)
s.wire(244 + DX, 102, 260 + DX, 102)
s.wire(260 + DX, 102, 260 + DX, 112)
s.wire(260 + DX, 112, 256 + DX, 112)
s.junction(256 + DX, 112)

# Shared 50 Ohm / 250u cathode bias network
s.wire(CATH, 52.985, CATH, 170)
for ky in (88.985, 124.985, 160.985):
    s.junction(CATH, ky)
s.shunt_rc("R24", "50", "C11", "250u", CATH, 170, dx=11.5)
s.text("Quiescent 10 V / 12.5 V at 30 W", 268 + DX, 192, 1.1)

# Output transformer T1 + speaker jack JSPK1
s.sym("OT_PP", "T1", "4k a-a", 352 + DX, 105)
s.wire(TUBE_X, 37.745, TUBE_X, 32)
s.wire(TUBE_X, 32, 330 + DX, 32)
s.wire(TUBE_X, 73.745, TUBE_X, 68)
s.wire(TUBE_X, 68, 330 + DX, 68)
s.junction(330 + DX, 68)
s.wire(330 + DX, 32, 330 + DX, 99.92)
s.wire(330 + DX, 99.92, 343.11 + DX, 99.92)
s.wire(TUBE_X, 109.745, TUBE_X, 104)
s.wire(TUBE_X, 104, 336 + DX, 104)
s.wire(TUBE_X, 145.745, TUBE_X, 140)
s.wire(TUBE_X, 140, 336 + DX, 140)
s.wire(336 + DX, 104, 336 + DX, 140)
s.junction(336 + DX, 110.08)
s.wire(336 + DX, 110.08, 343.11 + DX, 110.08)
s.wire(343.11 + DX, 105, 340 + DX, 105)
s.wire(340 + DX, 105, 340 + DX, 88)
s.glabel("B+R", 340 + DX, 88, 90)   # OS/065: ahead of the choke
s.wire(360.89 + DX, 102.46, 374.92 + DX, 102.46)
s.wire(360.89 + DX, 107.54, 374.92 + DX, 107.54)
s.jack("JSPK1", "1/4 in", 380 + DX, 105, lx=3.0, ly=6.6)
s.junction(368 + DX, 107.54)
s.wire(368 + DX, 107.54, 368 + DX, 116)
s.gnd(368 + DX, 116)
s.text("T1: 4 kOhm a-a. Speaker terminals 15 Ohm, 8 Ohm and grounded common; one tap drawn", 340 + DX, 148, 1.1)

# ================== VIBRATO / TREMOLO CHANNEL (OS/065) =====================
s.text("Vibrato/Tremolo channel (OS/065)", 16, 224, 1.6)


def path(*pts):
    """Wire through a list of points."""
    for a, b in zip(pts, pts[1:]):
        s.wire(*a, *b)


# ---- inputs, V7A (pins 1-2-3), V7B network driver (pins 6-7-8) ------------
YV = 279.0
input_pair_sw(["J5", "J6"], ["Vib 2", "Vib 1"], ["R31", "R32"], YV, 56, "R33")
v7a = s.triode("V7A", "ECC83", 74, YV, unit=2)
s.wire(56, YV, v7a["g"][0], YV)
s.wire(74, v7a["k"][1], 74, 291)
s.shunt_rc("R34", "2.2k", "C17", "25u", 74, 291, dx=12.0)
# split anode load: R38 47k, tap, R39 100k
s.wire(74, v7a["p"][1], 74, 268)
s.sym("R", "R38", "47k", 74, 264.19)
s.wire(74, 260.38, 74, 253.62)
s.sym("R", "R39", "100k", 74, 249.81)
s.wire(74, 246, 74, 243)
s.glabel("B+V", 74, 243, 90)
s.junction(74, 257)
cl, cr = s.series_h("C", "C18", ".01u", 92, 257)
s.wire(74, 257, cl, 257)
path((cr, 257), (108, 257), (108, YV))
v7b = s.triode("V7B", "ECC83", 126, YV, unit=1)
s.wire(108, YV, v7b["g"][0], YV)
s.junction(108, YV)
s.wire(108, YV, 108, 286)
s.sym("R", "R45", "1M", 108, 289.81)
path((108, 293.62), (108, 301), (126, 301))
s.wire(126, v7b["k"][1], 126, 289.38)
s.sym("R", "R47", "2.2k", 126, 293.19)
s.wire(126, 297, 126, 304)
s.junction(126, 301)
s.sym("R", "R46", "22k", 126, 307.81)
s.gnd(126, 311.62)
s.wire(126, v7b["p"][1], 126, 268)
s.junction(126, 268)
s.sym("R", "R48", "22k", 126, 264.19)
s.wire(126, 260.38, 126, 257)
s.glabel("B+V", 126, 257, 90)

# ---- two phase-shift networks: anode through C + R, tail through R || C ----
path((126, 268), (160, 268), (216, 268))
s.junction(160, 268)
path((126, 301), (142, 301), (142, 316), (198, 316), (198, 299.62))
s.wire(142, 301, 142, 299.62)
s.junction(142, 301)
for x0, cs, csv, rs, rt, ct, ctv, rg, cg, cgv in [
        (142, "C26", "500p",   "R58", "R55", "C23", "100p", "R54", "C22", "200p"),
        (198, "C27", ".0022u", "R59", "R57", "C25", "500p", "R56", "C24", "750p")]:
    xs = x0 + 18
    s.wire(xs, 268, xs, 269.19)
    s.sym("C", cs, csv, xs, 273)
    s.wire(xs, 276.81, xs, 278.19)
    s.sym("R", rs, "68k", xs, 282)
    s.wire(xs, 285.81, xs, 289)
    s.junction(xs, 289)
    s.wire(x0, 289, x0 + 39, 289)
    for dx, lib, ref, val in [(0, "R", rt, "330k"), (13, "C", ct, ctv),
                              (26, "R", rg, "180k"), (39, "C", cg, cgv)]:
        s.wire(x0 + dx, 289, x0 + dx, 292)
        s.sym(lib, ref, val, x0 + dx, 295.81)
        if dx in (13, 26):
            s.junction(x0 + dx, 289)
    s.wire(x0, 299.62, x0 + 13, 299.62)
    s.junction(x0, 299.62)
    s.wire(x0 + 26, 299.62, x0 + 39, 299.62)
    s.junction(x0 + 26, 299.62)
    s.gnd(x0 + 26, 299.62)
    s.junction(x0 + 39, 289)

# ---- V8 ECC82 modulator ----------------------------------------------------
YM = 258.0
v8a = s.triode("V8A", "ECC82", 296, YM, unit=1)
v8b = s.triode("V8B", "ECC82", 350, YM, unit=2)
# network A -> C20 -> pin 7
path((181, 289), (190, 289), (190, YM), (258.19, YM))
s.series_h("C", "C20", ".1u", 262, YM)
s.wire(265.81, YM, v8a["g"][0], YM)
# network B -> C21 -> pin 2, with C38 + SW3 to ground ahead of C21
path((237, 289), (244, 289), (244, 306), (296.19, 306))
s.series_h("C", "C21", ".1u", 300, 306)
path((303.81, 306), (320, 306), (320, YM), (v8b["g"][0], YM))
s.junction(252, 306)
s.wire(252, 306, 252, 308.19)
s.sym("C", "C38", ".1u", 252, 312, lx=-9.4)
s.wire(252, 315.81, 252, 320)
sl, sr = s.switch("SW3", "trem on/off", 259, 320, lx=-6.0, ly=3.4)
s.wire(252, 320, sl, 320)
s.wire(sr, 320, 265.5, 320)
s.gnd(265.5, 320, 0)
# grid leaks, split for the modulation feeds
for gx, ra, rb, tx in [(279, "R49", "R50", 272), (334, "R52", "R53", 327)]:
    s.junction(gx, YM)
    s.wire(gx, YM, gx, 262)
    s.sym("R", ra, "470k", gx, 265.81)
    s.wire(gx, 269.62, gx, 276)
    s.junction(gx, 273)
    s.sym("R", rb, "1M", gx, 279.81)
    s.gnd(gx, 283.62)
    s.wire(gx, 273, tx, 273)
# joined cathodes
path((296, v8a["k"][1]), (296, 293), (350, 293))
s.wire(350, v8b["k"][1], 350, 296)
s.junction(350, 293)
s.sym("R", "R51", "1.5k", 350, 299.81)
s.gnd(350, 303.62)
# anodes: R43, R44 -> R41 || C41 -> ladder input, R40 to the supply
for x, ref, v in [(296, "R43", v8a), (350, "R44", v8b)]:
    s.wire(x, v["p"][1], x, 247)
    s.sym("R", ref, "10k", x, 243.19)
    s.wire(x, 239.38, x, 236)
s.wire(296, 236, 370.19, 236)
s.junction(350, 236)
s.series_h("R", "R41", "47k", 374, 236)
s.wire(377.81, 236, 396.19, 236)
s.junction(364, 236)
path((364, 236), (364, 248), (370.19, 248))
s.series_h("C", "C41", ".005u", 374, 248)
path((377.81, 248), (386, 248), (386, 236))
s.junction(386, 236)
s.wire(386, 236, 386, 233)
s.sym("R", "R40", "15k", 386, 229.19)
s.wire(386, 225.38, 386, 222)
s.glabel("B+V", 386, 222, 90)
# output ladder -> VR4 -> inverter side B
xl = 396.19
for n, (cref, rref) in enumerate([("C12", "R35"), ("C13", "R36"), ("C14", "R37"),
                                  ("C15", None)]):
    cx = 400 + 21 * n
    s.series_h("C", cref, ".0047u", cx, 236)
    if rref:
        tee = cx + 10.5
        s.wire(cx + 3.81, 236, cx + 17.19, 236)
        s.junction(tee, 236)
        s.wire(tee, 236, tee, 240)
        s.shunt_r(rref, "1M", tee, 240)
s.wire(466.81, 236, 476, 236)
s.sym("POT", "VR4", "500k log", 476, 239.81, lx=2.6, ly=4.0)
s.gnd(476, 243.62)
s.wire(481.08, 239.81, 488, 239.81)
s.glabel("VIB VOL", 488, 239.81, 0)

# ---- V9A oscillator (pins 1-2-3) -------------------------------------------
YO = 362.0
v9a = s.triode("V9A", "ECC83", 120, YO, unit=2)
s.plate_load("R60", "270k", v9a["p"], "B+V")
YT = YO - 7.62 - 3.48                            # anode tee, 350.9
s.junction(120, YT)
path((120, YT), (34, YT), (34, YO), (42.19, YO))
s.series_h("C", "C28", ".01u", 46, YO)
s.wire(49.81, YO, 66.19, YO)
s.series_h("C", "C29", ".01u", 70, YO)
s.wire(73.81, YO, 88.19, YO)
s.series_h("C", "C30", ".01u", 92, YO)
s.wire(95.81, YO, v9a["g"][0], YO)
for x, ref in [(58, "R66"), (104, "R67")]:
    s.junction(x, YO)
    s.wire(x, YO, x, 366)
    s.sym("R", ref, "1M", x, 369.81)
    s.wire(x, 373.62, x, 378)
s.wire(58, 378, 104, 378)
s.junction(58, 378)
sl, sr = s.switch("SW2", "foot sw", 42, 378)
s.wire(sr, 378, 58, 378)
s.wire(sl, 378, 30, 378)
s.wire(30, 378, 30, 381)
s.gnd(30, 381)
s.wire(120, v9a["k"][1], 120, 373)
s.shunt_rc("R68", "3.9k", "C31", "25u", 120, 373, dx=12.0)
# speed: SW1 joins the C29/C30 node to one of three resistors to ground
s.junction(82, YO)
s.wire(82, YO, 82, 420)
for n, (sec, val, ref, rv) in enumerate([("SW1A", "speed 1", "R63", "330k"),
                                         ("SW1B", "speed 2", "R64", "560k"),
                                         ("SW1C", "speed 3", "R65", "1M")]):
    y = 392 + 14 * n
    sl, sr = s.switch(sec, val, 92, y)
    s.wire(82, y, sl, y)
    l, r = s.series_h("R", ref, rv, 110, y)
    s.wire(sr, y, l, y)
    s.wire(r, y, 122, y)
    if n < 2:
        s.junction(82, y)
        s.wire(122, y, 122, y + 14)
        if n:
            s.junction(122, y)
s.junction(122, 420)
s.gnd(122, 420)

# ---- filter, depth, V9B splitter (pins 6-7-8) -------------------------------
l, r = s.series_h("R", "R61", "220k", 142, YT)
s.wire(120, YT, l, YT)
s.wire(r, YT, 164.19, YT)
s.junction(154, YT)
s.wire(154, YT, 154, 354)
s.shunt_r("C32", ".1u", 154, 354, lib="C")
s.series_h("C", "C33", ".1u", 168, YT)
s.wire(171.81, YT, 180.19, YT)
s.series_h("R", "R69", "750k", 184, YT)
s.wire(187.81, YT, 224.19, YT)
s.junction(196, YT)
s.wire(196, YT, 196, 354)
s.shunt_r("C36", ".022u", 196, 354, lib="C")
s.junction(212, YT)
s.wire(212, YT, 212, 354)
s.sym("POT", "VR5", "500k log", 212, 357.81, lx=2.6, ly=-6.0)
path((217.08, 357.81), (217.08, 365), (212, 365))
s.wire(212, 361.62, 212, 368)
s.junction(212, 365)
s.sym("R", "R73", "150k", 212, 371.81)
s.gnd(212, 375.62)
s.series_h("C", "C35", ".1u", 228, YT)
v9b = s.triode("V9B", "ECC83", 254, YO, unit=1)
path((231.81, YT), (238, YT), (238, YO), (v9b["g"][0], YO))
s.junction(238, YO)
s.wire(238, YO, 238, 369)
s.sym("R", "R71", "560k", 238, 372.81, lx=-9.4)
path((238, 376.62), (238, 385), (254, 385))
s.wire(254, v9b["k"][1], 254, 373)
s.sym("R", "R70", "1.5k", 254, 376.81)
s.wire(254, 380.62, 254, 388)
s.junction(254, 385)
s.sym("R", "R72", "22k", 254, 391.81)
s.gnd(254, 395.62)
s.plate_load("R62", "22k", v9b["p"], "B+V")
s.junction(254, YT)
# antiphase modulation to the V8 grid leaks
path((254, YT), (272, YT), (272, 343.81))
s.sym("C", "C34", ".1u", 272, 340)
s.wire(272, 336.19, 272, 273)
s.wire(254, 385, 286.19, 385)
s.series_h("C", "C37", ".1u", 290, 385)
path((293.81, 385), (327, 385), (327, 273))

# ======================= POWER SUPPLY — GZ34 rectifier =====================
PX = 16.0
PY = 166.0
s.text("Power — T2 (280-0-280 V, 160 mA), GZ34, choke, "
       "rail droppers", PX, 134, 1.6)

# 3-pin mains inlet QS (rot=180: pins point down at y=PY+5.08;
# pin 1 right = L, pin 2 middle = E -> GND, pin 3 left = N)
s.sym("CONN3", "QS", "3-pin", PX + 10, PY, rot=180, lx=-4.0, ly=-8.0)
# Earth pin (pin 2) straight down to GND
s.wire(PX + 10, PY + 5.08, PX + 10, PY + 11)
s.gnd(PX + 10, PY + 11)

# Live leg (pin 1, right): F1 3A -> SW4A DPST -> T2 pri2 (0V COM)
f1l, f1r = s.fuse("F1", "3A", PX + 28, PY + 5.08)
s.wire(PX + 13.81, PY + 5.08, f1l, PY + 5.08)
sw1l, sw1r = s.switch("SW4A", "DPST", PX + 46, PY + 5.08, lx=-3.4, ly=6.2)
s.wire(f1r, PY + 5.08, sw1l, PY + 5.08)

# Neutral leg (pin 3, left): around left of QS up to y=PY-5.08 -> SW4B DPST -> SEL1 -> T2 pri1
s.wire(PX + 6.19, PY + 5.08, PX, PY + 5.08)
s.wire(PX, PY + 5.08, PX, PY - 5.08)
sw2l, sw2r = s.switch("SW4B", "DPST", PX + 28, PY - 5.08)
s.wire(PX, PY - 5.08, sw2l, PY - 5.08)
sel_l, sel_r = s.switch("SEL1", "115-245V", PX + 46, PY - 5.08)
s.wire(sw2r, PY - 5.08, sel_l, PY - 5.08)

t2 = s.pt("T2", "280-0-280 V", PX + 74, PY, lx=-6.35, ly=-12.4)
s.wire(sel_r, PY - 5.08, t2["pri1"][0], PY - 5.08)
s.wire(sw1r, PY + 5.08, t2["pri2"][0], PY + 5.08)
for pin, label in [("ht_a", "HT_A"), ("ht_ct", "GND"), ("ht_b", "HT_B")]:
    x, y = t2[pin]
    s.wire(x, y, x + 6, y)
    s.glabel(label, x + 6, y, 0)
s.text("SEL1 taps: 115 / 160 / 205 / 225 / 245 V", PX, PY + 16, 1.05)

# GZ34 rectifier V10 + C39 16u + CH1 10-20H + C40 16u -> B+1 (+320 V)
RX = PX + 126                                   # 142
for x, ref, ht in [(RX, "V10A", "HT_A"), (RX + 18, "V10B", "HT_B")]:
    s.glabel(ht, x, 146, 90)
    s.wire(x, 146, x, 151.38)
    s.diode_tube(ref, "GZ34", x, 159, lx=(-12.4 if ref == "V10A" else 6.0))
    s.wire(x, 166.62, x, 172)
s.wire(RX, 172, RX + 36.38, 172)
s.junction(RX + 18, 172)
s.wire(RX + 24, 172, RX + 24, 166)
s.junction(RX + 24, 172)
s.glabel("B+R", RX + 24, 166, 90)
s.junction(RX + 28, 172)
s.sym("C", "C39", "16u", RX + 28, 175.81, lx=2.6)
s.gnd(RX + 28, 179.62)
s.sym("CHOKE", "CH1", "10-20H", RX + 44, 172, lx=-5.6, ly=-7.4)
s.wire(RX + 51.62, 172, RX + 62, 172)
s.junction(RX + 62, 172)
s.sym("C", "C40", "16u", RX + 62, 175.81, lx=2.6)
s.gnd(RX + 62, 179.62)
s.wire(RX + 62, 172, RX + 76, 172)
s.glabel("B+1", RX + 76, 172, 0)

# Four rail droppers off B+1 (+320 V):
#   R10 22k / C4 8u   -> B+N  (+290 V front end)
#   R11 22k / C8 8u   -> B+P  (phase inverter)
#   R42 22k / C19 32u  -> B+V  (Vibrato/Tremolo channel, no voltage printed)
#   RDTB 10k / CFTB 32u -> B+TB (+290 V Top Boost, OS/010 terminal C)
for gx, dref, dval, cref, cval, rail in [
        (PX + 10,  "R10",  "22k", "C4",   "8u",  "B+N"),
        (PX + 72,  "R11",  "22k", "C8",   "8u",  "B+P"),
        (PX + 134, "R42",  "22k", "C19",  "32u", "B+V"),
        (PX + 196, "RDTB", "10k", "CFTB", "32u", "B+TB")]:
    s.glabel("B+1", gx, 202, 180)
    s.wire(gx, 202, gx + 6, 202)
    l, r = s.series_h("R", dref, dval, gx + 16, 202)
    s.wire(gx + 6, 202, l, 202)
    s.wire(r, 202, gx + 36, 202)
    s.junction(gx + 24, 202)
    s.sym("C", cref, cval, gx + 24, 205.81, lx=2.6)
    s.gnd(gx + 24, 209.62)
    s.glabel(rail, gx + 36, 202, 0)

s.write(OUT)
print(f"wrote {OUT}")
