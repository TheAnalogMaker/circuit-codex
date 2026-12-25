# AC80/100 — Vox AC80/100-style

By autumn 1963 Jennings Musical Industries needed a stage amplifier far louder
than the 30-watt AC30/6. Drawing **OS/036** — titled *"80-100 WATT AMPLIFIER
CIRCUIT"* and dated 26 September 1963 (checked by Derek Underdown and approved
by Dick Denney) — scaled the house idioms up to four EL34 output valves and a
silicon bridge rectifier while keeping cathode bias and omitting negative
feedback. Collector archives date the resulting cathode-biased AC80/100 heads
from late December 1963 — the first going to Paul McCartney — into the second
quarter of 1965, with a clean rating around 80 W RMS before JMI moved the model
to fixed bias in 1965.

## Single-channel preamp and Top Boost tone network

Unlike the three-channel AC30/6, the AC80/100 is a single-channel head with two
inputs and three front-panel controls: Volume (**RV1**), Treble (**RV2**) and
Bass (**RV3**).

- **Inputs (J1, J2) and V1 (ECC82).** Both inputs feed V1A's grid (pin 7)
  through 68 kΩ stoppers (**R2**, **R3**). **J2** (lettered *JK.B* on
  **OS/036**) carries a normalling contact that grounds **R3** when nothing is
  plugged into it, while **J1** (*JK.A*) sits across the 1 MΩ grid return
  (**R1**). With only **J2** occupied, its switch opens and the input sees
  **R3** into **R2 + R1** (about 1.1 MΩ, near full level); with only **J1**
  occupied, **J2** holds **R3** to ground so **R2** and **R3** form a 2:1
  (−6 dB) divider. **V1** is a medium-µ ECC82 (12AU7) rather than the AC30's
  ECC83 — lower gain and wider input headroom for bass and loud guitars — with
  a 100 kΩ anode load (**R5**, printed 110 V), a bypassed 1.5 kΩ cathode
  (**R4**, **C2** 25 µF, printed 4.1 V), and its own 22 kΩ / 8 µF supply filter
  (**R6**, **C1**). **OS/036** draws only pins 6, 7 and 8 of **V1**; the other
  half (**V1B**, pins 1, 2 and 3) is not drawn and the sheet does not say what
  it does.
- **V2 (ECC83) and the Treble/Bass network.** **C3** (0.047 µF) couples V1A to
  the 500 kΩ log Volume pot (**RV1**), whose wiper drives **V2A** (pin 7)
  directly with no separate grid-leak resistor. **V2** reproduces the JMI
  **OS/010** Top Boost pair on a higher supply (360 V printed after **R9**
  10 kΩ and **C5** 32 µF): **V2A** (pins 6–8, 100 kΩ load **R7**, 1.5 kΩ ||
  25 µF cathode **R8**/**C4**) direct-coupled into cathode follower **V2B**
  (pins 1–3, 56 kΩ cathode load **R10**, printed 220 V). From V2B's cathode,
  signal feeds the same cathode-follower Treble/Bass network as the AC30/6 Top
  Boost: 50 pF treble capacitor (**C6**), 100 kΩ slope resistor (**R11**), two
  0.022 µF capacitors (**C7**, **C8**), 10 kΩ foot resistor (**R12**), 1 MΩ log
  Treble (**RV2**) and 1 MΩ log Bass (**RV3**). Just as on **OS/010**, **RV3**
  is wired as a three-terminal divider with its cold lug grounded beside
  **R12** rather than as a strapped rheostat, so Bass and Treble interact
  strongly through the midrange.

## Floating paraphase phase inverter (V3)

Where the AC15 and AC30 use an ECC83 long-tailed pair with a 47 kΩ tail,
**OS/036** uses an **ECC82 floating (self-balancing) paraphase** inverter on
**V3**. **C9** (0.047 µF) drives **V3A**'s grid (pin 2, with 1 MΩ leak
**R13**); both halves share an unbypassed 1.5 kΩ cathode resistor (**R16**,
printed 4.2 V) and equal 220 kΩ anode loads (**R14**, **R15**, printed 89 V)
off a 2.2 kΩ / 50 µF dropper (**R17**, **C10**). After the 0.1 µF coupling
capacitors (**C11**, **C12**), two 1 MΩ summing resistors (**R18**, **R19**)
bridge the upper and lower EL34 grid-drive buses and feed their midpoint into
**V3B**'s grid (pin 7). Any imbalance between the two output phases appears at
that summing junction and drives **V3B** to cancel it, keeping the two outputs
in opposite phase without a long tail resistor. There is no post-inverter Cut
control and no global negative-feedback loop.

## Four cathode-biased EL34s and power supply

The output stage carries four EL34 pentodes (**V4**–**V7**) in parallel
push-pull:

- **Grid, screen and anode stoppers.** Each drive bus returns to ground through
  a 330 kΩ leak (**R20**, **R21**) and feeds its pair through individual 47 kΩ
  control-grid stoppers (**R22**, **R29** on the upper pair; **R23**, **R30**
  on the lower pair). Each pair shares one 470 Ω screen resistor (**R32** for
  V4/V5, printed 410 V; **R28** for V6/V7) off the post-choke rail, and every
  EL34 carries its own 100 Ω anode stopper (**R25**, **R36**, **R24**, **R31**)
  between pin 3 and the 1.7 kΩ anode-to-anode output transformer (**T2**,
  lettered *TR2*). Every valve ties suppressor grid pin 1 externally to cathode
  pin 8.
- **Four individual 270 Ω / 100 µF cathode networks.** Rather than sharing a
  single low-value bias resistor like the AC30's four EL84s, each EL34 has its
  own 270 Ω cathode resistor (**R26**, **R33**, **R27**, **R34**) bypassed by
  100 µF (**C13**–**C16**), with **25 V** printed at all four cathodes. At
  25 V across 270 Ω, each bottle passes 92.6 mA of combined anode and screen
  current; subtracting ~9–10 mA of screen current leaves ~83 mA of anode
  current at roughly 397 V anode-to-cathode — around **33 W** of idle anode
  dissipation per valve, well above the Mullard EL34 25 W idle design-centre
  rating. Running all four EL34s that hot — alongside a continuous 10 W
  bleeder load in **R35** (18 kΩ) — matches the service accounts of early
  cathode-biased heads running hot enough to melt transformer wax before JMI
  redesigned the AC100 for fixed bias in 1965.
- **Solid-state bridge supply.** Mains enters through a DPST switch (**SW1a**,
  **SW1b**), a 3 A live-leg fuse (**F1**) and a five-tap primary selector
  (115 / 160 / 205 / 225 / 245 V) into **T1** (*TR1*). A 350 V secondary —
  shunted by **C17** (rated 1000 V WKG; capacitance figure clotted on the scan)
  — feeds four BY108 silicon diodes (**D1**–**D4**) in a full-wave bridge. A
  1 A HT fuse (**F2**) sits between the bridge positive output and the 100 µF
  reservoir (**C18**, printed 430 V), which feeds **T2**'s primary centre tap
  directly and supplies the rest of the amplifier through a 10 H, 250 mA choke
  (**L1**) into a second 100 µF capacitor (**C19**) and 18 kΩ bleeder
  (**R35**). Two separate 3.15-0-3.15 V heater windings — both centre-tapped to
  chassis earth — power the EL34 heaters and the preamp heaters plus pilot lamp
  **PL1** (*LP.L*).

## Voltages

**OS/036** annotates working voltages directly beside the nodes rather than in
a tabulated chart and prints no meter specification, no choke resistance and no
post-choke voltage at **C19**. Holding the reservoir (**BP1**) at its printed
430 V with **L1** DC-bridged puts every printed node within 16.2% of the sheet:

- **V1A (ECC82):** anode 111.1 V against 110 V (+1.0%) and cathode 3.92 V
  against 4.1 V (−4.4%).
- **V2 (ECC83):** supply node **BPV2** 373.5 V against 360 V (+3.7%), **V2A**
  anode 246.6 V against 220 V (+12.1%), **V2A** cathode 1.90 V against 1.7 V
  (+12.0%), and **V2B** cathode follower 245.4 V against 220 V (+11.5%). On the
  sheet itself, 1.7 V across 1.5 kΩ implies 1.13 mA through **V2A**, which
  drops 113 V across 100 kΩ (247 V at pin 6 from a 360 V supply), so the lower
  220 V print on **V2A** likely reflects moving-coil meter loading on the
  100 kΩ node alongside the omitted choke drop.
- **V3 (ECC82):** shared cathode 4.37 V against 4.2 V (+4.1%) and both anodes
  103.1 V against 89 V (+15.8%). The sheet's 4.2 V across 1.5 kΩ implies 1.40
  mA per triode and ~308 V across each 220 kΩ anode load, placing the live
  post-choke rail near 405–420 V rather than the 430 V reservoir.
- **V4–V7 (EL34):** upper screen pair **S45** simulates at 421.5 V against
  410 V (+2.8%), and each cathode (**K4**–**K7**) lands at 29.1 V against 25 V
  (+16.2%, 98.6 mA anode + 9.1 mA screen = 107.6 mA per bottle). Two omitted
  effects stack in the same direction: the ~70 mA post-choke load (bleeder,
  screens and preamp) drops roughly 8–11 V across an unprinted 10 H choke's
  winding resistance, lowering the screens toward 410 V, and the single-anchor
  EL34 model (anchored at 250 V screen) predicts slightly higher current when
  extrapolated to ~400 V screen-to-cathode.

## Notes on the redrawn sheet

Reference designators follow **OS/036**'s sequential numbering on **R1**–**R36**,
**C1**–**C19**, **RV1**–**RV3**, **L1** and **V1**–**V7**, with non-standard or
punctuated factory labels normalized to standard corpus classes (**J1**/**J2**,
**T1**/**T2**, **D1**–**D4**, **F1**/**F2**, **SW1a**/**SW1b**, **PL1**,
**SEL1**, **QS1**). **OS/036** prints three bare loudspeaker terminals
(*COM.*, *8 Ω*, *15 Ω*) with no jack; our sheet draws the 15 Ω terminal and
grounded common because the library transformer symbol has no secondary tap.
**T1**'s unused library centre-tap pin is left open because the 350 V bridge
secondary has no centre tap. **C17**'s capacitance figure is clotted on the
archived scan and left unstated rather than guessed, and no factory
board-layout drawing has been located, so no layout diagram is included here.
