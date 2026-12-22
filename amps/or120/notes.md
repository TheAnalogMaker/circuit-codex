# OR120 — 120-watt Graphic OR120-style

This page documents the **120-watt Graphic** amplifier from the Musonic Inc.
distributor-service sheet titled *"ORANGE 120 WATT GRAPHIC Mk II"* (dated
10 January 1974). Musonic Inc. in Des Plaines, Illinois distributed the line in
North America; factory authorship of the sheet is not proven. A printed note
says the 80-watt unit is identical with only two EL34 output valves.

Unlike the Marshall and Hiwatt 100-watt heads, this circuit uses only **two
ECC83** bottles for the entire preamp, driver and phase inverter, paired with
four fixed-biased **EL34** pentodes behind a solid-state bridge rectifier. The
two defining front-end features are a passive **Bass/Treble** tone network
ahead of the volume control and a six-position **FAC** (frequency attenuation
control) rotary capacitor selector between the second gain stage and the driver.

## Circuit walkthrough (short form)

The sheet prints no reference designators on valves, resistors, capacitors,
controls or jacks. All designators on this page are functional descriptions.

**Input and V1A.** Two input jacks each pass through 68 kΩ stoppers to **V1A**
(half of the first ECC83). The lower jack's switching contact returns to
ground through 1 MΩ, and a separate 220 kΩ grid leak sits directly at the
grid junction. V1A carries a 220 kΩ high-stability plate load off the +330 V
preamp rail and a 2.2 kΩ cathode resistor bypassed by 47 µF (whose voltage
rating is soft on the scan: 15 V or 16 V).

**Bass/Treble tone network and Volume.** A 0.068 µF · 400 V capacitor couples
V1A's plate to a passive James-style two-knob network. The Bass branch runs
through 100 kΩ into a 1 MΩ log potentiometer over a 22 kΩ foot resistor, with
0.0022 µF (rating soft, reads 160 V) bridging the upper half and
0.022 µF · 400 V bridging the lower half. The Treble branch takes
0.0015 µF · 160 V into the top of the Treble potentiometer (whose value and
taper are **not printed** on the sheet), over 0.01 µF · 400 V to ground. A
100 kΩ resistor joins the Bass wiper to the Treble wiper, which feeds the top
of the 1 MΩ log Volume control. A 330 pF · 160 V bright capacitor bridges the
Volume pot's top lug and wiper.

**V1B and the six-position FAC switch.** The Volume wiper drives **V1B**
directly (its 1 MΩ track provides the grid return), with a 220 kΩ plate load
and a 2.2 kΩ cathode resistor bypassed by 47 µF (rating soft: 16 V or 18 V).
From V1B's plate, 0.068 µF · 400 V feeds the wiper of the **FAC** six-position
rotary selector. Five capacitors sit in series around the switch arc — 330 pF,
0.001 µF, 0.0022 µF, 0.0047 µF and 0.0047 µF — progressively rolling off low
frequencies as the switch turns away from full bypass (position 6).

**Echo loop and Slave output.** Below the FAC output, a 100 kΩ resistor feeds
the Echo Out jack, a second 100 kΩ connects across to the Echo In / Slave
output junction, and a third 100 kΩ isolates the Echo In jack. A 1 MΩ grid
leak returns **V2A**'s grid to ground.

**Driver (V2A) and direct-coupled cathodyne (V2B).** The second ECC83 carries
the driver and phase inverter. V2A's plate load is **390 kΩ** (the print is
smudged and looks like 340 kΩ, clarified by a handwritten arrow reading 390 kΩ
on the scan), shunted by a 0.001 µF · 650 V capacitor. Its cathode uses 1.5 kΩ
in parallel with the 1 kΩ linear **Boost** pot (whose wiper bypasses to ground
through 0.47 µF, rating soft) and receives negative feedback from the 15 Ω
output-transformer tap (terminal C) through 15 kΩ.

V2A's plate couples directly to **V2B**'s grid with no blocking capacitor. V2B
is a **cathodyne** (concertina) phase inverter with matched 100 kΩ plate and
cathode loads off the +370 V rail.

**Output stage.** Four **EL34** pentodes run in parallel push-pull with all
four cathodes grounded. The upper phase couples from V2B's plate through a
capacitor whose digits are soft (reads 0.068 µF · 400 V, though 0.015 µF ·
400 V is not ruled out); the lower phase couples from V2B's cathode through
0.068 µF · 400 V. Each pair shares one 220 kΩ grid leak to the bias rail
(terminal D), and each valve has its own 2.2 kΩ grid stopper and 1 kΩ · 5 W
screen stopper off rail B (+470 V). The output transformer primary centre tap
sits on terminal A (ahead of the choke); the secondary carries 3.75 Ω, 7.5 Ω
and 15 Ω taps feeding two parallel speaker jacks.

**Power supply and bias.** Mains switches both conductors through a DPST switch
and feeds a selectable 115 / 200 / 220 / 240 V primary through a fuse marked
5 A slo-blo at 110 V AC or 3 A anti-surge at 240 V. The centre-tapped HT
winding (voltage digits soft/illegible between 130, 150 and 180 V per half)
drives an eight-diode bridge (**8× 1N4005**, two in series per arm) into two
100 µF · 450 V reservoir capacitors in series, with the transformer centre tap
jumpered to their midpoint to balance the stack. A 1 A fuse feeds terminal A
and the filter choke (inductance and DC resistance not printed) to terminal B
(+470 V). Two series filter capacitors (labels soft, read 32 µF · 450 V) with
100 kΩ · 1 W balancing resistors decouple rail B. Two 33 kΩ · 1 W droppers
with 16 µF · 450 V capacitors produce the +370 V phase-inverter rail and the
+330 V preamp rail.

A separate 100 V winding feeds a single 1N4005 diode, 22 kΩ, 10 µF · 160 V,
15 kΩ and a second 10 µF · 160 V into a 100 kΩ resistor paralleled with the
100 kΩ bias-adjust pot over 33 kΩ to ground. Its wiper feeds terminal D,
marked *"ADJUST BIAS To −37 VDC"*. Two heater windings (not drawn on this
sheet) feed the EL34s (label blobby near 3.6 / 3.15) and the ECC83s with a
pilot lamp and 100 Ω hum-balance pot.

## Why it sounds the way it does

The James-style Bass/Treble network sits between V1A and V1B ahead of the
Volume control, offering flatter midrange control than a Marshall or Fender
tone stack when centred. Downstream, the six-position FAC switch trims bass
before the high-gain driver (V2A), letting the player keep a big 120-watt
bottom end or tighten the front end for overdrive without touching the tone
controls. The direct-coupled cathodyne keeps the inverter stage simple, and
putting the Boost control on V2A's cathode shapes both gain and the feedback
loop simultaneously.

## A note on verification

This circuit is published as a **draft**. The Musonic Inc. sheet is a low-resolution
(1016 × 693) scan with no tabulated voltage chart, no factory drawing code,
no stated measurement convention and no board-layout drawing.

Several values and boxed voltages are soft, unprinted or contradictory:

- **Treble potentiometer:** no value or taper is printed.
- **Filter choke and output transformer:** no choke inductance or DC resistance
  is printed, and no output-transformer primary impedance is printed.
- **Soft or illegible values:** the HT secondary voltage (reads 130, 150 or
  180 V per half), the reservoir box at terminal A (480 or 490 V), the upper
  EL34 coupling capacitor (0.068 µF or 0.015 µF · 400 V), the cathode bypass
  capacitor voltage ratings (47 µF at 15/16/18 V), the Boost bypass voltage
  rating (0.47 µF at 400 V or 100 V), and the top balancing filter capacitor
  labels (32 µF · 450 V / 460 V).
- **V2A boxes:** the plate box is smeared with an ink blot underneath (reads
  57 V or 87 V; simulated 81.8 V). The cathode box is too smeared to read
  reliably (simulated 0.43 V with the 1 kΩ Boost pot connected, or 0.90 V
  without it).
- **Disputed cathodyne cathode box:** V2B's cathode box is soft (reads 140 V
  or 150 V) while its plate box reads 275 V on a 370 V rail with equal 100 kΩ
  loads. By Kirchhoff's voltage law those two readings cannot both hold
  (275 V + 140 V = 415 V, exceeding the 370 V rail by 45 V). Simulation gives
  288.0 V on the plate and 83.6 V on the cathode (sum 371.6 V).
- **Output-stage model limit:** the DC model drives terminal A at 480 V,
  terminal B at 470 V and terminal D at −37 V. At a 464 V screen and −37 V
  grid bias, this site's single-anchor EL34 model (fitted at a 250 V screen)
  predicts about 100 mA plate current and 6.2 mA screen current per valve —
  roughly 48 W of plate dissipation against the 25 W design-centre rating.
  That is the same high-screen extrapolation noted on the DR103; the preamp
  and phase-inverter rails sit on terminal B and are unaffected by output-tube
  current.

All seven clearly legible derived boxed voltages agree closely with the
simulation (+370 V rail at 371.6 V, +330 V rail at 325.3 V, V1A/V1B plates at
171.0 V vs 170 V, V1A/V1B cathodes at 1.54 V vs 1.4 V, V2B plate at 288.0 V vs
275 V).
