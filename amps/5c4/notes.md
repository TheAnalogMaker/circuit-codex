# 5C4 — Wide-panel Tweed Super-style

The 5C4 is a wide-panel tweed Super with four input jacks, two paralleled preamp tubes, one tone control and a paraphase phase inverter driving a cathode-biased pair of 6L6Gs from a 5U4G rectifier. The drawing shows two speakers in parallel on output transformer 1848, and power transformer 6516.

## Which version this page draws

Fender's drawing covers two versions of one circuit. Both pages draw three octal **6SC7** preamp tubes and give other types in parentheses for the latest models: **12AY7**, **12AY7** and **12AX7**. The layout page adds that the circuit is the same.

This page draws the **latest version**, with the 12AY7s and the 12AX7. An earlier amp has a 6SC7 in each of those three positions. The 6L6G pair and the 5U4G do not change.

**Pin numbers.** The schematic page prints none. The layout page numbers octal sockets only, so it covers the 6SC7 version. Neither page shows a socket or heater wiring for the miniature tubes. The small numbers on V1, V2 and V3 in our schematic come from the 12AY7 and 12AX7 data sheets, and which half of each tube does which job is our choice.

| Stage | Our schematic, 12AY7 or 12AX7 pins (plate, grid, cathode) | Fender layout, 6SC7 pins (plate, grid, cathode) |
|---|---|---|
| V1 and V2, both halves in parallel | 6, 7, 8 and 1, 2, 3 | 2, 3, 6 and 5, 4, 6 |
| V3A, driven half | 6, 7, 8 | 5, 4, 6 |
| V3B, inverting half | 1, 2, 3 | 2, 3, 6 |

The 6SC7 has one cathode for both halves. Its heater is on pins 7 and 8, and the layout grounds pin 8 together with pin 1. Do not use octal pin numbers on a miniature socket. The 12AY7 and 12AX7 run from the same 6.3 V winding with pins 4 and 5 joined as one side of the heater and pin 9 as the other.

## How the circuit works

- **Input stages:** Each jack grounds its tip when nothing is plugged in, and feeds one grid through 0.1 µF · 200 V with a 5 MΩ resistor to ground. The two halves of V1 share one 250 kΩ plate load, and so do the two halves of V2. The cathodes go straight to ground, so the tubes bias themselves through the grid resistors.
- **Volume controls:** Each 0.1 µF · 600 V coupler feeds the **wiper** of its 1 MΩ volume control. The clockwise ends of the two controls are joined at V3A's grid, and the other ends are grounded. Both pages show this. The two controls therefore affect each other.
- **Tone control:** A 500 pF mica capacitor runs from the wiper of Volume 1 to the clockwise end of the 1 MΩ tone control. The other end goes to ground through 0.005 µF · 600 V, and the tone wiper joins the two volume controls at V3A's grid. Both pages agree. The capacitor is on channel 1 only.
- **Phase inverter:** V3A's plate drives one 6L6G grid through 0.05 µF · 600 V. A 250 kΩ and 6.8 kΩ divider from that grid to ground passes about 1/38 of the signal to V3B's grid. V3B's plate drives the other 6L6G through its own 0.05 µF · 600 V, with 250 kΩ to ground. The two halves share a 2.5 kΩ cathode resistor bypassed by 25 µF · 25 V, and 100 pF joins their plates. On the layout V3A drives the right-hand 6L6G socket.
- **Output stage:** Both cathodes share 250 Ω · 10 W, bypassed by 25 µF · 25 V. The transformer's centre tap is on the first supply point, and both screens are on the second.
- **Power supply:** Two 16 µF · 450 V capacitors in parallel, 10 kΩ, 16 µF · 450 V for the screens, 10 kΩ, and 16 µF · 450 V for the preamp and phase inverter. There is no choke and no standby switch. The 0.05 µF · 600 V mains capacitor goes to the chassis from the transformer side of the fuse.

## Where the two pages differ

The two pages agree on the circuit and on every value they both print. Each shows some things the other leaves out:

- **Speaker jacks:** The schematic page has one. The layout page has two, joined at the tip, and says early models have one. Our schematic follows the layout. The layout does not show the extension jack's ground side; we ground it.
- **Pilot lamp:** Only the layout shows it.
- **Transformer numbers and speakers:** Only the schematic page shows them.
- **Feedback resistor:** A note on the layout says later models have 1 MΩ from the voice coil to the grid of the second 6L6G. Neither page draws it or says which tube is the second, so our schematic leaves it out.

## What the drawing leaves open

- **Voltages:** Neither page prints one, although the layout carries Fender's usual ±20% voltmeter notice.
- **Dates and power:** Neither page has a date, a drawing code or a power rating. The years come from our Super family history and 20 W is our estimate. The footer of the schematic page names Columbia Records Distribution Corp..
- **Part details:** Control tapers, resistor wattages (except the 10 W part), jack size, speaker size and impedances are not printed. The 10-inch speaker size in the parts list comes from our Super family history. Nor are capacitor polarity marks; ours follow from the circuit. The part types in the parts list are our choice, except the mica capacitor in the tone control.
- **Names:** The drawing gives the parts no designators and the channels no names. Channel 1 here is the one with the 500 pF capacitor.

## Simulated voltages

With nothing printed to work from, the simulation starts from an assumed **+390 V** at the first supply point. That figure comes from the drawing of the 5E4-A Super, a different circuit with a fixed-bias 6V6GT pair. A real 5C4 may well differ. Nothing below has been compared with a published voltage.

- **Supply:** The screens sit near +306 V and the preamp supply near +278 V.
- **Output stage:** The shared cathode sits near +23.6 V, about 94 mA for the pair. Each plate dissipates about 16.3 W, against the 6L6G's 19 W rating. The screens are about 283 V above the cathodes, which is over the original 6L6G's 270 V limit, another reason to treat +390 V with care. The simulation uses the 5881 tube model for the 6L6G.
- **V1 and V2:** The simulated plates sit near +27 V, which is too low. The 12AY7 model has no grid current, so it leaves the grids at 0 V. In a real tube a tiny grid current through 5 MΩ makes the grid slightly negative and the plate sits higher.
- **V3:** Both plates sit near +181 V, with about +1.9 V on the shared cathode.
