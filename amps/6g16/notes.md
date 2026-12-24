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
25 µF · 25 V. The jacks are switched: with nothing plugged in, input 1's contact
grounds its own tip and input 2's contact ties to input 1's tip.

Each first-stage plate drives a two-knob tone network built around a **350 kΩ-A
treble pot with a fixed 70 kΩ tap**:

- A **100 kΩ** slope resistor and a **250 pF** treble capacitor leave the plate.
- A **0.1 µF** capacitor runs from the slope foot to the treble pot's **70 kΩ
  tap** and the wiper of a **250 kΩ-A** bass rheostat. One end of its track goes
  to the foot described next; the layout leaves the other end unconnected.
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
layout page (the likely reading; on the schematic page a line hides the last
figure).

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
cathode follower has a 470 kΩ load to ground and drives the fixed-bias line
through a second, series 470 kΩ, a 0.1 µF shunt to ground, a series 0.1 µF and
the **250 kΩ-L Intensity** pot. The oscillator's plate voltage is printed as +230
or +250 V; the digit is unclear on both pages. Because a running
oscillator has no static operating point, V5 is excluded from the DC model.

## Phase inverter, output stage, and power supply

The **7025 long-tailed pair** (**V6**) hangs from rail **[C]** with **82 kΩ ·
5%** (hot) and **100 kΩ · 5%** (cold) plate loads, **1 MΩ** grid leaks to the
tail junction, **820 Ω** shared cathode resistor, **6.8 kΩ** tail resistor,
and **470 Ω** to ground (the schematic page letters 4700; see below). Negative feedback (**10 kΩ**) returns from the
speaker hot lead to the tail foot, where a **0.1 µF · 200 V** capacitor
bypasses the cold grid. A **100 pF** capacitor bridges the two inverter plates
on the layout page; it is omitted on the schematic page.

Two **6L6GC** output tubes take **+440 V** at their plates from ahead of the
**125C1A** filter choke. Their screens are fed from boxed **[B]**, after the
choke, through **470 Ω · 1 W** stoppers; the printed **+440 V** is at the supply
end of those stoppers. The layout prints a separate figure at the screen pins,
probably +430 V. Output transformer **125A6A**
feeds main and external speaker jacks; the main jack's contact shorts the output
when nothing is plugged in. The drawing prints no impedances.

The **GZ34** rectifier receives **380–0–380 V AC** from power transformer
**125P26A** (export **125P31A**). Its 5 V filament winding connects to pins
2 and 8 with no ground reference, so **both heater pins float at B+**. Five
**16 µF · 450 V** cans filter the supply: two in parallel ahead of the choke,
one at **[B]**, one at **[C]** (after **10 kΩ**), and one at **[D]** (after
**10 kΩ · 1 W**). The bias supply taps the high-voltage secondary through
**1 kΩ · 1 W · 5%**, a rectifier whose type is not printed, **33 kΩ · ½ W · 5%** and **25 µF ·
50 V** (+ to ground).

The **ground switch** sits on the cord side of the AC switch and the fuse. It
connects a 0.05 µF · 600 V capacitor from the chassis to either mains lead.
Modern builds leave this capacitor out.

## Where the two factory pages differ

**Phase-inverter tail.** The resistor at the foot of the tail is **470 Ω** on the
layout page and **4700 Ω** on the schematic page.

| Tail foot | Printed on | Simulated inverter cathodes | Printed cathode voltage |
|---|---|---|---|
| 470 Ω | Layout (page 3) | 18.6 V | +19.0 V |
| 4700 Ω | Schematic (page 1) | 24.5 V | +19.0 V |

The model uses **470 Ω** because it fits the printed voltage. The pages do not
settle which value was fitted in production.

**Bias voltage.** The layout's bias box prints **−52 V** clearly. At the output grid
leaks on the schematic, the first digit is smudged and reads 62 or 52. The model
is driven at **−52 V**, so this voltage is an input to the simulation, not a result
of it.

| Bias | Modeled 6L6GC idle current (each) | Plate dissipation (each) |
|---|---|---|
| −52 V (used here) | 22.4 mA | 9.8 W |
| −62 V | 6.3 mA | 2.8 W |

**Rail [B].** Both pages print **+440 V** at the screen supply. The layout also
prints **+420 V** where the choke output meets the board. The model is driven at
+440 V.

**On the layout page only:** the +360 V figure for rail **[C]**, printed
diagonally, and the 100 pF capacitor across the inverter plates.

## What is still open

Two simulated voltages fall outside the drawing's ±20%: the Normal second stage
**V1B** plate (155.3 V against +195 V, −20.4%) and the shared cathode **[A]**
(1.42 V against +1.1 V, +29.4%). The second digit of the Bright first-stage cathode
voltage is blotted on both pages; it is taken as 1.5 V, which fits the plate
current. There is no board layout drawing for this circuit here yet.
