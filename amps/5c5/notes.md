# 5C5 — TV-front Tweed Pro-style

A cathode-biased TV-front tweed Pro-Amp from the transition out of octal `6SC7`
preamp and phase-inverter tubes into miniature `12AY7` and `12AX7` bottles. Two
matched input channels feed a wiper-fed volume mixer, a single-knob tone blend,
a voltage-divider paraphase phase inverter, and a pair of `6L6G` output tubes
powered by a `5U4G` rectifier with no filter choke.

## What the factory sheets print

- **Tube transition note.** Both pages letter the two preamp tubes
  `"6SC7 (12AY7)"` and the phase inverter `"6SC7 (12AX7)"`. Schematic page 1
  adds `"NOTE - LATEST MODELS USE 12 VOLT GLASS MINIATURES IN PLACE OF 6SC7s, (SEE PARENTHESES)"`,
  and layout page 2 repeats the same wording (`"SAME CIRCUIT"`). That
  `"12 VOLT"` phrase refers to the `12` prefix of the `12AY7` and `12AX7` tube
  numbers, not a 12 V heater supply: page 1 labels the filament winding
  `"TO ALL 6.3 VOLT FILAMENTS"`, and page 2 chains every tube from the 6.3 V
  winding with one side grounded to the chassis.
- **No voltage chart.** Neither page prints a single voltage reading. Layout
  page 2 carries the standard boilerplate notice
  `"VOLTAGES READ TO GROUND WITH ELECTRONIC VOLTMETER. VALUES SHOWN + OR - 20%."`
  with no chart beside it.
- **No filter choke and two 10 kΩ droppers.** Both pages place two separate
  16 µF · 450 V capacitors in parallel at the rectifier output (32 µF total
  reservoir), then drop B+ through a 10 kΩ resistor to the `6L6G` screens
  (16 µF · 450 V) and a second 10 kΩ resistor to the phase inverter and preamp
  (16 µF · 450 V).
- **Wiper-fed mixer and tone blend.** Each channel's 0.1 µF · 600 V coupling
  capacitor drives the wiper of its 1 MΩ volume control rather than the top lug.
  The counter-clockwise lug of each volume pot goes to ground and the clockwise
  lug joins the shared mixing node feeding `V3A`. The 1 MΩ tone control puts
  its wiper on that same mixing node, its counter-clockwise lug to ground
  through 0.005 µF · 600 V (treble cut), and its clockwise lug back to Channel
  1's coupler node through a 500 pF mica capacitor (treble pass). All three
  lugs of all three pots are connected.
- **Unprinted details.** Neither factory page prints channel names (the panel
  controls are lettered `"TONE"`, `"VOLUME"`, `"VOLUME"` only), potentiometer
  tapers, resistor wattages other than `250 Ω · 10 W`, resistor tolerances,
  voltage ratings for `CT2` (500 pF) or `CFP` (100 pF), speaker size or
  impedance, pilot-lamp bulb type, transformer ratings, amplifier wattage, or
  production dates. The 1951–1953 span, 20 W nominal rating, and 15-inch
  speaker note come from the Mojotone TV-front Pro field guide cited in the
  sources.

## Differences between schematic (page 1) and layout (page 2)

- **Speaker jacks.** Page 1 draws only one speaker jack — a shorting jack on
  the output transformer secondary with a mated speaker plug leading to the
  speaker. Page 2 draws two jacks in parallel: `"SPKR JACK"` (tip shorted to
  ground when unplugged) and `"EXT. SPKR. JACK"` (open jack, no shorting
  contact), and adds the note `"EARLY MODELS HAVE ONLY ONE SPEAKER JACK."`
- **Pilot lamp.** Page 2 draws `"PILOT LITE"` connected to the ungrounded green
  6.3 V heater lead (chaining to `6L6G` pin 7, with chassis ground return).
  Page 1 omits the pilot lamp and prints only `"TO ALL 6.3 VOLT FILAMENTS"`.
- **Feedback note (layout only).** Page 2 adds the note
  `"LATER MODELS HAVE 1 MEG. FEEDBACK RESISTOR FROM VOICE COIL TO GRID OF 2ND 6L6G."`
  Neither page draws that 1 MΩ feedback resistor.
- **Transformer numbers vs. wire colors.** Page 1 labels the power transformer
  `6516` and the output transformer `1846`. Page 2 omits both part numbers and
  labels the leads by color (black primary, red HT, red-yellow center tap,
  yellow 5 V rectifier filament, green 6.3 V heater).
- **Capacitor details.** Page 2 specifies `"600 VOLTS"` on the 0.005 µF tone
  capacitor (`CT1`) and `"MICA"` on the 500 pF treble-pass capacitor (`CT2`);
  page 1 prints `".005"` and `".0005"` without voltage or dielectric markings.
  On page 1, the `0` in `.05-600` on the mains line cap is slightly open at the
  top, and on page 2 the `2` in `25 MFD. 25 VOLTS` beside `250 Ω · 10 W` is
  lightly clipped; both values read clearly on the opposite page.
- **Input jack ground contacts.** Page 1 joins each pair of input jacks with a
  shared vertical shorting bar to ground. Page 2 draws an individual
  ground-shorting arrow on each of the four jacks, with the rightmost jack
  ground bus feeding the `5 MΩ` leak ground junction and the grounded `6SC7`
  pin 6 cathodes. Both arrangements ground every input tip when unplugged.
- **Octal socket pinouts and shell grounding.** Page 1 prints no tube pin
  numbers. Page 2 draws eight-pin octal sockets for all six bottles, tying
  metal-shell pin 1 to the grounded heater pin on all three `6SC7` sockets
  (pin 8) and both `6L6G` sockets (pin 2). On the phase inverter (`V3`), page 2
  wires Triode 1 (pin 4 grid, pin 5 plate) as the upper input half driving the
  first `6L6G` and the 250 kΩ / 6.8 kΩ divider, Triode 2 (pin 3 grid, pin 2
  plate) as the lower inverting half fed from the divider tap and driving the
  second `6L6G`, common cathode on pin 6, and the 100 pF capacitor (`CFP`)
  directly across pins 2 and 5. On both preamp `6SC7` sockets (`V1` and `V2`),
  pins 2 and 5 (plates) are strapped across the socket, pin 6 (common cathode)
  is grounded, and each pair of inputs feeds pins 3 and 4. Because the redrawn
  schematic follows the parenthetical `12AY7`/`12AX7` miniature complement, it
  displays noval pin numbers rather than octal `6SC7` numbers.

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

Both factory pages place a 0.05 µF · 600 V capacitor (`CGND`) from the fused
side of the AC primary to the chassis (with no ground switch) and show a
two-wire mains cord. Do not build that mains arrangement: it predates grounded
three-wire practice.
