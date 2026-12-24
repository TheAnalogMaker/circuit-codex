# 6G6-A — Blonde Bassman-style

The middle revision of the brown/blonde piggyback Bassman run (drawing code
`A-FB`, marked `P/B`): a 50-watt head-and-cabinet amplifier using four 7025
(12AX7-family) preamp tubes, two fixed-bias 5881 output tubes and a
solid-state full-wave rectifier. Both pages of the Fender `A-FB` drawing
print two legs of three series silicon diodes (six diodes total) and no
rectifier tube. Historical summaries report a GZ34 tube rectifier on the
earlier late-1960 6G6 revision and place the move to solid-state
rectification at the early-1961 6G6-A.

This circuit feeds directly into the later [6G6-B](/amps/6g6b/) (`E-FB`),
which lowers the B+ rail by 40 V, reworks the Bass channel's tone and
treble-control staging, and removes the coupling capacitors ahead of the
mixing resistors.

## Circuit walkthrough

**Bass channel**: two switched input jacks (68 kΩ from each tip, 1 MΩ leak at
jack 1's tip; with nothing plugged in, jack 2's contact rests on jack 1's tip
and jack 1's on ground)
→ **V1A** (2.7 kΩ cathode bypassed by 25 µF, 220 kΩ plate off +250 V;
printed +160 V / +1.3 V) → **V1B**, a direct-coupled cathode follower
(plate straight to +250 V, 100 kΩ cathode load to ground; printed +160 V).
That cathode drives the Bass/Volume network: a 100 pF and 27 kΩ treble
branch up to the top of the 250 kΩ-L Volume pot, a second 27 kΩ down to
the wiper of the 25 kΩ-L Bass rheostat, and a 1 MΩ leg down to two 0.25 µF
capacitors feeding the Bass wiper and its far lug (820 Ω to ground).

The Bass Volume wiper feeds **V3A** (1.5 kΩ cathode bypassed by 25 µF,
100 kΩ plate off +250 V; printed +170 V / +1.3 V) → a 0.05 µF coupling
capacitor and 1 MΩ grid leak → **V3B** (1.5 kΩ unbypassed cathode, 100 kΩ
plate off +250 V with no parallel capacitor; printed +170 V / +1.3 V) → a
0.1 µF capacitor into the top of the 100 kΩ-L Treble pot, whose foot goes
to ground through 0.02 µF. Its wiper drives a 470 kΩ mixing resistor.

**Normal channel**: the same input wiring
→ **V2A** (1.5 kΩ cathode bypassed by 25 µF, 100 kΩ plate off +390 V;
printed +260 V / +2.0 V) → the two-knob ladder on a tapped Treble pot
(100 kΩ slope; 250 pF into the hot lug of a 350 kΩ pot with a 70 kΩ tap;
0.1 µF from slope foot to the tap; 250 kΩ-A Bass rheostat, wiper on the tap
and one end on the 6.8 kΩ foot; 0.05 µF from slope foot to the Bass foot;
0.005 µF from the Treble cold lug to ground) → 1 MΩ-A Volume pot → **V2B** (2.7 kΩ
cathode bypassed by 25 µF, 220 kΩ plate off +390 V; printed +235 V /
+2.1 V) → a 0.05 µF coupling capacitor into a 470 kΩ mixing resistor.

**Mixing and phase inverter**: both channels are AC-coupled before their
470 kΩ mixing resistors, which meet directly at **V4A**'s grid with no
500 pF capacitor between them. **V4** is a long-tailed-pair phase inverter
off +450 V (82 kΩ 5% hot, printed +330 V; 100 kΩ 5% cold, printed +320 V;
100 pF across the plates). Both 1 MΩ grid leaks return to the tail junction
below the shared 820 Ω cathode resistor (printed +35 V at the cathodes).
Below that junction sit a 6.8 kΩ resistor to the feedback node, a 4.7 kΩ
foot resistor to ground, the 56 kΩ speaker feedback resistor, a 25 kΩ-L
Presence rheostat in series with 0.1 µF · 200 V to ground, and a second
0.1 µF · 200 V bypassing V4B's grid to the feedback node.

**Output**: 0.05 µF phase-inverter coupling capacitors drive two fixed-bias
5881s through 220 kΩ 5% grid leaks from −58 V, with grounded cathodes and
470 Ω · 1 W screen stoppers off node B (+470 V). The output transformer
(`125A13A`) centre tap and both 5881 plates print +470 V. The main speaker
jack has a contact that shorts the output winding with nothing plugged in; the
extension jack is wired in parallel with it. The schematic page draws two
speakers and prints neither their size nor their impedance.

**Power supply**: the power transformer (`125P7A`) centre-tapped HT
winding feeds two legs of three series silicon diodes (no rectifier tube),
then two 20 µF · 600 V reservoir capacitors in parallel, then the standby
switch. The output-transformer centre tap and the choke both follow the switch.
In the mains side, the AC switch is in one lead and the 3 A fuse in the other; a
ground switch takes a 0.05 µF · 600 V capacitor from chassis to either lead.
Both pages print +470 V at both ends of the filter choke (`125C1A`). Each
rail after the choke carries one 20 µF · 600 V filter capacitor: 4.7 kΩ · 1 W
drops node B to +450 V (phase inverter), 27 kΩ · 1 W drops +450 V to +390 V (Normal channel, node A), and 56 kΩ · 1 W drops
node B to +250 V (Bass channel). The bias supply taps a dedicated AC lead
(red-blue on the layout) through one silicon diode (cathode `+` toward the
tap, anode `−` toward the filter) into an RC ladder of two 8 µF · 150 V
capacitors (both marked `+` to ground on both pages), a 10 kΩ series
resistor and a 56 kΩ bleeder, yielding −58 V. That figure is printed on the
bias line; neither page prints one at the 5881 grid pins.

## What the drawing leaves open

Neither page prints a date, an output power, the speaker impedance, the
resistance of the choke or the output transformer, or a taper for the 350 kΩ
tapped Treble pot. The dates and the 50-watt rating come from the secondary
source listed below the circuit. The Normal Bass pot's lug wiring is taken from
the layout page, because the schematic page shows only a rheostat arrow.

## Key differences from 6G6-B (`E-FB`)

- **Higher B+ and bias rails**: +470 V reservoir and node B (vs. +430 V /
  +428 V), +450 V phase inverter (vs. +410 V), +390 V Normal (vs. +355 V),
  +250 V Bass (vs. +230 V), and −58 V bias (vs. −54 V).
- **Bass tone network**: 100 pF + 27 kΩ treble branch and 27 kΩ series
  resistor (vs. 250 pF + 47 kΩ and 10 kΩ on 6G6-B).
- **Bass Treble staging**: V3A couples to V3B through 0.05 µF and a 1 MΩ
  grid leak; V3B's plate load has no 0.002 µF bypass cap; the 100 kΩ-L
  Treble pot (with 0.02 µF to ground) sits downstream of V3B rather than
  between V3A and V3B.
- **AC-coupled mixing, no 500 pF cap**: 0.05 µF after V2B and 0.1 µF after
  V3B keep DC off the two 470 kΩ mixing resistors, which land directly on
  V4A's grid.
- **Phase-inverter couplers**: 0.05 µF (vs. 0.1 µF on 6G6-B).
- **Bias supply**: two 8 µF · 150 V caps separated by 10 kΩ with a 56 kΩ
  bleeder and no 1 kΩ series resistor before the diode (vs. 1 kΩ series,
  dual 25/50 µF can and 27 kΩ bleeder).

## DC operating point notes

Because `A-FB` prints +470 V at both ends of the choke and at both 5881
plates with no winding resistances printed, both ends are driven at +470 V
in the DC simulation; the other three rails (+450 V, +390 V, +250 V) are
derived through the drawn droppers. Every simulated rail lands within 3.6%
of its printed figure and every tube pin within 10.6% (inside the sheet's
±20% notice).

Because both channels are AC-coupled before the mixing node, V2B and V3B
send no DC current through the two 470 kΩ mixing resistors, and V4A's grid
sits at the same tail-junction potential (~+30.9 V) as V4B's grid.
