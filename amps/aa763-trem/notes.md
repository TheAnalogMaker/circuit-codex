# AA763 — Blackface Tremolux Trem-style

The AA763 Tremolux is Fender's 1963–1966 blackface piggyback head: 35 W from a
pair of 6L6GC power tubes, two identical blackface channels with bright switches,
an optocoupler tremolo, and no reverb. Unlike the later AB763 Deluxe Reverb and
Super Reverb, this drawing stays on the earlier AA763 values in the phase
inverter and tremolo driver.

## Signal path

Both channels run through a 7025 dual triode (an equivalent of the 12AX7):

- **Input stage:** two jacks with normalling contacts, paired 68 kΩ grid
  stoppers, a 1 MΩ leak from jack 1's tip to ground, a 100 kΩ plate load off
  node `[B]` (+300 V), and a 1.5 kΩ cathode resistor bypassed by 25 µF · 25 V.
- **Tone stack:** both Normal and Vibrato carry the same two-knob treble/bass
  stack — 250 pF treble capacitor, 100 kΩ slope resistor, 0.1 µF bass
  capacitor, 0.047 µF mid capacitor, 250 kΩ-A Treble and Bass pots, and a fixed
  6.8 kΩ mid resistor to ground. A 1 MΩ-A Volume pot follows, with a switched
  120 pF bright cap across its top lug and wiper.
- **Second stage:** another 100 kΩ plate load off node `[B]`. The drawing puts
  boxed node `[C]` on both second-stage cathodes so they share one 820 Ω
  resistor and one 25 µF · 25 V bypass capacitor. The layout straps pin 8 of
  both 7025 sockets directly together.
- **Channel mix:** Normal leaves through a 0.047 µF coupling capacitor into a
  220 kΩ mixing resistor. Vibrato leaves through a 0.1 µF coupling capacitor
  into its own 220 kΩ mixing resistor. The two meet directly at the phase
  inverter's input capacitor.

## Phase inverter and output stage

The 12AT7 long-tailed pair uses matched 100 kΩ · 5% plate loads — not the split
82 kΩ / 100 kΩ pair used in AB763 circuits — fed from the +340 V rail. The hot
input capacitor is 500 pF; the cold grid grounds through 0.1 µF · 200 V to the
feedback junction. Both 1 MΩ grid leaks return to the junction of the 470 Ω
cathode resistor and the 27 kΩ tail resistor. The tail's foot meets the
negative-feedback network: 820 Ω from the speaker hot and 100 Ω to ground.

Two 0.1 µF coupling capacitors feed the 6L6GC grids directly — no series grid
stoppers appear on either page. Each grid returns to the −45 V bias line
through a 220 kΩ · 5% resistor. Plates sit at +410 V through the output
transformer primary; screens sit at +405 V through 470 Ω · 1 W resistors off
node `[A]`. Cathodes tie straight to ground.

## Tremolo

A dedicated 12AX7 runs the optocoupler tremolo. One half is a phase-shift
oscillator (220 kΩ plate load, 2.7 kΩ / 25 µF cathode, and a 0.02 µF / 0.01 µF /
0.01 µF ladder tuned by a 3 MΩ-RA Speed pot and 100 kΩ series resistor). The
other half drives the optocoupler's neon lamp through a 10 MΩ feed and 100 kΩ
lamp resistor, with a 56 kΩ / 25 µF cathode. The photocell sits in the wiper
of the 50 kΩ-RA Intensity pot, shunting the junction between Vibrato's 0.1 µF
coupler and its 220 kΩ mixing resistor toward ground. A footswitch grounds the
pedal node through two 1 MΩ resistors and a 2.2 MΩ return to the raw −55 V bias
supply to stop the oscillator. Because a running oscillator has no static DC
operating point, this tube is excluded from the DC simulation.

## Power supply and bias

A GZ34 full-wave rectifier feeds a pair of parallel 16 µF · 450 V reservoir
capacitors (+415 V after the standby switch) and a 125C3A choke to node `[A]`
(+410 V). Two 10 kΩ droppers step down to +340 V (phase inverter) and +300 V
(node `[B]`, all four 7025 plates), each bypassed by 16 µF · 450 V. The
transformer table prints domestic power transformer `125P26A` (325-0-325 V AC),
export power transformer `125P31A`, choke `125C3A`, and output transformer
`125A6A`. Mains protection uses a 2 A slow-blow fuse.

A separate tap on the power transformer drives the fixed-bias supply through a
470 Ω · 1 W resistor, a silicon diode (cathode toward the resistor), and a
single 25 µF · 50 V filter capacitor wired with its positive lead to ground.
That raw −55 V node feeds a 10 kΩ-L adjustment pot in series with a 22 kΩ
resistor to ground; the pot's wiper sets −45 V for the output grids.

## Differences between the schematic and layout pages

Three minor differences appear between page 1 (schematic) and page 2 (layout)
of Fender's `I-FC` drawing:

1. **Ground-switch capacitor:** the schematic prints `".047-600V"`; the layout
   prints `".05-600"`. The parts list and schematic here record 0.047 µF · 600 V.
2. **Vibrato second-stage plate voltage (pin 6):** the schematic prints +200 V;
   the layout prints +210 V.
3. **Vibrato cathode voltages (pins 3 and 8):** the schematic prints +1.6 V at
   both stages; the layout prints +1.5 V at both. (Normal prints +1.5 V on both
   pages.)

The layout also omits the +340 V label on the phase-inverter supply node that
the schematic prints.
