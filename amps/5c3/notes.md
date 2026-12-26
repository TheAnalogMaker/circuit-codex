# 5C3 — Wide-panel Tweed Deluxe-style

The 5C3 is the octal-preamp wide-panel tweed Deluxe, built around a pair of
**6SC7** common-cathode twin triodes driving a cathode-biased **6V6GT** push-pull
pair from a **5Y3GT** rectifier. Compared with the earlier 5A3 and 5B3, it adds a
dedicated AC power toggle switch, a parallel extension speaker jack (lettered
`"EXTRA 8-Ω SPKR."` on page 1), and a light **1 MΩ negative-feedback loop** from
the output transformer secondary straight back to the upper 6V6GT control grid.
Mojotone's Fender Field Guide places wide-panel Deluxe production in 1953–1955
(1953–1954 for the 5C3) with a 10–14 W output band; the two factory pages print
no dates, drawing code, power rating, channel names or speaker size.

## Circuit walkthrough

- **Preamp (V1 — 6SC7, grid-leak biased):** Three switched 1/4 in input jacks,
  each grounding its tip when unplugged. Channel 1 (two jacks) sums through a
  pair of 75 kΩ mixing resistors and a 0.1 µF · 200 V coupling capacitor into
  V1A's grid (pin 3); Channel 2 (one jack) couples directly through 0.1 µF · 200 V
  into V1B's grid (pin 4) with no series resistor. Both grids return to ground
  through 5 MΩ leaks while the shared cathode (pin 6) goes straight to ground,
  so both halves operate with contact-potential (grid-leak) bias (−0.8 V printed
  on page 2). Each plate has a 250 kΩ load to B+3 (+85 V printed) and couples out
  through 0.05 µF · 600 V.
- **Interactive volumes and tone blend:** Each 0.05 µF · 600 V plate coupler
  feeds the **wiper** of its 1 MΩ volume control. On page 2, the left-hand lug
  of each volume pot is grounded and the right-hand lug joins the V2A grid mixing
  bus, so the two volume controls interact with each other. The page does not say
  which way the shafts turn. We take the grounded lug as counter-clockwise (CCW),
  so each volume gets louder clockwise (CW), and read the tone lugs from the same
  side. The 1 MΩ tone pot sits with its wiper
  on that same mixing bus, its CW lug wired through a 500 pF treble capacitor to
  the Channel 1 coupler/volume-wiper node, and its CCW lug shunted to ground
  through 0.005 µF · 600 V. Turning Tone clockwise brightens Channel 1; turning
  it counter-clockwise rolls off treble from the mixed bus. By our calculation,
  the last part of the clockwise turn takes some top end away from Channel 2,
  because the 500 pF capacitor then loads the bus through Channel 1's plate
  circuit.
- **Paraphase phase inverter and negative feedback (V2 — 6SC7):** Both halves
  share a 2.5 kΩ cathode resistor bypassed by 25 µF · 25 V on pin 6 (+1.9 V
  printed) and carry 250 kΩ plate loads to B+3 (+157 V printed on both plates).
  V2A (pins 5-4-6) is the driven half: its plate couples through 0.05 µF · 600 V
  to V3's control grid (pin 5). Three resistors hang on that grid: a **1 MΩ**
  negative-feedback resistor returning directly from the output-transformer
  secondary hot lead, and a **1 MΩ / 25 kΩ** grounded-bottom paraphase divider
  (clearly lettered `"25 K"` on both pages — a 1:41 tap) feeding V2B's grid
  (pin 3). V2B (pins 2-3-6) inverts and amplifies that tap to drive V4's control
  grid through 0.05 µF · 600 V across a 250 kΩ grid leak to ground. Neither page
  marks the secondary winding's phase, so the drawing alone does not show which
  way round the output leads must go for the feedback to be negative.
- **Output stage and speaker jacks (V3, V4 — 6V6GT ×2):** Both output tubes
  share a single 250 Ω · 5 W cathode resistor bypassed by 25 µF · 25 V (+18 V
  printed), with plates (+350 V printed) on the output transformer primary and
  screens tied directly to B+2 (+308 V printed) with no screen or grid stoppers.
  Two parallel 1/4 in speaker jacks sit on the secondary: the main jack's shunt
  contact grounds the secondary when unplugged, and the extension jack
  (`"EXTRA 8-Ω SPKR."`) is unswitched.
- **Power supply (V5 — 5Y3GT):** Mains enters through a 2 A fuse in one lead and
  an SPST AC switch in the other, with a fixed 0.05 µF · 600 V line-to-chassis
  capacitor from the transformer side of the fuse to ground (do not build this
  capacitor as drawn under modern grounded three-wire mains wiring). The
  centre-tapped HT secondary feeds a 5Y3GT rectifier into three 16 µF · 450 V
  filter capacitors separated by two 10 kΩ droppers: B+1 (+360 V, output
  transformer centre tap) → B+2 (+308 V, 6V6GT screens) → B+3 (+280 V, all four
  250 kΩ preamp and inverter plate loads). There is no standby switch and no
  choke. One leg of the 6.3 V heater winding is grounded; the hot leg feeds the
  pilot lamp (page 2) and pin 7 of all four audio tubes (pins 1 and 2 grounded on
  both 6V6GT sockets; pins 1 and 8 grounded on both 6SC7 sockets).

## Agreement and differences between page 1 and page 2

Both pages of the published 5C3 PDF agree on every electrical connection and on
every component value they both print — including the 75 kΩ mixing pair on
Channel 1, the direct input on Channel 2, the wiper-fed volume pots, the 500 pF
and 0.005 µF tone network, the 1 MΩ feedback resistor, and the 1 MΩ / 25 kΩ /
250 kΩ paraphase resistor string. Each page supplies details the other omits:

1. **Printed DC voltages (page 2 only):** Page 1 prints no voltages and no
   tolerance notice. Page 2 prints thirteen voltages beside the board turrets and
   6V6GT sockets under Fender's `"VOLTAGES READ TO GROUND WITH ELECTRONIC
   VOLTMETER. VALUES SHOWN +OR- 20%"` notice: +360 V (B+1), +350 V (both 6V6GT
   plates), +308 V (B+2), +280 V (B+3), +18 V (6V6GT cathode), +157 V (both V2
   plates), +1.9 V (V2 cathode), +85 V (both V1 plates), and −0.8 V (both V1
   grids). Our operating-point table and schematic follow page 2. The figure 8 is
   filled in with ink on the copy we read, so +308 V, +280 V, +18 V and +85 V are
   our best reading of those digits. The resistor values support 280 and 18; the
   last digit of 308 rests on its shape alone. The decimal point in −0.8 V is plain
   at Channel 2's grid and only a speck at Channel 1's; −8 V would cut the tube
   off.
2. **Pilot lamp (page 2 only):** Page 1 omits the pilot lamp and labels the
   ungrounded 6.3 V winding lead `"TO ALL 6.3 VOLT FILAMENTS"`. Page 2 draws
   `"PILOT LITE"` on the green 6.3 V heater wire (one terminal drawn; its
   chassis-ground return is our reading, matching the grounded side of the 6.3 V
   winding). Our schematic includes PL1 from page 2.
3. **Tone cut capacitor rating (page 2 adds 600 V):** Page 1 letters the tone
   cut capacitor `".005"` without a voltage rating; page 2 letters it
   `".005 600 V."`. Our parts list and schematic follow page 2. Both pages letter
   the treble capacitor `".0005"` with no voltage rating or dielectric.
4. **Speaker jacks and secondary ground (page 1 adds labels and speaker):**
   Page 1 labels the unswitched extension jack `"EXTRA 8-Ω SPKR."`, draws the
   internal speaker plugged into the shorting main jack, and draws the grounded
   output-transformer secondary return. Page 2 labels both jacks `"SPKR. JACK"`,
   omits the speaker symbol, and draws only the single hot secondary wire from
   the output transformer grommet. It does not show where the other end is
   grounded.
5. **Tube pin assignments, socket order, pot lugs and wire colours (page 2
   only):** Page 1 prints no pin numbers or wire colours. Page 2 supplies all
   octal pinouts (including V1A on pins 2-3-6, V1B on pins 5-4-6, V2A on pins
   5-4-6, V2B on pins 2-3-6, the right-hand 6V6GT socket on the driven/feedback
   side and the left-hand 6V6GT socket on the 250 kΩ side), the potentiometer
   lug wiring (without CW/CCW markings), and the transformer lead colours
   (power: black primary, red HT, red-yellow HT centre tap, yellow 5 V, green
   6.3 V; output primary: red centre tap, green to V3 plate, yellow to V4 plate).

## What the drawing leaves open

Neither page prints a date, drawing code, output power rating, resistor wattages
(apart from 5 W on the 250 Ω output cathode resistor), resistor construction,
capacitor dielectrics, a voltage rating on the 500 pF tone capacitor,
potentiometer tapers, jack size, pilot-lamp bulb number, transformer part numbers
or primary impedance, channel names, or loudspeaker size. The 1953–1954 span and
12 W nominal rating come from Mojotone's wide-panel Deluxe range (10–14 W).

## Operating points

Simulation drives B+1 at page 2's printed **+360 V** reservoir figure and derives
every downstream node with the site's clean-room 6SC7 and 6V6GT models (output
transformer primary DCR omitted; page 2 prints +350 V at both 6V6GT plates, 10 V
below the reservoir):

- **B+2 (6V6GT screens):** 281.3 V simulated vs +308 V printed (−8.7 %, inside
  Fender's ±20 % notice). The 6V6GT model draws about 2.8 mA of screen current
  per tube, dropping ~27 V more across the first 10 kΩ dropper than page 2's
  figure implies.
- **B+3 (V1/V2 plate supply):** 258.0 V simulated vs +280 V printed (−7.9 %,
  tracking B+2's offset across the second 10 kΩ dropper).
- **Shared 6V6GT cathode (250 Ω · 5 W):** 17.7 V simulated vs +18 V printed
  (−1.9 %; ~70.7 mA total cathode current for the pair).
- **V2A and V2B phase-inverter plates (250 kΩ):** 158.4 V simulated vs +157 V
  printed (+0.9 %).
- **Shared V2 cathode (2.5 kΩ):** 1.99 V simulated vs +1.9 V printed (+4.9 %).
  Page 2's own figures do not quite meet here: +280 V and +157 V across the two
  250 kΩ loads give 0.98 mA, which would put about 2.5 V on 2.5 kΩ. That gap is
  about 30 %. The simulation comes close to both the plates and the cathode only
  because its B+3 is 22 V below the printed one.
- **V1A and V1B preamp plates and grids (reported, not compared):** Page 2 prints
  **−0.8 V** on both grids and **+85 V** on both plates. Because the clean-room
  6SC7 model carries no grid-current path, both grids settle at 0 V and pull the
  plates down to **66.3 V**. In a real 6SC7, minute grid current through the
  5 MΩ leak makes the grid slightly negative and lifts the plate. That explains
  the direction of the difference, not its exact size: with −0.8 V on the grid,
  the same model would put the plate near 106 V, not 85 V.

No board layout diagram is drawn on this page yet.
