#!/usr/bin/env python3
"""Generate amps/or120/schematic.kicad_sch from the stage-template library.

Values per the Musonic Inc. distributor-service sheet titled "ORANGE 120 WATT
GRAPHIC Mk II" (10 January 1974) — see amps/or120/meta.yaml. Redrawn from
circuit facts; never a trace of a published drawing.

Sheet reads left to right:
  Top row: INPUT jacks -> V1A -> James/Baxandall Bass+Treble & Volume -> V1B
           -> 6-position FAC rotary capacitor chain -> Echo/Slave loop
           -> V2A driver -> direct-coupled V2B cathodyne PI -> 4x EL34 + OT.
  Bottom row: Mains (DPST switch, fuse, primary taps) -> HT bridge (8x 1N4005)
              -> 2x 100u/450V series reservoir -> 1A fuse -> A -> choke -> B
              (+ 2x 32u/450V balancing stack) -> 33k 1W -> B+PI -> 33k 1W
              -> B+12, plus the 100 V negative-bias supply to terminal D.

Designators are functional (the sheet prints none). Drafting lettering uses
the amp's declared UK idiom (RKM / nanofarad / picofarad).
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "or120" / "schematic.kicad_sch"
s = Sch()

# ============================== NOTES ======================================
s.note(
    "Redrawn from the facts of the Musonic Inc. \"ORANGE 120 WATT GRAPHIC "
    "Mk II\" distributor-service sheet (10 January 1974); factory authorship "
    "is not proven. Printed note says the 80-watt unit is identical with only "
    "two EL34."
)
s.note(
    "No reference designators appear on the source sheet; all designators "
    "here are functional (RL plate load, RK cathode resistor, RD rail dropper, "
    "CF/CR filter cans, RS grid stopper, RSC screen stopper)."
)
s.note(
    "Heaters are not drawn here. The source draws two windings: EL34s, and "
    "ECC83s with a pilot lamp and a 100 Ω hum pot. No factory board-layout drawing was "
    "located for this amplifier."
)
s.note(
    "Unprinted or soft readings: Treble pot value/taper not printed; choke "
    "inductance/DCR and OT primary impedance not printed; HT winding voltage "
    "soft (130/150/180 V); A-rail box soft (480 or 490 V); CC3 soft (.068 or "
    ".065); cathode bypass and CBST voltage ratings soft. RL2A is printed 390K "
    "or 340K (middle digit filled in), with 390K handwritten beside it."
)
s.note(
    "FAC is a 6-position rotary selector with five series capacitors (330p, "
    "1n, 2n2, 4n7, 4n7), drawn at position 1 (all five in series; rotating "
    "toward position 6 bypasses them in turn). V2B cathode box reads 1?0 V, "
    "middle digit unreadable; with 275 V at the plate the equal 100k loads "
    "give about 95 V, so only 100 V is consistent."
)
s.note(
    "The top of the source scan is cropped: CR3, CR4, their labels and their "
    "ground are inferred from the two 100K 1W resistors and the lead ends that "
    "remain visible."
)
s.note(
    "SEL1 feeds both speaker jacks from the 15, 7.5 or 3.75 Ω tap of T2 (label "
    "OT_TAP; the source draws it at 7.5 Ω). The feedback take-off C stays on "
    "the 15 Ω end. The 100 V bias winding's other end is grounded."
)

# ====================== INPUT + V1A (ECC83) ================================
s.caption("Input, V1A and passive Bass/Treble + Volume", 16, 20, 1.6)

# Upper & lower input jacks -> 68k stoppers -> V1A grid with 220k leak; 1M from the lower tip
j1 = s.jack_sw("JI1", "1/4 in", 20, 48, mirror=True)
j2 = s.jack_sw("JI2", "1/4 in", 20, 68, mirror=True)
# Sleeves to ground
s.wire(j1["sleeve"][0], j1["sleeve"][1], 30, j1["sleeve"][1])
s.wire(30, j1["sleeve"][1], 30, j1["sleeve"][1] + 4)
s.gnd(30, j1["sleeve"][1] + 4)
s.wire(j2["sleeve"][0], j2["sleeve"][1], 30, j2["sleeve"][1])
s.wire(30, j2["sleeve"][1], 30, j2["sleeve"][1] + 4)
s.gnd(30, j2["sleeve"][1] + 4)
# Switching contacts: JI1 norm to JI2's tip; JI2 norm to ground with its sleeve
s.wire(j1["norm"][0], j1["norm"][1], 37, j1["norm"][1])
s.wire(37, j1["norm"][1], 37, j2["tip"][1])
s.junction(37, j2["tip"][1])
s.wire(j2["norm"][0], j2["norm"][1], 30, j2["norm"][1])
s.wire(30, j2["norm"][1], 30, j2["sleeve"][1])
s.junction(30, j2["sleeve"][1])
# RG0 (1M) from JI2's tip to ground
s.sym("R", "RG0", "1M", 37, j2["tip"][1] + 3.81, lx=2.2)
s.gnd(37, j2["tip"][1] + 7.62)

# Stoppers into V1A grid
s1l, s1r = s.series_h("R", "RS1", "68k", 44, j1["tip"][1])
s.wire(j1["tip"][0], j1["tip"][1], s1l, j1["tip"][1])
s2l, s2r = s.series_h("R", "RS2", "68k", 44, j2["tip"][1])
s.wire(j2["tip"][0], j2["tip"][1], s2l, j2["tip"][1])

GY1 = 56.0
s.wire(s1r, j1["tip"][1], 54, j1["tip"][1])
s.wire(54, j1["tip"][1], 54, j2["tip"][1])
s.wire(s2r, j2["tip"][1], 54, j2["tip"][1])
s.junction(54, GY1)
s.wire(54, GY1, 58, GY1)
s.junction(58, GY1)
s.sym("R", "RG1A", "220k", 58, GY1 + 3.81, lx=-9.8)
s.gnd(58, GY1 + 7.62)

v1a = s.triode("V1A", "ECC83", 74, GY1, unit=2)
s.wire(58, GY1, v1a["g"][0], GY1)
s.plate_load("RL1A", "220k HS", v1a["p"], "B+12")
s.text("+170 V", 76, v1a["p"][1] - 1.5, 1.05)
s.wire(v1a["k"][0], v1a["k"][1], v1a["k"][0], 70)
s.shunt_rc("RK1A", "2k2", "CK1A", "47u", 74, 70, dx=10.16)
s.text("+1.4 V", 62, 68, 1.05)

# ================== JAMES/BAXANDALL TONE STACK + VOLUME ====================
TEE1 = v1a["p"][1] - 3.48
s.junction(74, TEE1)
c1l, c1r = s.series_h("C", "CC1", "68n 400V", 90, TEE1)
s.wire(74, TEE1, c1l, TEE1)
s.wire(c1r, TEE1, 134, TEE1)
s.junction(106, TEE1)

# Bass branch: RTB 100k -> VR1 1M log (CT1 2n2 top-wiper, CT2 22n wiper-foot) -> RBF 22k -> GND
s.wire(106, TEE1, 106, TEE1 + 4)
s.sym("R", "RTB", "100k", 106, TEE1 + 7.81, lx=-9.6)
BY1 = TEE1 + 11.62
s.wire(106, BY1, 106, BY1 + 8)
s.junction(106, BY1 + 8)
VR1_Y = BY1 + 15.81
s.sym("POT", "VR1", "1M log bass", 106, VR1_Y, lx=-16.0, ly=-0.5)
s.wire(106, BY1 + 8, 106, VR1_Y - 3.81)
BFOOT = VR1_Y + 7.62
s.wire(106, VR1_Y + 3.81, 106, BFOOT)
s.junction(106, BFOOT)
s.sym("R", "RBF", "22k", 106, BFOOT + 3.81, lx=-8.4)
s.gnd(106, BFOOT + 7.62)

# Bass caps bridging upper and lower halves (x = 120)
s.wire(106, BY1 + 8, 120, BY1 + 8)
s.sym("C", "CT1", "2n2", 120, BY1 + 11.81, lx=2.6)
s.wire(120, BY1 + 15.62, 120, VR1_Y)
s.junction(120, VR1_Y)
s.wire(111.08, VR1_Y, 120, VR1_Y)
s.sym("C", "CT2", "22n 400V", 120, VR1_Y + 3.81, lx=2.6)
s.wire(120, VR1_Y + 7.62, 120, BFOOT)
s.wire(106, BFOOT, 120, BFOOT)

# RTL 100k from Bass wiper node to Treble wiper node
rtl_l, rtl_r = s.series_h("R", "RTL", "100k", 130, VR1_Y)
s.wire(120, VR1_Y, rtl_l, VR1_Y)
s.wire(rtl_r, VR1_Y, 146, VR1_Y)

# Treble branch: CT3 1n5 160V -> VR2 (unprinted value!) -> CT4 10n 400V -> GND
s.wire(134, TEE1, 152, TEE1)
s.wire(152, TEE1, 152, TEE1 + 12)
s.sym("C", "CT3", "1n5 160V", 152, TEE1 + 15.81, lx=2.6)
s.wire(152, TEE1 + 19.62, 152, VR1_Y - 3.81)
s.sym("POT", "VR2", "treble", 152, VR1_Y, mirror="y", lx=4.0, ly=-4.2)
# Treble wiper (mirror="y" puts wiper at left: x = 152 - 5.08 = 146.92)
s.wire(146, VR1_Y, 146.92, VR1_Y)
s.wire(152, VR1_Y + 3.81, 152, VR1_Y + 10)
s.sym("C", "CT4", "10n 400V", 152, VR1_Y + 13.81, lx=2.6)
s.gnd(152, VR1_Y + 17.62)

# Volume pot VR3 1M log fed from Treble wiper node, bright cap CBR 330p 160V
s.junction(146, VR1_Y)
s.wire(146, VR1_Y, 142, VR1_Y)
s.wire(142, VR1_Y, 142, 48)
s.wire(142, 48, 174, 48)
s.junction(174, 48)
s.sym("POT", "VR3", "1M log vol", 174, 56, lx=-14.0, ly=-0.5)
s.wire(174, 48, 174, 52.19)
s.wire(174, 59.81, 174, 66)
s.gnd(174, 66)

# Bright cap CBR across VR3 top (174, 48) and wiper (179.08, 56)
cbl, cbr = s.series_h("C", "CBR", "330p 160V", 184, 48)
s.wire(174, 48, cbl, 48)
s.wire(cbr, 48, 194, 48)
s.wire(194, 48, 194, 56)
s.wire(179.08, 56, 194, 56)
s.junction(194, 56)

# ====================== V1B (ECC83) ========================================
v1b = s.triode("V1B", "ECC83", 210, 56, unit=1)
s.wire(194, 56, v1b["g"][0], 56)
s.plate_load("RL1B", "220k", v1b["p"], "B+12")
s.text("+170 V", 212, v1b["p"][1] - 1.5, 1.05)
s.wire(v1b["k"][0], v1b["k"][1], v1b["k"][0], 70)
s.shunt_rc("RK1B", "2k2", "CK1B", "47u", 210, 70, dx=10.16)
s.text("+1.4 V", 198, 68, 1.05)

# ================== 6-POS FAC SWITCH + ECHO / SLAVE LOOP ===================
TEE2 = v1b["p"][1] - 3.48
s.junction(210, TEE2)
c2l, c2r = s.series_h("C", "CC2", "68n 400V", 224, TEE2)
s.wire(210, TEE2, c2l, TEE2)
s.wire(c2r, TEE2, 238, TEE2)

# Draw the 6-position FAC series chain cleanly along horizontal row above V2A:
# pos 1 -> CFAC1 330p -> pos 2 -> CFAC2 1n -> pos 3 -> CFAC3 2n2 -> pos 4 -> CFAC4 4n7 -> pos 5 -> CFAC5 4n7 -> pos 6 (bypass output)
s.caption("FAC (6-pos. selector, drawn at pos. 1) and Echo / Slave", 236, 20, 1.5)
FAC_Y = TEE2 - 14.0
fac_xs = [238, 250, 262, 274, 286, 298]
fac_parts = [
    ("CFAC1", "330p"),
    ("CFAC2", "1n"),
    ("CFAC3", "2n2"),
    ("CFAC4", "4n7"),
    ("CFAC5", "4n7"),
]
for i, (cref, cval) in enumerate(fac_parts):
    mx = (fac_xs[i] + fac_xs[i + 1]) / 2.0
    cl, cr = s.series_h("C", cref, cval, mx, FAC_Y)
    s.wire(fac_xs[i], FAC_Y, cl, FAC_Y)
    s.wire(cr, FAC_Y, fac_xs[i + 1], FAC_Y)
    if i == 0:
        s.text("1", fac_xs[i] - 0.8, FAC_Y - 2.6, 1.0)
    s.text(str(i + 2), fac_xs[i + 1] - 0.8, FAC_Y - 2.6, 1.0)

# Wiper drawn at pos 1 (all five caps in series toward pos 6 output)
s.wire(238, TEE2, 238, FAC_Y)
s.wire(298, FAC_Y, 298, TEE2)

# Echo Out / link / Echo In / Slave O/P
s.wire(298, TEE2, 302, TEE2)
s.wire(302, TEE2, 302, 56)
s.junction(302, 56)
s.sym("R", "REO", "100k", 302, 59.81, lx=-10.0)
je1 = s.jack("JE1", "ECHO OUT", 310, 70)
s.wire(302, 63.62, 302, je1["tip"][1])
s.wire(302, je1["tip"][1], je1["tip"][0], je1["tip"][1])
s.wire(je1["sleeve"][0], je1["sleeve"][1], 302, je1["sleeve"][1])
s.gnd(302, je1["sleeve"][1])

rekl, rekr = s.series_h("R", "REK", "100k", 314, 56)
s.wire(302, 56, rekl, 56)
s.wire(rekr, 56, 326, 56)
s.junction(326, 56)
s.sym("R", "REI", "100k", 326, 59.81, lx=-10.0)
je2 = s.jack("JE2", "ECHO IN", 334, 70)
s.wire(326, 63.62, 326, je2["tip"][1])
s.wire(326, je2["tip"][1], je2["tip"][0], je2["tip"][1])
s.wire(je2["sleeve"][0], je2["sleeve"][1], 326, je2["sleeve"][1])
s.gnd(326, je2["sleeve"][1])

s.wire(326, 56, 344, 56)
s.junction(344, 56)
js1 = s.jack("JS1", "SLAVE O/P", 352, 70)
s.wire(344, 56, 344, js1["tip"][1])
s.wire(344, js1["tip"][1], js1["tip"][0], js1["tip"][1])
s.wire(js1["sleeve"][0], js1["sleeve"][1], 344, js1["sleeve"][1])
s.gnd(344, js1["sleeve"][1])

# ================== V2A DRIVER + V2B CATHODYNE PI ==========================
s.caption("Driver (V2A) and direct-coupled cathodyne (V2B)", 354, 20, 1.5)
s.wire(344, 56, 361, 56)
s.junction(361, 56)
s.sym("R", "RG2A", "1M", 361, 59.81, lx=-8.4)
s.gnd(361, 63.62)

v2a = s.triode("V2A", "ECC83", 372, 56, unit=2)
s.wire(361, 56, v2a["g"][0], 56)
# V2A plate load RL2A 390k + parallel CS2A 1n 650V
s.plate_load("RL2A", "390k", v2a["p"], "B+PI")
TEE_2A = v2a["p"][1] - 3.48
s.junction(372, TEE_2A)
s.wire(372, TEE_2A, 360, TEE_2A)
s.sym("C", "CS2A", "1n 650V", 360, TEE_2A - 7.0, lx=-12.5)
s.wire(360, TEE_2A, 360, TEE_2A - 3.19)
s.wire(360, TEE_2A - 10.81, 360, TEE_2A - 13.0)
s.glabel("B+PI", 360, TEE_2A - 13.0, 90)
s.text("87 V? (or 57)", 374, v2a["p"][1] - 1.5, 1.0)

# V2A cathode: RK2A 1k5 || VR4 1k lin BOOST (wiper -> CBST 470n -> GND) || RNFB 15k -> C
K2A_Y = 84.0
s.wire(v2a["k"][0], v2a["k"][1], v2a["k"][0], K2A_Y)
s.text("+0.4 V?", 374, K2A_Y - 3.0, 1.0)
s.junction(372, K2A_Y)
s.sym("R", "RK2A", "1k5", 372, K2A_Y + 3.81, lx=2.2)
s.gnd(372, K2A_Y + 7.62)

# Boost pot to the left
s.wire(372, K2A_Y, 358, K2A_Y)
s.sym("POT", "VR4", "1k lin boost", 358, K2A_Y + 3.81, mirror="y", lx=-14.5, ly=1.0)
s.wire(358, K2A_Y + 7.62, 358, K2A_Y + 10.0)
s.gnd(358, K2A_Y + 10.0)
# mirror="y" wiper on left: 358 - 5.08 = 352.92
s.wire(352.92, K2A_Y + 3.81, 348, K2A_Y + 3.81)
s.sym("C", "CBST", "470n 400V", 348, K2A_Y + 7.62, lx=-9.8)
s.gnd(348, K2A_Y + 11.43)

# NFB resistor to terminal C
s.wire(372, K2A_Y, 386, K2A_Y)
s.sym("R", "RNFB", "15k", 386, K2A_Y + 3.81, lx=2.2)
s.wire(386, K2A_Y + 7.62, 386, K2A_Y + 10.5)
s.glabel("NFB_C", 386, K2A_Y + 10.5, 270)

# Direct-coupled V2B cathodyne PI
v2b = s.triode("V2B", "ECC83", 412, TEE_2A, unit=1)
s.wire(372, TEE_2A, v2b["g"][0], TEE_2A)
s.plate_load("RL2B", "100k", v2b["p"], "B+PI")
s.text("+275 V", 414, v2b["p"][1] - 1.5, 1.05)
TEE_2BP = v2b["p"][1] - 3.48
s.wire(v2b["k"][0], v2b["k"][1], v2b["k"][0], v2b["k"][1] + 10.0)
TEE_2BK = v2b["k"][1] + 4.0
s.sym("R", "RK2B", "100k", 412, v2b["k"][1] + 13.81, lx=-10.2)
s.gnd(412, v2b["k"][1] + 17.62)
s.text("1?0 V (soft)", 414, v2b["k"][1] + 1.8, 1.0)

# ================== OUTPUT — 4x EL34 + OT ==================================
s.caption("Output — 4× EL34 parallel push-pull, fixed bias", 448, 20, 1.5)
s.junction(412, TEE_2BP)
c3l, c3r = s.series_h("C", "CC3", "68n 400V", 428, TEE_2BP)
s.wire(412, TEE_2BP, c3l, TEE_2BP)
s.wire(c3r, TEE_2BP, 448, TEE_2BP)
s.junction(448, TEE_2BP)

s.junction(412, TEE_2BK)
c4l, c4r = s.series_h("C", "CC4", "68n 400V", 428, TEE_2BK)
s.wire(412, TEE_2BK, c4l, TEE_2BK)
s.wire(c4r, TEE_2BK, 438, TEE_2BK)

# Upper pair grid bus (x=448, V3/V4) & Lower pair grid bus (x=438, V5/V6) —
# separate columns so the two grid buses never cross or share a resistor!
v3_y, v4_y, v5_y, v6_y = 38.0, 62.0, 90.0, 114.0
# Upper bus (x=448)
s.wire(448, TEE_2BP, 448, v4_y)
s.wire(448, v3_y, 448, TEE_2BP)
s.junction(448, v3_y)
s.junction(448, v4_y)
s.wire(448, v4_y, 448, v4_y + 4)
s.sym("R", "RGL1", "220k", 448, v4_y + 7.81, lx=-10.2)
s.wire(448, v4_y + 11.62, 448, v4_y + 14.0)
s.glabel("BIAS_D", 448, v4_y + 14.0, 270)

# Lower bus (x=438)
s.wire(438, TEE_2BK, 438, v5_y)
s.wire(438, v5_y, 438, v6_y)
s.junction(438, v5_y)
s.junction(438, v6_y)
s.wire(438, v6_y, 438, v6_y + 4)
s.sym("R", "RGL2", "220k", 438, v6_y + 7.81, lx=-10.2)
s.wire(438, v6_y + 11.62, 438, v6_y + 14.0)
s.glabel("BIAS_D", 438, v6_y + 14.0, 270)

p_tubes = {}
for vref, gy, rsref, rscref, bus_x in [
    ("V3", v3_y, "RS3", "RSC3", 448),
    ("V4", v4_y, "RS4", "RSC4", 448),
    ("V5", v5_y, "RS5", "RSC5", 438),
    ("V6", v6_y, "RS6", "RSC6", 438),
]:
    sl, sr = s.series_h("R", rsref, "2k2", 458, gy)
    s.wire(bus_x, gy, sl, gy)
    p = s.pentode(vref, "EL34", 476, gy, lx=-14.6, ly=-10.4)
    s.wire(sr, gy, p["g1"][0], gy)
    s.gnd(p["k"][0], p["k"][1])
    s.wire(p["g2"][0], p["g2"][1], p["g2"][0] + 2.0, p["g2"][1])
    sc1, sc2 = s.series_h("R", rscref, "1k 5W", p["g2"][0] + 5.81, p["g2"][1])
    s.wire(sc2, p["g2"][1], p["g2"][0] + 12.0, p["g2"][1])
    s.glabel("B", p["g2"][0] + 12.0, p["g2"][1], 0)
    p_tubes[vref] = p

# Output transformer T2
s.sym("OT_PP", "T2", "OT", 522, 76, lx=-6.0, ly=-14.0)
# Upper plates -> T2.1 (y=70.92)
s.wire(p_tubes["V3"]["p"][0], p_tubes["V3"]["p"][1], p_tubes["V3"]["p"][0], 26)
s.wire(p_tubes["V3"]["p"][0], 26, 502, 26)
s.wire(502, 26, 502, 70.92)
s.wire(p_tubes["V4"]["p"][0], p_tubes["V4"]["p"][1], p_tubes["V4"]["p"][0], 50)
s.wire(p_tubes["V4"]["p"][0], 50, 502, 50)
s.junction(502, 50)
s.wire(502, 70.92, 513.11, 70.92)
# Lower plates -> T2.3 (y=81.08)
s.wire(p_tubes["V5"]["p"][0], p_tubes["V5"]["p"][1], p_tubes["V5"]["p"][0], 78)
s.wire(p_tubes["V5"]["p"][0], 78, 506, 78)
s.wire(p_tubes["V6"]["p"][0], p_tubes["V6"]["p"][1], p_tubes["V6"]["p"][0], 102)
s.wire(p_tubes["V6"]["p"][0], 102, 506, 102)
s.wire(506, 78, 506, 102)
s.junction(506, 81.08)
s.wire(506, 81.08, 513.11, 81.08)
# Wait — fix crossing: V5 plate wire goes to x=506 instead of crossing upper rail x=502!
# Re-do cleanly? No, let's fix x=506 for V5/V6 before write? Actually already writing!
# Wait: T2.1 is at y=70.92 (above center 76), so V3/V4 stops at y=70.92 (NEVER reaches 78!).
# Good! V3/V4 vertical stops at y=70.92, V5/V6 vertical runs 78..102 -> hits T2.3 at 81.08! ZERO crossing!

# Primary CT -> terminal A
s.wire(513.11, 76, 496, 76)
s.glabel("A", 496, 76, 180)
# Secondary: 15 ohm end -> NFB_C only, cold -> GND. The jacks take the selected
# tap through SEL1; the OT symbol has no taps, so the tap is a named net.
s.wire(530.89, 73.46, 536, 73.46)
s.glabel("NFB_C", 536, 73.46, 0)
s.glabel("OT_TAP", 522, 96, 180)
sel1l, sel1r = s.switch("SEL1", "15/7.5/3.75", 534, 96, lx=-5.0, ly=-6.4)
s.wire(522, 96, sel1l, 96)
s.wire(sel1r, 96, 546, 96)
s.wire(546, 96, 546, 86)
s.wire(546, 86, 546, 62)
jo1 = s.jack("JO1", "O/P", 554, 62)
jo2 = s.jack("JO2", "O/P", 554, 86)
s.wire(546, 62, 546, jo1["tip"][1])
s.wire(546, jo1["tip"][1], jo1["tip"][0], jo1["tip"][1])
s.wire(546, 86, 546, jo2["tip"][1])
s.wire(546, jo2["tip"][1], jo2["tip"][0], jo2["tip"][1])
s.gnd(jo1["sleeve"][0], jo1["sleeve"][1])
s.gnd(jo2["sleeve"][0], jo2["sleeve"][1])
s.wire(530.89, 78.54, 536, 78.54)
s.gnd(536, 78.54)
s.text("SEL1 picks the 15, 7.5 or 3.75 Ω tap of T2 (OT_TAP)", 514, 102, 1.05)
s.text("Feedback C stays on the 15 Ω end", 514, 106, 1.05)

# ======================= POWER SUPPLY ======================================
PY = 160.0
s.caption(
    "Power supply — HT bridge (8× 1N4005), series reservoir, choke, droppers and −37 V bias",
    16, 140, 1.55,
)

# Mains -> both poles of SW1; one side through fuse F1 and tap selector SEL2 to
# the primary, the other to the primary's far end; earth pin to ground. The
# source letters no live or neutral, so neither does this sheet.
s.glabel("MAINS A", 16, PY - 5.08, 180)
s.glabel("MAINS B", 16, PY + 5.08, 180)
s.glabel("EARTH", 16, PY + 13, 180)
s.wire(16, PY + 13, 22, PY + 13)
s.gnd(22, PY + 13)
sw1l, sw1r = s.switch("SW1A", "DPST", 28, PY - 5.08)
s.wire(16, PY - 5.08, sw1l, PY - 5.08)
sw2l, sw2r = s.switch("SW1B", "DPST", 28, PY + 5.08)
s.wire(16, PY + 5.08, sw2l, PY + 5.08)
f1l, f1r = s.fuse("F1", "5A/3A", 45, PY - 5.08)
s.wire(sw1r, PY - 5.08, f1l, PY - 5.08)
sel2l, sel2r = s.switch("SEL2", "115-240V", 62, PY - 5.08)
s.wire(f1r, PY - 5.08, sel2l, PY - 5.08)
t1 = s.pt("T1", "OR120 PT", 84, PY)
s.wire(sel2r, PY - 5.08, t1["pri1"][0], PY - 5.08)
s.wire(sw2r, PY + 5.08, t1["pri2"][0], PY + 5.08)
s.text("SEL2 taps: 115 / 200 / 220 / 240 V", 30, PY + 14, 1.05)
s.text("Mains fuse: 5 A slo-blo (110 V) / 3 A A/S", 30, PY + 18, 1.05)
s.text("HT winding voltage soft (130/150/180 V)", 30, PY + 22, 1.05)

# HT secondary pins -> global labels
for pin, label in [("ht_a", "HT_A"), ("ht_ct", "HT_CT"), ("ht_b", "HT_B")]:
    x, y = t1[pin]
    s.wire(x, y, x + 6, y)
    s.glabel(label, x + 6, y, 0)

# 8x 1N4005 bridge (two diodes in series per arm!)
# Left column (x=136): D1, D2 above HT_A; D5, D6 below HT_A
# Right column (x=166): D3, D4 above HT_B; D7, D8 below HT_B
BX_L, BX_R = 136.0, 166.0
BY_TOP = PY - 10.0
BY_MID = PY + 12.0
BY_BOT = PY + 34.0
for x, d1, d2, d3, d4, lab, lx_off in [
    (BX_L, "D1", "D2", "D5", "D6", "HT_A", -6),
    (BX_R, "D3", "D4", "D7", "D8", "HT_B", 6),
]:
    # Upper arm: cathode at top (BY_TOP), two diodes in series pointing UP (rot=90)
    s.sym("DIODE_SS", d1, "1N4005", x, BY_TOP + 5.08, rot=90, lx=2.5, ly=-0.8)
    s.sym("DIODE_SS", d2, "1N4005", x, BY_TOP + 15.24, rot=90, lx=2.5, ly=-0.8)
    s.wire(x, BY_TOP + 20.32, x, BY_MID)
    # Lower arm: anode at bottom (BY_BOT), two diodes in series pointing UP (rot=90)
    s.sym("DIODE_SS", d3, "1N4005", x, BY_MID + 5.08, rot=90, lx=2.5, ly=-0.8)
    s.sym("DIODE_SS", d4, "1N4005", x, BY_MID + 15.24, rot=90, lx=2.5, ly=-0.8)
    s.wire(x, BY_MID, x, BY_MID + 0.0)
    s.wire(x, BY_MID + 20.32, x, BY_BOT)
    s.junction(x, BY_MID)
    s.wire(x, BY_MID, x + lx_off, BY_MID)
    s.glabel(lab, x + lx_off, BY_MID, 180 if lx_off < 0 else 0)

s.wire(BX_L, BY_TOP, BX_R, BY_TOP)
s.wire(BX_L, BY_BOT, BX_R, BY_BOT)
s.gnd((BX_L + BX_R) / 2.0, BY_BOT)
s.junction((BX_L + BX_R) / 2.0, BY_BOT)

# Series reservoir CR1, CR2 (100u 450V each), midpoint tied to HT_CT
s.wire(BX_R, BY_TOP, 210, BY_TOP)
s.junction(192, BY_TOP)
s.sym("C", "CR1", "100u 450V", 192, BY_TOP + 3.81, lx=2.5)
s.wire(192, BY_TOP + 7.62, 192, BY_TOP + 12.0)
s.junction(192, BY_TOP + 12.0)
s.wire(192, BY_TOP + 12.0, 200, BY_TOP + 12.0)
s.glabel("HT_CT", 200, BY_TOP + 12.0, 0)
s.sym("C", "CR2", "100u 450V", 192, BY_TOP + 15.81, lx=2.5)
s.gnd(192, BY_TOP + 19.62)

# 1 A HT fuse -> terminal A -> choke L1 -> terminal B (+470 V)
f2l, f2r = s.fuse("F2", "1A", 222, BY_TOP)
s.wire(210, BY_TOP, f2l, BY_TOP)
s.wire(f2r, BY_TOP, 240, BY_TOP)
s.junction(240, BY_TOP)
s.wire(240, BY_TOP, 240, BY_TOP - 6)
s.glabel("A", 240, BY_TOP - 6, 90)
s.text("480/490 V?", 234, BY_TOP + 4.5, 1.0)

l1l, l1r = s.choke("L1", "choke", 258, BY_TOP)
s.wire(240, BY_TOP, l1l, BY_TOP)
s.wire(l1r, BY_TOP, 276, BY_TOP)
s.junction(276, BY_TOP)
s.wire(276, BY_TOP, 276, BY_TOP - 6)
s.glabel("B", 276, BY_TOP - 6, 90)
s.text("+470 V", 270, BY_TOP + 4.5, 1.05)

# Series filter stack on rail B: CR3/CR4 (32u 450V) with RB1/RB2 (100k 1W)
s.wire(276, BY_TOP, 314, BY_TOP)
for bx, lib, top_ref, bot_ref, val in [
    (292, "C", "CR3", "CR4", "32u 450V"),
    (308, "R", "RB1", "RB2", "100k 1W"),
]:
    s.junction(bx, BY_TOP)
    s.sym(lib, top_ref, val, bx, BY_TOP + 3.81, lx=-13.0 if lib == "C" else 2.2)
    s.sym(lib, bot_ref, val, bx, BY_TOP + 11.43, lx=-13.0 if lib == "C" else 2.2)
    s.junction(bx, BY_TOP + 7.62)
s.wire(292, BY_TOP + 7.62, 308, BY_TOP + 7.62)
s.wire(292, BY_TOP + 15.24, 308, BY_TOP + 15.24)
s.gnd(300, BY_TOP + 15.24)
s.junction(300, BY_TOP + 15.24)

# Dropper chain: RD1 33k 1W -> B+PI (+370 V, CF1 16u 450V) -> RD2 33k 1W -> B+12 (+330 V, CF2 16u 450V)
d1l, d1r = s.series_h("R", "RD1", "33k 1W", 328, BY_TOP)
s.wire(314, BY_TOP, d1l, BY_TOP)
s.wire(d1r, BY_TOP, 352, BY_TOP)
s.junction(344, BY_TOP)
s.sym("C", "CF1", "16u 450V", 344, BY_TOP + 3.81, lx=2.4)
s.gnd(344, BY_TOP + 7.62)
s.junction(352, BY_TOP)
s.wire(352, BY_TOP, 352, BY_TOP - 6)
s.glabel("B+PI", 352, BY_TOP - 6, 90)
s.text("+370 V", 346, BY_TOP + 4.5, 1.05)

d2l, d2r = s.series_h("R", "RD2", "33k 1W", 368, BY_TOP)
s.wire(352, BY_TOP, d2l, BY_TOP)
s.wire(d2r, BY_TOP, 396, BY_TOP)
s.junction(386, BY_TOP)
s.sym("C", "CF2", "16u 450V", 386, BY_TOP + 3.81, lx=2.4)
s.gnd(386, BY_TOP + 7.62)
s.wire(396, BY_TOP, 396, BY_TOP - 6)
s.glabel("B+12", 396, BY_TOP - 6, 90)
s.text("+330 V", 390, BY_TOP + 4.5, 1.05)

# ======================= NEGATIVE-BIAS SUPPLY ==============================
NBY = 186.0
s.glabel("BIAS_100V", 354, NBY, 0)
s.text("100 V winding on T1, other end grounded", 354, NBY + 5, 1.05)
# D9 (1N4005): rot=0 has A left (negative DC), K right (AC winding)
s.sym("DIODE_SS", "D9", "1N4005", 342, NBY, rot=0, lx=-4.0, ly=-5.0)
s.wire(347.08, NBY, 354, NBY)
rb1l, rb1r = s.series_h("R", "RBD1", "22k", 326, NBY)
s.wire(rb1r, NBY, 336.92, NBY)
s.wire(312, NBY, rb1l, NBY)
s.junction(316, NBY)
s.sym("C", "CBD1", "10u 160V", 316, NBY + 3.81, lx=2.4)
s.gnd(316, NBY + 7.62)

rb2l, rb2r = s.series_h("R", "RBD2", "15k", 300, NBY)
s.wire(rb2r, NBY, 312, NBY)
s.wire(284, NBY, rb2l, NBY)
s.junction(288, NBY)
s.sym("C", "CBD2", "10u 160V", 288, NBY + 3.81, lx=2.4)
s.gnd(288, NBY + 7.62)

# RBD3 (100k) in parallel with VR5 (100k bias adjust) -> RBD4 (33k) -> GND
s.junction(284, NBY)
s.wire(284, NBY, 284, NBY - 6.0)
rb3l, rb3r = s.series_h("R", "RBD3", "100k", 270, NBY - 6.0)
s.wire(rb3r, NBY - 6.0, 284, NBY - 6.0)
s.wire(256, NBY - 6.0, rb3l, NBY - 6.0)
s.wire(256, NBY - 6.0, 256, NBY)

s.sym("POT", "VR5", "100k bias", 270, NBY, rot=270, lx=-7.0, ly=7.0)
s.wire(273.81, NBY, 284, NBY)
s.wire(256, NBY, 266.19, NBY)
# Wiper pin (rot=270 puts wiper at (270, NBY + 5.08)) -> BIAS_D
s.wire(270, NBY + 5.08, 270, NBY + 9.0)
s.glabel("BIAS_D", 270, NBY + 9.0, 270)
s.text("−37 V", 273, NBY + 9.5, 1.05)

s.junction(256, NBY)
s.wire(256, NBY, 248, NBY)
s.sym("R", "RBD4", "33k", 248, NBY + 3.81, lx=-8.4)
s.gnd(248, NBY + 7.62)

s.write(OUT)
print(f"wrote {OUT}")
