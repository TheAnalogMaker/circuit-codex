# AC4 — Vox AC4-style

The AC4 is a four-watt amplifier from Jennings Musical Industries (JMI): one EL84 driving an 8-inch speaker, an EF86 pentode at the input, a single tone control and built-in tremolo. According to the Vox AC30 history archive, JMI renamed its earlier AC2 as the AC4 in late 1961 and phased the model out in 1965. This page follows JMI drawing OS/051 (*AC4 Amplifier & Domino Normal*, Issue 2). It is a schematic only; there is no layout page to compare it with.

There is no second preamp gain stage, no phase inverter and no negative-feedback loop. The audio path is one EF86 driving one EL84 through the Volume and Tone controls. A 12AX7 handles the tremolo and also supplies most of the current that sets the EF86's cathode voltage.

## Circuit walkthrough

**Inputs and V1 (EF86).** Two input jacks feed 100 kΩ mixing resistors (R1, R2) onto the EF86 control grid (pin 9), with a 1 MΩ grid leak (R5). The drawing shows a tip and a sleeve contact on each jack and no shunt contact, so an empty jack leaves its resistor open. V1 runs a 220 kΩ anode load (R6) off the 260 V rail, a 1.5 kΩ cathode resistor (R7) bypassed by 25 µF (C2), and an unusually large 5.5 MΩ screen feed (R4) bypassed by 0.1 µF (C1). The drawing numbers the suppressor grid (pin 8) but shows no wire to it. The simulation takes it as tied to the cathode.

**Tremolo (V2A and V2B, 12AX7).** V2B (pins 6, 7 and 8) is a three-stage phase-shift oscillator fed from the 270 V rail through 220 kΩ (R9) and biased by 3.3 kΩ and 25 µF (R12, C5). Its feedback runs through C6 (0.02 µF), C7 (0.01 µF) and C8 (0.01 µF), with 1 MΩ returns (R13, R14). The Speed control (VR1, 1 MΩ) is the first return, with 220 kΩ (R11) from its wiper to its grounded end. That varies the return from 1 MΩ (slowest) to about 180 kΩ (fastest). A 10 MΩ resistor (R10) runs from the 260 V rail to the C7–C8–R13 junction. The footswitch (SW3) grounds the same junction, which stops the oscillator.

V2B's anode (145–165 V) couples directly to V2A's grid. V2A (pins 1, 2 and 3) is a cathode follower with its anode on the 270 V rail. Its cathode (163 V) feeds V1's cathode (2.7 V) through 100 kΩ (R8). That link does two jobs:
- The 160 V across R8 sends about 1.6 mA into V1's 1.5 kΩ cathode resistor. By the printed voltages that is about nine tenths of the current in the resistor.
- When V2B oscillates, V2A passes the slow wave on to V1's cathode. This shifts the EF86's bias and so its gain, which is heard as tremolo.

**Tone and Volume.** V1's anode couples through C3 (0.05 µF) to two controls in parallel. Tone is a treble cut: C11 (0.001 µF) in series with RV2 (1 MΩ log), whose wiper is grounded and whose far end is left unconnected. The mains switch is ganged to it. Volume is RV3 (1 MΩ log), feeding V4's control grid through 5.6 kΩ (R16).

**Output stage (V4, EL84).** A single cathode-biased EL84 runs over R17 (180 Ω, see below) bypassed by C12 (25 µF, 12 V). Its screen (pin 9) ties straight to the 270 V rail with no resistor. The output transformer primary, lettered 5 kΩ, sits between that rail and the anode (pin 7) and feeds a 3 Ω 8-inch speaker, with one side of the secondary grounded. No speaker jack is drawn.

**Power supply (V3, EZ80).** One switch with two poles (SW1a, SW1b) breaks both sides of the mains. SW2 selects the 230 V end or the 115 V tap of the primary. The 250-0-250 V secondary feeds an EZ80 full-wave rectifier (anodes on pins 7 and 1, cathode on pin 3). A 32 µF reservoir (C10), a 1 kΩ 5 W resistor (R15) and a second 32 µF capacitor (C9) give the 270 V rail; R3 (22 kΩ) and C4 (8 µF, 350 V) give the 260 V rail. The heater winding is lettered 6.5 V 2 A, slightly above the valves' 6.3 V rating, and its centre tap is grounded with the 0 V tap of the high-voltage winding.

## Operating-point notes

OS/051 prints working voltages beside the circuit without naming the meter, and gives none at V4's anode or at the C10 reservoir. V2B sets V2A's cathode voltage, and V2A supplies most of V1's cathode current. The simulation therefore solves all four amplifying sections together, with the tremolo stopped, from the printed 270 V rail.

- **Close to the drawing.** The 260 V rail simulates at 252.3 V, V2A's cathode at 161.1 V (163 V printed), V2B's cathode at 1.64 V (1.7 V printed) and V4's cathode at 8.47 V (8.5 V printed, with R17 taken as 180 Ω). V2B's anode comes out at 161.0 V, inside the printed 145–165 V. That range is most likely the swing of the running oscillator; the drawing does not say.
- **V1 does not match.** Its anode simulates at 84.5 V against the printed 215 V, and its cathode at 3.54 V against 2.7 V. The fault is in the EF86 model, not in the wiring. Behind a 5.5 MΩ screen resistor the valve runs close to cutoff, where the model's screen current falls away too early. The simulated screen climbs to 143.7 V and the anode draws 0.76 mA instead of the 0.20 mA the printed figures imply. The extra 0.56 mA through R7 accounts for the higher cathode voltage.

## What the drawing leaves open

- **R17: 180 Ω or 150 Ω.** The middle digit is filled in on the available scan, and its outline is closer to the draughtsman's 5 than to the same hand's 8. The printed 8.5 V points the other way. It means 47 mA through 180 Ω, about 11 W at the EL84's anode, but 57 mA through 150 Ω, about 13 W and over the valve's 12 W rating. We list 180 Ω. With 150 Ω the simulated cathode voltage is 8.0 V. Check the part in the amplifier.
- **Control directions.** The drawing marks no clockwise end. We draw clockwise as louder, brighter and faster. For Tone, that puts C11 on the counter-clockwise end and leaves the clockwise end open.
- **V2B anode to V2A grid.** A wire leaves V2B's anode to the left and another leaves V2A's grid to the right. Both end at the same column, and the short vertical piece between them is missing from this scan. We draw it in. The printed 163 V at V2A's cathode agrees with it.
- **Damaged lettering.** The last digit of C11 runs into the `µ` and is read as 0.001 µF. The last digit of C8 is damaged and is read as 0.01 µF, like C7. The taper of VR1 cannot be read, nor can the year in the drawing's date (25/9). The history archive dates the redrawing to 1964.
- **Odd wording.** The primary impedance is lettered "anode to anode", although there is only one output valve. The footswitch contact that grounds the oscillator, and so stops it, is lettered ON. The drawing explains neither.
- **Not printed.** Only R15 has a wattage. C2 and C5 have no voltage rating. No mains fuse or mains earth is shown; a modern build needs both.
