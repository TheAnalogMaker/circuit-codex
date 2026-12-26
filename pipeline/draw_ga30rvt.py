#!/usr/bin/env python3
"""Generate amps/ga30rvt/schematic.kicad_sch from the stage-template library.

Values per Gibson's undated factory "GA-30RVT" drawing (archived at Schematic
Heaven — see amps/ga30rvt/meta.yaml). Redrawn from circuit facts, never traced.

Socket order and printed pin numbers (factory sheet):
  V1 (6EU7, 9LS): V1A Channel I input (unit 2: pins 4/5/6),
                  V1B Channel II input (unit 1: pins 7/8/9).
  V2 (6EU7, 9LS): V2A Channel I post-tone (unit 2: pins 4/5/6),
                  V2B Channel II post-tone (unit 1: pins 7/8/9).
  V3 (6EU7, 9LS): V3A cathodyne phase inverter (unit 1: pins 7/8/9),
                  V3B reverb recovery (unit 2: pins 4/5/6).
  V4 (12AU7, 9A): V4A upper push-pull driver (unit 1: pins 6/7/8),
                  V4B lower push-pull driver (unit 2: pins 1/2/3).
  V5, V6 (7591):  Fixed-bias push-pull output pair (pins 3 P, 4/8 G2, 5 K, 6 G1).
  V7 (12AU7, 9A): V7A reverb driver (unit 1: pins 6/7/8),
                  V7B tremolo bulb driver (unit 2: pins 1/2/3 — excluded).
  V8 (6EU7, 9LS): V8A reverb send (unit 2: pins 4/5/6),
                  V8B tremolo oscillator (unit 1: pins 7/8/9 — excluded).
  V9 (0A2, 5BO):  Cold-cathode glow-discharge regulator (+150 V, pins 1/5 A, 2/4/7 K).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "ga30rvt" / "schematic.kicad_sch"
s = Sch()

# ============================ NOTES BAND =============================
s.note("Factory designators R1–R75 and C1–C43 (skipping C24–C26 and C32) are preserved; "
       "can, switch and diode sections are written C23a, C31a, SW1a, D2a here (capitals "
       "on the drawing). Jacks J1–J5, contacts J1a–J4a, F1, PL1/PL2 (factory NE1/NE2), "
       "OPTO1 (LDR-1) and TANK1 carry this site's designators.")
s.note("Tube pins follow the factory drawing (6EU7 9LS, 12AU7 9A, 7591 8KG with screens "
       "4,8 tied, 0A2 5BO with anode 1,5 and cathode 2,4,7 — drawing letters pins 1 and 7). "
       "V9 is a cold-cathode tube with no heater; it is drawn here with the rectifier-tube symbol.")
s.note("Input mute contacts J1a–J4a are isolated from the jack tips and CLOSED when empty: "
       "with both jacks of a channel empty the first grid is grounded; a plug in either jack "
       "opens the chain and leaves the 470k grid leak active.")
s.note("SW-78 rotary switch (SW1a–SW1d): Off, Standby (SW1a closed, PL2/NE2 lit, SW1d open) "
       "and two On positions (PL1/NE1 lit, SW1d closed, SW1b switching C33 between mains "
       "leads). SW1b and SW1c each have a second throw, drawn as the open end beside the contact.")
s.note("Foot switches: closing SW2 mutes the reverb. Opening SW3 stops the tremolo oscillator; the "
       "drawing letters OFF beside SW3's closed contact, which does not fit the circuit. "
       "Clockwise is our reading for every control: louder, brighter, more bass, more mid, "
       "faster, deeper, and more lamp current at R66. The drawing marks no direction.")
s.note("Potentiometer tapers per parts legend: R6/R40 10M C3 RA, R9/R43 500k C2 Audio, "
       "R74/R75/R57/R67 250k C2 Audio, R13/R47 1M 30% RA (lettered 1M DA), R72 1.5M C3 RA, "
       "R66 500 Ohm WW. Not drawn: T1 6.3 V CT heater leads, electrostatic shield, the cord's ground wire and ground clip, "
       "and SP1 (10-in 8 Ohm) + SP2 (12-in 8 Ohm) wired in series (16 Ohm) across T2.")


def draw_channel(y: float, tag: str, j_top: str, j_bot: str,
                 r_in1: str, r_in2: str, c_in: str, r_leak: str,
                 v1_ref: str, v1_unit: int, rk1: str, ck1: str, rl1: str,
                 c_b1: str, c_b1_val: str, c_b2: str, r_bass: str,
                 r_btop: str, r_bbot: str, r_bbot_val: str, r_loud: str,
                 c_br: str, r_m1: str, r_m2: str, c_msh: str, r_mid: str,
                 v2_ref: str, v2_unit: int, rk2: str, c_tk: str, c_tp: str,
                 r_treb: str, rl2: str, ch2: bool = False) -> tuple[float, float]:
    """Draw one complete 6EU7 channel (V1 -> Bass/Loudness -> bridged-T Mid -> V2 + Treble).
    Returns (v2_plate_tee_x, v2_plate_tee_y)."""
    cap_extra = " (reverb send & return + tremolo LDR)" if ch2 else ""
    s.caption(f"{tag} — {v1_ref} / {v2_ref} (6EU7), Bass, Loudness, bridged-T Mid, active Treble{cap_extra}",
              10, y - 34, 1.45)

    # --- Input pair + twin 68k + .0047u coupler + 470k grid leak + series mute contacts ---
    ja = s.jack(j_top, f"{tag} 2", 11, y - 6.54, mirror=True, lx=-9.5, ly=-6.6)
    jb = s.jack(j_bot, f"{tag} 1", 11, y + 6.54, mirror=True, lx=-9.5, ly=-6.6)
    for j in (ja, jb):
        sx, sy = j["sleeve"]
        s.wire(sx, sy, 18.0, sy)
        s.wire(18.0, sy, 18.0, sy + 2.5)
        s.gnd(18.0, sy + 2.5)
    jn_x = 40.0
    for j, rref in ((ja, r_in1), (jb, r_in2)):
        ty = j["tip"][1]
        l, r = s.series_h("R", rref, "68k", 30.0, ty)
        s.wire(j["tip"][0], ty, l, ty)
        s.wire(r, ty, jn_x, ty)
        s.wire(jn_x, ty, jn_x, y)
    s.junction(jn_x, y)

    cl_in, cr_in = s.series_h("C", c_in, ".0047u", 48.0, y)
    s.wire(jn_x, y, cl_in, y)
    gb = 58.0
    s.wire(cr_in, y, gb, y)
    s.junction(gb, y)
    s.wire(gb, y, gb, y + 4.0)
    s.sym("R", r_leak, "470k", gb, y + 7.81)
    s.gnd(gb, y + 11.62)

    # Isolated mute contacts J_top_a and J_bot_a in series from V1 grid to GND
    yc = y - 21.0
    s.wire(gb, y, gb, yc)
    a_l, a_r = s.switch(f"{j_top}a", "closed when empty", 42.0, yc, lx=-7.0, ly=-5.6)
    b_l, b_r = s.switch(f"{j_bot}a", "closed when empty", 20.0, yc, lx=-7.0, ly=-5.6)
    s.wire(gb, yc, a_r, yc)
    s.wire(a_l, yc, b_r, yc)
    s.wire(b_l, yc, 8.0, yc)
    s.wire(8.0, yc, 8.0, yc + 2.5)
    s.gnd(8.0, yc + 2.5)

    # --- V1 (6EU7) ---
    v1x = 72.0
    v1 = s.triode(v1_ref, "6EU7", v1x, y, unit=v1_unit)
    s.wire(gb, y, v1["g"][0], y)
    s.wire(v1x, v1["k"][1], v1x, y + 12.0)
    s.shunt_rc(rk1, "1.5k", ck1, "20u", v1x, y + 12.0, dx=8.0)

    tee1 = y - 14.0
    s.wire(v1x, v1["p"][1], v1x, tee1)
    s.junction(v1x, tee1)
    s.sym("R", rl1, "100k", v1x, tee1 - 3.81)
    s.wire(v1x, tee1 - 7.62, v1x, tee1 - 11.0)
    s.glabel("B+4", v1x, tee1 - 11.0, 90)

    # --- Bass & Loudness network (C_b1, C_b2, R_bass 10M-RA, R_btop 68k, R_bbot, R_loud 500k-A) ---
    c1l, c1r = s.series_h("C", c_b1, c_b1_val, 88.0, tee1)
    s.wire(v1x, tee1, c1l, tee1)
    xb1 = 100.0
    s.wire(c1r, tee1, xb1, tee1)
    s.junction(xb1, tee1)

    c2l, c2r = s.series_h("C", c_b2, ".001u", 112.0, tee1)
    s.wire(xb1, tee1, c2l, tee1)
    xb2 = 124.0
    s.wire(c2r, tee1, xb2, tee1)
    s.junction(xb2, tee1)

    # R_bass (10M-RA) below xb1: pin 1 (CW, top) at xb1/tee1, pin 2 (wiper, right) to R_btop/R_bbot
    yb_pot = y + 2.0
    s.wire(xb1, tee1, xb1, yb_pot - 3.81)
    s.sym("POT", r_bass, "10M-RA", xb1, yb_pot, lx=-13.8, ly=3.6)

    # R_btop (68k) from (xb2, tee1) down to yb_pot; R_bbot from (xb2, yb_pot) down
    s.wire(xb2, tee1, xb2, yb_pot - 12.0)
    s.sym("R", r_btop, "68k", xb2, yb_pot - 8.19)
    s.wire(xb2, yb_pot - 4.38, xb2, yb_pot)
    s.junction(xb2, yb_pot)
    s.wire(xb1 + 5.08, yb_pot, xb2, yb_pot)

    s.wire(xb2, yb_pot, xb2, yb_pot + 4.0)
    s.sym("R", r_bbot, r_bbot_val, xb2, yb_pot + 7.81)
    if ch2:
        # Channel II: R40 pin 3 (CCW) joins R42 bottom and feeds REV_SEND (R57 top)
        y_rev = yb_pot + 16.0
        s.wire(xb1, yb_pot + 3.81, xb1, y_rev)
        s.wire(xb2, yb_pot + 11.62, xb2, y_rev)
        s.wire(xb1, y_rev, xb2, y_rev)
        s.junction(xb2, y_rev)
        s.wire(xb2, y_rev, xb2 + 12.0, y_rev)
        s.glabel("REV_SEND", xb2 + 12.0, y_rev, 0)
        # Channel II also has C43 (.001u) from Loudness top to GND
        xc43 = 136.0
        s.wire(xb2, tee1, xc43, tee1)
        s.junction(xc43, tee1)
        s.sym("C", "C43", ".001u", xc43, tee1 - 5.81)
        s.wire(xc43, tee1, xc43, tee1 - 2.0)
        s.gnd(xc43, tee1 - 9.62, 90)
        vx = 148.0
        s.wire(xc43, tee1, vx, tee1)
    else:
        # Channel I: R6 pin 3 (CCW) open (waived); R8 (470k) bottom grounded
        s.gnd(xb2, yb_pot + 11.62)
        vx = 144.0
        s.wire(xb2, tee1, vx, tee1)

    # Loudness pot R9 / R43 (500k-A)
    s.wire(vx, tee1, vx, y - 3.81)
    s.sym("POT", r_loud, "500k-A", vx, y, lx=-13.2, ly=5.4)
    s.wire(vx, y + 3.81, vx, y + 9.0)
    s.gnd(vx, y + 9.0)

    # --- Bridged-T Mid network (500p C_br across R_m1 150k + R_m2 150k, C_msh .01u -> R_mid 250k-A) ---
    xm0 = vx + 12.0
    s.wire(vx + 5.08, y, xm0, y)
    s.junction(xm0, y)
    m1l, m1r = s.series_h("R", r_m1, "150k", xm0 + 10.0, y)
    s.wire(xm0, y, m1l, y)
    xm1 = xm0 + 20.0
    s.wire(m1r, y, xm1, y)
    s.junction(xm1, y)
    m2l, m2r = s.series_h("R", r_m2, "150k", xm1 + 10.0, y)
    s.wire(xm1, y, m2l, y)
    xm2 = xm1 + 20.0
    s.wire(m2r, y, xm2, y)
    s.junction(xm2, y)

    # 500p bridge above R_m1 + R_m2
    by = y - 12.0
    s.wire(xm0, y, xm0, by)
    s.wire(xm2, y, xm2, by)
    bl, br = s.series_h("C", c_br, "500p", xm1, by)
    s.wire(xm0, by, bl, by)
    s.wire(br, by, xm2, by)

    # Shunt C_msh (.01u) down to Mid rheostat R74/R75 (250k-A, pin 1 CW open, pin 3 CCW grounded)
    s.wire(xm1, y, xm1, y + 4.0)
    s.sym("C", c_msh, ".01u", xm1, y + 7.81)
    ym_pot = y + 19.0
    s.wire(xm1, y + 11.62, xm1, ym_pot)
    # Place pot to left of xm1 with rot=0: wiper (right) meets xm1! Pin 3 bottom -> GND, pin 1 top open.
    pmx = xm1 - 5.08
    s.sym("POT", r_mid, "250k-A", pmx, ym_pot, lx=-13.2, ly=2.2)
    s.wire(pmx, ym_pot + 3.81, pmx, ym_pot + 7.0)
    s.gnd(pmx, ym_pot + 7.0)

    # Channel II: reverb return + tremolo LDR land on V2B grid (xm2 -> V2B grid)
    if ch2:
        xtap = xm2 + 8.0
        s.wire(xm2, y, xtap, y)
        s.junction(xtap, y)
        s.wire(xtap, y, xtap, y + 11.0)
        s.glabel("CH2_FX", xtap, y + 11.0, 270)
        v2x = xtap + 16.0
        s.wire(xtap, y, v2x - 7.62, y)
    else:
        v2x = xm2 + 20.0
        s.wire(xm2, y, v2x - 7.62, y)

    # --- V2 (6EU7) + plate-to-cathode active Treble (C_tp .022u, R_treb 1M-RA, C_tk .22u) ---
    v2 = s.triode(v2_ref, "6EU7", v2x, y, unit=v2_unit)
    yk2 = y + 12.0
    s.wire(v2x, v2["k"][1], v2x, yk2)
    s.junction(v2x, yk2)
    s.sym("R", rk2, "1.5k", v2x, yk2 + 3.81, lx=-9.0, ly=0.0)
    s.gnd(v2x, yk2 + 7.62)

    tee2 = y - 14.0
    s.wire(v2x, v2["p"][1], v2x, tee2)
    s.junction(v2x, tee2)
    s.sym("R", rl2, "100k", v2x, tee2 - 3.81)
    s.wire(v2x, tee2 - 7.62, v2x, tee2 - 11.0)
    s.glabel("B+4", v2x, tee2 - 11.0, 90)

    # Active Treble pot R13 / R47 (1M-RA, rot=180: pin 3 CCW top -> C_tp -> plate,
    # pin 1 CW bottom -> C_tk -> cathode, pin 2 wiper left -> GND)
    trx = v2x + 22.0
    try_pot = y + 2.0
    s.wire(v2x, tee2, trx, tee2)
    s.junction(trx, tee2)
    s.wire(trx, tee2, trx, tee2 + 3.0)
    s.sym("C", c_tp, ".022u", trx, tee2 + 6.81)
    s.wire(trx, tee2 + 10.62, trx, try_pot - 3.81)
    s.sym("POT", r_treb, "1M-RA", trx, try_pot, rot=180, lx=2.6, ly=-1.8, label_rot=0)
    # Wiper (left at trx - 5.08, try_pot) -> short drop to GND
    s.wire(trx - 5.08, try_pot, trx - 8.5, try_pot)
    s.wire(trx - 8.5, try_pot, trx - 8.5, try_pot + 3.0)
    s.gnd(trx - 8.5, try_pot + 3.0)
    # Cathode C_tk (.22u) from (v2x, yk2) right to (trx, yk2) -> R_treb pin 1 (bottom)
    ckl, ckr = s.series_h("C", c_tk, ".22u", v2x + 11.0, yk2)
    s.wire(v2x, yk2, ckl, yk2)
    s.wire(ckr, yk2, trx, yk2)
    s.wire(trx, yk2, trx, try_pot + 3.81)

    return trx, tee2


# ==================== CHANNEL I & CHANNEL II ================================
Y1 = 74.0
Y2 = 178.0

p2a_x, p2a_y = draw_channel(
    Y1, "Channel I", "J1", "J2", "R1", "R2", "C1", "R3",
    "V1A", 2, "R4", "C2", "R5",
    "C3", ".01u", "C4", "R6", "R7", "R8", "470k", "R9",
    "C5", "R10", "R11", "C6", "R74",
    "V2A", 2, "R12", "C7", "C8", "R13", "R14", ch2=False,
)

p2b_x, p2b_y = draw_channel(
    Y2, "Channel II", "J3", "J4", "R35", "R36", "C15", "R37",
    "V1B", 1, "R38", "C16", "R39",
    "C17", ".047u", "C18", "R40", "R41", "R42", "220k", "R43",
    "C19", "R44", "R45", "C20", "R75",
    "V2B", 1, "R46", "C21", "C22", "R47", "R48", ch2=True,
)


# ==================== MIXER & CATHODYNE PI (V3A, 6EU7) ======================
YM = 114.0
MX = 294.0
s.caption("Mixer, cathodyne PI (V3A, 6EU7) and push-pull driver (V4, 12AU7)", 286, 40, 1.45)

# V2A plate (p2a_y = 60) -> R15 (330k) -> MIX (YM = 114)
s.wire(p2a_x, p2a_y, MX, p2a_y)
s.wire(MX, p2a_y, MX, 82.0)
s.sym("R", "R15", "330k", MX, 85.81)
s.wire(MX, 89.62, MX, YM)

# V2B plate (p2b_y = 164) -> R16 (100k) -> MIX (YM = 114)
s.wire(p2b_x, p2b_y, MX, p2b_y)
s.wire(MX, p2b_y, MX, 140.0)
s.sym("R", "R16", "100k", MX, 136.19)
s.wire(MX, 132.38, MX, YM)
s.junction(MX, YM)

# C9 (500p) shunt to GND at MIX + C10 (.0047u) -> V3A grid
s.wire(MX, YM, 308.0, YM)
s.junction(308.0, YM)
s.wire(308.0, YM, 308.0, YM + 4.0)
s.sym("C", "C9", "500p", 308.0, YM + 7.81)
s.gnd(308.0, YM + 11.62)

c10l, c10r = s.series_h("C", "C10", ".0047u", 322.0, YM)
s.wire(308.0, YM, c10l, YM)
X_G3 = 336.0
s.wire(c10r, YM, X_G3, YM)
s.junction(X_G3, YM)

# V3A (6EU7, unit 1: pins 7/8/9)
V3AX = 356.0
v3a = s.triode("V3A", "6EU7", V3AX, YM, unit=1)
s.wire(X_G3, YM, v3a["g"][0], YM)

# Plate load R20 (100k) to B+3 (+275 V), tee at Y_P3 = 82
Y_P3 = 82.0
s.wire(V3AX, v3a["p"][1], V3AX, Y_P3)
s.junction(V3AX, Y_P3)
s.sym("R", "R20", "100k", V3AX, Y_P3 - 3.81)
s.wire(V3AX, Y_P3 - 7.62, V3AX, Y_P3 - 11.0)
s.glabel("B+3", V3AX, Y_P3 - 11.0, 90)

# Cathode: R18 (3.3k) -> K3J (y = 140) -> R19 (100k) -> GND; bootstrapped R17 (470k) from G3A to K3J
Y_K3J = 140.0
s.wire(V3AX, v3a["k"][1], V3AX, 126.0)
s.sym("R", "R18", "3.3k", V3AX, 129.81)
s.wire(V3AX, 133.62, V3AX, Y_K3J)
s.junction(V3AX, Y_K3J)
s.wire(V3AX, Y_K3J, V3AX, Y_K3J + 4.0)
s.sym("R", "R19", "100k", V3AX, Y_K3J + 7.81)
s.gnd(V3AX, Y_K3J + 11.62)

s.wire(X_G3, YM, X_G3, 124.0)
s.sym("R", "R17", "470k", X_G3, 127.81)
s.wire(X_G3, 131.62, X_G3, Y_K3J)
s.wire(X_G3, Y_K3J, V3AX, Y_K3J)


# ==================== PUSH-PULL DRIVER (V4A / V4B, 12AU7) ===================
Y_U = 82.0
Y_L = 158.0

# Upper: V3A plate (Y_P3 = 82) -> C11 (.01u) -> R21 (470k) -> V4A grid
c11l, c11r = s.series_h("C", "C11", ".01u", 378.0, Y_U)
s.wire(V3AX, Y_P3, c11l, Y_U)
X_G4 = 394.0
s.wire(c11r, Y_U, X_G4, Y_U)
s.junction(X_G4, Y_U)
s.wire(X_G4, Y_U, X_G4, Y_U + 4.0)
s.sym("R", "R21", "470k", X_G4, Y_U + 7.81)
s.gnd(X_G4, Y_U + 11.62)

# Lower: K3J (356, 140) -> right to 368 -> down to Y_L -> C12 (.01u) -> R22 (470k) -> V4B grid
s.wire(V3AX, Y_K3J, 368.0, Y_K3J)
s.wire(368.0, Y_K3J, 368.0, Y_L)
c12l, c12r = s.series_h("C", "C12", ".01u", 380.0, Y_L)
s.wire(368.0, Y_L, c12l, Y_L)
s.wire(c12r, Y_L, X_G4, Y_L)
s.junction(X_G4, Y_L)
s.wire(X_G4, Y_L, X_G4, Y_L + 4.0)
s.sym("R", "R22", "470k", X_G4, Y_L + 7.81)
s.gnd(X_G4, Y_L + 11.62)

# V4A (12AU7 unit 1: pins 6/7/8) & V4B (12AU7 unit 2: pins 1/2/3)
V4X = 416.0
v4a = s.triode("V4A", "12AU7", V4X, Y_U, unit=1)
s.wire(X_G4, Y_U, v4a["g"][0], Y_U)
s.wire(V4X, v4a["k"][1], V4X, Y_U + 10.0)
s.sym("R", "R23", "2.7k", V4X, Y_U + 13.81)
s.gnd(V4X, Y_U + 17.62)
Y_P4A = Y_U - 12.0
s.wire(V4X, v4a["p"][1], V4X, Y_P4A)
s.junction(V4X, Y_P4A)
s.sym("R", "R25", "100k", V4X, Y_P4A - 3.81)
s.wire(V4X, Y_P4A - 7.62, V4X, Y_P4A - 11.0)
s.glabel("B+2", V4X, Y_P4A - 11.0, 90)

v4b = s.triode("V4B", "12AU7", V4X, Y_L, unit=2)
s.wire(X_G4, Y_L, v4b["g"][0], Y_L)
s.wire(V4X, v4b["k"][1], V4X, Y_L + 10.0)
s.sym("R", "R24", "2.7k", V4X, Y_L + 13.81)
s.gnd(V4X, Y_L + 17.62)
Y_P4B = Y_L - 12.0
s.wire(V4X, v4b["p"][1], V4X, Y_P4B)
s.junction(V4X, Y_P4B)
s.sym("R", "R26", "100k", V4X, Y_P4B - 3.81)
s.wire(V4X, Y_P4B - 7.62, V4X, Y_P4B - 11.0)
s.glabel("B+2", V4X, Y_P4B - 11.0, 90)


# ==================== PUSH-PULL 7591 OUTPUT (V5, V6), T2 & MONITOR ==========
s.caption("Fixed-bias 7591 output (V5/V6), T2 TF-P-6417-1 and Monitor Jack", 456, 40, 1.45)

Y_G5 = Y_P4A   # 70.0
Y_G6 = Y_P4B   # 146.0

c13l, c13r = s.series_h("C", "C13", ".022u", 442.0, Y_G5)
s.wire(V4X, Y_P4A, c13l, Y_G5)
X_B5 = 462.0
s.wire(c13r, Y_G5, X_B5, Y_G5)
s.junction(X_B5, Y_G5)

c14l, c14r = s.series_h("C", "C14", ".022u", 442.0, Y_G6)
s.wire(V4X, Y_P4B, c14l, Y_G6)
s.wire(c14r, Y_G6, X_B5, Y_G6)
s.junction(X_B5, Y_G6)

# Fixed-bias grid leaks R27/R28 (220k) meeting at -18.4V
Y_NB = 108.0
s.wire(X_B5, Y_G5, X_B5, 84.0)
s.sym("R", "R27", "220k", X_B5, 87.81)
s.wire(X_B5, 91.62, X_B5, Y_NB)
s.wire(X_B5, Y_G6, X_B5, 132.0)
s.sym("R", "R28", "220k", X_B5, 128.19)
s.wire(X_B5, 124.38, X_B5, Y_NB)
s.junction(X_B5, Y_NB)
s.wire(X_B5, Y_NB, X_B5 - 10.0, Y_NB)
s.glabel("-18.4V", X_B5 - 10.0, Y_NB, 180)

# Grid stoppers R29, R30 (1.5k) -> V5, V6 (7591)
r29l, r29r = s.series_h("R", "R29", "1.5k", 478.0, Y_G5)
s.wire(X_B5, Y_G5, r29l, Y_G5)
r30l, r30r = s.series_h("R", "R30", "1.5k", 478.0, Y_G6)
s.wire(X_B5, Y_G6, r30l, Y_G6)

V5X = 502.0
v5 = s.pentode("V5", "7591", V5X, Y_G5)
s.wire(r29r, Y_G5, v5["g1"][0], Y_G5)
s.wire(V5X, v5["k"][1], V5X, v5["k"][1] + 5.0)
s.gnd(V5X, v5["k"][1] + 5.0)
# Screen stopper R31 (1k) -> B+1 (+390 V)
r31l, r31r = s.series_h("R", "R31", "1k", V5X + 18.0, v5["g2"][1])
s.wire(*v5["g2"], r31l, v5["g2"][1])
s.wire(r31r, v5["g2"][1], V5X + 26.0, v5["g2"][1])
s.glabel("B+1", V5X + 26.0, v5["g2"][1], 0)

v6 = s.pentode("V6", "7591", V5X, Y_G6)
s.wire(r30r, Y_G6, v6["g1"][0], Y_G6)
s.wire(V5X, v6["k"][1], V5X, v6["k"][1] + 5.0)
s.gnd(V5X, v6["k"][1] + 5.0)
# Screen stopper R32 (1k) -> B+1 (+390 V)
r32l, r32r = s.series_h("R", "R32", "1k", V5X + 18.0, v6["g2"][1])
s.wire(*v6["g2"], r32l, v6["g2"][1])
s.wire(r32r, v6["g2"][1], V5X + 26.0, v6["g2"][1])
s.glabel("B+1", V5X + 26.0, v6["g2"][1], 0)

# Output transformer T2 (TF-P-6417-1)
OTX, OTY = 562.0, 108.0
ot = s.ot_pp("T2", "TF-P-6417-1", OTX, OTY, spec="16 Ohm (2x8)")
s.wire(V5X, v5["p"][1], V5X, 54.0)
s.wire(V5X, 54.0, OTX - 16.0, 54.0)
s.wire(OTX - 16.0, 54.0, OTX - 16.0, ot["pri_a"][1])
s.wire(OTX - 16.0, ot["pri_a"][1], *ot["pri_a"])

s.wire(V5X, v6["p"][1], V5X, 128.0)
s.wire(V5X, 128.0, OTX - 16.0, 128.0)
s.wire(OTX - 16.0, 128.0, OTX - 16.0, ot["pri_b"][1])
s.wire(OTX - 16.0, ot["pri_b"][1], *ot["pri_b"])

s.wire(*ot["ct"], OTX - 14.0, OTY)
s.glabel("B+1", OTX - 14.0, OTY, 180)

# T2 secondary -> SPKR_16R (SP1 10" 8R + SP2 12" 8R in series) + Monitor Jack pad (R33 47k, R34 470, J5)
X_SEC = OTX + 18.0
s.wire(*ot["sec_h"], X_SEC, ot["sec_h"][1])
s.junction(X_SEC, ot["sec_h"][1])
s.wire(X_SEC, ot["sec_h"][1], X_SEC + 10.0, ot["sec_h"][1])
s.glabel("SPKR_16R", X_SEC + 10.0, ot["sec_h"][1], 0)
s.wire(*ot["sec_c"], X_SEC, ot["sec_c"][1])
s.gnd(X_SEC, ot["sec_c"][1], 0)

# Monitor Jack pad above T2 secondary: R33 (47k) -> J5 tip + R34 (470) to GND
Y_MON = 78.0
s.wire(X_SEC, ot["sec_h"][1], X_SEC, Y_MON)
r33l, r33r = s.series_h("R", "R33", "47k", X_SEC + 10.0, Y_MON)
s.wire(X_SEC, Y_MON, r33l, Y_MON)
X_MON = X_SEC + 22.0
s.wire(r33r, Y_MON, X_MON, Y_MON)
s.junction(X_MON, Y_MON)
s.wire(X_MON, Y_MON, X_MON, Y_MON + 4.0)
s.sym("R", "R34", "470", X_MON, Y_MON + 7.81)
s.gnd(X_MON, Y_MON + 11.62)

j5 = s.jack("J5", "Monitor", X_MON + 14.0, Y_MON + 2.54, lx=4.0, ly=-6.5)
s.wire(X_MON, Y_MON, *j5["tip"])
s.wire(*j5["sleeve"], X_MON + 7.0, j5["sleeve"][1])
s.wire(X_MON + 7.0, j5["sleeve"][1], X_MON + 7.0, j5["sleeve"][1] + 2.5)
s.gnd(X_MON + 7.0, j5["sleeve"][1] + 2.5)


# ==================== SPRING REVERB (V8A, V7A, T3, TANK1, V3B, SW2) =========
YR = 276.0
s.caption("Spring reverb — V8A (6EU7), V7A (12AU7), T3 TF-E-6400, TANK1, V3B (6EU7) and SW2",
          10, YR - 38, 1.45)

# REV_SEND -> R57 (250k-A Reverb pot) -> V8A (6EU7 unit 2: pins 4/5/6)
s.glabel("REV_SEND", 20.0, YR - 10.0, 180)
s.wire(20.0, YR - 10.0, 28.0, YR - 10.0)
s.wire(28.0, YR - 10.0, 28.0, YR - 3.81)
s.sym("POT", "R57", "250k-A", 28.0, YR, lx=-13.2, ly=5.0)
s.wire(28.0, YR + 3.81, 28.0, YR + 9.0)
s.gnd(28.0, YR + 9.0)

V8AX = 50.0
v8a = s.triode("V8A", "6EU7", V8AX, YR, unit=2)
s.wire(28.0 + 5.08, YR, v8a["g"][0], YR)
s.wire(V8AX, v8a["k"][1], V8AX, YR + 12.0)
s.shunt_rc("R58", "1.5k", "C34", ".1u", V8AX, YR + 12.0, dx=8.0)

TEE8A = YR - 14.0
s.wire(V8AX, v8a["p"][1], V8AX, TEE8A)
s.junction(V8AX, TEE8A)
s.sym("R", "R59", "100k", V8AX, TEE8A - 3.81)
s.wire(V8AX, TEE8A - 7.62, V8AX, TEE8A - 11.0)
s.glabel("B+4", V8AX, TEE8A - 11.0, 90)

# C35 (.0047u) -> R60 (220k) -> V7A (12AU7 unit 1: pins 6/7/8)
c35l, c35r = s.series_h("C", "C35", ".0047u", 68.0, TEE8A)
s.wire(V8AX, TEE8A, c35l, TEE8A)
s.wire(c35r, TEE8A, 82.0, TEE8A)
s.wire(82.0, TEE8A, 82.0, YR)
s.junction(82.0, YR)
s.wire(82.0, YR, 82.0, YR + 4.0)
s.sym("R", "R60", "220k", 82.0, YR + 7.81)
s.gnd(82.0, YR + 11.62)

V7AX = 102.0
v7a = s.triode("V7A", "12AU7", V7AX, YR, unit=1)
s.wire(82.0, YR, v7a["g"][0], YR)
s.wire(V7AX, v7a["k"][1], V7AX, YR + 10.0)
s.sym("R", "R61", "1.2k", V7AX, YR + 13.81)
s.gnd(V7AX, YR + 17.62)

# T3 (TF-E-6400) reverb driver transformer: pri_p <- V7A plate, pri_b <- B+5 (+255 V)
T3X, T3Y = 132.0, YR - 8.0
t3 = s.ot_se("T3", "TF-E-6400", T3X, T3Y)
s.wire(V7AX, v7a["p"][1], V7AX, t3["pri_p"][1])
s.wire(V7AX, t3["pri_p"][1], *t3["pri_p"])
s.wire(*t3["pri_b"], T3X - 15.0, t3["pri_b"][1])
s.wire(T3X - 15.0, t3["pri_b"][1], T3X - 15.0, t3["pri_b"][1] + 8.0)
s.glabel("B+5", T3X - 15.0, t3["pri_b"][1] + 8.0, 270)

# Spring tank TANK1 between T3 secondary and V3B grid
TKX, TKY = 166.0, T3Y
tk = s.tank("TANK1", "spring tank", TKX, TKY)
s.wire(*t3["sec_h"], *tk["in_h"])
s.wire(*t3["sec_c"], *tk["in_c"])
s.junction(149.0, t3["sec_c"][1])
s.wire(149.0, t3["sec_c"][1], 149.0, t3["sec_c"][1] + 5.0)
s.gnd(149.0, t3["sec_c"][1] + 5.0)

s.wire(*tk["out_c"], TKX + 14.0, tk["out_c"][1])
s.gnd(TKX + 14.0, tk["out_c"][1], 0)

# R63 (220k) || C36 (.001u) to GND at V3B grid
s.wire(*tk["out_h"], 194.0, tk["out_h"][1])
s.wire(194.0, tk["out_h"][1], 194.0, YR)
s.junction(194.0, YR)
s.wire(194.0, YR, 194.0, YR + 4.0)
s.sym("R", "R63", "220k", 194.0, YR + 7.81)
s.gnd(194.0, YR + 11.62)

s.wire(194.0, YR, 206.0, YR)
s.junction(206.0, YR)
s.wire(206.0, YR, 206.0, YR + 4.0)
s.sym("C", "C36", ".001u", 206.0, YR + 7.81)
s.gnd(206.0, YR + 11.62)

# V3B (6EU7 unit 2: pins 4/5/6) reverb recovery
V3BX = 224.0
v3b = s.triode("V3B", "6EU7", V3BX, YR, unit=2)
s.wire(206.0, YR, v3b["g"][0], YR)
s.wire(V3BX, v3b["k"][1], V3BX, YR + 12.0)
s.shunt_rc("R64", "1.5k", "C37", "20u", V3BX, YR + 12.0, dx=8.0)

TEE3B = YR - 14.0
s.wire(V3BX, v3b["p"][1], V3BX, TEE3B)
s.junction(V3BX, TEE3B)
s.sym("R", "R62", "100k", V3BX, TEE3B - 3.81)
s.wire(V3BX, TEE3B - 7.62, V3BX, TEE3B - 11.0)
s.glabel("B+4", V3BX, TEE3B - 11.0, 90)

# C38 (.0047u) -> SW2 (foot switch OFF -> GND) + R65 (1.5M) -> CH2_FX (V2B grid)
c38l, c38r = s.series_h("C", "C38", ".0047u", 242.0, TEE3B)
s.wire(V3BX, TEE3B, c38l, TEE3B)
X_SW2 = 256.0
s.wire(c38r, TEE3B, X_SW2, TEE3B)
s.junction(X_SW2, TEE3B)
# SW2 foot switch below X_SW2 (closed = reverb OFF)
s.wire(X_SW2, TEE3B, X_SW2, YR + 6.0)
sw2l, sw2r = s.switch("SW2", "reverb foot", X_SW2 + 8.0, YR + 6.0, lx=-4.0, ly=4.5)
s.wire(X_SW2, YR + 6.0, sw2l, YR + 6.0)
s.wire(sw2r, YR + 6.0, X_SW2 + 18.0, YR + 6.0)
s.gnd(X_SW2 + 18.0, YR + 6.0, 0)

r65l, r65r = s.series_h("R", "R65", "1.5M", 272.0, TEE3B)
s.wire(X_SW2, TEE3B, r65l, TEE3B)
s.wire(r65r, TEE3B, 286.0, TEE3B)
s.glabel("CH2_FX", 286.0, TEE3B, 0)


# ==================== OPTICAL TREMOLO (V8B, V7B, OPTO1, SW3) ================
YT = 276.0
s.caption("Optical tremolo — V8B oscillator (6EU7), V7B bulb driver (12AU7) and OPTO1 (LDR-1) — excluded from DC model",
          320, YT - 38, 1.45)

V8BX = 414.0
v8b = s.triode("V8B", "6EU7", V8BX, YT, unit=1)
s.wire(V8BX, v8b["k"][1], V8BX, YT + 12.0)
s.gnd(V8BX, YT + 12.0)

TEE8B = YT - 16.0
s.wire(V8BX, v8b["p"][1], V8BX, TEE8B)
s.junction(V8BX, TEE8B)
s.sym("R", "R69", "150k", V8BX, TEE8B - 3.81)
s.wire(V8BX, TEE8B - 7.62, V8BX, TEE8B - 11.0)
s.glabel("VR150", V8BX, TEE8B - 11.0, 90)

# Phase-shift ladder left of V8B: C40 (.022u) / R70 (330k) -> C41 (.022u) / R71 (150k)+R72 (1.5M-RA)+SW3 -> C42 (.01u) / R73 (4.7M) -> V8B grid
c40l, c40r = s.series_h("C", "C40", ".022u", 396.0, TEE8B)
s.wire(c40r, TEE8B, V8BX, TEE8B)
s.wire(384.0, TEE8B, c40l, TEE8B)
s.junction(384.0, TEE8B)
s.sym("R", "R70", "330k", 384.0, TEE8B + 5.81)
s.wire(384.0, TEE8B, 384.0, TEE8B + 2.0)
s.gnd(384.0, TEE8B + 9.62)

c41l, c41r = s.series_h("C", "C41", ".022u", 370.0, TEE8B)
s.wire(c41r, TEE8B, 384.0, TEE8B)
s.wire(356.0, TEE8B, c41l, TEE8B)
s.junction(356.0, TEE8B)

s.wire(356.0, TEE8B, 356.0, TEE8B + 4.0)
s.sym("R", "R71", "150k", 356.0, TEE8B + 7.81)
s.wire(356.0, TEE8B + 11.62, 356.0, YT + 8.0)
# R72 (1.5M-RA Freq rheostat, rot=180: wiper left, pin 1 CW bottom -> SW3 -> GND, pin 3 CCW top open)
R72X, R72Y = 364.0, YT + 8.0
s.sym("POT", "R72", "1.5M-RA", R72X, R72Y, rot=180, lx=2.6, ly=-3.0, label_rot=0)
s.wire(356.0, R72Y, R72X - 5.08, R72Y)
s.wire(R72X, R72Y + 3.81, R72X, R72Y + 10.0)
sw3l, sw3r = s.switch("SW3", "trem foot", R72X + 10.0, R72Y + 10.0, lx=-3.4, ly=4.5)
s.wire(R72X, R72Y + 10.0, sw3l, R72Y + 10.0)
s.wire(sw3r, R72Y + 10.0, R72X + 20.0, R72Y + 10.0)
s.gnd(R72X + 20.0, R72Y + 10.0, 0)

c42l, c42r = s.series_h("C", "C42", ".01u", 342.0, TEE8B)
s.wire(c42r, TEE8B, 356.0, TEE8B)
s.wire(328.0, TEE8B, c42l, TEE8B)
s.wire(328.0, TEE8B, 328.0, YT)
s.wire(328.0, YT, 338.0, YT)
s.junction(338.0, YT)
s.sym("R", "R73", "4.7M", 338.0, YT + 5.81)
s.wire(338.0, YT, 338.0, YT + 2.0)
s.gnd(338.0, YT + 9.62)
s.wire(338.0, YT, v8b["g"][0], YT)

# V8B plate -> C39 (.022u) -> R68 (470k) -> R67 (250k-A Depth) -> V7B (12AU7 unit 2: pins 1/2/3)
c39l, c39r = s.series_h("C", "C39", ".022u", 432.0, TEE8B)
s.wire(V8BX, TEE8B, c39l, TEE8B)
r68l, r68r = s.series_h("R", "R68", "470k", 448.0, TEE8B)
s.wire(c39r, TEE8B, r68l, TEE8B)
s.wire(r68r, TEE8B, 464.0, TEE8B)
s.wire(464.0, TEE8B, 464.0, YT - 3.81)
s.sym("POT", "R67", "250k-A", 464.0, YT, lx=-14.0, ly=5.2)
s.wire(464.0, YT + 3.81, 464.0, YT + 9.0)
s.gnd(464.0, YT + 9.0)

V7BX = 492.0
v7b = s.triode("V7B", "12AU7", V7BX, YT, unit=2)
s.wire(464.0 + 5.08, YT, v7b["g"][0], YT)

# R66 (500 WW control, unlabelled on the factory sheet): rot=180 -> wiper (left) meets V7BX,
# pin 1 (CW, bottom) -> GND so clockwise = more lamp current (our reading), pin 3 (top) open (waived).
R66X, R66Y = V7BX + 5.08, YT + 16.0
s.wire(V7BX, v7b["k"][1], V7BX, R66Y)
s.sym("POT", "R66", "500 WW", R66X, R66Y, rot=180, lx=2.6, ly=-1.8, label_rot=0)
s.wire(R66X, R66Y + 3.81, R66X, R66Y + 7.0)
s.gnd(R66X, R66Y + 7.0)

# OPTO1 (LDR-1): bulb between VR150 (+150 V) and V7B plate (+140 V); photocell between CH2_FX (V2B grid) and GND
OPX, OPY = 532.0, YT - 12.0
opto = s.opto("OPTO1", "LDR-1", OPX, OPY, lx=-5.0, ly=-9.0)
s.wire(*opto["l1"], OPX - 14.0, opto["l1"][1])
s.glabel("VR150", OPX - 14.0, opto["l1"][1], 180)
s.wire(V7BX, v7b["p"][1], V7BX, opto["l2"][1])
s.wire(V7BX, opto["l2"][1], *opto["l2"])
s.wire(*opto["p1"], OPX + 14.0, opto["p1"][1])
s.glabel("CH2_FX", OPX + 14.0, opto["p1"][1], 0)
s.wire(*opto["p2"], OPX + 14.0, opto["p2"][1])
s.gnd(OPX + 14.0, opto["p2"][1], 0)


# ==================== POWER SUPPLY, 0A2 REGULATOR & -18.4 V BIAS ============
PY = 368.0
s.caption("Power supply — T1 TF-100P, SW-78 (SW1a–d), PL1/PL2 (NE1/NE2), D2a/D2b (DI-57), "
          "L1 TF-3021-H, V9 (0A2) and -18.4 V bias (D1 DI-71B)",
          10, PY - 38, 1.45)

PTX, PTY = 104.0, PY
pt = s.pt("T1", "TF-100P", PTX, PTY, spec="630V CT")

# Mains primary: MAINS A straight to T1.pri1; MAINS B -> F1 (2A) -> SW1a -> T1.pri2
s.glabel("MAINS A", 32.0, PTY - 5.08, 180)
s.wire(32.0, PTY - 5.08, *pt["pri1"])
s.glabel("MAINS B", 32.0, PTY + 5.08, 180)
fl, fr = s.fuse("F1", "2 A", 48.0, PTY + 5.08, lx=-2.6, ly=4.2)
s.wire(32.0, PTY + 5.08, fl, PTY + 5.08)
s1al, s1ar = s.switch("SW1a", "SW-78 pwr", 68.0, PTY + 5.08, lx=-4.0, ly=4.2)
s.wire(fr, PTY + 5.08, s1al, PTY + 5.08)
s.wire(s1ar, PTY + 5.08, *pt["pri2"])

# Polarity section SW1b: pole -> C33 (.022u) -> GND; throws on MAINS A and switched primary lead
Y_POL = PTY - 22.0
XT = 72.08
s.wire(40.0, Y_POL, 40.0, Y_POL + 2.5)
s.gnd(40.0, Y_POL + 2.5)
c33l, c33r = s.series_h("C", "C33", ".022u", 50.0, Y_POL)
s.wire(40.0, Y_POL, c33l, Y_POL)
s1bl, s1br = s.switch("SW1b", "SW-78 pol.", 67.0, Y_POL, lx=-12.0, ly=-6.8)
s.wire(c33r, Y_POL, s1bl, Y_POL)
s.wire(XT, Y_POL, XT, PTY - 5.08)
s.junction(XT, PTY - 5.08)
s.wire(XT, Y_POL - 4.0, XT, Y_POL - 8.0)
s.wire(XT, Y_POL - 8.0, 80.0, Y_POL - 8.0)
s.wire(80.0, Y_POL - 8.0, 80.0, PTY + 5.08)
s.junction(80.0, PTY + 5.08)

# Neon indicators PL1 (NE1, On) & PL2 (NE2, Standby) switched by SW1c across T1 primary
Y_NE = PTY + 26.0
s.wire(80.0, PTY + 5.08, 80.0, Y_NE - 6.0)
s.wire(80.0, Y_NE - 6.0, 60.0, Y_NE - 6.0)
s.junction(74.0, Y_NE - 6.0)
pl1 = s.lamp("PL1", "NE1", 60.0, Y_NE)
pl2 = s.lamp("PL2", "NE2", 74.0, Y_NE)
s.wire(60.0, Y_NE - 6.0, *pl1["hi"])
s.wire(74.0, Y_NE - 6.0, *pl2["hi"])
s.wire(*pl1["lo"], 60.0, Y_NE + 8.0)
s1cl, s1cr = s.switch("SW1c", "SW-78 ind.", 46.0, Y_NE + 8.0, lx=-5.0, ly=4.2)
s.wire(60.0, Y_NE + 8.0, s1cr, Y_NE + 8.0)                # throw used in both On positions -> NE1
s.wire(*pl2["lo"], 74.0, Y_NE + 16.0)                     # standby throw (open here) -> NE2
s.wire(74.0, Y_NE + 16.0, s1cr, Y_NE + 16.0)
s.wire(s1cr, Y_NE + 16.0, s1cr, Y_NE + 12.0)
s.text("On", 53.0, Y_NE + 6.4, 1.2)
s.text("Standby", 53.0, Y_NE + 14.4, 1.2)
s.wire(s1cl, Y_NE + 8.0, 32.0, Y_NE + 8.0)
s.glabel("MAINS A", 32.0, Y_NE + 8.0, 180)

# HT secondary -> HT_A, GND (CT), HT_B
s.wire(*pt["ht_a"], PTX + 14.0, PTY - 5.08)
s.glabel("HT_A", PTX + 14.0, PTY - 5.08, 0)
s.wire(*pt["ht_ct"], PTX + 14.0, PTY)
s.gnd(PTX + 14.0, PTY, 0)
s.wire(*pt["ht_b"], PTX + 14.0, PTY + 5.08)
s.glabel("HT_B", PTX + 14.0, PTY + 5.08, 0)

# Full-wave silicon HV rectifiers D2a / D2b (DI-57, rot=0: A left, K right -> +400 V B+0)
DX = 152.0
RY = PTY - 4.0
s.glabel("HT_A", DX - 12.0, RY - 6.0, 180)
s.wire(DX - 12.0, RY - 6.0, DX - 5.08, RY - 6.0)
s.sym("DIODE_SS", "D2a", "DI-57", DX, RY - 6.0, rot=0, lx=-2.0, ly=-5.8)

s.glabel("HT_B", DX - 12.0, RY + 6.0, 180)
s.wire(DX - 12.0, RY + 6.0, DX - 5.08, RY + 6.0)
s.sym("DIODE_SS", "D2b", "DI-57", DX, RY + 6.0, rot=0, lx=-2.0, ly=4.0)

X_B0 = 172.0
s.wire(DX + 5.08, RY - 6.0, X_B0, RY - 6.0)
s.wire(DX + 5.08, RY + 6.0, X_B0, RY + 6.0)
s.wire(X_B0, RY - 6.0, X_B0, RY + 6.0)
s.junction(X_B0, RY)

# C31a (20u, +400 V) -> L1 (TF-3021-H) -> C30 (40u, +390 V B+1)
s.wire(X_B0, RY, X_B0 + 10.0, RY)
X_C31A = 182.0
s.junction(X_C31A, RY)
s.sym("C", "C31a", "20u", X_C31A, RY + 5.81)
s.wire(X_C31A, RY, X_C31A, RY + 2.0)
s.gnd(X_C31A, RY + 9.62)
s.wire(X_C31A, RY, X_C31A, RY - 8.0)
s.glabel("B+0", X_C31A, RY - 8.0, 90)

l1l, l1r = s.choke("L1", "TF-3021-H", 204.0, RY)
s.wire(X_C31A, RY, l1l, RY)
X_B1 = 224.0
s.wire(l1r, RY, X_B1, RY)
s.junction(X_B1, RY)
s.sym("C", "C30", "40u", X_B1, RY + 5.81)
s.wire(X_B1, RY, X_B1, RY + 2.0)
s.gnd(X_B1, RY + 9.62)
s.wire(X_B1, RY, X_B1, RY - 8.0)
s.glabel("B+1", X_B1, RY - 8.0, 90)

# R53 (2.5k) -> SW1d (standby, bridged by C27 .022u) -> B+2 (+300 V, C31b 20u)
r53l, r53r = s.series_h("R", "R53", "2.5k", 242.0, RY)
s.wire(X_B1, RY, r53l, RY)
s.wire(r53r, RY, 258.0, RY)
s.junction(258.0, RY)
s1dl, s1dr = s.switch("SW1d", "SW-78 stby", 272.0, RY, lx=-4.5, ly=-6.2)
s.wire(258.0, RY, s1dl, RY)
s.wire(s1dr, RY, 286.0, RY)
s.junction(286.0, RY)
# C27 (.022u) snubber below SW1d
s.wire(258.0, RY, 258.0, RY + 11.0)
c27l, c27r = s.series_h("C", "C27", ".022u", 272.0, RY + 11.0)
s.wire(258.0, RY + 11.0, c27l, RY + 11.0)
s.wire(c27r, RY + 11.0, 286.0, RY + 11.0)
s.wire(286.0, RY + 11.0, 286.0, RY)

X_B2 = 300.0
s.wire(286.0, RY, X_B2, RY)
s.junction(X_B2, RY)
s.sym("C", "C31b", "20u", X_B2, RY + 5.81)
s.wire(X_B2, RY, X_B2, RY + 2.0)
s.gnd(X_B2, RY + 9.62)
s.wire(X_B2, RY, X_B2, RY - 8.0)
s.glabel("B+2", X_B2, RY - 8.0, 90)

# R50 (4.7k) -> B+3 (+275 V, C23c 10u) -> R49 (4.7k) -> B+4 (+250 V, C23b 10u)
r50l, r50r = s.series_h("R", "R50", "4.7k", 318.0, RY)
s.wire(X_B2, RY, r50l, RY)
X_B3 = 336.0
s.wire(r50r, RY, X_B3, RY)
s.junction(X_B3, RY)
s.sym("C", "C23c", "10u", X_B3, RY + 5.81)
s.wire(X_B3, RY, X_B3, RY + 2.0)
s.gnd(X_B3, RY + 9.62)
s.wire(X_B3, RY, X_B3, RY - 8.0)
s.glabel("B+3", X_B3, RY - 8.0, 90)

r49l, r49r = s.series_h("R", "R49", "4.7k", 354.0, RY)
s.wire(X_B3, RY, r49l, RY)
X_B4 = 372.0
s.wire(r49r, RY, X_B4, RY)
s.sym("C", "C23b", "10u", X_B4, RY + 5.81)
s.wire(X_B4, RY, X_B4, RY + 2.0)
s.gnd(X_B4, RY + 9.62)
s.wire(X_B4, RY, X_B4, RY - 8.0)
s.glabel("B+4", X_B4, RY - 8.0, 90)

# Reverb / 0A2 regulator branch: B+2 (+300 V) -> R51 (1.5k) -> B+5 (+255 V, C23a 20u) -> R52 (5k) -> VR150 (+150 V, V9 0A2)
Y_VR = RY
s.glabel("B+2", 398.0, Y_VR, 180)
r51l, r51r = s.series_h("R", "R51", "1.5k", 412.0, Y_VR)
s.wire(398.0, Y_VR, r51l, Y_VR)
X_B5R = 428.0
s.wire(r51r, Y_VR, X_B5R, Y_VR)
s.junction(X_B5R, Y_VR)
s.sym("C", "C23a", "20u", X_B5R, Y_VR + 5.81)
s.wire(X_B5R, Y_VR, X_B5R, Y_VR + 2.0)
s.gnd(X_B5R, Y_VR + 9.62)
s.wire(X_B5R, Y_VR, X_B5R, Y_VR - 8.0)
s.glabel("B+5", X_B5R, Y_VR - 8.0, 90)

r52l, r52r = s.series_h("R", "R52", "5k", 446.0, Y_VR)
s.wire(X_B5R, Y_VR, r52l, Y_VR)
X_V9 = 466.0
s.wire(r52r, Y_VR, X_V9, Y_VR)
s.junction(X_V9, Y_VR)
s.wire(X_V9, Y_VR, X_V9 + 14.0, Y_VR)
s.glabel("VR150", X_V9 + 14.0, Y_VR, 0)

# V9 (0A2 glow-discharge shunt regulator): anode (pin 1,5) at VR150, cathode (pin 2,4,7) to GND
v9 = s.diode_tube("V9", "0A2", X_V9, Y_VR + 12.0, lx=6.5)
s.wire(X_V9, Y_VR, *v9["a"])
s.wire(*v9["k"], X_V9, Y_VR + 22.0)
s.gnd(X_V9, Y_VR + 22.0)

# Fixed-bias supply (-18.4 V): HT_B -> R56 (330k) -> D1 (DI-71B, rot=180: K left, A right)
# -> C29 (20u) -> R55 (7.5k) -> C28 (20u) & R54 (47k) -> -18.4V
Y_BI = RY + 36.0
s.glabel("HT_B", 168.0, Y_BI, 180)
r56l, r56r = s.series_h("R", "R56", "330k", 184.0, Y_BI)
s.wire(168.0, Y_BI, r56l, Y_BI)
# D1 rot=180: pin 2 (cathode/bar) at 204-5.08 (LEFT -> R56/HT_B), pin 1 (anode) at 204+5.08 (RIGHT -> C29)
s.sym("DIODE_SS", "D1", "DI-71B", 204.0, Y_BI, rot=180, lx=-2.4, ly=-5.8, label_rot=0)
s.wire(r56r, Y_BI, 204.0 - 5.08, Y_BI)
s.wire(204.0 + 5.08, Y_BI, 222.0, Y_BI)
s.junction(222.0, Y_BI)
s.sym("C", "C29", "20u", 222.0, Y_BI + 5.81)
s.wire(222.0, Y_BI, 222.0, Y_BI + 2.0)
s.gnd(222.0, Y_BI + 9.62)

r55l, r55r = s.series_h("R", "R55", "7.5k", 240.0, Y_BI)
s.wire(222.0, Y_BI, r55l, Y_BI)
s.wire(r55r, Y_BI, 258.0, Y_BI)
s.junction(258.0, Y_BI)
s.sym("C", "C28", "20u", 258.0, Y_BI + 5.81)
s.wire(258.0, Y_BI, 258.0, Y_BI + 2.0)
s.gnd(258.0, Y_BI + 9.62)

s.wire(258.0, Y_BI, 276.0, Y_BI)
s.junction(276.0, Y_BI)
s.sym("R", "R54", "47k", 276.0, Y_BI + 5.81)
s.wire(276.0, Y_BI, 276.0, Y_BI + 2.0)
s.gnd(276.0, Y_BI + 9.62)
s.wire(276.0, Y_BI, 290.0, Y_BI)
s.glabel("-18.4V", 290.0, Y_BI, 0)

s.write(OUT)
print(f"wrote {OUT}")
