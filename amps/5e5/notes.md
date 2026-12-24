# 5E5 — Tweed Pro-style

The first narrow-panel tweed revision of Fender's Pro amplifier, introduced in
1955 immediately ahead of the fixed-bias 5E5-A in 1956 (Mojotone field guide;
neither factory drawing prints a date or wattage rating, so the 25 W figure on
this page is an estimate for cathode-biased 6L6GBs against the 5E5-A's 30 W).
It bridges the wide-panel Pro and the better-known 5E5-A: the phase inverter is
already the split-load cathodyne, while the power section remains cathode-biased
on a single 250 Ω · 10 W resistor, negative feedback and the Presence control
are absent, and a single 1 MΩ Tone control blends between the Instrument
channel's wiper and ground inside the interactive volume pair.

## Circuit walkthrough (short form)

Instrument channel (two switched jacks with dual 1 MΩ resistors and no 68 kΩ
stoppers) → **V1** (12AY7, both halves paralleled at plate and cathode, grids
split between jacks 1 and 2) ↘
Mic channel (identical two-jack input) → **V2** (12AY7, both halves paralleled)
↗ shared 470 Ω cathode bypassed by 25 µF, separate 100 kΩ plate loads from the
+300 V rail → 0.1 µF · 400 V couplers → wiper-fed 1 MΩ volume pots (one end
grounded, the other feeding the driver grid line).

The single **Tone** control (1 MΩ) hangs inside the volume pair just like the
5E3 Deluxe: 500 pF mica from the Instrument volume's wiper to one end of the
Tone track, 0.005 µF · 600 V from the other end to ground, and the Tone wiper on
the shared driver grid line. Neither page marks a direction of rotation. The
layout draws the grounded volume lugs and the 0.005 µF tone lug on the left of
each pot.

→ **V3A** 12AX7 driver (100 kΩ plate, 1.5 kΩ cathode bypassed by 25 µF) →
0.02 µF · 600 V → **V3B split-load cathodyne** (56 kΩ plate, 1.5 kΩ + 56 kΩ
cathode leg, 1 MΩ grid leak returned to the junction) → 0.1 µF couplers (400 V
from the plate, 200 V from the cathode) → 220 kΩ grid leaks on the coupler side
of **1.5 kΩ grid stoppers** → **6L6GB pair**, cathode-biased through a shared
250 Ω · 10 W resistor bypassed by 25 µF, screens tied straight to the +370 V
rail → output transformer into the main speaker jack and a parallel external
speaker jack (Mojotone's field guide records a single 15-inch speaker; the
schematic prints "8 Ω" at the extra-speaker jack and no figure for the main
speaker). There is no
negative-feedback loop and no Presence control.

Power supply: AC switch and 3 A fuse in the two mains leads, a two-position SPDT
ground switch throwing a 0.05 µF · 600 V cap to either mains lead on the cord
side of both, and a **5U4GA** full-wave rectifier (standby switch grounds the HT
centre tap) → **+395 V** (B+1 reservoir and OT primary centre tap, two parallel
16 µF · 450 V cans) → 2.5 kΩ → **+370 V** (screens, 16 µF · 450 V) → 10 kΩ →
**+300 V** (driver, phase inverter and both 12AY7 input stages, 16 µF · 450 V).
There is no filter choke. One side of the 6.3 V heater winding is grounded, and
the hot side feeds the pilot lamp and all tube heaters.

## Comparison with 5E5-A

Compared with the later 5E5-A, the 5E5 differs across nearly every section:

- **Input stages:** two full 12AY7 bottles with paralleled plates and cathodes
  and split grids (no 68 kΩ stoppers), versus one 12AY7 split between channels
  followed by a second 12AY7 gain stage and DC-coupled cathode follower.
- **Tone network:** one 1 MΩ Tone blend control inside the wiper-fed volume
  pair, versus the cathode-follower-fed two-knob Treble/Bass network.
- **Power supply:** no choke (2.5 kΩ and 10 kΩ RC droppers only, four 16 µF
  cans with two paralleled at B+1, three rails +395 / +370 / +300 V), versus a
  choke plus two 10 kΩ droppers (four rails +390 / +385 / +300 / +250 V).
- **Output stage:** cathode-biased on 250 Ω · 10 W with 25 µF bypass and no
  negative feedback or Presence control, versus fixed bias at −32 V with a
  100 kΩ speaker feedback resistor and 5 kΩ Presence control.
- **V3A driver cathode:** bypassed by 25 µF, versus unbypassed on the 5E5-A.

## Notes on the two factory pages

- **Rectifier:** both the schematic and layout pages print **5U4GA**.
- **Output tubes:** modeled with the 5881/6L6GC-class model (the same
  convention the 5E5-A, 5E6-A and 5F4 use; see the 6L6G tube reference note).
- **Input jack numbering:** the layout page names the channels "INSTRUMENTS"
  and "MICROPHONE", labels the upper jack "1" (with its normalling contact
  grounded) and the lower jack "2" (contact to jack 1's tip). The schematic
  page omits those labels and draws the grounded contact on the lower jack
  instead. Both drawings are electrically identical: plugging into the
  grounded-contact jack drives both triode grids in parallel, and plugging into
  the other jack drives one grid with the second grounded.
- **Speaker jacks:** the layout page draws "SPKR JACK" with a grounded
  normalling contact (shorting the secondary when unplugged) alongside an
  unswitched "EXT. SPKR." jack with no impedance printed. The schematic page
  draws a speaker plugged into an unswitched main jack and labels the parallel
  jack "EXTRA 8 Ω SPKR.".
- **Component lettering:** the layout page supplies the mica marking and
  voltage rating that the schematic omits on the tone capacitors (".0005 MICA"
  and ".005-600") and spells out 25 µF · 25 V on the cathode bypasses and
  16 µF · 450 V on the four filter capacitors. Both pages print ".02-600" /
  ".02 MFD. 600 VOLTS" on C5 and ".1-200" / ".1 MFD. 200 VOLTS" on C7. Neither
  page prints potentiometer tapers, transformer part numbers or ratings, or
  resistor wattages other than 250 Ω · 10 W on RK66.
- **Printed voltages:** all twelve printed voltages agree identically between
  both pages: +395 V (on B+1 / OT centre tap, not printed at the 6L6GB plates),
  +370 V and +300 V rails, +100 V plates and +1.8 V shared cathode on V1 and
  V2, +200 V plate and +1.5 V cathode on V3A, +250 V plate, +50 V cathode and
  +48.5 V junction on V3B, and +26 V on the 6L6GB cathodes.
