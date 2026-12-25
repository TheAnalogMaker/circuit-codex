# AB763 (Deluxe-style) — Blackface Deluxe-style

The AB763 non-reverb Deluxe follows the [AA763](/amps/aa763-deluxe/) drawing of
the same amp and is the counterpart of the reverb-equipped
[AB763](/amps/ab763/) Deluxe Reverb. The Mojotone field guide gives the
blackface non-reverb Deluxe as 22 W and 1963–1966; the 1964 start shown here for
AB763 is inferred from its place after AA763. Fender drawing C-FD prints no date
and no power rating. Like AA763, it uses seven tubes — two 7025s (low-noise
12AX7 equivalents) for the Normal and Vibrato channels, a 12AX7 for the
optocoupler tremolo, a 12AT7 long-tailed-pair phase inverter, two fixed-bias
6V6GTs, and a GZ34 rectifier.

## Changes from AA763 (I-FC) to AB763 (C-FD)

Comparing drawing C-FD against the earlier AA763 non-reverb Deluxe (I-FC) shows
four circuit revisions across the signal path, tremolo, phase inverter, and
output stage:

- **Tone-stack middle-leg capacitors:** both channels move from 0.033 µF to
  **0.047 µF** (matching the AB763 Deluxe Reverb).
- **Tremolo lamp driver (V3B):** V3B's grid (pin 7) is no longer strapped to
  the oscillator grid (pin 2); it now taps the outer node of the phase-shift
  ladder (between the two 0.01 µF capacitors and the upper 1 MΩ resistor), and
  its cathode resistor increases from 56 kΩ (+5.0 V printed) to **100 kΩ**
  (+17.0 V printed on both pages).
- **Phase inverter (V4, 12AT7):** the plate loads change from matched
  100 kΩ · 5% resistors to **82 kΩ · 5%** (hot/driven side, pin 1) and
  **100 kΩ · 5%** (cold/feedback side, pin 6), and the tail resistor drops from
  27 kΩ to **22 kΩ** below the 470 Ω cathode resistor.
- **Output-tube grid stoppers:** both 6V6GT control grids gain **1.5 kΩ**
  (1500 Ω) socket-mounted stoppers between pin 5 and unused pin 1 (AA763 had no
  grid stoppers and tied pin 1 to pin 8).

## Signal path

**Normal channel.** Two switched 1/4 in inputs (jack 1's contact grounds its
tip, jack 2's contact ties to jack 1's tip, 68 kΩ stoppers, 1 MΩ leak at
jack 1's tip) → first 7025 stage (V1, pins 1-2-3: 100 kΩ plate, 1.5 kΩ cathode
bypassed by 25 µF · 25 V) → two-knob treble/bass tone stack (100 kΩ slope,
250 pF treble, 0.1 µF bass, 0.047 µF middle-leg capacitor, 250 kΩ-A treble and
bass pots, 6.8 kΩ fixed bleed resistor) → 1 MΩ-A volume → second 7025 stage
(V1, pins 6-7-8: 100 kΩ plate) → 0.047 µF coupling capacitor and 220 kΩ mixing
resistor into the phase-inverter input node.

**Vibrato channel.** Identical input stage (V2, pins 1-2-3) and two-knob tone
stack (also with the 0.047 µF middle-leg capacitor). The 1 MΩ-A volume pot adds
a 47 pF bright capacitor from its clockwise lug to its wiper. The second stage
(V2, pins 6-7-8) drives a 0.1 µF coupling capacitor and a 220 kΩ mixing resistor
into the mixer node; ahead of the mixing resistor, the 50 kΩ-RA Intensity pot
shunts the Vibrato signal through the optocoupler photoresistor to ground.

**Shared second-stage cathode.** Boxed node **C** ties the Normal and Vibrato
second-stage cathodes (pin 8 of V1 and pin 8 of V2) onto a single 820 Ω
resistor and 25 µF · 25 V bypass capacitor. The schematic page draws that
network under the Normal second stage; the layout page places it beside the
Vibrato bottle with a jumper over from Normal pin 8. Both pages print +1.6 V at
both cathodes.

## Tremolo

One half of the 12AX7 (V3, pins 1-2-3) runs a phase-shift oscillator fed from
node **A** (+410 V) through a 220 kΩ plate load, with a 2.7 kΩ cathode resistor
and 25 µF · 25 V bypass (+250 V plate, +2.2 V cathode). A 0.02 µF / 0.01 µF /
0.01 µF ladder returns from its plate to its grid (pin 2); a 3 MΩ-RA Speed
rheostat in series with 100 kΩ tunes the middle ladder node to ground. The
second half (V3, pins 6-7-8) takes its grid signal (pin 7) from the outer
ladder node between the two 0.01 µF capacitors and drives the optocoupler's
neon lamp, which is fed from node **A** through a 100 kΩ resistor. A 10 MΩ
resistor runs from node **A** straight to the plate (+340 V), across the lamp
and its resistor together. The cathode has 100 kΩ bypassed by 25 µF · 25 V
(+17.0 V). A 2.2 MΩ resistor connects the raw −55 V bias
rail to the vibrato-pedal jack and both 1 MΩ ladder resistors so the oscillator
stays cut off until the footswitch grounds that node.

## Phase inverter and output

The mixer node feeds a 0.001 µF coupling capacitor into the 12AT7 long-tailed
pair (V4: hot/driven half on pins 1-2-3 with the 82 kΩ · 5% plate load;
cold/feedback half on pins 6-7-8 with the 100 kΩ · 5% plate load). The joined
cathodes sit above a 470 Ω bias resistor and a 22 kΩ tail resistor landing on
the negative-feedback node (820 Ω from the speaker hot lead and 47 Ω to
ground), which also anchors the 0.1 µF · 200 V cold-grid capacitor.

Two 0.1 µF capacitors couple the phase-inverter plates to the fixed-bias 6V6GT
pair through 220 kΩ · 5% grid leaks returned to the −35 V bias wiper line and
individual 1.5 kΩ socket-mounted grid stoppers (mounted between pin 5 and
unused pin 1 on the layout). Both pages print +410 V at both 6V6GT plates
(10 V below the output-transformer centre tap) and +405 V at both screens (fed
from node **A** at +410 V through individual 470 Ω · 1 W resistors across
pins 4 and 6 on the layout). Output transformer 125A1A feeds the main speaker
jack (whose shunt contact shorts the secondary to ground when unplugged) and a
parallel external speaker jack.

## Power and bias

Power transformer 125P23B (325-0-325 V; export model lists 125P33A) feeds a
GZ34 rectifier, a **single** 16 µF · 450 V reservoir capacitor ahead of the
standby switch, the standby switch (+420 V to the output-transformer centre
tap), and choke 125C3A to node **A** (+410 V). A 10 kΩ dropper feeds the +340 V
phase-inverter rail, and a 27 kΩ dropper feeds node **B** (+230 V) for all four
7025 plate loads. Each of the four filter stages uses a single 16 µF · 450 V
capacitor. The mains side (marked 117 V AC on the layout) includes an
unswitched convenience AC receptacle, a two-position SPDT ground switch with a
0.047 µF · 600 V chassis capacitor on the cord side of the controls, an AC
switch in one leg, and a 1 A slow-blow fuse in the other. The centre-tapped
6.3 V heater winding also supplies the panel pilot lamp.

A separate bias tap feeds a 470 Ω · 1 W resistor and a bias rectifier diode of
unprinted part number (cathode marked "+" toward the 470 Ω resistor, anode
marked "−" toward the −55 V rail) into a 25 µF · 50 V capacitor with its
positive lead grounded. A 10 kΩ-L bias-adjust pot (drawn with a slotted screw
symbol on both pages) in series with a 10 kΩ resistor to ground delivers −35 V
at its wiper.

## Differences between the schematic and layout pages

Comparing page 1 (schematic) and page 2 (layout) of drawing C-FD shows the same
electrical circuit with these differences:

- **Bass pots (Normal and Vibrato):** the schematic draws each 250 kΩ-A Bass
  pot as a two-terminal variable resistor with no lugs shown; the layout shows
  all three lugs, wires the wiper to the 0.1 µF / Treble CCW node and the CCW
  lug to the 0.047 µF / 6.8 kΩ foot, and leaves the CW lug bare. Our schematic
  follows the layout.
- **+420 V location:** the schematic prints +420 V after the standby switch on
  the lead to the output-transformer centre tap; the layout prints +420 V on
  the rectifier pin-8 lead and board eyelet ahead of the standby switch.
- **Speed pot wiring and label:** the schematic draws a two-terminal variable
  resistor marked "3M-RA"; the layout prints "3.0 M RA" and explicitly straps
  the CCW lug and wiper together onto the 100 kΩ resistor to ground. Our
  schematic follows the layout's lugs.
- **Intensity pot code:** the layout prints "2-35" beneath "50K-RA"; the
  schematic omits "2-35".
- **+88.5 V at the phase-inverter tail junction:** printed clearly on the
  schematic only; the layout prints +180 V on both plates and +90 V on the
  joined cathodes.
- **Shared cathode [C] placement:** the schematic draws the 820 Ω / 25 µF
  network beneath Normal V1B; the layout places it beside Vibrato V2B with a
  jumper from V1B pin 8.
- **Off-board supply parts and chassis details:** the schematic shows the four
  16 µF · 450 V filter capacitors, choke 125C3A, the 10 kΩ and 27 kΩ droppers,
  and the transformer part-number box; the layout omits those off-board parts
  (showing only the +420 V, +410 V, +340 V, and +230 V leads leaving the board,
  without showing how the filter capacitors are housed) and adds wire colours,
  socket pin numbers, and "117 VOLTS AC" at the mains cord.
- **Jack grounds:** the layout explicitly wires the main speaker jack's
  shorting contact to its sleeve and the output-transformer secondary ground
  lead to the external speaker jack's sleeve; the schematic shows no sleeve on
  the external speaker jack, and neither page draws a ground on the vibrato
  pedal jack's shell.

## Unprinted details

Drawing C-FD does not print a production date, nominal wattage, speaker size or
impedance, transformer or choke winding resistances, bias diode type, pilot
lamp type, vibrato-pedal jack connector type, resistor composition, or
non-electrolytic capacitor dielectrics. The parts list uses generic resistor
and capacitor categories rather than assuming period construction not stated on
the sheet.

## Reading against the printed chart

The sheet notes allow ±20% on voltages measured to ground with an electronic
voltmeter. The DC model drives the post-standby supply (+420 V), node **A**
(+410 V), and the bias-pot wiper line (−35 V). Both 6V6GT plates print +410 V,
10 V below the centre tap; because the output transformer's winding resistance
is not printed, the model includes an estimated 138 Ω (both half-primaries
lumped) sized to that 10 V drop, so plate agreement (+410.0 V) is by
construction. Both 6V6GT screens sit at +409.1 V against +405 V (1.0% off).

The lower rails are derived through the factory 10 kΩ and 27 kΩ droppers: the
phase-inverter rail lands at +342.9 V against +340 V (0.9% off) and preamp rail
[B] lands at +250.2 V against +230 V (8.8% off). All four 7025 plates settle
within 4.4% of +170 V (+162.5 V on V1A/V2A, +166.1 V on V1B/V2B).

Five cathode/tail nodes diverge by more than 10% (all still within the sheet's
±20% tolerance):

- **Preamp cathodes (V1A/V2A at +1.32 V vs +1.6 V, 17.8% off; shared [C] at
  +1.38 V vs +1.6 V, 13.8% off):** the printed preamp voltages do not close
  exactly under Ohm's law. Four plates at +170 V off +230 V through 100 kΩ
  loads imply 0.60 mA per triode (2.40 mA total, or a 64.8 V drop across the
  27 kΩ dropper), whereas +1.6 V across two 1.5 kΩ cathodes and one shared
  820 Ω cathode implies 4.08 mA total (matching the printed 110 V drop across
  27 kΩ). The 12AX7 model settles between the two at 0.84–0.88 mA per triode
  (3.44 mA total).
- **Phase-inverter cathodes (+73.7 V vs +90 V, 18.1% off) and tail junction
  (+72.2 V vs +88.5 V, 18.5% off):** drawing C-FD carries over the same
  +180 V / +180 V / +90 V / +88.5 V phase-inverter voltages printed on the
  earlier AA763 drawing even though AB763 changes the plate loads to 82 kΩ /
  100 kΩ and reduces the tail resistor from 27 kΩ to 22 kΩ. Under Ohm's law,
  +180 V from +340 V across 82 kΩ and 100 kΩ gives 3.55 mA total, which drops
  78.3 V across 22 kΩ + 47 Ω rather than 88.5 V (4.01 mA). Our 12AT7 model
  draws 3.27 mA total, putting the hot plate (82 kΩ) at +197.8 V (9.9% off) and
  the cold plate (100 kΩ) at +192.5 V (7.0% off).

The tremolo bottle (V3) is a running oscillator with no static operating point
and is excluded from the DC netlist; its plate loads connect to the driven
+410 V node [A], so omitting it moves no other stage.
