# AC4 — Vox AC4-style

The AC4 was the smallest valve amplifier in Jennings Musical Industries' early-1960s line: four watts from a single EL84 driving an 8-inch speaker, with an EF86 pentode at the input, a single tone control, and built-in tremolo. JMI renamed its earlier AC2 as the AC4 in late 1961 and kept the circuit in production through 1965. This page documents JMI factory drawing OS/051 (*AC4 Amplifier & Domino Normal*, Issue 2, redrawn September 1964).

There is no second preamp gain stage, no phase inverter, no tone stack and no negative-feedback loop. The entire audio signal path is just two amplifying valves — one EF86 pentode driving one EL84 output pentode straight through Volume and Tone controls — while a 12AX7 twin triode handles the tremolo and quietly supplies most of the EF86's resting cathode bias.

## Circuit walkthrough

**Inputs and V1 (EF86).** Two switched input jacks feed 100 kΩ mixing resistors (R1, R2) onto the EF86 control grid (pin 9) with a 1 MΩ grid leak (R5). Both jacks ground their tips when unplugged, so plugging into one input shunts the unused jack's 100 kΩ resistor to ground. V1 runs a 220 kΩ anode load (R6) off the 260 V decoupled rail, a 1.5 kΩ cathode resistor (R7) bypassed by 25 µF (C2), and an unusually large 5.5 MΩ screen-grid feed resistor (R4) bypassed by 0.1 µF (C1). Its suppressor grid (pin 8) straps to the cathode (pin 3).

**Tremolo (V2A and V2B, 12AX7).** V2B (pins 6, 7 and 8) is a three-stage RC phase-shift oscillator fed from the 270 V main rail through a 220 kΩ plate load (R9), biased by 3.3 kΩ and 25 µF (R12, C5). Its feedback loop runs through C6 (0.02 µF), C7 (0.01 µF) and C8 (0.01 µF) with 1 MΩ returns (R13, R14). The Speed control (VR1, 1 MΩ) sits at the first ladder shunt with 220 kΩ (R11) from its wiper to its grounded foot, sweeping that shunt between roughly 180 kΩ and 1 MΩ. A 10 MΩ bleed resistor (R10) runs from the 260 V rail to the C7–C8–R13 junction, where the footswitch (SW3) grounds the node to stop oscillation.

V2B's plate (pin 6, annotated 145–165 V on OS/051) couples directly to V2A's grid (pin 2). V2A (pins 1, 2 and 3) operates as a direct-coupled cathode follower with its plate on the 270 V rail and its cathode (163 V) feeding V1's cathode (2.7 V) through a fixed 100 kΩ resistor (R8). That link serves two jobs at once:
- At DC, the 160 V drop across R8 injects about 1.6 mA straight into V1's 1.5 kΩ cathode resistor — roughly 85% of V1's resting cathode current. Without V2A conducting, V1's bias collapses.
- When V2B oscillates, V2A buffers the low-frequency wave onto V1's cathode, modulating the EF86's cathode bias and transconductance to produce amplitude tremolo. Because the 25 µF bypass capacitor C2 forms a roughly 4.2 Hz corner with R7, audio stays bypassed while the tremolo wave rides straight through.

**Tone and Volume.** V1's anode couples out through C3 (0.05 µF) to two parallel controls ahead of the output stage. Tone is a single-knob treble cut: C11 (0.001 µF) in series with RV2 (1 MΩ log), wired as a rheostat with its wiper grounded and its bottom lug left unconnected. The mains switch (SW1) is ganged to the back of RV2. Volume is RV3 (1 MΩ log), feeding V4's control grid through a 5.6 kΩ grid stopper (R16).

**Output stage (V4, EL84).** A single EL84 pentode runs in Class A cathode bias over R17 (180 Ω) bypassed by C12 (25 µF, 12 V). Its screen grid (pin 9) ties straight to the 270 V main rail with no screen stopper. The output transformer primary hangs between the 270 V rail and V4's anode (pin 7), feeding a hardwired 3 Ω 8-inch speaker with its cold lead grounded. No negative-feedback loop is fitted.

**Power supply (V3, EZ80).** A mains transformer with 115 V and 230 V primary taps (selected by SW2 behind the DPST mains switch SW1) drives a 250-0-250 V centre-tapped HT secondary into an indirectly heated EZ80 full-wave rectifier (anodes on pins 7 and 1, cathode on pin 3). A 32 µF reservoir (C10), a 1 kΩ 5 W smoothing resistor (R15) and a second 32 µF filter (C9) establish the 270 V main rail; R3 (22 kΩ) and C4 (8 µF, 350 V) decouple the 260 V preamp rail. A centre-tapped 6.3 V 2 A secondary supplies all four heaters, with its centre tap joined to the HT centre tap at ground.

## Operating-point notes

OS/051 prints eight working voltages beside the circuit, without a tabulated valve-voltage chart or a stated meter impedance, and prints no voltage at V4's plate or at the C10 reservoir. Because V2B sets V2A's cathode voltage and V2A supplies most of V1's cathode bias, the DC netlist models all four amplifying sections together at V2B's quiescent (tremolo-off) operating point, driven from the printed 270 V rail.

- **Close agreement across the rest of the amp.** Simulated BP2 (252.3 V vs 260 V), V2A cathode (161.1 V vs 163 V), V2B cathode (1.64 V vs 1.7 V) and V4 cathode (8.46 V vs 8.5 V, about 47 mA total cathode current and 10.8 W anode dissipation) all sit within 0.5–3.8% of the factory figures. V2B's quiescent plate (161.0 V) lands squarely inside the 145–165 V oscillator swing printed on OS/051.
- **V1 (EF86) residual.** V1's anode simulates at 84.5 V against the printed 215 V, and its cathode sits at 3.54 V against 2.7 V. Both gaps stem from one single limitation in the v0 EF86 model: the Koren pentode equation pairs a soft-threshold plate term with a hard-cutoff screen term. Behind R4's unusually high 5.5 MΩ resistance, the hard-cutoff screen draws only ~20 µA near cutoff, allowing the simulated screen to rise to 143.6 V while the plate's soft tail still conducts 0.76 mA instead of the ~0.20 mA that OS/051's 215 V plate figure implies. That 0.56 mA excess across R7 (1.5 kΩ) adds +0.84 V to V1's cathode, turning 2.70 V into 3.54 V.

## Notes on the source drawing

Several details on the available scan of OS/051 warrant explicit caveats:

- **V2B plate to V2A grid scan dropout.** On the scanned drawing, a horizontal wire leaves V2B's plate (pin 6) going left and a horizontal wire leaves V2A's grid (pin 2) going right, both ending at the exact same column between the two triode halves with the short vertical connecting segment missing in reproduction. The redrawn schematic restores that vertical link, which is required by the direct-coupled cathode follower and confirmed by the printed 163 V at V2A's cathode.
- **C11 and VR1 legibility.** The final digit of C11 touches the `µ` symbol on the scan and is read as 0.001 µF. The taper word printed below `VR1 1M` is smudged beyond legibility, so no taper is claimed here.
- **Unprinted ratings and mains fuse.** OS/051 prints a wattage rating only on R15 (5 W), prints no working voltage on C2 or C5, and draws no mains fuse. A modern build should add a primary mains fuse and a three-wire grounded power cord.
- **Drawing wording quirks.** OS/051 prints "PRIMARY IMP. ANODE TO ANODE 5K" beside the single-ended output transformer — wording carried over from JMI's push-pull sheets — and labels the footswitch's open contact "OFF" and its grounded contact "ON", naming the switch contact state rather than the tremolo state (grounding the C7–C8–R13 junction stops the oscillator).
