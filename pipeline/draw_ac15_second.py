#!/usr/bin/env python3
"""Generate amps/ac15-second/schematic.kicad_sch from the stage-template library.

Values and topology per JMI drawing OS/005, "AC/15 AMPLIFIER No 2 (CIRCUIT)",
dated 4-12-59 (The Jennings Organ Co.) — see amps/ac15-second/meta.yaml.
Redrawn from circuit facts; never a trace of a factory drawing.

Sheet layout (left to right, top to bottom):
  * Top left:    Channel II — EF86 pentode preamp, grid-side passive Tone
                 control (250k lin + .01u), four-stage .005u / 1M high-pass
                 filter, and 500k log Volume.
  * Middle left: Vibravox Unit No. 2 (B9G plug-in tremolo network) around the
                 chassis-mounted ECF82 pentode half (V2A, pins 2/3/6/7) and
                 external DPST Tremolo On-Off footswitch.
  * Bottom left: Channel I — ECF82 triode half (V2B, pins 1/8/9), anode-side
                 passive Tone control (.022u + 250k lin) and 500k log Volume.
  * Top right:   12AX7 long-tailed-pair phase inverter (100k 5% loads, 1k
                 cathode over 47k tail, no Top Cut and no NFB), cathode-biased
                 EL84 pair (10k grid stoppers, 220k 10% leaks, 100 ohm anode
                 stoppers, screens on post-choke B+1, shared 130 ohm 8W ||
                 50u cathode) and output transformer (15 / 8 / 0 ohm taps).
  * Bottom right: Mains transformer (250/230/200 V taps, 300-0-300 V 120 mA,
                 6.3 V 3 A, electrostatic shield), EZ81 rectifier, 16+16 uF
                 450 V dual can flanking the 8 H 120 mA choke, and two parallel
                 47k droppers with 8 uF 500 V decoupling cans (B+P and B+R).

OS/005 prints NO DC voltages; none are placed on the drawing.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "ac15-second" / "schematic.kicad_sch"
s = Sch()


def switched_inputs(jrefs, rrefs, ys, leakref, gbx):
    """Two switched 1/4 in input jacks (shunt grounded to sleeve) through 220k
    mixing resistors onto a shared grid bus with a 1M grid leak."""
    for jref, rref, y in zip(jrefs, rrefs, ys):
        j = s.jack_sw(jref, "1/4 in", 16, y + 2.54, mirror=True, lx=-9.5, ly=-6.4)
        l, r = s.series_h("R", rref, "220k", 38, y)
        s.wire(j["tip"][0], y, l, y)
        s.wire(r, y, gbx, y)
        # shunt contact tied to sleeve, then grounded clear of the jack below
        s.wire(j["norm"][0], j["norm"][1], 24, j["norm"][1])
        s.wire(24, j["norm"][1], 24, j["sleeve"][1])
        s.junction(24, j["sleeve"][1])
        s.wire(j["sleeve"][0], j["sleeve"][1], 28, j["sleeve"][1])
        s.wire(28, j["sleeve"][1], 28, j["sleeve"][1] + 3.0)
        s.gnd(28, j["sleeve"][1] + 3.0)
    s.wire(gbx, ys[0], gbx, ys[-1])
    s.wire(gbx, ys[-1], gbx, ys[-1] + 5.0)
    s.junction(gbx, ys[-1])
    s.sym("R", leakref, "1M", gbx, ys[-1] + 8.81, lx=-9.2)
    s.gnd(gbx, ys[-1] + 12.62)


# ============================== NOTES ======================================
s.note("JMI drawing OS/005 (4-12-59) prints no DC voltages and no reference designators; designators here are functional. No Top Cut, no bias supply and no negative feedback. Both channels enter opposite grids of the 12AX7 long-tailed pair.")
s.note("Vibravox Unit No. 2 passives (RO1, ROS1, ROS2, RM1, RM2, CM1, RDM, SW2, CP1–CP3, RP1–RP3, VR3) sit inside a separate plug-in box connected via a B9G plug and socket; both halves of V2 (ECF82, basing 9AE) and the external DPST tremolo footswitch (SW3A/SW3B) sit outside it. Heaters (6.3 V · 3 A) are not drawn; OS/005 earths one side of the heater line at ECF82 pin 4.")
s.note("Voltages in italics are simulated from an assumed 315 V supply with the Vibravox unit unplugged. Plugged in, V2A adds its current to RK1 and loads B+R.")
s.note("OS/005 is a schematic and shows no clockwise end on any control. Clockwise here is our reading: louder, brighter, faster.")

# ====================== CHANNEL II — EF86 PREAMP ===========================
s.caption("Channel II — EF86 preamp & high-pass LFO filter", 14, 21, 1.6)
switched_inputs(["J1", "J2"], ["RIN1", "RIN2"], [34, 52], "RG1", 52)

# Grid bus -> Channel II Tone (250k lin rheostat + 0.01u to ground) -> V1 g1
s.wire(52, 44, 80, 44)
s.junction(52, 44)
s.junction(64, 44)
s.wire(64, 44, 64, 50)
s.sym("POT", "VR1", "250k-B tone", 64, 53.81, lx=6.2, ly=-1.4)
# our reading (OS/005 shows no direction): wiper strapped to pin 1 (top): CW increases resistance to ground (brighter)
s.wire(69.08, 53.81, 69.08, 49.0)
s.wire(69.08, 49.0, 64, 49.0)
s.junction(64, 49.0)
s.wire(64, 57.62, 64, 61)
s.sym("C", "CT1", ".01u", 64, 64.81, lx=-10.0)
s.gnd(64, 68.62)

v1 = s.pentode("V1", "EF86", 88, 44, lx=-15.2, ly=-9.2)
s.wire(80, 44, v1["g1"][0], 44)
s.plate_load("RL1", "470k", v1["p"], "B+R")
TEE_EF = v1["p"][1] - 3.48  # EF86 anode tap

# EF86 anode -> LFO modulation port
s.junction(88, TEE_EF)
s.wire(88, TEE_EF, 72, TEE_EF)
s.glabel("EF86_P", 72, TEE_EF, 180)

# EF86 screen grid (pin 1): 1M / 220k divider from B+R + port to Vibravox DEEP
s.wire(v1["g2"][0], v1["g2"][1], 104, v1["g2"][1])
s.junction(104, v1["g2"][1])
s.sym("R", "RS1", "1M", 104, v1["g2"][1] - 3.81, lx=2.6)
s.wire(104, v1["g2"][1] - 7.62, 104, 26)
s.glabel("B+R", 104, 26, 90)
s.sym("R", "RS2", "220k", 104, v1["g2"][1] + 5.81, lx=2.6)
s.wire(104, v1["g2"][1], 104, v1["g2"][1] + 2.0)
s.gnd(104, v1["g2"][1] + 9.62)
s.wire(104, v1["g2"][1], 116, v1["g2"][1])
s.glabel("EF86_G2", 116, v1["g2"][1], 0)

# EF86 cathode (pin 3, g3 pin 8 strapped): 1.5k || 25u 12V
s.wire(88, v1["k"][1], 88, 56)
s.shunt_rc("RK1", "1.5k", "CK1", "25u 12V", 88, 56)
# ... shared with the ECF82 pentode cathode (V2A pin 7)
s.wire(88, 56, 80, 56)
s.junction(88, 56)
s.glabel("EF86_K", 80, 56, 180)
s.text("g3 (pin 8) tied to k", 74, 72.5, 1.1)

# Four-stage 0.005u / 1M high-pass filter stripping LFO thump -> Channel II Volume
s.wire(88, TEE_EF, 118, TEE_EF)
hp_x = 118
for idx, (cref, rref) in enumerate([("CHP1", "RHP1"), ("CHP2", "RHP2"), ("CHP3", "RHP3")]):
    cl, cr = s.series_h("C", cref, ".005u", hp_x + 6, TEE_EF)
    s.wire(hp_x, TEE_EF, cl, TEE_EF)
    nx = hp_x + 16
    s.wire(cr, TEE_EF, nx, TEE_EF)
    s.junction(nx, TEE_EF)
    s.sym("R", rref, "1M", nx, TEE_EF + 5.81, lx=2.4)
    s.wire(nx, TEE_EF, nx, TEE_EF + 2.0)
    s.gnd(nx, TEE_EF + 9.62)
    hp_x = nx

cl4, cr4 = s.series_h("C", "CHP4", ".005u", hp_x + 8, TEE_EF)
s.wire(hp_x, TEE_EF, cl4, TEE_EF)
s.wire(cr4, TEE_EF, 192, TEE_EF)
s.wire(192, TEE_EF, 192, TEE_EF + 4)
s.sym("POT", "VR2", "500k-A vol", 192, TEE_EF + 7.81, lx=-14.5, ly=1.8)
s.wire(192, TEE_EF + 11.62, 192, TEE_EF + 15.0)
s.gnd(192, TEE_EF + 15.0)
s.wire(197.08, TEE_EF + 7.81, 206, TEE_EF + 7.81)
s.glabel("CH2 VOL", 206, TEE_EF + 7.81, 0)

# ================= VIBRAVOX UNIT No. 2 (B9G TREMOLO) =======================
s.caption("Vibravox Unit No. 2 (B9G plug-in) — ECF82 pentode oscillator (V2A)", 14, 92, 1.6)

# LFO low-pass modulator bridge: EF86_P -> RM1 330k -> CM1 .05u -> RM2 330k -> V2A plate
Y_MOD = 108
s.glabel("EF86_P", 16, Y_MOD, 180)
l, r = s.series_h("R", "RM1", "330k", 30, Y_MOD)
s.wire(16, Y_MOD, l, Y_MOD)
s.wire(r, Y_MOD, 44, Y_MOD)
s.junction(44, Y_MOD)
s.sym("C", "CM1", ".05u", 44, Y_MOD + 5.81, lx=2.6)
s.wire(44, Y_MOD, 44, Y_MOD + 2.0)
s.gnd(44, Y_MOD + 9.62)
l2, r2 = s.series_h("R", "RM2", "330k", 58, Y_MOD)
s.wire(44, Y_MOD, l2, Y_MOD)
s.wire(r2, Y_MOD, 88, Y_MOD)

# DEEP / SOFT switch & external footswitch pole A: EF86_G2 -> RDM 180k -> SW2 -> SW3A -> GND
Y_DEP = 148
s.glabel("EF86_G2", 16, Y_DEP, 180)
ld, rd = s.series_h("R", "RDM", "180k", 30, Y_DEP)
s.wire(16, Y_DEP, ld, Y_DEP)
sw2l, sw2r = s.switch("SW2", "DEEP/SOFT", 48, Y_DEP, lx=-5.0, ly=5.4)
s.wire(rd, Y_DEP, sw2l, Y_DEP)
sw3al, sw3ar = s.switch("SW3A", "FSW-A", 68, Y_DEP, lx=-3.6, ly=5.4)
s.wire(sw2r, Y_DEP, sw3al, Y_DEP)
s.wire(sw3ar, Y_DEP, 76, Y_DEP)
s.wire(76, Y_DEP, 76, Y_DEP + 4.0)
s.gnd(76, Y_DEP + 4.0)

# V2A: ECF82 pentode half (unit=1: pin 6 plate, pin 3 g2, pin 2 g1, pin 7 k+g3)
v2a = s.pentode("V2A", "ECF82", 88, 128, unit=1, lx=-15.4, ly=-9.2)
s.wire(88, v2a["p"][1], 88, Y_MOD)
s.junction(88, Y_MOD)
s.sym("R", "RO1", "220k", 88, Y_MOD - 5.81, lx=2.6)
s.wire(88, Y_MOD, 88, Y_MOD - 2.0)
s.wire(88, Y_MOD - 9.62, 88, 96)
s.glabel("B+R", 88, 96, 90)
# V2A cathode (pin 7) joins the EF86 cathode line (pin 3, RK1 || CK1): OS/005
# runs one line between them, broken with a gap at each wire it crosses
s.wire(88, v2a["k"][1], 88, 140)
s.wire(88, 140, 80, 140)
s.glabel("EF86_K", 80, 140, 180)
# V2A grid (pin 2) fed by phase-shift oscillator feedback
s.wire(v2a["g1"][0], 128, 72, 128)
s.glabel("OSC_G1", 72, 128, 180)
# V2A screen (pin 3): 330k / 100k voltage divider from B+R to ground
s.wire(v2a["g2"][0], v2a["g2"][1], 106, v2a["g2"][1])
s.junction(106, v2a["g2"][1])
s.sym("R", "ROS1", "330k", 106, v2a["g2"][1] - 5.81, lx=2.6)
s.wire(106, v2a["g2"][1], 106, v2a["g2"][1] - 2.0)
s.wire(106, v2a["g2"][1] - 9.62, 106, 114)
s.glabel("B+R", 106, 114, 90)
s.sym("R", "ROS2", "100k", 106, v2a["g2"][1] + 5.81, lx=2.6)
s.wire(106, v2a["g2"][1], 106, v2a["g2"][1] + 2.0)
s.gnd(106, v2a["g2"][1] + 9.62)

# Three-stage 0.01u phase-shift ladder from V2A plate (pin 6) -> OSC_G1 (pin 2)
s.wire(88, Y_MOD, 124, Y_MOD)
cp1l, cp1r = s.series_h("C", "CP1", ".01u", 130, Y_MOD)
s.wire(124, Y_MOD, cp1l, Y_MOD)
s.wire(cp1r, Y_MOD, 142, Y_MOD)
s.junction(142, Y_MOD)

# Leg 1: RP1 470k + VR3 2M lin Tremolo Speed (rheostat: wiper to pin 3 gnd so CW = less resistance = faster; our reading)
s.wire(142, Y_MOD, 142, 115)
s.sym("R", "RP1", "470k", 142, 118.81, lx=-11.2)
s.wire(142, 122.62, 142, 129)
s.sym("POT", "VR3", "2M-B speed", 142, 132.81, lx=-16.4, ly=1.8)
s.wire(147.08, 132.81, 147.08, 138.0)
s.wire(147.08, 138.0, 142, 138.0)
s.junction(142, 138.0)
s.wire(142, 136.62, 142, 141.0)
s.gnd(142, 141.0)

# Leg 2: CP2 .01u -> RP2 1M -> footswitch pole B
cp2l, cp2r = s.series_h("C", "CP2", ".01u", 154, Y_MOD)
s.wire(142, Y_MOD, cp2l, Y_MOD)
s.wire(cp2r, Y_MOD, 166, Y_MOD)
s.junction(166, Y_MOD)
s.wire(166, Y_MOD, 166, 118)
s.sym("R", "RP2", "1M", 166, 121.81, lx=2.6)
s.wire(166, 125.62, 166, 136)

# Leg 3: CP3 .01u -> OSC_G1 + RP3 1M -> footswitch pole B
cp3l, cp3r = s.series_h("C", "CP3", ".01u", 178, Y_MOD)
s.wire(166, Y_MOD, cp3l, Y_MOD)
s.wire(cp3r, Y_MOD, 190, Y_MOD)
s.wire(190, Y_MOD, 190, 118)
s.junction(190, 114)
s.wire(190, 114, 198, 114)
s.glabel("OSC_G1", 198, 114, 0)
s.sym("R", "RP3", "1M", 190, 121.81, lx=2.6)
s.wire(190, 125.62, 190, 136)

# Join RP2 and RP3 bottoms -> SW3B (footswitch pole B) -> GND
s.wire(166, 136, 190, 136)
s.junction(166, 136)
s.wire(166, 136, 166, 148)
sw3bl, sw3br = s.switch("SW3B", "FSW-B", 178, 148, lx=-3.6, ly=5.4)
s.wire(166, 148, sw3bl, 148)
s.wire(sw3br, 148, 192, 148)
s.wire(192, 148, 192, 152)
s.gnd(192, 152)
s.text("SW3A & SW3B: ganged external DPST tremolo footswitch", 96, 159, 1.1)

# ================= CHANNEL I — ECF82 TRIODE HALF (V2B) =====================
s.caption("Channel I — ECF82 triode half (V2B)", 14, 173, 1.6)
switched_inputs(["J3", "J4"], ["RIN3", "RIN4"], [186, 204], "RG2", 52)

v2b = s.triode("V2B", "ECF82", 88, 196, unit=2, lx=-14.6, ly=-8.4)
s.wire(52, 196, v2b["g"][0], 196)
s.junction(52, 196)
s.plate_load("RL2", "220k", v2b["p"], "B+R")
TEE_C1 = v2b["p"][1] - 3.48  # V2B anode tap

# V2B cathode (pin 8): 820 ohm || 25u 12V
s.wire(88, v2b["k"][1], 88, 208)
s.shunt_rc("RK2", "820", "CK2", "25u 12V", 88, 208)

# Channel I Tone off V2B anode: CT2 .022u + VR4 250k lin rheostat to ground
s.junction(88, TEE_C1)
s.wire(88, TEE_C1, 114, TEE_C1)
s.junction(114, TEE_C1)
s.wire(114, TEE_C1, 114, 192)
s.sym("C", "CT2", ".022u", 114, 195.81, lx=2.8)
s.wire(114, 199.62, 114, 206)
s.sym("POT", "VR4", "250k-B tone", 114, 209.81, lx=6.2, ly=-1.4)
# our reading (OS/005 shows no direction): wiper strapped to pin 1 (top): CW increases resistance to ground (brighter)
s.wire(119.08, 209.81, 119.08, 205.0)
s.wire(119.08, 205.0, 114, 205.0)
s.junction(114, 205.0)
s.wire(114, 213.62, 114, 218.0)
s.gnd(114, 218.0)

# V2B anode -> CO1 .022u -> VR5 500k log Channel I Volume
cl1, cr1 = s.series_h("C", "CO1", ".022u", 136, TEE_C1)
s.wire(114, TEE_C1, cl1, TEE_C1)
s.wire(cr1, TEE_C1, 160, TEE_C1)
s.wire(160, TEE_C1, 160, TEE_C1 + 4)
s.sym("POT", "VR5", "500k-A vol", 160, TEE_C1 + 7.81, lx=6.2, ly=3.6)
s.wire(160, TEE_C1 + 11.62, 160, TEE_C1 + 15.0)
s.gnd(160, TEE_C1 + 15.0)
s.wire(165.08, TEE_C1 + 7.81, 176, TEE_C1 + 7.81)
s.glabel("CH1 VOL", 176, TEE_C1 + 7.81, 0)

# ================= PHASE INVERTER — 12AX7 LONG-TAILED PAIR =================
s.caption("Phase inverter — 12AX7 long-tailed pair (1k cathode over 47k tail)", 224, 21, 1.6)
s.glabel("CH2 VOL", 224, 58, 180)
s.wire(224, 58, 230, 58)
cl, cr = s.series_h("C", "CIN2", ".01u", 238, 58)
s.wire(230, 58, cl, 58)
s.wire(cr, 58, 250, 58)

s.glabel("CH1 VOL", 224, 104, 180)
s.wire(224, 104, 230, 104)
cl, cr = s.series_h("C", "CIN1", ".01u", 238, 104)
s.wire(230, 104, cl, 104)
s.wire(cr, 104, 250, 104)

v3a = s.triode("V3A", "12AX7", 264, 58, unit=1)
v3b = s.triode("V3B", "12AX7", 264, 104, unit=2)
s.junction(250, 58)
s.wire(250, 58, v3a["g"][0], 58)
s.junction(250, 104)
s.wire(250, 104, v3b["g"][0], 104)
s.plate_load("RLA", "100k 5%", v3a["p"], "B+P")
s.plate_load("RLB", "100k 5%", v3b["p"], "B+P")
TEE_A, TEE_B = v3a["p"][1] - 3.48, v3b["p"][1] - 3.48

# Both 1M grid leaks return to tail junction J3 between RTAIL (1k) and RT2 (47k)
s.wire(250, 58, 250, 65)
s.sym("R", "RGA", "1M", 250, 68.81, lx=-9.4)
s.wire(250, 72.62, 250, 86.62)
s.sym("R", "RGB", "1M", 250, 90.43, lx=-9.4)
s.wire(250, 94.24, 250, 104)
s.junction(250, 76)
s.wire(250, 76, 278, 76)
s.wire(264, 65.62, 264, 68.38)
s.wire(264, 68.38, 278, 68.38)
s.wire(264, 111.62, 264, 114)
s.wire(264, 114, 272, 114)
s.wire(272, 68.38, 272, 114)
s.junction(272, 68.38)
s.sym("R", "RTAIL", "1k", 278, 72.19)
s.junction(278, 76)
s.sym("R", "RT2", "47k", 278, 79.81)
s.gnd(278, 83.62)

# ==================== OUTPUT — 2x EL84 + 100 OHM ANODE STOPPERS ============
s.caption("Output — EL84 pair, 100 ohm anode stoppers, 130 ohm 8W cathode", 304, 21, 1.6)
el_plates = {}
for tee, cref, vref, glref, stref, raref, g1y in [
        (TEE_A, "CC1", "V4", "RGL1", "RST1", "RA1", 50),
        (TEE_B, "CC2", "V5", "RGL2", "RST2", "RA2", 110)]:
    s.wire(264, tee, 290, tee)
    s.junction(264, tee)
    cl, cr = s.series_h("C", cref, ".05u", 296, tee)
    s.wire(290, tee, cl, tee)
    s.wire(cr, tee, 310, tee)
    s.wire(310, tee, 310, g1y)
    s.junction(310, g1y)
    s.sym("R", glref, "220k 10%", 310, g1y + 5.81, lx=-14.6)
    s.wire(310, g1y, 310, g1y + 2.0)
    s.gnd(310, g1y + 9.62)
    l, r = s.series_h("R", stref, "10k", 320, g1y)
    s.wire(310, g1y, l, g1y)
    p = s.pentode(vref, "EL84", 336, g1y, lx=-15.4, ly=-12.4)
    s.wire(r, g1y, p["g1"][0], g1y)
    # screen grid (pin 9) tied straight to post-choke B+1 (no screen stoppers on OS/005)
    s.wire(p["g2"][0], p["g2"][1], 352, p["g2"][1])
    s.glabel("B+1", 352, p["g2"][1], 0)
    el_plates[vref] = p["p"]

# Shared EL84 cathode: 130 ohm 8W || 50 uF
s.wire(336, 56.985, 336, 62)
s.wire(336, 62, 348, 62)
s.wire(336, 116.985, 336, 122)
s.wire(336, 122, 348, 122)
s.wire(348, 62, 348, 128)
s.junction(348, 122)
s.sym("R", "RKO", "130 8W", 348, 131.81, lx=-13.8, ly=-0.4)
s.sym("C", "CKO", "50u", 358.0, 131.81, lx=2.8, ly=-0.4)
s.wire(348, 128, 358.0, 128)
s.wire(348, 135.62, 358.0, 135.62)
s.gnd(348, 135.62)

# Anode stoppers RA1/RA2 (100 ohm) -> Output Transformer T2 (15 / 8 / 0 ohm taps)
t2 = s.ot_pp("T2", "15/8/0 ohm", 392, 74)
# V4 plate (top) -> RA1 100 -> T2 primary A
s.wire(336, el_plates["V4"][1], 336, 36)
ra1l, ra1r = s.series_h("R", "RA1", "100", 358, 36)
s.wire(336, 36, ra1l, 36)
s.wire(ra1r, 36, 376, 36)
s.wire(376, 36, 376, t2["pri_a"][1])
s.wire(376, t2["pri_a"][1], t2["pri_a"][0], t2["pri_a"][1])

# V5 plate (bottom) -> RA2 100 -> T2 primary B
s.wire(336, el_plates["V5"][1], 336, 98)
ra2l, ra2r = s.series_h("R", "RA2", "100", 358, 98)
s.wire(336, 98, ra2l, 98)
s.wire(ra2r, 98, 376, 98)
s.wire(376, 98, 376, t2["pri_b"][1])
s.wire(376, t2["pri_b"][1], t2["pri_b"][0], t2["pri_b"][1])

# T2 primary centre tap -> post-choke B+1
s.wire(t2["ct"][0], t2["ct"][1], 368, t2["ct"][1])
s.glabel("B+1", 368, t2["ct"][1], 180)

# T2 secondary (floating 15 / 8 / 0 ohm taps as drawn on OS/005)
s.wire(t2["sec_h"][0], t2["sec_h"][1], 408, t2["sec_h"][1])
s.glabel("SPK 15R", 408, t2["sec_h"][1], 0)
s.wire(t2["sec_c"][0], t2["sec_c"][1], 408, t2["sec_c"][1])
s.glabel("SPK 0R", 408, t2["sec_c"][1], 0)
s.text("8 ohm mid-tap also brought out; floating secondary on OS/005", 368, 86, 1.05)

# ======================= POWER SUPPLY — EZ81 + 8H CHOKE ====================
s.caption("Power — 300-0-300 V 120 mA HT, EZ81 rectifier, 8 H choke, parallel 47k droppers",
          216, 173, 1.6)

# Mains primary: SEL1 (250/230/200V tap plug) + SW1 (SPST mains switch on 0 V lead)
s.glabel("MAINS L", 216, 196.92, 180)
sl, sr = s.switch("SEL1", "250/230/200V", 232, 196.92, lx=-7.5, ly=-6.4)
s.wire(216, 196.92, sl, 196.92)
t1 = s.pt("T1", "300-0-300 V", 254, 202, lx=-8.5, ly=-13.8)
s.wire(sr, 196.92, t1["pri1"][0], 196.92)
s.glabel("MAINS N", 216, 207.08, 180)
sw1l, sw1r = s.switch("SW1", "mains", 232, 207.08, lx=-4.2, ly=5.2)
s.wire(216, 207.08, sw1l, 207.08)
s.wire(sw1r, 207.08, t1["pri2"][0], 207.08)
s.text("T1 also has a 6.3 V 3 A heater winding and an earthed shield (not drawn); SEL1 is a link between 250, 230 and 200 V taps, shown at 230 V", 216, 221, 1.1)

for pin, label in [("ht_a", "HT_A"), ("ht_ct", "GND"), ("ht_b", "HT_B")]:
    x, y = t1[pin]
    s.wire(x, y, x + 6, y)
    s.glabel(label, x + 6, y, 0)

# EZ81 rectifier (pins 1 & 7 anodes, pin 3 cathode)
for x, ref, ht in [(294, "V6A", "HT_A"), (312, "V6B", "HT_B")]:
    s.glabel(ht, x, 182, 90)
    s.wire(x, 182, x, 187.38)
    s.diode_tube(ref, "EZ81", x, 195, lx=(-11.8 if ref == "V6A" else 6.0))
    s.wire(x, 202.62, x, 208)
s.wire(294, 208, 328, 208)
s.junction(312, 208)

# 8 H 120 mA choke flanked by CR1 (16+16 uF 450 V dual can)
l1l, l1r = s.choke("L1", "8H", 338, 208, lx=-3.6, ly=-7.6)
s.wire(328, 208, l1l, 208)
s.wire(l1r, 208, 358, 208)
cr1 = s.dualcan("CR1", "16+16u 450V", 338, 224, lx=4.6, ly=1.8)
s.junction(328, 208)
s.wire(328, 208, 328, 217)
s.wire(328, 217, cr1["a"][0], 217)
s.wire(cr1["a"][0], 217, cr1["a"][0], cr1["a"][1])
s.junction(350, 208)
s.wire(350, 208, 350, 217)
s.wire(350, 217, cr1["b"][0], 217)
s.wire(cr1["b"][0], 217, cr1["b"][0], cr1["b"][1])
s.gnd(cr1["com"][0], cr1["com"][1])

# Post-choke B+1 flag
s.junction(358, 208)
s.wire(358, 208, 358, 198)
s.glabel("B+1", 358, 198, 90)

# Two parallel 47k droppers off post-choke B+1 -> B+P (PI) and B+R (preamp/Vibravox)
s.wire(358, 208, 368, 208)
s.wire(368, 208, 368, 226)
s.junction(368, 208)
for y, dref, cref, rail in [
        (208, "RD1", "CF1", "B+P"),
        (226, "RD2", "CF2", "B+R")]:
    l, r = s.series_h("R", dref, "47k", 378, y)
    s.wire(368, y, l, y)
    s.wire(r, y, 404, y)
    s.junction(394, y)
    s.sym("C", cref, "8u 500V", 394, y + 5.81, lx=2.8)
    s.wire(394, y, 394, y + 2.0)
    s.gnd(394, y + 9.62)
    s.glabel(rail, 404, y, 0)

s.write(OUT)
print(f"wrote {OUT}")
