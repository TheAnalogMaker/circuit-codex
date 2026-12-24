# 6G8-A — Blonde Twin-Amp-style

The blonde Tolex Twin-Amp carries Fender's `6G8-A` circuit (drawing code `K-FJ`).
It keeps the tweed 5F8-A's four-5881 push-pull-parallel output stage and 45268
output transformer, replaces the GZ34 tube rectifier with two legs of three series
silicon diodes, adds harmonic vibrato built around two extra small tubes, and
equips both channels with tapped-treble tone stacks.

## Tube complement and layout

Reading the layout page's socket row from the preamp end toward the power tubes:

- **V1 (7025):** Normal channel first and second stages.
- **V2 (7025):** Vibrato channel first and second stages. Both channels' second
  stages share cathode node `[D]` (820 Ω bypassed by 25 µF · 25 V, printed +1.5 V).
- **V3 (12AX7):** Vibrato phase-shift oscillator (pins 1–3) and a direct-coupled
  cathode follower (pins 6–8). Both sections are excluded from the DC operating-point
  model because the running oscillator has no static DC point.
- **V4 (12AX7):** Vibrato cathodyne phase splitter (pins 6–8). Pins 1–3 carry no
  connections on either factory page.
- **V5 (7025):** Harmonic vibrato band-split mixer pair sharing 4.7 kΩ bypassed by
  2 µF · 25 V (printed +3.5 V).
- **V6 (7025):** Long-tailed-pair phase inverter (82 kΩ and 100 kΩ 5% plate loads,
  100 pF across the plates, 820 Ω tail over 6.8 kΩ and a 4.7 kΩ foot with 56 kΩ
  negative feedback and a 25 kΩ-L Presence control).
- **V7–V10 (four 5881):** Push-pull-parallel fixed-bias output stage with grounded
  cathodes (pins 1 and 8 tied), 470 Ω · 1 W screen stoppers, 220 kΩ · 5% grid leaks
  to the non-adjustable −55 V bias rail, and one 1.5 kΩ grid stopper per pair
  bridging from the inner tube's grid pin to the outer tube's grid pin.

## Power supply and transformers

The schematic's transformer table prints `TR1-125P7A` (export: `TR1-68249`),
choke `TR2-125C1A`, and output transformer `TR3-45268`. Each high-voltage secondary
leg feeds three silicon diodes in series into two parallel 20 µF · 600 V reservoir
capacitors (+432 V). After the standby switch sits a third 20 µF · 600 V filter
capacitor feeding both the output transformer centre tap and the choke input.
The post-choke node `[A]` (+430 V) feeds the four screen stoppers and branches
into two dropper chains:

- 4.7 kΩ · 1 W → +415 V (phase inverter) → 27 kΩ · 1 W → `[B]` +300 V (V1 and V2)
- 27 kΩ · 1 W → `[C]` +370 V (V5 and V4B) → 27 kΩ · 1 W → +350 V (V3)

The fixed-bias supply taps a separate winding through one silicon diode (bar
toward the transformer tap), an 8 µF · 150 V capacitor (+ to ground), a 10 kΩ
resistor, and a second 8 µF · 150 V capacitor (+ to ground) across a 56 kΩ bleeder,
producing −55 V with no adjustment pot.

## Harmonic vibrato and tone stacks

Both channels use identical tapped-treble tone stacks: a 100 kΩ slope resistor,
250 pF treble capacitor, 350 kΩ-A treble pot with a 70 kΩ tap, 0.003 µF cold-lug
bleed to ground, 0.1 µF mid capacitor to the tap, 0.05 µF bass capacitor to the
foot of a 250 kΩ-A bass rheostat, and a 6.8 kΩ foot resistor.

The Vibrato channel's second stage loads into 100 kΩ plus 22 kΩ in series, bypassed
end-to-end by 0.003 µF, and feeds the harmonic vibrato band splitter from the
100 kΩ / 22 kΩ junction through 0.05 µF. A 250 pF high-pass branch feeds V5A's
grid; a 220 kΩ resistor with 0.01 µF to ground and 0.005 µF in series feeds V5B's
grid. The Normal channel bypasses the band splitter and enters the mixing node
directly through 0.05 µF and 220 kΩ.

## Factory page differences

- **V2B plate voltage:** Page 2 (schematic) prints `+190 V.` at V2B's plate; page 1
  (layout) prints `+140 V.` at socket pin 6. The DC simulation lands at 186.0 V,
  within 2.1% of page 2's `+190 V.`. The two pages agree on every other printed
  voltage.
- **Filter pack droppers:** The 4.7 kΩ · 1 W and 27 kΩ · 1 W rail droppers and the
  20 µF · 600 V filter capacitors are drawn on page 2 only; page 1 routes those
  rails off-board to the filter pack.
- **Grid stoppers:** Both pages show one 1.5 kΩ resistor per parallel pair, wired
  from the inner 5881's pin 5 (fed directly from the 220 kΩ leak and 0.1 µF
  coupler) across to the outer 5881's pin 5.
