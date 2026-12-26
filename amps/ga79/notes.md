# Gibson GA-79 Stereo-style — Circuit Notes

The `GA-79` is a true dual-channel stereo guitar amplifier: two complete
preamplifiers, two cathodyne phase inverters, two cathode-biased push-pull
`6BQ5` (`EL84`) output pairs, and two separate output transformers and
speakers inside one chassis, powered from a separate solid-state Power Supply
Chassis over an eight-pin octal umbilical. A front-panel `STEREO / MONO`
switch bridges the two phase-inverter grids to run both output sides together
in mono.

Unlike the nine-tube `GA-79RVT` (which has spring reverb and uses a `7199`
and `12AU7`), this `GA-79` drawing carries four `6EU7` twin triodes
(`V1`–`V3`, `V6`) and four `6BQ5` pentodes (`V4`, `V5`, `V7`, `V8`), with
bias-modulated tremolo applied to **Channel 1 only** while Channel 2 remains
dry.

## Source and what it leaves open

All component values, tube designations (`V1`–`V8`), tube pin numbers, and
printed DC voltages come from Gibson's undated factory drawing titled `GA-79`
(see Sources). Bleed-through from the reverse side of the sheet shows
parts of the maker's name, `"KALAMAZOO"` and `"79 AMPLIFIER"`. No factory
wiring layout was available to compare beside the schematic. The drawing does
**not** print:

- a date or revision code; 1960–1961 is our estimate. RCA's `6EU7` data
  sheet is dated August 1960, and the `GA-79RVT` is listed from 1960 to 1967. We
  have no source for which of the two amplifiers came first;
- an output power rating; the 30 W figure in the header is our nominal estimate
  for two cathode-biased `2×6BQ5` pairs (matching the 30 W mono / two 15 W
  stereo sides rating published for the `GA-79RVT`);
- passive reference designators (the factory sheet letters only `V1`–`V8`;
  all passive designators here are our own codes);
- names for the `1 MΩ` and `2 MΩ` pots. Only `FREQ` and `DEPTH` are named;
  "Volume" and "Tone" are our names, from what the pots do;
- which way any control turns, or which contact of the `STEREO` jack is the tip.
  Every clockwise direction here is our reading. So is tip to Channel 1: that
  contact is drawn slightly deeper in the jack;
- resistor wattages, capacitor voltage ratings, rectifier diode part
  numbers ("silicon" is our assumption; the sheet shows only the diode symbol), transformer or choke part numbers, primary/secondary impedances,
  winding resistances, or speaker sizes and impedances;
- potentiometer tapers in words. An "A" stands beside each `1 MΩ` pot. The
  letters beside the `2 MΩ`, `500 kΩ` and `250 kΩ` pots are too blurred to read.

Two tremolo resistors need care:

- **`RP1` (`68 kΩ`)**: this resistor sits above the `500 kΩ` Frequency pot, and
  its digits run into its own symbol. We cannot read them with confidence.
  `68 kΩ` is our best guess; `51 kΩ`, the value printed at all four inputs, fits
  about as well. The choice hardly matters to the speed range: by calculation
  both give about 4 Hz to 7 Hz. Check the part in a real amplifier.
- **`RK3` (`1 kΩ`)**: the sheet clearly prints `1K`, but its own voltages point
  to a larger part. `122 V` at the plate means `(275 − 122) / 270 kΩ = 0.57 mA`,
  and `0.85 V` at that current needs about `1.5 kΩ`. We keep the printed value.

Remember that the `6EU7` (9LS basing) is **not** pin-compatible with a `12AX7`:
pins 1 and 2 carry the un-tapped `6.3 V` heater, pin 3 is unconnected, unit 2
sits on pins `4` (cathode), `5` (grid), and `6` (plate) — used here for Channel
1 (`V1A`, `V2A`, `V6A`) — and unit 1 sits on pins `7` (plate), `8` (grid), and
`9` (cathode) — used for Channel 2 (`V1B`, `V2B`, `V6B`) and the tremolo
oscillator (`V3B`).

## Signal path

### Five-jack stereo/mono input network and `V1`

Channel 1 has two mono jacks (`J1`, `J2`), Channel 2 has two mono jacks (`J4`,
`J5`), and a three-conductor `STEREO` TRS jack (`J3`, drawn as Tip section `J3a`
and Ring section `J3b`) sits between them for stereo instruments such as
Gibson's ES-345 and ES-355.

- Each mono jack feeds its channel's `V1` grid through a `51 kΩ` series
  resistor (`RIN1`/`RIN2` on Channel 1, `RIN3`/`RIN4` on Channel 2) and also
  operates an isolated normally-closed contact (`J1a`/`J2a`, `J4a`/`J5a`) that
  is separate from the tip.
- The stereo jack's two grounding contacts are small arrow marks on a blurred
  scan. We read them as contacts that close when the jack is empty.
- With **all jacks empty**, `J3a` and `J3b` normal both Stereo Tip and Ring to
  ground, and the closed `J1a`–`J2a` and `J4a`–`J5a` chains tie both `V1A` and
  `V1B` grids straight to ground for silent idle.
- With **only the Stereo jack plugged in**, `J3a` and `J3b` lift off ground and
  the still-closed `J1a`–`J2a` / `J4a`–`J5a` contacts bypass the `220 kΩ`
  mixing resistors (`RST1`, `RST2`), sending Stereo Tip straight to `V1A` grid
  and Stereo Ring straight to `V1B` grid against their `1 MΩ` grid leaks
  (`RG1`, `RG2`).
- Plugging into any mono jack (`J1`/`J2` or `J4`/`J5`) opens that channel's
  bypass chain, so the mono jack drives `V1` through `51 kΩ` while the Stereo
  jack remains isolated through `220 kΩ`.

Both halves of `V1` (`V1A` Channel 1, `V1B` Channel 2) and `V2` (`V2A`, `V2B`)
are identical common-cathode gain stages: `100 kΩ` plate loads off `+247 V`
(`BP3`) and `2.2 kΩ` cathodes bypassed by `20 µF`.

### Per-channel tone control, Phono jack, and Volume (`V1` to `V2`)

Each channel couples from `V1` plate through `0.02 µF` (`CC1A`/`CC1B`) into a
passive single-knob bridged-T tilt network ahead of its `1 MΩ` Volume control
(`VR2`/`VR4`):

- A `250 pF` treble path (`CT1A`/`CT1B`) bypasses two `150 kΩ` series resistors
  (`RT1A`/`RT2A`, `RT1B`/`RT2B`) straight to the Volume top lug, where an RCA
  `PHONO JACK` (`J6`, `J7`) also taps directly into the channel.
- A `0.01 µF` shunt capacitor (`CB1A`/`CB1B`) hangs to ground at the
  `150 kΩ`/`150 kΩ` midpoint alongside the wiper of the `2 MΩ` Tone pot
  (`VR1`/`VR3`).
- Rotating the Tone wiper toward the Volume top lug shorts the second `150 kΩ`
  resistor and hangs `0.01 µF` directly across the output (darkest, treble cut).
  Rotating the wiper toward ground shorts the bass/mid path to ground and leaves
  only the `250 pF` treble path into the Volume control (brightest, bass cut).
  On our sheet, clockwise (`pin 1`) is wired to the grounded end so clockwise
  is brighter. The factory sheet does not mark a direction.

### Stereo/Mono switch and dual cathodyne phase inverters (`V6A`, `V6B`)

Each `V2` plate couples through a `500 pF` capacitor (`CC2A`/`CC2B`, lean in
the sub-bass) to its own half of `V6` (`V6A` Channel 1, `V6B` Channel 2).
`SW3` (`STEREO / MONO SWITCH`) sits directly between the `V6A` and `V6B` grids:
open for independent stereo channels, closed to parallel both power amplifiers
from either channel in mono.

Both `V6A` and `V6B` are identical self-biased cathodyne phase splitters:
`47 kΩ` plate load off `+275 V` (`RL6A`/`RL6B`), `1.5 kΩ` upper bias resistor
(`RK6A`/`RK6B`) above a `47 kΩ` lower cathode load (`RC6A`/`RC6B`), and a
`470 kΩ` grid leak (`RG6A`/`RG6B`) bootstrapped to the `1.5 kΩ`/`47 kΩ`
junction, which also feeds the lower output grid coupling capacitor.

### Dual `6BQ5` push-pull output stages (`V4`/`V5` and `V7`/`V8`)

Each channel drives an independent cathode-biased push-pull pair of `6BQ5`
(`EL84`) pentodes sharing a `200 Ω` cathode resistor bypassed by `20 µF`
(`RK45`/`CK45` on Channel 1, `RK78`/`CK78` on Channel 2), with screens tied
directly to the post-choke main B+ rail (`324 V`) and plates fed through
separate push-pull output transformers (`T2` and `T3`). Neither output stage
uses global negative feedback.

Three deliberate asymmetries separate Channel 1 from Channel 2 on the factory
drawing:

1. **Bias-modulated tremolo on Channel 1 only:** `V4` and `V5`'s `220 kΩ` grid
   leaks (`RGL4`, `RGL5`) meet at the wiper of the `250 kΩ` `DEPTH` pot (`VR6`),
   modulating Channel 1's output grids while Channel 2's `220 kΩ` grid leaks
   (`RGL7`, `RGL8`) return straight to ground.
2. **Grid stoppers on Channel 1 only:** `V4` and `V5` carry `1.5 kΩ` control-grid
   stoppers (`RGS4`, `RGS5`); `V7` and `V8` have none drawn.
3. **External Speaker jack on Channel 1 only:** `T2`'s secondary feeds an
   `EXTERNAL SPEAKER JACK` (`J8`) whose switching contact disconnects Channel 1's
   internal speaker when an external cabinet is plugged in, whereas `T3`'s
   secondary drives Channel 2's internal speaker directly.

## Tremolo (`V3B`)

`V3` is a `6EU7` whose first half (`V3A`, pins 4–6) is unused and left dashed
in the `VOLTAGE CHART`. Its second half (`V3B`, pins 7–9) runs as a three-stage
RC phase-shift oscillator off the `+275 V` rail (`RL3` `270 kΩ`, `RK3` `1 kΩ`
bypassed by `CK3` `20 µF`), feeding back from plate to grid through `0.03 µF`,
`0.02 µF`, and `0.02 µF` (`CP1`–`CP3`) over shunt legs of `RP1` (`68 kΩ`) +
`VR5` (`500 kΩ` Frequency rheostat to `SW4` footswitch), `RP2` (`510 kΩ`), and
`RP3` (`1.3 MΩ`). Opening `SW4` breaks the first shunt leg to stop oscillation.
`CTR` (`0.03 µF`) couples the oscillator plate to the `250 kΩ` Depth pot (`VR6`),
whose wiper modulates Channel 1's `V4`/`V5` grid-return node (`TREM`).

## Power supply chassis and umbilical

The power transformer `T1`, solid-state rectifier, reservoir `C1`, choke `L1`,
and post-choke filter `C2` live on a separate **Power Supply Chassis** joined
to the amplifier chassis by an eight-pin octal umbilical. Mains power (`110–125 V
AC`, `50–60 Hz`, with an external `GND CLIP` lead on the two-blade cord) enters
the Power Supply Chassis, routes through the umbilical to the amplifier chassis's
`2 A` fuse (`F1`), `OFF / ON` power switch (`SW1`), and `POLARITY` switch (`SW2`
switching `0.022 µF` `CPOL` to either mains leg), and returns to `T1`'s primary.
On any modern build, fit a three-wire grounded mains cord and omit `CPOL`.

`T1`'s `260-0-260 V AC` centre-tapped high-voltage secondary feeds a full-wave
centre-tapped silicon rectifier using **two series diodes and a `10 Ω` surge
resistor in each leg** (`RS1`/`D1`/`D2` and `RS2`/`D3`/`D4`), charging `C1`
(`20 µF`) to `+335 V`. Filter choke `L1` and `C2` (`20 µF`) supply the `+324 V`
main B+ rail through the umbilical to both output transformer centre taps and
all four `6BQ5` screens. Inside the amplifier chassis, two `10 kΩ` droppers
(`RD1`, `RD2`) with `20 µF` filters (`C3`, `C4`) derive `+275 V` (`BP2`, for
`V6` and `V3B`) and `+247 V` (`BP3`, for `V1` and `V2`). The centre tap of
`T1`'s heater winding ties directly to the HV centre tap and returns to amp
chassis ground through the umbilical.

## Simulated voltages against the chart

Only `BP0` (`+335 V` at `C1`) is fixed in the DC netlist; every other rail and
electrode voltage is solved through the drawing's own resistors plus our
estimated winding resistances (`82 Ω` for choke `L1` and `32 Ω` per output
transformer for the two half-primaries in parallel, sized to the printed `11 V`
choke drop and `2 V` OT drop).

- **Set by our estimates:** `BP1` (`324.2 V` vs. `324 V`) and `PL1`/`PL2`
  (`322.3 V` vs. `322 V`) agree because the winding resistances were chosen to
  give the printed drops. They are not evidence that the circuit is right.
- **Rails and output cathodes:** `K45`/`K78` (`12.74 V` vs. `13 V`, −2.0%), `BP2`
  (`276.0 V` vs. `275 V`, +0.4%) and `BP3` (`247.3 V` vs. `247 V`, +0.1%) land
  within 2% of the printed figures. The tremolo tube's current is left out, so
  `BP2` and `BP3` would sit a few volts lower with it running. Each `6BQ5` idles
  at `29.1 mA` plate and `2.7 mA` screen (`9.0 W` plate dissipation, inside the
  `12 W` limit).
- **Preamp stages (`V1`, `V2`):** `V1` and `V2` share identical DC circuits
  (`100 kΩ` / `2.2 kΩ` off `+247 V`) and simulate at `175.6 V` plate and
  `1.58 V` cathode against the chart's `185 V` / `1.4 V` (`V1`) and `180 V` /
  `1.45 V` (`V2`) — within 5% on plates and 9–13% on cathodes.
- **Phase inverter grids (`V6` pins 5 and 8):** `V6` plates (`230.1 V` vs.
  `225 V`) and cathodes (`47.3 V` vs. `47 V`) match within 2.3%, but the
  `VOLTAGE CHART` prints `28 V` on the grids. A `28 V` grid with a `47 V` cathode
  would cut the tube off. The likely cause is the meter. The `470 kΩ` grid leak
  returns to the cathode chain, so when a meter pulls the grid down, the cathode
  follows and the reading falls further. With an `11 MΩ` meter added to the
  simulation, a common value for a V.T.V.M., the grid reads `27.9 V`. With no
  meter it sits at `45.9 V`. We keep the printed `28 V`, mark it as disputed and
  do not test against it.
