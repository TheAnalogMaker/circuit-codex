# Tube model methodology

How Circuit Codex derives its CC0 tube SPICE models, and why the public-domain
dedication is legitimate.

## The licensing problem these models solve

The widely used tube SPICE model collections (Duncan Amp Pages, Norman Koren's
parameter sets, vendor libraries) are **not** blanket open-licensed — terms are
per-model, embedded in each file. So this project derives its own models from
scratch and dedicates them to the public domain (CC0). Two ingredients make that
clean:

1. **Equations** — we use the Koren model *form* (N. Koren, "Improved vacuum-tube
   models for SPICE simulations", Glass Audio 8(5), 1996). Mathematical methods
   are not copyrightable; we cite the paper as methodology. No Koren *parameter
   values* are used.
2. **Data** — parameters are fitted to tabulated "average characteristics"
   operating points published in tube datasheets (RCA Receiving Tube Manual
   RC-19, 1959). These are facts about the tubes, not creative expression.

Rule for contributors: never copy parameters from an existing model file. Fit
from published curves/tables and document your anchors in the file header.

## Fitting procedure (v0 — anchor-point fits)

Implemented in `pipeline/fit_models.py` (pure Python, deterministic). For each
tube we fix the physically-motivated parameters and solve the remaining ones
exactly against the datasheet anchor:

- `EX = 1.5` — the Child-Langmuir 3/2-power space-charge law exponent.
- `MU` — taken directly from the datasheet amplification factor (for the beam
  power tube, the published grid-1-to-grid-2 mu).
- `KVB` — knee-shaping parameter, set to project defaults (300 V² triodes,
  30 V pentodes). At the anchor region its influence is negligible (for a
  triode at Va=250 V: √(300+250²)/250 = 1.002 — a 0.2 % effect), so it is not
  load-bearing for operating-point verification.
- `KP`, `KG1` (and `KG2`) — solved by bisection so the model reproduces the
  anchor plate current **exactly** and the anchor transconductance through the
  analytic gm/Ia ratio. The rectifier uses a Child's-law diode
  (I = PERV·V^1.5) with perveance fitted to the published tube-drop point.

Every model is then verified in actual ngspice by `pipeline/test_models.py`
(CI gate): anchored currents within 2 %, gm within 5 %.

### Where MU comes from, and what happens when nobody prints it

`MU` is the one parameter a single operating point cannot supply. In this model
form it only ever appears as `Vg2/MU + Vg1`, so at a fixed screen voltage it is a
pure offset that `KG1` absorbs. The order of preference is therefore:

1. **A printed amplification factor**, if the sheet has one. For pentodes that is
   the grid-No.1-to-grid-No.2 factor (EL34 11, EL84 19, EF86 38).
2. **A printed *triode-connection* amplification factor**, where that is all the
   publisher gives — KT66 9.5 (from the sheet's own gm·ra), 7591 16.8, 6SJ7 19.
   This is a substitution, not the same quantity, and every model that makes it
   says so in its header.
3. **Solved from the sheet's own further operating rows**, when a publisher
   prints no amplification factor at all. The 6973 is the case: neither RCA's
   data sheet nor its RC-30 entry prints one, but the sheet tabulates push-pull
   rows at three different screen voltages, and those rows measure it.
   `solve_pentode_mu()` scores candidate MU values by the relative error they
   leave on those rows, with the anchor still solved exactly for each candidate,
   over an analytic bracket (below `Vg2/(EX/(gm/Ia) + |Vg1|)` the tabulated gm is
   unreachable at the tabulated current; above `Vg2/|Vg1|` the anchor is past
   cut-off). A fixed grid scan plus golden-section refinement keeps it
   deterministic. The residuals it leaves are published, per tube, in
   `reference/tubes/<tube>.yaml`.

Never fit MU to an amplifier's measured voltages — that is the same circularity
the calibration-source note below rules out.

### Where KVB comes from

`KVB` is the project default (300 V² triodes, 30 V pentodes) unless the datasheet
itself measures the plate-voltage dependence, because otherwise nothing in the
data constrains it. One pentode qualifies today: the **6SJ7**, whose sheet
tabulates plate current at two plate voltages at the same screen and grid
(250 V → 3.0 mA, 100 V → 2.9 mA). The only plate-voltage term in the model is
`atan(Va/KVB)`, so that pair fixes KVB directly
(`fit_pentode_kvb_from_plate_pair()`, KVB = 8.57). It is worth doing: on the
default the 100 V point would read 8.8 % low, and the fitted value independently
lands the model's plate resistance at 0.60 MΩ against the sheet's printed 0.7 MΩ.

## Mercury-vapour rectifiers (type 83)

One tube in the corpus is not a vacuum device at all. The type 83 is a
**mercury-vapour** rectifier: once its arc strikes, the drop is set by the
ionisation potential of the mercury and stays there, so Child's law — the
space-charge law the 5Y3GT/5U4G/GZ34 models are fitted to — does not describe
it. The datasheets say so directly. RCA prints exactly one characteristic,
"Tube Voltage Drop (Approx.) . . . 15 volts", with no companion current;
General Electric explains why: the tube "is designed to supply d-c current at
essentially constant voltage in spite of rather wide variations in output
current."

The model follows the data rather than the family:

```
I = IREF · exp( (Va − VARC) / VSOFT )
```

- `VARC = 15 V` — the datasheet drop.
- `IREF = 225 mA` — the rated d-c output current, so the model sits *exactly*
  on the datasheet drop at rated current.
- `VSOFT = 0.35 V` — a shaping choice, not a fit. It is the only free number,
  and it is set so the drop stays inside ±1 V of 15 V across the tube's whole
  rated conduction range (14.2 V at a tenth of rated current, 15.5 V at the
  1 A per-plate peak rating). That is the entire claim the datasheet makes; the
  model asserts nothing beyond it.

Because the datasheet quantity is a *drop*, the CI check is inverted for this
class: `test_models.py` drives the rated current, a tenth of it, and the peak
rating, and reads the drop back (2 % at the anchor, ±1 V off-anchor). A
space-charge diode would swing the drop more than tenfold across that span, so
the test genuinely distinguishes the arc from the family it sits beside.

Not modelled: mercury-temperature dependence (the sheets rate 20–60 °C
condensed-mercury), ionisation/deionisation time, and the switching transients
that make these tubes noisy neighbours in practice. This is a d-c
operating-point model, like the rest of `models/`.

## Glow-discharge regulators (type 0A2)

The 0A2 is a cold-cathode gas tube that holds a nearly constant voltage. RCA
prints averages, not a curve: a 151 V drop, and 2 V of change from 5 to 30 mA.
The model is a straight line through those two figures:

```
I = max(0, Va − V0) / RDYN
```

- `RDYN = 2 V / 25 mA = 80 Ω`.
- `V0 = 151 V − 80 Ω × 17.5 mA = 149.6 V`. The sheet gives no current for the
  151 V figure; placing it at the middle of the range is our choice.

`test_models.py` drives 5, 17.5 and 30 mA, reads the drop back, and checks the
2 V change by itself.

Not modelled: starting. A real 0A2 stays dark until it strikes (156 V average,
185 V maximum), while the model conducts from 149.6 V up. It also leaves out
warm-up drift and the oscillation caused by more than 0.1 µF across the tube.
The model is only for a lit tube carrying 5 to 30 mA.

## Known limitations (v0)

- **Anchor-point fits, not full curve fits.** The models are accurate in the
  neighborhood of the datasheet operating point — which is exactly what the
  corpus's DC operating-point verification needs. Large-signal curve shape
  (deep clipping behavior, knee detail) is approximate.
- No grid-current model; no heater model (rated heater assumed).
- Rectifier model is per-plate and ignores sag interaction beyond the V^1.5 law.

## Roadmap (v1 — curve-traced fits) and the calibration-source finding

The original v1 plan — trace the datasheet plate-characteristic family and
least-squares fit all parameters — hit a real metrology problem when first
attempted (2026-07-18, 12AX7): **RCA's average plate characteristics chart
(92CM-6879) disagrees with RCA's own tabulated typical operation by roughly
2×.** Reading the chart at Va=250 V, Vg=−2 V gives ~0.5–0.85 mA; the tabulated
datasheet point (the v0 anchor) says 1.2 mA. Fender's printed amp voltage
charts side with the tabulated value — measured plate voltages imply tube
currents at or above the tabulated point, never down at the chart-family
level. Fitting v1 to that plate family would therefore make every amp verify
*worse* against the factory charts.

v1 therefore needs a calibration-source decision before any fitting:

1. **gm/rp/µ curves** (92CM-6880: gm vs Vg at Eb=100/200/300) + the tabulated
   point — constrains voltage-dependence without inheriting the plate-family
   offset. Likely the right primary source.
2. Cross-manufacturer plate families (GE/Sylvania/Mullard ECC83) to see
   whether the RCA chart is the outlier.
3. Never calibrate to the amp charts we verify against (circular).

Resolution (2026-07-18): the calibration study (reference/studies/
12ax7-calibration.md) confirmed four-manufacturer unanimity on the tabulated
points and identified the RCA plate graph as the outlier. The **two-point fit
is now the standard for the 12AX7** (both tabulated operating points held;
KP/KG1/KVB fitted, MU/EX fixed). Other tubes remain single-anchor fits until
they justify the same treatment. Known residual: gm at 100 V reads ~36 % low —
an inherent single-exponent Koren limit; plate current is exact at both
points.

## Verifying locally

```
python3 pipeline/fit_models.py   # regenerate models/*.inc (deterministic)
python3 pipeline/test_models.py  # ngspice anchor verification
```

ngspice ≥ 39 required (`brew install ngspice` / `apt-get install ngspice`).
