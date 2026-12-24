# 6G9-A — Blonde Tremolux-style

The 6G9-A is the blonde piggyback Tremolux after its shift from 6BQ5 output
tubes (on the original 6G9) to a pair of **6L6GC** beam-power tubes. It keeps
the **GZ34** rectifier and fixed, non-adjustable bias (−45 V), pairs them with
a **long-tailed-pair phase inverter** with negative feedback, and replaces the
tweed Tremolux's single tone knob with two full **Normal** and **Bright**
channels, each carrying Bass, Treble, and Volume controls.

All facts on this page come from the factory Fender "Tremolux" Model 6G9-A
drawing (code `H-FA`, schematic and layout pages). The production span
(1961–1963) and nominal 30 W rating come from the Mojotone/Ampwares Fender
field guide.

## Signal path

**Two independent channels.** Both channels take two input jacks wired through
two 68 kΩ stoppers over a single 1 MΩ grid leak hung from jack 1's tip. Each
input feeds one half of its own **7025** (a low-noise 12AX7): 100 kΩ plate
load, 1.5 kΩ cathode resistor bypassed by 25 µF · 25 V.

- **Normal channel (V1).** A 0.003 µF capacitor shunts V1A's 100 kΩ plate load
  to trim upper highs. After the tone stack and Volume control, V1B amplifies
  the signal back up with a 100 kΩ plate load.
- **Bright channel (V2).** V2A leaves its 100 kΩ plate load unshunted, and its
  1 MΩ-A Volume control carries a **47 pF** bright cap across its hot lug and
  wiper. V2B matches V1B with a 100 kΩ plate load.

Both recovery stages share one **820 Ω** cathode resistor bypassed by
25 µF · 25 V (node `B`), and neither draws a discrete grid leak: each grid
returns to ground through the wiper and track of its 1 MΩ-A Volume pot.

**Tapped-ladder tone stacks.** Each channel runs the blonde-era tapped tone
network between its two 7025 halves: a 100 kΩ slope resistor, a 250 pF treble
capacitor into the hot lug of a **350 kΩ Treble pot with a 70 kΩ tap** (no
taper letter printed on either page), a 0.005 µF bleed from the Treble pot's
cold lug to ground, a 0.1 µF capacitor from the slope foot to the 70 kΩ tap, a
second 0.1 µF capacitor from the slope foot to the Bass foot, a **250 kΩ-A Bass
pot** wired as a rheostat between the tap node and a 6.8 kΩ foot resistor to
ground. The Treble wiper feeds the 1 MΩ-A Volume pot.

**Mixer and phase inverter (V4).** V1B and V2B each feed a **220 kΩ** mixing
resistor into a common node, coupled by 250 pF into the hot grid of a 12AX7
**long-tailed pair**. Plate loads are 82 kΩ · 5% (hot side) and 100 kΩ · 5%
(cold side) off the +310 V rail, bridged by a 100 pF capacitor. Both 1 MΩ grid
leaks return to the tail junction below an 820 Ω shared-cathode resistor.
Below that junction, a 6.8 kΩ tail resistor meets a 1.5 kΩ foot resistor to
ground and a **56 kΩ** negative-feedback resistor from the speaker jack's hot
terminal. The cold grid bypasses to that feedback node through 0.1 µF · 200 V.

**Output stage (V5, V6).** Two 0.1 µF couplers drive a push-pull pair of
**6L6GC** tubes biased from the fixed −45 V supply through 220 kΩ · 5% grid
leaks. Cathodes are grounded directly. Each screen sits behind its own
**470 Ω · 1 W** stopper off node `A` (+364 V, past the `125C3A` choke). The
output transformer (`45217`) feeds a main switching speaker jack and an
external speaker jack.

## Bias-vary tremolo (V3)

A 12AX7 provides the tremolo, built as a phase-shift oscillator (V3A)
direct-coupled to a cathode follower (V3B):

- **Oscillator (V3A).** 470 kΩ plate load to node `A`, 4.7 kΩ cathode resistor
  bypassed by 25 µF · 25 V, and a three-stage phase-shift ladder (0.02 µF,
  0.01 µF, 0.01 µF) returned through 1 MΩ to the cathode, 1 MΩ to ground at
  the grid, and a **3.5 MΩ-RA Speed** rheostat in series with 100 kΩ to ground.
  The tremolo pedal jack interrupts the middle node to switch the oscillator
  off.
- **Cathode follower (V3B).** Plate tied directly to node `A`, grid wired
  straight to V3A's swinging plate, 470 kΩ cathode load to ground. Its output
  runs through 220 kΩ and 0.1 µF into the **250 kΩ-A Intensity** pot on the
  −45 V bias line. The wiper sends the modulating voltage up to the 6L6GC grid
  leaks and shunts high frequencies to ground through 0.05 µF · 200 V.

Because neither half has a static resting point while oscillating, V3 is left
out of the DC simulation. It draws under 1 mA from node `A`, so leaving it out
does not meaningfully shift any voltage downstream.

## Power supply and bias

The power transformer (`125P6A`, 330–0–330 V AC secondary printed on page 2)
feeds a **GZ34** full-wave rectifier. Its 5 V heater winding floats at B+ on
pins 2 and 8; the 6.3 V heater winding is centre-tapped to ground, and the
mains side carries a 2 A fuse, an AC power switch, a ground switch, and a
0.05 µF · 600 V mains-to-chassis capacitor.

Four **16 µF · 450 V** filter capacitors smooth the B+ rail:

- Two in parallel at the **+365 V** reservoir (which feeds the output
  transformer centre tap).
- One at **+364 V** (node `A`) after the **125C3A** filter choke.
- One at **+310 V** after a 10 kΩ · 1 W dropper (phase-inverter plates).
- One at **+275 V** after a second 10 kΩ · 1 W dropper (all four 7025 plates).

A tap on one leg of the high-voltage secondary feeds the fixed-bias supply: a
**100 kΩ · 5%** series resistor, a solid-state diode (bar end toward the
resistor), and a **43 kΩ · 5%** bleeder in parallel with a **25 µF · 50 V**
electrolytic capacitor (+ to ground) to produce **−45 V**.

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
| V1A / V2A plates | Normal / Bright input plates | +180 V | +176.5 V | 2.0% |
| V1A / V2A cathodes | Input cathodes (1.5 kΩ) | +1.3 V | +1.4 V | 8.5% |
| V1B / V2B plates | Normal / Bright recovery plates | +180 V | +180.3 V | 0.2% |
| Node B cathode | Shared V1B / V2B cathode (820 Ω) | +1.5 V | +1.5 V | 1.4% |
| V4A plate | PI hot plate (82 kΩ · 5%) | +225 V | +221.5 V | 1.6% |
| V4B plate | PI cold plate (100 kΩ · 5%) | +215 V | +213.8 V | 0.6% |
| V4 cathodes | Joined PI cathodes | +19 V | +18.0 V | 5.2% |
| V4 tail junction | Grid-leak return (below 820 Ω) | +17.3 V | +16.4 V | 5.3% |
| V5 / V6 screens | 6L6GC screens (p. 2 only) | +363 V | +364.0 V | 0.3% |
| V5 / V6 grids | Fixed-bias grids (driven) | −45 V | −45.0 V | 0.0% |

At idle, the simulation predicts about **12.7 mA** per 6L6GC plate (~4.6 W at
+365 V) — a cool Class AB idle point.

The excluded tremolo bottle (V3) prints +190 V at V3A's plate, +1.7 V at its
cathode, +200 V at V3B's cathode, and +364 V (page 1) or +365 V (page 2) at
V3B's plate.

## Differences between page 1 and page 2

- **Tremolo follower plate voltage.** Page 1 prints **+364 V** at V3B's plate
  (tied to post-choke node `A`). Page 2 prints **+365 V** at pin 6 of the
  tremolo 12AX7 socket.
- **6L6GC screen voltages.** Page 1 prints no screen voltages. Page 2 prints
  **+363 V** at pin 4 of both 6L6GC sockets (downstream of each 470 Ω · 1 W
  screen stopper) and +364 V at the pin-6 tie lug between them.
- **Parts and ratings on one page only.** Transformer and choke part numbers
  (`125P6A`, `125C3A`, `45217`) appear only on page 1. The 330 V AC HT
  secondary label, the 117 V AC mains label, the speaker and external speaker
  jack labels, and the 200 V rating on the Intensity shunt capacitor
  (".05 200") appear only on page 2.
