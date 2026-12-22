# 6G3 Deluxe — heater-circuit reads (V2 partial), 2026-12-22

Delegate reads for the 6.3 V heater circuit of `amps/6g3`, made from the factory drawing. The
second reader's notes were not opened.

**The read was not fully blind.** The delegate's session opened with a list of recent commits, and
one headline summarised the second reader's result: centre tap grounded, green pair, pilot across
the pair, chain arrowed. Agreement on those points is therefore weaker evidence than two blind
reads. The headline said nothing about socket pins, glyph shapes or coordinates. The corpus
board's own text had also been seen before the pages were read.

## Source and coordinate frame

- File: `Fender_deluxe_6g3.pdf`, sha1 `9855bc902e0ec8be9f16be3be2f5158602bc225b`, 2 pages.
- Coordinates are pixels on the **embedded CCITT stencils as extracted by `pdfimages`**, not a
  pdftoppm render. Page 1 (layout) is 6428×4213 (708 ppi), page 2 (schematic) 6404×4370
  (750 ppi). Boxes are `x0,y0-x1,y1`.
- The stencils are 1-bit, so there is no ink threshold to vary. Robustness comes from repeating
  each exit count at four radii.
- Titles, checked first: page 1 reads FENDER "DELUXE" LAYOUT / MODEL 6G3 / I-FA
  (240,80-2440,420); page 2 reads FENDER DELUXE" SCHEMATIC / MODEL 6G3 / I-FA (240,40-3300,440;
  the opening quote mark is missing on the sheet).

## Glyph calibration

Enclosed = white pixels sealed inside the glyph. Hull ratio = ink ÷ convex-hull area.

| glyph | where | anchor | enclosed | ink ÷ filled | hull ratio |
|---|---|---|---|---|---|
| hollow triangle | p2 4455,3790-4580,3920 | HT winding centre tap | 4864 | 0.38 | 0.26 |
| hollow triangle | p1 2150,3090-2260,3210 | 6V6GT V4 pin 8, cathode; the schematic grounds it | 4200 | 0.34 | 0.32 |
| hollow triangle | p1 710,1770-835,1880 | bias capacitor's + end; the schematic grounds it | 4204 | 0.34 | 0.33 |
| open arrowhead | p1 495,820-545,882 and 483,905-540,970 | lettered "TO ALL 6.3 VOLT HEATERS" | 8, 0 | 0.99, 1.00 | 0.59, 0.58 |
| open arrowhead | p2 4450,4055-4500,4115 and 4445,4195-4500,4255 | lettered "TO ALL 6.3 VOLT HEATERS" | 0, 0 | 1.00, 1.00 | 0.66, 0.66 |

On I-FA a **closed hollow triangle is chassis ground**, and a **two-stroke open arrowhead is a
continuation**. This differs from C-FD, whose continuations are solid filled heads: 1.00 ink ÷
filled here means only that a barbed head encloses nothing. Voltage callouts are bare lettering
beside a lead, with no glyph.

The two reads made with that calibration:

| read | where | enclosed | ink ÷ filled | hull ratio | result |
|---|---|---|---|---|---|
| 6.3 V centre tap | p2 4375,4110-4460,4195 | 1616 | 0.53 | 0.37 | ground (same glyph, drawn smaller) |
| RED-YELLOW/GREEN-YELLOW | p1 1835,2230-1945,2355 | 4104 | 0.36 | 0.34 | ground |

## Winding

- Page 2 (4100,3400-5650,4300): TR1's lowest secondary has **three** terminals. The outer two go
  to open arrowheads lettered "TO ALL 6.3 VOLT HEATERS"; the **centre tap goes to ground**.
  There is no "INTERNAL GROUND" lettering, no hum-balance part, and no mention of the pilot.
- Page 1 (480,1700-2000,3300): the grommet at about (933,2292) fans out GREEN ×2, RED-YELLOW,
  GREEN-YELLOW, YELLOW ×2, RED-333 V AC ×2 and BLACK ×2.
- RED-YELLOW and GREEN-YELLOW meet at one solder dot (1701,2290), inscribed radius 16.6 px. At
  every radius from 24 to 110 px exactly three strokes leave it: two on the left (bearings about
  180° and 200°) and one on the right (about 1°), which runs to the ground triangle.
- Neither GREEN is grounded.
- 5 V winding (`h5`) confirmed: YELLOW to GZ34 pins 2 and 8, the +375 V lead leaving pin 8, no
  ground.

## Pilot light and chain

(p1 100,640-1500,1100)

- **Two terminals**, dots (403,852) and (276,933), inscribed radius 20.8 and 20.9 px. Four
  strokes leave each at radii 26, 30 and 34: two are the lamp's rim, one a GREEN, one the arrow.
- The lower arrow's lead crosses the right-hand GREEN at (372,939). Inscribed radius there is
  **5.7 px** against 16.6–20.9 px for the dots, with four exits in two straight lines: a crossing,
  not a junction.
- So the lamp sits **across the pair** and the chain is **arrowed from both terminals, not
  routed**. No conductor runs from the lamp or transformer to any 6.3 V socket.

## Socket pins — measured

Method:
1. Fit the rim: mask the solder dots, take the centre and radius with the best rim coverage,
   then refine by least squares on ink within ±6 px. Coverage is the share of half-degree
   bearings with ink within 3 px of the circle.
2. Identify pins by the numeral printed at each dot and the clockwise order.
3. Exits: count strokes leaving each dot on circles of radius 28, 31, 34 and 37 px, using only ink
   connected to the socket. **2 = the rim alone, so a bare pin.**
4. Straps: cast 41 rays across the middle 30 % of the gap between two pins and count strokes from
   14 px inside the rim to 52 px outside.

| socket | centre, R | coverage | 4–5 gap | 3–4 / 5–6 gaps (control) | pin 9 exits |
|---|---|---|---|---|---|
| V3 12AX7 inverter | 3682.8,3075.1 R 137.7 | 1.000 | **2 strokes, outer on 41/41** | 1 stroke, 0/41 both | **2** at all radii |
| V2 12AX7 driver + tremolo | 4788.1,3075.3 R 136.7 | 1.000 | **2 strokes, 41/41** | 1 stroke, 0/41 both | **2** at all radii |
| V1 7025 | 5884.4,3080.2 R 137.0 | 1.000 | **2 strokes, 41/41** | 1 stroke, 0/41 both | **2** at all radii |

Pins 4 and 5 have exactly 3 exits at every noval: the rim's two and the bow. No supply lead
reaches the strapped pair.

| socket | centre, R | coverage | pin 2 exits | pin 7 exits | 1–8 gap |
|---|---|---|---|---|---|
| V4 6V6GT | 1805.7,3071.1 R 169.7 | 1.000 | **2** | **2** | 2 strokes, 41/41 |
| V5 6V6GT | 2649.6,3070.5 R 169.3 | 1.000 | **2** | **2** | 2 strokes, 41/41 |

The 6V6GTs' bow ties pins 1 and 8 (the cathode's ground). It is not a heater feature.

Controls on the GZ34 (951.7,3065.6 R 170.0, coverage 1.000): pins 1, 3, 5 and 7, which carry no
lead, count 2; pins 2 and 6, one lead each, count 3; pins 4 and 8, two leads each, count 4.

Honesty notes:
- The first rim fit did not mask the dots. It gave coverage of only 0.817 (V3) and 0.787 (V2) with
  radii near 143 px and was discarded; the numbers above are the refit.
- The first strap pass stopped 34 px outside the rim and clipped the 6V6GTs' 1–8 bow (3/41 on V5).
  Widened to 52 px, it reads 41/41. The noval 4–5 result was 41/41 in both.
- Rays also count passing signal leads. On V4 the 5–6 gap reads 2 strokes (the grid lead leaving
  pin 5), and V3 and V2 read 2 at the 1–2 gap (the pin 2 lead passing). None is at a heater pin.
- V4 pin 6 counts 3 because its printed numeral touches the dot.

## Drawn, and not drawn

Drawn: the grounded centre tap, the lamp across the greens, the three 4+5 straps.

Not drawn, so archive convention or basing: any supply leg's landing on a socket, which 6V6GT pin
shares a leg with the 4+5 straps, the route, and the socket order.

## Verdict on the corpus board as found

**Wrong in kind**, on all three counts:
- **Winding:** one `T1.green` lead and no centre tap; the sheet has two GREENs and a grounded
  GREEN-YELLOW.
- **Pilot:** in series with the chain; the sheet puts it across the pair.
- **Pins:** each noval's 4 and 5 on opposite legs (the 12.6 V grouping) with pin 9 unwired; the
  sheet straps 4+5.

The set of sockets on the chain was right, and its order was already described as convention.

## Seen in passing, not changed

These were read by eye from crops, not measured.

The two halves of V2 and of V1 are drawn the other way round from the sheet
(p1 4100,1100-6400,3320):
- V2: the sheet puts the driver on pins 1/2/3 (+165 V, +1.4 V) and the tremolo oscillator on
  6/7/8 (+205 V, +2 V). The board has the oscillator on 1/2/3 and the driver on 6/7/8.
- V1: the sheet puts Bright on plate 6 / grid 7 and Normal on plate 1 / grid 2. The board has
  Bright on 1/2 and Normal on 6/7.

The halves of a 12AX7 are interchangeable, so the circuit is the same, but the pin numbers are not
the sheet's. This is outside the heater work and needs its own decision.

The bias feed also lands on a different rectifier pin. The sheet runs the bias board's 100 kΩ lead to
GZ34 pin 4 (p1 480,1300-1000,3050); the board draws it from pin 6. Both pins are HT winding ends, so
the bias supply works the same way.
