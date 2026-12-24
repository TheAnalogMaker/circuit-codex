# 5D5 — Wide-panel Tweed Pro-style

The wide-panel tweed Pro-Amp, drawn on Fender sheet `I-ED`. It runs two full
12AY7 bottles up front — one bottle per channel, with plates and cathodes
strapped in parallel and separate grids fed by switched input jacks — into a
shared tone blend, a 12AX7 driver and self-balancing paraphase inverter, and a
cathode-biased pair of 6L6G output tubes with a light 1 MΩ negative-feedback
loop back to the upper output grid. Mojotone's Fender Field Guide places
production in 1953–1955 with an 18–25 W output range and a single 15 in
speaker; the factory sheets themselves print no dates, wattage, channel names
or speaker impedance.

## Circuit walkthrough

- **Input channels (V1, V2 — 12AY7 ×2):** Four switched input jacks, two per
  channel (numbered `1` and `2` on both channels, with neither channel named on
  either sheet), each with a 1 MΩ grid leak to ground and no 68 kΩ grid
  stoppers. On both pages, each 12AY7 straps its plates (pins 1 and 6) and
  cathodes (pins 3 and 8) together while keeping the two grids separate: input
  `1` drives pin 7 (unit 1) and input `2` drives pin 2 (unit 2). Input `1`'s
  normalling contact grounds its tip when unplugged, and input `2`'s normalling
  contact ties its tip to input `1`'s tip when unplugged — so plugging into
  input `1` alone drives both halves of the 12AY7 in parallel, plugging into
  input `2` alone drives only pin 2 while pin 7 stays grounded, and unplugging
  both grounds both grids. Each 12AY7 shares one 100 kΩ · ½ W plate load
  (90 V printed), and all four cathodes share a single 470 Ω · 1 W resistor
  bypassed by 25 µF · 25 V (1.6 V printed).
- **Volume and tone blend:** Each channel couples through 0.05 µF · 600 V onto
  the wiper of its 1 MΩ volume pot; the CCW end is grounded and the CW end
  meets the V3A grid bus. A 1 MΩ tone pot sits with its wiper on that same grid
  bus, its CCW end to ground through 0.005 µF · 600 V and its CW end to the
  channel 1 coupler/volume-wiper node through a 500 pF mica capacitor.
- **Driver and paraphase inverter (V3 — 12AX7):** V3A (pins 1-2-3) drives V4's
  grid through 0.05 µF · 600 V from a 100 kΩ plate load (155 V) with a
  bypassed 1.5 kΩ cathode (25 µF · 25 V, 1.2 V). V3B (pins 6-7-8) is the
  inverting half: 100 kΩ plate load (155 V) and an *unbypassed* 1.5 kΩ cathode
  (1.2 V). A 100 pF capacitor bridges the two plates. The output grid leaks
  (220 kΩ on V4, 270 kΩ on V5) meet at V3B's grid (pin 7) and return to ground
  through **50 kΩ** (not the 56 kΩ used on the 5D3).
- **Output stage and feedback (V4, V5 — 6L6G ×2):** Cathode-biased on a shared
  250 Ω · 10 W resistor bypassed by 25 µF · 25 V (22 V printed), with no grid
  stoppers and no screen resistors. A 1 MΩ resistor feeds negative feedback
  from the output transformer secondary hot lead straight back to V4's grid
  (the 220 kΩ side of the paraphase pair). Neither page marks the
  secondary's phase, so the drawing alone does not show which way round the
  output leads must go for the feedback to be negative. Main and extension speaker jacks
  sit in parallel on the secondary; the main jack's shunt contact grounds the
  secondary when unplugged.
- **Power supply (V6 — 5U4G):** Switched HT centre tap (standby switch to
  ground) into a 5U4G rectifier and two separate 16 µF · 450 V reservoir
  capacitors in parallel (32 µF total, 370 V printed at the reservoir eyelet —
  not printed at the 6L6G plates). Two 10 kΩ · 1 W droppers feed B+2
  (16 µF · 450 V, 280 V, screens) and B+3 (16 µF · 450 V, 235 V, all four
  100 kΩ preamp plate loads). A 2 A fuse and AC switch sit in the mains primary
  with a fixed 0.05 µF · 600 V line-to-chassis capacitor on the transformer side
  of the fuse (no ground switch; do not build this capacitor as drawn under
  modern grounded wiring). The 6.3 V heater winding has one end grounded and
  feeds the tube heaters and the pilot lamp (page 2).

## Differences between page 1 and page 2 (`I-ED`)

Both pages carry the same `I-ED` drawing code and agree on every electrical
connection and component value, including the separate 12AY7 grids with
switched input jacks. They differ in these details:

1. **Printed voltages:** Page 1 prints no voltages and no tolerance notice.
   Page 2 prints eleven eyelet voltages under the ±20 % electronic-voltmeter
   notice (`370 V` at the parallel reservoir eyelet, `280 V`, `235 V`,
   `22 V`, `155 V` ×2, `1.2 V` ×2, `90 V` ×2, `1.6 V`).
2. **Resistor wattages:** Page 1 prints a blanket 1/2 W note plus explicit
   ratings on the two 10 kΩ droppers (1 W), the 470 Ω shared cathode resistor
   (1 W) and the 250 Ω output cathode resistor (10 W). Page 2 prints only
   "250 OHMS 10 WATTS" and omits the blanket note and 1 W markings.
3. **Capacitor markings:** Page 2 adds the 600 V rating on the 0.005 µF tone
   capacitor, labels the 500 pF tone capacitor "MICA", and letters the
   100 pF inverter bridge capacitor "100 MMF" (page 1 letters ".0001").
4. **Pilot lamp:** Drawn on page 2 only, connected to the 6.3 V green heater
   wire at the left 6L6G socket. Only that one wire is drawn; the chassis return
   on our sheet is our reading, since the winding's other end is grounded.
5. **Tube pin numbers, heater wiring and pot orientation:** Page 2 supplies all
   socket pin assignments (including 12AX7 driver on pins 1-2-3 and inverter on
   pins 6-7-8, 12AY7 input 1 to pin 7 and input 2 to pin 2, pins 4+5 hot and
   pin 9 grounded on the three noval sockets, 6L6G pins 1+2 grounded and pin 7
   hot, and 5U4G plates pins 4/6 and filament pins 2/8) and which lug of each
   pot takes which wire. The lugs are not lettered CW or CCW; those names are
   ours. The two input wires of each channel pass side by side through one
   shared eyelet, and we read them as keeping their order (input 1 to pin 7).
   Page 1 omits pin numbers and socket wiring, showing only the 6.3 V winding
   with one end grounded and the other feeding the filaments.
6. **Transformer lead colours:** Page 2 names the power-transformer leads
   (black primary, red HT, red-yellow HT centre tap, yellow 5 V filament,
   green 6.3 V heater) and output-transformer primary leads (red centre tap,
   brown to the plate of the 6L6G with the 220 kΩ leak and feedback, V4, in
   the right-hand socket; green to the plate of the one with the 270 kΩ leak,
   V5, in the left-hand socket). Neither
   page prints part numbers, HT winding voltages or speaker impedances.
7. **Speaker symbol:** Page 1 shows a mated speaker plug and speaker cone on
   the main speaker jack; page 2 draws the chassis speaker and extension
   speaker jacks only.

## Verification

B+1 is driven at 370 V from page 2's reservoir marking; all ten remaining
printed eyelet voltages are derived by simulation using the 5881 family model
for the 6L6G pair (see the 6L6G tube note for the coke-bottle rating caveat).
Every one of the ten derived nodes falls inside Fender's ±20 % notice, and nine
fall within 5 %:

- **B+2 (screens):** 275.3 V simulated vs 280 V printed (−1.7 %)
- **B+3 (preamp):** 230.6 V simulated vs 235 V printed (−1.9 %)
- **V4/V5 cathode (250 Ω):** 20.9 V simulated vs 22 V printed (−4.9 %)
- **V3A and V3B plates:** 149.1 V simulated vs 155 V printed (−3.8 %)
- **V3A and V3B cathodes:** 1.22 V simulated vs 1.2 V printed (+1.9 %)
- **V1 and V2 plates:** 88.6 V simulated vs 90 V printed (−1.5 %)
- **Shared V1/V2 cathode (470 Ω):** 1.33 V simulated vs 1.6 V printed (−16.6 %)

The 1.6 V figure on the shared 12AY7 cathode sits slightly above what the
printed plate drops imply: (235 − 90) / 100 kΩ gives 1.45 mA per bottle, or
2.90 mA total through 470 Ω, which is 1.36 V. The simulation matches that
resistor arithmetic to within 0.03 V.

No board layout is drawn on this page yet, and the output-transformer
impedances and coke-bottle 6L6G ratings remain unmodelled.
