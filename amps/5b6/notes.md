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
  clockwise brightens the signal. The other feeds the top (clockwise) lug of the
  1 MΩ Volume control ("1 MEG. VOL."), whose wiper returns via octal pin 3 to
  the V2A grid (6SL7GT pin 4) while its counterclockwise lug sits at ground.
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
respects:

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
5. **Printed DC voltages:** Absent from page 1. Page 2 prints eleven DC voltages
   beside the board eyelets and output sockets (`+400 V`, `+390 V` ×2, `+320 V`,
   `+300 V`, `+180 V` ×2, `+160 V`, `+2.6 V` ×2, `+2.1 V`, and a disputed
   `+37 V` on the shared 5881 cathode), with no printed tolerance notice.
6. **Pilot lamp:** Absent from page 1; page 2 draws `"PILOT LITE"` connected by
   one wire to the hot green 6.3 V heater lead (its chassis return on our sheet
   is this site's reading).
7. **Speaker jack and transformer lead colours:** Page 1 draws a two-contact
   speaker plug/socket and a loudspeaker symbol; page 2 draws a shorting 1/4 in
   `"SPKR. JACK"` (grounding the secondary hot lead when unplugged) and labels
   the transformer leads (power transformer: black primary, red HT, red-yellow
   HT centre tap, yellow 5 V, green 6.3 V; output transformer: red primary centre
   tap, blue to left 5881 plate, brown to right 5881 plate, black secondary hot,
   green secondary ground).
8. **Octal plug shield ground:** Page 1's control-panel inset notes pin 8 as
   `"GROUND TO CABLE SHIELD"`; page 2 ties socket pins 7 and 8 together to
   chassis ground.

## Operating point

Driving B+1 at page 2's printed 400 V reservoir figure, ngspice reproduces
every non-disputed printed voltage on page 2 within 20 %, with the supply rails
and 6SL7GT phase inverter landing within 7 %:

- **B+2 (5881 screens):** 324.1 V simulated vs 320 V printed (+1.3 %)
- **B+3 (preamp and inverter):** 307.6 V simulated vs 300 V printed (+2.5 %)
- **V2A and V2B plates (6SL7GT):** 186.4 V and 186.1 V simulated vs 180 V
  printed (+3.6 % / +3.4 %)
- **V2A and V2B cathodes (6SL7GT):** 2.44 V and 2.43 V simulated vs 2.6 V
  printed (−6.3 % / −6.5 %)
- **V1 paralleled plates (6SC7):** 137.5 V simulated vs 160 V printed (−14.1 %)
- **V1 common cathode (6SC7):** 1.70 V simulated vs 2.1 V printed (−19.0 %)
- **V3/V4 shared cathode (5881, disputed):** 25.2 V simulated vs `+37 V.`
  printed on page 2. On page 2 the lower loop of the `3` sits on the turret dot,
  and 37 V across 250 Ω is physically impossible for two 5881 tubes on a 320 V
  screen rail: 148 mA total cathode current would require Vg1-k = −37 V at
  Vg2-k = 283 V, past 5881 cutoff (near −35 V), and would exceed the parallel
  25 µF · 25 V bypass capacitor's voltage rating. Simulation settles at 25.2 V
  (100.8 mA total cathode current, ~47.5 mA plate and ~2.9 mA screen per tube),
  which also accounts for the printed 80 V drop across the 10 kΩ screen dropper.

The 6SC7 printed pair (+160 V plate, +2.1 V cathode) carries a smaller internal
gap of its own: (300 − 160) / 250 kΩ implies 0.56 mA total current, or 1.40 V
across 2.5 kΩ rather than 2.1 V. Simulation is self-consistent at 0.68 mA
(137.5 V plate, 1.70 V cathode). Output-transformer primary DC resistance is
omitted from the DC netlist, so simulated 5881 plates sit at 400 V against
page 2's printed 390 V (~10 V drop per half-primary at idle). No board layout
is drawn on this page yet.
