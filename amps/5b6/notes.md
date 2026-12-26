# 5B6 — TV-front / Wide-panel Tweed Bassman-style

The original octal-tube Bassman, drawn on Fender's undated two-page
"BASSMAN SCHEMATIC" and "FENDER 'BASSMAN' AMPLIFIER PARTS LAYOUT" sheets. It
uses a single paralleled 6SC7 input stage feeding a remote two-control panel
(Tone and Volume) over an eight-pin octal cable, a 6SL7GT paraphase phase
inverter with floating-cathode negative feedback from the speaker output, and a
cathode-biased pair of 5881 output tubes fed by a 5U4G rectifier. Secondary
history (Wikipedia) places the 5B6 in 1952–1954 as a 26 W single-15 in tweed
combo built to partner the Precision Bass; neither factory page prints a model
code, date, wattage or speaker size.

## Circuit walkthrough

- **Remote control panel and inputs (J1, J2, RG1, RG2, VR1, VR2):** The two
  switched input jacks, their 2 MΩ grid leaks, the 250 kΩ Tone pot and the 1 MΩ
  Volume pot sit on a separate control panel linked to the main chassis by a
  shielded cable and an eight-pin octal plug. Neither page draws input grid
  stoppers: each jack tip connects directly to one 6SC7 grid (J1 via octal pin 2
  to pin 3; J2 via octal pin 1 to pin 4) and shorts to ground through its switch
  contact when unplugged.
- **Paralleled input preamp (V1 — 6SC7):** Both triode halves share a single
  internal cathode (pin 6, biased by 2.5 kΩ bypassed by 250 µF · 6 V) and tie
  their plates together (pins 2 and 5) under one 250 kΩ plate load to B+3. The
  metal shell (pin 1) is grounded on page 2.
- **Tone cut and Volume:** Two 0.1 µF · 600 V capacitors tap the paralleled V1
  plates. One feeds the 250 kΩ Tone control ("¼ MEG. TONE"), wired as a simple
  treble-cut rheostat to ground with its clockwise lug left open so turning
  clockwise brightens the signal. The other feeds the 1 MΩ Volume control
  ("1 MEG. VOL."). Our sheet follows page 1's schematic: the capacitor feeds the
  top (clockwise) lug, the wiper goes to the V2A grid (6SL7GT pin 4) and the
  counterclockwise lug is grounded. The control-panel wiring is different; see
  the page differences below.
- **Paraphase phase inverter and cathode feedback (V2 — 6SL7GT):** Unlike the
  common-cathode 6SC7, the 6SL7GT gives each triode its own cathode, biased by
  5 kΩ bypassed by 25 µF · 25 V, under matched 250 kΩ plate loads and 0.1 µF ·
  600 V output couplers. V2A (pins 4, 5 and 6) drives the upper 5881 grid (V3)
  and the 250 kΩ / 6.8 kΩ paraphase voltage divider whose tap feeds the V2B
  inverting grid (pin 1); V2B (pins 1, 2 and 3) drives the lower 5881 grid (V4)
  across a 250 kΩ grid leak. V2B's cathode network returns directly to ground,
  while V2A's cathode network sits on top of the 6.8 kΩ / 25 Ω negative-feedback
  divider tapped off the output-transformer secondary hot lead. Neither page
  marks the output transformer's secondary phase, so the drawing alone does not
  indicate which secondary polarity makes the feedback negative.
- **Output stage (V3, V4 — 5881 ×2):** Both output sockets are explicitly
  labelled `5881` on page 2 (secondary summaries often refer to 6L6). The pair
  is cathode-biased on a shared 250 Ω · 10 W resistor bypassed by 25 µF · 25 V,
  with screens tied directly to B+2 and plates directly to the push-pull output
  transformer primary (no grid stoppers and no screen resistors). On page 2,
  V4's unused socket pin 6 serves as a tie-point joining B+1 to the red output
  transformer centre-tap lead.
- **Power supply (V5 — 5U4G):** A 2 A fuse and SPST AC switch sit in opposite
  mains leads, with a fixed line-to-chassis capacitor on the line (pre-switch)
  side of the switch (no ground switch; do not build this capacitor as drawn
  under modern grounded wiring). The 5U4G rectifier feeds four 16 µF · 450 V
  filter capacitors in an RC ladder: two in parallel on B+1 (32 µF total,
  feeding the output transformer centre tap), a 10 kΩ dropper to B+2 (16 µF,
  5881 screens), and a second 10 kΩ dropper to B+3 (16 µF, V1 and V2 plate
  loads). One leg of the 6.3 V heater winding is grounded at the chassis and
  feeds the tube heaters and page 2's pilot lamp.

## Differences between page 1 and page 2

Neither page carries a drawing code or date, and both agree on the core audio
and power-supply topology, including the four 16 µF · 450 V filter capacitors
and the floating-cathode 6.8 kΩ / 25 Ω feedback loop. They differ in these
respects, and page 1's schematic also differs from its own control-panel inset
on the Volume control (item 9):

1. **Tube designations and pin numbers:** Page 1 omits all tube type labels and
   pin numbers, showing only generic symbols (a common-cathode twin triode for
   V1, a split-cathode twin triode for V2, two beam power tubes and a full-wave
   rectifier). Page 2 explicitly labels `6SC7`, `6SL7GT`, `5881`, `5881` and
   `5U4G`, and supplies every socket pin assignment and heater connection. Our
   schematic and parts list follow page 2.
2. **V1 plate load resistor (RL1):** Drawn unlabelled on page 1; explicitly
   labelled `"250K Ω"` on page 2. We follow page 2 (`250 kΩ`).
3. **Mains line-to-chassis capacitor (CGND):** Page 1 prints `".05-600"`
   (0.05 µF · 600 V) on the pre-switch side of the AC switch; page 2 prints
   `".1 MFD. 600 VOLTS"` (0.1 µF · 600 V) in the same pre-switch position. Our
   schematic and parts list follow page 1 (`0.05 µF · 600 V`) and note page 2's
   value.
4. **Output plate-to-B+ capacitor:** Absent from page 1. Page 2 draws an extra
   `".1 MFD. 600 V."` (0.1 µF · 600 V) capacitor directly between the left 5881
   plate (pin 3) and the right 5881 socket's unused pin 6 (the B+1 / red output
   transformer centre-tap tie-point). Our schematic follows page 1 by omitting
   this capacitor, and the parts list records it as a layout-only annotation.
5. **Printed DC voltages:** Absent from page 1. Page 2 prints thirteen DC voltages
   beside the board eyelets and output sockets (`+400 V`, `+390 V` ×2, `+320 V` ×2,
   `+300 V`, `+180 V` ×2, `+160 V`, `+2.6 V` ×2, `+2.1 V`, and
   `+27 V` or `+37 V` on the shared 5881 cathode, where the first digit is
   unclear), with no printed tolerance notice.
6. **Pilot lamp:** Absent from page 1; page 2 draws `"PILOT LITE"` connected by
   one wire to the hot green 6.3 V heater lead (its chassis return on our sheet
   is this site's reading).
7. **Speaker jack and transformer lead colours:** Page 1 draws no
   speaker jack, only a loudspeaker wired to the secondary; page 2 draws a
   shorting `"SPKR JACK"` (grounding the secondary hot lead when unplugged) and labels
   the transformer leads (power transformer: black primary, red HT, red-yellow
   HT centre tap, yellow 5 V, green 6.3 V; output transformer: red primary centre
   tap, blue to left 5881 plate, brown to right 5881 plate, black secondary hot,
   green secondary ground).
8. **Octal plug shield ground:** Page 1's control-panel inset notes pin 8 as
   `"GROUND TO CABLE SHIELD"`; page 2 ties socket pins 7 and 8 together to
   chassis ground.
9. **Volume control wiring:** Page 1's schematic feeds the 0.1 µF coupler to one
   end of the Volume track and takes the 6SL7GT grid from the wiper. Page 1's
   control-panel inset and page 2 agree on something else: the coupler goes
   through octal pin 3 to the middle of the three lugs, and the grid goes through
   octal pin 5 to the far end lug. If the middle lug is the wiper, as is usual,
   the coupler feeds the wiper, as on the later 5E3. Both ways get louder
   clockwise and leave the grid at 0 V, but turning down the wiper-fed version
   also loads the 6SC7 plates more heavily. Our schematic follows page 1's
   schematic. An amp wired to the layout will differ here.

## Operating point

Driving B+1 at page 2's printed 400 V reservoir figure, ngspice reproduces
every clearly printed voltage on page 2 within 20 %, with the supply rails
and 6SL7GT phase inverter landing within 7 %:

- **B+2 (5881 screens):** 324.1 V simulated vs 320 V printed (+1.3 %)
- **B+3 (preamp and inverter):** 307.6 V simulated vs 300 V printed (+2.5 %)
- **V2A and V2B plates (6SL7GT):** 186.4 V and 186.1 V simulated vs 180 V
  printed (+3.6 % / +3.4 %)
- **V2A and V2B cathodes (6SL7GT):** 2.44 V and 2.43 V simulated vs 2.6 V
  printed (−6.3 % / −6.5 %)
- **V1 paralleled plates (6SC7):** 137.5 V simulated vs 160 V printed (−14.1 %)
- **V1 common cathode (6SC7):** 1.70 V simulated vs 2.1 V printed (−19.0 %)
- **V3/V4 shared cathode (5881):** 25.2 V simulated (100.8 mA for the pair,
  about 47.4 mA plate and 3.0 mA screen current per tube). Page 2 letters a
  figure here, but its first digit runs into the eyelet dot and reads as 2 or 3.
  At 27 V the 250 Ω resistor passes 108 mA. At 37 V it would pass 148 mA, about
  25 W in each plate at the printed 390 V and above the 5881's 23 W limit, and
  the 25 V bypass capacitor would be well over its rating. So 27 V is the
  likelier reading, but we do not count it as a match.

The 6SC7 printed pair (+160 V plate, +2.1 V cathode) carries a smaller internal
gap of its own: (300 − 160) / 250 kΩ implies 0.56 mA total current, or 1.40 V
across 2.5 kΩ rather than 2.1 V. Simulation is self-consistent at 0.68 mA
(137.5 V plate, 1.70 V cathode). Output-transformer primary DC resistance is
omitted from the DC netlist, so simulated 5881 plates sit at 400 V against
page 2's printed 390 V (~10 V drop per half-primary at idle). No board layout
is drawn on this page yet.
