# Circuit Codex

**An open, machine-readable archive of the circuits that made electric guitar.**

Every classic amplifier circuit — redrawn as a clean KiCad schematic, simulated in
ngspice and compared with published voltage charts, tagged with structured metadata, and
connected to its ancestors and descendants in a navigable lineage graph
(5F6-A → JTM45 → 1959 → 2204 …).

An [Analog Maker](https://theanalogmaker.com) project, live at
**[circuitcodex.com](https://circuitcodex.com)**. Guitar-pedal circuits are on the
roadmap once the amp corpus is established.

**Status: live — [circuitcodex.com](https://circuitcodex.com).** The homepage
stat block is generated from this repository at deploy time (circuit count,
comparison count, CC0 tube models, history-tier rows). Do not restate those
numbers here — they rot the first time a circuit lands. Every documented amp
carries a redrawn KiCad schematic, an ngspice netlist, structured metadata, and a
circuit walkthrough, and most carry a redrawn board-layout diagram. Each page
states separately whether the drawings agree, whether the voltages match published
figures, whether it was compared line by line with the factory drawing (an AI-assisted review), and
who has built or measured one. It is a reference and may contain errors. Browse the live corpus at
[circuitcodex.com](https://circuitcodex.com).

## Principles

1. **Redrawn, never scanned.** Every schematic and board diagram is drawn again from
   facts read in published sources: component values, connections and voltages. Most are the
   makers' own factory drawings, and each circuit lists what it used. No source drawing is
   scanned, traced or reproduced.
2. **Circuit-number-first naming.** Circuits are identified by their designation
   (`5e3`, `jtm45`, `ab763`); maker names appear only descriptively ("Tweed
   Deluxe-style"). This project is not affiliated with or endorsed by any amplifier
   manufacturer.
3. **Say what was checked, and what was not.** Each check is shown on its own; there is
   no single grade, because drawings that all agree can still share a mistake.
4. **Open forever.** The archive is free. The data stays free. See Licensing.

## Repository layout

```
amps/<id>/          one directory per circuit
  schematic.kicad_sch   redrawn KiCad schematic
  netlist.cir           ngspice netlist (references models/)
  meta.yaml             era, tubes, topology tags, lineage edges  → docs/schema.md
  voltages.yaml         published chart vs simulated operating point
  notes.md              history + circuit walkthrough
models/             tube SPICE models, freshly derived from datasheet curves (CC0)
pipeline/           validation + rendering tooling (Python)
docs/               schema and process documentation
```

## Licensing

- **Code** (`pipeline/`, site, CI): [MIT](LICENSE)
- **Circuit data** (`amps/`): [CC-BY-SA 4.0](amps/LICENSE.md)
- **Tube models** (`models/`): [CC0 1.0](models/LICENSE.md) — to our knowledge the first
  explicitly open-licensed tube SPICE model set
- **Third-party software** the site serves (KiCanvas, Pagefind):
  [their own licences](site/public/vendor/LICENSES.txt)

## Contributing

Contributions are welcome from day one — see [CONTRIBUTING.md](CONTRIBUTING.md).
The short version: redraw from facts (attested in your PR), follow the naming rules,
sign off your commits (DCO). Never claim a
check that did not happen.

## Safety

Tube amplifiers operate at lethal voltages (350 V+), and filter capacitors hold charge
long after power-off. This archive documents circuits for study; if you build or open
an amplifier, learn high-voltage safety practice first. The authors accept no liability
for use of this information.
