# DR103 (S/No. AB0309) — British-style DR103 Two-Input

This page documents the two-input revision of the 100 W Hiwatt DR103, read from
the Biacrown Ltd / Audio Brothers owner's manual: its specification page and its
three dated factory schematics. Pages below are numbered as in the PDF, where
the cover is page 1.

- **Power Supply**, page 3 ("HIWATT DR103 POWER SUPPLY CIRCUIT DIAGRAM", Issue 3., drawn
  22/11/94),
- **Preamplifier**, page 4 ("HIWATT DR103 PREAMPLIFIER CIRCUIT DIAGRAM", Issue 4.,
  "S/No. AB0309 Onwards", drawn 19/05/95), and
- **Output Stage**, page 5 ("HIWATT DR103 OUTPUT STAGE CIRCUIT DIAGRAM",
  Issue 1., drawn 25/04/94).

Only the preamplifier sheet names a serial range. The other two are taken to
belong to the same amplifier because the manual binds them together and their
supply, drive, bias and feedback leads carry matching names. The years 1994 and
1995 are drawing dates; the manual gives no production dates and no last serial
number.

## How this revision compares with the four-input DR103 and the DR504

Although it shares the DR103 model number and four-EL34 output section with the
earlier four-input head, the Issue 4 preamp is the later two-input, plate-driven
topology also seen on the undated DR504 preamp sheet:

- **Two inputs, no cathode follower ahead of the tone stack.** Normal (V1A) and
  Brilliant (V1B) each take a single open input terminal on the preamp sheet,
  with 220 kΩ plate loads and a shared 1.5 kΩ cathode resistor bypassed by
  100 µF · 10 V (joined by the sheet's "From V1a" arrow). Normal couples through
  0.022 µF and Brilliant through 0.001 µF into 470 kΩ log volume controls.
- **Common-plate mixer (V2).** V2A (Normal, 1 kΩ unbypassed cathode) and V2B
  (Brilliant, 1 kΩ bypassed by 0.047 µF) tie their plates together under a
  single 100 kΩ load and feed the passive tone stack directly.
- **Plate-driven Hiwatt tone stack and linear master volume.** A 100 kΩ slope
  resistor drives two 0.047 µF capacitors (one to the middle/bass junction and
  one to ground). The treble branch steps through 0.001 µF and 220 pF into a
  220 kΩ linear treble pot shunted by 220 kΩ, then down through 22 kΩ to a
  100 kΩ linear middle rheostat (shunted by 0.001 µF) and a 470 kΩ log bass
  rheostat. The treble wiper feeds 22 kΩ into a **220 kΩ linear** master volume
  (where the undated DR504 preamp sheet letters 220 kΩ log).
- **Driver and DC-reference cathode follower (V3).** V3A is an unbypassed
  100 kΩ / 1.5 kΩ driver. V3B takes no audio signal: a 1 MΩ / 220 kΩ divider
  from the 16 µF preamp rail sets its grid, and its cathode (220 kΩ to ground)
  holds a steady DC reference that biases both phase-inverter grids through
  100 kΩ (V4A) and 1 MΩ (V4B). Both V3A's plate resistor and V3B's plate and
  divider connect back to the 16 µF preamp rail along the top border of the
  preamp sheet.
- **Phase inverter, presence and feedback (V4).** V4 is a long-tailed pair with
  82 kΩ (V4A, driving OUTPUT 1) and 91 kΩ (V4B, driving OUTPUT 2) plate loads
  off HT3, coupled out through 0.047 µF · 400 V capacitors. The shared cathode
  drops through 22 kΩ and 2.2 kΩ to ground. The feedback junction between 22 kΩ
  and 2.2 kΩ receives 10 kΩ negative feedback from the 16 Ω output-transformer
  tap, a 470 Ω / 0.01 µF shunt to ground, 0.1 µF · 160 V to V4B's grid, and
  one end of the 100 kΩ linear presence control through 0.1 µF. The presence
  pot's other end connects through 0.001 µF to V3A's plate, and its wiper grounds
  through 470 Ω.
- **Output stage (V5–V8).** Four matched EL34s run in parallel push-pull with
  grounded cathodes and suppressor grids. OUTPUT 1 feeds V5 and V6 through a
  shared 100 kΩ grid leak to −38 V and individual 22 kΩ grid stoppers; OUTPUT 2
  feeds V7 and V8 the same way. A single **470 Ω · 10 W** resistor drops HT2 to
  a screen bus that feeds four individual **100 Ω screen-grid stoppers**; all
  four anodes connect directly to the primary halves of the **TH7549/2** output
  transformer. A rotary selector chooses the 4, 8 or 16 Ω tap, and twin parallel
  switching speaker jacks wire the upper jack's tip-NC contact to the lower
  jack's sleeve-NC contact so the secondary shorts to ground only when both
  sockets are empty.
- **Power supply (TH7548/5).** A DPST mains switch breaks Live and Neutral;
  fused Live (3.15 A slow-blow for 225/250 V, 6.3 A slow-blow for 100/117.5 V)
  feeds a four-position tap selector (100, 117.5, 225, 250 V), with the mains
  neon across the 250 V tap and switched Neutral. Four 1N5408 diodes form a
  full-wave bridge whose negative return grounds through a 3.15 A HT fuse. Two
  series 220 µF · 350 V reservoir capacitors with 220 kΩ balancing resistors sit
  ahead of the standby switch. Downstream, 100 Ω · 5 W drops HT1 to HT2 and
  1 kΩ · 1 W drops HT2 to HT3; two 50 µF · 450 V capacitors (on HT2 and HT3)
  share a common negative junction stacked on a 220 µF · 350 V capacitor to
  ground, equalised by two 220 kΩ resistors. Two 10 kΩ preamp droppers feed
  32 µF (V2) and 16 µF (V1 and V3) filter capacitors. A separate grounded bias
  winding feeds 1 kΩ · 1 W, a reversed 1N5408 diode, a 100 µF · 63 V filter
  capacitor (positive lead to ground) and a fixed 47 kΩ load resistor, giving
  −38 V with no trim pot.

## Contradictions, scan gaps and unprinted details

- **V4 valve type: ECC83 vs. ECC81.** The Issue 4 preamp schematic prints
  "VALVES V1,V2,V3,V4 = ECC83" right beside the chassis valve map (which places
  the preamp sockets in front-row order V1, V2, V4, V3). By contrast, the
  manual's specification page lists 3 × ECC83 for V1–V3 and 1 × ECC81 for V4.
  This entry follows the preamp schematic (four ECC83s). Substituting an ECC81
  at V4 in simulation shifts the phase-inverter plates only slightly, from
  324.1 V / 318.9 V to 318.6 V / 315.3 V, and the shared cathode from 70.5 V to
  73.0 V.
- **Pot directions and valve pins are our reading.** The manual has no
  layout page, so nothing shows which end of a pot is clockwise. Our schematic
  makes clockwise give more on every control, worked out from the drawn parts.
  Treble is up at the 220 pF end. Middle and Bass are up with their full
  resistance in circuit. Presence is up at the 0.1 µF end, where the wiper takes
  treble out of the feedback: by our estimate about 8 dB more at 3 kHz than at
  the 0.001 µF end, where it takes treble off V3A's plate instead. The
  [four-input DR103](/amps/dr103/) layout on this site turns its Presence
  control the same way. The factory sheet letters the valve
  halves (V1a, V1b and so on) but not their pins; the pin numbers on our
  schematic are ours.
- **Vertical scan gap.** A narrow white scan crease runs down the Issue 4 preamp
  sheet and the Issue 1 output sheet. On the preamp sheet it clips the "p" of
  the 0.001 µF presence feed capacitor ("1000pF") and the "K" of V3B's 220 kΩ
  cathode resistor ("220K"), as well as the "e" in "Issue 4.". Both values are
  unmistakable from the remaining characters and the shared Hiwatt preamp
  design. On the output sheet the crease clips letters in the supply, feedback
  and transformer captions without affecting any component value.
- **Unprinted ratings and omitted details.** No HT supply voltage is printed on
  any page of the manual. Neither the 6.3 V heater winding nor the input-jack
  wiring and input grid-leak resistors are drawn. No valve pin numbers, no
  preamp resistor wattages, no wattage for the four 100 Ω screen stoppers, and
  no voltage ratings for the 32 µF and 16 µF preamp filter capacitors appear on
  the sheets. On the power-supply sheet, the draftsman used the same
  thick-bar-up capacitor symbol for the −38 V bias filter (100 µF · 63 V) as for
  the positive-rail cans; electrically its positive lead returns to ground.

## Operating point

Because the 1994 supply sheet prints no HT voltage, HT1 is driven at an assumed
**460 V**, the figure printed on Hiwatt's July 1979 DR504 supply sheet. That amp
has the same stacked-capacitor 100 Ω / 1 kΩ / 10 kΩ / 10 kΩ dropper chain but a
different mains transformer and two EL34s. The bias rail is driven at the printed
**−38 V**.

| Node | Simulated (HT1 = 460 V) | Printed on factory sheet |
|---|---:|---:|
| HT1 (EL34 plates) | 460.0 V (assumed) | — |
| HT2 (after 100 Ω · 5 W) | 457.9 V | — |
| Screen bus (after 470 Ω · 10 W) | 452.4 V | — |
| EL34 screen (after 100 Ω stopper) | 452.1 V | — |
| HT3 (after 1 kΩ · 1 W, PI rail) | 449.4 V | — |
| V2 rail (32 µF, after first 10 kΩ) | 394.7 V | — |
| V1 / V3 rail (16 µF, after second 10 kΩ) | 362.8 V | — |
| V1A / V1B plates (220 kΩ loads) | 215.3 V | 160 V (V1A) |
| V1 shared cathode (1.5 kΩ) | 2.01 V | — |
| V2 shared plate (100 kΩ load) | 165.3 V | 140 V |
| V3A driver plate (100 kΩ load) | 239.4 V | — |
| V3B grid / cathode | 65.4 V / 68.7 V | — |
| V4A / V4B plates (82 kΩ / 91 kΩ) | 324.1 V / 318.9 V | — |
| V4 shared cathode / tail junction | 70.5 V / 5.34 V | — |
| Fixed-bias rail | −38.0 V (driven) | −38 V |

At 460 V HT1, V2's shared plate sits at **165.3 V**, **18.1%** above the printed
140 V (inside a ±20% band). V1A's plate sits at **215.3 V**, **34.6%** above the
printed 160 V. With the 16 µF rail at 362.8 V, an ECC83 on a 220 kΩ plate load
cannot drop 203 V to reach 160 V: that would require 0.92 mA per triode, or
1.84 mA through the shared 1.5 kΩ cathode resistor (2.77 V bias), which is past
cutoff at a 160 V plate. In this simulation V1A reaches 160 V only when its
supply rail sits near 275–285 V. With HT1 at 400 V both printed preamp points
would fall inside ±20% (185.2 V at V1A, 142.9 V at V2), but no single supply
gives both: in this model 160 V needs HT1 near 350 V and 140 V needs about 390 V.
No page prints HT1, so the assumption is kept and the difference is left visible.

At −38 V bias and 452.1 V screens, the site's single-anchor EL34 model (fitted
at a 250 V screen) predicts **79.4 mA** plate current per valve (**36.5 W**
plate dissipation against the 25 W design-centre limit) and **2.9 mA** screen
current per valve. That is the same high-screen extrapolation artefact seen on
the other EL34 Hiwatt pages, not a measurement of the amplifier.
