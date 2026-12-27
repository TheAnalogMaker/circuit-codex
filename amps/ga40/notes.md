# GA-40 — Gibson GA-40 Les Paul-style, 5879 revision

Gibson's answer to the tweed combo, and almost nothing about it is a Fender idea.
Where Fullerton put a twin triode at the front of an amplifier, Gibson put a
pentode: one 5879 per channel, a nine-pin bottle whose data sheet is titled *for
audio-amplifier applications critical as to microphonics, leakage noise, and hum*
— a valve chosen for living six inches from a twelve-inch speaker. Where Fender's
tone stack sits between two gain stages, the GA-40 has no stack at all: a single
capacitor and a single control hang off the phase inverter's own anode, and that
one knob is the whole tone circuit. And where a blackface amplifier splits phase
with a long-tailed pair, this one uses a paraphase — a second triode fed a
divided copy of the first one's output — which was already old-fashioned when
this sheet was drawn and stayed in Gibson amplifiers long after.

The model number is not a wattage. A GA-40 makes about 15 W from a cathode-biased
pair of 6V6GTs.

## Which revision this is

The GA-40 ran from 1952 to late 1962, and the model number covers at least three
different amplifiers. The 1954 drawing is a genuinely different machine: three
octal 6SJ7s, a 6SN7 phase inverter, **three** 6V6GTs — two on the output and one
doing the tremolo — and a 5V4G rectifier. This page documents the later, 5879
circuit: two 5879 pentodes, a 6SQ7 tremolo oscillator, a 12AX7 paraphase
inverter, two 6V6GTs and a 5Y3GT. Published accounts put that front end from 1956
and count no fewer than five Les Paul GA-40 variants across the model's life, so
the 5879 circuit itself covers more than one drawing.

This sheet is undated and carries no revision box, so this page cannot say which
of those it is. The era bracket runs from the earliest year the cited sources put
the 5879 front end to the last year the model was catalogued: an outer bound over
the 5879 revisions, and labelled as one.

## The paraphase, and the arithmetic in it

The inverter is the part of this amplifier worth reading twice. Both 12AX7 halves
have 220 kΩ anode loads and share **one** 1 kΩ cathode resistor with a 20 µF
bypass. The driver half takes the mixed channel signal, and its anode drives the
first 6V6GT's grid through 0.02 µF. The 470 kΩ that leaks that grid does not go
to ground: it goes to the *other* triode's grid, where 7.5 kΩ carries on to
ground. That divider is the whole trick.

7.5 / (470 + 7.5) is 1 / 63.7. A 12AX7 working into a 220 kΩ load has very nearly
that gain, so the inverted half receives 1/64 of the first grid's swing and
returns it full size and upside down. The second 6V6GT's 470 kΩ leak *does* go to
ground, because its grid is not a divider tap. Two 470 kΩ resistors, doing two
different jobs, is what a paraphase looks like on a drawing.

The factory chart confirms the reading three ways over. Both anodes print +135 V
off a +280 V rail, which puts 0.66 mA through each 220 kΩ load; the two currents
together over one 1 kΩ resistor give 1.32 V against a printed +1.25 V. The
simulation lands +137 V and +1.26 V, inside 2 %.

## The output stage

Two 6V6GTs, cathode-biased on **one** shared 200 Ω resistor with a 20 µF bypass
and no bias supply anywhere in the amplifier. The screens are not dropped at all:
they sit straight on the post-choke supply node, the same node as the
output-transformer centre tap, which is why the chart prints +310 V for both. The
anodes read +305 V — the 5 V is the half-primary's own resistance, which this
archive's netlists do not carry.

18.5 V over 200 Ω is 92.5 mA of cathode current for the pair, 46 mA each — and a
few of those milliamps are screen current, so the anodes take roughly 42 mA at
305 V. That is about 13 W of plate dissipation against a 12 W design-centre
rating: over the sheet, and exactly where every cathode-biased pair of the period
sat. The simulation reads 18.3 V at the cathode and 42.0 mA at the anode.

## Channel 1, and what the chart proves about the reading

Channel 1's 5879 has a 100 kΩ anode load and a 750 kΩ screen dropper, both off
the +265 V preamp rail, with the screen bypassed to ground by 0.05 µF and the
cathode on 3.3 kΩ with 20 µF across it. Every one of those values can be checked
against the chart that was measured through them:

| lettered resistor | with the printed voltage | gives |
|---|---|---|
| 100 kΩ anode load | anode +175 V from a +265 V rail | 0.90 mA of anode current |
| 750 kΩ screen dropper | screen +95 V from the same rail | 0.227 mA of screen current |
| 3.3 kΩ cathode resistor | both currents through it | **+3.72 V**, against a printed **+4.0 V** |

Two of the printed voltages and three resistors read off a low-resolution scan
predict the third printed voltage to 7 %. The values are right.

One detail of that channel is worth drawing carefully, because it is easy to
redraw wrong: the volume control is wired the unusual way round. The 0.01 µF
coupler does not land on the top of the 1 MΩ track — it lands on the **wiper**,
and the 470 kΩ mixing resistor leaves the top of the track, with the bottom end
grounded. Channel 2's own 1 MΩ volume is wired identically ahead of its 100 kΩ
mixing resistor, so it is the arrangement rather than a slip of the pen. It
still works as a volume control — the track below the wiper shunts the signal
and the track above it passes what is left — and at DC it makes no difference
at all, which is why the operating point is unmoved either way. The schematic
and the board layout draw it as the sheet draws it.

The simulation is the part that misses, and the operating-point table on this
page records it node by node. This site's 5879 model is a single-anchor fit
at Va = 250 V, Vg2 = 100 V, and in this model form
the screen-current law has no plate-voltage term at all. Run at the screen
voltage this circuit uses it draws roughly a third of the screen current the real
valve does, so the 750 kΩ dropper leaves the screen at +125 V instead of +95 V
and the extra screen volts pull the anode down to +132 V. Anode −25 % and screen
+32 % are outside the era's ±20 %; the cathode, at +18 %, is just inside it.

Some of that gap is not the model's. The chart states its own convention —
*voltages to chassis with 20,000 O.P.V. meter* — and 20,000 ohms per volt on a
250 V range is 5 MΩ. Five megohms across a node fed through 750 kΩ draws 19 µA,
worth about 14 V of extra drop in that dropper, so the screen this chart printed
is meaningfully lower than the screen the amplifier ran. It is the most
meter-sensitive node on the sheet, and it is the node the simulation misses by
the most. The same loading is worth only about 3 V at the anode, behind 100 kΩ,
and nothing at all at the cathode.

What remains is a limitation of the archive's first-generation tube fits — a
single-anchor model asked to work far from its anchor. It is left visible rather than hidden
behind an ungated node.

## The input jacks

Each channel has two jacks, and each jack has its own 51 kΩ resistor to the grid.
The 1 MΩ grid leak sits on the first jack's tip. Both jacks have a contact that
rests closed when nothing is plugged in: the first jack's contact goes to ground,
and the second's goes to the first jack's tip. An empty channel is therefore
grounded through its two 51 kΩ resistors. With one guitar in the first jack, the
second jack's 51 kΩ is joined to the same tip, so the two resistors work in
parallel.

## Channel 2

Channel 2 starts with the same jacks and a second 5879, but runs it on far less
current: a 510 kΩ anode load and a 2.2 kΩ cathode resistor. Its screen sits on a
divider, 1 MΩ from the +265 V node over 150 kΩ to ground, with 0.25 µF across the
150 kΩ. That divider explains the low screen voltage on the factory chart.
265 × 150 / 1150 is 34.6 V, and 0.02 mA of screen current pulls it down to the
printed +32 V.

The anode then feeds a ladder of five 0.005 µF capacitors in series, with 1 MΩ to
ground at each of the four joints. The ladder cuts more and more bass on the way
to the 1 MΩ volume control. A published bench feature on a 1956 example describes
this as a filter network of the Vox AC10/AC15 kind. A 100 kΩ resistor takes the
signal from the volume control to the inverter grid.

## The tremolo

The tremolo is a 6SQ7 phase-shift oscillator. Three 0.05 µF capacitors run from
its anode back to its grid. The first joint goes to ground through 47 kΩ, the
500 kΩ Frequency control and the remote-control contact, the second through
240 kΩ, and the grid itself through 510 kΩ. The factory drawing shows the remote
control as a dashed box with one open contact. While that contact is open, the
first joint has no path to ground and the oscillator stops.

It reaches channel 2 in two places:

- **The cathode.** The 6SQ7 has no cathode resistor of its own. Its cathode is
  joined to channel 2's, on the same 2.2 kΩ and 20 µF. As the oscillator's
  current rises and falls, so does the 5879's bias.
- **The anode.** 510 kΩ, 0.01 µF to ground and another 510 kΩ join the two
  anodes.

It does not work on the screen directly: the parts on that screen are the
1 MΩ, the 150 kΩ and the 0.25 µF. The bench feature credits the circuit to Seth
Lover.

Depth is a 500 kΩ control in series with the 6SQ7's 100 kΩ anode resistor, fed
from the +280 V node. Turning resistance out gives the oscillator more current
and a deeper tremolo. The factory chart was measured with the tremolo "off" and
Depth at "min", and its +130 V on the 6SQ7 anode shows which end is minimum. With
the whole track in circuit the simulation gives +97 V; with none of it, about
+199 V, and a cathode at +1.8 V against the printed +1.45 V.

The chart prints +1.45 V for both the channel 2 and the 6SQ7 cathodes because they
are one point. Over 2.2 kΩ that is 0.66 mA. The 5879 supplies about 0.29 mA of it
(0.27 mA through the anode load and 0.02 mA of screen current), which leaves
0.37 mA for the 6SQ7. The printed anode voltage allows only 0.25 mA through
600 kΩ, so the chart and the nominal resistors disagree by about 0.1 mA. A track
nearer 300 kΩ, or a setting a little above minimum, would account for it.

| channel 2 and tremolo | factory chart | simulation |
|---|---|---|
| 5879 anode | +130 V | +151 V |
| 5879 screen | +32 V | +31 V |
| shared cathode | +1.45 V | +1.16 V |
| 6SQ7 anode | +130 V | +97 V |

This site has no 6SQ7 model yet, so a 12AX7 model stands in; both tubes are rated
at µ = 100. Read the 6SQ7 figure as a guide only.

## What the drawing leaves open

The drawing prints no lug numbers and no direction of turn. The schematic and the
board show each control turning clockwise for louder, brighter, faster or deeper;
that is this site's reading. No control has a taper printed. The 6SQ7's two diode
plates are not shown, so what they connect to is not known. Nor does the drawing
say what connector the remote control used.

One value needed judgement. On the surviving scan the decimal point of channel 2's
0.25 µF screen capacitor runs into a line. It is read as 0.25 µF and not 25 µF
because it has no + mark, which the electrolytics on the drawing do.

## Supply

5Y3GT into a 20 µF reservoir (+315 V at its cathode on the chart), a 3 H choke,
then 10 µF at the +310 V node that feeds both screens and the output-transformer
centre tap. From there 10 kΩ to the +280 V inverter rail and another 10 kΩ to the
+265 V preamp rail. Each of those two rails has its own 10 µF can. That makes four,
and a published restoration records the same 20/10/10/10 µF.

The simulation is given the +310 V node and works out the other two through the
10 kΩ droppers. It lands +276 V and +257 V, within 3 % of the chart.

## Mains

A polarity switch — the era's line-reverse arrangement — chooses which side of
the 115–125 V line the 0.02 µF capacitor grounds. The on/off switch sits in one
leg and a 3 A fuse in the other. A 6.3 V pilot lamp hangs on the heater winding.
That winding's centre tap goes to the 6V6GT cathodes and not to ground, so the
heaters sit about 18.5 V above the chassis.
Do not build the mains side as drawn; it predates grounded three-wire practice.
