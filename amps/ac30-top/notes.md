# AC30/6 Top Boost — Vox AC30/6 Top Boost-style

The plain AC30/6 has no preamp tone controls at all. Its Brilliant channel is
just one half of V1 coupled through a 500 pF capacitor, and its only tone knob
is the Cut control sitting after the phase inverter. In December 1961, Jennings
Musical Industries drew **OS/010** — *"OPTIONAL BRILLIANCE UNIT AND CONNECTIONS
TO AC30/6 (CIRCUIT)"*, drafted by J. Bell — to give players treble and bass
controls and extra gain on the Brilliant channel.

Top Boost began as a factory retrofit wired into the host amplifier (**OS/010**
names its drawing as **A/026**; **OS/065** in turn points to **OS/010**). By
1963 Vox folded the same circuit into the standard AC30/6 control panel, adding
Bass and Treble knobs beside the Cut control. This page documents that
1961–1965 combination: the post-May-1961 AC30/6 Normal circuit (**OS/065**,
through Issue 4 of 11 September 1964) fitted with the **OS/010** Top Boost
stage (through Issue 3 of 15 February 1965).

## What Top Boost changes on the AC30/6

Installing **OS/010** touches only the Brilliant channel and the high-tension
rail, leaving the Normal channel, the Vibrato/Tremolo channel, the phase
inverter and the four-EL84 output stage intact. The drawing specifies four exact
hook-up points:

- **Break the Brilliant channel between VR2 and R9.** On a standard AC30/6,
  the Brilliant volume wiper (VR2) feeds the 220 kΩ mixing resistor R9
  directly. **OS/010** opens that wire at terminals **(A)** and **(B)**,
  inserting the Top Boost valve and tone network between them.
- **Add 100 pF at VR2 and remove R74.** **OS/010** runs the capacitor from
  VR2's wiper to one end of the track without saying which end. The later
  **OS/013** takes it to the C3 end, where it lets treble bypass the track at
  lower settings, and that is how it is drawn here. The 1971 sheet takes it to
  the grounded end, and **OS/010** agrees with that if its figure runs the same
  way round as its own inset, so the point is open. The inset also says to
  remove R74 (150 kΩ) when fitting the unit; **OS/065** had already deleted R74
  by Issue 3.
- **Tap +320 V at the junction of R10 and R11 (terminal C).** A 10 kΩ dropper
  and a 32 µF electrolytic filter capacitor drop the main rail to a printed
  +290 V node for the added valve.
- **Isolate the Top Boost earth line (terminal D) and tap heaters from V2.**
  **OS/010** puts the 25 µF bypass cap, the 1.5 kΩ and 56 kΩ cathode
  resistors, the 10 kΩ tone-stack foot resistor and the Bass pot's grounded
  lug onto a single isolated return line marked *"ISOLATE THIS LINE AND EARTH
  TO TAG AT V.1. ONLY"*, while the 32 µF supply capacitor earths locally and
  the added valve's heaters parallel off V2.

## The Top Boost stage and tone network

The added valve (**V11**, ECC83 / 12AX7) works as two direct-coupled halves on
the **OS/010** pinout:

- **Gain stage (V11A, pins 1–2–3).** VR2's wiper feeds grid pin 2 directly
  with no separate grid-leak resistor — the 500 kΩ volume pot supplies the DC
  return. A 100 kΩ anode load feeds pin 1 (printed +180 V), and a 1.5 kΩ
  resistor bypassed by 25 µF (25 V) sets cathode pin 3 at a printed +1.65 V.
- **Direct-coupled cathode follower (V11B, pins 6–7–8).** V11A's anode drives
  V11B's grid (pin 7) straight across with no coupling capacitor. V11B's anode
  (pin 6) sits directly on the +290 V supply node, and its cathode (pin 8,
  printed +180 V) loads into a 56 kΩ resistor to the isolated earth bus.
  Driving the tone stack from a low-impedance cathode follower keeps the tone
  controls from dragging down the gain stage ahead of them, the same trick
  Fender used on the 5F6-A Bassman.

**The tone stack is not wired like a Fender or Marshall ladder.** From V11B's
cathode, signal splits into a 50 pF treble capacitor feeding the Treble pot (1
MΩ log) and a 100 kΩ slope resistor feeding two 0.022 µF capacitors (**OS/010**
Issue 1 notes that a 0.022 µF part was 0.03 µF before). One 0.022 µF runs to
the junction of the Treble pot's cold end and the Bass pot's hot end; the
second 0.022 µF runs to the junction of the Bass pot's wiper and a fixed 10 kΩ
resistor to ground.

Look closely at the **Bass potentiometer** (1 MΩ log) on **OS/010** — and on
Vox Sound Ltd's later integrated drawings (**OS/013** and the 1971 sheet).
Instead of strapping its wiper to one end lug as a variable resistor above the
10 kΩ foot (the Fender/Marshall ladder wiring), Vox grounds the Bass pot's cold
lug right beside the foot of the 10 kΩ resistor. That puts the lower half of
the Bass track in parallel with the 10 kΩ resistor to ground while the upper
half bridges down from the Treble pot's cold lug. With the wiper at the
Treble-pot end, nearly the full 10 kΩ stays in the foot; with it at the earth
end, the wiper node is shorted to ground and both bass and midrange are cut
hard. Because this circuit has no middle pot and uses a ground-referenced Bass
divider, Treble and Bass interact strongly across the whole midrange.

The Treble wiper leaves the unit at terminal **(B)** into R9 (220 kΩ), where it
sums with the Normal channel (R7, 220 kΩ) ahead of C5 (0.047 µF) and the V2A
phase-inverter grid. Because Top Boost inserts an extra inverting gain stage
(V11A) followed by a non-inverting cathode follower (V11B), the Brilliant
channel now arrives at the mixing node **inverted in phase** relative to the
Normal channel — jumping Brilliant and Normal together on a Top Boost AC30
cancels signal where the two channels overlap, unlike on a non-Top-Boost
AC30/6.

## Host AC30/6 stages

Everything outside the Brilliant-channel insert stays as on the plain AC30/6
(**OS/065**):

- **Inputs and V1 (ECC83).** Two switched jacks per channel
  through 68 kΩ grid stoppers with a 1 MΩ leak at jack 1's tip.
  V1's two halves share a single 1.5 kΩ / 25 µF cathode network and use 220 kΩ
  anode loads off the +290 V front-end rail (R10 22 kΩ, C4 8 µF).
- **Vibrato/Tremolo channel (V7, V8, V9).** This channel enters the phase
  inverter's opposite grid (V2B) through VR4 and C7. Its supply comes off the
  +320 V line through R42 (22 kΩ) into C19 (32 µF). It is not in the DC
  simulation, and only part of it is drawn.
- **Phase inverter, Cut and EL84 output stage.** V2 (ECC83) long-tailed pair
  (100 kΩ anode loads, 1.2 kΩ cathode, 47 kΩ tail), 0.15 µF couplers (C6, C9)
  bridged by the differential Cut control (VR3 250 kΩ log + C10 0.0047 µF)
  into two 220 kΩ grid leaks (R21, R20), four EL84s on 1.5 kΩ
  grid stoppers, 100 Ω screen stoppers and one shared 50 Ω / 250 µF cathode
  network (printed *"QUIESCENT 10v / 12.5v AT 30 WATTS"*), into the 4 kΩ
  anode-to-anode output transformer with 8 Ω and 15 Ω taps and no negative
  feedback loop. R20's second digit is heavy on **OS/065** and could be taken
  for an 8, but it has the flat foot of a 2.
- **Power supply.** GZ34 rectifier off a 280-0-280 V (160 mA) mains
  transformer (primary taps 115–245 V, 3 A fuse, DPST mains switch), 16 µF
  reservoir, 10–20 H choke and 16 µF smoothing capacitor feeding
  the +320 V rail.

## Voltages

Neither **OS/065** nor **OS/010** prints a tabulated valve-voltage chart or
states a measurement convention. Working voltages are written beside the circuit
on both drawings. With the +320 V rail held at its printed value, the simulation
gives:

- On the Top Boost stage (**OS/010**): the +290 V supply node simulates at
  278.1 V (−4.1% — V11A's ~0.96 mA plus V11B's ~3.22 mA across the 10 kΩ
  dropper pulls ~42 V off a 320 V rail, suggesting a live chassis rail slightly
  above 320 V or resistor spread); V11A's anode / V11B's grid lands at 181.7 V
  against a printed 180 V (+0.9%); V11A's cathode lands at 1.45 V against
  1.65 V (−12.3%); and V11B's cathode lands at 180.4 V against 180 V (+0.2%).
- On the host AC30/6 (**OS/065**): V1's anodes land at 172.1 V against 170 V,
  V1's shared cathode at 1.68 V against 1.6 V, the phase-inverter anodes at
  227.1 V against 230 V, its tail junction at 60.6 V against 55 V (+10.2%), and
  the EL84 shared cathode at 10.6 V against 10 V (+6.2%).

**The output transformer feed.** **OS/065** takes the primary centre tap from
the reservoir, ahead of the choke, and the sheet draws it there. The drawing
prints neither a reservoir voltage nor the choke's resistance, so the simulation
holds the EL84 anodes at +320 V. The real figure would be a little higher.

## A note on the drawings

The sheet shows the switched contacts on the six input jacks, both poles of the
mains switch and the Top Boost valve's pins. The voltage selector is drawn as
one switch with its five taps lettered. **OS/065** ends the output in three
speaker terminals (15 Ω, 8 Ω and a grounded common); the sheet stands one jack in
for them. In the Vibrato/Tremolo channel, the phase-shift networks, the
oscillator, the speed switch and the depth preset appear only as named
connections. No factory board-layout drawing has been located for the AC30/6 Top
Boost, so no layout diagram is included here.
