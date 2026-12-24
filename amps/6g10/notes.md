# 6G10 — Brown Harvard-style

The 6G10 shares the Harvard name with the fixed-bias, push-pull 5F10 but not its
circuit. It is single-ended, with one 12AX7, one 6V6GT and a 5Y3GT rectifier, and
its signal path and component values match the 5F2-A Princeton directly. Unlike the
5F2-A schematic, the 6G10 drawing prints a full voltage chart.

According to Wikipedia's Fender Harvard article, the model was made in 1962–1963
from leftover 5F2-A tweed Princeton chassis, after the brown push-pull 6G2
Princeton launched, and gave roughly 5 W. The drawing itself prints no date, power
rating or chassis history.

## Circuit walkthrough

Two switched input jacks (1 and 2, each feeding a 68 kΩ stopper, with a 1 MΩ
grid leak from jack 1's tip to ground; with nothing plugged in, jack 2's switch
contact rests on jack 1's tip and jack 1's rests on ground) → **V1A** (12AX7,
100 kΩ plate load, 1.5 kΩ cathode bypassed by 25 µF · 25 V) → 0.02 µF · 400 V
coupler → **volume/tone blend** → **V1B** (12AX7, 100 kΩ plate load, 1.5 kΩ
*unbypassed* cathode) → 0.02 µF · 400 V coupler → **V2** 6V6GT (cathode-biased
through 470 Ω · 1 W bypassed by 25 µF · 25 V, 220 kΩ grid leak) → single-ended
output transformer (125A2A) → speaker jack.

The tone control is a single-knob blend, the same arrangement as the 5F2-A and
5F10. The 0.02 µF coupler lands on the top lug of the 1 MΩ Volume pot and on the
wiper of the 1 MΩ Tone pot. One end of the Tone track returns to ground through
0.005 µF; the other end reaches the Volume wiper (and V1B's grid) through
500 pF. Turned one way, the control bypasses treble around the Volume pot;
turned the other, it bleeds treble to ground. The schematic prints no taper for
either pot. Because the network is completely capacitor-coupled, V1B's grid
returns to ground at DC through the 1 MΩ Volume pot alone.

Negative feedback runs through a 22 kΩ resistor from the speaker output back to
V1B's unbypassed 1.5 kΩ cathode. Because the cathode has no bypass capacitor,
the feedback voltage acts directly across it, reducing gain and tightening
response.

Power supply: AC mains enters through an SPST switch and a ¾ A fuse, with a
0.05 µF · 600 V line capacitor from the transformer side of the fuse to ground.
The **125P1A** power transformer feeds a **5Y3GT** full-wave rectifier into two
paralleled 16 µF · 450 V filter capacitors (**32 µF** total) at **B+1 (+360 V)**,
which also feeds the **125A2A** output-transformer primary. A 10 kΩ · 1 W
dropper feeds an 8 µF · 450 V capacitor at **B+2 (+320 V)** for the 6V6GT
screen. A 22 kΩ dropper feeds an 8 µF · 450 V capacitor at **B+3 (+280 V)** for
both 12AX7 plate loads.

## Comparison with 5F10, 5F2-A and 5F1

- **Compared with the 5F10 Harvard:** the two share a model name and the
  single-knob blend tone network, nothing else in the power stage. The 5F10 is a
  10 W push-pull amp with a 6AT6 input stage, a 12AX7 cathodyne phase inverter
  and a fixed-bias pair of 6V6GTs fed by a selenium bias supply. The 6G10 is a
  5 W single-ended amp with a 12AX7 preamp and a single cathode-biased 6V6GT.
- **Compared with the 5F2-A Princeton:** the signal path, dropper chain, filter
  values and feedback resistor are the same. Two practical differences separate
  the drawings: the 6G10 sheet specifies **125P1A** (power) and **125A2A**
  (output) transformers instead of the 5F2-A's 66079 and 265, and the 6G10 sheet
  prints a full DC voltage chart (+360 / +350 / +320 / +280 V rails and plate,
  +20 V 6V6GT cathode, +190 V 12AX7 plates and +1.4 V cathodes).
- **Compared with the 5F1 Champ:** the 5F1 shares the same DC signal path and
  droppers (10 kΩ and 22 kΩ, 22 kΩ feedback), but omits the tone network and
  leaves V1A's 1.5 kΩ cathode resistor unbypassed.

## Reading the D-FB schematic

The drawing carries Fender code D-FB and prints Fender's standard notice: all
voltages read to ground with an electronic voltmeter, ±20 %. Resistors are ½ W
unless otherwise noted; only the 470 Ω 6V6GT cathode resistor and the 10 kΩ
dropper are marked 1 W. The drawing prints no impedance ratio for the 125A2A
output transformer, no high-voltage secondary rating for the 125P1A power
transformer, no names or tapers for the two pots, no speaker size or impedance,
no voltage ratings for the 0.005 µF and 500 pF tone capacitors and no tube pin
numbers. The 6V6GT and 5Y3GT numbers on our sheet are those tubes' standard
connections; which 12AX7 half serves which stage follows the 5F2-A layout.

The sheet is undated. Its footer names Fender Musical Instruments, Santa Ana, as a
division of a Columbia distribution company; a punch hole in the archived copy
hides part of the name. That suggests this copy was printed after CBS bought
Fender.

## Verification

The drawing prints +360 V at B+1, and the model is given that level. Every other
printed voltage falls well inside Fender's ±20 % notice (and inside 10 % on every
node):

- **6V6GT plate:** 350.0 V simulated vs +350 V printed, by construction (see below)
- **B+2 (6V6GT screen):** 308.7 V simulated vs +320 V printed (−3.5 %)
- **B+3 (preamp rail):** 267.2 V simulated vs +280 V printed (−4.6 %)
- **6V6GT cathode:** 19.3 V simulated vs +20 V printed (−3.6 %)
- **V1A plate / cathode:** 174.2 V / 1.40 V simulated vs +190 V / +1.4 V printed (−8.3 % / −0.4 %)
- **V1B plate / cathode:** 171.4 V / 1.35 V simulated vs +190 V / +1.4 V printed (−9.8 % / −3.9 %)

The printed +350 V at the 6V6GT plate sits 10 V below B+1. That drop is the DC
resistance of the 125A2A primary winding, which the drawing does not print. The
model uses 265 Ω, our estimate sized to those 10 V, so the plate agrees by
construction and is not a test of the circuit. The slight drop of V1B's
simulated cathode (1.35 V) below V1A's (1.40 V) is the DC effect of the 22 kΩ
negative-feedback resistor paralleling V1B's 1.5 kΩ cathode resistor through the
speaker secondary. No factory board-layout drawing accompanies this single-page
schematic, so this page does not include a layout drawing.
