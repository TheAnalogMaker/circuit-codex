# Gibson GA-40T Les Paul-style — Circuit Notes

The GA-40T is the closing revision of Gibson's Les Paul amplifier line, replacing
every bottle and every house habit of the earlier 1950s 5879 / 6V6GT [GA-40](/amps/ga40/).
Three **6EU7** low-noise high-µ twin triodes and a **12AU7** replace the pentode
front end and paraphase inverter; a **GZ34** and a fixed-bias pair of **7591**
beam power tubes replace the cathode-biased 6V6GTs; and an optical
lamp-and-LDR tremolo on Channel II replaces the earlier screen-modulated
tremolo.

## Source & What Is Not Printed

Every component value, designator (`R1`–`R53`, `C1`–`C27`), tube pin number,
part number and printed DC voltage comes from Gibson's undated factory `"GA-40T"`
drawing (see Sources). The drawing does **not** print:

- a date or revision code (the 1962–1963 span comes from GuitarPlayer's GA-40
  chronology);
- an output power rating (25 W in the page header is a nominal estimate for a
  fixed-bias 7591 pair, matching the family's GA-30RVT; `gibson-ga.yaml` leaves
  wattage unstated);
- resistor wattage ratings (other than `R44` wirewound) or capacitor voltage
  ratings;
- winding DC resistances or impedances for `T1` (`TF-60P`), `T2` (`TF-P-6417`)
  or choke `L1` (`TF-3021H`);
- the voltmeter type or sensitivity used for the annotated DC readings;
- the diode part number (`D1`) or pilot lamp bulb type.

**Duplicate factory designator `C24`.** The factory schematic prints `C24` on
two separate capacitors: the `20 µF` bias filter electrolytic (at the `−20 V`
rail) and the `0.022 µF` mains polarity capacitor (on `S1B`). This archive splits
them into `C24a` (`20 µF`) and `C24b` (`0.022 µF`).

**Tube pin numbering.** Unlike a 12AX7 (9A base), the 6EU7 uses a **9LS** base
with an un-tapped 6.3 V / 0.3 A heater on pins 1 and 2, no connection on pin 3,
Unit 2 (cathode/grid/plate) on pins 4–5–6 and Unit 1 (plate/grid/cathode) on
pins 7–8–9. The factory schematic puts every `A` half (`V1A`, `V2A`, `V4A`, and
`V3A` on the 9A 12AU7) on Unit 2 and every `B` half on Unit 1, and our redrawn
sheet preserves those exact pin assignments.

## Signal Path & Topology

### Dual Channels & Bridged-T Voicing (`V1`, `V2`)

Both channels begin with paired switched input jacks, a `1 MΩ` grid leak
(`R1` / `R13`) and twin `68 kΩ` series resistors (`R2`/`R3`, `R14`/`R15`) into
identical 6EU7 gain stages (`100 kΩ` plate load off `+225 V`, `1.5 kΩ` cathode
bypassed by `20 µF`). On the factory drawing, each channel's two jacks carry an
isolated normally-closed switch pair that shorts the grid directly to ground
when both jacks are empty; the redrawn schematic represents this with the
corpus's standard three-pin normalling jack symbol (`cx:JACK_SW`), which grounds
both tips at rest and puts the same 0 V DC on each first-stage grid.

Between `V1` and `V2`, each channel passes through a fixed bridged-T shaping
network (`220 kΩ` + `220 kΩ` series with `0.0033 µF` to ground at the midpoint,
bridged by `500 pF`) into a `500 kΩ` audio Volume control (`R8` / `R20`) and a
`100 kΩ` grid stopper (`R10` / `R22`). Channel I couples into its network with
`C2 = 0.001 µF` and bypasses `V2A`'s cathode with `C5 = 0.1 µF`, voicing it
brighter and leaner in the lows than Channel II (`C7 = 0.01 µF`, `C10 = 20 µF`).
Channel II is also the tremolo channel: the photocell side of `R53`
(`RE-LDR-430G`) shunts `R20`'s wiper directly to ground ahead of `R22`.

### Direct-Coupled Mixer, Single-Knob Tone & Driver (`V3B`)

`V2A` and `V2B` feed a resistive mixer (`R12` and `R24`, `220 kΩ` each) loaded
to ground by `R52` (`68 kΩ`) in parallel with `C13` (`750 pF`), with **no
blocking capacitors** between the `V2` plates and `R12`/`R24`. A single `2 MΩ`
audio Tone control (`R25`) hangs its wiper on the mixer node, blending between
a `0.02 µF` treble cut to ground (`C12`) at one end and a `0.001 µF` treble
bypass back to `V2B`'s plate (`C11`) at the other. `C14` (`0.005 µF`) blocks DC
into `V3B` (`12AU7`, `470 kΩ` grid leak, `100 kΩ` plate load off `+305 V`,
`1.5 kΩ || 0.1 µF` cathode).

### Cathodyne Phase Inverter (`V4A`) & Fixed-Bias Output (`V5`, `V6`)

`V3B` drives `V4A` (`6EU7`), a bootstrapped cathodyne phase inverter with
matched `100 kΩ` plate (`R32`) and cathode (`R31`) loads, a `3.3 kΩ` self-bias
resistor (`R30`), and `R29` (`470 kΩ`) returning the grid to the `R30`/`R31`
junction (`+56 V` printed). No negative feedback is taken from the output
transformer secondary; the `8 Ω` secondary returns one side directly to ground
and drives the 12-inch `S-7414-2` speaker.

`C17` and `C18` (`0.02 µF`) couple the inverter to two **7591** beam power
tubes (`V5`, `V6`) with grounded cathodes (pin 5), `220 kΩ` grid leaks
(`R33`/`R34`) to the `−20 V` fixed-bias rail, and `1.5 kΩ` grid stoppers
(`R35`/`R36`). The factory drawing letters only pin 4 for each 7591 screen; the
tube datasheet requires pins 4 and 8 to be strapped externally, so our sheet
letters `4,8`.

## Optical Tremolo (`V4B`, `V3A`, `R53`)

`V4B` (`6EU7`, pins 7–9, grounded cathode, `150 kΩ` plate load `R37` off
`+305 V`) is a three-stage RC phase-shift oscillator (`C20` `0.022 µF`, `C21`
`0.022 µF`, `C22` `0.01 µF` with shunts `R38` `330 kΩ`, `R39` `150 kΩ` into
Frequency rheostat `R41` `1 MΩ` reverse-audio, and `R40` `4.7 MΩ`). Foot switch
`S2` opens the ground return of `R41` to stop oscillation. Through `C19`
(`0.02 µF`), `R42` (`6.8 MΩ`) and Depth pot `R43` (`250 kΩ` reverse-audio), the
oscillator drives `V3A` (`12AU7`, pins 1–3), whose plate powers the incandescent
bulb inside `R53` (`RE-LDR-430G`) from the dedicated `+155 V` rail (`R45`
`25 kΩ` / `C27A` `20 µF` fed directly off `+430 V`). Internal wirewound
rheostat `R44` (`500 Ω`, `200 Ω` minimum) sets the bulb-driver bias and depth
baseline.

Both `V4B` (running oscillator, no static DC point) and `V3A` (unprinted bulb
hot resistance and unprinted `R44` trim setting) are excluded from the DC
netlist and declared in `meta.yaml`.

## Power Supply, Standby & Fixed Bias

`T1` (`TF-60P`) has a `119 V` 50–60 Hz primary with a `3 A` fuse (`F1`), a
grounded internal shield, a `700 V AC` centre-tapped HT secondary feeding `V7`
(`GZ34`), a 5 V rectifier filament winding, and a `6.3 V` heater winding with a
pilot lamp across it. The four-position rotary switch `S1` (`S-78`) combines
mains power (`S1A`), polarity selection of `C24b` (`0.022 µF`, `S1B`) and
high-voltage standby (`S1C`, shunted by `C23` `0.02 µF`, opening the feed
between `R47` and `+305 V` while leaving the output plates and screens on B+).
On a modern build, fit a grounded three-wire mains cord and omit the
line-to-chassis polarity capacitor.

From `V7` pin 8 (`+435 V`, `C26A` `20 µF`), choke `L1` (`TF-3021H`) drops 5 V
to `+430 V` (`C26B` `10 µF`), which feeds `T2`'s centre tap, `R45` (`25 kΩ` to
`+155 V` / `C27A` `20 µF`) and `R48` (`1 kΩ` to `+410 V` / `C26C` `10 µF`
screens). `R47` (`15 kΩ`) and `S1C` feed `+305 V` (`C27B` `10 µF`), and `R46`
(`22 kΩ`) drops `+305 V` to the `+225 V` preamp rail (`C27C` `10 µF`).

The `−20 V` fixed-bias supply taps one leg of the HT winding at `V7` pin 6
(`350 V AC`) through `R51` (`390 kΩ`) into `D1` (cathode toward `R51` / AC,
anode toward the negative rail), filtered by `C25` (`20 µF`), `R50` (`4.7 kΩ`)
and `C24a` (`20 µF`, positive leads grounded) across load resistor `R49`
(`51 kΩ`).

## DC Operating-Point Check & Honest Discrepancies

The DC netlist drives only `BP1` (`+430 V`) and `NBIAS` (`−20 V`), solving
every other rail and electrode voltage through the factory resistors plus our
estimated `63 Ω` `ROT` (representing two ~`126 Ω` `T2` half-primaries in
parallel to match the printed `5 V` drop at ~`79 mA` quiescent pair current).
Every charted node lands within ±20% of the factory annotation, and four nodes
exceed ±10% for clear, inspectable reasons:

- **`P2A` (−18.2%) and `P2B` (−12.6%):** Because `R12` (`220 kΩ`) and `R24`
  (`220 kΩ`) connect straight to `V2A` and `V2B` plates with no blocking
  capacitors ahead of grounded `R52` (`68 kΩ`), Ohm's law forces ~`0.35 mA` DC
  out of each plate into the mixer node (~`48 V`), pulling both `V2` plates
  down to `126.8 V`. By Kirchhoff's current law, the printed `+155 V` / `+145 V`
  plates and `+1.15 V` cathodes cannot close simultaneously across `100 kΩ`
  loads off `+225 V` with `R52` grounded — yet including that exact mixer DC
  load makes total current through `R46` (`3.79 mA`, `83.4 V` drop) closely
  match the chart's printed `80 V` drop (`305 V → 225 V`).
- **`P3B` (+10.3%) and `K3B` (−12.7%):** On the factory drawing itself, `V3B`'s
  plate drop (`(305 − 87)/100 kΩ = 2.18 mA`) disagrees with its cathode voltage
  (`3.8 V / 1.5 kΩ = 2.53 mA`) by 14%. Simulation lands `K3B` at `3.32 V`
  (within 1.5% of the chart's own plate-load current, `2.18 mA × 1.5 kΩ =
  3.27 V`), while excluding `V4B`'s ~`1.27 mA` draw raises `BP3` by ~`12 V`
  (`+4.0%`), lifting `P3B` to `95.9 V`.
- **`K1B` (+12.5%):** `V1A` and `V1B` are DC-identical (`100 kΩ` / `1.5 kΩ`
  off `BP4`), so simulation puts `1.24 V` on both cathodes against the chart's
  `1.15 V` on `V1A` (`+7.6%`) and `1.1 V` on `V1B` (`+12.5%`).
- **`BP2` (+1.4%):** The CC0 7591 model under-predicts quiescent screen current
  at `−20 V` fixed bias (the documented 3/2-power-law residual on the 7591
  reference page), which together with excluded `V4B` leaves `R48` slightly
  underloaded (`415.9 V` vs `410 V`).
