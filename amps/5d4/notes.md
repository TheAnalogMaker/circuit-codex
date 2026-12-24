# 5D4 — Tweed Super-style

The last wide-panel Tweed Super (1954–1955): two 12AY7 input tubes, a 12AX7
driver and self-balancing paraphase inverter, a cathode-biased 6L6G output pair
and a 5U4G rectifier. The narrow-panel redesign that followed (5E4-A) replaced
the paraphase with a cathodyne, moved to fixed bias and introduced the
cathode-follower treble/bass tone network.

## Circuit walkthrough

Four switching input jacks feed two channels with no grid stoppers. Each jack
has its own 1 MΩ leak to ground and its own triode grid: in each 12AY7, jack 1
goes to pin 7 and jack 2 to pin 2. The plates of each tube are strapped together
(pins 1–6), and so are its cathodes (pins 3–8), so the two halves share one
**100 kΩ** plate load. All four triode sections share one **470 Ω · 1 W** cathode
resistor bypassed by **25 µF · 25 V**.

The jack contacts decide what the second half does. With only jack 1 in use,
jack 2's contact rests on jack 1's tip and both halves amplify the same signal.
With both jacks in use, each half takes one of them and the two mix at the shared
plate. With only jack 2 in use, jack 1's contact grounds the other half's grid.

Each channel couples through **0.05 µF · 600 V** onto the **wiper** of its own
1 MΩ volume control. One end of each control is grounded and the other ends join
at the mixing line into **V3A**'s grid. A **1 MΩ** tone pot sits on Channel 1:
one end reaches the Channel 1 volume wiper through a **500 pF** mica capacitor,
the other goes to ground through **0.005 µF · 600 V**, and its wiper joins the
mixing line. The layout draws the grounded lug of each volume control, and the
0.005 µF lug of the tone control, on the left; neither page marks the direction
of rotation or a taper.

**V3** (12AX7) splits between a driver and a **self-balancing paraphase**
inverter, both with 100 kΩ plate loads and a **100 pF** capacitor bridged across
the two plates. **V3A** uses a bypassed **1.5 kΩ** cathode resistor and drives
the upper 6L6G (**V4**) through a **0.05 µF · 600 V** coupler. **V3B** uses an
unbypassed **1.5 kΩ** cathode resistor; its grid sits at the junction of V4's
**220 kΩ** leak and V5's **270 kΩ** leak, returning to ground through **50 kΩ**.
A **1 MΩ** feedback resistor runs from the output transformer's live secondary
lead (and speaker jacks) to V4's grid. The drawing does not mark the winding's
polarity, so it does not say whether that feedback is negative.

The **6L6G** pair shares a **250 Ω · 10 W** cathode resistor bypassed by
**25 µF · 25 V**, with screens directly on the **+280 V** node and plates fed
through the output transformer's centre tap from **+370 V**. The power supply
uses a **5U4G** rectifier, a **2 A** fuse, a **0.05 µF · 600 V** line-to-ground
capacitor on the transformer side of the fuse, a standby switch lifting the
high-tension centre tap from ground, two **10 kΩ · 1 W** rail droppers and four **16 µF · 450 V**
filter capacitors: two in parallel at **+370 V**, one at **+280 V** and one at
**+235 V**.

## The two I-ED pages

The layout (page 1) and the schematic (page 2) agree on every connection and
value they both show. They differ only in what each one letters:

- **Wattage.** Page 2 marks both 10 kΩ droppers and the shared 12AY7 cathode
  resistor 1 W. Page 1 prints those values without a rating. Both mark the output
  cathode resistor 250 Ω · 10 W.
- **Capacitor types.** Page 1 letters the 500 pF part as mica. It draws the
  capacitor across the 12AX7 plates as a round part marked 100 MMF, which page 2
  writes as .0001.
- **Pilot lamp.** Page 1 only, with one lead drawn. The ground return shown here
  follows page 2, where one side of the 6.3 V winding is grounded.
- **Pins, wire colours and voltages.** Page 1 only.

Neither page prints an output power, a date, a transformer type or impedance, a
speaker size or names for the two channels. "Channel 1" here is the one with the
tone control. The 26 W on this page is a nominal estimate, not a printed figure.

## How the 5D4 differs from the narrow-panel 5E4-A

| Feature | 5D4 (`I-ED`) | 5E4-A (`G-EE`) |
|---|---|---|
| Input stages | 2 × 12AY7, one half per jack, plates tied, shared 470 Ω | 1 × 12AY7, one half per channel, shared 820 Ω |
| Grid stoppers | none | 68 kΩ on each jack |
| Tone network | 1 MΩ wiper-fed blend (500 pF / 0.005 µF) | Cathode-follower treble/bass |
| Phase inverter | 12AX7 self-balancing paraphase (`220 kΩ / 270 kΩ / 50 kΩ`) | 12AX7 driver + split-load cathodyne |
| Output tubes & bias | 2 × 6L6G, cathode bias (`250 Ω · 10 W`) | 2 × 6V6GT, fixed bias (selenium cell, −32 V) |
| Feedback | 1 MΩ to one 6L6G grid, polarity not marked | 56 kΩ to driver cathode + 5 kΩ presence |
| Standby switch | lifts HT centre tap from ground | between the rectifier and the first filter capacitor |

## Operating point and printed voltages

Page 1 prints voltages to ground, read with an electronic voltmeter, ±20 %.
Its **+370 V** at the first filter capacitors is the one figure given to the
simulation; the other ten printed readings are results.

| Node | Printed | Simulated |
|---|---|---|
| Screens (B+2) | 280 V | 275.3 V |
| Preamp supply (B+3) | 235 V | 230.6 V |
| 6L6G cathodes | 22 V | 20.9 V |
| 12AX7 plates (each) | 155 V | 149.1 V |
| 12AX7 cathodes (each) | 1.2 V | 1.22 V |
| 12AY7 plates (each tube) | 90 V | 88.6 V |
| 12AY7 cathodes (shared) | 1.6 V | 1.33 V |

All are inside ±20 %, and all but the 12AY7 cathode are within 5 %. That one is
17 % low, but the printed figures do not quite agree with each other there: 145 V
across each 100 kΩ load is 2.9 mA for the pair of tubes, which puts 1.36 V across
470 Ω.

No voltage is printed at the 6L6G plates. The simulation ignores the output
transformer's winding resistance and puts them at the +370 V supply.

Because no separate 6L6G SPICE model is carried, the simulation borrows the
5881/6L6GC-family model. Maximum-rating or headroom figures from that model
reflect the 6L6GC family rather than the lower-rated coke-bottle 6L6G.
