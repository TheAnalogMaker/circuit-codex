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
  - Bottom left: Vibrato/Tremolo channel (excluded from the DC netlist): only
    the supply dropper R42/C19, R40, R41/C41, R43/R44 and the valves are drawn;
    named interfaces stand for the rest.
  - Bottom right: 3-pin mains socket QS, 3A fuse F1, DPST switch SW4A/SW4B,
    voltage selector SEL1 (115-245 V), T2 (280-0-280 V), V10 GZ34,
    C39/CH1/C40 -> B+1 (+320 V), and three rail droppers: R10/C4 -> B+N (+290 V),
    R11/C8 -> B+P, and RDTB/CFTB (10k / 32u) -> B+TB (+290 V).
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
    "wiper to an end lug it does not name; drawn to the C3 end, as on the "
    "later OS/013. The 1971 sheet uses the grounded end."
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
    "Vibrato/Tremolo: B+V is fed by R42 from B+1. Not drawn: R31-R33, the "
    "second halves of V7 and V9, the phase-shift, oscillator, speed and depth "
    "parts, C38, and the ladder C12-C15 / R35-R37 between LADDER IN and LADDER OUT."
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

# ================== VIBRATO / TREMOLO CHANNEL (not asserted) ===============
s.text("Vibrato/Tremolo channel — part drawn, not in the DC model",
       16, 136, 1.6)
# OS/065: each tip has its own 68k (R31, R32, not drawn) to V7's grid. J5's
# contact rests on J6's tip, J6's on ground.
for jref, jy, norm in [("J5", 148, "J6 TIP"), ("J6", 162, None)]:
    j = s.jack_sw(jref, "1/4 in", 20, jy + 2.54, mirror=True)
    s.wire(j["tip"][0], jy, 44, jy)
    s.glabel(f"{jref} TIP", 44, jy, 0)
    s.wire(j["sleeve"][0], jy + 5.08, 30, jy + 5.08)
    s.wire(30, jy + 5.08, 30, jy + 8.08)
    s.gnd(30, jy + 8.08)
    if norm:
        s.wire(j["norm"][0], jy + 2.54, 44, jy + 2.54)
        s.glabel(norm, 44, jy + 2.54, 0)
    else:
        s.wire(j["norm"][0], jy + 2.54, 30, jy + 2.54)
        s.wire(30, jy + 2.54, 30, jy + 5.08)
        s.junction(30, jy + 5.08)

v7 = s.triode("V7", "ECC83", 84, 155)
s.glabel("VIB-IN NET", 64, 155, 180)
s.wire(64, 155, v7["g"][0], 155)
s.wire(84, 147.38, 84, 142)
s.glabel("VIB-NET a", 84, 142, 90)
s.wire(84, 162.62, 84, 168)
s.glabel("VIB-NET k", 84, 168, 270)

v9 = s.triode("V9", "ECC83", 136, 155)
s.glabel("OSC-NET g", 118, 155, 180)
s.wire(118, 155, v9["g"][0], 155)
s.wire(136, 147.38, 136, 142)
s.glabel("OSC-NET a", 136, 142, 90)
s.wire(136, 162.62, 136, 168)
s.glabel("OSC-NET k", 136, 168, 270)

# SW3 grounds C38 (.1u, not drawn), which hangs on the network feeding V8 pin 2
s.glabel("C38", 164, 155, 180)
s.wire(164, 155, 174.92, 155)
sl2, sr2 = s.switch("SW3", "SPST", 180, 155, lx=-3.4, ly=6.4)
s.wire(sr2, 155, 192, 155)
s.wire(192, 155, 192, 159)
s.gnd(192, 159)

# Supply: R42 22k off the +320 V line, C19 at its lower end
s.glabel("B+1", 20, 184, 180)
s.wire(20, 184, 32.19, 184)
l, r = s.series_h("R", "R42", "22k", 36, 184)
s.wire(r, 184, 60, 184)
s.junction(50, 184)
s.sym("C", "C19", "32u", 50, 187.81, lx=2.6)
s.gnd(50, 191.62)
s.glabel("B+V", 60, 184, 0)

# Vib/Trem volume VR4 -> VIB VOL (opposite PI phase)
s.glabel("LADDER OUT", 16, 208, 180)
s.wire(16, 208, 24, 208)
s.sym("POT", "VR4", "500k log", 24, 211.81, lx=2.6)
s.wire(24, 215.62, 24, 220)
s.gnd(24, 220)
s.wire(29.08, 211.81, 40, 211.81)
s.glabel("VIB VOL", 40, 211.81, 0)

# V8 ECC82 modulator
for x, vref, lref, gl, kl in [(100, "V8A", "R43", "MOD-NET g1", "MOD-NET k"),
                              (160, "V8B", "R44", "MOD-NET g2", "MOD-NET k")]:
    v8 = s.triode(vref, "ECC82", x, 234)
    s.wire(x, 226.38, x, 222.9)
    s.sym("R", lref, "10k", x, 219.09)
    s.wire(x, 215.28, x, 212.74)
    s.glabel("MOD TOP", x, 212.74, 90)
    s.wire(v8["g"][0], 234, x - 22, 234)
    s.glabel(gl, x - 22, 234, 180)
    s.wire(x, 241.62, x, 246)
    s.glabel(kl, x, 246, 270)

# R40 from the channel supply to the ladder input; R41 || C41 on to the common
# end of R43 and R44
s.glabel("B+V", 16, 266, 180)
l, r = s.series_h("R", "R40", "15k", 26, 266)
s.wire(16, 266, l, 266)
s.wire(r, 266, 42, 266)
s.junction(42, 266)
s.wire(42, 266, 42, 260)
s.glabel("LADDER IN", 42, 260, 90)
l, r = s.series_h("R", "R41", "47k", 54, 266)
s.wire(42, 266, l, 266)
s.wire(42, 266, 42, 274)
cl2, cr2 = s.series_h("C", "C41", ".005u", 54, 274)
s.wire(42, 274, cl2, 274)
s.wire(cr2, 274, 66, 274)
s.wire(66, 274, 66, 266)
s.wire(r, 266, 76, 266)
s.junction(66, 266)
s.glabel("MOD TOP", 76, 266, 0)

# ======================= POWER SUPPLY — GZ34 rectifier =====================
PX = 228.0
PY = 238.0
s.text("Power — T2 (280-0-280 V, 160 mA), GZ34, choke, "
       "rail droppers", PX, 206, 1.6)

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
RX = PX + 126                                   # 354
for x, ref, ht in [(RX, "V10A", "HT_A"), (RX + 18, "V10B", "HT_B")]:
    s.glabel(ht, x, 218, 90)
    s.wire(x, 218, x, 223.38)
    s.diode_tube(ref, "GZ34", x, 231, lx=(-12.4 if ref == "V10A" else 6.0))
    s.wire(x, 238.62, x, 244)
s.wire(RX, 244, RX + 36.38, 244)
s.junction(RX + 18, 244)
s.wire(RX + 24, 244, RX + 24, 238)
s.junction(RX + 24, 244)
s.glabel("B+R", RX + 24, 238, 90)
s.junction(RX + 28, 244)
s.sym("C", "C39", "16u", RX + 28, 247.81, lx=2.6)
s.gnd(RX + 28, 251.62)
s.sym("CHOKE", "CH1", "10-20H", RX + 44, 244, lx=-5.6, ly=-7.4)
s.wire(RX + 51.62, 244, RX + 62, 244)
s.junction(RX + 62, 244)
s.sym("C", "C40", "16u", RX + 62, 247.81, lx=2.6)
s.gnd(RX + 62, 251.62)
s.wire(RX + 62, 244, RX + 76, 244)
s.glabel("B+1", RX + 76, 244, 0)

# Three rail droppers off B+1 (+320 V):
#   R10 22k / C4 8u   -> B+N  (+290 V front end)
#   R11 22k / C8 8u   -> B+P  (phase inverter)
#   RDTB 10k / CFTB 32u -> B+TB (+290 V Top Boost, OS/010 terminal C)
for gx, dref, dval, cref, cval, rail in [
        (PX + 10,  "R10",  "22k", "C4",   "8u",  "B+N"),
        (PX + 96,  "R11",  "22k", "C8",   "8u",  "B+P"),
        (PX + 182, "RDTB", "10k", "CFTB", "32u", "B+TB")]:
    s.glabel("B+1", gx, 274, 180)
    s.wire(gx, 274, gx + 6, 274)
    l, r = s.series_h("R", dref, dval, gx + 16, 274)
    s.wire(gx + 6, 274, l, 274)
    s.wire(r, 274, gx + 36, 274)
    s.junction(gx + 24, 274)
    s.sym("C", cref, cval, gx + 24, 277.81, lx=2.6)
    s.gnd(gx + 24, 281.62)
    s.glabel(rail, gx + 36, 274, 0)

s.write(OUT)
print(f"wrote {OUT}")
