# 5F2 — Tweed Princeton-style

The 5F2 is the narrow-panel tweed Princeton directly before the better-known
5F2-A. Built around 1956–1957, it pairs a single 12AX7 and a cathode-biased
single-ended 6V6GT at roughly 5 W, rectified by a 5Y3GT through a filter choke.
Unlike the 5F2-A, Fender's 5F2 drawing (`A-EF`) prints a full voltage chart on
both its schematic and layout pages.

Later Princeton circuits moved away from this single-ended design: starting
with the brownface 6G2, the line switched to a fixed-bias push-pull pair of
6V6GT tubes with more output power.

## Circuit walkthrough

Two input jacks feed V1A's grid through 68 kΩ stoppers, sharing a 1 MΩ grid leak
mounted at jack 1. Both halves of the 12AX7 use 100 kΩ plate loads and 1.5 kΩ
cathode resistors, and both cathodes are left unbypassed on the 5F2 drawing.
Negative feedback (22 kΩ) runs from the speaker output back into V1B's cathode.

Between V1A and V1B sits a capacitor-coupled blend network that differs from
the later 5F2-A in three details:

- V1A's plate splits into two paths: 0.02 µF · 600 V through a 100 kΩ series
  resistor to the top of the 1 MΩ Volume control, and 500 pF (printed as
  ".0005") directly to one end lug of the 250 kΩ Tone control.
- The Tone pot's wiper joins the top of the Volume pot (the junction after the
  100 kΩ resistor).
- The Tone pot's other end lug returns to ground through 0.005 µF · 600 V
  (printed as ".005" on page 1 and ".005 600" on page 2).

The Volume wiper feeds V1B's grid. Because all three paths leaving the tone and
volume network into V1A's plate or ground are capacitor-coupled, V1B's grid
simply returns to ground through the 1 MΩ Volume pot at DC.

V1B couples through 0.02 µF · 600 V into the 6V6GT's grid with a 220 kΩ grid
leak. Schematic page 1 reads "220K" clearly; the lettering on layout page 2 is
cramped and could be misread as "270 K". The 6V6GT cathode sits on 470 Ω
bypassed by 25 µF · 25 V.

## Power supply

The 5Y3GT full-wave rectifier feeds three 8 µF · 450 V filter capacitors:

- **B+1 (+320 V):** first 8 µF reservoir capacitor.
- **B+2 (+305 V):** second 8 µF capacitor after the filter choke, feeding both
  the output transformer primary and the 6V6GT screen grid.
- **B+3 (+260 V):** third 8 µF capacitor after a 22 kΩ dropper, feeding both
  12AX7 plates.

A 0.05 µF · 600 V line capacitor sits from the transformer side of the 2 A fuse
to chassis ground, and the layout page draws the AC power switch mounted on the
back of the Tone pot. Neither page prints transformer part numbers, choke
inductance or resistance, resistor wattages, or pot tapers.

## Differences from the 5F2-A

- **Filter supply and choke:** The 5F2 uses a choke and three 8 µF · 450 V
  caps, with the 6V6GT plate and screen both on B+2 (+305 V) and a single
  22 kΩ dropper to B+3 (+260 V). The 5F2-A removes the choke, parallels two
  16 µF · 450 V caps at B+1 for the plate, drops to B+2 with 10 kΩ · 1 W for
  the screen, and keeps 22 kΩ to B+3.
- **V1A cathode bypass:** The 5F2 leaves V1A's 1.5 kΩ cathode unbypassed. The
  5F2-A adds a 25 µF · 25 V bypass capacitor.
- **Tone and volume network:** The 5F2 uses a 250 kΩ Tone pot, includes a
  100 kΩ series resistor after the 0.02 µF coupler, and routes the 500 pF cap
  from V1A's plate to the Tone pot's end lug. The 5F2-A drops the 100 kΩ
  resistor, changes the Tone pot to 1 MΩ, and routes 500 pF from the Tone pot
  to the Volume wiper so treble can bypass the volume control.
- **Printed voltages and part numbers:** The 5F2 drawing prints voltages on
  both pages and omits transformer numbers. The 5F2-A prints transformer
  numbers (66079 power, 265 output) and omits the voltage chart.

## Verification

Fender's `A-EF` pages print +320 / +305 / +260 V on the rails, +150 V on both
12AX7 plates, +1.5 V on both 12AX7 cathodes, and +19 V on the 6V6GT cathode,
with a ±20% measurement notice on page 2. Driving B+1 at 320 V and modelling
the unprinted filter choke as 350 Ω DC resistance reproduces the printed drop
across B+1 to B+2 and lands every compared node within Fender's ±20% notice.
Because the choke resistance is estimated from the printed rail drop rather
than measured from a winding specification, rails carry an internal 8% check
tolerance while tube pins keep the chart's printed ±20%.
