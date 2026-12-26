#!/usr/bin/env python3
"""Generate amps/ga79/schematic.kicad_sch from the stage-template library.

Values per Gibson's undated factory "GA-79" drawing (archived at Schematic
Heaven — see amps/ga79/meta.yaml). Redrawn from circuit facts, never traced.

Socket order and printed pin numbers (factory TUBE PLACEMENT CHART & VOLTAGE CHART):
  V1 (6EU7, 9LS): V1A Channel 1 first stage (unit 2: pins 4/5/6),
                  V1B Channel 2 first stage (unit 1: pins 7/8/9).
  V2 (6EU7, 9LS): V2A Channel 1 second stage (unit 2: pins 4/5/6),
                  V2B Channel 2 second stage (unit 1: pins 7/8/9).
  V3 (6EU7, 9LS): V3A unused (unit 2: pins 4/5/6 — dashed in VOLTAGE CHART),
                  V3B tremolo phase-shift oscillator (unit 1: pins 7/8/9 — excluded).
  V4, V5 (6BQ5):  Channel 1 cathode-biased push-pull output pair (pins 2 G1, 3 K, 7 P, 9 G2).
  V6 (6EU7, 9LS): V6A Channel 1 cathodyne phase inverter (unit 2: pins 4/5/6),
                  V6B Channel 2 cathodyne phase inverter (unit 1: pins 7/8/9).
  V7, V8 (6BQ5):  Channel 2 cathode-biased push-pull output pair (pins 2 G1, 3 K, 7 P, 9 G2).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "ga79" / "schematic.kicad_sch"
s = Sch()

# ============================ NOTES BAND =============================
s.note("Tube designators V1–V8 and all pin numbers match Gibson's undated GA-79 "
       "drawing and VOLTAGE CHART. Passive designators are our own "
       "codes; the factory sheet prints no passive designators, no resistor "
       "wattages, no capacitor voltage ratings, no diode part numbers, and no "
       "transformer or choke ratings beyond 260-0-260 V AC HT.")
s.note("Stereo TRS jack J3 is drawn as its Tip (J3a, Channel 1) and Ring "
       "(J3b, Channel 2) normalling sections; both normal to ground when empty. "
       "The factory sheet does not letter tip or ring: tip to Channel 1 is our reading. "
       "Isolated NC contacts J1a/J2a (Channel 1) and J4a/J5a (Channel 2) are "
       "separate from the mono jack tips and CLOSED while empty (drawn open): "
       "with all jacks empty both V1 grids are grounded; with Stereo only, "
       "they bypass RST1/RST2 (220k).")
s.note("Clockwise direction is our reading; the factory sheet marks none and names "
       "only FREQ and DEPTH. Volumes (VR2, VR4) clockwise louder; Tones "
       "(VR1, VR3) clockwise brighter (pin 1 grounded, pin 3 at tone output); "
       "Tremolo Frequency (VR5, rheostat, pin 3 open) clockwise faster; "
       "Depth (VR6) clockwise deeper.")
s.note("V3A (6EU7 unit 2, pins 4–6) is unused and dashed in the VOLTAGE CHART. "
       "Tremolo (V3B) modulates Channel 1's output grids (V4/V5 via TREM) only; "
       "Channel 2 (V7/V8) stays dry, carries no 1.5k grid stoppers, and drives "
       "its internal speaker directly with no external speaker jack. RP1 "
       "cannot be read with confidence: 68k is our best guess, 51k also fits. RK3 is "
       "printed 1K, but the chart (122 V plate, 0.85 V cathode) points to about 1.5k.")
s.note("Power Supply Chassis (T1, RS1/RS2, D1–D4, C1, L1, C2) connects to the "
       "amplifier chassis via an 8-pin octal umbilical carrying mains (looped "
       "through F1, SW1 and SW2 in the amp chassis), filtered B+ (+324 V), "
       "heaters (centre tap tied to HT CT / ground inside the supply chassis), "
       "and chassis ground. Fit a three-wire grounded mains cord and omit CPOL "
       "(.022u) on any modern build. Internal speakers and mains cord GND CLIP "
       "are not drawn.")


def draw_channel(
    y: float,
    tag: str,
    j_top: str,
    j_bot: str,
    j_st: str,
    st_lbl: str,
    r_in1: str,
    r_in2: str,
    r_st: str,
    r_g1: str,
    v1_ref: str,
    v_unit: int,
    rk1: str,
    ck1: str,
    rl1: str,
    cc1: str,
    ct1: str,
    rt1: str,
    rt2: str,
    cb1: str,
    vr_tone: str,
    j_phono: str,
    vr_vol: str,
    v2_ref: str,
    rk2: str,
    ck2: str,
    rl2: str,
    cc2: str,
    v6_ref: str,
    rg6: str,
    rl6: str,
    rk6: str,
    rc6: str,
    cc_hi: str,
    cc_lo: str,
    rgl_hi: str,
    rgl_lo: str,
    rgs_hi: str | None,
    rgs_lo: str | None,
    v_hi: str,
    v_lo: str,
    rk_out: str,
    ck_out: str,
    ot_ref: str,
    spk_lbl: str,
    ext_jack: str | None,
    trem_return: bool,
) -> tuple[float, float]:
    """Draw one complete GA-79 stereo channel from input jacks to output transformer.
    Returns (v6_grid_x, v6_grid_y) so SW3 Stereo/Mono can bridge the two channels."""
    s.caption(
        f"{tag} — {v1_ref}/{v2_ref}/{v6_ref} (6EU7), {v_hi}/{v_lo} (6BQ5)"
        + (" — tremolo modulated + Ext. Speaker" if trem_return else " — dry channel"),
        10.0, y - 34.0, 1.45,
    )

    # --- Input jacks: 2 mono jacks (51k) + Stereo TRS half (220k) + NC chain ---
    ja = s.jack(j_top, f"{tag} 1", 11.0, y - 10.0, mirror=True, lx=-9.5, ly=-6.6)
    jb = s.jack(j_bot, f"{tag} 2", 11.0, y + 6.0, mirror=True, lx=-9.5, ly=-6.6)
    jst = s.jack_sw(j_st, st_lbl, 11.0, y + 24.0, mirror=True, lx=-9.5, ly=-6.6)

    for j in (ja, jb):
        sx, sy = j["sleeve"]
        s.wire(sx, sy, 18.0, sy)
        s.wire(18.0, sy, 18.0, sy + 2.5)
        s.gnd(18.0, sy + 2.5)
    # Stereo section: sleeve and normalling contact both grounded
    s.wire(jst["sleeve"][0], jst["sleeve"][1], 18.0, jst["sleeve"][1])
    s.wire(jst["norm"][0], jst["norm"][1], 18.0, jst["norm"][1])
    s.wire(18.0, jst["norm"][1], 18.0, jst["sleeve"][1] + 2.5)
    s.junction(18.0, jst["sleeve"][1])
    s.gnd(18.0, jst["sleeve"][1] + 2.5)

    gb = 58.0
    # Mono 51k series resistors
    for j, rref in ((ja, r_in1), (jb, r_in2)):
        ty = j["tip"][1]
        l, r = s.series_h("R", rref, "51k", 39.0, ty)
        s.wire(j["tip"][0], ty, l, ty)
        s.wire(r, ty, gb, ty)
        s.wire(gb, ty, gb, y)
    # Stereo 220k series resistor
    sty = jst["tip"][1]
    stl, str_ = s.series_h("R", r_st, "220k", 39.0, sty)
    s.wire(jst["tip"][0], sty, stl, sty)
    s.wire(str_, sty, gb, sty)
    s.wire(gb, sty, gb, y)
    s.junction(gb, jb["tip"][1])
    s.junction(gb, y)

    # 1M grid leak from V1 grid bus to GND (cleanly below sty)
    s.junction(gb, sty)
    s.wire(gb, sty, gb, sty + 4.0)
    s.sym("R", r_g1, "1M", gb, sty + 7.81, lx=2.6, ly=0.0)
    s.gnd(gb, sty + 11.62)

    # Isolated NC contact chain: V1 grid -> j_top_a -> j_bot_a -> jst tip
    yc = y - 24.0
    s.junction(gb, ja["tip"][1])
    s.wire(gb, ja["tip"][1], gb, yc)
    a_l, a_r = s.switch(f"{j_top}a", "NC", 48.0, yc, lx=-3.0, ly=-5.4)
    b_l, b_r = s.switch(f"{j_bot}a", "NC", 30.0, yc, lx=-3.0, ly=-5.4)
    s.wire(gb, yc, a_r, yc)
    s.wire(a_l, yc, b_r, yc)
    # Drop down at x=23 (clear of jacks and resistors) to Stereo tip tap
    s.wire(b_l, yc, 23.0, yc)
    s.wire(23.0, yc, 23.0, sty)
    s.junction(23.0, sty)

    # --- V1 (6EU7) ---
    v1x = 76.0
    v1 = s.triode(v1_ref, "6EU7", v1x, y, unit=v_unit)
    s.wire(gb, y, v1["g"][0], y)
    s.wire(v1x, v1["k"][1], v1x, y + 12.0)
    s.shunt_rc(rk1, "2.2k", ck1, "20u", v1x, y + 12.0, dx=8.5)

    tee1 = y - 14.0
    s.wire(v1x, v1["p"][1], v1x, tee1)
    s.junction(v1x, tee1)
    s.sym("R", rl1, "100k", v1x, tee1 - 3.81)
    s.wire(v1x, tee1 - 7.62, v1x, tee1 - 11.0)
    s.glabel("B+3", v1x, tee1 - 11.0, 90)

    # --- CC1 (.02u) -> Passive bridged-T tone + Phono jack + Volume (1M) ---
    c1l, c1r = s.series_h("C", cc1, ".02u", 92.0, tee1)
    s.wire(v1x, tee1, c1l, tee1)
    s.wire(c1r, tee1, 102.0, tee1)
    s.junction(102.0, tee1)

    # Series 150k + 150k along tee1
    t1l, t1r = s.series_h("R", rt1, "150k", 114.0, tee1)
    s.wire(102.0, tee1, t1l, tee1)
    s.wire(t1r, tee1, 128.0, tee1)
    s.junction(128.0, tee1)

    t2l, t2r = s.series_h("R", rt2, "150k", 142.0, tee1)
    s.wire(128.0, tee1, t2l, tee1)
    s.wire(t2r, tee1, 160.0, tee1)
    s.junction(160.0, tee1)

    # 250p treble bridge above the two 150k resistors
    by = tee1 - 11.0
    s.wire(102.0, tee1, 102.0, by)
    s.wire(160.0, tee1, 160.0, by)
    ctl, ctr = s.series_h("C", ct1, "250p", 131.0, by)
    s.wire(102.0, by, ctl, by)
    s.wire(ctr, by, 160.0, by)

    # Phono jack J6/J7 tapping into tone output node (160, tee1) from above
    jph = s.jack(j_phono, "phono", 174.0, by - 4.0, lx=4.0, ly=-4.5)
    s.wire(160.0, by, 160.0, jph["tip"][1])
    s.junction(160.0, by)
    s.wire(160.0, jph["tip"][1], jph["tip"][0], jph["tip"][1])
    s.wire(jph["sleeve"][0], jph["sleeve"][1], 166.0, jph["sleeve"][1])
    s.wire(166.0, jph["sleeve"][1], 166.0, jph["sleeve"][1] + 2.5)
    s.gnd(166.0, jph["sleeve"][1] + 2.5)

    # Midpoint shunt: .01u to GND + 2M Tone pot (rot=180: pin 3 CCW top to
    # tone-out, pin 1 CW bottom to GND, pin 2 wiper left to midpoint!)
    s.wire(128.0, tee1, 128.0, y)
    s.junction(128.0, y)
    s.wire(128.0, y, 128.0, y + 6.0)
    s.sym("C", cb1, ".01u", 128.0, y + 9.81, lx=-11.5, ly=0.0)
    s.gnd(128.0, y + 13.62)

    tx = 160.0
    s.wire(tx, tee1, tx, y - 3.81)
    s.sym("POT", vr_tone, "2M", tx, y, rot=180, lx=2.6, ly=-2.8, label_rot=0)
    s.wire(128.0, y, tx - 5.08, y)       # midpoint -> Tone wiper (pin 2, left)
    s.wire(tx, y + 3.81, tx, y + 10.0)
    s.gnd(tx, y + 10.0)                  # Tone CW (pin 1, bottom) -> GND

    # Volume pot (1M, rot=0: pin 1 CW top to tone-out, pin 3 CCW bottom to GND)
    vx = 182.0
    s.wire(tx, tee1, vx, tee1)
    s.wire(vx, tee1, vx, y - 3.81)
    s.sym("POT", vr_vol, "1M", vx, y, lx=-10.5, ly=5.2)
    s.wire(vx, y + 3.81, vx, y + 10.0)
    s.gnd(vx, y + 10.0)

    # --- V2 (6EU7) ---
    v2x = 208.0
    v2 = s.triode(v2_ref, "6EU7", v2x, y, unit=v_unit)
    s.wire(vx + 5.08, y, v2["g"][0], y)
    s.wire(v2x, v2["k"][1], v2x, y + 12.0)
    s.shunt_rc(rk2, "2.2k", ck2, "20u", v2x, y + 12.0, dx=8.5)

    tee2 = y - 14.0
    s.wire(v2x, v2["p"][1], v2x, tee2)
    s.junction(v2x, tee2)
    s.sym("R", rl2, "100k", v2x, tee2 - 3.81)
    s.wire(v2x, tee2 - 7.62, v2x, tee2 - 11.0)
    s.glabel("B+3", v2x, tee2 - 11.0, 90)

    # --- CC2 (500p) -> V6 cathodyne phase inverter (6EU7) ---
    c2l, c2r = s.series_h("C", cc2, "500p", 228.0, tee2)
    s.wire(v2x, tee2, c2l, tee2)
    g6x = 250.0
    s.wire(c2r, tee2, g6x, tee2)
    s.wire(g6x, tee2, g6x, y)
    s.junction(g6x, y)

    v6x = 276.0
    v6 = s.triode(v6_ref, "6EU7", v6x, y, unit=v_unit)
    s.wire(g6x, y, v6["g"][0], y)

    tee6 = y - 14.0
    s.wire(v6x, v6["p"][1], v6x, tee6)
    s.junction(v6x, tee6)
    s.sym("R", rl6, "47k", v6x, tee6 - 3.81)
    s.wire(v6x, tee6 - 7.62, v6x, tee6 - 11.0)
    s.glabel("B+2", v6x, tee6 - 11.0, 90)

    # Cathodyne cathode chain: K -> RK6 (1.5k) -> K6J -> RC6 (47k) -> GND
    s.wire(v6x, v6["k"][1], v6x, y + 11.0)
    s.sym("R", rk6, "1.5k", v6x, y + 14.81, lx=2.6, ly=0.0)
    k6jy = y + 22.0
    s.wire(v6x, y + 18.62, v6x, k6jy)
    s.junction(v6x, k6jy)
    s.wire(v6x, k6jy, v6x, k6jy + 4.0)
    s.sym("R", rc6, "47k", v6x, k6jy + 7.81, lx=2.6, ly=0.0)
    s.gnd(v6x, k6jy + 11.62)

    # Bootstrapped 470k grid leak from G6 (g6x, y) to K6J (v6x, k6jy)
    s.wire(g6x, y, g6x, y + 5.0)
    s.sym("R", rg6, "470k", g6x, y + 8.81, lx=-11.5, ly=0.0)
    s.wire(g6x, y + 12.62, g6x, k6jy)
    s.wire(g6x, k6jy, v6x, k6jy)

    # --- Output coupling caps CC4/CC5 (or CC7/CC8) -> 220k grid leaks ---
    y_hi = y - 14.0       # upper output tube grid line (= tee6)
    y_lo = y + 40.0       # lower output tube grid line (54 mm below y_hi)
    c_hi_l, c_hi_r = s.series_h("C", cc_hi, ".02u", 300.0, y_hi)
    s.wire(v6x, y_hi, c_hi_l, y_hi)

    c_lo_l, c_lo_r = s.series_h("C", cc_lo, ".02u", 300.0, k6jy)
    s.wire(v6x, k6jy, c_lo_l, k6jy)
    s.wire(c_lo_r, k6jy, 314.0, k6jy)
    s.wire(314.0, k6jy, 314.0, y_lo)

    glx = 326.0
    s.wire(c_hi_r, y_hi, glx, y_hi)
    s.wire(314.0, y_lo, glx, y_lo)
    s.junction(glx, y_hi)
    s.junction(glx, y_lo)

    ymid = round((y_hi + y_lo) / 2.0, 3)   # y + 13.0
    s.wire(glx, y_hi, glx, ymid - 11.81)
    s.sym("R", rgl_hi, "220k", glx, ymid - 8.0, lx=-11.5, ly=0.0)
    s.wire(glx, ymid - 4.19, glx, ymid + 4.19)
    s.sym("R", rgl_lo, "220k", glx, ymid + 8.0, lx=-11.5, ly=0.0)
    s.wire(glx, ymid + 11.81, glx, y_lo)
    s.junction(glx, ymid)
    if trem_return:
        s.wire(glx, ymid, glx + 10.0, ymid)
        s.glabel("TREM", glx + 10.0, ymid, 0)
    else:
        s.wire(glx, ymid, glx + 8.0, ymid)
        s.gnd(glx + 8.0, ymid, 0)

    # --- Output pentodes (6BQ5): V4/V5 (with 1.5k stoppers) or V7/V8 (direct) ---
    tx_out = 376.0
    p_hi = s.pentode(v_hi, "6BQ5", tx_out, y_hi, lx=-15.5, ly=-10.0)
    p_lo = s.pentode(v_lo, "6BQ5", tx_out, y_lo, lx=-15.5, ly=-10.0)

    if rgs_hi and rgs_lo:
        sl1, sr1 = s.series_h("R", rgs_hi, "1.5k", 346.0, y_hi)
        s.wire(glx, y_hi, sl1, y_hi)
        s.wire(sr1, y_hi, p_hi["g1"][0], y_hi)
        sl2, sr2 = s.series_h("R", rgs_lo, "1.5k", 346.0, y_lo)
        s.wire(glx, y_lo, sl2, y_lo)
        s.wire(sr2, y_lo, p_lo["g1"][0], y_lo)
    else:
        s.wire(glx, y_hi, p_hi["g1"][0], y_hi)
        s.wire(glx, y_lo, p_lo["g1"][0], y_lo)

    # Screens (pin 9) straight to B+1 (+324 V)
    for p in (p_hi, p_lo):
        s.wire(p["g2"][0], p["g2"][1], tx_out + 16.0, p["g2"][1])
        s.glabel("B+1", tx_out + 16.0, p["g2"][1], 0)

    # Shared cathode bus (clear corridor x = 360 between stoppers/glx and tubes)
    k_bus_x = 360.0
    k_top_y = round(p_hi["k"][1] + 4.0, 3)
    k_bot_y = round(p_lo["k"][1] + 6.0, 3)
    s.wire(tx_out, p_hi["k"][1], tx_out, k_top_y)
    s.wire(tx_out, k_top_y, k_bus_x, k_top_y)
    s.wire(k_bus_x, k_top_y, k_bus_x, k_bot_y)
    s.wire(k_bus_x, k_bot_y, tx_out, k_bot_y)
    s.wire(tx_out, p_lo["k"][1], tx_out, k_bot_y)
    s.junction(tx_out, k_bot_y)
    # 200 Ohm || 20u cathode network cleanly below lower output tube
    s.shunt_rc(rk_out, "200", ck_out, "20u", tx_out, k_bot_y, dx=10.0)

    # --- Output transformer (T2 or T3) & speaker output ---
    ot_x = 434.0
    ot_y = round((y_hi + y_lo) / 2.0, 3)
    ot = s.ot_pp(ot_ref, "PP OT", ot_x, ot_y, lx=-4.5, ly=-12.5)

    # Upper plate -> OT PRI_A
    p_hi_y = round(p_hi["p"][1] - 4.0, 3)
    s.wire(tx_out, p_hi["p"][1], tx_out, p_hi_y)
    s.wire(tx_out, p_hi_y, 418.0, p_hi_y)
    s.wire(418.0, p_hi_y, 418.0, ot["pri_a"][1])
    s.wire(418.0, ot["pri_a"][1], ot["pri_a"][0], ot["pri_a"][1])

    # Lower plate -> OT PRI_B
    p_lo_y = round(p_lo["p"][1] - 4.0, 3)
    s.wire(tx_out, p_lo["p"][1], tx_out, p_lo_y)
    s.wire(tx_out, p_lo_y, 418.0, p_lo_y)
    s.wire(418.0, p_lo_y, 418.0, ot["pri_b"][1])
    s.wire(418.0, ot["pri_b"][1], ot["pri_b"][0], ot["pri_b"][1])

    # OT centre tap -> B+1 (+324 V)
    s.wire(ot["ct"][0], ot["ct"][1], 412.0, ot["ct"][1])
    s.glabel("B+1", 412.0, ot["ct"][1], 180)

    # OT secondary cold -> GND
    s.wire(ot["sec_c"][0], ot["sec_c"][1], ot_x + 15.0, ot["sec_c"][1])
    s.wire(ot_x + 15.0, ot["sec_c"][1], ot_x + 15.0, ot["sec_c"][1] + 5.0)
    s.gnd(ot_x + 15.0, ot["sec_c"][1] + 5.0)

    if ext_jack:
        # Channel 1 External Speaker switching jack J8 -> internal speaker via norm contact
        jext = s.jack_sw(ext_jack, "ext. spkr", ot_x + 32.0, ot_y, lx=4.2, ly=-4.5)
        s.wire(ot["sec_h"][0], ot["sec_h"][1], jext["tip"][0], jext["tip"][1])
        s.wire(jext["sleeve"][0], jext["sleeve"][1], ot_x + 23.0, jext["sleeve"][1])
        s.wire(ot_x + 23.0, jext["sleeve"][1], ot_x + 23.0, jext["sleeve"][1] + 4.0)
        s.gnd(ot_x + 23.0, jext["sleeve"][1] + 4.0)
        s.wire(jext["norm"][0], jext["norm"][1], ot_x + 22.0, jext["norm"][1])
        s.wire(ot_x + 22.0, jext["norm"][1], ot_x + 22.0, ot_y - 14.0)
        s.glabel(spk_lbl, ot_x + 22.0, ot_y - 14.0, 90)
    else:
        # Channel 2 direct to internal speaker
        s.wire(ot["sec_h"][0], ot["sec_h"][1], ot_x + 20.0, ot["sec_h"][1])
        s.glabel(spk_lbl, ot_x + 20.0, ot["sec_h"][1], 0)

    return g6x, y


# ==================== CHANNEL 1 & CHANNEL 2 ================================
Y1 = 74.0
Y2 = 216.0

g6a_x, g6a_y = draw_channel(
    Y1, "Channel 1",
    "J1", "J2", "J3a", "Stereo T",
    "RIN1", "RIN2", "RST1", "RG1",
    "V1A", 2, "RK1A", "CK1A", "RL1A",
    "CC1A", "CT1A", "RT1A", "RT2A", "CB1A", "VR1", "J6", "VR2",
    "V2A", "RK2A", "CK2A", "RL2A", "CC2A",
    "V6A", "RG6A", "RL6A", "RK6A", "RC6A",
    "CC4", "CC5", "RGL4", "RGL5", "RGS4", "RGS5",
    "V4", "V5", "RK45", "CK45", "T2", "CH1 SPKR", "J8", True,
)

g6b_x, g6b_y = draw_channel(
    Y2, "Channel 2",
    "J4", "J5", "J3b", "Stereo R",
    "RIN3", "RIN4", "RST2", "RG2",
    "V1B", 1, "RK1B", "CK1B", "RL1B",
    "CC1B", "CT1B", "RT1B", "RT2B", "CB1B", "VR3", "J7", "VR4",
    "V2B", "RK2B", "CK2B", "RL2B", "CC2B",
    "V6B", "RG6B", "RL6B", "RK6B", "RC6B",
    "CC7", "CC8", "RGL7", "RGL8", None, None,
    "V7", "V8", "RK78", "CK78", "T3", "CH2 SPKR", None, False,
)

# ==================== STEREO / MONO SWITCH (SW3) ============================
# Bridges V6A grid (g6a_x, g6a_y) and V6B grid (g6b_x, g6b_y) cleanly at x=238
SW3_X = 238.0
SW3_Y = 146.0
s.wire(g6a_x, g6a_y, SW3_X, g6a_y)
s.wire(SW3_X, g6a_y, SW3_X, SW3_Y - 5.08)
s.sym("SWITCH", "SW3", "Stereo/Mono", SW3_X, SW3_Y, rot=90, label_rot=0, lx=-21.0, ly=-1.0)
s.wire(SW3_X, SW3_Y + 5.08, SW3_X, g6b_y)
s.wire(SW3_X, g6b_y, g6b_x, g6b_y)


# ==================== TREMOLO OSCILLATOR (V3B) ==============================
YT = 344.0
s.caption("Tremolo oscillator — V3B (6EU7, pins 7–9; V3A pins 4–6 unused), "
          "modulating Channel 1 output grids only",
          10.0, 294.0, 1.45)

V3BX = 120.0
v3b = s.triode("V3B", "6EU7", V3BX, YT, unit=1)
s.wire(V3BX, v3b["k"][1], V3BX, YT + 12.0)
s.shunt_rc("RK3", "1k", "CK3", "20u", V3BX, YT + 12.0, dx=8.5)

TEE3B = YT - 16.0
s.wire(V3BX, v3b["p"][1], V3BX, TEE3B)
s.junction(V3BX, TEE3B)
s.sym("R", "RL3", "270k", V3BX, TEE3B - 3.81)
s.wire(V3BX, TEE3B - 7.62, V3BX, TEE3B - 11.0)
s.glabel("B+2", V3BX, TEE3B - 11.0, 90)

# Phase-shift ladder left from V3B plate tee:
# TEE3B -> CP1 (.03u) -> [RP1 68k -> VR5 500k Freq -> SW4 foot sw -> GND]
# -> CP2 (.02u) -> [RP2 510k -> GND] -> CP3 (.02u) -> [RP3 1.3M -> GND] -> V3B grid
cp1l, cp1r = s.series_h("C", "CP1", ".03u", 96.0, TEE3B)
s.wire(cp1r, TEE3B, V3BX, TEE3B)
s.wire(82.0, TEE3B, cp1l, TEE3B)
s.junction(82.0, TEE3B)

# Leg 1: RP1 (68k) -> VR5 (500k Frequency rheostat, rot=180: pin 2 left, pin 1 CW bottom -> SW4 -> GND)
s.wire(82.0, TEE3B, 82.0, TEE3B + 4.0)
s.sym("R", "RP1", "68k", 82.0, TEE3B + 7.81, lx=-10.0, ly=0.0)
VR5X, VR5Y = 92.0, YT + 8.0
s.wire(82.0, TEE3B + 11.62, 82.0, VR5Y)
s.wire(82.0, VR5Y, VR5X - 5.08, VR5Y)
s.sym("POT", "VR5", "500k", VR5X, VR5Y, rot=180, lx=2.6, ly=-2.8, label_rot=0)
s.wire(VR5X, VR5Y + 3.81, VR5X, VR5Y + 12.0)
sw4l, sw4r = s.switch("SW4", "foot sw.", VR5X - 12.0, VR5Y + 12.0, lx=-4.0, ly=4.5)
s.wire(VR5X, VR5Y + 12.0, sw4r, VR5Y + 12.0)
s.wire(sw4l, VR5Y + 12.0, sw4l - 6.0, VR5Y + 12.0)
s.gnd(sw4l - 6.0, VR5Y + 12.0, 180)

# Leg 2: CP2 (.02u) -> RP2 (510k) to GND
cp2l, cp2r = s.series_h("C", "CP2", ".02u", 66.0, TEE3B)
s.wire(cp2r, TEE3B, 82.0, TEE3B)
s.wire(52.0, TEE3B, cp2l, TEE3B)
s.junction(52.0, TEE3B)
s.wire(52.0, TEE3B, 52.0, TEE3B + 4.0)
s.sym("R", "RP2", "510k", 52.0, TEE3B + 7.81, lx=-11.5, ly=0.0)
s.gnd(52.0, TEE3B + 11.62)

# Leg 3: CP3 (.02u) -> down at x=18 -> RP3 (1.3M) to GND -> V3B grid
cp3l, cp3r = s.series_h("C", "CP3", ".02u", 36.0, TEE3B)
s.wire(cp3r, TEE3B, 52.0, TEE3B)
s.wire(18.0, TEE3B, cp3l, TEE3B)
s.wire(18.0, TEE3B, 18.0, YT)
s.wire(18.0, YT, 32.0, YT)
s.junction(32.0, YT)
s.wire(32.0, YT, 32.0, YT + 4.0)
s.sym("R", "RP3", "1.3M", 32.0, YT + 7.81, lx=-11.5, ly=0.0)
s.gnd(32.0, YT + 11.62)
s.wire(32.0, YT, v3b["g"][0], YT)

# Output: CTR (.03u) -> VR6 (250k Depth pot: pin 1 CW top, pin 3 CCW GND, pin 2 wiper -> TREM)
ctrl, ctrr = s.series_h("C", "CTR", ".03u", 142.0, TEE3B)
s.wire(V3BX, TEE3B, ctrl, TEE3B)
VR6X = 160.0
s.wire(ctrr, TEE3B, VR6X, TEE3B)
s.wire(VR6X, TEE3B, VR6X, YT - 3.81)
s.sym("POT", "VR6", "250k", VR6X, YT, lx=-12.0, ly=5.2)
s.wire(VR6X, YT + 3.81, VR6X, YT + 10.0)
s.gnd(VR6X, YT + 10.0)
s.wire(VR6X + 5.08, YT, VR6X + 14.0, YT)
s.glabel("TREM", VR6X + 14.0, YT, 0)


# ==================== POWER SUPPLY CHASSIS & RAILS ==========================
PY = 342.0
s.caption("Power supply chassis — 110–125 V AC, 260-0-260 V AC HT, "
          "series silicon rectifiers, L1 choke and rail droppers",
          196.0, 294.0, 1.45)

PTX, PTY = 266.0, PY
pt = s.pt("T1", "260-0-260 VAC", PTX, PTY, heater_ct="internal")

# Mains primary:
#   MAINS A -> F1 (2A) -> SW1 (OFF/ON) -> T1.pri1
#   MAINS B -> T1.pri2
s.glabel("MAINS A", 204.0, PTY - 5.08, 180)
fl, fr = s.fuse("F1", "2A", 218.0, PTY - 5.08, lx=-2.4, ly=-4.2)
s.wire(204.0, PTY - 5.08, fl, PTY - 5.08)
sw1l, sw1r = s.switch("SW1", "OFF/ON", 242.0, PTY - 5.08, lx=-4.2, ly=4.4)
s.wire(fr, PTY - 5.08, sw1l, PTY - 5.08)
s.wire(sw1r, PTY - 5.08, *pt["pri1"])

s.glabel("MAINS B", 204.0, PTY + 5.08, 180)
s.wire(204.0, PTY + 5.08, *pt["pri2"])

# Polarity SPDT switch SW2 + CPOL (.022u) to chassis ground:
#   pole -> CPOL -> GND
#   throw 1 -> post-fuse junction (between F1 and SW1)
#   throw 2 -> MAINS B (direct mains leg)
Y_POL = PTY - 22.0
XT_POL = 230.0
s.wire(202.0, Y_POL, 202.0, Y_POL + 2.5)
s.gnd(202.0, Y_POL + 2.5)
cpl, cpr = s.series_h("C", "CPOL", ".022u", 210.0, Y_POL)
s.wire(202.0, Y_POL, cpl, Y_POL)
sw2l, sw2r = s.switch("SW2", "Polarity", 224.92, Y_POL, lx=-6.0, ly=-6.2)
s.wire(cpr, Y_POL, sw2l, Y_POL)
s.wire(sw2r, Y_POL, XT_POL, PTY - 5.08)          # throw 1: post-fuse ahead of SW1
s.junction(XT_POL, PTY - 5.08)
s.wire(sw2r, Y_POL - 4.0, sw2r, Y_POL - 8.0)     # throw 2: 4 mm contact above throw 1
s.wire(sw2r, Y_POL - 8.0, 252.0, Y_POL - 8.0)
s.wire(252.0, Y_POL - 8.0, 252.0, PTY + 5.08)    # crosses pri1, joins MAINS B
s.junction(252.0, PTY + 5.08)

# HT secondary CT -> GND
s.wire(*pt["ht_ct"], PTX + 14.0, PTY)
s.gnd(PTX + 14.0, PTY, 0)

# Upper HT leg: ht_a -> RS1 (10) -> D1 (rot=0) -> D2 (rot=0) -> B+0 (+335 V)
Y_HTA = PTY - 5.08
rs1l, rs1r = s.series_h("R", "RS1", "10", 288.0, Y_HTA)
s.wire(*pt["ht_a"], rs1l, Y_HTA)
s.sym("DIODE_SS", "D1", "silicon", 304.0, Y_HTA, rot=0, lx=-3.0, ly=-5.4, label_rot=0)
s.wire(rs1r, Y_HTA, 304.0 - 5.08, Y_HTA)
s.sym("DIODE_SS", "D2", "silicon", 322.0, Y_HTA, rot=0, lx=-3.0, ly=-5.4, label_rot=0)
s.wire(304.0 + 5.08, Y_HTA, 322.0 - 5.08, Y_HTA)

# Lower HT leg: ht_b -> RS2 (10) -> D3 (rot=0) -> D4 (rot=0) -> B+0 (+335 V)
Y_HTB = PTY + 5.08
rs2l, rs2r = s.series_h("R", "RS2", "10", 288.0, Y_HTB)
s.wire(*pt["ht_b"], rs2l, Y_HTB)
s.sym("DIODE_SS", "D3", "silicon", 304.0, Y_HTB, rot=0, lx=-3.0, ly=5.2, label_rot=0)
s.wire(rs2r, Y_HTB, 304.0 - 5.08, Y_HTB)
s.sym("DIODE_SS", "D4", "silicon", 322.0, Y_HTB, rot=0, lx=-3.0, ly=5.2, label_rot=0)
s.wire(304.0 + 5.08, Y_HTB, 322.0 - 5.08, Y_HTB)

# Join D2 & D4 cathodes onto B+0 (+335 V) bus
RY = Y_HTA
JOIN_X = 334.0
s.wire(322.0 + 5.08, Y_HTA, JOIN_X, RY)
s.wire(322.0 + 5.08, Y_HTB, JOIN_X, Y_HTB)
s.wire(JOIN_X, Y_HTB, JOIN_X, RY)
s.junction(JOIN_X, RY)

# B+0 (+335 V): C1 (20u) -> L1 (filter choke) -> B+1 (+324 V, C2 20u)
s.wire(JOIN_X, RY, 348.0, RY)
s.junction(348.0, RY)
s.sym("C", "C1", "20u", 348.0, RY + 7.81)
s.wire(348.0, RY, 348.0, RY + 4.0)
s.gnd(348.0, RY + 11.62)
s.wire(348.0, RY, 348.0, RY - 8.0)
s.glabel("B+0", 348.0, RY - 8.0, 90)

l1l, l1r = s.choke("L1", "choke", 370.0, RY)
s.wire(348.0, RY, l1l, RY)
s.wire(l1r, RY, 392.0, RY)
s.junction(392.0, RY)
s.sym("C", "C2", "20u", 392.0, RY + 7.81)
s.wire(392.0, RY, 392.0, RY + 4.0)
s.gnd(392.0, RY + 11.62)
s.wire(392.0, RY, 392.0, RY - 8.0)
s.glabel("B+1", 392.0, RY - 8.0, 90)

# RD1 (10k) -> B+2 (+275 V, C3 20u)
rd1l, rd1r = s.series_h("R", "RD1", "10k", 412.0, RY)
s.wire(392.0, RY, rd1l, RY)
s.wire(rd1r, RY, 430.0, RY)
s.junction(430.0, RY)
s.sym("C", "C3", "20u", 430.0, RY + 7.81)
s.wire(430.0, RY, 430.0, RY + 4.0)
s.gnd(430.0, RY + 11.62)
s.wire(430.0, RY, 430.0, RY - 8.0)
s.glabel("B+2", 430.0, RY - 8.0, 90)

# RD2 (10k) -> B+3 (+247 V, C4 20u)
rd2l, rd2r = s.series_h("R", "RD2", "10k", 450.0, RY)
s.wire(430.0, RY, rd2l, RY)
s.wire(rd2r, RY, 468.0, RY)
s.sym("C", "C4", "20u", 468.0, RY + 7.81)
s.wire(468.0, RY, 468.0, RY + 4.0)
s.gnd(468.0, RY + 11.62)
s.wire(468.0, RY, 468.0, RY - 8.0)
s.glabel("B+3", 468.0, RY - 8.0, 90)

s.write(OUT)
print(f"wrote {OUT}")
