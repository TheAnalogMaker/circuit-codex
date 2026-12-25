# 5C2 — Wide-panel Tweed Princeton-style

The 5C2 (Fender drawing code **G-DH**) is the wide-panel tweed Princeton built
around an octal **6SC7** twin-triode preamp, a single-ended **6V6** output stage
and a **5Y3** rectifier. Unlike the later 12AX7-based 5D2 and 5E2 Princetons,
both halves of the 6SC7 share a single cathode pin inside the tube, a fixed
250 kΩ / 75 kΩ divider sits between the two preamp stages, and both the Volume
and Tone controls sit after the second triode directly ahead of the 6V6 grid.

The circuit facts below come from the single-page **G-DH** schematic. The
drawing prints no date, no cabinet style, no output power and no voltage chart.
The 1953–1955 dates are approximate and rest on the Wikipedia article in the
sources list and the Princeton family chronology, and 5 W is our
nominal figure for a single-ended 6V6 output stage.

## Circuit walkthrough

**Input and first gain stage (V1A).** Two switched input jacks (`J1`, `J2`) each
ground their tip when nothing is plugged in and feed separate **75 kΩ** series
resistors (`R1`, `R2`) straight into the grid of the first **6SC7** triode
(`V1A`). There is no separate 1 MΩ input grid-leak resistor: with one guitar
plugged in, the unused jack's shorting contact gives `V1A`'s grid a 75 kΩ DC
return to ground (and a 150 kΩ AC load across the active jack). `V1A` uses a
**250 kΩ** plate load (`R4`) tied to `B+3`.

**Shared cathode and interstage divider (V1A → V1B).** Because the 6SC7 brings
both triode sections out to one **common cathode** on pin 6 (drawn as a single
long cathode bar inside one envelope on G-DH), `V1A` and `V1B` share one
**2.5 kΩ** cathode bias resistor (`R3`, lettered `"2500"`) bypassed by
**25 µF · 25 V** (`C1`, lettered `"25-25"`). `V1A`'s plate couples through
**0.02 µF · 600 V** (`C2`, lettered `".02-600"`) into a fixed voltage divider —
**250 kΩ** in series (`R5`) and **75 kΩ** to ground (`R6`) — whose junction
feeds `V1B`'s grid directly. That divider pads the first stage down by about
12.7 dB (a factor of 0.23) while providing `V1B`'s DC grid return, with no
volume pot between the two preamp halves. `V1B` uses a matching **250 kΩ**
plate load (`R7`) tied to `B+3`.

**Volume and Tone controls.** `V1B`'s plate couples through **0.02 µF · 600 V**
(`C3`, lettered `".02-600"`) to the top lug of the **1 MΩ** Volume pot (`VR1`,
bottom lug grounded) and simultaneously to the **wiper** of the **1 MΩ** Tone
pot (`VR2`). Neither pot carries a printed function label on G-DH — both are
lettered `"1 MEG."` only. The Tone pot is a three-terminal single-knob blend:

- One end connects through **0.005 µF · 600 V** (`C4`, lettered
  `".005-600"`) to ground, shunting treble off the Volume input when turned
  toward that end.
- The other end connects through **500 pF** (`C5`, lettered `".0005"`, no
  voltage rating printed) to the Volume wiper and 6V6 grid, bypassing treble
  around the Volume pot when turned the opposite way.

G-DH marks no direction of rotation, and a schematic alone cannot show it. Our
schematic puts the 500 pF end of the Tone pot clockwise, so the sound brightens
clockwise, and the coupling-capacitor end of the Volume pot clockwise, so the
level rises clockwise. Both directions are our reading.

The Volume wiper feeds the 6V6 control grid directly, with no separate grid-leak
resistor beyond the Volume pot track itself. There is no negative feedback loop.

**Output stage (V2).** The single-ended **6V6** (lettered `"6V6"` on G-DH) is
cathode-biased by **500 Ω** (`R8`) bypassed with **25 µF · 25 V** (`C6`,
lettered `"25-25"`). Its plate feeds the output transformer primary (`T2`) from
**`B+2`**, while its screen grid connects straight to **`B+3`**, sharing the
same filtered rail as both 6SC7 plates. The output transformer secondary wires
directly to the speaker's voice coil with no speaker jack drawn. The ground
at the speaker is drawn on the body of its symbol, which we read as the frame;
neither secondary lead is drawn grounded.

**Power supply (V3).** On the mains side, an SPST power switch (`SW1`, lettered
`"AC SWITCH"`) sits in one primary lead and a **2 A** fuse (`F1`, lettered
`"2 AMP. FUSE"`) in the other, with a **0.05 µF · 600 V** line capacitor (`C10`,
lettered `".05-600"`) from the transformer side of the fuse to chassis ground.
The power transformer (`T1`) supplies a center-tapped high-voltage secondary
(center tap grounded), a 5 V rectifier filament winding for the **5Y3**
full-wave rectifier (`V3`, lettered `"5Y3"`), and a 6.3 V heater winding with
one leg grounded and the other feeding a single heater bus (`"TO ALL 6.3 VOLT
FILAMENTS"`). No pilot lamp is drawn. The rectifier feeds an **8 µF · 450 V**
reservoir (`C7`, `B+1`), a **500 Ω** dropper (`R9`) into a second
**8 µF · 450 V** filter (`C8`, `B+2`), and a **25 kΩ** dropper (`R10`) into a
**16 µF · 450 V** filter (`C9`, `B+3`). Our schematic leaves out the 5 V and
6.3 V windings, the tube heaters and the ground on the speaker frame.

## Unprinted specifications on G-DH

G-DH prints no DC voltage chart, no date, no output power rating, no resistor
wattages, no potentiometer tapers or function labels, no tube pin numbers, no
voltage rating on the 500 pF tone capacitor (`C5`), no power or output
transformer part numbers or impedances, no HT winding AC voltage, no speaker
size or impedance and no pilot lamp. The parts list leaves those gaps open
rather than borrowing numbers from later Princetons. Part types such as carbon
comp or film and the 1/4 in jack size are our choice; G-DH does not print them.
Socket pin numbers on our schematic follow the RETMA 8S (6SC7), 7AC (6V6GT) and
5T (5Y3GT) basing diagrams from the tube data sheets. Which of the
6SC7's two sets of pins serves the input stage is our choice, since G-DH numbers
neither half.

## Simulated operating points

Because G-DH prints no voltage chart, the DC simulation drives `B+1` at an
assumed **340 V** — the reservoir voltage printed for two related single-ended
5Y3GT / 6V6GT circuits, the 5C1 Champ and the 5D2 Princeton (on the 5D2 the first
digit is blotted, so 340 is a probable reading). Every
downstream node is computed by ngspice from that assumed reference and this
site's clean-room 6SC7 and 6V6GT models:

- **`B+2`:** **324.6 V** across the 500 Ω dropper (`R9`), feeding the output
  transformer primary (primary DC resistance omitted).
- **`B+3`:** **245.3 V** after the 25 kΩ dropper (`R10`), feeding both the 6V6
  screen and both 6SC7 plates.
- **`V1A` and `V1B` plates (`P1A`, `P1B`):** **150.9 V** each (0.38 mA per
  triode across 250 kΩ), comfortably within the 6SC7's 250 V design-centre
  plate limit.
- **`V1` shared cathode (`K1`, pin 6):** **1.89 V** (0.76 mA combined across
  2.5 kΩ).
- **`V2` 6V6 cathode (`K2`):** **15.0 V** (30.1 mA total cathode current —
  27.7 mA plate and 2.4 mA screen across 500 Ω). Neglecting output-transformer
  primary resistance, quiescent plate dissipation is **8.6 W** (71% of the
  6V6GT's 12 W design-centre limit).
