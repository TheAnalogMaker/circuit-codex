# 6G8-A — Blonde Twin-Amp-style

The blonde Tolex Twin-Amp carries Fender's `6G8-A` circuit (drawing code `K-FJ`).
It keeps the tweed 5F8-A's four-5881 push-pull-parallel output stage and `45268`
output transformer, replaces the GZ34 tube rectifier with two legs of three series
silicon diodes, adds harmonic vibrato built around three small tubes, and
equips both channels with tapped-treble tone stacks.

## Tube complement and layout

Reading the layout page's socket row from the preamp end toward the power tubes:

- **V1 (7025):** Normal channel first stage (pins 1–3) and second stage (pins 6–8).
- **V2 (7025):** Vibrato channel first stage (pins 1–3) and second stage (pins 6–8).
  Both channels' second stages share cathode node `[D]` (820 Ω bypassed by
  25 µF · 25 V, printed +1.5 V).
- **V3 (12AX7):** Vibrato phase-shift oscillator (pins 1–3) and a direct-coupled
  cathode follower (pins 6–8). Both sections are excluded from the DC operating-point
  model because the running oscillator has no static DC point.
- **V4 (12AX7):** Vibrato cathodyne phase splitter (pins 6–8). Pins 1–3 carry no
  connections on either factory page.
- **V5 (7025):** Harmonic vibrato band-split mixer pair — low-pass half on pins 1–3,
  high-pass half on pins 6–8 — sharing 4.7 kΩ bypassed by 2 µF · 25 V (printed +3.5 V).
- **V6 (7025):** Long-tailed-pair phase inverter — hot input half (82 kΩ · 5%) on
  pins 1–3, cold feedback half (100 kΩ · 5%) on pins 6–8, 100 pF across the plates,
  820 Ω tail over 6.8 kΩ and a 4.7 kΩ foot with 56 kΩ negative feedback and a
  25 kΩ-L Presence control in series with 0.1 µF · 200 V.
- **V7–V10 (four 5881):** Push-pull-parallel fixed-bias output stage with grounded
  cathodes (pins 1 and 8 tied on the layout), 470 Ω · 1 W screen stoppers off node
  `[A]` (+430 V), 220 kΩ · 5% grid leaks to the non-adjustable −55 V bias rail, and
  one 1.5 kΩ grid stopper per parallel pair bridging from the directly fed tube's
  pin 5 (V7 on the hot side, V9 on the cold side) to its partner's pin 5 (V8, V10).

## Power supply and transformers

In the mains side, the AC power switch sits in one primary lead and the 3 A fuse
in the other. On the cord side of both, a ground switch connects a 0.05 µF · 600 V
capacitor from chassis ground to either mains lead.

The schematic's transformer table prints `TR1-125P7A` (export: `TR1-68249`),
choke `TR2-125C1A`, and output transformer `TR3-45268`. Each high-voltage secondary
leg feeds three silicon diodes in series into two parallel 20 µF · 600 V reservoir
capacitors (+432 V), ahead of the standby switch. After the standby switch, the
+432 V node feeds both the output transformer centre tap and the choke input (with
no capacitor at the choke input). A third 20 µF · 600 V filter capacitor sits on
the post-choke side at node `[A]` (+430 V), which feeds all four 470 Ω · 1 W screen
stoppers and branches into two dropper chains (one 20 µF · 600 V filter capacitor
at each rail):

- 4.7 kΩ · 1 W → +415 V (phase inverter) → 27 kΩ · 1 W → `[B]` +300 V (V1 and V2)
- 27 kΩ · 1 W → `[C]` +370 V (V5 and V4B) → 27 kΩ · 1 W → +350 V (V3)

The printed +415 V does not fit the rest of the chart exactly. A 15 V drop across
4.7 kΩ means about 3 mA, but the phase inverter and the four channel stages draw more
than 6 mA by their own printed voltages. The simulation lands near +400 V there, inside
the drawing's ±20%.

The fixed-bias supply taps the upper half of the high-voltage secondary through one
silicon diode (cathode `+` toward the transformer tap, anode `−` toward the filter),
an 8 µF · 150 V capacitor (`+` to ground), a 10 kΩ series resistor, and a second
8 µF · 150 V capacitor (`+` to ground) across a 56 kΩ bleeder, producing −55 V on
the bias line with no adjustment pot. Neither page prints a voltage at the 5881
screen pins (pin 4) or control-grid pins (pin 5); both pages print +430 V at both
5881 plate pairs.

The main speaker jack (`SPKR`) is a shorting jack whose normalling contact grounds
the output-transformer secondary hot lead with nothing plugged in; the extension
speaker jack (`EXT. SPKR`) is wired in parallel with it.

## Harmonic vibrato and tone stacks

Each channel has two switched input jacks (jack 1's normalling contact grounds its
tip, jack 2's contact ties its tip to jack 1's tip), two 68 kΩ grid stoppers, and
one 1 MΩ grid leak at jack 1's tip. Both channels use identical tapped-treble tone
stacks: a 100 kΩ slope resistor, 250 pF treble capacitor, 350 kΩ-A treble pot with
a 70 kΩ tap, 0.003 µF cold-lug bleed to ground, 0.1 µF mid capacitor to the tap,
0.05 µF bass capacitor to the foot of a 250 kΩ-A bass rheostat, and a 6.8 kΩ foot
resistor.

The Vibrato channel's second stage loads into 100 kΩ plus 22 kΩ in series, bypassed
end-to-end by 0.003 µF to rail `[B]`, and feeds the harmonic vibrato band splitter
from the 100 kΩ / 22 kΩ junction through 0.05 µF. A 250 pF high-pass branch feeds
V5B's grid (pin 7, modulated by V4B's plate phase); a 220 kΩ resistor with 0.01 µF to
ground and 0.005 µF in series feeds V5A's grid (pin 2, modulated by V4B's cathode phase).
The Normal channel bypasses the band splitter and enters the mixing node directly
through 0.05 µF and 220 kΩ. The vibrato footswitch jack (`VIBRATO PEDAL`) shorts
the phase-shift ladder junction between the two 0.01 µF capacitors to ground.

## What the drawing leaves open

Neither factory page prints a production date, an output wattage rating, speaker
size or impedance, the pilot-lamp voltage or bulb type, resistor or capacitor
construction types (carbon comp, mica, film), or any transformer or choke winding
resistance, or what the `P.` in the filter capacitors' `20-600 P.` stands for. The
1960–1963 production span and the 80–100 W published output range
(represented here by 80 W) come from the secondary sources listed below.

## Factory page differences

The two pages agree on the wiring and on every voltage that both of them print. They
differ only in what each one shows and how it letters it:

- **Bass, Speed and Presence pots:** Page 1 (layout) shows the lugs. Each Bass pot has
  its wiper on the Treble pot's 70 kΩ tap, its CCW lug on the 0.05 µF / 6.8 kΩ foot
  and its CW lug bare. Speed and Presence have the wiper strapped to the CCW lug.
  Page 2 (schematic) draws all of them as plain variable resistors without naming
  lugs. The schematic here follows page 1.
- **Filter pack:** Page 2 draws all seven 20 µF · 600 V filter capacitors and the
  4.7 kΩ · 1 W and three 27 kΩ · 1 W rail droppers; page 1 routes those rails
  off-board to `"TO FILTER PACK"`.
- **Pilot light, transformer box, and speaker cones:** Page 1 draws the pilot light
  across the green heater leads and marks lead colours; page 2 omits the pilot lamp
  drawing (noting `"TO ALL HEATERS AND PILOT LIGHT"` at the centre-tapped heater
  winding) and adds the transformer part-number box, patent numbers, and two
  parallel speaker cones.
- **Band-splitter high-pass cap (`CHP`):** Marked `".00025"` on page 2 and
  `"250 PF"` on page 1 (same 250 pF value).
