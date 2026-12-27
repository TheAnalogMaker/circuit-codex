# 1974 — British 18-watt 1974-style

Marshall's 18-watt practice combos of the mid-1960s — catalog numbers **1958**
(2×10″), **1973** (2×12″) and **1974** (1×12″) — share one non-reverb circuit.
This page documents that circuit from the archived sheet titled
*"18 WATT AMPLIFIER"* and lettered *"1958, 1973, 1974"*. The three numbers are
cabinet and speaker configurations of the same electronics, not three different
amplifiers.

The line sat beside the larger lead heads rather than on their plexi evolution:
three ECC83 bottles, a cathode-biased EL84 pair, an EZ81 rectifier, tremolo on
one channel, and no negative-feedback loop around the output stage. Marshall
dropped the 18-watt combos in 1967 in favour of the 20-watt successors.

## Circuit walkthrough (short form)

The sheet letters the valves (V1A to V6) but no channel, control or jack
names. "Normal" and "Tremolo", and the control names below, are this page's
functional descriptions.

**Normal channel.** Two input jacks feed the two halves of **V1** (ECC83), one
jack per grid, each grid returned through 1 MΩ. The anodes share one 100 kΩ
load on the preamp rail and the cathodes share one 820 Ω resistor with a 25 µF
bypass. From the paralleled anode, 0.005 µF runs straight to the top of the
500 kΩ volume pot. A second path takes 0.1 µF into one end of the 500 kΩ tone
pot, whose other end returns to the volume top through 100 kΩ and whose wiper
goes to chassis. The sheet marks no direction of turn. With the wiper at the
0.1 µF end that capacitor shunts the anode and the sound is dull; at the
100 kΩ end the bass is cut instead, so that end is drawn as clockwise. The volume wiper drives **V3B**'s grid through a capacitor
the sheet draws with no value lettered, so none is given.

**Tremolo channel.** Its own pair of input jacks, each through 68 kΩ, feeds
**V2B**, the gain stage. With nothing plugged in, the upper jack's contact
joins the lower jack's tip, which has the one 1 MΩ leak. **V2A** is the
phase-shift oscillator: three 0.01 µF capacitors feed its anode back to its
grid. The tremolo reaches V2B in two ways. V2B's anode is fed through 220 kΩ
from V2A's anode, not from the supply, and the two halves share a cathode. The
cathode returns to chassis through a resistor with no value lettered and a
1 kΩ control, which this page calls Depth. A 2 MΩ control in the ladder sets
the rate. The sheet draws no footswitch.

The channel has its own 500 kΩ tone and volume pots, with their wipers joined.
The signal enters the volume pot at its wiper and leaves at the top of its
track.

The sheet draws the foot of the rate control and the frames of the two Tremolo
jacks on one line, and that line does not join the chassis line. The schematic
here draws it as chassis, because the jacks mount there. Which way the Depth
control turns is not settled.

The whole channel is on the schematic but outside the DC operating-point model
on this page: a running oscillator has no static operating point, the gain
stage draws its supply through that oscillator, and the cathode resistor has no
value on the sheet.

**Phase inverter.** An ECC83 **long-tailed pair** (**V3**) with matched
100 kΩ anode loads, a shared 820 Ω cathode resistor over a 56 kΩ tail, and
470 kΩ grid leaks returned to the tail junction. Both grids are driven, so the
pair is the two-channel mixer as well as the phase splitter. The Tremolo
volume drives V3A, which feeds V4; the Normal volume drives V3B, which feeds
V5.

The sheet draws **no coupling capacitor** between the Tremolo volume pot and
V3A's grid. Taken literally, that pot's 500 kΩ track would return V3A's grid
to chassis alongside its 470 kΩ leak. That holds the grid near half the
tail-junction voltage and cuts V3A off, so the inverter could not work as
drawn. The DC model assumes a blocking capacitor there. That is an inference,
not a reading; the later redraw on the same archive letters 0.01 µF at that
spot, which is corroboration only.

**Output.** Two **EL84** pentodes, 8.2 kΩ grid stoppers and 470 kΩ grid leaks.
The lettering on V5's pair is soft ("?.2K", "47?K") and is read as matching
V4's. Both screens are joined and fed from the output-transformer rail through
**one** shared screen resistor. It is lettered "10…", with the tail overdrawn
by the resistor body, so 100 Ω is a soft reading. Bias is a single shared
cathode resistor with a bypass whose value is illegible: one resistor for the
pair, no bias supply and no adjustment. There is no negative-feedback loop
from the secondary, which the sheet draws as two bare leads with no impedance
printed.

**Power.** An **EZ81** rectifier off a centre-tapped HT winding lettered
"300 A.C.". The sheet does not say whether that is 300 V each half or end to
end; the later redraw letters 300 V on each half (corroboration only). A switch
sits between the EZ81's cathode and the 32 µF reservoir (the sheet circles
+325 V). A 1.5 kΩ dropper then feeds the output/screen rail, whose own smoothing value is illegible. That rail's circle
is soft: only "3…V" is legible, and it is read as +300 V. An 8.2 kΩ dropper
then feeds the preamp rail (circled +280 V, 16 µF smoothed). The mains is
lettered 200–245 V 50/60 Hz with primary taps at 200 / 220 / 240 V. A switch
sits in one conductor and a slow-blow fuse in another. A 0.05 µF · 600 VAC
capacitor runs from the earth conductor to a two-way switch, which connects it
to either of the other two: line to earth, not across the primary. The 6.3 V
heater winding has a centre tap to chassis.

**The drawn supply does not add up.** As drawn, the output-transformer centre
tap hangs off the rail *after* the 1.5 kΩ dropper, together with the screen
resistor. At the roughly 84 mA the output stage and preamp draw, that dropper
would lose about 126 V, not the 25 V between the sheet's own 325 V and 300 V
circles. The drawn wiring and the circled figures cannot both be true. The DC
model follows the drawn wiring and honours the circled figure by *driving* the
300 V node. The later redraw feeds the centre tap from the 325 V node
instead, so the dropper carries only the screens and preamp. That is
corroboration only, but it is the arrangement that would fit the circles.

## Why it sounds the way it does

The paralleled first stage and the cathode-biased EL84 pair with no feedback
loop are most of the voice: the front end is already working hard at modest
volume, and the output stage is free to compress and bloom instead of stiffening
up. Tremolo is amplitude modulation on its own channel, not a shared phase-shift
vibrato of the Vox kind.

## A note on verification

The archived sheet circles three supply voltages and prints no tabulated
valve-pin chart, so there is no per-pin reference and no stated measurement
convention. The middle circle, at the node the DC model drives, is only partly
legible. The sheet also carries no readable factory date or drawing number;
identity and dating come from the archive that publishes it as the shared
1958 / 1973 / 1974 non-reverb circuit.

The shared EL84 cathode resistor — the amplifier's whole bias arrangement — is
lettered **1?0 Ω**: the middle digit is illegible on the archived copy and
matches neither the sheet's own 0s nor its 3s, so nothing from 100 Ω to 190 Ω
is ruled out. The netlist runs **130 Ω as a modelling value**, the preferred
value nearest the middle of that bracket; it is not a reading, and no sibling
amplifier is taken as evidence for it. The later redraw on the same archive
letters 125 Ω, which is corroboration only and does not fit the 1?0 pattern.
The bracket matters, so both ends are published. They are simulated at the
driven +300 V rail, with both screens on the one shared screen resistor. Plate
current is half the cathode current less each valve's screen current, and
plate dissipation is that current times the anode-to-cathode voltage. The
EL84's maximum is 12 W.

| Cathode resistor | Shared cathode | Plate current, each | Plate dissipation, each |
|---|---|---|---|
| 100 Ω | 9.84 V | 44.4 mA | 12.9 W — over the 12 W maximum |
| 130 Ω (modelling value) | 10.56 V | 36.8 mA | 10.6 W |
| 180 Ω | 11.40 V | 28.9 mA | 8.3 W |

No gated node moves across the bracket: the preamp rail stays at 277 V.

If the centre tap sat on the 325 V reservoir instead, as the redraw has it,
the same deck with the anodes at 325 V gives 14.0 W, 11.6 W and 9.1 W across
the bracket. That is about 9 % more dissipation at every point, and the
operating point barely moves (10.58 V on the shared cathode at 130 Ω).

Two values on the sheet are not legible at all: the EL84 cathode bypass and
the smoothing can at the 300 V node. No value is given for either. Both are
open at DC, so neither enters the model.

Its topology and the part
values the scan resolves are read from the archived sheet; its operating point
is not yet confirmed end to end against a published pin chart, and no factory
board-layout drawing was located for a machine-checked wiring claim.

The DC netlist covers the Normal channel, the phase inverter and the output
stage. The Tremolo bottle is declared excluded. The EZ81 supply ahead of the
driven +300 V rail is not simulated.
