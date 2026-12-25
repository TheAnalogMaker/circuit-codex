# GA-5 Skylark — Gibson GA-5 Skylark-style

Gibson's student amplifier of the late 1950s: one 12AX7 twin triode, one
single-ended 6V6 output tube, one 5Y3 rectifier, two input jacks, and a single
volume control with no tone control.

It shares much with Fender's tweed Champ (5F1). Both run the same three
tubes, with 0.02 µF couplers, a 220 kΩ grid leak and 470 Ω cathode resistor on
the 6V6, 10 kΩ and 22 kΩ supply droppers, and feedback to an unbypassed second
cathode. The preamp is where they part: Gibson uses 220 kΩ plate loads where
the 5F1 has 100 kΩ, 2.2 kΩ cathode resistors for 1.5 kΩ, a bypass capacitor on
the first cathode, a 47 kΩ feedback resistor for 22 kΩ, a linear volume control,
and no 1 MΩ grid leak at the input.

## Which GA-5 this is

Gibson put the GA-5 number on more than one amplifier, so the drawing matters
more than the model badge.

- **The circuit documented here** comes from Gibson's undated factory schematic
  lettered "GA-5" at the upper right. Its tube-location diagram reads 6V6,
  12AX7 and 5Y3, and its parts list names power transformer `#GA5P`, output
  transformer `#GA5-O` and an 8-inch 8 Ω speaker (`Type 8J11`). It has two
  input jacks and one volume control.
- **A later Crestline drawing** also lettered "GA-5" is a completely different
  amplifier: a 6EU7 preamp, a 6C4 cathodyne phase inverter, two 6AQ5 output
  tubes working in push-pull and a 6X4 rectifier. Nothing on this page comes
  from it.

Gibson's single-ended sheet is headed only "GA-5". It does not print the name
Skylark, a date or an output wattage. On Gibson's own scan a number from the
back of the page shows through faintly at the foot, too faint to read. The
Skylark name, 1958–1962 production span and 4.5 W rating on this page come from
the Blue Book of Guitar Values entry for the first-version GA-5 Skylark (which
lists the preamp valve as a 7025, a low-noise 12AX7).

## Input jacks and grid return

The front end has no 1 MΩ grid-leak resistor. Instead, each input jack feeds
the first triode's grid through a 47 kΩ resistor (R1 and R2), and the two
jacks are wired differently. The sheet does not number them on the drawing; we
take the upper one, on R1, as input 1:

- **Input 1** is a switched (shorting) jack whose normalling contact connects
  its tip to ground when nothing is plugged in. With the amplifier idle and
  unplugged, the first triode's grid returns to ground through R1 (47 kΩ).
- **Input 2** is an ordinary open-circuit jack with no switching contact, wired
  through R2 (47 kΩ) to the same grid.

That wiring explains the note on Gibson's sheet telling a lone player to use
input 1. Plugging into input 1 lifts the shorting contact off ground so the
instrument drives the grid at full level through R1 (and supplies the grid's DC
return to ground through the guitar pickup and volume pot). Plugging a lone
instrument into input 2 leaves input 1's shorting contact closed, so R1 and R2
form a 47 kΩ / 47 kΩ divider to ground that cuts the signal in half.

## Preamp, linear volume and negative feedback

Both halves of the 12AX7 run on 220 kΩ plate loads (R4 and R8) and 2.2 kΩ
cathode resistors (R3 and R6), rather than the 100 kΩ / 1.5 kΩ values common
on small Fender circuits. The first cathode is bypassed by a 20 µF · 25 V
capacitor (C1). The second cathode is left unbypassed because the negative
feedback loop lands there.

Between the two triodes sits a 0.02 µF · 400 V coupling capacitor (C2) feeding
the top of R5, a 1 MΩ **linear-taper** volume control ("1M Linear" on the
schematic, "1MEG LINEAR TAPER" in the parts list). Its bottom lug goes to
ground and its wiper feeds the second triode's grid directly. Because the
potentiometer is linear rather than audio-taper, loudness rises quickly over
the first part of the knob's travel.

The second triode drives the 6V6 control grid through 0.02 µF · 400 V (C3)
into a 220 kΩ grid leak (R9). Negative feedback returns from the hot side of
the 8 Ω speaker winding through R7 (47 kΩ · ½ W) to the top of R6, the second
triode's unbypassed 2.2 kΩ cathode resistor.

## Output stage

A single 6V6 runs cathode-biased over R11 (470 Ω · 1 W), bypassed by
20 µF · 25 V (C4). Its plate drives the single-ended output transformer (`#GA5-O`), whose
primary impedance and winding resistance are not printed on the factory sheet.
The simulation gives the winding 120 Ω, our estimate, sized to the 5 V between
the printed supply and plate voltages. The secondary drives an 8-inch, 8 Ω
speaker (`SP1`, "Type 8J11"), with one side of the secondary grounded.

At the factory table's 20 V across the 470 Ω cathode resistor, the 6V6 passes
about 42.6 mA of combined plate and screen current and R11 dissipates about
0.85 W — close to its printed 1 W rating.

## Power supply

Power transformer `#GA5P` feeds a directly heated 5Y3 full-wave rectifier from
a centre-tapped high-voltage winding (300 V AC per plate in the voltage table)
with the centre tap grounded. The 5Y3 filament feeds a 20 µF · 450 V reservoir
capacitor (C7, marked 380 V in the table), which supplies the output
transformer primary directly. From there, two 1 W dropper resistors step the
supply down:

- **R12 (10 kΩ · 1 W)** to C6 (10 µF · 450 V), feeding the 6V6 screen grid
  (printed 350 V).
- **R10 (22 kΩ · 1 W)** to C5 (10 µF · 450 V), feeding both 220 kΩ preamp
  plate loads (R4 and R8). No voltage is printed for this rail.

There is no filter choke and no standby switch. The factory schematic draws a
dashed line beside the power transformer's core, taken to ground: the usual
sign for an electrostatic shield, though the drawing does not label it.

## What the printed voltages say

Gibson's table gives DC voltages to chassis, read with an 11 MΩ VTVM. An 11 MΩ
meter loads even the 220 kΩ preamp plates by well under 1%, so no meter-loading
correction is needed.

- **One hand-lettering typo:** the V3 row of the factory voltage table reads
  "6V3" right above "5Y3", where the tube-location chassis diagram on the same
  sheet clearly reads "6V6".
- **Self-consistency:** the preamp figures close closely on the printed
  resistors. At 1.5 V across 2.2 kΩ (and 2.2 kΩ in parallel with 47 kΩ on the
  driver), each triode passes roughly 0.68–0.71 mA, or 1.40 mA together. That
  current puts about 150 V across each 220 kΩ load above the 165 V plates
  (roughly 315 V at C5) and 31 V across R10 (22 kΩ), predicting 346 V at the
  screen node against the printed 350 V.
- **Simulation comparison:** starting from the printed 380 V at the C7
  reservoir, each charted voltage lands within about 6% of Gibson's table. The
  6V6 plate is not a test: its 375 V sets our winding-resistance estimate. The
  second triode's plate and cathode are furthest off, both 6% low. The largest
  gap in volts is at the 6V6 screen (simulated near 332 V against the printed
  350 V), because the 6V6 model draws roughly 3.5 mA of screen current here
  where the chart's 30 V drop across R12 implies about 1.6 mA.

## Designators, pin numbers and heaters

On the factory drawing, every passive part carries sequential reference
designators (`R1–R12`, `C1–C7`, `T1`, `T2`, `SP1`), and this page keeps all of
them — including `R5` for the volume potentiometer. Gibson's sheet numbers the
two halves of the single 12AX7 separately as `V1` and `V2`, the 6V6 as `V3`,
and the 5Y3 as `V4`. On this site's redrawn schematic and parts list, the three
physical sockets are `V1` (`V1A`/`V1B`, 12AX7), `V2` (6V6GT) and `V3`
(`V3A`/`V3B`, 5Y3GT).

The factory sheet omits tube pin numbers altogether. The pins on this site's
schematic are the tubes' standard ones, and which half of the 12AX7 serves as
the first stage is our choice; the drawing does not say. The power
transformer's heater winding leaves as two arrowed leads lettered "HTRS" with a
pilot lamp across them (neither the winding voltage nor the lamp number is
printed). Inside the first triode symbol, a heater filament is drawn with one
leg grounded to chassis, which suggests that one side of the heater line is
grounded; it does not say which side. The sheet shows no other heater wiring
and no board layout, so this page carries no board-layout drawing and no
checked heater declaration.

## Mains

The factory schematic shows a two-prong 117 V 50–60 Hz plug (a typed note
allows 105–125 V) with a toggle on/off switch in one leg and a fuse in the
other, 1 A type 3AG at most. No capacitor is drawn from either mains leg to
chassis. A modern build should still use a grounded three-wire mains cord with
the fuse and switch on the hot side.
