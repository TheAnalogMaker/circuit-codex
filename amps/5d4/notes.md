# 5D4 — Tweed Super-style

The last wide-panel Tweed Super (1954–1955), pairing two paralleled 12AY7 input
bottles with a 12AX7 driver and self-balancing paraphase inverter, a
cathode-biased 6L6G output pair and a 5U4G rectifier. It sits immediately ahead
of the narrow-panel redesign (5E4-A), which replaced the paraphase with a
cathodyne, moved to fixed bias and introduced the cathode-follower treble/bass
tone network.

## Circuit walkthrough

Four switching input jacks feed two channels with no grid stoppers — each jack
carries its own 1 MΩ leak to ground, the second jack's normalling contact links
to the first jack's tip, and the first jack's normalling contact grounds the
empty channel. Both halves of **V1** (12AY7, Channel 1) are wired in parallel,
and both halves of **V2** (12AY7, Channel 2) are wired in parallel; page 1 of
the Fender layout straps pins 1–6, 2–7 and 3–8 on both sockets. Each bottle
uses a 100 kΩ plate load, and all four triode sections share one **470 Ω · 1 W**
cathode resistor bypassed by **25 µF · 25 V**.

Each channel couples through **0.05 µF · 600 V** onto the **wiper** of its own
1 MΩ volume control. The grounded lug sits at the bottom (counterclockwise), and
the upper lug feeds the shared mixing line into **V3A**'s grid. A **1 MΩ** tone
pot blends the two halves of the circuit: its counterclockwise end bleeds to
ground through **0.005 µF · 600 V**, its clockwise end reaches the Channel 1
volume wiper through a **500 pF** mica capacitor, and its wiper joins the V3A
grid mixing node.

**V3** (12AX7) splits between a driver and a **self-balancing paraphase**
inverter, both with 100 kΩ plate loads and a **100 pF** capacitor bridged across
the two plates. **V3A** uses a bypassed **1.5 kΩ** cathode resistor and drives
the upper 6L6G (**V4**) through a **0.05 µF · 600 V** coupler. **V3B** uses an
unbypassed **1.5 kΩ** cathode resistor; its grid sits at the junction of V4's
**220 kΩ** leak and V5's **270 kΩ** leak, returning to ground through **50 kΩ**.
A **1 MΩ** global negative-feedback resistor runs straight from the output
transformer's secondary hot lead (and speaker jacks) back to V4's grid.

The **6L6G** pair shares a **250 Ω · 10 W** cathode resistor bypassed by
**25 µF · 25 V**, with screens directly on the **+280 V** node and plates fed
through the output transformer's centre tap from **+370 V**. The power supply
uses a **5U4G** rectifier, a **2 A** fuse, a **0.05 µF · 600 V** line-to-ground
capacitor from the fused side, a standby switch lifting the high-tension centre
tap from ground, two **10 kΩ · 1 W** rail droppers and four **16 µF · 450 V**
filter capacitors.

## Discrepancies between the two I-ED pages

Both pages of Fender drawing `I-ED` are unusually clear, and they agree on
almost every part and value. Three real differences appear on the sheets:

- **Extra 16 µF filter capacitor (C11).** Both pages draw four `16 µF · 450 V`
  filter capacitors across three B+ nodes. Page 1 (layout) parallels the extra
  can with the first cap on the **+370 V** reservoir (`32 µF / 16 µF / 16 µF`).
  Page 2 (schematic) parallels it with the last cap on the **+235 V** preamp
  rail (`16 µF / 16 µF / 32 µF`). The schematic drawing here follows page 2.
- **Wattage markings.** Page 2 marks both 10 kΩ droppers `10K-1W` and the shared
  12AY7 cathode resistor `470-1W`. Page 1 prints `10 K` and `470` without
  wattage ratings. Both pages mark the output cathode resistor 250 Ω · 10 W.
- **Pilot lamp.** Page 1 draws `PILOT LITE` wired to the 6.3 V heater bus; page
  2 omits the pilot lamp and notes `TO ALL 6.3 VOLT FILAMENTS`.

## How the 5D4 differs from the narrow-panel 5E4-A

| Feature | 5D4 (`I-ED`) | 5E4-A (`G-EE`) |
|---|---|---|
| Input stages | 2 × 12AY7, both halves paralleled, shared 470 Ω | 1 × 12AY7, one half per channel, shared 820 Ω |
| Grid stoppers | none | 68 kΩ on each jack |
| Tone network | 1 MΩ wiper-fed blend (500 pF / 0.005 µF) | Cathode-follower treble/bass |
| Phase inverter | 12AX7 self-balancing paraphase (`220 kΩ / 270 kΩ / 50 kΩ`) | 12AX7 driver + split-load cathodyne |
| Output tubes & bias | 2 × 6L6G, cathode bias (`250 Ω · 10 W`) | 2 × 6V6GT, fixed bias (selenium cell, −32 V) |
| Negative feedback | 1 MΩ to upper 6L6G grid | 56 kΩ to driver cathode + 5 kΩ presence |
| Standby switch | lifts HT centre tap from ground | lifts HT centre tap from ground |

## Operating point and printed voltages

Page 1 prints ten node voltages under the notice `VOLTAGES READ TO GROUND WITH
ELECTRONIC VOLTMETER. VALUES SHOWN + OR - 20%`. Driving B+1 at the printed
**+370 V** and simulating the exact topology with the site's 12AY7, 12AX7 and
5881/6L6-family models lands every single derived node inside that ±20 % band:
nine of the ten fall within 5 % of the printed figure (`BP2` at 275.3 V against
280 V, `BP3` at 230.6 V against 235 V, `K66` at 20.9 V against 22 V, both
12AX7 plates at 149.1 V against 155 V, both 12AX7 cathodes at 1.22 V against
1.2 V and both paralleled 12AY7 plates at 88.6 V against 90 V). The shared
12AY7 cathode (`KAY`) simulates at **1.33 V** against a printed **1.6 V**
(−16.6 %), still inside ±20 %.

Because no separate 6L6G SPICE model is carried, the simulation borrows the
5881/6L6GC-family model. Maximum-rating or headroom figures from that model
reflect the 6L6GC family rather than the lower-rated coke-bottle 6L6G.
