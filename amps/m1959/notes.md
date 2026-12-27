# Model 1959 — Super Lead 100-style

The Marshall model 1959 is the 100-watt Super Lead: the amplifier most people
mean when they say "Plexi". It began as a special order — 100-watt heads built
for players who wanted more than the 45-watt amplifier could give them on
stage — and became Marshall's catalogue number 1959, produced from 1965 until
1981.

The signal path is the one the whole lead line shares — the 50-watt model 1987
carries the same one two years later. Four inputs feed two deliberately
unmatched channels into one ECC83; a second ECC83 provides a gain
stage and a direct-coupled cathode follower ahead of the treble-middle-bass tone
stack; a third drives a long-tailed-pair phase inverter. What changes at 100
watts is behind the inverter: **four** EL34 pentodes in parallel push-pull, two
per phase, over a solid-state bridge rectifier and a filter bank of paired
100 µF capacitors. There is no rectifier valve to sag, and there is a great deal
of power supply behind the output valves, which is much of why the 1959 stays
tight and loud where smaller amplifiers compress.

"Plexi" names the circuit and its voicing, not the panel: Marshall switched from
the gold acrylic (Perspex) front panel to a brushed-metal panel around 1969, so
the factory drawing cited here (Unicord, July 1970) is metal-panel era.

## Circuit walkthrough (short form)

Two channels, each with two input jacks (a 68 kΩ stopper per jack, and a 1 MΩ leak
at the second jack's tip) →
**V1** ECC83, one triode per channel (100 kΩ plates). The drawing prints no channel
names, so we tell them apart by their parts. The upper pair of jacks feeds a triode
with a cold 2.7 kΩ cathode, a 0.68 µF partial bypass and a 0.0022 µF coupling cap.
The lower pair feeds one with 820 Ω, fully bypassed by 250 µF, and a 0.022 µF
coupling cap. Each has its own 1 MΩ volume. The upper-jack channel is also the one
with the two extra treble capacitors: 0.005 µF from the top of its volume to the
wiper, and 500 pF across its 470 kΩ mixing resistor. The other channel has neither.
The two channels
mix through 470 kΩ resistors into **V2A** (100 kΩ plate, 820 Ω / 0.68 µF
cathode) → **V2B cathode follower, DC-coupled** (100 kΩ load) → tone stack
(33 kΩ slope, probable; 500 pF treble into 250 kΩ, 0.022 µF bass into 1 MΩ, 0.022 µF
middle into 25 kΩ) → **long-tailed-pair phase inverter** (**V3**: 82 kΩ plate on
the driven side and 100 kΩ on the other, 470 Ω over a 10 kΩ tail, both 1 MΩ grid
leaks returned to the tail junction, 47 pF across the plates).

From there the two phases split: each 0.022 µF coupler feeds a pair of EL34s
through 5.6 kΩ grid stoppers, with one 120 kΩ grid leak per pair carrying the
adjustable negative bias. (The first digit of that value is blotted on the drawing:
it could be 120 kΩ or 220 kΩ.) Every screen grid has its own 1 kΩ stopper. The
output transformer offers 16, 8 and 4 Ω taps, and negative feedback returns from
the 8 Ω tap through a 47 kΩ resistor to the cold end of the inverter's tail,
where a 5 kΩ presence control shunts the top of the feedback band to ground.

Power: a universal-primary mains transformer (110/120/200/225/245 V taps), a
centre-tapped HT winding with a 0.22 µF capacitor across each half, and a silicon
bridge. A first series pair of 100 µF capacitors sits on the bridge output, with its
midpoint on the winding's centre tap. That node feeds the output transformer's
centre tap through a 1 A fuse, then a **choke** (no value printed) to the screen
node. The screen node has a second series pair of 100 µF, this one with a 56 kΩ
sharing resistor across each half, and feeds the four screen stoppers. A
20 kΩ / 1 W dropper takes it down to the phase inverter and two
further 10 kΩ / 1 W droppers step it down again for the second stage and the
input valve. There are four 50 µF capacitors on those rails: two at the phase
inverter and one at each of the others. The negative grid
bias comes from its own winding on the mains transformer, one end grounded:
through 27 kΩ into its own diode, then 8 µF, 15 kΩ and a second 8 µF at the
bias node, which a 47 kΩ and a 27 kΩ trimmer bleed to ground.

Our schematic and board leave out some things the drawing shows: the switch
contacts on the input jacks (each upper jack's to the second jack's tip, each second
jack's to ground), the 1 A fuse, the two-pole standby switch between the HT winding
and the bridge, and the mains side (4 A fuse, single-pole switch, voltage selector).
The heater winding, its grounded centre tap and the pilot lamp are on the board
drawing only. The simulation treats the two sides of the choke as one rail, because
the drawing gives no resistance and no voltage to separate them.

## Lineage

The 1959 descends from the JTM45, and through it from the tweed 5F6-A Bassman
the JTM45 copied. The path runs through the 100-watt heads Marshall built in
1965 for players who wanted more clean headroom than 45 watts gave: the output
section was doubled, and the KT66 beam tetrodes gave way to EL34 pentodes as
KT66 costs rose. The valve rectifier had already gone: the [JTM100](/amps/jtm100/) runs its KT66s on silicon. The front end barely
moved — four inputs, two channels, a DC-coupled cathode follower and a
long-tailed-pair inverter all carry straight across from the JTM45.

The 50-watt model 1987 is this amplifier's sibling rather than its parent: the
same front end and the same voicing with half the output valves.

## The tone network, as the drawing wires it

The Unicord drawing wires the stack identically to the model 1987's, wire for
wire: 500 pF and the 33 kΩ slope off the cathode-follower output; 0.022 µF from
the slope foot to the treble pot's lower lug and the bass pot; the bass pot a
rheostat in series down the ladder; 0.022 µF into the middle pot's **wiper**;
output from the treble pot's wiper alone. The schematic, the board diagram and
the tone-stack lab all follow the drawing rather than the textbook redrawing
that joins the two wipers.

The drawing marks no clockwise end on any control. The directions on our drawings
are our reading: clockwise is louder, more treble, bass, middle and presence, and
more negative bias. Bass and the bias trimmer are drawn as variable resistors with
no strap, so the strapped ends are our choice too.

## Where the pin numbers come from

The 1959 drawing prints no pin numbers. We take them from the published voltage
chart for the 100-watt head, which was issued for the 6550 version. The chart lists
voltages by pin and does not say which triode is which. Only V2 is certain from the
chart; V1 and V3 are worked out from its voltages and the resistors on the drawing.

- **V2 is certain.** Pin 7 reads the same 153 V as pin 1, which is the direct
  connection from the gain stage's plate to the cathode follower's grid. The gain
  stage is on pins 1, 2 and 3 and the follower on 6, 7 and 8.
- **V1 is worked out.** Pins 1 and 3 read 135 V and 1.0 V; pins 6 and 8
  read 195 V and 1.5 V. 1.0 V across 820 Ω is about 1.2 mA, which goes with the lower
  plate voltage. 1.5 V across 2.7 kΩ is about 0.56 mA, which goes with the higher one.
  That puts the 820 Ω triode on pins 1, 2 and 3 and the 2.7 kΩ triode on 6, 7 and 8.
- **V3 is worked out.** Pin 1 reads 210 V and pin 6 reads 195 V. With the 82 kΩ load on
  pin 1 and the 100 kΩ load on pin 6, the two halves carry nearly equal currents, as a
  phase inverter's should. The other way round, one half would carry about half as
  much again as the other. That puts the 82 kΩ side on pins 1, 2 and 3.

The chart also marks the small valves' heaters at pins 4, 5 and 9. The output valves
follow the EL34 data sheet.

## A note on verification

Marshall drawings of this period print component values only, and the 1959
drawing carries no valve-voltage chart. A factory chart does exist for the
100-watt head, issued with the sheet of the same drawing number and date that
covers the 6550-fitted Mark II — a closely related front end ahead of a different output
quartet. Its ECC83 figures are used here for the
preamp and phase inverter. The EL34 drawing places the 10 kΩ tail above a
5 kΩ presence track in parallel with the 47 kΩ feedback resistor, and a sharp
(600 ppi) copy of the Mark II drawing returns its tail the same way: the 5 kΩ
track's lower lug is grounded, with a 4.7 kΩ and a capacitor from the wiper to
ground. Those drawings define the circuit; the chart cannot establish a
different tail connection.

The inverter cathode simulates about 36.5 V against the Mark II chart's
18.5 V. The chart's own plate figures carry 1.77 mA, which gives exactly 18.5 V
only through a 10 kΩ tail returned straight to ground — a connection neither
drawing shows — so that figure is recorded as printed and marked **disputed**.
The EL34 output stage also has no published figures of its own:
its plate and screen voltages here are derived from a rail taken as an
assumption, and the idle current is a choice within the range these amplifiers
are set to rather than a reading. The measurements
that exist do not cover this output stage.
