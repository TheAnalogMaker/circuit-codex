# AA763 (Deluxe-style) — Blackface Deluxe-style

The non-reverb blackface Deluxe bridges the brown [6G3](/amps/6g3/) and the
better-known [AB763](/amps/ab763/) Deluxe Reverb. Secondary guides rate the
blackface non-reverb Deluxe at 22 W (the factory drawing prints no power
rating or production date). It uses a fixed-bias 6V6GT pair, a GZ34 rectifier,
a 12AT7 long-tailed-pair phase inverter, and an optocoupler tremolo. Without
spring reverb the tube count is seven: two 7025s (12AX7 equivalents) for the
channels, a 12AX7 for tremolo, a 12AT7 phase inverter, two 6V6GTs, and a GZ34
rectifier.

## Signal path

**Normal channel.** Two switched 1/4 in inputs (jack 1's contact grounds its
tip, jack 2's contact ties to jack 1's tip, 68 kΩ stoppers, 1 MΩ leak at
jack 1's tip) → first 7025 stage (pins 1-2-3: 100 kΩ plate, 1.5 kΩ cathode
bypassed by 25 µF · 25 V) → two-knob treble/bass tone stack (100 kΩ slope,
250 pF treble, 0.1 µF bass, 0.033 µF middle-leg capacitor, 250 kΩ-A treble and
bass pots, 6.8 kΩ fixed bleed resistor) → 1 MΩ-A volume → second 7025 stage
(pins 6-7-8: 100 kΩ plate) → 0.047 µF coupling capacitor and 220 kΩ mixing
resistor into the phase inverter.

**Vibrato channel.** Identical input stage (V2, pins 1-2-3) and two-knob tone
stack (again with a 0.033 µF middle-leg capacitor, narrower than the 0.047 µF
on the AB763 Deluxe Reverb). The 1 MΩ-A volume pot adds a 47 pF bright
capacitor from its CW lug to its wiper. The second stage (pins 6-7-8) feeds a
0.1 µF coupling capacitor and a 220 kΩ mixing resistor into the mixer node;
ahead of the mixing resistor, the 50 kΩ-RA Intensity pot shunts the signal
through the optocoupler photoresistor to ground.

**Shared second-stage cathode.** Boxed node **C** ties the Normal and Vibrato
second-stage cathodes (pin 8 of V1 and pin 8 of V2) across one 820 Ω resistor
and one 25 µF · 25 V bypass capacitor. The factory schematic draws that network
beneath the Normal second stage; the layout mounts it beside the Vibrato bottle
with a jumper from the Normal bottle's pin 8. Both ends print +1.6 V.

## Tremolo

One half of the 12AX7 (V3, pins 1-2-3) runs a phase-shift oscillator fed from
node **A** (+410 V) through a 220 kΩ plate load, with a 2.7 kΩ cathode resistor
and 25 µF · 25 V bypass. A 0.02 µF / 0.01 µF / 0.01 µF ladder feeds back from
its plate to its grid; a 3 MΩ-RA Speed rheostat in series with 100 kΩ tunes the
middle ladder node to ground. The second half (pins 6-7-8) has its grid
strapped directly to the oscillator grid (pins 2 and 7 tied together at the
socket on the layout, horizontal tie across both grids on the schematic) and
drives the optocoupler's neon lamp from node **A** through a 10 MΩ bleed
resistor and a 100 kΩ lamp series resistor, over a 56 kΩ cathode resistor
bypassed by 25 µF · 25 V. A 2.2 MΩ resistor feeds the raw −55 V bias rail to
the vibrato-pedal jack and both 1 MΩ ladder resistors so the oscillator stays
cut off until the footswitch grounds that node.

## Phase inverter and output

The mixer node feeds a 0.001 µF coupling capacitor into the 12AT7 long-tailed
pair (V4: hot input half on pins 1-2-3, cold feedback half on pins 6-7-8).
Unlike the AB763 Deluxe Reverb's 82 kΩ / 100 kΩ plate loads and 22 kΩ tail, the
AA763 non-reverb Deluxe uses **matched 100 kΩ · 5% plate loads** and a **27 kΩ
tail resistor** below the 470 Ω cathode resistor. The tail foot joins the
0.1 µF · 200 V cold-grid capacitor, the 820 Ω negative-feedback resistor from
the speaker hot lead, and the 47 Ω resistor to ground.

Two 0.1 µF capacitors drive the fixed-biased 6V6GT pair through 220 kΩ · 5%
grid leaks returned to the −35 V bias line, with **no socket grid stoppers**.
Both pages print +410 V at both 6V6GT plates, 10 V below the output
transformer's centre tap, and +405 V at both screens (fed
from node **A** at +410 V through individual 470 Ω · 1 W resistors, mounted
across pins 4 and 6 on the layout). Output transformer 125A1A feeds the main
speaker jack (whose shunt contact shorts the secondary to ground when
unplugged) and a parallel external speaker jack.

## Power and bias

Power transformer 125P23B (325-0-325 V; export model lists 125P33A) feeds a
GZ34 rectifier, a **single** 16 µF · 450 V reservoir capacitor, the standby
switch (+420 V to the output transformer centre tap), and choke 125C3A to node
**A** (+410 V). A 10 kΩ dropper feeds the +340 V phase-inverter rail; a 27 kΩ
dropper feeds node **B** (+230 V), which supplies all four 7025 channel plate
loads. Each of the four filter stages carries one 16 µF · 450 V capacitor. The
mains side (marked 117 V AC on the layout) uses an unswitched rear AC
receptacle, a two-position SPDT ground switch with a 0.047 µF · 600 V capacitor
to chassis on the cord side of the controls, an AC switch in one leg, and a
1 A slow-blow fuse in the other. The 6.3 V heater winding (centre tap grounded)
also powers the panel pilot light.

A separate bias tap feeds a 470 Ω · 1 W resistor and a diode of unprinted
type (cathode toward the 470 Ω resistor, anode toward the −55 V rail — the drawing
marks the rectifier's cathode "+" and anode "−") into a 25 µF · 50 V capacitor
with its positive end grounded. A 10 kΩ-L bias-adjust pot (marked on
both pages with a slotted disc, apparently a screwdriver slot) in series with a 10 kΩ resistor to ground sets the
−35 V bias line at its wiper.

## Differences between the schematic and layout pages

Comparing page 1 (schematic) and page 2 (layout) of drawing I-FC shows the
same electrical circuit with these documented differences:

- **Bass pots (Normal and Vibrato):** the schematic draws each 250 kΩ-A Bass
  pot as a two-terminal variable resistor and shows no lugs; the layout leaves
  the CW lug bare, wires the wiper to the 0.1 µF / Treble CCW node, and wires
  the CCW lug to the 0.033 µF / 6.8 kΩ foot. This sheet follows the layout.
- **+420 V:** the schematic letters it after the standby switch, at the
  output-transformer centre tap; the layout letters it at the rectifier's board
  terminal, ahead of the switch.
- **Speed pot wiring and label:** the schematic draws a two-terminal variable
  resistor labelled "3M-RA"; the layout prints "3.0M RA" and explicitly straps
  the CCW lug and wiper together onto the 100 kΩ resistor to ground.
- **Intensity pot code:** the layout prints "2-35" beneath "50K-RA"; the
  schematic omits "2-35".
- **+88.5 V at the phase-inverter tail junction:** printed on the schematic
  only; the layout prints +180 V on the plates and +90 V on the cathodes.
- **Shared cathode [C] placement:** the schematic draws the 820 Ω / 25 µF
  network under the Normal second stage, while the layout places it beside the
  Vibrato bottle and jumpers pin 8 over from Normal.
- **Filter capacitors, transformer numbers, and chassis details:** the schematic draws
  the four 16 µF · 450 V filter capacitors, choke 125C3A, the 10 kΩ and 27 kΩ
  droppers, and the transformer part-number table; the layout omits
  all of these and shows the four B+ leads (+420 V, +410 V, +340 V, +230 V)
  running into chassis holes, wire colours, socket pin numbers
  (including 6V6GT pin 1 tied to pin 8 and pin 6 used as a screen-resistor tie
  point), and "117 VOLTS AC" at the mains cord.
- **Jack grounds:** the layout explicitly shows the main speaker jack's
  shorting lug tied to sleeve, the output-transformer secondary ground wire on
  the external speaker jack's sleeve, and a round Vibrato pedal socket whose
  type is not printed. Neither page draws a ground on the pedal socket's shell;
  the schematic shows no sleeve on the external speaker jack.

## Reading against the printed chart

The factory notice gives ±20% for voltages read to ground with an electronic
voltmeter. The DC model drives the supply after standby (+420 V), node **A**
(+410 V) and the fixed-bias wiper line (−35 V). The plates' +410 V follows from
138 Ω of output-transformer winding resistance, both halves taken together: the
drawing prints no such figure, and ours is sized to the printed 10 V drop, so
that agreement is by construction. The model derives both lower rails through the drawn
10 kΩ and 27 kΩ droppers: the phase-inverter rail lands at +345.4 V against
+340 V (1.6% off) and preamp rail [B] lands at +252.0 V against +230 V
(9.6% off). Both 6V6GT screens sit at +409.1 V against +405 V (1.0% off), and
every preamp plate lands between +163.8 V and +167.4 V against +170 V (within
3.6%). The input cathodes read +1.32 V against +1.6 V (17.3% off), and shared
cathode [C] reads +1.39 V against +1.6 V (13.2% off). The phase-inverter plates
sit at +195.2 V against +180 V (8.5% off), with joined cathodes at +82.6 V
against +90 V and the tail junction at +81.2 V against +88.5 V (both 8.2% off).

The tremolo bottle (V3) is a running oscillator with no static operating point
and is excluded from the DC solution; its plate loads sit on the driven +410 V
node, so leaving it out moves no other stage.
