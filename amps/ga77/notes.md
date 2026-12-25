# GA-77 — Gibson GA-77 Vanguard-style

Gibson's 25 W fifteen-inch combo of the mid-to-late 1950s breaks almost every
habit of the smaller GA amplifiers. Where the GA-30 and GA-40 put sharp-cutoff
pentodes at the input, paraphase inverters in the middle, and cathode bias at
the output, the GA-77 Vanguard reads like a bridge between Kalamazoo, Fullerton
and Dartford: a dual-channel 12AY7 front end with four shorting jacks, a 12AX7
mixing stage direct-coupled to a cathode follower, a two-knob Treble/Bass tone
stack that Dick Denney later adapted for the Vox AC30 Top Boost, a 12AU7 driver
and split-load cathodyne phase inverter, and a fixed-bias pair of 5881s fed by a
5V4G rectifier.

## Inputs and two channels

Both channels share one 12AY7 (V1) over a single 820 Ω cathode resistor bypassed
by 20 µF, and both use the same two-jack switched input network: two 68 kΩ grid
stoppers and one 1 MΩ leak. Each channel's lower jack grounds its own tip
through its normalling contact when unplugged, while the upper jack's normalling
contact feeds the lower jack's tip. Plugging into the lower jack alone lifts the
ground shunt and parallels both 68 kΩ resistors for a full 1 MΩ input impedance;
plugging into the upper jack alone leaves the lower jack grounded and turns the
two 68 kΩ resistors into a −6 dB voltage divider.

Channel 1 (V1A) couples through 0.02 µF into a 1 MΩ volume control and a 270 kΩ
mixing resistor into V2A's grid. Channel 2 (V1B) adds a single-knob 2 MΩ blend
tone control around its 1 MΩ volume pot: 500 pF (lettered ".0005") feeds the
tone pot's top lug from the 0.02 µF coupler, 0.005 µF bleeds its bottom lug to
ground, and both wipers join ahead of the second 270 kΩ mixing resistor. Turning
the 2 MΩ knob toward the 500 pF end bypasses treble around the volume track;
turning it toward the 0.005 µF end rolls highs off to ground.

The archived drawing prints +120 V on V1A's plate and +130 V on V1B's plate
despite identical 100 kΩ loads to rail "C" (the supply arrow below V1B's 100 kΩ
omits the "C" lettering, though it feeds from the same node). That 10 V spread
sits inside normal dual-triode section tolerance; the simulation lands at
+132.7 V on both plates and +2.03 V on the shared cathode (against +2.1 V
printed).

## The cathode-follower tone stack

V2A (12AX7) mixes both channels on a 100 kΩ plate load off rail "C" and a 1.5 kΩ
cathode resistor bypassed by an electrolytic capacitor whose value the drawing
leaves unprinted. V2A's plate couples directly to V2B's grid (+170 V printed,
+166.7 V simulated), and V2B runs as a cathode follower with its plate straight
on rail "C" (+270 V printed) and a 56 kΩ cathode load to ground.

From V2B's cathode, two branches feed the Treble/Bass network: 50 pF to the top
of the 1 MΩ Treble pot, and a 100 kΩ slope resistor into the junction of two
0.02 µF capacitors. The upper 0.02 µF ties back to the Treble pot's cold lug and
the top of the 1 MΩ Bass pot; the lower 0.02 µF lands on the Bass wiper and a
10 kΩ foot resistor to ground, with the Bass pot's bottom lug grounded. V3A's
grid hangs straight on the Treble wiper and takes its DC ground reference
through the Treble and Bass tracks in series. This exact circuit — 12AX7
cathode follower on 56 kΩ into 50 pF, 100 kΩ, two 0.02 µF capacitors, 10 kΩ
foot, and 1 MΩ Treble and Bass pots — is the network Vox's archive credits as
the template for Dick Denney's 1961 AC30 Top Boost stage.

## Driver, feedback, fidelity and cathodyne

V3 is a 12AU7 medium-µ twin triode (µ = 17), well suited to swinging high-level
signal into the fixed-bias 5881 grids.

- **Driver (V3A):** 100 kΩ plate load off rail "B" (+86 V printed, +96.0 V
  simulated) and 1.5 kΩ cathode resistor (+3.4 V printed, +3.30 V simulated).
  A 100 kΩ negative feedback resistor runs from the output transformer's 8 Ω
  secondary over the top of V3A down to its cathode. A 50 Ω potentiometer wired
  as a rheostat (wiper strapped to its lower lug) in series with 0.1 µF shunts
  V3A's cathode to ground above roughly 1 kHz, reducing high-frequency feedback
  as the resistance is turned down — matching the "fidelity" presence control
  Blue Book dates from 1958.
- **Cathodyne phase inverter (V3B):** V3A couples through 0.02 µF to V3B's grid.
  V3B carries matched 56 kΩ plate and cathode loads (plate +205 V printed,
  +204.7 V simulated), with a self-bias cathode resistor above the 56 kΩ tail
  and a grid leak returning to their junction. Neither of those two resistors
  carries a printed value on the archived drawing. Because V3B's plate sits at
  +205 V off rail "B" (near +320 V), Ohm's law fixes V3B's current near 2.05 mA,
  which requires roughly 1.5 kΩ of self-bias resistance on a 12AU7 — matching
  the 1.5 kΩ cathode resistors on V2A and V3A. In the DC netlist, a 1.5 kΩ
  estimate reproduces V3B's +205 V plate within 0.2 %, while the grid leak
  carries zero DC grid current and moves no operating point.

## Standby mute, output stage and speaker switching

Rotary switch S1 has two three-position wafers (1 OFF, 2 STANDBY, 3 ON) rather
than a conventional B+ standby toggle. Wafer S1A opens the mains primary only in
Position 1 and keeps the power transformer energized in both Positions 2 and 3.
Wafer S1B sits between the two 0.1 µF phase-inverter coupling capacitors ahead
of the 5881 grid leaks and stoppers: it is open in Positions 1 and 3 and closes
in Position 2 (STANDBY), shorting the antiphase drive signals together to mute
the amplifier while high voltage remains on the output tubes.

V4 and V5 are 5881 beam power tubes with grounded cathodes, 1.5 kΩ grid
stoppers, and 220 kΩ leaks to the −50 V bias supply. Both screens tie straight
to post-choke node "A" (+425 V printed) alongside the output transformer's
centre tap, with no screen resistors; the plates read +420 V, leaving 5 V across
each half-primary. Both voltages exceed the Tung-Sol 5881's 400 V design-centre
ceiling — common 1950s practice shared with the tweed 5F6-A Bassman — while
plate dissipation stays cool at roughly 9 W per tube at −50 V bias (about 22 mA
simulated per plate).

The 8 Ω secondary drives two extension speaker jacks ahead of the internal
15-inch 8 Ω speaker. The lower extension jack is a switching jack whose
normalling contact feeds both the upper (open) extension jack and the internal
speaker: plugging into the upper jack puts an external cabinet in parallel with
the internal speaker, while plugging into the lower jack opens the shunt and
disconnects the internal speaker.

## Power supply, bias and heater elevation

The power transformer feeds a 5V4G indirectly heated rectifier from a
360-0-360 V AC secondary, protected by a 3 A Slo-Blo fuse on the 117 V AC
primary. The 5V4G cathode (+430 V printed) loads a 20 µF reservoir into a 3 H
choke (DC resistance not printed; modelled at 80 Ω to reproduce the 5 V drop to
node "A"), followed by 10 µF at node "A" (+425 V), 10 kΩ to node "B" (10 µF,
no voltage printed, +319.5 V simulated), and 10 kΩ to node "C" (10 µF, +270 V
printed on V2B's plate, +256.3 V simulated).

A dedicated tap on the lower half of the high-voltage secondary feeds a 5.6 kΩ
resistor ("5600Ω") and a half-wave bias diode (no type marked; cathode facing
the transformer tap, anode toward the negative rail) into a 100 µF filter
electrolytic (positive lead grounded) and 56 kΩ bleeder, producing the −50 V
bias rail. The 6.3 V heater winding's centre tap also ties to −50 V rather than
chassis ground, holding the heaters negative relative to the preamp cathodes to
suppress heater-to-cathode hum — a choice that leaves V2B's cathode follower
running roughly 215–220 V positive with respect to its heater, above the 12AX7's
180 V heater-cathode rating.

## Reading notes: misprints, meter loading and unprinted values

Checking the printed voltages against Ohm's law exposes two clear decimal-point
misprints and one meter-loading shift on the archived drawing:

| Node | Printed | Physical / simulated | Explanation |
|---|---|---|---|
| V2B cathode | `1.70V` | +165.4 V (expect ~170 V) | V2B's grid is direct-coupled to V2A's +170 V plate over 56 kΩ; a misplaced decimal point on `170V`. |
| V3B cathode | `12.5V` | +117.9 V (expect ~125 V) | Symmetric 56 kΩ / 56 kΩ cathodyne passing ~2.05 mA drops ~115 V across the 56 kΩ tail alone; a misplaced decimal point on `125V`. |
| V4/V5 grids | `−45V` | −50.0 V (−50 V bias rail) | Measuring −50 V through 220 kΩ + 1.5 kΩ with a 20 kΩ/V meter on its 100 V scale (2 MΩ) reads −45.0 V. |

Three drawn components carry no printed value on the archived copy (CK2, RKA,
RGPI), and the drawing prints no passive reference designators, wattages,
voltage ratings, tapers, transformer numbers or measurement convention. All
other printed voltages close within 12 % of the simulation (worst non-disputed
node: V3A plate at +96.0 V against +86 V printed, +11.6 %).
