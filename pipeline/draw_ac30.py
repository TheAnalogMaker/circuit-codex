#!/usr/bin/env python3
"""Generate amps/ac30/schematic.kicad_sch from the stage-template library.

Values per JMI drawing OS/065, "VOX A.C.30.36 AMPLIFIER CIRCUIT / NORMAL"
(title-block date 29-4-60, main body as amended to Issue 4 of 11-9-64) — see
amps/ac30/meta.yaml for the sources. Redrawn from circuit facts; never a trace
of a factory drawing.

The front end, the inverter and output stage, the Vibrato/Tremolo channel and
the supply are the same circuit the Top Boost sheet draws, so they come from
sheet_ac30.py. What is drawn here is the part Top Boost replaces: on the plain
amplifier the Brilliant volume's wiper runs straight to its 220 kOhm mixing
resistor R9.

There is no tone stack, no bias supply and no negative-feedback loop. (The blue
loop inked across the published copy is a later hand addition by a previous
owner, is not part of the circuit JMI built, and is not drawn here.) Heaters and
the 6.3 V winding are an annotation layer (see amps/ac30/layout.yaml). OS/065
draws no pilot lamp, so none is drawn.
"""
from pathlib import Path

from schematic_lib import Sch
from sheet_ac30 import (front_end, inverter_and_output, power_supply,
                        vibrato_channel)

OUT = Path(__file__).resolve().parent.parent / "amps" / "ac30" / "schematic.kicad_sch"
s = Sch()

# ================================ NOTES ====================================
s.note(
    "JMI AC30/6 Normal (OS/065, through Issue 4 of 11-9-64). No tone stack, no "
    "bias supply and no negative-feedback loop. Brilliant and Normal share one "
    "valve and one cathode resistor, and mix into one inverter grid."
)
s.note(
    "Rails: B+1 +320 V (after choke) · B+N +290 V front end · B+P inverter · B+V "
    "vibrato · B+R reservoir: OS/065 prints no voltage, the model sets it equal "
    "to B+1. Heaters and the 6.3 V winding are an annotation layer; OS/065 draws "
    "no pilot lamp."
)
s.note(
    "Vibrato/Tremolo: SW1 closes one contact at a time; OS/065 draws speed 2. "
    "V9A runs as an oscillator and is left out of the DC model; OS/065 prints "
    "120 V at its pin 1, and at pin 3 a figure that reads 17 V, where 3.9 kOhm "
    "calls for about 1.4 V. C31 is illegible on OS/065 and taken from OS/013. "
    "C41 and R69 are the likely readings of unclear figures."
)

# ===================== BRILLIANT + NORMAL CHANNELS — V1 ====================
TEE_BR, TEE_NO = front_end(s, "Brilliant channel")

# ======================= VOLUMES AND CHANNEL MIXING ========================
# Brilliant: C3 500p -> VR2; Normal: C2 .047u -> VR1. Each wiper goes through
# its own 220 k into the mixing node, then C5 -> V2A grid.
DX = 50.0                                       # inverter section, slid right
MIX = 172.0 + DX
for tee, cref, cval, pot, rref, foot in [
        (TEE_BR, "C3", "500p",  "VR2", "R9", 48.0),
        (TEE_NO, "C2", ".047u", "VR1", "R7", 90.0)]:
    s.wire(74, tee, 122.19, tee)
    s.junction(74, tee)
    cl, cr = s.series_h("C", cref, cval, 126, tee)
    s.wire(cr, tee, 144, tee)
    s.sym("POT", pot, "500k log", 144, tee + 3.81, lx=2.6)
    s.wire(144, tee + 7.62, 144, foot)
    s.gnd(144, foot)
    l, r = s.series_h("R", rref, "220k", 190, tee + 3.81)
    s.wire(149.08, tee + 3.81, l, tee + 3.81)
    s.wire(r, tee + 3.81, MIX, tee + 3.81)
s.wire(MIX, TEE_BR + 3.81, MIX, TEE_NO + 3.81)
s.junction(MIX, 60)
s.wire(MIX, 60, 178.19 + DX, 60)
cl, cr = s.series_h("C", "C5", ".047u", 182 + DX, 60)

# ============ PHASE INVERTER, OUTPUT, VIBRATO/TREMOLO, SUPPLY ==============
inverter_and_output(s, cr, DX)
vibrato_channel(s)
power_supply(s)

s.write(OUT)
print(f"wrote {OUT}")
