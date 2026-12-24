# 6G9-A — Blonde Tremolux-style

The 6G9-A is the blonde piggyback Tremolux after its shift from 6BQ5 output
tubes (on the original 6G9) to a pair of **6L6GC** beam-power tubes. It keeps
the **GZ34** rectifier and fixed, non-adjustable bias (−45 V), pairs them with
a **long-tailed-pair phase inverter** with negative feedback, and replaces the
tweed Tremolux's single tone knob with two full **Normal** and **Bright**
channels, each carrying Bass, Treble, and Volume controls.

Every component value, pin assignment, and printed voltage on this page comes
from the factory Fender "Tremolux" Model 6G9-A drawing (code `H-FA`, schematic
page 1 and layout page 2; Circuit Patent #2817708). Neither page prints a date
or output wattage; the blonde piggyback production span (1961–1963, shared
across 6G9, 6G9-A, and 6G9-B without sub-revision dates) and nominal 30 W
rating (the lower end of a 30–35 W range) come from the Mojotone/Ampwares
Fender field guide.

## Signal path

**Two independent channels.** Both channels take two switched input jacks
(`JN1`/`JN2` on Normal, `JB1`/`JB2` on Bright) wired through two 68 kΩ
stoppers over a single 1 MΩ grid leak hung from jack 1's tip; with nothing
plugged in, jack 1's contact grounds its tip (shorting the 1 MΩ leak) and
jack 2's contact ties its tip to jack 1's tip. Each input feeds one half of
its own **7025** (12AX7-equivalent, pins 1–3 on page 2): 100 kΩ plate load,
1.5 kΩ cathode resistor bypassed by 25 µF · 25 V.

- **Normal channel (V1).** A 0.003 µF capacitor shunts V1A's 100 kΩ plate load
  to trim upper highs. After the tone stack and Volume control, V1B (pins 6–8)
  amplifies the signal back up with a 100 kΩ plate load.
- **Bright channel (V2).** V2A leaves its 100 kΩ plate load unshunted, and its
  1 MΩ-A Volume control carries a **47 pF** bright cap across its clockwise
  lug and wiper. V2B (pins 6–8) matches V1B with a 100 kΩ plate load.

Both recovery stages share one **820 Ω** cathode resistor bypassed by
25 µF · 25 V (node `B`), and neither draws a discrete grid leak: each grid
returns to ground through the wiper and track of its 1 MΩ-A Volume pot.

**Tapped-ladder tone stacks.** Each channel runs the blonde-era tapped tone
network between its two 7025 halves: a 100 kΩ slope resistor, a 250 pF treble
capacitor into the clockwise lug of a **350 kΩ Treble pot with a 70 kΩ tap**
(no taper letter printed on either page), a 0.005 µF bleed from the Treble
pot's counter-clockwise lug to ground, a 0.1 µF capacitor from the slope foot
to the 70 kΩ tap, a second 0.1 µF capacitor from the slope foot to the Bass
foot, and a **250 kΩ-A Bass pot** wired as a rheostat between the tap node and
a 6.8 kΩ foot resistor to ground. On layout page 2, each Bass pot leaves its
clockwise lug bare, wiring its wiper to the Treble 70 kΩ tap and its
counter-clockwise lug to the 6.8 kΩ foot. The Treble wiper feeds the 1 MΩ-A
Volume pot.

**Mixer and phase inverter (V4).** V1B and V2B each feed a **220 kΩ** mixing
resistor into a common node, coupled by 250 pF into the hot grid (pin 2) of a
12AX7 **long-tailed pair** (V4A on pins 1–3, V4B on pins 6–8). Plate loads are
82 kΩ · 5% (hot side) and 100 kΩ · 5% (cold side) off the +310 V rail, bridged
by a 100 pF capacitor. Both 1 MΩ grid leaks return to the tail junction below
an 820 Ω shared-cathode resistor. Below that junction, a 6.8 kΩ tail resistor
meets a 1.5 kΩ foot resistor to ground and a **56 kΩ** negative-feedback
resistor from the speaker output's hot line. The cold grid bypasses to that
feedback node through 0.1 µF · 200 V.

**Output stage (V5, V6).** Two 0.1 µF couplers drive a push-pull pair of
**6L6GC** tubes biased from the fixed −45 V supply through 220 kΩ · 5% grid
leaks. Cathodes (pins 1 and 8 tied on page 2) are grounded directly. Each
screen (pin 4) sits behind its own **470 Ω · 1 W** stopper (mounted to the
unused pin-6 socket lug on page 2) off node `A` (+364 V, past the `125C3A`
choke). The output transformer (`45217`) feeds a main shorting speaker jack
(whose contact grounds the secondary when unplugged) and a parallel external
speaker jack.

## Bias-vary tremolo (V3)

A 12AX7 provides the tremolo, built as a phase-shift oscillator (V3A, pins
1–3) direct-coupled to a cathode follower (V3B, pins 6–8):

- **Oscillator (V3A).** 470 kΩ plate load to node `A` (mounted across V3 pins
  1 and 6 on page 2), 4.7 kΩ cathode resistor bypassed by 25 µF · 25 V, and a
  three-stage phase-shift ladder (0.02 µF, 0.01 µF, 0.01 µF) returned through
  1 MΩ to the cathode, 1 MΩ to ground at the grid, and a **3.5 MΩ-RA Speed**
  rheostat in series with 100 kΩ to ground (page 2 straps the counter-clockwise
  lug to the wiper into the 100 kΩ resistor, with the clockwise lug on the
  0.02 µF / 0.01 µF junction). The chassis-mounted RCA tremolo pedal jack sits
  on the middle ladder node: closing the external footswitch shorts that node
  to ground to stop the oscillator.
- **Cathode follower (V3B).** Plate tied directly to node `A`, grid wired
  straight to V3A's swinging plate (pin 7 tied to pin 1 on page 2), 470 kΩ
  cathode load to ground. Its output runs through 220 kΩ and 0.1 µF into the
  clockwise lug of the **250 kΩ-A Intensity** pot, whose counter-clockwise lug
  sits on the −45 V bias supply. The wiper sends the modulating bias voltage up
  to the 6L6GC grid leaks and shunts high frequencies to ground through
  0.05 µF · 200 V.

Because neither half has a static resting point while oscillating, V3 is left
out of the DC simulation. It draws under 1 mA from node `A`, so leaving it out
does not meaningfully shift any voltage downstream.

## Power supply and bias

The power transformer (`125P6A`, 330–0–330 V AC high-voltage secondary printed
on page 2) feeds a **GZ34** full-wave rectifier. Its 5 V heater winding floats
at B+ on pins 2 and 8; the 6.3 V heater winding is centre-tapped to ground and
feeds the 6.3 V pilot light and all tube heaters. The mains side carries a 2 A
fuse in one lead, an SPST AC power switch in the other, and a two-position SPDT
ground switch connecting a 0.05 µF · 600 V capacitor from chassis ground to
either mains lead on the cord side. There is no standby switch.

Five **16 µF · 450 V** filter capacitors smooth the B+ rail:

- Two in parallel at the **+365 V** reservoir (which feeds the output
  transformer centre tap).
- One at **+364 V** (node `A`) after the **125C3A** filter choke.
- One at **+310 V** after a 10 kΩ · 1 W dropper (phase-inverter plates).
- One at **+275 V** after a second 10 kΩ · 1 W dropper (all four 7025 plates).

One leg of the high-voltage secondary (`GZ34` pin 4 on page 2) feeds the
fixed-bias supply: a **100 kΩ · 5%** series resistor, a solid-state diode
(cathode bar, marked `+`, toward the resistor; anode, marked `−`, toward the
negative rail), and a **43 kΩ · 5%** bleeder in parallel with a
**25 µF · 50 V** electrolytic capacitor (+ to ground) to produce **−45 V**.

## DC operating point vs. factory chart

The simulation drives only the choke's two ends (+365 V and +364 V) and the
−45 V bias line; the +310 V and +275 V rails and every stage voltage are
derived. Every printed reading agrees within 8.5%:

| Node | Role | Printed | Simulated | Diff |
| --- | --- | --- | --- | --- |
| +365 V | Reservoir / OT CT / 6L6GC plates (driven) | +365 V | +365.0 V | 0.0% |
| +364 V | Post-choke node A (driven) | +364 V | +364.0 V | 0.0% |
| +310 V | Phase-inverter rail (derived) | +310 V | +307.3 V | 0.9% |
| +275 V | Preamp rail (derived) | +275 V | +270.5 V | 1.6% |
| V1A / V2A plates | Normal / Bright input plates (pin 1) | +180 V | +176.5 V | 2.0% |
| V1A / V2A cathodes | Input cathodes (pin 3, 1.5 kΩ) | +1.3 V | +1.4 V | 8.5% |
| V1B / V2B plates | Normal / Bright recovery plates (pin 6) | +180 V | +180.3 V | 0.2% |
| Node B cathode | Shared V1B / V2B cathode (pin 8, 820 Ω) | +1.5 V | +1.5 V | 1.4% |
| V4A plate | PI hot plate (pin 1, 82 kΩ · 5%) | +225 V | +221.5 V | 1.6% |
| V4B plate | PI cold plate (pin 6, 100 kΩ · 5%) | +215 V | +213.8 V | 0.6% |
| V4 cathodes | Joined PI cathodes (pins 3 & 8) | +19 V | +18.0 V | 5.2% |
| V4 tail junction | Grid-leak return (below 820 Ω) | +17.3 V | +16.4 V | 5.3% |
| V5 / V6 screens | 6L6GC screens (pin 4, p. 2 only) | +363 V | +364.0 V | 0.3% |
| −45 V bias line | Fixed-bias feed to 220 kΩ leaks (driven) | −45 V | −45.0 V | 0.0% |

Neither page prints a voltage directly at the 6L6GC control-grid pins (pin 5).
At idle, the simulation predicts about **12.7 mA** per 6L6GC plate (~4.6 W at
+365 V).

The excluded tremolo bottle (V3) prints +190 V at V3A's plate (pin 1 / pin 7),
+1.7 V at its cathode (pin 3), +200 V at V3B's cathode (pin 8), and +364 V on
page 1 at V3B's plate (pin 6; page 2's figure on that lead has a slightly
blotted last digit reading +365 V or +364 V).

## Differences between page 1 and page 2

- **Bass potentiometer lugs (Normal and Bright).** Page 1 draws each 250 kΩ-A
  Bass pot with its wiper strapped to the 6.8 kΩ foot lug and the top end on
  the Treble 70 kΩ tap. Page 2 leaves each Bass pot's clockwise lug bare,
  wiring the wiper to the Treble 70 kΩ tap and the counter-clockwise lug to
  the 6.8 kΩ foot (the same variable resistance action).
- **Speed potentiometer strapping.** Page 1 draws `3.5M-RA` as a two-terminal
  variable resistor. Page 2 shows the exact strapping: counter-clockwise lug
  strapped to the wiper into the 100 kΩ resistor to ground, clockwise lug to
  the 0.02 µF / 0.01 µF junction.
- **Tremolo follower plate voltage.** Page 1 clearly prints **+364 V** at
  V3B's plate (tied to post-choke node `A`). Page 2's label on the lead to V3
  pin 6 has a slightly blotted last digit that reads **+365 V** (or +364 V).
- **6L6GC screen voltages.** Page 1 prints no voltage at the 6L6GC screen
  grids (only +364 V ahead of the stoppers). Page 2 prints **+363 V** at pin 4
  of both 6L6GC sockets and +364 V at the pin-6 tie lugs between them.
- **Tube pin assignments.** Page 1 omits pin numbers. Page 2 assigns every
  section (`V1A`–`V4A` on pins 1–3, `V1B`–`V4B` on pins 6–8; `GZ34` pins 2, 4,
  6, 8; `6L6GC` pins 1+8 grounded, pin 3 plate, pin 4 screen, pin 5 grid, and
  unused pin 6 as the screen-stopper tie point).
- **Filter pan and droppers.** Page 1 draws all five 16 µF · 450 V filter
  capacitors (two in parallel at +365 V), choke `TR2`, and both 10 kΩ · 1 W
  droppers. Page 2 shows only the harness leads entering the chassis grommet
  to the external filter cap pan.
- **NFB takeoff point.** Page 1 taps the 56 kΩ feedback resistor off the
  output-transformer hot line ahead of the speaker jacks; page 2 runs it from
  the `EXT. SPKR.` hot lug (the same electrical node).
- **Parts and ratings on one page only.** Transformer and choke part numbers
  (`TR1-125P6A`, `TR2-125C3A`, `TR3-45217`) and `CIRCUIT PATENT #2817708`
  appear only on page 1. The `330 V AC` HT secondary labels, the
  `AC CORD - 117 VOLTS AC` label, the `SPKR.` / `EXT. SPKR.` labels, and the
  200 V rating on the Intensity shunt capacitor (`".05 200"`) appear only on
  page 2.
