# AC50 Mk3 — Vox AC50/4 Mark III-style

The AC50/4 Mark III is JMI's twin-channel, silicon-rectified 50 W head on a pair
of fixed-bias EL34 output valves. This page is read from Jennings Musical
Industries works drawing **OS/072** ("A.C 50/4 AMPLIFIER MK III", Issue 1 dated
7 January 1965), incorporating both later sheet revisions: Issue 2 (14 October
1965), which adds a CZ4 Brimistor surge limiter in the HT feed, and Issue 3
(1 December 1965), which raises the Brilliant channel's bright capacitor C17 from
100 pF to 150 pF and puts a switch in series with it.

## How the circuit is arranged

Compared with the cathode-biased EL84 AC30/6, the Mark III is a different
amplifier from input to power supply:

- **Two twin-input channels on a medium-mu ECC82 front end.** Both Normal and
  Brilliant carry two switched jacks with 68 kΩ grid stoppers and a 1 MΩ leak at
  the second jack's tip. V1 is an **ECC82 (12AU7)** rather than an ECC83: Normal
  uses V1a (pins 1/2/3, 47 kΩ anode load, 4.7 kΩ / 25 µF cathode, 0.022 µF
  coupler), while Brilliant uses V1b (pins 6/7/8, 100 kΩ anode load, 1.5 kΩ /
  25 µF cathode, 500 pF silver mica coupler). Brilliant adds a 150 pF silver
  mica bright capacitor (C17) across its 470 kΩ log volume control through the
  Issue 3 Brilliant switch (SW2).
- **Per-channel cathode-follower Treble/Bass tone stacks.** Each volume wiper
  drives its own ECC83 bottle — V2 for Normal, V6 for Brilliant — arranged as a
  100 kΩ / 1.5 kΩ (25 µF bypassed) gain stage direct-coupled into a 56 kΩ
  cathode follower. Each follower feeds an identical Vox-style Treble/Bass
  network (47 pF silver mica treble cap, 100 kΩ slope resistor, two 0.022 µF
  caps, 10 kΩ bass foot, 1 MΩ linear Treble and 1 MΩ log Bass).
  OS/072 does not say which end of a control is clockwise. Bass is strongest with
  the wiper at the earthed end, so our drawing takes that end as clockwise.
- **Floating paraphase phase inverter.** Both channels mix through 470 kΩ
  resistors (R12, R42) into V3a's grid (pin 2, 1 MΩ leak R16). V3 is an ECC83
  with both cathodes tied together over a bypassed 820 Ω resistor (R17 / C9)
  and matched 100 kΩ high-stability anode loads (R15, R18). Equal 470 kΩ
  summing resistors (R21, R20) bridge the two anodes and feed V3b's grid
  (pin 7, 1 MΩ leak R19) through 0.1 µF (C12), so V3b self-balances against V3a
  rather than using a long-tailed pair.
- **Fixed-bias EL34 output pair with individual bias presets and sensing
  resistors.** V3's anodes couple through 0.1 µF capacitors (C11, C13) to 1 kΩ
  grid stoppers (R26, R25) and 220 kΩ grid leaks (R24, R22). Each EL34 has its
  own 25 kΩ linear bias preset (RV5 for V4, RV4 for V5) wired in parallel above
  a shared 12 kΩ ground-return resistor (R23) and fed from the −50 V bias rail,
  giving an adjustment span from −24.5 V to −50.0 V. Each EL34 cathode
  (pins 1 and 8 strapped together) returns to ground through its own **47 Ω**
  resistor (R27, R28); the factory note instructs setting the presets for
  **2.2 V DC** across each 47 Ω resistor (46.8 mA per valve). Both screens draw
  from the post-choke 460 V rail through a shared 750 Ω · 3 W dropper (R29) and
  individual 100 Ω stoppers (R31, R30).
- **Output transformer and permanent load.** T2 is specified at 3.5 kΩ anode to
  anode with 0, 8 Ω and 15 Ω loudspeaker terminals. A **470 Ω · 3 W** resistor
  (R32) stays permanently wired across the 15 Ω and 0 terminals, probably to
  protect the transformer if the amplifier is run without a speaker. Our
  schematic draws one outlet across 15 Ω and 0 and leaves out the 8 Ω tap. No
  negative feedback is taken from the output transformer.
- **Silicon bridge HT and capacitive-dropper bias supply.** The mains primary
  offers five voltage-selector taps (115, 160, 205, 225 and 245 V) behind a
  two-pole mains switch (SW1) and a 3 A anti-surge fuse (F1). The 380 V, 250 mA
  secondary carries a 0.05 µF · 1500 V snubber (C26) and feeds a four-diode
  **BY100** bridge whose negative return runs to chassis through a 750 mA HT
  fuse (F2). The positive output passes through the Issue 2 **CZ4 Brimistor**
  surge limiter into the 32 µF · 500 V reservoir (C27, printed 470 V, feeding
  T2's centre tap), then an 8 H · 100 mA choke (L1) into a second 32 µF · 500 V
  capacitor (C28, printed 460 V). From there, separate droppers feed the screens
  (R29 750 Ω), the phase inverter (R14 22 kΩ, C10), the Brilliant channel
  (R43 10 kΩ, C16), and the Normal channel (R13 10 kΩ, C4 at 390 V, then R6
  22 kΩ to C3 at 300 V serving both halves of V1). The negative bias rail taps
  one end of the 380 V winding through two series 4 µF · 350 V electrolytics
  (C25, C24) shunted by 220 kΩ equalizing resistors (R47, R46) into a BY100
  clamp diode (−200 V) and two 33 kΩ / 8 µF · 150 V RC filter stages (R45/C23,
  R44/C22) yielding −50 V.

## What the drawing leaves open

- **Duplicated resistor number `R36`.** OS/072 prints `R36` on both V1b's
  100 kΩ anode load and its 1.5 kΩ cathode resistor. This page numbers them
  `R36a` (100 kΩ) and `R36b` (1.5 kΩ) so every part carries a unique reference.
- **What the 450 V beside each EL34 refers to.** The figure stands just under pin
  4 and its 100 Ω resistor, with no line leading to any electrode. This page
  reads it as the screen voltage. That fits the parts: the 10 V drop from the
  460 V rail through 750 Ω and 100 Ω is about 6 mA of screen current per valve.
  Read as the anode voltage, it would need about 430 Ω in each half of the
  output-transformer primary. The drawing prints no figure at the anodes.
- **Handwritten marks on the archived colour scan.** Later handwritten notes
  (".01uf .005uf") sit beside C11 and C13 on the colour scan, and an ohm sign
  beside R32. The black-and-white copy of the same issue has none of them and
  shows both capacitors printed as 0.1 µF, which our circuit follows.
- **No voltmeter convention or winding resistances.** OS/072 annotates working
  DC voltages beside the circuit without stating a meter impedance, tolerance,
  or transformer/choke DCR. In our simulation the 8 H choke resistance (550 Ω)
  is an estimate sized to reproduce the printed 470 V → 460 V drop. The output
  transformer's winding resistance is left out, so the simulated EL34 anodes sit
  at the 470 V of the centre tap.
- **V1's cathode voltages.** OS/072 prints 300 V at C3, 200 V at V1a's anode
  (47 kΩ load → 2.13 mA) and 12 V at V1a's cathode (4.7 kΩ → 2.55 mA), whereas
  2.13 mA across 4.7 kΩ gives 10.0 V. Likewise V1b prints 100 V at its anode
  (100 kΩ → 2.00 mA) and 3.5 V at its cathode (1.5 kΩ → 2.33 mA), where 2.00 mA
  gives 3.0 V. The drawing's general 10% resistor tolerance is wide enough to
  cover both gaps, and the 12 V is clear on the colour scan. The black-and-white
  copy has lost the thin "1" and seems to read 2 V.
- **Single-anchor EL34 screen current.** At −41.4 V grid bias and 460 V on the
  screens, the site's EL34 model puts idle screen current at 0 mA (its screen
  term cuts off when Vg2/11 + Vg1 ≤ 0), so the simulated 750 Ω screen dropper
  shows no idle drop and the estimated choke DCR (550 Ω) absorbs the 10 V drop
  on the preamp current alone (~18.1 mA). A physical amplifier carries idle
  screen current through both L1 and R29.
- **No board layout or pilot lamp.** OS/072 shows no pilot lamp, cabinet
  speaker specification or chassis layout; no board layout is drawn here.
- **Power rating.** The 50 W figure comes from the model designation ("A.C
  50/4") and JMI's 50 W series rating; OS/072 prints no measured output power.

## Operating point

BP1 (+470 V) and NBIAS (−50 V) are driven directly; BP2 (+460 V) follows from
the estimated choke resistance; and RV4/RV5 are trimmed to −41.38 V (within their
−24.5 V to −50.0 V range) to hit the factory 2.2 V target across R27 and R28
(46.8 mA per EL34). Every other row below is an independent simulation result from the drawn component values:

| Node | Simulated | OS/072 printed | Difference |
|---|---:|---:|---:|
| BP1 (C27 reservoir / T2 CT) | 470.0 V | 470 V | driven |
| BP2 (C28 post-choke) | 460.0 V | 460 V | estimate |
| V4 / V5 anodes (on BP1) | 470.0 V | — | — |
| V4 / V5 screens (pin 4) | 460.0 V | 450 V | +2.2% |
| BPN (C4 Normal V2 rail) | 365.7 V | 390 V | −6.2% |
| BPV1 (C3 V1 rail) | 279.8 V | 300 V | −6.7% |
| BPB (C16 Brilliant V6 rail) | 399.5 V | — | — |
| BPPI (C10 V3 PI rail) | 402.6 V | — | — |
| V1a anode (ECC82) | 187.7 V | 200 V | −6.1% |
| V1a cathode (4.7 kΩ) | 9.21 V | 12 V | −23.2% |
| V1b anode (ECC82) | 85.6 V | 100 V | −14.4% |
| V1b cathode (1.5 kΩ) | 2.91 V | 3.5 V | −16.8% |
| V2a anode (ECC83) | 241.3 V | 250 V | −3.5% |
| V2a cathode (1.5 kΩ) | 1.87 V | 2 V | −6.7% |
| V2b cathode (56 kΩ follower) | 240.1 V | — | — |
| V6a anode (ECC83) | 264.2 V | 250 V | +5.7% |
| V6a cathode (1.5 kΩ) | 2.03 V | 2 V | +1.5% |
| V6b cathode (56 kΩ follower) | 263.0 V | — | — |
| V3a / V3b anodes (ECC83 PI) | 272.2 V | 270 V | +0.8% |
| V3 shared cathode (820 Ω) | 2.14 V | 2.4 V | −10.8% |
| V4 / V5 cathodes (47 Ω each) | 2.20 V | 2.2 V | preset |
| V4 / V5 grids (via RV5 / RV4) | −41.4 V | — | preset |
| NBIAS (C22− bias rail) | −50.0 V | −50 V | driven |

Two details stand out in the table. First, V2a (241.3 V) and V6a (264.2 V)
straddle the 250 V printed on both anodes because Normal's 10 kΩ dropper (R13)
carries V1a and V1b in addition to V2, pulling BPN down to 365.7 V, while
Brilliant's 10 kΩ dropper (R43) serves V6 alone and sits at 399.5 V. Second,
V1a's cathode is the one figure outside 20%. V1's supply simulates 20 V below the
printed 300 V, and the site's 12AU7 model settles at 9.21 V, within 8% of the
10.0 V that the drawing's own anode drop implies. The simulated screens show no
drop from the 460 V rail because the EL34 model draws no screen current at this
grid voltage.
