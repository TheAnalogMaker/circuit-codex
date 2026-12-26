# Factory drawing comparison, 2026-12-25: pages already on the site

What stands behind "Compared with the factory drawing 2026-12-25" on the circuits below. These pages were
already on the site when they were compared, and some have a board drawing. Circuits that were new to the
archive are in [the other record of the same date](2026-12-25-source-review.md).

## How it was done

1. An AI reader transcribed each amp's drawing without opening our files.
2. The same reader then compared that transcript with our schematic, board drawing, parts list, netlist,
   voltages and text.
3. The largest corrections were checked on the factory drawing again, separately.
4. The findings that held were fixed, and every automatic check was run.

## Limits

- The readers and the reviewer are the same AI model, so they can share a blind spot.
- Facts that are not on the drawings, such as production years and output power, come from the other
  sources each page lists. They were not part of this comparison.
- Few drawings say which way a control turns. Where a layout page shows the lugs, we read the direction from
  them. Where there is no layout page, the direction is our reading.

## What was wrong and fixed, and what the drawing leaves open

### GA-40, 5879 version (Gibson schematic, one page, no layout)

Fixed:

- The page said channel 2 and the 6SQ7 tremolo could not be read, and left them out. Every line can be
  followed. Both are now on the schematic, the board drawing and the parts list.
- The page said the tremolo moves channel 2's screen. It does not. The 6SQ7 shares channel 2's 2.2 kΩ
  cathode resistor, and also reaches its plate through two 510 kΩ resistors with 0.01 µF to ground between
  them.
- The two channel 1 jacks were drawn as one connection. They are separate, each with its own contact.
- The 10 µF capacitor on the +280 V supply was missing.
- The heater winding's centre tap goes to the 6V6 cathodes. The page did not say so.
- The Tone control turned opposite ways on our schematic and our board. The schematic now matches the board.
- The mains switch, fuse, polarity switch and pilot lamp are now drawn.

Open: the drawing prints no lug numbers or tapers, does not show the 6SQ7's two diode plates, and does not
name the remote control's connector. Only the +310 V supply is set in the simulation. Channel 1's plate comes
out at 132 V where 175 V is printed, its screen at 125 V where 95 V is printed, and the 6SQ7 plate at 97 V
where 130 V is printed. We have no 6SQ7 model, so a 12AX7 stands in for it.

### AC15 (JMI OA/031, "Circuit No 3", schematic only)

Our page had taken many details from a later redraw of this circuit and presented them as OA/031. Fixed:

- The page said the vibrato and tremolo channel's connections could not be read. They can. The whole channel
  is now on the schematic and in the parts list.
- Each channel has two input jacks, each through 68 kΩ. The single jack through 33 kΩ is not on the drawing.
- Top Cut was drawn across the phase inverter's anodes. It joins the two output grid lines, after the
  coupling capacitors.
- On the board, the two halves of the phase inverter were exchanged.
- Speed is a three-position switch, not a control. Depth is 500 kΩ with 150 kΩ to earth. The two-position tone
  switch does not exist.
- The drawing shows no standby switch, pilot lamp or second speaker jack. They have been removed.
- The board drawing gave colours to the transformer leads. The drawing prints none, so they are now plain.
- The mains fuse is 3 A, not 2 A. The high-tension winding is 120 mA, not 130 mA. Several capacitors had
  modern values: 33 µF for 32 µF, 0.0047 µF for 0.005 µF, 0.0022 µF for 0.002 µF and 0.022 µF for 0.02 µF.

Open: the scan is small. The 12 kΩ resistor in the vibrato supply could be 15 kΩ or 18 kΩ. One capacitor in the
vibrato network looks more like 360 pF than the 750 pF we kept from the redraw. C17 and R15 are drawn, but a
note on the drawing says they were deleted. The drawing marks no clockwise end on any control, so the directions
are our reading. The board drawing is ours and covers only part of the amp.
