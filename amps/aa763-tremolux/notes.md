# AA763 — Blackface Tremolux AA763-style

The AA763 Tremolux is Fender's 1963–1966 blackface piggyback head: 35 W from a
pair of 6L6GC power tubes, two blackface channels with bright switches, an
optocoupler tremolo, and no reverb. The two channels use the same parts up to
their output coupling capacitors, which differ. The 12AT7 phase inverter has
matched 100 kΩ · 5% plate loads, where this archive's three AB763 entries (Deluxe
Reverb, Super Reverb and Twin Reverb styles) have 82 kΩ and 100 kΩ.

## Signal path

Both channels run through a 7025 dual triode (a low-noise 12AX7):

- **Input stage:** two switched jacks with normalling contacts (jack 1 grounds
  its tip with nothing plugged in; jack 2 returns to jack 1's tip), paired
  68 kΩ grid stoppers, a 1 MΩ leak from jack 1's tip to ground, a 100 kΩ plate
  load off node `[B]` (+300 V), and a 1.5 kΩ cathode resistor bypassed by
  25 µF · 25 V.
- **Tone stack:** both Normal and Vibrato carry the same two-knob treble/bass
  stack — 250 pF treble capacitor, 100 kΩ slope resistor, 0.1 µF bass
  capacitor, 0.047 µF mid capacitor, 250 kΩ-A Treble and Bass pots, and a fixed
  6.8 kΩ mid resistor to ground. On the layout page, both Bass pots are wired
  as rheostats with the clockwise lug bare (wiper to the 0.1 µF capacitor and
  Treble cold lug, counter-clockwise lug to the 0.047 µF capacitor and 6.8 kΩ
  foot). A 1 MΩ-A Volume pot follows, with a switched 120 pF bright cap across
  its top lug and wiper.
- **Second stage:** another 100 kΩ plate load off node `[B]`. The drawing puts
  boxed node `[C]` on both second-stage cathodes so they share one 820 Ω
  resistor and one 25 µF · 25 V bypass capacitor. The layout straps pin 8 of
  both 7025 sockets directly together.
- **Channel mix:** Normal leaves through a 0.047 µF coupling capacitor into a
  220 kΩ mixing resistor. Vibrato leaves through a 0.1 µF coupling capacitor
  into its own 220 kΩ mixing resistor. The two meet directly at the phase
  inverter's 500 pF input capacitor.

## Phase inverter and output stage

The 12AT7 long-tailed pair uses matched 100 kΩ · 5% plate loads fed from the
+340 V rail. The hot input capacitor is 500 pF (`".0005"` on the layout); the
cold grid grounds through 0.1 µF · 200 V to the feedback junction. Both 1 MΩ
grid leaks return to the junction of the 470 Ω cathode resistor and the 27 kΩ
tail resistor. The tail's foot meets the negative-feedback network: 820 Ω from
the speaker hot and 100 Ω to ground.

Two 0.1 µF coupling capacitors feed the 6L6GC grids directly — no series grid
stoppers appear on either page. Each grid returns to the −45 V bias line
through a 220 kΩ · 5% resistor. Plates sit at +410 V through the output
transformer primary; screens sit at +405 V through 470 Ω · 1 W resistors off
node `[A]`. Cathodes tie straight to ground. The main speaker jack's normalling
contact shorts the output winding to ground with no speaker plugged in, and an
extension speaker jack sits in parallel.

## Tremolo

A dedicated 12AX7 runs the optocoupler tremolo. One half (pins 1-2-3) is a
phase-shift oscillator with a 220 kΩ plate load, 2.7 kΩ / 25 µF cathode, and a
0.02 µF / 0.01 µF / 0.01 µF ladder tuned by a 3 MΩ-RA Speed rheostat (wiper
strapped to its counter-clockwise lug on the layout) and 100 kΩ series resistor
to ground. The other half (pins 6-7-8) has its grid tied directly to the
oscillator grid (jumpered pin 2 to pin 7 across the socket on the layout) and
drives the optocoupler's neon lamp through a 10 MΩ plate feed and 100 kΩ lamp
resistor off node `[A]`, with a 56 kΩ / 25 µF cathode. The photocell sits
between ground and the wiper of the 50 kΩ-RA Intensity pot, shunting the
junction between Vibrato's 0.1 µF coupler and its 220 kΩ mixing resistor toward
ground.

With the Vibrato footswitch open, the 2.2 MΩ resistor from the raw −55 V bias
supply pulls the pedal node and both tremolo grids (through the two 1 MΩ
resistors) into cutoff, keeping the tremolo off. Closing the footswitch grounds
the pedal node to chassis, returning the oscillator and driver grids to 0 V DC
so the oscillator runs. Because a running oscillator has no static DC operating
point, this tube is excluded from the DC simulation.

## Power supply and bias

A GZ34 full-wave rectifier feeds a pair of parallel 16 µF · 450 V reservoir
capacitors ahead of the standby switch, then +415 V (feeding the output
transformer centre tap) and a 125C3A choke to node `[A]` (+410 V). Two
10 kΩ droppers step down to +340 V (phase inverter) and +300 V (node `[B]`, all
four 7025 plates), each bypassed by 16 µF · 450 V. The transformer table prints
power transformer `125P31A` "on export model" and `125P26A` with no label, which
this page takes as the domestic part, plus choke `125C3A` and output transformer
`125A6A`. The high-voltage winding is marked 325 V AC each side. Mains protection
uses a 2 A slow-blow fuse, an SPST AC switch, a two-position SPDT ground switch
with a 0.047 µF · 600 V capacitor, and an unfused convenience outlet across the
cord.

A separate tap on the power transformer's high-voltage winding drives the
fixed-bias supply through a 470 Ω · 1 W resistor, a bias rectifier diode
(cathode toward the resistor), and a single 25 µF · 50 V filter capacitor wired
with its positive lead to ground. That raw −55 V node feeds both the tremolo
2.2 MΩ cutoff resistor and a 10 kΩ-L adjustment pot in series with a 22 kΩ
resistor to ground; the pot's wiper sets −45 V on the bias line to the output
grid leaks.

## Differences between the schematic and layout pages

Several differences appear between page 1 (schematic) and page 2 (layout) of
Fender's `I-FC` drawing:

1. **Ground-switch capacitor:** the schematic prints `".047-600V."`; the layout
   prints `".05-600"`. The parts list and schematic here record 0.047 µF · 600 V.
2. **Vibrato second-stage plate voltage (pin 6):** the schematic prints +200 V;
   the layout prints +210 V.
3. **Position of +415 V:** the schematic letters it after the standby switch, at
   the output transformer centre tap; the layout letters it ahead of the switch,
   on the terminal wired to the GZ34. With the switch closed the two are one node.
4. **Phase-inverter supply label:** the schematic prints +340 V on the rail
   feeding the two 100 kΩ · 5% plate loads; the layout omits that label.
5. **Bass and Speed potentiometer lugs:** the schematic draws both 250 kΩ-A
   Bass controls and the 3 MΩ-RA Speed control as two-terminal variable
   resistors; the layout wires both Bass pots with the clockwise lug bare
   (wiper + counter-clockwise lug) and wires the Speed pot (`"3.0M RA"`) with
   its wiper strapped to its counter-clockwise lug. The layout does not mark
   which way the pots turn; the lug names here follow from its Volume pots, whose
   left-hand lug is grounded and whose right-hand lug takes the signal.
6. **Off-chassis parts and notation:** the schematic draws the five 16 µF · 450 V
   filter capacitors, the choke, the transformer table, and two parallel
   speakers, and labels the phase-inverter input capacitor `"500"`. The layout
   does not draw the filter capacitors, the two 10 kΩ droppers or the choke, only
   the leads that run to them; it omits the transformer table and speakers, labels the phase-inverter input
   capacitor `".0005"`, and adds `"117 VOLTS AC."`, wire colours, and tube
   socket pin numbers.
