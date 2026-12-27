# B-15NC — Ampeg B-15NC Portaflex-style

Ampeg issued one schematic, headed **MODEL B-12NC — B-15NC**, for both the
12-inch B-12NC and the 15-inch B-15NC Portaflex. It carries no drawing number
and no date, only the bare figures **1164**, probably for November 1964. This
page calls it sheet 1164. It keeps the classic Portaflex valve complement — three **6SL7** octal twin
triodes, two **6L6GC** beam power tubes and a **5AR4** rectifier — and returns
to a tube rectifier after the B-15NB, which had a solid-state one. (This site maps
the 5AR4 to its **GZ34** reference entry, which shares the same 5DA basing and 5.0 V / 1.9 A
ratings.)

Although its tube complement matches the later revision-C B-15N drawing, the
circuit on sheet 1164 differs from it in nearly every stage: the output stage
is **cathode-biased**, the tone network sits **between** each channel's two
triode stages instead of after them, the two preamp stages swap their cathode
resistors, and the driver's plate loads are 47 kΩ instead of 120 kΩ. The driver's
stacked cathode network, and the feedback to its cathode, are the same on both.

## Shared B-12NC / B-15NC drawing

Sheet 1164 carries the Linden, New Jersey address block (*Industrial Park:
Linden, N. J.*) and the note *"D.C. VOLTAGE READINGS WITH NO SIGNAL INSERTED"*.
It shows no differences between the B-12NC and B-15NC: both use the **PT-108**
power transformer, the **OT208** output transformer, an 8 Ω internal speaker
plugged in through a 4-pin socket, and the same three-stage octal preamp and
push-pull 6L6GC output stage.

The drawing prints no component designators (only `V1`–`V6`, `PT-108`, `OT208`
and `#1847`). Designators on this page are sequential (`R1`–`R40`, `C1`–`C24`,
`VR1`–`VR7`, `J1`–`J5`, `SW1`–`SW3`, `F1`, `PL1`). It prints no potentiometer tapers, no
meter sensitivity for the voltage readings, and only prints wattage or voltage
ratings on the power resistors and electrolytics.

## Circuit walkthrough

**Input channels (V1 and V2).** The two channels are nearly identical, differing
only at the input jacks:

- **Channel 1 (V1)** has two 1/4-inch jacks, each feeding V1A's grid through a
  **120 kΩ** series resistor (`R1`, `R2`), and a **5.6 MΩ** grid leak (`R4`).
  The upper jack (`J1`) has no switch contact. The lower one (`J2`) has one, and
  the drawing joins it to the jack's own sleeve, with **1 MΩ** (`R3`) from that
  point to ground. Taken literally, a cable shield in `J2` reaches ground only
  through 1 MΩ. That is probably a slip in the drawing, but the drawn sheet here
  shows it as printed.
- **Channel 2 (V2)** has a single 1/4-inch jack (`J3`) wired straight to V2A's
  grid with no series resistor and a **2.2 MΩ** grid leak (`R14`). Its switch
  contact grounds the tip when nothing is plugged in.

`R4`'s value is blurred on the published scan; 5.6 MΩ is the most likely
reading, and no printed voltage can confirm it.

In both channels, the first stage (pins 1/2/3) runs a **470 kΩ** plate load
over an unbypassed **2.2 kΩ** cathode resistor, and the second stage (pins
4/5/6) runs a **470 kΩ** plate load over an unbypassed **5.6 kΩ** cathode
resistor. There are no ULTRA HI or ULTRA LO switches on this revision.

**Passive bass and treble network.** Between each channel's first plate and
second grid sits a passive James/Baxandall-style tone network fed through a
0.022 µF coupling capacitor (`C1` / `C8`). A **220 kΩ** resistor feeds a **1 MΩ**
Bass pot with **0.001 µF** across its upper half and **0.01 µF** across its
lower half, sitting on **22 kΩ** to ground. In parallel, **470 pF** (printed
`".00047"`) feeds a **1 MΩ** Treble pot whose bottom leg goes to ground through
**0.0047 µF**. A **120 kΩ** resistor joins the two wipers, and unlike the
revision-C B-15N tone board, the Bass wiper node carries an additional
**270 kΩ** resistor to ground (`R9` / `R19`). On the published 1164 scan, the
middle digit of channel 2's shunt resistor (`R19`) is smudged and visually
resembles `200 K`; this page lists it as 270 kΩ to match channel 1's identical
network (`R9`).

The Treble wiper drives the second triode grid directly. After the second
stage, a 0.022 µF coupler feeds a **1 MΩ** Volume pot bridged top-to-wiper by
a **500 pF** bright capacitor (printed `"500 mm"`), which exits through a
**270 kΩ** mixing resistor (`R13` / `R23`) into the driver grid bus. An
**EXT. AMP.** jack (`J4`) taps the same mixing bus.

**Driver and self-balancing paraphase inverter (V3).** V3A (pins 1/2/3) takes
the mixed signal on its grid with a **47 kΩ** plate load off the driver rail.
Its cathode resistor (**220 Ω**, `R24`) sits **on top of** V3B's shared cathode
node (`1 kΩ` bypassed by `25 µF · 25 V`, printed `"25M-25V"`). V3B (pins 4/5/6)
also carries a **47 kΩ** plate load off the driver rail, with a **470 kΩ** grid
leak. A **470 kΩ / 510 kΩ** divider (`R29` / `R30`) spans both anodes; its
midpoint drives V3B's grid through a 0.022 µF coupling capacitor (`C15`).

The **10 kΩ** global negative feedback resistor (`R37`) returns from the
OT208's **16 Ω** secondary tap straight to **V3A's cathode** (pin 3) — across
the 220 Ω resistor above the bypassed 1 kΩ tail.

**Output stage (V4 and V5).** The two **6L6GC** beam power tubes are
**cathode-biased**: both pin 8 cathodes tie together onto a shared
**250 Ω · 10 W** resistor (`R35`) bypassed by **50 µF · 50 V** (`C19`, printed
`"50M-50V"`), with no negative bias supply. Each control grid returns to
ground through **270 kΩ** behind a **1 kΩ** stopper. Both screens tie together
and share a single **1.5 kΩ** resistor (`R36`) from the screen supply node.

**Output transformer and speakers.** The OT208 secondary has 0, 8 Ω and 16 Ω
connections, with the 0 end grounded. The **EXT. SPKR.** jack (`J5`) has no
grounded part: its barrel goes to the 16 Ω end, its tip to the internal 8 Ω
speaker (socket pin 1), and its switch contact to the 8 Ω tap. With the jack
empty, the internal speaker runs from the 8 Ω tap. An external 8 Ω speaker opens
the contact and sits in series with the internal one across the full 16 Ω
winding.

**Power supply, heaters and speaker interlock.** A **PT-108** power transformer
feeds a **5AR4** (`V6`) rectifier with **40 µF · 500 V** at the reservoir
(`B+1`, annotated 440 V) and **40 µF · 500 V** after a **1 kΩ · 10 W** dropper
(`B+2`). From `B+2`, two separate **22 kΩ · 1 W** droppers feed **20 µF · 500 V**
filter capacitors for the driver rail (`B+4`) and the preamp rail (`B+3`).

The **6.3 V** heater winding runs V1–V5 in parallel alongside a **#1847** pilot
lamp and a **100 Ω** hum-balance pot (`VR7`). Its wiper is marked with a
circled **K**, matching the circled **K** on V4/V5 pin 8: the heaters are
**elevated** to the output tubes' cathode voltage (about 33–36 V DC). The
**STAND BY** switch (`SW1`) sits in the PT-108 high-voltage centre-tap return
in series with the 4-pin speaker plug: socket pin 2, a link between plug pins 2
and 3, then a link from socket pin 3 to the grounded pin 4. Removing the speaker
plug opens the high-voltage return.

On the mains side, one plug lead passes through the **ON-OFF** switch (`SW2`)
and the fuse (`F1`) to the primary, and the other goes straight there. The
**ANTI-HUM** switch (`SW3`) is a changeover that ties a **0.05 µF** capacitor to
ground (`C24`) to either the point between switch and fuse, as printed, or the
other plug lead. It does not reverse the primary. The fuse rating is blurred on
the scan: 3 A is the most likely reading, and 5 A is possible.

## Differences from the B-15N (revision C)

| Area | B-15NC (sheet 1164, probably 1964) | B-15N (rev. C, 1974) |
|---|---|---|
| Output bias | Cathode-biased: 250 Ω · 10 W ‖ 50 µF · 50 V (36 V printed) | Fixed bias: −50 V supply, cathodes grounded |
| Output transformer | OT208 (0 / 8 Ω / 16 Ω secondary) | OT-214 (green / yellow / black taps) |
| Screen feed | Single 1.5 kΩ resistor from B+2 (425 V printed) | Direct from BP2 (445 V printed) |
| Filter capacitors | 40 µF / 40 µF / 20 µF / 20 µF (all 500 V) | 30 µF · 600 V + three 40 µF · 500 V sections |
| Channel inputs | Ch1: two jacks (120 kΩ / 120 kΩ + 1 MΩ, 5.6 MΩ leak); Ch2: one jack (2.2 MΩ leak) | Both channels: BRIGHT (100 kΩ ‖ 0.005 µF) + NORMAL (47 kΩ), 5.6 MΩ leak |
| Stage 1 / Stage 2 loads | 470 kΩ / 2.2 kΩ, then 470 kΩ / 5.6 kΩ | 470 kΩ / 5.6 kΩ, then 220 kΩ / 2.2 kΩ |
| ULTRA HI / LO switches | Absent (500 pF bright cap permanently wired) | Present on both channels |
| Tone network placement | Between stage 1 and stage 2; includes 270 kΩ shunt to ground | After stage 2; no 270 kΩ shunt to ground |
| Volume pot placement | After stage 2 (with 500 pF bright cap) | Between stage 1 and stage 2 |
| Driver loads & cathode | 47 kΩ / 47 kΩ; 220 Ω stacked on 1 kΩ ‖ 25 µF | 120 kΩ / 120 kΩ; the same stacked cathode network |
| Global NFB return | 10 kΩ from 16 Ω tap to V3A cathode (pin 3) | The same place: 10 kΩ from the green lead to V3 pin 3, a cathode |
| Heaters & pilot | 6.3 V winding elevated to output cathode (circled K); #1847 pilot on 6.3 V | Hum-balance wiper on the −50 V bias line; pilot across mains primary |

## Operating-point verification

With the reservoir (`BP1` in the netlist, `B+1` on the drawn sheet) driven at its
printed **440 V**, every other annotated voltage simulates inside the era's
±20 % tolerance:

- **Screen node (`G2OUT`)**: 425 V printed, **415.6 V** simulated (−2.2 %).
- **6L6GC cathodes (`KOUT`)**: 36 V printed, **33.3 V** simulated (−7.4 %).
- **6L6GC anodes**: 430 V printed, **430.0 V** simulated. This agrees by
  construction: the drawing prints no winding resistance, so the model's 80 Ω
  is our estimate, sized to the printed 10 V drop from the centre tap.
- **Channel 1 & 2 first stages (`P1A`/`P2A`, `K1A`/`K2A`)**: 110 V / 1.2 V
  printed, **123.5 V / 1.22 V** simulated (+12.3 % / +1.5 %).
- **Channel 1 & 2 second stages (`P1B`/`P2B`, `K1B`/`K2B`)**: 175 V / 2.2 V
  printed, **181.0 V / 2.42 V** simulated (+3.4 % / +9.8 %).
- **Driver V3A (`P3A`, `K3A`)**: 300 V / 3 V printed, **285.8 V / 3.14 V**
  simulated (−4.7 % / +4.6 %).
- **Paraphase half V3B (`P3B`, `K3B`)**: 280 V / 2.8 V printed, **278.5 V /
  2.87 V** simulated (−0.5 % / +2.6 %).

The driver's cathode voltages need the stacked resistors to make sense. The
**3 V** printed on V3A's cathode is the voltage to ground across **220 Ω in
series with 1 kΩ** (in the simulation, 0.26 V across `R24` plus 2.87 V across
`R28`), not 3 V across 220 Ω alone.

## Drawn schematic notes

The drawn sheet shows the mains fuse, both mains switches, the pilot lamp and
the external speaker jack. The 8 Ω tap and the internal speaker's hot lead
appear as named connections (`T2 8Ω TAP`, `SPEAKER`). The speaker-plug links and
the tube heaters are described in the sheet's notes rather than drawn.
