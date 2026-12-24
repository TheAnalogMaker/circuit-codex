# AA763 — Blackface Deluxe Reverb DR-style

The first blackface Deluxe Reverb (drawing code J-FC, 1963–1964): a 22-watt,
6V6GT combo pairing a plain **Normal** channel with a **Vibrato** channel that
adds integrated spring reverb and an optocoupler tremolo. A GZ34 rectifies the
high-voltage supply, a fixed-bias supply holds the 6V6GT grids at −35 V, and a
12AT7 long-tailed pair drives the output stage. The preamp bottles are marked
**7025** on the drawing (an equivalent of the 12AX7), except the tremolo bottle,
which is marked **12AX7**. The reverb driver and phase inverter are **12AT7s**.

## Differences from the later AB763 (C-FD)

Both pages of J-FC (schematic and layout) agree on six differences from the
later [AB763](/amps/ab763/) (C-FD) drawing:

- **Tone-stack middle-leg capacitors:** both channels use **0.033 µF** instead
  of 0.047 µF.
- **Dry-path mixing resistor:** **4.7 MΩ** (bridged by 10 pF) instead of
  3.3 MΩ.
- **Tremolo lamp-driver cathode:** **56 kΩ** with **+5.0 V** printed instead of
  100 kΩ and +17.0 V.
- **Phase-inverter plate loads:** matched **100 kΩ · 5%** on both halves
  instead of 82 kΩ on the hot side and 100 kΩ on the cold side.
- **Phase-inverter tail resistor:** **27 kΩ** instead of 22 kΩ.
- **Output-tube grid stoppers:** neither page draws 1.5 kΩ grid stoppers on
  the 6V6GT sockets.

## Signal path

**Normal channel.** Two inputs (68 kΩ stoppers into the grid, with the 1 MΩ leak
at input 1's tip, jack side of its stopper) feed the first 12AX7 stage (100 kΩ
plate load, 1.5 kΩ cathode bypassed by 25 µF), a two-knob tone stack (100 kΩ
slope, 250 kΩ treble and bass, 6.8 kΩ bleed, and 250 pF, 0.1 µF and 0.033 µF
capacitors) and a 1 MΩ volume control. The second 12AX7 stage (100 kΩ plate
load) leaves through a 0.047 µF coupler and a 220 kΩ mixing resistor into the
phase-inverter input node.

**Vibrato channel.** The input stage and tone stack mirror the Normal channel
part for part, adding a 47 pF bright capacitor across the volume control (top
lug to wiper). The second 12AX7 stage (100 kΩ plate load) drives both the
reverb send and the dry path.

**Shared cathode networks.** The drawing marks two shared cathode connections
with boxed letters. Box **A** ties the Normal and Vibrato second-stage cathodes
together to one 820 Ω resistor and one 25 µF bypass capacitor, drawn at the
Vibrato stage. Box **E** ties the mix driver and reverb-recovery cathodes to a
second single 820 Ω and 25 µF network, drawn at the recovery stage. Each box
prints +1.3 V at both ends because each pair shares one physical node.

## Tone-stack wiring

Both channels draw the same ladder wiring rather than the textbook joined
drawing:

- The 250 pF treble capacitor and 100 kΩ slope resistor both leave the plate
  node directly, with the three capacitors blocking DC.
- The 0.1 µF capacitor runs from the slope foot to the node shared by the treble
  pot's counter-clockwise lug and the bass pot's wiper.
- The bass pot acts as a rheostat above the 6.8 kΩ fixed leg, with the 0.033 µF
  capacitor running from the slope foot to its counter-clockwise lug and bleed
  resistor.
- The treble pot's wiper alone feeds the volume control.

## Reverb and tremolo

**Reverb.** The dry signal leaves the Vibrato second stage through a 0.02 µF
coupler and a 500 pF send capacitor to a **12AT7 with both triodes in parallel**
(2.2 kΩ shared cathode, 25 µF bypass). It drives the 125A20B reverb transformer
and the spring tank. The tank returns to a **12AX7 recovery stage** (100 kΩ
plate load, 220 kΩ grid return mounted at the reverb-pedal jack on the layout)
whose output runs through a 0.003 µF coupler, the 100 kΩ linear Reverb control
and a 470 kΩ mixing resistor to the mix-driver grid. There it meets the dry
signal through **4.7 MΩ** in parallel with 10 pF, held to ground by a 220 kΩ
resistor.

**Tremolo.** One half of a 12AX7 runs as a phase-shift oscillator: a
0.02 µF / 0.01 µF / 0.01 µF ladder feeds back from plate to grid, tuned by the
3 MΩ reverse-audio Speed control in series with 100 kΩ. The other half drives a
neon lamp from the +415 V post-choke node through a 100 kΩ series resistor, with
a 10 MΩ plate feed and a **56 kΩ** cathode resistor bypassed by 25 µF. The neon
lamp faces a photoresistor inside an **optocoupler** that shunts the Vibrato
channel's mix output through the 50 kΩ reverse-audio Intensity control. The
vibrato footswitch grounds the oscillator's bias feed (returned through 2.2 MΩ
to the raw negative bias supply) to stop oscillation.

## Phase inverter and output

Both channels meet at one node through their 220 kΩ mixing resistors, then pass
through a 0.001 µF capacitor into a 12AT7 **long-tailed pair**. Both plate loads
are **100 kΩ · 5%**. The joined cathodes connect through 470 Ω to the tail
junction (where both 1 MΩ grid leaks return), then through a **27 kΩ** tail
resistor to the feedback node where an 820 Ω resistor from the speaker jack
meets a 47 Ω resistor to ground. Two 0.1 µF capacitors couple the inverter
plates to the **6V6GT** grids, biased at **−35 V** through 220 kΩ · 5% leaks
with no grid stoppers. Screen resistors are 470 Ω · 1 W from the +415 V node,
and the output transformer is part number 125A1A.

## Power supply

The power transformer (125P23B, 330-0-330 V; the sheet lists 125P33A for the
export model) feeds a **GZ34** rectifier and a pair of parallel 16 µF · 450 V
reservoir capacitors ahead of the standby switch. The 125C3A filter choke feeds
node **B** (+415 V, 16 µF · 450 V), followed by two 10 kΩ droppers to node
**C** (+325 V, 16 µF · 450 V, phase-inverter plates) and node **D**
(16 µF · 450 V, all six 100 kΩ preamp plate loads; no voltage is printed on
node D).

The negative fixed-bias supply taps the high-voltage winding through a
470 Ω · 1 W resistor, a rectifier (marked `"+"` toward the transformer tap and
`"−"` toward the filter) and one 25 µF · 50 V capacitor (`"-25 / +50"` on the
schematic) with its positive end grounded. A 10 kΩ linear balance control in
series with a 10 kΩ resistor to ground supplies **−35 V** from its wiper. A
0.047 µF · 600 V capacitor hangs from the ground-switch pole ahead of the AC
switch and the 1 A slow-blow fuse; modern builds omit it.

## Reading against the printed chart

The J-FC drawing prints voltages across the circuit with a ±20% notice, read to
ground with an electronic voltmeter. With the plate/screen node held at +415 V
and node C at +325 V, every modelled node lands inside tolerance:

- The six preamp plates simulate at +176.3 V to +180.1 V against printed figures
  of +170 V and +180 V (derived node D settles at +270.2 V).
- Both shared 820 Ω cathodes (boxes A and E) simulate at +1.5 V against +1.3 V
  printed (13.6% high, the widest miss among checked nodes).
- The reverb-driver plate lands at +414.3 V against +410 V, and its cathode at
  +8.2 V against +8.7 V.
- Most tellingly, J-FC's 27 kΩ tail puts the phase-inverter cathodes at
  **+77.6 V** against **+77 V** printed (0.7% off) and the tail junction at
  **+76.2 V** against **+75.5 V** (1.0% off). Both matched 100 kΩ plate loads
  simulate at +184.1 V against printed figures of +170 V (hot, 8.3% off) and
  +180 V (cold, 2.3% off).

The tremolo tube (V5) is excluded from the DC simulation because it is a running
phase-shift oscillator whose printed readings (+270 V, +2.1 V, +345 V, +5.0 V)
are running averages shifted by grid-leak detection. Its plate loads return to
node B (+415 V), so leaving it out moves no other node.
