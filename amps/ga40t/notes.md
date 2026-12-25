# Gibson GA-40T Les Paul-style — Circuit Notes

This is the 7591 and 6EU7 circuit that Gibson lettered `GA-40T`. It shares little
with the 5879 and 6V6GT [GA-40](/amps/ga40/) documented separately on this site.
Three **6EU7** and one **12AU7** twin triodes stand in for the pentode front end and
the paraphase inverter. A **GZ34** and a fixed-bias pair of **7591** output tubes
replace the 5Y3GT and the cathode-biased 6V6GTs. The tremolo is a bulb and a
light-dependent resistor on Channel II. One tone control still serves the whole
amplifier.

## Source and what it leaves open

The part values, designators, pin numbers and voltages come from one Gibson
drawing, a schematic with a tube plan and a short parts list. No wiring layout was
found to set beside it. The drawing does **not** print:

- a date, or the name "Les Paul". The name and the 1962–1963 bracket rest on
  published accounts of the GA-40 line (see Sources);
- a power rating. The 25 W in the page header is our estimate for a fixed-bias pair
  of 7591s;
- resistor wattages, capacitor voltage ratings, winding resistances, or the meter
  used for the voltages;
- the type of the bias diode `D1` or of the pilot lamp;
- which end of any control is clockwise. We drew clockwise as louder, brighter,
  faster and deeper, and as more bulb current at the internal trim `R44`.

Some figures are hard to read:

- **`R4`**: the middle digit is blurred. `1.5 kΩ` is our reading, and it fits the printed
  plate and cathode voltages.
- **`R50`**: the first digit is almost gone. `4.7 kΩ` is our reading. The resistor
  drops only about 2 V, so the printed voltages do not settle it.
- **`V4B` grid**: a small figure that reads as −5 V or −.5 V.
- **`V4B` plate** (+115 V, written over) and **`R38`** (`330 kΩ`, first digit
  distorted) are probable readings.
- **`V2A` plate** is printed as "+1.55". Only 155 V makes sense there, and the
  +430 V figure carries the same stray point.

The drawing uses `C24` twice: for the `20 µF` bias filter and for the `0.022 µF`
mains capacitor. They are `C24a` and `C24b` here. Can and switch sections are written
`C26a` or `S1a`, where the drawing has capitals.

The 6EU7 is not a drop-in for a 12AX7. Its heater is on pins 1 and 2 and its two
halves are on pins 4–5–6 and 7–8–9.

## Signal path

### Inputs and the two channels (`V1`, `V2`)

Each channel has two jacks, each feeding the first grid through its own `68 kΩ`
resistor. The `1 MΩ` grid leak (`R1`, `R13`) sits on the upper jack's tip. Each jack
also works a contact that is separate from its tip. The two contacts are in series
from the grid to ground, so the grid is grounded only while both jacks are empty. A
plug in either jack lifts that ground. With only the lower jack in use, the grid
returns to ground through the upper jack's `68 kΩ` and `1 MΩ`.

Between `V1` and `V2` each channel has a fixed bridged-T network: `220 kΩ` +
`220 kΩ` with `0.0033 µF` to ground at the midpoint, bridged by `500 pF`. A `500 kΩ`
audio Volume control and a `100 kΩ` grid stopper follow. Channel I has the smaller
coupling capacitor (`C2` `0.001 µF` against `C7` `0.01 µF`) and the smaller bypass at
its second cathode (`C5` `0.1 µF` against `C10` `20 µF`), so it is leaner in the bass.
Channel II carries the tremolo: the light-dependent resistor in `R53` runs from the
wiper of `R20` to ground.

### Mixer, tone and driver (`V3B`)

The `V2` plates feed the mixer through `R12` and `R24` (`220 kΩ` each) into `R52`
(`68 kΩ`) and `C13` (`750 pF`) to ground. The drawing shows no blocking capacitor
between the plates and these resistors. The wiper of the `2 MΩ` Tone control `R25` is
on the mixer node. One end leads through `C12` (`0.02 µF`) to ground and cuts treble.
The other leads through `C11` (`0.001 µF`) to `V2B`'s plate and passes Channel II's
treble around `R24`. `C14` (`0.005 µF`) carries the mix to `V3B`.

### Phase inverter and output (`V4A`, `V5`, `V6`)

`V4A` is a cathodyne inverter with `100 kΩ` in the plate (`R32`) and `100 kΩ` in the
cathode circuit (`R31`). Its bias comes from `R30` (`3.3 kΩ`), and `R29` returns the
grid to the `R30`/`R31` junction. `C17` takes the plate signal to `V5`. `C18` takes the
other phase from the `R30`/`R31` junction, not from the cathode itself, to `V6`.

The 7591 cathodes are grounded and the grids are biased from the −20 V supply
through `R33` and `R34`. The drawing letters pin 4 for each screen; pin 8 is the same
grid, so our sheet letters `4,8`. The output transformer drives an 8 Ω, 12-inch
speaker directly. No feedback is taken from it.

## Tremolo (`V4B`, `V3A`, `R53`)

`V4B` is a phase-shift oscillator (`C20`–`C22`, `R38`–`R41`). The Frequency control
`R41` is a variable resistor in the second leg of the network, and foot switch `S2`
opens that leg to stop the oscillation. `C19`, `R42` (`6.8 MΩ`) and the Depth control
`R43` pass the signal to `V3A`, whose plate current lights the bulb in `R53`. The bulb
has its own +155 V supply through `R45` (`25 kΩ`) and `C27a`. `R44` (`500 Ω`, `200 Ω`
minimum) is an internal trim in `V3A`'s cathode. It sets the bulb current and has
nothing to do with the output tubes' bias.

Neither half is in the DC netlist. The figures printed for `V4B` are averages while it
runs, and neither the bulb's resistance nor the setting of `R44` is given for `V3A`.

## Power supply, standby and bias

`T1` has a 117 V, 50–60 Hz primary, a grounded shield, a `700 V AC` centre-tapped
winding, a rectifier heater winding and a 6.3 V winding with the pilot lamp across it.
A `3 A` fuse is in one mains lead. The two-blade plug has a separate ground-clip lead
to the chassis.

`S1` has three sections and four positions: off, standby, and two playing positions.
`S1a` switches the mains and is closed in all but the first. `S1c` feeds the +305 V
line and is closed only in the playing positions, so standby takes the supply from the
preamp, inverter and oscillator but leaves the output plates, the screens and the bulb
supply on. `S1b` is what separates the two playing positions: it joins `C24b` to one
mains lead or the other. On a modern build, fit a grounded three-wire mains cord and
leave `C24b` out.

The supply runs from `V7` pin 8 (+435 V, `C26a`) through choke `L1` to +430 V
(`C26b`), which feeds the output transformer's centre tap, `R45` and `R48`. `R48`
gives +410 V for the screens (`C26c`), `R47` and `S1c` give +305 V (`C27b`), and `R46`
gives +225 V for the preamp (`C27c`).

The bias supply takes one 350 V end of the high-voltage winding through `R51`
(`390 kΩ`) and `D1`, with `C25`, `R50` and `C24a` as the filter and `R49` (`51 kΩ`) to
ground. Both electrolytics have their positive leads on ground.

## Simulated voltages against the drawing

The netlist fixes only +430 V and −20 V. The rest is solved through the drawing's
resistors, plus `63 Ω` for the output transformer's primary. That resistance is our
estimate, chosen to give the 5 V between the printed +430 V and +425 V.

- **`V2` plates (disputed).** The drawing gives 155 V and 145 V, and the simulation
  126.8 V on both. As drawn, `R12` and `R24` draw direct current from the plates. At the
  printed plate voltages that would leave 0.26 mA and 0.40 mA for the tubes, while the
  printed 1.15 V at each cathode needs 0.77 mA. The figures cannot all hold in this
  circuit. We kept the wiring as drawn.
- **`V3B`.** The simulation gives 95.9 V at the plate (87 V printed) and 3.32 V at the
  cathode (3.8 V printed). The printed pair disagrees with itself: the plate load
  passes 2.18 mA and the cathode resistor 2.53 mA.
- **Supplies.** +305 V comes out at 317 V and +225 V at 234 V. The oscillator's draw,
  about 1.3 mA by the printed figures, is not in the netlist.
- **`V1B` cathode.** 1.24 V against 1.1 V. The two `V1` halves have the same DC circuit,
  yet the drawing gives 1.15 V for one and 1.1 V for the other.
