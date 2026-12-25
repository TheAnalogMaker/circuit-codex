# AC100 — Vox AC100 Mark 2-style

This page documents the fixed-bias **AC100/2** (Mark 2) amplifier from JMI
factory drawing **OS/036** (*"AC 100/2 AMPLIFIER"*, Issue 4, dated
3 September 1965). Its revision box lists four issues: the first on
26 September 1963, a redraw on 17 June 1965, the addition of the Brimistor surge
limiter and DC working voltages on 28 June 1965, and a change to the
power-transformer voltages on 3 September 1965, with a last line that is
overwritten and seems to add the heater currents. The box does not say what the
1963 issue showed; the Vox AC50 archive gives that date for the earlier
cathode-biased AC80/100. The sheet prints no output power: 100 W is the figure in
the model name.

Where the earlier AC15 and AC30 run cathode-biased EL84 output stages with no
bias supply, the AC100 Mark 2 scales up to four fixed-biased **EL34** pentodes
behind a silicon bridge rectifier. It keeps JMI's single-channel simplicity —
two inputs, Volume, Treble and Bass — and pairs the Top Boost cathode-follower
tone stack with an unusual **ECC82** self-balancing phase inverter and no global
negative feedback.

## Circuit walkthrough (short form)

Reference designators follow the factory drawing sequentially (`R1`–`R33`,
`C1`–`C18`, `RV1`–`RV3`, `V1`–`V7`, `T1`, `T2`). The factory sheet assigns
`R32` to two different resistors, which are separated here as `R32a` (470 Ω on
the speaker secondary) and `R32b` (10 kΩ in the bias supply). Unnumbered parts
take sequential designators (`R34` for the Brimistor, `L1` for the choke, `F1`
and `F2` for the fuses, `D1`–`D7` for the diodes, `SEL1` for the mains voltage
selector plug, and `J1`/`J2` for the input jacks).

**Inputs and V1a (ECC82).** Two switched input jacks (`J1` and `J2`, labelled
Jack A and Jack B) feed **V1a** (pins 6, 7 and 8 of the first ECC82) through
individual 68 kΩ stoppers (`R1` and `R2`). Jack A's switching contact goes to
ground, while Jack B's switching contact goes to ground through `R3` (1 MΩ).
Plugging into Jack A opens its ground shunt and gives a full-sensitivity input
with `R2` + `R3` (1.068 MΩ) as the grid return; plugging into Jack B leaves
`R1` grounded through Jack A's closed contact, forming a 6 dB input pad. Only
one half of V1 is drawn on `OS/036`; the sheet does not say what, if anything,
the second half (`V1b`) does. V1a runs off the +270 V rail with a 100 kΩ plate
load (`R5`) and a 1.5 kΩ cathode resistor (`R4`) bypassed by 25 µF (`C3`),
coupling through `C2` (0.047 µF) to the 500 kΩ log Volume pot (`RV1`).

**V2 (ECC83) and cathode-follower tone stack.** The Volume wiper drives **V2a**
(pins 6, 7 and 8), with a 100 kΩ plate load (`R8`) off the +310 V rail and a
1.5 kΩ / 25 µF cathode (`R9`, `C4`). Its plate couples directly to the grid of
**V2b** (pins 1, 2 and 3), a cathode follower whose plate ties straight to the
+310 V rail and whose cathode returns to ground through 56 kΩ (`R10`).

V2b's cathode drives JMI's Top Boost two-knob tone network: a 50 pF treble
capacitor (`C7`) to the top of the 1 MΩ log Treble pot (`RV2`), and a 100 kΩ
slope resistor (`R12`) feeding two 0.022 µF capacitors (`C5` and `C6`). Unlike a
Marshall or Fender bass rheostat, the 1 MΩ log Bass pot (`RV3`) is wired as a
three-terminal voltage divider from the cold end of Treble (`C6` junction) to
ground, with its wiper tied to the `C5` / 10 kΩ (`R11`) junction. OS/036 does not
say which end is clockwise; bass is strongest at the earthed end, so our drawing
takes that one. The Treble
wiper couples through `C8` (0.047 µF) to the phase inverter.

**V3 (ECC82) self-balancing phase inverter.** The phase inverter uses both
halves of a medium-µ **ECC82** (`V3a` on pins 1, 2 and 3; `V3b` on pins 6, 7
and 8) with matched 47 kΩ · 5% plate loads (`R16`, `R18`) off the +430 V rail,
1 MΩ grid leaks (`R13`, `R15`) straight to ground, and a small shared 1.5 kΩ
cathode resistor (`R14`). `V3b` has no input of its own. Two 1 MΩ resistors
(`R19`, `R20`) bridge the two drive lines after the 0.1 µF coupling capacitors
(`C11`, `C12`), and their midpoint feeds `V3b`'s grid through `C13` (0.1 µF).
Any difference between the two outputs appears at that midpoint and drives
`V3b` until they nearly match. This is a self-balancing, or floating,
paraphase; the unbypassed shared cathode resistor couples the halves as well.

**Output stage (4× EL34, fixed bias).** Four **EL34** pentodes run in parallel
push-pull with all cathodes and suppressor grids (pins 1 and 8) grounded. Each
control grid has an individual 47 kΩ stopper (`R24`, `R30`, `R25`, `R31`),
sharing 330 kΩ grid leaks (`R21`, `R22`) to the −35 V bias rail (the second
figure of `R21` is blurred and could be a 5; `R22` reads 330K). All four screen
grids (pin 4) connect directly to the +450 V post-choke rail with no individual
screen stoppers. Each anode (pin 3) connects to the output transformer primary
through an individual 100 Ω anode stopper (`R26`–`R29`), dropping the 470 V
primary voltage to the printed 466 V at each plate (40 mA idle per valve). The
output transformer (`T2`, 1.75 kΩ anode-to-anode) provides 8 Ω and 15 Ω speaker
taps over a grounded common, with `R32a` (470 Ω) permanently across the 15 Ω
winding as a protective load. There is no global negative feedback loop.

**Power supply and bias.** Mains switches both live and neutral through a DPST
switch (`SW1`) and feeds a 3 A fuse (`F1`) and five-tap voltage selector plug
(`SEL1`: 115, 160, 205, 225 and 245 V). The 360 V · 585 mA HT secondary —
shunted by `C18` (0.1 µF · 1000 V) — feeds a four-diode silicon bridge
(`4× BY100`, `D1`–`D4`) whose negative corner grounds to the chassis with both
heater centre taps. Positive HT passes through `F2` (1 A anti-surge) to the
output-transformer centre-tap junction and through the **Brimistor CZ4** NTC
surge limiter (`R34`) to the +470 V reservoir (`C17`, 100 µF · 500 V). Notice
that `OS/036` places the `T2` centre-tap take-off on the fuse side of the
Brimistor rather than on `C17`, so the output valves' plate current does not pass
through the Brimistor; it prints 470 V on both sides. A 19 H · 100 mA choke
(`L1`) and second 100 µF · 500 V capacitor (`C16`) supply the +450 V screen
rail, loaded by an 18 kΩ bleeder (`R23`, dissipating 11.25 W at 450 V) and
feeding two dropper chains: `R17` (2.2 kΩ, `C10` 32 µF · 450 V) to the +430 V
phase-inverter rail, and `R7` (22 kΩ · 2 W, `C9` 32 µF · 350 V) to +310 V
followed by `R6` (22 kΩ, `C1` 16 µF · 350 V) to +270 V.

Fixed bias is derived capacitively from one end of the 360 V HT winding (marked
210 V referenced to earth) through `C15` (0.25 µF · 750 V) into a shunt clamping
diode (`D5`, BY100 or OA211, cathode to ground), filtered by `R33` (10 kΩ) and
`C14` (8 µF · 150 V, positive to ground), and fed through `R32b` (10 kΩ) to two
series Zener diodes (`D6`, `D7`, 35 V total) clamping the bias rail to −35 V.
The source drawing also shows two centre-tapped 6.3 V heater windings (6.5 A for
the EL34s on terminals S/T and 2 A for V1–V3 plus the pilot lamp on terminals
X/Y), which our schematic leaves out.

## Why it sounds the way it does

Running an **ECC82** at the input stage keeps front-end gain moderate and clean
compared with an ECC83, letting the guitar signal hit the Top Boost
cathode-follower tone stack with plenty of headroom. Downstream, the
self-balancing ECC82 phase inverter can swing large grid voltages cleanly into
the four EL34s, and the absence
of global negative feedback keeps the output stage lively and open in the upper
midrange.

## Operating points and open questions

`OS/036` prints working DC voltages directly beside the circuit rather than in a
tabulated pin chart, states no measurement convention, and has no accompanying
board-layout drawing. All eleven derived preamp and phase-inverter nodes agree
closely with simulation (every node lands within 13.2% of its printed figure):

- **Preamp and inverter rails:** simulated +433.0 V vs +430 V (`BPPI`),
  +307.4 V vs +310 V (`BPV2`), and +266.7 V vs +270 V (`BPV1`) — all within
  1.2%.
- **V1a (ECC82):** simulated +82.0 V plate vs +80 V and +2.77 V cathode vs
  +3.1 V.
- **V2 (ECC83):** simulated +201.7 V plate vs +190 V and +1.59 V cathode vs
  +1.4 V on V2a, and +200.4 V vs +190 V on V2b's cathode. With `R10` at 56 kΩ
  passing ~3.6 mA, V2b runs near zero grid-cathode bias; our 12AX7 model does
  not include grid current, so it predicts the cathode slightly below the grid
  where a real valve clamps near 0 V and loads V2a's plate down. The middle figure of
  the plate voltage is filled in on the scan and could be an 8 or a 9; 190 V is
  used here because the direct-coupled cathode clearly prints 190 V.
- **V3 (ECC82):** simulated +251.0 V at both plates vs +240 V, and +11.62 V at
  the shared cathodes vs +11.5 V.
- **EL34 output stage:** `OS/036` prints 466 V at every EL34 plate against
  470 V on the output-transformer primary leads — a 4 V drop across each 100 Ω
  anode stopper (`R26`–`R29`), implying 40 mA idle plate current (~18.6 W
  dissipation per valve). At a 450 V screen and −35 V bias, this site's
  single-anchor EL34 model (fitted at a 250 V screen) extrapolates high,
  predicting ~105 mA per valve (~49 W dissipation against the 25 W
  design-centre limit) — the same high-screen extrapolation noted on other
  high-voltage EL34 amplifiers. Preamp and phase-inverter rails hang off the
  driven +450 V rail and are unaffected.
- **Bias-supply annotations:** `OS/036` prints −37 V at the `C15`/`D5`/`R33`
  junction, −65 V across `C14`, and −35 V at the Zener rail. Passing 3 mA
  through `R32b` (10 kΩ) from −65 V to −35 V is consistent with Zener
  regulation, whereas a true DC average of −37 V ahead of `R33` (10 kΩ) cannot
  drive `C14` to −65 V; the sheet does not explain the −37 V. A meter reading on
  the unfiltered, pulsating node is one possibility.
- **Blurred figures:** besides the readings above, the 8 in `T1`'s 585 mA and the
  8 in V1a's 80 V are filled in, and a stray mark crosses `C15`'s 750 V. Each is
  given here as its likeliest reading.
- **Unprinted ratings:** capacitor working voltages on `C2`–`C8` and `C11`–`C13`,
  resistor wattages on every resistor except `R7` (notably `R23`, which
  dissipates 11.25 W), choke DC resistance, individual breakdown voltages of the
  two series Zeners (`D6`, `D7`), and the second half of `V1`. Capacitor types are
  our reading of the values and symbols; the sheet names none.
