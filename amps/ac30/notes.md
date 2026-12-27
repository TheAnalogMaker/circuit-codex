# AC30/6 — Vox AC30/6-style

The AC30 is the AC15 scaled up. Jennings Musical Industries drew the first
AC30/6 sheet on 29 April 1960, the same day as the AC15's own drawing and by the
same two hands — Dick Denney designing, Derek Underdown tracing — and it carries
the same set of decisions: four EL84s instead of two, cathode-biased on one
shared resistor with no bias supply, no negative-feedback loop anywhere, a
long-tailed-pair inverter, and a single tone control sitting *after* that
inverter. Six inputs across three channels give the model its name.

The circuit documented here is not that first sheet. It is the amplifier after
the list of changes of 8 May 1961, read from JMI drawing **OS/065**, *"VOX"
A.C.30.36 AMPLIFIER CIRCUIT / NORMAL*, whose title block still carries the
original 29-4-60 date and whose modifications box runs through Issue 4 of
11 September 1964 — the date on or after which those changes were drawn into the
body of the sheet. That distinction matters more here than it usually does,
because the single most-quoted fact about the AC30 lives inside it.

## The valve that did not survive the scale-up

The 1960 AC30/6 kept the AC15's **EF86** pentode on its Normal channel. The
May 1961 changes took it out and put one **ECC83** in its place, half for the
Brilliant channel and half for the Normal — and the reason was mechanical, not
tonal. An EF86 is a high-gain small-signal pentode; in a cabinet with two
twelve-inch speakers at 30 watts it is famously microphonic, and it had become
the amplifier's weak point. Everything the AC30 is remembered for sounding like
dates from after that substitution.

It left a signature behind. The two channels do not merely share a bottle: they
share its **cathode**. R4, a single 1.5 kΩ resistor with a 25 µF bypass, biases
both halves of V1, so the two front ends are not independent, and neither can be
solved on its own — a fact this archive's netlist has to honour before it can
report a single voltage.

## Circuit walkthrough (short form)

**Brilliant and Normal channels.** Two switched jacks a channel, each through its
own 68 kΩ resistor. Each channel's 1 MΩ leak sits on the tip of the jack the
drawing numbers 1. With nothing plugged in, that jack's contact grounds its tip.
The contact on jack 2 rests on jack 1's tip, so a guitar in jack 1 reaches the
grid through both 68 kΩ resistors in parallel, while a guitar in jack 2 works into
a 68 kΩ divider and gives less gain. Both
pairs feed **V1 (ECC83)**, one half each, both on 220 kΩ anode loads and that shared
1.5 kΩ / 25 µF cathode. The channels differ in one part: the Normal side couples
out through 0.047 µF, the Brilliant side through **500 pF**, a capacitor small
enough that only the top of the band crosses it. That single component is the
whole of the "Brilliant" voicing on this circuit — there is no extra stage and no
tone stack behind it.

**Vibrato/Tremolo channel.** V7A (ECC83) amplifies the input and V7B splits it
into two opposite phases. Two resistor-capacitor networks turn those into two
signals with different phase shifts, one for each half of V8 (**ECC82**). V9A is a
slow oscillator, and V9B splits its output so that one half of V8 turns up as the
other turns down. The mixed output therefore swings between the two phase shifts,
which is the vibrato. Closing SW3 grounds one of the two signals through C38, so
only the level moves: tremolo. A ladder of four 0.0047 µF capacitors and three
1 MΩ resistors strips out the slow oscillator signal ahead of the channel's
volume, VR4. SW1 sets one of three speeds, SW2 is the foot switch and VR5 is a
preset for depth. The channel's supply comes off the +320 V line through R42
(22 kΩ) into C19 (32 µF).

**Phase inverter.** A **long-tailed pair** (V2, ECC83): 100 kΩ anode loads, a
1.2 kΩ shared cathode resistor over a 47 kΩ tail, both 1 MΩ grid leaks returned
to the tail junction. The mixing is worth a second look. Brilliant and Normal
each reach *one* grid through their own 220 kΩ resistor, while the
Vibrato/Tremolo volume drives *the other*. Two channels sum before the pair; the
third enters against them. Play into a Brilliant jack and a Vib/Trem jack at once
and the two signals arrive in opposite phase — the same quirk the AC15 has with
its two channels, inherited rather than designed out.

**Cut.** The amp's only tone control, and it sits after the inverter: a 250 kΩ
log pot, wired as a variable resistor, in series with a 0.0047 µF capacitor.
The pair bridges the two output-valve grid lines, after the inverter's 0.15 µF
coupling capacitors. Turning it up shunts treble differentially between the two phases, so it
darkens all three channels at once, downstream of everything that makes the
amplifier distort. OS/065 marks no direction of turn; clockwise for more cut is
our reading.

**Output.** Four **EL84s** in parallel push-pull, two per phase, each with its own
1.5 kΩ grid stopper and 100 Ω screen stopper. The two grid lines return to
ground through 220 kΩ each (R21 and R20). R20's second digit is heavy on the
drawing and could be taken for an 8, but it has the flat foot of a 2.
Bias is one shared **50 Ω** cathode resistor with a 250 µF bypass — one resistor
for four valves, no bias supply and no adjustment. The drawing annotates it
directly: *quiescent 10 V*, rising to *12.5 V at 30 watts*. Ten volts across
50 Ω is 200 mA for the quad, 50 mA a valve, which is why an AC30 runs as hot as
it does and why it compresses instead of stiffening when pushed. The output
transformer is 4 kΩ anode to anode, with 8 Ω and 15 Ω taps, and there is no
feedback loop around any of it.

**Power.** A **GZ34** off a 280-0-280 V, 160 mA secondary feeds a 16 µF
reservoir, a 10–20 H choke and a second 16 µF can. Three 22 kΩ droppers hang
off the resulting +320 V rail: one to the front end (annotated +290 V), one to the
phase inverter and one to the Vibrato/Tremolo channel. The output transformer's
centre tap is taken from the reservoir, ahead of the choke. Mains taps run 115
through 245 V.

## Why it sounds the way it does

Three things carry most of the character, and only one of them is the preamp.
The output stage is the loudest fact: four cathode-biased pentodes with no
feedback loop and no bias adjustment, idling at 50 mA each, which puts the whole
stage close to its limit before a note is played. The Cut control sits at the
inverter rather than in the preamp, so the top end is trimmed *after* the
amplifier has done its distorting — a rolled-off AC30 still sounds bright-edged
rather than muffled. And the Brilliant and Normal front ends are deliberately
plain: one triode stage each, no tone stack, nothing between the guitar and the
inverter but a volume control and coupling capacitors. What the amplifier does to a signal, it
does in the power amp.

Top Boost, when it arrived in 1961, was a factory retrofit that added a whole
extra valve stage with treble and bass controls; this sheet points at it in the
corner — *"NOTE: FOR TOP BOOST AMPLIFIER SEE DRG. Nº OS/010"* — but does not
contain it. What is documented here is the AC30 without it.

## Voltages

The factory drawing annotates its working voltages beside the circuit. It prints
no tabulated valve-voltage chart of the kind Fender printed and states no
measurement convention, so there is no per-pin reference to compare with, as on
its sibling the AC15. With the +320 V rail held at its printed value, the
simulation gives:

- **Front end:** the supply lands at 295 V against a printed 290, the V1 anodes at
  172 V against 170 and V1's shared cathode at 1.68 V against 1.6.
- **Phase inverter:** the anodes land at 227 V against 230, the joined cathodes at
  62 V against 56.5 (lettered "565v", its decimal point not visible) and the tail
  junction at 61 V against 55, about 10% high.
- **Output stage:** 10.6 V of cathode bias against a printed 10.
- **Vibrato/Tremolo channel:** V7A's anode lands at 135.8 V against 140 and its
  cathode at 1.29 V against 1.2. V7B's land at 205.2 V against 200 and 17.1 V
  against 18. V8's anodes land at 78.1 V against 75 and its joined cathodes at
  3.22 V against 3. V9B's land at 201.0 V against 195 and 22.5 V against 26, which
  at 13.6% low is the widest gap on the page.

**The oscillator is left out of the simulation.** V9A has no steady working point
while it runs. The current it would draw, about 0.36 mA, is missing from the
channel's supply, so that supply simulates about 6 V high, at 222 V. The drawing
prints a figure at V9A's cathode that reads 17 V. With its anode at the printed
120 V, the current through the 270 kΩ load gives only about 1.4 V across the
3.9 kΩ cathode resistor, so 1.7 V with a lost decimal point is likely.

**The output transformer feed.** The drawing takes the primary centre tap from the
reservoir, ahead of the choke, and the schematic and the board diagram show it
there. It prints neither a reservoir voltage nor the choke's resistance, so the
simulation holds the EL84 anodes at +320 V. The real figure would be a little
higher.

The modifications box also records a voltage change at Issue 3 of 11 October 1963,
lettered "2?0V WAS 2?5V". The middle digit of each figure is filled in on this
copy, and the entry does not say which point on the circuit it refers to. It is
not used here. The figures used are the ones printed beside the circuit, because
they are the ones the sheet as amended carries.

R19, the second phase-inverter anode load, is lettered "100K" on OS/065. A
paper crease runs through its multiplier, which fills the letter in, but the
letter has the upright and the two arms of the K beside it on R18. It is not
the drawing's ohm sign, which is a small loop on two feet sitting on the
baseline, as in the "100Ω" on each EL84 screen stopper. The later Vox factory
sheet for the same inverter and output section also draws the pair as 100 kΩ
and 100 kΩ, and the arithmetic agrees: 55 V across the 47 kΩ tail is 1.17 mA,
which through two 100 kΩ loads from the inverter's supply lands both anodes
where the drawing says they sit.

## A note on the drawings

The schematic shows the switched contacts on the six input jacks and both poles of
the mains switch. The voltage selector is drawn as one switch with its five taps
lettered. The factory drawing ends the output in three speaker terminals (15 Ω, 8 Ω
and a grounded common); the schematic stands one jack in for them. The three-way
speed switch is drawn as three contacts, only one of which is closed at a time.
C31's value is lost on this copy and comes from the later **OS/013**, and C41
(0.005 µF) and R69 (750 kΩ) are the likely readings of unclear figures.

The board layout is **derived**. JMI published no board-layout sheet for the
AC30/6, and none has been located, so the diagram lays this circuit's own parts
out in signal order along the chassis on the house eyelet grid — a builder's
reference for the circuit rather than a record of the factory's tag-strip
construction, which is what the amplifier actually used. The parts of the
Vibrato/Tremolo channel are left off it: only that channel's valve sockets, their
heaters and its volume control appear, and the schematic carries the rest. It also
leaves out the switching contacts on the input jacks. The wiring it does draw is
checked automatically against the netlist the simulation solves. Two details of
the drawing are worth naming, because both are the factory's own choices rather
than the archive's: the designators are OS/065's throughout, which means **T2 is
the mains transformer and T1 the output transformer**; and the GZ34 does not sit
on the 6.3 V heater chain with the other nine valves, because the mains
transformer carries a separate 5 V winding for it.

This copy of OS/065 also carries a **later hand addition**: a blue-ink negative
feedback loop, drawn in by some previous owner from the output transformer back
towards the front end, with a 1 MΩ resistor and a 0.1 µF capacitor. It is not
part of the circuit JMI built, it is not in the parts list, and it is not
modelled. The archive that hosts the sheet flags it as an addition, and so does
this page — an amplifier is not defined by what a later hand wished it did.
