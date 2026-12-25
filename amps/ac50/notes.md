# AC50 — Vox AC50 Mark 1-style

The AC50 is Jennings Musical Industries' 50-watt guitar head, designed in 1963,
according to the Vox AC50 archive, so the Beatles could be heard over larger
audiences. This page documents the single-channel, valve-rectified circuit from
JMI drawing **OS/044** (*"AC 50 AMPLIFIER CIRCUIT"*). "Mark 1" is that
archive's name for it and is not on the drawing.

Where the AC15 and AC30 run cathode-biased EL84s with no tone stack and a Top
Cut after the inverter, the AC50 breaks with that pattern in the power amp and
adopts the AC30's Top Boost preamp as its only channel. Two **EL34** valves run
on fixed bias behind a **GZ34** rectifier, driven by a long-tailed-pair phase
inverter with no negative feedback.

## Circuit walkthrough

**Inputs and first stage (V1, 12AU7).** Two switched 1/4-inch jacks feed V1A's
grid through individual **68 kΩ** grid stoppers (**R1** and **R2**). Both jacks
ground their own tips when unplugged, and the single **1 MΩ** grid leak (**R3**)
sits on the jack side of **R2**. With one guitar plugged into either jack, the
unused jack grounds the far end of its 68 kΩ resistor, so both inputs act as
equal-sensitivity 68 kΩ / 68 kΩ dividers (−6 dB); with two instruments plugged
in together, both resistors mix passively into the grid and **R3** supplies the
DC return.

**V1** is a medium-mu **12AU7** (ECC82) rather than a 12AX7, with a **100 kΩ**
anode load (**R5**) and a **1.5 kΩ** cathode resistor (**R4**) bypassed by
**25 µF**. Only one triode half of the 12AU7 appears on OS/044; the second half
is not drawn. V1A couples through **0.022 µF** to the **500 kΩ** volume pot
(**VR1**), bridged from top lug to wiper by a **100 pF** bright capacitor.

**Top Boost stage and tone stack (V2, 12AX7).** VR1's wiper drives **V2A**, a
standard **100 kΩ** / **1.5 kΩ** (bypassed by **25 µF**) gain stage. V2A's
anode couples directly to the grid of **V2B**, a cathode follower whose anode
connects straight to the V2 supply rail and whose cathode sits over a **56 kΩ**
load (**R9**).

The treble and bass controls (unnamed on OS/044) hang off V2B's cathode: a **47 pF** treble
capacitor feeds the hot lug of the **1 MΩ log** Treble pot (**VR2**), while a
**100 kΩ** slope resistor (**R10**) feeds two **0.022 µF** capacitors (**C6**
and **C7**). One detail sets this Top Boost network apart from a Fender or
Marshall ladder: the **1 MΩ log** Bass pot (**VR3**) is wired as a
**three-terminal divider**, not a strapped rheostat. One end meets the cold
end of Treble and **C6**, the other goes straight to ground, and **R11**
(**10 kΩ**) shunts its wiper (where **C7** lands) to ground.
Bass is strongest with the wiper at the earthed end, so our drawing takes that
end as clockwise. The factory sheets do not say which end is which.

**Phase inverter (V3, 12AX7).** The Treble wiper couples through **0.01 µF**
into a symmetrical **long-tailed pair**: **100 kΩ** anode loads (**R13** and
**R17**), a **1.2 kΩ** shared cathode resistor (**R16**) over a **47 kΩ** tail
(**R15**), and two **1 MΩ** grid leaks (**R12** and **R18**) returned to the
tail junction. V3B's grid bypasses straight to ground through **0.1 µF**
(**C9**); there is no negative-feedback loop from the output transformer and no
Top Cut control.

**Output stage (V4 and V5, EL34).** Two **0.1 µF** coupling capacitors drive
**220 kΩ** grid leaks (**R19** and **R20**) returned to the fixed-bias rail,
followed by unusually large **47 kΩ** control-grid stoppers (**R21** and
**R22**). On OS/044, V3A's anode drives the lower EL34 (**V5**) through **R19**
and V3B's anode drives the upper EL34 (**V4**) through **R20**. Both cathodes
and suppressor grids tie directly to ground. Screen grids feed from the
post-choke rail through a shared **800 Ω · 5 W** dropper (**R25**) and
individual **100 Ω** screen stoppers (**R23** and **R24**). The output
transformer carries a **3.5 kΩ** anode-to-anode primary whose centre tap feeds
from the reservoir ahead of the choke, and bare **15 Ω**, **8 Ω** and grounded
**common** secondary terminals rather than a speaker jack.

**Power supply and neon-clamped fixed bias.** Mains live and neutral pass
through a two-pole switch; live continues through a **3 A anti-surge fuse** and
a five-position voltage selector (**115 / 160 / 205 / 225 / 245 V**) to the
power transformer primary. The incoming earth goes to the chassis line, which
our sheet leaves out. (The L, N and E letters on the archived copy were added
later.) The **375–0–375 V** HT secondary returns its centre
tap to chassis through a **750 mA HT fuse** and feeds a **GZ34** rectifier
heated by its own transformer winding. Two separate centre-tapped heater
windings, **6.3 V · 3 A** and **6.3 V · 2 A**, are drawn on the secondary side.
OS/044 does not say which valves each one feeds; two EL34 heaters at 1.5 A each
would account for the 3 A winding.

After the GZ34 cathode, a **22 Ω · 6 W** surge resistor (**R26**) feeds the
first **32 µF** reservoir capacitor (**C12**) and the output-transformer primary
centre tap. An **8 H · 100 mA** choke (**CH1**) and a second **32 µF** capacitor
(**C13**) form the main smoothed HT rail (**B+2**), which feeds the **800 Ω ·
5 W** screen dropper and three parallel preamp droppers: **22 kΩ** (**R14**) /
**16 µF** for the phase inverter, **10 kΩ** (**R8**) / **32 µF** for V2, and
**22 kΩ** (**R27**) / **16 µF** for V1.

Fixed bias is tapped from one **375 V** end of the HT secondary through a
**330 kΩ** series resistor (**R28**) into a **neon lamp** (**PL1**) shunted to
ground, which clamps the AC swing before half-wave rectification by a diode
(**D1**, type not printed) whose cathode faces the neon. Two **8 µF** electrolytic capacitors (**C17** and **C18**,
positive leads to ground) and a **220 kΩ** resistor (**R29**) smooth the
resulting negative supply, labelled **−32 to −35 V** on OS/044. A **250 kΩ
linear** trim pot (**VR4**) sits from that rail through its wiper and a
**100 kΩ** resistor (**R30**) to ground, with its bottom lug left open — a
fail-safe wiring in which an open wiper pushes the bias more negative rather
than lifting it toward zero.

## What OS/044 leaves open

- **No voltage chart or HT rail voltage.** OS/044 prints only **−32 to −35 V**
  on the bias line and no other DC voltages. The **440 V** reservoir figure and
  **150 Ω** choke resistance used below are estimates from the 375–0–375 V
  secondary, GZ34 rectifier, 22 Ω surge resistor and 32 µF reservoir — not
  factory measurements.
- **Choke inductance.** The choke is lettered with a dot between "100mA" and
  "8H". We read **8 H**, a usual size for a 100 mA smoothing choke, but the
  lettering alone cannot rule out 0.8 H. The DC figures below do not depend on it.
- **Second half of the 12AU7.** Only one triode section of V1 is drawn on
  OS/044; the other half is not shown, so this page does not claim how it is
  terminated on the chassis.
- **Clipped scan edges.** The available scan clips the first letter of the
  company name at the left margin and clips the far right edge where the
  post-choke HT bus and the top preamp rail meet. Both wires run straight to
  that edge, and the preamp has no other possible supply, so we join them
  directly; a part drawn in the missing strip could not be seen.
- **Unprinted ratings and designators.** **R1–R20** and **VR1** are written on
  the archived copy by hand, not in the draughtsman's lettering; all other
  references here are ours. No valve pin
  numbers are printed, so the pin numbering and triode-half order follow
  standard basing. No taper is printed for **VR1**, no capacitor voltage ratings
  appear, and only **R25** (800 Ω · 5 W) and **R26** (22 Ω · 6 W) carry wattage
  ratings. Construction types in the parts list are generic rather than read
  from the drawing.
- **Not drawn on OS/044:** standby switch, any lamp besides the bias-supply
  neon (whether that one shows on the panel is not stated), heater wiring to the
  valves, speaker jack, and drawing date. The 1963–1965 production bracket and
  50 W advertised rating come from the Vox AC50 archive rather than the
  schematic itself. No factory board layout was located for OS/044.

## Operating point

Because OS/044 prints no HT or valve-pin voltages, the simulation drives the
reservoir (**BP1**) at an assumed **440 V**, models the 8 H · 100 mA choke at
an assumed **150 Ω** DC resistance, and holds the bias rail (**NBIAS**) at
**−33.5 V**, the midpoint of the printed **−32 to −35 V** range. Every figure
below is simulated from those assumptions:

| Node | Simulated (V) | Notes |
|---|---:|---|
| BP1 (reservoir / EL34 anodes) | 440.0 | Assumed supply (375–0–375 V + GZ34 + 22 Ω) |
| BP2 (post-choke main HT) | 436.6 | After CH1 (assumed 150 Ω DCR, ~22.8 mA) |
| BPSCR (screen junction) | 426.5 | After R25 (800 Ω · 5 W, ~12.7 mA total) |
| S4 / S5 (EL34 screens) | 425.8 | After 100 Ω screen stoppers (~6.3 mA each) |
| BPPI (B+3, phase inverter) | 399.0 | After R14 (22 kΩ) from BP2 |
| BPV2 (B+4, V2 rail) | 379.2 | After R8 (10 kΩ) from BP2 |
| BPV1 (B+5, V1 rail) | 378.2 | After R27 (22 kΩ) from BP2 (~2.66 mA draw) |
| P1A / K1A (V1A, 12AU7) | 112.6 / 3.98 | 100 kΩ anode, 1.5 kΩ cathode (~2.66 mA) |
| P2A / K2A (V2A, 12AX7) | 250.5 / 1.93 | 100 kΩ anode, 1.5 kΩ cathode (~1.29 mA) |
| K2B (V2B cathode follower) | 249.3 | Direct-coupled from P2A; 56 kΩ cathode load |
| P3A / P3B (PI anodes) | 313.7 / 313.7 | Equal 100 kΩ loads (~0.85 mA per half) |
| KPI / JPI (PI cathode / tail) | 82.3 / 80.2 | 1.2 kΩ over 47 kΩ (~1.71 mA tail) |
| NBIAS / G4 / G5 | −33.5 | Midpoint of printed −32 to −35 V range |

Two model details stand out. First, V1A's **12AU7** draws roughly 2.66 mA
through its 100 kΩ anode load and 22 kΩ supply dropper, pulling **BPV1** down
to about 378 V and idling the first stage at 113 V on the anode and 4.0 V on
the cathode. Second, at **−33.5 V** bias and **425.8 V** screens, the site's
single-anchor EL34 model (fitted at a 250 V screen) predicts **92.2 mA** plate
current per valve (**40.6 W** anode dissipation against the 25 W design-centre
limit) and **6.3 mA** screen current per valve. That over-prediction is the
same high-screen extrapolation seen on the Hiwatt DR103 and DR504 pages, not a
reading of a real AC50.
