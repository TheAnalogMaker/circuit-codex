# 5C8 — Wide-panel Tweed Twin-style

The 5C8 is the original wide-panel Fender Twin-Amp — an all-octal seven-tube
amplifier pairing **three 6SC7** twin triodes, **one 6J5** medium-µ single
triode, **two 6L6 / 5881** beam power tubes on a shared cathode resistor, and a
**5U4G** full-wave rectifier. Unlike the later nine-pin 5D8 Twin-Amp that
replaced it, the 5C8 biases both input channels by grid leak across 5 MΩ
resistors with grounded cathodes, drives a plate-fed two-knob passive Treble
and Bass network directly from the 6J5 without a cathode follower, lacks a
presence control, and feeds the 1 MΩ negative-feedback resistor straight to the
upper output tube's control grid rather than to a phase-inverter cathode.

Neither page of the factory 5C8 drawing prints a date, drawing code, cabinet
style or wattage. The 1952–1954 production span, nominal 25 W output rating
and 2 × 12-inch speaker format come from the secondary references in
`meta.yaml`.

## Circuit walkthrough

**Input channels (V1, V2 — 6SC7).** Both channels — labelled `"INSTRUMENT"` and
`"MICROPHONE"` on page 1 — are identical up to the volume controls. Each pair
of shorting input jacks (`J1`/`J2` on Instrument, `J3`/`J4` on Microphone)
grounds its tip when unplugged and feeds **0.1 µF · 200 V** coupling capacitors
(`C1`–`C4`) into the two grids (pins 3 and 4) of a dedicated **6SC7** twin
triode. Each grid returns to ground through a **5 MΩ** grid-leak resistor
(`RG1`–`RG4`), while the 6SC7's common cathode (pin 6) ties directly to chassis
ground: bias relies on grid-leak contact potential (printed `−0.7 V` on all
four grids on page 2). Inside each channel, both plates (pins 2 and 5) are
strapped directly together and share a single **250 kΩ** plate load (`RL1`,
`RL2`) off `B+3`. Each tied plate pair couples through **0.05 µF · 600 V**
(`C5`, `C6`) to the clockwise lug of a **1 MΩ** Volume control (`VR1`, `VR2`;
counter-clockwise lug grounded). Only the Instrument volume control (`VR1`)
carries a **100 pF** bright capacitor (`CB1`, lettered `".0001"`) bridged from
its clockwise lug to its wiper. The two volume wipers sum through **75 kΩ**
mixing resistors (`RM1`, `RM2`) onto the grid of `V3`.

**Mixer and tone driver (V3 — 6J5).** `V3` is a single **6J5** medium-µ triode
(RETMA `6Q` octal base: plate pin 3, grid pin 5, cathode pin 8) with a
**100 kΩ** plate load (`RL3`) off `B+3` and a **1.5 kΩ** cathode resistor
(`RK1`, lettered `"1500"`) bypassed by **250 µF · 6 V** (`CK1`). Its grid takes
its DC ground return through the two 75 kΩ mixing resistors and the two 1 MΩ
volume tracks.

**Plate-driven two-knob tone network.** Two parallel branches leave `V3`'s
plate and recombine at `V4A`'s grid (pin 4):

- **Treble branch:** **250 pF** (`C7`, lettered `".00025"`) feeds the clockwise
  lug of the **1 MΩ** Treble pot (`VR3`, `"TREB. CONT. 1 MEG."` on page 2); its
  counter-clockwise lug bleeds to ground through **0.005 µF · 600 V** (`C8`),
  and its wiper goes straight to `V4A`'s grid.
- **Bass branch:** **0.05 µF · 600 V** (`C9`) feeds a **1 MΩ** shunt resistor
  to ground (`RT1`) followed by two series **250 kΩ** resistors (`RT2`, `RT3`)
  into `V4A`'s grid. From the junction between `RT2` and `RT3`, a **47 kΩ**
  resistor (`RT4`) drops into a parallel pair to ground: **0.005 µF · 600 V**
  (`C10`) and the **2 MΩ** Bass pot (`VR4`, `"BASS CONT. 2 MEG."` on page 2)
  wired as a two-terminal rheostat (wiper to `RT4`/`C10`, counter-clockwise lug
  grounded, clockwise lug open). Turning Bass counter-clockwise shorts `C10` to
  ground so `RT4` loads all frequencies equally; turning it clockwise opens the
  shunt across `C10` so highs bleed through `RT4` + `C10` while lows pass.

**Paraphase phase inverter and negative feedback (V4 — 6SC7).** `V4` is a third
**6SC7** with its two triodes sharing **2.5 kΩ** (`RK2`, lettered `"2500"`)
bypassed by **25 µF · 25 V** (`CK2`) on common cathode pin 6, and matching
**250 kΩ** plate loads (`RL4`, `RL5`) off `B+3`. Both plates couple through
**0.05 µF · 600 V** (`C11`, `C12`) to the output grids. At `V5`'s control grid,
a **250 kΩ** (`RGL1`) / **6.8 kΩ** (`RPP`, lettered `"6800"`) voltage divider
to ground taps off about 1/38 of the upper drive signal to feed `V4B`'s grid
(pin 3), producing the inverted phase for `V6` (whose grid leak is a plain
**250 kΩ**, `RGL2`). A **1 MΩ** negative-feedback resistor (`RNF`) returns from
the output-transformer secondary hot lead straight to `V5`'s grid, mixing
feedback into both `V5` and the paraphase tap. Neither page names this resistor
or marks the transformer's winding direction, so calling it negative feedback is
our reading.

**Output stage and speakers (V5, V6 — 6L6 / 5881).** Both pages letter the
output sockets `"6L6 / 5881"` (bound to the 5881 model here). Both cathodes
(pin 8) tie together through **250 Ω · 10 W** (`RK3`) bypassed by **25 µF ·
25 V** (`CK3`). Both screen grids (pin 4) run off `B+2` (`+300 V`), and both
plates (pin 3) feed the output transformer (`T2`) primary (`B+1` on the centre
tap). The grounded-cold secondary drives a shorting main speaker jack (`J5`,
grounding the secondary when unplugged, shown with two parallel internal
speakers plugged in on page 1) in parallel with a non-shorting extension jack
(`J6`, `"EXTENSION SPEAKER"` on page 1).

**Power supply (V7 — 5U4G).** AC mains enters through a **2 A** fuse (`F1`) on
one leg — with a fixed **0.05 µF · 600 V** line capacitor (`C17`) from the
transformer side of the fuse to chassis ground and no ground switch — and an
SPST `"AC SWITCH"` (`SW1`) on the other. The power transformer (`T1`) supplies
a centre-tapped high-voltage secondary whose centre tap reaches ground through
the SPST standby switch (`SW2`), a 5 V filament winding to the **5U4G**
rectifier (`V7`, pins 2 and 8; plates on pins 4 and 6), and a 6.3 V heater
winding with one side grounded and the hot bus feeding pin 7 of `V1` to `V6` plus
the `"PILOT LITE"` (`PL1`) on page 2. Rectified DC enters two parallel **16 µF
· 450 V** reservoir capacitors (`C13`, `C14` — `B+1`, `+380 V`), then drops
through two **10 kΩ** resistors (`RD1`, `RD2`) into `B+2` (`C15`, 16 µF · 450 V,
`+300 V`) and `B+3` (`C16`, 16 µF · 450 V, `+270 V`). The output screens and the
whole preamp draw their current through the first 10 kΩ dropper (`RD1`), so `B+2`
is printed 80 V below `B+1` even at idle. That is 8 mA and 0.64 W in `RD1`; the
simulation gives 9.3 mA and 0.86 W.

## Comparison of pages 1 and 2

Both pages of the factory 5C8 PDF agree on the tube complement, every component
value and every electrical connection. Every difference is what each page
chooses to show:

- **Printed DC voltages:** page 2 (layout) prints the full DC voltage chart
  under Fender's ±20 % electronic-voltmeter notice; page 1 (schematic) prints
  no voltages.
- **Pilot lamp:** page 2 draws `"PILOT LITE"` off the hot 6.3 V heater bus at
  `V6` pin 7; page 1 omits it.
- **Channel and speaker labels:** page 1 prints `"INSTRUMENT"`, `"MICROPHONE"`,
  `"EXTENSION SPEAKER"` and draws two internal speakers in parallel plugged
  into the shorting main jack; page 2 labels both volume pots `"VOL. CONT.
  1 MEG."` (distinguished by the `".0001"` bright cap on the Instrument pot)
  and both speaker jacks `"SPKR. JACK"` (showing the shorting contact on the
  left jack) without drawing the speakers.
- **Tone pot labels and rotation:** page 1 prints only `"1 MEG."` and
  `"2 MEG."`; page 2 names them `"TREB. CONT. 1 MEG."` and `"BASS CONT.
  2 MEG."` and establishes the clockwise lug orientation on all four pots.
- **Heaters, pins and wire colours:** page 2 shows all octal pin numbers,
  metal-shell grounding (pin 1 tied with heater pin 8 on all three 6SC7s and
  with heater pin 2 on the 6J5; pins 1 and 2 grounded on both 6L6/5881s; pin 7 hot on
  all six amplifier tubes) and transformer lead colours (PT black primary, red
  HV plates, red-yellow CT, yellow 5 V, green 6.3 V; OT red CT, yellow `V5`
  plate, blue `V6` plate) and the mains cord (white to the fuse, black to the AC
  switch). Page 1 draws only `"TO ALL 6.3 VOLT FILAMENTS"`.

## What neither page prints

- Production date, drawing code and output power rating (25 W and 1952–1954 are
  from secondary sources).
- Power- and output-transformer part numbers, winding voltages, winding DC
  resistances and primary impedance.
- Internal speaker diameters and impedance (2 × 12-inch is from secondary
  sources).
- Potentiometer tapers, resistor or non-polar capacitor construction types,
  voltage ratings on `CB1` (100 pF) and `C7` (250 pF), and resistor wattages
  other than `RK3` (250 Ω · 10 W).
- Sleeves on the input jacks and extension speaker jack (grounded on our sheet
  by convention).
- Which mains wire is live. Our `AC_N` and `AC_L` labels follow the cord colours
  on page 2, white and black.

## Operating point

With `B+1` held at page 2's printed **+380 V** reservoir voltage and OT primary
DC resistance omitted, every non-disputed cathode-biased stage and supply rail
falls within **9.5 %** of page 2's printed figures (well inside Fender's ±20 %
notice):

| Node | Description | Printed | Simulated | Difference |
|---|---|---:|---:|---:|
| `BP1` (`B+1`) | Reservoir & OT CT (2 × 16 µF · 450 V, driven) | +380 V | +380.0 V | driven |
| `V5`/`V6` plates | Output plates (pin 3; OT primary DCR omitted) | +370 V | +380.0 V | `output_plate_chart` |
| `BP2` (`B+2`) | Output screens rail (after `RD1`, 10 kΩ) | +300 V | +287.2 V | −4.3 % |
| `BP3` (`B+3`) | Preamp & PI rail (after `RD2`, 10 kΩ) | +270 V | +246.8 V | −8.6 % |
| `P1`, `P2` | `V1`/`V2` 6SC7 tied plates (grid-leak bias) | +65 V | +43.5 V | `chart: null` (model limit) |
| `P3` | `V3` 6J5 plate (100 kΩ load) | +160 V | +80.6 V | **disputed** (see below) |
| `K3` | `V3` 6J5 cathode (1.5 kΩ) | +2.7 V | +2.49 V | −7.7 % |
| `P4A`, `P4B` | `V4` 6SC7 PI plates (250 kΩ each) | +160 V | +151.7 V | −5.2 % |
| `K4` | `V4` 6SC7 PI shared cathode (2.5 kΩ) | +2.1 V | +1.90 V | −9.5 % |
| `K56` | `V5`/`V6` shared cathode (250 Ω · 10 W) | +24 V | +22.0 V | −8.5 % |

Two limitations and one factory-chart discrepancy deserve explicit notes:

1. **Grid-leak input stages (`V1`, `V2`):** Page 2 prints `−0.7 V` on all four
   6SC7 input grids and `+65 V` on each tied plate pair. Because
   `models/6sc7.inc` does not model grid current or contact-potential bias, all
   four grids sit at `0 V` in the simulation. The tubes then conduct harder than
   they should, and `P1`/`P2` settle at `43.5 V`. Holding the grids at the printed
   `−0.7 V` instead gives about `81 V`, too high by a similar amount. The printed
   `+65 V` lies between the two, so we show it here and do not test against it.
2. **Disputed `V3` (`6J5`) plate voltage (`P3`):** Page 2 prints `+160 V` on
   `V3`'s plate alongside `+2.7 V` on its cathode across 1.5 kΩ off `+270 V`
   through 100 kΩ. The same current flows through both resistors, so
   `+2.7 V / 1.5 kΩ = 1.80 mA` drops `180 V` across `100 kΩ` and puts the plate
   near `+90 V`. The simulation agrees (`80.6 V` at `1.66 mA`, `K3 = 2.49 V`).
   In the other direction, `+160 V` on the plate allows only `1.10 mA` and a
   `+1.65 V` cathode. RCA's `6J5` plate chart (`92CM-4771R1`) shows about 14 mA
   at that point. The ±20 % notice alone could just cover the gap between the two
   resistors, but not the gap to the tube's curves. The figure on page 2 is clear
   and the drawing does not explain it, so `P3` is recorded as printed and marked
   **disputed**.
3. **Output stage dissipation:** At `K56 = 22.0 V` across 250 Ω, total cathode
   current is `87.8 mA` (~`41.3 mA` plate and `2.6 mA` screen per bottle). At
   the printed `+370 V` plate (`Vak = 348 V`), each `5881` dissipates about
   **14.4 W** — comfortably inside the Tung-Sol 5881's 23 W design-centre plate
   limit (63 %).
