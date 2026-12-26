# AC10 Amplifier No. 3 — British-style AC10 (JMI OS/008)

Drawn by The Jennings Organ Co. on **9 September 1960** as *"AC/10 AMPLIFIER Nº 3.
(CIRCUIT) OS/008"*, this circuit became the final and longest-running JMI AC10,
built in single-10 combo, 2×10 Twin and head forms into 1966. Two revisions are
logged in the sheet's modification box: Issue 2 (7 September; the year is worn, 1962
or 1964) added 160 V and 115 V primary taps, and Issue 3 (14 September 1964) added
the annotated DC working voltages directly alongside the valves and rails. It shares
its six-valve complement (`EF86`, `ECF82`, `ECC83`, two `EL84` and `EZ81`) with the
earlier [AC15 Second Circuit (OS/005)](/amps/ac15-second/), moving the small tremolo
parts from a plug-in box onto the main circuit and replacing the per-channel tone
controls with a single post-inverter Top Cut control labelled **Tone**.

## Circuit walkthrough

**Tremolo channel (EF86 preamp and anode-injected LFO).** Two switched 1/4 in
jacks ground their respective inputs when unplugged and feed 220 kΩ mixing
resistors onto a 1 MΩ grid leak at the `EF86` control grid (pin 9). The pentode
works into a 470 kΩ anode load off the +255 V preamp rail, with suppressor grid
pin 8 tied to cathode pin 3 over a 1.5 kΩ resistor bypassed by 25 µF (12 V).
The screen grid (pin 1) sits on a 750 kΩ / 150 kΩ voltage divider whose lower
leg returns to chassis through the 500 kΩ linear **Tremolo Amplitude** variable
resistor shunted by 0.1 µF. Lowering the resistance pulls the screen grid down
from 80 V (`MIN.`) to 40 V (`DEPTH MAX.`), raising the quiescent anode voltage
from 60 V (`MIN.`) toward 160 V (`MAX.`) and deepening the modulation swing.

The pentode half of the **ECF82** (`V2A`, pins 2, 3, 6 and 7) forms a
three-stage RC phase-shift oscillator around a 220 kΩ anode load (150 V) and a
330 kΩ / 100 kΩ screen divider (45 V). Three 0.01 µF capacitors close the loop
from anode pin 6 back to control grid pin 2 over three shunt legs: 470 kΩ in
series with the 2 MΩ linear **Tremolo Speed** variable resistor on leg 1, 1 MΩ
returned through the external SPST **On-Off Tremolo Footswitch** on leg 2
(opening the switch breaks the phase-shift network and halts oscillation), and
1 MΩ straight to chassis on leg 3. Crucially, `V2A`'s cathode (pin 7, internally
tied to its suppressor and shield) is not grounded directly — it runs across to
the `EF86`'s 1.5 kΩ / 25 µF cathode network, so both pentodes share that +2 V
cathode node. The oscillator's anode output passes through a 330 kΩ / 0.05 µF /
330 kΩ low-pass filter directly onto the `EF86` anode. Because that sub-audio
swing rides alongside the guitar signal, three
0.005 µF / 1 MΩ high-pass stages and a fourth 0.005 µF capacitor strip out
oscillator thump before the 500 kΩ log **Tremolo
Volume** pot and a 0.01 µF coupler into the upper grid (pin 7) of the phase
inverter.

**Normal channel (ECF82 triode half).** The triode half of the same
**ECF82** (`V2B`, pins 1, 8 and 9) serves as the Normal channel preamp. Two
switched 1/4 in jacks feed 220 kΩ mixing resistors and a 1 MΩ grid leak into
pin 9; the triode runs with a 220 kΩ anode load (40 V) and an 820 Ω cathode
resistor (1 V) bypassed by 25 µF (12 V). A 0.022 µF capacitor couples into the
500 kΩ log **Normal Volume** pot and a 0.01 µF capacitor feeds the lower grid
(pin 2) of the phase inverter.

**Phase inverter and Tone Cut.** An `ECC83` (`12AX7`) long-tailed pair mixes
the two channels at opposite grids without global negative feedback. Matched
100 kΩ (5%) anode loads sit on the +280 V rail (230 V at pins 6 and 1), both
1 MΩ grid leaks return to the tail junction, and the tied cathodes (pins 8 and
3, 65 V) bias through 1.2 kΩ above a 47 kΩ tail. Twin 0.05 µF capacitors couple
to the output grids, with the amplifier's single **Tone** control — a 250 kΩ
log variable resistor in series with 0.005 µF — bridged differentially across
the two post-coupler `EL84` grid-drive lines to roll off highs equally for both
channels.

**Output stage and output transformer.** Twin cathode-biased **EL84** pentodes
receive drive through 220 kΩ (10%) grid leaks and 1.5 kΩ grid stoppers. Their
screen grids (pins 9) tie straight to the +305 V post-choke rail, while their
anodes (pins 7, printed 305 V) connect to the output transformer through 100 Ω
anode stoppers. One shared 130 Ω (8 W) cathode resistor bypassed by 50 µF
(50 V) sets the output bias (printed 11 V). The output transformer specifies an
**8 kΩ anode-to-anode** primary impedance with 15 Ω, 8 Ω and earthed 0 Ω
secondary taps.

**Power supply.** The mains transformer provides 245 / 225 / 205 / 160 / 115 V
primary taps (drawn linked at 225 V) behind a two-pole mains switch, an earthed
electrostatic shield, a 6.3 V (3 A) heater winding and a 300-0-300 V (120 mA) HT
secondary feeding an **EZ81** full-wave rectifier. A dual 16+16 µF (450 V)
electrolytic flanks an 8 H (120 mA) choke between the +320 V reservoir and the +305
V post-choke rail. Two separate **22 kΩ** dropping resistors, each decoupled by 8 µF
(500 V), branch off the +305 V rail: one feeds the phase inverter (+280 V), the
other the preamp and tremolo oscillator (+255 V). One side of the heater line is
earthed at the `ECF82` (pin 4), and the earth pin of the mains connector goes to
chassis.

## Operating point and scope

The DC model drives the post-choke rail (`BP1`) at its printed **+305 V** and
derives every downstream node. Eleven of the thirteen single-figure voltages printed
at these nodes on OS/008 come out within 18% of the sheet. The other two are the
preamp cathodes, printed as a round 1 V and 2 V, which come out 21 to 23% low:

- **Phase-inverter rail and stage:** `BPP` settles at **277.8 V** (vs. 280 V, 0.8%
  off), both `12AX7` anodes at **215.9 V** (vs. 230 V, 6.1% off) and the shared
  cathode at **59.6 V** (vs. 65 V, 8.3% off) over a 58.1 V tail junction. The
  printed figures do not quite fit each other: 280 V falling to 230 V across each
  100 kΩ load is 1 mA in all, which puts about 48 V across 1.2 kΩ + 47 kΩ, not 65 V.
  An error of about 3% in each of the two higher readings is enough to explain it.
- **Output stage:** each `EL84` draws 37.6 mA of anode current and 3.9 mA of screen
  current, settling at **301.2 V** on the anodes behind the 100 Ω stoppers (vs. 305
  V, 1.2% off; 10.9 W plate dissipation per valve). OS/008 prints the same 305 V
  before and after those resistors, so its anode figure ignores that small drop. The
  pair settles at **10.8 V** across the shared 130 Ω cathode resistor (vs. 11 V,
  1.9% off).
- **Normal channel (`V2B`):** the `ECF82` triode sits at **38.9 V** anode (vs.
  40 V, 2.7% off) and **0.77 V** cathode (vs. a rounded 1 V, 22.6% off).
- **Tremolo channel (`V1`) and oscillator (`V2A`):** the model leaves the
  footswitch open, as OS/008 draws it. The oscillator is then stopped and `V2A`
  has steady voltages. The two valves share a cathode resistor and are joined
  through the 330 kΩ / 330 kΩ filter, so they are solved together. At minimum
  depth `BPR` sits at **246.6 V** (vs. 255 V), `V1`'s screen at **79.2 V**
  (vs. 80 V), its anode at **55.9 V** (vs. 60 V), and the shared cathode at
  **1.59 V** (vs. a rounded 2 V, 20.5% off). At maximum depth the screen falls to
  **41.7 V** (vs. 40 V) and the anode rises to **185 V** (vs. 160 V). `V2A` sits
  at **137.5 V** anode (vs. 150 V) and **52.9 V** screen (vs. 45 V). OS/008 does
  not say whether its readings were taken with the tremolo running.

## Reading notes on OS/008

- **Unprinted ratings and hardware.** OS/008 prints no reference designators,
  no mains fuse or pilot lamp, no transformer maker or part numbers, no
  film-capacitor working voltages, and no resistor wattages apart from the
  130 Ω · 8 W `EL84` cathode resistor. Nothing unprinted is invented in the
  parts list.
- **Mains switch.** The sheet letters it *"D.P.D.T. MAINS SWITCH"* but draws each
  of the two poles with a single throw. One pole feeds the tap selector and the
  other the 0 V end of the primary; the sheet does not mark live or neutral.
- **Control directions.** OS/008 marks no clockwise end on any of the five
  potentiometers. The drawn directions are our reading: clockwise is louder on
  both Volumes, brighter (higher series resistance, less treble cut) on **Tone**,
  faster (less resistance) on **Tremolo Speed**, and deeper (less resistance,
  lower `EF86` screen voltage) on **Tremolo Amplitude**. OS/008 draws Tone, Speed
  and Amplitude as plain variable resistors, so which end lug joins the wiper is
  also our choice. The sheet letters this control Tone, not Cut; a player used to a
  Cut knob may expect it to work the other way round.
- **Dates.** Several figures in the title block are broken. We read 9-9-60 and,
  for Issue 3, 14-9-64; the Vox AC30 history archive gives the same 1960 date and
  September 1964. The last figure of the Issue 2 date could be a 2 or a 4.
- **Comparison with the redraw NO V-1-3.** A second drawing of the same circuit,
  lettered *"VOX AC-10 AMPLIFIER"* with American tube numbers in brackets, confirms
  the shared `ECF82` pin-7 / `EF86` cathode connection, the two 22 kΩ HT droppers
  off the +305 V rail, the switched input jacks, the anode-injected LFO bridge and
  which channel drives which half of the `ECC83`. It differs in capacitor values
  (0.0047 µF and 0.047 µF for OS/008's 0.005 µF and 0.05 µF), a 200 Ω · 5 W
  resistor ahead of the reservoir, a 5 H choke in place of 8 H, a 0.05 µF · 800 V
  capacitor from the switched mains lead to ground, and a pilot lamp. It also prints
  the `EF86` screen as 40 V to 30 V, where OS/008 has 40 V and 80 V; the resistor
  values support 80 V. Every value here follows JMI OS/008.
