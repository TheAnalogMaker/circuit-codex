#!/usr/bin/env python3
"""Generate amps/6g8/schematic.kicad_sch from the stage-template library.

Values per the published Fender "Twin-Amp" Model 6G8 drawing (F-FJ), schematic
and layout pages — see amps/6g8/meta.yaml and notes.md. Redrawn from circuit
facts, never traced.

Socket order (matching the layout sheet's socket row, preamp to power):
  V1 (7025): Normal channel — V1A (unit 2, pins 1–3), V1B (unit 1, pins 6–8)
  V2 (7025): Vibrato channel — V2A (unit 2, pins 1–3), V2B (unit 1, pins 6–8)
             V1B and V2B share cathode KD ([D], 820 Ω || 25 µF · 25 V).
  V3 (7025): Vibrato oscillator (V3A, pins 1–3) + direct-coupled cathode
             follower (V3B, pins 6–8) — excluded from DC operating-point model.
  V4 (7025): V4A (pins 1–3) unused; V4B (pins 6–8) cathodyne phase splitter
             with bootstrapped grid leak returning to KS2 (1.5k / 56k junction).
  V5 (7025): Harmonic vibrato band-split mixer pair — V5A (low-pass, unit 2,
             pins 1–3), V5B (high-pass, unit 1, pins 6–8).
  V6 (7025): Long-tailed-pair phase inverter — V6A (82k 5%, unit 2, pins 1–3),
             V6B (100k 5%, unit 1, pins 6–8).
  V7–V10 (4×6L6GC): Push-pull-parallel fixed-bias output stage.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "6g8" / "schematic.kicad_sch"
s = Sch()

GB = 42.0   # input grid-bus x
VX = 54.0   # first-stage triode x
XB = 178.0  # second-stage triode x


def inputs(y: float, tag: str, j2: str, j1: str, r2: str, r1: str, rleak: str) -> None:
    """Two switched jacks, a 68k from each tip to the grid, 1M at jack 1's tip.
    Jack 2's contact rests on jack 1's tip, jack 1's on ground (both F-FJ pages)."""
    ja = s.jack_sw(j2, f"{tag} 2", 12, y - 6.54, mirror=True, lx=-8.5, ly=-7.0)
    jb = s.jack_sw(j1, f"{tag} 1", 12, y + 6.54, mirror=True, lx=-8.5, ly=-7.0)
    for j in (ja, jb):
        sx, sy = j["sleeve"]
        s.wire(sx, sy, 20, sy)
        s.wire(20, sy, 20, sy + 2.5)
        s.gnd(20, sy + 2.5)
    for j, ref in ((ja, r2), (jb, r1)):
        ty = j["tip"][1]
        s.wire(j["tip"][0], ty, 24, ty)
        left, right = s.series_h("R", ref, "68k", 32, ty)
        s.wire(24, ty, left, ty)
        s.wire(right, ty, GB, ty)
        s.wire(GB, ty, GB, y)
    y1 = jb["tip"][1]
    s.junction(24, y1)
    s.sym("R", rleak, "1M", 24, y1 + 3.81, lx=2.4, ly=0.0)
    s.gnd(24, y1 + 7.62)
    nx, ny = ja["norm"]
    s.wire(nx, ny, 24, ny)
    s.wire(24, ny, 24, y1)
    nx, ny = jb["norm"]
    s.wire(nx, ny, 20, ny)
    s.wire(20, ny, 20, jb["sleeve"][1])
    s.junction(20, jb["sleeve"][1])
    s.junction(GB, y)


def tapped_tonestack(y: float, cct: str, rs: str, rs_val: str, ct: str, ct_val: str,
                     vrt: str, ctb: str, cbh: str, cbl: str,
                     vrb: str, rf: str, vrv: str) -> tuple:
    """6G8 AC-coupled tapped-treble tone stack off first-stage plate tee.

    Plate tee -> CCxT (.05u) -> IN;
    IN -> CT (200p Normal / 250p Vibrato) -> VRT pin 1 (hot);
    IN -> RS (220k Normal / 180k Vibrato) -> N2 (VRB pin 1 CW);
    VRB (1M-D) 3-lug divider: pin 1 CW on N2, pin 2 wiper on VRT pin 4 (70k tap),
    pin 3 CCW on RF (10k) to GND; CBxH (.001u) bridges N2 to wiper, CBxL (.01u)
    bridges wiper to CCW/RF foot;
    VRT pin 3 (cold) -> CTB (.005u) -> GND;
    VRT pin 2 (wiper) -> VRV (500k-L) pin 1 (top), VRV pin 2 -> second-stage grid.
    """
    tee = y - 7.62 - 3.48
    s.junction(VX, tee)
    cl0, cr0 = s.series_h("C", cct, ".05u", 66, tee)
    s.wire(VX, tee, cl0, tee)
    in_x = 76.0
    s.wire(cr0, tee, in_x, tee)
    s.junction(in_x, tee)

    # Treble cap branch up to VRT pin 1
    s.wire(in_x, tee, in_x, tee - 10)
    cl, cr = s.series_h("C", ct, ct_val, 88, tee - 10)
    s.wire(in_x, tee - 10, cl, tee - 10)
    vrt_cy = tee - 10 + 3.81
    vrt_x = 140.0
    s.wire(cr, tee - 10, vrt_x, tee - 10)
    s.sym("POT_TAP", vrt, "350k 70k tap", vrt_x, vrt_cy, lx=2.6, ly=-7.2)
    # Treble cold lug (pin 3) -> .005u -> GND
    s.wire(vrt_x, vrt_cy + 3.81, vrt_x, vrt_cy + 7.5)
    s.sym("C", ctb, ".005u", vrt_x, vrt_cy + 7.5 + 3.81, lx=2.6, ly=0.0)
    s.gnd(vrt_x, vrt_cy + 7.5 + 7.62)

    # Slope resistor to N2 (Bass CW top bus)
    sl, sr = s.series_h("R", rs, rs_val, 88, tee)
    s.wire(in_x, tee, sl, tee)
    vrb_x = 104.0
    s.wire(sr, tee, vrb_x, tee)
    s.junction(vrb_x, tee)

    # 3-lug Bass divider: CW (pin 1) on y_cw = tee, wiper (pin 2) on y_w = tee + 10,
    # CCW (pin 3) on y_ccw = tee + 20 -> RF 10k -> GND;
    # CBxH (.001u) bridges y_cw to y_w, CBxL (.01u) bridges y_w to y_ccw at x = 118
    y_cw = tee
    y_w = tee + 10.0
    y_ccw = tee + 20.0
    s.wire(vrb_x, y_cw, vrb_x, y_w - 3.81)
    s.sym("POT", vrb, "1M-D", vrb_x, y_w, lx=-12.5, ly=0.0)
    s.wire(vrb_x, y_w + 3.81, vrb_x, y_ccw)
    s.junction(vrb_x, y_ccw)
    s.sym("R", rf, "10k", vrb_x, y_ccw + 3.81, lx=-9.5, ly=0.0)
    s.gnd(vrb_x, y_ccw + 7.62)

    cap_x = 118.0
    s.wire(vrb_x, y_cw, cap_x, y_cw)
    s.wire(cap_x, y_cw, cap_x, y_cw + 1.19)
    s.sym("C", cbh, ".001u", cap_x, y_cw + 5.0, lx=2.6, ly=0.0)
    s.wire(cap_x, y_cw + 8.81, cap_x, y_w)
    s.junction(cap_x, y_w)
    s.wire(vrb_x + 5.08, y_w, cap_x, y_w)

    s.wire(cap_x, y_w, cap_x, y_w + 1.19)
    s.sym("C", cbl, ".01u", cap_x, y_w + 5.0, lx=2.6, ly=0.0)
    s.wire(cap_x, y_w + 8.81, cap_x, y_ccw)
    s.wire(cap_x, y_ccw, vrb_x, y_ccw)

    # Tap bus from Bass wiper (cap_x, y_w) up to VRT pin 4 (70k tap)
    tap_y = vrt_cy + 1.524
    s.wire(cap_x, y_w, 130.0, y_w)
    s.wire(130.0, y_w, 130.0, tap_y)
    s.wire(130.0, tap_y, vrt_x - 5.08, tap_y)

    # Treble wiper (pin 2, right) -> Volume pot top (pin 1)
    vrv_x = 158.0
    vrv_cy = vrt_cy + 3.81
    s.wire(vrt_x + 5.08, vrt_cy, vrv_x, vrt_cy)
    s.sym("POT", vrv, "500k-L", vrv_x, vrv_cy, lx=2.6, ly=-6.5)
    s.gnd(vrv_x, vrv_cy + 3.81)
    return (vrv_x + 5.08, vrv_cy)


# ========================== NORMAL CHANNEL (V1) =============================
NY = 52.0
s.caption("Normal channel (V1, 7025) — AC-coupled tapped-treble tone stack (220 kΩ / 200 pF)", 12, 16, 1.5)
inputs(NY, "NORM", "J2N", "J1N", "R1N1", "R1N2", "RG1A")
t1a = s.triode("V1A", "7025", VX, NY, unit=2)
s.wire(GB, NY, t1a["g"][0], NY)
s.plate_load("RL1A", "100k", t1a["p"], "BA")
s.wire(VX, t1a["k"][1], VX, NY + 10)
s.shunt_rc("RK1A", "2.7k", "CK1A", "50u 25V", VX, NY + 10)

wv1 = tapped_tonestack(NY, "CC1T", "RST1", "220k", "CT1", "200p",
                       "VRT1", "CTB1", "CB1H", "CB1L", "VRB1", "RF1", "VRV1")
t1b = s.triode("V1B", "7025", XB, NY, unit=1)
s.wire(wv1[0], wv1[1], t1b["g"][0] - 3.0, wv1[1])
s.wire(t1b["g"][0] - 3.0, wv1[1], t1b["g"][0] - 3.0, NY)
s.wire(t1b["g"][0] - 3.0, NY, t1b["g"][0], NY)
s.plate_load("RL1B", "100k", t1b["p"], "BA")
s.wire(XB, t1b["k"][1], XB, NY + 10)
s.glabel("KD", XB, NY + 10, 270)

p1b_tee = NY - 7.62 - 3.48
s.junction(XB, p1b_tee)
cl, cr = s.series_h("C", "CC1O", ".05u", 192, p1b_tee)
s.wire(XB, p1b_tee, cl, p1b_tee)
ml, mr = s.series_h("R", "RM1", "1M", 206, p1b_tee)
s.wire(cr, p1b_tee, ml, p1b_tee)
s.wire(mr, p1b_tee, 218, p1b_tee)
s.glabel("VMIX", 218, p1b_tee, 0)

# ========================== VIBRATO CHANNEL (V2) ============================
VY = 128.0
s.caption("Vibrato channel (V2, 7025) — AC-coupled tapped-treble tone stack (180 kΩ / 250 pF); feeds harmonic vibrato", 12, 90, 1.5)
inputs(VY, "VIB", "J2V", "J1V", "R2N1", "R2N2", "RG2A")
t2a = s.triode("V2A", "7025", VX, VY, unit=2)
s.wire(GB, VY, t2a["g"][0], VY)
s.plate_load("RL2A", "100k", t2a["p"], "BA")
s.wire(VX, t2a["k"][1], VX, VY + 10)
s.shunt_rc("RK2A", "2.7k", "CK2A", "50u 25V", VX, VY + 10)

wv2 = tapped_tonestack(VY, "CC2T", "RST2", "180k", "CT2", "250p",
                       "VRT2", "CTB2", "CB2H", "CB2L", "VRB2", "RF2", "VRV2")
t2b = s.triode("V2B", "7025", XB, VY, unit=1)
s.wire(wv2[0], wv2[1], t2b["g"][0] - 3.0, wv2[1])
s.wire(t2b["g"][0] - 3.0, wv2[1], t2b["g"][0] - 3.0, VY)
s.wire(t2b["g"][0] - 3.0, VY, t2b["g"][0], VY)
# V2B split plate load: RL2B 100k + RLD2 4.7k in series to BA (no bypass cap)
p2b_y = t2b["p"][1]
n2d_y = p2b_y - 10.62
ba2_y = n2d_y - 11.62
s.wire(XB, p2b_y, XB, p2b_y - 3.0)
s.sym("R", "RL2B", "100k", XB, p2b_y - 3.0 - 3.81)
s.wire(XB, n2d_y, XB, n2d_y - 2.0)
s.junction(XB, n2d_y)
s.sym("R", "RLD2", "4.7k", XB, n2d_y - 2.0 - 3.81)
s.wire(XB, n2d_y - 9.62, XB, ba2_y)
s.glabel("BA", XB, ba2_y, 90)

# Shared cathode KD ([D]) — RK2 820 || CK2 25u 25V
s.wire(XB, t2b["k"][1], XB, VY + 10)
s.junction(XB, VY + 10)
s.glabel("KD", XB, VY + 10, 180)
s.wire(XB, VY + 10, XB + 8, VY + 10)
s.shunt_rc("RK2", "820", "CK2", "25u 25V", XB + 8, VY + 10)

# Output coupler CC2O (.05u) tapped at N2D -> VIN
cl, cr = s.series_h("C", "CC2O", ".05u", 196, n2d_y)
s.wire(XB, n2d_y, cl, n2d_y)
s.wire(cr, n2d_y, 210, n2d_y)
s.glabel("VIN", 210, n2d_y, 0)

# =================== HARMONIC VIBRATO BAND-SPLIT & MIXER (V5) ===============
s.caption("Harmonic vibrato band-split & mixer (V5, 7025)", 222, 90, 1.45)
V5X = 270.0
Y5A = 112.0
Y5B = 160.0
s.glabel("VIN", 224, Y5A, 180)
s.wire(224, Y5A, 234, Y5A)
s.junction(234, Y5A)
# High-pass branch: CHP 250p -> V5B grid (pin 7 on the layout page)
chl, chr_ = s.series_h("C", "CHP", "250p", 248, Y5A)
s.wire(234, Y5A, chl, Y5A)
s.wire(chr_, Y5A, 260, Y5A)
t5hp = s.triode("V5B", "7025", V5X, Y5A, unit=1)
s.wire(260, Y5A, t5hp["g"][0], Y5A)
s.junction(260, Y5A)
s.sym("R", "RGV1", "1M", 260, Y5A + 3.81, lx=-8.2, ly=0.0)
s.gnd(260, Y5A + 7.62)
s.wire(260, Y5A, 260, Y5A - 7)
s.glabel("LFO_A", 260, Y5A - 7, 90)
s.plate_load("RLV1", "100k 5%", t5hp["p"], "BV")
p5a_tee = Y5A - 7.62 - 3.48
s.junction(V5X, p5a_tee)
m1l, m1r = s.series_h("R", "RMV1", "470k", V5X + 14, p5a_tee)
s.wire(V5X, p5a_tee, m1l, p5a_tee)
s.wire(m1r, p5a_tee, 298, p5a_tee)

# Low-pass branch: RLP 220k -> VLP -> CLP1 (.01u to GND) & CLP2 (.005u -> V5A grid, pin 2)
s.wire(234, Y5A, 234, Y5A + 18)
s.sym("R", "RLP", "220k", 234, Y5A + 18 + 3.81, lx=-9.0, ly=0.0)
vlp_y = Y5A + 18 + 7.62
s.wire(234, vlp_y, 234, Y5B)
s.junction(234, Y5B)
s.wire(234, Y5B, 234, Y5B + 4)
s.sym("C", "CLP1", ".01u", 234, Y5B + 4 + 3.81, lx=-8.5, ly=0.0)
s.gnd(234, Y5B + 4 + 7.62)
cll, clr = s.series_h("C", "CLP2", ".005u", 248, Y5B)
s.wire(234, Y5B, cll, Y5B)
s.wire(clr, Y5B, 260, Y5B)
t5lp = s.triode("V5A", "7025", V5X, Y5B, unit=2)
s.wire(260, Y5B, t5lp["g"][0], Y5B)
s.junction(260, Y5B)
s.sym("R", "RGV2", "1M", 260, Y5B + 3.81, lx=-8.2, ly=0.0)
s.gnd(260, Y5B + 7.62)
s.wire(260, Y5B, 260, Y5B - 7)
s.glabel("LFO_B", 260, Y5B - 7, 90)
s.plate_load("RLV2", "100k 5%", t5lp["p"], "BV")
p5b_tee = Y5B - 7.62 - 3.48
s.junction(V5X, p5b_tee)
m2l, m2r = s.series_h("R", "RMV2", "470k", V5X + 14, p5b_tee)
s.wire(V5X, p5b_tee, m2l, p5b_tee)
s.wire(m2r, p5b_tee, 298, p5b_tee)
s.wire(298, p5a_tee, 298, p5b_tee)
s.junction(298, (p5a_tee + p5b_tee) / 2)
s.wire(298, (p5a_tee + p5b_tee) / 2, 306, (p5a_tee + p5b_tee) / 2)
s.glabel("VMIX", 306, (p5a_tee + p5b_tee) / 2, 0)

# Shared V5 cathode: RKV 4.7k || CKV 4u 25V
s.wire(V5X, t5hp["k"][1], V5X, t5hp["k"][1] + 5)
s.glabel("KV", V5X, t5hp["k"][1] + 5, 270)
s.wire(V5X, t5lp["k"][1], V5X, Y5B + 10)
s.junction(V5X, Y5B + 10)
s.glabel("KV", V5X, Y5B + 10, 180)
s.wire(V5X, Y5B + 10, V5X + 10, Y5B + 10)
s.shunt_rc("RKV", "4.7k", "CKV", "4u 25V", V5X + 10, Y5B + 10)

# ================= VIBRATO OSCILLATOR & SPLITTER (V3, V4B) ==================
OY = 224.0
s.caption("Vibrato oscillator & cathode follower (V3, 7025 — excluded from DC model) and cathodyne splitter (V4B, 7025; V4A unused)", 12, 178, 1.45)
jk_ped = s.jack("JPED", "pedal", 8, OY - 12 + 2.54, lx=-4.0, ly=-6.5, mirror=True)
s.wire(*jk_ped["tip"], 20, OY - 12)
s.gnd(*jk_ped["sleeve"])
s.junction(20, OY - 12)
# Ladder: CO1 .01u to V3A grid + RO1 1M to GND
cl, cr = s.series_h("C", "CO1", ".01u", 31, OY - 12)
s.wire(20, OY - 12, cl, OY - 12)
s.wire(cr, OY - 12, 42, OY - 12)
s.junction(42, OY - 12)
s.sym("R", "RO1", "1M", 42, OY - 12 + 3.81, lx=-7.5, ly=0.0)
s.gnd(42, OY - 12 + 7.62)
s.wire(42, OY - 12, 48, OY - 12)
s.wire(48, OY - 12, 48, OY)
t3a = s.triode("V3A", "7025", 62, OY, unit=2)
s.wire(48, OY, t3a["g"][0], OY)
# V3A cathode (RKO 4.7k || CKO 25u 25V) and RO2 1M to pedal node
s.wire(62, t3a["k"][1], 62, OY + 10)
s.shunt_rc("RKO", "4.7k", "CKO", "25u 25V", 62, OY + 10)
s.junction(62, OY + 10)
s.wire(20, OY - 12, 20, OY + 10)
s.wire(20, OY + 10, 26, OY + 10)
rl, rr = s.series_h("R", "RO2", "1M", 34, OY + 10)
s.wire(26, OY + 10, rl, OY + 10)
s.wire(rr, OY + 10, 62, OY + 10)
# CO2 (.01u) from pedal node -> Speed node -> CO3 (.02u) -> V3A plate tee
s.wire(20, OY - 12, 20, OY - 24)
c2l, c2r = s.series_h("C", "CO2", ".01u", 31, OY - 24)
s.wire(20, OY - 24, c2l, OY - 24)
s.wire(c2r, OY - 24, 42, OY - 24)
s.junction(42, OY - 24)
# Speed pot VRS (4M-RA, rheostat per layout p. 2: pin 1 CW to Speed node,
# pin 2 wiper + pin 3 CCW strapped together -> ROS 100k -> GND)
s.wire(42, OY - 24, 42, OY - 28)
s.sym("POT", "VRS", "4M-RA", 42, OY - 31.81, rot=180, lx=2.6, ly=-1.5, label_rot=0)
s.wire(42 - 5.08, OY - 31.81, 42 - 5.08, OY - 35.62)
s.wire(42 - 5.08, OY - 35.62, 42, OY - 35.62)
s.junction(42, OY - 35.62)
s.wire(42, OY - 35.62, 54, OY - 35.62)
s.sym("R", "ROS", "100k", 54, OY - 35.62 - 3.81, lx=2.6, ly=0.0)
s.gnd(54, OY - 35.62 - 7.62, 90)
# CO3 (.02u) from Speed node -> V3A plate tee
p3a_tee = OY - 7.62 - 3.48
s.wire(42, OY - 24, 46, OY - 24)
c3l, c3r = s.series_h("C", "CO3", ".02u", 54, OY - 24)
s.wire(46, OY - 24, c3l, OY - 24)
# (routed above the BL label so the wire does not look joined to that rail)
s.wire(c3r, OY - 24, 58.5, OY - 24)
s.wire(58.5, OY - 24, 58.5, OY - 30)
s.wire(58.5, OY - 30, 78, OY - 30)
s.wire(78, OY - 30, 78, p3a_tee)
s.plate_load("RLO1", "470k", t3a["p"], "BL")
s.junction(62, p3a_tee)
s.wire(62, p3a_tee, 78, p3a_tee)
s.junction(78, p3a_tee)
# CO4 (.03u) plate shunt to GND
s.junction(74, p3a_tee)
s.sym("C", "CO4", ".03u", 74, p3a_tee + 3.81, lx=2.6, ly=0.0)
s.gnd(74, p3a_tee + 7.62)

# V3B direct-coupled cathode follower
t3b = s.triode("V3B", "7025", 96, OY, unit=1)
s.wire(74, p3a_tee, 84, p3a_tee)
s.wire(84, p3a_tee, 84, OY)
s.wire(84, OY, t3b["g"][0], OY)
s.wire(96, t3b["p"][1], 96, OY - 15)
s.glabel("BL", 96, OY - 15, 90)
s.wire(96, t3b["k"][1], 96, OY + 10)
s.sym("R", "RKO2", "470k", 96, OY + 10 + 3.81, lx=2.6, ly=0.0)
s.gnd(96, OY + 10 + 7.62)
s.junction(96, OY + 10)

# Intensity network per layout p. 2: RO3 10M -> CO5 .02u -> INT_IN
# (CO6 .1u 200V to GND & VRI pin 1 CW top); VRI pin 3 CCW bottom -> GND;
# VRI pin 2 wiper -> CO7 (.1u 200V to GND) & CSO (.01u -> V4B grid)
rl, rr = s.series_h("R", "RO3", "10M", 109, OY + 10)
s.wire(96, OY + 10, rl, OY + 10)
c5l, c5r = s.series_h("C", "CO5", ".02u", 121, OY + 10)
s.wire(rr, OY + 10, c5l, OY + 10)
s.wire(c5r, OY + 10, 130, OY + 10)
s.junction(130, OY + 10)
s.sym("C", "CO6", ".1u 200V", 130, OY + 10 + 3.81, lx=2.6, ly=1.5)
s.gnd(130, OY + 10 + 7.62)
s.wire(130, OY + 10, 130, OY - 3.81)
s.wire(130, OY - 3.81, 138, OY - 3.81)
s.sym("POT", "VRI", "10M-RA", 138, OY, lx=-14.0, ly=-8.5)
s.wire(138, OY + 3.81, 138, OY + 6.0)
s.gnd(138, OY + 6.0)
# Intensity wiper -> CO7 (.1u 200V to GND) & CSO (.01u -> V4B grid)
s.wire(138 + 5.08, OY, 150, OY)
s.junction(150, OY)
s.sym("C", "CO7", ".1u 200V", 150, OY + 3.81, lx=2.6, ly=1.5)
s.gnd(150, OY + 7.62)
csl, csr = s.series_h("C", "CSO", ".01u", 160, OY)
s.wire(150, OY, csl, OY)

# V4B cathodyne phase splitter (bootstrapped grid leak RGS -> KS2)
V4X = 182.0
t4b = s.triode("V4B", "7025", V4X, OY, unit=1)
s.wire(csr, OY, 170, OY)
s.junction(170, OY)
s.wire(170, OY, t4b["g"][0], OY)
s.plate_load("RLS", "56k", t4b["p"], "BV")
p4b_tee = OY - 7.62 - 3.48
s.junction(V4X, p4b_tee)
# Cathode: RKS1 1.5k -> KS2 -> RKS2 56k -> GND
s.wire(V4X, t4b["k"][1], V4X, OY + 10)
s.junction(V4X, OY + 10)
s.sym("R", "RKS1", "1.5k", V4X, OY + 10 + 3.81, lx=2.6, ly=0.0)
ks2_y = OY + 10 + 7.62
s.junction(V4X, ks2_y)
s.sym("R", "RKS2", "56k", V4X, ks2_y + 3.81, lx=2.6, ly=0.0)
s.gnd(V4X, ks2_y + 7.62)
# Bootstrapped RGS (1M) from V4B grid to KS2
s.sym("R", "RGS", "1M", 170, OY + 3.81, lx=-7.5, ly=0.0)
s.wire(170, OY + 7.62, 170, ks2_y)
s.wire(170, ks2_y, V4X, ks2_y)

# Plate-phase LFO output: CPS1 .1u to GND, CSP1 .05u -> RSP1 1M -> LFO_A
s.wire(V4X, p4b_tee, 194, p4b_tee)
s.junction(194, p4b_tee)
s.sym("C", "CPS1", ".1u", 194, p4b_tee - 3.81, lx=2.6, ly=0.0)
s.gnd(194, p4b_tee - 7.62, 90)
p1l, p1r = s.series_h("C", "CSP1", ".05u", 204, p4b_tee)
s.wire(194, p4b_tee, p1l, p4b_tee)
r1l, r1r = s.series_h("R", "RSP1", "1M", 218, p4b_tee)
s.wire(p1r, p4b_tee, r1l, p4b_tee)
s.wire(r1r, p4b_tee, 228, p4b_tee)
s.glabel("LFO_A", 228, p4b_tee, 0)

# Cathode-phase LFO output: CPS2 .1u to GND, CSP2 .05u -> RSP2 1M -> LFO_B.
# Taken from the cathode as on the layout page; the schematic page takes both
# from the 1.5k / 56k junction KS2.
s.wire(V4X, OY + 10, 194, OY + 10)
s.junction(194, OY + 10)
s.sym("C", "CPS2", ".1u", 194, OY + 10 + 3.81, lx=2.6, ly=0.0)
s.gnd(194, OY + 10 + 7.62)
p2l, p2r = s.series_h("C", "CSP2", ".05u", 204, OY + 10)
s.wire(194, OY + 10, p2l, OY + 10)
r2l, r2r = s.series_h("R", "RSP2", "1M", 218, OY + 10)
s.wire(p2r, OY + 10, r2l, OY + 10)
s.wire(r2r, OY + 10, 228, OY + 10)
s.glabel("LFO_B", 228, OY + 10, 0)

# ==================== PHASE INVERTER (V6) & OUTPUT (V7-V10) ================
PIX = 356.0
YA = 64.0
YB = 128.0
s.caption("Long-tailed-pair phase inverter (V6, 7025) and 4×6L6GC output stage (TR3 4554…)", 318, 16, 1.5)
s.glabel("VMIX", 318, YA, 180)
cpl, cpr = s.series_h("C", "CPIN", ".001u", 330, YA)
s.wire(318, YA, cpl, YA)
s.wire(cpr, YA, 342, YA)
t6a = s.triode("V6A", "7025", PIX, YA, unit=2)
t6b = s.triode("V6B", "7025", PIX, YB, unit=1)
s.wire(342, YA, t6a["g"][0], YA)
s.junction(342, YA)
s.plate_load("RLA", "82k 5%", t6a["p"], "BC")
s.plate_load("RLB", "100k 5%", t6b["p"], "BC")
TEE_A = YA - 7.62 - 3.48
TEE_B = YB - 7.62 - 3.48
s.junction(PIX, TEE_A)
s.junction(PIX, TEE_B)
# CPP 47p across plates
s.wire(PIX, TEE_A, PIX + 14, TEE_A)
s.wire(PIX + 14, TEE_A, PIX + 14, (TEE_A + TEE_B) / 2 - 3.81)
s.sym("C", "CPP", "47p", PIX + 14, (TEE_A + TEE_B) / 2, lx=2.6, ly=0.0)
s.wire(PIX + 14, (TEE_A + TEE_B) / 2 + 3.81, PIX + 14, TEE_B)
s.wire(PIX + 14, TEE_B, PIX, TEE_B)

# Grid leaks RGA / RGB (1M) to JPI
jpi_x = 342.0
jpi_y = 96.0
s.wire(jpi_x, YA, jpi_x, jpi_y - 10)
s.sym("R", "RGA", "1M", jpi_x, jpi_y - 10 + 3.81, lx=-8.0, ly=0.0)
s.wire(jpi_x, jpi_y - 10 + 7.62, jpi_x, jpi_y)
s.junction(jpi_x, jpi_y)
s.wire(jpi_x, jpi_y, jpi_x, jpi_y + 10)
s.sym("R", "RGB", "1M", jpi_x, jpi_y + 10 + 3.81, lx=-8.0, ly=0.0)
s.wire(jpi_x, jpi_y + 10 + 7.62, jpi_x, YB)
s.junction(jpi_x, YB)
s.wire(jpi_x, YB, t6b["g"][0], YB)

# Shared cathode KPI -> RTAIL 820 -> JPI -> RT2 6.8k -> NFT
s.wire(PIX, t6a["k"][1], PIX, t6a["k"][1] + 5)
s.glabel("KPI", PIX, t6a["k"][1] + 5, 270)
s.wire(PIX, t6b["k"][1], PIX, t6b["k"][1] + 5)
s.glabel("KPI", PIX, t6b["k"][1] + 5, 270)
s.wire(jpi_x, jpi_y, 348, jpi_y)
tl, tr = s.series_h("R", "RTAIL", "820", 354, jpi_y)
s.wire(348, jpi_y, tl, jpi_y)
s.wire(tr, jpi_y, 362, jpi_y)
s.glabel("KPI", 362, jpi_y, 0)

# Tail RT2 6.8k down from JPI to NFT
nft_y = 152.0
s.wire(jpi_x, jpi_y, 328, jpi_y)
s.wire(328, jpi_y, 328, nft_y - 10)
s.sym("R", "RT2", "6.8k", 328, nft_y - 10 + 3.81, lx=-9.0, ly=0.0)
s.wire(328, nft_y - 10 + 7.62, 328, nft_y)
s.junction(328, nft_y)
# CGB .1u 200V from V6B grid to NFT
s.wire(342, YB, 342, nft_y)
cbl, cbr = s.series_h("C", "CGB", ".1u 200V", 335, nft_y)
s.wire(328, nft_y, cbl, nft_y)
s.wire(cbr, nft_y, 342, nft_y)
# RPF 1.5k to GND, Presence (VRP 5k-L + CP .1u 200V per layout p. 2), NFB (RNFB 22k from SPKR)
s.sym("R", "RPF", "1.5k", 328, nft_y + 3.81, lx=-8.8, ly=0.0)
s.gnd(328, nft_y + 7.62)
s.wire(328, nft_y, 316, nft_y)
s.junction(316, nft_y)
s.sym("POT", "VRP", "5k-L", 316, nft_y + 3.81, lx=-11.0, ly=0.0)
s.wire(316 + 5.08, nft_y + 3.81, 316 + 5.08, nft_y + 7.62)
s.wire(316 + 5.08, nft_y + 7.62, 316, nft_y + 7.62)
s.junction(316, nft_y + 7.62)
s.sym("C", "CP", ".1u 200V", 316, nft_y + 11.43, lx=-13.5, ly=0.0)
s.gnd(316, nft_y + 15.24)
# NFB 22k from SPKR
s.wire(316, nft_y, 302, nft_y)
nl, nr = s.series_h("R", "RNFB", "22k", 294, nft_y)
s.wire(nr, nft_y, 302, nft_y)
s.wire(288, nft_y, nl, nft_y)
s.glabel("SPKR", 288, nft_y, 180)

# --- 4×6L6GC Push-Pull-Parallel Output Stage ---
GX, XO = 410.0, 426.0
plate_pins: dict[str, tuple[float, float]] = {}
for tee, cref, glref, gsref, gy_hi, gy_lo, v_hi, v_lo, s_hi, s_lo in [
        (TEE_A, "C1", "RGL1", "RGS1", 56.0, 84.0, "V7", "V8", "RSC1", "RSC2"),
        (TEE_B, "C2", "RGL2", "RGS2", 120.0, 148.0, "V9", "V10", "RSC3", "RSC4")]:
    cl, crr = s.series_h("C", cref, ".05u", 388, tee)
    s.wire(PIX + 14, tee, cl, tee)
    s.wire(crr, tee, 400, tee)
    s.wire(400, tee, 400, gy_hi)
    s.wire(400, gy_hi, GX, gy_hi)
    s.junction(GX, gy_hi)
    s.wire(GX, gy_hi, GX, gy_hi - 7.5)
    s.sym("R", glref, "220k 5%", GX, gy_hi - 7.5 - 3.81, lx=-12.5, ly=0.0)
    s.wire(GX, gy_hi - 7.5 - 7.62, GX, gy_hi - 18.0)
    s.glabel("NBIAS", GX, gy_hi - 18.0, 90)
    # Single 1.5k stopper bridging directly fed tube's pin 5 to partner's pin 5
    s.wire(GX, gy_hi, GX, (gy_hi + gy_lo) / 2 - 3.81)
    s.sym("R", gsref, "1.5k", GX, (gy_hi + gy_lo) / 2, lx=-8.5, ly=0.0)
    s.wire(GX, (gy_hi + gy_lo) / 2 + 3.81, GX, gy_lo)
    for gy, vref, sref in ((gy_hi, v_hi, s_hi), (gy_lo, v_lo, s_lo)):
        p = s.pentode(vref, "6L6GC", XO, gy)
        plate_pins[vref] = p["p"]
        s.wire(GX, gy, p["g1"][0], gy)
        sl2, sr2 = s.series_h("R", sref, "470 1W", p["g2"][0] + 6.0, p["g2"][1])
        s.wire(p["g2"][0], p["g2"][1], sl2, p["g2"][1])
        s.wire(sr2, p["g2"][1], p["g2"][0] + 12.0, p["g2"][1])
        s.glabel("BP1", p["g2"][0] + 12.0, p["g2"][1], 0)
        s.gnd(XO, p["k"][1])

# Output transformer TR3 (4554…) & speaker jacks (main shorting + ext parallel)
OX = 458.0
ot = s.ot_pp("TR3", "4554…", OX + 8.89, 102.0, lx=-6.35, ly=-13.0)
s.wire(*plate_pins["V7"], XO, 42)
s.wire(XO, 42, OX, 42)
s.wire(OX, 42, OX, ot["pri_a"][1])
s.wire(*plate_pins["V8"], XO, 70)
s.wire(XO, 70, OX, 70)
s.junction(OX, 70)
s.wire(*plate_pins["V9"], XO, 106)
s.wire(XO, 106, OX, 106)
s.wire(OX, 106, OX, 134)
s.junction(OX, 106)
s.wire(OX, 134, OX, ot["pri_b"][1])
s.wire(*plate_pins["V10"], XO, 134)
s.wire(XO, 134, OX, 134)
s.wire(*ot["ct"], OX - 6, ot["ct"][1])
s.glabel("BR", OX - 6, ot["ct"][1], 180)
# Secondary -> main shorting jack (JSPK) + extension jack (JEXT) in parallel
s.wire(*ot["sec_h"], OX + 24, ot["sec_h"][1])
s.junction(OX + 24, ot["sec_h"][1])
s.wire(OX + 24, ot["sec_h"][1], OX + 24, ot["sec_h"][1] - 4.5)
s.glabel("SPKR", OX + 24, ot["sec_h"][1] - 4.5, 90)
s.wire(*ot["sec_c"], OX + 24, ot["sec_c"][1])
s.gnd(OX + 24, ot["sec_c"][1], 0)
jspk = s.jack_sw("JSPK", "SPKR", OX + 40, 102.0, lx=3.8, ly=-2.5)
jext = s.jack("JEXT", "EXT. SPKR", OX + 40, 116.0, lx=3.8, ly=-2.5)
s.wire(OX + 24, ot["sec_h"][1], jspk["tip"][0], ot["sec_h"][1])
s.junction(OX + 28, ot["sec_h"][1])
s.wire(OX + 28, ot["sec_h"][1], OX + 28, jext["tip"][1])
s.wire(OX + 28, jext["tip"][1], jext["tip"][0], jext["tip"][1])
s.wire(jspk["sleeve"][0], jspk["sleeve"][1], OX + 33, jspk["sleeve"][1])
s.gnd(OX + 33, jspk["sleeve"][1], 270)
s.wire(jspk["norm"][0], jspk["norm"][1], OX + 33, jspk["norm"][1])
s.wire(OX + 33, jspk["norm"][1], OX + 33, jspk["sleeve"][1])
s.junction(OX + 33, jspk["sleeve"][1])
s.wire(jext["sleeve"][0], jext["sleeve"][1], OX + 33, jext["sleeve"][1])
s.gnd(OX + 33, jext["sleeve"][1], 270)

# ==================== POWER SUPPLY, RECTIFIER & BIAS ========================
PY = 244.0
s.caption("Power supply — TR1 6723…, 3+3 silicon rectifier, standby, TR2 125C… choke, droppers, and −55 V fixed bias", 246, 204, 1.45)

# Mains side (both F-FJ pages): AC switch in one lead, 3 A fuse in the other;
# ground switch takes .05-600 from chassis to either lead on the cord side of
# both (drawn resting on the switched lead's contact, as on the schematic page).
PTX, PTY = 304.0, 244.0
pt = s.pt("TR1", "6723…", PTX, PTY, lx=-6.35, ly=-12.0, tap=True)
s.wire(pt["tap"][0], pt["tap"][1], pt["tap"][0] + 3, pt["tap"][1])
s.glabel("HT_TAP", pt["tap"][0] + 3, pt["tap"][1], 0)
s.glabel("MAINS A", 250, PTY - 5.08, 180)
sw_l, sw_r = s.switch("SW1", "AC", 272, PTY - 5.08, lx=-3.4, ly=-5.5)
s.wire(250, PTY - 5.08, sw_l, PTY - 5.08)
s.wire(sw_r, PTY - 5.08, *pt["pri1"])
s.glabel("MAINS B", 250, PTY + 5.08, 180)
fl, fr = s.fuse("F1", "3 A", 272, PTY + 5.08, lx=-2.8, ly=4.5)
s.wire(250, PTY + 5.08, fl, PTY + 5.08)
s.wire(fr, PTY + 5.08, *pt["pri2"])
YG = PTY + 24.0
s.gnd(258, YG)
cgl, cgr = s.series_h("C", "CDTH", ".05u 600V", 265, YG)
s.wire(258, YG, cgl, YG)
s.sym("SWITCH", "SWG", "ground", 277, YG, lx=-3.2, ly=-5.8)
s.wire(cgr, YG, 277 - 5.08, YG)
s.junction(256, PTY - 5.08)
s.wire(256, PTY - 5.08, 256, YG - 10)
s.wire(256, YG - 10, 277 + 5.08, YG - 10)
s.wire(277 + 5.08, YG - 10, 277 + 5.08, YG)      # upper contact (MAINS A)
s.junction(252, PTY + 5.08)
s.wire(252, PTY + 5.08, 252, YG + 8)
s.wire(252, YG + 8, 277 + 5.08, YG + 8)
s.wire(277 + 5.08, YG + 8, 277 + 5.08, YG + 4)   # lower contact (MAINS B, open end)

s.wire(*pt["ht_a"], PTX + 14, PTY - 5.08)
s.glabel("HT_A", PTX + 14, PTY - 5.08, 0)
s.wire(*pt["ht_ct"], PTX + 14, PTY)
s.gnd(PTX + 14, PTY, 0)
s.wire(*pt["ht_b"], PTX + 14, PTY + 5.08)
s.glabel("HT_B", PTX + 14, PTY + 5.08, 0)

# Pilot light (drawn across heater leads on layout page; bulb rating not printed)
lp = s.lamp("PL1", "pilot", 304, YG + 2)
s.wire(*lp["hi"], lp["hi"][0], YG + 2 - 7.5)
s.glabel("HTR_A", lp["hi"][0], YG + 2 - 7.5, 90)
s.wire(*lp["lo"], lp["lo"][0], YG + 2 + 7.5)
s.glabel("HTR_B", lp["lo"][0], YG + 2 + 7.5, 270)

# 6-diode HT rectifier (3 series silicon diodes per leg)
RX = 338.0
for yy, refs, net, ly in ((PY - 16, ("D1", "D2", "D3"), "HT_A", -5.2),
                          (PY - 6, ("D4", "D5", "D6"), "HT_B", 4.8)):
    s.glabel(net, RX - 6, yy, 180)
    s.wire(RX - 6, yy, RX, yy)
    for k, ref in enumerate(refs):
        cx = RX + 5.08 + 10.16 * k
        s.sym("DIODE_SS", ref, "Si", cx, yy, lx=-1.6, ly=ly)
    s.wire(RX + 5.08 + 10.16 * 2 + 5.08, yy, RX + 36, yy)
s.wire(RX + 36, PY - 16, RX + 36, PY)
s.junction(RX + 36, PY - 6)

# Reservoir CF1, CF2 (two parallel 20u 600V cans ahead of SW2 Standby) ->
# SW2 Standby -> BR (+432 V, OT CT & choke input — no cap here) ->
# TR2 choke (125C…) -> BP1 ([A] +430 V, CF3 20u 600V)
s.wire(RX + 36, PY, 398, PY)
for x, cref in ((382, "CF1"), (392, "CF2")):
    s.junction(x, PY)
    s.sym("C", cref, "20u 600V", x, PY + 3.81, lx=2.6, ly=1.5)
    s.gnd(x, PY + 7.62)
sw2l, sw2r = s.switch("SW2", "STBY", 405, PY)
s.wire(398, PY, sw2l, PY)
s.wire(sw2r, PY, 416, PY)
s.junction(416, PY)
s.wire(416, PY, 416, PY - 5)
s.glabel("BR", 416, PY - 5, 90)
cl, cr = s.choke("TR2", "125C…", 430, PY, lx=-5.0, ly=-7.2)
s.wire(416, PY, cl, PY)
s.wire(cr, PY, 444, PY)
# Rail chain 1: BP1 ([A], CF3) -> RD1 4.7k -> BC (+400, CF4) -> RD2 56k -> BA ([B] +250, CF5)
for net, x, cref in (("BP1", 444, "CF3"), ("BC", 464, "CF4"), ("BA", 484, "CF5")):
    s.junction(x, PY)
    s.wire(x, PY, x, PY - 5)
    s.glabel(net, x, PY - 5, 90)
    s.sym("C", cref, "20u 600V", x, PY + 3.81, lx=2.6, ly=1.5)
    s.gnd(x, PY + 7.62)
l, r = s.series_h("R", "RD1", "4.7k", 454, PY)
s.wire(444, PY, l, PY)
s.wire(r, PY, 464, PY)
l, r = s.series_h("R", "RD2", "56k", 474, PY)
s.wire(464, PY, l, PY)
s.wire(r, PY, 484, PY)

# Rail chain 2: BP1 ([A]) -> RD3 27k 1W -> BV ([C] +350, CF6) -> RD4 27k 1W -> BL (+330, CF7)
PY2 = PY + 26
s.glabel("BP1", 442, PY2, 180)
for net, x, cref in (("BV", 464, "CF6"), ("BL", 484, "CF7")):
    s.junction(x, PY2)
    s.wire(x, PY2, x, PY2 - 5)
    s.glabel(net, x, PY2 - 5, 90)
    s.sym("C", cref, "20u 600V", x, PY2 + 3.81, lx=2.6, ly=1.5)
    s.gnd(x, PY2 + 7.62)
l, r = s.series_h("R", "RD3", "27k 1W", 453, PY2)
s.wire(442, PY2, l, PY2)
s.wire(r, PY2, 464, PY2)
l, r = s.series_h("R", "RD4", "27k 1W", 474, PY2)
s.wire(464, PY2, l, PY2)
s.wire(r, PY2, 484, PY2)

# Fixed-bias supply (-55 V): HT_TAP -> DBIAS (bar toward tap, rot=180) -> CBIAS1 -> RBIAS1 10k -> CBIAS2 || RBIAS2 56k -> NBIAS
YBI = PY + 28
s.caption("Bias supply — −55 V fixed (non-adjustable), + ends of 8 µF · 150 V caps to ground", 332, YBI - 10, 1.45)
s.glabel("HT_TAP", 332, YBI, 180)
s.wire(332, YBI, 342 - 5.08, YBI)
s.sym("DIODE_SS", "DBIAS", "Si", 342, YBI, lx=-1.6, ly=-5.2, rot=180, label_rot=0)
s.wire(342 + 5.08, YBI, 356, YBI)
s.junction(356, YBI)
s.sym("C", "CBIAS1", "8u 150V", 356, YBI + 3.81, lx=2.6, ly=1.5)
s.gnd(356, YBI + 7.62)
l, r = s.series_h("R", "RBIAS1", "10k", 367, YBI)
s.wire(356, YBI, l, YBI)
s.wire(r, YBI, 394, YBI)
s.junction(378, YBI)
s.sym("C", "CBIAS2", "8u 150V", 378, YBI + 3.81, lx=2.6, ly=1.5)
s.gnd(378, YBI + 7.62)
s.junction(388, YBI)
s.sym("R", "RBIAS2", "56k", 388, YBI + 3.81, lx=2.6, ly=0.0)
s.gnd(388, YBI + 7.62)
s.glabel("NBIAS", 394, YBI, 0)

# Notes band
s.note("Drawn from facts on the Fender \"Twin-Amp\" Model 6G8 (F-FJ) two-page drawing — not traced. "
       "Resistors default to ½ W 10% and capacitors to at least 400 V unless marked; voltages read ±20% to ground.")
s.note("Right edge of page 1 clips the transformer/choke numbers (TR1-6723…, TR2-125C…, TR3-4554…); page 2 prints none. "
       "V4A (pins 1–3) is unused. V4B's cathode capacitors CPS2 and CSP2 follow page 2; page 1 takes both from the 1.5 kΩ / 56 kΩ junction. Each 6L6GC pair has one 1.5 kΩ stopper bridging from the directly fed tube's pin 5 to its partner's pin 5. "
       "Omitted: the heater winding (centre-tapped to ground), tube heaters, and the two parallel speakers (clipped on page 1; size and impedance not printed). Jacks are drawn with nothing plugged in.")

s.write(OUT)
print(f"wrote {OUT}")
