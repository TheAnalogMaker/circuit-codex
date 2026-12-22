# R-12-R — Reverberocket R-12-R-style, May 1961

Ampeg's Reverberocket R-12-R is an all-octal guitar combo with built-in spring reverb and tremolo ahead of a cathode-biased pair of 6V6GT output tubes and a 5Y3GT rectifier. This page documents page 2 of the published two-page Ampeg PDF, headed `MODEL NO. R-12-R` and dated `MAY 1961`. Page 1 of that PDF covers the later R-12-RM and is not mixed in here.

## What the drawing is

The title block lists `6SL7 6SN7 6SN7 6SL7 6V6 6V6 5Y3`, with Ampeg's Woodside, New York address. The sheet prints no reference designators, no wattage rating, no transformer part numbers, no capacitor voltage ratings, no pot tapers, no speaker impedance and no meter-loading note. All sequential designators on this page are assigned here.

The printed supply rails are A 350 V, B 335 V, C 280 V, D 250 V, E 220 V and F 160 V (rail F omits the `V` suffix). Output plates are printed at 345 V and the shared 6V6GT cathode at 22 V.

One pin number is misprinted on the original drawing: the lower grid of the second 6SL7 (the floating-paraphase inverter) is labelled `9` on an 8-pin octal tube. Its plate and cathode are pins 5 and 6, so the grid is pin 4 (basing 8BD), and this redraw uses pin 4.

## Signal path

Three switched input jacks feed the first 6SL7 triode through 47 kΩ resistors and a 5.6 MΩ grid leak. The third jack carries a 470 kΩ resistor from its tip to ground, forming a lower-sensitivity input divider. That first stage runs a 120 kΩ plate load off rail C (180 V printed) over a 2.2 kΩ cathode bypassed by 100 µF (1.85 V printed).

Its output couples through 0.02 µF to a 1 MΩ Volume control and a single-knob Tone blend: the 500 kΩ Tone wiper sits on the Volume top lug, one end goes through 0.002 µF to the Volume wiper, and the other bleeds to ground through 0.01 µF.

The signal feeds the first half of the first 6SN7 (V2A), biased from rail F (160 V) with a 100 kΩ plate load (75 V printed) and a 3.3 kΩ cathode (3 V printed). From there the dry and wet paths split and recombine in the same bottle:

- **Dry path:** V2A's cathode couples through 22 kΩ straight to V2B's cathode (2.2 kΩ to ground, 3 V printed).
- **Reverb path:** V2A's plate couples through 0.01 µF to the reverb-driver grid (V3A, 100 kΩ leak). V3A runs a 5.6 kΩ plate load off rail D (220 V printed) over a 1.5 kΩ · 2 W cathode (7.8 V printed), with 0.01 µF to ground and 0.5 µF into the block labelled `ECHO`. The tank return feeds V3B's grid across a 33 kΩ load and an echo foot switch that mutes the return to ground. V3B uses a 47 kΩ plate load off rail F (100 V printed) and a 3.3 kΩ cathode bypassed by 10 µF (4.9 V printed), then feeds the 15 kΩ Dimension control through 0.01 µF. The Dimension wiper enters V2B's grid.

V2B (100 kΩ off rail E, 82 V printed) mixes both paths and drives the phase inverter through 0.01 µF (with 0.001 µF from plate to ground for high-frequency roll-off) and a 470 kΩ grid leak.

## Tremolo

The second half of V1 (6SL7) is a three-stage RC phase-shift oscillator using three 0.05 µF capacitors, a 500 kΩ Speed rheostat, a 270 kΩ grid leak and a 270 kΩ plate load off rail B (110 V printed). Its 1 kΩ cathode resistor returns to ground through a foot switch, bypassed by 25 µF. The sheet prints two cathode voltages: 0.8 V at minimum Speed and 0.05 V at maximum Speed. The oscillator output couples through 0.1 µF to the 1 MΩ Intensity control, whose wiper feeds directly onto V4A's grid node.

## Phase inverter and output stage

The second 6SL7 (V4) is a floating-paraphase phase inverter with 120 kΩ plate loads off rail C (175 V and 170 V printed). A 470 kΩ / 470 kΩ divider spans the two plates and feeds V4B's grid through 0.02 µF, with a 470 kΩ grid leak and 500 pF shunt to ground. V4A's plate also carries 500 pF to ground.

Negative feedback returns from the output-transformer secondary through 10 kΩ to V4A's cathode (pin 3, 1.85 V printed), which sits above a 220 Ω resistor to the shared 1 kΩ / 100 µF cathode junction (1.7 V printed). Unlike the later B-15N sheet, these printed cathode voltages are mutually consistent with the plate currents.

Both plates couple through 0.02 µF to 1 kΩ grid stoppers and 270 kΩ grid leaks on the 6V6GT pair. Their screens take rail B directly (335 V printed), and both cathodes share 250 Ω · 10 W bypassed by 20 µF (22 V printed).

## Power supply

A 2 A fuse and a power/ground switch (with a 0.1 µF line-to-chassis capacitor) feed the unmarked power transformer. The 5Y3GT rectifier feeds three 20 µF filter capacitors: rail A directly, rail B through 1 kΩ · 10 W, and rail C through 22 kΩ · 1 W. A second ladder off rail B drops through 10 kΩ · 5 W to rail D, 10 kΩ to rail E, and 22 kΩ to rail F, with no additional filter capacitors drawn on rails D, E or F.

## Simulation simplifications

- **Tremolo oscillator (V1B):** Excluded from the DC netlist because a running phase-shift oscillator has no single static operating point. Its 270 kΩ plate load is absent from rail B.
- **Reverb tank (ECHO):** Drawn as a block with no electrical model. Its send capacitor (0.5 µF) breaks any DC path from V3A to V3B.
- **Rectifier and transformers:** Rail A is driven at the printed 350 V; rails B–F are derived through the drawing's own droppers. Output-transformer primary and secondary winding resistances are omitted, so both 6V6GT plates sit on 350 V (versus 345 V printed) and the 10 kΩ feedback resistor returns to ground at DC.
- **Potentiometers:** Volume, Intensity and Dimension are represented as grounded DC tracks at mid-position where no discrete grid leak sits in parallel.

No board layout is published with this sheet, so this page has no layout drawing. This circuit is a draft pending review.
