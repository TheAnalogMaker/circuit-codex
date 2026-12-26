# 5B3 — Wide-panel Tweed Deluxe-style

The 5B3 is the earliest wide-panel tweed Deluxe, built around two octal **6SC7**
common-cathode twin triodes, a cathode-biased **6V6GT** push-pull output pair
with no negative feedback, and a **5Y3GT** rectifier. Its input 6SC7 runs under
**grid-leak bias** (grounded cathode, 5 MΩ leaks behind 0.05 µF couplers),
driving a second 6SC7 as a 250 kΩ / 7 kΩ paraphase inverter off three 20 µF ·
450 V filters across two 10 kΩ droppers.

Both pages of Fender's undated two-page drawing — `"FENDER MODEL DELUXE AMP 5B3
SCHEMATIC"` (page 1) and `"FENDER MODEL DELUXE AMP 5B3 LAYOUT"` (page 2) — carry
no drawing code, no production date, and no output power rating. Mojotone's
Fender Field Guide places the wide-panel tweed Deluxe run in 1953–1955 at
roughly 10–14 W (1953–1954 and 12 W are recorded here).

## Circuit walkthrough

- **Inputs and grid-leak-biased front end (V1 — 6SC7):** Three input jacks feed
  two channels (neither channel is named on either sheet). Channel 1 sums two
  jacks (`J1`, `J2`) through two **50 kΩ** series resistors (`RIN1`, `RIN2`,
  lettered `"50K"` on page 1 and `"50MΩ"` on page 2) into a **0.05 µF · 600 V**
  input coupling capacitor (`CIN1`). Channel 2 sends its single jack (`J3`)
  directly into a matching **0.05 µF · 600 V** coupling capacitor (`CIN2`) with
  no 50 kΩ series resistor. Both grids return to ground through **5 MΩ**
  grid-leak resistors (`RG1`, `RG2`, lettered `"5 MEG"` / `"5 MEG Ω"`), while
  the 6SC7's shared cathode (pin 6) connects straight to chassis ground. Contact
  potential across the 5 MΩ leaks biases both grids slightly negative (page 2
  prints `"-.9 VOLTS"` on each grid). Both halves use **250 kΩ** plate loads
  (`RL1`, `RL2`) fed from `B+3`, with `+92 VOLTS` printed at each plate on
  page 2. The first figure of both is partly filled in on the scan: 92 is the
  probable reading, and 82 is possible.
- **Interactive volume pair and tone blend:** Each V1 plate couples through
  **0.05 µF · 600 V** (`CC1`, `CC2`) onto the **wiper** of a **1 MΩ** volume
  potentiometer (`VR1`, `VR2`). Page 2 shows the wiring side of the chassis (its
  socket pins run clockwise, as they do from below), so it settles the lug
  order. On both volume pots it grounds the counter-clockwise lug and ties the
  clockwise lug to the shared mixing bus feeding `V2A`'s grid — the reverse-wired mixer that keeps turning one channel
  down from shorting out the other. The **1 MΩ** tone potentiometer (`VR3`,
  ganged with the mains power switch on page 2, `"1 MEG SWITCH"`) puts its
  wiper on that same mixing bus, its clockwise lug through **500 pF** (`CT1`,
  lettered `".0005"` / `".0005 MFD"`) to Channel 1's `CC1`/`VR1` wiper node,
  and its counter-clockwise lug through **0.01 µF · 600 V** (`CT2`, lettered
  `".01"` on page 1 and `".01 MFD 600 VOLTS"` on page 2) to ground. On page 2
  the wires to an outer lug of `VR2` and of `VR3` brush across the middle lug;
  page 1 shows that they do not join it. Turning
  Tone clockwise from the power-switch-off end moves smoothly from treble cut
  (0.01 µF shunt) to treble bypass around `VR1` (500 pF from Channel 1).
- **Driver and paraphase phase inverter (V2 — 6SC7):** Both pages agree on
  every V2 signal pin. The mixing bus drives `V2A`'s grid (pin 4), and both
  triodes share common cathode pin 6 biased by **2.5 kΩ** (`RK2`, `"2500"` /
  `"2500Ω"`) bypassed with **25 µF · 25 V** (`CK2`, `"25-25"` / `"25 MFD 25
  VOLTS"`, `+2.1 VOLTS` printed). Both halves use **250 kΩ** plate loads
  (`RL3` on pin 5, `RL4` on pin 2) off `B+3` (`+150 VOLTS` printed on both
  plates). Page 2 adds a **100 pF · 1000 V** suppression capacitor (`CB1`,
  `".0001 MFD 1000 VOLTS"`) strapped directly across V2 socket pins 2 and 5. Its
  lettering is tiny, so both figures are probable readings.
  `V2A` couples through **0.05 µF · 600 V** (`CC3`) to the upper 6V6GT grid
  (`V3`, pin 5) and to the top of a **250 kΩ / 7 kΩ** divider (`RPA`, `RPT`,
  `"7000"` / `"7000Ω"`) to ground; the divider junction feeds `V2B`'s grid
  (pin 3). `V2B` couples through **0.05 µF · 600 V** (`CC4`) to the lower 6V6GT
  grid (`V4`, pin 5) with a **250 kΩ** grid leak (`RPB`) to ground.
- **Output stage (V3, V4 — 6V6GT ×2):** Push-pull cathode-biased pair sharing
  **250 Ω · 5 W** (`RK66`, `"250Ω 5W"` on page 1) bypassed by **25 µF · 25 V**
  (`CK3`, `+18 VOLTS` printed on page 2), with screens (pin 4) tied directly to
  `B+2` and plates (pin 3) feeding the push-pull output transformer (`T2`) from
  `B+1`. Both 250 kΩ output grid leaks sit well inside the 6V6GT's 0.5 MΩ
  cathode-bias grid-No. 1 limit. There is no negative feedback loop. Page 1
  hard-wires the loudspeaker straight across the output transformer secondary
  with one secondary lead and one speaker lead grounded and no speaker jack.
- **Power supply (V5 — 5Y3GT):** Mains enters through an SPST power switch
  (`SW1`, mounted on the back of `VR3` on page 2) in one primary lead and a
  **2 A** fuse (`F1`) in the other, plus a fixed line-to-chassis capacitor
  (`CGND`; do not build this capacitor as drawn under modern three-wire
  grounded wiring). Page 2 specifies the power transformer (`T1`) as **700 V
  c.t., 80 mA** (`"80 MILLS / SECONDARY VOLTAGE 700CT"`; a wire crosses the top of the 8, so
  80 is a probable reading), with a grounded HT
  centre tap feeding `V5` plates (pins 4 and 6), a 5 V filament winding on pins
  2 and 8 (`B+1` leaves pin 8), and a 6.3 V heater winding with one green leg
  grounded and the other feeding the pilot lamp (`PL1`, `"LITE"`, page 2 only)
  and all 6.3 V tube heaters in parallel. Three **20 µF · 450 V** filter
  capacitors (`CF1`–`CF3`, `"20-450"` / `"20 MFD 450 VOLTS"`) and two **10 kΩ**
  droppers (`RD1`, `RD2`) supply `B+1` (`+350 V`), `B+2` (`+280 V`), and `B+3`
  (`+250 V`).

## Differences between page 1 (schematic) and page 2 (layout)

Both pages come from the same two-page Fender 5B3 document and agree on all
signal-path component values and the power-supply filter ladder. They differ in
the following specific details:

1. **Printed DC voltages:** Page 1 prints no voltages at all. Page 2 prints
   eleven voltages beside the board eyelets (`+350 V`, `+280 V`, `+250 V`,
   `+18 V`, `+150 V` ×2, `+2.1 V`, `+92 V` ×2, `−0.9 V` ×2), with no tolerance
   notice. Our operating-point comparison uses page 2's eyelet figures.
2. **Mains line capacitor (`CGND`) value and placement:** Page 1 draws
   **0.05 µF · 600 V** (`".05-600"`) on the **transformer side** of the 2 A
   fuse. Page 2 instead draws **0.01 µF · 600 V** (`".01 MFD 600 VOLTS"`) on
   the **power-cord side** of the fuse holder. Our schematic follows page 1.
3. **V2 plate-to-plate suppression capacitor (`CB1`):** Page 2 draws a
   **100 pF · 1000 V** capacitor (`".0001 MFD 1000 VOLTS"`) strapped directly
   across V2's socket between pins 2 and 5. Page 1 omits it. Our schematic and
   parts list include `CB1` from page 2.
4. **Pilot lamp (`PL1`):** Page 2 draws `"LITE"` with a single terminal,
   where the green 6.3 V transformer lead meets the wire on to the tube heaters.
   Its chassis return is our reading. Page 1
   omits the pilot lamp. Our schematic includes `PL1` from page 2.
5. **V1 (`6SC7`) triode-half pin assignment:** Page 1 explicitly numbers the
   dual-input channel (2 × 50 kΩ and the 500 pF tone feed) on V1 pins **4**
   (grid) and **5** (plate), and the single-input channel on pins **3** (grid)
   and **2** (plate). Page 2 swaps those two electrically identical halves on
   V1's socket (dual-input channel on pins 3/2; single-input channel on pins
   4/5). Our schematic follows page 1's printed pin numbers. Both pages agree
   on V2's pin assignment (`V2A` driver on 4/5, `V2B` inverter on 3/2).
6. **Output transformer, speaker, and 6V6 plate leads:** Page 1 draws the
   push-pull output transformer (`T2`), the `6V6GT` pin 3 plate connections,
   the `B+1` centre tap, and the hard-wired speaker on the grounded secondary.
   Page 2 omits the output transformer, speaker, and all `6V6` pin 3 wires.
   Our schematic follows page 1.
7. **Input-jack switch contacts:** Page 1 draws tip-to-ground shorting contacts
   on all three input jacks (`J1`–`J3`). Page 2 draws simple tip contacts
   without switch contacts. Our schematic follows page 1.
8. **Component ratings and transformer details printed on one page only:**
   Page 1 alone prints `5W` on `RK66` (`"250Ω 5W"`). Page 2 alone prints
   `600 VOLTS` on `CT2`, `"POWER TRANSFORMER / 80 MILLS / SECONDARY VOLTAGE
   700CT"`, transformer lead colours, and the tone-pot mounting of `SW1`
   (`"1 MEG SWITCH"`).
9. **6V6 heater return on page 2:** Both `6SC7` sockets on page 2 ground pin 1
   (shell) and draw a short jumper to pin 8 (heater return), while both `6V6`
   sockets ground pin 1 and show no clear jumper to pin 2 (the 6V6 heater
   return). The 6V6 heaters need that ground, so a builder must add it.
10. **Resistor kΩ notation:** Page 1 writes modern `K` (`"50K"`, `"250K"`,
    `"10K"`), whereas page 2 uses vintage Roman `M` (`"50MΩ"`, `"250MΩ"`,
    `"10MΩ"`).

## Simulated operating points vs. page 2 eyelet voltages

Driving `B+1` at page 2's printed **350 V** reservoir eyelet voltage (no figure
is printed at the 6V6GT plates, and output-transformer primary DC resistance is
omitted), ngspice reproduces every non-grid-leak eyelet voltage on page 2
within 0.4–7.9%:

- **`B+2` (6V6GT screens):** **273.5 V** simulated vs. **+280 V** printed
  (−2.3%), inside the 6V6GT's 285 V design-centre screen ceiling.
- **`B+3` (V1 and V2 rail):** **250.9 V** simulated vs. **+250 V** printed
  (+0.4%).
- **Shared 6V6GT cathode (`K66`, 250 Ω · 5 W):** **17.1 V** simulated vs.
  **+18 V** printed (−5.1%), giving **68.4 mA** total cathode current
  (**34.2 mA** per tube: ~31.6 mA plate and ~2.6 mA screen). Neglecting
  output-transformer primary resistance, quiescent plate voltage is 332.9 V
  cathode-to-plate (above the 6V6GT's 315 V design-centre plate ceiling, typical
  of tweed Deluxes) and idle plate dissipation is **~10.5 W** per tube (88% of
  the 12 W design-centre limit).
- **`V2A` and `V2B` plates (`P2A`, `P2B`):** **154.2 V** simulated vs.
  **+150 V** printed (+2.8%; 0.39 mA per triode across 250 kΩ).
- **Shared V2 cathode (`K2`, pin 6, 2.5 kΩ):** **1.93 V** simulated vs.
  **+2.1 V** printed (−7.9%; 0.77 mA combined).
- **Grid-leak-biased V1 (`P1A`/`P1B` and `G1A`/`G1B`):** Page 2 prints
  **+92 V** (82 is possible) on each V1 plate and **−0.9 V** on each V1 grid. Because the clean-room
  6SC7 SPICE model includes no grid-current / contact-potential bias path,
  `G1A` and `G1B` sit at **0.0 V** in simulation, which draws extra plate
  current through `RL1` and `RL2` and pulls simulated `P1A` and `P1B` down to
  **65.0 V**. Those four nodes are reported for reference rather than
  tolerance-checked.

No board layout diagram is drawn on this page yet, and neither factory sheet
prints transformer part numbers, output-transformer impedances, resistor
wattages (beyond `RK66`'s 5 W), potentiometer tapers, or speaker size and
impedance.
