# 6G9 — Blonde Tremolux-style

The first piggyback Tremolux, drawn from the Fender Model 6G9 schematic
(drawing code D-FA). It pairs two tone-stacked channels (Bright adds one capacitor) with a
long-tailed-pair phase inverter, a bias-vary tremolo, and a fixed-bias pair of
**6BQ5** (`EL84`) output tubes behind a **GZ34** rectifier.

The D-FA drawing is a schematic page and a layout page, both with 6BQ5 output
tubes. Values and voltages here come from the schematic; pin numbers, pot lugs
and lead colours come from the layout. Neither page prints a date, an output
power or a speaker impedance.

## Signal path

**Two channels into two 7025 bottles.** Unlike the tweed 5G9 (one shared
12AY7), each channel gets its own **7025**: V1 carries Bright and V2 carries
Normal. On the layout page, the four 7025 and 12AX7 bottles wire
V1A, V2A, V3A and V4A to pins 1–2–3 and V1B, V2B, V3B and V4B to pins 6–7–8. Each input pair uses two switched jacks
with 68 kΩ stoppers and a single 1 MΩ grid leak at jack 1's tip: jack 1's
contact grounds its tip when unplugged, and jack 2's contact ties its tip to
jack 1's. Each first stage loads into 100 kΩ off the +300 V rail with its own
1.5 kΩ / 25 µF cathode.

**Tapped-ladder tone stacks.** Each first-stage plate drives a tone stack
directly with no blocking capacitor ahead of it: a 100 kΩ slope resistor, a
250 pF treble capacitor into a **350 kΩ Treble pot with a 70 kΩ tap**, a
0.1 µF capacitor from the slope foot to that tap, a 0.05 µF capacitor from the
slope foot to a 6.8 kΩ foot resistor, a 250 kΩ-A Bass rheostat from the tap to
that foot, and a 0.003 µF capacitor bleeding the Treble pot's cold lug to
ground. On the layout page, each Bass pot wires only its wiper (to the 70 kΩ tap) and
its counter-clockwise lug (to the 6.8 kΩ foot), leaving its clockwise lug bare.
The Treble wiper feeds a 1 MΩ-A Volume control; only the Bright channel adds a
47 pF bright capacitor across hot lug and wiper.

The schematic page prints no value for the two lower tone-stack capacitors of
the Bright channel. The layout page prints **0.1 µF** and **0.05 µF** for both
channels, so the Bright channel carries those values here. Neither page prints
a taper for the Treble pots.

**Second stages and mixing.** Each Volume wiper feeds its channel's second
triode (V1B, V2B), with no separate grid-leak resistor drawn: the Volume pot
itself is the grid's DC return to ground. Both halves load into 220 kΩ off the
+300 V rail and share one **1.5 kΩ / 25 µF** cathode pair (boxed `[X]` on the
drawing). Each plate feeds a 0.001 µF coupling capacitor and a 220 kΩ mixing
resistor into the phase inverter's hot grid.

**Phase inverter.** V4 is a 12AX7 long-tailed pair with 82 kΩ and 100 kΩ · 5 %
plate loads, a 47 pF plate-to-plate capacitor, and 1 MΩ grid leaks returned to
the tail junction. Below the joined cathodes sits 820 Ω to the tail junction,
6.8 kΩ to a foot node, 1.5 kΩ from that foot to ground, and a **27 kΩ**
negative-feedback resistor returning from the speaker winding. A 0.1 µF · 200 V
capacitor anchors the cold grid to the foot node. There is no Presence control.

**Output.** Two 0.1 µF couplers feed a fixed-bias **6BQ5 pair** through
220 kΩ · 5 % grid leaks off the −22.5 V supply. Cathodes are grounded.
**No screen stopper resistors are drawn** on either page: both screens tie straight
to the +398 V post-choke node `[Y]`. The 82 kΩ inverter plate
drives V5 (brown output-transformer lead) and the 100 kΩ plate drives V6 (blue
lead). The 45217 output transformer drives a
switching main speaker jack (whose contact shorts the secondary to ground when
unplugged) in parallel with an extension speaker jack.

## Bias-vary tremolo

V3 (12AX7) is a phase-shift oscillator direct-coupled to a cathode follower,
tapping the +398 V post-choke node. The oscillator uses a 470 kΩ plate load,
a 4.7 kΩ / 25 µF cathode, a 0.03 µF plate shunt to ground, and a
0.02 µF / 0.01 µF / 0.01 µF phase-shift ladder. Its **3.5 MΩ-RA Speed**
rheostat runs from the first ladder node (clockwise lug) with its wiper
strapped to its counter-clockwise lug through **100 kΩ** to ground; the second
node returns through 1 MΩ to the oscillator's +2.1 V cathode and to the
grounded RCA tremolo pedal jack (closing the footswitch shorts that node to
ground); the grid leaks through 1 MΩ to ground.

The cathode follower (V3B) connects its plate straight to +398 V, its grid
straight to V3A's plate, and its cathode through 470 kΩ to ground. A 0.03 µF
capacitor feeds the clockwise lug of the **250 kΩ-A Intensity** pot sitting in
the −22.5 V bias line (counter-clockwise lug on −22.5 V), whose wiper drives
the junction of the two 220 kΩ output grid leaks.

Both halves of V3 are excluded from the DC simulation: a running oscillator has
no static operating point, and V3B is direct-coupled to its swinging plate.
Their printed figures (+210 V plate and +2.1 V cathode on V3A; +398 V on V3B's
plate) are recorded for reference only. Because both tap the driven +398 V
node, omitting V3 moves no downstream simulated voltage; together the pair
draws roughly 0.85 mA.

## Power supply and bias

On the mains side, an SPST AC switch sits in one primary lead, a **3 A**
fuse (2 A on the layout page) sits in the other, and a two-position SPDT ground polarity switch on the
cord side of both connects a **0.05 µF · 600 V** capacitor from either mains
lead to chassis. A **125P6A** power transformer (`335-0-335 V AC` HT,
`30 V AC` bias tap, `5 V` rectifier winding, `6.3 V` centre-tapped heaters —
with a pilot lamp drawn across the heaters on the layout page) feeds a **GZ34**
rectifier into two parallel **16 µF · 450 V** reservoir capacitors at
**+400 V**. An SPST standby switch sits after the reservoir capacitors and
ahead of both the **45217** output transformer's centre tap (+400 V) and the
**125C1A** filter choke. Past the choke, node `[Y]` sits at **+398 V**
(16 µF · 450 V filter), feeding the 6BQ5 screens and tremolo. Two
**10 kΩ · 1 W** droppers (each with its own 16 µF · 450 V filter) step down
through an unprinted phase-inverter rail to **+300 V** for both 7025 bottles.

The bias supply, the same on both pages, rectifies the `30 V AC` tap through a diode (type not
printed) into a **10 µF · 50 V** filter, a **39 kΩ** series resistor, and a
second **10 µF · 50 V** filter shunted by a **56 kΩ** bleeder to ground, giving
**−22.5 V**. Both filter capacitors orient their positive terminals to ground.

## Schematic page versus layout page

| Item | Schematic page | Layout page |
|---|---|---|
| Mains fuse | `3 AMP` | `2 AMP` |
| Bright tone capacitors | No value printed | `.1` and `.05`, the same as Normal |
| Treble capacitor | `250` (pF) | `.00025` (µF), the same value |
| Pilot lamp | Not drawn | Across the 6.3 V leads (bulb type not printed) |
| Filter capacitors and 10 kΩ droppers | Drawn, with values | Not drawn; only the leads to the filter capacitors |
| Voltages | Printed | None printed |
| Bass and Speed pots | Rheostat symbols | Bass clockwise lugs bare; Speed wiper strapped to the counter-clockwise lug |

The fuse is the one real disagreement. The parts list carries the schematic's
3 A and says that the layout prints 2 A. No board layout is published here yet.

## Operating point versus the printed chart

Three nodes are driven at the printed figures: **+400 V** at the
reservoir and output-transformer centre tap, **+398 V** at post-choke node
`[Y]`, and **−22.5 V** on the bias line. Every other rail and stage pin is
solved from the drawn resistors.

The simulated preamp rail lands at **+310.1 V** against the printed **+300 V**
(+3.4 %). Both first stages simulate at **+203.5 V / +1.60 V** against printed
**+210 V / +1.6 V**. Both second-stage plates simulate at **+181.6 V** against
**+180 V**, and their shared cathode `[X]` at **+1.75 V** against **+1.6 V**
(+9.5 % — the largest deviation on the sheet, well inside the drawing's
±20 % meter band). The phase inverter lands at **+247.8 V / +239.6 V** plates,
**+19.9 V** joined cathodes, and **+18.1 V** tail junction against printed
**+240 V / +230 V / +20.9 V / +19 V** — all within about 5 %. The unprinted
phase-inverter supply rail solves to **+343.1 V**.

One real-world caveat stands out in the output stage. D-FA prints **+400 V** at
the output-transformer centre tap and **+398 V** at both 6BQ5 plates and
screens — roughly a third above the 300 V design-centre limiting value printed
on the Philips/Mullard EL84 and RCA 6BQ5 data sheets — with **−22.5 V** of
fixed bias. At a 398 V screen, an EL84 cuts off near −21 V, so the
single-anchor EL84 model (fitted at 250 V) extrapolates the idle pair far down
into its low-current tail (~7 mA per tube). Neither page prints an output-tube
current to compare it with.
