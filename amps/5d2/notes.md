# 5D2 — Tweed Princeton-style

The 5D2 (Fender drawing code **J-ED**) is the transitional 1954–1955 Princeton
that replaced the octal dual triode of the 5B2 and 5C2 with a **12AX7**, while
retaining the earlier single-ended **6V6GT** output stage, grid-leak input
biasing, passive dual-wiper tone/volume blend and unbypassed driver without
negative feedback. All facts below come from the two-page **J-ED** drawing
(schematic on page 1, layout with printed voltages on page 2).

## Circuit walkthrough

**Input and grid-leak stage (V1A).** Two shorting input jacks feed separate
68 kΩ series resistors (`R1`, `R2`) that sum into a **0.02 µF · 600 V**
coupling capacitor (`C1`) ahead of **V1A**'s grid (12AX7 pins 1, 2 and 3 on
the layout sheet). Unlike the later 5F2-A's cathode-biased front end, V1A's
**cathode connects directly to ground** and the grid returns through a
**10 MΩ** resistor (`R3`) for contact-potential (grid-leak) bias. The plate
uses a **220 kΩ** load (`R4`) tied to the preamp rail (`B+3`).

**Tone and volume network.** V1A's plate couples through **0.02 µF · 600 V**
(`C2`) to a junction that splits into two passive paths, verified lug-for-lug
against both pages of J-ED:

- **Treble/tone branch:** **220 pF** (`C3`, lettered `"220 MMF"`) feeds one
  end lug of the **1 MΩ** Tone pot (`VR2`), whose other end lug returns to
  ground through **0.005 µF · 600 V** (`C4`, lettered `".005-600"`).
- **Volume branch:** a fixed **1 MΩ** resistor (`R5`) feeds the top lug of the
  **1 MΩ** Volume pot (`VR1`), whose bottom lug is grounded.

Both pot **wipers** tie directly together and feed **V1B**'s grid (12AX7 pin 7).
The mains power switch mounts on the back of `VR2`.

**Driver stage (V1B).** V1B (12AX7 pins 6, 7 and 8) uses a **100 kΩ** plate
load (`R6`) to `B+3` and an **unbypassed 1.5 kΩ** cathode resistor (`R7`).
There is **no negative feedback loop** from the speaker output.

**Output stage (V2).** V1B couples through **0.02 µF · 600 V** (`C5`) to the
6V6GT grid with a **250 kΩ** grid leak (`R8`). The cathode is self-biased with
**470 Ω** (`R9`) bypassed by **25 µF · 25 V** (`C6`). The output transformer
primary (`T2`) is fed from **`B+2`**, while the 6V6GT **screen** (pin 4) is fed
from **`B+3`**, sharing that rail with both 12AX7 plates. The speaker jack
shorts the secondary hot lead to ground when no plug is inserted.

**Power supply (V3).** A **5Y3GT** full-wave rectifier feeds three
**8 µF · 450 V** filter capacitors separated by **470 Ω** (`R10`, `B+1 → B+2`)
and **20 kΩ** (`R11`, `B+2 → B+3`). Mains protection consists of a **2 A** fuse,
an SPST switch on the back of the Tone pot, and a **0.05 µF · 600 V** line
capacitor (`C10`) from the fuse side of the primary to chassis ground. The
6.3 V heater winding grounds one leg and feeds the pilot light, 6V6GT pin 7
and 12AX7 pins 4 and 5 (with 6V6GT pin 2 and 12AX7 pin 9 grounded).

## Unprinted specifications on J-ED

No resistor wattages, potentiometer tapers, power or output transformer part
numbers, HT secondary AC voltage, or output-transformer impedances appear on
either page of J-ED. The parts list leaves those fields blank rather than
borrowing values from later Princetons.

## Verification notes

The layout sheet prints Fender's standard notice (*values ±20 %, read to ground
with an electronic voltmeter*) and gives voltages at eight nodes. With `B+1`
driven at **340 V**, the DC simulation reproduces every cathode-biased and
supply-rail node closely:

- **`B+2`:** 325 V printed, **324.8 V** simulated (−0.1%).
- **`B+3`:** 250 V printed, **241.5 V** simulated (−3.4%).
- **`V1B` plate (`P1B`):** 150 V printed, **156.6 V** simulated (+4.4%).
- **`V1B` cathode (`K1B`):** 1.3 V printed, **1.27 V** simulated (−2.0%).

Two source/model caveats keep this circuit at `draft`:

1. **6V6GT cathode prints `1.5 V.` (disputed typo for `15 V`).** A visible
   decimal dot appears between `1` and `5` beside the 25 µF · 25 V bypass
   capacitor on page 2. Physically, 1.5 V across 470 Ω is only 3.2 mA, while
   the sheet's own 470 Ω dropper (`340 V → 325 V`) carries **31.9 mA**,
   putting roughly **15 V** across the 470 Ω cathode resistor. The simulation
   lands at **14.5 V** (−3.6% against 15 V).
2. **Grid-leak input stage (`V1A`).** The layout sheet prints **−0.5 V** at
   the grid and **100 V** at the plate. Because this site's clean-room 12AX7
   model carries no grid-current path, `G1A` settles at **0 V** instead of
   −0.5 V, pulling `P1A` down to **65.2 V**. Both nodes are reported rather
   than gated.
