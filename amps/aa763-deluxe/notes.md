# AA763 (Deluxe-style) — Blackface Deluxe-style

The non-reverb blackface Deluxe bridges the brown [6G3](/amps/6g3/) and the
better-known [AB763](/amps/ab763/) Deluxe Reverb. It is a 22-watt, fixed-bias
6V6GT combo with a GZ34 rectifier, a 12AT7 long-tailed-pair phase inverter,
and an optocoupler tremolo. Omitting reverb drops two tubes, leaving seven:
two 7025s (12AX7 equivalents) for the channels, a 12AX7 for tremolo, a 12AT7
phase inverter, two 6V6GTs, and a GZ34 rectifier.

## Signal path

**Normal channel.** Two inputs (68 kΩ stoppers, 1 MΩ leak at jack 1's tip) →
first 12AX7 stage (100 kΩ plate, 1.5 kΩ cathode bypassed by 25 µF · 25 V) →
two-knob treble/bass tone stack (100 kΩ slope, 250 pF treble, 0.1 µF bass,
0.033 µF middle-leg capacitor, 250 kΩ-A treble and bass pots, 6.8 kΩ fixed
bleed resistor) → 1 MΩ-A volume → second 12AX7 stage (100 kΩ plate) → 0.047 µF
coupling capacitor and 220 kΩ mixing resistor into the phase inverter.

**Vibrato channel.** Identical input stage and two-knob tone stack (again with
a 0.033 µF middle-leg capacitor, narrower than the 0.047 µF on the Deluxe
Reverb). The 1 MΩ-A volume pot adds a 47 pF bright capacitor from its top lug
to its wiper. The second stage feeds a 0.1 µF coupling capacitor and a 220 kΩ
mixing resistor straight into the mixer node, where the optocoupler tremolo
shunts the signal toward ground through the 50 kΩ-RA Intensity control.

**Shared second-stage cathode.** Boxed node **C** ties the Normal and Vibrato
second-stage cathodes together across one 820 Ω resistor and one 25 µF · 25 V
bypass capacitor. The factory schematic draws that network beneath the Normal
second stage; the layout mounts it beside the Vibrato bottle with a jumper from
the Normal bottle's pin 8. Both ends print +1.6 V.

## Tremolo

One half of the 12AX7 runs a phase-shift oscillator fed from node **A**
(+410 V) through a 220 kΩ plate load, with a 2.7 kΩ cathode resistor and 25 µF
bypass. A 0.02 µF / 0.01 µF / 0.01 µF ladder feeds back to its grid; a 3 MΩ-RA
Speed rheostat in series with 100 kΩ tunes the middle node to ground. The
second half drives the optocoupler's neon lamp from node **A** through a 10 MΩ
feed and a 100 kΩ lamp series resistor, over a 56 kΩ cathode resistor bypassed
by 25 µF. A 2.2 MΩ resistor connects the footswitch jack to the raw −55 V bias
rail so grounding the jack stops oscillation.

## Phase inverter and output

The mixer node feeds a 0.001 µF coupling capacitor into the 12AT7 long-tailed
pair. Unlike the AB763 Deluxe Reverb's 82 kΩ / 100 kΩ plate loads and 22 kΩ
tail, the AA763 non-reverb Deluxe uses **matched 100 kΩ 5% plate loads** and a
**27 kΩ tail resistor** below the 470 Ω cathode resistor. The tail foot joins
the 0.1 µF · 200 V cold-grid capacitor, the 820 Ω negative-feedback resistor
from the speaker jack, and the 47 Ω resistor to ground.

Two 0.1 µF capacitors drive the fixed-biased 6V6GT pair through 220 kΩ 5% grid
leaks returned to the −35 V wiper, with **no socket grid stoppers**. Each
screen runs from node **A** (+410 V) through a 470 Ω · 1 W resistor. Output
transformer 125A1A feeds the main and external speaker jacks.

## Power and bias

Power transformer 125P23B (325-0-325 V; export model lists 125P33A) feeds a
GZ34 rectifier, a 16 µF · 450 V reservoir capacitor, the standby switch (+420 V
to the output transformer centre tap), and choke 125C3A to node **A** (+410 V).
A 10 kΩ dropper feeds the +340 V phase-inverter rail; a 27 kΩ dropper feeds
node **B** (+230 V), which supplies all four 12AX7 channel plate loads. Each
filter stage carries a single 16 µF · 450 V capacitor. The mains side uses a
1 A slow-blow fuse, an AC switch, an accessory outlet, and a 0.047 µF · 600 V
capacitor on the ground switch.

A separate bias tap feeds a 470 Ω · 1 W resistor and a silicon diode (cathode
toward the 470 Ω resistor, anode toward the −55 V line — the vintage drawing
marks the rectifier's cathode "+" and anode "−") into a single 25 µF · 50 V
capacitor with its positive end grounded. A 10 kΩ-L pot in series with a 10 kΩ
resistor to ground sets the −35 V bias rail at its wiper.

## Differences between the schematic and layout pages

Both pages of drawing I-FC agree on every component value and wiring
connection, with two minor annotation differences:

- **+88.5 V at the phase-inverter tail junction** appears on the schematic page
  only; the layout prints +180 V on the plates and +90 V on the cathodes.
- **50 kΩ-RA Intensity pot code "2-35"** appears on the layout page only; the
  schematic prints "50K-RA" without the part code.
- **Shared cathode placement:** the schematic draws the 820 Ω / 25 µF network
  under the Normal second stage, while the layout places it near the Vibrato
  bottle and jumpers pin 8 over from Normal.

## Reading against the printed chart

The factory notice gives ±20% for tube-pin voltages read to ground with an
electronic voltmeter. The simulated DC solution models both power-supply
droppers directly from +410 V rather than holding the lower rails at printed
figures, so both +340 V and +230 V are checked against the chart: the
phase-inverter rail lands at +345.4 V against +340 V (1.6% off) and preamp
rail [B] lands at +252.0 V against +230 V (9.6% off). The 6V6GT screens sit at
+409.1 V against +405 V (1.0% off), and every preamp plate lands between
+163.8 V and +167.4 V against +170 V (within 3.6%). The input cathodes read
+1.32 V against +1.6 V (17.3% off), and shared cathode [C] reads +1.39 V
against +1.6 V (13.2% off). The phase-inverter plates sit at +195.2 V against
+180 V (8.5% off), with joined cathodes at +82.6 V against +90 V and the tail
junction at +81.2 V against +88.5 V (both 8.2% off).

The tremolo bottle (V3) is a running oscillator with no static operating point
and is excluded from the DC solution; its plate loads sit on the driven +410 V
node, so leaving it out moves no other stage.
