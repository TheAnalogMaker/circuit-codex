# 5D8 — Wide-panel Tweed Twin-style

The wide-panel Twin-Amp that followed the 5C8 (drawing code F-ED; the nominal
25 W rating and 1954–1955 production window come from secondary guides, not
the factory drawing). It replaces the 5C8's octal preamp with three 12AY7s and
one 12AX7, adds a 5 kΩ presence control, and runs two parallel 5Y3GT
rectifiers; the drawing notes that earlier units have one 5U4G instead. The output
stage remains a cathode-biased pair of 6L6Gs sharing a 250 Ω · 10 W resistor
bypassed by 25 µF · 25 V.

## Circuit walkthrough

Drawing F-ED prints no channel names on the two volume controls (page 1
letters both `"VOL. CONT. 1 MEG."`). Channel 1 carries a 100 pF bright
capacitor across its volume control and channel 2 does not. Each channel
pairs two shorting jacks directly into the two grids of a dedicated 12AY7
(V1 and V2: pins 6/7/8 on input 1, pins 1/2/3 on input 2) with 1 MΩ grid
leaks and no input stoppers. On both pages of F-ED, each channel's first jack
(J1, J3) returns its normalling contact to the hot lug of its own volume pot
behind the 0.02 µF · 600 V coupling capacitor, while the second jack (J2, J4)
grounds its tip directly when unplugged. Each input triode has its own 100 kΩ
plate load to the +170 V rail and its own 100 kΩ summing resistor feeding its
channel's 0.02 µF · 600 V coupler. All four input triodes share a single
470 Ω cathode resistor bypassed by 250 µF · 6 V.

Both volume wipers mix through 270 kΩ resistors into V3A (12AY7, pins 1/2/3),
a common-cathode stage (100 kΩ plate load, 1.5 kΩ cathode bypassed by
25 µF · 25 V). V3A's plate couples directly to V3B (pins 6/7/8), a cathode
follower loaded by 100 kΩ.

The tone network leaves V3B's cathode in two branches:

- **Treble branch:** 220 pF feeds the hot lug of a 1 MΩ Treble pot, whose cold
  lug drops to ground through 0.003 µF · 600 V.
- **Bass branch:** 0.1 µF · 200 V feeds a node carrying a 270 kΩ leak to ground
  and a 270 kΩ series resistor to the hot lug of a 2 MΩ Bass pot. The Bass pot
  carries 100 pF from hot lug to wiper, 0.0047 µF from wiper to cold lug, and a
  56 kΩ resistor from cold lug to ground.
- **Recombination:** a 270 kΩ resistor links the Bass wiper to the Treble
  wiper, which drives V4A's grid directly.

V4 (12AX7) is a paraphase phase inverter. V4A (pins 1/2/3) takes the signal on
its grid and returns its cathode through 1.5 kΩ to ground; the 27 kΩ negative-
feedback resistor from the output-transformer secondary and the 5 kΩ presence
pot (with 0.1 µF · 200 V from wiper to ground, cold lug open) both land on
V4A's cathode. Both 12AX7 plates load into 100 kΩ resistors off the +220 V
rail with 100 pF bridged across them, coupling through 0.05 µF · 600 V
capacitors to the 6L6G grids. V5's grid leak (220 kΩ) and V6's grid leak
(270 kΩ) meet at a junction returned to ground through 56 kΩ, which drives
V4B's grid (pins 6/7/8); V4B's cathode returns to ground through 1.5 kΩ.

Power enters through a 3 A fuse on one leg (with a fixed 0.05 µF · 600 V
capacitor from the transformer side of the fuse to ground, and no ground
switch) and an AC power switch on the other. Two 5Y3GT rectifiers run in
parallel across the high-voltage winding, whose centre tap reaches ground
through the standby switch. Three 10 kΩ droppers step down the rail chain:
two parallel 16 µF · 450 V reservoir caps (+390 V) → 10 kΩ → 16 µF · 450 V
screens (+285 V) → 10 kΩ → 16 µF · 450 V phase inverter (+220 V) → 10 kΩ →
8 µF · 450 V preamp (+170 V).

## Comparison of pages 1 and 2 of drawing F-ED

Both pages of drawing F-ED agree on the tube complement, every component value
and every signal and power-supply connection. Every difference is what each
page chooses to print:

- **Voltages:** page 1 (layout) prints all 19 rail and tube-pin DC voltages
  under Fender's ±20 % notice; page 2 (schematic) prints none.
- **Pilot lamp:** page 1 draws `"PILOT LITE"` connected to the 6.3 V heater
  bus at the first 6L6G pin 7; page 2 omits the pilot lamp.
- **Heater wiring:** page 1 shows the 6.3 V heater bus across the sockets
  (6L6G pin 2 grounded, pin 7 hot; preamp pins 4 and 5 strapped to hot, pin 9
  grounded) without drawing the power transformer's 6.3 V leads; page 2 shows
  the 6.3 V secondary (one side grounded, the other labelled `"TO ALL 6.3 VOLT
  FILAMENTS"`) without drawing individual tube heaters.
- **Transformer leads:** page 1 letters the colours. Output transformer: brown
  to V5's plate, blue to V6's, red centre tap, green to the speaker jack tips,
  black to ground. Power transformer: black primary, red high-voltage ends,
  red-yellow centre tap, yellow 5 V filament leads. Page 2 letters none.
- **Rectifier note:** page 2 says earlier units have one 5U4G instead of the
  two 5Y3GTs; page 1 does not.
- **Speaker jacks and speakers:** page 2 draws two parallel internal speakers
  plugged into the main shorting speaker jack and labels the extension jack
  `"EXTRA 8 Ω SPKR."`; page 1 labels `"SPKR. JACK"` and `"EXT. SPKR. JACK"`
  with the output transformer's green and black leads and prints no impedance
  or speaker symbols.
- **100 pF capacitor notation:** page 1 writes `"100 MMF"` on CB1, C6 and
  C11; page 2 writes `".0001"` (in µF) on all three — the same 100 pF value.

## What the drawing does not print

- Channel names on the two volume controls (both are lettered `"VOL. CONT.
  1 MEG."` on page 1).
- Power-transformer part number and winding voltages, and output-transformer
  part number and primary impedance.
- Internal speaker diameters and impedance (the 2 × 12-inch format and 25 W
  rating come from secondary sources).
- A sleeve on the input jacks or the extension speaker jack. The sheet here
  grounds them; that is our addition.
- Which mains leg is which. The sheet's AC_L and AC_N are our names.
- Potentiometer tapers and resistor or non-polar capacitor construction types.
- Resistor wattages other than the 10 W rating on RK5 (250 Ω). At the printed
  voltages, RD1 drops about 105 V across 10 kΩ — roughly 1.1 W — so no ½ W
  rating is assumed for the droppers.
- The 6L6G output pair is simulated with the 5881 model per this site's 6L6G
  reference entry.

## Operating point

With B+1 held at the layout page's printed +390 V reservoir voltage, the 16
printed figures the simulation predicts fall within tolerance (rails within
2.7 %; tube pins within 17.1 % against Fender's printed ±20 % notice). The
+380 V at the two output plates is not a prediction: it follows from an
estimated winding resistance, explained below the table.

| Node | Description | Printed | Simulated | Difference |
|---|---|---:|---:|---:|
| B+1 | Reservoir (two parallel 16 µF · 450 V cans, driven) | +390 V | +390.0 V | driven |
| V5/V6 plates | Output plates (after the estimated 125 Ω winding) | +380 V | +380.1 V | estimated |
| B+2 | Screens supply (after RD1, 10 kΩ) | +285 V | +277.3 V | −2.7 % |
| B+3 | Phase-inverter supply (after RD2, 10 kΩ) | +220 V | +214.9 V | −2.3 % |
| B+4 | Preamp supply (after RD3, 10 kΩ) | +170 V | +168.0 V | −1.2 % |
| V1A/B, V2A/B plates | Input channel plates (×4) | +88 V | +93.0 V | +5.7 % |
| V1/V2 cathode | Shared cathode (470 Ω) | +1.7 V | +1.4 V | −17.1 % |
| V3A plate | Mixer/gain plate (= V3B grid) | +82 V | +87.1 V | +6.2 % |
| V3A cathode | Gain-stage cathode (1.5 kΩ) | +1.2 V | +1.2 V | +1.1 % |
| V3B cathode | Cathode-follower output (100 kΩ) | +85 V | +88.1 V | +3.7 % |
| V4A plate | Phase-inverter input-side plate | +125 V | +136.5 V | +9.2 % |
| V4A cathode | Input-side cathode (1.5 kΩ ∥ 27 kΩ) | +1.1 V | +1.1 V | +1.3 % |
| V4B plate | Phase-inverter inverting plate | +125 V | +138.3 V | +10.6 % |
| V4B cathode | Inverting-side cathode (1.5 kΩ) | +1.1 V | +1.1 V | +4.4 % |
| V5/V6 cathode | Shared 6L6G cathode (250 Ω · 10 W) | +22 V | +21.1 V | −4.1 % |

The paraphase divider junction (220 kΩ / 270 kΩ / 56 kΩ) prints no voltage and
simulates at 0.0 V. The layout page prints +380 V at both 6L6G plates, 10 V
below the reservoir, and no winding resistance. The 125 Ω in the simulation is
our estimate, sized to that drop with both halves of the primary lumped into
one resistor, so the agreement at the plates is by construction.
