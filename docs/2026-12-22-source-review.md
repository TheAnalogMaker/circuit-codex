# Factory drawing comparison, 2026-12-22

What stands behind "Compared with the factory drawing 2026-12-22" on 18 circuit
pages. The fixes are in [#84](https://github.com/TheAnalogMaker/circuit-codex/pull/84).

## How it was done

1. AI readers transcribed each amp's factory schematic and layout pages without
   opening our files.
2. The same readers then compared their transcript with our schematic, board, parts
   list, netlist, voltages and text.
3. The serious findings were checked again on enlarged crops of the factory pages.
4. The findings that held were fixed, and every automatic check was run.

## Limits

- For 6G3 and AA1164 the reader had opened earlier audits before writing the list of
  differences, so those two lists are not independent. Their readings of the factory
  pages are.
- The readers and the reviewer are the same AI model, so they can share a blind spot.
- JTM45 was not compared. No factory layout page has been found for it. It appears in
  the table because an older audit's error was fixed at the same time.

## What was wrong, and fixed

Every one of the 18 needed at least one correction. No simulated voltage moved.

| Error | Amps |
|---|---|
| Triode halves on the wrong socket pins | 5e1, 5f1, 5e3, 5f10, 5e4a, 5f4, 5f6a, 6g2, 6g3, ab763-twin (draft 5f2a too) |
| Output valves crossed: drive and plate colours disagree with the sheet. In an amp with a feedback loop this can make the feedback positive (5e3 has no loop; the old 5f10 board didn't name the colours) | 5e3, 5f10, 5e4a, 5f4, 5f6, 5f6a, aa864-bassman |
| Output transformer secondary colours swapped (same effect) | ab165, aa964 |
| Speaker winding shorted at the jack | 5e4a, 5f4, 5f6a, jtm45 (drafts 5e5a, 5f8a, 6g6b, dr103, jtm100, m1959, m1987) |
| Controls wired end for end | aa764 (3), aa864-bassman (6), aa964 (5), ab763 (5); SPEED on 6g2, 6g3, ab763-twin (drafts: aa764-vibro volume, treble and bass; 5f2a volume) |
| Bass control strapped on the board where the sheet leaves the lug bare (same circuit; schematics keep the strap) | 5f6, 5f6a, ab763-twin |
| Output-grid 220K on the wrong side of the 1500 | 5e4a, 5f4 |
| Bias feed | ab763 (separate tap missing), 5f6a (rectifier missing from the board), 6g3 (GZ34 pin 4, not 6) |
| Reverb transformer: GREEN grounded, should drive the tank | ab763, ab763-twin |
| Mains: fuse and switch in one leg, or a changeover ground switch drawn on/off | aa1164, aa964, ab165, ab763, aa864-bassman, 6g2 |
| B+ taken from the wrong rectifier pin, one speaker lead and a shell strap missing | 5c1 |
| Values | aa764 C5 2 µF (was 25); 5e3 C3 .02 now read; aa864-bassman preamp rail +380 on both pages (was quoted +340); ab763 T1 125P23B |
| Missing parts or leads | 5f6a 47 pF; 5e4a 56K on the board; BLACK speaker lead on most blackface amps; BRIGHT and DEEP leads on aa864-bassman |

## Not settled by the drawings

- Bias pot direction on `ab763`, `ab763-twin` and `aa864-bassman`. Our boards do not agree with
  each other, and the pages do not say.
- `ab763-twin` bias capacitor: the layout's first digit is blotted. We carry the schematic's 25.
- `aa864-bassman` preamp rail on the schematic: read as +380 by two readers, but the digit is
  blotted. The layout prints a clean +380.
- `ab165` V1 pin 6 (+260 or +220) and V2 pin 1 (+280 or +260): the two factory pages disagree.
- `5f10` 12AX7 pins 4 and 5: the scan is too coarse to see the heater tie.
- `jtm45`: one crude schematic, no layout, several illegible values.

## Later correction, 2026-12-25: Bass and Presence controls

The comparison above missed controls that were drawn backwards on two schematics: Bass and Presence on the
5E4-A, and Bass on the 5F4. The layout pages show the ground on the counter-clockwise
lug of Bass and the 0.005 µF capacitor on the clockwise lug. On the 5E4-A, the clockwise lug of Presence
goes to the driver's cathode. The board drawings were already right. Only these controls were compared again
on 2026-12-25; the rest of the comparison is from 2026-12-22.
