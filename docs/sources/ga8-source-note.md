# GA-8 source-identification note

Written before the circuit entry `amps/ga8-gibsonette/` was built (issue #23).
It says which published drawing is which, which one the entry uses, and why.
Scans are linked, never committed.

## The drawings

| | Drawing | What the sheet itself letters | Circuit |
|---|---|---|---|
| A | [Schematic Heaven `gibsonette.pdf`](https://schematicheaven.net/gibsonamps/gibsonette.pdf) — one page, a 777 × 875 px greyscale scan (150 ppi) | Heading "GIBSONETTE MODEL AMPLIFIER"; footer "GIBSON INC., KALAMAZOO, MICH."; tube strip 12AX7, 6V6GT, 6V6GT, 5Y3GT. **No "GA-8" anywhere on the sheet.** A parts dealer's contact overlay sits at the lower right | 12AX7, two 6V6 in parallel, 5Y3. Volume control, **no tone control** |
| B | [EL34World `Gibson_ga_8_6v6.pdf`](https://el34world.com/charts/Schematics/Files/Gibson/Gibson_ga_8_6v6.pdf) — one page, a 7086 × 3218 px bitonal image (723 ppi) inside a later page frame headed "GA-8 6V6 / Gibson" | **"GA-8"** hand-lettered beneath the voltage note; tube strip 12AX7, 6V6GT, 6V6GT, 5Y3GT | The same amplifier **with a tone control** (1 MΩ linear, 0.0047 µF, 500 µµF) and a 0.022 µF mains capacitor |
| C | [Gibson's own `GA-8.PDF`](https://images.gibson.com/Lifestyle/Support/Files/Schematics/GA-8.PDF) — one page, hand-drawn | "GA-8"; V1 6EU7, V2 6C4, V3 and V4 6BQ5, V5 6CA4 | **A different, later amplifier.** Push-pull 6BQ5s. Not used for anything |

Two neighbours were opened only to rule them out as the same circuit:
Schematic Heaven's `ga8t.pdf` ("GA-8T": 12AX7, two 6BM8, 5Y3, tremolo) and
`ga9.pdf` ("GA-9": 6SJ7, two 6V6GT in parallel, 5Y3GT, field-coil speaker).

Issue #23 could not retrieve drawing B. It retrieved normally on 2026-12-09.

## What ties A and B together, and what separates them

A and B are two drawings of one amplifier at two revisions.

- Same tube strip, in the same order.
- Same output-transformer lettering: "GA9-O" on A, "GA-9-O" on B.
- Every value that can be read on both is the same: 82 kΩ, 82 kΩ, 1 MΩ, 1500 Ω
  (twice), 20 µF, 100 kΩ (twice), 0.022 µF (twice), 220 kΩ, 200 Ω, 20 µF,
  22 kΩ, 10 kΩ, and 10/10/10/20 µF supply capacitors.
- Five printed voltages agree: 160, 160, 320, 240, 350.
- Schematic Heaven's index lists A as "GA-8 Gibsonette".
  [Radiomuseum](https://www.radiomuseum.org/r/gibsonco_ga8_gibsonette_later_with_tone_control.html)
  lists "GA8 Gibsonette, later (with tone-control)" as its own model, with a
  12AX7, two 6V6GT in parallel and a 5Y3GT.

They are still separate sheets, and the entry does not mix them.

- B has the tone control. A does not.
- A prints 1.5 at the first 12AX7 cathode. B prints 1.2 at both.
- B prints 250 at the screen node and 16 at the 6V6 cathodes. A prints 16 at the
  cathodes and a figure at the output-transformer node that cannot be read.

## The choice: drawing B

1. **B carries the designation.** "GA-8" is lettered on the sheet. A carries the
   model name only, so filing A under a GA-8 id would rest on an archive's index
   label.
2. **B can be read in full.** Every value and every printed voltage resolves.
3. **A cannot.** Three facts on the only located copy do not resolve, and they
   cannot be borrowed from B:
   - the supply resistor between the reservoir and the output transformer
     carries no legible value (crop 560, 420, 680, 475 on the 777 × 875 scan);
   - the resistor into the second 6V6's grid reads "47" and a third character
     that does not resolve (crop 420, 370, 500, 450);
   - the voltage at the output-transformer node is three faint digits
     (crop 540, 330, 660, 400).

A stays documented as a separate row-level fact: the family history row and the
entry's Sources cite it as the earlier sheet without a tone control. It gets a
page of its own only if a better copy turns up.

## Id and name

`ga8-gibsonette`, style name "Gibson GA-8 Gibsonette-style".

Gibson reused the GA-8 number for a different circuit (drawing C), which is the
collision case in `docs/schema.md` ("Ids and colliding designations"). The id is
therefore `<designation>-<model>`, with the model word taken from the amplifier
this revision belongs to, and it appears in the style name as the rule requires.
The bare `ga8` stays free. The GA-40 took its bare number because all three of
its circuits carry one model name, so there was no model word to qualify with;
here there is one.

The qualifier does not separate the tone-control sheet from the earlier one.
The entry's title, Sources and notes do that in words, the same way the GA-40
entry names its 5879 revision.

## One reading on B that is not lettered

B lets the first 6V6's grid lead cross the coupling capacitor's lead with no dot
(400 ppi render, 4673 × 3306 px; crop 2850, 1050, 3450, 1750). Elsewhere B draws
a deliberate non-joint as a hop. The entry reads the plain crossing as a joint.
The other reading is falsified by the circuit: unjoined, the first 6V6 has a
220 kΩ grid resistor and no signal, and the second 6V6's grid has no DC path to
ground. A draws the same node with dots, which agrees but is not the basis.

B also leaves a small gap between the second 6V6's plate lead and the lead from
the top of the output transformer. The entry reads the two as one connection.

## The input jacks

B draws both jacks with switching contacts. Input 1's contact grounds its tip.
Input 2's contact joins its tip to input 1's tip, by a lead that hops over input
2's own tip lead. An earlier version of this note read that hop as a joint.

## Where each fact on B was read

Positions are crop boxes (left, top, right, bottom) on a 400 pixels-per-inch
render of drawing B, 4673 × 3306 pixels.

| Fact | Crop box |
|---|---|
| Inputs, both 82 kΩ, the 1 MΩ, first triode, 1.5 kΩ and 20 µF, "160v", "1.2v" | 340, 1020, 1290, 1600 |
| Jack contacts, and the hop where input 2's contact lead crosses its tip lead | 400, 1150, 780, 1560 |
| First 100 kΩ, 0.022 µF, "1M AUD.", "1M LIN.", ".0047", "500 µµF" | 1060, 1020, 1930, 1870 |
| Second triode, 1.5 kΩ with no bypass, second 100 kΩ, 0.022 µF, "160v", "1.2v" | 1900, 1020, 2700, 1600 |
| 220 kΩ, 470 Ω, 200 Ω and 20 µF, and the undotted crossing | 2850, 1050, 3450, 1750 |
| Both 6V6, "320v", "16v", "GA-9-O", plate and screen leads | 3330, 1060, 3900, 1880 |
| 22 kΩ, "240v", "250v", preamp-rail 10 µF | 1060, 1740, 3400, 2040 |
| 10 kΩ, 500 Ω, 10/10/20 µF, "350v", 5Y3, transformer windings, "HTRS.", lamp, mains side | 3280, 1760, 4330, 2780 |
| "GA-8", the voltage note and the tube strip | 680, 2100, 3300, 2750 |


### The contested digit: 1.2 v, not 1.5 v

A prints 1.5 at the first 12AX7 cathode, so the digit after the point on B was
compared with certain glyphs in the same small hand on the same sheet.

| Glyph | Crop box |
|---|---|
| "1.2v" at the first 12AX7 cathode (contested) | 950, 1253, 1070, 1327 |
| "1.2v" at the second 12AX7 cathode (contested) | 2230, 1247, 2350, 1320 |
| certain "2": "240v" | 1817, 1800, 1957, 1873 |
| certain "2" and certain "5": "250v" | 3207, 1800, 3347, 1873 |
| certain "2": "320v" | 3513, 1073, 3653, 1147 |
| certain "5": "350v" | 3853, 1803, 3993, 1877 |

Both cathode figures end in the sheet's "2": a curved top, a diagonal and a flat
foot, as in "240v". The sheet's "5" has a flat top bar over an upright stem and
a bowl, as in "350v". The second cathode's digit is the cleaner of the two; the
first is heavier but shows the same foot. B reads 1.2 at both.

## Open

- **Dates.** Both A and B are undated. The entry's 1954–1961 bracket is
  Radiomuseum's for the tone-control model, printed there with a question mark.
- **Board layout.** No factory layout drawing was located, so the entry has no
  layout and no machine-checked heater declaration. B shows the heater winding
  with one end grounded, the other arrowed "HTRS.", and the pilot lamp across
  it; it does not show socket pins.
