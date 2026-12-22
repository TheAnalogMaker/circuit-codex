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
on two 68 kΩ stoppers over a single 1 MΩ grid leak wired to jack 1's tip. Both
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
needed to drive the lower output tube out of phase.

**Output stage.** Two cathode-biased 6V6GTs share a 250 Ω · 5 W resistor
bypassed by 25 µF · 25 V. The screens connect straight to the +370 V node with
no screen resistors, the plates connect straight to the output transformer
primary, and the secondary drives a closed-circuit speaker jack with no
negative-feedback loop.

## Tremolo modulating the inverter cathode

The second 12AX7 (V3) runs a **phase-shift oscillator** (V3A) direct-coupled to
a **cathode follower** (V3B). V3A takes its plate feed through 220 kΩ from
V3B's plate on the +370 V node, sits on a 3.3 kΩ cathode resistor bypassed by
25 µF · 25 V, and shifts phase through a 0.02 µF / 0.01 µF / 0.01 µF ladder
with a 2 MΩ Speed control (plus a 220 kΩ shunt from wiper to ground), two 1 MΩ
returns to ground, and a **10 MΩ pull-up resistor** from V3A's grid to the
+290 V rail. The footswitch jack shorts V3A's grid to ground to stop
oscillation. Page 2 notes: *"Early models have switch on Depth control instead
of Speed control. Circuit is same."*

Instead of feeding an output bias rail like the 5G9, V3B's cathode connects
through the 250 kΩ **Depth** control (with a 100 kΩ shunt from its wiper to the
V2-cathode end) **straight to V2's shared 1.5 kΩ cathode**. Because V3B's grid
is direct-coupled to V3A's plate, the oscillator's voltage swing rides on top of
the phase inverter's cathode voltage and modulates its gain.

## Power supply and the rectifier discrepancy

Both pages show three 16 µF · 450 V filter capacitors separated by a 2.5 kΩ
dropper (+395 V → +370 V) and a 22 kΩ dropper (+370 V → +290 V). Neither page
prints wattages for those two droppers, nor part numbers for either transformer.
The mains side carries a 2 A fuse, an SPST power switch, a 0.05 µF · 600 V
mains-to-chassis capacitor, and a 6.3 V pilot light.

The two pages of drawing D-EE disagree on the rectifier tube:

* **Page 1 (schematic)** prints **5Y3GT**.
* **Page 2 (layout)** prints **5U4GA**, and adds the footnote: *"Model 5E9 uses
  5Y3GT instead of 5U4GA."*

Secondary field guides (such as the Mojotone/Ampwares Narrow Panel Tweed
Tremolux guide) also list 5U4GA for the 5E9-A. This page records **5Y3GT** from
the schematic and flags the layout footnote plainly so neither document is
silently altered. Because the DC simulation drives the printed +395 V reservoir
directly without instantiating a rectifier model, the label difference does not
affect any calculated operating point.

## Reading against the layout's printed voltages

Page 1 carries no voltages. Page 2 prints voltages to ground with Fender's
standard ±20 % electronic-voltmeter notice. Driving only the printed +395 V
reservoir and excluding V3 gives:

| Node | Layout | Simulated (V3 excluded) | Difference |
| --- | ---: | ---: | ---: |
| Reservoir (`BP1`, driven) | +395 V | +395.0 V | — |
| Screens / V3B plate (`BP2`) | +370 V | +367.4 V | −0.7 % |
| Preamp / PI rail (`BP3`) | +290 V | +283.1 V | −2.4 % |
| 12AY7 plates (`PAY1`/`PAY2`) | +150 V | +145.7 V | −2.9 % |
| 12AY7 cathode (`KAY`) | +2.4 V | +2.25 V | −6.1 % |
| 6V6GT cathode (`K66`) | +22.5 V* | +24.1 V | +7.0 % |
| Paraphase plates (`P2A`/`P2B`) | +230 V | +164.2 V | −28.6 % |
| Paraphase cathode (`KP`) | +2.4 V | +1.62 V | −32.4 % |

*\*Slanted label on page 2 with a faint decimal point; the second digit could
read 2 or 3 (+22.5 V or +23.5 V, which would put +24.1 V within +2.5 %).*

The two large gaps on V2 (`P2A`/`P2B` and `KP`) are **physical, not a drawing
error**: because V3B's cathode connects directly to V2's cathode through the
Depth pot, excluding V3 removes the DC current V3B injects into the 1.5 kΩ
cathode resistor. As a separate sensitivity check (not part of the committed
netlist), holding V3B's grid at the layout's printed +235 V gives:

* **Depth at minimum (250 kΩ):** `KP` = **+2.39 V** (vs +2.4 V), `P2A`/`P2B` =
  **+217.4 V** (vs +230 V), `BP3` = **+289.6 V** (vs +290 V), `PAY1`/`PAY2` =
  **+148.8 V** (vs +150 V).
* **Depth at maximum (100 kΩ):** `KP` = **+3.68 V**, `P2A`/`P2B` = **+281.6 V**
  (nearly pinched off on the static average).

Page 2 also prints a slanted arrow toward the tremolo oscillator's 25 µF /
3.3 kΩ cathode node reading *"+2.1 V. depth cont. min. / +4.5 V. depth cont.
max."* along with +235 V on V3A's plate, +25 V on V3A's grid with the
footswitch open, and +205 V on V3B's cathode. Those figures reflect oscillating
meter readings rather than static DC points and remain outside the netlist.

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
| Rectifier | 5Y3GT (p. 1) / 5U4GA (p. 2) | 5U4GB |
