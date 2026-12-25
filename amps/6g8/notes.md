# 6G8 — Blonde Twin-Amp-style

The early blonde Tolex Twin-Amp carries Fender's `6G8` circuit (drawing code `F-FJ`).
It moves the four-bottle push-pull-parallel output stage from the tweed 5F8-A onto
four `6L6GC` tubes, replaces the GZ34 tube rectifier with two legs of three series
silicon diodes, adds harmonic vibrato built around three `7025` dual triodes, and
fits both channels with AC-coupled tapped-treble tone stacks.

## Tube complement and layout

Reading the layout page's socket row from the preamp end toward the power tubes,
every preamp socket is lettered `7025` and every output socket is lettered `6L6GC`:

- **V1 (7025):** Normal channel first stage (pins 1–3, 2.7 kΩ cathode resistor
  bypassed by 50 µF · 25 V, printed +1.7 V) and second stage (pins 6–8, 100 kΩ
  plate load, printed +150 V).
- **V2 (7025):** Vibrato channel first stage (pins 1–3, same 2.7 kΩ and 50 µF · 25 V
  cathode) and second stage (pins 6–8). Both channels' second stages share cathode
  node `[D]` (820 Ω bypassed by 25 µF · 25 V, printed +1.3 V).
- **V3 (7025):** Vibrato phase-shift oscillator (pins 1–3) and a direct-coupled
  cathode follower (pins 6–8). Both sections are excluded from the DC operating-point
  model: a running oscillator swings around its printed pin voltages (+160 V plate,
  +1.7 V cathode, and +165 V at the follower's cathode).
- **V4 (7025):** Vibrato cathodyne phase splitter (pins 6–8). Pins 1–3 carry no
  connections on either factory page.
- **V5 (7025):** Harmonic vibrato band-split mixer pair — low-pass half on pins 1–3,
  high-pass half on pins 6–8 — sharing 4.7 kΩ bypassed by 4 µF · 25 V (printed +3.8 V).
- **V6 (7025):** Long-tailed-pair phase inverter — hot input half (82 kΩ · 5%, printed
  +290 V) on pins 1–3, cold feedback half (100 kΩ · 5%, printed +270 V) on pins 6–8,
  47 pF across the plates, 820 Ω cathode bias over 6.8 kΩ and a 1.5 kΩ foot with
  22 kΩ negative feedback and a 5 kΩ-L Presence rheostat in series with 0.1 µF · 200 V.
- **V7–V10 (four 6L6GC):** Push-pull-parallel fixed-bias output stage with grounded
  cathodes (pins 1 and 8 tied on the layout), 470 Ω · 1 W screen stoppers off node
  `[A]` (+430 V), 220 kΩ · 5% grid leaks to the non-adjustable −55 V bias rail, 0.05 µF
  coupling capacitors, and one 1.5 kΩ grid stopper per parallel pair bridging from the
  directly fed tube's pin 5 (V7 on the hot side, V9 on the cold side) to its partner's
  pin 5 (V8, V10).

## Power supply and transformers

In the mains side, the AC power switch sits in one primary lead and the 3 A fuse in
the other. On the cord side of both, a two-position ground switch connects a
0.05 µF · 600 V capacitor from chassis ground to either mains lead.

Each high-voltage secondary leg feeds three silicon diodes in series into two parallel
20 µF · 600 V reservoir capacitors (+432 V) ahead of the standby switch. After the
standby switch, the rail feeds both the output transformer centre tap and the choke
input (with no filter capacitor at the choke input). A third 20 µF · 600 V filter
capacitor sits on the post-choke side at node `[A]` (+430 V), which feeds all four
470 Ω · 1 W screen stoppers and branches into two dropper chains (one 20 µF · 600 V
capacitor at each rail):

- 4.7 kΩ → +400 V (phase inverter) → 56 kΩ → `[B]` +250 V (V1 and V2)
- 27 kΩ · 1 W → `[C]` +350 V (V5 and V4B) → 27 kΩ · 1 W → +330 V (V3)

Only the two 27 kΩ droppers carry a `1 W` rating on the schematic; the 4.7 kΩ and
56 kΩ droppers carry no wattage marking and fall under the drawing's ½ W default.
Because V3 is excluded from the DC simulation, the +330 V rail has no DC load and
sits at rail `[C]`, which in turn simulates roughly 26 V above the printed +350 V.
With V3 added at rest, `[C]` simulates about 359 V, the +330 V rail about 339 V, and
V3 about 162 V at the plate and 164 V at the follower's cathode, close to the print.

The fixed-bias supply taps the upper half of the high-voltage secondary through one
silicon diode (cathode `+` toward the transformer tap, anode `−` toward the filter),
an 8 µF · 150 V capacitor (`+` to ground), a 10 kΩ series resistor, and a second
8 µF · 150 V capacitor (`+` to ground) across a 56 kΩ bleeder, producing −55 V on the
bias line with no adjustment pot. Neither page prints a voltage at the 6L6GC screen
pins (pin 4) or control-grid pins (pin 5); both pages print +430 V at both 6L6GC
plate pairs, 2 V below the +432 V reservoir. Because the drawing prints no output
transformer winding resistance, the simulation models that 2 V drop with a 38 Ω
estimated lumped primary resistance.

The main speaker jack (`SPKR`) is a shorting jack whose normalling contact grounds the
output-transformer secondary hot lead with nothing plugged in; the extension speaker
jack (`EXT. SPKR`) runs in parallel with it.

## Harmonic vibrato and tone stacks

Each channel has two switched input jacks (jack 1's normalling contact grounds its
tip, jack 2's contact ties its tip to jack 1's tip), two 68 kΩ grid stoppers, and one
1 MΩ grid leak at jack 1's tip. Both channels feed their tone stacks through a 0.05 µF
coupling capacitor into a 350 kΩ treble pot with a 70 kΩ tap, a 0.005 µF cold-lug
bleed capacitor, a 1 MΩ-D bass pot wired on all three lugs (0.001 µF from the CW lug
to the wiper and 0.01 µF from the wiper to the CCW lug, with the wiper joined to the
treble pot's 70 kΩ tap and a 10 kΩ foot resistor to ground), and a 500 kΩ-L volume
control. The two channels are not identical on either factory page:

- **Normal channel:** 220 kΩ slope resistor and 200 pF (`".0002"`) treble capacitor.
- **Vibrato channel:** 180 kΩ slope resistor and 250 pF (`".00025"`) treble capacitor.

The Vibrato channel's second stage loads into 100 kΩ plus 4.7 kΩ in series to rail
`[B]` (with no plate bypass capacitor) and feeds the harmonic vibrato band splitter
from the 100 kΩ / 4.7 kΩ junction through 0.05 µF. A 250 pF high-pass branch feeds
V5B's grid (pin 7, modulated by V4B's plate phase); a 220 kΩ resistor with 0.01 µF to
ground and 0.005 µF in series feeds V5A's grid (pin 2, modulated by V4B's cathode
phase). The Normal channel bypasses the band splitter and enters the mixing node
directly through 0.05 µF and 1 MΩ. The vibrato oscillator uses a 4 MΩ-RA Speed
rheostat over 100 kΩ, a 10 MΩ feed resistor from V3B's cathode to the 10 MΩ-RA
Intensity pot, and a `VIBRATO PEDAL` jack that shorts the phase-shift ladder junction
between the two 0.01 µF capacitors to ground.

## What the drawing leaves open

- **Clipped right edge on page 1 (schematic):** The scan cuts through the right side
  of the transformer box, leaving `TR1-6723…` (a fifth digit is cut, and may be a 3),
  `TR2-125C…` (one slanted stroke of the next character survives) and `TR3-4554…`. Page 2 prints no transformer or
  choke part numbers, so the trailing characters are not recovered here. The same
  right-edge crop clips the `"P."` on the rightmost `20-600 P.` reservoir capacitor
  and cuts through the two parallel speaker coils.
- **Unprinted ratings and details:** Neither page prints a production date, an output
  wattage, speaker size or impedance, pilot-lamp voltage or bulb type, a taper letter
  on the two 350 kΩ tapped treble pots, resistor or capacitor construction types
  (carbon comp, mica, film), any transformer or choke winding resistance, or what the
  `"P."` in `"20-600 P."` stands for. The 1960–1963 span and 80–100 W published range
  (represented here by 80 W) come from the secondary sources listed below.
- **Open work on this page:** No board layout drawing has been built yet, and the
  excluded vibrato oscillator and follower (V3) leave rail `[C]` simulating above its
  printed +350 V and the +330 V rail unloaded.

## Factory page differences

The two pages agree on the component values and printed voltages that both carry. They
differ on one connection, and in what each page shows and how it letters it:

- **Vibrato splitter, lower output:** Page 2 connects the 0.1 µF shunt (`CPS2`) and the
  0.05 µF coupler (`CSP2`) to V4B's cathode, the point marked +72 V. Page 1 connects
  both to the junction of the 1.5 kΩ and 56 kΩ resistors, marked +70 V. The schematic
  here follows page 2, which shows the wiring on the board. The DC voltages are the
  same either way, and the drawing does not say which was intended.
- **Standby switch:** Page 1 draws the SPST standby switch between the +432 V
  reservoir and the output-transformer centre tap without a text label; page 2 labels
  it `"STANDBY SWITCH"` on the rear apron.
- **Filter pack:** Page 1 draws all seven 20 µF · 600 V filter capacitors and the four
  rail droppers (4.7 kΩ, 56 kΩ and two 27 kΩ · 1 W); page 2 routes those rails off the
  main board through chassis grommets marked `"TO FILTER PACK"`.
- **Transformer box, pilot light, heaters, and speaker jacks:** Page 1 carries the
  clipped transformer box and two parallel speaker coils, omits the pilot lamp drawing
  (noting the heater winding feeds all heaters and the pilot light), and draws a
  single, unlabelled speaker jack. Page 2 omits transformer part numbers and speaker
  cones, draws the pilot light across the green heater leads with lead colours marked,
  shows pins 4 and 5 strapped on every `7025` socket, and draws two rear speaker
  jacks, labelled `"SPKR."` and `"EXT. SPKR."`.
- **Pots and tolerance lettering:** Page 2 shows exact lug wiring for the Speed and
  Presence rheostats (wiper strapped to CCW lug), runs the 1.5 kΩ phase-inverter
  foot resistor from the Presence pot's hot lug to ground, and letters the Treble pots
  `"350K- 70K TAP"` (`"350K- TAP AT 70K"` on page 1) and the band-splitter high-pass
  capacitor `"250 MMF"` (`".00025"` on page 1). Page 1 marks `5%` on V5's two 100 kΩ
  plate resistors; page 2 omits the `5%`.
