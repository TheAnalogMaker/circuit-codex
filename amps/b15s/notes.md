# Ampeg B-15S Portaflex (DWG. NO. 06400, 3-71)

The 1971 high-power evolution of the Portaflex line, trading the octal preamp
and 5AR4/6L6GC architecture of the B-15N for a nine-pin front end (12AX7,
12DW7, 12AU7), a solid-state bridge supply and a pair of 7027A output tubes at
575 V on the plates. Documented from Ampeg factory drawing DWG. NO. 06400
(Part No. 40102580, Rev. C, March 1971); the sheet prints no power rating, so
the 60 W summary figure follows the published B-15S RMS rating.

## Architecture and Signal Path

### Two 12AX7 Channels and the SW1 Voicing Switch

Both channels open with identical input networks: a **BRIGHT** jack feeding
100 kΩ bridged by 0.005 µF and a normalling **NORMAL** jack feeding 47 kΩ onto
a shared grid over a 5.6 MΩ leak. Each channel runs two 12AX7 voltage-gain
stages off the 390 V rail — 390 kΩ plate / 3.3 kΩ cathode on the first half
(annotated 185 V plate, 1.72 V cathode) and 150 kΩ plate / 3.3 kΩ cathode on
the second (annotated 280 V plate, 2.43 V cathode) — separated by a 1 MΩ linear
Volume control and followed by an identical **PEC NO. 6470000** passive James
Bass and Treble module (220 kΩ / 22 kΩ and 0.001 µF / 0.01 µF around the 1 MΩ
audio Bass pot, 470 pF / 0.0047 µF around the 1 MΩ audio Treble pot, with a
120 kΩ resistor linking the two wipers).

Channel 2 runs flat with no voicing switches. Channel 1 adds **SW1**, a
six-pole, three-position rotary switch (**B** Bass, **F** Flat, **G** Guitar,
drawn in the Flat position on DWG. NO. 06400) whose anti-pop bleed resistors
(R60–R64) mount directly on the switch wafers:

- **Flat (F):** bypasses the interstage filter networks straight from C2
  (0.1 µF) to VR1 and leaves both V1A and V1B cathodes unbypassed, matching
  Channel 2's voicing.
- **Bass (B):** inserts the three-section 0.0047 µF / 1.5 MΩ / 1.2 MΩ ladder
  (C6, C7, C9, R9, R10) and 0.015 µF shunt C10 ahead of VR1, bypasses V1B's
  cathode with C12 (6.8 µF · 20 V), and shunts V1B's plate highs to ground
  through C13 (0.015 µF).
- **Guitar (G):** inserts the R7/R60/R8/C4 attenuator and high-pass divider,
  couples through C8 (500 pF) with bright cap C5 (500 pF) onto VR1's wiper, and
  bypasses both V1A and V1B cathodes with 0.33 µF · 250 V capacitors (C3, C11).

### Asymmetric 12DW7 Mixer/Driver and 12AU7 Floating Paraphase

Both tone-board outputs sum through 270 kΩ mixing resistors (R25, R26) and C18
(0.01 µF) onto **V3**, a **12DW7** (7247) dissimilar double triode whose two
sections have opposite gain classes on a standard 9A base:

- **Section #2 (pins 1, 2, 3 — medium-µ, µ = 17):** runs directly off the 390 V
  rail as a bootstrapped cathode follower (R28 1 kΩ self-bias above R29
  47 kΩ · 1 W, with grid leak R27 1 MΩ returned to the R28/R29 junction,
  annotated 240 V at pin 3). Through C19 (0.47 µF) and R30 (10 kΩ), this low-
  impedance stage drives both the **EXT. AMP.** jack (J5, terminated by R31
  100 kΩ) and the driver stage via R32 (10 kΩ).
- **Section #1 (pins 6, 7, 8 — high-µ, µ = 100):** runs as the voltage-gain
  driver (R33 220 kΩ off 390 V, annotated 220 V plate; R34 3.3 kΩ over R35
  33 Ω to ground, annotated 2.4 V cathode). Global negative feedback returns
  from the output transformer's 8 Ω WHITE tap through R43 (4.7 kΩ) bridged by
  C24 (500 pF) to the R34/R35 cathode tap.

From V3 pin 6, C20 (0.01 µF) drives **V4** (**12AU7**), configured as a
**floating (self-balancing) paraphase** inverter on the 405 V rail — equal
47 kΩ · 1 W · 5% plate loads (R40, R39, both annotated 240 V), 1 MΩ grid leaks
to ground (R36, R38), and a shared unbypassed 1.5 kΩ cathode resistor (R37,
annotated 10.5 V). Across the two plates sits the summing divider R41
(820 kΩ · 5%) and R42 (1 MΩ · 5%); its midpoint drives V4B's grid (pin 7)
through C22 (0.01 µF) to balance the two antiphase outputs.

### 7027A Fixed-Bias Output Stage and Speaker Switching

V4's plates couple through 0.33 µF capacitors (C23, C21) into **V5** and
**V6** (**7027A**), biased at −58 V through 100 kΩ · 5% grid returns (R44,
R45) and 47 kΩ grid stoppers (R47, R46), with both cathodes grounded and
individual 470 Ω · 2 W screen stoppers (R48, R49) off the 580 V screen bus.

DWG. NO. 06400 annotates **580 V** on the screen supply and **575 V** on the
7027A plates (with 582 V at the OT 8950029 centre tap). That 580 V screen
figure sits above the RCA 7027-A data sheet's 500 V design-maximum screen
rating; Ampeg relied on the 1 kΩ · 10 W screen dropper (R56) to sag screen
voltage under heavy drive. At the simulated quiescent point (582 V plates,
573 V screens, −58 V grids), the single-anchor 7027A model predicts ~71 mA
plate current (~41 W per bottle against the 35 W design-maximum limit), an
extrapolation artefact of pushing a µ = 8 single-anchor model well above its
250 V screen anchor.

Output transformer **OT 8950029** provides 8 Ω (WHITE), 4 Ω (YEL) and 2 Ω
(RED/WHT) secondary taps over a grounded COMMON (BLCK) lead. Slide switch
**SW2** selects among the three taps to feed the 4-pin cabinet speaker socket
(pins 1 and 4 to the internal 8 Ω speaker) and the **EXT. SPKR.** jack (J6) in
parallel. Global negative feedback remains permanently on the 8 Ω WHITE tap.

## Power Supply, Standby Return and Negative Bias

Power transformer **PT 8930076** carries a dual-voltage 120 V / 240 V primary
(parallel links for 120 V with a 4 A fuse; series BLCK-to-BLUE/WH link for
240 V with a 2 A fuse), an unswitched AC convenience outlet ahead of the fuse,
a mains power switch (SW5) with a neon pilot lamp (PL1) across the switched
primary, and an SPDT polarity switch (SW4) placing C32 (0.047 µF · 600 V) from
either AC line to chassis.

The un-tapped HV secondary feeds a four-diode **F-10** silicon bridge into a
stacked pair of 80 µF · 450 V reservoir capacitors (C30, C31) equalized by
100 kΩ · 2 W resistors (R57, R58) for **582 V** at idle. The bridge negative
return reaches chassis ground through **STANDBY SW3** and blocking diode **D5**
(F-10, anode to ground, cathode toward SW3); a second neon pilot lamp (**PL2**)
drops from the 405 V rail through R54 (120 kΩ) to the D5/SW3 junction so the
lamp illuminates only when B+ is active. Down the B+ ladder:

- **580 V (screen bus):** behind R56 (1 kΩ · 10 W) off 582 V, filtered by
  stacked C29 (40 µF · 450 V) over section C28C (40 µF · 500 V).
- **490 V:** behind R55 (4.7 kΩ · 2 W) off 582 V, filtered by C28B (40 µF · 500 V).
- **405 V (V4 phase inverter):** behind R53 (4.7 kΩ · 2 W) off 490 V, filtered
  by C28A (40 µF · 500 V).
- **390 V (V1, V2, V3 preamp and driver):** behind R52 (2.2 kΩ) off 405 V,
  filtered by C27 (40 µF · 450 V).

The fixed-bias supply taps the HV secondary RED/WH lead through C26
(0.047 µF · 600 V) into shunt resistor R51 (56 kΩ · 5%) and half-wave diode
**D6** (F-8, cathode toward C26/R51, anode toward the negative rail), filtered
by R50 (68 kΩ · 5%), C25 (10 µF · 100 V), R65 (10 kΩ) and C33 (10 µF · 100 V)
— both electrolytics with positive terminals grounded — to produce **−58 V**.
The 6.3 V AC heater winding (GRN/WHT and GRN, feeding pins 4+5 and 9 on V1–V4
and pins 2 and 7 on V5–V6) is balanced by **VR7** (100 Ω linear), whose wiper
connects via reference **(X)** to the −58 V bias rail rather than chassis
ground.

## Operating-Point Notes

Every one of the 19 DC voltages printed on DWG. NO. 06400 settles inside its
tolerance band when simulated with the factory resistor values and clean-room
tube models:

- The standby neon indicator (**PL2** + R54 120 kΩ off the 405 V rail) is
  omitted from the DC simulation because no lamp maintaining voltage is printed
  on the drawing. Its roughly 2.8 mA lit draw explains why simulated rails C,
  D and E sit 15–23 V (+3.1% to +5.7%) above the printed 490 V, 405 V and
  390 V figures.
- DWG. NO. 06400 specifies a 20,000 Ω/V voltmeter. On high-impedance plate
  nodes such as V3B pin 6 (220 kΩ load, simulated 253 V vs 220 V printed),
  meter loading accounts for roughly 10 V of the difference alongside the
  slightly elevated rail E.
- Every resistor value on the sheet is unambiguous; the decimal points on
  R52 (2.2 kΩ), R53 (4.7 kΩ · 2 W), R55 (4.7 kΩ · 2 W) and R37 (1.5 kΩ) are
  faint in the scan but confirmed both by their printed spacing and by the
  Ohm's-law drops across the supply ladder and V4's 10.5 V cathode node.
