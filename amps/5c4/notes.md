# 5C4 — Wide-panel Tweed Super-style

The 5C4 sits in Fender's wide-panel tweed Super line (1953–1954), pairing four input jacks, two paralleled preamp tubes, a single-knob tone control, and a grounded-bottom paraphase phase inverter with a cathode-biased pair of 6L6G output tubes and a 5U4G rectifier. Two parallel 10-inch speakers sit on the secondary of output transformer 1848, fed by a power transformer stamped 6516.

## Tube revision printed on the sheet

Both pages of the archived CBS-era reprint draw the three preamp sockets as octal **6SC7** dual triodes and annotate a running production change right on the sheet:

- Page 1 (layout): *"NOTE - EARLY MODELS HAVE ONLY ONE SPEAKER JACK. - LATER MODELS HAVE 1 MEG. FEEDBACK RESISTOR FROM VOICE COIL TO GRID OF 2ND 6L6G. - LATEST MODELS USE 12 VOLT GLASS MINIATURES IN PLACE OF 6SC7s (SAME CIRCUIT) SEE PARENTHESES AT BOTTOM"*
- Page 2 (schematic): *"NOTE - LATEST MODELS USE 12 VOLT GLASS MINIATURES IN PLACE OF 6SC7s, (SEE PARENTHESES)"*

The parenthetical substitutions are `(12AY7)` for V1, `(12AY7)` for V2, and `(12AX7)` for V3. This page models that later miniature complement (`12AY7`, `12AY7`, `12AX7`, `6L6G`, `6L6G`, `5U4G`) using the site's existing clean-room models (`12ay7.inc`, `12ax7.inc`, and `5881.inc` standing in for the 6L6G pair). The original octal complement is `6SC7`, `6SC7`, `6SC7`, `6L6G`, `6L6G`, `5U4G`.

One detail is worth noting about the phrase "12 VOLT GLASS MINIATURES": page 2 still labels the filament winding *"TO ALL 6.3 VOLT FILAMENTS"*. The "12" refers to the 12AY7/12AX7 series designation, not a 12.6 V heater supply. Those tubes are dual-heater miniatures that run on 6.3 V when pins 4 and 5 are strapped together and pin 9 is used as the other leg (parallel heater wiring), whereas the original octal 6SC7 sockets put 6.3 V across pins 7 and 8 with pin 1 (shell) and pin 8 grounded.

## Source provenance and printed notes

The archived two-page PDF is a CBS-era reprint: page 2 carries the footer *"FENDER MUSICAL INSTRUMENTS / A DIVISION OF COLUMBIA RECORDS DISTRIBUTION CORP. / SANTA ANA, CALIFORNIA U.S.A."*, placing that printed sheet after 1965 even though the 5C4 circuit itself dates to 1953–1954. Neither page carries a drawing code.

Page 1 carries Fender's boilerplate notice (*"VOLTAGES READ TO GROUND WITH ELECTRONIC VOLTMETER. VALUES SHOWN + OR - 20%"*), but neither page actually prints a single voltage. No part designators are printed on either page, so the resistor, capacitor, control, jack, and tube labels here are functional assignments.

## Circuit reading and discrepancies between the two pages

- **Input stage (grid-leak bias):** Each of the four input jacks couples through its own 0.1 µF · 200 V capacitor (`CIN1`–`CIN4`) to one grid of V1 or V2, each with a 5 MΩ grid leak (`RG1A`–`RG2B`) to ground. Both triode sections inside each bottle share a single plate load of 250 kΩ (`RL1`, `RL2`) and their cathodes tie directly to chassis ground with no cathode resistor or bypass capacitor. That grid-leak bias arrangement is a holdover from the octal 6SC7 era, carried unchanged into the parenthetical 12AY7 revision.
- **Volume and single-knob tone control:** On the schematic (page 2), the two 0.1 µF · 600 V couplers (`CC1`, `CC2`) feed the top (CW) lugs of two 1 MΩ Volume pots (`VR1`, `VR2`), whose wipers meet at the V3A grid along with the wiper of the 1 MΩ Tone pot (`VR3`). A 500 pF mica capacitor (`CT1`, lettered `".0005 MICA"` on page 1 and `".0005"` on page 2) feeds the CW lug of the Tone pot from the channel 1 coupler node (`CC1`/`VR1` CW), and a 0.005 µF · 600 V capacitor (`CT2`) returns the Tone pot's CCW lug to ground. On the layout sheet (page 1), the Tone pot's wiper and CW connections are drawn swapped relative to the schematic: the layout connects the Tone pot wiper to the Volume 1 CW lug and runs the 500 pF mica capacitor from the Tone pot CW lug to the Volume 1 wiper. The redrawn schematic here follows page 2.
- **Paraphase phase inverter:** V3 (`12AX7`, replacing `6SC7`) is a grounded-bottom paraphase inverter — not a self-balancing (floating) paraphase. Both halves share a 2.5 kΩ cathode resistor (`RK3`, lettered `"2500"`) bypassed by 25 µF · 25 V (`CK3`), with matched 250 kΩ plate loads (`RLA`, `RLB`) and a 100 pF stabilizing capacitor (`CPB`, lettered `".0001"`) directly across the two plates on both pages. V3A's plate couples through 0.05 µF · 600 V (`CC3`) to the upper 6L6G grid and the top of a 250 kΩ / 6.8 kΩ divider (`RGL1`, `RPP` lettered `"6800"`). Because the bottom of `RPP` returns directly to ground rather than to the lower 6L6G grid leak, V3B's grid sees only the upper grid signal divided by `6.8 / (250 + 6.8) ≈ 0.0265` (roughly 1/38). The lower 6L6G grid leak (`RGL2`, 250 kΩ) goes directly to ground.
- **Output stage and cathode resistor:** Both pages clearly read **250 Ω · 10 W** (`"250 Ω 10 W"` on page 1, `"250-10 W"` on page 2) bypassed by 25 µF · 25 V (`CKOUT`). Both 6L6G screens tie together to the B+2 node after the first 10 kΩ dropper (`RD1`), while the output transformer 1848 primary centre tap connects directly to the B+1 reservoir (two 16 µF · 450 V capacitors, `CF1A` and `CF1B`, in parallel for 32 µF total).
- **Layout-only pilot lamp and optional feedback note:** Page 1 draws a `"PILOT LITE"` across the green 6.3 V filament winding; page 2 omits it. Neither page draws the optional 1 MΩ negative-feedback resistor mentioned in the page 1 running-change note.

## DC operating-point assumptions and model limits

Because neither page prints a voltage chart, B+1 is driven at an assumed **+390 V** — the reservoir voltage printed on the earliest Super drawing in this archive that carries a chart (the 5E4-A, using a 5U4GA rectifier). It is an input assumption, not a claim about power transformer 6516 or any measured 5C4.

With B+1 at +390 V, the simulation uses the parenthetical `12AY7`/`12AX7` models and borrows the `5881` model for the `6L6G` pair:

- **Power rails:** B+2 (screens) drops across the 10 kΩ `RD1` to about +306 V (about 8.4 mA screen draw). B+3 (preamp and phase inverter) drops across the second 10 kΩ `RD2` to about +278 V.
- **Output stage:** The shared 250 Ω cathode idles near +23.6 V (~94.4 mA total cathode current, ~2.2 W in the 10 W resistor). That puts roughly 16.3 W on each plate (~86 % of the coke-bottle 6L6G's 19 W rating, though any maximum-rating comparison inherits the 5881 model caveat). Note that the screen-to-cathode voltage (~283 V) sits slightly above the original 6L6G's 270 V screen rating under the assumed +390 V rail; real wide-panel 5C4 supplies running lower would pull both plate and screen dissipation down proportionally.
- **V1 and V2 plate voltages (~27 V):** Because V1 and V2 are grid-leak biased with grounded cathodes and 5 MΩ grid leaks, and the site's clean-room `12AY7` model carries no grid-current or contact-potential bias model, the simulation pins all four input grids at exactly 0 V. At `Vg = 0 V`, the two paralleled halves pull roughly 1 mA through the 250 kΩ plate load and drop the plate to ~27 V. In a real amplifier, contact-potential grid current through 5 MΩ develops roughly −0.5 V to −1 V of negative bias on each grid, lifting the idle plate voltage substantially above the modelled value.
- **Phase inverter (V3):** Both halves idle near +181 V at the plate with +1.95 V on the shared 2.5 kΩ cathode.
