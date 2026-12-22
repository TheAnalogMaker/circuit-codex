# DR504 — Hiwatt Custom 50-style

The DR504 is the 50-watt head of the Hiwatt line: two EL34s behind the same
four-valve preamp and driver family as the 100-watt DR103, 200-watt DR201 and
400-watt DR405. One of the three July 1979 sheets read for this page prints that
relationship right in its title block: "HIWATT PREAMP AND DRIVE", covering
"DR504 DR405 DR103 DR201 ALL COMBO'S". The output-stage and power-supply sheets
are shared between the DR504 head and the 50-watt SA112, SA115 and SA212
combos.

## How this revision differs from the four-input DR103 page

The DR103 entry on this site documents the early four-input amplifier from the
S/N 903 redraw. The July 1979 DR504 sheets describe a different, later preamp
with one input per channel and several circuit changes:

- **One input jack per channel** ("B" and "N"), with no 68 kΩ grid stoppers
  drawn.
- **V1** still pairs 220 kΩ plate loads over a single shared 1.5 kΩ cathode
  resistor (linked by a "C1" arrow) bypassed by 100 µF · 6.3 V. The Normal
  channel's coupling capacitor grows from 10 nF to **22 nF** (Brilliant stays
  1000 pF).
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
  (V3B) whose grid is DC-biased straight from rail A through a **1 MΩ / 220 kΩ**
  divider (the lower resistor is marked "R1", with a note "R1 180K DR405").
  V3B's cathode (220 kΩ to ground) ties directly to the V4A phase-inverter grid.
  Audio from V3A's plate reaches that same node through a **0.047 µF** capacitor
  and a **100 kΩ** series resistor. Because V3B's grid holds a steady DC
  voltage, V3B presents a low AC impedance at its cathode — simulating that
  stage alone shows V3A driving its plate at roughly 19× gain, attenuated by the
  100 kΩ series resistor down to roughly 0.28× at V4A's grid, before the phase
  inverter brings the signal back up to roughly 4.3× / 4.2× (relative to V3A's
  grid) at the two output grids.
- **Presence and feedback** off the feedback junction use **470 Ω** from the
  100 kΩ linear presence wiper to ground, **0.1 µF** back to the junction, and
  **470 Ω** with 0.01 µF in the shunt leg.
- **Preamp droppers** drop from the earlier 47 kΩ / 22 kΩ chain to two **10 kΩ ·
  1 W** resistors, with filter capacitors marked **"16-32u 450V"**.
- **The output stage** runs **two EL34s** with 22 kΩ grid stoppers, 100 kΩ grid
  leaks to the −36 V bias line, and **1 kΩ · 5 W** screen stoppers straight off
  HT2. The output transformer is a **Partridge TG 6556 / TH 7551** with 8 Ω and
  16 Ω taps (feedback from 16 Ω).
- **The power supply** uses a **Partridge TH 7550** mains transformer (105,
  117, 225 and 245 V primary taps; 350 V–0–350 V secondary with a 1 A HT fuse on
  the centre tap) and a **full-wave centre-tapped rectifier of two BYX94
  diodes** instead of a four-diode bridge. Two 220 µF · 350 V reservoir caps in
  series with 220 kΩ balancing resistors feed the standby switch and **460 V**
  at HT1. A 100 Ω · 5 W dropper produces HT2, and a 1 kΩ · 1 W dropper produces
  HT3, filtered by a dual 50+50 µF · 450 V can stacked on a 220 µF · 350 V can
  with two 220 kΩ balancing resistors. Fixed bias (**−36 V**) is tapped off the
  lower 350 V AC leg through a **110 kΩ · 1 W** resistor, a reversed **BYX94**
  diode, a 27 kΩ bleeder and a 100 µF · 63 V filter capacitor.

Three combo-only annotations marked "SA212" appear on the output and supply
sheets — a 0 dBm slave output (3.9 kΩ and 100 Ω off 16 Ω), a mains polarity
switch with a 0.047 µF earth capacitor, and a standby neon with a 220 kΩ
resistor. They are omitted from the DR504 head schematic and recorded in the
parts list.

## Discrepancies, faded text and unprinted values

- **V4 valve type.** The July 1979 preamp sheet literally boxes "ECC83" above
  all four preamp valves, including V4. The DR103 specification page, the S/N
  903 drawing and the early-1970s layout all specify **ECC81** (12AT7) for V4,
  and this page models V4 as ECC81. Substituting ECC83 in simulation shifts
  the phase-inverter plates slightly (from 318.6 / 315.3 V to 324.1 / 318.9 V)
  and its shared cathode from 73.0 V to 70.5 V, leaving the rest of the preamp
  nearly unchanged.
- **Ranged, clipped and faded markings.** C21 and C22 print the range
  "16-32u 450V" rather than a single value. On the negative-feedback resistor,
  only "10…" is legible on the faded scan; 10 kΩ is used here to match the
  DR103 drawings. The top-right HT rail label on page 1 clips after "HT", and
  the "V" of C11's "160V" rating clips at the scan edge. A faint "47K?" appears
  beside the "MASTER VOL" text below the clearly drawn 220 kΩ log pot. The
  100 µF · 6.3 V rating on C1 has a slightly overwritten zero.
- **No resistor wattages on the preamp page**, except for the two 10 kΩ · 1 W
  droppers.
- **No introduction year** is printed on the sheets, so the era range follows
  the Reeves-era bracket (1969–1981).

## Operating point and verification status

This circuit is a **draft**. The July 1979 sheets print 460 V at HT1 and −36 V
on the bias rail, with no tabulated valve-pin voltage chart. Both printed
figures are driven directly in the simulation, and downstream rails and stage
voltages follow the drawn dropper chain:

| Node | Simulated (DR504, V4 = ECC81) | DR103 (S/N 903, assumed 480 V) |
|---|---:|---:|
| HT1 (plates) | 460.0 V (printed) | 480.0 V (assumed) |
| HT2 (screen feed) | 457.8 V | 477.1 V |
| HT3 (PI rail) | 449.3 V | 469.5 V |
| BP4 (V2 rail) | 394.5 V | 330.2 V |
| BP5 (rail A: V1, V3) | 362.7 V | 280.6 V |
| V1A / V1B plates | 215.3 V | 162.6 V |
| V1 shared cathode | 2.01 V | 1.61 V |
| V2 common plate | 165.2 V | 173.8 V (V2B) |
| V3A driver plate | 239.3 V | 195.4 V (V3B) |
| V3B grid / cathode | 65.4 V / 68.6 V | 69.8 V / 72.1 V |
| PI plates (82 kΩ / 91 kΩ) | 318.6 V / 315.3 V | 332.2 V / 328.8 V |
| PI cathode / junction | 73.0 V / 5.53 V | 76.6 V / 5.81 V |
| EL34 screen (after stopper) | 451.8 V | 467.2 V |

The higher V1 and driver plate voltages on the DR504 reflect the smaller 10 kΩ
+ 10 kΩ preamp droppers on the July 1979 sheet compared with the 47 kΩ + 22 kΩ
chain on the S/N 903 DR103 drawing.

At the printed −36 V bias and 451.8 V screen, the site's single-anchor EL34
model (fitted at a 250 V screen) predicts **96.6 mA** plate current per valve
(**44.4 W** dissipation against the 25 W design-centre limit) and **6.1 mA**
screen current per valve (dropping 6.1 V across each 1 kΩ · 5 W stopper). That
is the same high-screen extrapolation artefact documented on the DR103 page, not
a measurement of the amplifier. No factory board-layout drawing was read for
this entry.
