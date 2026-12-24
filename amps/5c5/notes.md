# 5C5 — TV-front Tweed Pro-style

A cathode-biased TV-front tweed Pro-Amp from the transition out of octal `6SC7`
preamp and phase-inverter tubes into miniature `12AY7` and `12AX7` bottles. Two
matched input channels feed a wiper-fed volume mixer, a single-knob tone blend,
a voltage-divider paraphase phase inverter, and a pair of `6L6G` output tubes
powered by a `5U4G` rectifier with no filter choke.

## What the factory sheets print

- **Two versions of one circuit.** Both pages draw octal `6SC7` tubes and give
  `12AY7`, `12AY7` and `12AX7` in parentheses for the latest models. The layout
  page adds that the circuit is the same. This page draws that latest version;
  an earlier amp has a `6SC7` in each of the three positions. The heaters run at
  6.3 V in both. The layout page chains every tube except the rectifier from
  the 6.3 V winding, with one side grounded to the chassis; the `5U4G` has its
  own 5 V winding.
- **No voltages.** Neither page prints a voltage reading, although the layout
  page carries Fender's usual ±20 % voltmeter notice.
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
  tapers or direction of rotation, resistor wattages other than `250 Ω · 10 W`,
  resistor tolerances, capacitor polarity, voltage ratings for `CT2` (500 pF) or
  `CFP` (100 pF), speaker size or impedance, pilot-lamp bulb type, transformer
  ratings, amplifier wattage, or production dates. Clockwise and
  counter-clockwise above are inferred: turning a volume control down has to
  bring its wiper to the grounded end. Channel 1 here is the one with the
  500 pF capacitor.
- **Dates and power.** The Mojotone field guide cited in the sources gives the
  TV-front Pro 1947–1953, 18–25 W and a single 15-inch speaker. The 1951–1953
  span and the 20 W figure on this page are our choices inside those ranges.

## Differences between schematic (page 1) and layout (page 2)

- **Speaker jacks.** Page 1 draws only one speaker jack — a shorting jack on
  the output transformer secondary with a mated speaker plug leading to the
  speaker. Page 2 draws two jacks joined at the tip: the speaker jack (tip
  shorted to ground when unplugged) and an extension speaker jack with no
  shorting contact, and notes that early models have only one. It does not draw
  the extension jack's ground side; we ground it.
- **Pilot lamp.** Page 2 draws it with a single terminal, on the ungrounded
  green 6.3 V heater lead that runs on to `6L6G` pin 7. The chassis return in
  our schematic is ours. Page 1 omits the lamp.
- **Feedback note (layout only).** Page 2 notes that later models have a 1 MΩ
  feedback resistor from the voice coil to the grid of the second `6L6G`.
  Neither page draws it or says which tube is the second, so our schematic
  leaves it out.
- **Transformer numbers vs. wire colors.** Page 1 labels the power transformer
  `6516` and the output transformer `1846`. Page 2 omits both part numbers and
  labels the power-transformer leads by color (black primary, red HT,
  red-yellow center tap, yellow 5 V rectifier filament, green 6.3 V heater).
  On the output transformer it marks only the center-tap lead, red.
- **Capacitor details.** Page 2 specifies `"600 VOLTS"` on the 0.005 µF tone
  capacitor (`CT1`) and `"MICA"` on the 500 pF treble-pass capacitor (`CT2`);
  page 1 prints `".005"` and `".0005"` without voltage or dielectric markings.
- **Input jack ground contacts.** Page 1 joins each pair of input jacks with a
  shared vertical shorting bar to ground. Page 2 draws an individual
  ground-shorting arrow on each of the four jacks, with the rightmost jack
  ground bus feeding the `5 MΩ` leak ground junction and the grounded `6SC7`
  pin 6 cathodes. Both arrangements ground every input tip when unplugged.
- **Socket pins.** Page 1 prints no tube pin numbers. Page 2 numbers octal
  sockets only, so its preamp and inverter pins belong to the `6SC7` version.
  Neither page shows a socket for the miniature tubes. The pin numbers on `V1`,
  `V2` and `V3` in our schematic are those of the `12AY7` and `12AX7`, and which
  half of each tube does which job is our choice. Do not use the octal numbers
  on a miniature socket.

| Stage | Our schematic, `12AY7` or `12AX7` pins (plate, grid, cathode) | Fender layout, `6SC7` pins (plate, grid, cathode) |
|---|---|---|
| `V1` and `V2`, both halves in parallel | 6, 7, 8 and 1, 2, 3 | 2, 3, 6 and 5, 4, 6 |
| `V3A`, driven half | 6, 7, 8 | 5, 4, 6 |
| `V3B`, inverting half | 1, 2, 3 | 2, 3, 6 |

On page 2, `V3A` drives the right-hand `6L6G` socket (`V4`) and the 250 kΩ /
6.8 kΩ divider that feeds `V3B`; `V3B` drives the left-hand one (`V5`). The
100 pF capacitor (`CFP`) sits directly across the two plates. Pins 1 and 8 of
each `6SC7`, and pins 1 and 2 of each `6L6G`, are strapped together and
grounded.

## Operating-point simulation and caveats

Because neither factory page prints a high-tension voltage or voltage chart,
the simulation drives the reservoir node (`B+1`) at **390 V** — the printed
reservoir figure of a later Pro, the `5E5-A`. That is a different circuit, with
fixed bias and a filter choke, so a real 5C5 may well differ. All downstream
nodes are simulated, and nothing has been compared with a published voltage.

At `B+1` = 390 V, the screen rail (`B+2`) drops to about 306 V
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
  maximum voltage and dissipation ratings than later `5881` and `6L6GC` tubes,
  so these figures do not show that a `6L6G` is within its limits.

## Safety note

Both factory pages place a 0.05 µF · 600 V capacitor (`CGND`) from the fused
side of the AC primary to the chassis (with no ground switch) and show a
two-wire mains cord. Do not build that mains arrangement: it predates grounded
three-wire practice.
