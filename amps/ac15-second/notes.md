# AC15 Second Circuit — British-style AC15 (JMI OS/005)

Between Dick Denney's original AC1/15 and the familiar April 1960 third circuit
([OA/031](/amps/ac15/)), Jennings Musical Industries built a brief transitional
AC15 on drawing **OS/005**, titled *"AC/15 AMPLIFIER Nº 2 (CIRCUIT)"* and dated
4 December 1959. Roughly two hundred amplifiers were built to it.
It is the revision that introduced the **EF86** pentode, the **EZ81** rectifier,
a 300-0-300 V mains transformer and heavy smoothing — while keeping per-channel
tone controls and putting the **Vibravox Unit No. 2** tremolo components inside
a separate plug-in module connected to the chassis by a B9G plug and socket.

## Circuit walkthrough

**Channel II (EF86 and Vibravox tremolo).** Two switched input jacks feed
220 kΩ mixing resistors onto a 1 MΩ grid leak and the EF86 control grid
(pin 9). Channel II's **Tone** control sits directly on the EF86 grid: a 250 kΩ
linear variable resistor in series with a 0.01 µF capacitor to ground, forming
a passive treble-cut filter against the 220 kΩ input resistors. The EF86 runs
with a 470 kΩ anode load, a 1 MΩ / 220 kΩ screen-grid voltage divider on pin 1,
suppressor grid pin 8 tied to the cathode, and a 1.5 kΩ cathode resistor
bypassed by 25 µF (12 V).

Amplitude tremolo acts directly on the EF86 stage rather than on a separate
modulator valve, and by more than one path. The pentode half of the **ECF82**
(`V2A`, pins 2, 3, 6 and 7, seated on the main chassis) drives a three-stage RC
phase-shift oscillator (three 0.01 µF capacitors over 470 kΩ plus the 2 MΩ
linear **Tremolo Speed** control, and two 1 MΩ resistors returned to ground
through one pole of the external DPST footswitch). Its cathode (pin 7) is not
earthed: it shares the EF86's 1.5 kΩ resistor and 25 µF capacitor, so the
oscillator's current also moves the EF86's bias. Its low-frequency anode swing
passes through a 330 kΩ / 0.05 µF / 330 kΩ low-pass filter directly onto the
EF86 anode, while the **Deep / Soft** switch and the second pole of the
footswitch switch a 180 kΩ resistor from the EF86 screen grid to ground to pull
the screen lower. The drawing does not mark which switch position is Deep; we
take the closed one. Because the low-frequency oscillator swing rides on the
EF86 anode alongside the guitar signal, the output passes through a four-stage
high-pass ladder (three 0.005 µF / 1 MΩ sections plus a fourth 0.005 µF
capacitor) to strip out sub-audio thump before reaching the 500 kΩ log **Channel
II Volume** pot and a 0.01 µF coupler into the upper grid of the phase inverter.

**Channel I (ECF82 triode half).** Rather than adding another twin triode,
OS/005 puts the unused triode half of the same **ECF82** (`V2B`, pins 1, 8 and
9) to work as the second channel. Two switched jacks feed 220 kΩ mixing
resistors and a 1 MΩ grid leak into pin 9; the triode runs with a 220 kΩ anode
load and an 820 Ω cathode resistor bypassed by 25 µF (12 V). From the anode, a
0.022 µF capacitor and 250 kΩ linear variable resistor form **Channel I Tone**
to ground, while a second 0.022 µF capacitor couples to the 500 kΩ log
**Channel I Volume** pot and a 0.01 µF coupler into the lower grid of the
phase inverter.

**Phase inverter.** A **12AX7** long-tailed pair mixes the two channels at
opposite grids, just as the later AC15 does, with matched 100 kΩ (5%) anode
loads, 1 MΩ grid leaks returned to the tail junction, a **1 kΩ** shared cathode
bias resistor (later increased to 1.2 kΩ on OA/031) and a 47 kΩ tail. There is
no shared Top Cut control across the inverter outputs and no negative feedback
loop.

**Output stage.** Twin **EL84** pentodes couple from the inverter through
0.05 µF capacitors, 220 kΩ (10%) grid leaks and 10 kΩ grid stoppers. Unlike the
later OA/031 sheet, OS/005 puts **100 Ω** protection resistors in the **anode**
leads (pins 7 to the output transformer primary) and ties the screen grids
(pins 9) straight to the post-choke HT rail. Bias comes from one shared
130 Ω (8 W) cathode resistor bypassed by 50 µF. The output transformer
prints 15 Ω, 8 Ω and 0 Ω secondary taps with no ground connection drawn.

**Power supply.** The mains transformer prints 250 V, 230 V and 200 V primary
taps (shown linked at 230 V), a single-pole mains switch on the 0 V lead, an
electrostatic shield tied to chassis, a 6.3 V (3 A) heater winding (one side of
the heater line is earthed at the ECF82, pin 4) and a 300-0-300 V (120 mA) HT
secondary feeding an **EZ81** full-wave rectifier. A dual 16+16 µF (450 V)
electrolytic flanks an 8 H (120 mA) choke; the post-choke rail supplies the
output transformer centre tap, both EL84 screens, and two parallel 47 kΩ
droppers — each decoupled by an 8 µF (500 V) capacitor — one for the phase
inverter and one shared by both preamps and the Vibravox plug-in module.

## Operating point and scope

Drawing OS/005 prints **no DC voltages** anywhere on the sheet. To establish a
working DC reference, the SPICE netlist drives the post-choke rail (`BP1`) at
an assumed **+315 V** — borrowed from the printed post-choke rail of the April 1960
AC15 (OA/031), which has the same 300-0-300 V secondary, EZ81 and 16+16 µF but a
larger choke. The true figure for this amplifier is not known.

At `BP1 = +315 V`, the pair of EL84 output valves settles at **+311.1 V** on
each anode (dropping 3.9 V across the 100 Ω anode stoppers) and **+11.2 V** on
the shared 130 Ω cathode resistor, drawing 39.0 mA of anode current and 4.1 mA
of screen current per valve (11.7 W plate dissipation each — right at the EL84
design-centre limit). The 12AX7 phase inverter sits at **+194.0 V** on both
anodes over a **+59.9 V** cathode and **+58.6 V** tail junction (`BPP = 256.4 V`).

The pentode half of the ECF82 (`V2A`) is excluded from the static DC netlist
because it runs as a phase-shift oscillator with no fixed operating point. The
figures here and on the sheet are therefore for the amplifier with the Vibravox
unit unplugged, when `V2A` has no supply. With the unit plugged in, `V2A` loads
the preamp rail and adds its cathode current to the EF86's 1.5 kΩ resistor.
Solving the same model with `V2A` conducting but not oscillating moves the
preamp rail from 246.9 V to about 217 V, the EF86 anode to about 153 V and its
cathode to about 1.0 V. Unplugged, the EF86 (`V1`) sits at **+111.0 V** anode,
**+33.2 V** screen and **+0.53 V** cathode, and the ECF82 triode (`V2B`) sits at
**+39.0 V** anode and **+0.78 V** cathode — reflecting the high transconductance
of the ECF82 triode working into a 220 kΩ plate load.

## Reading notes on OS/005

- **Unprinted ratings.** OS/005 prints no reference designators, no DC voltage
  figures, no transformer maker or part numbers, no output primary impedance, no
  film-capacitor working voltages, and no resistor wattages apart from the 130 Ω
  8 W EL84 cathode resistor. Nothing unprinted is invented in the parts list.
- **Control directions.** OS/005 is a schematic and shows no clockwise end on
  any control. The sheet's directions are our reading: clockwise is louder on
  the Volumes, brighter on the Tones (more resistance, less treble cut) and
  faster on Speed (less resistance).
- **Soft scan characters.** The Channel II Tone value (`VR1`) is read as 1/4 MΩ
  because its lower figure is shaped like the 4 of the Channel I Tone; 1/2 MΩ is
  possible. The Channel I cathode resistor (`RK2`) looks like 320 Ω, but this
  scan has lost the left side of other 8s too, so it is read as 820 Ω. The
  working voltage of the EL84 cathode capacitor (`CKO`) cannot be read, and its
  50 µF could be 60 µF, though other 5s on this scan close up the same way. The end
  of `RM1` stops just short of the EF86 anode wire where the ink is worn; it is
  drawn joined. On the archived OS/005 copy, the second zero of the fourth 0.005
  µF Channel II coupling capacitor (`CHP4`) is faint (0.015 µF is possible) and
  the final digit of the Channel I tone capacitor (`CT2`, listed as 0.022 µF
  matching `CO1` directly above it; possibly 0.025 µF) is partly clipped. These
  doubts are repeated in the parts list.
- **B9G Vibravox boundary.** The schematic encloses the Vibravox Unit No. 2
  passives and switches inside the plug-in boundary while keeping both halves of
  the ECF82 and the external DPST footswitch outside it, as the dashed boundary
  on OS/005 does. Most of the circled plug pin numbers are too worn to read.