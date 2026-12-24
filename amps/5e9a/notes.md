# 5E9-A — Tweed Tremolux-style

The middle narrow-panel tweed Tremolux (drawing code D-EE), built between the
original 5E9 and the fixed-bias 5G9. Compared with the 5G9 that follows it,
the 5E9-A is still thoroughly tweed: **cathode-biased 6V6GTs** on a shared
250 Ω · 5 W resistor, no choke, no screen resistors, no negative-feedback loop,
and a **floating-paraphase** phase inverter instead of a long-tailed pair. Its
tremolo modulates the **phase inverter's cathode** rather than an output-tube
bias rail.

## Signal path

**Two identical channels into one 12AY7.** Each channel carries two input jacks
on two 68 kΩ stoppers over a single 1 MΩ grid leak wired to jack 1's tip. With
nothing plugged in, jack 1's shunt contact grounds its tip and jack 2's returns
to jack 1's tip. Both
halves of V1 use 100 kΩ plate loads off the +290 V rail and share one 820 Ω
cathode resistor bypassed by 25 µF · 25 V.

**Wiper-fed volume controls and shared tone.** Each 12AY7 plate feeds a
0.1 µF · 400 V coupling capacitor straight to the **wiper** of its own 1 MΩ
volume pot. One end of each pot goes to ground and the other joins the shared
mixing node — the same interactive arrangement seen on the 5E3 and 5G9. A single
1 MΩ tone control sits across channel 1's coupler node (through a 500 pF mica
capacitor) and ground (through a 0.005 µF · 600 V capacitor), with its wiper on
the mixing node. Unlike the 5G9, the mixing node connects **straight to V2A's
grid** with no extra coupling capacitor, because C1 and C2 already block DC from
the 12AY7 plates and V2A's grid sits near 0 V.

**Floating-paraphase phase inverter.** Both halves of V2 (12AX7) use 220 kΩ
plate loads off +290 V, bridged by a 100 pF capacitor (printed ".0001" on
page 1 and "100 MMF" on page 2). Their cathodes tie together to a shared 1.5 kΩ
resistor bypassed by 25 µF · 25 V. The two 0.02 µF output couplers drive the
6V6GT grids, where the lower grid returns to ground through 220 kΩ and the upper
grid returns through 220 kΩ to V2B's grid over a 6.8 kΩ resistor to ground. That
divider ratio — 6.8 kΩ / (220 kΩ + 6.8 kΩ), about 1 / 33 — feeds V2B the signal
needed to drive the lower output tube out of phase. On the layout, V2A is pins
1/2/3 and V2B is pins 6/7/8.

**Output stage.** Two cathode-biased 6V6GTs share a 250 Ω · 5 W resistor
bypassed by 25 µF · 25 V. The screens connect straight to the +370 V node with
no screen resistors, the plates connect straight to the output transformer
primary, and the secondary drives a speaker jack whose shunt contact shorts it
with nothing plugged in. There is no negative-feedback loop.

## Tremolo modulating the inverter cathode

The second 12AX7 (V3) runs a **phase-shift oscillator** (V3A) direct-coupled to
a **cathode follower** (V3B). V3A takes its plate feed through 220 kΩ from
V3B's plate on the +370 V node, sits on a 3.3 kΩ cathode resistor bypassed by
25 µF · 25 V, and shifts phase through a 0.02 µF / 0.01 µF / 0.01 µF ladder
with a 2 MΩ Speed control (plus a 220 kΩ shunt from wiper to ground) and two
1 MΩ returns to ground. The oscillator switch on the Speed control sits in series
between its track and the ladder; page 2 notes that early models have the switch
on Depth instead, with the same circuit.

The **middle of the ladder**, between the two 0.01 µF capacitors, also carries a
**10 MΩ resistor** from the +290 V rail and the footswitch jack. The footswitch
grounds that point to stop oscillation. The second 0.01 µF capacitor keeps the
10 MΩ resistor's DC off V3A's grid. Neither page draws a shunt contact on this
jack.

Instead of feeding an output bias rail like the 5G9, V3B's cathode connects
through the 250 kΩ **Depth** control (with a 100 kΩ resistor from its wiper to
the V3B end) **straight to V2's shared 1.5 kΩ cathode**. Because V3B's grid
is direct-coupled to V3A's plate, the oscillator's voltage swing rides on top of
the phase inverter's cathode voltage and modulates its gain. No capacitor blocks
the DC. With the wiper at the V3B end the 100 kΩ is shorted and the full 250 kΩ
is in circuit, which is minimum depth. At the other end the 100 kΩ parallels the
whole track, leaving 71.4 kΩ, which is maximum depth.

## Power supply and the rectifier

Both pages show three 16 µF · 450 V filter capacitors separated by a 2.5 kΩ
dropper (+395 V → +370 V) and a 22 kΩ dropper (+370 V → +290 V). Neither page
prints wattages for those two droppers, nor part numbers for either transformer.
The mains side carries a 2 A fuse, an SPST power switch, a 0.05 µF · 600 V
mains-to-chassis capacitor, and a 6.3 V pilot light.

The two pages of drawing D-EE letter different rectifier tubes:

* **Page 2 (layout)** prints **5U4GA**, and its footnote says the 5E9 uses a
  5Y3GT instead.
* **Page 1 (schematic)** prints **5Y3GT**.

This page records **5U4GA**. The layout's note gives the 5Y3GT to the 5E9, not
the 5E9-A, and every voltage used here is printed on the layout. The
Mojotone/Ampwares field guide also lists 5U4GA for the 5E9-A. The simulation
starts from the printed +395 V reservoir and has no rectifier model, so the
choice changes no calculated voltage.

## Reading against the layout's printed voltages

Page 1 carries no voltages. Page 2 prints voltages to ground with Fender's
standard ±20 % electronic-voltmeter notice. V3 is not simulated, because a
running oscillator has no steady operating point. Two printed figures go in as
fixed inputs instead: the +395 V reservoir, and the **+205 V at V3B's cathode**,
which feeds V2's cathode through Depth. Neither is a result, so neither counts as
a match. With Depth at minimum (250 kΩ):

| Node | Layout | Simulated | Difference |
| --- | ---: | ---: | ---: |
| Reservoir (`BP1`) | +395 V¹ | input | — |
| V3B cathode (`K3B`) | +205 V | input | — |
| Screens / V3B plate (`BP2`) | +370 V | +368.1 V | −0.5 % |
| Preamp / PI rail (`BP3`) | +290 V | +290.3 V | +0.1 % |
| 12AY7 plates (`PAY1`/`PAY2`) | +150 V | +149.1 V | −0.6 % |
| 12AY7 cathode (`KAY`) | +2.4 V | +2.31 V | −3.6 % |
| 6V6GT cathode (`K66`) | +22.5 V² | +24.1 V | +7.2 % |
| Paraphase plates (`P2A`/`P2B`) | +230 V | +211.6 V | −8.0 % |
| Paraphase cathode (`KP`) | +2.4 V | +2.29 V | −4.6 % |

V3's own current from the +370 V node is not included.

Some printed digits are filled in or crossed by a line:

* ¹ The middle digit of +395 V could be an 8. The current through the 2.5 kΩ
  dropper favours 395.
* ² The 6V6GT cathode label shows a 2, an unclear digit and a 5, with no decimal
  point visible. It is read as +22.5 V (+23.5 V is possible), because 250 Ω and two
  6V6GTs put this node in the twenties.
* V3A's plate reads +235 V, but its middle digit is blotted and +285 V is possible.
  235 V fits better: it puts about 2 V across V3A's 3.3 kΩ cathode resistor.
* The middle of the tremolo ladder reads about +25 V with the footswitch open. The
  second digit is unreadable. The 10 MΩ and 1 MΩ resistors divide +290 V to 26.4 V
  there.

**The depth reading.** An arrow on page 2 points at V3A's cathode with +2.1 V for
minimum depth and +4.5 V for maximum. Depth cannot move that cathode, but it does
move V2's. Holding V3B's cathode at +205 V, the simulation gives V2's cathode
**+2.29 V at minimum depth and +4.28 V at maximum** (71.4 kΩ), where V2's plates
rise to **+298.3 V** and the tube is nearly cut off. So this label and the +2.4 V
printed at V2's cathode were probably exchanged on the layout. That is our
inference; the readings are recorded here where the page prints them.

## Compared with the 5G9

| Feature | 5E9-A (D-EE) | 5G9 (B-EI) |
| --- | --- | --- |
| Output bias | Cathode (250 Ω · 5 W ‖ 25 µF) | Fixed (−28 V from bias tap) |
| Screen resistors | None | 470 Ω · 1 W per tube |
| Choke | None (2.5 kΩ resistor) | 14684 choke |
| Preamp filter rail | +290 V (after 22 kΩ) | +310 V (after 10 kΩ) |
| Filter capacitors | 3 × 16 µF · 450 V | 4 × 20 µF · 500 V |
| Phase inverter | 12AX7 floating paraphase | 12AX7 long-tailed pair |
| Mixing-node coupler | None (direct to V2A grid) | 0.02 µF · 400 V |
| Tremolo target | V2 phase-inverter cathode | 6V6GT −28 V bias line |
| Rectifier | 5U4GA (layout; the schematic prints 5Y3GT) | 5U4GB |
