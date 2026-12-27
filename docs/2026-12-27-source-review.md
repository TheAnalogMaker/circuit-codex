# Factory drawing comparison, 2026-12-27

What stands behind "Compared with the factory drawing 2026-12-27" on the circuits below. These pages were
already on the site when they were compared.

## How it was done

1. An AI reader transcribed each amp's drawing without opening our files.
2. The same reader then compared that transcript with our schematic, board drawing, parts list, netlist,
   voltages and text. For the G-12 and the GA-8, a second AI pass made that comparison.
3. The largest corrections were checked on the factory drawing again, separately.
4. The findings that held were fixed, and every automatic check was run.

## Limits

- The readers and the reviewer are the same AI model, so they can share a blind spot.
- Facts that are not on the drawings, such as production years and output power, come from the other
  sources each page lists. They were not part of this comparison.
- Few drawings say which way a control turns. Where a layout page shows the lugs, we read the direction from
  them, taking the page as a view from the wiring side. Where there is no layout page, the direction is our
  reading.
- Few drawings mark the phase of the output transformer. Where a page does not settle which output tube each
  half of the phase inverter drives, the amp's own page says so.

## What was wrong and fixed, and what the drawing leaves open

### Vibro Champ AA764 (Fender schematic and layout)

Fixed: the board drawing left out the lead that joins V2 pin 4 to V4 pin 6.

Open: the drawing does not say at which Intensity setting the +1.5 V and +200 V were measured.

### Super Reverb AB763 (Fender schematic and layout)

Fixed:

- The board drawing had the drive to the two output tubes exchanged.
- Both drawings fed the output transformer after the choke. It is fed before it, at +465 V.
- The third 20 µF filter capacitor, on the +410 V supply, was missing.
- The page said the bias supply starts at the rectifier. It starts at a tap on the high-tension winding.

Open: the lamp driver's cathode prints as +170 V with no decimal point visible. The same sheet also loses the
point elsewhere, so 17.0 V is possible.

### 6161 (Valco schematic, no layout)

Fixed:

- The board drawing grounded the footswitch jack. The drawing wires it in series with the tremolo signal.
- Our schematic and board disagreed on which way Speed and Tone turn.

Open: with no layout page, the lug order, lead colours, heater pins and channel 2 pin numbers are ours. The
value of C1 cannot be read.

### JTM45 (Marshall schematic, no layout)

Fixed:

- V3's pin numbers, the Bass control's strap and direction, and the heater wiring.
- The pilot lamp is not on the drawing and has been removed.
- The 100 pF capacitor across the volume control was missing from the schematic.

Open: several values are blotted. The page gives a probable value and the alternatives for each. The drawing
does not say which half of V1 or V4 is on which pins. The voltages come from Marshall's separate chart.

### JTM100 (Marshall schematic, type 1959 T, no layout)

Fixed:

- One pair of filter capacitors sits on the other side of the choke, and a bias resistor on the grid side.
- V3's pins, the heater wiring and the input cathode capacitor, which is 250 µF and not 25 µF.
- Two capacitors were missing. The pilot lamp is not on the drawing and has been removed.

Open: the name JTM100 and a date do not appear on the page. It does not say which half of V1 or V4 is on
which pins.

### 1959 (Unicord schematic 70-6-11 B, no layout)

Fixed:

- The choke was missing.
- Two treble capacitors were on the wrong channel.
- Two filter capacitors that the drawing does not have have been removed.
- The preamp pin numbers, input resistors and heater wiring.

Open: V2's pin numbers follow from Marshall's voltage chart. Those of V1 and V3 are worked out. The drawing gives
no choke value.

### 1987 (Unicord schematic 70-19-11, no layout)

Fixed:

- Two resistors on the page are not on the drawing. They have been removed.
- The two bright capacitors and both 1 MΩ input resistors were in the wrong places.
- The high and low input labels were exchanged.
- The bias trim turned opposite ways on our schematic and our board.

Open: the drawing prints no pin numbers, voltages, channel names or control directions. One reservoir capacitor
could be 50 µF or 80 µF.

### 2204 (Marshall "2204 STD" sheets of 1988 and 1989, no layout)

Fixed:

- The two screen resistors are 1 kΩ, 5 W, not 1.5 kΩ.
- Feedback comes from the 4 Ω tap and the D.I. output from the 8 Ω tap.

Open: the drawing prints no pin numbers or voltages, and does not say which way the controls turn.

### Super 6G4 and Pro 6G5 (Fender schematics and layouts)

Fixed on both:

- The Bass controls worked backwards.
- On the schematic, the Presence wiper was tied to the wrong end of the control.
- The preamp supply is +250 V, not +260 V.

On the 6G5, the fuse is in the other mains line.

Open: the layout suggests the two output tubes are the other way round, but only from the position of two leads
that share a hole. We have kept the pairing and say so on each page.

### Bassman 6G6-B (Fender schematic and layout)

Fixed:

- The Normal channel's Bass control worked backwards on both drawings, and the Bass channel's on the schematic.
- The two halves of V1 were on each other's pins, and so were those of V2.
- The bias filter is one capacitor, not two.

Open: the same doubt about the output pair as on the 6G4 and 6G5.

### Princeton 5F2-A (Fender schematic and layout)

Fixed: the input jacks' switch contacts are now drawn, and the output tube's grounded pin 1 is on the board.

Open: the drawing prints no voltages. The figures on the page come from another source, which the page names.

### Twin 5F8-A (Fender schematic and layout)

Fixed:

- The two halves of the phase inverter drove the wrong pairs of output tubes. The 82 kΩ side drives the pair on
  the brown lead.
- The second 12AX7's pin numbers, and the input jacks' switch contacts.
- The mains switch, fuse and standby switch are now on the schematic.

Open: the 100 pF bright capacitor is named on the page but not drawn. The phase inverter's printed grid voltage
does not agree with the rest of the drawing.

### Tremolux 5G9 (Fender schematic and layout)

Fixed:

- Speed worked backwards on both drawings, and Depth and the Mic. volume on the schematic.
- The phase inverter's two halves were on each other's pins.
- The switched input and speaker jacks are now drawn.

Open: which output tube each half of the phase inverter drives is read from the position of two leads. The
amp has no feedback loop, so it works the same either way.

### B-15N (Ampeg schematic, revision C, no layout)

Fixed:

- The driver tube's 220 Ω cathode resistor and the 10 kΩ feedback resistor were on the wrong pins. The simulated
  driver plates are now 237 V and 229 V, where 235 V and 225 V are printed. They had been 139 V and 186 V.
- The speaker runs through the switch contact of the EXT. SPKR. jack.
- The hum balance control's wiper goes to the −50 V bias line, not to ground, so the heaters sit at about −50 V.
- The input jack contacts, mains side and lead colours.

Open: there is no layout page, so the board drawing's arrangement is ours. No voltage is printed for the preamp
or driver supply.

### 1484 (Silvertone schematic, no layout)

Fixed: the tremolo Speed control ran slower clockwise. The drawing gives no direction, so faster clockwise is our
reading. The page now names a symbol across the mains leads that it had left out, probably a mains outlet.

Open: the drawing prints no tapers. We could not find where the ones on our page came from, and the page says so.

### OR120 (Musonic sheet of 10 January 1974, no layout)

Fixed: the page described its source wrongly and did not say which of the FAC control markings are ours. The
circuit was right.

Open: the control directions are our reading.

### G-12 (Ampeg schematic dated 6-68, no layout)

Fixed:

- On V4, V5, V6 and V7 the two halves of each tube had each other's pin numbers. The halves are alike, so the
  circuit worked the same either way.
- The polarity switch had one position. It connects its capacitor to either mains lead.
- The Intensity and Speed controls ran backwards. The drawing marks no clockwise end, so the directions are our
  reading.

Open: the first 500 pF capacitor's part number is worn away, and the drawing gives switch SW8 no name.

### GA-8 Gibsonette (Gibson schematic, no layout)

Fixed: the page joined both input resistors to both jacks at all times. The jacks switch: a guitar in input 1 alone
drives both resistors, and a guitar in input 2 drives only its own. The page also showed one speaker lead grounded,
which the drawing does not.

Open: the drawing leaves two joints in the output stage unmarked, and the page says how we read them. The control
directions are our reading.

## DR103: compared, but not with a factory drawing

The DR103 page was checked in the same way. It rests on a published redraw of one amp's preamp and a published
wiring diagram of another, and neither is a factory drawing. So it does not carry the "Compared with the factory
drawing" label. The halves of V1 and V4 were on each other's pins, the feedback comes from the 16 Ω tap, and the
bias supply's diode and resistor were in the wrong order. The page now lists every difference between the two
drawings.

## Later correction, 2026-12-27: control directions on seven more circuits

Earlier comparisons missed some controls whose ends were numbered backwards. The connections were right. Only
these controls were looked at again.

- **6G6 and 6G6-A, Bass-channel Bass; 5F10 and 6G2, Tone; 6G2, Intensity:** our schematics had them turning
  the wrong way. Fender's layout pages show which lug each wire goes to, and the schematics now follow them. The
  5F10 and 6G2 board drawings were already right.
- **R-12-R and J-12, Speed:** clockwise made the tremolo slower. The drawings mark no direction, so faster
  clockwise is our reading.
- **AA864 Bassman, bias control:** our schematic and board drawing disagreed. The factory pages do not say which
  way it turns. We chose clockwise for a more negative bias, as on our other pages, and changed the board
  drawing to match.
