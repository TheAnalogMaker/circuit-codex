#!/usr/bin/env python3
"""Generate amps/ga40/schematic.kicad_sch from the stage-template library.

Values per the Gibson factory drawing whose title block reads "GA-40" and whose
lower left carries the "Les Paul" signature — see amps/ga40/meta.yaml. The sheet
reads: channel 1's 5879 pentode at the top left, channel 2's below it with its
five-capacitor ladder; the 6SQ7 tremolo oscillator under that; the paraphase
phase inverter and the amplifier's single tone control in the middle; the
cathode-biased 6V6GT pair and the output transformer on the right; and the
mains side and power supply along the bottom.

Redrawn from circuit facts — never a trace of a factory drawing.

RAILS. The drawing's own VOLTAGE TABLE prints three E(B+) figures and this sheet
letters its rails by them: BP310 is the post-choke node that is also the
output-transformer centre tap and both 6V6GT screens; BP280 the inverter rail,
one 10 kΩ dropper below it; BP265 the channel-preamp rail, another 10 kΩ below
that.

CONTROL DIRECTIONS. The drawing prints no lug numbers and no rotation. Pin 1 of
the pot symbol is the clockwise end, and each control is drawn to do the natural
thing clockwise: louder, brighter, faster, deeper. The voltage table settles
which end of Depth is which: "depth min" with +130 V on the 6SQ7 plate needs the
whole track in circuit.

The rectifier and heater windings are not drawn; a note under the sheet says the
heater winding's centre tap goes to the 6V6GT cathodes.

The drawing letters NO reference designators, on the bottles or the passives, so
the designators here are this corpus's own (functional: RL plate load, RS screen
dropper, CK cathode bypass). See bom.yaml.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = Path(__file__).resolve().parent.parent / "amps" / "ga40" / "schematic.kicad_sch"
s = Sch()

XFMR = "Gibson (no number printed)"

# ============================ NOTES BAND =============================
s.note("Supply nodes, lettered from the factory chart's own E(B+) column: BP310 is "
       "the post-choke node, with the output-transformer centre tap and both 6V6GT "
       "screens on it (this circuit has no screen resistors at all); BP280 feeds the "
       "inverter and the tremolo oscillator, one 10 kΩ dropper below it; BP265 "
       "feeds both 5879s, one more 10 kΩ below that.")
s.note("Channel 2's 5879 and the 6SQ7 share one cathode resistor, RK2. That is how the "
       "tremolo works: the oscillator's current moves the 5879's bias. A second path "
       "runs from the 6SQ7 plate to the 5879 plate through 510 kΩ, 0.01 µF to ground "
       "and 510 kΩ. The screen is not modulated directly.")
s.note("The remote control is drawn at rest, open. Open, the first section of the "
       "oscillator's network has no path to ground and the tremolo stops. The factory "
       "drawing shows only a dashed box with one contact in it, and no connector.")
s.note("The factory drawing prints no lug numbers and no direction of turn. Each control "
       "here has its clockwise end at pin 1 of the symbol: louder, brighter, faster, "
       "deeper. The factory's own voltage table fixes which end of Depth is minimum; the "
       "direction of turn is this site's reading.")
s.note("The 6SQ7 also contains two diode plates (pins 4 and 5). The factory drawing does "
       "not show them, so what they connect to is not known.")
s.note("Not drawn: the 5 V rectifier winding, the grounded shield of the power "
       "transformer, and the 6.3 V winding, whose centre tap goes to the 6V6GT "
       "cathodes (KOUT) and not to ground. Do not build the mains side as the factory "
       "drew it; it predates grounded three-wire practice.")
s.note("The factory drawing letters no reference designators, on the bottles or the "
       "passives, so the designators on this sheet are this site's own, functional "
       "ones: RL a plate load, RS a screen dropper, CK a cathode bypass, RD a supply "
       "dropper.")


def input_pair(y, first, second, names, r1, r2, leak, gx):
    """Two switched jacks. The first jack's contact rests on ground; the second's
    rests on the first jack's tip. Each tip has its own 51 k to the grid, and the
    one 1 M leak hangs on the first jack's tip."""
    ja = s.jack_sw(first, names[0], 14, y - 6.46, mirror=True, lx=-8.5, ly=-7.0)
    jb = s.jack_sw(second, names[1], 14, y + 11.54, mirror=True, lx=-8.5, ly=-7.0)
    for j in (ja, jb):
        sx, sy = j["sleeve"]
        s.wire(sx, sy, 22, sy)
        s.wire(22, sy, 22, sy + 2.0)
        s.gnd(22, sy + 2.0)
    nx, ny = ja["norm"]
    s.wire(nx, ny, 22, ny)
    s.wire(22, ny, 22, ja["sleeve"][1])
    s.junction(22, ja["sleeve"][1])
    ya, yb = ja["tip"][1], jb["tip"][1]
    s.wire(ja["tip"][0], ya, 27, ya)
    s.wire(27, ya, 34, ya)
    s.junction(27, ya)
    s.junction(34, ya)
    s.sym("R", leak, "1M", 34, ya + 3.81, lx=2.4, ly=0.0)
    s.gnd(34, ya + 7.62)
    nx, ny = jb["norm"]
    s.wire(27, ya, 27, ny)
    s.wire(nx, ny, 27, ny)
    l, r = s.series_h("R", r1, "51k", 44, ya)
    s.wire(34, ya, l, ya)
    s.wire(r, ya, 54, ya)
    l, r = s.series_h("R", r2, "51k", 44, yb)
    s.wire(jb["tip"][0], yb, l, yb)
    s.wire(r, yb, 54, yb)
    s.wire(54, ya, 54, yb)
    s.junction(54, y)
    s.wire(54, y, gx, y)


# ============================ CHANNEL 1 ==============================
s.caption("Channel 1 — a 5879 pentode on a 100 kΩ load with its screen fed "
          "through 750 kΩ, both off the +265 V rail", 14, 20, 1.6)
v1 = s.pentode("V1", "5879", 86, 52)
input_pair(52, "J1", "J2", ("Ch 1 in 1", "Ch 1 in 2"), "RIN1", "RIN2", "RG1", v1["g1"][0])
# plate: 100 kΩ up to the preamp rail, with the tee the coupler leaves from
TEE1 = 40.0
s.wire(86, v1["p"][1], 86, TEE1)
s.junction(86, TEE1)
s.sym("R", "RL1", "100k", 86, TEE1 - 3.81)
s.wire(86, TEE1 - 7.62, 86, 29)
s.glabel("BP265", 86, 29, 90)
# screen: 750 kΩ dropper off the same rail, bypassed to ground by 0.05 µF
SGY = v1["g2"][1]
l, r = s.series_h("R", "RS1", "750k", 112, SGY)
s.wire(v1["g2"][0], SGY, l, SGY)
# The rail label hangs DOWN at x=120, short of the coupler's run at x=124: the
# coupler's vertical passes this row, and a lead ending on it would tie the
# volume wiper to the +265 V rail.
s.wire(r, SGY, 120, SGY)
s.glabel("BP265", 120, SGY, 270)
s.junction(100, SGY)
s.sym("C", "CS1", ".05u", 100, SGY + 3.81)
s.gnd(100, SGY + 7.62)
# cathode: 3.3 kΩ with a 20 µF can across it
s.wire(86, v1["k"][1], 86, 66)
s.shunt_rc("RK1", "3.3k", "CK1", "20u", 86, 66)

# ---- volume and the mixing resistor into the inverter ---------------
s.caption("Volume and mixer: the coupler drives the WIPER and the signal leaves the "
          "track's top through 470 kΩ, where channel 2's 100 kΩ joins", 110, 20, 1.4)
l, r = s.series_h("C", "CV1", ".01u", 112, TEE1)
s.wire(86, TEE1, l, TEE1)
# The coupler lands on the WIPER, not on a track end — read off the drawing, and
# the same way channel 2's own volume is wired. The track's top end is the output.
s.sym("POT", "VR1", "1M", 134, TEE1, mirror="y", lx=4.6, ly=-1.64)
s.wire(r, TEE1, 134 - 5.08, TEE1)
s.gnd(134, TEE1 + 3.81)
s.text("Volume, channel 1", 139, TEE1 + 5, 1.3)
s.wire(134, TEE1 - 3.81, 134, 32)
s.wire(134, 32, 154, 32)
s.wire(154, 32, 154, 80)
l, r = s.series_h("R", "RM1", "470k", 162, 80)
s.wire(154, 80, l, 80)
s.wire(r, 80, 170, 80)
s.junction(170, 80)
r = 170     # the mixing node: channel 2's 100 kΩ arrives here from below

# ============================ CHANNEL 2 ==============================
s.caption("Channel 2: a starved 5879 on a 510 kΩ load, then a five-capacitor ladder "
          "that cuts bass before the volume", 14, 84, 1.6)
v2 = s.pentode("V2", "5879", 80, 112)
input_pair(112, "J3", "J4", ("Ch 2 in 1", "Ch 2 in 2"), "RIN3", "RIN4", "RG2", v2["g1"][0])
TEE2 = 100.0
s.wire(80, v2["p"][1], 80, TEE2)
s.junction(80, TEE2)
s.sym("R", "RL2", "510k", 80, TEE2 - 3.81)
s.glabel("BP265", 80, TEE2 - 7.62, 90)
s.glabel("V2 PLATE", 72, TEE2, 180)
s.wire(72, TEE2, 80, TEE2)
# screen: 1 M from the +265 V node, 150 k and .25 to ground
SG2X, SG2Y = 100, 118
s.wire(v2["g2"][0], v2["g2"][1], SG2X, v2["g2"][1])
s.wire(SG2X, v2["g2"][1], SG2X, SG2Y)
s.sym("C", "CS2", ".25u", SG2X, SG2Y + 3.81)
s.gnd(SG2X, SG2Y + 7.62)
s.junction(SG2X, SG2Y)
s.wire(SG2X, SG2Y, 112, SG2Y)
s.junction(112, SG2Y)
s.sym("R", "RSG2", "150k", 112, SG2Y + 3.81)
s.gnd(112, SG2Y + 7.62)
l, r2 = s.series_h("R", "RS2", "1M", 126, SG2Y)
s.wire(112, SG2Y, l, SG2Y)
s.wire(r2, SG2Y, 133, SG2Y)
s.glabel("BP265", 133, SG2Y, 0)
# cathode, shared with the 6SQ7
KY2 = 126
s.wire(80, v2["k"][1], 80, KY2)
s.junction(80, KY2)
s.shunt_rc("RK2", "2.2k", "CK2", "20u", 80, KY2)
s.wire(72, KY2, 80, KY2)
s.glabel("V2 CATHODE", 72, KY2, 180)
# the ladder: five .005 in series, 1 M to ground between each pair
prev = 80
for i, cx in enumerate((99, 113, 127, 141, 155), start=1):
    l, right = s.series_h("C", f"CH{i}", ".005u", cx, TEE2)
    s.wire(prev, TEE2, l, TEE2)
    if i < 5:
        nx = cx + 7
        s.wire(right, TEE2, nx, TEE2)
        s.junction(nx, TEE2)
        s.sym("R", f"RH{i}", "1M", nx, TEE2 + 3.81, lx=2.2, ly=0.0)
        s.gnd(nx, TEE2 + 7.62)
        prev = nx
s.sym("POT", "VR2", "1M", 170, TEE2, mirror="y", lx=4.6, ly=-1.64)
s.wire(right, TEE2, 170 - 5.08, TEE2)
s.gnd(170, TEE2 + 3.81)
s.text("Volume, channel 2", 152, TEE2 + 11, 1.3)
s.sym("R", "RM2", "100k", 170, 88)
s.wire(170, TEE2 - 3.81, 170, 91.81)
s.wire(170, 84.19, 170, 80)

# ============================ TREMOLO ================================
s.caption("Tremolo: a 6SQ7 phase-shift oscillator on channel 2's own cathode "
          "resistor", 14, 142, 1.6)
OY, PY = 184, 172
v3 = s.triode("V3", "6SQ7", 104, OY)
s.wire(104, v3["p"][1], 104, PY)
s.junction(104, PY)
s.wire(104, v3["k"][1], 104, 196)
s.glabel("V2 CATHODE", 104, 196, 270)
s.wire(36, PY, 104, PY)
s.wire(36, PY, 36, OY)
prev = 36
for i, cx in enumerate((44, 60, 76), start=1):
    l, right = s.series_h("C", f"CO{i}", ".05u", cx, OY)
    s.wire(prev, OY, l, OY)
    nx = cx + 9
    s.wire(right, OY, nx, OY)
    s.junction(nx, OY)
    prev = nx
s.wire(prev, OY, v3["g"][0], OY)
s.sym("R", "RO1", "47k", 53, OY + 3.81, lx=2.2, ly=0.0)
s.sym("R", "RO2", "240k", 69, OY + 3.81, lx=2.2, ly=0.0)
s.gnd(69, OY + 7.62)
s.sym("R", "RO3", "510k", 85, OY + 3.81, lx=2.2, ly=0.0)
s.gnd(85, OY + 7.62)
# Frequency, a rheostat: pin 1 (clockwise) at the remote-control end, so
# clockwise takes resistance out and the tremolo runs faster.
s.wire(53, OY + 7.62, 53, 199)
s.sym("POT", "VR4", "500k", 58.08, 199, rot=180, lx=3.4, ly=0.4, label_rot=0)
s.text("Frequency", 62, 203, 1.3)
s.wire(58.08, 202.81, 58.08, 209)
l, right = s.switch("SW3", "Remote", 68, 209, lx=-4.0, ly=4.2)
s.wire(58.08, 209, l, 209)
s.wire(right, 209, 78, 209)
s.gnd(78, 209)
# plate feed: 100 k and the Depth rheostat to the +280 V node. Pin 1
# (clockwise) is the supply end: less resistance, more current, deeper.
s.wire(104, PY, 118, PY)
s.junction(118, PY)
l, right = s.series_h("R", "RL3", "100k", 130, PY)
s.wire(118, PY, l, PY)
s.sym("POT", "VR5", "500k", 146, PY, mirror="y", lx=4.6, ly=-1.64)
s.wire(right, PY, 146 - 5.08, PY)
s.wire(146, PY - 3.81, 146, 164)
s.glabel("BP280", 146, 164, 90)
s.text("Depth", 150.6, PY + 4.6, 1.3)
# the second path to channel 2: 510 k, .01 to ground, 510 k to its plate
s.sym("R", "RTF2", "510k", 118, PY - 3.81)
s.wire(118, PY - 7.62, 118, 160)
s.junction(118, 160)
l, right = s.series_h("C", "CTF", ".01u", 128, 160)
s.wire(118, 160, l, 160)
s.wire(right, 160, 134, 160)
s.gnd(134, 160)
s.wire(118, 160, 118, 157)
s.sym("R", "RTF1", "510k", 118, 157 - 3.81)
s.wire(118, 157 - 7.62, 118, 147)
s.glabel("V2 PLATE", 118, 147, 90)
r = 170

# ============================ PARAPHASE INVERTER =====================
s.caption("Paraphase phase inverter — both halves on ONE shared 1 kΩ cathode "
          "resistor; the 470 kΩ / 7.5 kΩ divider hanging off the FIRST output "
          "grid is what drives the second half", 176, 34, 1.5)
s.text("7.5 / (470 + 7.5) is 1/63.7 — the gain a 12AX7 gives back on a 220 kΩ load", 176, 40, 1.3)

v4a = s.triode("V4A", "12AX7", 196, 80)
s.wire(r, 80, v4a["g"][0], 80)
TEEA = 68.9
s.wire(196, v4a["p"][1], 196, TEEA)
s.junction(196, TEEA)
s.sym("R", "RL4A", "220k", 196, TEEA - 3.81)
s.wire(196, TEEA - 7.62, 196, 58)
s.glabel("BP280", 196, 58, 90)

v4b = s.triode("V4B", "12AX7", 196, 136)
TEEB = 124.9
s.wire(196, v4b["p"][1], 196, TEEB)
s.junction(196, TEEB)
s.sym("R", "RL4B", "220k", 196, TEEB - 3.81)
s.wire(196, TEEB - 7.62, 196, 114)
s.glabel("BP280", 196, 114, 90)

# the one cathode resistor the pair of halves shares
s.wire(196, v4a["k"][1], 196, 94)
s.wire(196, 94, 206, 94)
s.wire(206, 94, 206, 152)
s.wire(196, v4b["k"][1], 196, 152)
s.wire(196, 152, 206, 152)
s.junction(206, 152)
s.shunt_rc("RK4", "1k", "CK4", "20u", 206, 152)

# ---- the amplifier's only tone control, on the driver anode ---------
s.wire(196, TEEA, 268.19, TEEA)
s.junction(216, TEEA)
s.wire(216, TEEA, 216, 96)
s.sym("C", "CT1", ".005u", 216, 99.81)
# Pin 1 (clockwise) is the free end, so clockwise puts the track in series
# with the capacitor and the amplifier gets brighter, as on the board.
s.sym("POT", "VR3", "1M", 216, 107.43, mirror="x")
s.wire(221.08, 107.43, 228, 107.43)
s.glabel("GND", 228, 107.43, 0)
s.text("Tone — a rheostat: wiper to ground, the far lug left free. It is the whole", 224, 118, 1.2)
s.text("tone circuit, and it sits between the inverter and the output tubes.", 224, 122, 1.2)

# ============================ OUTPUT COUPLERS + 6V6GT ================
s.caption("6V6GT pair — ONE shared 200 Ω cathode resistor is the entire bias "
          "arrangement, there is no bias supply anywhere, and the screens sit "
          "straight on the supply node with no screen resistors", 268, 22, 1.5)
l, r = s.series_h("C", "CC1", ".02u", 272, TEEA)
s.wire(r, TEEA, 298.38, TEEA)
v5 = s.pentode("V5", "6V6GT", 306, TEEA)

# the divider: V5's grid -> 470 kΩ -> the tap that drives V4B -> 7.5 kΩ -> ground
s.junction(284, TEEA)
s.wire(284, TEEA, 284, 96.19)
s.sym("R", "RPA", "470k", 284, 100)
s.wire(284, 103.81, 284, 150)
s.wire(284, 150, 260, 150)
s.wire(260, 150, 260, 176)
s.junction(260, 176)
s.sym("R", "RPB", "7.5k", 260, 179.81)
s.gnd(260, 183.62)
s.wire(260, 176, 176, 176)
s.wire(176, 176, 176, 136)
s.wire(176, 136, v4b["g"][0], 136)

# V4B's anode -> 0.02 µF -> the second output grid, which has its own leak
s.wire(196, TEEB, 228, TEEB)
s.wire(228, TEEB, 228, 232)
l, r = s.series_h("C", "CC2", ".02u", 252, 232)
s.wire(228, 232, l, 232)
s.wire(r, 232, 272, 232)
s.wire(272, 232, 272, 200)
s.wire(272, 200, 298.38, 200)
v6 = s.pentode("V6", "6V6GT", 306, 200)
s.junction(288, 200)
s.sym("R", "RGL6", "470k", 288, 203.81)
s.gnd(288, 207.62)

# screens straight on the post-choke node; cathodes onto the shared resistor
s.wire(v5["g2"][0], v5["g2"][1], 326, v5["g2"][1])
s.glabel("BP310", 326, v5["g2"][1], 0)
s.wire(v6["g2"][0], v6["g2"][1], 326, v6["g2"][1])
s.glabel("BP310", 326, v6["g2"][1], 0)
s.wire(306, v5["k"][1], 306, 84)
s.glabel("KOUT", 306, 84, 270)
s.wire(306, v6["k"][1], 306, 215)
s.glabel("KOUT", 306, 215, 270)
s.glabel("KOUT", 330, 240, 180)
s.wire(330, 240, 344, 240)
s.shunt_rc("RKO", "200", "CKO", "20u", 344, 240)

# ---- output transformer --------------------------------------------
t2 = s.ot_pp("T2", XFMR, 368, 140)
s.wire(306, v5["p"][1], 306, 50)
s.wire(306, 50, 352, 50)
s.wire(352, 50, 352, t2["pri_a"][1])
s.wire(352, t2["pri_a"][1], t2["pri_a"][0], t2["pri_a"][1])
s.wire(306, v6["p"][1], 306, 182)
s.wire(306, 182, 340, 182)
s.wire(340, 182, 340, t2["pri_b"][1])
s.wire(340, t2["pri_b"][1], t2["pri_b"][0], t2["pri_b"][1])
s.wire(t2["ct"][0], t2["ct"][1], 332, t2["ct"][1])
s.glabel("BP310", 332, t2["ct"][1], 180)
s.wire(t2["sec_h"][0], t2["sec_h"][1], 386, t2["sec_h"][1])
s.glabel("SPKR", 386, t2["sec_h"][1], 0)
s.wire(t2["sec_c"][0], t2["sec_c"][1], 386, t2["sec_c"][1])
s.glabel("GND", 386, t2["sec_c"][1], 0)

# ============================ POWER SUPPLY ===========================
X, Y = 56, 76
s.caption("Power supply: 5Y3GT into a 20 µF reservoir, a 3 H choke, then two "
          "10 kΩ droppers. No standby.", X + 30, Y + 146, 1.5)
pt = s.pt("T1", XFMR, X + 48, Y + 170)
YL, YN = pt["pri1"][1], pt["pri2"][1]
# mains: switch in one leg, fuse in the other; the polarity switch reaches the
# cord side of each
l, right = s.switch("SW1", "Power", 80, YL, lx=-4.0, ly=-6.2)
s.wire(right, YL, pt["pri1"][0], YL)
s.wire(62, YL, l, YL)
l, right = s.fuse("F1", "3 A", 80, YN, lx=-2.6, ly=4.2)
s.wire(right, YN, pt["pri2"][0], YN)
s.wire(62, YN, l, YN)
s.junction(62, YL)
s.junction(62, YN)
s.wire(62, YL, 62, YL - 4)
s.glabel("MAINS L", 62, YL - 4, 90)
s.wire(62, YN, 62, YN + 4)
s.glabel("MAINS N", 62, YN + 4, 270)
pol = s.switch_throws("SW2", "Polarity", 52, Y + 170, throws=2, lx=-6.0, ly=-7.4)
for (tx, ty), yy in zip(pol["throws"], (YL, YN)):
    s.wire(tx, ty, 62, ty)
    s.wire(62, ty, 62, yy)
s.wire(pol["pole"][0], pol["pole"][1], 38, pol["pole"][1])
s.sym("C", "CP1", ".02u", 38, pol["pole"][1] + 3.81)
s.gnd(38, pol["pole"][1] + 7.62)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], X + 62, pt["ht_ct"][1])
s.gnd(X + 62, pt["ht_ct"][1])
s.wire(pt["ht_a"][0], pt["ht_a"][1], X + 74, pt["ht_a"][1])
s.glabel("HT_A", X + 74, pt["ht_a"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], X + 74, pt["ht_b"][1])
s.glabel("HT_B", X + 74, pt["ht_b"][1], 0)

s.glabel("HT_A", X + 140, Y + 162, 90)
s.wire(X + 140, Y + 162, X + 140, Y + 168.76)
s.diode_tube("V7A", "5Y3GT", X + 140, Y + 176.38, lx=-13.0)
s.glabel("HT_B", X + 156, Y + 162, 90)
s.wire(X + 156, Y + 162, X + 156, Y + 168.76)
s.diode_tube("V7B", "5Y3GT", X + 156, Y + 176.38, lx=6.2)
s.wire(X + 140, Y + 184, X + 140, Y + 192)
s.wire(X + 156, Y + 184, X + 156, Y + 192)
s.wire(X + 140, Y + 192, X + 156, Y + 192)
s.junction(X + 148, Y + 192)
s.wire(X + 148, Y + 192, X + 148, Y + 200)
s.junction(X + 148, Y + 200)
s.sym("C", "CF1", "20u", X + 148, Y + 203.81)
s.gnd(X + 148, Y + 207.62)
a, b = s.choke("L1", "3H", X + 128, Y + 200)
s.wire(X + 148, Y + 200, b, Y + 200)
s.wire(a, Y + 200, X + 108, Y + 200)
l, r = s.series_h("R", "RD1", "10k", X + 92, Y + 200)
s.wire(X + 108, Y + 200, r, Y + 200)
s.wire(l, Y + 200, X + 80, Y + 200)
l, r = s.series_h("R", "RD2", "10k", X + 64, Y + 200)
s.wire(X + 80, Y + 200, r, Y + 200)
s.wire(l, Y + 200, X + 52, Y + 200)
for dx, can, rail in ((108, "CF2", "BP310"), (80, "CF4", "BP280"), (52, "CF3", "BP265")):
    s.junction(X + dx, Y + 200)
    s.sym("C", can, "10u", X + dx, Y + 203.81)
    s.gnd(X + dx, Y + 207.62)
    s.wire(X + dx, Y + 200, X + dx, Y + 194)
    s.glabel(rail, X + dx, Y + 194, 90)

# pilot lamp across the 6.3 V winding
pl = s.lamp("PL1", "6.3 V", 62, Y + 204)
s.wire(pl["hi"][0], pl["hi"][1], 62, pl["hi"][1] - 2)
s.glabel("HTR_A", 62, pl["hi"][1] - 2, 90)
s.wire(pl["lo"][0], pl["lo"][1], 62, pl["lo"][1] + 2)
s.glabel("HTR_B", 62, pl["lo"][1] + 2, 270)

s.write(OUT)
print(f"wrote {OUT}")
