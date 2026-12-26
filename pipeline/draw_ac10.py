#!/usr/bin/env python3
"""Generate amps/ac10/schematic.kicad_sch from the stage-template library.

Values and topology per JMI drawing OS/008, "AC/10 AMPLIFIER No 3 (CIRCUIT)",
dated 9-9-60 (Issue 3, 14-9-64, The Jennings Organ Co.) — see amps/ac10/meta.yaml.
Redrawn from circuit facts; never a trace of a factory drawing.

Sheet layout (left to right, top to bottom):
  * Top left:    Channel 1 (Tremolo) — EF86 pentode preamp, 750k / (150k +
                 500k lin Tremolo Amplitude || 0.1u) screen divider, shared
                 1.5k || 25u 12V cathode (joined to V2A pin 7), four-stage
                 0.005u / 1M high-pass filter, and 500k log Tremolo Volume.
  * Middle left: Tremolo oscillator — ECF82 pentode half (V2A, pins 2/3/6/7),
                 330k / 0.05u / 330k LFO filter to EF86 anode, three-stage
                 0.01u phase-shift ladder (470k + 2M lin Speed, 1M + SPST
                 footswitch, 1M to ground).
  * Bottom left: Channel 2 (Normal) — ECF82 triode half (V2B, pins 1/8/9),
                 220k load, 820 ohm || 25u 12V cathode, 0.022u coupler and
                 500k log Normal Volume.
  * Top right:   12AX7 (ECC83) long-tailed-pair phase inverter (100k 5% loads,
                 1.2k cathode over 47k tail, no NFB), post-coupler differential
                 Top Cut Tone control (250k log + 0.005u), cathode-biased EL84
                 pair (220k 10% leaks, 1.5k grid stoppers, 100 ohm anode
                 stoppers, screens on post-choke B+1, shared 130 ohm 8W ||
                 50u 50V cathode) and 8k : 8/15 ohm output transformer (0 ohm
                 tap earthed).
  * Bottom right: Mains transformer (245/225/205/160/115 V taps, DPDT mains
                 switch, 300-0-300 V 120 mA HT, 6.3 V 3 A heaters, earthed
                 shield), EZ81 rectifier, 16+16 uF 450 V dual can flanking the
                 8 H 120 mA choke, and two separate 22k droppers with 8 uF
                 500 V decoupling cans (B+2 and B+3).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "ac10" / "schematic.kicad_sch"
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
s.note("JMI drawing OS/008 (9-9-60, Issue 3 of 14-9-64) prints no reference designators; designators here are functional. No bias supply and no negative feedback; both channels mix at opposite grids of the 12AX7 long-tailed pair.")
s.note("OS/008 prints 320 V at the EZ81 reservoir, 305 V on the post-choke rail (B+1) and EL84 screens, 60-160 V at V1 anode, 40-80 V at V1 screen (across Tremolo Amplitude). Voltages in blue are solved with the footswitch open and Tremolo Amplitude at minimum. Heaters (6.3 V · 3 A) are not drawn; OS/008 earths one side of the heater line at ECF82 pin 4. No mains fuse or pilot lamp appears on OS/008.")
s.note("OS/008 letters the mains switch D.P.D.T. but draws two poles with one throw each, and does not mark which side is live. The mains earth pin goes to chassis. T1 also has a 6.3 V 3 A heater winding and an earthed shield (not drawn).")
s.note("OS/008 marks no clockwise end on any control. Clockwise here is our reading: louder on Volumes, brighter (less cut) on Tone, faster on Speed, and deeper (lower EF86 screen voltage) on Tremolo Amplitude.")

# ====================== CHANNEL 1 — TREMOLO (EF86) =========================
s.caption("Channel 1 (Tremolo) — EF86 preamp & four-stage high-pass LFO filter", 14, 21, 1.6)
switched_inputs(["J1", "J2"], ["RIN1", "RIN2"], [34, 52], "RG1", 52)

v1 = s.pentode("V1", "EF86", 78, 44, lx=-15.2, ly=-9.2)
s.wire(52, 44, v1["g1"][0], 44)
s.junction(52, 44)
s.plate_load("RL1", "470k", v1["p"], "B+3")
TEE_EF = v1["p"][1] - 3.48  # 32.265 — EF86 anode tap

# EF86 anode -> LFO modulation port
s.junction(78, TEE_EF)
s.wire(78, TEE_EF, 64, TEE_EF)
s.glabel("EF86_P", 64, TEE_EF, 180)

# EF86 cathode (pin 3, g3 pin 8 strapped): 1.5k || 25u 12V, shared with V2A pin 7
s.wire(78, v1["k"][1], 78, 56)
s.wire(78, 56, 70, 56)
s.junction(78, 56)
s.glabel("EF86_K", 70, 56, 180)
s.shunt_rc("RK1", "1.5k", "CK1", "25u 12V", 78, 56)
s.text("g3 (pin 8) tied to k", 64, 72.5, 1.1)

# EF86 screen grid (pin 1): 750k from B+3, 150k down to Tremolo Amplitude (500k lin || 0.1u)
s.wire(v1["g2"][0], v1["g2"][1], 104, v1["g2"][1])
s.junction(104, v1["g2"][1])
s.sym("R", "RS1", "750k", 104, v1["g2"][1] - 3.81, lx=2.6)
s.wire(104, v1["g2"][1] - 7.62, 104, 26)
s.glabel("B+3", 104, 26, 90)
s.wire(104, v1["g2"][1], 104, 48)
s.sym("R", "RS2", "150k", 104, 51.81, lx=-11.2)
s.wire(104, 55.62, 104, 60)
s.junction(104, 60)
# VR1 (500k-B Tremolo Amplitude): pin 1 (CW) on RS2 foot, wiper (pin 2) + pin 3 (CCW) grounded -> CW = less R = deeper
s.sym("POT", "VR1", "500k-B amp", 104, 63.81, lx=-16.4, ly=1.8)
s.wire(109.08, 63.81, 109.08, 70)
s.wire(109.08, 70, 104, 70)
s.junction(104, 70)
s.wire(104, 67.62, 104, 72)
s.gnd(104, 72)
# CS1 (0.1u) in parallel with VR1 across RS2 foot to ground
s.wire(104, 60, 118, 60)
s.sym("C", "CS1", ".1u", 118, 63.81, lx=2.8)
s.wire(118, 67.62, 118, 72)
s.gnd(118, 72)

# Four-stage 0.005u / 1M high-pass filter stripping LFO thump -> Tremolo Volume
s.wire(78, TEE_EF, 126, TEE_EF)
hp_x = 126
for cref, rref in [("CHP1", "RHP1"), ("CHP2", "RHP2"), ("CHP3", "RHP3")]:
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
s.wire(cr4, TEE_EF, 198, TEE_EF)
s.wire(198, TEE_EF, 198, TEE_EF + 4)
s.sym("POT", "VR2", "500k-A vol", 198, TEE_EF + 7.81, lx=-14.5, ly=1.8)
s.wire(198, TEE_EF + 11.62, 198, TEE_EF + 15.0)
s.gnd(198, TEE_EF + 15.0)
s.wire(203.08, TEE_EF + 7.81, 210, TEE_EF + 7.81)
s.glabel("TREM VOL", 210, TEE_EF + 7.81, 0)

# ================= TREMOLO OSCILLATOR — ECF82 PENTODE (V2A) ================
s.caption("Tremolo oscillator — ECF82 pentode half (V2A, pins 2/3/6/7)", 14, 92, 1.6)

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

# V2A: ECF82 pentode half (unit=1: pin 6 plate, pin 3 g2, pin 2 g1, pin 7 k+g3)
v2a = s.pentode("V2A", "ECF82", 88, 128, unit=1, lx=-15.4, ly=-9.2)
s.wire(88, v2a["p"][1], 88, Y_MOD)
s.junction(88, Y_MOD)
s.sym("R", "RO1", "220k", 88, Y_MOD - 5.81, lx=2.6)
s.wire(88, Y_MOD, 88, Y_MOD - 2.0)
s.wire(88, Y_MOD - 9.62, 88, 96)
s.glabel("B+3", 88, 96, 90)
# V2A cathode (pin 7) joins EF86 cathode (pin 3, RK1 || CK1)
s.wire(88, v2a["k"][1], 88, 140)
s.wire(88, 140, 76, 140)
s.glabel("EF86_K", 76, 140, 180)
# V2A grid (pin 2) fed by phase-shift oscillator feedback
s.wire(v2a["g1"][0], 128, 72, 128)
s.glabel("OSC_G1", 72, 128, 180)
# V2A screen (pin 3): 330k / 100k voltage divider from B+3 to ground
s.wire(v2a["g2"][0], v2a["g2"][1], 106, v2a["g2"][1])
s.junction(106, v2a["g2"][1])
s.sym("R", "ROS1", "330k", 106, v2a["g2"][1] - 5.81, lx=2.6)
s.wire(106, v2a["g2"][1], 106, v2a["g2"][1] - 2.0)
s.wire(106, v2a["g2"][1] - 9.62, 106, 114)
s.glabel("B+3", 106, 114, 90)
s.sym("R", "ROS2", "100k", 106, v2a["g2"][1] + 5.81, lx=2.6)
s.wire(106, v2a["g2"][1], 106, v2a["g2"][1] + 2.0)
s.gnd(106, v2a["g2"][1] + 9.62)

# Three-stage 0.01u phase-shift ladder from V2A plate (pin 6) -> OSC_G1 (pin 2)
s.wire(88, Y_MOD, 124, Y_MOD)
cp1l, cp1r = s.series_h("C", "CP1", ".01u", 130, Y_MOD)
s.wire(124, Y_MOD, cp1l, Y_MOD)
s.wire(cp1r, Y_MOD, 142, Y_MOD)
s.junction(142, Y_MOD)

# Leg 1: RP1 470k + VR3 2M lin Tremolo Speed (pin 1 CW on RP1, wiper+pin 3 grounded -> CW = faster)
s.wire(142, Y_MOD, 142, 115)
s.sym("R", "RP1", "470k", 142, 118.81, lx=-11.2)
s.wire(142, 122.62, 142, 129)
s.sym("POT", "VR3", "2M-B speed", 142, 132.81, lx=-16.4, ly=1.8)
s.wire(147.08, 132.81, 147.08, 138.0)
s.wire(147.08, 138.0, 142, 138.0)
s.junction(142, 138.0)
s.wire(142, 136.62, 142, 141.0)
s.gnd(142, 141.0)

# Leg 2: CP2 .01u -> RP2 1M -> SW2 (On-Off Tremolo Footswitch) -> GND
cp2l, cp2r = s.series_h("C", "CP2", ".01u", 154, Y_MOD)
s.wire(142, Y_MOD, cp2l, Y_MOD)
s.wire(cp2r, Y_MOD, 166, Y_MOD)
s.junction(166, Y_MOD)
s.wire(166, Y_MOD, 166, 118)
s.sym("R", "RP2", "1M", 166, 121.81, lx=2.6)
s.wire(166, 125.62, 166, 142)
sw2l, sw2r = s.switch("SW2", "tremolo fsw", 178, 142, lx=-5.0, ly=5.4)
s.wire(166, 142, sw2l, 142)
s.wire(sw2r, 142, 190, 142)
s.wire(190, 142, 190, 146)
s.gnd(190, 146)

# Leg 3: CP3 .01u -> OSC_G1 + RP3 1M straight to GND (OS/008 returns only RP2 through SW2)
cp3l, cp3r = s.series_h("C", "CP3", ".01u", 180, Y_MOD)
s.wire(166, Y_MOD, cp3l, Y_MOD)
s.wire(cp3r, Y_MOD, 196, Y_MOD)
s.wire(196, Y_MOD, 196, 118)
s.junction(196, 114)
s.wire(196, 114, 204, 114)
s.glabel("OSC_G1", 204, 114, 0)
s.sym("R", "RP3", "1M", 196, 121.81, lx=2.6)
s.wire(196, 125.62, 196, 130)
s.gnd(196, 130)

# ================= CHANNEL 2 — NORMAL (ECF82 TRIODE V2B) ===================
s.caption("Channel 2 (Normal) — ECF82 triode half (V2B, pins 1/8/9)", 14, 173, 1.6)
switched_inputs(["J3", "J4"], ["RIN3", "RIN4"], [186, 204], "RG2", 52)

v2b = s.triode("V2B", "ECF82", 88, 196, unit=2, lx=-14.6, ly=-8.4)
s.wire(52, 196, v2b["g"][0], 196)
s.junction(52, 196)
s.plate_load("RL2", "220k", v2b["p"], "B+3")
TEE_C2 = v2b["p"][1] - 3.48  # V2B anode tap

# V2B cathode (pin 8): 820 ohm || 25u 12V
s.wire(88, v2b["k"][1], 88, 208)
s.shunt_rc("RK2", "820", "CK2", "25u 12V", 88, 208)

# V2B anode -> CO1 .022u -> VR4 500k log Normal Volume
s.junction(88, TEE_C2)
cl1, cr1 = s.series_h("C", "CO1", ".022u", 118, TEE_C2)
s.wire(88, TEE_C2, cl1, TEE_C2)
s.wire(cr1, TEE_C2, 146, TEE_C2)
s.wire(146, TEE_C2, 146, TEE_C2 + 4)
s.sym("POT", "VR4", "500k-A vol", 146, TEE_C2 + 7.81, lx=6.2, ly=3.6)
s.wire(146, TEE_C2 + 11.62, 146, TEE_C2 + 15.0)
s.gnd(146, TEE_C2 + 15.0)
s.wire(151.08, TEE_C2 + 7.81, 166, TEE_C2 + 7.81)
s.glabel("NORM VOL", 166, TEE_C2 + 7.81, 0)

# ================= PHASE INVERTER — 12AX7 LONG-TAILED PAIR =================
s.caption("Phase inverter — 12AX7 (ECC83) long-tailed pair & differential Tone Cut", 224, 21, 1.6)
s.glabel("TREM VOL", 224, 58, 180)
s.wire(224, 58, 230, 58)
cl, cr = s.series_h("C", "CIN1", ".01u", 238, 58)
s.wire(230, 58, cl, 58)
s.wire(cr, 58, 250, 58)

s.glabel("NORM VOL", 224, 104, 180)
s.wire(224, 104, 230, 104)
cl, cr = s.series_h("C", "CIN2", ".01u", 238, 104)
s.wire(230, 104, cl, 104)
s.wire(cr, 104, 250, 104)

# OS/008 assigns pins 6/7/8 (unit=1, V3A) to the upper Tremolo side and pins 1/2/3 (unit=2, V3B) to the lower Normal side
v3a = s.triode("V3A", "12AX7", 264, 58, unit=1)
v3b = s.triode("V3B", "12AX7", 264, 104, unit=2)
s.junction(250, 58)
s.wire(250, 58, v3a["g"][0], 58)
s.junction(250, 104)
s.wire(250, 104, v3b["g"][0], 104)
s.plate_load("RLA", "100k 5%", v3a["p"], "B+2")
s.plate_load("RLB", "100k 5%", v3b["p"], "B+2")
TEE_A, TEE_B = v3a["p"][1] - 3.48, v3b["p"][1] - 3.48

# Both 1M grid leaks return to tail junction J3 between RTAIL (1.2k) and RT2 (47k)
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
s.sym("R", "RTAIL", "1.2k", 278, 72.19)
s.junction(278, 76)
s.sym("R", "RT2", "47k", 278, 79.81)
s.gnd(278, 83.62)

# ==================== OUTPUT — 2x EL84 + TONE CUT + 100 OHM ANODE STOPPERS ==
s.caption("Output — EL84 pair, 100 ohm anode stoppers, 130 ohm 8W cathode, 8k OT", 312, 21, 1.6)
# PI couplers CC1/CC2 (.05u) -> post-coupler differential Tone Cut (VR5 250k-A + CTC .005u) -> EL84 grids
el_plates = {}
for tee, cref, vref, glref, stref, g1y in [
        (TEE_A, "CC1", "V4", "RGL1", "RST1", 50),
        (TEE_B, "CC2", "V5", "RGL2", "RST2", 110)]:
    s.wire(264, tee, 286, tee)
    s.junction(264, tee)
    cl, cr = s.series_h("C", cref, ".05u", 292, tee)
    s.wire(286, tee, cl, tee)
    s.wire(cr, tee, 322, tee)
    s.wire(322, tee, 322, g1y)
    s.junction(322, g1y)
    s.sym("R", glref, "220k 10%", 322, g1y + 5.81, lx=-14.6)
    s.wire(322, g1y, 322, g1y + 2.0)
    s.gnd(322, g1y + 9.62)
    l, r = s.series_h("R", stref, "1.5k", 332, g1y)
    s.wire(322, g1y, l, g1y)
    p = s.pentode(vref, "EL84", 348, g1y, lx=-15.4, ly=-12.4)
    s.wire(r, g1y, p["g1"][0], g1y)
    # screen grid (pin 9) tied straight to post-choke B+1
    s.wire(p["g2"][0], p["g2"][1], 364, p["g2"][1])
    s.glabel("B+1", 364, p["g2"][1], 0)
    el_plates[vref] = p["p"]

# Differential Tone Cut across the post-CC1/CC2 grid-drive lines (x = 304)
# VR5 (250k-A log Tone): wiper (pin 2) strapped to pin 1 (CW, top) so CW = higher R = brighter / less cut (our reading)
s.junction(304, TEE_A)
s.wire(304, TEE_A, 304, 60)
s.sym("POT", "VR5", "250k-A tone", 304, 63.81, lx=-16.4, ly=1.8)
s.wire(309.08, 63.81, 309.08, 58.0)
s.wire(309.08, 58.0, 304, 58.0)
s.junction(304, 58.0)
s.wire(304, 67.62, 304, 76)
s.sym("C", "CTC", ".005u", 304, 79.81, lx=-11.2)
s.wire(304, 83.62, 304, TEE_B)
s.junction(304, TEE_B)

# Shared EL84 cathode: 130 ohm 8W || 50 uF 50V
s.wire(348, 56.985, 348, 62)
s.wire(348, 62, 360, 62)
s.wire(348, 116.985, 348, 122)
s.wire(348, 122, 360, 122)
s.wire(360, 62, 360, 128)
s.junction(360, 122)
s.sym("R", "RKO", "130 8W", 360, 131.81, lx=-13.8, ly=-0.4)
s.sym("C", "CKO", "50u 50V", 370.0, 131.81, lx=2.8, ly=-0.4)
s.wire(360, 128, 370.0, 128)
s.wire(360, 135.62, 370.0, 135.62)
s.gnd(360, 135.62)

# Anode stoppers RA1/RA2 (100 ohm) -> Output Transformer T2 (8k : 8/15 ohm, 0 ohm tap grounded)
t2 = s.ot_pp("T2", "8k : 8/15 ohm", 404, 74)
# V4 plate (top) -> RA1 100 -> T2 primary A
s.wire(348, el_plates["V4"][1], 348, 36)
ra1l, ra1r = s.series_h("R", "RA1", "100", 370, 36)
s.wire(348, 36, ra1l, 36)
s.wire(ra1r, 36, 388, 36)
s.wire(388, 36, 388, t2["pri_a"][1])
s.wire(388, t2["pri_a"][1], t2["pri_a"][0], t2["pri_a"][1])

# V5 plate (bottom) -> RA2 100 -> T2 primary B
s.wire(348, el_plates["V5"][1], 348, 98)
ra2l, ra2r = s.series_h("R", "RA2", "100", 370, 98)
s.wire(348, 98, ra2l, 98)
s.wire(ra2r, 98, 388, 98)
s.wire(388, 98, 388, t2["pri_b"][1])
s.wire(388, t2["pri_b"][1], t2["pri_b"][0], t2["pri_b"][1])

# T2 primary centre tap -> post-choke B+1
s.wire(t2["ct"][0], t2["ct"][1], 380, t2["ct"][1])
s.glabel("B+1", 380, t2["ct"][1], 180)

# T2 secondary: 15 ohm & 8 ohm taps brought out, 0 ohm tap grounded per OS/008
s.wire(t2["sec_h"][0], t2["sec_h"][1], 420, t2["sec_h"][1])
s.glabel("SPK 15R", 420, t2["sec_h"][1], 0)
s.wire(t2["sec_c"][0], t2["sec_c"][1], 418, t2["sec_c"][1])
s.wire(418, t2["sec_c"][1], 418, t2["sec_c"][1] + 5.0)
s.gnd(418, t2["sec_c"][1] + 5.0)
s.text("8 ohm mid-tap also brought out; 0 ohm tap earthed on OS/008", 378, 90, 1.05)

# ======================= POWER SUPPLY — EZ81 + 8H CHOKE ====================
s.caption("Power — 300-0-300 V 120 mA HT, EZ81 rectifier, 8 H choke, two 22k droppers",
          212, 173, 1.6)

# Mains primary: DPDT mains switch (SW1A/SW1B) + voltage tap selector SEL1 (245/225/205/160/115 V)
s.glabel("MAINS L", 212, 196.92, 180)
sw1al, sw1ar = s.switch("SW1A", "mains A", 224, 196.92, lx=-4.4, ly=-6.4)
s.wire(212, 196.92, sw1al, 196.92)
sl, sr = s.switch("SEL1", "245-115V", 242, 196.92, lx=-5.2, ly=-6.4)
s.wire(sw1ar, 196.92, sl, 196.92)
t1 = s.pt("T1", "300-0-300 V", 264, 202, lx=-8.5, ly=-13.8)
s.wire(sr, 196.92, t1["pri1"][0], 196.92)
s.glabel("MAINS N", 212, 207.08, 180)
sw1bl, sw1br = s.switch("SW1B", "mains B", 224, 207.08, lx=-4.4, ly=5.2)
s.wire(212, 207.08, sw1bl, 207.08)
s.wire(sw1br, 207.08, t1["pri2"][0], 207.08)
s.text("SW1A/SW1B: ganged mains switch. SEL1 selects 245 / 225 / 205 / 160 / 115 V taps (shown at 225 V).", 212, 224, 1.1)

for pin, label in [("ht_a", "HT_A"), ("ht_ct", "GND"), ("ht_b", "HT_B")]:
    x, y = t1[pin]
    s.wire(x, y, x + 6, y)
    s.glabel(label, x + 6, y, 0)

# EZ81 rectifier (pins 1 & 7 anodes, pin 3 cathode)
for x, ref, ht in [(302, "V6A", "HT_A"), (320, "V6B", "HT_B")]:
    s.glabel(ht, x, 182, 90)
    s.wire(x, 182, x, 187.38)
    s.diode_tube(ref, "EZ81", x, 195, lx=(-11.8 if ref == "V6A" else 6.0))
    s.wire(x, 202.62, x, 208)
s.wire(302, 208, 336, 208)
s.junction(320, 208)

# 8 H 120 mA choke flanked by CR1 (16+16 uF 450 V dual can)
l1l, l1r = s.choke("L1", "8H", 346, 208, lx=-3.6, ly=-7.6)
s.wire(336, 208, l1l, 208)
s.wire(l1r, 208, 366, 208)
cr1 = s.dualcan("CR1", "16+16u 450V", 346, 224, lx=4.6, ly=1.8)
s.junction(336, 208)
s.wire(336, 208, 336, 217)
s.wire(336, 217, cr1["a"][0], 217)
s.wire(cr1["a"][0], 217, cr1["a"][0], cr1["a"][1])
s.junction(358, 208)
s.wire(358, 208, 358, 217)
s.wire(358, 217, cr1["b"][0], 217)
s.wire(cr1["b"][0], 217, cr1["b"][0], cr1["b"][1])
s.gnd(cr1["com"][0], cr1["com"][1])

# Post-choke B+1 flag
s.junction(366, 208)
s.wire(366, 208, 366, 198)
s.glabel("B+1", 366, 198, 90)

# Two separate 22k droppers off post-choke B+1 -> B+2 (PI, 280V) and B+3 (preamp/osc, 255V)
s.wire(366, 208, 376, 208)
s.wire(376, 208, 376, 226)
s.junction(376, 208)
for y, dref, cref, rail in [
        (208, "RD1", "CF1", "B+2"),
        (226, "RD2", "CF2", "B+3")]:
    l, r = s.series_h("R", dref, "22k", 386, y)
    s.wire(376, y, l, y)
    s.wire(r, y, 414, y)
    s.junction(402, y)
    s.sym("C", cref, "8u 500V", 402, y + 5.81, lx=2.8)
    s.wire(402, y, 402, y + 2.0)
    s.gnd(402, y + 9.62)
    s.glabel(rail, 414, y, 0)

s.write(OUT)
print(f"wrote {OUT}")
