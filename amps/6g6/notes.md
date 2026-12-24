# 6G6 — Blonde Bassman-style

The first piggyback Bassman (drawing code `B-FA`, marked `P/B`): secondary
sources place it from late 1960 to early 1961 as a 50 W separate head and
cabinet that broke completely with the earlier tweed combo. Fender kept the
GZ34 rectifier tube here, then replaced it with solid-state rectification on
the [6G6-A](/amps/6g6a/) and revised the channel layout further on the
[6G6-B](/amps/6g6b/).

## Circuit walkthrough

**Bass channel**: two switched input jacks (68 kΩ stoppers from each tip, 1 MΩ
input leak at jack 1's tip; with nothing plugged in, jack 2's contact rests on
jack 1's tip and jack 1's on ground) feed **V1A** (7025, pins 1-2-3, 220 kΩ
plate off the +250 V lane, 2.7 kΩ cathode bypassed by 25 µF · 25 V, printed
+140 V / +1.3 V). **V1B** (pins 6-7-8) is a direct-coupled cathode follower:
its plate connects straight to +250 V and its 100 kΩ cathode load drives the
Bass tone network (printed +140 V). In that network, 100 pF feeds the top of
the 250 kΩ-A Volume control, with a 56 kΩ resistor dropping from that Volume
top to the wiper of the 25 kΩ-L Bass rheostat; a 1 MΩ resistor from V1B's
cathode feeds two 0.25 µF capacitors to the Bass rheostat's wiper and foot,
over an 820 Ω resistor to ground. The Bass pot's third lug is bare on the
layout page.

The Volume wiper feeds **V2A** (pins 1-2-3, 100 kΩ plate, 1.5 kΩ cathode
bypassed by 25 µF · 25 V, printed +160 V / +1.3 V), coupled through 0.05 µF
and a 1 MΩ grid leak into **V2B** (pins 6-7-8, 100 kΩ plate, 1.5 kΩ unbypassed
cathode, printed +160 V / +1.3 V). A 1 MΩ resistor bridges V2A's plate
directly to V2B's plate for local negative feedback. After V2B, a 0.1 µF
capacitor feeds a 100 kΩ-L Treble control over a 0.02 µF ground capacitor; its
wiper feeds a 470 kΩ mixing resistor into the phase-inverter grid.

**Normal channel**: the same two-jack input network feeds **V3A** (7025, pins
1-2-3, 100 kΩ plate off node A at +375 V, 1.5 kΩ cathode bypassed by
25 µF · 25 V, printed +240 V / +1.8 V). Its tone network is a two-knob ladder
on a tapped Treble control: 100 kΩ slope resistor, 250 pF treble capacitor
into a 350 kΩ Treble pot with a 70 kΩ tap (no taper printed), 0.1 µF from the
slope foot to that tap, 0.02 µF from the slope foot to the 250 kΩ-A Bass
rheostat's foot (over a 6.8 kΩ resistor to ground; wiper on the 70 kΩ tap,
third lug bare on the layout page), and 0.005 µF bleeding the Treble cold lug
to ground. The Treble wiper feeds a 1 MΩ-A Volume pot into **V3B** (pins
6-7-8, 220 kΩ plate off node A, 2.7 kΩ cathode bypassed by a 0.1 µF
capacitor, printed +220 V / +2.0 V). A 0.05 µF capacitor couples V3B into its
470 kΩ mixing resistor.

**Phase inverter and output**: both 470 kΩ mixing resistors meet straight at
**V4A**'s grid with no separate mixing capacitor. V4 (7025; V4A pins 1-2-3,
V4B pins 6-7-8) is a long-tailed pair with 82 kΩ · 5% (hot) and 100 kΩ · 5%
(cold) plate loads off the +425 V lane (printed +305 V / +300 V), a 47 pF
inter-plate capacitor, 1 MΩ grid leaks returning to the tail junction, an
820 Ω shared-cathode resistor (printed +33 V at the cathodes), a 6.8 kΩ tail
resistor, and a 4.7 kΩ feedback foot. The 100 kΩ negative feedback resistor
returns from the speaker hot lead to that foot, bridged by a 25 kΩ-L Presence
rheostat (wiper strapped to the capacitor end on the layout page) in series with
0.1 µF · 200 V. Two 0.05 µF capacitors couple the inverter through 220 kΩ · 5%
grid leaks (from the −56 V fixed-bias line) into a pair of **5881** output
tubes with 470 Ω · 1 W screen resistors off node B (+450 V) and grounded
cathodes. Both 5881 plates print +450 V on both pages. The main speaker jack's
switch contact shorts the output secondary to ground with nothing plugged in;
the extension speaker jack sits in parallel with it.

**Power supply, mains, and bias**: in the mains side, the AC power switch sits
in one lead and the 3 A fuse in the other; a two-position SPDT ground switch
takes a 0.05 µF · 600 V capacitor from chassis to either lead on the cord side
of both switch and fuse. The `125P5A` power transformer drives a **GZ34**
full-wave rectifier into two separate parallel 20 µF · 600 V reservoir
capacitors ahead of the standby switch. Past the standby switch, the +450 V
line feeds the `125A5A` output transformer centre tap and the `125C1A` choke.
Post-choke node B (printed +450 V at the screen feed) feeds two dropper paths:
4.7 kΩ · 1 W to +425 V (phase inverter) and then 27 kΩ · 1 W to node A
(+375 V), plus 56 kΩ · 1 W straight from node B to +250 V (Bass V1). A single
bias rectifier diode tapped off the upper HV winding leg feeds two
8 µF · 150 V capacitors (explicitly marked `+` to ground on both pages)
separated by 10 kΩ, with a 56 kΩ bleeder to ground, giving −56 V on the bias
line (neither page prints a voltage at the 5881 grid pins). The 6.3 V heater
winding carries a grounded centre tap and feeds the pilot light and tube
heaters.

## What the drawing leaves open

Neither page of `B-FA` prints a date, an output power, a speaker size or
impedance, the choke or output-transformer DC resistance, the bias diode's
semiconductor type, or a taper letter for the 350 kΩ tapped Treble pot. The
late-1960 to early-1961 dates and 50 W piggyback rating come from the
secondary source listed below.

## Factory drawing notes and page 1 vs. page 2 differences

- **V2 rail assignment (disputed chart nodes)**: both pages of `B-FA`
  literally mark V2A and V2B's 100 kΩ plate loads with boxed `A` (+375 V)
  alongside V3A and V3B, leaving only V1A and V1B on the +250 V lane.
  Simulated strictly as drawn, the 27 kΩ dropper carries too much current and
  the 56 kΩ dropper too little, so both rails collapse near 315 V. Moving
  V2A/V2B onto the +250 V lane (the lane the later [6G6-A](/amps/6g6a/) and
  [6G6-B](/amps/6g6b/) use for the Bass channel's second tube) brings node A
  to 374.2 V, the +250 V lane
  to 247.8 V, and every tube plate and cathode within 6% of its printed
  figure. The schematic and netlist follow `B-FA` literally and mark those
  nine affected nodes as disputed.
- **Unclear scan legends**: all six 20 µF filter capacitors visually read
  `"20-600 P."` on page 1 (interpreted as 20 µF · 600 V); the vertical
  pre-choke voltage beside TR2 on page 1 (and the leftmost eyelet on page 2)
  has a filled middle digit and is unclear, whereas both 5881 plates and the
  post-choke screen line clearly print +450 V on both pages; the last
  digit of V3A's cathode voltage is partly filled on both pages. It is read as
  +1.8 V: the printed +375 V and +240 V put about 1.35 mA through the 100 kΩ
  load, or 2.0 V across the 1.5 kΩ cathode resistor.
- **Bias diode polarity**: both pages mark `+` on the transformer side, where
  the bar is, and `−` on the bias side. The schematic here is drawn the same
  way (cathode to the transformer tap, anode to the bias supply).
- **Layout-only details on page 2**: page 2 fixes all four 7025 socket pin
  assignments (`V1..V4` section A on pins 1-2-3, section B on pins 6-7-8),
  shows both Bass pots (`VR1` and `VR4`) wired as two-lug rheostats with the
  right-hand lug (as drawn) bare and the Presence pot (`VR7`) with its wiper
  strapped to the left-hand lug, mounts V1A's 220 kΩ load across pins 1 and 6, ties 5881 pins 1 and 8 to
  ground and uses pin 6 as the screen-resistor tie point, prints `250 MMF.`
  (vs. `.00025` on page 1), draws the `PILOT LIGHT` across the green heater
  leads and both `SPKR.` and `EXT. SPKR.` jacks. It does not show the six
  20 µF filter capacitors or the three 1 W droppers, only the coloured leads
  that go to them through the chassis; those values come from page 1 alone.

## Differences from 6G6-A and 6G6-B

- **Rectifier and transformers**: GZ34 tube rectifier, `125P5A` power
  transformer and `125A5A` output transformer (vs. solid-state six-diode
  rectifier, `125P7A` and `125A13A` on [6G6-A](/amps/6g6a/) and
  [6G6-B](/amps/6g6b/)).
- **Bass channel**: 100 pF + 56 kΩ tone branch (vs. 100 pF + 27 kΩ / 27 kΩ on
  6G6-A and 250 pF + 47 kΩ / 10 kΩ on 6G6-B), 250 kΩ-A Volume (vs. 250 kΩ-L on
  6G6-A/B), 1 MΩ plate-to-plate feedback across V2 (dropped on 6G6-A/B), and a
  100 kΩ-L Treble control after V2B (kept on 6G6-A, moved between stages on
  6G6-B).
- **Normal channel**: 0.02 µF mid cap and 0.1 µF cathode bypass on V3B
  (vs. 0.05 µF mid cap and 25 µF electrolytic on 6G6-A and 6G6-B).
- **Phase inverter and feedback**: 47 pF inter-plate cap and 100 kΩ feedback
  resistor (vs. 100 pF and 56 kΩ on 6G6-A and 6G6-B); 0.05 µF output couplers
  (shared with 6G6-A; raised to 0.1 µF on 6G6-B).
- **Bias supply**: single diode, 10 kΩ, two 8 µF · 150 V caps and 56 kΩ
  bleeder for −56 V (shared in topology with 6G6-A's −58 V supply; replaced by
  1 kΩ, 27 kΩ and a 25/50 µF can for −54 V on 6G6-B).
