# J-12 Jet — Ampeg, July 1961

Ampeg's J-12 Jet is a compact all-octal guitar combo with bias-modulated tremolo ahead of a cathode-biased pair of 6V6GT output tubes and a 5Y3GT rectifier. This page documents page 1 of the published two-page Ampeg PDF, headed `MODEL NO. J-12` and dated `JULY 1961`. Page 2 of that PDF covers a later `7591` / `12AX7` revision with solid-state rectification and photocell tremolo, and is not mixed in here; its title block carries `568` beside the drafter's initials, which we read as May 1968. The Jet name and 12 W rating come from the Universal Series history in the source list; the July 1961 drawing prints only `MODEL NO. J-12`.

## What the drawing is

The title block lists `Tube Location (from left to right): 6SL7 6SL7 6V6 6V6 5Y3`, with Ampeg's Industrial Park, Linden, New Jersey address. The sheet prints no reference designators, no wattage rating, no transformer part numbers, no capacitor voltage ratings, no pot tapers, no meter-loading note and no pin numbers on the 5Y3 rectifier. All sequential designators on this page are assigned here.

The `VOLTAGE MEASUREMENTS` table at lower right prints eleven DC readings: for the `6V6` pair, plate (`Ep`) 310 V, screen (`Es`) 300 V and shared cathode (`Ek`) 18 V; for the `6SL7 PHASE INV.` (V2), `Ep2` 140 V, `Ek3` 1.6 V, `Ep5` 135 V and `Ek6` 1.4 V; and for the `6SL7 TREMOLO & PREAMP` (V1), `Ep2` 110 V, `Ek3` 1.2 V (tremolo oscillator), `Ep5` 140 V and `Ek6` 1.8 V (preamp). No separate voltages are printed for supply rails A or C.

The 500 pF capacitor from V2A's plate to ground is printed `500` without a unit suffix (matching `500 MM` on V2B's grid), and the negative-feedback resistor is printed as a range, `F.B. 6-10K`, with no word on how a value was chosen. The `6` in that range and the `4` in V1's 140 V plate reading are broken in the scan, but both can still be read. The line from the 1 kΩ / 100 µF pair stops just short of the phase inverter's cathode wire; it is joined here, because the printed 1.4 V at pin 6 needs that path to ground.

## Signal path

Two plain tip-and-sleeve input jacks (neither drawn with switching contacts) feed the preamp half of the first 6SL7 (V1A, pins 4, 5 and 6) through 47 kΩ series mixing resistors and a 5.6 MΩ grid leak. The upper jack also carries a 47 kΩ resistor straight from its tip to ground on the jack side of its series resistor, lowering that jack's input resistance (and presenting 94 kΩ to ground across the grid node when using the lower jack). V1A runs a 120 kΩ plate load off rail C (140 V printed) over a 2.2 kΩ cathode resistor bypassed by 100 µF (1.8 V printed).

Its output couples through 0.02 µF to a 1 MΩ Volume control and Ampeg's single-knob Tone blend: the 500 kΩ Tone wiper sits on the Volume top lug, one end connects through 0.002 µF to the Volume wiper, and the other bleeds to ground through 0.01 µF. The Volume wiper feeds V2A's grid directly (no discrete grid-leak resistor; the Volume track provides the DC return).

## Tremolo

The other half of V1 (V1B, pins 1, 2 and 3) is a three-stage RC phase-shift oscillator with a 270 kΩ plate load off rail B (110 V printed), a 270 kΩ grid leak, and three 0.05 µF feedback capacitors: the first node returns to ground through 120 kΩ, and the second returns through 120 kΩ in series with the 500 kΩ Speed rheostat (whose unused top lug is left open). Its 1 kΩ cathode resistor returns to ground through a switch marked `TREMOLO SW.`, while its 25 µF bypass capacitor stays connected directly to ground — opening the switch removes the DC cathode path and cuts the oscillator off. The table prints 1.2 V at this cathode without saying whether the tremolo was on. The sheet does not say whether the switch is on the panel or a foot switch.

Unlike the Reverberocket R-12-R, the July 1961 J-12 has no tremolo Intensity control. The oscillator plate couples through 0.1 µF to a fixed 1 MΩ load resistor to ground, and that node (marked by a six-pointed star on the sheet) connects directly to the junction of both 270 kΩ output-tube grid leaks, varying the bias of the 6V6GT pair in phase. That 1 MΩ resistor is also the sole DC ground return for both output-tube grids.

## Phase inverter and output stage

The second 6SL7 (V2) is a floating-paraphase phase inverter with 120 kΩ plate loads off rail C (140 V on pin 2, 135 V on pin 5). An asymmetric 470 kΩ / 510 kΩ divider spans the two plates and couples through 0.02 µF to V2B's grid (pin 4), which returns to ground through 470 kΩ in parallel with 500 pF. V2A's plate also carries 500 pF to ground.

Negative feedback returns from the 8 Ω output-transformer secondary through a 6–10 kΩ resistor (`F.B. 6-10K`) to V2A's cathode (pin 3, 1.6 V printed), which sits above a 220 Ω resistor feeding the shared 1 kΩ / 100 µF cathode junction at V2B's cathode (pin 6, 1.4 V printed). The 0.2 V step between pin 3 and pin 6 is V2A's cathode current flowing through the 220 Ω feedback tail, and places V2A's plate about 5 V higher than V2B's — reproduced closely by both the printed table and the simulation.

Both plates couple through 0.02 µF to 1 kΩ grid stoppers and 270 kΩ grid leaks on the 6V6GT pair. Their screens tie directly to rail B (300 V printed), and both cathodes share 250 Ω · 10 W bypassed by 20 µF (18 V printed).

## Power supply

A 3 A fuse in the upper mains lead and a single-pole power switch in the lower lead feed the unmarked 117 V AC power transformer, with a 0.1 µF capacitor from the transformer side of the switch to chassis. The transformer supplies a 5 V rectifier filament winding, a centre-tapped high-voltage secondary to the 5Y3GT plates and a 6.3 V heater winding with a grounded tap. The 5Y3GT feeds three 20 µF filter capacitors: rail A directly to the output-transformer centre tap, rail B through 1 kΩ · 10 W, and rail C through 22 kΩ · 1 W.

## Simulation simplifications

- **Tremolo oscillator (V1B):** Excluded from the DC netlist because a running phase-shift oscillator has no single static operating point. Its 270 kΩ plate load is absent from rail B (~0.7 mA, under 1 V across R26).
- **Rectifier and transformers:** Rail A is driven at 310 V (the table's printed 6V6 plate voltage, since no separate voltage is printed at the rectifier or centre tap). Rails B and C are derived through R26 and R27. Output-transformer primary and secondary winding resistances are omitted, so both 6V6GT plates sit at 310 V and the feedback resistor returns to ground at DC.
- **Feedback resistor range:** R20 (`F.B. 6-10K`) is modelled at its 8 kΩ midpoint; across 6–10 kΩ, V2A's DC cathode shifts by roughly 0.01 V.
- **Volume potentiometer:** Represented as a grounded 1 MΩ DC track at mid-position for V2A's grid return.

The simulated 6SL7 plates come out 11 to 14 % above the printed ones (156 and 151 V against 140 and 135 V in the phase inverter, 160 V against 140 V in the preamp). The sheet does not settle why: it prints no voltage for rail C and does not name the meter, and either a lower rail or a meter loading the plates would pull the readings down.

No board layout is published with this sheet, so this page has no layout drawing. Still open: transformer part numbers and HV secondary voltage, capacitor voltage ratings, potentiometer tapers, and the factory meter-loading convention.
