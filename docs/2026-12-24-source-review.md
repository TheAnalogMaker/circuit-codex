# Factory drawing comparison, 2026-12-24

What stands behind "Compared with the factory drawing 2026-12-24" on the circuits
below. All were new to the archive and were compared before they were published.

## How it was done

1. An AI reader transcribed each amp's drawing without opening our files.
2. The same reader then compared that transcript with our schematic, parts list,
   netlist, voltages and text.
3. The serious findings were checked again on the drawing, separately.
4. The findings that held were fixed, and every automatic check was run.

## Limits

- The readers and the reviewer are the same AI model, so they can share a blind spot.
- None of these amps has a board layout drawing on the site yet, so none was compared.
- Facts that are not on the drawings, such as production years and output power, come
  from the other sources each page lists. They were not part of this comparison.

## What was wrong and fixed, and what the drawing leaves open

### 5E9-A (Fender drawing D-EE, schematic and layout)

Fixed:

- The 10M resistor and the tremolo jack were on the oscillator's grid. They join the
  middle of the capacitor ladder.
- The 100K on the Depth control was on the wrong end of the pot.
- The two halves of the phase inverter had each other's pin numbers.
- The rectifier was listed as 5Y3GT. The layout gives the 5E9-A a 5U4GA.
- The simulation left out the current that the tremolo tube feeds into the phase
  inverter, which put its plates near 164 V against 230 V printed. They now come out
  near 212 V.
- The oscillator switch and the jacks' shorting contacts were missing.

Open: the schematic page letters 5Y3GT. Several printed voltages have a filled-in digit.
The depth readings printed at the oscillator's cathode probably belong to the phase
inverter's.
