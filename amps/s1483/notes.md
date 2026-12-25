# s1483 — Silvertone 1483-style

Sears sold the Model 1483 from 1963 to 1967 — listed simply as "The Bass
Amplifier" in the Spring/Summer 1965 catalogue and paired with the Silvertone
1444 bass — and Danelectro built it under chassis number **185.11030**. Unlike
its bigger solid-state-rectified siblings (the 1484 Twin Twelve and the 1485),
the 1483 keeps a conventional tube power supply around a **5Y3GT** rectifier,
runs its push-pull **6L6GC** pair on a single unbypassed cathode resistor, and
places a **6CG7** push-pull driver stage between a 12AX7 cathodyne phase
inverter and the output grids.

## What sets this chassis apart

Four circuit choices distinguish the 1483 from both Fender bass amplifiers of
the same years and the larger Danelectro-built Silvertones:

- **Per-channel passive Treble and Bass ahead of the mixer.** Each channel
  passes from one half of V1 (12AX7) through a two-pole passive treble-cut
  network (two 220 kΩ series resistors with two 0.0022 µF capacitors shunting
  to ground through a 1 MΩ rheostat), followed by a bridged-capacitor bass
  divider (0.0015 µF and 0.006 µF across a 1 MΩ pot over a 100 kΩ foot) and a
  1 MΩ Volume control. Both channels then sum through 330 kΩ resistors (R28 and
  R29) straight onto V2A's grid with no dedicated grid-leak resistor — V2A gets
  its DC ground path through the two volume pots.
- **Cathodyne inverter followed by a 6CG7 push-pull driver.** The second half
  of V2 (12AX7, pins 1/2/3) is a classic split-load cathodyne: matched 68 kΩ
  plate (R25) and cathode (R23) loads, a 2.2 kΩ self-bias resistor (R24), and a
  1 MΩ grid return (R12) bootstrapped to the 30 V junction of R24 and R23.
  Because a cathodyne has unity gain, its plate and cathode outputs feed both
  halves of V3 (lettered "6FQ7 OR 6CG7") running as a balanced push-pull driver
  stage over a shared unbypassed 2.2 kΩ cathode resistor (R32).
- **Grid-shorting mute switch (SW2).** Like the 1484 and 1485, the 1483 does
  not break the high-voltage supply for standby. Switch SW2 bridges the two
  6L6GC control grids directly after coupling capacitors C17 and C18: closing
  SW2 cancels the antiphase push-pull drive while leaving all DC voltages up.
- **Unbypassed output cathode, no negative feedback, and a shunt output choke.**
  Both 6L6GC cathodes share a single unbypassed 270 Ω · 5 W resistor (R40) with
  no bypass capacitor and no feedback loop from the output transformer. Across
  the 8 Ω speaker secondary sits CH1, an iron-core choke wired directly in
  parallel with the speaker voice coil — a subsonic shunt and low-frequency
  load whose inductance and resistance are not printed on the factory sheet.

## Power supply and output-transformer arithmetic

The power supply is a straightforward tube-rectified RC ladder off a
360-0-360 V AC secondary (T2, rated 117 V AC, 60 Hz, 95 W, 0.95 A; primary
3.5 Ω). A 5Y3GT (V6, plate pins 4 and 6; filament pins 2 and 8) charges a
16 µF · 450 V reservoir (C16, printed 360 V), which feeds the output
transformer centre tap directly and steps down through a three-section 450 V
can (C15):

| supply node | filter cap | dropper from previous | printed | simulated | feeds |
|---|---|---|---:|---:|---|
| B1 (reservoir) | C16 (16 µF) | — | 360 V | 360.0 V (driven) | T1 primary centre tap |
| B2 (screens) | C15c (20 µF) | R37 (1.5 kΩ · 1 W) | 345 V | 344.2 V | V4 & V5 screens (pin 4, direct) |
| B3 (driver) | C15b (10 µF) | R36 (15 kΩ) | — | 275.8 V | V3 (6CG7) plates via R33/R34 |
| B4 (preamp) | C15a (5 µF) | R35 (68 kΩ) | — | 147.8 V | V1 & V2 plates via R9/R10/R11/R25 |

Sears prints **230 Ω** beside each half-primary of output transformer T1. Using
those exact factory figures (ROT1 and ROT2 at 230 Ω each) drops the 360 V
reservoir to **349.0 V** at both 6L6GC plates against the printed **350 V**
(−0.3%). Each 6L6GC idles at 47.8 mA plate current and 3.0 mA screen current
(101.5 mA total cathode current across R40, giving **27.4 V** against **29 V**
printed, −5.5%). Effective plate-to-cathode voltage is 321.6 V and
screen-to-cathode voltage is 316.8 V (345 − 29 = 316 V by the printed figures),
putting plate dissipation at **15.4 W** per tube — 51% of the 6L6GC's 30 W
design-maximum ceiling — and R40 dissipation at 2.8 W (3.1 W at the printed
29 V, inside its 5 W rating). Screen-dropper R37 carries 10.5 mA (0.17 W in a
1 W part) and drops B2 to **344.2 V** against **345 V** printed (−0.2%).

Both 6L6GC control grids return to chassis through 560 kΩ resistors (R38 and
R39), slightly above the 500 kΩ cathode-bias grid-circuit limit on RCA's 6L6GC
data sheet.

## Operating-point comparison and Ohm's-law closure

Driving only reservoir node B1 at the printed 360 V puts all 15 printed circuit
voltages inside ±20%, though six preamp and driver plates plus V3's shared
cathode sit between 11% and 19% below the factory figures:

| node | stage | printed | simulated | diff |
|---|---|---:|---:|---:|
| B2 | C15c / 6L6GC screens | 345 V | 344.2 V | −0.2% |
| PL | V4 & V5 plates (pin 3) | 350 V | 349.0 V | −0.3% |
| KOUT | V4 & V5 shared cathode (pin 8) | 29 V | 27.4 V | −5.5% |
| P3A / P3B | V3 6CG7 plates (pins 1 & 6) | 160 V | 141.9 V | −11.3% |
| K3 | V3 shared cathode (pins 3 & 8) | 7.3 V | 5.9 V | −19.3% |
| P2B | V2B cathodyne plate (pin 1) | 140 V | 118.6 V | −15.3% |
| K2BTAP | V2B cathodyne tap (R24/R23) | 30 V | 29.3 V | −2.5% |
| P2A | V2A mixer plate (pin 6) | 135 V | 113.0 V | −16.3% |
| K2A | V2A mixer cathode (pin 8) | 1.1 V | 1.13 V | +2.3% |
| P1A / P1B | V1 Ch. 1 & Ch. 2 plates (pins 6 & 1) | 115 V | 100.8 V | −12.4% |
| K1A / K1B | V1 Ch. 1 & Ch. 2 cathodes (pins 8 & 3) | 1 V | 1.03 V | +3.5% |

An Ohm's-law check on the factory sheet's own numbers shows why the preamp and
driver plates run lower in simulation than printed, even though every 12AX7
cathode agrees within 3.5%:

1. **Printed cathode currents vs. the RC dropper chain.** Taking the printed
   cathode figures at face value gives 0.455 mA each in V1A and V1B (1 V /
   2.2 kΩ), 0.50 mA in V2A (1.1 V / 2.2 kΩ), and 0.441 mA in V2B (30 V /
   68 kΩ) — **1.85 mA** total from B4 (C15a). Adding V3's printed cathode
   current (7.3 V / 2.2 kΩ = **3.32 mA**) puts **5.17 mA** through R36 (15 kΩ),
   which drops 77.5 V below the 345 V screen rail to **B3 = 267.5 V**
   (simulation: 275.8 V). Dropping another 1.85 mA across R35 (68 kΩ, 125.8 V)
   leaves **B4 = 141.7 V** (simulation: 147.8 V).
2. **Printed plate figures imply higher rails.** Adding each stage's nominal
   plate-load drop back onto its printed plate voltage gives B4 = 160.5 V from
   V1 (115 V + 45.5 V), 169 V from V2A (135 V + 34 V), and 170 V from V2B
   (140 V + 30 V) — roughly 20 V higher than the dropper chain allows at
   nominal resistor values — while V3's printed 160 V plates at 1.66 mA per
   section imply B3 = 326 V, roughly 50–58 V above B2 − I × R36.
3. **Meter loading and tolerances.** The sheet specifies measurements to
   chassis with a 20,000 Ω/V voltmeter. On a 250 V or 500 V scale (5 MΩ or
   10 MΩ input resistance), meter loading pulls a 68–100 kΩ plate node slightly
   *downward* (by roughly 1–3 V), not upward, so meter loading cannot explain
   printed plate readings above nominal dropper arithmetic. Normal ±20%
   carbon-composition tolerances on R35 (68 kΩ) and R36 (15 kΩ), bench line
   voltage above 117 V, and the single-anchor 6CG7 model's known low-voltage
   current under-prediction (which drives K3's −19.3% residual: 5.9 V vs. 7.3 V
   printed) together account for the gap.

## Notes on the factory drawing and missing figures

- **Power rating vs. mains draw.** The Sears schematic prints no output-power
  rating anywhere on the page; its only wattage figure is the mains draw
  ("117 VAC. 60C. 95 WATT .95 AMP"). The **23 W** rating and the **1963–1967**
  catalogue years come from the Silvertone World archive.
- **Unprinted ratings and values.** The drawing prints no date, no resistor
  tolerances, no potentiometer tapers, no film-capacitor working voltages, no
  output-transformer primary impedance, and neither inductance nor DC
  resistance for output shunt choke CH1. General notes on the sheet specify
  capacitance in microfarads, ½ W resistors unless marked otherwise (R37 1 W,
  R40 5 W), and chassis-referenced 20,000 Ω/V meter readings.
- **Drafting offset on T2.** Beside T2's 360-0-360 V high-voltage secondary,
  "70 Ω" is lettered next to the upper half-winding, while the matching second
  "70 Ω" sits lower beside the 5 V rectifier filament winding. A 5 V, 2 A
  filament winding cannot have 70 Ω DC resistance; the label belongs to the
  lower high-voltage half-winding.
- **Minor scan smudges.** Ink slightly closes the upper loop of the "8" in
  Channel Two's R18 (220 kΩ, unambiguously R18 between R17 and R19) and drops
  the bottom stroke of the "E" in R19's "1MEG" label (matching Channel One's
  R22).
- **Mains capacitor C19.** The schematic places a 0.05 µF capacitor (C19) from
  the transformer side of the 2 A fuse to chassis ground. That was period
  practice on two-prong cords and is never fitted in a modern three-wire build.
- **Chassis number vs. id.** Match a surviving chassis plate against
  **185.11030**, not against the site's dot-free `s1483` identifier.
