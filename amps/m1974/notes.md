# 1974 — British 18-watt 1974-style

Marshall's 18-watt practice combos of the mid-1960s — catalog numbers **1958**
(2×10″), **1973** (2×12″) and **1974** (1×12″) — share one non-reverb circuit.
This page documents that circuit from the archived sheet titled
*"18 WATT AMPLIFIER"* and lettered *"1958, 1973, 1974"*. The three numbers are
cabinet and speaker configurations of the same electronics, not three different
amplifiers.

The line sat beside the larger lead heads rather than on their plexi evolution:
three ECC83 bottles, a cathode-biased EL84 pair, an EZ81 rectifier, tremolo on
one channel, and no negative-feedback loop around the output stage. Marshall
dropped the 18-watt combos in 1967 in favour of the 20-watt successors.

## Circuit walkthrough (short form)

**Normal channel.** Two input jacks feed both halves of **V1** (ECC83) wired in
parallel — shared 100 kΩ anode load on the preamp rail, shared 820 Ω cathode
resistor with a 25 µF bypass, each grid returned through 1 MΩ. The paralleled
anode drives a per-channel **Tone** and **Volume** (both 500 kΩ) into the phase
inverter.

**Tremolo channel.** Its own input pair, gain stage and phase-shift oscillator
live in **V2** (ECC83), with **Speed** and **Intensity** on the panel and a
footswitch jack. That whole channel is outside the DC operating-point model on
this page: a running oscillator has no static operating point, and the gain
stage shares its supply node with it.

**Phase inverter.** An ECC83 **long-tailed pair** (**V3**) with matched 100 kΩ
anode loads, a shared 820 Ω cathode resistor over a 56 kΩ tail, and 470 kΩ grid
leaks returned to the tail junction. The Normal volume drives one grid; the
Tremolo volume arrives at the other side of the pair on the sheet.

**Output.** Two **EL84** pentodes, 8.2 kΩ grid stoppers, 470 kΩ grid leaks, and
100 Ω screen stoppers off the same rail as the output-transformer centre tap.
Bias is a single shared cathode resistor with a 50 µF bypass — one resistor for
the pair, no bias supply and no adjustment. There is no negative-feedback loop
from the speaker secondary.

**Power.** An **EZ81** rectifier off a 300-0-300 V secondary feeds a 32 µF
reservoir (the sheet circles +325 V), a 1.5 kΩ dropper to the
output/screen rail (circled +300 V), and an
8.2 kΩ dropper to the preamp rail (circled +280 V, 16 µF smoothed). Mains taps
run 200 / 220 / 240 V; a 0.05 µF · 600 V capacitor sits across the primary.

## Why it sounds the way it does

The paralleled first stage and the cathode-biased EL84 pair with no feedback
loop are most of the voice: the front end is already working hard at modest
volume, and the output stage is free to compress and bloom instead of stiffening
up. Tremolo is amplitude modulation on its own channel, not a shared phase-shift
vibrato of the Vox kind.

## A note on verification

The archived sheet prints three circled supply voltages and no tabulated
valve-pin chart, so there is no per-pin reference and no stated measurement
convention. The sheet also carries no readable factory date or drawing number;
identity and dating come from the archive that publishes it as the shared
1958 / 1973 / 1974 non-reverb circuit.

The shared EL84 cathode resistor — the amplifier's whole bias arrangement — is
lettered **1?0 Ω**: the middle digit is illegible on the archived copy and
matches neither the sheet's own 0s nor its 3s, so nothing from 100 Ω to 190 Ω
is ruled out. The netlist runs **130 Ω as a modelling value**, the preferred
value nearest the middle of that bracket; it is not a reading, and no sibling
amplifier is taken as evidence for it. The later redraw on the same archive
letters 125 Ω, which is corroboration only and does not fit the 1?0 pattern.
The bracket matters, so both ends are published (simulated at the driven
+300 V rail; plate dissipation per EL84, whose maximum is 12 W):

| Cathode resistor | Shared cathode | Plate current, each | Plate dissipation, each |
|---|---|---|---|
| 100 Ω | 9.86 V | 44.5 mA | 12.9 W — over the 12 W maximum |
| 130 Ω (modelling value) | 10.58 V | 36.8 mA | 10.7 W |
| 180 Ω | 11.42 V | 28.9 mA | 8.3 W |

No gated node moves across the bracket: the preamp rail stays at 277 V.

The circuit is therefore published as a **draft**. Its topology and the part
values the scan resolves are read from the archived sheet; its operating point
is not yet confirmed end to end against a published pin chart, and no factory
board-layout drawing was located for a machine-checked wiring claim.

The DC netlist covers the Normal channel, the phase inverter and the output
stage. The Tremolo bottle is declared excluded. The EZ81 supply ahead of the
driven +300 V rail is not simulated.
