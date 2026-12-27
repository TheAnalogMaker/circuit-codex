# Factory drawing comparison, 2026-12-24

What stands behind "Compared with the factory drawing 2026-12-24" on the circuits
below. All but one were new to the archive and were compared before they were published.
The exception is the plain AC30/6, whose page was already live and was corrected.

## How it was done

1. An AI reader transcribed each amp's drawing without opening our files.
2. The same reader then compared that transcript with our schematic, parts list,
   netlist, voltages and text.
3. The serious findings were checked again on the drawing, separately.
4. The findings that held were fixed, and every automatic check was run.

## Limits

- The readers and the reviewer are the same AI model, so they can share a blind spot.
- Only the plain AC30/6 has a board drawing on the site. It is our own arrangement, because
  no factory layout was found, so no board was compared with a factory one.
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

### OR120 (Musonic Inc. sheet, 10 January 1974, schematic only)

This sheet carries a sales company's name and is not proven to be a factory drawing. The
OR120 page therefore does not say it was compared with one. The work was the same.

Fixed:

- The input jacks' switching contacts and the 1M were wired to the wrong points.
- The speaker jacks sat on the feedback take-off. They go through an impedance selector,
  and only the feedback stays on the 15 ohm end.
- The mains side showed one switch pole, no earth and no voltage selector.
- The phase inverter's cathode voltage was quoted as 140 V. Its middle digit cannot be
  read, so no figure is given; about 100 V is what the drawn resistors allow.
- The years were given as 1974 to 1979. Only 1974 has a source.

Open: the top of the scan is cut off, so two filter capacitors and their ground are
inferred. The driver's plate resistor prints 390K or 340K, with 390K written beside it.
The treble pot's value is not printed.

### DR504 (three hand-drawn pages, two of them dated July 1979, schematic only)

Fixed:

- The phase inverter's first grid was on the wrong side of the 100K. The grid is the
  junction of the 47 nF and the 100K.
- The phase inverter tube was listed as ECC81. The page boxes ECC83.
- The mains switch broke only one conductor, and the neon was in the wrong place.
- The two drive lines to the output valves were paired the other way round from their
  position on the page.

Open: the feedback resistor's value is cut off at the page edge, and 10K is an
assumption. The drive-line labels are cut off too, so the feedback phase is not proven.
No pin numbers and no valve voltages are printed.

### 6G16 (Fender drawing D-FC, schematic and layout)

Fixed:

- Both Bass controls used the wrong half of the pot, so they worked backwards.
- The ground switch was on the wrong side of the power switch and had one position
  instead of two.
- The resistor at the foot of the phase inverter was 4700 with no word of a conflict. The
  schematic letters 4700 and the layout 470. We use 470, which gives 18.6 V where
  19.0 V is printed; 4700 gives 24.5 V.
- The bias was taken as -62 V. The layout prints -52 V, and the schematic's first digit
  is smudged, so we use -52 V.
- The jacks' shorting contacts were missing.
- A misplaced wire joined the tremolo oscillator's plate to the Speed control.

Open: which resistor went into production. The preamp supply also has a second printed
figure (+420 V beside +440 V). Two simulated voltages stay outside the drawing's 20 %:
the Normal channel's second plate and the cathode it shares with the Bright channel.

### R-12-R (Ampeg sheet dated May 1961, schematic only)

Fixed:

- The tremolo Intensity control fed the phase inverter. It feeds the junction of the
  output tubes' grid resistors, and is their only path to ground.
- The input jacks were drawn with shorting contacts. The sheet shows none.
- The reverb foot switch had no ground lead, so it could not mute the reverb. The G-12
  page had the same fault and is corrected too.
- The power switch was described as a two-way ground switch. It is a plain on/off switch.
- A cathode voltage was quoted whose first digit is a blot.
- The 6SN7GT page listed the later GTA and GTB types under the GT's ratings. It now also
  says that the tube model reads low below about 1 mA.

Open: as printed, the tremolo oscillator cannot work, because one junction is tied
straight to ground. A resistor is evidently missing from the sheet. The later R-12-RM page
shows 120K there, but the May 1961 value is unknown. We draw the sheet as printed and
say so.

### 6G10 (Fender drawing D-FB, schematic only)

Every connection and part value matched. Fixed:

- The input jacks were drawn without their shorting contacts.
- The 350 V printed at the output plate was missing from the sheet.
- The notes called the speaker jack switched, and gave dates and a wattage as if the
  drawing printed them.

Open: the drawing prints no pin numbers, so which half of the 12AX7 comes first follows
the 5F2-A layout.

### 5F2 (Fender drawing A-EF, schematic and layout)

Fixed:

- The input jacks were drawn without their shorting contacts.
- 305 V was shown at the output plate. Fender prints it at the choke, not the plate.
- The notes said that the layout confirms every value. The 6V6GT's grid resistor reads
  220K on the schematic and probably 270K on the layout. We use 220K and state both.

Open: both scans are small, so several digits rest on the other page agreeing.

### 6G6-A (Fender drawing A-FB, schematic and layout)

Fixed:

- The halves of the Normal channel's tube were swapped. The input goes to pin 2.
- The Normal channel's Bass pot had its wiper and one end lug on the wrong wires.
- One of the two 20 µF reservoir capacitors was missing.
- The input jacks and speaker jacks were not drawn, so neither were their shorting contacts.
- -58 V was shown at an output grid. Fender prints it on the bias line.
- The mains switch, fuse and ground switch were left out.

Open: which end the Treble pot's 70K tap is measured from is not printed.

### B-15NC (Ampeg drawing 1164, schematic only)

Fixed:

- The external speaker jack, its contact and the 8 Ω tap were missing.
- The tube halves were swapped in both channels and in the phase inverter. The first stage
  is on pins 1, 2 and 3.
- The anti-hum switch had one position. Ampeg draws two.
- Channel 2's input jack was drawn without its shorting contact.
- 440 V was shown at the output plates. Ampeg prints 430 V there.

Open: the 8 Ω tap, the speaker and the safety link through the speaker plug are labelled or
described, not drawn. The scan is unclear at the fuse, one 5.6M resistor and one 270K
resistor. The output transformer's winding resistance is our estimate.

### 5E8-A (Fender drawing A-EE, schematic and layout)

Fixed:

- The halves of both input tubes were swapped. Input 1 goes to pin 7 and input 2 to pin 2.
- 405 V was shown at the output plates. Both pages print 400 V there.
- -42 V was shown at the output grids. The schematic prints it at the bias supply, and the
  layout prints -32 V at the sockets.
- The input jacks were drawn without their shorting contacts.

Open: the output transformer's winding resistance is our estimate, chosen to give the
printed plate voltage. The speaker jack is described, not drawn.

### 5D2 (Fender drawing J-ED, schematic and layout)

Every part value and tube pin matched. Fixed:

- The input jacks and the speaker jack were drawn without their shorting contacts. Here
  each input jack grounds its own tip, unlike most later Fenders.
- The mains switch, fuse and power transformer were not drawn.
- 325 V was shown at the output plate. Fender prints it at the second filter capacitor.

Open: the layout appears to print 1.5 V at the 6V6GT's cathode, which the drawn parts do not
allow; they give about 15 V. The first stage's plate simulates at 65 V against 100 V printed,
because the tube model has no grid current. Some printed digits are blotted.

### 5D4 (Fender drawing I-ED, layout and schematic)

Every part value matched. Fixed:

- Pins 2 and 7 of both input tubes were joined. Fender keeps them apart: jack 1 goes to
  pin 7 and jack 2 to pin 2.
- One of the two reservoir capacitors was on the 235 V supply. Both pages put it on the
  370 V supply, and our note that the pages disagree was wrong.
- A jack wire crossed the grid resistors as if joined to them.

Open: neither page prints a voltage at the output plates, an output power or a date. The
26 W shown is our estimate.

### 5C4 (Fender drawing without a code, schematic and layout)

Every part value matched. Fixed:

- Both volume controls were wired the wrong way round. Fender feeds each one at the wiper
  and joins the ends at the next tube's grid.
- The load-line file named the output tubes 5881. Fender prints 6L6G.
- Our notes said the two pages wire the tone control differently. They agree.

Open: neither page prints a voltage, so the supply on this page is assumed and the other
figures are simulated. Fender draws octal 6SC7 tubes and names 12AY7 and 12AX7 for the latest
models; we draw the later version, with pin numbers from data sheets. Fender mentions a later
feedback resistor but does not draw it.

### 5E2 (Fender drawing E-EE, schematic and layout)

Every part value, tube pin and printed voltage matched. Fixed:

- The input jacks were drawn without their shorting contacts.
- 305 V was shown at the output plate. Fender prints it at the supply, not the plate.
- Resistor wattages and a transformer voltage were given that neither page prints.

Open: the 6V6GT's grid resistor is 220K on the schematic and 270K on the layout, both
legible. We use 220K and state both.

### B-15NF (Ampeg drawing for the B-12-NF and B-15-NF, page 58)

Every part value we could read matched. Fixed:

- Both treble controls had the wiper joined to the top end of the pot. Ampeg's line crosses
  that wire without touching it.
- The extension speaker jack was wired across the 16 ohm winding with one side grounded. It
  switches the internal speaker from the 8 ohm tap to a series connection, and neither
  side is grounded.
- The second channel's jack was missing its shorting contact, the ground switch had only one
  of its two positions, and the fuse was only in a note.
- 430 V was given as the supply. Ampeg prints it at the two output plates.

Open: the first digit of the bias voltage is blotted. We read it as 50 V negative. Several
other digits are clogged and are listed on the page.

### 5C5 (Fender drawing, schematic and layout)

Every part value and connection matched. Fixed:

- The notes named the wrong 6L6G as the left-hand one on Fender's layout.
- The load-line page called the output tubes 5881. Fender prints 6L6G.

Open: neither page prints a voltage. The 390 V supply is borrowed from the 5E5-A and marked
as assumed. The simulated 26.8 V at the input plates is too low, and the sheet says why.

### 6G8-A (Fender drawing K-FJ, schematic and layout)

Every part value matched. Fixed:

- The two halves of the vibrato mixer tube were swapped. The layout wires the 250 pF side to
  pin 7 and the .005 side to pin 2.
- An 80 W rating on the family timeline came from the low end of a published 80 to 100 W
  range. It is now left blank there.

Open: the printed 415 V does not fit the 4.7K resistor that feeds it. We show Fender's figure
and say so.

### AA763 Deluxe Reverb (Fender drawing J-FC, schematic and layout)

Every part value, connection and tube pin on the schematic matched. Fixed:

- The parts list gave the two output tubes each other's transformer leads. The left-hand 6V6GT
  on the layout has the brown lead and the right-hand one the blue.
- The simulation held the output plates at the supply's 420 V. Fender prints 415 V there.

Open: Fender prints no voltage at the last supply point. The figure on the sheet is simulated.

### Silvertone 1485 (factory schematic, title block missing)

Every part value we could read and every connection matched. Fixed:

- The page said the reverb send was the same as the 1484's. The 1485 takes it after the
  volume control, the 1484 before it.
- An unlettered symbol across the mains was called an outlet as a fact. It is now given as
  our reading.

Open: only the last digit of C23 is legible. The sheet draws each end of the reverb unit as
one square, and we read each as two contacts.

### 5D8 (Fender drawing F-ED, schematic and layout)

Every part value, connection and tube pin matched. Fixed:

- The simulation held the output plates at the supply's 390 V. Fender prints 380 V there.
- A junction in the phase inverter was missing its dot.

Open: Fender prints no speaker impedance for the main speakers, no pot tapers and no
transformer numbers.

### AA763 Deluxe (Fender drawing I-FC, schematic and layout)

Every part value, connection and tube pin matched. Fixed:

- The simulation had one 410 V supply point where Fender prints two: 420 V at the output
  transformer and 410 V past the choke.
- The notes said both pages wire the Bass control the same way. Only the layout shows which
  lugs are used.

Open: Fender's own preamp voltages do not agree with each other. Our simulated figures are
within 20 % of most of them.

### AA763 Tremolux (Fender drawing I-FC, schematic and layout)

Every part value, connection and tube pin matched. Fixed:

- The Vibrato channel's cathode voltage was entered as 1.6 V for the schematic. Both pages
  print 1.5 V.
- The entry was called `aa763-trem`. It is now `aa763-tremolux`.

Open: the layout prints 210 V at one plate where the schematic prints 200 V. The mains
capacitor is .047 on the schematic and .05 on the layout.

### 6G9-B (Fender drawing C-FB, schematic and layout)

Every part value, connection and tube pin matched. Fixed:

- One voltage in the phase inverter was entered as 17.5 V and tied to the wrong point. It is
  17.3 V, as far as the scan lets us read it.

Open: the feedback resistor is 100K on the schematic and 56K on the layout. We use 100K and
state both. The printed 19 V and 17.3 V in the phase inverter do not fit Fender's own plate
voltages.

### 6G6 (Fender drawing B-FA, schematic and layout)

Every part value, connection and tube pin matched. Fixed:

- The notes said Fender draws the bias diode backwards. Fender's two pages match our sheet.
- The notes placed the filter capacitors where the layout does not show them.

Open: both pages feed the Bass channel's second tube from the 375 V point. Fender's printed
voltages fit only if it runs from the 250 V point, as on the 6G6-A and 6G6-B. We draw it as
printed and say so on the sheet.

### 5E5 (Fender drawing, schematic and layout)

Every part value, connection, tube pin and printed voltage matched. Fixed:

- The ground switch was drawn resting on the wrong mains lead.

Open: Fender prints no voltage at the output plates and no pot tapers. The layout draws a
shorting contact on the speaker jack and the schematic does not.

### 6G9 (Fender drawing D-FA, schematic and layout)

Every part value, connection, tube pin and printed voltage matched. Fixed:

- The Speed and Intensity pots were drawn with their end lugs exchanged, so both would have
  worked backwards.
- The layout page was described as a 6L6GC conversion. It is a 6BQ5 layout.
- A wire was drawn across a resistor.

Open: the fuse is 3 A on the schematic and 2 A on the layout. Neither page prints a taper for
the Treble pots or a voltage for the inverter's supply.

### 5D5 (Fender drawing I-ED, schematic and layout)

Every part value, connection, tube pin and printed voltage matched. Fixed:

- The parts list had the two output tubes in each other's sockets, on each other's
  transformer leads. Built that way, the feedback would have had the wrong sense.

Open: which input jack goes to which half of each 12AY7 is a probable reading, because each
pair of wires shares an eyelet. Fender prints no voltage at the output plates.

### 6G9-A (Fender drawing H-FA, schematic and layout)

Every part value, connection, tube pin and printed voltage matched. The fixes were to text:
the schematic and layout pages were named the wrong way round, and one layout voltage was
called doubtful although it is clear.

Open: the tremolo tube's second plate prints 364 V on the schematic and 365 V on the layout.
This page follows the schematic.

### 6G11 (Fender drawing I-FA, schematic and layout)

Every part value, connection and tube pin matched. Fixed:

- The page said both drawings print 364 V at the tremolo tube's second plate. The layout
  prints 365 V. This page follows the schematic.

Open: the .003 capacitor on the Normal channel is poorly formed on both pages, and neither
page draws the ground side of the pedal jack.

### 6G13-A (Fender drawing K-FJ, schematic and layout)

Every connection and tube pin matched. Fixed:

- One supply was entered as 447 V. Both pages print 448 V.
- Two vibrato voltages were misread in the notes: 170 V and 175 V, not 190 V and 195 V.

Open: the first digit of the resistor between the vibrato tube and the Intensity control is
filled with ink. It looks like 8.2 MΩ on the schematic and 2.2 MΩ on the layout; the page
draws 2.2 MΩ and says so. The vibrato tube is not simulated, so its supply simulates 12 %
above the printed 350 V.

### GA-5 Skylark (Gibson "GA-5" schematic; one drawing, two scans)

Every connection and part value matched. Fixed:

- The output tube's plate was simulated at the supply's 380 V. The drawing prints 375 V there.
- The drawing prints no tube pin numbers. The page now says that the pins are the standard ones
  and that the choice of 12AX7 half is ours.

### S6424 (Supro "Model S6424" schematic; one drawing)

Every connection matched. Fixed:

- The tremolo oscillator's cathode was given as 1.6 V. The drawing prints .6 V.
- The two high-voltage leads to the rectifier were labelled the wrong way round.
- The output plates were simulated at the 352 V supply. The drawing prints 350 V there.
- The history page treated the 1624T and the S6424 as one model. The drawing does not mention
  the 1624T, so they have separate rows.

### J-12 Jet (Ampeg "Model No. J-12", July 1961; one drawing)

Every connection, value and tube pin matched. Only wording changed. The drawing prints the
feedback resistor as a range, 6–10 kΩ, and the page shows it that way. The Blue Book lists
6SN7 preamp tubes; this drawing prints 6SL7.

### S6400 (Valco "Model 6400" schematic; one drawing)

Every connection and value matched. Only wording changed. The drawing prints no voltages, so
the simulated figures rest on a supply voltage borrowed from a related amp, and the page says
so. The drawing is titled only "Valco Model 6400"; the link to the Supro S6400 is ours.

### AC30/6 Top Boost (JMI OS/065 and OS/010; schematics only)

Checked against later Vox Sound sheets as well. Fixed:

- The vibrato and tremolo channel was left out as untraceable. OS/065 shows all of it, so it is
  now drawn and simulated. Its simulated voltages fall within 14 % of the printed ones.
- The few vibrato parts already drawn were joined to the wrong points, and Speed was listed as a
  potentiometer. It is a three-way switch.
- The output transformer's centre tap was on the wrong side of the choke. It joins the rectifier
  and first filter capacitor.
- One output-grid resistor was read as 280 kΩ. It is 220 kΩ, and two resistor names were swapped.

Open: JMI's own sheet does not say plainly which end of the volume control the added 100 pF
goes to. This page draws it from the input end to the wiper, as OS/013 does, and says that the
sheets differ. OS/065 prints no voltage at the first filter capacitor.

### AC30/6 Normal (JMI OS/065; schematic only)

The page was already live. The same reading of OS/065 was compared with its schematic, parts
list, netlist, voltages and text. Fixed:

- The vibrato and tremolo channel was described as unreadable on the scan and left out. It can
  be traced in full, so it is now drawn and simulated, except for the oscillator, which has no
  steady voltages. The simulated voltages fall within 14 % of the printed ones.
- The 1M resistor at each pair of inputs was on jack 2. It is on jack 1, and jack 2's contact
  rests on jack 1's tip. Our correction of 2026-12-09 had this wrong.
- One output-grid resistor was given as 280 kΩ. It is 220 kΩ, and two resistor names were swapped.
- The output transformer's centre tap was on the wrong side of the choke.
- Two entries from the drawing's list of changes were misread: R6 had been 100 kΩ, not 100 Ω,
  and the 1 MΩ entry is R69, not R64.

Open: OS/065 prints no voltage at the first filter capacitor, so the simulation holds the output
anodes at the 320 V line. C31's value is lost on OS/065 and comes from the later OS/013. C41 and
R69 are likely readings. The board drawing leaves out the vibrato parts and the jacks' switching
contacts, and says so.

### Later correction, 2026-12-25: Speed control

The AA763 Deluxe comparison above missed a fault. The tremolo Speed control's wiper was joined to the
wrong end lug. Fender's layout page joins the wiper and the counter-clockwise lug to the 100 kΩ
resistor. The sheet now follows it. Only this control was compared again on 2026-12-25; the rest of
the comparison is from 2026-12-24. The 6G4, 6G5 and AB763 Super had the same fault, and the same
control was checked on their layout pages.

### Later correction, 2026-12-25: Vox Bass control

The comparison above missed that the lugs of the Bass control were numbered so that clockwise gave
less bass. The factory drawings print no direction. We calculated the response: at 50 Hz, bass is
about 19 dB stronger with the wiper at the earthed end, so that end is now clockwise. The connections
are the same as before. This applies to the AC30/6 Top Boost. Only this control was looked at again.

### Later correction, 2026-12-25: DR504 Presence control

The DR504 comparison above missed that the Presence control's lugs were numbered so that clockwise gave
less presence. The 0.1 µF end is now clockwise. The pages print no direction, so this is our reading, and
the connections are the same as before. Only this control was looked at again.

## Later correction, 2026-12-27: 5E8-A Bass and AC30 Cut

The comparison above missed two controls whose ends were numbered backwards on our schematics. The connections
were right. On the 5E8-A, the layout page grounds the counter-clockwise lug of Bass and puts the 0.005 µF
capacitor on the clockwise one. On both AC30/6 pages, Cut gave less cut when turned clockwise, although the page
said the opposite; OS/065 marks no direction, so clockwise for more cut is our reading. The AC30/6 board drawing
was already right. The other controls on these three pages were looked at again and stay as they were.
