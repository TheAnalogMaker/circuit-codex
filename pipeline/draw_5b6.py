#!/usr/bin/env python3
"""Generate amps/5b6/schematic.kicad_sch from the stage-template library.

Values and topology per Fender's undated two-page "BASSMAN SCHEMATIC" (page 1)
and "FENDER 'BASSMAN' AMPLIFIER PARTS LAYOUT" (page 2; see amps/5b6/meta.yaml):
  - Two switched input jacks with 2 MΩ grid leaks (on remote control panel via
    octal plug) feeding a paralleled 6SC7 input stage (pins 2+5 tied to RL1
    250 kΩ from page 2, common cathode pin 6 on 2.5 kΩ || 250 µF · 6 V);
  - Pre-volume treble-cut Tone control (0.1 µF · 600 V + 250 kΩ rheostat, CW
    lug open so clockwise brightens) and 0.1 µF · 600 V coupler into 1 MΩ
    Volume control;
  - 6SL7GT paraphase phase inverter (V2A pins 4-5-6, V2B pins 1-2-3), 250 kΩ
    plate loads, separate 5 kΩ || 25 µF · 25 V cathodes (V2A returned to the
    6.8 kΩ / 25 Ω speaker NFB junction, V2B to ground), 0.1 µF · 600 V couplers,
    250 kΩ / 6.8 kΩ paraphase divider and 250 kΩ lower grid leak;
  - Cathode-biased push-pull 5881 pair (shared 250 Ω · 10 W || 25 µF · 25 V),
    unmarked push-pull OT, shorting speaker jack (page 2), 6.8 kΩ / 25 Ω NFB;
  - Mains AC switch, 2 A fuse, pre-switch 0.05 µF · 600 V line cap (page 1;
    page 2 prints 0.1 µF · 600 V), 5U4G rectifier, 4 × 16 µF · 450 V filter
    capacitors (two parallel on B+1), two 10 kΩ rail droppers, and page 2's
    6.3 V pilot lamp.

Redrawn from circuit facts — never a trace of a factory drawing.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "5b6" / "schematic.kicad_sch"
s = Sch()

# ============================ NOTES BAND =============================
s.note("Page 1 ('BASSMAN SCHEMATIC') omits all tube labels, pin numbers and "
       "DC voltages, and leaves RL1 unlabelled. Tube types (6SC7, 6SL7GT, "
       "5881 ×2, 5U4G), pin assignments, RL1 (250 kΩ) and all printed voltages "
       "come from page 2 ('FENDER \"BASSMAN\" AMPLIFIER PARTS LAYOUT'). "
       "Page 2's figure at the shared 5881 cathode reads +27 V or +37 V (first digit unclear; see amp page).")
s.note("J1/J2, RG1/RG2, Tone VR1 and Volume VR2 sit on a remote panel linked by "
       "an 8-pin octal plug (not drawn). Clockwise is brighter (VR1, clockwise "
       "lug open) and louder (VR2). VR2 is drawn as on page 1's schematic; the "
       "panel wiring feeds CC1 to its middle lug instead (see amp page).")
s.note("V2A's cathode network (RK2A 5 kΩ || CK2A 25 µF) returns to the NFB "
       "divider junction (RFB1 6.8 kΩ from the speaker hot lead meeting RFB2 "
       "25 Ω to ground), not directly to ground. Neither page marks the output "
       "transformer's secondary phase.")
s.note("Page 1 vs page 2: CGND follows page 1 (0.05 µF · 600 V pre-switch; "
       "page 2 prints 0.1 µF · 600 V — do not build as drawn under modern "
       "grounded wiring). Page 2 also adds a 0.1 µF · 600 V capacitor from V3's "
       "plate to B+1 (omitted here; recorded in the parts list) and draws the "
       "6.3 V pilot lamp PL1 (one wire only; chassis return is our reading).")
s.note("Omitted: the 5 V rectifier winding, the 6.3 V heater winding (one end "
       "grounded) and valve heaters, and page 1's loudspeaker symbol. Jacks "
       "are drawn with nothing plugged in. Designators are this site's own; "
       "neither factory sheet letters them.")

# ============================ V1 6SC7 INPUT STAGE =====================
s.caption("Input & paralleled 6SC7 preamp (remote panel via octal plug)", 10, 32, 1.45)

JX = 14.0
CX = JX + 5.08   # 19.08 mm jack contact column
Y1A, Y1B = 66.0, 102.0

for y, jref, jlbl, rg, vref, unit in [
    (Y1A, "J1", "input 1", "RG1", "V1A", 2),   # octal pin 2 -> 6SC7 pin 3 (unit 2)
    (Y1B, "J2", "input 2", "RG2", "V1B", 1),   # octal pin 1 -> 6SC7 pin 4 (unit 1)
]:
    j = s.jack_sw(jref, jlbl, JX, y + 2.54, mirror=True, lx=-9.0, ly=-6.4)
    # Sleeve and normalling shunt contact grounded (shorting tip to GND when unplugged)
    s.wire(CX, j["norm"][1], 23.0, j["norm"][1])
    s.wire(23.0, j["norm"][1], 23.0, j["sleeve"][1])
    s.wire(CX, j["sleeve"][1], 23.0, j["sleeve"][1])
    s.junction(23.0, j["sleeve"][1])
    s.gnd(23.0, j["sleeve"][1])

    # 2 MΩ grid leak directly at input tip (no grid stoppers on either page)
    s.junction(38.0, y)
    s.sym("R", rg, "2M", 38.0, y + 3.81, lx=2.2)
    s.gnd(38.0, y + 7.62)

    t = s.triode(vref, "6SC7", 58.0, y, lx=6.0, unit=unit)
    s.wire(CX, y, t["g"][0], y)

# Paralleled 6SC7 plates (pins 2 & 5) -> RL1 (250 kΩ from page 2) -> B+3
YP1A = Y1A - 7.62   # 58.38
YP1B = Y1B - 7.62   # 94.38
PX = 80.0
s.wire(58.0, YP1A, PX, YP1A)
s.wire(58.0, YP1B, PX, YP1B)
s.wire(PX, YP1A, PX, YP1B)
s.junction(PX, YP1A)
s.sym("R", "RL1", "250k", PX, YP1A - 3.81, lx=2.2)
s.wire(PX, YP1A - 7.62, PX, YP1A - 11.38)
s.glabel("B+3", PX, YP1A - 11.38, 90)

# Shared 6SC7 common cathode (pin 6) -> RK1 (2.5 kΩ) || CK1 (250 µF · 6 V)
KX = 70.0
YK1A = Y1A + 7.62   # 73.62
YK1B = Y1B + 7.62   # 109.62
s.wire(58.0, YK1A, KX, YK1A)
s.wire(58.0, YK1B, KX, YK1B)
s.wire(KX, YK1A, KX, 120.0)
s.junction(KX, YK1B)
s.shunt_rc("RK1", "2.5k", "CK1", "250u", KX, 120.0, dx=-12.7)

# ============================ TONE CUT & VOLUME =======================
s.caption("Tone cut & Volume", 92, 32, 1.45)

# Plate bus from PX (80) to Tone tap TX (96) -> CC1 -> Volume VR2 (130)
TX = 96.0
VX = 132.0
s.wire(PX, YP1A, TX, YP1A)
s.junction(TX, YP1A)

# Tone branch: CT1 (.1u 600V) -> VR1 (250k rheostat, pin 3 CCW top on CT1,
# pin 2 wiper -> GND, pin 1 CW bottom open so clockwise brightens)
s.wire(TX, YP1A, TX, 64.19)
s.sym("C", "CT1", ".1u", TX, 68.0, lx=-11.5)
s.wire(TX, 71.81, TX, 82.19)
s.sym("POT", "VR1", "250k tone", TX, 86.0, mirror="x", lx=-14.5, ly=0.0)
s.wire(TX + 5.08, 86.0, 108.0, 86.0)
s.wire(108.0, 86.0, 108.0, 94.0)
s.gnd(108.0, 94.0)

# Coupling cap CC1 (.1u 600V) -> VR2 (1M Volume, pin 1 CW top, pin 2 wiper right -> V2A, pin 3 CCW -> GND)
lc1, rc1 = s.series_h("C", "CC1", ".1u", 114.0, YP1A)
s.wire(TX, YP1A, lc1, YP1A)
s.wire(rc1, YP1A, VX, YP1A)
s.wire(VX, YP1A, VX, 66.0 - 3.81)
s.sym("POT", "VR2", "1M vol", VX, 66.0, lx=-13.2, ly=-1.0)
s.wire(VX, 66.0 + 3.81, VX, 78.0)
s.gnd(VX, 78.0)

# ============================ V2 6SL7GT PARAPHASE PI ==================
s.caption("Paraphase phase inverter (6SL7GT) & cathode NFB", 148, 32, 1.45)

# Page 2: V2A driver = unit 1 (pins 4-5-6), V2B inverter = unit 2 (pins 1-2-3)
v2a = s.triode("V2A", "6SL7GT", 160.0, 66.0, lx=6.0, unit=1)
s.wire(VX + 5.08, 66.0, v2a["g"][0], 66.0)
s.plate_load("RL2A", "250k", v2a["p"], "B+3")

# V2A floating cathode: RK2A (5k) || CK2A (25u) returned to NFB node (NOT ground!)
s.wire(v2a["k"][0], v2a["k"][1], 160.0, 80.0)
s.sym("R", "RK2A", "5k", 160.0, 83.81, lx=2.2)
s.sym("C", "CK2A", "25u", 148.57, 83.81, lx=-11.5)
s.wire(148.57, 80.0, 160.0, 80.0)
s.wire(148.57, 87.62, 160.0, 87.62)
s.junction(160.0, 80.0)
s.junction(160.0, 87.62)
s.wire(160.0, 87.62, 160.0, 94.0)
s.glabel("NFB", 160.0, 94.0, 270)

# V2B inverter (unit 2: pins 1-2-3)
v2b = s.triode("V2B", "6SL7GT", 180.0, 128.0, lx=6.0, unit=2)
s.plate_load("RL2B", "250k", v2b["p"], "B+3")
s.wire(v2b["k"][0], v2b["k"][1], 180.0, 140.0)
s.shunt_rc("RK2B", "5k", "CK2B", "25u", 180.0, 140.0, dx=-11.43)

# Output couplers CC2 / CC3 (.1u 600V) and paraphase divider (250k / 6.8k) + RGL2 (250k)
YP2A = 66.0 - 7.62 - 3.48    # 54.90
YP2B = 128.0 - 7.62 - 3.48   # 116.90

s.junction(160.0, YP2A)
lc2, rc2 = s.series_h("C", "CC2", ".1u", 198.0, YP2A)
s.wire(160.0, YP2A, lc2, YP2A)
s.wire(rc2, YP2A, 218.0, YP2A)
s.junction(218.0, YP2A)

s.junction(180.0, YP2B)
lc3, rc3 = s.series_h("C", "CC3", ".1u", 198.0, YP2B)
s.wire(180.0, YP2B, lc3, YP2B)
s.wire(rc3, YP2B, 218.0, YP2B)
s.junction(218.0, YP2B)

# Upper paraphase divider leg RGL1 (250k) down to tap at y=98.0
s.wire(218.0, YP2A, 218.0, 72.19)
s.sym("R", "RGL1", "250k", 218.0, 76.0, lx=-11.5)
s.wire(218.0, 79.81, 218.0, 98.0)
s.junction(218.0, 98.0)

# Lower paraphase divider leg RPP (6.8k) offset right at x=230 so its ground clears CC3 wire
s.wire(218.0, 98.0, 230.0, 98.0)
s.wire(230.0, 98.0, 230.0, 100.19)
s.sym("R", "RPP", "6.8k", 230.0, 104.0, lx=2.2)
s.gnd(230.0, 107.81)

# Tap -> V2B grid (pin 1 at 172.38, 128.0), routing left of V2B at x=166
s.wire(218.0, 98.0, 166.0, 98.0)
s.wire(166.0, 98.0, 166.0, 128.0)
s.wire(166.0, 128.0, v2b["g"][0], 128.0)

# Lower output tube grid leak RGL2 (250k) straight below CC3 node at x=218
s.wire(218.0, YP2B, 218.0, 124.19)
s.sym("R", "RGL2", "250k", 218.0, 128.0, lx=-11.5)
s.gnd(218.0, 131.81)

# ============================ V3/V4 5881 OUTPUT STAGE =================
s.caption("Output — 5881 pair, 250 Ω · 10 W cathode, speaker jack & NFB divider", 244, 32, 1.45)

v3 = s.pentode("V3", "5881", 256.0, YP2A, lx=6.0)
v4 = s.pentode("V4", "5881", 256.0, YP2B, lx=6.0)
s.wire(218.0, YP2A, v3["g1"][0], YP2A)
s.wire(218.0, YP2B, v4["g1"][0], YP2B)

# Screens straight to B+2 (no screen resistors)
for vp in (v3, v4):
    s.wire(vp["g2"][0], vp["g2"][1], vp["g2"][0] + 4.0, vp["g2"][1])
    s.glabel("B+2", vp["g2"][0] + 4.0, vp["g2"][1], 0)

# Shared cathode 250 Ω · 10 W || 25 µF · 25 V (bus clear of B+2 labels)
s.wire(v3["k"][0], v3["k"][1], 256.0, 74.0)
s.wire(256.0, 74.0, 280.0, 74.0)
s.wire(v4["k"][0], v4["k"][1], 256.0, 134.0)
s.wire(256.0, 134.0, 280.0, 134.0)
s.wire(280.0, 74.0, 280.0, 138.0)
s.junction(280.0, 134.0)
s.shunt_rc("RKOUT", "250 10W", "CKOUT", "25u", 280.0, 138.0, dx=-12.7)

# Push-pull output transformer T2
t2 = s.ot_pp("T2", "PP (unmarked)", 304.0, 86.0)
s.wire(v3["p"][0], v3["p"][1], 256.0, 42.0)
s.wire(256.0, 42.0, t2["pri_a"][0], 42.0)
s.wire(t2["pri_a"][0], 42.0, t2["pri_a"][0], t2["pri_a"][1])

s.wire(v4["p"][0], v4["p"][1], 256.0, 102.0)
s.wire(256.0, 102.0, 287.0, 102.0)
s.wire(287.0, 102.0, 287.0, t2["pri_b"][1])
s.wire(287.0, t2["pri_b"][1], t2["pri_b"][0], t2["pri_b"][1])

s.wire(t2["ct"][0], t2["ct"][1], 288.0, t2["ct"][1])
s.wire(288.0, t2["ct"][1], 288.0, 80.0)
s.glabel("B+1", 288.0, 80.0, 90)

# OT secondary -> shorting speaker jack JSPK (page 2) + 6.8 kΩ / 25 Ω NFB divider
s.wire(t2["sec_c"][0], t2["sec_c"][1], 316.0, t2["sec_c"][1])
s.gnd(316.0, t2["sec_c"][1])

jspk = s.jack_sw("JSPK", "speaker", 344.0, 86.0, lx=3.8, ly=-2.5)
s.wire(t2["sec_h"][0], t2["sec_h"][1], jspk["tip"][0], t2["sec_h"][1])
s.wire(jspk["norm"][0], jspk["norm"][1], 334.0, jspk["norm"][1])
s.wire(334.0, jspk["norm"][1], 334.0, jspk["sleeve"][1])
s.wire(jspk["sleeve"][0], jspk["sleeve"][1], 334.0, jspk["sleeve"][1])
s.junction(334.0, jspk["sleeve"][1])
s.gnd(334.0, jspk["sleeve"][1])

# NFB divider tapped off secondary hot lead at x=326
NFBX = 326.0
s.junction(NFBX, t2["sec_h"][1])
s.wire(NFBX, t2["sec_h"][1], NFBX, 74.81)
s.sym("R", "RFB1", "6.8k", NFBX, 71.0, lx=2.4)
s.wire(NFBX, 67.19, NFBX, 60.0)
s.junction(NFBX, 60.0)
s.wire(NFBX, 60.0, NFBX, 55.81)
s.sym("R", "RFB2", "25", NFBX, 52.0, lx=2.4)
s.gnd(NFBX, 48.19, 90)
s.wire(NFBX, 60.0, 314.0, 60.0)
s.glabel("NFB", 314.0, 60.0, 180)

# ============================ POWER SUPPLY ============================
s.caption("Power supply — mains switch, 2 A fuse, pre-switch line cap, 5U4G, parallel 16 µF reservoir (32 µF), two 10 kΩ droppers", 10, 174, 1.45)

pt = s.pt("T1", "unmarked", 86.0, 200.0)
# Mains side: AC switch SW1 in upper lead with CGND (.05u per page 1; .1u on page 2)
# on the LINE (pre-switch) side to ground; 2 A fuse F1 in lower lead.
s.glabel("MAINS A", 18.0, pt["pri1"][1], 180)
s.junction(34.0, pt["pri1"][1])
s.wire(34.0, pt["pri1"][1], 34.0, 188.81)
s.sym("C", "CGND", ".05u", 34.0, 185.0, lx=-14.6)
s.gnd(34.0, 181.19, 90)
sw1l, sw1r = s.switch("SW1", "AC switch", 54.0, pt["pri1"][1], lx=-4.8, ly=-5.5)
s.wire(18.0, pt["pri1"][1], sw1l, pt["pri1"][1])
s.wire(sw1r, pt["pri1"][1], pt["pri1"][0], pt["pri1"][1])

s.glabel("MAINS B", 18.0, pt["pri2"][1], 180)
f1l, f1r = s.fuse("F1", "2 A", 54.0, pt["pri2"][1], lx=-2.8, ly=-5.5)
s.wire(18.0, pt["pri2"][1], f1l, pt["pri2"][1])
s.wire(f1r, pt["pri2"][1], pt["pri2"][0], pt["pri2"][1])

# HT secondary (no standby switch on 5B6): centre tap directly to ground
s.wire(pt["ht_a"][0], pt["ht_a"][1], 106.0, pt["ht_a"][1])
s.glabel("HT_A", 106.0, pt["ht_a"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], 106.0, pt["ht_b"][1])
s.glabel("HT_B", 106.0, pt["ht_b"][1], 0)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], 104.0, pt["ht_ct"][1])
s.gnd(104.0, pt["ht_ct"][1], 0)

# 5U4G full-wave rectifier
RY = 210.0
for rx, ref, ht, lx in [(144.0, "V5A", "HT_A", -13.0), (162.0, "V5B", "HT_B", 6.2)]:
    s.glabel(ht, rx, 184.0, 90)
    s.wire(rx, 184.0, rx, 189.38)
    s.diode_tube(ref, "5U4G", rx, 197.0, lx=lx)
    s.wire(rx, 204.62, rx, RY)

s.wire(144.0, RY, 222.19, RY)
s.junction(162.0, RY)

# Two parallel 16 µF · 450 V reservoir cans on B+1 (32 µF total)
for cx, cref in [(180.0, "CF1"), (200.0, "CF2")]:
    s.junction(cx, RY)
    s.sym("C", cref, "16u", cx, RY + 3.81, lx=2.2)
    s.gnd(cx, RY + 7.62)
s.wire(190.0, RY, 190.0, RY - 7.0)
s.junction(190.0, RY)
s.glabel("B+1", 190.0, RY - 7.0, 90)

# First 10 kΩ dropper -> B+2 (CF3, 16 µF · 450 V)
ld1, rd1 = s.series_h("R", "RD1", "10k", 226.0, RY)
s.wire(rd1, RY, 260.19, RY)
s.junction(244.0, RY)
s.sym("C", "CF3", "16u", 244.0, RY + 3.81, lx=2.2)
s.gnd(244.0, RY + 7.62)
s.wire(244.0, RY, 244.0, RY - 7.0)
s.glabel("B+2", 244.0, RY - 7.0, 90)

# Second 10 kΩ dropper -> B+3 (CF4, 16 µF · 450 V)
ld2, rd2 = s.series_h("R", "RD2", "10k", 264.0, RY)
s.wire(rd2, RY, 282.0, RY)
s.junction(282.0, RY)
s.sym("C", "CF4", "16u", 282.0, RY + 3.81, lx=2.2)
s.gnd(282.0, RY + 7.62)
s.wire(282.0, RY, 282.0, RY - 7.0)
s.glabel("B+3", 282.0, RY - 7.0, 90)

# 6.3 V pilot lamp (drawn on layout page 2 only; one side of 6.3 V winding grounded)
s.caption("Pilot lamp (page 2)", 306, 184, 1.35)
s.glabel("6.3V HTR", 318.0, 192.0, 90)
pl = s.lamp("PL1", "pilot", 318.0, 202.0)
s.wire(318.0, 192.0, pl["hi"][0], pl["hi"][1])
s.wire(pl["lo"][0], pl["lo"][1], 318.0, 212.0)
s.gnd(318.0, 212.0)

s.write(OUT)
print(f"wrote {OUT}")
