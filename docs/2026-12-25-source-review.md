# Factory drawing comparison, 2026-12-25

What stands behind "Compared with the factory drawing 2026-12-25" on the circuits
below. All were new to the archive and were compared before they were published.

## How it was done

1. An AI reader transcribed each amp's drawing without opening our files.
2. The same reader then compared that transcript with our schematic, parts list,
   netlist, voltages and text.
3. The drawn connections were compared with the factory drawing again, separately.
   From the Pro 5B5 section onwards, this second look covered only the largest corrections.
4. The findings that held were fixed, and every automatic check was run.

## Limits

- The readers and the reviewer are the same AI model, so they can share a blind spot.
- None of these amps has a board layout drawing on the site yet, so none was compared.
- Facts that are not on the drawings, such as production years and output power, come
  from the other sources each page lists. They were not part of this comparison.

## What was wrong and fixed, and what the drawing leaves open

### AC50 Mark 1 (JMI OS/044; schematic only)

The drawn circuit matched the drawing. Fixed in the text and data:

- The page said the bias rectifier was drawn backwards. It is not: its direction agrees with the
  printed capacitor polarity.
- The diode was called silicon. The drawing gives no type.
- The printed 3.5 kΩ output load was missing from the load-line data.

Open: the choke reads as 8 H, but a dot before the figure leaves .8 H possible. The joint between
the preamp supply and the rest of the supply is past the edge of the scan. The only DC voltage
printed is the bias range, so the simulated tube voltages cannot be checked against the drawing.

### AC100 Mark 2 (JMI OS/036; schematic only)

The drawn circuit matched the drawing. Fixed:

- The choke was read as 13 H. It is 19 H.
- The speaker terminals were missing. The 15 Ω and common terminals are now drawn, and a note
  gives the 8 Ω tap.
- Statements the drawing does not print, such as what the unused half of V1 does, were removed
  or credited to their source.

Open: the V2A plate voltage is blurred and could be 180 V or 190 V. 190 V is used because the
next cathode, joined to it, prints 190 V. R21 could be read as 330 kΩ or 350 kΩ. The drawing
marks −37 V at the bias rectifier, and nothing on it explains that figure.

Changed with this circuit: the phase inverter is classed as a self-balancing paraphase, as the same
arrangement is elsewhere on the site. The class page, glossary and Vox history were reworded to fit.
The load-line page no longer says a drawing prints no output impedance when we have only left it blank.

### Deluxe AB763, non-reverb (Fender drawing C-FD, schematic and layout)

- Fixed: the tremolo Speed control's wiper was joined to the wrong end lug, so the knob would have
  worked backwards. It now follows the layout page.
- Fixed: the published sheet had not been redrawn after its last data change. Its wiring labels
  now match.
- Text fixed: how many simulated voltages miss by more than 10 %, and two unsupported statements
  about the model's history.

Open: neither page gives a date or a power rating. The simulated phase-inverter cathode is 74 V
against a printed 90 V, inside the ±20 % the drawing allows.

### AC50/4 Mark III (JMI OS/072, Issue 3; schematic only)

The drawn circuit matched the drawing. Fixed:

- 450 V was given at the output plates. It is lettered beside the screen pins, so it is now
  shown there. No plate voltage is printed.
- A 213 Ω output-transformer resistance had been made up to reach that plate voltage. It is gone.
- The page said the bias diode was drawn backwards. It is not.
- One resistor was drawn across the transformer leads.

Open: no line joins the 450 V figures to the screens, so that placement is probable. The first
stage's 12 V cathode simulates at 9.2 V. The figure is clear on the sheet, but the plate figures
printed beside it work out to about 10 V.

### Twin 6G8 (Fender drawing F-FJ, schematic and layout)

No part or wire on the sheet was wrong. Fixed:

- The page said Fender's two pages agree on every connection. They differ on one: two vibrato
  capacitors go to the cathode on the layout, and one resistor lower on the schematic. We follow
  the layout, as the later 6G8-A schematic does, and the page now gives both readings.
- Two transformer numbers are cut off at the page edge. We now print only the digits that can be read.
- One wire ran over a supply label. It has been moved.
- The 6G8-A page now links to this circuit as the one it revises.

Open: one supply point simulates at 376 V against a printed 330 V, mainly because the vibrato
oscillator is left out of the simulation. The two tone stacks have no automatic check and were
compared by hand.

### Later correction, 2026-12-25: Vox Bass control

The comparison above missed that the lugs of the Bass control were numbered so that clockwise gave
less bass. The factory drawings print no direction. We calculated the response: at 50 Hz, bass is
about 19 dB stronger with the wiper at the earthed end, so that end is now clockwise. The connections
are the same as before. This applies to the AC50 Mark I, AC50/4 Mark III and AC100. Only this control was looked at again.
### Princeton 5B2 (undated Fender sheet, schematic with a parts legend)

Every value and connection matched. Fixed:

- The Tone control was drawn so that clockwise was darker. The sheet prints no direction. Clockwise
  is now the bright end, and the page says that the direction of both controls is our reading.
- Text the sheet does not support is gone: a "misprint" theory about one resistor, the speaker type,
  and a claimed link to a later amp.

Open: the ¼ Meg plate resistors and one item number are blotted, so both are probable readings.
The sheet prints no voltages. Ours are simulated from an assumed 340 V supply.

### 5C2 Princeton (Fender sheet G-DH, schematic only)

The part values match the factory drawing.

Fixed:

- One side of the output transformer's speaker winding was grounded. The drawing takes both leads to
  the speaker only, and puts a ground on the speaker's frame.
- Turning up the Tone control dulled the sound. The small bright capacitor is now at the clockwise
  end. The drawing marks no direction, so that is our reading.
- The Princeton history gave the wrong preamp change from the 5B2 (the 6SL7 became a 6SC7).

Open: the drawing prints no voltages. Ours are simulated from an assumed 340 V supply.

### Silvertone 1483 (Sears schematic for chassis 185.11030; schematic with a tube-position sketch)

The connections and part values match the factory drawing.

Fixed:

- The output transformer was listed with a 230 Ω primary impedance. The drawing letters 230 Ω beside
  each half of the winding, which is its DC resistance. No impedance is printed, so we now give none.
- A speaker plug and a grid-resistor limit with no source were removed.
- Control direction, the job of the switch across the output grids and the 5 W rating of the cathode
  resistor are labelled as our reading.

Open: the printed preamp and driver voltages do not agree with the printed resistors, so the simulated
figures differ from them by up to 19 %. The choke across the speaker has no printed value.

### B-12-XT Portaflex (Ampeg sheet dated 5-67; schematic only)

Fixed:

- The extension speaker jack was wired so that it shorted the output transformer's 8 Ω tap with no
  plug in.
- The Dimension (reverb) control had its wiper and end lug exchanged.
- Two values were wrong: a bias resistor (100K, not 10K) and a capacitor at the echo unit (.02 µF, not .2).
- Intensity and Speed now rise clockwise. The sheet prints no direction, so that is our reading.
- The output plates were simulated at 500 V. The sheet prints 490 V.
- One capacitor was drawn so close to a wire that it looked shorted.

Open: one bias resistor reads 56K but could be 36K, and we take the 16 Ω speaker contact to be the
one made with no plug in. In the driver stage the simulated plate and screen are about 25 % above the
printed figures.

### AC80/100 (JMI OS/036, 26 September 1963; schematic only)

Every connection matched. Fixed:

- The Bass control's lugs were numbered so that clockwise gave less bass. The sheet prints no
  direction, so clockwise = more bass is our reading.
- The rectifiers were listed as BY108. The sheet most likely reads BY100; its last figure is clotted.
- One capacitor was called unreadable. It reads .1 µF, 1000 V.
- The page now says that the 1965 AC100/2 sheet carries the same drawing number.

Open: a few cathode voltages are blotted. The sheet joins the pilot lamp to two points of its heater
winding; we draw one reading.

### GA-40T (Gibson schematic, one page, no layout)

Apart from the mains voltage, the part values match the factory drawing.

Fixed:

- The input jacks' switch contacts were wired so that an unused jack loaded the other. They run in series
  and ground the tube's grid when both jacks are empty.
- The polarity switch had one position wired. It has two, one for each mains lead.
- Tone, Speed and the internal tremolo trim worked backwards. The drawing marks no direction, so
  clockwise for more is our reading.
- The mains voltage is 117 V, not 119 V.

Open: the first digit of R50 cannot be read (we give 4.7K) and R4 is blurred (1.5K fits the printed
voltages). The two printed second-stage plate voltages cannot hold with the resistors as drawn, so the
sheet shows our simulated figure there.

### GA-77 Vanguard (Gibson schematic, one page, no layout)

The connections and part values match the factory drawing.

Fixed:

- Turning up the Bass control cut the bass. By calculation the grounded end gives the most bass, so
  that end is now clockwise. The drawing marks no direction, so this is our reading.
- The output plates were simulated at the 425 V screen supply. The drawing prints 420 V at the plates.
- Three values the drawing leaves blank are labelled as our estimates.

Open: two printed cathode voltages (1.70 V and 12.5 V) cannot be right for those stages, so the sheet
shows our simulated figures. A 50 Ω control is clearly printed but would do almost nothing.

### AC4 (JMI drawing OS/051, issue 2, schematic only)

Fixed:

- Both input jacks were drawn with a contact that grounds the tip when empty. The drawing shows plain
  two-contact jacks.
- The mains switch was in one wire. The drawing switches both.
- Turning up the Tone control dulled the sound. The drawing marks no direction, so clockwise for
  brighter is our reading.
- The heater winding is 6.5 V, not 6.3 V.

Open: the output valve's cathode resistor reads 150 or 180 Ω. We use 180, which fits the printed 8.5 V.
The wire from the tremolo oscillator to the valve it drives is missing from this scan, and the
printed voltages agree with our joining it. The simulated EF86 anode is 84 V against 215 V printed,
which comes from our model of that valve.

### AC15 second circuit (JMI drawing OS/005, schematic only)

Fixed:

- The tremolo oscillator's cathode was grounded. The drawing joins it to the cathode of the EF86, so the
  two valves share one resistor.
- The Channel II Tone control is read as 250K, not 500K. The figure is worn and 500K is possible.
- A working voltage we gave for the output cathode capacitor cannot be read, so it is removed.

Open: the scan is worn. We read Channel I's cathode resistor as 820 Ω, though it looks like 320, and
three capacitor values are also uncertain. The parts list marks each one. The drawing prints no
voltages, so ours are simulated from an assumed 315 V supply.

### DR103 two-input (Hiwatt sheets of 1994 and 1995, serial AB0309 onwards; schematics only)

The connections and part values match the three factory sheets.

Fixed:

- Turning up the Presence control dulled the sound. The end that goes to the feedback line is now
  clockwise. The sheets mark no direction, so this is our reading.
- The impedance selector and the two speaker jacks were only named in a note. They are now drawn. With
  both jacks empty the output is shorted, as the factory sheet has it.
- The bias voltage was shown as a printed reading at an output valve's grid. The sheet prints it at the
  bias supply only.

Open: the sheets print no main supply voltage, and we assume 460 V. The simulated first-stage plate is
215 V against 160 V printed, and the second 165 V against 140 V. No single supply voltage fits both.
The manual names V4 as ECC83 on the schematic and ECC81 on the specification page; we follow the schematic.

### Pro 5B5 (undated Fender sheet, schematic with a parts legend)

The connections and part values match the drawing. Fixed:

- The output tubes were listed as 6L6GC. The sheet letters plain 6L6, and the 6L6GC came much later.
- We said that turning up the Tone control brightens the whole amp. It does so for the channel it is
  wired to. On the other channel the sound mostly gets duller.
- The page now says how far the assumed 370 V supply can be trusted.

Open: the sheet prints no voltages, control names or directions, so every voltage on the page is
simulated and the control directions are our reading.

### Deluxe 5B3 (undated Fender sheets, schematic and layout)

The connections and part values match both pages. Fixed:

- The voltage at the first tube's plates is simulated at 65 V, and the page now says that the layout
  prints +92 V there. Our 6SC7 model has no grid current, which explains the direction of the gap.
- Small wording errors about the pilot lamp wiring, the transformer's lettering and the board.

Open: the first figure of that +92 V could be an 8. On the layout two wires brush the middle lugs of the
controls; the schematic shows that they do not join.

### Bassman 5B6 (undated Fender sheets, schematic and layout)

The drawn circuit matches the schematic page. Fixed:

- Three pins of the plug between the control panel and the chassis were listed in the wrong order.
- We gave the output tubes' cathode voltage as 37 V and called it a factory error. The first digit is
  blotted and reads as 2 or 3. The page now gives both readings, and 27 V fits the circuit better.

Open: the pages do not agree about the Volume control. The schematic feeds the end of the track and takes
the signal from the wiper; the layout and its control panel sketch do the opposite. We follow the
schematic. The mains capacitor is 0.05 µF on one page and 0.1 µF on the other, and the layout has one
extra 0.1 µF capacitor that the schematic leaves out.

### Deluxe 5C3 (undated Fender sheets, schematic and layout)

The connections and part values match both pages. Fixed:

- The notes claimed more agreement with the printed voltages than there is. The printed figures around
  the second tube disagree with each other by about 30 %, and the page now says so.
- The Tone control brightens one channel and slightly dulls the other near the end of its turn. The page
  now says so.

Open: the figure 8 is filled with ink wherever it appears in the voltages. Arithmetic supports 280 V and
18 V; nothing on the page checks the last digit of 308 V.

### GA-30 (Gibson schematic, one page, no layout)

Fixed:

- The output transformer's secondary was drawn the wrong way round. As drawn, the feedback from the
  speaker added to the signal instead of opposing it.
- The feedback switch has two contacts in parallel. We drew one.
- We described the two halves of the phase inverter as balanced. By our simulation the second output tube
  gets about three quarters of the drive of the first.

Open: the drawing shows no DC path to ground for one grid of the 6SC7, and the Tone control cuts little
bass without one. V2's screen resistor reads "22 meg" with no visible decimal point; we use 2.2 MΩ. The
sheet prints no voltages, so ours are simulated from an assumed 310 V supply.

### Twin 5C8 (undated Fender sheets, schematic and layout)

The drawn circuit and the part values match both pages. Fixed:

- The parts list gave the two output tubes each other's transformer lead. The tube that takes the
  feedback has the yellow lead, the other the blue.
- The pilot lamp is fed from the other output tube's socket.
- Several explanations of the voltages used wrong arithmetic.

Open: the layout prints +160 V at the 6J5's plate. That does not fit the other printed figures or the
tube's published curves, and the drawing does not explain it. We simulate 81 V. The new 6J5 model was
checked against RCA's data sheet; it reads slightly low at small currents.

### AC10 (JMI OS/008, Issue 3; schematic only)

The connections and part values match the drawing. Fixed:

- The simulation left out the tremolo oscillator. The drawing shows its foot switch open, and in that
  state the valve draws a steady current that also shifts the EF86. With it included, the EF86 anode is
  56 V, not 34 V, and the oscillator's printed voltages can be compared.
- A second, later drawing of the same amp was described wrongly in four places.

Open: the year of Issue 2 reads as 1962 or 1964. The printed 65 V at the phase inverter's cathode does not
quite fit the 280 V and 230 V beside it. The drawing does not say whether the tremolo was running when the
voltages were taken.

### GA-40 first circuit (Gibson schematic of 1954, one page, no layout)

Fixed:

- The tremolo was wired wrongly. We fed the oscillator's resistor ladder from the plate of the first
  tremolo tube. The drawing hops over that line and takes the feed from the second one.
- The Tremolo Frequency switch has three positions and grounds the ladder directly. We drew one position
  and left the ladder without its ground.
- Four ladder resistors were given as 330 kΩ. We now read them as 390 kΩ, and 330 kΩ is possible.
- Five resistor numbers were exchanged. Their values in the circuit were right.

Open: which contacts of the two switch sections belong together is our reading, and so is the direction of
the controls. The sheet prints no voltages. Ours are simulated from an assumed 320 V supply, which may
be low.

### GA-79 Stereo (Gibson schematic, one page, no layout)

The connections match the drawing. Fixed:

- The chart gives 28 V at the phase inverter grids, where the circuit should sit near 50 V. We blamed a
  meter of about 1 MΩ, but such a meter would read 5 or 6 V. One of 11 MΩ would read 28 V.
- Two close matches with the printed output plate voltages came from winding resistances we had chosen to
  give them. The page now says that they prove nothing.
- The control directions and some control names are marked as our reading.

Open: one tremolo resistor is unreadable in this scan, and 68 kΩ is our best guess. The tremolo
oscillator's cathode resistor is printed 1K, but the printed voltages point to about 1.5 kΩ.

### B-15S (Ampeg drawing 06400, 1971; schematic only)

Fixed:

- The Bass, Flat and Guitar switch has six sections with three positions each. We drew six single
  contacts, so two of the three paths were wrong on our sheet.
- The speaker impedance switch lacked its 4 Ω and 2 Ω positions, and one side of the mains polarity
  switch ended on nothing.
- C22 was given as 0.01 µF. The decimal point is lost in the scan, and the spacing of the digits says
  0.1 µF.
- The external speaker jack is drawn with its body on the output and its tip on the common lead. We now
  show it as printed, with a note, because it may be a slip on the drawing.

Open: the direction of the controls and which output tube is V5 are our reading. The new 12DW7 model
was checked against the data sheet; its high-gain half is on pins 6 to 8. One of the printed voltages is
15 % from the simulation, and the rest are closer.

### GA-30RVT Invader (Gibson schematic, one page, no layout)

Fixed:

- Both neon lamps were drawn lit together. The mains switch lights one on standby and the other when the
  amp is on.
- The internal tremolo trimmer worked backwards: clockwise dimmed the lamp. The sheet marks no direction,
  so this is our reading.
- The sheet prints 8 V at the phase inverter's grid, where 45 to 50 V is expected. Our explanation, a
  100 kΩ meter, was wrong: it would read under 1 V. The page now gives a meter as one possible cause.
- Two winding resistances are marked as our estimates.

Open: the taper of the Treble controls differs between the schematic and the parts list. The new 0A2
regulator model was checked against RCA's data sheet. It has no starting voltage, and its page now says so.
