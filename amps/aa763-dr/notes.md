# AA763 — Blackface Deluxe Reverb (DR) AA763-style

The first blackface Deluxe Reverb circuit (drawing code J-FC; secondary sources
date this revision to 1963–1964 and rate the amplifier at 22 W — neither
production dates, wattage nor speaker size and impedance appear on J-FC): a
fixed-bias, push-pull **6V6GT** amplifier pairing a plain **Normal** channel
with a **Vibrato** channel that adds spring reverb and an optocoupler tremolo.
A **GZ34** rectifies the high-voltage supply, an internal bias-adjust control
sets the bias line at **−35 V**, and a **12AT7** long-tailed pair drives the
output stage. The preamp bottles are marked **7025** on the drawing (an
equivalent of the 12AX7), except the tremolo bottle, which is marked **12AX7**.
The reverb driver (V3) and phase inverter (V6) are **12AT7s**. Tube numbering
here follows the J-FC layout page right to left from the Normal inputs (V1
Normal, V2 Vibrato, V3 reverb driver, V4 reverb recovery and mix driver, V5
tremolo, V6 phase inverter, V7–V8 output pair, V9 rectifier).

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

## Schematic page vs. layout page (J-FC)

The component values on the two pages of J-FC agree. Socket pin numbers and
transformer lead colours are printed on the layout page only. The pages differ
in these points:

- **Bass potentiometer lugs:** the schematic page draws each Bass control as a
  plain variable resistor and shows no lugs. The layout page leaves the
  clockwise lug bare and wires only the wiper and the counter-clockwise lug (at
  0.033 µF and 6.8 kΩ); the schematic here follows it.
- **Phase-inverter tail-junction voltage:** **+75.5 V** at the
  470 Ω / 27 kΩ / 1 MΩ junction is printed on the schematic page only.
- **Where +420 V is lettered:** at the output transformer's centre tap, after
  the standby switch, on the schematic page; on the board terminal fed by the
  rectifier, before the switch, on the layout page. The two points are joined
  when the standby switch is closed.
- **Filter-capacitor bank and droppers:** the five 16 µF · 450 V filter
  capacitors (including the two parallel reservoir cans ahead of the standby
  switch) and the two 10 kΩ B+ droppers are drawn on the schematic page only.
  The layout page shows just their leads, passing through holes in the chassis.
- **Control markings:** the schematic prints `3M-RA` (Speed) and `50K-RA`
  (Intensity), where the layout prints `3.0M RA` and `50K-RA 2-35`.
- **Vibrato pedal jack ground:** the schematic shows the footswitch across the
  two contacts of an RCA jack symbol without a ground sign; the layout shows a
  chassis-mounted (grounded-shell) RCA jack with one lead from its tip to the
  2.2 MΩ / 1 MΩ / 1 MΩ node.
- **Screen-resistor mounting:** the layout mounts each 470 Ω · 1 W screen
  resistor across the 6V6GT socket from unused pin 6 (used as a tie point on
  the +415 V bus) to screen pin 4.

## Signal path

**Normal channel.** Two switched inputs (`JN1`, `JN2`, with 68 kΩ stoppers into
the grid and the 1 MΩ leak at jack 1's tip; jack 1's contact grounds its tip
and jack 2's contact ties its tip to jack 1's when unplugged) feed V1A (pins
1-2-3, 100 kΩ plate load, 1.5 kΩ cathode bypassed by 25 µF · 25 V), a two-knob
tone stack (100 kΩ slope, 250 kΩ-A treble and bass, 6.8 kΩ foot, and 250 pF,
0.1 µF and 0.033 µF capacitors) and a 1 MΩ-A volume control. V1B (pins 6-7-8,
100 kΩ plate load) leaves through a 0.047 µF coupler and a 220 kΩ mixing
resistor into the phase-inverter input node.

**Vibrato channel.** The input stage (V2A, pins 1-2-3) and tone stack mirror
the Normal channel part for part, adding a 47 pF bright capacitor across the
volume control (clockwise lug to wiper). V2B (pins 6-7-8, 100 kΩ plate load)
drives both the reverb send and the dry path through a 0.02 µF coupler.

**Shared cathode networks.** The drawing marks two shared cathode connections
with boxed letters. Box **A** ties the Normal (V1B pin 8) and Vibrato (V2B pin
8) second-stage cathodes together to one 820 Ω resistor and one 25 µF · 25 V
bypass capacitor. Box **E** ties the reverb-recovery (V4A pin 3) and mix-driver
(V4B pin 8) cathodes to a second single 820 Ω and 25 µF · 25 V network. Each
box prints +1.3 V at both ends because each pair shares one physical node.

## Tone-stack wiring

Both channels draw the same ladder wiring rather than the textbook joined
drawing:

- The 250 pF treble capacitor and 100 kΩ slope resistor both leave the plate
  node directly, with the three capacitors blocking DC.
- The 0.1 µF capacitor runs from the slope foot to the node shared by the treble
  pot's counter-clockwise lug and the bass pot's wiper.
- The bass pot acts as a rheostat above the 6.8 kΩ fixed leg (clockwise lug bare
  on the layout page), with the 0.033 µF
  capacitor running from the slope foot to its counter-clockwise lug and foot
  resistor.
- The treble pot's wiper alone feeds the volume control.

## Reverb and tremolo

**Reverb.** The dry signal leaves V2B through a 0.02 µF coupler and a 500 pF
send capacitor to **V3**, a **12AT7 with both triodes in parallel** (1 MΩ grid
leak, 2.2 kΩ shared cathode bypassed by 25 µF · 25 V). It drives the 125A20B
reverb transformer (`T4`) and the external spring tank through RCA jack `JRI`.
The tank returns at RCA jack `JRO` to **V4A** (pins 1-2-3, 100 kΩ plate load,
220 kΩ grid return mounted at the reverb-pedal RCA jack `JRP`, whose closed
footswitch grounds the recovery grid). V4A's output runs through a 0.003 µF
coupler, the 100 kΩ linear Reverb control and a 470 kΩ mixing resistor to the
mix-driver grid (**V4B**, pins 6-7-8). There it meets the dry signal through
**4.7 MΩ** in parallel with 10 pF, held to ground by a 220 kΩ resistor.

**Tremolo.** **V5A** (pins 1-2-3 of the 12AX7) runs as a phase-shift
oscillator: a 0.02 µF / 0.01 µF / 0.01 µF ladder feeds back from plate to grid,
tuned by the 3 MΩ reverse-audio Speed rheostat (wiper strapped to the
counter-clockwise lug) in series with 100 kΩ to ground. **V5B** (pins 6-7-8),
whose grid is tied directly to V5A's grid (pins 2 and 7 strapped across the
socket on the layout page), drives a neon lamp from node **B** (+415 V) through
a 100 kΩ series resistor, with a 10 MΩ plate feed and a **56 kΩ** cathode
resistor bypassed by 25 µF · 25 V. The neon lamp faces a photoresistor inside
an **optocoupler** that shunts V4B's output (between the 0.1 µF coupler and the
220 kΩ mixing resistor) to ground through the 50 kΩ reverse-audio Intensity
control. The vibrato footswitch at `JVIB` grounds the 2.2 MΩ / 1 MΩ / 1 MΩ node
(returned through 2.2 MΩ to the raw negative bias supply) to stop oscillation.

## Phase inverter and output

Both channels meet at one node through their 220 kΩ mixing resistors, then pass
through a 0.001 µF capacitor into **V6**, a 12AT7 **long-tailed pair** (hot
driven side V6A on pins 1-2-3, cold feedback side V6B on pins 6-7-8). Both
plate loads are **100 kΩ · 5%**. The joined cathodes connect through 470 Ω to
the tail junction (where both 1 MΩ grid leaks return), then through a **27 kΩ**
tail resistor to the feedback node where an 820 Ω resistor from the speaker
winding meets a 47 Ω resistor to ground and the 0.1 µF · 200 V cold-grid
capacitor. Two 0.1 µF capacitors couple the inverter plates to the **6V6GT**
grids (**V7**, **V8**), fixed-biased from the **−35 V** line through
220 kΩ · 5% leaks with no grid stoppers. Screen resistors are 470 Ω · 1 W from
node **B** (+415 V), and the output transformer is part number 125A1A (`T3`).
On the layout page V7's plate (pin 3) takes the transformer's blue lead
and V8's the brown one.
The main speaker jack (`JSPK`) carries a shorting contact that grounds the
secondary when no speaker is plugged in; the extension speaker jack (`JEXT`)
sits in parallel without a contact.

## Power supply

The incoming mains cord feeds an unswitched AC convenience outlet directly,
then a two-position SPDT **ground switch** (`SW3`) that connects a
0.047 µF · 600 V capacitor (`.047-600`, period part omitted in modern builds)
to either mains line ahead of the SPST **AC switch** (`SW1`) in one lead and
the **1 A slow-blow fuse** (`F1`) in the other. The power transformer (125P23B,
330-0-330 V; export model 125P33A) feeds a **GZ34** rectifier (**V9**) and
**two parallel 16 µF · 450 V reservoir capacitors** (`C10A`, `C10B`) ahead of
the **standby switch** (`SW2`). After the standby switch (+420 V at the output
transformer centre tap), the 125C3A filter choke (`T2`) feeds node **B**
(+415 V, 16 µF · 450 V), followed by two 10 kΩ droppers to node **C** (+325 V,
16 µF · 450 V, phase-inverter plates) and node **D** (16 µF · 450 V, all six
100 kΩ preamp plate loads; no voltage is printed on node D). A centre-tapped
6.3 V winding feeds all heaters and the pilot light.

The negative fixed-bias supply taps the high-voltage winding through a
470 Ω · 1 W resistor, a diode (type not printed, drawn here as silicon; marked `"+"` on the cathode toward
the transformer tap and `"−"` on the anode toward the filter) and one
25 µF · 50 V capacitor (`"−25 / +50"` on the schematic) with its positive end
grounded. An internal 10 kΩ linear bias-adjust potentiometer (`VRBAL`) in
series with a 10 kΩ resistor to ground supplies **−35 V** from its wiper to both
220 kΩ output grid leaks equally.

## Reading against the printed chart

The J-FC drawing prints voltages across the circuit with a ±20% notice, read to
ground with an electronic voltmeter. Because choke and output-transformer
winding resistances are not printed, the simulation drives both ends of choke
`T2` at their printed figures (B+1 = +420 V at the output-transformer centre
tap and B+2 = +415 V at node B) and
the bias line at −35 V, then derives both lower rails (node C through RD1 and
node D through RD2) and every tube pin. Two winding
resistances are this page's estimates: 200 Ω for the reverb transformer's
primary, and 65 Ω for the output transformer (both halves lumped together),
sized to the 5 V printed between the centre tap and the plates. Every checked
node lands inside tolerance:

- Both **6V6GT plates** sit at **+415.0 V** against **+415 V** printed. This
  agreement is by construction, from the 65 Ω estimate.
- Node **C** derives to **+330.6 V** through the 10 kΩ dropper RD1 against
  **+325 V** printed (+1.7% off, inside the 8% rail target); derived node **D**
  settles at **+274.9 V**.
- The six preamp plates simulate at **+179.5 V** to **+183.4 V** against
  printed figures of +170 V and +180 V (within 7.9%).
- Both shared 820 Ω cathodes (boxes A and E) simulate at **+1.50 V** against
  +1.3 V printed (+15.4%, the widest miss among checked nodes).
- The reverb-driver plates (V3) land at **+414.3 V** against +410 V (+1.0%),
  and its shared cathodes at **+8.16 V** against +8.7 V (−6.2%).
- With J-FC's 27 kΩ tail, the phase-inverter cathodes simulate at **+79.0 V**
  against **+77 V** printed (+2.5%) and the tail junction at **+77.6 V**
  against **+75.5 V** (+2.8%). Both matched 100 kΩ · 5% plate loads simulate at
  **+187.1 V** against printed figures of +170 V (hot, +10.1%) and +180 V
  (cold, +4.0%).

The tremolo tube (V5) is excluded from the DC simulation because it is a running
phase-shift oscillator with no fixed operating point. The drawing prints +270 V
and +2.1 V at the oscillator and +345 V and +5.0 V at the lamp driver. Its plate loads return to
node B (+415 V), so leaving it out moves no other node.
