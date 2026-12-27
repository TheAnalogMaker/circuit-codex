# 5F2-A — Tweed Princeton-style

The tweed Princeton is the 5F1 Champ grown up: the same one-12AX7, single-ended
6V6 signal path, but with a tone control and an input-stage cathode bypass added. Five watts of the same sweet breakup, now with a tone
knob. Produced 1957–1961; its
direct ancestor is the [5F2](/amps/5f2/), and it is
the tone-control-bearing sibling of the tweed Champ already in this archive.

One naming caution: later amps that carry the Princeton name are different
circuits entirely — the brown 6G2 (1961 on) and the blackface Princeton and
Princeton Reverb moved to a push-pull pair of 6V6s at roughly 12–15 W. This
page documents the single-ended tweed 5F2-A only.

## Circuit walkthrough (short form)

Two input jacks (high/low, each a 68 kΩ stopper sharing a 1 MΩ leak) → **V1A**
(12AX7, 100 kΩ plate load, 1.5 kΩ bypassed cathode) → 0.02 µF coupling →
**tone/volume network** → **V1B** (12AX7, 100 kΩ plate, 1.5 kΩ *unbypassed*
cathode) → 0.02 µF coupling → **V2** 6V6GT (cathode-biased, 470 Ω 1 W, 220 kΩ
grid leak) → single-ended output transformer → speaker.

The tone/volume network is a single-knob blend, not a simple treble cut. The
coupling capacitor feeds the top of the 1 MΩ Volume pot and, beside it, the
wiper of the 1 MΩ Tone pot. One end of the Tone pot goes to ground through
0.005 µF; the other reaches the Volume pot's wiper, and so V1B's grid, through
500 pF. Turned one way, the knob lets treble skip past the Volume control into
the next stage; turned the other, it bleeds treble to ground. Both pots are
marked linear. The network is entirely capacitor-coupled, so at DC V1B's grid
simply returns to ground through the Volume pot.

Both input jacks have a switch contact. Jack 1's contact grounds its tip when
nothing is plugged in, and jack 2's contact rests on jack 1's tip. So a guitar in
jack 1 reaches the grid through both 68 kΩ resistors in parallel. A guitar in
jack 2 sees one 68 kΩ in series and the other to ground, which halves the signal.
The layout page draws the lead between the jacks but leaves jack 1's switch lug
bare; the schematic page grounds it, and this page follows the schematic.

Negative feedback: 22 kΩ from the speaker output into V1B's cathode. Because
that cathode is left unbypassed, the feedback has something to push against.

Power: the 66079 transformer → 5Y3GT full-wave → first node **32 µF** (two 16 µF
caps in parallel) at B+1 (6V6 plate) → 10 kΩ 1 W dropper → **8 µF** B+2 (6V6
screen) → 22 kΩ dropper → **8 µF** B+3 (both preamp plates).

## The Champ with a tone control

Two changes separate this circuit from the 5F1 Champ in this archive. The first
is the tone control described above. The second is at the first stage: the
5F2-A bypasses V1A's 1.5 kΩ cathode resistor with 25 µF, which the 5F1 drawing
leaves bare, so the input stage has a little more gain. The feedback loop is the
same in both: 22 kΩ from the speaker back to V1B's unbypassed 1.5 kΩ cathode,
trading some raw gain for a tighter response.

At DC none of this changes the operating points: bypass caps and the whole tone
network are invisible to a DC meter, so the 5F2-A idles exactly like a Champ.
The one visible fingerprint of the feedback loop is that V1B's cathode sits a
hair lower than V1A's — the 22 kΩ quietly parallels its 1.5 kΩ to ground.

## The heater circuit, as the sheet draws it

The 6.3 V supply is single-ended: the schematic page grounds one lead of the
winding and arrows the other *to all 6.3 volt htrs. and pilot light*, and the
layout page gives the pilot light a single terminal with the feed passing
through it. Each socket then returns to chassis on its own. At the 12AX7 a short
bow outside the socket ties pins 4 and 5 together and pin 9 goes up to a ground
mark: the 6.3 V parallel arrangement, in which the two heater ends are *one* leg
and the centre tap is the other. At the 6V6GT a bow ties heater pin 2 to the base
sleeve at pin 1, and pin 2 carries the lead out to ground, leaving heater pin 7
the fed leg.

The pin labels cannot supply that. The same 12AX7 pins wire two ways — ends
strapped with the tap grounded at 6.3 V, ends on opposite legs at 12.6 V — and
only this amplifier's own drawing says which. The board drawing on this page now
states the circuit as data and it is machine-checked, both against the valves'
datasheet groupings and against the leads drawn.

## Verification

The published K-EG drawing supplies every component value but prints no voltage
chart — only Fender's standard ±20 % measurement notice. Because the 5F2-A's DC
signal path is identical to the tweed 6V6 single-ended Champ (the tone control is
capacitor-coupled and idles at nothing), simulation is checked against Rob
Robinette's published DC measurements for that circuit: B+ 360 / 325 / 250 V,
a ~19 V drop across the 6V6's 470 Ω cathode resistor, and 12AX7 plates near
170 V. Driving B+1 at 360 V, every compared node lands within about 7 %: the
6V6 cathode at 19.3 V against about 19 V (1.5 %), the screen and preamp rails within
5–7 %, and both 12AX7 plates within 2.5 %.

The match is well inside Fender's ±20 % convention, but the reference is a sibling
model rather than the 5F2-A itself — a different power transformer could shift the
absolute B+ — so these voltages stay unconfirmed until a chart measured on a
5F2-A is available.
