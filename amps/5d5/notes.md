# 5D5 — Wide-panel Tweed Pro-style

The wide-panel tweed Pro-Amp, drawn on Fender sheet `I-ED`. It runs two full
12AY7 bottles up front — one bottle per channel, each with both triode halves
strapped in parallel — into a shared tone blend, a 12AX7 driver and
self-balancing paraphase inverter, and a cathode-biased pair of 6L6G output
tubes with a light 1 MΩ negative-feedback loop back to the upper output grid.
Produced 1953–1955.

## Circuit walkthrough

- **Input channels (V1, V2 — 12AY7 ×2):** Four input jacks, two per channel,
  with a 1 MΩ leak resistor per jack and no 68 kΩ grid stoppers on either
  channel. Both triodes in V1 are paralleled for channel 1, and both triodes in
  V2 are paralleled for channel 2. Each pair shares one 100 kΩ · ½ W plate load
  (90 V printed), and all four cathodes share a single 470 Ω · 1 W resistor
  bypassed by 25 µF · 25 V (1.6 V printed).
- **Volume and tone blend:** Each channel couples through 0.05 µF · 600 V onto
  the wiper of its 1 MΩ volume pot; one end of each track is grounded and the
  other meets the V3A grid line. A 1 MΩ tone pot sits with its wiper on that
  same grid line, one end to ground through 0.005 µF · 600 V and the other to
  the channel 1 coupler node through a 500 pF mica capacitor.
- **Driver and paraphase inverter (V3 — 12AX7):** V3A (pins 1-2-3) drives V4's
  grid through 0.05 µF · 600 V from a 100 kΩ plate load (155 V) with a
  bypassed 1.5 kΩ cathode (25 µF · 25 V, 1.2 V). V3B (pins 6-7-8) is the
  inverting half: 100 kΩ plate load (155 V) and an *unbypassed* 1.5 kΩ cathode
  (1.2 V). A 100 pF capacitor bridges the two plates. The output grid leaks
  (220 kΩ on V4, 270 kΩ on V5) meet at V3B's grid and return to ground through
  **50 kΩ** (not the 56 kΩ used on the 5D3).
- **Output stage and feedback (V4, V5 — 6L6G ×2):** Cathode-biased on a shared
  250 Ω · 10 W resistor bypassed by 25 µF · 25 V (22 V printed), with no grid
  stoppers and no screen resistors. A 1 MΩ resistor feeds negative feedback
  from the output transformer secondary hot lead straight back to V4's grid
  (the 220 kΩ side of the paraphase pair). Main and extension speaker jacks
  sit in parallel on the secondary; the main jack grounds its tip when
  unplugged.
- **Power supply (V6 — 5U4G):** Switched HT centre tap (standby switch) into a
  5U4G rectifier and two 16 µF · 450 V reservoir capacitors in parallel (32 µF
  total, 370 V printed). Two 10 kΩ · 1 W droppers feed B+2 (16 µF · 450 V,
  280 V, screens) and B+3 (16 µF · 450 V, 235 V, all four 100 kΩ preamp plate
  loads). A 2 A fuse and AC switch sit in the mains primary along with a
  0.05 µF · 600 V line-to-chassis capacitor (annotation only; unsafe under
  modern grounded wiring).

## Differences between page 1 and page 2 (`I-ED`)

Both pages carry the same `I-ED` drawing code and agree on the circuit values
and tube complement (`12AY7`, `12AY7`, `12AX7`, `6L6G`, `6L6G`, `5U4G`). They
differ in these details:

1. **Printed voltages:** Page 1 prints no voltages and no tolerance notice.
   Page 2 prints eleven eyelet voltages under the ±20 % electronic-voltmeter
   notice.
2. **Resistor wattages:** Page 1 prints a blanket 1/2 W note plus explicit
   ratings on the two 10 kΩ droppers (1 W), the 470 Ω shared cathode resistor
   (1 W) and the 250 Ω output cathode resistor (10 W). Page 2 prints only
   "250 OHMS 10 WATTS" and omits the 1 W markings on the droppers and 470 Ω.
3. **Capacitor markings:** Page 2 adds the 600 V rating on the 0.005 µF tone
   capacitor, labels the 500 pF tone capacitor "MICA", and letters the
   100 pF inverter bridge capacitor "100 MMF" (page 1 letters ".0001").
4. **Pilot lamp:** Drawn on page 2 only, on the 6.3 V heater line with one side
   grounded to the chassis.
5. **Input-jack grid strapping:** Page 1 routes jack 1 to the upper triode grid
   and jack 2 to the lower triode grid without drawing a strap between the two
   grids (jack 2's switch bridges to jack 1 when unplugged; jack 1's switch
   grounds jack 1 when unplugged). Page 2 straps pins 2 and 7 together directly
   at each 12AY7 socket and lands both jack leads at the shielded cable into
   that strapped node. The schematic follows page 2's strapped parallel grids.
6. **Transformer lead colours:** Page 2 names the power-transformer leads
   (black primary, red HT, red-yellow HT centre tap, yellow 5 V filament,
   green 6.3 V heater). Neither page prints part numbers, winding voltages
   (beyond page 1's "6.3 VOLT FILAMENTS") or speaker impedances.

## Verification

B+1 is driven at 370 V from page 2's reservoir marking; all ten remaining
printed eyelet voltages are derived by simulation using the 5881 family model
for the 6L6G pair (see the 6L6G tube note for the coke-bottle rating caveat).
Every one of the ten nodes falls inside Fender's ±20 % notice, and nine fall
within 5 %:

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

This entry is a draft: no board layout is drawn here yet, and the output
transformer impedances and coke-bottle 6L6G ratings remain unmodelled.
