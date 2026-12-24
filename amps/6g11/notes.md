# 6G11 — Brown Vibrolux-style

The 6G11 is a 30 W two-channel combo built between 1961 and 1963. Every component value and printed voltage on this page comes from the two-page Fender "Vibrolux" Model 6G11 drawing (code I-FA, marked "P/B"): the schematic and the layout.

## Circuit overview

Both channels follow the same two-stage shape around a 7025 (a low-noise 12AX7). Each channel offers two input jacks with individual 68 kΩ stoppers and a 1 MΩ leak from jack 1's tip to ground. The input stage uses a 100 kΩ plate load off the +275 V rail and a 1.5 kΩ cathode resistor bypassed by 25 µF · 25 V. On the Normal channel (V1A), a 0.003 µF capacitor shunts the plate load to roll off highs; the Bright channel (V2A) omits that shunt.

Between the input and recovery stages sits a tapped-ladder tone stack. A 100 kΩ slope resistor feeds two shunt branches: 0.05 µF to the foot of the 250 kΩ-A Bass rheostat (returned to ground through 6.8 kΩ), and 0.1 µF to the 70 kΩ tap on a 350 kΩ Treble potentiometer. A 250 pF capacitor feeds the Treble control's hot lug, and its cold lug bleeds to ground through 0.005 µF. The Treble wiper feeds a 1 MΩ-A Volume control; the Bright channel adds a 47 pF bright capacitor from the Volume control's hot lug to its wiper.

Both recovery stages (V1B and V2B) use 100 kΩ plate loads and share a single 820 Ω cathode resistor bypassed by 25 µF · 25 V (marked "B" on the schematic). Each channel feeds a 220 kΩ mixing resistor into the 0.005 µF coupler to the phase inverter.

The phase inverter (V4, 12AX7) is a long-tailed pair fed from the +310 V rail, with an 82 kΩ · 5% hot plate load, a 100 kΩ · 5% cold plate load and a 100 pF damping capacitor across the plates. Its joined cathodes drop through 820 Ω to the tail junction (the 1 MΩ grid-leak return), then 6.8 kΩ to the feedback node and 1.5 kΩ to ground. A 56 kΩ negative-feedback resistor runs from the speaker hot line to that feedback node, and a 0.1 µF · 200 V capacitor couples it to V4B's grid.

The output stage is a pair of fixed-biased 6L6GC tubes (V5 and V6) with grounded cathodes, 220 kΩ · 5% grid leaks straight to the −45 V bias line (no grid stoppers are drawn), and 470 Ω · 1 W screen stoppers fed from the +364 V post-choke node (marked "A"). The output transformer carries factory label "TR3-45217".

## Power and bias supply

The power transformer ("TR1-125P6A") feeds a GZ34 full-wave rectifier (V7) off a 330-0-330 V AC winding (printed on the layout page only). Two parallel 16 µF · 450 V capacitors filter the +365 V reservoir feeding the output transformer's centre tap. A filter choke ("TR2-125C3A", inductance not printed) drops to the +364 V screen node with a 16 µF · 450 V capacitor, followed by two 10 kΩ · 1 W droppers to the +310 V phase-inverter rail and the +275 V preamp rail (each filtered by 16 µF · 450 V).

The fixed-bias supply taps one 330 V AC leg through a 100 kΩ · 5% resistor and a rectifier diode (both pages draw a plain diode symbol with "+" toward the resistor and "−" toward the bias line; no diode material is printed). A 25 µF · 50 V filter capacitor (positive lead to ground) and a 43 kΩ · 5% bleeder set the −45 V line. With 365 V on the plates, 364 V on the screens and −45 V on the grids, the output-tube model settles at 12.7 mA plate current per tube (4.6 W idle dissipation).

## Tremolo

The bias-vary tremolo uses one 12AX7 (V3) and carries the patent notice "CIRCUIT PATENT #2817708" on the schematic page. V3A is a phase-shift oscillator (470 kΩ plate load off the +364 V node, 4.7 kΩ cathode resistor bypassed by 25 µF · 25 V, and a 0.02 / 0.01 / 0.01 µF ladder with a 3.5 MΩ-RA Speed control and 100 kΩ end resistor). V3B is a direct-coupled cathode follower whose plate sits on +364 V and whose cathode loads into 470 kΩ to ground. A 0.1 µF capacitor and 220 kΩ resistor feed the 250 kΩ-A Intensity control in the −45 V bias line, with a 0.05 µF · 200 V capacitor from its wiper to ground.

Both sections of V3 are excluded from the DC operating-point model: a running oscillator has no static DC point, and V3B's grid connects directly to V3A's plate. Both tap the driven +364 V screen node, so leaving them out does not shift any modelled node. The schematic prints +190 V at V3A's plate / V3B's grid, +1.7 V at V3A's cathode, +364 V at V3B's plate and +200 V at V3B's cathode.

## Schematic vs. layout differences

- **6L6GC plate voltages:** the schematic prints +365 V on both plates. The layout prints +365 V on the left 6L6GC plate (pin 3) and +363 V on the right plate (pin 3).
- **6L6GC screen voltages:** the layout labels pin 4 as +365 V and pin 6 (the tie point feeding the 470 Ω · 1 W resistor from node A) as +364 V on both output sockets. The schematic prints +364 V at node A.
- **Intensity shunt capacitor:** the layout clearly prints ".05-200" (0.05 µF · 200 V). The schematic omits the voltage rating and the last digit is slightly blotted (".05" or ".06").
- **Bias diode drawing orientation:** both pages match electrically ("+" toward the 100 kΩ · 5% feed, "−" toward −45 V). The schematic points the diode right (toward the resistor); the layout points it left (toward the −45 V line).
- **Ground switch:** the schematic draws a two-position SPDT switch on the mains cord; the layout draws a three-lug slide switch with the 0.05 µF · 600 V capacitor from the centre lug to ground.
- **Page-only markings:** the layout alone prints "330 V. AC" on each HT leg, "AC CORD-117 VOLTS AC", and "SPKR." / "EXT. SPKR." (with green and black wire colours). The schematic alone prints the part-number box ("TR1-125P6A", "TR2-125C3A", "TR3-45217") and the patent line.

## Operating-point check

The drawing's notice states that voltages are read to ground with an electronic voltmeter, ±20%. With the +365 V reservoir, +364 V screen node and −45 V bias line driven, both derived rails and all fifteen charted tube-pin nodes land inside 8.5% of the printed values — +307.3 V vs. +310 V (0.9%) on the phase-inverter rail, +270.5 V vs. +275 V (1.6%) on the preamp rail, +176.5 V to +180.3 V vs. +180 V on the four 7025 plates, +1.4 V vs. +1.3 V on the input cathodes, +1.5 V vs. +1.5 V on the shared recovery cathode, +221.5 V / +213.8 V vs. +225 V / +215 V on the phase-inverter plates, and +18.0 V / +16.4 V vs. +19 V / +17.3 V on the phase-inverter cathode and tail junction.

## Socket pin assignments

On the layout page, all four nine-pin preamp sockets place the first section in circuit order (V1A, V2A, V3A, V4A) on pins 1, 2 and 3, and the second section (V1B, V2B, V3B, V4B) on pins 6, 7 and 8. The redrawn schematic declares those unit assignments explicitly so every printed pin number matches the layout sheet.
