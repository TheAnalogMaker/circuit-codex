# DR504 — Hiwatt Custom 50-style

The DR504 is the two-EL34 head of the Hiwatt line. This page is read from three
hand-drawn Hiwatt pages. The preamp and driver page is headed for the DR504,
DR405, DR103, DR201 and "ALL COMBO'S"; it shows no date. The output-stage and
power-supply pages cover the DR504 together with the SA112, SA115 and SA212
combos, and both are signed "HIWATT JULY 79".

## How this circuit differs from the four-input DR103 page

The DR103 entry on this site documents the early four-input amplifier from the
S/N 903 redraw. The DR504 pages describe a different preamp:

- **One input per channel** ("B" and "N"), with no 68 kΩ grid stoppers. Each is
  drawn as a single open terminal; the jacks themselves are not shown.
- **V1** still pairs 220 kΩ plate loads over a single shared 1.5 kΩ cathode
  resistor, bypassed by 100 µF · 6.3 V. "C1" on the page names the link between
  the two cathodes. The Normal channel's coupling capacitor grows from 10 nF to
  **22 nF** (Brilliant stays 1000 pF).
- **V2 is a common-plate dual-triode mixer**, not a gain stage into a cathode
  follower. Both V2 plates share one 100 kΩ load; the Brilliant half sits on a
  1 kΩ cathode bypassed by 0.047 µF · 160 V, and the Normal half sits on an
  unbypassed 1 kΩ cathode.
- **The tone stack is driven straight from V2's common plate**, with no cathode
  follower ahead of it. It uses a 100 kΩ slope resistor feeding two 0.047 µF
  capacitors (one to the middle/bass junction, one to ground), a 1000 pF and
  220 pF treble branch with a 220 kΩ shunt around a 220 kΩ linear treble pot, a
  22 kΩ step down to a 100 kΩ linear middle rheostat bypassed by 1000 pF, and a
  470 kΩ log bass rheostat. The treble wiper feeds a **22 kΩ** resistor into a
  **220 kΩ log master volume**.
- **V3** is a 100 kΩ / 1.5 kΩ unbypassed driver (V3A) beside a cathode follower
  (V3B) whose grid takes no signal: it sits on a **1 MΩ / 220 kΩ** divider
  from rail A (the lower resistor is marked "R1", with a note giving 180 kΩ for
  the DR405), and its cathode, 220 kΩ to ground, is a steady DC reference for
  the phase inverter.
- **V4's two grids hang from that reference.** V3A's plate drives V4A's grid
  directly through **0.047 µF**; a **100 kΩ** resistor runs from that same grid
  to V3B's cathode as its grid leak. V4B's grid returns to V3B's cathode through
  **1 MΩ** and is tied to the feedback junction by 0.1 µF.
- **Presence and feedback** off the feedback junction use **470 Ω** from the
  100 kΩ linear presence wiper to ground, **0.1 µF** back to the junction, and
  **470 Ω** with 0.01 µF in the shunt leg. The page does not print which way the
  control turns. We draw clockwise as the 0.1 µF end, because that end shunts the
  highs out of the feedback and makes the amp brighter; the 0.001 µF end takes
  them off V3A's plate.
- **Preamp droppers** drop from the earlier 47 kΩ / 22 kΩ chain to two **10 kΩ ·
  1 W** resistors.
- **The output stage** runs **two EL34s** with 22 kΩ grid stoppers, 100 kΩ grid
  leaks to the −36 V bias line, and **1 kΩ · 5 W** screen stoppers straight off
  HT2. The output transformer has 8 Ω and 16 Ω taps, with feedback from 16 Ω.
  The page names two Partridge numbers, **TG 6556** and **TH 7551**, and does
  not say which one the DR504 uses.
- **The power supply** uses a **Partridge TH 7550** mains transformer (350 V–0–350 V
  secondary with a 1 A HT fuse on the centre tap) and a **full-wave
  centre-tapped rectifier of two BYX94 diodes** instead of a four-diode bridge.
  Two 220 µF · 350 V reservoir caps in series with 220 kΩ balancing resistors
  feed the standby switch and **460 V** at HT1. A 100 Ω · 5 W dropper produces
  HT2, and a 1 kΩ · 1 W dropper produces HT3, filtered by a dual 50+50 µF ·
  450 V can stacked on a 220 µF · 350 V can with two 220 kΩ balancing resistors.
  Fixed bias (**−36 V**) is tapped off the lower 350 V AC leg through a
  **110 kΩ · 1 W** resistor, a reversed **BYX94** diode, a 27 kΩ bleeder and a
  100 µF · 63 V filter capacitor whose positive lead goes to ground.
- **On the mains side** a two-pole switch breaks both L and N. Fused L goes to a
  voltage selector with 245, 225, 117 and 105 V taps, and the neon sits between
  the 245 V end of the primary and neutral. Our schematic letters the selector
  instead of drawing it. The page draws the 105 V tap on the neutral end of the
  winding, which looks like a drafting slip.

Three extras marked for the SA212 combo only — a 0 dBm slave output (3.9 kΩ and
100 Ω off 16 Ω), a mains polarity switch with a 0.047 µF earth capacitor, and a
standby neon with a 220 kΩ resistor — are left off the schematic and recorded in
the parts list.

## What the pages leave open

- **Negative-feedback resistor.** The preamp page is cut off at its right edge.
  Only a "1" and part of a round digit survive, so 10 kΩ and 100 kΩ would both
  fit. The **10 kΩ** used here is an assumption, taken from the DR103 S/N 903
  drawing.
- **Which plate drives which output valve.** The two drive lines lose their
  subscripts at the same edge. The 91 kΩ plate runs to the upper line and the
  82 kΩ plate to the lower one, and the output page puts D1 above D2, so this
  page pairs 91 kΩ with D1 (V5) and 82 kΩ with D2 (V6). That rests on position
  alone. No winding phase is marked either, so the pages do not prove the
  feedback phase.
- **V4 valve type.** The preamp page boxes ECC83 above all four preamp valves,
  and this page follows it. The DR103 documents specify ECC81 (12AT7) for V4;
  with an ECC81 the simulated plates move from 324.1 / 318.9 V to 318.6 /
  315.3 V and the shared cathode from 70.5 V to 73.0 V, with the rest of the
  preamp nearly unchanged.
- **Preamp filter capacitors.** C21 and C22 share one label, "16-32u 450V". It
  may mean a range, or one 16 µF and one 32 µF section; it does not say which
  is which.
- **Master volume.** The pot is lettered 220 kΩ log. A separate "47K?" query
  stands beside the control's name.
- **Pin numbers.** None are printed. The pins on our schematic, and which half
  of each double triode does which job, are our assignment.
- **Wattages.** On the preamp page only the two 10 kΩ droppers carry one. The
  pages do not print the amplifier's output power.
- **Not drawn at all:** input jacks, heater wiring, the wiring of the output
  jacks and of the 8 / 16 Ω selector.
- **Date.** No introduction year is printed, so the era range follows the
  Reeves-era bracket (1969–1981). The circuit itself is documented for July
  1979; earlier DR504s may differ.

## Operating point

The pages print 460 V at HT1 and −36 V on the bias rail, and no valve-pin
voltages. Both printed figures are driven directly in the simulation, so nothing
below checks the circuit against a factory voltage. The other rows follow from
the drawn dropper chain:

| Node | Simulated (DR504) | DR103 (S/N 903, assumed 480 V) |
|---|---:|---:|
| HT1 (plates) | 460.0 V (printed) | 480.0 V (assumed) |
| HT2 (screen feed) | 457.8 V | 477.1 V |
| HT3 (PI rail) | 449.4 V | 469.5 V |
| BP4 (V2 rail) | 394.6 V | 330.2 V |
| BP5 (rail A: V1, V3) | 362.8 V | 280.6 V |
| V1A / V1B plates | 215.3 V | 162.6 V |
| V1 shared cathode | 2.01 V | 1.61 V |
| V2 common plate | 165.3 V | 173.8 V (V2B) |
| V3A driver plate | 239.3 V | 195.4 V (V3B) |
| V3B grid / cathode | 65.4 V / 68.7 V | 69.8 V / 72.1 V |
| PI plates (82 kΩ / 91 kΩ) | 324.1 V / 318.9 V | 332.2 V / 328.8 V |
| PI cathode / junction | 70.5 V / 5.34 V | 76.6 V / 5.81 V |
| EL34 screen (after stopper) | 451.8 V | 467.2 V |

The DR103 column has an ECC81 phase inverter. The higher V1 and driver plate
voltages on the DR504 reflect its smaller 10 kΩ + 10 kΩ preamp droppers,
compared with the 47 kΩ + 22 kΩ chain on the S/N 903 drawing.

At the printed −36 V bias and 451.8 V screen, the site's single-anchor EL34
model (fitted at a 250 V screen) predicts **96.6 mA** plate current per valve
(**44.4 W** dissipation against the 25 W design-centre limit) and **6.1 mA**
screen current per valve (dropping 6.1 V across each 1 kΩ · 5 W stopper). That
is the same high-screen extrapolation artefact documented on the DR103 page, not
a measurement of the amplifier. No factory board-layout drawing was read for
this entry.
