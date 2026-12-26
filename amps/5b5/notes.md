# 5B5 — TV-front Tweed Pro-style

An early TV-front tweed Pro-Amp built around octal `6SC7` preamp and
phase-inverter tubes, cathode-biased `6L6` output tubes and a `5U4` rectifier
with no filter choke. Two matched grid-leak-biased channels feed a wiper-fed
volume mixer, a single-knob tone blend and a voltage-divider paraphase phase
inverter with no negative feedback.

## What the factory sheet prints

- **Title and numbered parts legend.** The sheet carries the title `"PRO-AMP"`
  at the top and lists every circuit element in a numbered legend (`1`–`19`)
  at the bottom rather than using individual reference designators. Item `16`
  (`"Pwr. Trans. #6516"`) appears in the legend only and is not printed beside
  the power transformer symbol. Tubes (`"6SC7"`, `"6L6"`, `"5U4"`) and the four
  input jacks carry no legend numbers.
- **Octal preamp and phase inverter.** Three `6SC7` common-cathode dual triodes
  handle the two input channels (`V1`, `V2`) and the phase inverter (`V3`).
  Each input channel has two shorting jacks that ground their tips when
  unplugged, feeding separate `6SC7` grids through `0.05 µF · 600 V` coupling
  capacitors (`C1`–`C4`) and `5 MΩ` grid leaks (`RG1`–`RG4`). Each preamp
  tube ties both plates together under one `250 kΩ` load off `B+3` and grounds
  its shared cathode directly (grid-leak bias).
- **Wiper-fed volume mixer and single-knob tone blend.** Each channel's
  `0.05 µF · 600 V` coupling capacitor (`CC1`, `CC2`) drives the wiper of a
  `1 MΩ` volume control (`VR1`, `VR2`) whose grounded end is counter-clockwise
  and whose other end joins the shared mixing bus feeding `V3A`. The third
  `1 MΩ` control (`VR3`, tone) places its wiper on Channel 2's coupler node
  (`CC2` / `VR2` wiper), one end on the mixing bus through a
  `250 pF · 600 V` mica capacitor (`CT2`, legend `".00025 mfd. 600 volt mica"`),
  and the other end to ground through a `0.01 µF · 600 V` capacitor (`CT1`).
- **Control directions are our reading.** The sheet prints no control labels,
  tapers or direction of rotation. Clockwise = louder on both volume controls.
  We put the `250 pF` end of the tone control at clockwise.
- **The tone control treats the two channels differently.** Its wiper joins
  Channel 2 only. By our calculation, turning it clockwise makes Channel 2
  brighter. It makes Channel 1 duller, unless Channel 2's volume is close to
  full: Channel 2's plate circuit holds the wiper close to signal ground, so
  the `250 pF` capacitor drains treble from the mixing bus.
- **Paraphase phase inverter with no negative feedback.** `V3` (`6SC7`) biases
  both triodes on a shared `2.5 kΩ` cathode resistor bypassed by `25 µF · 25 V`
  and loads both plates with `250 kΩ` off `B+3`. A `100 pF · 1000 V` capacitor
  (`CFP`, legend `".0001 mfd. 1000 volt"`) bridges the two `V3` plates directly
  ahead of the `0.05 µF · 600 V` output couplers (`CC3`, `CC4`). A `250 kΩ` /
  `7 kΩ` voltage divider (`RPA`, `RPT`) taps `V4`'s grid drive to feed `V3B`'s
  grid; `V5` returns to ground through a `250 kΩ` leak (`RPB`). No negative
  feedback loop is drawn.
- **Cathode-biased output pair and ungrounded speaker.** The two `6L6` output
  tubes share a `250 Ω · 10 W` cathode resistor bypassed by `25 µF · 25 V`, tie
  their screens to `B+2` with no screen stoppers, and drive output transformer
  `#2587` (`T2`) from `B+1`. Both secondary leads run straight to the
  loudspeaker voice coil (`"Pro-Amp spkr."`, item `15`) with two dots drawn on
  the leads, no speaker jack and neither secondary lead grounded.
- **Four-capacitor chokeless supply.** Power transformer `#6516` (`T1`) takes
  `"110 A-C"` through a `2 A` fuse (`F1`) in one primary leg and an SPST AC
  switch (`SW1`) in the other, with a `0.01 µF · 600 V` capacitor (`CGND`) from
  the transformer side of the fuse to chassis. Its secondaries supply a
  grounded-center-tap high-voltage winding to the `5U4` plates, a
  separate winding for the `5U4` filament (from which `B+1` leaves), and a
  `"6.3 V. FILAMENTS"` winding with one end grounded. Four `20 µF · 450 V`
  capacitors filter the rails: two in parallel on `B+1` (40 µF total
  reservoir), one on `B+2` after the first `10 kΩ` dropper (`RD1`), and one on
  `B+3` after the second `10 kΩ` dropper (`RD2`).
- **Unprinted details.** The sheet prints no `"5B5"` designation, no date, no
  DC voltages, no tube pin numbers, no control names, tapers or rotation
  direction, no resistor wattages other than `10 W` on `250 Ω`, no resistor
  tolerances, no capacitor polarities, no capacitor dielectrics other than mica
  on `CT2`, no transformer secondary voltages or impedances, no pilot lamp, no
  speaker size or impedance, and no output power. Pin numbers on our schematic
  follow standard octal basings (`6SC7` 8S, `6L6G` 7AC, `5U4G` 5T), and the
  choice of which `6SC7` section is upper vs. lower is ours.
- **Dates, speaker and power.** The Mojotone TV-front Pro field guide cited in
  the sources places the TV-front Pro in 1947–1953 at 18–25 W with a single
  15-inch speaker. The 1950–1951 bracket and 20 W nominal figure on this page
  are our subdivision inside those ranges.

## How 5B5 differs from the later 5C5

The later `5C5` Pro keeps the same overall topology and power transformer
(`#6516`) but updates several details: it marks miniature `12AY7`/`12AX7`
substitutes in parentheses beside the `6SC7` bottles, swaps output transformer
`#2587` for `#1846`, lowers the four filter sections from `20 µF` to `16 µF`,
increases input and preamp couplers from `0.05 µF` to `0.1 µF`, changes the
paraphase lower leg from `7 kΩ` to `6.8 kΩ`, swaps the tone network values and
wiring (`500 pF` and `0.005 µF`, with the tone wiper on the mixing bus instead
of Channel 2's coupler node), raises the mains line capacitor from `0.01 µF` to
`0.05 µF`, and adds a shorting speaker jack (and on its layout, a parallel
extension speaker jack and pilot lamp).

## Operating-point simulation and caveats

Because the `5B5` sheet prints no DC voltages or high-tension winding voltage,
the simulation drives `B+1` at **370 V** — the reservoir voltage printed on the
later cathode-biased `5D5` Pro layout and on the `5D4` Super. Those amps also
have a `5U4G`, no choke, two `10 kΩ` droppers and a `250 Ω · 10 W` output cathode
resistor. They differ in the preamp and in a smaller `32 µF` reservoir, and
their drawings print no power-transformer number. The `5C5` does use `#6516`,
but its drawings print no voltage, and its page here assumes 390 V. A real `5B5`
may therefore run somewhat above or below 370 V. Every downstream voltage is
simulated for reference only, and none is compared against a printed reading.

At `B+1` = 370 V, the screen rail (`B+2`) settles near 291 V (about 0.6 W in
`RD1`), the preamp and inverter rail (`B+3`) near 265 V, `V3`'s plates near
163 V with its shared cathode near 2.1 V (grid bias −2.1 V), and the shared
output cathode (`K66`) near 22.3 V (roughly 89 mA total cathode current, or
about 14.6 W plate dissipation per output tube before winding resistance).

Two modeling caveats apply:

- **Grid-leak (contact-biased) preamp stages.** Both `V1` and `V2` ground their
  cathodes and return their grids through `5 MΩ` leaks. Because this site's
  `6SC7` model has no grid-current path, the simulation holds those grids at
  0 V instead of a real tube's small negative contact bias, and `P1` and `P2`
  come out near 45.7 V. A real amp should read higher. With this load, General
  Electric's `6SC7` plate curves give about 58 V at −0.5 V of bias and about
  85 V at −1 V. The sheet does not say what the bias is.
- **Output-tube model.** The sheet letters `V4` and `V5` simply `"6L6"`. This
  page lists them as `6L6G`, the glass version of that tube, and simulates them
  with the `5881` model from the same family. The original `6L6` and `6L6G` carry
  lower voltage and dissipation ratings than later `5881` and `6L6GC` tubes, so
  these figures do not show that a `6L6` is within its limits.

## Safety note

The factory sheet wires a `0.01 µF · 600 V` capacitor (`CGND`, item `19`) from
the transformer side of the `2 A` mains fuse directly to chassis, with two mains
terminals, no safety ground and no ground switch. Do not build that mains
arrangement:
it predates grounded three-wire practice.
