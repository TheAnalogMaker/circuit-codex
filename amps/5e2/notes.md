# 5E2 — Tweed Princeton-style

The 5E2 is the narrow-panel tweed Princeton of 1955–1956: a single 12AX7, a
single-ended cathode-biased 6V6GT, a 5Y3GT rectifier, a choke-filtered power
supply and a passive tone control ahead of the volume pot. It is the direct
counterpart to the 5E1 Champ — same tube complement, same rail voltages
(+320 / +305 / +260 V) and same filter choke — with the Princeton's tone
control added between V1A and V1B.

One naming caution: later amps carrying the Princeton name are different
circuits. The brown 6G2 (1961 on) and the blackface Princeton and Princeton
Reverb moved to a fixed-bias push-pull pair of 6V6GTs at roughly 12–15 W.

## Circuit walkthrough (short form)

Two switching input jacks (each with its own 68 kΩ stopper; a 1 MΩ leak from
jack 1's tip to ground, jack 2's shunt contact wired to jack 1's tip, and
jack 1's shunt contact grounded) → **V1A** (12AX7 pins 1–2–3, 100 kΩ plate
load, 1.5 kΩ cathode bypassed by 25 µF) → **tone and volume network** → **V1B**
(12AX7 pins 6–7–8, 100 kΩ plate load, 1.5 kΩ *unbypassed* cathode) → 0.02 µF ·
600 V coupling → **V2** 6V6GT (cathode-biased, 470 Ω bypassed by 25 µF, 220 kΩ
grid leak on the schematic) → single-ended output transformer → speaker.

The tone and volume network sits ahead of V1B and differs substantially from
the later 5F2-A. Two capacitor-coupled branches leave V1A's plate:

- **Treble branch:** 500 pF feeds the top lug of the 250 kΩ Tone pot; the
  bottom lug returns to ground through 0.005 µF · 600 V.
- **Full-range branch:** 0.02 µF · 600 V feeds a 100 kΩ series resistor into
  the top lug of the 1 MΩ Volume pot.

The Tone pot's wiper ties to the same Volume-top node (the junction of the
100 kΩ resistor and the 1 MΩ Volume pot). The Volume pot's bottom lug is
grounded and its wiper feeds V1B's grid. Turned toward the 500 pF end, the Tone
control blends extra treble around the 100 kΩ series resistor; turned toward the
0.005 µF end, it bleeds highs to ground. Both source pages show this exact
wiring. Because both plate-side feeds are capacitor-coupled, no DC reaches
either pot and V1B's grid simply returns to ground through the 1 MΩ Volume pot.

Negative feedback: 22 kΩ from the speaker jack hot lead back to V1B's
unbypassed 1.5 kΩ cathode. At DC this 22 kΩ parallels the 1.5 kΩ resistor to
ground through the output-transformer secondary.

Power: a center-tapped HT winding (voltage and part number not printed) feeds
the 5Y3GT full-wave rectifier into a first 8 µF · 450 V reservoir at **+320 V**.
An off-board filter choke drops the rail to **+305 V** (second 8 µF · 450 V),
which feeds both the 6V6GT plate (through the output transformer primary) and
its screen directly. A 22 kΩ resistor then drops the rail to **+260 V** (third
8 µF · 450 V) for both 12AX7 plate loads. On the mains side, a 2 A fuse sits in
one leg with a 0.05 µF · 600 V capacitor from its transformer side to chassis;
the SPST power switch sits in the other leg, mounted on the back of the 250 kΩ
Tone pot on the layout sheet.

## Differences from the 5F2-A

The 5E2 and the later 5F2-A share the same three-tube complement, two 1.5 kΩ
gain-stage cathodes (V1A bypassed, V1B unbypassed), 22 kΩ negative feedback to
V1B's cathode, and 470 Ω / 25 µF output cathode bias, yet differ in four clear
ways:

- **Power-supply filtering:** the 5E2 uses a filter choke between the +320 V
  reservoir and the +305 V rail, with three single 8 µF · 450 V filter caps.
  The 5F2-A drops the choke for a 10 kΩ · 1 W resistor, doubles the first node
  to two 16 µF · 450 V caps in parallel (32 µF total), and feeds the 6V6GT
  plate from the first node and the screen from the second.
- **Tone network:** the 5E2 uses a 250 kΩ Tone pot between 500 pF (off V1A's
  plate) and 0.005 µF (to ground), with a 100 kΩ series resistor after the
  0.02 µF coupler and the Tone wiper feeding the *top* of the 1 MΩ Volume pot.
  The 5F2-A drops the 100 kΩ resistor, uses a 1 MΩ Tone pot whose wiper takes
  the coupler directly at the Volume top, and sends the 500 pF leg to the
  Volume *wiper*.
- **Mains switch:** the 5E2 layout mounts the SPST power switch on the back of
  the Tone pot.
- **Voltage chart:** the 5E2 drawing prints all eight DC node voltages
  directly (+320, +305, +260, +150, +150, +1.5, +1.5, +19 V), whereas the
  5F2-A drawing prints no voltage chart.

## Source discrepancies and omitted markings

- **6V6GT grid leak (R9):** the E-EE schematic prints 220 kΩ while the E-EE
  layout prints 270 kΩ. Both are standard cathode-bias values well within the
  6V6GT's 500 kΩ maximum; the schematic and DC netlist use 220 kΩ.
- **Unprinted ratings and part numbers:** neither page prints transformer or
  choke part numbers, choke inductance or DC resistance, HT winding voltage,
  output-transformer impedance, potentiometer tapers, or resistor wattages. The
  DC model estimates the choke's resistance at ≈350 Ω from the printed
  +320 → +305 V drop at the stage currents (~43 mA).
- **500 pF tone capacitor (C2):** neither page prints a voltage rating.
  Because one lead connects directly to V1A's plate (+150 V DC, higher at
  warm-up), a replacement must be rated for plate voltage (e.g. 500–600 V).
- **Heater wiring:** the schematic notes 6.3 V filaments and pilot lamp with
  one end of the winding grounded. The layout straps 12AX7 pins 4 and 5
  together as the fed leg and grounds pin 9 (6.3 V parallel), and straps
  6V6GT pins 1 and 2 together to ground with pin 7 fed. The pilot lamp takes
  the single fed lead and returns through the chassis.
- **Voltage notice:** Fender's tolerance notice ("+ OR - 20%") appears on the
  layout sheet only, not on the schematic sheet.

## Verification

Both E-EE sheets print the same eight node voltages: +320 / +305 / +260 V on
the B+ rails, +150 V on both 12AX7 plates, +1.5 V on both 12AX7 cathodes, and
+19 V on the 6V6GT cathode. The rails are checked against a tighter ±8 %
internal target because the choke's DCR is estimated from the printed 15 V
drop, while tube pins carry the layout sheet's printed ±20 % tolerance.
See the operating-point table on this page for the exact simulated figures and
deviations.
