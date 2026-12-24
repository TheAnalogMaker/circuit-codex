# B-15NF — Ampeg B-15NF Portaflex-style

The **B-15NF** is the fixed-bias, single-baffle revision of the Portaflex line
that Ampeg built from 1965 to 1971. Ampeg drew it and its 12-inch sister on a
single factory sheet titled **MODEL NOS B-12-NF & B-15-NF**, marked **U.S.
Patent 3183305** and manual page **-58-**, with the same six bottles as the
B-15N and B-15NC: three **6SL7** twin triodes, two **6L6GC** beam power tubes,
and a **5AR4** rectifier (simulated here with the site's **GZ34** model, its
equivalent with the same 5DA basing).

Although the tube complement matches the later revision-C **B-15N** drawing on
this site, the B-15NF is a meaningfully simpler, cleaner, and internally
consistent circuit. Every single printed DC voltage on the sheet matches the
simulated circuit closely, with no disputed nodes.

## Symmetric 6SL7GT basing convention

The RCA 6SL7-GT uses **8BD** basing: pins 1, 2 and 3 are grid, plate and
cathode of unit 2 (called unit B here), and pins 4, 5 and 6 are grid, plate and
cathode of unit 1 (called unit A here). The two triode sections inside the
envelope are identical, and Ampeg numbers the pins directly on the schematic:
in both channels the first stage uses pins 4, 5 and 6 and the second stage uses
pins 1, 2 and 3. In the driver and paraphase inverter (V3), the top driven half
uses pins 1, 2 and 3 (`V3B`) and the lower inverted half uses pins 4, 5 and 6
(`V3A`).

## Circuit walkthrough

**Two different input arrangements.** Unlike the B-15N revision C, the B-15NF
has **no ULTRA HI or ULTRA LO switches**, no input bright bypass capacitor, and
no volume bright cap. Channel 1 has two input jacks, each feeding V1 pin 4
through its own **120 kΩ** series resistor over a **5.6 MΩ** grid leak. The
first jack is unswitched; the second is a switching jack whose normally closed
contact shunts **100 kΩ** to ground when unplugged, reducing gain on the first
jack until a plug is inserted into the second. Channel 2 has a single switching
jack connected straight to V2 pin 4 with no series resistor, behind a **2.2 MΩ**
grid leak.

**Preamp stages.** Beyond the input grid, both channels are identical. Each
first stage runs a **470 kΩ** plate load (165 V printed) over an unbypassed
**5.6 kΩ** cathode (2.2 V printed). A **0.022 µF** coupling capacitor feeds a
**1 MΩ** volume control whose wiper drives the second stage directly. Each
second stage runs a **220 kΩ** plate load (175 V printed) over an unbypassed
**2.2 kΩ** cathode (2 V printed), coupled by **0.022 µF** into its passive tone
board.

**Passive Bass and Treble tone board.** Each channel carries its own dashed
printed network (no P.E.C. number is printed on the sheet). From the 0.022 µF
coupler, **220 kΩ** feeds the top of a **1 MΩ** Bass pot grounded through
**22 kΩ**, with **0.001 µF** from the top lug to the wiper and **0.01 µF** from
the bottom lug to the wiper. Unlike the B-15N revision C, a **270 kΩ** resistor
also shunts that Bass wiper node to ground. In the treble path, **470 pF**
(printed ".00047") feeds the top lug of a **1 MΩ** Treble pot whose bottom lug
goes to ground through **0.0047 µF**. A **120 kΩ** resistor links the Bass
wiper to the Treble wiper, and the **Treble wiper is strapped straight to its
top lug**, where the **270 kΩ** mixing resistor leaves for the driver grid.
Both channels meet at V3 pin 1, which is also tapped by the **EXT. AMP.** jack.

**Stacked-cathode driver and global feedback.** V3 is a self-balancing
(floating) paraphase inverter built from **470 kΩ** and **510 kΩ** resistors in
series between its two plates (235 V at pin 2, 225 V at pin 5), with the
midpoint coupled by **0.022 µF** to pin 4 over a **470 kΩ** grid leak. The key
difference from the B-15N revision C sits under the two cathodes:

- **220 Ω** connects **in series between pin 3 (2.4 V) and pin 6 (2.2 V)**, not
  from pin 3 to ground.
- Pin 6 returns to ground through a **1 kΩ** resistor to the circled **F**
  interlock node, bypassed directly to chassis ground by **25 µF · 25 V**.
- The **10 kΩ** global negative feedback resistor comes from the **OT-214
  16 Ω green tap**, **hops over** V3 pin 1, and lands on **V3 pin 3's
  cathode** — not on the pin 1 grid.

The voltage difference across the stacked 220 Ω resistor is just 0.2 V
(0.91 mA), while the 1 kΩ below it sits at 2.2 V (2.2 mA total). Every figure
agrees physically with the tube's rating and with the simulation.

**Output stage and speaker interlock.** Two **0.022 µF** couplers drive the
**6L6GC** pair through **1 kΩ** grid stoppers and **270 kΩ** grid returns to the
**−50 V** bias line. Both cathodes connect directly to ground, and both screens
share the **425 V** node with no screen stoppers. There is no 250 Ω · 10 W
dummy load across the secondary. The **OT-214** secondary provides a **16 Ω
green** tap, an **8 Ω yellow** tap, and a **black** common lead. The **EXT.
SPKR.** switching jack puts the green 16 Ω tap on its tip and opens the yellow
8 Ω normal contact feeding pin 1 of the 4-pin speaker socket. On the mating
speaker plug, **pin 2 (red, tied to black and F) is jumpered to pin 3 (white,
chassis ground)**, so inserting the speaker plug completes both the output
transformer return and V3's 1 kΩ cathode ground path.

## Power supply, negative bias and hum balance

The **PT-108** power transformer feeds a **5AR4** rectifier with a **STANDBY
SW.** in the high-voltage centre tap to ground. The **30 µF · 600 V** reservoir
sits at **430 V** (both 6L6GC plates). A **1 kΩ · 10 W** resistor drops this to
the **425 V** screen node, filtered by **40 µF · 500 V**. Two separate
**22 kΩ · 1 W** resistors branch off that screen node — each with its own
**40 µF · 500 V** filter capacitor — one feeding the preamp rail and the other
feeding the driver rail.

The fixed negative-bias supply taps the high-voltage secondary at 5AR4 pin 4
through **100 kΩ · 2 W**, with **56 kΩ** to ground on the AC side of a **10D6**
silicon diode (cathode toward the AC feed, anode toward the bias line). On the
DC side sit **47 kΩ** to ground and a single **100 µF · 100 V** electrolytic
capacitor with its **positive terminal to ground** and negative terminal on the
**−50 V** bias line.

The **6.3 V** heater winding supplies V1–V5 and **two #47 pilot lamps** in
parallel. A **100 Ω HUM CONTROL** pot spans the winding, and its **wiper runs
back to the −50 V bias line**, holding the heaters negative relative to
ground. On the mains side (`117 V A.C.`), the sheet draws a **3 A** fuse, an
**ON-OFF** switch, and an SPDT **GROUND SW.** feeding a single **0.05 µF ·
1000 V** capacitor to chassis ground.

## Operating point versus the printed sheet

Driven at the sheet's own **430 V** plate rail and **−50 V** bias line, the
simulated circuit lands tightly on every printed reading (sheet note: *"Voltage
reading with 20,000 Ω/volt meter. D.C. VOLTAGE READINGS WITH NO SIGNAL
INSERTED."*). The preamp plates read slightly higher in simulation because a
20,000 Ω/V meter loads a 470 kΩ plate circuit down on its 250 V range, while the
screen node (424.3 V against 425 V) and stacked driver cathodes (2.41 V against
2.4 V, 2.20 V against 2.2 V) agree to within a fraction of a percent.
