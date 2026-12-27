# G-12 — Gemini I G-12-style, factory sheet dated 6-68

Ampeg's Gemini I is a two-channel guitar combo with reverb, tremolo, a 7199 driver and split-load inverter, and a pair of 7591 output tubes on a silicon bridge. This page documents the factory drawing whose date box reads 668. A second official G-12 sheet, marked 267, is a different revision and is not mixed in here.

## What the drawing is

The title block reads MODEL G 12, U.S. PATENT 3388257, with the tube-location strip 7591 7591 7199 12AX7 12AX7 / 6CG7 12AX7. It is drawn by C.W. and dated 668. The drawing-number box is partly legible (its leading digit is lost on the published scan), so the number is not guessed. The notes set the measurement conditions: DC voltages with no signal inserted, read with a 20,000 Ω/V meter; capacitors in µF and 400 V unless stated; resistors ½ W 10% unless stated.

The supply rails are printed A 365 V, B 355 V, C 345 V, D 280 V and E 260 V. Both 7591 plates read 360 V, the screens 355 V, and the shared cathode 15 V.

## Signal path

Each channel has a Bright jack and a Normal jack into its own 12AX7. The first stage uses a 270 kΩ plate load and a 5.6 kΩ cathode; the second uses 150 kΩ and 3.3 kΩ. A Volume control sits between the two stages, with an Ultra High switch that bleeds 500 pF from the top of the pot to the wiper.

Channel 1 then meets the tremolo Intensity control and the optical coupler. Channel 2 goes straight into its tone network. Each channel has its own PEC-UNIT 6470000: a printed pack of 220 kΩ, 470 pF, 0.001 µF, 0.01 µF, 22 kΩ and 0.0047 µF, with Bass and Treble pots on the pack's pins. A 120 kΩ resistor sits between the Bass wiper node and the Treble wiper. The two channel outputs mix through 270 kΩ resistors onto the 7199 pentode grid, together with the reverb return.

## The 7199

The pentode half is the mixer and driver. Its plate load is 270 kΩ from the 280 V rail, with 500 pF to ground. The screen is a 470 kΩ / 150 kΩ divider, bypassed to the cathode. The cathode is 2.2 kΩ, and the 270 kΩ feedback resistor returns to the speaker winding. The plate reads 120 V and the cathode 1.5 V.

The triode half is a split-load phase inverter. Plate and cathode loads are both 47 kΩ. The grid is biased from the 280 V rail by 3.9 MΩ over 1.5 MΩ. The sheet prints 190 V at the plate and 84 V at the cathode. The pentode and triode are coupled by 0.02 µF; they are not DC-coupled.

## Output stage and supply

The two 7591 grids take the inverter through 0.1 µF couplers, 1 kΩ stoppers and 150 kΩ leaks to ground. Screens sit on the 355 V rail with no individual screen resistors. Both cathodes share 140 Ω · 10 W, bypassed by 25 µF · 25 V. The output transformer is lettered OT 151A into an 8 Ω speaker.

The rectifier is four silicon diodes lettered 800 PIV .6A F8 (4). Filter cans are 70/40/40 µF · 450 V and 20/20 µF · 450 V. Droppers are 470 Ω · 2 W, 1 kΩ · 10 W, 10 kΩ · 2 W and 10 kΩ · 1 W.

## Reverb, tremolo and after-beat

Reverb is sent from channel 1 only. A 6CG7 drives the tank: 120 kΩ from the 280 V rail, then 10 kΩ · 5 W from the 345 V rail. The recovery stage is half a 12AX7, returned through a 500 kΩ Dim control into the 7199 mixer.

Tremolo is a phase-shift oscillator on the other half of that 12AX7, driving a CL1110-M lamp/LDR module (#6440021). The LDR sits across the channel-1 Intensity control. After-beat switches a leg off the lamp node: 1.5 MΩ in parallel with 0.22 µF, then 22 kΩ to the switch and ground. The sheet prints that half twice: 190 V OFF / 130 V ON at the plate and 3 V OFF / 1.5 V ON at the cathode. The OFF readings are the oscillator stopped by the foot switch, which opens its cathode return; running, it has no single DC operating point. That half is left out of the DC simulation.

## Abstractions

The PEC packs are drawn as dashed outlines of discrete parts. The factory sheet letters the values and the pin numbers, and does not letter designators on those internals; this page assigns sequential numbers and says so in the parts list. The lamp/LDR is a sealed optical module: it is drawn and listed, and it is not given a SPICE model. The reverb tank is drawn as the 'C' UNIT with IN and OUT terminals. Heaters, the hum-balance pot, the polarity switch and the mains side are listed and not simulated.

The drawing marks no clockwise end on any control, so the directions in our schematic are our reading: clockwise gives more volume, bass, treble and reverb, a deeper Intensity and a faster Speed.

The polarity switch connects C24, a 0.047 µF · 1000 V capacitor to ground, to either mains lead. It predates grounded three-wire practice. Do not build it.

No board layout is published with this drawing, so this page has no layout drawing.

## Operating point

The DC simulation drives the printed 365 V rail and derives the other rails through the drawing's droppers. Charted stage voltages are compared at the era's ±20% convention. The 7591 plates are reported against the driven rail rather than the printed 360 V, because the output-transformer winding resistance is not modelled. 
