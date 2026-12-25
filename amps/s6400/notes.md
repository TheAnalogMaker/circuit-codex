# S6400 — Supro S6400 Supreme-style

This small single-channel Valco amplifier keeps the plan of the larger 6161
and 1624T — a pair of **6973** beam power tubes on one shared cathode resistor,
a **5Y3GT** rectifier, and a **paraphase** phase inverter — without the second
channel or the tremolo. What remains is one channel, three inputs, a volume
control, a tone control, and a single 10-inch 8 Ω speaker.

This circuit comes from one undated factory schematic titled **Valco Model
6400**, with no layout page to compare it against. The title
does not name Supro. We match it to the Supro S6400 Supreme in the Blue Book of Guitar Values by its number, its
tubes, its single channel and its 10-inch speaker. The 1964 to 1968 dates and
the 17 W rating come from that book, not from the drawing.

Two things on the drawing differ from the 6161 and 1624T drawings. The preamp
shows only **half** of its 12AX7 (pins 1, 2 and 3; the other half is not drawn
anywhere on the sheet) and runs that single triode on
**grid-leak bias** with its cathode grounded directly. And the output pair's
shared 250 Ω · 7 W cathode resistor carries **no bypass capacitor**.

## Circuit walkthrough

**Inputs and grid-leak preamp (V1A).** Three plain, two-contact input jacks —
one marked **Treble** and two marked **Bass** — feed a shared mixing node.
Unlike the 6161, none of the jacks carries a switching contact on the drawing.
The Treble jack couples into the mix through 0.005 µF, while each Bass jack
feeds it through 47 kΩ; a third 47 kΩ resistor shunts that mixing node to
ground. A 0.05 µF capacitor then isolates the input network from V1A's grid so
that a **6.8 MΩ** grid-leak resistor can bias the tube with pin 3 tied straight
to ground. V1A loads its plate with 270 kΩ off a local supply node dropped from
the preamp rail through 100 kΩ and decoupled by 0.05 µF. Pins 6, 7 and 8 of V1
do not appear on the drawing.

**Tone and volume.** Both controls hang directly off V1A's plate and are
lettered plain `500K` with no panel label, taper or direction of rotation
printed. The tone control is drawn as a two-terminal variable resistor to
ground below a 0.01 µF series capacitor, with a fixed 0.001 µF capacitor
shunting their junction to ground: turning resistance down shunts treble
through 0.01 µF, while at maximum resistance the plate still sees roughly
900 pF to ground. A 0.005 µF capacitor feeds the 500 kΩ volume potentiometer,
whose wiper connects straight to V2A's grid with no grid-stopper resistor and
no separate grid leak — the potentiometer track itself is V2A's DC return to
ground.

**Paraphase phase inverter (V2).** V2A (pins 1, 2 and 3) is the driver: 270 kΩ
plate load, a 500 pF high-frequency rolloff capacitor from plate to ground, and
a 6.8 kΩ cathode resistor bypassed by 0.05 µF — small enough (~470 Hz corner)
to boost upper mids and treble rather than full-band gain. Its plate couples
through 0.005 µF into a 270 kΩ / 12 kΩ voltage divider and through a **2.2 kΩ**
grid-stopper resistor to V4's control grid. The divider passes roughly 1/23.5
of that drive to V2B's grid (pin 7). V2B (pins 6, 7 and 8) runs a matching
270 kΩ plate load over an **unbypassed 3.9 kΩ** cathode resistor, which holds
its voltage gain down to about 21× in simulation. That nearly makes up for the
divider, leaving V3's drive about 9% below V4's. V2B's plate couples through 0.01 µF
into a 270 kΩ grid leak and straight to V3's control grid — unlike V4, V3 has
no series grid stopper on the sheet.

**Output stage (V3, V4) and speaker.** Two 6973 beam power tubes drive the
centre-tapped **E-6487** output transformer into a hardwired 10-inch 8 Ω
speaker (`550-3`, with a `+` mark on the hot lead and no speaker jack drawn).
The drawing prints only pins 3 (control grid), 7 (cathode), 8 (screen) and 9
(plate) on each bottle; per the RCA 9EU basing, pins 3 and 6 are tied
internally to grid No. 1 and pins 1 and 8 to grid No. 2. Both cathodes tie to
one **250 Ω · 7 W** resistor with **no bypass capacitor**, leaving the output
stage slightly degenerated on asymmetric drive and eliminating a bias supply
altogether. There is no negative-feedback loop anywhere in the amplifier.

**Power supply and mains.** Power transformer **E-3693A** feeds a **5Y3GT**
full-wave rectifier into a three-capacitor, two-resistor chain: 20 µF · 450 V
reservoir feeding the output-transformer centre tap, 1 kΩ to a 10 µF · 450 V
screen rail (separate from the plates, not tapped on the output transformer),
and 15 kΩ to a 10 µF · 450 V rail feeding the phase inverter and V1A's
decoupling resistor. Both the high-voltage centre tap and the 6.3 V heater
winding centre tap return directly to chassis ground. On the mains side, an
SPST switch and a 2 A fuse (`F1`) sit in series on one primary lead, with a
0.01 µF line-to-chassis capacitor from the fused transformer lead to ground; do
not build that capacitor, as it predates modern three-wire grounded practice.

## Quirks on the factory drawing

- **Second half of V1 not drawn.** V1 is a dual-triode 12AX7, yet only pins 1, 2
  and 3 are drawn. Valco's two-channel 6161 uses both halves of V1; this
  drawing does not show pins 6, 7 and 8 or say what they connect to.
- **Pilot lamp lettered `NE.` across 6.3 V.** The factory schematic draws the
  pilot lamp directly across the `6.3 V. ~` heater winding and letters it
  `NE.`. A neon lamp cannot strike on 6.3 V AC, so the lettering or the
  connection must be wrong, and nothing on the drawing settles which. The schematic here reproduces the drawing's connection and lettering and flags
  the discrepancy rather than silently rewriting it.
- **Asymmetric output couplers and grid stopper.** V2A drives V4 through
  0.005 µF and a 2.2 kΩ grid stopper into a 282 kΩ total divider return,
  whereas V2B drives V3 through 0.01 µF with no grid stopper into a 270 kΩ grid
  leak.

- **Values that are hard to read.** The scan shows the tone capacitor as `01`
  with no visible decimal point, the point in V1's `6.8 MEG.` grid leak is
  filled in, and the last digit of the `.05` input capacitor is blotted. We
  read them as 0.01 µF, 6.8 MΩ and 0.05 µF. The `.05` across V2A's cathode
  resistor is clear.

## A note on operating points

The Valco Model 6400 drawing prints **no DC voltages at all** — no tube-voltage
chart and no annotated rail voltages, only the 117 V mains and 6.3 V heater
figures — and no date or output wattage. Every
figure in the operating-point table on this page is therefore **simulated
only**, with no printed chart values to compare against.

To give the simulation a starting point, the reservoir rail (`BP1`) is assumed
to be **369 V**. That figure was measured on a different amplifier, a 1965 Supro
1624T, at its 6973 plates; its reservoir would sit a little higher. The 1624T
has the same rectifier type, 20 µF / 1 kΩ / 10 µF / 15 kΩ / 10 µF supply chain,
and pair of 6973s on a 250 Ω shared cathode resistor. The published 1624T
redraw prints no transformer number, so we cannot say it shares this one's
**E-3693A**; the 6161 drawing does print that number. Because the S6400 drops the 1624T's second channel and
tremolo (one fewer 12AX7), its actual rails may sit a few volts higher at idle.
Under that 369 V assumption:

- The 6973 screens sit at **361.4 V** (336.2 V cathode-to-screen, just over the
  330 V design maximum for non-tapped screens) and the shared 250 Ω cathode
  sits at **25.3 V** (~101 mA for the pair, ~2.6 W in the 7 W resistor). That
  puts roughly **16.4 W** into each 6973 plate (rated for 12 W design maximum).
  Those figures follow from the assumed 369 V and are not measurements of
  this model.
- The paraphase inverter idles at **236.7 V / 2.5 V** on V2A and
  **199.0 V / 2.0 V** on V2B off a **337.0 V** rail.
- **V1A plate caveat:** `P1A` simulates at **62.1 V** off its **262.7 V** local
  node. Because this site's 12AX7 model does not model grid current or
  contact-potential bias, a grounded-cathode stage with a 6.8 MΩ grid leak
  settles at 0 V grid-to-cathode in simulation instead of the roughly −0.6 V to
  −1 V negative bias a real 12AX7 develops, pulling the simulated plate
  artificially low.
