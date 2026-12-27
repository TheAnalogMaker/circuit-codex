# B-15NF — Ampeg B-15NF Portaflex-style

The **B-15NF** is the fixed-bias, single-baffle revision of the Portaflex line
that Ampeg built from about 1965 to 1971. Ampeg drew it and its 12-inch sister on a
single factory sheet titled **MODEL NOS B-12-NF & B-15-NF**, marked **U.S.
Patent 3183305** and manual page **-58-**, with the same six bottles as the
B-15N and B-15NC: three **6SL7** twin triodes, two **6L6GC** beam power tubes,
and a **5AR4** rectifier (simulated here with the site's **GZ34** model, its
equivalent with the same 5DA basing).

The tube complement matches the later revision-C **B-15N** drawing on this site,
but the B-15NF is a simpler circuit. The drawing prints no date, no output power
and no potentiometer tapers; the years and the 25 W figure on this page come from
the published model history.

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
jack connected straight to V2 pin 4 with no series resistor, over a **2.2 MΩ**
grid leak. Its contact grounds the grid when nothing is plugged in.

**Preamp stages.** Beyond the input grid, both channels are identical. Each
first stage runs a **470 kΩ** plate load (165 V printed) over an unbypassed
**5.6 kΩ** cathode (2.2 V printed). A **0.022 µF** coupling capacitor feeds a
**1 MΩ** volume control whose wiper drives the second stage directly. Each
second stage runs a **220 kΩ** plate load (175 V printed) over an unbypassed
**2.2 kΩ** cathode (2 V printed), coupled by **0.022 µF** into its passive tone
network.

**Passive Bass and Treble network.** Each channel has its own; a dashed outline
marks part of it on the drawing. From the 0.022 µF
coupler, **220 kΩ** feeds the top of a **1 MΩ** Bass pot grounded through
**22 kΩ**, with **0.001 µF** from the top lug to the wiper and **0.01 µF** from
the bottom lug to the wiper. Unlike the B-15N revision C, a **270 kΩ** resistor
also shunts that Bass wiper node to ground. In the treble path, **470 pF**
(printed ".00047") feeds the top lug of a **1 MΩ** Treble pot whose bottom lug
goes to ground through **0.0047 µF**. A **120 kΩ** resistor links the Bass
wiper to the **Treble wiper**, and the **270 kΩ** mixing resistor to the driver
grid leaves from that same point. The drawing shows its lead hopping over the
wire to the pot's top lug, so the two are not joined.
Both channels meet at V3 pin 1, which is also tapped by the **EXT. AMP.** jack.

**Stacked-cathode driver and global feedback.** V3 is a self-balancing
(floating) paraphase inverter built from **470 kΩ** and **510 kΩ** resistors in
series between its two plates (235 V at pin 2, 225 V at pin 5), with the
midpoint coupled by **0.022 µF** to pin 4 over a **470 kΩ** grid leak. The two
cathodes are stacked, as on the B-15N revision C. The difference is at the
bottom: there the 1 kΩ goes straight to ground, and here it goes through the
speaker plug.

- **220 Ω** connects **in series between pin 3 (2.4 V) and pin 6 (2.2 V)**, not
  from pin 3 to ground.
- Pin 6 returns to ground through a **1 kΩ** resistor to the circled **F**
  interlock node, bypassed directly to chassis ground by **25 µF · 25 V**.
- The **10 kΩ** global negative feedback resistor comes from the **OT-214
  green 16 Ω end**, **hops over** V3 pin 1, and lands on **V3 pin 3's
  cathode** — not on the pin 1 grid.

The voltage difference across the stacked 220 Ω resistor is just 0.2 V
(0.91 mA), while the 1 kΩ below it sits at 2.2 V (2.2 mA total), about what the
two plate currents add up to.

The middle digit of the 510 kΩ resistor is clogged on the published scan. 510 kΩ
is the likeliest reading, and no printed voltage can confirm it.

**Output stage and speaker interlock.** Two **0.022 µF** couplers drive the
**6L6GC** pair through **1 kΩ** grid stoppers and **270 kΩ** grid returns to the
**−50 V** bias line. Both cathodes connect directly to ground, and both screens
share one supply node (read as **425 V**) with no screen stoppers. There is no 250 Ω · 10 W
dummy load across the secondary. The **OT-214** secondary has a **green 16 Ω**
end, a **yellow 8 Ω** tap and a **black** common lead. The **EXT.
SPKR.** jack has no grounded part: its tip goes to the internal 8 Ω speaker
(socket pin 1), its switch contact to the yellow 8 Ω tap, and its barrel to the
green 16 Ω end. With the jack empty, the internal speaker runs from the 8 Ω tap.
A plug opens the contact and puts the external speaker in series with the
internal one across the full 16 Ω winding.

Inside the mating 4-pin speaker plug, **pin 2 (red, joined to black and F) is
linked to pin 3 (white, chassis ground)**. Plugging in the speaker therefore
completes both the output transformer's return and V3's 1 kΩ cathode path.

## Power supply, negative bias and hum balance

The **PT-108** power transformer feeds a **5AR4** rectifier with a **STANDBY
SW.** in the high-voltage centre tap to ground. The **30 µF · 600 V** reservoir
also feeds the OT-214 centre tap; the drawing prints no voltage there, only
**430 V** at each 6L6GC plate. A **1 kΩ · 10 W** resistor leads to the screen
node, filtered by **40 µF · 500 V**. Two separate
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
ground. On the mains side (`117 V A.C.`), one plug lead passes through the
**ON-OFF** switch and a **3 A** fuse to the primary, and the other goes straight
there. The **GROUND SW.** is a changeover that ties one **0.05 µF · 1000 V**
capacitor to ground to either the point between switch and fuse or the other plug
lead. The drawing shows its arm between the two contacts.

## Operating point versus the printed sheet

Two voltages are given to the simulation. One is **430 V**, the figure at the
output plates: the drawing prints no supply voltage and no transformer winding
resistance, so plates and supply share it here. The other is the bias line, read
as **−50 V**. Its first digit is unclear on the published scan, and 3, 6 or 8
cannot be ruled out by eye. Rough arithmetic on the bias supply favours −50 V.

| Point | Printed | Simulated |
|---|---|---|
| 6L6GC screens | 425 V | 424.3 V |
| First stage plate / cathode (both channels) | 165 V / 2.2 V | 174.1 V / 2.32 V |
| Second stage plate / cathode (both channels) | 175 V / 2 V | 180.2 V / 1.88 V |
| V3 pins 2 / 3 | 235 V / 2.4 V | 227.9 V / 2.41 V |
| V3 pins 5 / 6 | 225 V / 2.2 V | 220.1 V / 2.20 V |

The middle digit of the screen voltage is clogged on the scan. 425 V is the
likeliest reading, since 455 or 465 V would sit above the plates. The digits of
430, 235 and 225 V are partly filled in too, and these are the likeliest
readings. The sheet's
readings were taken with a 20,000 Ω/V meter, which pulls high-resistance points
such as the first-stage plates down a little.

## Drawn schematic notes

The 8 Ω tap and the internal speaker's hot lead appear as named connections
(`T2 8Ω TAP`, `SPEAKER`). The speaker plug's link is drawn as if plugged in, and
the ground switch in one of its two positions. The tube heaters are described in
the sheet's notes rather than drawn.
