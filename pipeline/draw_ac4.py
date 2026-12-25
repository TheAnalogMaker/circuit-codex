#!/usr/bin/env python3
"""Generate amps/ac4/schematic.kicad_sch from the stage-template library.

Values and reference designators per JMI factory drawing OS/051, "AC4 AMPLIFIER
& DOMINO NORMAL" (Issue 2) — see amps/ac4/meta.yaml. Redrawn
from circuit facts — never a trace of a factory drawing.

Three horizontal bands:
  1. Audio path (top): input jacks J1/J2 (R1/R2 100k, R5 1M) -> V1
     (EF86 pentode, R6 220k plate, R4 5.5M / C1 0.1u screen, R7 1.5k || C2 25u
     cathode) -> C3 (0.05u) -> Tone cut (C11 0.001u, RV2 1M log rheostat,
     clockwise lug open) & Volume (RV3 1M log) -> R16 (5.6k) -> V4 (EL84 single-ended,
     R17 180 || C12 25u cathode) -> T2 (5k:3 SE OT) -> 3 ohm 8-inch speaker.
  2. Tremolo (middle): V2A (12AX7 unit 2, pins 1/2/3) direct-coupled cathode
     follower feeding R8 (100k) into V1's cathode (TREM_K); V2B (12AX7 unit 1,
     pins 6/7/8) three-stage RC phase-shift oscillator (C6/C7/C8, VR1+R11 Speed,
     R13, R14, R10 10M bleed from B+2, footswitch SW3 grounding C7/C8/R13).
  3. Power supply (bottom): mains switch SW1a/SW1b (DPST, ganged to RV2) and voltage
     selector SW2 (115/230 V) -> T1 (250-0-250 V HT, 6.5 V 2 A heaters) -> V3
     (EZ80, pin 7 upper anode, pin 1 lower anode, pin 3 cathode) -> C10 (32u)
     reservoir -> R15 (1k 5W) -> C9 (32u, B+1 270 V) -> R3 (22k) -> C4 (8u,
     B+2 260 V).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "ac4" / "schematic.kicad_sch"
s = Sch()

# ============================= NOTES BAND ==================================
s.note("Reference designators R1–R17, C1–C12, VR1, RV2, RV3 and V1–V4 follow "
       "JMI drawing OS/051 (Issue 2). Pin numbers on V1 (EF86), "
       "V2 (12AX7: V2A pins 1/2/3, V2B pins 6/7/8), V3 (EZ80: pins 7, 1, 3) and "
       "V4 (EL84) are the ones it prints; it numbers V1's suppressor pin 8 but wires nothing to it.")
s.note("V2B plate (pin 6) couples directly to V2A grid (pin 2); the short vertical "
       "segment between their horizontal stubs dropped out on the OS/051 scan and "
       "is restored here. V2A's cathode injects ~1.6 mA through R8 (100 kΩ) into "
       "V1's cathode, providing both V1's resting bias and cathode-modulated tremolo.")
s.note("Clockwise is louder (RV3), brighter (RV2, clockwise lug open) and faster (VR1): our reading, "
       "OS/051 marks no direction. R17's middle digit is unclear: 180 Ω or 150 Ω. VR1's taper is unreadable.")
s.note("Closing SW3 grounds C7–C8–R13 and stops the tremolo; OS/051 letters that contact ON. "
       "T1 also carries a 6.5 V 2 A heater winding, centre tap grounded (heaters not drawn).")
s.note("SW1a and SW1b are one switch, ganged to Tone RV2. SW2 is drawn at 230 V; its other contact "
       "goes to a 115 V tap on the same primary, not drawn here. OS/051 draws no mains fuse.")

# ===================== BAND 1 — AUDIO PATH (TOP) ===========================
s.caption("Audio path — inputs, V1 (EF86), Tone / Volume, V4 (EL84) and 5 kΩ : 3 Ω output",
          14, 24, 1.5)

JX = 22.0
# J1 (Input 1): tip -> R1 100k -> V1 grid, sleeve -> GND. OS/051 draws two
# contacts per jack and no shunt contact.
j1 = s.jack("J1", "1/4 in", JX, 56.54, mirror=True, lx=-11.2, ly=-1.0)
l, r = s.series_h("R", "R1", "100k", 44.0, 54.0)
s.wire(j1["tip"][0], 54.0, l, 54.0)
s.wire(r, 54.0, 58.0, 54.0)
s.wire(j1["sleeve"][0], j1["sleeve"][1], 32.0, j1["sleeve"][1])
s.wire(32.0, j1["sleeve"][1], 32.0, 62.5)
s.gnd(32.0, 62.5)

# J2 (Input 2): tip -> R2 100k -> V1 grid, sleeve -> GND
j2 = s.jack("J2", "1/4 in", JX, 76.54, mirror=True, lx=-11.2, ly=-1.0)
l, r = s.series_h("R", "R2", "100k", 44.0, 74.0)
s.wire(j2["tip"][0], 74.0, l, 74.0)
s.wire(r, 74.0, 58.0, 74.0)
s.wire(j2["sleeve"][0], j2["sleeve"][1], 32.0, j2["sleeve"][1])
s.wire(32.0, j2["sleeve"][1], 32.0, 82.5)
s.gnd(32.0, 82.5)

# Grid bus (x = 58) with 1 MOhm grid leak R5
s.wire(58.0, 54.0, 58.0, 78.0)
s.junction(58.0, 64.0)
s.junction(58.0, 74.0)
s.sym("R", "R5", "1M", 58.0, 81.81, lx=-9.4)
s.gnd(58.0, 85.62)

# V1 (EF86) pentode preamp
v1 = s.pentode("V1", "EF86", 76.0, 64.0, lx=-16.4, ly=-9.6)
s.wire(58.0, 64.0, v1["g1"][0], 64.0)

# V1 plate: R6 (220k) to B+2, tee at y = 49.0 to C3
TEE = 49.0
s.wire(76.0, v1["p"][1], 76.0, TEE)
s.junction(76.0, TEE)
s.sym("R", "R6", "220k", 76.0, 42.0)
s.wire(76.0, TEE, 76.0, 45.81)
s.wire(76.0, 38.19, 76.0, 33.0)
s.glabel("B+2", 76.0, 33.0, 90)

# V1 screen (pin 1): R4 (5.5M) from B+2, C1 (0.1u) to GND
g2x = 96.0
g2y = v1["g2"][1]                      # 62.73
s.wire(v1["g2"][0], g2y, g2x, g2y)
s.junction(g2x, g2y)
s.sym("R", "R4", "5.5M", g2x, 42.0)
s.wire(g2x, g2y, g2x, 45.81)           # crosses TEE=49.0 cleanly below R4 body
s.wire(g2x, 38.19, g2x, 33.0)
s.glabel("B+2", g2x, 33.0, 90)
s.sym("C", "C1", "0.1u", g2x, 69.5)
s.wire(g2x, g2y, g2x, 65.69)
s.gnd(g2x, 73.31)

# V1 cathode (pin 3): R7 (1.5k) || C2 (25u), plus TREM_K feed from V2A/R8
KY1 = 81.0
s.wire(76.0, v1["k"][1], 76.0, KY1)
s.junction(76.0, KY1)
s.sym("R", "R7", "1.5k", 76.0, 86.5)
s.wire(76.0, KY1, 76.0, 82.69)
s.gnd(76.0, 90.31)
s.wire(76.0, KY1, 90.0, KY1)
s.junction(90.0, KY1)
s.sym("C", "C2", "25u", 90.0, 86.5)
s.wire(90.0, KY1, 90.0, 82.69)
s.gnd(90.0, 90.31)
s.wire(90.0, KY1, 114.0, KY1)
s.glabel("TREM_K", 114.0, KY1, 0)

# C3 (0.05u) -> Tone (C11 0.001u + RV2 1M log rheostat) and Volume (RV3 1M log)
cl, cr = s.series_h("C", "C3", "0.05u", 122.0, TEE)
s.wire(76.0, TEE, cl, TEE)
s.wire(cr, TEE, 142.0, TEE)
s.junction(142.0, TEE)

# Tone branch: C11 (0.001u) -> RV2 (1M log, pin 3 on C11, pin 2 wiper -> GND, pin 1 open).
# Wiper at the C11 end grounds C11 outright (dullest); at the open end 1 MOhm is in
# series (brightest). So the open end is the clockwise lug, pin 1: our reading.
s.sym("C", "C11", "0.001u", 142.0, 58.0, lx=-12.0)
s.wire(142.0, TEE, 142.0, 54.19)
s.sym("POT", "RV2", "1M log", 142.0, 74.0, lx=-13.0, mirror="x")
s.wire(142.0, 61.81, 142.0, 70.19)
# RV2 wiper (pin 2 at 147.08, 74.0) to ground; the far lug is left open per OS/051
s.wire(147.08, 74.0, 152.0, 74.0)
s.wire(152.0, 74.0, 152.0, 81.0)
s.gnd(152.0, 81.0)

# Volume branch: RV3 (1M log) -> R16 (5.6k) -> V4 (EL84) grid (pin 2)
s.wire(142.0, TEE, 170.0, TEE)
s.sym("POT", "RV3", "1M log", 170.0, 64.0, lx=-13.0)
s.wire(170.0, TEE, 170.0, 60.19)
s.wire(170.0, 67.81, 170.0, 74.0)
s.gnd(170.0, 74.0)

l, r = s.series_h("R", "R16", "5.6k", 190.0, 64.0)
s.wire(175.08, 64.0, l, 64.0)

# V4 (EL84) single-ended output stage
v4 = s.pentode("V4", "EL84", 216.0, 64.0, lx=-15.4, ly=-12.0)
s.wire(r, 64.0, v4["g1"][0], 64.0)

# V4 cathode (pin 3): R17 (180) || C12 (25u 12V)
KY4 = 81.0
s.wire(216.0, v4["k"][1], 216.0, KY4)
s.junction(216.0, KY4)
s.sym("R", "R17", "180", 216.0, 86.5)
s.wire(216.0, KY4, 216.0, 82.69)
s.gnd(216.0, 90.31)
s.wire(216.0, KY4, 230.0, KY4)
s.sym("C", "C12", "25u", 230.0, 86.5)
s.wire(230.0, KY4, 230.0, 82.69)
s.gnd(230.0, 90.31)

# V4 screen (pin 9) straight to B+1 (270 V)
s.wire(v4["g2"][0], v4["g2"][1], 238.0, v4["g2"][1])
s.glabel("B+1", 238.0, v4["g2"][1], 0)

# V4 plate (pin 7) -> T2 (single-ended 5 kOhm : 3 Ohm output transformer)
t2 = s.ot_se("T2", "SE 5k:3", 268.0, 48.0)
s.wire(216.0, v4["p"][1], 216.0, t2["pri_p"][1])
s.wire(216.0, t2["pri_p"][1], t2["pri_p"][0], t2["pri_p"][1])
s.wire(t2["pri_b"][0], t2["pri_b"][1], 246.0, t2["pri_b"][1])
s.glabel("B+1", 246.0, t2["pri_b"][1], 180)
s.wire(t2["sec_h"][0], t2["sec_h"][1], 288.0, t2["sec_h"][1])
s.glabel("SPKR", 288.0, t2["sec_h"][1], 0)
s.wire(t2["sec_c"][0], t2["sec_c"][1], 284.0, t2["sec_c"][1])
s.wire(284.0, t2["sec_c"][1], 284.0, 56.0)
s.gnd(284.0, 56.0)

# ================== BAND 2 — TREMOLO (V2A + V2B, 12AX7) ====================
s.caption("Tremolo — V2A cathode-follower modulator & V2B phase-shift oscillator (12AX7)",
          14, 108, 1.5)

# V2A (12AX7 unit 2: pins 1 plate, 2 grid, 3 cathode per OS/051)
v2a = s.triode("V2A", "12AX7", 76.0, 148.0, unit=2)
s.wire(76.0, v2a["p"][1], 76.0, 124.0)
s.glabel("B+1", 76.0, 124.0, 90)
# V2A cathode -> R8 (100k) -> TREM_K (V1 cathode)
s.wire(76.0, v2a["k"][1], 76.0, 164.0)
l, r = s.series_h("R", "R8", "100k", 54.0, 164.0)
s.wire(r, 164.0, 76.0, 164.0)
s.wire(34.0, 164.0, l, 164.0)
s.glabel("TREM_K", 34.0, 164.0, 180)

# V2B (12AX7 unit 1: pins 6 plate, 7 grid, 8 cathode per OS/051)
v2b = s.triode("V2B", "12AX7", 118.0, 148.0, unit=1)
# V2B plate -> R9 (220k) to B+1, direct-coupled left to V2A grid, right to C6
P2Y = 135.0
s.wire(118.0, v2b["p"][1], 118.0, P2Y)
s.junction(118.0, P2Y)
s.sym("R", "R9", "220k", 118.0, 127.0)
s.wire(118.0, P2Y, 118.0, 130.81)
s.wire(118.0, 123.19, 118.0, 118.0)
s.glabel("B+1", 118.0, 118.0, 90)

# Direct coupling: V2B plate (118, P2Y) -> V2A grid (68.38, 148)
# Crosses V2A plate wire cleanly at (76, P2Y), well clear of V2A body & B+1 flag.
s.wire(118.0, P2Y, 56.0, P2Y)
s.wire(56.0, P2Y, 56.0, 148.0)
s.wire(56.0, 148.0, v2a["g"][0], 148.0)

# V2B cathode: R12 (3.3k) || C5 (25u)
KY2B = 162.0
s.wire(118.0, v2b["k"][1], 118.0, KY2B)
s.junction(118.0, KY2B)
s.sym("R", "R12", "3.3k", 118.0, 167.5)
s.wire(118.0, KY2B, 118.0, 163.69)
s.gnd(118.0, 171.31)
s.wire(118.0, KY2B, 132.0, KY2B)
s.sym("C", "C5", "25u", 132.0, 167.5)
s.wire(132.0, KY2B, 132.0, 163.69)
s.gnd(132.0, 171.31)

# 3-stage phase-shift ladder off V2B plate (P2Y = 135.0)
cl, cr = s.series_h("C", "C6", "0.02u", 142.0, P2Y)
s.wire(118.0, P2Y, cl, P2Y)
X_PS1 = 160.0
s.wire(cr, P2Y, X_PS1, P2Y)
s.junction(X_PS1, P2Y)

# Stage 1 shunt: VR1 (1M Speed, top on X_PS1, foot grounded, wiper -> R11 220k -> GND)
s.sym("POT", "VR1", "1M", X_PS1, 152.0, lx=-11.0)
s.wire(X_PS1, P2Y, X_PS1, 148.19)
s.wire(X_PS1, 155.81, X_PS1, 168.0)
s.junction(X_PS1, 168.0)
s.wire(X_PS1, 168.0, X_PS1, 171.0)
s.gnd(X_PS1, 171.0)
# VR1 wiper (X_PS1 + 5.08, 152.0) -> R11 (220k) -> VR1 foot / GND
s.wire(X_PS1 + 5.08, 152.0, 176.0, 152.0)
s.sym("R", "R11", "220k", 176.0, 160.0)
s.wire(176.0, 152.0, 176.0, 156.19)
s.wire(176.0, 163.81, 176.0, 168.0)
s.wire(176.0, 168.0, X_PS1, 168.0)

# Stage 2: C7 (0.01u) -> junction X_PS2 (R13 1M to GND, R10 10M from B+2, SW3 footswitch to GND)
cl, cr = s.series_h("C", "C7", "0.01u", 188.0, P2Y)
s.wire(X_PS1, P2Y, cl, P2Y)
X_PS2 = 212.0
s.wire(cr, P2Y, X_PS2, P2Y)
s.junction(X_PS2, P2Y)
s.sym("R", "R13", "1M", X_PS2, 152.0)
s.wire(X_PS2, P2Y, X_PS2, 148.19)
s.gnd(X_PS2, 155.81)

# R10 (10M from B+2) and SW3 (footswitch to GND) join at (X_PS2, 118.0)
Y_FS = 118.0
s.wire(X_PS2, P2Y, X_PS2, Y_FS)
s.junction(X_PS2, Y_FS)
l, r = s.series_h("R", "R10", "10M", 190.0, Y_FS)
s.wire(r, Y_FS, X_PS2, Y_FS)
s.wire(172.0, Y_FS, l, Y_FS)
s.glabel("B+2", 172.0, Y_FS, 180)
sl, sr = s.switch("SW3", "SPST", 232.0, Y_FS)
s.wire(X_PS2, Y_FS, sl, Y_FS)
s.wire(sr, Y_FS, 246.0, Y_FS)
s.wire(246.0, Y_FS, 246.0, 124.0)
s.gnd(246.0, 124.0)

# Stage 3: C8 (0.01u) -> junction X_PS3 (R14 1M to GND, feedback return to V2B grid)
cl, cr = s.series_h("C", "C8", "0.01u", 236.0, P2Y)
s.wire(X_PS2, P2Y, cl, P2Y)
X_PS3 = 262.0
s.wire(cr, P2Y, X_PS3, P2Y)
s.junction(X_PS3, P2Y)
s.sym("R", "R14", "1M", X_PS3, 152.0)
s.wire(X_PS3, P2Y, X_PS3, 148.19)
s.gnd(X_PS3, 155.81)

# Feedback return from (X_PS3, P2Y) cleanly under the entire tremolo row -> V2B grid
Y_FB = 182.0
s.wire(X_PS3, P2Y, 276.0, P2Y)
s.wire(276.0, P2Y, 276.0, Y_FB)
s.wire(276.0, Y_FB, 100.0, Y_FB)
s.wire(100.0, Y_FB, 100.0, 148.0)
s.wire(100.0, 148.0, v2b["g"][0], 148.0)

# ================== BAND 3 — POWER SUPPLY (BOTTOM) =========================
s.caption("Power supply — 250-0-250 V HT, V3 (EZ80), 32 µF / 1 kΩ 5 W / 32 µF (270 V) and 22 kΩ / 8 µF (260 V)",
          14, 198, 1.5)

pt = s.pt("T1", "250-0-250 V", 86.0, 224.0)
sl1, sr1 = s.switch("SW1a", "DPST", 38.0, pt["pri1"][1])
sn1, sn2 = s.switch("SW1b", "DPST", 38.0, pt["pri2"][1])
sl2, sr2 = s.switch("SW2", "115/230V", 60.0, pt["pri1"][1])
s.glabel("MAINS L", 22.0, pt["pri1"][1], 180)
s.wire(22.0, pt["pri1"][1], sl1, pt["pri1"][1])
s.wire(sr1, pt["pri1"][1], sl2, pt["pri1"][1])
s.wire(sr2, pt["pri1"][1], pt["pri1"][0], pt["pri1"][1])
s.glabel("MAINS N", 22.0, pt["pri2"][1], 180)
s.wire(22.0, pt["pri2"][1], sn1, pt["pri2"][1])
s.wire(sn2, pt["pri2"][1], pt["pri2"][0], pt["pri2"][1])

# HT secondary
s.wire(pt["ht_a"][0], pt["ht_a"][1], 106.0, pt["ht_a"][1])
s.glabel("HT_A", 106.0, pt["ht_a"][1], 0)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], 102.0, pt["ht_ct"][1])
s.gnd(102.0, pt["ht_ct"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], 106.0, pt["ht_b"][1])
s.glabel("HT_B", 106.0, pt["ht_b"][1], 0)

# V3 (EZ80): upper anode pin 7 (unit=2) on HT_A, lower anode pin 1 (unit=1) on HT_B, cathode pin 3
RY = 236.0
s.glabel("HT_A", 130.0, 206.0, 90)
s.wire(130.0, 206.0, 130.0, 212.38)
s.diode_tube("V3A", "EZ80", 130.0, 220.0, lx=-13.0, unit=2)
s.glabel("HT_B", 148.0, 206.0, 90)
s.wire(148.0, 206.0, 148.0, 212.38)
s.diode_tube("V3B", "EZ80", 148.0, 220.0, lx=6.2, unit=1)
s.wire(130.0, 227.62, 130.0, RY)
s.wire(148.0, 227.62, 148.0, RY)
s.wire(130.0, RY, 180.0, RY)
s.junction(148.0, RY)

# C10 (32u 350V) reservoir at V3 pin 3 cathode
s.junction(166.0, RY)
s.sym("C", "C10", "32u", 166.0, RY + 5.5)
s.wire(166.0, RY, 166.0, RY + 1.69)
s.gnd(166.0, RY + 9.31)

# R15 (1k 5W) -> C9 (32u 350V) -> B+1 (270 V main rail)
l, r = s.series_h("R", "R15", "1k 5W", 186.0, RY)
s.wire(180.0, RY, l, RY)
s.wire(r, RY, 208.0, RY)
s.junction(208.0, RY)
s.sym("C", "C9", "32u", 208.0, RY + 5.5)
s.wire(208.0, RY, 208.0, RY + 1.69)
s.gnd(208.0, RY + 9.31)
s.wire(208.0, RY, 208.0, RY - 10.0)
s.glabel("B+1", 208.0, RY - 10.0, 90)

# R3 (22k) -> C4 (8u 350V) -> B+2 (260 V preamp rail)
l, r = s.series_h("R", "R3", "22k", 230.0, RY)
s.wire(208.0, RY, l, RY)
s.wire(r, RY, 252.0, RY)
s.junction(252.0, RY)
s.sym("C", "C4", "8u", 252.0, RY + 5.5)
s.wire(252.0, RY, 252.0, RY + 1.69)
s.gnd(252.0, RY + 9.31)
s.wire(252.0, RY, 252.0, RY - 10.0)
s.glabel("B+2", 252.0, RY - 10.0, 90)

s.write(OUT)
print(f"wrote {OUT}")
