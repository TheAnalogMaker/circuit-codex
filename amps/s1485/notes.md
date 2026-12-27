# s1485 — Silvertone 1485-style

The Silvertone Model 1485 is the big brother of the 1484 Twin Twelve: ten
tubes instead of eight, two output transformers instead of one, and six
10-inch speakers in place of two 12-inch ones. According to the Silvertone
World collector archive cited under Sources, Sears sold it in its catalogue
between 1963 and 1966 at a 120 W rating, paired with six 10-inch Jensen
speakers, for just under 240 dollars.

The schematic source read here is a scanned period drawing cropped without its
title block, notes panel, tube-layout chart or chassis number. Because it
carries no chassis number, this page files it under the catalogue model number
with a prefix, following the 1484's convention.

## What changes from the 1484

The preamp, tone networks, mixer, phase inverter, reverb and optical tremolo
follow the same general design as the 1484 (`185.11040`). The differences read
from the two drawings are in the power stage, the supply, three resistor
positions and the point where the reverb send leaves channel 2:

| item | 1484 factory scan | 1485 scan |
|---|---|---|
| output tubes | 2 × 6L6GC | 4 × 6L6GC |
| screen-grid stoppers | none | R62–R65, 68 Ω each |
| output transformers | T2 only (85 Ω + 85 Ω) | T2 and T3 (85 Ω + 85 Ω each) |
| speakers | 2 × 12-inch, 8 Ω | 6 × 10-inch, 8 Ω (three in parallel per transformer) |
| B+ centre-tap rail | 480 V (plates 475 V) | 500 V (no separate plate figure printed) |
| screen bus | 340 V | 370 V |
| fixed bias | −36 V | −40 V |
| power-transformer windings | 3.7 Ω pri; 5.75 Ω / 6.2 Ω HT; 3.7 Ω bias | 2.3 Ω pri; 3.2 Ω / 3.4 Ω HT; 4.2 Ω bias |
| mains fuse and draw | 2 A; 100 W, 1 A | 3 A; 175 W, 1.75 A |
| R9 (channel 2 series) | 330 kΩ | 220 kΩ |
| R56 (V6B cathode) | 68 kΩ | 27 kΩ |
| R57 (V6B plate to cathode) | not drawn | 15 MΩ (drawn) |
| reverb send | top of channel 2's Volume | wiper of channel 2's Volume |

Notably, all three resistor differences — R9 at 220 kΩ, R56 at 27 kΩ and R57
at 15 MΩ — match the 1484's own factory parts list rather than the 1484
factory schematic scan.

## Preamp, reverb and tremolo routing

Each channel starts with two open 1/4-inch input jacks (no switching contacts
are drawn on the scan), 68 kΩ series resistors and an unnumbered 1 MΩ grid
leak into one half of V1 (`12AX7`), sharing a single 1.5 kΩ cathode resistor
and 25 µF · 25 V bypass capacitor. Channel 1 adds a 1 MΩ local feedback
resistor (R5) from the far side of C3 back to V1A's grid. Channel 2 instead
places R9 (220 kΩ) in series after C2, with the photocell side of the 306-2H
optical tremolo unit shunting the node behind R9 to ground.

Channel 2 also feeds the reverb: the send taps V2B's grid (pin 7), which is
the wiper of channel 2's Volume control (R21), so reverb depth follows channel
2 volume. R37 (`1 MΩ`, ganged to SW1) feeds V4A (`12AX7`), which drives V5
(`6CG7/6FQ7`) as a self-inverting differential push-pull driver: V5A's plate
couples through C18 (`0.02 µF`) to one side of the CS55 input transducer and
through the R47 (`1 MΩ`) / R48 (`68 kΩ`) divider to V5B's grid, while V5B's
inverted plate couples through C19 (`0.02 µF`) to the other side of the input
transducer (neither input lead is grounded). The CS55 output returns one side
to ground and routes the other through SW1 to R40 (`560 kΩ`) and V4B, whose plate returns to the main mixer node through R26
(`560 kΩ`). The dual footswitch jack J2 has a grounded sleeve and two contacts:
one goes to the R40 side of SW1 (reverb mute), the other to the R55 TREMOLO
STRENGTH wiper (tremolo mute). The scan does not say which is tip and which is
ring; the schematic here shows the reverb contact first.

## Output stage and dual output transformers

Four fixed-bias 6L6GCs share two push-pull output transformers, T2 and T3.
Each transformer receives one tube driven from the cathodyne's cathode-side
tap (through C14 and R35, 330 kΩ) and one tube driven from the plate side
(through C15 and R36, 330 kΩ):

- T2 takes the upper-left and lower-left output tubes (V8 and V7 here).
- T3 takes the upper-right and lower-right output tubes (V10 and V9 here).

Both centre taps connect together to the 500 V rail. Each output tube's screen
grid (pin 4) is fed from the 370 V bus through its own 68 Ω stopper resistor
(R62 through R65). All four cathodes (pin 8) go straight to the ground bus.
The standby switch (SW2) ties the two grid buses together to cancel the
push-pull drive without turning off the high-voltage supply.

Each transformer secondary drives three 10-inch 8 Ω speakers in parallel
(2.67 Ω nominal per transformer). The scan connects T2's lower secondary lead
and T3's upper secondary lead to the shared ground bus, with no phase dots
printed.

Unlike the 1484 factory scan — which misplaced a junction dot on R35's
crossing of the ground bus — the 1485 scan places the cathode-to-ground dots
correctly and leaves the −40 V bias line clear of the ground bus.

## Power supply and mains side

There is no rectifier tube. Two separate high-voltage secondaries feed two
stacked full-wave voltage doublers using four 1N3194 diodes (D1 through D4)
and four 100 µF · 150 V electrolytic capacitors (C26 through C29), producing
the 500 V rail. The choke (CH.1) taps the stack between C26 and C27 and feeds
the triple filter can C25:

- First section (20 µF · 450 V, printed 370 V): screen bus (via R62–R65), V3
  plates (R33, R34), V5 plates (R45, R46), and V6A plate (R53).
- Second section (10 µF · 450 V, unlabelled): channel mixer through R27
  (220 kΩ).
- Third section (5 µF · 450 V, unlabelled): V1 plates (R7, R8), reverb send
  stage (R39), and the neon lamp inside the 306-2H tremolo unit.

A separate 4.2 Ω bias winding feeds D5 (1N3754) and C30 (100 µF · 50 V,
positive lead to ground) to produce −40 V. The R60 (100 kΩ) / R61 (2.2 kΩ)
divider prints −1.5 V at its tap for the tremolo oscillator's grid return
(R49); ideal divider math from −40 V gives −0.86 V, the same kind of label
offset seen on the 1484.

On the mains side (`117 VAC · 60 CYCLES · 175 WATT · 1.75 AMP.`), the scan
shows an unlettered circle with two slots directly across the AC plug leads, on
the cord side of both SW3 (power switch) and the 3 A fuse. It is probably a
mains outlet. It is **unswitched and unfused**, so it is live whenever the
amplifier is plugged in. The same side has
a two-position SPDT ground switch (SW4, `"GRD SW"`) connecting C31 (`0.05 µF`)
from either mains lead to chassis (period practice, never fitted in a modern
build). A No. 47 pilot lamp sits across the centre-tapped heater winding.

## What the simulation checks

Because the stacked supply leaves the C25b and C25c voltages unlabelled, the
simulation drives the preamp plates at their printed voltages and checks the
five preamp and inverter cathodes and tap nodes (K1, K2A, K2B, K3A and NA). It
also drives the four 6L6GCs at the printed 500 V centre-tap rail (the scan
prints no separate plate voltage and gives no DC resistance beyond 85 Ω per
primary half), 370 V on the screen bus feeding R62–R65, and −40 V on the bias
rail.

Four of the five checks agree with the scan within 20 %. V3A's cathode does not
quite: it comes out at about 3.2 V against the printed 4 V. The tube model draws
less current than the printed figure implies, as it does on the 1484.

Reverb (V4, V5) and tremolo (V6) are drawn on the schematic and listed in the
parts list, but excluded from the DC simulation: the tremolo oscillator is
running AC, and the 55 V figure near V4B/R43 is ambiguously placed on the scan.
The voltages printed on those stages are recorded here instead:

| point | printed |
|---|---|
| V4A plate, cathode | 160 V, 1.5 V |
| V4B cathode | 0.8 V |
| V5 plates, shared cathode | 215 V each, 8.2 V |
| V6A plate | 205 V |
| V6B plate, cathode | 120 V, 1.5 V |
| R60/R61 junction | −1.5 V |

## Reading caveats and anomalies on the scan

- **Overlay arrow.** A later collector annotation adds an arrow reading
  "R37 Reverb Depth" pointing to R37. The original printed "1 MEG" control is
  what this page records.
- **C23 (not legible).** The shunt capacitor between the top of R55 and the
  vertical cathode-to-ground line prints only a trailing `"5"` right against the
  vertical wire; any preceding digit or decimal point is obscured by the line.
  Possible readings include `0.5 µF`, `0.05 µF` or `0.005 µF`, so it is recorded
  as not legible rather than guessed. The 1484 factory sheet prints `0.5 µF` for
  the same part in the same circuit, which makes that the likeliest reading.
- **Reverb unit contacts.** The scan draws the CS55 as one coil between two small
  squares. C18 and C19 both meet the first square; SW1 and ground both meet the
  second. Taken literally, the two driver outputs would be tied together and the
  unit's output grounded. This page reads each square as a two-contact
  connector, which gives the anti-phase drive its two separate input leads.
- **V6A pin numbers.** As on the 1484 factory scan, the tremolo oscillator
  prints pin 8 at its plate and pin 6 at its cathode (physically transposed on a
  12AX7; wired correctly here as pins 6/7/8).
- **Ambiguous 55 V near R43 / V4B.** A printed `55 V` sits in the narrow gap
  between V4B's upper envelope (plate pin 1) and R43 (`1 MΩ`, which sits at 0 V
  DC behind C16 and cannot carry it). V4B's cathode (`0.8 V` across `10 kΩ`,
  `0.08 mA`) through R26 (`560 kΩ`) drops about 45 V. The mixer node works out at
  about 109 V from V2's printed figures, which puts V4B's plate near 64 V. That
  makes V4B's plate the likeliest owner of the `55 V`, though the scan's
  placement is ambiguous and V4 is excluded from the simulation.
- **Direction of the controls.** The scan marks no direction of rotation on any
  control. The drawing on this page makes clockwise louder, brighter, deeper and,
  for TREM SPEED, faster. That is our reading.
- **T2 vs. T3 secondary ground.** T2 grounds its lower secondary lead while T3
  grounds its upper secondary lead, with no phase dots printed.
- **Missing ratings and socket numbers.** Because the title block, notes panel
  and parts list are cropped away, the scan prints no resistor composition,
  wattages or tolerances, no non-electrolytic capacitor voltage ratings, no
  potentiometer tapers, no socket numbers (V1 through V10 are assigned here)
  and no output-power rating.
