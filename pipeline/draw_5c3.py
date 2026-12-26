#!/usr/bin/env python3
"""Generate amps/5c3/schematic.kicad_sch from the stage-template library.

Values, pin assignments and topology per the published Fender "Deluxe" Model
5C3 schematic (page 1) and layout (page 2) (see amps/5c3/meta.yaml). Redrawn
from circuit facts; never a trace of a factory drawing.

6SC7 RETMA 8S pin assignments follow page 2 (layout):
  - V1A (Channel 1, two 75 kΩ inputs + 500 pF bright tap): unit=2 (pins 2-3-6)
  - V1B (Channel 2, single direct input):                  unit=1 (pins 5-4-6)
  - V2A (paraphase PI, driven half):                       unit=1 (pins 5-4-6)
  - V2B (paraphase PI, inverting half):                    unit=2 (pins 2-3-6)
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "5c3" / "schematic.kicad_sch"
s = Sch()

# ============================== NOTES ======================================
s.note(
    "Voltages in red are the factory figures printed on page 2 (layout) under "
    "Fender's ±20 % electronic-voltmeter notice (page 1 prints none); blue "
    "figures are simulated. V1 is grid-leak biased (pin 6 grounded, 5 MΩ "
    "leaks; page 2 prints −0.8 V on both grids and +85 V on both plates), so "
    "without a grid-current path the simulated plates (blue) read lower than "
    "page 2's +85 V."
)
s.note(
    "Volume controls are wiper-fed: CC1/CC2 drive each wiper, CW (pin 1) "
    "joins the V2A grid bus and CCW (pin 3) grounds. Tone (VR3) sits with its "
    "wiper on that bus, CW via CT1 (500 pF) to Channel 1's coupler node and "
    "CCW via CT2 (0.005 µF · 600 V, rated on page 2) to ground. CW and CCW "
    "are our reading of page 2's lug order."
)
s.note(
    "RFB (1 MΩ) returns negative feedback from the output transformer "
    "secondary hot lead to V3's grid (right-hand 6V6GT on page 2, green OT "
    "lead); V4 (left-hand 6V6GT, yellow OT lead) takes the 250 kΩ leak. "
    "Secondary phase is not marked. RPP2 is clearly 25 kΩ on both pages."
)
s.note(
    "PL1 (6.3 V pilot lamp) is drawn on page 2 only, with one lead shown to "
    "the hot green heater wire; its chassis return is our reading. Do not "
    "build CGND (fixed 0.05 µF · 600 V mains line-to-chassis cap) as drawn. "
    "Omitted: 5 V and 6.3 V heater windings, tube heaters, and page 1's "
    "loudspeaker symbol. Designators are this site's own."
)

# ================= V1 6SC7 PREAMP (CHANNELS 1 & 2) =========================
s.caption("Preamp — V1 6SC7 (common cathode pin 6 grounded, 5 MΩ grid-leak bias)", 10, 28, 1.45)

# Channel 1: two switched shorting jacks -> 75 kΩ each -> CIN1 (.1u 200V) -> V1A (unit 2: pins 2-3-6)
JX = 16.0
for ref, rref, y in (("J1", "RIN1", 54.0), ("J2", "RIN2", 74.0)):
    j = s.jack_sw(ref, "1/4 in", JX, y + 2.54, mirror=True, lx=-6.2, ly=-6.6)
    cx = j["tip"][0]
    s.wire(cx, j["norm"][1], cx + 3.0, j["norm"][1])
    s.wire(cx + 3.0, j["norm"][1], cx + 3.0, j["sleeve"][1])
    s.wire(cx, j["sleeve"][1], cx + 3.0, j["sleeve"][1])
    s.junction(cx + 3.0, j["sleeve"][1])
    s.gnd(cx + 3.0, j["sleeve"][1])
    rl, rr = s.series_h("R", rref, "75k", 33.0, y)
    s.wire(cx, y, rl, y)
    s.wire(rr, y, 42.0, y)

s.wire(42.0, 54.0, 42.0, 74.0)
s.junction(42.0, 64.0)
cl, cr = s.series_h("C", "CIN1", ".1u 200V", 52.0, 64.0)
s.wire(42.0, 64.0, cl, 64.0)
s.wire(cr, 64.0, 64.0, 64.0)
s.junction(64.0, 64.0)
s.sym("R", "RG1A", "5M", 64.0, 67.81, lx=-10.2)
s.gnd(64.0, 71.62)

v1a = s.triode("V1A", "6SC7", 80.0, 64.0, lx=6.0, unit=2)
s.wire(64.0, 64.0, v1a["g"][0], 64.0)
s.plate_load("RL1", "250k", v1a["p"], "B+3")
s.wire(v1a["k"][0], v1a["k"][1], 80.0, 75.0)
s.gnd(80.0, 75.0)

# Channel 2: one switched shorting jack -> CIN2 (.1u 200V) -> V1B (unit 1: pins 5-4-6)
j3 = s.jack_sw("J3", "1/4 in", JX, 120.0 + 2.54, mirror=True, lx=-6.2, ly=-6.6)
cx = j3["tip"][0]
s.wire(cx, j3["norm"][1], cx + 3.0, j3["norm"][1])
s.wire(cx + 3.0, j3["norm"][1], cx + 3.0, j3["sleeve"][1])
s.wire(cx, j3["sleeve"][1], cx + 3.0, j3["sleeve"][1])
s.junction(cx + 3.0, j3["sleeve"][1])
s.gnd(cx + 3.0, j3["sleeve"][1])

cl, cr = s.series_h("C", "CIN2", ".1u 200V", 52.0, 120.0)
s.wire(cx, 120.0, cl, 120.0)
s.wire(cr, 120.0, 64.0, 120.0)
s.junction(64.0, 120.0)
s.sym("R", "RG1B", "5M", 64.0, 123.81, lx=-10.2)
s.gnd(64.0, 127.62)

v1b = s.triode("V1B", "6SC7", 80.0, 120.0, lx=6.0, unit=1)
s.wire(64.0, 120.0, v1b["g"][0], 120.0)
s.plate_load("RL2", "250k", v1b["p"], "B+3")
s.wire(v1b["k"][0], v1b["k"][1], 80.0, 131.0)
s.gnd(80.0, 131.0)

# ================= COUPLERS, INTERACTIVE VOLUMES & TONE ====================
# Pin 1 = CW (hot/bright), pin 2 = wiper, pin 3 = CCW (ground/dark) on all pots.
# VR1 (rot=180): pin 3 top -> GND, pin 1 bottom -> mixing bus, pin 2 left <- CC1.
# VR2 (mirror="y"): pin 1 top -> mixing bus, pin 3 bottom -> GND, pin 2 left <- CC2.
# VR3 (rot=0): pin 1 top <- CT1 (500p), pin 2 right -> mixing bus, pin 3 bottom -> CT2 -> GND.
YP1 = v1a["p"][1] - 3.48    # 52.90
YP2 = v1b["p"][1] - 3.48    # 108.90
TX = 114.0
GX = 136.0

s.junction(80.0, YP1)
l1, r1 = s.series_h("C", "CC1", ".05u 600V", 98.0, YP1)
s.wire(80.0, YP1, l1, YP1)
s.wire(r1, YP1, GX - 5.08, YP1)
s.junction(TX, YP1)
s.sym("POT", "VR1", "1M vol", GX, YP1, rot=180, lx=2.6, ly=-2.2, label_rot=0)
s.wire(GX, YP1 - 3.81, GX, YP1 - 6.0)
s.gnd(GX, YP1 - 6.0, 90)

s.junction(80.0, YP2)
l2, r2 = s.series_h("C", "CC2", ".05u 600V", 98.0, YP2)
s.wire(80.0, YP2, l2, YP2)
s.wire(r2, YP2, GX - 5.08, YP2)
s.sym("POT", "VR2", "1M vol", GX, YP2, mirror="y", lx=2.6, ly=2.2)
s.wire(GX, YP2 + 3.81, GX, YP2 + 6.0)
s.gnd(GX, YP2 + 6.0)

# Mixing bus joining VR1 CW (pin 1, bottom) and VR2 CW (pin 1, top)
s.wire(GX, YP1 + 3.81, GX, YP2 - 3.81)
s.junction(GX, 84.0)

# Tone blend VR3 (upright: pin 1 CW top, pin 2 wiper right, pin 3 CCW bottom)
s.wire(TX, YP1, TX, 62.19)
s.sym("C", "CT1", "500p", TX, 66.0, lx=-10.2)
s.wire(TX, 69.81, TX, 84.0 - 3.81)
s.sym("POT", "VR3", "1M tone", TX, 84.0, lx=-13.0, ly=0.0)
s.wire(TX + 5.08, 84.0, GX, 84.0)
s.wire(TX, 84.0 + 3.81, TX, 91.19)
s.sym("C", "CT2", ".005u 600V", TX, 95.0, lx=-15.5)
s.gnd(TX, 98.81)

# ================= V2 6SC7 PARAPHASE PHASE INVERTER ========================
s.caption("Paraphase inverter — V2 6SC7 (shared 2.5 kΩ cathode)", 152, 28, 1.45)

# V2A (driven half, unit 1: pins 5-4-6)
v2a = s.triode("V2A", "6SC7", 162.0, 84.0, lx=6.0, unit=1)
s.wire(GX, 84.0, v2a["g"][0], 84.0)
s.plate_load("RL3", "250k", v2a["p"], "B+3")
YP3 = v2a["p"][1] - 3.48    # 72.90

# V2B (inverting half, unit 2: pins 2-3-6)
v2b = s.triode("V2B", "6SC7", 186.0, 136.0, lx=6.0, unit=2)
s.plate_load("RL4", "250k", v2b["p"], "B+3")
YP4 = v2b["p"][1] - 3.48    # 124.90

# Shared V2 cathode (pin 6): 2.5 kΩ || 25 µF · 25 V
s.wire(v2a["k"][0], v2a["k"][1], 162.0, 152.0)
s.wire(v2b["k"][0], v2b["k"][1], 186.0, 152.0)
s.wire(162.0, 152.0, 186.0, 152.0)
s.junction(174.0, 152.0)
s.junction(186.0, 152.0)
s.shunt_rc("RK2", "2.5k", "CK2", "25u 25V", 174.0, 152.0, dx=12.0)

# Output couplers CC3 / CC4 (.05u 600V)
s.junction(162.0, YP3)
lc3, rc3 = s.series_h("C", "CC3", ".05u 600V", 206.0, YP3)
s.wire(162.0, YP3, lc3, YP3)
s.wire(rc3, YP3, 226.0, YP3)
s.junction(226.0, YP3)

s.junction(186.0, YP4)
lc4, rc4 = s.series_h("C", "CC4", ".05u 600V", 206.0, YP4)
s.wire(186.0, YP4, lc4, YP4)
s.wire(rc4, YP4, 226.0, YP4)
s.junction(226.0, YP4)

# Paraphase divider (1 MΩ / 25 kΩ) and V4 grid leak (250 kΩ) at x=226
s.wire(226.0, YP3, 226.0, 82.19)
s.sym("R", "RPP1", "1M", 226.0, 86.0, lx=2.6)
s.wire(226.0, 89.81, 226.0, 98.0)
s.junction(226.0, 98.0)
s.wire(226.0, 98.0, 226.0, 102.19)
s.sym("R", "RPP2", "25k", 226.0, 106.0, lx=2.6)
s.gnd(226.0, 109.81)

# Paraphase tap (y=98, clear above V2B's B+3 label at y=114.7) -> V2B grid
s.wire(226.0, 98.0, 172.0, 98.0)
s.wire(172.0, 98.0, 172.0, 136.0)
s.wire(172.0, 136.0, v2b["g"][0], 136.0)

# V4 grid leak RGL2 (250 kΩ) below YP4
s.wire(226.0, YP4, 226.0, 128.19)
s.sym("R", "RGL2", "250k", 226.0, 132.0, lx=2.6)
s.gnd(226.0, 135.81)

# ================= V3 / V4 6V6GT OUTPUT STAGE & FEEDBACK ===================
s.caption("Output — 2× 6V6GT cathode-biased, 1 MΩ NFB & speaker jacks", 244, 28, 1.45)

v3 = s.pentode("V3", "6V6GT", 258.0, YP3, lx=6.0)
v4 = s.pentode("V4", "6V6GT", 258.0, YP4, lx=6.0)
s.wire(226.0, YP3, v3["g1"][0], YP3)
s.wire(226.0, YP4, v4["g1"][0], YP4)

# Screens directly to B+2
for vp in (v3, v4):
    s.wire(vp["g2"][0], vp["g2"][1], vp["g2"][0] + 4.0, vp["g2"][1])
    s.glabel("B+2", vp["g2"][0] + 4.0, vp["g2"][1], 0)

# Shared output cathode: 250 Ω · 5 W || 25 µF · 25 V
s.wire(v3["k"][0], v3["k"][1], 258.0, 90.0)
s.wire(258.0, 90.0, 282.0, 90.0)
s.wire(v4["k"][0], v4["k"][1], 258.0, 142.0)
s.wire(258.0, 142.0, 282.0, 142.0)
s.wire(282.0, 90.0, 282.0, 148.0)
s.junction(282.0, 142.0)
s.shunt_rc("RKOUT", "250 5W", "CKOUT", "25u 25V", 282.0, 148.0, dx=-12.7)

# Output transformer T2 (push-pull : 8 Ω)
t2 = s.ot_pp("T2", "PP : 8", 308.0, 98.9)
s.wire(v3["p"][0], v3["p"][1], 258.0, 56.0)
s.wire(258.0, 56.0, t2["pri_a"][0], 56.0)
s.wire(t2["pri_a"][0], 56.0, t2["pri_a"][0], t2["pri_a"][1])

s.wire(v4["p"][0], v4["p"][1], 258.0, 110.0)
s.wire(258.0, 110.0, 291.0, 110.0)
s.wire(291.0, 110.0, 291.0, t2["pri_b"][1])
s.wire(291.0, t2["pri_b"][1], t2["pri_b"][0], t2["pri_b"][1])

s.wire(t2["ct"][0], t2["ct"][1], 291.0, t2["ct"][1])
s.wire(291.0, t2["ct"][1], 291.0, 92.0)
s.glabel("B+1", 291.0, 92.0, 90)

# OT secondary -> JSPK (shorting main) || JEXT (unswitched extra 8 Ω)
s.wire(t2["sec_c"][0], t2["sec_c"][1], 321.0, t2["sec_c"][1])
s.gnd(321.0, t2["sec_c"][1])

jspk = s.jack_sw("JSPK", "speaker", 346.0, 98.9, lx=3.8, ly=-2.5)
jext = s.jack("JEXT", "extra 8Ω spkr", 346.0, 118.0, lx=3.8, ly=-2.5)

s.wire(t2["sec_h"][0], t2["sec_h"][1], jspk["tip"][0], t2["sec_h"][1])
s.junction(328.0, t2["sec_h"][1])
s.wire(328.0, t2["sec_h"][1], 328.0, jext["tip"][1])
s.wire(328.0, jext["tip"][1], jext["tip"][0], jext["tip"][1])

s.wire(jspk["norm"][0], jspk["norm"][1], 336.0, jspk["norm"][1])
s.wire(336.0, jspk["norm"][1], 336.0, jspk["sleeve"][1])
s.wire(jspk["sleeve"][0], jspk["sleeve"][1], 336.0, jspk["sleeve"][1])
s.junction(336.0, jspk["sleeve"][1])
s.gnd(336.0, jspk["sleeve"][1])

s.wire(jext["sleeve"][0], jext["sleeve"][1], 336.0, jext["sleeve"][1])
s.gnd(336.0, jext["sleeve"][1])

# Negative feedback: 1 MΩ (RFB) from OT secondary hot back to V3 grid
s.junction(334.0, t2["sec_h"][1])
s.wire(334.0, t2["sec_h"][1], 334.0, 44.0)
lfb, rfb = s.series_h("R", "RFB", "1M", 244.0, 44.0)
s.wire(334.0, 44.0, rfb, 44.0)
s.wire(lfb, 44.0, 226.0, 44.0)
s.wire(226.0, 44.0, 226.0, YP3)

# ================= POWER SUPPLY — T1, 5Y3GT, 16u x3, 10k x2, PL1 ===========
s.caption(
    "Power supply — 5Y3GT rectifier, 16 µF × 3 filters, 10 kΩ × 2 droppers, 6.3 V pilot lamp (page 2)",
    10, 174, 1.45,
)

s.glabel("MAINS A", 16.0, 194.92, 180)
s.wire(16.0, 194.92, 22.0, 194.92)
sl, sr = s.switch("SW1", "AC switch", 40.0, 194.92)
s.wire(22.0, 194.92, sl, 194.92)
t1 = s.pt("T1", "PT", 86.0, 200.0)
s.wire(sr, 194.92, t1["pri1"][0], 194.92)

s.glabel("MAINS B", 16.0, 205.08, 180)
s.wire(16.0, 205.08, 22.0, 205.08)
fl, fr = s.fuse("F1", "2 A", 40.0, 205.08)
s.wire(22.0, 205.08, fl, 205.08)
s.wire(fr, 205.08, t1["pri2"][0], 205.08)
s.junction(62.0, 205.08)
s.wire(62.0, 205.08, 62.0, 208.19)
s.sym("C", "CGND", ".05u 600V", 62.0, 212.0, lx=-15.2, ly=-0.4)
s.gnd(62.0, 215.81)

for pin, label in (("ht_a", "HT_A"), ("ht_ct", "GND"), ("ht_b", "HT_B")):
    px, py = t1[pin]
    s.wire(px, py, px + 6.0, py)
    s.glabel(label, px + 6.0, py, 0)

RY = 206.0
for x, ref, ht in ((130.0, "V5A", "HT_A"), (150.0, "V5B", "HT_B")):
    s.glabel(ht, x, 180.0, 90)
    s.wire(x, 180.0, x, 184.38)
    s.diode_tube(ref, "5Y3GT", x, 192.0, lx=(-12.6 if ref == "V5A" else 6.0))
    s.wire(x, 199.62, x, RY)
s.wire(130.0, RY, 178.0, RY)
s.junction(150.0, RY)

# B+1 reservoir CF1 (16u 450V)
s.junction(168.0, RY)
s.sym("C", "CF1", "16u 450V", 168.0, RY + 3.81, lx=2.4)
s.gnd(168.0, RY + 7.62)
s.wire(178.0, RY, 178.0, RY - 10.0)
s.glabel("B+1", 178.0, RY - 10.0, 90)
s.junction(178.0, RY)

# RD1 (10k) -> B+2 (CF2 16u 450V)
rl1, rr1 = s.series_h("R", "RD1", "10k", 198.0, RY)
s.wire(178.0, RY, rl1, RY)
s.wire(rr1, RY, 232.0, RY)
s.junction(220.0, RY)
s.sym("C", "CF2", "16u 450V", 220.0, RY + 3.81, lx=2.4)
s.gnd(220.0, RY + 7.62)
s.wire(232.0, RY, 232.0, RY - 10.0)
s.glabel("B+2", 232.0, RY - 10.0, 90)
s.junction(232.0, RY)

# RD2 (10k) -> B+3 (CF3 16u 450V)
rl2, rr2 = s.series_h("R", "RD2", "10k", 252.0, RY)
s.wire(232.0, RY, rl2, RY)
s.wire(rr2, RY, 286.0, RY)
s.junction(274.0, RY)
s.sym("C", "CF3", "16u 450V", 274.0, RY + 3.81, lx=2.4)
s.gnd(274.0, RY + 7.62)
s.wire(286.0, RY, 286.0, RY - 10.0)
s.glabel("B+3", 286.0, RY - 10.0, 90)

# Pilot lamp PL1 (page 2 only, on hot 6.3 V green heater wire)
s.caption("Pilot lamp (page 2)", 308, 184, 1.35)
s.glabel("6.3V HTR", 320.0, 192.0, 90)
pl = s.lamp("PL1", "pilot", 320.0, 202.0)
s.wire(320.0, 192.0, pl["hi"][0], pl["hi"][1])
s.wire(pl["lo"][0], pl["lo"][1], 320.0, 212.0)
s.gnd(320.0, 212.0)

s.write(OUT)
print(f"wrote {OUT}")
