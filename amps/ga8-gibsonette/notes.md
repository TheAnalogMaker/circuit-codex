# GA-8 — Gibson GA-8 Gibsonette-style, tone-control drawing

Gibson's small amplifier of the 1950s, and a different answer to the question
the tweed Champ answers. Both are four-tube practice amps with one 12AX7 and a
5Y3. The Champ gets its few watts from one 6V6. The Gibsonette uses two, and
does not run them push-pull: it wires them in parallel, pin for pin, into one
single-ended output transformer. There is no phase inverter anywhere in the
amplifier. Two valves do one valve's job and share the current.

## Which GA-8 this is

Gibson used the number GA-8 on more than one circuit, so the drawing matters
more than the badge. Three published drawings carry the name or the number.

- **The drawing documented here** is lettered "GA-8" beneath its voltage note.
  Its tube strip reads 12AX7, 6V6GT, 6V6GT, 5Y3GT. It has a volume control and a
  tone control.
- **An earlier sheet** is headed "Gibsonette Model Amplifier". It shows the same
  four tubes and the same parallel output stage, with a volume control and no
  tone control. It is a separate drawing with its own printed voltages. Nothing
  on this page is taken from it, and on the archived copy two of its values
  cannot be read: the supply resistor next to the rectifier, and the last digit
  of the resistor on the second 6V6's grid.
- **A later sheet**, published by Gibson, is also lettered "GA-8". It is a
  different amplifier: a 6EU7, a 6C4, two 6BQ5 output tubes working in push-pull
  and a 6CA4 rectifier.

Radiomuseum lists the tone-control Gibsonette as its own model and dates it
"1954–1961 ?", question mark included. The drawing itself carries no date. That
bracket is the era shown on this page, and it is one catalogue's estimate.

## Two 6V6 in parallel

Each connection of the two output tubes is doubled:

- **Plates.** Both go to the same end of the output transformer's one primary
  winding. The other end goes to the supply.
- **Screens.** Both sit on the same supply node, marked 250 V.
- **Cathodes.** Both share a single 200 Ω resistor, bypassed by 20 µF. A single
  6V6 in a Champ takes 470 Ω. Two valves pass twice the current, so the
  resistor is under half the size.
- **Grids.** Both take the same signal from the second triode through one
  0.022 µF capacitor, with one 220 kΩ resistor to ground. The first 6V6's grid
  sits directly on that node. The second reaches it through 470 Ω, a small
  resistor that stops two paralleled valves from oscillating against each
  other.

Because the two valves are driven in phase, their plate currents add in the
transformer instead of cancelling. That is what makes this a single-ended stage and not a push-pull one, and
it is why the transformer is the single-ended kind. Each valve works
into twice the transformer's primary impedance.

The drawing letters the output transformer "GA-9-O" and prints no impedance for
it.

### One joint is read, not drawn

The drawing lets the first 6V6's grid lead cross the coupling capacitor's lead
without a dot. Elsewhere on the sheet, where two leads cross without joining,
the crossing is drawn as a hop. This page reads the plain crossing as a joint. Left apart, the first 6V6 would have a grid resistor and no signal,
and the second 6V6's grid would have no path to ground. The earlier Gibsonette
sheet draws the same node with dots.

## Inputs, volume and tone

Two input jacks feed one grid through an 82 kΩ resistor each, with a single
1 MΩ resistor from the first jack's tip to ground. Both jacks are drawn with
switching contacts. The first jack's contact grounds its tip when nothing is
plugged in. The second jack's tip, its contact and a lead from the first jack's
tip all meet at one joint ahead of the second 82 kΩ resistor.

The first triode's plate drives the top of a 1 MΩ audio-taper volume control
through 0.022 µF. The tone control is a 1 MΩ linear control whose wiper sits on
that same point. One end of its track goes to ground through 0.0047 µF, which
cuts treble. The other end goes to the volume control's wiper through 500 pF,
which lets treble past the volume control. Turning the control moves between
the two. Because the treble path bridges the volume control, the tone control
does more at low volume settings.

The first triode's cathode resistor is bypassed by 20 µF. The second triode's is
not.

## Supply

A 5Y3 feeds a 20 µF reservoir capacitor, marked 350 V. From there the supply
steps down through three resistors, each followed by a 10 µF capacitor: 500 Ω to
the output transformer, 10 kΩ on to the screens, and 22 kΩ on to the two 12AX7
plate loads. There is no choke.

The simulation on this page does not model the rectifier or the power
transformer. It starts from the printed 350 V at the reservoir and works
everything else out from the resistors. It also leaves out the output
transformer's winding resistance, which the drawing does not print, so the
simulated plates sit at the same voltage as the supply end of the winding.

## What the printed voltages say

The drawing prints nine voltages and notes that they were measured to chassis
with a 20,000 Ω/V meter. A meter like that loads a circuit lightly. The
highest-resistance points it reads here are the two 12AX7 plates, and it pulls
those less than 1% low. No correction for the meter is applied to any figure on
this page.

The preamp figures agree with each other. Each 12AX7 plate is marked 160 V, on a
100 kΩ resistor from a rail marked 240 V, so each triode passes 0.80 mA. Each
cathode is marked 1.2 V on 1.5 kΩ, which is also 0.80 mA.

The figures either side of the 22 kΩ resistor do not agree. That resistor
carries both triodes, 1.6 mA, so it must drop 35 V. The drawing marks 250 V
above it and 240 V below it, a drop of 10 V. Both cannot be right with a 22 kΩ
resistor between them. The simulation follows the resistor and puts the preamp
rail near 209 V, so the 240 V figure is marked as disputed in the table and is
not counted for or against the circuit. The page does not say which printed
figure is the wrong one. A higher screen voltage, a lower preamp rail, or a
smaller resistor in the amplifier that was measured would each explain it.

The output stage has a smaller gap. 16 V across 200 Ω is 80 mA for the pair.
That current through the 500 Ω resistor leaves about 309 V at the output
transformer, before any loss in the winding, and the drawing marks 320 V at the
plates. The simulation runs the pair at 68 mA and lands at 315 V.

## Heaters

The drawing shows the heater supply as far as the transformer. One winding has
one end grounded and the other end arrowed "HTRS.", with the pilot lamp across
it. That is a single-ended heater supply: one lead leaves for the heaters, and
the other side of the winding is at chassis. A separate winding lights the 5Y3's filament,
and the supply for the whole amplifier leaves from that filament. The drawing
does not show which socket pins the heater wire lands on, or the order it visits
the sockets in.

Gibson published no board-layout drawing for this amplifier that this page
could cite, so there is no layout drawing here and the heater wiring is not
drawn or checked.

## Mains

The drawing shows a two-wire mains lead with a fuse in one leg, the on/off
switch in the other, and a 0.022 µF capacitor from one leg to chassis. Do not
build that. It predates grounded three-wire practice.

## Where each fact was read

Positions are crop boxes (left, top, right, bottom) on a 400 pixels-per-inch
render of the cited drawing, 4673 × 3306 pixels.

| Fact | Crop box |
|---|---|
| Inputs, both 82 kΩ, the 1 MΩ, first triode, 1.5 kΩ and 20 µF, "160v", "1.2v" | 340, 1020, 1290, 1600 |
| Jack contacts and the joint ahead of the second 82 kΩ | 400, 1150, 780, 1560 |
| First 100 kΩ, 0.022 µF, "1M AUD.", "1M LIN.", ".0047", "500 µµF" | 1060, 1020, 1930, 1870 |
| Second triode, 1.5 kΩ with no bypass, second 100 kΩ, 0.022 µF, "160v", "1.2v" | 1900, 1020, 2700, 1600 |
| 220 kΩ, 470 Ω, 200 Ω and 20 µF, and the undotted crossing | 2850, 1050, 3450, 1750 |
| Both 6V6, "320v", "16v", "GA-9-O", plate and screen leads | 3330, 1060, 3900, 1880 |
| 22 kΩ, "240v", "250v", preamp-rail 10 µF | 1060, 1740, 3400, 2040 |
| 10 kΩ, 500 Ω, 10/10/20 µF, "350v", 5Y3, transformer windings, "HTRS.", lamp, mains side | 3280, 1760, 4330, 2780 |
| "GA-8", the voltage note and the tube strip | 680, 2100, 3300, 2750 |

No digit on the drawing needed a second glyph to settle it. The "4" of "240v"
and the "5" of "250v" sit in the same crop and are plainly different shapes.
