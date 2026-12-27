# AC15 — Vox AC15-style

The AC15 was Jennings Musical Industries' first guitar amplifier, a British
15-watt combo from the end of the 1950s, and the circuit documented here is its
third revision: JMI drawing OA/031, *"VOX AC.15" amplifier circuit No. 3*, drawn
on 29 April 1960 and signed off by Dick Denney. It is the version that put the
phase-shifting vibrato back inside the amplifier rather than in a box on the
back, and it stayed in production into 1963 with only the small changes its
modifications box records.

Almost nothing about it is done the way an American amplifier of the same year
does it. There is no tone stack. There is no bias supply. The two channels do not
mix before the phase inverter — they mix *inside* it. The first valve is a
pentode, not a triode. Every one of those choices is audible.

## Circuit walkthrough (short form)

**Normal channel.** Two switched input jacks, each with its own 68 kΩ stopper and
one 1 MΩ leak between them, feed an **EF86 pentode**, running
a 220 kΩ anode load, a 1 MΩ screen feed bypassed by 0.1 µF, and a 2.2 kΩ cathode
resistor with a 25 µF bypass. This is not a Vox invention: it is Philips' own
published application circuit for the valve, reproduced part for part — the
datasheet tabulates a voltage gain near 200 for exactly this network, several
times what a triode stage delivers in the same place. The anode couples out
through 0.01 µF into the **Brilliance** switch, and from there to a 500 kΩ volume
control. The switch works on a 250 pF capacitor sitting in series with that
signal path: leave the switch open and everything has to cross the small cap, so
only the top end gets through; close it and the cap is shorted out, restoring the
full-range coupling.

**Vibrato/Tremolo channel.** Its own pair of inputs feeds an ECC83. The second
half of that valve drives two phase-shift networks, taking opposite phases from
its anode and its cathode circuit. Each network feeds one half of an **ECC82**
modulator. A second ECC83 makes the wobble: one half is a phase-shift oscillator,
and the other splits its output into two opposite signals that turn the two ECC82
halves up and down in turn. The two halves share one anode load, so the output
swings between the two phases. That is vibrato. The switch lettered *trem on/off*
grounds one network through 0.1 µF, so only one half passes signal and its level
rises and falls: tremolo. The result runs through a ladder of 0.005 µF capacitors
and 1 MΩ resistors to a 500 kΩ volume control.

**Speed** is a three-position switch (330 kΩ, 560 kΩ or 1 MΩ), not a pot.
**Depth** is a 500 kΩ preset in series with 150 kΩ. A footswitch starts and stops
the oscillator.

**Phase inverter.** Both channels arrive here, at a **long-tailed pair** (ECC83,
100 kΩ anode loads, a 1.2 kΩ shared cathode resistor over a 47 kΩ tail, both
1 MΩ grid leaks returned to the tail junction) — but not at the same grid. The
Normal volume drives one side, the Vibrato/Tremolo volume drives the other, so
the two channels are summed by the inverter itself. Playing into both inputs at
once is therefore not quite the parallel blend it would be in a Fender: the
channels enter in opposite phase.

**Top Cut.** The amp's only tone control, and it sits after the inverter, not
before it: a 250 kΩ pot in series with a 0.005 µF cap, bridged between the two
EL84 grid lines, after the coupling capacitors. The wiper is strapped to the end
on V3's line. Turning the control up shunts treble between the two phases, so it
darkens both channels at once. JMI marks no clockwise end; clockwise for more cut
is our reading.

**Output.** Two **EL84** pentodes, 1.5 kΩ grid stoppers, 220 kΩ grid leaks, and
100 Ω screen stoppers off the same rail as the anodes. Bias is a single shared
130 Ω cathode resistor with a 50 µF bypass — one resistor for the pair, no bias
supply and no adjustment — feeding an output transformer with 8 Ω and 15 Ω taps.
There is no negative-feedback loop anywhere around the output stage.

**Power.** An **EZ81** rectifier off a 300-0-300 V secondary feeds a 16 µF
reservoir, a 10–20 H choke and a second 16 µF can. There is no standby switch and
no pilot lamp on the drawing. Three 22 kΩ droppers hang off that +315 V rail, one
for each channel and one for the phase inverter. The mains side has a double-pole
switch, a 3 A fuse and taps from 115 through 245 V. The transformers came from
Haddon, the choke from Radiospares.

## Why it sounds the way it does

Three things carry most of the character. The EF86 front end supplies gain a
triode cannot, so the amp is already working hard at modest volume. The output
pair is cathode-biased and carries no feedback loop, which lets the stage
compress and bloom instead of stiffening up. And the Top Cut sits after the
inverter rather than in the preamp, so the top end is trimmed *after* the amp
has done its distorting — the reason a rolled-off AC15 still sounds bright-edged
rather than muffled.

The EF86 is also the amp's fragile part. It is a high-gain small-signal pentode
in a combo cabinet with a 12-inch speaker, and it is famously microphonic in that
job. It survived the scale-up: the first AC30/6, drawn on the same day as this
amp's own sheet, kept the EF86 on its Normal channel. It was the revision of
May 1961 that dropped it, replacing it with an ECC83 for exactly that reason —
in a louder cabinet the valve's sensitivity to vibration had become the
amplifier's weak point.

## A note on verification

The factory drawing annotates its working voltages beside the circuit but prints
no tabulated valve-voltage chart and states no measurement convention. In the main
signal path it gives +325 V at the reservoir, +315 V at the rail, +310 V at the
EL84 anodes, +220 V at the phase-inverter anode and, most likely, +90 V at the
EF86 anode; the first digit of that last figure is worn.
Simulated from the redrawn netlist, the phase inverter lands within 2% of its
printed figure and the output stage settles at an entirely believable 11 V of
cathode bias. The EF86 anode does not: it simulates about a quarter low. That
gap is in the tube model, not the circuit — Philips' own tabulated figures for
this exact resistor network predict an anode within a few volts of the printed
+90 V, while the archive's single-anchor EF86 model draws roughly 10% more
cathode current at this far-from-datasheet operating point, and a 220 kΩ anode
load turns 10% of current into a quarter of the voltage.

In the Vibrato/Tremolo channel, the simulated supply, anode and tail voltages
come out within 3% of the printed figures, with two exceptions. The driver valve's
tail simulates at 18.9 V against a printed 22 V, and the last valve's cathode at 21.8 V
against 18.5 V. The oscillator half of the last ECC83 is left
out of the simulation, because a running oscillator has no static operating point.
The supply for that channel therefore simulates a few volts high.

## A note on the drawings

The redrawn schematic carries every part and connection on OA/031 apart from the
heater wiring. Where the drawing shows two wires crossing without a joint, it
breaks one of them, so the Vibrato/Tremolo channel can be followed from end to
end. What is in doubt is a few figures. The resistor that feeds the output ladder
(RLM, R30 on the drawing) has a second digit that cannot be read: 12 kΩ is a later
redraw's reading, and 15 kΩ or 18 kΩ would also fit the printed voltages. One
capacitor in the second phase-shift network (CNB3, C25 on the drawing) looks more
like 360 pF, but the redraw prints 750 pF, which suits the parts around it better.
The parts list names the others.

The drawing's modifications box adds C42 in February 1961 and deletes C17 and R15,
the last capacitor and the last resistor of the output ladder. The circuit itself
was not redrawn: it still shows C17 and R15. The schematic keeps them (as CLAD5 and
RLAD4) and marks the deletion.

The board layout is **derived**. JMI published no board-layout sheet for the
AC15, and none has been located, so the diagram lays this circuit's own parts
out in signal order along the chassis on the house eyelet grid — a builder's
reference for the circuit rather than a record of the factory's tag-strip
construction, which is what the amplifier actually used. The Vibrato/Tremolo channel is left off the
board apart from its three valve sockets and its volume control; the schematic
draws the rest. For the parts the board does carry, every one that the
operating-point netlist models is checked automatically, terminal for terminal, to
sit on the same nets the simulation solves.

## The heater layer: a link removed

This board drawing used to close its heater chain with a link across the EF86's
two heater pins. The EF86 has two heater pins and no centre tap, so those two
pins *are* the supply's two legs, and a link between them is a short across the
supply at every voltage the valve permits. It was a drawing device — a drawn
pair already spans both of a socket's heater pins, so the chain's last hop never
needed one — and there is no factory board drawing to appeal to here in any
case, since this layout is derived. The link is gone.

The rest of the heater layer stays flagged as unestablished. OA/031 draws the
EF86's pin 4 to ground and marks the double triodes' heater pins as 4, 5 and 9,
but it does not draw which supply leg reaches which pin. What the board asserts is
the order a builder would wire the chain in, and it says so.
