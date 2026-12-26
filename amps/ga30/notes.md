# GA-30 — Gibson GA-30-style

The **GA-30** is Gibson's octal mid-power combo from the late 1940s through the
early 1960s: two **6SJ7** pentode input channels, a common-cathode **6SC7**
paraphase phase inverter, a cathode-biased **6V6GT** push-pull output pair, and
a choke-filtered **5Y3GT** power supply. Unlike Fender's contemporary tweed
Deluxes, Gibson puts sharp-cutoff pentodes at the front of both channels, feeds
both channels through a passive 100 kΩ mixer into a series-rheostat Tone
control, leaves both the phase-inverter and output-stage cathodes completely
unbypassed, elevates the 6.3 V heater center tap onto the output cathode
resistor, and runs a switched negative-feedback loop from the speaker secondary
back to Channel 2's cathode.

The circuit facts below come from Gibson's undated single-page **GA-30**
factory schematic and tube-location diagram. The sheet prints no maker's name,
no date, no output rating, and no voltage chart. The 1948–1961 production span,
14 W rating, and 12-inch and 8-inch speaker complement come from the Blue Book
of Guitar Values cited in the sources list. The Blue Book also lists a "tone
expander" switch. The feedback switch is the only signal switch on the
drawing, so we take the two to be the same.

## Circuit walkthrough

**Channel 1 (V1, 6SJ7 — single input).** Channel 1 starts at a single switched
input jack (`J1`) whose normalling contact grounds the tip when nothing is
plugged in. The tip connects straight to `V1`'s control grid (pin 4) with no
series grid stopper and a **1 MΩ** grid leak (`R1`, lettered `"1 meg."`) to
ground. The suppressor grid (pin 3) straps directly to the cathode (pin 5),
which biases across **2.2 kΩ** (`R2`, lettered `"2200"`) bypassed by **20 µF**
(`C1`, lettered `"20"`). The screen grid (pin 6) drops from `B+3` through
**2.2 MΩ** (`R3`, lettered `"2.2 meg"`) and bypasses to ground through
**0.05 µF** (`C2`, lettered `".05"`, with the last figure blotted). A **470 kΩ** plate load (`R4`, lettered
`"470K"`) couples through **0.01 µF** (`C3`, lettered `".01"`) to the top lug
of the **500 kΩ** Channel 1 Volume control (`VR1`, lettered `".5 meg."`).

**Channel 2 (V2, 6SJ7 — three inputs).** Channel 2 sums three non-shorting
input jacks (`J2`, `J3`, `J4`), each through its own **47 kΩ** series resistor
(`R5`, `R6`, `R7`, lettered `"47K"`), into `V2`'s control grid (pin 4) over a
**470 kΩ** grid leak (`R8`, lettered `"470K"`). Like `V1`, the suppressor grid
straps to the cathode, and the screen grid drops from `B+3` through **2.2 MΩ**
(`R10`). The scan shows no decimal point there, so the lettering reads
`"22 meg"`. We take it as 2.2 MΩ to match `R3`: 22 MΩ would pass only about
10 µA and starve the screen. The screen has a **0.05 µF** bypass
(`C4`, lettered `".05"`). Unlike Channel 1, `V2` uses a lower **220 kΩ** plate
load (`R11`, lettered `"220K"`), a larger **0.02 µF** coupler (`C5`, lettered
`".02"`) into its **500 kΩ** Volume control (`VR2`, lettered `".5 meg."`), and
an **unbypassed 2.2 kΩ** cathode resistor (`R9`, lettered `"2200"`), because
the amplifier's negative-feedback loop returns to `V2`'s cathode.

**Passive mixer and Tone control.** The wipers of `VR1` and `VR2` meet through
a pair of **100 kΩ** mixing resistors (`R12`, `R13`, lettered `"100K"`). From
that mixer junction, signal reaches the first half of the **6SC7** (`V3A`, pin
4) through two parallel branches:

- A fixed **250 pF** treble-bypass capacitor (`C7`, lettered `".00025"`) wired
  directly from the mixer node to `V3A`'s grid.
- A **2 MΩ** Tone control (`VR3`, lettered `"2 meg"`) wired as a two-terminal
  rheostat — wiper on the mixer node, one end lug in series with **0.05 µF**
  (`C6`, lettered `".05"`) to `V3A`'s grid, and the other end lug left open.

Turning the wiper toward the `0.05 µF` lug lowers the series resistance to zero
and passes the full band. Turning toward the open lug places up to 2 MΩ in
series with `0.05 µF`. That cuts bass, while treble still passes through the
250 pF capacitor. The bass cut needs a resistance from `V3A`'s grid to ground
to work against, and the drawing shows none (see below). With a 1 MΩ return,
our simulation gives about 9 dB of cut at 80 Hz and 2 dB at 5 kHz. With no
return at all, it gives almost no cut at 80 Hz and still 2 dB at 5 kHz.

The Gibson drawing marks no function labels or direction of rotation on any
potentiometer. Our schematic places the coupler end of `VR1` and `VR2`
clockwise (louder clockwise) and the open lug of `VR3` clockwise (less bass, so
brighter, clockwise). Both directions are our reading.

**Missing DC grid return on V3A.** On the factory drawing, only `C6` (0.05 µF)
and `C7` (250 pF) attach to `V3A`'s grid — no DC grid-return resistor to ground
is drawn. A real grid needs some DC path, so check an actual amplifier here.
Our schematic adds no part. The simulation uses a 1 MΩ placeholder return
(`RG3A`) that is not on the drawing, which holds `V3A`'s grid at 0 V.

**Paraphase phase inverter (V3, 6SC7).** Both halves of the **6SC7** share a
single internal cathode on pin 6, biased across one **unbypassed 1 kΩ**
resistor (`R14`, lettered `"1000"`). Both plates take **100 kΩ** loads (`R15`,
`R16`, lettered `".1 meg"` — on the lower resistor the vertical B+ line crosses
the decimal point) from `B+2` and couple through **0.05 µF** capacitors (`C8`,
`C9`, lettered `".05"`) to the two output grids. The upper output grid (`V4`)
returns to ground through a **220 kΩ** / **4.7 kΩ** paraphase divider (`R17`
lettered `"220K"`, `R18` lettered `"4.7K"`), whose tap drives `V3B`'s grid
(pin 3). The divider passes 1/47.8 of the upper grid's signal, and `V3B`
amplifies and inverts it for the lower output grid (`V5`). Equal drive would
need a gain of 47.8 from `V3B`. Our tube model gives less, so `V5` gets about
three quarters of `V4`'s drive in the simulation. `V5` carries its own
**220 kΩ** grid leak (`R19`, lettered `"220K"`) to ground.

**Output stage, twin speakers, and switched negative feedback (V4, V5).** The
push-pull **6V6GT** pair shares a single **unbypassed 250 Ω** cathode resistor
(`R20`, lettered `"250"`). Its cathode end also ties straight down to the
**center tap of the 6.3 V heater winding**, elevating the heaters by roughly
+20 V DC above chassis ground to cut heater-cathode hum in the high-gain octal
preamp. Both plates drive the push-pull output transformer (`T2`), while both
screens tie directly to `B+1` alongside the output-transformer center tap, with
no individual screen resistors.

The output-transformer secondary grounds the lead drawn at `V4`'s end and feeds
two speakers in parallel from the lead at `V5`'s end (no speaker jacks are
drawn). The first speaker's hot wire crosses that lead without a clear junction
dot. We read it as joined, because otherwise that speaker and the feedback loop
would have no signal. The drawing has no phase marks. If like ends of the
windings are in phase, `V5`'s end is the one that makes the feedback negative.
From the hot secondary lead, a
negative-feedback loop runs back to Channel 2's unbypassed `6SJ7` cathode
(`K2`) through **700 pF** (`C10`, lettered `".0007"`) and **470 kΩ** (`R21`,
lettered `"470K"`). The factory sheet draws two open switch contacts in parallel
across `C10`. We letter them `SW2a` and `SW2b` and read them as one two-pole
switch. With the contacts open, the 700 pF capacitor reduces the feedback below
roughly 480 Hz, so the bass gets more gain. With them closed, `C10` is shorted
and the feedback covers the whole band through 470 kΩ.

**Power supply (V6, 5Y3GT).** On the mains side, an SPST power switch (`SW1`)
sits in one primary lead and a fuse (`F1`, amperage not printed) in the other,
with no mains line capacitor or pilot lamp drawn. The power transformer (`T1`)
shows a grounded electrostatic shield between primary and core, a 5 V rectifier
filament winding for the **5Y3GT** (`V6`), a center-tapped high-voltage
secondary (center tap grounded), and the center-tapped 6.3 V heater winding
returned to `V4`/`V5`'s cathode node. From the 5Y3GT filament, a **10 µF**
reservoir (`C11`, `B+0`) feeds a filter choke (`L1`) into a second **10 µF**
filter (`C12`, `B+1`), which supplies both the output-transformer center tap
and both 6V6GT screens. From `B+1`, a **10 kΩ** dropper (`R22`, lettered
`"10K"`) feeds the **10 µF** `B+2` node (`C13`) for the 6SC7 plates, and a
**47 kΩ** dropper (`R23`, lettered `"47K"`) feeds the **10 µF** `B+3` node
(`C14`) for both 6SJ7 plates and screens. Our schematic leaves out the 5 V and
6.3 V windings, the transformer shield, and the tube heaters.

## Unprinted specifications on the GA-30 schematic

The archived Gibson sheet prints no DC voltage chart, no date, no drawing
number, no output power rating, no resistor wattages, no capacitor working
voltages, no potentiometer tapers or function labels, no switch labels, no fuse
amperage, no choke inductance or DC resistance, no transformer part numbers or
impedances, no speaker sizes or impedances, no pilot lamp, and no tube pin
numbers. Part types (carbon comp, film, electrolytic) and the 1/4 in jack size
are our choice. Socket pin numbers follow the RETMA 8N (6SJ7), 8S (6SC7), 7AC
(6V6GT), and 5T (5Y3GT) basing diagrams from the tube data sheets; which 6SC7
section handles the driver versus the inverter is our choice.

## Simulated operating points

Because the GA-30 drawing prints no voltage chart, the DC simulation drives the
post-choke rail `B+1` (`C12`) at an assumed **310 V** — the post-choke rail
voltage printed on Gibson's sibling GA-40, which uses the same 5Y3GT rectifier,
choke-filtered supply, and cathode-biased 2×6V6GT output stage with screens
tied directly to the output-transformer center tap. Every downstream node is
computed by ngspice from that assumed reference and this site's clean-room
6SJ7, 6SC7, and 6V6GT models (with `J1` unplugged grounding `V1`'s grid, `SW2a`
and `SW2b` open so `C10` blocks DC in the feedback loop, and `RG3A` giving `V3A`'s grid a
0 V DC reference):

- **`B+2`:** **282.2 V** after the 10 kΩ dropper (`R22`, 2.78 mA), feeding both
  6SC7 plates.
- **`B+3`:** **239.0 V** after the 47 kΩ dropper (`R23`, 0.92 mA), feeding both
  6SJ7 plates and screens.
- **`V1` (Channel 1 6SJ7):** plate **`P1` = 71.6 V** (0.36 mA across 470 kΩ),
  screen **`SG1` = 30.2 V** (0.095 mA across 2.2 MΩ), cathode **`K1` = 0.99 V**
  (0.45 mA across 2.2 kΩ).
- **`V2` (Channel 2 6SJ7):** plate **`P2` = 156.6 V** (0.37 mA across 220 kΩ),
  screen **`SG2` = 31.0 V** (0.095 mA across 2.2 MΩ), cathode **`K2` = 1.03 V**
  (0.47 mA across 2.2 kΩ).
- **`V3` (6SC7 paraphase):** plates **`P3A` = `P3B` = 189.3 V** (0.93 mA per
  section across 100 kΩ, well below the 6SC7's 250 V design-centre ceiling),
  shared cathode **`K3` = 1.86 V** (1.86 mA combined across 1 kΩ).
- **`V4` and `V5` (2×6V6GT):** shared cathode **`KOUT` = 19.7 V** (78.8 mA
  total — 36.3 mA plate and 3.1 mA screen per tube across 250 Ω). Neglecting
  output-transformer primary resistance, plate-to-cathode voltage is 290.3 V
  and quiescent plate dissipation is **10.5 W** per tube (88% of the 6V6GT's
  12 W design-centre limit), while the elevated 6.3 V heater center tap rides
  at **+19.7 V** DC.
