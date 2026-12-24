The 6G13-A is a 40 W brown-panel 1×15-inch combo powered by two 5881 output
tubes in fixed bias, with two channels sharing a harmonic vibrato circuit and
a long-tailed-pair phase inverter. Both channels use the same tapped-treble
tone network (350 kΩ Treble with a 70 kΩ tap, 0.003 µF cold-lug bleed,
0.1 µF to the tap, 0.02 µF to the 6.8 kΩ Bass foot and a 250 kΩ-A Bass
rheostat) feeding a 1 MΩ-A Volume control with no bright capacitor.

### Harmonic vibrato

The Vibrato channel's second stage (V2A) uses a 100 kΩ plate load decoupled
through a 10 kΩ resistor to rail B (+300 V), with a 0.003 µF capacitor
bridging both resistors straight from the plate to rail B. Its output couples
through 0.05 µF into a band-splitting network: a 250 pF high-pass coupler to
V5A's grid, and a 220 kΩ resistor with 0.01 µF to ground feeding V5B's grid
through 0.005 µF. The two sections of V5 share a 4.7 kΩ / 4 µF cathode pair
and recombine through 470 kΩ resistors into the phase inverter.

A 12AX7 phase-shift oscillator (V3A) drives a direct-coupled cathode follower
(V3B) that feeds the 10 MΩ-RA Intensity control through 2.2 MΩ and 0.02 µF.
A single 12AX7 triode (V4B) works as a cathodyne phase splitter to drive V5A
and V5B in opposite phase; V4A (pins 1, 2 and 3) is unused on both factory
pages. The Normal channel bypasses the harmonic vibrato and feeds the mixing
node through 0.05 µF and 220 kΩ.

### Power supply and phase inverter

The power transformer (67233) feeds a six-diode silicon full-wave rectifier
(three diodes per leg, with no snubber capacitors) into two parallel
20 µF · 600 V reservoir capacitors ahead of the standby switch. After the
standby switch, the +450 V node feeds the output transformer centre tap and
a 125C1A filter choke. Post-choke rail A (+448 V) feeds both 5881 screens
through 470 Ω · 1 W stoppers and splits into two dropper chains:
4.7 kΩ · 1 W to +415 V (phase inverter) and 27 kΩ · 1 W to rail B (+300 V,
both channels); and 27 kΩ · 1 W to rail C (+370 V, V5 mixer pair) and
27 kΩ · 1 W to +350 V (V3 oscillator and cathode follower).

A single silicon diode off the bias tap feeds the −55 V fixed-bias supply
through a 15 kΩ series resistor, two 8 µF · 150 V filter capacitors (positive
leads to ground) and a 56 kΩ bleeder resistor. The output transformer table
lists two variants: 45550 (16 Ω) and 45548 (8 Ω).

The long-tailed-pair phase inverter (V6, 82 kΩ and 100 kΩ · 5% plate loads,
47 pF snubber, 0.1 µF output couplers) takes 100 kΩ negative feedback from
the speaker secondary into a 4.7 kΩ tail foot resistor paralleled by a
25 kΩ-L Presence control in series with 0.1 µF · 200 V.

### Differences between the two factory pages

The schematic (page 1) and the layout (page 2) of drawing K-FJ agree on
almost every part value and socket voltage, with two points worth noting:

- **V4B plate-load supply.** The schematic returns V4B's 56 kΩ plate load to
  rail C (+370 V). The layout runs an under-board jumper from that resistor to
  the +350 V turret that feeds V3A's 470 kΩ load. With V3's running current
  accounted for (about 0.75 mA from the printed +190 V oscillator plate and
  +195 V cathode-follower cathode), returning V4B to rail C matches the
  printed +370 V, +350 V and +295 V figures far more closely than moving it
  to the +350 V rail. The DC model follows page 1.
- **V3B series resistor.** On page 1, the ink in the first digit of the
  resistor beside the 0.02 µF capacitor leading to Intensity is slightly
  filled in, so it can look like 8.2 MΩ at low magnification. Page 2 prints
  2.2 MΩ clearly.

### Modeling scope

V3A (vibrato oscillator) and V3B (direct-coupled cathode follower) are
excluded from the DC simulation because a running phase-shift oscillator has
no static operating point. As a result, rail C (+392 V simulated vs +370 V
printed) and the +350 V rail (+392 V simulated, unloaded) read high; every
other simulated node lands within 9% of the printed figure. The harmonic
vibrato band-splitting input network (0.05 µF, 250 pF, 220 kΩ, 0.01 µF and
0.005 µF) is drawn in full on the schematic and omitted from the DC model
because its centre junction has no DC path to ground.
