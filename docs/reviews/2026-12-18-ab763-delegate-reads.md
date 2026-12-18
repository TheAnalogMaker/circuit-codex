# AB763 Deluxe Reverb — heater-circuit reads (V2 partial), 2026-12-18

Delegate reads for the 6.3 V heater circuit of `amps/ab763`, made independently
from the factory drawing before the corpus board was consulted.

## Source and coordinate frame

- File: `ab763_cfd.pdf`, sha1 `567ad924db1e356abdcbcdce1b4a50a2580a118a`, 2 pages letter.
- Every coordinate below is in pixels on the **embedded CCITT stencils as extracted by
  `pdfimages`** (polarity inverted to black ink on white). It is **not** a pdftoppm render.
  Page 1 is 6026×3650 (645 ppi) and page 2 is 6070×4274 (733 ppi). Boxes are `x0,y0-x1,y1`.
- Title verification, done first:
  - Page 1's header reads FENDER MODEL "DELUXE REVERB-AMP AB763" LAYOUT, with C-FD
    beneath (p1 crop 250,60-3950,380).
  - Page 2's reads FENDER MODEL "DELUXE REVERB-AMP AB763" SCHEMATIC, C-FD
    (p2 crop 100,80-4150,450).
  - Neither page has a boxed title block.
- Thresholds: ink = gray < 128 unless stated. The socket measurements were repeated at
  < 190, with identical results.

## Glyph calibration (this drawing's own glyphs)

Ink fraction = ink pixels ÷ (ink + enclosed holes) within the box. A hollow glyph is near
0.5 and a solid one is 1.0.

| glyph | where | anchor | ink fraction |
|---|---|---|---|
| open triangle | p2 4805,3745-4870,3810 | HT winding's centre tap — the universally grounded HT CT; the layout lands the same lead (RED-YELLOW) on an open triangle | 0.48 |
| open triangle | p1 1075,2635-1130,2690 | 6V6GT V7 pin 8 (cathode) → glyph; the schematic grounds both 6V6 cathodes | 0.58 |
| filled arrowhead | p2 4975,3900-5035,3940 and 4975,3990-5035,4030 | self-anchored by the lettering "TO ALL 6.3V. HEATERS AND PILOT LIGHT" | 1.00, 1.00 |
| filled arrowhead | p1 478,768-530,795 and 478,832-530,860 | self-anchored by "TO ALL 6.3 VOLT HEATERS" | 1.00, 1.00 |

Calibration: on this drawing an **open triangle is chassis ground** on both pages. A
**solid filled arrowhead is a continuation**: "this conductor goes on to…", not a ground.

## Schematic page — the 6.3 V winding

(p2 crop 4400,3500-6070,4274)

- TR1's lowest secondary is drawn with **three terminals**, at about (4640,3920), (4640,3965)
  and (4640,4012).
- The two outer terminals run to **filled arrowheads** at about x 4980-5025 (ink fraction
  1.00). They are lettered "TO ALL 6.3V. HEATERS AND PILOT LIGHT" (lettering 5020,3950-5880,4045).
- The **centre terminal** runs to an **open triangle** at 4908,3930-4972,4000 (ink fraction 0.51).
  That is the same glyph as the HT centre tap directly above it (0.48). So the schematic
  grounds the heater winding's own centre tap.
- Unlike the Twin Reverb's C-FD schematic, **no "INTERNAL GROUND" lettering** appears here.
- No voltage other than the lettered 6.3 V. No hum-balance resistors are drawn on this winding.
- 5 V winding (top secondary, about (4640,3530) and (4640,3628)): drawn as a two-terminal
  secondary to the GZ34's heater. The +420 V line leaves the end that carries the cathode
  strap (crop 4600,3500-5400,3800). There is no ground on it.

## Layout page — the PT lead fan

The hub is the chassis grommet at about (587,1755). Every lead colour lettered on the fan
(p1 crops 150,1700-1000,2850 and 100,580-1250,1900):

| lead (as lettered) | lands |
|---|---|
| YELLOW (left) | loops round the socket's left side to GZ34 **pin 2**, dot (442,2637) |
| RED 330 V. AC | GZ34 pin 4, dot (355,2452) |
| RED 330 V. AC | GZ34 pin 6, dot (545,2360) |
| YELLOW (right) | GZ34 **pin 8**, dot (632,2550); a RED lead (B+) leaves pin 8 for the board |
| BLACK, BLACK | right, toward the AC switch / fuse (mains primary) |
| RED-WHITE | up to the bias board's 470 Ω-1W (bias tap) |
| RED-YELLOW | to a solder dot at (1060,1778), inscribed r 12.1 px |
| GREEN-YELLOW | to the **same** dot (1060,1778) |
| GREEN | up the chassis's left side to the pilot light's **lower-left** terminal (308,848) |
| GREEN | up to the pilot light's **right** terminal (404,785) |

- From the RED-YELLOW/GREEN-YELLOW dot, one short stroke runs to an **open triangle**
  (1088,1750-1150,1815, ink fraction 0.53): ground.
- So the heater winding's centre tap is drawn as a lead, GREEN-YELLOW, and it is tied to the
  HT centre tap and grounded.
- Neither GREEN is grounded.
- Two other GREEN letterings on the sheet are **not** heater leads:
  - the OT secondary's green to the speaker jacks (around 2450,2780);
  - the reverb-input RCA lead (around 4450,2950).
  Both are on the board's far side from the PT fan and never reach the pilot light or the hub.

## Pilot light

(p1 crop 100,580-1250,1900; zoom 260,720-560,900)

- **Two drawn terminals**:
  - right terminal, dot centre (404,785), inscribed r 16.3 px;
  - lower-left terminal, dot centre (308,848), inscribed r 16.5 px.
- One GREEN lands on each terminal.
- From each terminal a straight lead runs right to a **filled arrowhead** at x about 483-523
  (ink fraction 1.00). Both arrows share the lettering "TO ALL 6.3 VOLT HEATERS"
  (440,800-1210,830).
- The lower terminal's arrow crosses the right-hand GREEN at about (391,844). The inscribed
  radius there is **4.5 px**, against 12.1-16.5 px for solder dots on this page, so it is a
  plain crossing with **no junction**.
- So the lamp sits **across the pair**, and the chain is **arrowed from both terminals, not
  routed**. No conductor is drawn from the lamp or the PT to any valve socket.

## Socket heater pins — measured

Method:
1. Least-squares circle fit of each socket rim, seeded from an approximate centre, with 6
   iterations narrowing the inlier band to ±8 px.
2. Solder dots found by morphological opening (11×11).
3. The rim erased (band ±7 px) everywhere **except** within 16 px of a rim dot.
4. 8-connected components labelled, and the dots each component joins listed.

Pin identity is the numeral printed beside each terminal. The dots run clockwise from
pin 1 at about 0°; the angles are screen-y-down. Socket identity is the type lettered under
each socket plus the printed voltages, matched to the schematic:
- 12AT7 +170 V/+77 V = PI;
- 12AX7 +270 V/+2.1 V = tremolo;
- 7025 +180 V/+170 V/+1.3 V = reverb recovery and mix;
- 12AT7 +410 V/+8.7 V = reverb driver;
- 7025 +170 V/+1.3 V = vibrato;
- 7025 +180 V/+1.3 V = normal.

| socket | rim centre, R, coverage | pin 4 ↔ pin 5 | pin 9 | other heater pins |
|---|---|---|---|---|
| 12AT7 PI (V6) | (2555,2505) R 104.3, 0.95 | dots (2515,2609) & (2464,2570) **join each other only** | dot (2592,2399) isolated, component 684 px | — |
| 12AX7 trem (V5) | (3143,2512) R 104.5, 0.87 | (3107,2617) & (3050,2576) join each other only | (3182,2406) isolated, 618 px | — |
| 7025 rev/mix (V3) | (3740,2512) R 103.9, 0.95 | (3696,2617) & (3645,2571) join each other only | (3774,2405) isolated, 624 px | — |
| 12AT7 rev drv (V4) | (4328,2514) R 104.2, 0.90 | (4290,2622) & (4235,2577) join each other only | (4365,2408) isolated, 660 px | — |
| 7025 vibrato (V2) | (4915,2515) R 105.0, **0.70** | (4880,2623) & (4825,2581) join each other only | (4954,2411) isolated, 562 px | — |
| 7025 normal (V1) | (5511,2510) R 104.0, 0.97 | (5474,2615) & (5420,2578) join each other only | (5536,2400) isolated, 637 px | — |
| 6V6GT (V7) | (982,2493) R 138.1, 0.97 | — | — | pin 2 (925,2628) isolated, 610 px; pin 7 (1111,2431) isolated, 594 px |
| 6V6GT (V8) | (1624,2490) R 137.6, 0.96 | — | — | pin 2 (1563,2621) isolated, 609 px; pin 7 (1758,2432) isolated, 687 px |

- At both thresholds (128 and 190) the results are identical.
- Read by eye at 3× (p1 grid crops 2251,2300-5751,2838), every 4+5 join is a **bow outside
  the socket rim** between the two dots.

Honesty notes:
- **Control.** In no socket do the two dots of any *other* adjacent pin pair on the lower rim
  (3-4, 5-6) join. So the 4+5 join is the drawn bow, not rim left over from the erase.
- **V2 coverage.** V2's rim coverage is 0.70, the lowest, because leads cross its upper rim.
  The fit did not suppress dot lobes. Its 4+5 and pin-9 results agree with the eye read and
  with the other five sockets.
- **What carries weight.** Larger components that join pins 1/6/7/8 (signal wiring, and leads
  crossing the socket interior) are false joins for this purpose. Only the isolation of the
  heater dots and the small two-dot 4+5 components are relied on.
- **Pin-9 and 6V6 heater dots.** These components (562-687 px) are the dot plus the stubs of
  the rim that were kept: no stroke leaves them.

Drawn on the sheet, at the sockets:
- the six 4+5 straps, which are the 6.3 V parallel grouping.

Not drawn:
- any supply leg's landing on any socket: noval pin 9, the 4+5 group's tie to a leg, and
  6V6GT pins 2 and 7;
- which 6V6 pin shares a leg with the 4+5 straps;
- the route and the socket order.

Those follow the valves' basing and the arrows that stand in for them, and are archive
convention.

## Verdict on the corpus board as found

The board was **wrong in kind**:
- **Winding.** One `T1.green` lead and no centre-tap lead, where the sheet letters two GREENs
  and a GREEN-YELLOW that is tied to the RED-YELLOW and grounded.
- **Pilot.** The lamp is drawn in series (green → PL1.a, PL1.b → chain), where the sheet puts
  one GREEN on each of its two terminals, across the pair.
- **Pins.** A twisted daisy putting each noval's 4 and 5 on opposite legs (the 12.6 V grouping)
  with pin 9 unwired, where the sheet straps 4+5 on all six novals.

The existing `h5` (GZ34 pins 2/8, floating at B+) is confirmed and is left unchanged.

## Declaration written

- `h63`: 6.3 V, `grounded_leg: winding-ct`, `winding_ct: T1.green-yellow`.
- V7 and V8 (6V6GT): `{feed: [7], return: [2]}`.
- V6, V5, V3, V4, V2, V1: `{feed: [4, 5], return: [9]}`.
- Drawn as two `style: heater` chains on the 5F6-A / AB165 pattern.
