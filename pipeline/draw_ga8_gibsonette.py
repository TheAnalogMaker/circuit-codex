#!/usr/bin/env python3
"""Generate amps/ga8-gibsonette/schematic.kicad_sch from the stage-template library.

Values per the Gibson circuit drawing lettered "GA-8" beneath its voltage note —
see amps/ga8-gibsonette/meta.yaml. The sheet reads left to right: the two input
jacks and the first 12AX7 triode; the volume control with the tone control
hanging off its top; the second triode; the two 6V6 in PARALLEL and the
single-ended output transformer; and the power supply along the bottom.

Redrawn from circuit facts — never a trace of a factory drawing.

WHICH GA-8. Gibson put this model number on more than one circuit. This sheet is
the 12AX7 / two-6V6 / 5Y3 Gibsonette WITH the tone control. The sheet headed
"Gibsonette" with no tone control, and the later 6EU7 / 6C4 / 6BQ5 / 6CA4 sheet,
are different drawings; no part or voltage here comes from either.

THE PARALLEL PAIR. Both plates go to one end of the output transformer's single
primary, both screens to the B+3 node, both cathodes to one 200 Ω resistor, and
both control grids to one driven node — V2 directly, V3 through 470 Ω. There is
no phase inverter anywhere on the sheet.

RAILS. B+1 is the reservoir at the rectifier (the drawing marks it 350 v), B+2
the output-transformer node below the 500 Ω dropper, B+3 the screen node below
the 10 kΩ (marked 250 v), B+4 the preamp rail below the 22 kΩ (marked 240 v).

Heaters, the transformer's filament and heater windings, the pilot lamp, the
jack contacts and the mains side beyond the transformer are the annotation
layer — see bom.yaml and notes.md.

The drawing letters NO reference designators, on the bottles or the passives, so
the designators here are this corpus's own (functional: RL plate load, RK
cathode resistor, RD rail dropper, CF filter can). See bom.yaml.
"""
from pathlib import Path

from schematic_lib import Sch

OUT = (Path(__file__).resolve().parent.parent / "amps" / "ga8-gibsonette"
       / "schematic.kicad_sch")
s = Sch()

# ============================ NOTES BAND =============================
# ORDER MATTERS. The title block sits at the lower right and the last two rows
# of this band run alongside it, so the two SHORT notes go last. Looked at in
# the site's own viewer, not just the lint: its lettering runs wider.
s.note("Two 6V6 in parallel, not push-pull: both plates share one end of the "
       "output transformer's single primary, both screens sit on B+3, both "
       "cathodes share the one 200 Ω resistor, and both control grids take the "
       "same signal — V2 directly, V3 through 470 Ω. The amplifier has no phase "
       "inverter.")
s.note("Rails: B+1 is the reservoir at the rectifier, which the factory "
       "drawing marks 350 v; B+2 is the output-transformer node below the "
       "500 Ω dropper; B+3 the screen node below the 10 kΩ, marked 250 v; B+4 "
       "the preamp rail below the 22 kΩ, marked 240 v. The drawing prints 320 v "
       "at the 6V6 plates, 16 v at their cathodes, 160 v at each 12AX7 plate "
       "and 1.2 v at each 12AX7 cathode.")
s.note("Heaters, the transformer's rectifier-filament and heater windings, the "
       "pilot lamp, and the mains side beyond the transformer (fuse, on/off "
       "switch, and a 0.022 µF capacitor from one line leg to chassis) are "
       "omitted here — see the parts list. The 5Y3 is directly heated and the "
       "supply leaves from its filament; it is drawn as two diodes with one "
       "cathode node. Do not build the mains side as the factory sheet draws "
       "it; it predates grounded three-wire practice.")
s.note("Both input jacks are drawn with switching contacts. Input 1's grounds "
       "its tip when nothing is plugged in. Input 2's tip, its contact and the "
       "lead from input 1 all meet at one joint ahead of the second 82 kΩ. The "
       "contacts are not drawn on this sheet.")
s.note("The factory drawing lets V2's grid lead cross the coupler's lead with "
       "no dot. It is drawn joined here: apart, V2 has no signal and V3's grid "
       "no path to ground.")
s.note("Designators are this archive's own; the factory drawing letters none. "
       "RL is a plate load, RK a cathode resistor, RD a rail dropper, CF a "
       "filter can.")

# ============================ INPUTS + V1A ===========================
s.caption("First stage — half the 12AX7 on a 100 kΩ load, cathode bypassed", 14, 60, 1.6)
s.glabel("INPUT 1", 16, 92, 180)
s.glabel("INPUT 2", 16, 104, 180)
s.wire(16, 92, 34, 92)
s.wire(16, 104, 34, 104)
s.wire(34, 92, 34, 104)
s.junction(34, 92)
s.junction(34, 104)
# One 1 MΩ leak at the jack end; each 82 kΩ runs from that joint to the grid.
s.sym("R", "RG1", "1M", 34, 107.81)
s.gnd(34, 111.62)
l, r = s.series_h("R", "RIN1", "82k", 48, 92)
s.wire(34, 92, l, 92)
s.wire(r, 92, 62, 92)
l, r = s.series_h("R", "RIN2", "82k", 48, 104)
s.wire(34, 104, l, 104)
s.wire(r, 104, 62, 104)
s.wire(62, 92, 62, 104)
s.junction(62, 98)

v1a = s.triode("V1A", "12AX7", 76, 98)
s.wire(62, 98, v1a["g"][0], 98)
# cathode: 1.5 kΩ with a 20 µF can across it
s.wire(76, v1a["k"][1], 76, 110)
s.shunt_rc("RK1", "1.5k", "CK1", "20u", 76, 110)
# plate: 100 kΩ up to the preamp rail, with the tee the coupler leaves from
TEE = 84.0
s.wire(76, v1a["p"][1], 76, TEE)
s.junction(76, TEE)
s.sym("R", "RL1", "100k", 76, TEE - 3.81)
s.wire(76, TEE - 7.62, 76, 72)
s.glabel("B+4", 76, 72, 90)

# ============================ VOLUME + TONE ==========================
s.caption("Volume, with the tone control across it", 98, 60, 1.6)
l, r = s.series_h("C", "CC1", ".022u", 96, TEE)
s.wire(76, TEE, l, TEE)
# NTOP: the coupler's output — top of the volume track and the tone wiper.
s.wire(r, TEE, 124, TEE)
s.junction(112, TEE)
# Volume: top lug from the coupler, bottom lug to ground, wiper to V1B's grid.
s.sym("POT", "VR1", "1M vol", 124, 96, lx=-13.5, ly=2.0)
s.wire(124, TEE, 124, 92.19)
s.wire(124, 99.81, 124, 103)
s.gnd(124, 103)
# Tone: the WIPER sits on the coupler's output. One end of the track bleeds to
# ground through 0.0047 µF; the other reaches the volume wiper through 500 pF.
TY = 124.0
s.sym("POT", "VR2", "1M tone", 112, TY, rot=90, lx=-7.0, ly=4.6, label_rot=0)
s.wire(112, TEE, 112, TY - 5.08)
s.wire(108.19, TY, 98, TY)
s.sym("C", "CT1", ".0047u", 98, TY + 3.81)
s.gnd(98, TY + 7.62)
l, r = s.series_h("C", "CT2", "500p", 128, TY)
s.wire(115.81, TY, l, TY)
s.wire(r, TY, 140, TY)
s.wire(140, TY, 140, 96)
s.junction(140, 96)

# ============================ V1B ====================================
s.caption("Driver — the other half, cathode not bypassed", 150, 60, 1.6)
v1b = s.triode("V1B", "12AX7", 160, 96)
s.wire(129.08, 96, v1b["g"][0], 96)
s.wire(160, v1b["k"][1], 160, 108)
s.sym("R", "RK2", "1.5k", 160, 111.81)
s.gnd(160, 115.62)
s.wire(160, v1b["p"][1], 160, TEE)
s.junction(160, TEE)
s.sym("R", "RL2", "100k", 160, TEE - 3.81)
s.wire(160, TEE - 7.62, 160, 72)
s.glabel("B+4", 160, 72, 90)

# ============================ TWO 6V6 IN PARALLEL ====================
s.caption("Output — two 6V6 in parallel on one 200 Ω cathode resistor", 196, 60, 1.6)
l, r = s.series_h("C", "CC2", ".022u", 176, TEE)
s.wire(160, TEE, l, TEE)
# NG: the one driven grid node — coupler, 220 kΩ leak, V2's grid, and the 470 Ω
# that carries the same signal on to V3's grid.
GX = 192.0
s.wire(r, TEE, GX, TEE)
v2 = s.pentode("V2", "6V6GT", 224, 92)
v3 = s.pentode("V3", "6V6GT", 224, 134)
s.wire(GX, TEE, GX, 150)
s.wire(GX, 92, v2["g1"][0], 92)
s.junction(GX, 92)
l, r = s.series_h("R", "RGS", "470", 201, 134)
s.wire(GX, 134, l, 134)
s.junction(GX, 134)
s.wire(r, 134, v3["g1"][0], 134)
s.sym("R", "RG2", "220k", GX, 153.81)
s.gnd(GX, 157.62)

# cathodes strapped: V2's comes down the left of V3 to the shared resistor
KY = 150.0
s.wire(224, v2["k"][1], 224, 106)
s.wire(224, 106, 210, 106)
s.wire(210, 106, 210, KY)
s.wire(210, KY, 224, KY)
s.wire(224, v3["k"][1], 224, KY)
s.junction(224, KY)
s.shunt_rc("RKO", "200", "CKO", "20u", 224, KY)

# screens: both on the B+3 node
s.wire(v2["g2"][0], v2["g2"][1], 236, v2["g2"][1])
s.glabel("B+3", 236, v2["g2"][1], 0)
s.wire(v3["g2"][0], v3["g2"][1], 236, v3["g2"][1])
s.glabel("B+3", 236, v3["g2"][1], 0)

# plates strapped: both to one end of the single primary
PX = 254.0
s.wire(224, v2["p"][1], 224, 76)
s.wire(224, 76, PX, 76)
s.wire(224, v3["p"][1], 224, 116)
s.wire(224, 116, PX, 116)
s.wire(PX, 76, PX, 116)

# ---- output transformer --------------------------------------------
t2 = s.ot_se("T2", "GA-9-O", 272, 92)
s.wire(PX, t2["pri_p"][1], t2["pri_p"][0], t2["pri_p"][1])
s.junction(PX, t2["pri_p"][1])
s.wire(t2["pri_b"][0], t2["pri_b"][1], 260, t2["pri_b"][1])
s.wire(260, t2["pri_b"][1], 260, 100)
s.glabel("B+2", 260, 100, 270)
s.wire(t2["sec_h"][0], t2["sec_h"][1], 286, t2["sec_h"][1])
s.glabel("SPKR", 286, t2["sec_h"][1], 0)
s.wire(t2["sec_c"][0], t2["sec_c"][1], 286, t2["sec_c"][1])
s.glabel("GND", 286, t2["sec_c"][1], 0)

# ============================ POWER SUPPLY ===========================
s.caption("Power supply — 5Y3GT into a 20 µF reservoir, then 500 Ω, 10 kΩ and "
          "22 kΩ droppers. No choke, no standby.", 20, 170, 1.5)
pt = s.pt("T1", "Gibson (no number printed)", 44, 196)
s.wire(pt["pri1"][0], pt["pri1"][1], 30, pt["pri1"][1])
s.glabel("MAINS", 30, pt["pri1"][1], 180)
s.wire(pt["pri2"][0], pt["pri2"][1], 30, pt["pri2"][1])
s.glabel("MAINS N", 30, pt["pri2"][1], 180)
s.wire(pt["ht_ct"][0], pt["ht_ct"][1], 58, pt["ht_ct"][1])
s.gnd(58, pt["ht_ct"][1], 0)
s.wire(pt["ht_a"][0], pt["ht_a"][1], 70, pt["ht_a"][1])
s.glabel("HT_A", 70, pt["ht_a"][1], 0)
s.wire(pt["ht_b"][0], pt["ht_b"][1], 70, pt["ht_b"][1])
s.glabel("HT_B", 70, pt["ht_b"][1], 0)

RY = 214.0
s.glabel("HT_A", 104, 184, 90)
s.wire(104, 184, 104, 190.76)
s.diode_tube("V4A", "5Y3GT", 104, 198.38, lx=-13.0)
s.glabel("HT_B", 120, 184, 90)
s.wire(120, 184, 120, 190.76)
s.diode_tube("V4B", "5Y3GT", 120, 198.38, lx=6.2)
s.wire(104, 206, 104, RY)
s.wire(120, 206, 120, RY)
s.wire(104, RY, 143.19, RY)
s.junction(120, RY)
# reservoir, B+1
s.junction(134, RY)
s.sym("C", "CF1", "20u", 134, RY + 3.81)
s.gnd(134, RY + 7.62)
s.wire(134, RY, 134, RY - 6)
s.glabel("B+1", 134, RY - 6, 90)
# 500 Ω -> B+2 (output-transformer node)
s.series_h("R", "RD1", "500", 147, RY)
s.wire(150.81, RY, 169.19, RY)
s.junction(160, RY)
s.sym("C", "CF2", "10u", 160, RY + 3.81)
s.gnd(160, RY + 7.62)
s.wire(160, RY, 160, RY - 6)
s.glabel("B+2", 160, RY - 6, 90)
# 10 kΩ -> B+3 (screens)
s.series_h("R", "RD2", "10k", 173, RY)
s.wire(176.81, RY, 195.19, RY)
s.junction(186, RY)
s.sym("C", "CF3", "10u", 186, RY + 3.81)
s.gnd(186, RY + 7.62)
s.wire(186, RY, 186, RY - 6)
s.glabel("B+3", 186, RY - 6, 90)
# 22 kΩ -> B+4 (preamp)
s.series_h("R", "RD3", "22k", 199, RY)
s.wire(202.81, RY, 212, RY)
s.sym("C", "CF4", "10u", 212, RY + 3.81)
s.gnd(212, RY + 7.62)
s.wire(212, RY, 212, RY - 6)
s.glabel("B+4", 212, RY - 6, 90)

s.write(OUT)
print(f"wrote {OUT}")
