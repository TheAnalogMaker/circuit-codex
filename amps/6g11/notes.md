# 6G11 — Brown Vibrolux-style

The 6G11 is a nominal 30 W two-channel 1×12-inch combo built between 1961 and 1963 (production window, cabinet format and wattage per Mojotone's Fender Field Guide; none are printed on the factory drawing). Every component value, socket pin assignment and printed voltage on this page comes from the two-page Fender "Vibrolux" Model 6G11 drawing (code I-FA, marked "P/B"): the schematic and the layout.

## Circuit overview

Both channels follow the same two-stage shape around a 7025 (a low-noise 12AX7). Each channel has two switched input jacks with individual 68 kΩ stoppers and a 1 MΩ leak from jack 1's tip to ground; with nothing plugged in, jack 1's normalling contact grounds its tip (shorting the 1 MΩ resistor) and jack 2's contact ties jack 2's tip to jack 1's. Each input stage uses a 100 kΩ plate load off the +275 V rail and a 1.5 kΩ cathode resistor bypassed by 25 µF · 25 V. On the Normal channel (V1A), a 0.003 µF capacitor shunts the plate load to roll off highs; the Bright channel (V2A) omits that shunt.

Between the input and recovery stages sits a tapped-ladder tone stack. A 100 kΩ slope resistor feeds two shunt branches: 0.05 µF to the foot of the 250 kΩ-A Bass rheostat (returned to ground through 6.8 kΩ), and 0.1 µF to the 70 kΩ tap on a 350 kΩ Treble potentiometer. A 250 pF capacitor feeds the Treble control's hot lug, and its cold lug bleeds to ground through 0.005 µF. On the layout page, both Bass potentiometers wire only the wiper (to the 70 kΩ tap / 0.1 µF node) and the counter-clockwise lug (to the 6.8 kΩ / 0.05 µF foot), leaving the clockwise lug bare. The Treble wiper feeds a 1 MΩ-A Volume control; the Bright channel adds a 47 pF bright capacitor from the Volume control's hot lug to its wiper.

Both recovery stages (V1B and V2B) use 100 kΩ plate loads and share a single 820 Ω cathode resistor bypassed by 25 µF · 25 V (marked "B" on the schematic). Each channel feeds a 220 kΩ mixing resistor into the 0.005 µF coupler to the phase inverter.

The phase inverter (V4, 12AX7) is a long-tailed pair fed from the +310 V rail, with an 82 kΩ · 5% hot plate load, a 100 kΩ · 5% cold plate load and a 100 pF damping capacitor across the plates. Its joined cathodes drop through 820 Ω to the tail junction (the 1 MΩ grid-leak return), then 6.8 kΩ to the feedback node and 1.5 kΩ to ground. A 56 kΩ negative-feedback resistor runs from the speaker hot line to that feedback node, and a 0.1 µF · 200 V capacitor couples it to V4B's grid.

The output stage is a pair of fixed-biased 6L6GC tubes (V5 and V6) with grounded cathodes, 220 kΩ · 5% grid leaks straight to the −45 V bias line (no grid stoppers are drawn), and 470 Ω · 1 W screen stoppers fed from the +364 V post-choke node (marked "A"). The output transformer carries factory label "TR3-45217" and drives a main shorting speaker jack in parallel with an extension speaker jack.

## Power and bias supply

The mains side has an SPST AC power switch in one lead, a 2 A fuse in the other, and a two-position SPDT ground switch with a 0.05 µF · 600 V capacitor to chassis on the cord side of both. There is no standby switch. A 6.3 V pilot light sits across the centre-tapped 6.3 V heater winding.

The power transformer ("TR1-125P6A") feeds a GZ34 full-wave rectifier (V7) off a 330-0-330 V AC winding (printed on the layout page only). Two parallel 16 µF · 450 V capacitors filter the +365 V reservoir feeding the output transformer's centre tap. A filter choke ("TR2-125C3A", inductance not printed) drops to the +364 V screen node with a 16 µF · 450 V capacitor, followed by two 10 kΩ · 1 W droppers to the +310 V phase-inverter rail and the +275 V preamp rail (each filtered by 16 µF · 450 V).

The fixed-bias supply taps one 330 V AC leg (GZ34 pin 4 on the layout) through a 100 kΩ · 5% resistor and a rectifier diode (both pages draw a plain diode symbol with "+" / cathode toward the resistor and "−" / anode toward the bias line; no diode material is printed). A 25 µF · 50 V filter capacitor (positive lead to ground) and a 43 kΩ · 5% bleeder set the −45 V line. With 365 V on the plates, 364 V on the screen supply and −45 V on the grids, the output-tube model settles at 12.7 mA plate current per tube (4.6 W idle dissipation).

## Tremolo

The bias-vary tremolo uses one 12AX7 (V3). V3A is a phase-shift oscillator (470 kΩ plate load off the +364 V node, 4.7 kΩ cathode resistor bypassed by 25 µF · 25 V, and a 0.02 / 0.01 / 0.01 µF ladder). The 3.5 MΩ-RA Speed control (wiper strapped to the counter-clockwise lug on the layout) sits in series with a 100 kΩ resistor to ground at the 0.02 / 0.01 µF junction. The tremolo pedal jack connects to the 0.01 / 0.01 µF / 1 MΩ node, so closing the external footswitch grounds that node and stops oscillation. Neither page draws the jack's ground connection; the sleeve is grounded here because the pedal needs it. V3B is a direct-coupled cathode follower whose plate sits on the post-choke screen node and whose cathode loads into 470 kΩ to ground. From V3B's cathode, a 220 kΩ resistor in series with a 0.1 µF capacitor feeds the clockwise lug of the 250 kΩ-A Intensity control; its counter-clockwise lug sits on the −45 V supply and its wiper feeds the 6L6GC bias junction, shunted to ground by a 0.05 µF · 200 V capacitor.

Both sections of V3 are excluded from the DC operating-point model: a running oscillator has no static DC point, and V3B's grid connects directly to V3A's plate. Both tap the driven +364 V screen node, so leaving them out does not shift any modelled node. Both pages print +190 V at V3A's plate / V3B's grid, +1.7 V at V3A's cathode and +200 V at V3B's cathode. At V3B's plate the schematic prints +364 V and the layout +365 V.

## Schematic vs. layout differences

- **Bass potentiometers (`VR1`, `VR4`):** the schematic draws each 250 kΩ-A Bass control as a plain variable resistor between the tap node and the 6.8 kΩ / 0.05 µF foot, without showing how the wiper is wired. The layout wires only the wiper (to the 70 kΩ tap / 0.1 µF node) and counter-clockwise lug (to the 6.8 kΩ / 0.05 µF foot), leaving the clockwise lug bare.
- **Speed potentiometer (`VR7`):** the schematic draws a generic variable resistor in series with 100 kΩ to ground; the layout explicitly straps the wiper to the counter-clockwise lug (100 kΩ to ground).
- **Intensity shunt capacitor (`CINT`):** the layout prints ".05 200" (0.05 µF · 200 V); the schematic prints ".05" with no rating.
- **Tremolo follower plate (V3B):** the schematic ties it to the boxed A node and prints +364 V. The layout prints +365 V (the last figure is filled in and is probably a 5) on a lead that enters through its own chassis hole, without showing where the lead starts. This page follows the schematic.
- **Poorly formed figures:** the last figure of the Normal channel's plate-load capacitor (`CS1`) is hard to read on both pages; 0.003 µF is the best reading. The schematic's Bright Treble value (`VR5`) could pass for 360K; the layout prints 350K for both channels.
- **6L6GC screen voltages:** both pages print +365 V on both 6L6GC plates and +364 V on the post-choke screen supply (at boxed A on the schematic, at pin 6 of both output sockets on the layout). The layout additionally prints +363 V directly at pin 4 (screen grid) of both 6L6GC sockets; the schematic prints no voltage at pin 4.
- **Filter-capacitor pan:** the schematic draws all five 16 µF · 450 V filter capacitors (including the two parallel reservoir ones), choke TR2 and both 10 kΩ · 1 W droppers; on the layout they sit off-board in the external filter pan and only the interconnecting leads enter the board.
- **Bias diode placement:** both pages match electrically (cathode "+" toward the 100 kΩ · 5% resistor, anode "−" toward −45 V); the layout reverses the left-to-right flow of the bias board so the diode points left toward the 100 kΩ resistor rather than right as on the schematic.
- **Page-only markings:** the layout alone prints "330 V. AC" on each HT leg, "AC CORD-117 VOLTS AC", "SPKR." / "EXT. SPKR." (with green and black wire colours) and the socket pin numbers. The schematic alone prints the part-number box ("TR1-125P6A", "TR2-125C3A", "TR3-45217") and the patent line ("CIRCUIT PATENT #2817708").

## Operating-point check

The drawing's notice states that voltages are read to ground with an electronic voltmeter, ±20%. With the +365 V reservoir, +364 V screen node and −45 V bias line driven, both derived rails and the thirteen other charted nodes land inside 8.5% of the printed values — +307.3 V vs. +310 V (0.9%) on the phase-inverter rail, +270.5 V vs. +275 V (1.6%) on the preamp rail, +176.5 V to +180.3 V vs. +180 V on the four 7025 plates, +1.4 V vs. +1.3 V on the input cathodes, +1.5 V vs. +1.5 V on the shared recovery cathode, +221.5 V / +213.8 V vs. +225 V / +215 V on the phase-inverter plates, +18.0 V / +16.4 V vs. +19 V / +17.3 V on the phase-inverter cathode and tail junction, and +364.0 V vs. +363 V (0.3%) on both 6L6GC screens. Neither page prints a voltage at pin 5 of either 6L6GC; −45 V is printed on the bias line (`NBIAS`) feeding the 220 kΩ · 5% grid leaks.

## Socket pin assignments

On the layout page, all four nine-pin preamp sockets place the first section in circuit order (V1A, V2A, V3A, V4A) on pins 1, 2 and 3, and the second section (V1B, V2B, V3B, V4B) on pins 6, 7 and 8. The redrawn schematic declares those unit assignments explicitly so every printed pin number matches the layout sheet.
