#!/usr/bin/env python3
"""Generate amps/ga40-first/schematic.kicad_sch from the stage-template library.

Values and designators per Gibson's factory drawing captioned "GA40 1954"
(see amps/ga40-first/meta.yaml). Redrawn from extracted circuit facts, never
traced.

Socket order and tube types (factory tube-location strip V1–V8):
  V1 (6SJ7, 8N):      Microphone preamp (g3 pin 3 tied to cathode pin 5)
  V2 (6SJ7, 8N):      Instrument preamp (3 shorting jacks via R5–R7)
  V3 (6SJ7, 8N):      Driver stage (unbypassed R19 receives NFB via R29)
  V4 (6SN7GT, 8BD):   V4A cathodyne phase inverter (unit 1, pins 4–6),
                      V4B tremolo oscillator (unit 2, pins 1–3, excluded)
  V5, V6 (6V6GT, 7AC): Push-pull cathode-biased output pair (shared R28/C15)
  V7 (6V6GT, 7AC):    Triode-strapped tremolo modulator, L2||C20 its load (excluded)
  V8 (5V4G, 5L):      Indirectly heated full-wave rectifier
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "ga40-first" / "schematic.kicad_sch"
s = Sch()

# ============================ NOTES BAND =============================
s.note("Designators R1–R39, C1–C20, L1–L2, T1–T2, V1–V8 and S1–S3 are the 1954 "
       "drawing's own (ganged frequency switch sections S3A/S3B written S3a/S3b). "
       "Jacks J1–J4, fuse F1 and pilot lamp PL1 carry corpus designators.")
s.note("No DC voltages are printed on the 1954 sheet: bracketed [320 V] is an "
       "assumed B+1 supply and parenthesised figures are simulated (V4B and V7 "
       "excluded; L2 DCR estimated at 700 Ohm).")
s.note("Clockwise is our reading (unmarked on source): R11 and R12 clockwise "
       "louder, R16 clockwise brighter. R17's leading '4' is faint on the diagram "
       "but the printed parts list gives 470 kOhm for R15, R17, R25, R26 and R29.")
s.note("S3a/S3b is the ganged three-position Tremolo Frequency switch, drawn at "
       "position 1 (all of R31–R36 in use, the slowest). The arms move together to "
       "taps 2 (one resistor cut out at each end), then 3 (two cut out); which taps "
       "pair up is our reading. S3b's arm and R36's foot are both grounded.")
s.note("R31, R32, R35 and R36 read 390 kOhm in the parts list, but the second digit "
       "is ragged and 330 kOhm is possible. S2 (the remote control) closes for ON "
       "and shorts R30.")
s.note("Not drawn: T1's grounded shield, the 5 V rectifier heater winding (5V4G pins 2 "
       "and 8), the 6.3 V winding and heaters (its centre tap joins the V5/V6 "
       "cathodes, flag K56), and the 6SJ7 suppressor-to-cathode straps (pin 3 to 5).")

# ================= V1 (6SJ7) MICROPHONE CHANNEL ======================
Y1 = 54.0
s.caption("Microphone channel — V1 (6SJ7), R11 Volume", 12, 18, 1.45)

# J1 shorting jack (mirrored across Y: T=(+5.08,-2.54), N=(+5.08,0), S=(+5.08,+2.54))
s.sym("JACK_SW", "J1", "1/4 in", 16.0, Y1, mirror="y", lx=-6.0, ly=-6.4)
# Normalling + sleeve tied to GND
s.wire(21.08, Y1, 24.0, Y1)
s.wire(21.08, Y1 + 2.54, 24.0, Y1 + 2.54)
s.wire(24.0, Y1, 24.0, Y1 + 6.0)
s.junction(24.0, Y1 + 2.54)
s.gnd(24.0, Y1 + 6.0)
# Tip -> R1 (1M) to GND -> V1 grid
s.wire(21.08, Y1 - 2.54, 34.0, Y1 - 2.54)
s.junction(31.0, Y1 - 2.54)
s.wire(31.0, Y1 - 2.54, 31.0, Y1 + 2.19)
s.sym("R", "R1", "1M", 31.0, Y1 + 6.0)
s.gnd(31.0, Y1 + 9.81)
s.wire(34.0, Y1 - 2.54, 34.0, Y1)

v1 = s.pentode("V1", "6SJ7", 54.0, Y1)
s.wire(34.0, Y1, v1["g1"][0], Y1)
# V1 cathode: R4 1k || C1 20u 25V
s.wire(54.0, v1["k"][1], 54.0, Y1 + 13.0)
s.shunt_rc("R4", "1k", "C1", "20u", 54.0, Y1 + 13.0, dx=8.5)
# V1 screen: C2 .05u to GND, R3 1M to B+3
sx1, sy1 = v1["g2"]
s.wire(sx1, sy1, 74.0, sy1)
s.junction(74.0, sy1)
s.wire(74.0, sy1, 74.0, sy1 + 4.19)
s.sym("C", "C2", ".05u", 74.0, sy1 + 8.0)
s.gnd(74.0, sy1 + 11.81)
s.wire(74.0, sy1, 74.0, sy1 - 4.19)
s.sym("R", "R3", "1M", 74.0, sy1 - 8.0)
s.wire(74.0, sy1 - 11.81, 74.0, sy1 - 14.5)
s.glabel("B+3", 74.0, sy1 - 14.5, 90)
# V1 plate: R2 270k to B+3, coupler C3 .01u -> R11 500k-A
TEE1 = 32.0
s.wire(54.0, v1["p"][1], 54.0, TEE1)
s.junction(54.0, TEE1)
s.sym("R", "R2", "270k", 54.0, TEE1 - 3.81)
s.wire(54.0, TEE1 - 7.62, 54.0, TEE1 - 11.0)
s.glabel("B+3", 54.0, TEE1 - 11.0, 90)
c3l, c3r = s.series_h("C", "C3", ".01u", 88.0, TEE1)
s.wire(54.0, TEE1, c3l, TEE1)
s.wire(c3r, TEE1, 104.0, TEE1)
s.wire(104.0, TEE1, 104.0, Y1 - 3.81)
# R11 500k-A Mic Volume: pin 1 (top, CW) from C3, pin 3 (bottom, CCW) to GND
s.sym("POT", "R11", "500k-A", 104.0, Y1)
s.gnd(104.0, Y1 + 3.81)
r13l, r13r = s.series_h("R", "R13", "270k", 122.0, Y1)
s.wire(109.08, Y1, r13l, Y1)
s.wire(r13r, Y1, 134.0, Y1)

# ================= V2 (6SJ7) INSTRUMENT CHANNEL ======================
Y2 = 120.0
s.caption("Instrument channel — J2–J4, V2 (6SJ7), R12 Volume", 12, 88, 1.45)

# Three shorting jacks J2, J3, J4 -> R5, R6, R7 (100k) -> V2 grid
for jy, jref, rref in [(104.0, "J2", "R5"), (120.0, "J3", "R6"), (136.0, "J4", "R7")]:
    s.sym("JACK_SW", jref, "1/4 in", 16.0, jy, mirror="y", lx=-6.0, ly=-6.4)
    s.wire(21.08, jy, 24.0, jy)
    s.wire(21.08, jy + 2.54, 24.0, jy + 2.54)
    s.wire(24.0, jy, 24.0, jy + 5.2)
    s.junction(24.0, jy + 2.54)
    s.gnd(24.0, jy + 5.2)
    ty = jy - 2.54
    rl, rr = s.series_h("R", rref, "100k", 34.0, ty)
    s.wire(21.08, ty, rl, ty)
    s.wire(rr, ty, 42.0, ty)

s.wire(42.0, 104.0 - 2.54, 42.0, 136.0 - 2.54)
s.junction(42.0, 120.0 - 2.54)
s.junction(42.0, Y2)

v2 = s.pentode("V2", "6SJ7", 54.0, Y2)
s.wire(42.0, Y2, v2["g1"][0], Y2)
# V2 cathode: R10 1k || C4 20u 25V
s.wire(54.0, v2["k"][1], 54.0, Y2 + 13.0)
s.shunt_rc("R10", "1k", "C4", "20u", 54.0, Y2 + 13.0, dx=8.5)
# V2 screen: C5 .05u to GND, R9 1M to B+3
sx2, sy2 = v2["g2"]
s.wire(sx2, sy2, 74.0, sy2)
s.junction(74.0, sy2)
s.wire(74.0, sy2, 74.0, sy2 + 4.19)
s.sym("C", "C5", ".05u", 74.0, sy2 + 8.0)
s.gnd(74.0, sy2 + 11.81)
s.wire(74.0, sy2, 74.0, sy2 - 4.19)
s.sym("R", "R9", "1M", 74.0, sy2 - 8.0)
s.wire(74.0, sy2 - 11.81, 74.0, sy2 - 14.5)
s.glabel("B+3", 74.0, sy2 - 14.5, 90)
# V2 plate: R8 270k to B+3, coupler C6 .02u -> R12 500k-A
TEE2 = 98.0
s.wire(54.0, v2["p"][1], 54.0, TEE2)
s.junction(54.0, TEE2)
s.sym("R", "R8", "270k", 54.0, TEE2 - 3.81)
s.wire(54.0, TEE2 - 7.62, 54.0, TEE2 - 11.0)
s.glabel("B+3", 54.0, TEE2 - 11.0, 90)
c6l, c6r = s.series_h("C", "C6", ".02u", 88.0, TEE2)
s.wire(54.0, TEE2, c6l, TEE2)
s.wire(c6r, TEE2, 104.0, TEE2)
s.wire(104.0, TEE2, 104.0, Y2 - 3.81)
# R12 500k-A Inst Volume: pin 1 (top, CW) from C6, pin 3 (bottom, CCW) to GND
s.sym("POT", "R12", "500k-A", 104.0, Y2)
s.gnd(104.0, Y2 + 3.81)
r14l, r14r = s.series_h("R", "R14", "270k", 122.0, Y2)
s.wire(109.08, Y2, r14l, Y2)
s.wire(r14r, Y2, 134.0, Y2)

# ============ PASSIVE BRIDGE TONE NETWORK (C7, R17, R15, C8, R16) ====
Y3 = 84.0
s.caption("Tone bridge (C7/R17, R15/C8, R16) and Driver — V3 (6SJ7)", 134, 42, 1.45)

# Mix bus joins R13 (y=54) and R14 (y=116)
s.wire(134.0, Y1, 134.0, Y2)
YT_HI = 68.0
YT_LO = 100.0
s.junction(134.0, YT_HI)
s.junction(134.0, YT_LO)

# High-pass arm: C7 (.001u) -> R16 top (pin 1, CW) + R17 (470k) -> GND
c7l, c7r = s.series_h("C", "C7", ".001u", 148.0, YT_HI)
s.wire(134.0, YT_HI, c7l, YT_HI)
s.wire(c7r, YT_HI, 162.0, YT_HI)
s.junction(162.0, YT_HI)
r17l, r17r = s.series_h("R", "R17", "470k", 176.0, YT_HI)
s.wire(162.0, YT_HI, r17l, YT_HI)
s.wire(r17r, YT_HI, 185.0, YT_HI)
s.wire(185.0, YT_HI, 185.0, YT_HI + 3.0)
s.gnd(185.0, YT_HI + 3.0)

# Low-pass arm: R15 (470k) -> R16 bottom (pin 3, CCW) + C8 (.001u) -> GND
r15l, r15r = s.series_h("R", "R15", "470k", 148.0, YT_LO)
s.wire(134.0, YT_LO, r15l, YT_LO)
s.wire(r15r, YT_LO, 162.0, YT_LO)
s.junction(162.0, YT_LO)
c8l, c8r = s.series_h("C", "C8", ".001u", 176.0, YT_LO)
s.wire(162.0, YT_LO, c8l, YT_LO)
s.wire(c8r, YT_LO, 185.0, YT_LO)
s.wire(185.0, YT_LO, 185.0, YT_LO + 3.0)
s.gnd(185.0, YT_LO + 3.0)

# R16 (2M-L) Tone pot: pin 1 (top, CW = brighter) on C7/R17, pin 3 (bottom, CCW = darker) on R15/C8
s.sym("POT", "R16", "2M-L", 162.0, Y3)
s.wire(162.0, YT_HI, 162.0, Y3 - 3.81)
s.wire(162.0, Y3 + 3.81, 162.0, YT_LO)

# =================== V3 (6SJ7) DRIVER + NFB ==========================
v3 = s.pentode("V3", "6SJ7", 206.0, Y3)
s.wire(167.08, Y3, v3["g1"][0], Y3)

# V3 unbypassed cathode: R19 (1k 1W) to GND + R29 (470k) NFB return
s.wire(206.0, v3["k"][1], 206.0, Y3 + 14.0)
s.junction(206.0, Y3 + 14.0)
s.wire(206.0, Y3 + 14.0, 206.0, Y3 + 19.19)
s.sym("R", "R19", "1k 1W", 206.0, Y3 + 23.0)
s.gnd(206.0, Y3 + 26.81)
# NFB tap from V3 cathode down to y=122 -> R29 (470k) -> SPKR_NFB
s.wire(206.0, Y3 + 14.0, 196.0, Y3 + 14.0)
s.wire(196.0, Y3 + 14.0, 196.0, 122.0)
r29l, r29r = s.series_h("R", "R29", "470k", 214.0, 122.0)
s.wire(196.0, 122.0, r29l, 122.0)
s.wire(r29r, 122.0, 228.0, 122.0)
s.glabel("SPKR_NFB", 228.0, 122.0, 0)

# V3 screen: C9 .05u to GND, R21 1M to B+2
sx3, sy3 = v3["g2"]
s.wire(sx3, sy3, 226.0, sy3)
s.junction(226.0, sy3)
s.wire(226.0, sy3, 226.0, sy3 + 4.19)
s.sym("C", "C9", ".05u", 226.0, sy3 + 8.0)
s.gnd(226.0, sy3 + 11.81)
s.wire(226.0, sy3, 226.0, sy3 - 4.19)
s.sym("R", "R21", "1M", 226.0, sy3 - 8.0)
s.wire(226.0, sy3 - 11.81, 226.0, sy3 - 14.5)
s.glabel("B+2", 226.0, sy3 - 14.5, 90)

# V3 plate: R20 270k to B+2, coupler C12 .02u -> V4A grid
TEE3 = 62.0
s.wire(206.0, v3["p"][1], 206.0, TEE3)
s.junction(206.0, TEE3)
s.sym("R", "R20", "270k", 206.0, TEE3 - 3.81)
s.wire(206.0, TEE3 - 7.62, 206.0, TEE3 - 11.0)
s.glabel("B+2", 206.0, TEE3 - 11.0, 90)

# ============ V4A (1/2 6SN7GT) CATHODYNE PHASE INVERTER ==============
s.caption("Cathodyne inverter — V4A (6SN7GT) and Output — V5, V6 (6V6GT), T2",
          250, 32, 1.45)

c12l, c12r = s.series_h("C", "C12", ".02u", 244.0, TEE3)
s.wire(206.0, TEE3, c12l, TEE3)
s.wire(c12r, TEE3, 258.0, TEE3)
s.wire(258.0, TEE3, 258.0, Y3)
s.junction(258.0, Y3)
# R22 1M grid leak straight to GND (un-bootstrapped per 1954 sheet)
s.wire(258.0, Y3, 258.0, Y3 + 6.19)
s.sym("R", "R22", "1M", 258.0, Y3 + 10.0)
s.gnd(258.0, Y3 + 13.81)

v4a = s.triode("V4A", "6SN7GT", 276.0, Y3, unit=1)
s.wire(258.0, Y3, v4a["g"][0], Y3)
# Plate load R24 47k -> B+2; plate coupler C13 .05u -> V5 grid
s.wire(276.0, v4a["p"][1], 276.0, TEE3)
s.junction(276.0, TEE3)
s.sym("R", "R24", "47k", 276.0, TEE3 - 3.81)
s.wire(276.0, TEE3 - 7.62, 276.0, TEE3 - 11.0)
s.glabel("B+2", 276.0, TEE3 - 11.0, 90)

# Cathode load R23 47k -> GND; cathode coupler C14 .05u -> V6 grid
s.wire(276.0, v4a["k"][1], 276.0, Y3 + 14.0)
s.junction(276.0, Y3 + 14.0)
s.wire(276.0, Y3 + 14.0, 276.0, Y3 + 19.19)
s.sym("R", "R23", "47k", 276.0, Y3 + 23.0)
s.gnd(276.0, Y3 + 26.81)

# ================= V5 & V6 (2x 6V6GT) PUSH-PULL OUTPUT ===============
Y5 = 62.0
Y6 = 114.0
# Upper coupler C13 (.05u) -> R25 (470k) -> V5 grid
c13l, c13r = s.series_h("C", "C13", ".05u", 300.0, Y5)
s.wire(276.0, Y5, c13l, Y5)
s.wire(c13r, Y5, 320.0, Y5)
s.junction(320.0, Y5)
s.wire(320.0, Y5, 320.0, Y5 + 6.19)
s.sym("R", "R25", "470k", 320.0, Y5 + 10.0)
s.gnd(320.0, Y5 + 13.81)

# Lower coupler C14 (.05u) -> R26 (470k) -> V6 grid
s.wire(276.0, Y3 + 14.0, 290.0, Y3 + 14.0)
s.wire(290.0, Y3 + 14.0, 290.0, Y6)
c14l, c14r = s.series_h("C", "C14", ".05u", 304.0, Y6)
s.wire(290.0, Y6, c14l, Y6)
s.wire(c14r, Y6, 320.0, Y6)
s.junction(320.0, Y6)
s.wire(320.0, Y6, 320.0, Y6 + 6.19)
s.sym("R", "R26", "470k", 320.0, Y6 + 10.0)
s.gnd(320.0, Y6 + 13.81)

v5 = s.pentode("V5", "6V6GT", 352.0, Y5)
s.wire(320.0, Y5, v5["g1"][0], Y5)
s.wire(v5["g2"][0], v5["g2"][1], v5["g2"][0] + 6.0, v5["g2"][1])
s.glabel("SG56", v5["g2"][0] + 6.0, v5["g2"][1], 0)

v6 = s.pentode("V6", "6V6GT", 352.0, Y6)
s.wire(320.0, Y6, v6["g1"][0], Y6)
s.wire(v6["g2"][0], v6["g2"][1], v6["g2"][0] + 6.0, v6["g2"][1])
s.glabel("SG56", v6["g2"][0] + 6.0, v6["g2"][1], 0)

# Shared cathode bus K56: V5.k -> down along x=338 -> V6.k -> R28 (150 10W) || C15 (20u 25V)
s.wire(352.0, v5["k"][1], 352.0, 74.0)
s.wire(352.0, 74.0, 338.0, 74.0)
s.wire(338.0, 74.0, 338.0, 126.0)
s.wire(352.0, v6["k"][1], 352.0, 126.0)
s.wire(338.0, 126.0, 352.0, 126.0)
s.junction(338.0, 126.0)
s.junction(352.0, 126.0)
s.wire(338.0, 126.0, 338.0, 134.0)
s.glabel("K56", 338.0, 134.0, 270)
s.wire(352.0, 126.0, 352.0, 129.0)
s.shunt_rc("R28", "150 10W", "C15", "20u", 352.0, 129.0, dx=9.5)

# Output transformer T2 (Z3533, 10k : 5-8R)
TX, TY = 404.0, 88.0
s.sym("OT_PP", "T2", "10k : 5-8R", TX, TY)
# V5 plate -> T2 PRI_A (TX - 8.89, TY - 5.08)
s.wire(352.0, v5["p"][1], 352.0, 46.0)
s.wire(352.0, 46.0, 388.0, 46.0)
s.wire(388.0, 46.0, 388.0, TY - 5.08)
s.wire(388.0, TY - 5.08, TX - 8.89, TY - 5.08)
# V6 plate -> T2 PRI_B (TX - 8.89, TY + 5.08)
s.wire(352.0, v6["p"][1], 352.0, 100.0)
s.wire(352.0, 100.0, 388.0, 100.0)
s.wire(388.0, 100.0, 388.0, TY + 5.08)
s.wire(388.0, TY + 5.08, TX - 8.89, TY + 5.08)
# Primary centre tap -> B+1
s.wire(TX - 8.89, TY, TX - 15.0, TY)
s.glabel("B+1", TX - 15.0, TY, 180)
# Secondary hot -> SPKR 5-8R + SPKR_NFB; cold -> GND
s.wire(TX + 8.89, TY - 2.54, TX + 22.0, TY - 2.54)
s.junction(TX + 15.0, TY - 2.54)
s.wire(TX + 15.0, TY - 2.54, TX + 15.0, TY - 14.0)
s.glabel("SPKR_NFB", TX + 15.0, TY - 14.0, 90)
s.glabel("SPKR 5-8R", TX + 22.0, TY - 2.54, 0)
s.wire(TX + 8.89, TY + 2.54, TX + 15.0, TY + 2.54)
s.wire(TX + 15.0, TY + 2.54, TX + 15.0, TY + 7.5)
s.gnd(TX + 15.0, TY + 7.5)


# ======== SCREEN-CHOKE TREMOLO (V4B, V7, L2, C20, S2, S3a/S3b) =======
# Loop as the 1954 sheet wires it: V4B plate -> C19 -> V7 grid; V7 plate+screen
# (the output screens' node) -> C18 -> S3a -> R31..R33 -> V4B grid -> R34..R36
# -> ground. C18's lead HOPS V4B's plate line on the source: not a joint.
YT = 202.48
s.caption("Screen-choke tremolo (excluded from DC model) — V4B (6SN7GT), "
          "V7 (6V6GT), L2 (30 H) || C20 (40 µF), S2, S3a/S3b",
          12, 154, 1.45)

# Frequency ladder R31–R36, one step (10.16 mm) per resistor. Taps 1/2/3 are
# the switch contacts; S3a and S3b are drawn at rest on contact 1, each as an
# open contact across the resistor that contact 2 cuts out.
LADX, SW3X, Y_FB, STEP = 30.0, 46.0, 172.0, 10.16
for i, (ref, val) in enumerate([("R31", "390k"), ("R32", "390k"), ("R33", "1M"),
                                ("R34", "1M"), ("R35", "390k"), ("R36", "390k")]):
    yt = Y_FB + i * STEP
    s.wire(LADX, yt, LADX, yt + 1.27)
    s.sym("R", ref, val, LADX, yt + STEP / 2)
    s.wire(LADX, yt + STEP - 1.27, LADX, yt + STEP)
Y_TAP2A, Y_TAP2B, Y_FOOT = Y_FB + STEP, Y_FB + 5 * STEP, Y_FB + 6 * STEP
for lab, yl in [("1", Y_FB), ("2", Y_TAP2A), ("3", Y_FB + 2 * STEP),
                ("3", Y_FB + 4 * STEP), ("2", Y_TAP2B), ("1", Y_FOOT)]:
    s.text(lab, LADX - 5.0, yl, 1.45)
for yl in (Y_FB + 2 * STEP, Y_FB + 4 * STEP):       # contact 3 stubs
    s.junction(LADX, yl)
s.sym("SWITCH", "S3a", "Freq", SW3X, Y_FB + STEP / 2, rot=90, lx=3.6, ly=-1.6)
s.junction(SW3X, Y_FB)
s.wire(LADX, Y_FB, SW3X, Y_FB)
s.junction(LADX, Y_TAP2A)
s.wire(LADX, Y_TAP2A, SW3X, Y_TAP2A)
s.sym("SWITCH", "S3b", "Freq", SW3X, Y_FOOT - STEP / 2, rot=90, lx=3.6, ly=-1.6)
s.junction(LADX, Y_TAP2B)
s.wire(LADX, Y_TAP2B, SW3X, Y_TAP2B)
s.junction(LADX, Y_FOOT)
s.wire(LADX, Y_FOOT, SW3X, Y_FOOT)
s.gnd(LADX, Y_FOOT)

# V4B (1/2 6SN7GT, unit 2, pins 1–3): grid on the R33/R34 joint
V4BX = 90.0
v4b = s.triode("V4B", "6SN7GT", V4BX, YT, unit=2)
s.junction(LADX, YT)
s.wire(LADX, YT, v4b["g"][0], YT)
# Cathode: R37 9.1k 5% to GND
s.wire(V4BX, v4b["k"][1], V4BX, YT + 11.19)
s.sym("R", "R37", "9.1k 5%", V4BX, YT + 15.0)
s.gnd(V4BX, YT + 18.81)
# Plate: C19 tee, then R38 (51k 5%) up to B+1, its lead crossing the C18 line
Y_P4B = 190.0
s.wire(V4BX, v4b["p"][1], V4BX, Y_P4B)
s.junction(V4BX, Y_P4B)
s.wire(V4BX, Y_P4B, V4BX, 186.5)
s.sym("R", "R38", "51k 5%", V4BX, 182.69)
s.wire(V4BX, 178.88, V4BX, 166.0)
s.glabel("B+1", V4BX, 166.0, 90)

# Feedback C18 (.02u): V7 plate+screen / L2 cold end (SG56) -> S3a arm
V7X = 168.0
c18l, c18r = s.series_h("C", "C18", ".02u", 124.0, Y_FB)
s.wire(SW3X, Y_FB, c18l, Y_FB)
s.wire(c18r, Y_FB, V7X, Y_FB)

# Drive C19 (.02u): V4B plate -> R39 (2.2M to GND) -> V7 grid
s.wire(V4BX, Y_P4B, 106.0, Y_P4B)
s.wire(106.0, Y_P4B, 106.0, YT)
c19l, c19r = s.series_h("C", "C19", ".02u", 122.0, YT)
s.wire(106.0, YT, c19l, YT)
s.wire(c19r, YT, 142.0, YT)
s.junction(142.0, YT)
s.wire(142.0, YT, 142.0, YT + 6.19)
s.sym("R", "R39", "2.2M", 142.0, YT + 10.0)
s.gnd(142.0, YT + 13.81)

# V7 (6V6GT, triode-strapped modulator): screen (pin 4) tied to plate (pin 3)
v7 = s.pentode("V7", "6V6GT", V7X, YT)
s.wire(142.0, YT, v7["g1"][0], YT)
s.wire(V7X, v7["p"][1], V7X, Y_FB)
s.junction(V7X, Y_FB)
s.wire(v7["g2"][0], v7["g2"][1], 188.0, v7["g2"][1])
s.wire(188.0, v7["g2"][1], 188.0, Y_FB)
s.wire(V7X, Y_FB, 194.0, Y_FB)
s.junction(188.0, Y_FB)

# SG56 flag + L2 (30H) || C20 (40u 150V) tank -> B+1
s.junction(194.0, Y_FB)
s.wire(194.0, Y_FB, 194.0, Y_FB - 6.0)
s.glabel("SG56", 194.0, Y_FB - 6.0, 90)
l2l, l2r = s.choke("L2", "30H", 216.0, Y_FB)
s.wire(194.0, Y_FB, l2l, Y_FB)
s.wire(l2r, Y_FB, 238.0, Y_FB)
s.glabel("B+1", 238.0, Y_FB, 0)
# C20 in parallel across L2 (+ on the B+1 side, - on the SG56 side)
s.junction(202.0, Y_FB)
s.junction(230.0, Y_FB)
s.wire(202.0, Y_FB, 202.0, Y_FB + 14.0)
s.wire(230.0, Y_FB, 230.0, Y_FB + 14.0)
c20l, c20r = s.series_h("C", "C20", "40u", 216.0, Y_FB + 14.0)
s.wire(202.0, Y_FB + 14.0, c20l, Y_FB + 14.0)
s.wire(c20r, Y_FB + 14.0, 230.0, Y_FB + 14.0)

# V7 cathode -> R30 (1k) || S2 (tremolo remote control) -> K56
Y_K7 = YT + 16.0
s.wire(V7X, v7["k"][1], V7X, Y_K7)
s.junction(V7X, Y_K7)
r30l, r30r = s.series_h("R", "R30", "1k", 190.0, Y_K7)
s.wire(V7X, Y_K7, r30l, Y_K7)
s.wire(r30r, Y_K7, 210.0, Y_K7)
s.junction(210.0, Y_K7)
s.wire(210.0, Y_K7, 220.0, Y_K7)
s.glabel("K56", 220.0, Y_K7, 0)
s.wire(V7X, Y_K7, V7X, Y_K7 + 14.0)
s2l, s2r = s.switch("S2", "Tremolo", 190.0, Y_K7 + 14.0, lx=-4.0, ly=4.2)
s.wire(V7X, Y_K7 + 14.0, s2l, Y_K7 + 14.0)
s.wire(s2r, Y_K7 + 14.0, 210.0, Y_K7 + 14.0)
s.wire(210.0, Y_K7 + 14.0, 210.0, Y_K7)


# ================= POWER SUPPLY (T1, V8 5V4G, L1, FILTER) ============
PY = 206.0
s.caption("Power supply — T1 (GA40P), S1, F1, V8 (5V4G), L1 (GA25C 10 H) and filter ladder",
          268, 156, 1.45)

PTX, PTY = 324.0, PY
pt = s.pt("T1", "GA40P", PTX, PTY, spec="650V CT")

# Mains primary: S1 in upper lead, F1 (2A) in lower lead
s.glabel("MAINS A", 272.0, PTY - 5.08, 180)
s1l, s1r = s.switch("S1", "Power", 292.0, PTY - 5.08, lx=-4.0, ly=-6.2)
s.wire(272.0, PTY - 5.08, s1l, PTY - 5.08)
s.wire(s1r, PTY - 5.08, *pt["pri1"])

s.glabel("MAINS B", 272.0, PTY + 5.08, 180)
fl, fr = s.fuse("F1", "2 A", 292.0, PTY + 5.08, lx=-2.6, ly=4.2)
s.wire(272.0, PTY + 5.08, fl, PTY + 5.08)
s.wire(fr, PTY + 5.08, *pt["pri2"])

# Pilot lamp PL1 (6.3 V) below T1 across heater winding labels
pl = s.lamp("PL1", "6.3 V", PTX, PTY + 26.0)
s.wire(*pl["hi"], PTX, PTY + 18.5)
s.glabel("HTR_A", PTX, PTY + 18.5, 90)
s.wire(*pl["lo"], PTX, PTY + 34.5)
s.glabel("HTR_B", PTX, PTY + 34.5, 270)
s.text("6.3 V winding, centre tap to K56", PTX + 12.0, PTY + 32.0, 1.3)

# HT secondary -> HT_A, GND (CT), HT_B
s.wire(*pt["ht_a"], PTX + 12.0, PTY - 5.08)
s.glabel("HT_A", PTX + 12.0, PTY - 5.08, 0)
s.wire(*pt["ht_ct"], PTX + 12.0, PTY)
s.gnd(PTX + 12.0, PTY, 0)
s.wire(*pt["ht_b"], PTX + 12.0, PTY + 5.08)
s.glabel("HT_B", PTX + 12.0, PTY + 5.08, 0)

# V8 (5V4G): V8A unit 1 (pin 6) <- HT_A, V8B unit 2 (pin 4) <- HT_B, cathodes (pin 8) -> B+0
V8AX, V8BX = 362.0, 378.0
V8Y = 198.0
s.glabel("HT_A", V8AX, V8Y - 12.0, 90)
s.wire(V8AX, V8Y - 12.0, V8AX, V8Y - 7.62)
v8a = s.diode_tube("V8A", "5V4G", V8AX, V8Y, lx=-12.5, unit=1)
s.glabel("HT_B", V8BX, V8Y - 12.0, 90)
s.wire(V8BX, V8Y - 12.0, V8BX, V8Y - 7.62)
v8b = s.diode_tube("V8B", "5V4G", V8BX, V8Y, lx=6.2, unit=2)

RY = 212.0
s.wire(V8AX, v8a["k"][1], V8AX, RY)
s.wire(V8BX, v8b["k"][1], V8BX, RY)
s.wire(V8AX, RY, 394.0, RY)
s.junction(V8BX, RY)

# B+0: C17 (10u 450V) -> L1 (10H GA25C) -> B+1: C16 (20u 450V)
s.junction(394.0, RY)
s.wire(394.0, RY, 394.0, RY + 4.19)
s.sym("C", "C17", "10u", 394.0, RY + 8.0)
s.gnd(394.0, RY + 11.81)
s.wire(394.0, RY, 394.0, RY - 8.0)
s.glabel("B+0", 394.0, RY - 8.0, 90)

l1l, l1r = s.choke("L1", "10H", 414.0, RY)
s.wire(394.0, RY, l1l, RY)
s.wire(l1r, RY, 434.0, RY)

s.junction(434.0, RY)
s.wire(434.0, RY, 434.0, RY + 4.19)
s.sym("C", "C16", "20u", 434.0, RY + 8.0)
s.gnd(434.0, RY + 11.81)
s.wire(434.0, RY, 434.0, RY - 8.0)
s.glabel("B+1", 434.0, RY - 8.0, 90)

# R27 (10k 1W) -> B+2: C11 (10u 450V)
r27l, r27r = s.series_h("R", "R27", "10k 1W", 450.0, RY)
s.wire(434.0, RY, r27l, RY)
s.wire(r27r, RY, 466.0, RY)
s.junction(466.0, RY)
s.wire(466.0, RY, 466.0, RY + 4.19)
s.sym("C", "C11", "10u", 466.0, RY + 8.0)
s.gnd(466.0, RY + 11.81)
s.wire(466.0, RY, 466.0, RY - 8.0)
s.glabel("B+2", 466.0, RY - 8.0, 90)

# R18 (47k 1W) -> B+3: C10 (10u 450V)
r18l, r18r = s.series_h("R", "R18", "47k 1W", 482.0, RY)
s.wire(466.0, RY, r18l, RY)
s.wire(r18r, RY, 498.0, RY)
s.junction(498.0, RY)
s.wire(498.0, RY, 498.0, RY + 4.19)
s.sym("C", "C10", "10u", 498.0, RY + 8.0)
s.gnd(498.0, RY + 11.81)
s.wire(498.0, RY, 498.0, RY - 8.0)
s.glabel("B+3", 498.0, RY - 8.0, 90)

s.write(OUT, [])
print(f"wrote {OUT}")
