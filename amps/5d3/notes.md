# 5D3 — Wide-panel Tweed Deluxe-style

The last wide-panel Deluxe, and the circuit the famous 5E3 grew out of. It is
the revision that retired the octal 6SC7 preamp for the modern nine-pin pair —
a 12AY7 feeding a 12AX7 — and it drives its cathode-biased 6V6GT pair through a
**self-balancing paraphase** inverter rather than the cathodyne that would
follow. It also drops the negative-feedback loop the 5C3 had introduced, which
is why the wide-panel run ends on the open, compressing voice the narrow-panel
amps kept. Produced 1954–1955.

## Circuit walkthrough (short form)

Three input jacks — channel 1 a single jack on a bare 1 MΩ leak, channel 2 two
jacks each through a 68 kΩ stopper onto its own 1 MΩ leak → **V1** 12AY7 (100 kΩ
plate loads, shared 820 Ω cathode bypassed by 25 µF) → 0.05 µF couplers → two
1 MΩ volume pots and the 1 MΩ tone control (500 pF and 0.005 µF) → **V2A** 12AX7
(100 kΩ plate, 1.5 kΩ bypassed cathode) → **V2B paraphase inverter** (100 kΩ
plate, 1.5 kΩ *unbypassed* cathode, 100 pF across the two plates) → 0.05 µF
couplers → **V3/V4** 6V6GT pair (no grid stoppers, shared 250 Ω 5 W cathode
bypassed by 25 µF) → output transformer with a second jack for an extra 8 Ω
speaker. No feedback loop anywhere.

Each input jack has a contact that grounds the tip when nothing is plugged in.
The speaker jack has one too, so the output transformer is shorted, not left
open, when the speaker is unplugged. The extra-speaker jack has none.

The layout page fixes the tube pins. Channel 1 (one jack) uses pins 1, 2 and 3
of the 12AY7 and channel 2 pins 6, 7 and 8. The driver uses pins 1, 2 and 3 of
the 12AX7 and the inverter pins 6, 7 and 8. The left 6V6GT on that page is fed
from the inverter and takes the yellow output-transformer lead; the right one is
fed from the driver and takes the green lead.

Both volumes are fed on the wiper, with the counter-clockwise end grounded. The
tone control has the 0.005 µF to ground at its counter-clockwise end and the
500 pF from channel 2 at its clockwise end. The drawing letters no directions:
these come from the lug positions on the layout page, and they give louder and
brighter clockwise. The three 1 MΩ input leaks appear on the schematic page only.

Power: centre-tapped HT → 5Y3GT → three 16 µF/450 V nodes separated by **two
10 kΩ droppers**: B+1 (output plates and the transformer centre tap) → B+2
(screens) → B+3 (all four preamp plate loads). The mains switch is in one line and
a 2 A fuse in the other, with 0.05 µF from the fuse's transformer side to the
chassis. Do not build that capacitor as drawn. One side of the 6.3 V heater supply
is grounded; the other feeds the pilot lamp and every tube except the 5Y3GT.

## How the paraphase balances itself

The inverter is the circuit's signature, and it works nothing like the cathodyne
that replaced it. V2A is an ordinary gain stage; its plate drives the upper
6V6's grid through a coupler. That grid is held down by a **220 kΩ** leak — but
the leak does not go to ground. It meets the lower 6V6's **270 kΩ** leak at a
junction, and only from there does **56 kΩ** run to ground. That junction is
also V2B's grid.

So V2B is fed a tap of whatever signal is standing on the two output grids. When
the two sides are unequal, the difference appears at the junction, V2B amplifies
and inverts it, and its plate pushes the lower grid until the imbalance closes —
a see-saw that trims itself. The unequal 220 kΩ/270 kΩ pair is the trim. V2B
needs a small signal left over at the junction to have something to amplify, so its
own side is fed back through the larger resistor and cancels a little less than the
driver's side adds. The 100 pF bridging the two plates tames the top end of the loop.

At idle none of this moves a meter. No grid current flows, so the junction, both
output grids, and both driver grids all sit at zero, and each 12AX7 section
self-biases on its own 1.5 kΩ. V2A's cathode is bypassed and V2B's is not, which
lowers the inverter's own gain.

## What changed on the way to the 5E3

The 5D3 and the 5E3 share a tube complement, a tone control, an output stage and
a rectifier, but almost every detail between them moved:

| | 5D3 | 5E3 |
|---|---|---|
| Phase inverter | Self-balancing paraphase (both 12AX7 sections) | Cathodyne (one section) |
| Input jacks | 3 | 4 |
| Couplers | 0.05 µF | 0.1 µF (0.02 µF into the cathodyne) |
| Rail droppers | 10 kΩ, 10 kΩ | 5 kΩ, 22 kΩ |
| 6V6 grid leaks | 220 kΩ / 270 kΩ into a 56 kΩ return | 220 kΩ each, straight to ground |
| 6V6 grid stoppers | none | 1.5 kΩ each |

The cathodyne swap is the one that matters. It trades the paraphase's
self-trimming balance for an inverter balanced by construction — one section's
plate and cathode giving the two opposite phases — and it gives up drive to get
there. Both circuits spend both halves of the 12AX7: here V2A drives and V2B
inverts *and* amplifies, feeding the lower output grid with gain of its own,
while the 5E3 runs V2A as a plain gain stage into a cathodyne that contributes no
voltage gain at all. What moves between the two circuits is what each half does,
not how many stages there are. The rest of the table is smaller change: larger
couplers, a different dropper split, and grid stoppers this circuit does without.

## Verification

The published 5D3 sheets supply every component value but print no voltage chart
— only Fender's ±20 % measurement notice. The 5C3 drawing immediately before it
does print one, and the two circuits share the 5Y3GT, all three 16 µF filter nodes,
both 10 kΩ droppers and the output pair on its 250 Ω cathode resistor. So its
reservoir figure of **360 V** is the value B+1 is driven at here. Neither drawing
numbers its power transformer, so the 5D3's own supply may have differed.

The 8s on the archived 5C3 copy are filled with ink, which makes its **+18 V** across
the 6V6 cathode resistor a probable reading. Simulation puts that cathode at
**16.8 V**, 6.9 % below 18 V. That shows the output stage is plausible; it is not a
check against a 5D3.

The rails are reported, not compared. The 5C3 appears to print +308 V and +280 V for
the screen and preamp nodes, with the same doubt about the 8s, but it feeds a pair of
6SC7s through 250 kΩ plate loads where this circuit feeds four 100 kΩ loads, so more
current crosses the same two 10 kΩ droppers and the rails must land lower: simulation gives **269 V** and
**230 V**, with the 12AY7 plates at 120 V and both 12AX7 plates at 149 V. Those
are consistent, but they are this circuit's numbers checked against a different
preamp's chart, which does not confirm them.
They stay unconfirmed until a voltage chart measured on a 5D3 is available.
