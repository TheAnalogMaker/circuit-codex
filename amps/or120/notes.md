# OR120 — 120-watt Graphic OR120-style

This page documents the **120-watt Graphic** amplifier from the Musonic Inc.
sheet titled *"ORANGE 120 WATT GRAPHIC Mk II"* (dated
10 January 1974). The sheet carries the name and Des Plaines, Illinois address
of Musonic Inc., a marketing and sales firm; factory authorship is not proven.
This page was [compared line by line with that sheet](https://github.com/TheAnalogMaker/circuit-codex/blob/main/docs/2026-12-24-source-review.md)
on 24 December 2026.
That date is the only one on the sheet, so 1974 is the only year given here. A printed note
says the 80-watt unit is identical with only two EL34 output valves.

Unlike the Marshall and Hiwatt 100-watt heads, this circuit uses only **two
ECC83** bottles for the entire preamp, driver and phase inverter, paired with
four fixed-biased **EL34** pentodes behind a solid-state bridge rectifier. The
two defining front-end features are a passive **Bass/Treble** tone network
ahead of the volume control and a six-position **FAC** rotary capacitor selector
between the second gain stage and the driver. The sheet does not say what FAC
stands for.

## Circuit walkthrough (short form)

The sheet prints no reference designators on valves, resistors, capacitors,
controls or jacks. All designators on this page are functional descriptions.

**Input and V1A.** Two input jacks each pass through 68 kΩ stoppers to **V1A**
(half of the first ECC83). The upper jack's switching contact goes to the lower
jack's tip, so a plug in the lower jack alone feeds both stoppers. The lower
jack's own contact goes to ground, and 1 MΩ runs from its tip to ground. A
separate 220 kΩ grid leak sits at the grid junction. V1A carries a 220 kΩ plate
load (lettered HS, probably high stability) off the +330 V
preamp rail and a 2.2 kΩ cathode resistor bypassed by 47 µF (whose voltage
rating is soft on the scan: 15 V or 16 V).

**Bass/Treble tone network and Volume.** A 0.068 µF · 400 V capacitor couples
V1A's plate to a passive James-style two-knob network. The Bass branch runs
through 100 kΩ into a 1 MΩ log potentiometer over a 22 kΩ foot resistor, with
0.0022 µF (rating soft, reads 160 V) bridging the upper half and
0.022 µF · 400 V bridging the lower half. The Treble branch takes
0.0015 µF · 160 V into the top of the Treble potentiometer (whose value and
taper are **not printed** on the sheet), over 0.01 µF · 400 V to ground. A
100 kΩ resistor joins the Bass wiper to the Treble wiper, which feeds the top
of the 1 MΩ log Volume control. A 330 pF · 160 V bright capacitor bridges the
Volume pot's top lug and wiper.

**V1B and the six-position FAC switch.** The Volume wiper drives **V1B**
directly (its 1 MΩ track provides the grid return), with a 220 kΩ plate load
and a 2.2 kΩ cathode resistor bypassed by 47 µF (rating soft: 18 V or 19 V).
From V1B's plate, 0.068 µF · 400 V feeds the wiper of the **FAC** six-position
rotary selector. The sheet does not number the contacts or show a setting: the
numbers on our schematic, and the position it shows, are ours. Five capacitors
sit in series around the switch arc (330 pF, 0.001 µF, 0.0022 µF, 0.0047 µF and
0.0047 µF), progressively rolling off low
frequencies as the switch turns away from full bypass (position 6).

**Echo loop and Slave output.** Below the FAC output, a 100 kΩ resistor feeds
the Echo Out jack, a second 100 kΩ connects across to the Echo In / Slave
output junction, and a third 100 kΩ isolates the Echo In jack. A 1 MΩ grid
leak returns **V2A**'s grid to ground.

**Driver (V2A) and direct-coupled cathodyne (V2B).** The second ECC83 carries
the driver and phase inverter. V2A's plate load is taken as **390 kΩ**: the
printed value reads 390K or 340K because its middle digit is filled in, and
390K is handwritten beside it with an arrow. It is shunted by a 0.001 µF · 650 V capacitor. Its cathode uses 1.5 kΩ
in parallel with the 1 kΩ linear **Boost** pot (whose wiper bypasses to ground
through 0.47 µF · 400 V) and receives negative feedback from the 15 Ω
output-transformer tap (terminal C) through 15 kΩ.

V2A's plate couples directly to **V2B**'s grid with no blocking capacitor. V2B
is a **cathodyne** (concertina) phase inverter with matched 100 kΩ plate and
cathode loads off the +370 V rail.

**Output stage.** Four **EL34** pentodes run in parallel push-pull with all
four cathodes grounded. The upper phase couples from V2B's plate through a
capacitor taken as 0.068 µF · 400 V (its last digit is soft: .068 or .065); the lower phase couples from V2B's cathode through
0.068 µF · 400 V. Each pair shares one 220 kΩ grid leak to the bias rail
(terminal D), and each valve has its own 2.2 kΩ grid stopper and 1 kΩ · 5 W
screen stopper off rail B (+470 V). The output transformer primary centre tap
sits on terminal A (ahead of the choke); the secondary carries 3.75 Ω, 7.5 Ω
and 15 Ω taps. A selector connects one tap to the two parallel speaker jacks; the
sheet draws it at 7.5 Ω. The feedback take-off does not follow the selector.

**Power supply and bias.** Mains switches both conductors through a DPST switch
and feeds a selectable 115 / 200 / 220 / 240 V primary through a fuse marked
5 A slo-blo at 110 V AC, or 3 A A/S with no voltage given. The mains earth goes
to ground. The centre-tapped HT
winding (voltage digits soft: 130, 150 or 180 V per half)
drives an eight-diode bridge (**8× 1N4005**, two in series per arm) into two
100 µF · 450 V reservoir capacitors in series, with the transformer centre tap
jumpered to their midpoint to balance the stack. A 1 A fuse feeds terminal A
and the filter choke (inductance and DC resistance not printed) to terminal B
(+470 V). Two 100 kΩ · 1 W resistors in series hang on rail B. The scan is cropped just
above them. Only what look like the lower edges of two capacitor symbols, and a
mark that is probably their ground, are left in view, so the two series filter
capacitors (taken as 32 µF · 450 V) and their connections are inferred. Two 33 kΩ · 1 W droppers
with 16 µF · 450 V capacitors produce the +370 V phase-inverter rail and the
+330 V preamp rail.

A separate 100 V winding, grounded at its other end, feeds a single 1N4005 diode, 22 kΩ, 10 µF · 160 V,
15 kΩ and a second 10 µF · 160 V into a 100 kΩ resistor paralleled with the
100 kΩ bias-adjust pot over 33 kΩ to ground. Its wiper feeds terminal D,
marked *"ADJUST BIAS To −37 VDC"*. The source sheet also draws two heater
windings, which our schematic leaves out: a centre-tapped one for the EL34s
(the figure on each half is unclear: it looks like 3.6 V, where half of 6.3 V
would be 3.15 V; the tap appears to be grounded) and
one for the ECC83s, with a pilot lamp and a 100 Ω hum pot whose wiper is
grounded. The label on that winding gives 7025 as well as ECC83. One more lead
runs from the ground bus to a point between the transformer's primary and its
secondaries, probably a screen; our schematic leaves it out.

## Why it sounds the way it does

The James-style Bass/Treble network sits between V1A and V1B ahead of the
Volume control, offering flatter midrange control than a Marshall or Fender
tone stack when centred. Downstream, the six-position FAC switch trims bass
before the high-gain driver (V2A), letting the player keep a big 120-watt
bottom end or tighten the front end for overdrive without touching the tone
controls. The direct-coupled cathodyne keeps the inverter stage simple, and
putting the Boost control on V2A's cathode shapes both gain and the feedback
loop simultaneously.

## A note on verification

The source is one low-resolution (1016 × 693) schematic scan. It has no
tabulated voltage chart, no drawing code and no stated measurement convention,
and no board-layout drawing was located. These points are open:

- **Not printed:** the Treble pot's value and taper, the choke's inductance and
  DC resistance, and the output transformer's primary impedance.
- **Out of view:** the scan is cropped at the top. The rail-B filter
  capacitors and their ground show only as lower edges, and the first number on
  one of the capacitor labels cannot be read.
- **Control directions:** the sheet marks none. On our schematic clockwise gives
  more bass, treble, volume and boost, and on the bias pot a more negative
  grid voltage. That is our reading.
- **Soft values:** the upper EL34 coupling capacitor (.068 or .065), the driver
  plate load (390K or 340K in print, 390K by hand), the cathode bypass ratings
  (47 µF at 15 or 16 V, and at 18 or 19 V), and the HT winding (130, 150 or 180 V per half).
  Only about 170 to 180 V per half gives a 480 V reservoir.
- **Terminal A:** the box reads 480 or 490 V; the simulation is driven at 480 V.
- **V2A:** the plate box reads 87 or 57 V, over an ink blot. Only 87 V is
  consistent with the 275 V box at V2B's plate, since V2B's grid is wired
  straight to V2A's plate; the simulation gives 81.8 V. The cathode box
  probably reads 0.4 V, against 0.43 V simulated.
- **V2B cathode:** the box reads 1?0 V with an unreadable middle digit. 100,
  140, 150, 160 and 180 V are all possible, and the shape looks most like 150
  or 160. The two 100 kΩ loads are equal, so 275 V at the plate of a 370 V rail
  puts the cathode at about 95 V, and only 100 V is consistent. A true 140 V or
  more would contradict the drawn circuit (275 V + 140 V = 415 V). The
  simulation gives 83.6 V.
- **Output-stage model limit:** at a 464 V screen and −37 V grid bias, this
  site's single-anchor EL34 model (fitted at a 250 V screen) predicts about
  100 mA plate current and 6.2 mA screen current per valve — roughly 48 W of
  plate dissipation against the 25 W design-centre rating. That is the same
  high-screen extrapolation noted on the DR103; the preamp and phase-inverter
  rails sit on terminal B and are unaffected by output-tube current.

Eight boxed voltages are compared with the simulation. The +370 V rail comes out
at 371.6 V, the +330 V rail at 325.3 V, the V1A and V1B plates at 171.0 V
against 170 V, their cathodes at 1.54 V against 1.4 V, V2A's cathode at 0.43 V
against 0.4 V, and V2B's plate at 288.0 V against 275 V. In V1B's two boxes the
first digit is filled in; 170 V and 1.4 V are the readings that fit the circuit.
