# 5C5 — TV-front Tweed Pro-style

A cathode-biased TV-front tweed Pro-Amp from the transition out of octal `6SC7`
preamp and phase-inverter tubes into miniature `12AY7` and `12AX7` bottles. Two
matched input channels feed a wiper-fed volume mixer, a single-knob tone blend,
a voltage-divider paraphase phase inverter, and a pair of `6L6G` output tubes
powered by a `5U4G` rectifier with no filter choke.

## What the factory sheets print

- **Tube transition note.** Both pages letter the two preamp tubes
  `"6SC7 (12AY7)"` and the phase inverter `"6SC7 (12AX7)"`. The schematic adds
  `"NOTE - LATEST MODELS USE 12 VOLT GLASS MINIATURES IN PLACE OF 6SC7s, (SEE PARENTHESES)"`,
  and the layout carries the same wording. That `"12 VOLT"` phrase refers to
  the `12` prefix of the `12AY7` and `12AX7` tube numbers, not a 12 V heater
  supply: the schematic labels the filament winding
  `"TO ALL 6.3 VOLT FILAMENTS"`, and the layout chains every tube from the
  6.3 V winding with one side grounded to the chassis.
- **No voltage chart.** Neither page prints a single voltage reading. The
  layout page carries the standard boilerplate notice
  `"VOLTAGES READ TO GROUND WITH ELECTRONIC VOLTMETER. VALUES SHOWN + OR - 20%."`
  with no chart beside it.
- **No filter choke and two 10 kΩ droppers.** Both pages place two
  16 µF · 450 V capacitors in parallel at the rectifier output (32 µF total
  reservoir), then drop B+ through a 10 kΩ resistor to the `6L6G` screens
  (16 µF · 450 V) and a second 10 kΩ resistor to the phase inverter and preamp
  (16 µF · 450 V).
- **Wiper-fed mixer and tone blend.** Each channel's 0.1 µF · 600 V coupling
  capacitor drives the wiper of its 1 MΩ volume control rather than the top lug.
  One end of each volume pot goes to ground and the other joins the shared
  mixing node feeding `V3A`. The 1 MΩ tone control puts its wiper on that same
  mixing node, one end to ground through 0.005 µF · 600 V, and the other end
  back to Channel 1's coupler node through a 500 pF mica capacitor.

## Differences between schematic (page 1) and layout (page 2)

- **Layout-only production notes.** Page 2 adds two lines not found on page 1:
  `"EARLY MODELS HAVE ONLY ONE SPEAKER JACK."` and
  `"LATER MODELS HAVE 1 MEG. FEEDBACK RESISTOR FROM VOICE COIL TO GRID OF 2ND 6L6G."`
  Neither page draws that 1 MΩ feedback resistor.
- **Transformer numbers vs. wire colors.** Page 1 labels the power transformer
  `6516` and the output transformer `1846`. Page 2 omits both part numbers and
  labels the leads by color (black primary, red HT, red-yellow center tap,
  yellow 5 V rectifier filament, green 6.3 V heater).
- **Capacitor details.** Page 2 specifies `"600 VOLTS"` on the 0.005 µF tone
  capacitor and `"MICA"` on the 500 pF treble-pass capacitor; page 1 prints
  `".005"` and `".0005"` without voltage or dielectric ratings.
- **Input jack ground contacts.** Page 1 connects each pair of input jacks with
  a vertical shorting bar to ground. Page 2 draws an individual ground-shorting
  arrow on each of the four jacks, with the rightmost jack sleeve serving as
  the ground tie point for the `5 MΩ` leak junction and `6SC7` pin 6 cathodes.
- **Tube shell grounding.** Page 2 grounds pin 1 (the metal shell) of all three
  `6SC7` sockets, which is omitted on page 1.
- **Speaker jack wiring.** Page 2 draws the main speaker jack as a shorting
  jack (tip to ground when unplugged) wired in parallel with an open-circuit
  external speaker jack. Page 1 shows the same parallel arrangement with a
  plug-in speaker symbol.

## Operating-point simulation and caveats

Because neither factory page prints a high-tension voltage or voltage chart,
the simulation drives the reservoir node (`B+1`) at **390 V** — the printed
reservoir figure on the closest documented Pro circuit, the `5E5-A`. All
downstream nodes are simulated rather than checked against a chart.

The `10 kΩ` screen dropper sits cleanly within the `6L6G` family's ratings in
simulation: at `B+1` = 390 V, the screen rail (`B+2`) drops to about 306 V
(about 0.7 W in the dropper) and the shared `250 Ω · 10 W` cathode resistor
sits near 23.6 V (roughly 94 mA total cathode current, or about 16 W plate
dissipation per tube before winding resistance).

Two modeling caveats apply:

- **Grid-leak (contact-biased) preamp stages.** Both `V1` and `V2` ground their
  cathodes and return their grids through 5 MΩ leaks. Because this site's tube
  models do not include a grid-current path, the simulation holds those grids
  at 0 V instead of a small negative contact bias, pulling the simulated `P1`
  and `P2` plate nodes down near 27 V. In a real amplifier, contact bias
  raises those plates well above the simulated value and slightly reduces
  current through the second 10 kΩ dropper.
- **Output-tube model.** The `6L6G` pair is simulated with the `5881` model
  from the same 6L6 family; the original coke-bottle `6L6G` carries lower
  maximum voltage and dissipation ratings than later `5881` and `6L6GC` tubes.

## Safety note

The factory drawing places a 0.05 µF · 600 V capacitor from the fused side of
the AC primary to the chassis and shows a two-wire mains cord. Do not build
that mains arrangement: it predates grounded three-wire practice.
