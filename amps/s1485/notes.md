# s1485 — Silvertone 1485-style

The Silvertone Model 1485 is the big brother of the 1484 Twin Twelve: ten
tubes instead of eight, two output transformers instead of one, and six
10-inch speakers in place of two 12-inch ones. Sears sold it in its catalogue
between 1963 and 1966 at a 120 W rating, just under 240 dollars.

The source read here is a scanned period schematic cropped without its title
block, notes panel, tube-layout chart or chassis number. Because it carries no
chassis number, this page files it under the catalogue model number with a
prefix, following the 1484's convention.

## What changes from the 1484

The preamp, tone networks, mixer, phase inverter, reverb and optical tremolo
are virtually the same design as the 1484 (`185.11040`). The differences are
concentrated in the power stage, the supply and three resistor positions:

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

Notably, all three resistor differences — R9 at 220 kΩ, R56 at 27 kΩ and R57
at 15 MΩ — match the 1484's own factory parts list rather than the 1484
factory schematic scan.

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

On the mains side, the scan shows SW3 (power), a 3 A fuse, a switched two-prong
convenience outlet across the primary, SW4 (ground switch) with C31 (0.05 µF)
to chassis (period practice, never fitted in a modern build), and a No. 47
pilot lamp across the heater winding.

## What the simulation checks

Because the stacked supply leaves the C25b and C25c voltages unlabelled, the
simulation drives the preamp plates at their printed voltages and checks the
five preamp and inverter cathodes and tap nodes. It also drives the four
6L6GCs at the printed 500 V centre-tap rail (the scan prints no separate plate
voltage and gives no DC resistance beyond 85 Ω per primary half), 370 V on the
screen bus feeding R62–R65, and −40 V bias.

Reverb (V4, V5) and tremolo (V6) are drawn on the schematic and listed in the
parts list, but excluded from the DC simulation: the tremolo oscillator is
running AC, and an unplaceable 55 V beside R43 leaves V4B's plate without a
clear printed voltage.

## Reading caveats on the scan

- **Overlay arrow.** A later collector annotation adds an arrow reading
  "R37 Reverb Depth" pointing to R37. The original printed "1 MEG" control is
  what this page records.
- **C23.** The shunt capacitor beside R54 reads "5" straddling the vertical
  ground wire. The decimal point is likely hidden by the line, matching the
  1484's 0.5 µF film capacitor, so it is recorded as 0.5 µF with that caveat.
- **V6A pin numbers.** As on the 1484 factory scan, the tremolo oscillator
  prints pin 8 at its plate and pin 6 at its cathode (transposed on a 12AX7;
  wired correctly here as pins 6/7/8).
- **CS55 reverb unit.** Drawn as one coil between two terminals with both a
  ground return and the SW1 lead on the second terminal, exactly like the
  1484; drawn here as the unit's common return and output.
- **Missing ratings and socket numbers.** Because the title block, notes panel
  and parts list are cropped away, the scan prints no resistor wattages or
  tolerances, no non-electrolytic capacitor voltage ratings, no socket numbers
  (V1 through V10 are assigned here) and no output-power rating.
