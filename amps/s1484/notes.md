# s1484 — Silvertone Twin Twelve-style

This is a department-store amplifier, and it is one of the largest circuits in
the archive. Sears sold it; Danelectro built it; the drawing calls it neither, and
identifies it the way a service department would — **SCHEMATIC DIAGRAM OF
SILVERTONE CHASSIS 185.11040**, with the model number boxed on the parts page as
"USED IN MODEL 1484". Eight bottles: four 12AX7s, two 6CG7s, two 6L6GCs, and no
rectifier tube at all. Two channels, each with its own Bass, Treble and Volume.
Reverb on a spring pan and tremolo through a light bulb. A piggyback head over a
2×12 cabinet.

Three things make it worth documenting, and none of them is the tube count.
The **power supply** is not one rectifier on one winding — it is two voltage
doublers stacked, building a 480 V rail out of four 150-volt capacitors.
The **phase inverter** is a cathodyne, drawn in a way that makes the printed
chart look self-contradictory until you notice a wire crossing. And the maker
published a **parts list**, which almost none of the makers on this site did —
so the tolerances and working voltages in the parts list below are the factory's
own, not this project's era conventions.

## The supply, and what the simulation does with it

Nearly every circuit on this site is checked the same way: drive the top of
the supply, derive every node beneath it through the droppers the drawing letters,
and compare what comes out against the printed chart. That method needs a supply
that is a chain. This one is a stack.

There is no rectifier tube and no conventional reservoir. The power transformer
has **two separate high-voltage windings**. Each feeds a full-wave voltage
doubler: two 1N3194 silicon diodes and two 100 µF · 150 V electrolytics. The
lower doubler (D3, D4, C28, C29) stands on the chassis; the upper one (D1, D2,
C26, C27) stands on top of it. Four capacitors in series carry the rail — which
is how a 480 V rail comes out of parts rated for 150.

The choke (CH1) does not leave from the top of that stack. It leaves from the
junction of C26 and C27, three capacitors up, and runs to the node the drawing
prints **340 V** on. A three-section can (C25, 20 + 10 + 5 µF · 450 V) follows,
its sections separated by two 68 kΩ droppers, R58 and R59.

The drawing prints exactly two figures on that whole arrangement: **480 V** at the
top of the stack and **340 V** behind the choke. What hangs on each node is worth
setting out, because the wires that say so run the full width of the sheet:

| supply node | printed | feeds |
|---|---|---|
| top of the stack | 480 V | the output transformer's centre tap |
| behind the choke (C25, first section) | 340 V | the 6L6GC screens; V3's two plate loads (R33, R34); the reverb driver's (R45, R46); the tremolo oscillator's (R53) |
| after R58 (second section) | — | the mixer node, through R27 |
| after R59 (third section) | — | V1's plate loads (R7, R8); the reverb send stage's (R39); the tremolo lamp |

The last two rows carry no printed figure, and the drawing gives no DC resistance
for the choke. So the simulation does something narrower than a rail-down check,
and says so: it drives each preamp plate at **its own printed voltage** and
derives the **cathodes**. Every driven node is a number lettered on the drawing;
every checked node is a different number lettered on the drawing that the
simulation has to reproduce. What that tests is each stage's bias — the drawn
cathode resistor and the tube model together — at the plate voltage the factory
measured. What it does not test is the supply.

V3 is the exception worth naming. Both of its plate loads hang on the printed
340 V node, so that bottle could be derived from a printed supply figure instead
of being driven at its plates. This page does not do that yet. The figures do
agree with the wiring: 340 V less the printed 100 V across R34's 100 kΩ is
2.4 mA, against the 2.7 mA the printed 4 V implies in the 1.5 kΩ cathode
resistor; and 340 V less the printed 225 V across R33's 68 kΩ is 1.7 mA, against
1.8 mA for the printed 125 V across R30. That gap is the first thing still open.

## The cathodyne, and the wire that isn't a junction

V3 is a 6CG7. Its first half is a plain gain stage after the channel mixer. Its
second half is the phase inverter, and it is a **cathodyne** — a split load, one
output off the plate through R33 and the other off the cathode side through R30.
The two are **68 kΩ each**, which is the whole trick: equal loads, equal and
opposite swings, one triode.

Three details are worth pointing at. R32, 2.2 kΩ, sits *above* the cathode tap and
is the only resistor actually setting the bias — the 68 kΩ below it is a signal
load, not a bias resistor. R31, the 1 MΩ grid leak, returns to the **tap** rather
than to ground, which is what puts the grid near the cathode potential and is
standard cathodyne practice; it is also, exactly, the 1 MΩ maximum grid-circuit
resistance the 6CG7 data sheet allows for fixed-bias operation, so the design sits
on the rating rather than inside it. And the two outputs are unequal in one
respect the drawing makes plain: C15 takes the plate signal to V7's grid while C14
takes the cathode-side signal from the tap, not from the cathode itself.

Now the wire. R34, V3A's 100 kΩ plate load, is drawn running down the page and
**crossing** the horizontal wire that carries the printed 125 V — with no junction
dot. Read as a junction, the chart becomes nonsense: 100 kΩ between a 125 V node
and a 100 V plate passes 0.25 mA, which across V3A's 1.5 kΩ cathode resistor is
0.4 V, not the 4 V the drawing prints; run the arithmetic the other way and the
plate lands below ground. Read as a crossing — which is what it is, and what the
same sheet does at several other places — R34 carries on down the page, across
three more wires, to a junction dot on the 340 V line. The cathodyne tap carries
its own cathode current and nothing else, and the numbers behave. Simulating it that way puts the tap at **117.5 V against the printed
125 V**, 6% out.

## What the models say, and where they miss

Five bottles are solved. Four of the five checked nodes land comfortably; one
does not.

| node | printed | simulated | |
|---|---|---|---|
| V1 shared cathode | 1.1 V | 1.1 V | +4.0% |
| V2A cathode | 1.1 V | 1.2 V | +13.4% |
| V2B cathode | 1.1 V | 1.2 V | +13.4% |
| V3A cathode | 4 V | 3.2 V | **−20.7%** |
| cathodyne tap | 125 V | 117.5 V | −6.0% |

V3A's cathode is the miss, and it is a real one: the model idles that 6CG7 at
about 2.1 mA where the printed 4 V across 1.5 kΩ implies 2.7 mA. It sits just
outside the ±20% convention this site applies to a tube pin, and it is the
second thing still open. The 6CG7 model is fitted to a
single datasheet operating point, the sheet's 250 V column — and it is running at
100 V in this socket, a long way from that point. The residual runs in the
same direction the model's own published low-voltage check misses in (8.42 mA
against 10 mA printed at Va=90 V). Whether the gap is the model or the drawing is
not settled here.

The output pair is driven at all three of its printed pin voltages — 475 V plates,
340 V screens, −36 V grids — so what it reports is the **idle current**:
26.7 mA a tube, 12.7 W at the plate, about 42% of the 6L6GC's 30 W rating. Fixed
bias, no cathode resistor on either bottle, both pin 8s straight to the chassis,
and a separate negative supply (D5 with a 100 µF · 50 V reservoir, on its own
winding) making the −36 V. The bias arrives at each grid through 330 kΩ.

## The 55 volts beside R43

The sheet letters **55 V** beside R43, and R43 is V5's grid leak. One end of it is
V5's grid, which reaches the rest of the amplifier only through the 0.01 µF
coupler C16 and can therefore only be at 0 V DC. The other end is the chassis end
of R44, V5's shared cathode resistor, which the drawing takes to the ground bus.
Neither end can be at 55 V, and no third node touches the resistor.

The figure is printed in the gap between R43 and the lead that rises from
**V4B's plate**, and that plate is probably where it belongs. It is the nearest
node on the sheet whose voltage is otherwise never given, and the sheet's other
figures point the same way. V4B has no plate load of its own: its only DC path is
R26, 560 kΩ, into the mixer node. The printed 0.8 V across R42, 10 kΩ, is 80 µA,
which drops about 45 V in R26. The mixer node sits at about 109 V: the 93 V
printed at each V2 plate, plus the 16 V that plate's current drops in its 68 kΩ
resistor. That leaves about 64 V on V4B's plate, and a 20,000 ohm-per-volt meter
fed through 560 kΩ reads lower than the true figure.

So this page takes 55 V as V4B's plate voltage, as a probable reading. The
drawing does not put the figure on that lead, so the simulation does not use it,
and it is the third thing still open.

## Four parts the factory never numbered

Each channel's first stage returns its grid to ground through a 1 MΩ leak. Both
resistors are drawn on both published copies of the schematic, and **neither
carries a reference designator** — on a sheet that letters 60 resistors, 31
capacitors and 5 diodes. They are missing from the factory parts list too, whose
1 MΩ group is exactly R5, R28, R31, R43 and R47.

They are real parts in the signal path and the simulation models both. The
drawings on this page have to call them something, so they are **R0a** (channel 1)
and **R0b** (channel 2): the zero says the factory gave them no number, and no
factory number is borrowed for them.

The spring reverberation unit and the light-operated tremolo unit are in the
same position. The drawing names each by its Sears part number, CS55 and 306-2H,
and gives neither a designator. They are **TANK1** and **OPTO1** here.

The socket numbers V1 to V8 are not factory print either. On the factory scan
they are written in by hand; the reproduction sets them in type. The two agree
on V1 to V6 and swap the output pair. This page follows the reproduction: V8 is
the 6L6GC driven from the cathode side of the phase inverter, V7 the one driven
from its plate.

## Where the published documents disagree

Two copies of this circuit were read: the factory scan, and a corrected
re-typeset reproduction of the whole Sears manual published by the Silvertone
archive, whose author states plainly that he fixed schematic errors in the
original. The factory parts list is read from that reproduction, which re-typesets
it; no scan of the factory parts page was located. Where the documents differ,
the factory schematic is what this page records, with four exceptions: one
junction dot and one pair of pin numbers, both explained below, the numbers V7
and V8, explained above, and the way the reverb unit's two terminals are read,
explained in the next section.

**Three resistors where the factory schematic and the parts list disagree.** The
reproduction's schematic follows the parts list on each of them.

| part | factory schematic | parts list | this page |
|---|---|---|---|
| R9 | 330K | 220 kΩ | 330 kΩ |
| R56 | 68K | 27 kΩ | 68 kΩ |
| R57 | not drawn | 15 megohm | listed, not drawn |

R9 is channel 2's series resistor and R56 is the tremolo lamp driver's cathode
resistor. R57 has a row in the parts list and no symbol anywhere on the factory
schematic; the reproduction draws it from the lamp driver's plate to its
cathode. A builder has to pick, and should know both figures exist.

**One capacitor the reproduction changes.** The factory schematic letters C12,
the coupler from the mixer into V3A's grid, as 0.01 µF, and the parts list files
it in its 0.01 µF · 600 V group. The reproduction's redrawn schematic
letters it .02. This page records 0.01 µF.

**One resistor inside tolerance.** The schematic letters R44 as 820 Ω where the
parts list row reads "800 ohm, 20%" under part number 18-82002. Inside the
printed 20% those are the same resistor.

**One junction dot.** Where R35's lower lead crosses
the ground bus on its way to the −36 V node, the factory schematic prints a
junction dot. One line over, where the lead joining the two 6L6GC cathodes
crosses the same bus, it prints none. Read as printed, the bias node is tied to
the chassis and the cathodes float. A node on the chassis cannot carry the −36 V
the sheet prints on it, so the dot is one crossing out of place. The
reproduction moves it to the cathode lead, and this page draws it there: R35 to
the bias node, both cathodes to the chassis.

**One pair of pin numbers.** The factory schematic numbers the tremolo
oscillator's plate 8 and its cathode 6. A 12AX7's plates are pins 1 and 6, so
the two numbers are exchanged; the reproduction prints 6 and 8. Either way the
oscillator is the half of the bottle on pins 6, 7 and 8. This page draws the
plate on 6 and the cathode on 8.

**Two values partly covered on the factory scan.** The first digit of R31 is
under a thickened wire, and C23 prints a "5" whose decimal point has run into a
junction dot. They are read as 1 MΩ, which the parts list confirms for R31, and
0.5 µF.

## The reverb unit's two terminals

The drawing shows the CS55 as one coil between two terminals. The far
sides of C18 and C19 both land on the first. The second is printed
with two lines leaving it: one to the chassis bus, and one to the switch on the
back of the REVERB DEPTH control, whose far contact feeds the recovery stage
through R40.

Read literally, the second terminal is the chassis. The switch and the
footswitch could then only ground R40, the recovery stage would have no input
at all, and no reverb would reach the mixer. That cannot be the circuit. This
page therefore reads the two lines as two connections of the unit: its output,
which goes to the switch, and its common return, which goes to the chassis.

The first terminal needs the same reading. R47 and R48 pass about a sixteenth of
V5A's output to V5B's grid, and V5B amplifies it back to about the same size the
other way up. If C18 and C19 met at one point, the two plates would work against
each other and the drive would be weaker. This page therefore reads the first
terminal as the two contacts of the unit's input, one for each capacitor, with
neither on the chassis. That is a probable reading, less certain than the one for
the output. The input
socket has to be insulated from the chassis for the same reason.

Neither published copy letters this. The reproduction's redrawn schematic keeps
the same printed lines. It is a reading of the drawing, and the schematic, the
parts list and the board drawing on this page all carry it. The hand markings on
the factory scan trace the same signal path through the unit to the switch.

## Circuit walkthrough (short form)

**Inputs.** Two jacks per channel, each through 68 kΩ (R1–R4) onto a shared grid
node with an unlettered 1 MΩ leak to ground.

**V1, both channels.** One 12AX7, one triode per channel, 220 kΩ plate loads
(R7, R8) — and **one cathode resistor for both**, R6 1.5 kΩ with a 25 µF can. The
two channels are not independent at DC. Channel 1 alone carries R5, a 1 MΩ
feedback resistor from its grid back to the far side of its coupling capacitor;
channel 2 gets R9, 330 kΩ in series into its tone network, instead. That
asymmetry is deliberate and the manual explains why: channel one has "Two Inputs
and three controls", while "CHANNEL TWO . . . contains both Reverberation and
Tremolo".

**Tone, per channel.** A bass control (1 MΩ) with 0.0015 µF and 0.02 µF across its
halves, fed through 100 kΩ and returned to ground through 68 kΩ. A second 100 kΩ
carries its wiper to the top of the volume control. The treble control (1 MΩ)
uses all three terminals: 680 pF from the network's input on its top end,
0.01 µF to ground on its bottom end, and its wiper on the top of the volume
control. Turned one way it feeds treble past the bass network; turned the other
it shunts treble to ground. Then a 1 MΩ volume control. No middle control and no
shared stack.

**V2 and the mixer.** A second 12AX7, one half per channel, both cathodes on
4.7 kΩ and **neither bypassed**. Neither half has a plate load of its own. The
two plates meet through 68 kΩ each (R24, R25) on a mixer node, R27 (220 kΩ)
feeds that node from the supply, and one 0.01 µF coupler takes the mix on. The
reverb comes back to the same node through R26 (560 kΩ).

**V3.** 6CG7. First half a gain stage; second half the cathodyne described above.

**Output.** Two 6L6GCs, fixed bias, cathodes to chassis, screens on the 340 V
node behind the choke, plates on a centre-tapped primary printed at 85 Ω a half.
There is no feedback loop. The standby switch does not break a supply: it joins
the two output grids, so the two halves of the push-pull drive cancel and the
amplifier goes quiet with every voltage still up.

**Reverb.** The send is taken from the top of channel 2's volume control,
through the 1 MΩ REVERB DEPTH control, into the first half of V4 (12AX7). That
stage drives V5, the second 6CG7. V5's plates drive the two sides of
the spring unit's input push-pull, each through 0.02 µF; the second half's grid
takes about a sixteenth of the first half's output through R47 and R48. Both halves
share one 820 Ω cathode resistor at a printed 8.2 V — about 10 mA between them,
which a 12AX7 in the same socket could not pass. The spring unit's output goes
through the switch on the back of the REVERB DEPTH control — the parts list
calls SW1 "part of control R37" — and a 560 kΩ / 68 kΩ divider to the second
half of V4, whose plate returns to the mixer. The footswitch grounds the unit's
output.

**Tremolo.** One half of V6 (12AX7) runs a phase-shift oscillator. Its grid
returns not to ground but to a −1.5 V tap on the bias supply. TREMOLO SPEED
(1 MΩ) is one leg of the phase-shift ladder, with one end left open. The oscillator's output passes
through TREMOLO STRENGTH (100 kΩ) to the other half of V6, which lights the neon
lamp inside a **306-2H light-operated tremolo unit** — a lamp facing a
photocell. The photocell shunts channel 2 to ground just after R9. The
footswitch grounds the lamp driver's grid. There is no gating of the bias supply
and no modulated cathode: the modulation is optical. The oscillator is left out
of the simulation: a running oscillator has no static operating point worth
reporting.

## Controls, the mains side and the speakers

The drawing marks no direction of rotation on any control. Both drawings on this
page make clockwise louder, brighter, deeper and, for TREMOLO SPEED, faster. That
is our reading. The schematic prints no taper either, so the linear and audio
tapers in the parts list on this page do not come from it: check an old control
before ordering a replacement.

The mains side is in the parts list and not in the two drawings. It holds one
part that is easy to miss: a circle with two slots, drawn straight across the
line with no lettering. It is probably a mains outlet. It is on the plug side of
both the power switch and the fuse, so it is live whenever the amplifier is
plugged in, and the amplifier's own fuse does not protect it. The ground switch is drawn touching neither side of the line, so it
may have a centre-off position.

The factory drawing wires the two speakers straight across the output
transformer's secondary. The speaker jack on the board drawing is ours, standing
in for that lead.

## A note on the id

This site names circuit-number-first, and the designation on this title block is
a **chassis** number: 185.11040. An id may not contain a dot, so the id here is
built from the model number the same manual page boxes — "USED IN MODEL 1484" —
prefixed to keep it a designation token rather than a bare number. Match a chassis
plate against **185.11040**, not against the id.

## A note on the rating

The 60 W in the header is the period retail rating the model was catalogued and is still
traded under. The drawing prints no output-power figure of any kind; its only
power number is the mains draw, "117 VAC 60 CYCLES 100 WATT 1 AMP". A pair of
6L6GCs idling at 12.7 W a plate on a 475 V rail is a real amplifier, but 60 W is a
catalogue number and is recorded here as one.
