# S6424 — Supro S6424 Dual-Tone-style

The Supro **S6424 Dual-Tone** is Valco's mid-1960s two-channel **6973** combo:
three 12AX7s, a cathode-biased pair of 6973 beam power tubes, a 5Y3 rectifier,
cathode-modulated tremolo on channel 2, and a single 12-inch 8 Ω speaker
(Valco part `550-29`). Unlike the closely related Valco **6161** — whose two
channels share a single treble-cut tone knob and whose factory drawing carries
no voltages — the factory **"Supro Model S6424"** schematic gives each channel
its own independent **Volume** and **Tone** controls and prints **16 DC node
voltages** directly on the sheet.

## Circuit walkthrough

**Inputs and dual 12AX7 preamp (V1).** Each channel has a **HIGH** and **LOW**
input jack pair (`J1`/`J2` on channel 1, `J3`/`J4` on channel 2). The HIGH jack
couples through a 0.005 µF capacitor (`C1`, `C5`); the LOW jack enters through a
100 kΩ series resistor (`R1`, `R12`) and uses a switching jack whose normalling
contact grounds that resistor when no plug is inserted. Plugging into HIGH with
LOW empty therefore works 0.005 µF against 100 kΩ ‖ 470 kΩ (~82.5 kΩ), rolling
off low frequencies below roughly 385 Hz, whereas plugging into LOW opens the
ground shunt and feeds the grid full-range through a 100 kΩ / 470 kΩ pad. Both
triodes carry 2.2 kΩ grid stoppers (`R3` on pin 7, `R10` on pin 2) and 270 kΩ
plate loads (`R5`, `R7`) fed from individual 100 kΩ / 0.05 µF decoupling
networks (`R6`/`C2` and `R8`/`C3`) off the 290 V rail.

Channel 1 (`V1A`, pins 6/7/8) runs an **unbypassed** 2.2 kΩ cathode resistor
(`R4`, printed 1.2 V) and couples straight to its Volume control through a
single 0.005 µF capacitor (`C11`). Channel 2 (`V1B`, pins 1/2/3) shares its
1.5 kΩ cathode resistor (`R9`, bypassed by `C4` 35 µF / 50 V, printed 2.4 V)
with the tremolo cathode follower (`V3B`) via node `C`, and passes through a
**two-stage high-pass filter** (`C13` 0.005 µF, `R24` 270 kΩ to ground, `C14`
0.005 µF) before its Volume control — attenuating the slow tremolo
swing at `V1B`'s plate before it reaches the mixer.

**Dual Volume, Dual Tone and mixer.** Each channel has its own 500 kΩ Volume
pot (`R25`, `R26`) bridged from top to wiper by a 500 pF bright cap (`C12`,
`C16`), followed by its own three-terminal 500 kΩ **Tone** pot (`R27`, `R28`)
whose top lug takes the Volume wiper and whose bottom lug bleeds treble to
ground through 0.0033 µF (`C15`, `C25`). The two Tone wipers sum through 270 kΩ
mixing resistors (`R29`, `R30`) onto `V2` pin 2, where a fixed 500 pF capacitor
(`C17`) shunts high frequencies to ground.

**Paraphase phase inverter (V2).** The first half (`V2A`, pins 1/2/3) is a
standard gain stage with a 270 kΩ plate load (`R33`) and a 2.2 kΩ cathode
(`R31`) bypassed by 0.05 µF (`C18`); its plate drives the upper 6973 (`V4`)
through `C19` (0.01 µF). The inverted half (`V2B`, pins 6/7/8) taps `V4`'s grid
through the **270 kΩ / 12 kΩ paraphase divider** (`R35`/`R36`, ratio 12/282 ≈
1/23.5) and runs an **unbypassed** 3.9 kΩ cathode (`R32`) on a 270 kΩ plate
load (`R34`), holding its gain down; the pair balances if that
half's gain comes to about 23.5×, the inverse of the divider.
Its plate drives the lower 6973 (`V5`) through `C20` (0.01 µF) over a 470 kΩ
grid leak (`R37`).

**Output stage (V4, V5).** Two **6973** beam power tubes share a single 250 Ω,
7 W cathode bias resistor (`R38`) bypassed by 35 µF / 50 V (`C21`), with no
fixed bias supply and no negative-feedback loop around the output transformer
(`T1`, part `6487`). Plates take 350 V (printed) through `T1`'s primary from
the 352 V reservoir (`C22c`), and screens sit on their own node (`C22b`,
printed 350 V) behind `R40` (1 kΩ, 1 W). With the cathodes at 23 V that is
327 V from screen to cathode, just inside RCA's 330 V design maximum. The
plates have no such margin: 23 V across 250 Ω is 92 mA for the pair, or 46 mA
per tube including screen current. The simulation puts about 45 mA of that in
each plate, roughly 14.6 W against a 12 W rating.

**Tremolo (V3).** Half of `V3` (`V3A`, pins 6/7/8) is a three-section RC
phase-shift oscillator (`C6` 0.03 µF, `C7` 0.02 µF, `C8` 0.01 µF; `R15` 1 MΩ,
`R17` 1.5 MΩ; `R13` 100 kΩ + `R14` 500 kΩ **Speed** rheostat). Its output
couples through `C9` (0.005 µF) and `R20` (1 MΩ, shunted by `C24` 0.02 µF to
ground) into the insulated closed-circuit **Tremolo Foot Switch** jack (`J5`)
and series defeat switch (`SW2`). The jack's sleeve
and its switch contact both sit on the `R20`/`C24` node, not on chassis, so the
path is closed with nothing plugged in. From `SW2` it runs through `R23` (2.2 MΩ) to the 500 kΩ
**Intensity** rheostat (`R22`, shunted by `C10` 0.05 µF) and `R21` (2.2 kΩ)
into `V3B` pin 2. `V3B` (pins 1/2/3) has its plate tied straight to the 290 V
rail and its cathode tied directly to channel 2's cathode node `C` (`V1` pin 3),
so swinging `V3B`'s cathode current varies `V1B`'s bias and gain at the LFO
rate.

**Power supply (V6, T2).** Power transformer `T2` (`3693`, 117 V AC 60 Hz
primary with `SW1` on/off switch, 2 A fuse, mains neon pilot and `C23` 0.01 µF
line-to-chassis capacitor) drives a `5Y3` (`V6`) into a three-section filter can
`C22`: `C22c` (20 µF / 450 V, 352 V reservoir), `R40` (1 kΩ, 1 W) to `C22b`
(10 µF / 450 V, 350 V screens), and `R39` (15 kΩ) to `C22a` (10 µF / 450 V,
290 V preamp/inverter/tremolo rail). Unlike the Valco 6161 (which elevates its
heater centre tap to the 6973 cathode), the S6424 drawing explicitly grounds
the 6.3 V heater winding's centre tap to chassis.

## Factory S6424 vs. the 1624T redraw

A third-party redraw of the Supro **1624T**
(`Drawn by Ryan@ClassicTubeAmps.com`) shares the S6424's output stage,
paraphase inverter, supply chain and cathode-modulated tremolo. The factory
S6424 sheet never mentions the 1624T, so these differences may belong to the
amplifier or to the redraw:

1. **Two Tone controls vs. one:** the factory S6424 has separate 500 kΩ Tone
   controls (`R27`, `R28`) with 0.0033 µF capacitors (`C15`, `C25`) on each
   channel ahead of the 270 kΩ mixing resistors; the 1624T redraw draws a single
   shared Tone pot with 0.005 µF after the mixer.
2. **Channel 1 grid stopper:** the factory S6424 draws `R3` (2.2 kΩ) into `V1`
   pin 7; the 1624T redraw omits it.
3. **Tremolo output coupler:** the factory S6424 prints `C9` as `.005`
   (0.005 µF); the 1624T redraw prints `.05U`.
4. **Output cathode resistor:** the factory S6424 prints `R38` as `250/7-WATT`
   (250 Ω, 7 W); the 1624T redraw letters it `250K 7W`, which cannot be right for a
   shared cathode resistor.
5. **Mains furniture and pot tapers:** the factory S6424 draws `NEON`, `C23`
   (0.01 µF line cap) and prints no pot tapers, whereas the 1624T redraw omits
   the pilot and line cap and adds taper letters (`500KA`/`500KL`).
6. **Switch across the output grids:** the 1624T redraw draws a switch that
   bridges the two 6973 grids; the factory S6424 has none.

Every value and connection on this page follows the factory S6424 drawing.

## Voltages and what stays open

Only one factory page was found for this circuit, a schematic with no layout.
The simulation holds the reservoir (`C22c`) at the printed 352 V and derives the
rest through the drawing's own resistors.
Eleven derived nodes land within 10.6 % of the printed voltages, nine of them
within 5.4 %.
The 350 V at the plates agrees by construction, because the transformer's
winding resistance is an estimate made from that figure. The tremolo oscillator
`V3A` (printed 140 V plate, 0.6 V cathode) is not simulated. By the printed
figures it draws about 0.56 mA, 8 V across `R39`, which is more than enough to
explain the preamp rail reading 296.2 V against 290 V.

Two printed figures do not fit together: 352 V and 350 V either side of `R40`
allow 2 mA, while the 60 V across `R39` takes 4 mA through `R40` before any
screen current. The simulated screen node, 343 V, shows the larger drop.

The drawing prints no date, output power, pot tapers or resistor tolerances.
The 16 W on this page was measured on a 1965 Supro 1624T, not on an S6424. The
numeral at `V4`'s plate looks like a 3; it is read as 9, the pin printed at
`V5`'s plate, because 3 is already lettered at the grid.
