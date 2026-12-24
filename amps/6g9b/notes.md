# 6G9-B (Blonde Tremolux-style)

The **6G9-B** is the final blonde-Tolex Tremolux head, built around 1961–1963 at roughly 35 W from a fixed-bias pair of 6L6GC power tubes and a GZ34 rectifier. Unlike the single-tone tweed 5G9 that preceded it, the 6G9-B splits its front end into two full channels — Normal and Bright — each with its own Volume, Treble and Bass controls feeding a shared recovery cathode, a long-tailed-pair phase inverter and a bias-modulated tremolo.

## What stands out in this drawing

- **Identical tapped-ladder tone stacks, subtle voicing splits.** Both channels share the same two-knob network: a 100 kΩ slope resistor, a 500 pF treble capacitor, a 350 kΩ Treble pot with a 70 kΩ tap bled to ground through 0.005 µF, a 0.1 µF capacitor from the slope foot to that tap, a 0.05 µF capacitor from the slope foot to the Bass foot, a 250 kΩ-A Bass rheostat and a 6.8 kΩ foot resistor. The two channels differ only at their recovery stages: the Normal channel places a 0.001 µF capacitor across V1B's 100 kΩ plate load, and the Bright channel places a 47 pF bright capacitor across its 1 MΩ-A Volume pot.
- **Shared recovery cathode (node B).** Both input stages (V1A and V2A) sit on their own 1.5 kΩ resistor bypassed by 25 µF · 25 V (+1.3 V printed). Both recovery stages (V1B and V2B) share a single 820 Ω resistor bypassed by 25 µF · 25 V (+1.5 V printed, marked node B).
- **Fixed bias with no trimmer.** One leg of the 330-0-330 V AC high-voltage secondary feeds a 100 kΩ · 5 % resistor and a bias diode into a 33 kΩ · 5 % bleeder paralleled by a 25 µF · 50 V electrolytic capacitor with its positive lead grounded. That yields −36 V directly to the two 220 kΩ · 5 % output grid leaks — with no grid-stopper resistors on either 6L6GC.
- **Bias-varying tremolo.** V3 (12AX7) pairs a phase-shift oscillator (470 kΩ plate load off node A, 4.7 kΩ cathode bypassed by 25 µF · 25 V, 0.02 µF / 0.01 µF / 0.01 µF ladder, 3.5 MΩ-RA Speed control and 100 kΩ end resistor) direct-coupled to a cathode follower (470 kΩ cathode load, 220 kΩ series resistor and 0.1 µF coupler). The 250 kΩ-L Intensity control sits directly in the −36 V bias line, with a 0.05 µF · 200 V capacitor bypassing its wiper to ground. The footswitch shorts the oscillator's phase-shift node to ground.
- **Five equal filter caps.** The power supply uses five 16 µF · 450 V electrolytic capacitors: two in parallel at the +365 V reservoir, one at node A (+364 V) after the 125C3A choke, one at +310 V after the first 10 kΩ · 1 W dropper and one at +275 V after the second 10 kΩ · 1 W dropper.

## Printed voltages and the excluded tremolo bottle

Both pages of the factory drawing (C-FB) print the same operating voltages, with a ±20 % tolerance notice: +365 V at the reservoir and 6L6GC plates, +364 V at node A, +310 V at the phase-inverter supply, +275 V at the preamp supply, +180 V on all four 7025 plates, +1.3 V on V1A and V2A cathodes, +1.5 V on the shared V1B/V2B cathode, +225 V and +215 V on the phase-inverter plates, +19 V on the joined inverter cathodes, +17.5 V at the inverter tail junction and −36 V on the bias line.

Because V3 is a running oscillator direct-coupled to a cathode follower, its pins (+190 V plate and +1.7 V cathode on V3A, +364 V plate and +200 V cathode on V3B) are meter averages rather than static bias points. V3 is omitted from the DC netlist; its small draw from node A (~0.8 mA) would lower node A by well under a tenth of a volt across the choke estimate and leave the dropper chain essentially unchanged.

The printed phase-inverter cathode voltages (+19 V joined cathodes, +17.5 V tail junction) contradict the inverter's own printed plates (+225 V and +215 V off +310 V). Those plate drops imply 1.04 mA + 0.95 mA = 1.99 mA total tail current, which requires roughly +22.5 V at the tail junction and +24.1 V at the cathodes across 6.8 kΩ + (4.7 kΩ ‖ 100 kΩ) + 820 Ω — even with the layout page's 56 kΩ feedback resistor the pair lands at +22.2 V and +23.8 V. The simulation matches the plates within 1 % (1.95 mA) and lands at +22.0 V and +23.6 V, so both cathode nodes are flagged as disputed in the voltage table rather than force-fitted.

## Discrepancies between schematic and layout

Reading both pages of drawing C-FB side by side turns up three differences:

1. **Negative-feedback resistor.** The schematic page prints 100 kΩ from the speaker output back to the inverter's 6.8 kΩ / 4.7 kΩ feedback junction; the layout page prints 56 kΩ for that same part. This page lists and simulates the schematic page's 100 kΩ value; at DC the difference moves the feedback node by less than 0.1 V because 4.7 kΩ sits in parallel with it.
2. **6L6GC screen voltage.** The schematic page prints +364 V at node A ahead of the two 470 Ω · 1 W screen resistors and leaves pin 4 unlabelled. The layout page prints +363 V directly at pin 4 of both 6L6GC sockets and +364 V at both pin 6 tie points.
3. **High-voltage winding.** The schematic page omits the AC voltage across the power transformer's secondary. The layout page prints "330 V. AC" at both GZ34 plates (pins 4 and 6).

The factory transformer table lists `TR1-68409` (power), `TR2-125C3A` (choke) and `TR3-125A6A` (output). Both pages note `"ALL RESISTORS 1/2 WATT, 10% TOLERANCE IF NOT SPECIFIED."` and `"ALL CAPACITORS AT LEAST 400 VOLT RATING IF NOT SPECIFIED."`
