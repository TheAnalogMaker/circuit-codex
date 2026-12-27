# 5E8-A — Low-Power Tweed Twin-style

The narrow-panel Twin that shares the 5E6-A Bassman's dual 5U4GA rectifier
stage, choke, fixed-bias selenium supply and split treble/bass tone network —
and departs from it at the front end. Instead of one 12AY7 split between two
channels, the 5E8-A gives each channel its own full 12AY7 whose two triode
halves feed separate 100 kΩ plate loads and separate 100 kΩ summing resistors,
all four halves sharing a single 470 Ω / 250 µF cathode resistor. A third
12AY7 holds the gain stage and direct-coupled cathode follower; a 12AX7 holds
the driver and split-load cathodyne; and two 6L6Gs run fixed-bias at −42 V
into two 12-inch speakers with 56 kΩ of negative feedback.

## Circuit walkthrough (short form)

Bright and normal channels, two jacks each (no grid stoppers; 1 MΩ leaks to
ground; jack 2's switch contact ties both grids together when only jack 1 is
used, and jack 1's contact grounds its tip when nothing is plugged into it) → **V1** and **V2** 12AY7 (each half has its own 100 kΩ plate load and
its own 100 kΩ summing resistor; all four cathodes share 470 Ω bypassed by
250 µF · 6 V) → 0.02 µF · 600 V couplers → 1 MΩ volume pots (100 pF bright cap
across the bright volume) → 270 kΩ mixers → **V3A** 12AY7 (100 kΩ plate,
1.5 kΩ / 25 µF cathode) → **V3B cathode follower, DC-coupled** (100 kΩ cathode
load) → split treble/bass network (250 pF and 0.01 µF around a 1 MΩ treble
pot; 0.1 µF, 220 kΩ to ground, 10 MΩ back to V3A's grid, 220 kΩ to a 1 MΩ bass
pot with its counter-clockwise end grounded and its clockwise end through 0.005 µF to ground, and 220 kΩ to the treble wiper; layout adds
47 pF across the treble pot) → **V4A** 12AX7 driver (100 kΩ plate, 1.5 kΩ
cathode, 56 kΩ negative feedback and 5 kΩ presence pot with 0.1 µF to ground)
→ 0.02 µF · 600 V → **V4B** split-load cathodyne (56 kΩ plate, 1.5 kΩ + 56 kΩ
cathode, 1 MΩ grid leak returned to their junction) → 0.1 µF · 400 V (plate)
and 0.1 µF · 200 V (cathode) couplers → **two 6L6Gs**, fixed-biased at −42 V
through 220 kΩ leaks and 1.5 kΩ stoppers, grounded cathodes, screens tied
directly to the +405 V node with no screen resistors.

The drawing numbers the jacks 1 and 2 in each pair but does not name the
channels. "Bright" and "Normal" are our names: Bright is the one whose volume
control carries the 100 pF capacitor. On both input tubes the layout wires jack
1 to the half on pins 6, 7 and 8 and jack 2 to the half on pins 1, 2 and 3.

Power: HT winding with centre tap and bias tap → **two 5U4GA rectifiers in
parallel** → standby → **+415 V** (16 µF · 450 V) → choke → **+405 V** (two
16 µF · 450 V cans, OT centre tap and both screens) → 10 kΩ → **+300 V**
(16 µF · 450 V) → 10 kΩ → **+235 V** (8 µF · 450 V). Bias supply: bias tap →
3.3 kΩ → selenium rectifier → **−42 V** (100 µF · 25 V with + to ground,
56 kΩ bleeder).

## The 100 kΩ plate-summing bridge

Each input 12AY7 uses four 100 kΩ resistors, and both pages of the
drawing wire them identically — not as four in parallel, and not with the two
plates shorted together:

- Two 100 kΩ resistors carry B+4 (+235 V) down to the two separate plates
  (pin 6 and pin 1).
- Two more 100 kΩ resistors sum those two plates into the channel's single
  0.02 µF coupling capacitor.

Because no DC current flows into the coupling capacitor, each triode sees a
100 kΩ DC plate load rather than 25 kΩ or 50 kΩ. That matches the printed
+130 V plate figure and +2.1 V shared cathode figure closely under simulation.

## Differences between the schematic and layout pages

Both pages of the Fender file carry the same circuit, with five differences
worth flagging for builders. (Only the layout page letters the drawing code,
A-EE.)

- **Tube markings on the rectifiers.** The schematic prints "5U4GA" on both
  rectifier envelopes; the layout prints "5U4G" beneath both sockets.
- **Treble capacitor.** The layout prints a "47 MMF." capacitor across the
  Treble control (wiper to the lug fed by the 250 pF capacitor); the schematic
  does not draw it. The layout also prints ".01 MFD. 600 V." for the Treble
  shunt capacitor where the schematic prints ".01-400".
- **Screen voltage.** The schematic and the layout eyelet after the choke both
  print +405 V. The layout wire bridging pin 4 of one 6L6G socket to pin 4 of
  the other prints "+385 V." instead, with no resistor between them.
- **Bias voltage at the sockets.** Both pages print −42 V at the selenium
  rectifier's negative terminal. The layout prints "−32 V." at both 6L6G pin-6
  tie lugs (the node between the 220 kΩ leak and the 1.5 kΩ stopper), although
  no DC grid current flows to create a 10 V drop across 220 kΩ.
- **Presence control.** The schematic leaves one end of the 5 kΩ control
  unconnected; the layout straps it to the wiper, and our schematic follows the
  layout. The two behave the same.

## What this page does not claim

- **No transformer or choke part numbers, and no speaker impedance.** The
  drawing prints none.
- **No factory board-layout drawing here yet.** The Fender file includes a
  layout page, used to verify socket pins and part ratings; a redrawn board
  layout has not been added to this page yet, so heater wiring is not
  machine-checked either.
- **The choke's resistance.** The drawing prints +415 V and +405 V either side
  of the choke without stating its winding resistance. The 115 Ω figure in the
  simulation is an estimate sized to that 10 V drop, so agreement at +405 V is
  by construction.
- **The output transformer's resistance.** Both pages print +400 V at the 6L6G
  plates, 5 V below the centre tap, and no winding resistance. The 65 Ω in the
  simulation, both halves of the winding taken together, is sized to that drop,
  so agreement at +400 V is by construction too.
- **Part types and wattages.** The drawing prints no resistor wattages,
  component types or jack size; the ones in the parts list are our choice.
- **Original 6L6G ratings.** Simulation uses the 5881 / 6L6GC family model for
  the two 6L6G output tubes, so headroom or dissipation figures reflect that
  family rather than the lower-rated coke-bottle 6L6G.
- **Pot tapers.** Neither page prints audio or linear tapers for any of the
  five controls.

## Verification — against the printed chart

With the 100 kΩ summing bridge modelled as drawn, every printed voltage the
simulation models lands inside this page's limits: ±20% at the tube pins, as
the drawing prints for all its values, and our own tighter ±8% on the supply
rails. The +300 V rail sits near +314 V (+4.7%) and the preamp supply near
+245 V (+4.1%). The input plates sit near +133 V (+1.9%) and the shared cathode
near +2.1 V (+0.4%); the gain stage and follower are within about 12.5%. The
driver plate is within 2.5% and its cathode 6.3% high. The cathodyne plate is
within 2.5%, and its cathode is near +60 V, 19.4% above the printed +50 V. That
is close to the 20% edge, like other cathodyne circuits driven by the same tube
models.

The figures that agree by construction test nothing: +415 V and −42 V are fed
to the simulation, and +405 V and +400 V follow from the two estimated winding
resistances. The layout's −32 V socket mark and +385 V screen-wire mark differ
from the other printed figures and stay open, as noted above.
