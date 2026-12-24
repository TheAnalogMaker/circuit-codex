The 6G13-A is a 40 W brown-panel 1×15-inch combo powered by two 5881 output
tubes in fixed bias, with two channels sharing a harmonic vibrato circuit and
a long-tailed-pair phase inverter. Each channel occupies its own 7025 bottle
(V1 for Normal, V2 for Vibrato — first stage on pins 1–3, second stage on
pins 6–8) with the same tapped-treble tone network (350 kΩ Treble with a
70 kΩ tap, 0.003 µF cold-lug bleed, 0.1 µF to the tap, 0.02 µF to the 6.8 kΩ
Bass foot and a 250 kΩ-A Bass rheostat whose clockwise lug is left bare on
the layout) feeding a 1 MΩ-A Volume control with no bright capacitor. Both
second stages share a single 820 Ω / 25 µF cathode pair (marked [D] on K-FJ)
linked across pin 8 of V1 and V2.

### Harmonic vibrato

The Vibrato channel's second stage (V2B) uses a 100 kΩ plate load decoupled
through a 10 kΩ resistor to rail B (+300 V), with a 0.003 µF capacitor
bridging both resistors straight from the plate to rail B. Its output couples
through 0.05 µF into a band-splitting network: a 250 pF high-pass coupler to
V5A's grid (pins 6–8), and a 220 kΩ resistor with 0.01 µF to ground feeding
V5B's grid (pins 1–3) through 0.005 µF. The two sections of V5 share a
4.7 kΩ / 4 µF cathode pair and recombine through 470 kΩ resistors into the
phase inverter.

A 12AX7 phase-shift oscillator (V3A, pins 1–3) drives a direct-coupled
cathode follower (V3B, pins 6–8) that feeds the 10 MΩ-RA Intensity control
through 2.2 MΩ and 0.02 µF. On the layout, Intensity grounds its
counter-clockwise lug and takes the oscillator signal on its clockwise lug,
while Speed (4 MΩ-RA) ties its wiper and counter-clockwise lug to the 100 kΩ
ground resistor and connects its clockwise lug to the phase-shift ladder.
A single 12AX7 triode (V4B, pins 6–8) works as a cathodyne phase splitter to
drive V5A and V5B in opposite phase, returning its 56 kΩ plate load to rail C
(+370 V) on both factory pages; V4A (pins 1–3) is unused on both pages. The
Normal channel bypasses the harmonic vibrato and feeds the mixing node
through 0.05 µF and 220 kΩ.

### Power supply and phase inverter

On the mains side, the AC power switch sits in one mains lead and the 3 A
fuse sits in the other; a two-position SPDT ground switch connects the
0.05 µF · 600 V chassis capacitor to either mains lead on the cord side of
both. The power transformer (67233) feeds a six-diode silicon full-wave
rectifier (three diodes per leg, with no snubber capacitors) into two
parallel 20 µF · 600 V reservoir capacitors ahead of the standby switch.
After the standby switch, the +450 V node feeds the output transformer centre
tap and a 125C1A filter choke. Post-choke rail A (+447 V on the schematic,
+448 V on the layout) feeds both 5881 screen stoppers (470 Ω · 1 W) and
splits into two dropper chains: 4.7 kΩ · 1 W to +415 V (phase inverter) and
27 kΩ · 1 W to rail B (+300 V, both channels); and 27 kΩ · 1 W to rail C
(+370 V, V5 mixer pair and V4B cathodyne) and 27 kΩ · 1 W to +350 V (V3
oscillator and cathode follower).

A single silicon diode off the bias tap feeds the −55 V fixed-bias supply
through a 15 kΩ series resistor, two 8 µF · 150 V filter capacitors (positive
leads to ground) and a 56 kΩ bleeder resistor. The output transformer table
lists two variants: 45550 (16 Ω) and 45548 (8 Ω).

The long-tailed-pair phase inverter (V6, 82 kΩ on pins 1–3 and 100 kΩ · 5% on
pins 6–8, 47 pF snubber, 0.1 µF output couplers) takes 100 kΩ negative
feedback from the speaker secondary into a 4.7 kΩ tail foot resistor
paralleled by a 25 kΩ-L Presence rheostat (clockwise lug to the feedback
node, wiper and counter-clockwise lug tied to the 0.1 µF · 200 V capacitor to
ground).

### Differences between the two factory pages

The schematic (page 1) and the layout (page 2) of drawing K-FJ agree on
almost every part value and connection, including V4B's 56 kΩ plate load on
rail C (+370 V, carried by the blue "+370 V." wire from the filter-pack
grommet on page 2). The real differences between the two pages are:

- **Post-choke screen supply rail [A].** Page 1 prints +447 V along the wire
  above choke TR2 feeding the 470 Ω · 1 W screen stoppers. Page 2 prints
  +448 V at the board eyelet and on the jumper joining pin 6 of both 5881
  sockets. Neither page prints a voltage at pin 4 (the screen grid itself).
- **V3B series resistor (RTOF).** On page 1, ink fill makes the first digit
  of the resistor beside the 0.02 µF capacitor leading to Intensity unclear
  (it can look like 8.2 MΩ or 2.2 MΩ). Page 2 prints 2.2 MΩ clearly.
- **External speaker jack and pilot lamp.** Page 1 draws only the main
  shorting speaker jack (SPKR.) and mentions the pilot light in text only.
  Page 2 draws a parallel non-shorting external speaker jack (EXT. SPKR.) and
  shows the pilot lamp across the green heater leads.
- **Potentiometer lug wiring.** Page 1 draws the Bass, Speed and Presence
  controls as two-terminal rheostats. Page 2 shows all three lugs on each
  control, leaving the clockwise lug of both Bass pots bare.
- **Voltages omitted on page 2.** Page 1 prints +195 V at V3B's cathode and
  −55 V on the bias line feeding the 220 kΩ grid resistors; page 2 omits
  both. Page 2 also letters V5A's high-pass coupler "250 MMF" where page 1
  prints ".00025".

### Modeling scope

V3A (vibrato oscillator) and V3B (direct-coupled cathode follower) are
excluded from the DC simulation because a running phase-shift oscillator has
no static operating point. As a result, rail C and the +350 V rail (unloaded)
simulate high relative to the printed +370 V and +350 V figures; every other
simulated node lands well within the ±20% notice tolerance. The harmonic
vibrato band-splitting input network (0.05 µF, 250 pF, 220 kΩ, 0.01 µF and
0.005 µF) is drawn in full on the schematic and omitted from the DC model
because its centre junction has no DC path to ground.
