# 5B2 — TV-front Tweed Princeton-style

This early tweed Princeton pairs an octal **6SL7GT** dual-triode preamp with a
cathode-biased single-ended **6V6GT** output stage and a **5Y3GT** rectifier.
Its tone circuit is a three-terminal single-knob blend, the same arrangement as
on our 5F2-A Princeton and 5F10 Harvard sheets, while its power supply feeds
both the 6V6GT screen and both preamp plates through a single **50 kΩ** dropper
off the plate rail.

The circuit facts below come from one undated Fender schematic titled **Fender
Princeton Amp**, surviving in a CBS-era Santa Ana reprint stamped *Fender
Musical Instruments, A Division of Columbia Records Distribution Corp., Santa
Ana, California U.S.A.* and indexed across schematic archives as Model **5B2**.
The sheet itself prints neither the **5B2** code nor a date, and prints no
output power and no DC voltages. The 1948–1953 TV-front tweed dates and nominal
5 W rating come from secondary history (Wikipedia), not from the drawing.

## 6SL7 on the drawing vs. 6SC7 in secondary references

Secondary histories, including Wikipedia's Princeton article, commonly group
early octal Princetons under a **6SC7** preamp tube. The Fender **Fender
Princeton Amp** schematic unmistakably letters **`6SL7`** on the preamp envelope
and draws **two independent cathodes** — one tied straight to chassis ground
and the other grounded through a 5 kΩ resistor (`R6`, factory item 4). Because a
6SC7 ties both triode cathodes together internally on one pin, this circuit can
only be built with a separate-cathode octal twin triode such as the **6SL7GT**
the sheet names.

## Circuit walkthrough

**Inputs and grid-leak stage (V1A).** Two identical switching input jacks
(`J1`, `J2`) each carry a contact that grounds the tip when no plug is inserted.
That is our reading of the arrow drawn from ground towards each tip spring; on
the upper jack the arrow stops just short of it. Each jack feeds its own
**50 kΩ** series resistor (`R1`, `R2`, factory item 1) into a shared summing node, forming a passive two-input mixer
with a 6 dB divider whenever one jack is left unplugged. A **0.01 µF · 600 V**
coupling capacitor (`C1`, item 10) isolates that input network from **V1A**'s
grid so that **V1A** can run on **grid-leak (contact) bias**: its cathode
connects straight to ground and its grid returns through a **5 MΩ** resistor
(`R3`, item 2). Its plate loads into **250 kΩ** (`R4`, item 3, printed
`¼ Meg.`, a probable reading) off rail `B+3`.

**Volume and single-knob tone blend.** V1A's plate couples through
**0.01 µF · 600 V** (`C2`, item 10) to a junction feeding both **1 MΩ** controls
(`VR1` and `VR2`, item 5):

- **Volume (`VR1`):** top lug at the `C2` junction, bottom lug grounded, wiper
  straight to **V1B**'s grid (providing V1B's DC grid return to ground).
- **Tone (`VR2`):** **wiper** tied directly to the `C2` / Volume top junction;
  one end lug feeds **500 pF** (`C3`, item 11, printed `.0005 Mfd.`) into V1B's
  grid alongside the Volume wiper, and the other end lug shunts to ground
  through **0.01 µF · 600 V** (`C4`, item 10).

Rotating the Tone wiper toward `C3` places 500 pF in parallel with the upper leg
of the Volume control as a bright bypass (audible whenever Volume is below full
rotation); rotating it toward `C4` shunts high frequencies from the `C2` node
directly to ground through 0.01 µF. The sheet does not show which end of either
control is clockwise. We take clockwise as louder and brighter, so the `C3` end
is the clockwise one on our schematic. The mains power switch (`SW1`, item 6) is
ganged to the back of the Tone pot.

**Driver stage (V1B).** The second half of the 6SL7GT uses a **250 kΩ** plate
load (`R5`, item 3) off `B+3` and an **unbypassed 5 kΩ** cathode resistor
(`R6`, item 4). There is **no negative-feedback loop** from the output stage.

**Output stage (V2) and speaker.** V1B couples through **0.01 µF · 600 V**
(`C5`, item 10) to the **6V6GT** control grid, whose grid leak (`R7`, item 7) is
printed **`1½ Meg.`** (1.5 MΩ). The cathode is self-biased with **500 Ω** (`R8`,
item 8) bypassed by **25 µF · 25 V** (`C6`, item 12). The plate drives the
primary of single-ended output transformer **#7765** (`T2`, item 14) fed from
`B+2`, while the **6V6GT screen grid** ties directly to **`B+3`**, sharing that
rail with both 6SL7GT plate loads. The transformer secondary wires directly to
the voice coil of the loudspeaker (`item 16`) with no speaker
jack and no secondary ground symbol drawn.

**Power supply (V3, T1).** Power transformer **#6500** (`T1`, item 17) takes
`110 V AC` through a **2 A** fuse (`F1`, item 15) in the upper mains lead and
the Tone-control AC switch (`SW1`, item 6) in the lower lead. No line-to-chassis
capacitor and no pilot lamp appear on the drawing. The centre-tapped high-voltage
secondary (centre tap grounded) feeds a **5Y3GT** full-wave rectifier (`V3`),
whose filament winding floats at B+ and feeds three **8 µF · 450 V** filter
capacitors (`C7`, `C8`, `C9`, item 13) separated by two resistor droppers with
no choke:

- **`B+1 → B+2`:** **500 Ω** (`R9`, item 8), forming an RC pi filter ahead of
  the output-transformer primary.
- **`B+2 → B+3`:** **50 kΩ** (`R10`, item 9), dropping voltage to the shared
  6V6GT screen and 6SL7GT preamp rail.

The 6.3 V heater winding grounds one side to chassis and sends the hot leg to
the tube heaters; our schematic omits that winding and the rectifier's own
filament winding, whose voltage is not printed (a 5Y3GT needs 5 V). The sheet marks no polarity on any
electrolytic capacitor; the `+` signs are ours.

## Printed quirks and unprinted specifications

- **6V6GT grid leak printed `1½ Meg.` (`R7`, item 7).** At native resolution,
  line 7 of the parts list clearly prints a full-size `1` before the stacked
  `½` fraction (`1½ Meg. ohm resistor`). We use **1.5 MΩ**, as printed. It is
  three times the **0.5 MΩ** maximum cathode-bias grid-No. 1 resistance specified on the GE
  6V6GT datasheet.
- **Item 3 is a probable reading.** The lower figure of its fraction is filled in
  on the scan. Its outline is that of a 4 and unlike the clear 2 of item 7, so
  we read `¼ Meg.` (250 kΩ) for both plate loads. With no voltages printed,
  nothing else on the sheet can confirm it.
- **The number beside the 50 kΩ dropper (`R10`) is blotted.** Its outline fits a
  `9`, and item 9 (50,000 ohm) appears nowhere else on the drawing, so we read
  it as item 9. That too is a probable reading.
- **No tube pin numbers printed.** The factory schematic prints no pin numbers
  on `6SL7`, `6V6`, or `5Y3`. Pin references in the parts list follow standard
  octal basings (`6SL7GT` 8BD, `6V6GT` 7AC, `5Y3GT` 5T), and assigning `V1A` to
  unit 1 (pins 4–5–6) and `V1B` to unit 2 (pins 1–2–3) is our own choice.
- **No unique designators.** The sheet assigns shared item numbers `1–17` (and
  omits item numbers on the two input jacks and three tubes, and does not place
  the numeral `17` next to the power-transformer symbol). Sequential designators
  here are ours.
- **Unprinted ratings.** The sheet prints no resistor wattages, no potentiometer
  tapers, no working voltage on the 500 pF capacitor (`C3`, item 11), no HT
  winding AC voltage for `#6500`, no impedance ratio or primary DCR for `#7765`,
  and no speaker size or voice-coil impedance. None of those values are invented
  here.

## A note on simulated operating points

Because the factory sheet prints **no DC voltages at all**, every figure in the
operating-point table is **simulated only**, with no factory chart values to
compare against. To provide a concrete DC context, the reservoir rail (`BP1`) is
driven at an **assumed 340 V**, matching the printed +340 V reservoir on sibling
single-ended 5Y3GT / 6V6GT tweed sheets (the 5C1 Champ and 5D2 Princeton). That
340 V is an input assumption rather than a measurement of a `#6500` transformer.

Under that 340 V assumption:

- **`B+2` (`328.3 V`) and `B+3` (`191.8 V`).** The 50 kΩ dropper (`R10`) pulls
  the shared 6V6GT screen and preamp rail down much further than the 25 kΩ
  dropper on the 5C1 (280 V printed) or the 20 kΩ dropper on the 5D2
  (250 V printed).
- **6V6GT output stage (`K2 = 11.3 V`).** With the screen held to 191.8 V
  (~180.5 V screen-to-cathode), idle cathode current settles around **22.6 mA**
  (roughly 20.7 mA plate, 1.9 mA screen), putting about **6.6 W** into the
  6V6GT plate — well below the 12 W design-centre ceiling and cooler
  than the seven later single-ended tweed Princetons and Champs here (5C1, 5D2,
  5E1, 5E2, 5F1, 5F2 and 5F2-A), which simulate at 28 to 38 mA of plate current.
- **V1B driver (`P1B = 118.3 V`, `K1B = 1.47 V`).** Draws ~0.29 mA through its
  250 kΩ plate load and unbypassed 5 kΩ cathode resistor.
- **V1A input caveat (`P1A = 48.7 V`, `G1A = 0 V`).** Because this site's
  clean-room 6SL7GT model carries no grid-current or contact-potential bias
  path, `G1A` sits at 0 V instead of the negative contact bias a real 6SL7GT
  develops across 5 MΩ, pulling the simulated plate voltage artificially low.
