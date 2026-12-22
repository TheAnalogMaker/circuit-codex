# 6G16 — Brown Vibroverb-style

Fender introduced the **6G16 Vibroverb** in 1963 as a 2×10-inch combo rated
around 35–40 W — its first amplifier with built-in spring reverb. Rather than
the blackface Deluxe Reverb layout that arrived soon after, the brown 6G16
pairs a **GZ34** rectifier and fixed-bias **6L6GC** output stage with tapped
treble controls on both channels, a **paralleled 12AX7** reverb driver, and an
output-bias tremolo driven by a cathode-follower modulator.

The preamp bottles **V1, V2, V3 and V6** are printed **7025** on the D-FC
drawing, Fender's low-noise equivalent of the 12AX7; **V4** and **V5** are
printed **12AX7**. All small-signal simulation uses the site's open 12AX7 model.

## Two channels and the tapped treble stack

Both the **Normal** channel (V1) and the **Bright** channel (V2) start with
two input jacks, 68 kΩ grid stoppers, a 1 MΩ leak to ground at input 1, a
100 kΩ plate load off rail **[D]**, and a 1.5 kΩ cathode resistor bypassed by
25 µF · 25 V.

Each first-stage plate drives a two-knob tone network built around a **350 kΩ-A
treble pot with a fixed 70 kΩ tap**:

- A **100 kΩ** slope resistor and a **250 pF** treble capacitor leave the plate.
- A **0.1 µF** capacitor runs from the slope foot to the treble pot's **70 kΩ
  tap** and the top of a **250 kΩ-A** bass rheostat (wiper strapped to its
  cold lug).
- A **0.05 µF** capacitor runs from the slope foot to the bass rheostat's foot,
  which returns to ground through **6.8 kΩ**.
- The treble pot's cold lug bleeds to ground through **0.005 µF** instead of
  landing on the bass node.
- The treble wiper feeds a **1 MΩ-A** volume pot whose wiper goes straight to
  the second-stage grid (and whose track provides the DC grid return). The
  Bright channel adds a **47 pF** bright capacitor from the volume hot lug to
  its wiper; the Normal channel omits it.

Both second stages (**V1B** and **V2B**) share a single cathode resistor and
bypass capacitor at boxed **[A]**: **820 Ω** bypassed by **25 µF · 25 V**.
Their plate loads differ. Normal V1B uses a single **220 kΩ** load off rail
**[D]** and feeds the phase-inverter input node through **220 kΩ**. Bright V2B
uses **82 kΩ** in series with a **22 kΩ** decoupler to rail **[D]**, taking
the dry send (0.02 µF into **470 kΩ**) from their junction **[Z]** and the
reverb send (**500 pF**) directly from the plate.

## Reverb (12AX7 driver) and mixing

Unlike later blackface reverb circuits that use a 12AT7, the 6G16 drives the
reverb transformer (**125A20A**) with **both halves of a 12AX7 (V4) in
parallel**, sharing a **1 kΩ · 1 W** cathode resistor bypassed by 25 µF · 25 V
and a 1 MΩ grid leak. The transformer primary returns to boxed **[B]** (+440 V)
and prints **+430 V** at the plates and **+3.3 V** at the cathodes on the
layout page.

The tank output drives the **V3B** recovery triode (100 kΩ off **[D]**, 1.5 kΩ
with 25 µF · 25 V cathode, 220 kΩ grid leak at the reverb-pedal jack). A
**0.003 µF** capacitor feeds the **100 kΩ-L Reverb** pot, whose wiper mixes
through **470 kΩ** with the dry Bright signal (**470 kΩ**) into **V3A**'s
grid. V3A is unbypassed (1.5 kΩ cathode, 100 kΩ load off **[D]**) and sums
into the phase-inverter input node through **1 MΩ**.

## Output-bias tremolo (excluded from DC simulation)

**V5** (12AX7) is a phase-shift oscillator (**V5A**) direct-coupled to a
cathode-follower modulator (**V5B**). Both return to boxed **[B]** (+440 V).
A 3 MΩ-RA **Speed** control in series with 100 kΩ tunes the ladder; the
cathode follower modulates the fixed-bias line through two 470 kΩ resistors,
two 0.1 µF capacitors and the **250 kΩ-L Intensity** pot. Because a running
oscillator has no static operating point, V5 is excluded from the DC model.

## Phase inverter, output stage, and power supply

The **7025 long-tailed pair** (**V6**) hangs from rail **[C]** with **82 kΩ ·
5%** (hot) and **100 kΩ · 5%** (cold) plate loads, **1 MΩ** grid leaks to the
tail junction, **820 Ω** shared cathode resistor, **6.8 kΩ** tail resistor,
and **4.7 kΩ** to ground. Negative feedback (**10 kΩ**) returns from the
speaker hot lead to the tail foot, where a **0.1 µF · 200 V** capacitor
bypasses the cold grid. A **100 pF** capacitor bridges the two inverter plates
on the layout page; it is omitted on the schematic page.

Two **6L6GC** output tubes take **+440 V** at their plates from ahead of the
**125C1A** filter choke and **+440 V** through **470 Ω · 1 W** screen
stoppers from boxed **[B]** after the choke. Output transformer **125A6A**
feeds main and external speaker jacks; the drawing prints no impedances.

The **GZ34** rectifier receives **380–0–380 V AC** from power transformer
**125P26A** (export **125P31A**). Its 5 V filament winding connects to pins
2 and 8 with no ground reference, so **both heater pins float at B+**. Five
**16 µF · 450 V** cans filter the supply: two in parallel ahead of the choke,
one at **[B]**, one at **[C]** (after **10 kΩ**), and one at **[D]** (after
**10 kΩ · 1 W**). The bias supply taps the high-voltage secondary through
**1 kΩ · 1 W · 5%**, a silicon diode, **33 kΩ · ½ W · 5%** and **25 µF ·
50 V** (+ to ground).

## Discrepancies and why this circuit is a draft

The schematic page and layout page disagree on the **fixed-bias voltage**:

| Source page | Printed value | Modeled 6L6GC idle current (each) | Plate dissipation (each) |
|---|---|---|---|
| Schematic (page 1, at grid leaks) | −62 V | 6.3 mA | 2.8 W |
| Layout (page 3, inside bias box) | −52 V | 22.4 mA | 9.8 W |

The DC model drives **−62 V** (the schematic page's figure at the output grid
leaks) and marks the bias nodes disputed pending bench measurement.

Three derived nodes sit outside the printed ±20% tolerance against the
chart: Normal second stage **V1B** plate (155.4 V vs +195 V, −20.3%), shared
cathode **[A]** (1.42 V vs +1.1 V, +29.5%), and the phase-inverter joined
cathodes (24.5 V vs +19.0 V, +28.9%). The **+360 V** figure for rail **[C]**
is printed diagonally on the layout page only, and the 100 pF capacitor across
the inverter plates appears on the layout page only. No digitized board layout
file is included yet.
