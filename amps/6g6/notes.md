# 6G6 — Blonde Bassman-style

The first piggyback Bassman (late 1960 to early 1961): a 50 W separate head
and cabinet that broke completely with the tweed 4×10 combo. Fender kept the
GZ34 rectifier tube from the tweed era here, then replaced it with solid-state
rectification on the 6G6-A (early 1961) and revised the channel layout further
on the [6G6-B](/amps/6g6b/) (1963).

## Circuit walkthrough

**Bass channel**: two inputs (68 kΩ stoppers, 1 MΩ input leak at jack 1) feed
**V1A** (7025, 220 kΩ plate off the +250 V lane, 2.7 kΩ cathode bypassed by
25 µF · 25 V, printed +140 V / +1.3 V). **V1B** is a direct-coupled cathode
follower: its plate connects straight to +250 V and its 100 kΩ cathode load
drives the Bass tone network (printed +140 V). That network puts 100 pF in
series with a 56 kΩ resistor to the top of the 25 kΩ-L Bass rheostat, a 1 MΩ
resistor down to two 0.25 µF capacitors feeding the Bass pot's ends, and an
820 Ω foot to ground, ahead of a 250 kΩ-A Volume control.

The Volume wiper feeds **V2A** (100 kΩ plate, 1.5 kΩ cathode bypassed by
25 µF · 25 V, printed +160 V / +1.3 V), coupled through 0.05 µF and a 1 MΩ
grid leak into **V2B** (100 kΩ plate, 1.5 kΩ unbypassed cathode, printed
+160 V / +1.3 V). A 1 MΩ resistor bridges V2A's plate directly to V2B's plate
for local negative feedback. After V2B, a 0.1 µF capacitor feeds a 100 kΩ-L
Treble control over a 0.02 µF ground cap; its wiper feeds a 470 kΩ mixing
resistor into the phase inverter grid.

**Normal channel**: two inputs feed **V3A** (7025, 100 kΩ plate off node A at
+375 V, 1.5 kΩ cathode bypassed by 25 µF · 25 V, printed +240 V / +1.8 V).
Its tone network is a two-knob ladder on a tapped Treble control: 100 kΩ slope
resistor, 250 pF treble capacitor into a 350 kΩ Treble pot with a 70 kΩ tap,
0.1 µF from the slope foot to that tap, 0.02 µF from the slope foot to the
250 kΩ-A Bass rheostat's foot (over a 6.8 kΩ resistor to ground), and
0.005 µF bleeding the Treble cold lug to ground. The Treble wiper feeds a
1 MΩ-A Volume pot into **V3B** (220 kΩ plate off node A, 2.7 kΩ cathode
bypassed by a 0.1 µF film capacitor, printed +220 V / +2.0 V). A 0.05 µF
capacitor couples V3B into its 470 kΩ mixing resistor.

**Phase inverter and output**: both 470 kΩ mixing resistors meet straight at
**V4A**'s grid with no separate mixing capacitor. V4 (7025) is a long-tailed
pair with 82 kΩ · 5% (hot) and 100 kΩ · 5% (cold) plate loads off the +425 V
lane (printed +305 V / +300 V), a 47 pF inter-plate capacitor, 1 MΩ grid leaks
returning to the tail junction, an 820 Ω shared-cathode resistor (printed
+33 V at the cathodes), a 6.8 kΩ tail resistor, and a 4.7 kΩ feedback foot.
The 100 kΩ negative feedback resistor returns from the speaker tip to that
foot, bridged by a 25 kΩ-L Presence rheostat in series with 0.1 µF · 200 V.
0.05 µF capacitors couple the inverter through 220 kΩ · 5% grid leaks (at
−56 V fixed bias) into a pair of **5881** output tubes with 470 Ω · 1 W screen
resistors off node B (+450 V) and grounded cathodes.

**Power supply and bias**: the 125P5A power transformer drives a **GZ34**
full-wave rectifier into two parallel 20 µF · 600 V reservoir capacitors ahead
of the standby switch. Past the standby switch, the +450 V line feeds the
125A5A output transformer centre tap and the 125C1A choke. Post-choke node B
(printed +450 V at the screens) feeds two dropper paths: 4.7 kΩ · 1 W to
+425 V (phase inverter) and then 27 kΩ · 1 W to node A (+375 V), plus
56 kΩ · 1 W straight from node B to +250 V (Bass V1). A single diode tapped
off the upper HV winding leg feeds two 8 µF · 150 V capacitors (positive to
ground) separated by 10 kΩ, with a 56 kΩ bleeder to ground, giving −56 V.
Both factory pages draw the diode polarity mark `+` on the transformer side and
`−` on the bias side while orienting the triangle opposite modern diode
convention; the schematic here draws the electrical orientation (cathode to the
transformer tap, anode to −56 V).

## Factory drawing notes and discrepancies

- **V2 rail assignment (disputed chart nodes)**: both pages of the B-FA
  drawing literally mark V2A and V2B's 100 kΩ plate loads with boxed `A`
  (+375 V) alongside V3A and V3B, leaving only V1A and V1B on the +250 V lane.
  Simulated strictly as drawn, the 27 kΩ dropper carries too much current and
  the 56 kΩ dropper too little, so both rails collapse near 315 V. Moving
  V2A/V2B onto the +250 V lane (as the later [6G6-B](/amps/6g6b/) drawing
  explicitly does) brings node A to 374.2 V, the +250 V lane to 247.8 V, and
  every tube plate and cathode within 6% of its printed figure. The schematic
  and netlist follow B-FA literally and mark those nine affected nodes as
  disputed.
- **V3A cathode voltage**: page 2 prints `+1.8 V`, consistent with V3A's plate
  drop across 100 kΩ (roughly 1.9 V simulated); the digit on page 1 is
  slightly filled by scanning and is easy to mistake for `+1.3 V`.
- **Pre-choke label and capacitor suffix**: the vertical voltage label beside
  TR2 on page 1 is partially filled and read as `+450 V`; the five 20 µF
  filter capacitors resemble `20-600 P.` at low scan resolution and are read as
  20 µF · 600 V.

## Differences from 6G6-B

- **Rectifier and transformers**: GZ34 tube rectifier, 125P5A power
  transformer and 125A5A output transformer (vs solid-state bridge, 125P7A and
  125A13A on 6G6-B).
- **Bias supply**: single diode, 10 kΩ, two 8 µF · 150 V caps and 56 kΩ
  bleeder for −56 V (vs 1 kΩ, 27 kΩ and a 25/50 µF can for −54 V).
- **Bass channel**: 100 pF + 56 kΩ tone branch (no 10 kΩ resistor), 250 kΩ-A
  Volume, 1 MΩ plate-to-plate feedback across V2, no 0.002 µF plate snubber,
  and a 100 kΩ-L Treble control placed after V2B rather than a 250 kΩ-A pot
  between the two stages.
- **Normal channel**: 0.02 µF mid cap (vs 0.05 µF) and 0.1 µF film cathode
  bypass on V3B (vs 25 µF electrolytic).
- **Mixer, phase inverter and output**: no 500 pF mixing cap, 47 pF
  inter-plate cap (vs 100 pF), 100 kΩ feedback resistor (vs 56 kΩ · 1 W), and
  0.05 µF output coupling caps (vs 0.1 µF).
