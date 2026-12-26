# Gibson GA-40 First Circuit (1954) — Circuit Notes

This is the first Les Paul `GA-40` circuit, documented from Gibson's factory
schematic captioned `GA40 1954`. It is an eight-tube, all-octal amplifier that
differs almost completely from both the later 5879 [GA-40](/amps/ga40/) and the
final 7591 [GA-40T](/amps/ga40t/). Three **6SJ7** sharp-cutoff pentodes handle
the two preamp channels and the driver stage, one **6SN7GT** twin triode splits
the signal and oscillates the tremolo, a **5V4G** rectifies the supply, and
three **6V6GT** beam tetrodes occupy the power sockets: two in cathode-biased
push-pull output service and a third wired as a triode-strapped choke modulator
for screen-grid tremolo.

## Source and what it leaves open

Almost every part value, tolerance, wattage, capacitor voltage rating, reference
designator (`R1`–`R39`, `C1`–`C20`), tube socket (`V1`–`V8`), transformer code
(`T1` `GA40P`, `T2` `Z3533`) and choke code (`L1` `GA25C`, `L2` `E1896`) comes
from the single factory drawing captioned `GA40 1954` (see Sources). No physical
chassis layout accompanies the sheet. The drawing does **not** print:

- a maker's name: only the model and year appear, and Schematic Heaven files the
  sheet under Gibson;
- any DC operating voltages — neither a tube-voltage chart nor annotated working
  volts beside the schematic;
- an output power rating (the 14 W header figure is our nominal estimate for a
  cathode-biased pair of 6V6GTs into a 10 kΩ primary);
- transformer or choke DC winding resistances (`T1`, `T2`, `L1`, `L2`) or the
  mains primary voltage;
- tube pin numbers (a single `8` stands near `V7`; it may be the cathode's pin).
  Pins here come from the tube data sheets, and which half of the 6SN7 does
  which job is our choice;
- the pilot lamp's bulb number or the speaker size;
- which end of any potentiometer is clockwise. On our drawn sheet, clockwise is
  louder on `R11` and `R12` and brighter on `R16`, stated as our reading.

A few places on the scan are hard to read:

- **`R31`, `R32`, `R35`, `R36`**: we read `390 kΩ` for all four. In the parts
  list the second digit has the closed top of a 9, like the `9.1K` of `R37`, but
  the print is ragged and `330 kΩ` is possible. These resistors only set the
  tremolo rate.
- **Output grid returns**: the line joining `R25`, `R26` and `C15` crosses the
  ground lead of `R28` with neither a dot nor the small hop the sheet uses for a
  plain crossing. We read it as joined, because otherwise neither output grid
  would have a path to ground.
- **`V3`'s suppressor strap**: the line runs on until it touches the plate lead.
  We read that as a slip of the pen and tie the suppressor to the cathode only,
  as on `V1` and `V2`.
- **`R17`**: on the schematic diagram the leading `4` is faded so the label can
  read like `70K`, while the printed parts list unambiguously groups
  `R15, R17, R25, R26, R29` at `470 kΩ · ½ W`, making the passive bridge tone
  network (`C7`/`R17` and `R15`/`C8`, both `0.001 µF` and `470 kΩ`) exact in
  symmetry.
- **`R19`**: the parts list specifies `1 kΩ · 1 W` for `V3`'s unbypassed cathode
  resistor; on the diagram the numeral `1` carries serifs that can look slightly
  crowded at low zoom.
- **Speaker impedance**: the printed legend specifies `T2` `Z3533` as
  `10,000 ohm Pri, 5 to 8 ohm Sec.`, and a handwritten `6–8 Ω` sits above the
  speaker symbol on the upper right.

## Signal path

### Microphone and Instrument preamps (`V1`, `V2`)

Both input stages use **6SJ7** sharp-cutoff pentodes off the `B+3` (`C10`) rail,
with each suppressor grid (pin 3) strapped to its own cathode (pin 5), `270 kΩ`
plate loads (`R2`, `R8`), `1 MΩ` screen droppers (`R3`, `R9`) bypassed by
`0.05 µF` (`C2`, `C5`), and `1 kΩ` cathodes (`R4`, `R10`) bypassed by `20 µF`
(`C1`, `C4`).

- **Microphone channel (`V1`)** takes a single shorting jack (`J1`) straight to
  pin 4 with `R1` (`1 MΩ`) to ground, and couples through `C3` (`0.01 µF`) to
  `R11` (`500 kΩ` audio Volume) — half the coupling capacitance of the
  Instrument channel for tighter low end on voice.
- **Instrument channel (`V2`)** sums three shorting jacks (`J2`–`J4`) through
  individual `100 kΩ` isolation resistors (`R5`–`R7`) onto pin 4 with no separate
  grid-leak resistor; any unplugged jack grounds its `100 kΩ` leg through its
  normalling contact. `C6` (`0.02 µF`) feeds `R12` (`500 kΩ` audio Volume).

### Mixing, bridge tone network and driver (`V3`)

The two volume wipers combine through matched `270 kΩ` mixing resistors (`R13`,
`R14`) into a symmetrical passive bridge tone network:

- **High-pass arm:** `C7` (`0.001 µF`) in series, `R17` (`470 kΩ`) to ground
  (corner near 340 Hz).
- **Low-pass arm:** `R15` (`470 kΩ`) in series, `C8` (`0.001 µF`) to ground
  (same corner near 340 Hz).
- **Tone control (`R16`, `2 MΩ` linear):** spans the two branch outputs with its
  wiper driving `V3`'s grid directly, blending smoothly from low-pass (CCW) to
  high-pass (CW) while preserving a continuous DC grid return at every setting.

`V3` (6SJ7 Driver) runs off `B+2` (`C11`) with the same `270 kΩ` plate load
(`R20`), `1 MΩ` screen dropper (`R21`) and `0.05 µF` screen bypass (`C9`), but
its `1 kΩ · 1 W` cathode resistor (`R19`) is left **unbypassed** to receive
global negative feedback from `T2`'s speaker hot lead through `R29` (`470 kΩ`).

### Split-load phase inverter (`V4A`) and push-pull output (`V5`, `V6`)

`C12` (`0.02 µF`) couples `V3` into `V4A` (first half of the 6SN7GT), wired as a
cathodyne (split-load) inverter with matched `47 kΩ` plate (`R24`) and cathode
(`R23`) loads. Unlike later cathodynes that return the grid leak to a small
self-bias tap on the cathode leg, the 1954 drawing returns `R22` (`1 MΩ`)
straight to chassis ground. That leaves `V4A` self-biasing at very low quiescent
current (about 0.33 mA in simulation, `K4A` near +15.5 V, `P4A` near +274 V off
a +290 V `B+2` rail), which gives ample positive swing but limits negative
cathode headroom before cutoff.

`C13` and `C14` (`0.05 µF` each) feed `V5` and `V6` (`6V6GT`), with `470 kΩ`
grid leaks (`R25`, `R26`) to ground and a single shared `150 Ω · 10 W` wirewound
cathode resistor (`R28`) bypassed by `C15` (`20 µF · 25 V`). Both plates drive
`T2` (`Z3533`, `10 kΩ : 5–8 Ω`), whose primary centre tap sits on `B+1` (`C16`).
Both screen grids take their DC supply through the tremolo choke `L2`.

## Screen-choke tremolo (`V4B`, `V7`, `L2`, `C20`)

Instead of modulating a preamp stage or gating the audio line, this first GA-40
circuit modulates the **output-stage screen supply** using a dedicated third
`6V6GT` (`V7`) and a `30 H` choke (`L2`, `E1896`) shunted by `C20` (`40 µF ·
150 V`). Together `L2` and `C20` form a low-frequency parallel LC tank resonant
at roughly `4.6 Hz` (`1 / (2π√(30 H · 40 µF))`), and `C20` sees only the modest
DC drop plus modulation swing across `L2`, explaining its 150 V rating.

- **`V4B` (second half of 6SN7GT)** takes `B+1` through `R38` (`51 kΩ ±5%`) over
  an unbypassed cathode resistor `R37` (`9.1 kΩ ±5%`) — the only two 5% parts on
  the schematic. Its grid taps the midpoint of a six-resistor divider
  (`R31`–`R36`: `390 kΩ`, `390 kΩ`, `1 MΩ`, grid tap, `1 MΩ`, `390 kΩ`,
  `390 kΩ`). `C18` brings the signal to the top of this divider from `V7`, and
  the foot is grounded, so the grid idles at 0 V DC. The ganged three-position
  switch `S3a`/`S3b` (`"Tremolo Frequency"`) shortens both ends. The sheet does
  not say which positions pair up. We read them as matched (`1.78 MΩ`,
  `1.39 MΩ` or `1.0 MΩ` per side), which always passes half the signal and
  changes only the rate. The position drawn, with everything in circuit, is the
  slowest.
- **`V7` (6V6GT)** is triode-strapped with its screen (pin 4) tied directly to
  its plate (pin 3) at the cold end of `L2 || C20` — the exact node feeding
  `V5` and `V6`'s screen grids. `C19` (`0.02 µF`) couples `V4B`'s plate to
  `V7`'s grid (`R39`, `2.2 MΩ` to ground), and `C18` (`0.02 µF`) feeds `V7`'s
  plate back through `S3a` and the divider to `V4B`'s grid, which closes the
  two-stage oscillator loop. `C18`'s lead crosses `V4B`'s plate line with a hop
  and does not join it.
- **Remote switch `S2` (`"Tremolo" Remote Control`, taken to be a foot switch)
  and `R30` (`1 kΩ`):** `V7`'s cathode (pin 8) returns to the `V5`/`V6` cathode node (`K56`) through `R30`
  (`1 kΩ`). With `S2` **open (OFF)**, unbypassed `R30` lifts `V7`'s cathode and
  degenerates its gain enough to halt oscillation. Closing `S2` **(ON)** shorts
  `R30`, tying `V7`'s cathode straight to the bypassed `K56` bus so the loop
  oscillates and swings the `V5`/`V6` screen voltage. The rate stays near the
  `L2 || C20` resonance, and `S3a`/`S3b` move it a little.

## Power supply and heater elevation

Mains enters `T1` (`GA40P`) through power switch `S1` and a `2 A` fuse (`F1`).
The `650 V C.T. @ 120 mA` secondary feeds `V8` (`5V4G`, indirectly heated from a
`5 V @ 2.0 A` winding), into `C17` (`10 µF · 450 V`), `L1` (`GA25C`, `10 H @
120 mA`), and `C16` (`20 µF · 450 V`, `B+1`). From `B+1`, `R27` (`10 kΩ · 1 W`)
and `C11` (`10 µF`) supply `B+2` (`V3`, `V4A`), and `R18` (`47 kΩ · 1 W`) and
`C10` (`10 µF`) supply `B+3` (`V1`, `V2`). The `6.3 V C.T. @ 3.25 A` heater
winding powers the pilot lamp (`PL1`) and `V1`–`V7`, with its **centre tap tied
directly to the `V5`/`V6` cathode bus (`K56`, ~+17 V DC)** to elevate the
heaters and reduce heater-cathode hum.

## Simulated operating point notes

Because `ga40_2.pdf` prints no DC voltages, the netlist assumes `B+1 = 320 V` at
`C16`. That is a round figure, not a printed one. RCA's 5V4-G chart, read
between its curves, gives roughly 370 V at `C17` for `T1`'s 325 V per plate at
120 mA. `L1` then drops an unknown amount, so a real amp may run higher. The
netlist also estimates `L2`'s unprinted DC resistance at `700 Ω`.
In the static audio-path model (`V4B` and `V7` excluded):

- **`V5`/`V6`** idle at `320 V` plate, `313.2 V` screen and `16.7 V` cathode
  (`50.8 mA` plate, `4.8 mA` screen per bottle — `15.4 W` plate dissipation,
  ignoring OT primary DCR and `V7`'s shared cathode current). Including `V7`
  idling through `L2` and `R30` (`1 kΩ`, `S2` open) draws roughly `11 mA`
  through both `L2` and `R28`, lowering `SG56` to about `306 V`, lifting `K56`
  to `16.9 V`, and dropping each output bottle to ~`46.4 mA` (`14.1 W`, or
  ~`13.5 W` once real OT winding resistance is accounted for) while bringing
  total B+ current (with `V4B`'s ~`1.3 mA`) to about `117 mA`, just inside
  `T1`/`L1`'s `120 mA` rating. All of these dissipation figures are above the
  `12 W` design-centre limit on GE's 6V6-GT data sheet, so treat the model as a
  hot-running estimate, not a measured idle.
- **`V1`/`V2`** (`B+3 = 215.7 V`) idle at `52.1 V` plate, `31.9 V` screen and
  `0.79 V` cathode (`0.61 mA` plate, `0.18 mA` screen).
- **`V3`** (`B+2 = 290.0 V`) idles at `62.2 V` plate, `41.5 V` screen and
  `1.09 V` cathode (`0.84 mA` plate, `0.25 mA` screen).
- **`V4A`** (`B+2 = 290.0 V`) idles at `274.5 V` plate and `15.5 V` cathode
  (`0.33 mA`) because `R22` returns directly to ground.
