# JTM100 — British 100-watt lead-style

The head that doubled Marshall's output stage. Players wanted more volume on
stage than 45 watts gave, and the answer was arithmetic rather than invention:
take the JTM45, keep the front end almost untouched, and hang four KT66 beam
tetrodes on a much stiffer supply. Nothing about the preamp announces the
change — four jacks, two channels, a direct-coupled cathode follower feeding a
treble-middle-bass stack, a long-tailed-pair inverter. Everything after the
inverter is new: two output valves become four, the GZ34 rectifier valve
disappears in favour of silicon, and the plate rail climbs from the JTM45's 440 V to **560 V**.

That last number is the character of the amplifier and also its reputation. A
KT66 is rated for 25 W of plate dissipation; at 560 V there is very little room
between a usable idle current and the rating, which is one reason the 100-watt
heads moved to EL34s and then to lower rails within a couple of years. The
amplifier documented here is the KT66 window: 1965 into 1966, the era of
left-over JTM45 front panels on 100-watt chassis that gave these heads their
other common name, JTM45/100.

## Circuit walkthrough (short form)

Four jacks across two channels (a 68 kΩ stopper per jack, each channel's 1 MΩ
leak at its jack-1 tip) → **V1** ECC83
(100 kΩ plates, one shared 820 Ω cathode with a 250 µF bypass) → 0.02 µF
couplers → 1 MΩ volume pots (100 pF bright cap across the second) → 270 kΩ
mixers, the second one bridged by a small capacitor (probably 56 pF) → **V3A** ECC83 (100 kΩ plate, unbypassed 820 Ω cathode) → **V3B
cathode follower, DC-coupled** (100 kΩ load) → TMB stack (56 kΩ slope; 270 pF,
0.02 µF and 0.02 µF; 250 kΩ / 1 MΩ / 25 kΩ pots) → 0.02 µF → **long-tailed-pair
PI**: 82 kΩ and 100 kΩ plates, 47 pF across them, 470 Ω from the joined cathodes
to the tail junction where both 1 MΩ leaks return, then 10 kΩ down to the
presence pot → 0.1 µF couplers onto two phase nodes, each with a 220 kΩ grid
leak to the bias line → **four KT66s**, 1 kΩ · 5 W screen stoppers on all four →
output transformer, whose secondary leads the sheet letters by colour — blue for
a 100 V line tap, yellow 8 Ω, orange common, and a 16 Ω lead whose colour is not
legible, with 27 kΩ of negative feedback from the 16 Ω tap.

Power: a universal-primary mains transformer (110/250 V), two arms of three
series silicon diodes with a small capacitor to ground (probably 0.5 µF) at their
output, and a standby switch into a reservoir of two series 32 µF pairs:
**560 V**, feeding the output plates through the transformer primary. A **20 H
choke** takes that to the **559 V** screen node, which has a third series 32 µF
pair; 8.2 kΩ and a 32 µF drop to the **470 V** inverter rail; 10 kΩ · 1 W and
16 µF drop again to the **390 V** preamp rail. The negative grid bias has its own
diode, fed through a 150 kΩ marked for adjustment on test. A 470 kΩ "trim"
resistor is drawn dashed across that 150 kΩ: an optional fixed part, not a
control. After the diode come an 8 µF filter, a series resistor (probably 16 kΩ)
and the grid-line node, which has a 56 kΩ to ground and a second 8 µF. The
drawing circles **−65/−66 V** there.

Our schematic and board leave out some things the drawing shows: the switch
contacts on the input jacks (the upper jack's to the lower jack's tip, the lower
jack's to ground), the standby switch, the 1 A slow-blow fuse between the HT
centre tap and ground, the 2 A slow-blow mains fuse, the mains switch, the voltage
selector and the earth. The drawing shows no pilot lamp and prints no valve types.
KT66 is the type the schematic archive gives for the early JTM100s.

## Two things the drawing does that a tidy redrawing would not

**The presence control sits inside the tail.** As on the JTM45, the
inverter's 10 kΩ resistor lands on the top of the 5 kΩ presence track. Its
lower lug is grounded, and the 27 kΩ feedback resistor supplies another DC
return through the output transformer's secondary. The effective resistance
below the tail foot is therefore about 4.22 kΩ when winding resistance is
neglected. The factory drawing circles 16 V at this junction.

That node is also where the feedback arrives and where the inverter's second
grid is driven from: the 27 kΩ comes down to it from the 16 Ω tap, and a 0.1 µF
couples it up to the V4B grid. The two 1 MΩ grid leaks return not there but to
the junction *between* themselves, one 10 kΩ further up the tail — a distinction
the sheet draws plainly and a redrawing can easily lose.

**Only half the output valves get a grid stopper.** Each phase node feeds one
valve through a 15 kΩ stopper and the other valve's grid directly off the node —
V5 and V8 stoppered, V6 and V7 not. (The value prints as a 1 and a 5 with a gap
between them and no visible decimal point, so 1.5 kΩ is also possible.) That is what the sheet draws, at every
zoom level, and it is reproduced rather than symmetrised. It costs nothing at
DC (no grid current, so all four grids sit on the bias line either way) and it
is exactly the sort of detail a redrawing quietly "fixes" into something the
factory never built.

## Lineage

The JTM100 is the JTM45 with its output section doubled, and through the JTM45
it descends from the tweed 5F6-A Bassman. Forward, it is the circuit Marshall
catalogued as the **1959** Super Lead: this site's `m1959` page documents the
July-1970 factory drawing of that model, by which point the KT66 quartet had
become four EL34s and the choke-and-dropper supply had been rearranged. The
100-watt line's 50-watt sibling took the same path from JTM50 to the
model 1987.

## The tone network, as the drawing wires it

The stack is the JTM45's, value for value: 56 kΩ slope resistor,
270 pF across the treble pot, 250 kΩ treble, 1 MΩ bass, 25 kΩ middle. Both the bass and the middle capacitor are **0.02 µF**. The drawing straps the
bass pot's wiper to the end at the middle control and marks no clockwise end on
any control. The directions on our drawings are our reading: clockwise is louder,
and more treble, bass, middle and presence. The later cataloged 1959 drawing
replaces the whole front of the stack with 500 pF and 33 kΩ; that change is not
in this sheet.

## Verification — against the printed factory chart

This drawing prints a full **VALVE VOLTAGE CHART**, measured "to chassis under
no signal conditions with an AVO Model 8 Mk II, meter sensitivity 20,000 Ω/V",
and it circles six further node voltages on the schematic itself. That is a
measurement basis that the simulation reproduces within the declared
tolerances: the three derived rails are within 4.3%, the preamp and inverter
plates within 3.6%, and the cathodes within 8.1%. The presence junction is
15.4 V against its circled 16 V (4.1%). Its 27 kΩ feedback resistor carries
DC to ground through the output winding as well as AC feedback; omitting
that return previously overstated this voltage.

Two things stay open that have nothing to do with the chart.

The first is the output stage. The KT66 model is an anchor-point fit taken at
250 V, a stated limitation of this site's tube models; this circuit runs its
screens at 559 V, and at that operating point the model idles each valve near
72 mA — about 40 W against
the KT66's published 25 W rating. Real amplifiers of this type are set far
colder. Nothing in the gated node set depends on that current (the model draws
no screen current here at all, so the 1 kΩ stoppers show no drop and the screen
nodes read exactly the rail), but output valves that simulate at 160%
of their rating show the model is out of its range here.

The second is two cells of the chart. The inverter grids are printed as "+"
rather than a number, and the output valves' control-grid cell is a hand-lettered
range, probably "−64 to −80" with two blotted digits. The modelled bias comes from
the schematic's circled −65/−66 V, which that range allows. Both nodes are
reported informationally rather than gated.

The chart also gives the pins. It puts V3A on pins 1, 2 and 3 of its socket and
the cathode follower on pins 6, 7 and 8, and it lists the heaters at pins 4 and 5
together and pin 9 on the small valves, pins 2 and 7 on the output valves, from a
winding whose centre tap is on the chassis. It prints 310 V and 300 V for the two
inverter plates without saying which half is which; we put the 82 kΩ side on
pins 1, 2 and 3. The two halves of V1 read the same, so their pins are our choice.

## A naming note

The title block reads "BASIC SCHEMATIC FOR MARSHALL 100 WATT SUPER TREM AMP /
TYPE 1959T", and it is the tremolo version of the head — the same relationship
this site's `jtm45` page has to its own factory sheet, which is likewise a
trem drawing read for the plain head. The sheet's V2 tremolo valve and the
transistor-driven depth network that loads the channel I volume's wiper are omitted here,
which is why the valve numbering skips from V1 to V3. The circuit is filed under
the era designation the schematic archives use for the 1965–67 100-watt heads,
JTM100, because the bare `1959` designation belongs to the cataloged EL34 head
already documented at `m1959` and the two are different circuits.
