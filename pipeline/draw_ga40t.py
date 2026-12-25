#!/usr/bin/env python3
"""Generate amps/ga40t/schematic.kicad_sch from the stage-template library.

Values per Gibson's undated factory "GA-40T" drawing (archived at Schematic
Heaven — see amps/ga40t/meta.yaml). Redrawn from circuit facts, never traced.

Socket order and printed pin numbers (factory sheet):
  V1 (6EU7, 9LS): V1A Channel I first stage (unit 2: pins 4/5/6),
                  V1B Channel II first stage (unit 1: pins 7/8/9).
  V2 (6EU7, 9LS): V2A Channel I second stage (unit 2: pins 4/5/6),
                  V2B Channel II second stage (unit 1: pins 7/8/9).
  V3 (12AU7, 9A): V3A tremolo lamp driver (unit 2: pins 1/2/3 — excluded),
                  V3B mixer/driver stage (unit 1: pins 6/7/8).
  V4 (6EU7, 9LS): V4A cathodyne phase inverter (unit 2: pins 4/5/6),
                  V4B tremolo oscillator (unit 1: pins 7/8/9 — excluded).
  V5, V6 (7591):  Fixed-bias push-pull output pair (pins 3 P, 4/8 G2, 5 K, 6 G1).
  V7 (GZ34):      Full-wave rectifier (pins 4/6 plates, pin 8 cathode).

Duplicate factory designator C24 is split into C24a (20 uF bias filter) and
C24b (0.022 uF mains polarity cap).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "ga40t" / "schematic.kicad_sch"
s = Sch()

# ============================ NOTES BAND =============================
s.note("Designators R1–R53 and C1–C27 are the drawing's own (can and switch "
       "sections are written C26a, S1a here; the drawing has capitals). It gives "
       "C24 to both the 20 uF bias filter and the 0.022 uF mains capacitor, split "
       "here into C24a and C24b. Jacks J1–J4, their contacts, F1 and PL1 are named by us.")
s.note("Tube pins are those on the drawing. 7591 screens are lettered 4,8: the "
       "drawing letters pin 4 only, and pin 8 is the same grid.")
s.note("Input contacts J1a–J4a: each belongs to the jack of the same number, is separate "
       "from its tip, and is CLOSED while that jack is empty (the symbol is drawn open). "
       "With both jacks of a channel empty the first grid is grounded; a plug in either "
       "jack lifts the ground.")
s.note("Clockwise is our reading, because the source is a schematic only: clockwise is "
       "louder (R8, R20), brighter (R25), faster (R41) and deeper (R43), and gives more "
       "bulb current at the internal trim R44.")
s.note("S1 has four positions: off, standby (S1a closed, S1c open), and two playing "
       "positions (S1a and S1c closed) that differ only in the mains lead S1b joins to "
       "C24b. S1b is open in the first two. Fit a three-wire grounded mains cord and "
       "leave C24b out of a modern build.")
s.note("R50's first digit is not legible on the source; 4.7k is our reading. Not drawn: "
       "T1's grounded shield and rectifier heater winding, the 6.3 V leads, the "
       "plug's ground-clip lead, and the 12-inch 8 Ohm speaker S-7414-2, wired straight to T2.")


def draw_channel(y: float, tag: str, j_top: str, j_bot: str,
                 r_leak: str, r_in1: str, r_in2: str,
                 v1_ref: str, v1_unit: int, rk1: str, ck1: str, ck1_val: str,
                 rl1: str, cc: str, cc_val: str,
                 r_t1: str, r_t2: str, c_br: str, c_sh: str,
                 r_vol: str, r_gs: str,
                 v2_ref: str, v2_unit: int, rk2: str, ck2: str, ck2_val: str,
                 rl2: str, trem_tap: bool = False) -> tuple[float, float]:
    """Draw one complete 6EU7 channel (V1 -> bridged-T -> Volume -> V2).
    Returns (v2_plate_tee_x, v2_plate_tee_y)."""
    s.caption(f"{tag} — {v1_ref} / {v2_ref} (6EU7), bridged-T voicing, {r_vol} Volume",
              10, y - 34, 1.45)

    # --- Input pair (J top/bot) + 1M leak on the upper tip + twin 68k ---
    ja = s.jack(j_top, f"{tag} 1", 11, y - 6.54, mirror=True, lx=-9.5, ly=-6.6)
    jb = s.jack(j_bot, f"{tag} 2", 11, y + 6.54, mirror=True, lx=-9.5, ly=-6.6)
    for j in (ja, jb):
        sx, sy = j["sleeve"]
        s.wire(sx, sy, 18.0, sy)
        s.wire(18.0, sy, 18.0, sy + 2.5)
        s.gnd(18.0, sy + 2.5)
    gb = 46.0
    for j, rref in ((ja, r_in1), (jb, r_in2)):
        ty = j["tip"][1]
        l, r = s.series_h("R", rref, "68k", 35.0, ty)
        s.wire(j["tip"][0], ty, l, ty)
        s.wire(r, ty, gb, ty)
        s.wire(gb, ty, gb, y)
    y_top_tip = ja["tip"][1]
    s.junction(26.0, y_top_tip)
    s.sym("R", r_leak, "1M", 26.0, y_top_tip + 3.81, lx=2.4, ly=0.0)
    s.gnd(26.0, y_top_tip + 7.62)
    s.junction(gb, y)
    # Contacts, separate from the tips, in series: grid -> upper jack's contact
    # -> lower jack's contact -> ground. Both closed while the jacks are empty.
    yc = y - 21.0
    s.junction(gb, y_top_tip)
    s.wire(gb, y_top_tip, gb, yc)
    a_l, a_r = s.switch(f"{j_top}a", "closed when empty", 36.0, yc, lx=-7.0, ly=-5.6)
    b_l, b_r = s.switch(f"{j_bot}a", "closed when empty", 15.0, yc, lx=-7.0, ly=-5.6)
    s.wire(gb, yc, a_r, yc)
    s.wire(a_l, yc, b_r, yc)
    s.wire(b_l, yc, 6.0, yc)
    s.wire(6.0, yc, 6.0, yc + 2.5)
    s.gnd(6.0, yc + 2.5)

    # --- V1 (6EU7) ---
    v1x = 58.0
    v1 = s.triode(v1_ref, "6EU7", v1x, y, unit=v1_unit)
    s.wire(gb, y, v1["g"][0], y)
    s.wire(v1x, v1["k"][1], v1x, y + 12)
    s.shunt_rc(rk1, "1.5k", ck1, ck1_val, v1x, y + 12, dx=8.0)

    tee1 = y - 14.0
    s.wire(v1x, v1["p"][1], v1x, tee1)
    s.junction(v1x, tee1)
    s.sym("R", rl1, "100k", v1x, tee1 - 3.81)
    s.wire(v1x, tee1 - 7.62, v1x, tee1 - 11.0)
    s.glabel("B+4", v1x, tee1 - 11.0, 90)

    # --- Coupler + bridged-T voicing network (220k + 220k, .0033u shunt, 500p bridge) ---
    cl, cr = s.series_h("C", cc, cc_val, 74, tee1)
    s.wire(v1x, tee1, cl, tee1)
    s.wire(cr, tee1, 86, tee1)
    s.junction(86, tee1)

    l1, r1 = s.series_h("R", r_t1, "220k", 96, tee1)
    s.wire(86, tee1, l1, tee1)
    s.wire(r1, tee1, 108, tee1)
    s.junction(108, tee1)
    s.sym("C", c_sh, ".0033u", 108, tee1 + 5.81)
    s.wire(108, tee1, 108, tee1 + 2.0)
    s.gnd(108, tee1 + 9.62)

    l2, r2 = s.series_h("R", r_t2, "220k", 120, tee1)
    s.wire(108, tee1, l2, tee1)
    s.wire(r2, tee1, 130, tee1)
    s.junction(130, tee1)

    # 500p bridge above R_t1 and R_t2
    by = tee1 - 11.0
    s.wire(86, tee1, 86, by)
    s.wire(130, tee1, 130, by)
    bl, br = s.series_h("C", c_br, "500p", 108, by)
    s.wire(86, by, bl, by)
    s.wire(br, by, 130, by)

    # --- Volume pot (500k-A) + optional tremolo LDR tap + 100k grid stopper ---
    vx = 144.0
    s.wire(130, tee1, vx, tee1)
    s.wire(vx, tee1, vx, y - 3.81)
    s.sym("POT", r_vol, "500k-A", vx, y, lx=-13.2, ly=5.4)
    s.wire(vx, y + 3.81, vx, y + 9.0)
    s.gnd(vx, y + 9.0)

    wx = vx + 5.08
    if trem_tap:
        # Channel II tremolo LDR shunt off R20 wiper ahead of R22
        tap_x = 156.0
        s.wire(wx, y, tap_x, y)
        s.junction(tap_x, y)
        s.wire(tap_x, y, tap_x, y + 11.0)
        s.glabel("TREM_LDR", tap_x, y + 11.0, 270)
        gl, gr = s.series_h("R", r_gs, "100k", 170, y)
        s.wire(tap_x, y, gl, y)
    else:
        gl, gr = s.series_h("R", r_gs, "100k", 168, y)
        s.wire(wx, y, gl, y)

    # --- V2 (6EU7) ---
    v2x = 192.0
    v2 = s.triode(v2_ref, "6EU7", v2x, y, unit=v2_unit)
    s.wire(gr, y, v2["g"][0], y)
    s.wire(v2x, v2["k"][1], v2x, y + 12)
    s.shunt_rc(rk2, "1.5k", ck2, ck2_val, v2x, y + 12, dx=8.0)

    tee2 = y - 14.0
    s.wire(v2x, v2["p"][1], v2x, tee2)
    s.junction(v2x, tee2)
    s.sym("R", rl2, "100k", v2x, tee2 - 3.81)
    s.wire(v2x, tee2 - 7.62, v2x, tee2 - 11.0)
    s.glabel("B+4", v2x, tee2 - 11.0, 90)
    return v2x, tee2


# ==================== CHANNEL I & CHANNEL II ================================
Y1 = 68.0
Y2 = 158.0

p2a_x, p2a_y = draw_channel(
    Y1, "Channel I", "J1", "J2", "R1", "R2", "R3",
    "V1A", 2, "R4", "C1", "20u", "R5", "C2", ".001u",
    "R6", "R7", "C3", "C4", "R8", "R10",
    "V2A", 2, "R9", "C5", ".1u", "R11", trem_tap=False,
)

p2b_x, p2b_y = draw_channel(
    Y2, "Channel II", "J3", "J4", "R13", "R14", "R15",
    "V1B", 1, "R16", "C6", "20u", "R17", "C7", ".01u",
    "R18", "R19", "C8", "C9", "R20", "R22",
    "V2B", 1, "R21", "C10", "20u", "R23", trem_tap=True,
)


# ==================== DIRECT-COUPLED MIXER & TONE ===========================
YM = 104.0
MX = 228.0
s.caption("Direct-coupled mixer, Tone (R25) and V3B driver (12AU7)", 220, 34, 1.45)

# V2A plate (p2a_y = 54) -> R12 (220k) -> MIX (YM = 104)
s.wire(p2a_x, p2a_y, MX, p2a_y)
s.wire(MX, p2a_y, MX, 74.0)
s.sym("R", "R12", "220k", MX, 77.81)
s.wire(MX, 81.62, MX, YM)

# V2B plate (p2b_y = 144) -> R24 (220k) -> MIX (YM = 104)
s.wire(p2b_x, p2b_y, MX, p2b_y)
s.junction(MX, p2b_y)
s.wire(MX, p2b_y, MX, 126.0)
s.sym("R", "R24", "220k", MX, 122.19)
s.wire(MX, 118.38, MX, YM)
s.junction(MX, YM)

# MIX bus runs right to C14 (.005u) -> V3B grid
s.wire(MX, YM, 296.0, YM)

# R52 (68k) and C13 (750p) shunts to GND off MIX bus (clear above y = 144!)
s.junction(242.0, YM)
s.wire(242.0, YM, 242.0, YM + 4.0)
s.sym("R", "R52", "68k", 242.0, YM + 7.81)
s.gnd(242.0, YM + 11.62)

s.junction(256.0, YM)
s.wire(256.0, YM, 256.0, YM + 4.0)
s.sym("C", "C13", "750p", 256.0, YM + 7.81)
s.gnd(256.0, YM + 11.62)

# Tone pot R25 (2M-A): wiper (pin 2) on MIX; pin 3 -> C12 (.02u) -> GND;
# pin 1 -> C11 (.001u) -> V2B plate. The source does not show which end is
# clockwise; pin 1 = clockwise = brighter is our reading. Turned through 180
# degrees: wiper on the left, pin 3 at the top, pin 1 at the bottom.
TX = 282.0
TY_POT = 124.0
s.sym("POT", "R25", "2M-A", TX, TY_POT, rot=180, lx=2.6, ly=-1.4, label_rot=0)
s.junction(TX - 5.08, YM)
s.wire(TX - 5.08, YM, TX - 5.08, TY_POT)

# Pin 3 -> C12 (.02u) -> GND (to the right, well above y=144)
s.wire(TX, TY_POT - 3.81, TX, TY_POT - 7.5)
c12l, c12r = s.series_h("C", "C12", ".02u", TX + 10.0, TY_POT - 7.5)
s.wire(TX, TY_POT - 7.5, c12l, TY_POT - 7.5)
s.wire(c12r, TY_POT - 7.5, TX + 18.0, TY_POT - 7.5)
s.gnd(TX + 18.0, TY_POT - 7.5, 0)

# Pin 1 -> C11 (.001u) -> V2B plate line (y = 144)
s.wire(TX, TY_POT + 3.81, TX, p2b_y)
c11l, c11r = s.series_h("C", "C11", ".001u", 256.0, p2b_y)
s.wire(MX, p2b_y, c11l, p2b_y)
s.wire(c11r, p2b_y, TX, p2b_y)


# ==================== V3B MIXER / DRIVER (12AU7) ============================
c14l, c14r = s.series_h("C", "C14", ".005u", 306.0, YM)
s.wire(296.0, YM, c14l, YM)
s.wire(c14r, YM, 322.0, YM)
s.junction(322.0, YM)
s.sym("R", "R26", "470k", 322.0, YM + 5.81)
s.wire(322.0, YM, 322.0, YM + 2.0)
s.gnd(322.0, YM + 9.62)

V3BX = 342.0
v3b = s.triode("V3B", "12AU7", V3BX, YM, unit=1)
s.wire(322.0, YM, v3b["g"][0], YM)
s.wire(V3BX, v3b["k"][1], V3BX, YM + 12.0)
s.shunt_rc("R27", "1.5k", "C15", ".1u", V3BX, YM + 12.0, dx=8.0)

TEE3B = YM - 14.0
s.wire(V3BX, v3b["p"][1], V3BX, TEE3B)
s.junction(V3BX, TEE3B)
s.sym("R", "R28", "100k", V3BX, TEE3B - 3.81)
s.wire(V3BX, TEE3B - 7.62, V3BX, TEE3B - 11.0)
s.glabel("B+3", V3BX, TEE3B - 11.0, 90)


# ==================== V4A CATHODYNE PHASE INVERTER (6EU7) ===================
s.caption("Cathodyne PI (V4A, 6EU7) and fixed-bias 7591 output (V5/V6, T2)",
          376, 34, 1.45)

c16l, c16r = s.series_h("C", "C16", ".005u", 362.0, TEE3B)
s.wire(V3BX, TEE3B, c16l, TEE3B)
s.wire(c16r, TEE3B, 380.0, TEE3B)
s.junction(380.0, TEE3B)

V4AX = 402.0
v4a = s.triode("V4A", "6EU7", V4AX, TEE3B, unit=2)
s.wire(380.0, TEE3B, v4a["g"][0], TEE3B)

# V4A plate load R32 (100k) to BP3, tee at Y_P4 = 74 -> C17 (.02u)
Y_P4 = 74.0
s.wire(V4AX, v4a["p"][1], V4AX, Y_P4)
s.junction(V4AX, Y_P4)
s.sym("R", "R32", "100k", V4AX, Y_P4 - 3.81)
s.wire(V4AX, Y_P4 - 7.62, V4AX, Y_P4 - 11.0)
s.glabel("B+3", V4AX, Y_P4 - 11.0, 90)

# V4A cathode: R30 (3.3k) -> K4J (y = 114) -> R31 (100k) -> GND
# R29 (470k) bootstrapped from grid (380, TEE3B) down to K4J (380 -> V4AX, 114)
Y_K4J = 114.0
s.wire(V4AX, v4a["k"][1], V4AX, 102.0)
s.sym("R", "R30", "3.3k", V4AX, 105.81)
s.wire(V4AX, 109.62, V4AX, Y_K4J)
s.junction(V4AX, Y_K4J)
s.wire(V4AX, Y_K4J, V4AX, Y_K4J + 4.0)
s.sym("R", "R31", "100k", V4AX, Y_K4J + 7.81)
s.gnd(V4AX, Y_K4J + 11.62)

# Bootstrapped grid leak R29 (470k)
s.wire(380.0, TEE3B, 380.0, 96.0)
s.sym("R", "R29", "470k", 380.0, 99.81)
s.wire(380.0, 103.62, 380.0, Y_K4J)
s.wire(380.0, Y_K4J, V4AX, Y_K4J)


# ==================== PUSH-PULL 7591 OUTPUT (V5, V6) & T2 ===================
Y_G5 = 74.0
Y_G6 = 144.0

# Upper drive: V4A plate -> C17 (.02u) -> G5A -> R35 (1.5k) -> V5 grid
c17l, c17r = s.series_h("C", "C17", ".02u", 424.0, Y_G5)
s.wire(V4AX, Y_P4, c17l, Y_G5)
s.wire(c17r, Y_G5, 444.0, Y_G5)
s.junction(444.0, Y_G5)

# Lower drive: K4J (402, 114) -> right to 414 -> down to Y_G6 -> C18 (.02u) -> G6A
s.wire(V4AX, Y_K4J, 414.0, Y_K4J)
s.wire(414.0, Y_K4J, 414.0, Y_G6)
c18l, c18r = s.series_h("C", "C18", ".02u", 426.0, Y_G6)
s.wire(414.0, Y_G6, c18l, Y_G6)
s.wire(c18r, Y_G6, 444.0, Y_G6)
s.junction(444.0, Y_G6)

# Fixed-bias grid leaks R33 (220k) and R34 (220k) meeting at NBIAS (-20 V)
Y_NB = 109.0
s.wire(444.0, Y_G5, 444.0, 86.0)
s.sym("R", "R33", "220k", 444.0, 89.81)
s.wire(444.0, 93.62, 444.0, Y_NB)
s.wire(444.0, Y_G6, 444.0, 132.0)
s.sym("R", "R34", "220k", 444.0, 128.19)
s.wire(444.0, 124.38, 444.0, Y_NB)
s.junction(444.0, Y_NB)
s.wire(444.0, Y_NB, 434.0, Y_NB)
s.glabel("-20V", 434.0, Y_NB, 180)

# Grid stoppers R35, R36 (1.5k) -> V5, V6 (7591)
r35l, r35r = s.series_h("R", "R35", "1.5k", 460.0, Y_G5)
s.wire(444.0, Y_G5, r35l, Y_G5)
r36l, r36r = s.series_h("R", "R36", "1.5k", 460.0, Y_G6)
s.wire(444.0, Y_G6, r36l, Y_G6)

V5X = 482.0
v5 = s.pentode("V5", "7591", V5X, Y_G5)
s.wire(r35r, Y_G5, v5["g1"][0], Y_G5)
s.wire(V5X, v5["k"][1], V5X, v5["k"][1] + 5.0)
s.gnd(V5X, v5["k"][1] + 5.0)
s.wire(*v5["g2"], V5X + 14.0, v5["g2"][1])
s.glabel("B+2", V5X + 14.0, v5["g2"][1], 0)

v6 = s.pentode("V6", "7591", V5X, Y_G6)
s.wire(r36r, Y_G6, v6["g1"][0], Y_G6)
s.wire(V5X, v6["k"][1], V5X, v6["k"][1] + 5.0)
s.gnd(V5X, v6["k"][1] + 5.0)
s.wire(*v6["g2"], V5X + 14.0, v6["g2"][1])
s.glabel("B+2", V5X + 14.0, v6["g2"][1], 0)

# Output transformer T2 (TF-P-6417)
OTX, OTY = 532.0, 109.0
ot = s.ot_pp("T2", "TF-P-6417", OTX, OTY, spec="8 Ohm sec.")
# V5 plate -> T2 PRI_A
s.wire(V5X, v5["p"][1], V5X, 56.0)
s.wire(V5X, 56.0, OTX - 16.0, 56.0)
s.wire(OTX - 16.0, 56.0, OTX - 16.0, ot["pri_a"][1])
s.wire(OTX - 16.0, ot["pri_a"][1], *ot["pri_a"])
# V6 plate -> T2 PRI_B
s.wire(V5X, v6["p"][1], V5X, 126.0)
s.wire(V5X, 126.0, OTX - 16.0, 126.0)
s.wire(OTX - 16.0, 126.0, OTX - 16.0, ot["pri_b"][1])
s.wire(OTX - 16.0, ot["pri_b"][1], *ot["pri_b"])
# T2 CT -> BP1 (+430 V)
s.wire(*ot["ct"], OTX - 14.0, OTY)
s.glabel("B+1", OTX - 14.0, OTY, 180)
# T2 secondary -> 8 Ohm speaker (no NFB)
s.wire(*ot["sec_h"], OTX + 18.0, ot["sec_h"][1])
s.glabel("SPKR_8R", OTX + 18.0, ot["sec_h"][1], 0)
s.wire(*ot["sec_c"], OTX + 16.0, ot["sec_c"][1])
s.gnd(OTX + 16.0, ot["sec_c"][1], 0)


# ==================== OPTICAL TREMOLO (V4B, V3A, R53) =======================
YT = 248.0
s.caption("Optical tremolo — V4B oscillator (6EU7), V3A bulb driver (12AU7) "
          "and LDR R53 (RE-LDR-430G) — excluded from DC model",
          10, YT - 40, 1.45)

# Phase-shift ladder (left of V4B): plate feedback bus at YT - 20 -> C20 -> C21 -> C22 -> V4B grid
V4BX = 104.0
v4b = s.triode("V4B", "6EU7", V4BX, YT, unit=1)
s.wire(V4BX, v4b["k"][1], V4BX, YT + 12.0)
s.gnd(V4BX, YT + 12.0)

TEE4B = YT - 16.0
s.wire(V4BX, v4b["p"][1], V4BX, TEE4B)
s.junction(V4BX, TEE4B)
s.sym("R", "R37", "150k", V4BX, TEE4B - 3.81)
s.wire(V4BX, TEE4B - 7.62, V4BX, TEE4B - 11.0)
s.glabel("B+3", V4BX, TEE4B - 11.0, 90)

# Phase-shift feedback left from V4B plate tee:
# TEE4B -> C20 (.022u) -> X_PS1 (R38 330k to GND) -> C21 (.022u) ->
# X_PS2 (R39 150k -> R41 1M-RA Freq -> S2 foot pedal -> GND) -> C22 (.01u) ->
# X_PS3 (R40 4.7M to GND) -> V4B grid
c20l, c20r = s.series_h("C", "C20", ".022u", 86.0, TEE4B)
s.wire(c20r, TEE4B, V4BX, TEE4B)
s.wire(74.0, TEE4B, c20l, TEE4B)
s.junction(74.0, TEE4B)
s.sym("R", "R38", "330k", 74.0, TEE4B + 5.81)
s.wire(74.0, TEE4B, 74.0, TEE4B + 2.0)
s.gnd(74.0, TEE4B + 9.62)

c21l, c21r = s.series_h("C", "C21", ".022u", 60.0, TEE4B)
s.wire(c21r, TEE4B, 74.0, TEE4B)
s.wire(46.0, TEE4B, c21l, TEE4B)
s.junction(46.0, TEE4B)

# R39 (150k) down to R41 (1M-RA Frequency rheostat, pin 3 open) -> S2 -> GND
s.wire(46.0, TEE4B, 46.0, TEE4B + 4.0)
s.sym("R", "R39", "150k", 46.0, TEE4B + 7.81)
s.wire(46.0, TEE4B + 11.62, 46.0, YT + 6.0)
# Turned through 180 degrees: wiper left, pin 1 at the bottom. Pin 1 (clockwise)
# is the end used, so clockwise is faster: our reading, not shown on the source.
R41X = 54.0
R41Y = YT + 6.0
s.sym("POT", "R41", "1M-RA", R41X, R41Y, rot=180, lx=2.6, ly=-3.0, label_rot=0)
s.wire(46.0, R41Y, R41X - 5.08, R41Y)
# R41 pin 1 (bottom) -> S2 foot switch -> GND (pin 3 open, waived)
s.wire(R41X, R41Y + 3.81, R41X, R41Y + 10.0)
s2l, s2r = s.switch("S2", "foot pedal", R41X + 10.0, R41Y + 10.0, lx=-3.4, ly=4.5)
s.wire(R41X, R41Y + 10.0, s2l, R41Y + 10.0)
s.wire(s2r, R41Y + 10.0, R41X + 20.0, R41Y + 10.0)
s.gnd(R41X + 20.0, R41Y + 10.0, 0)

# C22 (.01u) -> left down to YT -> R40 (4.7M to GND) -> V4B grid (96.38, YT)
c22l, c22r = s.series_h("C", "C22", ".01u", 32.0, TEE4B)
s.wire(c22r, TEE4B, 46.0, TEE4B)
s.wire(18.0, TEE4B, c22l, TEE4B)
s.wire(18.0, TEE4B, 18.0, YT)
s.wire(18.0, YT, 28.0, YT)
s.junction(28.0, YT)
s.sym("R", "R40", "4.7M", 28.0, YT + 5.81)
s.wire(28.0, YT, 28.0, YT + 2.0)
s.gnd(28.0, YT + 9.62)
# Grid wire: crosses R39's lead without joining, clear of R38's ground above it.
s.wire(28.0, YT, v4b["g"][0], YT)

# Output of V4B plate -> C19 (.02u) -> R42 (6.8M) -> R43 (250k-RA Depth) -> V3A grid
c19l, c19r = s.series_h("C", "C19", ".02u", 120.0, TEE4B)
s.wire(V4BX, TEE4B, c19l, TEE4B)
r42l, r42r = s.series_h("R", "R42", "6.8M", 136.0, TEE4B)
s.wire(c19r, TEE4B, r42l, TEE4B)
s.wire(r42r, TEE4B, 150.0, TEE4B)
s.wire(150.0, TEE4B, 150.0, YT - 3.81)
s.sym("POT", "R43", "250k-RA", 150.0, YT, lx=-14.5, ly=5.2)
s.wire(150.0, YT + 3.81, 150.0, YT + 9.0)
s.gnd(150.0, YT + 9.0)

# V3A (12AU7, unit 2: pins 1/2/3) tremolo lamp driver + R44 (500 Ohm WW gain set)
V3AX = 176.0
v3a = s.triode("V3A", "12AU7", V3AX, YT, unit=2)
s.wire(155.08, YT, v3a["g"][0], YT)

# R44 (500 Ohm WW / 200 Ohm min.) rheostat: wiper (pin 2) from V3A cathode,
# pin 1 to GND, pin 3 open (waived in sch_open_pins.yaml): clockwise = less
# resistance = more bulb current, our reading
R44X = 186.0
R44Y = YT + 15.0
s.sym("POT", "R44", "500 WW", R44X, R44Y, rot=180, lx=2.6, ly=-2.4, label_rot=0)
s.wire(V3AX, v3a["k"][1], V3AX, R44Y)
s.wire(V3AX, R44Y, R44X - 5.08, R44Y)
s.wire(R44X, R44Y + 3.81, R44X, R44Y + 8.0)
s.gnd(R44X, R44Y + 8.0)

# R53 (RE-LDR-430G optocoupler): bulb between BP5 (+155 V) and V3A plate (+150 V);
# photocell between TREM_LDR (R20 wiper) and GND.
OPX, OPY = 216.0, YT - 12.0
opto = s.opto("R53", "RE-LDR-430G", OPX, OPY, lx=-5.0, ly=-9.0)
# Bulb l1 (top-left) -> BP5 (+155 V)
s.wire(*opto["l1"], OPX - 14.0, opto["l1"][1])
s.glabel("B+5", OPX - 14.0, opto["l1"][1], 180)
# Bulb l2 (bot-left) -> V3A plate
s.wire(V3AX, v3a["p"][1], V3AX, opto["l2"][1])
s.wire(V3AX, opto["l2"][1], *opto["l2"])
# Photocell p1 (top-right) -> TREM_LDR; p2 (bot-right) -> GND
s.wire(*opto["p1"], OPX + 14.0, opto["p1"][1])
s.glabel("TREM_LDR", OPX + 14.0, opto["p1"][1], 0)
s.wire(*opto["p2"], OPX + 14.0, opto["p2"][1])
s.gnd(OPX + 14.0, opto["p2"][1], 0)


# ==================== POWER SUPPLY, RECTIFIER & -20 V BIAS ==================
PY = 236.0
s.caption("Power supply — T1 TF-60P, S1a/b/c (S-78), V7 GZ34, L1 TF-3021H, "
          "droppers and -20 V fixed bias",
          260, 198, 1.45)

PTX, PTY = 326.0, 236.0
pt = s.pt("T1", "TF-60P", PTX, PTY, spec="700V CT")

# Mains primary: MAINS A straight to T1.pri1; MAINS B -> F1 (3A) -> S1a -> T1.pri2.
s.glabel("MAINS A", 268.0, PTY - 5.08, 180)
s.wire(268.0, PTY - 5.08, *pt["pri1"])
s.glabel("MAINS B", 268.0, PTY + 5.08, 180)
fl, fr = s.fuse("F1", "3 A", 282.0, PTY + 5.08, lx=-2.6, ly=4.2)
s.wire(268.0, PTY + 5.08, fl, PTY + 5.08)
s1al, s1ar = s.switch("S1a", "S-78 pwr", 302.0, PTY + 5.08, lx=-4.0, ly=4.2)
s.wire(fr, PTY + 5.08, s1al, PTY + 5.08)
s.wire(s1ar, PTY + 5.08, *pt["pri2"])

# Polarity section S1b: its pole carries C24b (.022u, lettered C24 on the source)
# to chassis; one throw is the MAINS A lead, the other the lead between S1a and T1.
Y_POL = PTY - 20.0
XT = 303.08
s.wire(274.0, Y_POL, 274.0, Y_POL + 2.5)
s.gnd(274.0, Y_POL + 2.5)
c24bl, c24br = s.series_h("C", "C24b", ".022u", 282.0, Y_POL)
s.wire(274.0, Y_POL, c24bl, Y_POL)
s1bl, s1br = s.switch("S1b", "S-78 pol.", 298.0, Y_POL, lx=-12.0, ly=-6.8)
s.wire(c24br, Y_POL, s1bl, Y_POL)
s.wire(XT, Y_POL, XT, PTY - 5.08)               # throw on the MAINS A lead
s.junction(XT, PTY - 5.08)
s.wire(XT, Y_POL - 4.0, XT, Y_POL - 8.0)        # other throw: contact 4 mm away
s.wire(XT, Y_POL - 8.0, 310.0, Y_POL - 8.0)
s.wire(310.0, Y_POL - 8.0, 310.0, PTY + 5.08)   # crosses MAINS A, joins S1a's lead
s.junction(310.0, PTY + 5.08)

# Pilot lamp PL1 (6.3 V) below T1 across heater winding labels
pl = s.lamp("PL1", "6.3 V", PTX, PTY + 26.0)
s.wire(*pl["hi"], PTX, PTY + 18.5)
s.glabel("HTR_A", PTX, PTY + 18.5, 90)
s.wire(*pl["lo"], PTX, PTY + 34.5)
s.glabel("HTR_B", PTX, PTY + 34.5, 270)

# HT secondary -> HT_A, GND (CT), HT_B
s.wire(*pt["ht_a"], PTX + 14.0, PTY - 5.08)
s.glabel("HT_A", PTX + 14.0, PTY - 5.08, 0)
s.wire(*pt["ht_ct"], PTX + 14.0, PTY)
s.gnd(PTX + 14.0, PTY, 0)
s.wire(*pt["ht_b"], PTX + 14.0, PTY + 5.08)
s.glabel("HT_B", PTX + 14.0, PTY + 5.08, 0)

# V7 (GZ34): V7A unit 1 (pin 4) <- HT_A, V7B unit 2 (pin 6) <- HT_B, cathodes (pin 8) -> B+R
V7AX, V7BX = 368.0, 386.0
V7Y = 232.0
s.glabel("HT_A", V7AX, V7Y - 12.0, 90)
s.wire(V7AX, V7Y - 12.0, V7AX, V7Y - 7.62)
v7a = s.diode_tube("V7A", "GZ34", V7AX, V7Y, lx=-12.5, unit=1)
s.glabel("HT_B", V7BX, V7Y - 12.0, 90)
s.wire(V7BX, V7Y - 12.0, V7BX, V7Y - 7.62)
v7b = s.diode_tube("V7B", "GZ34", V7BX, V7Y, lx=6.2, unit=2)

RY = 246.0
s.wire(V7AX, v7a["k"][1], V7AX, RY)
s.wire(V7BX, v7b["k"][1], V7BX, RY)
s.wire(V7AX, RY, 404.0, RY)
s.junction(V7BX, RY)

# B+R (+435 V): C26a (20u) -> L1 (TF-3021H) -> BP1 (+430 V, C26b 10u)
s.junction(404.0, RY)
s.sym("C", "C26a", "20u", 404.0, RY + 5.81)
s.wire(404.0, RY, 404.0, RY + 2.0)
s.gnd(404.0, RY + 9.62)
s.wire(404.0, RY, 404.0, RY - 8.0)
s.glabel("B+0", 404.0, RY - 8.0, 90)

l1l, l1r = s.choke("L1", "TF-3021H", 424.0, RY)
s.wire(404.0, RY, l1l, RY)
s.wire(l1r, RY, 442.0, RY)

# BP1 (+430 V): C26b (10u)
s.junction(442.0, RY)
s.sym("C", "C26b", "10u", 442.0, RY + 5.81)
s.wire(442.0, RY, 442.0, RY + 2.0)
s.gnd(442.0, RY + 9.62)
s.wire(442.0, RY, 442.0, RY - 8.0)
s.glabel("B+1", 442.0, RY - 8.0, 90)

# R48 (1k) -> BP2 (+410 V, C26c 10u)
r48l, r48r = s.series_h("R", "R48", "1k", 458.0, RY)
s.wire(442.0, RY, r48l, RY)
s.wire(r48r, RY, 472.0, RY)
s.junction(472.0, RY)
s.sym("C", "C26c", "10u", 472.0, RY + 5.81)
s.wire(472.0, RY, 472.0, RY + 2.0)
s.gnd(472.0, RY + 9.62)
s.wire(472.0, RY, 472.0, RY - 8.0)
s.glabel("B+2", 472.0, RY - 8.0, 90)

# R47 (15k) -> S1c (standby, shunted by C23 .02u) -> BP3 (+305 V, C27b 10u)
r47l, r47r = s.series_h("R", "R47", "15k", 488.0, RY)
s.wire(472.0, RY, r47l, RY)
s.wire(r47r, RY, 502.0, RY)
s.junction(502.0, RY)
s1cl, s1cr = s.switch("S1c", "S-78 stby", 514.0, RY, lx=-4.2, ly=-6.2)
s.wire(502.0, RY, s1cl, RY)
s.wire(s1cr, RY, 526.0, RY)
s.junction(526.0, RY)
# C23 (.02u) snubber below S1c
s.wire(502.0, RY, 502.0, RY + 11.0)
c23l, c23r = s.series_h("C", "C23", ".02u", 514.0, RY + 11.0)
s.wire(502.0, RY + 11.0, c23l, RY + 11.0)
s.wire(c23r, RY + 11.0, 526.0, RY + 11.0)
s.wire(526.0, RY + 11.0, 526.0, RY)

s.wire(526.0, RY, 536.0, RY)
s.junction(536.0, RY)
s.sym("C", "C27b", "10u", 536.0, RY + 5.81)
s.wire(536.0, RY, 536.0, RY + 2.0)
s.gnd(536.0, RY + 9.62)
s.wire(536.0, RY, 536.0, RY - 8.0)
s.glabel("B+3", 536.0, RY - 8.0, 90)

# R46 (22k) -> BP4 (+225 V, C27c 10u)
r46l, r46r = s.series_h("R", "R46", "22k", 552.0, RY)
s.wire(536.0, RY, r46l, RY)
s.wire(r46r, RY, 566.0, RY)
s.sym("C", "C27c", "10u", 566.0, RY + 5.81)
s.wire(566.0, RY, 566.0, RY + 2.0)
s.gnd(566.0, RY + 9.62)
s.wire(566.0, RY, 566.0, RY - 8.0)
s.glabel("B+4", 566.0, RY - 8.0, 90)

# Dedicated tremolo bulb rail: BP1 -> R45 (25k) -> BP5 (+155 V, C27a 20u)
Y_SUB = 282.0
s.glabel("B+1", 364.0, Y_SUB, 180)
r45l, r45r = s.series_h("R", "R45", "25k", 378.0, Y_SUB)
s.wire(364.0, Y_SUB, r45l, Y_SUB)
s.wire(r45r, Y_SUB, 394.0, Y_SUB)
s.junction(394.0, Y_SUB)
s.sym("C", "C27a", "20u", 394.0, Y_SUB + 5.81)
s.wire(394.0, Y_SUB, 394.0, Y_SUB + 2.0)
s.gnd(394.0, Y_SUB + 9.62)
s.wire(394.0, Y_SUB, 404.0, Y_SUB)
s.glabel("B+5", 404.0, Y_SUB, 0)

# Fixed-bias supply (-20 V): HT_B -> R51 (390k) -> D1 (rot=180: K left, A right)
# -> C25 (20u) -> R50 (4.7k) -> C24a (20u) & R49 (51k) -> NBIAS (-20 V)
s.glabel("HT_B", 434.0, Y_SUB, 180)
r51l, r51r = s.series_h("R", "R51", "390k", 448.0, Y_SUB)
s.wire(434.0, Y_SUB, r51l, Y_SUB)
# D1 at rot=180: pin 2 (cathode/bar) at 462-5.08=456.92 (LEFT -> R51/HT_B),
# pin 1 (anode/triangle) at 462+5.08=467.08 (RIGHT -> C25/R50/NBIAS -20 V).
s.sym("DIODE_SS", "D1", "diode", 464.0, Y_SUB, rot=180, lx=-2.0, ly=-5.8, label_rot=0)
s.wire(r51r, Y_SUB, 464.0 - 5.08, Y_SUB)
s.wire(464.0 + 5.08, Y_SUB, 478.0, Y_SUB)
s.junction(478.0, Y_SUB)
s.sym("C", "C25", "20u", 478.0, Y_SUB + 5.81)
s.wire(478.0, Y_SUB, 478.0, Y_SUB + 2.0)
s.gnd(478.0, Y_SUB + 9.62)

r50l, r50r = s.series_h("R", "R50", "4.7k", 494.0, Y_SUB)
s.wire(478.0, Y_SUB, r50l, Y_SUB)
s.wire(r50r, Y_SUB, 508.0, Y_SUB)
s.junction(508.0, Y_SUB)
s.sym("C", "C24a", "20u", 508.0, Y_SUB + 5.81)
s.wire(508.0, Y_SUB, 508.0, Y_SUB + 2.0)
s.gnd(508.0, Y_SUB + 9.62)

s.wire(508.0, Y_SUB, 524.0, Y_SUB)
s.junction(524.0, Y_SUB)
s.sym("R", "R49", "51k", 524.0, Y_SUB + 5.81)
s.wire(524.0, Y_SUB, 524.0, Y_SUB + 2.0)
s.gnd(524.0, Y_SUB + 9.62)
s.wire(524.0, Y_SUB, 536.0, Y_SUB)
s.glabel("-20V", 536.0, Y_SUB, 0)

s.write(OUT)
print(f"wrote {OUT}")
