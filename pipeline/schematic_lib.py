#!/usr/bin/env python3
"""Reusable KiCad schematic authoring library for Circuit Codex.

Self-contained symbol set (lib "cx", CC-BY-SA — no external dependencies) plus
a builder with composable amp idioms (shunt RC, plate load to rail, series
parts, tube helpers). Per-amp generators (draw_5e3.py, draw_5f6a.py, …) become
short declarative layouts instead of coordinate soup.

Conventions: schematic space, mm, +Y down. A symbol pin at (sx, sy) lands at
(x + sx, y - sy) for rotation 0.

Sheet furniture (added 2026-08-08). Every element is recorded as a small
(kind, points, extra) tuple rather than a finished string, so `write()` can do
three things no earlier version could:

* **Title block.** The corpus shipped 34 sheets whose title block was empty —
  "Title:" blank, "Date:" blank, default "Sheet /" furniture — which reads as
  an unfinished drawing. `write()` now reads the amp's own `meta.yaml` and
  emits a real `(title_block …)`: Title = designation + style, Company =
  Circuit Codex, Date = the verification (or added) date, Rev = the
  verification status.

* **A sheet that fits the drawing.** KiCanvas's default view is
  `zoom_to_page()` — it frames the *paper*, not the ink. A 150 × 110 mm circuit
  on a fixed A3 sheet therefore opened as a postage stamp. `write()` measures
  the drawing (symbol bodies, pins, property text, labels, free text), then
  emits `(paper "User" w h)` sized to it, translating the content to sit at a
  fixed margin. The bottom 34 mm strip is reserved: that is where KiCad's
  worksheet draws the title block, and nothing may be laid into it.

* **A notes band.** Prose annotations used to be placed by hand at whatever
  coordinate looked free when the amp was drawn, and a later edit routinely
  pushed live circuitry under them. `note()` queues prose instead; `write()`
  word-wraps it into a reserved band below the circuit, clear of everything.
"""
from __future__ import annotations

import math
import re
import uuid
from pathlib import Path

FONT = "(effects (font (size 1.27 1.27)))"
FONT_L = "(effects (font (size 1.27 1.27)) (justify left))"
FONT_HIDDEN = "(effects (font (size 1.27 1.27)) hide)"
# The symbol property a valve carries when its draw script states the datasheet
# unit the section draws (`s.triode("V1A", "12AX7", …, unit=2)`). It is data
# about the DRAWING — which half of the bottle this symbol is — and a gate
# that compares the sheet to the board (verify_sheet_vs_board.py) needs it
# from the sheet, not from the script that drew it. Hidden, so it renders
# nowhere; a sheet drawn without `unit=` carries no such property and is
# byte-identical to what it was before this existed.
UNIT_PROPERTY = "Basing_unit"

# Outline weight is decided per SHEET, not per symbol (see `ink_width()`), so
# the library is built once with a token where the width goes and stamped at
# emit time. A drawing twice the paper size is fitted into the same viewer box
# and must carry twice the line to render the same on screen — which is also
# what ISO 128 says about line groups and paper size.
_W = "@W@"
_STROKE = f'(stroke (width {_W}) (type default)) (fill (type none))'


# ---------------------------------------------------------------------------
# Element ids
# ---------------------------------------------------------------------------
# KiCad wants a uuid on every element. Minting them with uuid4 made the drawing
# irreproducible: two runs of the same unchanged script produced two different
# files, so a regeneration of the 5E3 rewrote 182 lines, every one of them a
# uuid. That is why the corpus could never gate the committed sheets against
# their own generators the way it gates models/ and loadlines.yaml — the drift
# check would have failed on every run.
#
# The ids are now content-derived: uuid5 over the sheet's amp id and the
# element's emission order, both pure functions of the drawing. Same drawing,
# same file, byte for byte; a changed drawing moves only the lines that changed.
# `write()` reseeds per sheet, so ids never depend on what else ran first.
_UUID_NS = uuid.NAMESPACE_URL
_uuid_seed = "circuit-codex"
_uuid_n = 0


def _seed_uuids(seed: str) -> None:
    """Restart the id sequence for one sheet."""
    global _uuid_seed, _uuid_n
    _uuid_seed = seed
    _uuid_n = 0


def _u() -> str:
    global _uuid_n
    _uuid_n += 1
    return str(uuid.uuid5(_UUID_NS, f"circuitcodex:{_uuid_seed}:{_uuid_n}"))


def _poly(pts: str) -> str:
    return f"(polyline (pts {pts}) {_STROKE})"


def _arc(sx: float, sy: float, mx: float, my: float, ex: float, ey: float) -> str:
    return (f"(arc (start {sx:g} {sy:g}) (mid {mx:g} {my:g}) "
            f"(end {ex:g} {ey:g}) {_STROKE})")


def _coil_v(cx: float, y0: float, y1: float, n: int, side: int) -> str:
    """`n` semicircular turns stacked from y0 to y1 on the vertical line x=cx,
    bulging to `side` (+1 right, −1 left). Symbol space, +Y up."""
    step = (y1 - y0) / n
    r = abs(step) / 2
    return "\n        ".join(
        _arc(cx, y0 + i * step, cx + side * r, y0 + (i + 0.5) * step,
             cx, y0 + (i + 1) * step)
        for i in range(n))


def _coil_h(cy: float, x0: float, x1: float, n: int, side: int) -> str:
    """`n` semicircular turns along the horizontal line y=cy, bulging to
    `side` (+1 up, −1 down)."""
    step = (x1 - x0) / n
    r = abs(step) / 2
    return "\n        ".join(
        _arc(x0 + i * step, cy, x0 + (i + 0.5) * step, cy + side * r,
             x0 + (i + 1) * step, cy)
        for i in range(n))


def _pin(kind: str, x: float, y: float, rot: int, length: float, name: str, num: str) -> str:
    return (f'(pin {kind} line (at {x:g} {y:g} {rot}) (length {length:g}) '
            f'(name "{name}" {FONT}) (number "{num}" {FONT}))')


# Iron-core furniture shared by the three transformers: two parallel core
# laminations between the windings, so a reader can tell a transformer from a
# relay coil at a glance. Half-gap 0.762 mm, drawn the full winding height.
# The tweed 8087-family power transformer brings out a BIAS TAP on the HT
# winding, between one end and the centre tap (the layouts letter that lead
# RED-BLUE), and the bias rectifier hangs on it — never on a rectifier plate.
# It is an OPTIONAL pin 6 on cx:PT: a draw script asks for it
# (`s.pt(..., tap=True)`) and only that sheet's library carries the pin, so a
# sheet drawn without it is byte-identical to what it was before the pin
# existed. The contract tables below (SYM_EXTENTS, SYM_PINS) are built WITH
# it, so the lint and the wire-cutting know every pin a sheet may carry; the
# tap lies inside the symbol's existing box, so no extent moves.
PT_TAP_GFX = _poly("(xy 6.35 2.54) (xy 2.286 2.54)")
PT_TAP_PIN = _pin("passive", 8.89, 2.54, 180, 2.54, "HT_TAP", "6")

# A heater winding whose centre tap is grounded INSIDE the transformer, with
# no lead brought out — the AB763 Twin's TR1, which the C-FD schematic letters
# "INTERNAL GROUND". Drawn as GRAPHICS ONLY on cx:PT, below the HT secondary:
# the winding, its two ends as short stubs, and the centre tap dropping to an
# open-triangle ground, all inside the symbol. It carries NO pin: there is no
# lead, so there is no terminal, no wire and no GND label, and the sheet's
# nets are exactly what they were. Optional like the bias tap
# (`s.pt(..., heater_ct="internal")`); a sheet drawn without it is
# byte-identical. Not in LIB, the extents table: it hangs below the box every
# other sheet's PT reserves, and putting it there would move their placement.
# check_schematics measures it from the sheet's own lib_symbols.
PT_HCT_GFX = "\n        ".join([
    _poly("(xy -0.762 -7.62) (xy -0.762 -15.24)"),          # the core, carried down
    _poly("(xy 0.762 -7.62) (xy 0.762 -15.24)"),
    _coil_v(2.286, -7.62, -15.24, 2, +1),                    # the 6.3 V winding
    _poly("(xy 2.286 -7.62) (xy 6.35 -7.62)"),               # its two ends
    _poly("(xy 2.286 -15.24) (xy 6.35 -15.24)"),
    _poly("(xy 2.286 -11.43) (xy 5.588 -11.43) (xy 5.588 -12.446)"),  # the tap
    _poly("(xy 4.699 -12.446) (xy 6.477 -12.446) (xy 5.588 -13.589) "
          "(xy 4.699 -12.446)"),                             # open-triangle ground
])


def _core_v(half_h: float) -> str:
    return "\n        ".join(
        _poly(f"(xy {x:g} {-half_h:g}) (xy {x:g} {half_h:g})")
        for x in (-0.762, 0.762))


_LIB_TEMPLATE = f"""  (lib_symbols
    (symbol "cx:R" (pin_numbers hide) (pin_names hide) (in_bom yes) (on_board yes)
      (property "Reference" "R" (at 2.54 1.27 0) {FONT})
      (property "Value" "R" (at 2.54 -1.27 0) {FONT})
      (symbol "R_0_1" (rectangle (start -1.016 -2.54) (end 1.016 2.54) {_STROKE}))
      (symbol "R_1_1"
        {_pin("passive", 0, 3.81, 270, 1.27, "~", "1")}
        {_pin("passive", 0, -3.81, 90, 1.27, "~", "2")}))
    (symbol "cx:C" (pin_numbers hide) (pin_names hide) (in_bom yes) (on_board yes)
      (property "Reference" "C" (at 2.54 1.27 0) {FONT})
      (property "Value" "C" (at 2.54 -1.27 0) {FONT})
      (symbol "C_0_1"
        {_poly("(xy -2.032 0.762) (xy 2.032 0.762)")}
        {_poly("(xy -2.032 -0.762) (xy 2.032 -0.762)")})
      (symbol "C_1_1"
        {_pin("passive", 0, 3.81, 270, 3.048, "~", "1")}
        {_pin("passive", 0, -3.81, 90, 3.048, "~", "2")}))
    (symbol "cx:DUALCAN" (pin_numbers hide) (pin_names hide) (in_bom yes) (on_board yes)
      (property "Reference" "C" (at 2.54 1.27 0) {FONT})
      (property "Value" "C" (at 2.54 -1.27 0) {FONT})
      (symbol "DUALCAN_0_1"
        {_poly("(xy -3.556 0.762) (xy -1.524 0.762)")}
        {_poly("(xy 1.524 0.762) (xy 3.556 0.762)")}
        {_poly("(xy -3.556 -0.762) (xy 3.556 -0.762)")})
      (symbol "DUALCAN_1_1"
        {_pin("passive", -2.54, 3.81, 270, 3.048, "A", "1")}
        {_pin("passive", 2.54, 3.81, 270, 3.048, "B", "2")}
        {_pin("passive", 0, -3.81, 90, 3.048, "COM", "3")}))
    (symbol "cx:CONN3" (pin_numbers hide) (pin_names hide) (in_bom yes) (on_board yes)
      (property "Reference" "MS" (at 0 -6.35 0) {FONT})
      (property "Value" "inlet" (at 0 -8.89 0) {FONT})
      (symbol "CONN3_0_1"
        (rectangle (start -5.715 -2.54) (end 5.715 2.54) {_STROKE})
        (circle (center -3.81 0) (radius 0.635) {_STROKE})
        (circle (center 0 0) (radius 0.635) {_STROKE})
        (circle (center 3.81 0) (radius 0.635) {_STROKE}))
      (symbol "CONN3_1_1"
        {_pin("passive", -3.81, 5.08, 270, 2.54, "1", "1")}
        {_pin("passive", 0, 5.08, 270, 2.54, "2", "2")}
        {_pin("passive", 3.81, 5.08, 270, 2.54, "3", "3")}))
    (symbol "cx:POT" (pin_numbers hide) (pin_names hide) (in_bom yes) (on_board yes)
      (property "Reference" "VR" (at 2.54 1.27 0) {FONT})
      (property "Value" "POT" (at 2.54 -1.27 0) {FONT})
      (symbol "POT_0_1"
        (rectangle (start -1.016 -2.54) (end 1.016 2.54) {_STROKE})
        {_poly("(xy 3.302 0) (xy 1.778 0.762) (xy 1.778 -0.762) (xy 3.302 0)")})
      (symbol "POT_1_1"
        {_pin("passive", 0, 3.81, 270, 1.27, "1", "1")}
        {_pin("passive", 0, -3.81, 90, 1.27, "3", "3")}
        {_pin("passive", 5.08, 0, 180, 1.778, "W", "2")}))
    (symbol "cx:TRIODE" (pin_numbers hide) (pin_names hide) (in_bom yes) (on_board yes)
      (property "Reference" "V" (at 6.35 5.08 0) {FONT})
      (property "Value" "triode" (at 6.35 2.54 0) {FONT})
      (symbol "TRIODE_0_1"
        (circle (center 0 0) (radius 5.08) {_STROKE})
        {_poly("(xy -2.794 1.905) (xy 2.794 1.905)")}
        {_poly("(xy 0 1.905) (xy 0 5.08)")}
        {_poly("(xy -2.286 0) (xy -1.27 0)")}
        {_poly("(xy -0.508 0) (xy 0.508 0)")}
        {_poly("(xy 1.27 0) (xy 2.286 0)")}
        {_poly("(xy -1.651 -1.143) (xy -1.651 -1.905) (xy 1.651 -1.905) (xy 1.651 -1.143)")}
        {_poly("(xy 0 -1.905) (xy 0 -5.08)")}
        {_poly("(xy -1.905 -4.064) (xy -0.762 -2.667)")}
        {_poly("(xy 0.762 -2.667) (xy 1.905 -4.064)")})
      (symbol "TRIODE_1_1"
        {_pin("passive", 0, 7.62, 270, 2.54, "P", "1")}
        {_pin("input", -7.62, 0, 0, 5.334, "G", "2")}
        {_pin("passive", 0, -7.62, 90, 2.54, "K", "3")}))
    (symbol "cx:PENTODE" (pin_numbers hide) (pin_names hide) (in_bom yes) (on_board yes)
      (property "Reference" "V" (at 6.35 6.35 0) {FONT})
      (property "Value" "pentode" (at 6.35 3.81 0) {FONT})
      (symbol "PENTODE_0_1"
        (circle (center 0 0) (radius 5.08) {_STROKE})
        {_poly("(xy -2.794 3.048) (xy 2.794 3.048)")}
        {_poly("(xy 0 3.048) (xy 0 5.08)")}
        {_poly("(xy -2.286 1.397) (xy -1.27 1.397)")}
        {_poly("(xy -0.508 1.397) (xy 0.508 1.397)")}
        {_poly("(xy 1.27 1.397) (xy 2.286 1.397)")}
        {_poly("(xy 2.286 0.635) (xy 2.286 1.397)")}
        {_poly("(xy -2.286 -0.635) (xy -1.27 -0.635)")}
        {_poly("(xy -0.508 -0.635) (xy 0.508 -0.635)")}
        {_poly("(xy 1.27 -0.635) (xy 2.286 -0.635)")}
        {_poly("(xy -1.651 -2.032) (xy -1.651 -2.794) (xy 1.651 -2.794) (xy 1.651 -2.032)")}
        {_poly("(xy 0 -2.794) (xy 0 -5.08)")}
        {_poly("(xy -1.905 -4.572) (xy -0.762 -3.302)")}
        {_poly("(xy 0.762 -3.302) (xy 1.905 -4.572)")})
      (symbol "PENTODE_1_1"
        {_pin("passive", 0, 7.62, 270, 2.54, "P", "1")}
        {_pin("input", -7.62, -0.635, 0, 5.334, "G1", "2")}
        {_pin("passive", 7.62, 0.635, 180, 5.334, "G2", "3")}
        {_pin("passive", 0, -7.62, 90, 2.54, "K", "4")}))
    (symbol "cx:DIODE_TUBE" (pin_numbers hide) (pin_names hide) (in_bom yes) (on_board yes)
      (property "Reference" "V" (at 6.35 5.08 0) {FONT})
      (property "Value" "diode" (at 6.35 2.54 0) {FONT})
      (symbol "DIODE_TUBE_0_1"
        {_poly("(xy -2.794 1.905) (xy 2.794 1.905)")}
        {_poly("(xy 0 1.905) (xy 0 5.08)")}
        {_poly("(xy 0 -0.635) (xy 0 -5.08)")})
      (symbol "DIODE_TUBE_1_1"
        {_pin("passive", 0, 7.62, 270, 2.54, "A", "1")}
        {_pin("passive", 0, -7.62, 90, 2.54, "K", "2")}))
    (symbol "cx:DIODE_SS" (pin_numbers hide) (pin_names hide) (in_bom yes) (on_board yes)
      (property "Reference" "D" (at 0 3.175 0) {FONT})
      (property "Value" "diode" (at 0 -3.175 0) {FONT})
      (symbol "DIODE_SS_0_1"
        {_poly("(xy -1.905 1.27) (xy -1.905 -1.27) (xy 1.27 0) (xy -1.905 1.27)")}
        {_poly("(xy 1.27 1.27) (xy 1.27 -1.27)")})
      (symbol "DIODE_SS_1_1"
        {_pin("passive", -5.08, 0, 0, 3.175, "A", "1")}
        {_pin("passive", 5.08, 0, 180, 3.81, "K", "2")}))
    (symbol "cx:CHOKE" (pin_numbers hide) (pin_names hide) (in_bom yes) (on_board yes)
      (property "Reference" "L" (at -5.08 5.08 0) {FONT})
      (property "Value" "CHOKE" (at 0 0 0) {FONT})
      (symbol "CHOKE_0_1"
        {_poly("(xy -5.08 0) (xy -3.81 0)")}
        {_poly("(xy 3.81 0) (xy 5.08 0)")}
        {_coil_h(0, -3.81, 3.81, 4, +1)}
        {_poly("(xy -4.318 -0.762) (xy 4.318 -0.762)")}
        {_poly("(xy -4.318 -1.397) (xy 4.318 -1.397)")})
      (symbol "CHOKE_1_1"
        {_pin("passive", -7.62, 0, 0, 2.54, "1", "1")}
        {_pin("passive", 7.62, 0, 180, 2.54, "2", "2")}))
    (symbol "cx:OT_SE" (pin_numbers hide) (pin_names hide) (in_bom yes) (on_board yes)
      (property "Reference" "T" (at -6.35 10.16 0) {FONT})
      (property "Value" "OT" (at 0 0 0) {FONT})
      (symbol "OT_SE_0_1"
        {_core_v(5.08)}
        {_poly("(xy -6.35 2.54) (xy -2.286 2.54)")}
        {_poly("(xy -6.35 -2.54) (xy -2.286 -2.54)")}
        {_coil_v(-2.286, 2.54, -2.54, 4, -1)}
        {_poly("(xy 6.35 2.54) (xy 2.286 2.54)")}
        {_poly("(xy 6.35 -2.54) (xy 2.286 -2.54)")}
        {_coil_v(2.286, 2.54, -2.54, 2, +1)})
      (symbol "OT_SE_1_1"
        {_pin("passive", -8.89, 2.54, 0, 2.54, "PRI_P", "1")}
        {_pin("passive", -8.89, -2.54, 0, 2.54, "PRI_B", "2")}
        {_pin("passive", 8.89, 2.54, 180, 2.54, "SEC_H", "3")}
        {_pin("passive", 8.89, -2.54, 180, 2.54, "SEC_C", "4")}))
    (symbol "cx:OT_PP" (pin_numbers hide) (pin_names hide) (in_bom yes) (on_board yes)
      (property "Reference" "T" (at -6.35 12.7 0) {FONT})
      (property "Value" "OT" (at 0 0 0) {FONT})
      (symbol "OT_PP_0_1"
        {_core_v(7.62)}
        {_poly("(xy -6.35 5.08) (xy -2.286 5.08)")}
        {_poly("(xy -6.35 0) (xy -2.286 0)")}
        {_poly("(xy -6.35 -5.08) (xy -2.286 -5.08)")}
        {_coil_v(-2.286, 5.08, 0, 2, -1)}
        {_coil_v(-2.286, 0, -5.08, 2, -1)}
        {_poly("(xy 6.35 2.54) (xy 2.286 2.54)")}
        {_poly("(xy 6.35 -2.54) (xy 2.286 -2.54)")}
        {_coil_v(2.286, 2.54, -2.54, 2, +1)})
      (symbol "OT_PP_1_1"
        {_pin("passive", -8.89, 5.08, 0, 2.54, "PRI_A", "1")}
        {_pin("passive", -8.89, 0, 0, 2.54, "CT", "2")}
        {_pin("passive", -8.89, -5.08, 0, 2.54, "PRI_B", "3")}
        {_pin("passive", 8.89, 2.54, 180, 2.54, "SEC_H", "4")}
        {_pin("passive", 8.89, -2.54, 180, 2.54, "SEC_C", "5")}))
    (symbol "cx:PT" (pin_numbers hide) (pin_names hide) (in_bom yes) (on_board yes)
      (property "Reference" "T" (at -6.35 12.7 0) {FONT})
      (property "Value" "PT" (at 0 0 0) {FONT})
      (symbol "PT_0_1"
        {_core_v(7.62)}
        {_poly("(xy -6.35 5.08) (xy -2.286 5.08)")}
        {_poly("(xy -6.35 -5.08) (xy -2.286 -5.08)")}
        {_coil_v(-2.286, 5.08, -5.08, 4, -1)}
        {_poly("(xy 6.35 5.08) (xy 2.286 5.08)")}
        {_poly("(xy 6.35 0) (xy 2.286 0)")}
        @PT_TAP_GFX@
        @PT_HCT_GFX@
        {_poly("(xy 6.35 -5.08) (xy 2.286 -5.08)")}
        {_coil_v(2.286, 5.08, 0, 2, +1)}
        {_coil_v(2.286, 0, -5.08, 2, +1)})
      (symbol "PT_1_1"
        {_pin("passive", -8.89, 5.08, 0, 2.54, "PRI_1", "1")}
        {_pin("passive", -8.89, -5.08, 0, 2.54, "PRI_2", "2")}
        {_pin("passive", 8.89, 5.08, 180, 2.54, "HT_A", "3")}
        {_pin("passive", 8.89, 0, 180, 2.54, "HT_CT", "4")}
        @PT_TAP_PIN@
        {_pin("passive", 8.89, -5.08, 180, 2.54, "HT_B", "5")}))
    (symbol "cx:JACK" (pin_numbers hide) (pin_names hide) (in_bom yes) (on_board yes)
      (property "Reference" "J" (at 3.81 5.08 0) {FONT})
      (property "Value" "jack" (at 3.81 2.54 0) {FONT})
      (symbol "JACK_0_1"
        (circle (center 3.175 0) (radius 2.54) {_STROKE})
        {_poly("(xy -2.54 2.54) (xy 0.635 2.54)")}
        {_poly("(xy -2.54 -2.54) (xy 1.905 -2.54)")}
        {_poly("(xy 1.905 -2.54) (xy 1.905 -1.016)")})
      (symbol "JACK_1_1"
        {_pin("passive", -5.08, 2.54, 0, 2.54, "T", "1")}
        {_pin("passive", -5.08, -2.54, 0, 2.54, "S", "2")}))
    (symbol "cx:SWITCH" (pin_numbers hide) (pin_names hide) (in_bom yes) (on_board yes)
      (property "Reference" "SW" (at 0 4.445 0) {FONT})
      (property "Value" "SW" (at 0 -4.445 0) {FONT})
      (symbol "SWITCH_0_1"
        (circle (center -2.54 0) (radius 0.635) {_STROKE})
        (circle (center 2.54 0) (radius 0.635) {_STROKE})
        {_poly("(xy -2.032 0.381) (xy 2.286 2.286)")})
      (symbol "SWITCH_1_1"
        {_pin("passive", -5.08, 0, 0, 1.905, "1", "1")}
        {_pin("passive", 5.08, 0, 180, 1.905, "2", "2")}))
    (symbol "cx:FUSE" (pin_numbers hide) (pin_names hide) (in_bom yes) (on_board yes)
      (property "Reference" "F" (at 0 3.81 0) {FONT})
      (property "Value" "fuse" (at 0 -3.81 0) {FONT})
      (symbol "FUSE_0_1"
        (rectangle (start -2.54 -1.016) (end 2.54 1.016) {_STROKE})
        {_poly("(xy -2.54 0) (xy 2.54 0)")})
      (symbol "FUSE_1_1"
        {_pin("passive", -5.08, 0, 0, 2.54, "1", "1")}
        {_pin("passive", 5.08, 0, 180, 2.54, "2", "2")}))
    (symbol "cx:LAMP" (pin_numbers hide) (pin_names hide) (in_bom yes) (on_board yes)
      (property "Reference" "PL" (at 4.44 2.54 0) {FONT})
      (property "Value" "lamp" (at 4.44 -2.54 0) {FONT})
      (symbol "LAMP_0_1"
        (circle (center 0 0) (radius 2.54) {_STROKE})
        {_poly("(xy -1.796 -1.796) (xy 1.796 1.796)")}
        {_poly("(xy -1.796 1.796) (xy 1.796 -1.796)")})
      (symbol "LAMP_1_1"
        {_pin("passive", 0, 5.08, 270, 2.54, "1", "1")}
        {_pin("passive", 0, -5.08, 90, 2.54, "2", "2")}))
    (symbol "cx:TANK" (pin_numbers hide) (pin_names hide) (in_bom yes) (on_board yes)
      (property "Reference" "RT" (at -7.62 8.89 0) {FONT})
      (property "Value" "tank" (at 0 0 0) {FONT})
      (symbol "TANK_0_1"
        (rectangle (start -7.62 -5.08) (end 7.62 5.08) {_STROKE})
        {_poly("(xy -5.08 2.54) (xy -3.81 3.556) (xy -2.54 1.524) (xy -1.27 3.556) "
               "(xy 0 1.524) (xy 1.27 3.556) (xy 2.54 1.524) (xy 3.81 3.556) (xy 5.08 2.54)")}
        {_poly("(xy -5.08 -2.54) (xy -3.81 -1.524) (xy -2.54 -3.556) (xy -1.27 -1.524) "
               "(xy 0 -3.556) (xy 1.27 -1.524) (xy 2.54 -3.556) (xy 3.81 -1.524) (xy 5.08 -2.54)")})
      (symbol "TANK_1_1"
        {_pin("passive", -10.16, 2.54, 0, 2.54, "IN_H", "1")}
        {_pin("passive", -10.16, -2.54, 0, 2.54, "IN_C", "2")}
        {_pin("passive", 10.16, 2.54, 180, 2.54, "OUT_H", "3")}
        {_pin("passive", 10.16, -2.54, 180, 2.54, "OUT_C", "4")}))
    (symbol "cx:OPTO" (pin_numbers hide) (pin_names hide) (in_bom yes) (on_board yes)
      (property "Reference" "U" (at 5.08 5.08 0) {FONT})
      (property "Value" "opto" (at 5.08 -5.08 0) {FONT})
      (symbol "OPTO_0_1"
        (rectangle (start -3.81 -3.81) (end 3.81 3.81) {_STROKE})
        (circle (center -1.905 0) (radius 1.016) {_STROKE})
        {_poly("(xy 0.635 -1.905) (xy 3.048 1.905)")}
        {_poly("(xy 3.048 1.905) (xy 2.286 1.397)")}
        {_poly("(xy 3.048 1.905) (xy 2.667 2.286)")})
      (symbol "OPTO_1_1"
        {_pin("passive", -6.35, 2.54, 0, 2.54, "L1", "1")}
        {_pin("passive", -6.35, -2.54, 0, 2.54, "L2", "2")}
        {_pin("passive", 6.35, 2.54, 180, 2.54, "P1", "3")}
        {_pin("passive", 6.35, -2.54, 180, 2.54, "P2", "4")})))
"""


# ---------------------------------------------------------------------------
# Library extensions — symbols a sheet carries only when it places one
# ---------------------------------------------------------------------------
# Every sheet embeds the whole library above, so adding a symbol to it rewrites
# all forty-odd committed drawings under the drift gate for the sake of the one
# amp that needs it. A part this corpus draws on one sheet lives here instead,
# and `write()` appends it only when the drawing places it. The extents and
# pin tables below are built over BOTH sets, so placement and the lint know an
# extension symbol exactly as they know a base one.
#
# cx:POT_TAP — a potentiometer with a fixed tap on its element, the 6G6-B's
# Normal-channel Treble control ("350K-70K TAP" on the E-FB sheet). Four
# connections: 1 and 3 are the track ends as on cx:POT, 2 the wiper (right),
# and 4 the TAP, brought out on the left below centre — nearer pin 3, which is
# where a 70 k tap on a 350 k element sits. The lead into the element ends in
# a short bar so a tap is never mistaken for a second wiper.
#
# cx:JACK_SW — a quarter-inch jack with its normalling (shunt) contact: the
# spring that rests on the tip with nothing plugged in and lifts off when a
# plug goes in. cx:JACK's two pins keep their numbers (1 = T tip, 2 = S
# sleeve), so every table keyed on them carries over; 3 = N is the contact,
# brought out between them and drawn as an arrow up onto the tip line, the way
# the Fender sheets draw it. The 5F10 (F-EF) returns its 6AT6 grid to ground
# through jack 1's contact and has no grid leak, which is what this symbol is
# for: verify_schematic_nets.py treats T-N as one DC node (closed, nothing
# plugged in — the state netlist.cir models), so a grid return drawn through
# it is checked, not captioned.
#
# cx:SP3T and cx:SPDT — one pole of a multi-position switch with every throw
# drawn, for a source whose switch does more than open and close: the B-15S's
# six-pole Bass/Flat/Guitar rotary, its 8/4/2 ohm selector and its polarity
# switch. Pin 1 is the pole; the throws are pins 2, 3(, 4) from top to bottom.
# The blade rests on the middle throw (SP3T) or the top one (SPDT), so place
# the throw the source draws selected there. They are not cx:SWITCH: no DC,
# polarity or winding walk crosses them, and `open_switches` does not take
# them. An unused throw is an open pin and needs its sch_open_pins.yaml line.
_LIB_EXTENSIONS = {
    "POT_TAP": f"""    (symbol "cx:POT_TAP" (pin_numbers hide) (pin_names hide) (in_bom yes) (on_board yes)
      (property "Reference" "VR" (at 2.54 1.27 0) {FONT})
      (property "Value" "POT" (at 2.54 -1.27 0) {FONT})
      (symbol "POT_TAP_0_1"
        (rectangle (start -1.016 -2.54) (end 1.016 2.54) {_STROKE})
        {_poly("(xy 3.302 0) (xy 1.778 0.762) (xy 1.778 -0.762) (xy 3.302 0)")}
        {_poly("(xy -3.302 -1.524) (xy -1.016 -1.524)")}
        {_poly("(xy -1.651 -0.889) (xy -1.651 -2.159)")})
      (symbol "POT_TAP_1_1"
        {_pin("passive", 0, 3.81, 270, 1.27, "1", "1")}
        {_pin("passive", 0, -3.81, 90, 1.27, "3", "3")}
        {_pin("passive", 5.08, 0, 180, 1.778, "W", "2")}
        {_pin("passive", -5.08, -1.524, 0, 1.778, "T", "4")}))""",
    "JACK_SW": f"""    (symbol "cx:JACK_SW" (pin_numbers hide) (pin_names hide) (in_bom yes) (on_board yes)
      (property "Reference" "J" (at 3.81 5.08 0) {FONT})
      (property "Value" "jack" (at 3.81 2.54 0) {FONT})
      (symbol "JACK_SW_0_1"
        (circle (center 3.175 0) (radius 2.54) {_STROKE})
        {_poly("(xy -2.54 2.54) (xy 0.635 2.54)")}
        {_poly("(xy -2.54 -2.54) (xy 1.905 -2.54)")}
        {_poly("(xy 1.905 -2.54) (xy 1.905 -1.016)")}
        {_poly("(xy -2.54 0) (xy -0.635 0) (xy -0.635 2.54)")}
        {_poly("(xy -1.143 1.778) (xy -0.635 2.54) (xy -0.127 1.778)")})
      (symbol "JACK_SW_1_1"
        {_pin("passive", -5.08, 2.54, 0, 2.54, "T", "1")}
        {_pin("passive", -5.08, -2.54, 0, 2.54, "S", "2")}
        {_pin("passive", -5.08, 0, 0, 2.54, "N", "3")}))""",
    "SP3T": f"""    (symbol "cx:SP3T" (pin_numbers hide) (pin_names hide) (in_bom yes) (on_board yes)
      (property "Reference" "SW" (at 0 9.525 0) {FONT})
      (property "Value" "SW" (at 0 7.62 0) {FONT})
      (symbol "SP3T_0_1"
        (circle (center -2.54 0) (radius 0.635) {_STROKE})
        (circle (center 2.54 5.08) (radius 0.635) {_STROKE})
        (circle (center 2.54 0) (radius 0.635) {_STROKE})
        (circle (center 2.54 -5.08) (radius 0.635) {_STROKE})
        {_poly("(xy -1.905 0) (xy 1.905 0)")}
        {_poly("(xy 0.889 0.635) (xy 1.905 0) (xy 0.889 -0.635)")})
      (symbol "SP3T_1_1"
        {_pin("passive", -5.08, 0, 0, 1.905, "P", "1")}
        {_pin("passive", 5.08, 5.08, 180, 1.905, "T1", "2")}
        {_pin("passive", 5.08, 0, 180, 1.905, "T2", "3")}
        {_pin("passive", 5.08, -5.08, 180, 1.905, "T3", "4")}))""",
    "SPDT": f"""    (symbol "cx:SPDT" (pin_numbers hide) (pin_names hide) (in_bom yes) (on_board yes)
      (property "Reference" "SW" (at 0 6.985 0) {FONT})
      (property "Value" "SW" (at 0 5.08 0) {FONT})
      (symbol "SPDT_0_1"
        (circle (center -2.54 0) (radius 0.635) {_STROKE})
        (circle (center 2.54 2.54) (radius 0.635) {_STROKE})
        (circle (center 2.54 -2.54) (radius 0.635) {_STROKE})
        {_poly("(xy -2.091 0.449) (xy 2.091 2.091)")})
      (symbol "SPDT_1_1"
        {_pin("passive", -5.08, 0, 0, 1.905, "P", "1")}
        {_pin("passive", 5.08, 2.54, 180, 1.905, "T1", "2")}
        {_pin("passive", 5.08, -2.54, 180, 1.905, "T2", "3")}))""",
}


# ---------------------------------------------------------------------------
# Line weight — decided by the sheet, not by the symbol
# ---------------------------------------------------------------------------
# The corpus spans 169 mm to 682 mm of paper and every sheet is fitted into the
# SAME viewer box, so a fixed millimetre line weight renders 4x lighter on the
# widest sheet than on the narrowest: the AB763 Twin's outlines came out at
# 0.40 px and its wiring vanished into a haze while its lettering still read.
# A sheet therefore states its own line group, scaled so the ink lands at a
# constant rendered weight — which is also ISO 128's rule (line width follows
# paper size), not a renderer trick.
#
# Two caveats a reader of this file should know:
#   * KiCanvas draws WIRES at its own fixed 0.1524 mm and ignores the width in
#     the file (`WirePainter` uses the renderer state, not `wire.stroke`), so
#     this scales symbol outlines, the tube envelopes and the junction dots —
#     everything the file is actually allowed to weight. Wire weight is a
#     viewer setting, not a corpus one.
#   * text is NOT scaled with it. Lettering is placed against a collision lint
#     tuned to 1.27 mm; growing type on a wide sheet would move every label in
#     the corpus. Weighting the ink is the half of the ratio the file owns.
VIEWER_W, VIEWER_H = 906.0, 725.0   # KiCanvas embed at the published 1440 px width
INK_TARGET_PX = 1.15                # rendered outline weight every sheet aims at
INK_MIN, INK_MAX = 0.30, 0.65       # never lighter than the old 0.254, never heavy
JUNCTION_TARGET_PX = 3.4            # a dot must still read as a dot
JUNCTION_MIN, JUNCTION_MAX = 1.0, 1.7
DEFAULT_INK = 0.30


def fit_scale(width: float, height: float) -> float:
    """px per mm the published viewer renders a `width` x `height` sheet at."""
    return min(VIEWER_W / max(width, 1.0), VIEWER_H / max(height, 1.0))


def ink_width(width: float, height: float) -> float:
    """Symbol-outline weight for a sheet of this paper size, in mm."""
    return round(min(INK_MAX, max(INK_MIN, INK_TARGET_PX / fit_scale(width, height))), 3)


def junction_d(width: float, height: float) -> float:
    """Junction-dot diameter for a sheet of this paper size, in mm."""
    return round(min(JUNCTION_MAX,
                     max(JUNCTION_MIN, JUNCTION_TARGET_PX / fit_scale(width, height))), 3)


def lib_text(width: float = DEFAULT_INK, extras=(), pt_tap: bool = False,
             pt_hct: bool = False) -> str:
    """The symbol library, stamped with one sheet's outline weight.

    `extras` names the library extensions (`_LIB_EXTENSIONS` keys) this sheet
    places; they are appended inside the same `(lib_symbols …)` block, in the
    table's own order. `pt_tap` carries the optional bias-tap pin on cx:PT
    (PT_TAP_PIN). A sheet that uses neither is byte-for-byte what it was
    before either existed. `pt_hct` draws a heater winding whose centre tap is
    grounded inside the transformer (PT_HCT_GFX): graphics, no pin."""
    t = _LIB_TEMPLATE
    t = t.replace("\n        @PT_TAP_GFX@", "\n        " + PT_TAP_GFX if pt_tap else "")
    t = t.replace("\n        @PT_TAP_PIN@", "\n        " + PT_TAP_PIN if pt_tap else "")
    t = t.replace("\n        @PT_HCT_GFX@", "\n        " + PT_HCT_GFX if pt_hct else "")
    base = t.rstrip()
    assert base.endswith(")"), "library template must close (lib_symbols"
    want = [n for n in _LIB_EXTENSIONS if n in set(extras)]
    if want:
        base = base[:-1].rstrip() + "\n" + "\n".join(_LIB_EXTENSIONS[n] for n in want) + ")"
    return (base + "\n").replace(_W, f"{width:g}")


LIB = lib_text(extras=tuple(_LIB_EXTENSIONS), pt_tap=True)   # every pin a sheet MAY carry, for the tables


# ---------------------------------------------------------------------------
# Symbol extents, derived from LIB itself
# ---------------------------------------------------------------------------
# The sheet-fitting and the overlap lint both need to know how much room a
# symbol takes. Reading it out of the library text keeps the two in step: add a
# glyph and its box follows, with no hand-kept table to drift.
_NUM = r"(-?\d+(?:\.\d+)?)"


def _lib_extents(lib_text: str, pins: bool = True) -> dict[str, tuple[float, float, float, float]]:
    out: dict[str, tuple[float, float, float, float]] = {}
    for chunk in lib_text.split('(symbol "cx:')[1:]:
        name = chunk[:chunk.index('"')]
        xs: list[float] = []
        ys: list[float] = []

        def add(x: float, y: float) -> None:
            xs.append(x)
            ys.append(y)

        for m in re.finditer(rf"\(rectangle \(start {_NUM} {_NUM}\) \(end {_NUM} {_NUM}\)", chunk):
            a, b, c, d = (float(g) for g in m.groups())
            add(a, b)
            add(c, d)
        for m in re.finditer(rf"\(circle \(center {_NUM} {_NUM}\) \(radius {_NUM}\)", chunk):
            cx, cy, r = (float(g) for g in m.groups())
            add(cx - r, cy - r)
            add(cx + r, cy + r)
        for m in re.finditer(rf"\(arc \(start {_NUM} {_NUM}\) \(mid {_NUM} {_NUM}\) \(end {_NUM} {_NUM}\)", chunk):
            v = [float(g) for g in m.groups()]
            for i in range(0, 6, 2):
                add(v[i], v[i + 1])
        for m in re.finditer(r"\(polyline \(pts (.*?)\) \(stroke", chunk, re.S):
            for p in re.finditer(rf"\(xy {_NUM} {_NUM}\)", m.group(1)):
                add(float(p.group(1)), float(p.group(2)))
        if pins:
            for m in re.finditer(rf"\(pin \w+ line \(at {_NUM} {_NUM} \d+\)", chunk):
                add(float(m.group(1)), float(m.group(2)))
        if xs:
            out[name] = (min(xs), min(ys), max(xs), max(ys))
    return out


# Two boxes per symbol, for two different questions. SYM_EXTENTS includes the
# pin stubs and answers "how much sheet does this part need"; SYM_BODY is the
# drawn glyph alone and answers "would lettering here print over ink". A tube's
# grid pin reaches 7.6 mm to its left through empty paper — a designator there
# is legible, and treating the pin box as solid would push it needlessly far.
SYM_EXTENTS = _lib_extents(LIB)
SYM_BODY = _lib_extents(LIB, pins=False)


def _lib_pin_points(lib_text: str) -> dict[str, list[tuple[float, float]]]:
    """{symbol name: [(x, y), ...]} — each pin's CONNECTION point in symbol space.

    A KiCad pin's `(at x y angle)` is the end a wire attaches to; the stub is
    drawn from there back toward the body. That point, and only that point, is
    what the connectivity engine matches on."""
    out: dict[str, list[tuple[float, float]]] = {}
    for chunk in lib_text.split('(symbol "cx:')[1:]:
        name = chunk[:chunk.index('"')]
        out[name] = [(float(m.group(1)), float(m.group(2)))
                     for m in re.finditer(
                         rf"\(pin \w+ line \(at {_NUM} {_NUM} \d+\)", chunk)]
    return out


SYM_PINS = _lib_pin_points(LIB)

# Renderer-font metrics, measured rather than assumed. KiCanvas ships KiCad's
# Newstroke font; each glyph's advance is its (right - left) bound over 21,
# and the visitor's browser draws with exactly these numbers, so text can be
# widthed with the same table (extracted from site/public/vendor/kicanvas.js).
# Characters outside the table render as '?' in KiCanvas and are priced as
# one here.
#
# Two rulers, on purpose. PLACEMENT (place_labels / place_captions) measures
# with this true table: aiming with the old flat 0.68-em average under-read
# part lettering by a quarter, which is how a label could meter clean and
# still print through its neighbour on the published render (the 5F6-A RB2
# incident). The GATE's boxes (text_box / label_box below, which
# check_schematics shares) deliberately keep the coarse estimate: re-ruling
# the gate with renderer truth was tried on 2026-08-08 and red-flagged 28 of
# 34 sheets over millimetre-scale abutments that three visual review passes
# had already judged sub-visual — a corpus-wide re-lettering campaign, not a
# lint. The placer aiming true while the gate meters coarse keeps every NEW
# placement honest without indicting the shipped corpus wholesale.
_ADV = {
    "!": 0.476, "\"": 0.762, "#": 1.000, "$": 0.952, "%": 1.143, "&": 1.238,
    "'": 0.476, "(": 0.667, ")": 0.667, "*": 0.762, "+": 1.238, ",": 0.476,
    "-": 1.238, ".": 0.476, "/": 1.048, "0": 0.952, "1": 0.952, "2": 0.952,
    "3": 0.952, "4": 0.952, "5": 0.952, "6": 0.952, "7": 0.952, "8": 0.952,
    "9": 0.952, ":": 0.476, ";": 0.476, "<": 1.238, "=": 1.238, ">": 1.238,
    "?": 0.857, "@": 1.286, "A": 0.857, "B": 1.000, "C": 1.000, "D": 1.000,
    "E": 0.905, "F": 0.857, "G": 1.000, "H": 1.048, "I": 0.476, "J": 0.762,
    "K": 1.000, "L": 0.810, "M": 1.143, "N": 1.048, "O": 1.048, "P": 1.000,
    "Q": 1.048, "R": 1.000, "S": 0.952, "T": 0.762, "U": 1.048, "V": 0.857,
    "W": 1.143, "X": 0.952, "Y": 0.857, "Z": 0.952, "[": 0.667, "\\": 0.667,
    "]": 0.667, "^": 0.571, "_": 0.762, "`": 0.381, "a": 0.905, "b": 0.905,
    "c": 0.857, "d": 0.905, "e": 0.857, "f": 0.571, "g": 0.905, "h": 0.905,
    "i": 0.476, "j": 0.476, "k": 0.810, "l": 0.524, "m": 1.333, "n": 0.905,
    "o": 0.905, "p": 0.905, "q": 0.905, "r": 0.619, "s": 0.810, "t": 0.571,
    "u": 0.905, "v": 0.762, "w": 1.048, "x": 0.810, "y": 0.762, "z": 0.810,
    "{": 0.667, "|": 0.952, "}": 0.667, "~": 0.714, "°": 0.762, "µ": 1.048,
    "·": 0.762, "×": 1.238, " ": 0.600,
}
_ADV_UNKNOWN = 0.857          # KiCanvas substitutes '?' for unknown glyphs


def text_w(t: str, size: float) -> float:
    """Ink width of a string at `size`, per the renderer's own advances."""
    return sum(_ADV.get(c, _ADV_UNKNOWN) for c in t) * size


# Flat averages. CHAR_W is the gate's ruler (see the two-rulers note above):
# tuned to mixed-case prose, it under-reads part lettering, and the gate's
# OVERLAP_MM margin absorbs the residual. PROSE_W (prose really does average
# 0.77 em over this corpus's note lines) budgets the notes-band word wrap,
# whose per-line width is then measured truly.
CHAR_W = 0.68
PROSE_W = 0.77
LINE_H = 1.4

# Where a part's designator/value pair sits when the caller does not say.
# The old single default (2.2, -3.2) was tuned for a resistor and printed the
# value straight through the body of anything wider — every pot's wiper arrow,
# every transformer, every choke in the corpus. Each entry clears its own
# glyph; the fallback still suits R, C and the small two-pin parts.
LABEL_DEFAULT = {
    "POT": (4.4, -3.2),
    "POT_TAP": (4.4, -3.2),
    "PT": (-6.35, -11.9),
    "OT_PP": (-6.35, -11.9),
    "OT_SE": (-6.35, -9.4),
    "CHOKE": (-4.0, -6.4),
    "TANK": (-7.0, -9.4),
    "OPTO": (4.4, -8.0),
    "CONN3": (-5.0, 4.0),
    "JACK": (3.0, -6.6),
    "JACK_SW": (3.0, -6.6),
    "LAMP": (4.4, -5.4),
    "DUALCAN": (4.6, -1.0),
    "TRIODE": (6.0, -6.4),
    "DIODE_TUBE": (6.0, -6.4),
    "PENTODE": (6.2, -7.6),
    "SWITCH": (-3.4, -6.0),
    "SP3T": (-3.4, -10.6),
    "SPDT": (-3.4, -8.0),
    "FUSE": (-3.4, -6.0),
}
LABEL_FALLBACK = (2.2, -3.2)


def text_box(t: str, x: float, y: float, size: float,
             justify: str = "left") -> tuple[float, float, float, float]:
    """Gate-ruler text box (flat CHAR_W estimate — see the two-rulers note)."""
    w = len(t) * CHAR_W * size
    h = LINE_H * size
    x0 = x if justify == "left" else (x - w if justify == "right" else x - w / 2)
    return (x0, y - h / 2, x0 + w, y + h / 2)


def _true_text_box(t: str, x: float, y: float,
                   size: float) -> tuple[float, float, float, float]:
    """Placement-ruler text box: the renderer's own ink width."""
    w = text_w(t, size)
    h = LINE_H * size
    return (x, y - h / 2, x + w, y + h / 2)


def _flag_box(w: float, x: float, y: float,
              rot: int) -> tuple[float, float, float, float]:
    """A `w`-long global-label flag body: it grows away from the connection
    point, opposite the direction the label points."""
    h = LINE_H * 1.27 + 0.8
    rot %= 360
    if rot == 0:
        return (x, y - h / 2, x + w, y + h / 2)
    if rot == 180:
        return (x - w, y - h / 2, x, y + h / 2)
    if rot == 90:                      # reads bottom-to-top: body is above
        return (x - h / 2, y - w, x + h / 2, y)
    return (x - h / 2, y, x + h / 2, y + w)


def label_box(name: str, x: float, y: float, rot: int) -> tuple[float, float, float, float]:
    """Gate-ruler bounding box of a global label."""
    return _flag_box((len(name) + 2) * CHAR_W * 1.27, x, y, rot)


def _true_label_box(name: str, x: float, y: float,
                    rot: int) -> tuple[float, float, float, float]:
    """Placement-ruler flag box: the outline KiCanvas actually draws wraps
    the name's ink plus its furniture (0.375 x size expansion each side and
    the input-shape point, ~2.1 mm together)."""
    return _flag_box(text_w(name, 1.27) + 2.1, x, y, rot)


def _rot_local(sx: float, sy: float, rot: int, mirror: str) -> tuple[float, float]:
    """Symbol-space (sx, sy) -> schematic-space offset from the symbol origin."""
    if mirror == "y":
        sx = -sx
    elif mirror == "x":
        sy = -sy
    rot %= 360
    if rot == 0:
        return (sx, -sy)
    if rot == 90:
        return (-sy, -sx)
    if rot == 180:
        return (-sx, sy)
    return (sy, sx)


def sym_box(lib: str, x: float, y: float, rot: int,
            mirror: str = "", body: bool = False) -> tuple[float, float, float, float]:
    table = SYM_BODY if body else SYM_EXTENTS
    x0, y0, x1, y1 = table.get(lib, (-5.0, -5.0, 5.0, 5.0))
    pts = [_rot_local(a, b, rot, mirror)
           for a in (x0, x1) for b in (y0, y1)]
    return (x + min(p[0] for p in pts), y + min(p[1] for p in pts),
            x + max(p[0] for p in pts), y + max(p[1] for p in pts))


# Two boxes clash when they share this much in BOTH axes. Deliberately TIGHTER
# than check_schematics.OVERLAP_MM (0.8): the placer must aim clear of the
# gate's threshold, not at it, or a 0.85 mm overlap passes here and fails there.
HIT_MM = 0.5


def _hit(a, b) -> bool:
    return (min(a[2], b[2]) - max(a[0], b[0]) >= HIT_MM
            and min(a[3], b[3]) - max(a[1], b[1]) >= HIT_MM)


def _union(boxes):
    boxes = list(boxes)
    return (min(b[0] for b in boxes), min(b[1] for b in boxes),
            max(b[2] for b in boxes), max(b[3] for b in boxes))


# ---------------------------------------------------------------------------
# Sheet furniture
# ---------------------------------------------------------------------------
# KiCad's default worksheet draws a 10 mm frame and hangs the title block off
# the bottom-right corner: a 110 x 34 mm block measured inward from that
# corner. Content laid into that rectangle is printed over by the frame, so
# `write()` reserves the bottom TB_H strip of every sheet it sizes.
FRAME = 10.0
TB_W = 110.0
TB_H = 34.0
MARGIN = 12.7          # content inset from the paper edge (clears the frame)
GAP = 6.0              # circuit -> notes band
MIN_W = 148.0          # narrowest sheet that still fits the title block
NOTE_SIZE = 1.2
NOTE_LEAD = 4.4

ROOT = Path(__file__).resolve().parent.parent


def display_id(amp_id: str) -> str:
    """Mirror of site/src/lib/corpus.js displayId(): 5f6a -> 5F6-A,
    ab763-twin -> AB763 (Twin)."""
    m = re.fullmatch(r"([a-z0-9]+)-([a-z0-9]+)", amp_id)
    head = (m.group(1) if m else amp_id).upper()
    head = re.sub(r"^(\d[A-Z]\d+)([AB])$", r"\1-\2", head)
    if not m:
        return head
    return f"{head} ({m.group(2).capitalize()})"


def _wrap(text: str, width_chars: int) -> list[str]:
    lines: list[str] = []
    cur = ""
    for word in text.split():
        cand = f"{cur} {word}".strip()
        if len(cand) > width_chars and cur:
            lines.append(cur)
            cur = word
        else:
            cur = cand
    if cur:
        lines.append(cur)
    return lines or [""]


# ---------------------------------------------------------------------------
# Real tube pin numbers
# ---------------------------------------------------------------------------
# What a technician puts a probe on is a socket pin number, and until now the
# corpus published none: both tube symbols carried `(pin_numbers hide)`, and
# the numbers they were hiding were POSITIONAL (a triode's plate is pin 1, a
# pentode's screen is pin 3) — true of no valve in the corpus except by
# coincidence. A 6V6's plate is pin 3. Un-hiding them would have published
# wrong basing on almost every sheet.
#
# The positional numbers stay: they are the pipeline's own pin identity, the
# handle `sch_nets`, `verify_schematic_nets` and `sch_open_pins.yaml` address a
# pin by ("V6A.3" is that sheet's cathode whatever valve is in the socket).
# The REAL number is lettered beside the electrode instead, read from the
# corpus's own basing data in reference/tubes/<slug>.yaml.
#
# Three rules make it per-instance, which it has to be — the same cx:TRIODE is
# a 12AX7 on one sheet and a 6SL7 on another, and the same 12AX7 is a different
# half of the bottle on two stages of the same sheet:
#
#   1. The valve comes from the symbol's own Value ("12AX7", "ECC83 CF",
#      "12AX7 (7025)"), resolved through the same alias map the layout
#      renderer uses (reference/tubes/*.yaml `also_known_as` + supplement), so
#      a valve printed under its EU name still numbers.
#   2. The HALF comes from the drawing. A section letter is a designator, not
#      a basing fact — see SECTION_UNIT_DEFAULT below — so a draw script may
#      state the datasheet unit it means (`s.triode("V1A", "12AX7", …,
#      unit=2)`), and where it says nothing the letter maps to the unit of the
#      same rank (A -> unit 1, B -> unit 2).
#   3. A number is printed only where the data says one. A valve whose basing
#      the corpus does not carry, or a sectioned electrode on a bottle whose
#      designator names no section and whose draw script states no unit (a dual
#      triode lettered plainly "V1"), prints NOTHING rather than a guess. An
#      electrode the valve brings out on two pins (a 5Y3's filament, a 7591's
#      screen) prints both.
#
# Heater pins are not lettered: the sheets do not draw heater wiring, and a
# number with no electrode beside it names nothing.
_TUBES = ROOT / "reference" / "tubes"

# Symbol pin key -> the basing `element` names that realise it, best first.
_ELEMENT_ROLES = {
    "TRIODE": {"p": ("plate",), "g": ("grid",), "k": ("cathode", "filament")},
    "PENTODE": {"p": ("plate",), "g1": ("grid",), "g2": ("screen-grid",),
                "k": ("cathode", "filament")},
    "DIODE_TUBE": {"a": ("diode-plate",), "k": ("cathode", "filament")},
}

_BASING_CACHE: dict[str, dict | None] = {}


def _basing(slug: str) -> dict | None:
    """reference/tubes/<slug>.yaml `basing.pins`, or None if the corpus has none."""
    if slug not in _BASING_CACHE:
        path = _TUBES / f"{slug}.yaml"
        data = None
        if path.exists():
            import yaml
            doc = yaml.safe_load(path.read_text()) or {}
            pins = ((doc.get("basing") or {}).get("pins") or {})
            out: dict[int, dict] = {}
            for k, v in pins.items():
                try:
                    out[int(k)] = v if isinstance(v, dict) else {"element": str(v)}
                except (TypeError, ValueError):
                    continue
            data = out or None
        _BASING_CACHE[slug] = data
    return _BASING_CACHE[slug]


# A SECTION LETTER IS A DESIGNATOR, NOT A BASING FACT.
#
# `V1A` and `V1B` are chosen by whoever drew the sheet, and this corpus's
# convention — followed in the prose of the 5F4, JTM45, JTM100, 6G6-B and
# S1484 — is that **A is the first half in signal order**. That is a naming
# rule about the drawing. Which physical half of the glass a stage actually
# uses is a separate question, answered only by the factory sheet.
#
# The two usually coincide, because a first stage usually sits on the half the
# datasheet calls unit 1. Sometimes they do not: the AA764's factory schematic
# prints its own pin numbers and puts the INPUT stage on 1/2/3 (unit 2) and the
# second stage on 6/7/8 (unit 1). Its input stage is still `V1A`, because that
# is what a technician writes and what the rest of the corpus reads.
#
# So this constant is only the DEFAULT map from letter to unit where the
# drawing says nothing: the letter of rank n takes the unit of rank n, A -> 1,
# B -> 2. A draw script that knows better states it — `unit=2` on the symbol —
# and cites the factory sheet in a comment beside it. Declared data an author
# can check, not a rule guessed in code.
#
# The units themselves are the datasheet's, and they are NOT pin order. RCA's
# 12AX7-A sheet, the one this corpus cites, prints under "Basing Designation
# for BOTTOM VIEW ... 9A":
#
#     Pin 1 - Plate of Unit No.2      Pin 6 - Plate of Unit No.1
#     Pin 2 - Grid of Unit No.2       Pin 7 - Grid of Unit No.1
#     Pin 3 - Cathode of Unit No.2    Pin 8 - Cathode of Unit No.1
#
# **Unit No.1 is pins 6/7/8**, which reference/tubes/12ax7.yaml records. A
# 5Y3's unit 1 is pin 6 while a GZ34's is pin 4 — the same two valves in
# opposite pin order — which is why nothing positional can stand in for
# reading the data.
SECTION_UNIT_DEFAULT = "rank"


def _unit_key(unit) -> tuple:
    """Sort key for a unit token: numeric where it is a number, else by name."""
    try:
        return (0, float(unit), "")
    except (TypeError, ValueError):
        return (1, 0.0, str(unit))


def _section_letters(pins: dict[int, dict]) -> dict:
    """{unit token: section letter} for a valve, under the DEFAULT map.

    Only consulted when the drawing does not state its unit; the letters here
    are ranks, not claims about which half a given amp's stage uses."""
    lowest: dict = {}
    for num, meta in pins.items():
        unit = meta.get("unit")
        if unit is None:
            continue
        lowest[unit] = min(num, lowest.get(unit, num))
    return {unit: chr(ord("A") + i)
            for i, unit in enumerate(sorted(lowest, key=_unit_key))}


def _ref_section(ref: str) -> str | None:
    """'V1A' -> 'A'; 'V1', 'VR3', 'RTAIL' -> None."""
    m = re.fullmatch(r"[A-Za-z]+\d+([A-Za-z])", ref)
    return m.group(1).upper() if m else None


def tube_pin_numbers(lib: str, ref: str, value: str,
                     unit=None) -> dict[str, str]:
    """{symbol pin key: printed pin number} for one placed valve.

    `unit` is the datasheet unit this symbol draws, as the sheet's author
    states it. Without it the section letter falls back to the default map
    (see SECTION_UNIT_DEFAULT). Empty where the corpus cannot say — rule 3."""
    roles = _ELEMENT_ROLES.get(lib)
    if not roles:
        return {}
    try:
        from render_layouts import resolve_tube_slug   # one alias map, corpus-wide
    except ImportError:                                # pragma: no cover
        return {}
    pins = _basing(resolve_tube_slug(value))
    if not pins:
        return {}
    if unit is None:
        letters = _section_letters(pins)
        want = _ref_section(ref)
        chosen = next((u for u, ltr in letters.items() if ltr == want), None)
    else:
        chosen = unit if unit in {m.get("unit") for m in pins.values()} else None
        if chosen is None:
            raise ValueError(
                f"{ref} ({value}): the drawing states unit {unit!r}, which this "
                f"valve's basing does not carry "
                f"(units: {sorted(u for u in {m.get('unit') for m in pins.values()} if u is not None)})")
    out: dict[str, str] = {}
    for key, elements in roles.items():
        for element in elements:
            hits = sorted(n for n, m in pins.items()
                          if str(m.get("element", "")).lower() == element)
            if not hits:
                continue
            sectioned = [n for n in hits if pins[n].get("unit") is not None]
            if sectioned:
                if chosen is None:
                    break                              # rule 3: say nothing
                hits = [n for n in sectioned if pins[n]["unit"] == chosen]
                if not hits:
                    break
            out[key] = ",".join(str(n) for n in hits)
            break
    return out


PINNUM_SIZE = 1.1       # smaller than a value, as a factory sheet letters them
PINNUM_CLEAR = 0.4      # air a number keeps around itself, over the lint's floor
BOTTLE_R = 5.08         # the envelope every valve is drawn in
BOTTLE_REACH = 20.0     # how far apart two sections may sit and share one bottle

# A rectifier's glass is a schematic graphic, not symbol ink, and the renderer
# paints those two classes in different colours: left to the theme it came out
# WHITE among purple bottles, which reads as an annotation box drawn round the
# valve rather than as the valve. The envelope therefore states the outline
# colour the viewer gives every other bottle. It is a deliberate coupling to
# KiCanvas's default theme — if the site ever ships a second theme, this is the
# line that has to learn about it.
GLASS_RGBA = "197 163 255 1"

# Which lead each electrode's number stands against: (direction out of the
# body, the lead's own offset along the other axis), in symbol space.
_PINNUM_LEAD = {
    ("TRIODE", "p"): ("up", 0.0),
    ("TRIODE", "g"): ("left", 0.0),
    ("TRIODE", "k"): ("down", 0.0),
    ("PENTODE", "p"): ("up", 0.0),
    ("PENTODE", "g1"): ("left", -0.635),
    ("PENTODE", "g2"): ("right", 0.635),
    ("PENTODE", "k"): ("down", 0.0),
    ("DIODE_TUBE", "a"): ("up", 0.0),
    ("DIODE_TUBE", "k"): ("down", 0.0),
}


def _pinnum_candidates(lib: str, key: str, w: float) -> list[tuple[float, float]]:
    """Where one pin number may stand, nearest its own electrode first.

    Every candidate lies against the lead it names, in the band between the
    glass and the pin, on one side or the other. The ladder walks outward
    along the lead rather than away from it, so a displaced number still
    reads as belonging to that electrode and not to its neighbour."""
    face, off = _PINNUM_LEAD[(lib, key)]
    out: list[tuple[float, float]] = []
    if face in ("up", "down"):
        s = 1.0 if face == "up" else -1.0
        for along in (6.35, 7.15, 5.75, 8.05):
            for sx in (0.85, -0.85 - w):
                out.append((sx, s * along))
        for sx in (2.3, -2.3 - w):
            out.append((sx, s * 6.35))
    else:
        s = 1.0 if face == "right" else -1.0
        for gap in (5.9, 7.4, 9.0):
            sx = gap if face == "right" else -(gap + w)
            for dy in (1.4, -1.4, 2.7, -2.7):
                out.append((sx, off + dy))
    return out


def _cluster(points, reach: float) -> list[list[tuple[float, float]]]:
    """Group placements that share a row or column and sit within `reach`."""
    pts = sorted({(round(x, 3), round(y, 3)) for x, y in points})
    parent = {p: p for p in pts}

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for i, a in enumerate(pts):
        for b in pts[i + 1:]:
            dx, dy = abs(a[0] - b[0]), abs(a[1] - b[1])
            if (dx < 0.01 or dy < 0.01) and dx <= reach and dy <= reach:
                ra, rb = find(a), find(b)
                if ra != rb:
                    parent[ra] = rb
    groups: dict = {}
    for p in pts:
        groups.setdefault(find(p), []).append(p)
    return [groups[k] for k in sorted(groups, key=lambda k: min(groups[k]))]


def _filament(points, dip: float = 1.6, out: float = 1.9) -> list[tuple[float, float]]:
    """ONE filament for a cluster, peaking at each section's cathode electrode.

    A 5Y3 has two plates and one filament, and drawing the hairpin inside the
    symbol gave a two-section bottle two of them. It belongs to the valve, not
    to the section, so it is drawn with the glass: a single strand running
    across the bottle, up to each plate's cathode point and down between them,
    which is how a full-wave rectifier has been drawn since the 1930s."""
    ye = points[0][1] + 0.635
    if any(abs(p[1] - points[0][1]) > 0.01 for p in points):   # not one row
        return []
    xs = sorted(p[0] for p in points)
    pts = [(round(xs[0] - out, 3), round(ye + dip, 3))]
    for i, x in enumerate(xs):
        pts.append((round(x, 3), round(ye, 3)))
        if i + 1 < len(xs):
            pts.append((round((x + xs[i + 1]) / 2, 3), round(ye + dip * 1.3, 3)))
    pts.append((round(xs[-1] + out, 3), round(ye + dip, 3)))
    return pts


def _bottle(points, r: float, seg: int = 8) -> list[tuple[float, float]]:
    """A closed glass envelope `r` around every placement in one cluster —
    a circle over a lone section, a stadium over a pair sharing a bottle."""
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    out: list[tuple[float, float]] = []
    for cx, cy, a0, a1 in ((x1, y0, -90, 0), (x1, y1, 0, 90),
                           (x0, y1, 90, 180), (x0, y0, 180, 270)):
        for i in range(seg + 1):
            a = math.radians(a0 + (a1 - a0) * i / seg)
            p = (round(cx + r * math.cos(a), 3), round(cy + r * math.sin(a), 3))
            if not out or p != out[-1]:
                out.append(p)
    if out[0] != out[-1]:
        out.append(out[0])
    return out


class Sch:
    """Schematic builder with amp-idiom composites."""

    def __init__(self) -> None:
        self.items: list[tuple] = []
        self.notes: list[str] = []
        self.ink = DEFAULT_INK      # set from the paper size by write()
        self.dot = JUNCTION_MIN
        self._mute: set = set()     # (ref, pin key) numbers a shared bottle owns
        self._units: dict = {}      # ref -> the datasheet unit the drawing means
        self._pt_tap = False        # a PT on this sheet wires its bias tap
        self._pt_hct = False        # ...or draws an internally grounded heater CT

    # ---- primitives -----------------------------------------------------
    def sym(self, lib: str, ref: str, val: str, x: float, y: float, rot: int = 0,
            lx: float | None = None, ly: float | None = None,
            label_rot: int | None = None,
            mirror: str = "", spec: str | None = None, unit=None) -> None:
        # Property text follows the symbol's rotation unless `label_rot` pins it —
        # a body placed at 180° still wants its ref/value read left-to-right.
        dlx, dly = LABEL_DEFAULT.get(lib, LABEL_FALLBACK)
        lx = dlx if lx is None else lx
        ly = dly if ly is None else ly
        pa = (360 - rot) % 360 if label_rot is None else label_rot % 360
        # `mirror` ("x" or "y") flips the body about that axis, so one library
        # symbol serves both hands of an asymmetric part: a jack whose contacts
        # face left becomes one whose contacts face right, with the pins landing
        # at (x - sx, y - sy) instead of (x + sx, y - sy). Property text is placed
        # in absolute coordinates and is NOT mirrored — callers pass lx/ly.
        #
        # `spec` is the third lettering slot: the turns ratio or impedance of a
        # transformer, the henries of a choke — a quantity that belongs beside
        # the part but is neither its designator nor its catalogue number.
        #
        # `unit` is the DATASHEET unit this symbol draws, where the drawing
        # knows which half of the bottle a stage really uses and the section
        # letter does not say (see SECTION_UNIT_DEFAULT). It feeds the printed
        # pin numbers and nothing else — no net, no designator, no geometry —
        # so it is kept beside the drawing rather than in the element tuple.
        if unit is not None:
            self._units[ref] = unit
        self.items.append(("sym", [(x, y), (x + lx, y + ly)],
                           (lib, ref, val, rot, pa, mirror, spec)))

    def wire(self, x1: float, y1: float, x2: float, y2: float) -> None:
        self.items.append(("wire", [(x1, y1), (x2, y2)], ()))

    def glabel(self, name: str, x: float, y: float, rot: int = 0) -> None:
        self.items.append(("glabel", [(x, y)], (name, rot)))

    def junction(self, x: float, y: float) -> None:
        self.items.append(("junction", [(x, y)], ()))

    def text(self, t: str, x: float, y: float, size: float = 1.6) -> None:
        """Lettering pinned to a coordinate. Use it when the position IS the
        meaning — a knob name beside its pot, a node marker on a stub."""
        self.items.append(("text", [(x, y)], (t, size)))

    def caption(self, t: str, x: float, y: float, size: float = 1.6) -> None:
        """A section heading over the block it names ("Bright channel — …").

        Its coordinate says which block it belongs to, not where the glyphs
        must land, so `write()` may shift it clear of anything it would print
        through — up first, then left, then down — before it gives up and lets
        the gate complain."""
        self.items.append(("caption", [(x, y)], (t, size)))

    def note(self, t: str, size: float = NOTE_SIZE) -> None:
        """Queue a prose annotation for the sheet's notes band.

        Prose placed by hand at a coordinate that looked free when the amp was
        first drawn is the single largest source of text-over-circuitry in this
        corpus. Notes carry no coordinate: `write()` wraps them into a reserved
        band under the drawing, where nothing can grow into them."""
        self.notes.append(t)

    def gnd(self, x: float, y: float, rot: int = 270) -> None:
        """Ground flag. It defaults to pointing down, which is right for the
        foot of a shunt part — and wrong for the head of one, where the flag
        then prints straight through the body it is grounding. Pass rot=90
        (up), 0 (right) or 180 (left) when the node is not a foot."""
        self.glabel("GND", x, y, rot)

    # ---- tubes ----------------------------------------------------------
    # `unit` on any of the three: the datasheet unit this bottle-half really
    # is, where the factory sheet says something the section letter does not.
    def triode(self, ref: str, val: str, x: float, y: float,
               lx: float = 6.0, ly: float = -6.4, unit=None) -> dict:
        self.sym("TRIODE", ref, val, x, y, lx=lx, ly=ly, unit=unit)
        return {"p": (x, y - 7.62), "g": (x - 7.62, y), "k": (x, y + 7.62)}

    def pentode(self, ref: str, val: str, x: float, g1_y: float,
                lx: float = 6.2, ly: float = -7.6, unit=None) -> dict:
        y = g1_y - 0.635
        self.sym("PENTODE", ref, val, x, y, lx=lx, ly=ly, unit=unit)
        return {"p": (x, y - 7.62), "g1": (x - 7.62, g1_y),
                "g2": (x + 7.62, y - 0.635), "k": (x, y + 7.62)}

    def diode_tube(self, ref: str, val: str, x: float, y: float,
                   lx: float = 6.0, ly: float = -6.4, unit=None) -> dict:
        self.sym("DIODE_TUBE", ref, val, x, y, lx=lx, ly=ly, unit=unit)
        return {"a": (x, y - 7.62), "k": (x, y + 7.62)}

    # ---- composites -----------------------------------------------------
    def series_h(self, lib: str, ref: str, val: str, x: float, y: float) -> tuple:
        """Horizontal series element centered at (x, y); returns (left, right) x."""
        ly = -6.2 if lib == "C" else -6.0
        self.sym(lib, ref, val, x, y, rot=90, lx=-3.2, ly=ly)
        return (x - 3.81, x + 3.81)

    def shunt_r(self, ref: str, val: str, x: float, ytop: float, lib: str = "R") -> float:
        """Vertical R (or C) whose top pin is at (x, ytop); grounds the bottom."""
        self.sym(lib, ref, val, x, ytop + 3.81)
        self.gnd(x, ytop + 7.62)
        return ytop + 7.62

    def shunt_rc(self, rref: str, rval: str, cref: str, cval: str,
                 x: float, ytop: float, dx: float = 7.62) -> None:
        """Parallel R‖C to ground, R at x, C at x+dx, joined top and bottom."""
        self.sym("R", rref, rval, x, ytop + 3.81)
        self.sym("C", cref, cval, x + dx, ytop + 3.81)
        self.wire(x, ytop, x + dx, ytop)
        self.wire(x, ytop + 7.62, x + dx, ytop + 7.62)
        self.gnd(x, ytop + 7.62)

    def plate_load(self, ref: str, val: str, plate: tuple, rail: str,
                   gap: float = 3.48) -> None:
        """Resistor from a plate pin up to a rail label; leaves a junction at
        the wire top of the plate stub so couplers can tee off."""
        x, py = plate
        self.wire(x, py, x, py - gap)
        self.sym("R", ref, val, x, py - gap - 3.81)
        self.wire(x, py - gap - 7.62, x, py - gap - 10.16)
        self.glabel(rail, x, py - gap - 10.16, 90)

    def pt(self, ref: str, val: str, x: float, y: float,
           lx: float = -6.35, ly: float = -11.9, spec: str | None = None,
           tap: bool = False, heater_ct: str | None = None) -> dict:
        """Power transformer: primary (2 pins, left), HT centre-tapped (3, right).

        `tap=True` adds the bias tap (pin 6, between HT_A and the centre tap)
        to this sheet's symbol and returns its point as "tap"; a sheet that
        asks for it must wire it.

        `heater_ct="internal"` draws the 6.3 V heater winding below the HT
        secondary with its centre tap grounded INSIDE the transformer
        (PT_HCT_GFX) — graphics only, no pin, nothing to wire. Returns the
        ground glyph's foot as "hct_gnd", for the sheet's own lettering."""
        if heater_ct not in (None, "internal"):
            raise ValueError(f"pt(heater_ct={heater_ct!r}): only 'internal' is drawn")
        self.sym("PT", ref, val, x, y, lx=lx, ly=ly, spec=spec)
        pins = {"pri1": (x - 8.89, y - 5.08), "pri2": (x - 8.89, y + 5.08),
                "ht_a": (x + 8.89, y - 5.08), "ht_ct": (x + 8.89, y),
                "ht_b": (x + 8.89, y + 5.08)}
        if tap:
            self._pt_tap = True
            pins["tap"] = (x + 8.89, y - 2.54)
        if heater_ct == "internal":
            self._pt_hct = True
            pins["hct_gnd"] = (x + 5.588, y + 13.589)
        return pins

    def ot_se(self, ref: str, val: str, x: float, y: float,
              lx: float = -6.35, ly: float = -9.4, spec: str | None = None) -> dict:
        """Single-ended output transformer; `spec` letters its impedance ratio."""
        self.sym("OT_SE", ref, val, x, y, lx=lx, ly=ly, spec=spec)
        return {"pri_p": (x - 8.89, y - 2.54), "pri_b": (x - 8.89, y + 2.54),
                "sec_h": (x + 8.89, y - 2.54), "sec_c": (x + 8.89, y + 2.54)}

    def ot_pp(self, ref: str, val: str, x: float, y: float,
              lx: float = -6.35, ly: float = -11.9, spec: str | None = None) -> dict:
        """Push-pull output transformer; `spec` letters its plate-to-plate load."""
        self.sym("OT_PP", ref, val, x, y, lx=lx, ly=ly, spec=spec)
        return {"pri_a": (x - 8.89, y - 5.08), "ct": (x - 8.89, y),
                "pri_b": (x - 8.89, y + 5.08),
                "sec_h": (x + 8.89, y - 2.54), "sec_c": (x + 8.89, y + 2.54)}

    def choke(self, ref: str, val: str, x: float, y: float,
              lx: float = -4.0, ly: float = -6.4, spec: str | None = None) -> tuple:
        """Filter choke centred at (x, y); returns its (left, right) pin x."""
        self.sym("CHOKE", ref, val, x, y, lx=lx, ly=ly, spec=spec)
        return (x - 7.62, x + 7.62)

    def jack(self, ref: str, val: str, x: float, y: float,
             lx: float | None = None, ly: float = -6.6, mirror: bool = False) -> dict:
        """Quarter-inch jack. Contacts face left and the body sits to the right;
        `mirror=True` flips it so the contacts face right (a jack on the drawing's
        right-hand edge, wired from inside)."""
        if lx is None:
            lx = -4.0 if mirror else 3.0
        self.sym("JACK", ref, val, x, y, lx=lx, ly=ly, mirror="y" if mirror else "")
        sx = 5.08 if mirror else -5.08
        return {"tip": (x + sx, y - 2.54), "sleeve": (x + sx, y + 2.54)}

    def jack_sw(self, ref: str, val: str, x: float, y: float,
                lx: float | None = None, ly: float = -6.6, mirror: bool = False) -> dict:
        """Quarter-inch jack with its normalling contact (cx:JACK_SW): `jack()`
        plus `norm`, the shunt contact that rests on the tip when nothing is
        plugged in, brought out midway between tip and sleeve."""
        if lx is None:
            lx = -4.0 if mirror else 3.0
        self.sym("JACK_SW", ref, val, x, y, lx=lx, ly=ly, mirror="y" if mirror else "")
        sx = 5.08 if mirror else -5.08
        return {"tip": (x + sx, y - 2.54), "sleeve": (x + sx, y + 2.54),
                "norm": (x + sx, y)}

    def switch(self, ref: str, val: str, x: float, y: float,
               lx: float = -3.4, ly: float = -6.0) -> tuple:
        """Horizontal switch centred at (x, y); returns its (left, right) pin x."""
        self.sym("SWITCH", ref, val, x, y, lx=lx, ly=ly)
        return (x - 5.08, x + 5.08)

    def switch_throws(self, ref: str, val: str, x: float, y: float, throws: int = 3,
                      lx: float | None = None, ly: float | None = None,
                      mirror: bool = False) -> dict:
        """One switch pole with all its throws (cx:SP3T, or cx:SPDT for two).
        Pole on the left, throws on the right, top to bottom; `mirror=True`
        puts the pole on the right. The blade rests on the middle throw of
        three, the top one of two."""
        lib, dys = ("SP3T", (-5.08, 0.0, 5.08)) if throws == 3 else ("SPDT", (-2.54, 2.54))
        self.sym(lib, ref, val, x, y, lx=lx, ly=ly, mirror="y" if mirror else "")
        d = -1 if mirror else 1
        return {"pole": (x - 5.08 * d, y), "throws": [(x + 5.08 * d, y + dy) for dy in dys]}

    def fuse(self, ref: str, val: str, x: float, y: float,
             lx: float = -3.4, ly: float = -6.0) -> tuple:
        """Horizontal fuse centred at (x, y); returns its (left, right) pin x."""
        self.sym("FUSE", ref, val, x, y, lx=lx, ly=ly)
        return (x - 5.08, x + 5.08)

    def lamp(self, ref: str, val: str, x: float, y: float,
             lx: float = 4.4, ly: float = -5.4) -> dict:
        """Pilot lamp centred at (x, y); pins top and bottom."""
        self.sym("LAMP", ref, val, x, y, lx=lx, ly=ly)
        return {"hi": (x, y - 5.08), "lo": (x, y + 5.08)}

    def dualcan(self, ref: str, val: str, x: float, y: float,
                lx: float = 4.6, ly: float = -1.0) -> dict:
        """Dual-section can (a `50+50 µF` filter): two top terminals over one
        common negative, exactly as the period drawings letter it."""
        self.sym("DUALCAN", ref, val, x, y, lx=lx, ly=ly)
        return {"a": (x - 2.54, y - 3.81), "b": (x + 2.54, y - 3.81),
                "com": (x, y + 3.81)}

    def conn3(self, ref: str, val: str, x: float, y: float,
              lx: float = -5.0, ly: float = 4.0) -> dict:
        """Three-pole connector (a mains inlet: neutral / earth / live)."""
        self.sym("CONN3", ref, val, x, y, lx=lx, ly=ly)
        return {"1": (x - 3.81, y - 5.08), "2": (x, y - 5.08),
                "3": (x + 3.81, y - 5.08)}

    def tank(self, ref: str, val: str, x: float, y: float,
             lx: float = -7.0, ly: float = -9.4) -> dict:
        """Spring reverb tank: input transducer left, output transducer right."""
        self.sym("TANK", ref, val, x, y, lx=lx, ly=ly)
        return {"in_h": (x - 10.16, y - 2.54), "in_c": (x - 10.16, y + 2.54),
                "out_h": (x + 10.16, y - 2.54), "out_c": (x + 10.16, y + 2.54)}

    def opto(self, ref: str, val: str, x: float, y: float,
             lx: float = 4.4, ly: float = -8.0) -> dict:
        """Optocoupler: neon lamp side (left, 2 pins), photocell side (right, 2)."""
        self.sym("OPTO", ref, val, x, y, lx=lx, ly=ly)
        return {"l1": (x - 6.35, y - 2.54), "l2": (x - 6.35, y + 2.54),
                "p1": (x + 6.35, y - 2.54), "p2": (x + 6.35, y + 2.54)}

    def libs_used(self) -> set[str]:
        """Every library symbol name this drawing places (`R`, `POT_TAP`, …)."""
        return {extra[0] for kind, _, extra in self.items if kind == "sym"}

    # ---- connectivity normalisation -------------------------------------
    def pin_points(self) -> set[tuple[float, float]]:
        """Every placed symbol's pin connection points, in sheet coordinates."""
        pts: set[tuple[float, float]] = set()
        for kind, p, extra in self.items:
            if kind != "sym":
                continue
            lib, _, _, rot, _, mirror, _ = extra
            x, y = p[0]
            for sx, sy in SYM_PINS.get(lib, ()):
                dx, dy = _rot_local(sx, sy, rot, mirror)
                pts.add((round(x + dx, 3), round(y + dy, 3)))
        return pts

    def join_points(self) -> set[tuple[float, float]]:
        """Every point at which something is meant to join a wire: a symbol
        pin, another wire's end, a junction dot."""
        pts = self.pin_points()
        for kind, p, _ in self.items:
            if kind == "wire":
                pts.add((round(p[0][0], 3), round(p[0][1], 3)))
                pts.add((round(p[1][0], 3), round(p[1][1], 3)))
            elif kind == "junction":
                pts.add((round(p[0][0], 3), round(p[0][1], 3)))
        return pts

    def split_wires_at_joins(self) -> int:
        """Cut every wire at each connection point that lands inside it.

        KiCad's connectivity engine matches connection POINTS, not ink: a wire
        connects at its two endpoints and nowhere else. A pin whose end lands
        partway along a wire — or a wire that stops partway along another one,
        the ordinary T-tap — therefore draws as a clean connection and is
        electrically open. The drawing says one circuit and the file says
        another, which is the one failure mode a reader cannot see. Eeschema
        avoids it by breaking the wire under the cursor as you draw; this does
        the same thing to the emitted sheet, so a generated file is the file
        eeschema would have saved.

        Purely a normalisation. The segments span exactly the ink the original
        wire did, so nothing on the sheet moves, and every net is the net the
        picture already showed. Returns the number of extra segments made.
        """
        joins = self.join_points()
        if not joins:
            return 0
        out: list[tuple] = []
        added = 0
        for item in self.items:
            kind, p, extra = item
            if kind != "wire":
                out.append(item)
                continue
            (x1, y1), (x2, y2) = p
            dx, dy = x2 - x1, y2 - y1
            span = (dx * dx + dy * dy) ** 0.5
            if span < 1e-9:                       # a zero-length wire cuts nowhere
                out.append(item)
                continue
            cuts = []
            for (px, py) in joins:
                # perpendicular distance to the line, then position along it
                if abs((px - x1) * dy - (py - y1) * dx) / span > 1e-3:
                    continue
                d = ((px - x1) * dx + (py - y1) * dy) / span
                if 1e-3 < d < span - 1e-3:        # strictly inside, not an end
                    cuts.append((d, (px, py)))
            if not cuts:
                out.append(item)
                continue
            cuts.sort()
            prev = (x1, y1)
            for _, q in cuts:
                out.append(("wire", [prev, q], ()))
                prev = q
            out.append(("wire", [prev, (x2, y2)], ()))
            added += len(cuts)
        self.items = out
        return added

    # ---- valve furniture -------------------------------------------------
    def add_envelopes(self) -> int:
        """Draw one bottle around the sections that share a rectifier.

        A 5Y3 is one valve with two plates over one filament, but the sheet
        places two `cx:DIODE_TUBE` symbols for it, and a circle drawn round
        each published that valve as two: `V5A` and `V5B` standing side by
        side like a pair of independent rectifiers, which is not a thing
        anybody has ever held. So the symbol carries no envelope of its own
        and the glass is drawn here, around every section lettered off the
        same designator that sits within a bottle's reach of its partner. A
        rectifier drawn as a single section still gets its own envelope, so
        the drawing is the same as before wherever there is nothing to join.
        """
        groups: dict[str, list[tuple]] = {}
        order: list[str] = []
        for kind, pts, extra in self.items:
            if kind != "sym" or extra[0] != "DIODE_TUBE":
                continue
            base = re.sub(r"([A-Za-z]+\d+)[A-Za-z]$", r"\1", extra[1])
            if base not in groups:
                groups[base] = []
                order.append(base)
            groups[base].append((pts[0], extra[1], extra[2]))
        made = 0
        for base in order:
            at = {m[0]: m for m in groups[base]}
            for cluster in _cluster([m[0] for m in groups[base]], BOTTLE_REACH):
                self.items.append(("envelope", _bottle(cluster, BOTTLE_R), ()))
                fil = _filament(cluster)
                if fil:
                    self.items.append(("envelope", fil, ()))
                # One filament wants one number. Where the sections of a shared
                # bottle name the same cathode pins — a 5Y3's 2,8 under both
                # plates — only the first section letters them, or the strand
                # reads as though it ran to four pins.
                members = [at[p] for p in cluster if p in at]
                ks = [tube_pin_numbers("DIODE_TUBE", ref, val,
                                       self._units.get(ref)).get("k")
                      for _, ref, val in members]
                if fil and len(members) > 1 and len(set(ks)) == 1 and ks[0]:
                    for _, ref, _v in members[1:]:
                        self._mute.add((ref, "k"))
                made += 1
        return made

    def add_pin_numbers(self) -> int:
        """Letter the real socket pin number beside every valve electrode.

        Position is meaning here — a number belongs to the electrode it sits
        against — so these are placed FIRST, against the symbols and the
        lettering whose coordinates are also load-bearing, and the movable
        designator blocks are asked to work around them afterwards. A number
        with nowhere clear to stand is dropped rather than printed through
        something: an unlettered pin is a smaller lie than an unreadable one.
        """
        fixed = self._fixed_boxes()
        placed: list[tuple] = []
        made = 0
        claimed: dict[tuple, str] = {}
        for kind, pts, extra in list(self.items):
            if kind != "sym":
                continue
            lib, ref, val, rot, _, mirror, _ = extra
            numbers = tube_pin_numbers(lib, ref, val, self._units.get(ref))
            if not numbers:
                continue
            # Two halves of one bottle cannot be the same unit. Stating the
            # unit on one half and leaving the other on the default is the way
            # to get exactly that, and it would publish one half's basing on
            # both — so it fails here rather than on the page.
            bottle = re.sub(r"([A-Za-z]+\d+)[A-Za-z]$", r"\1", ref)
            if bottle != ref and lib in _ELEMENT_ROLES:
                seat = (bottle, tuple(sorted(numbers.items())))
                if seat in claimed:
                    raise ValueError(
                        f"{ref} and {claimed[seat]} both draw the same half of "
                        f"{bottle} ({val}): pins {dict(sorted(numbers.items()))}. "
                        f"State `unit=` on both halves, not one.")
                claimed[seat] = ref
            x, y = pts[0]
            for key in _ELEMENT_ROLES[lib]:
                num = numbers.get(key)
                if not num or (ref, key) in self._mute:
                    continue
                w = text_w(num, PINNUM_SIZE)
                for sx, sy in _pinnum_candidates(lib, key, w):
                    ddx, ddy = _rot_local(sx, sy, rot, mirror)
                    px, py = x + ddx, y + ddy
                    box = _true_text_box(num, px, py, PINNUM_SIZE)
                    # Tested with air around it: the gate tolerates a 0.79 mm
                    # abutment, and a number that close to a rail flag reads as
                    # part of the flag ("B+3" + "3" = "B+33").
                    air = (box[0] - PINNUM_CLEAR, box[1] - PINNUM_CLEAR,
                           box[2] + PINNUM_CLEAR, box[3] + PINNUM_CLEAR)
                    if any(_hit(air, o) for o in fixed + placed):
                        continue
                    self.items.append(("pinnum", [(px, py)], (num, PINNUM_SIZE)))
                    placed.append(box)
                    made += 1
                    break
        return made

    def _fixed_boxes(self, skip: tuple = ()) -> list[tuple]:
        """Everything whose position is meaning: bodies, flags, pinned text."""
        out: list[tuple] = []
        for kind, pts, extra in self.items:
            if kind in skip:
                continue
            if kind == "sym":
                lib, _, _, rot, _, mirror, _ = extra
                out.append(sym_box(lib, pts[0][0], pts[0][1], rot, mirror, body=True))
            elif kind == "glabel":
                out.append(_true_label_box(extra[0], pts[0][0], pts[0][1], extra[1]))
            elif kind in ("text", "caption"):
                out.append(_true_text_box(extra[0], pts[0][0], pts[0][1], extra[1]))
            elif kind == "pinnum":
                out.append(_true_text_box(extra[0], pts[0][0], pts[0][1], extra[1]))
            elif kind == "envelope":
                out.append(_union([(x, y, x, y) for (x, y) in pts]))
        return out

    # ---- geometry -------------------------------------------------------
    def boxes(self, dx: float = 0.0, dy: float = 0.0) -> list[tuple]:
        """Every drawn element as (label, x0, y0, x1, y1), translated by
        (dx, dy). Used to size the sheet and to lint for overlaps."""
        out = []
        for kind, pts, extra in self.items:
            p = [(x + dx, y + dy) for (x, y) in pts]
            if kind == "sym":
                lib, ref, val, rot, pa, mirror, spec = extra
                out.append((f"symbol {ref}",
                            *sym_box(lib, p[0][0], p[0][1], rot, mirror, body=True)))
                out.append((f"ref {ref}", *text_box(ref, p[1][0], p[1][1], 1.27)))
                out.append((f"value {ref}={val}",
                            *text_box(val, p[1][0], p[1][1] + 2.4, 1.27)))
                if spec:
                    out.append((f"spec {ref}={spec}",
                                *text_box(spec, p[1][0], p[1][1] + 4.8, 1.1)))
            elif kind == "wire":
                out.append(("wire", min(p[0][0], p[1][0]), min(p[0][1], p[1][1]),
                            max(p[0][0], p[1][0]), max(p[0][1], p[1][1])))
            elif kind == "glabel":
                name, rot = extra
                out.append((f"label {name}", *label_box(name, p[0][0], p[0][1], rot)))
            elif kind == "junction":
                out.append(("junction", p[0][0] - 0.4, p[0][1] - 0.4,
                            p[0][0] + 0.4, p[0][1] + 0.4))
            elif kind in ("text", "caption", "pinnum"):
                t, size = extra
                out.append((f"text {t[:34]!r}", *text_box(t, p[0][0], p[0][1], size)))
            elif kind == "envelope":
                out.append(("envelope", *_union([(x, y, x, y) for (x, y) in p])))
        return out

    def bbox(self) -> tuple[float, float, float, float]:
        """Extent of the ink, pin stubs included — what the sheet must hold."""
        ext = [b[1:] for b in self.boxes()]
        for kind, pts, extra in self.items:
            if kind == "sym":
                lib, _, _, rot, _, mirror, _ = extra
                ext.append(sym_box(lib, pts[0][0], pts[0][1], rot, mirror))
        return _union(ext)

    # ---- lettering placement -------------------------------------------
    def _label_block(self, i: int) -> list[tuple[float, float, float, float]]:
        _, pts, extra = self.items[i]
        _, ref, val, _, _, _, spec = extra
        px, py = pts[1]
        out = [_true_text_box(ref, px, py, 1.27),
               _true_text_box(val, px, py + 2.4, 1.27)]
        if spec:
            out.append(_true_text_box(spec, px, py + 4.8, 1.1))
        return out

    def _candidates(self, i: int) -> list[tuple[float, float]]:
        """Where a part's designator/value block may go, nearest first.

        The authored anchor always leads: a hand-placed label that clears its
        neighbours is better than anything a rule can invent. The alternatives
        walk out from the symbol's own body — right, left, above, below — so a
        displaced label still reads as belonging to its part."""
        _, pts, extra = self.items[i]
        lib, ref, val, rot, _, mirror, spec = extra
        (x, y), (px, py) = pts
        bx0, by0, bx1, by1 = sym_box(lib, x, y, rot, mirror, body=True)
        w = max(text_w(ref, 1.27), text_w(val, 1.27),
                text_w(spec or "", 1.1))
        h = 2.4 * (2 + (1 if spec else 0))
        out = [(px, py)]
        for pad in (0.9, 4.0, 7.5, 11.0, 15.0):
            out += [(bx1 + pad, by0 + 0.9),
                    (bx0 - w - pad, by0 + 0.9),
                    (bx1 + pad, by1 - h),
                    (bx0 - w - pad, by1 - h),
                    (bx0, by0 - h - pad),
                    (bx0, by1 + pad + 0.9)]
        return out

    def place_captions(self) -> int:
        """Nudge every section heading off whatever it would print through.

        A heading is the one piece of lettering that names a *region* rather
        than a part, so it can move within that region without lying. It tries
        upward first — away from the circuit it heads — then left, then down."""
        fixed = self._fixed_boxes(skip=("caption",))

        caps = [i for i, it in enumerate(self.items) if it[0] == "caption"]
        boxes = {i: _true_text_box(self.items[i][2][0], *self.items[i][1][0],
                                   self.items[i][2][1]) for i in caps}
        moved = 0
        for i in caps:
            t, size = self.items[i][2]
            x, y = self.items[i][1][0]
            others = [b for j, b in boxes.items() if j != i]
            if not any(_hit(boxes[i], o) for o in fixed + others):
                continue
            # The ladder runs further than it used to: a banner caption
            # measured with the renderer's true advance is half again wider
            # than the old estimate thought, and a ladder that stopped at
            # 14 mm up / 24 mm left stranded the two longest captions in the
            # corpus on top of the circuitry they head.
            for cand in ([(x, y - d) for d in (3.5, 7, 10.5, 14, 17.5, 21)]
                         + [(x - d, y) for d in (6, 14, 24, 34)]
                         + [(x + d, y) for d in (6, 14, 24)]
                         + [(x, y + d) for d in (3.5, 7, 10.5)]):
                b = _true_text_box(t, cand[0], cand[1], size)
                if not any(_hit(b, o) for o in fixed + others):
                    self.items[i][1][0] = cand
                    boxes[i] = b
                    moved += 1
                    break
        return moved

    def place_labels(self) -> int:
        """Move every designator/value block that would print over something.

        Part lettering is the one class of text on these sheets whose position
        carries no meaning — only its attachment does. So when an authored
        anchor collides, the library moves it rather than asking 34 draw
        scripts to each rediscover a free spot. Returns the number moved."""
        static = self._fixed_boxes()

        idx = [i for i, it in enumerate(self.items) if it[0] == "sym"]
        blocks = {i: self._label_block(i) for i in idx}

        def clashes(boxes, skip) -> bool:
            for b in boxes:
                for o in static:
                    if _hit(b, o):
                        return True
                for j, ob in blocks.items():
                    if j == skip:
                        continue
                    for o in ob:
                        if _hit(b, o):
                            return True
            return False

        moved = 0
        for _ in range(3):
            changed = 0
            for i in idx:
                if not clashes(blocks[i], i):
                    continue
                keep = self.items[i][1][1]
                for cand in self._candidates(i)[1:]:
                    self.items[i][1][1] = cand
                    trial = self._label_block(i)
                    if not clashes(trial, i):
                        blocks[i] = trial
                        changed += 1
                        break
                else:
                    self.items[i][1][1] = keep
            moved += changed
            if not changed:
                break
        return moved

    # ---- emission -------------------------------------------------------
    def _render(self, dx: float, dy: float) -> str:
        out: list[str] = []
        for kind, pts, extra in self.items:
            p = [(x + dx, y + dy) for (x, y) in pts]
            if kind == "sym":
                lib, ref, val, rot, pa, mirror, spec = extra
                mir = f" (mirror {mirror})" if mirror else ""
                (x, y), (px, py) = p
                unit = self._units.get(ref) if lib in _ELEMENT_ROLES else None
                unit_prop = "" if unit is None else (
                    f'\n    (property "{UNIT_PROPERTY}" "{_esc(str(unit))}" '
                    f'(at {px:g} {py + 4.8:g} {pa}) {FONT_HIDDEN})')
                out.append(f"""  (symbol (lib_id "cx:{lib}") (at {x:g} {y:g} {rot}){mir} (unit 1)
    (in_bom yes) (on_board yes) (uuid "{_u()}")
    (property "Reference" "{_esc(ref)}" (at {px:g} {py:g} {pa}) {FONT_L})
    (property "Value" "{_esc(val)}" (at {px:g} {py + 2.4:g} {pa}) {FONT_L}){unit_prop})""")
                if spec:
                    out.append(_text_sexpr(spec, px, py + 4.8, 1.1))
            elif kind == "wire":
                (x1, y1), (x2, y2) = p
                out.append(f"""  (wire (pts (xy {x1:g} {y1:g}) (xy {x2:g} {y2:g}))
    (stroke (width 0) (type default)) (uuid "{_u()}"))""")
            elif kind == "glabel":
                name, rot = extra
                # Justification must compensate rotation, exactly as `pa` does
                # for property text above. KiCanvas (and KiCad itself) draw a
                # label's name horizontally at 0/180 and vertically at 90/270,
                # then read WHICH SIDE of the anchor it letters on from the
                # justification: the flag body lies right/below at 0/90
                # (justify left) but left/above at 180/270, where only
                # (justify right) letters the name inside the flag. A flat
                # (justify left) shipped 219 net names outside their own flag
                # outlines, struck through by the wire they name.
                just = "right" if rot % 360 in (180, 270) else "left"
                out.append(f"""  (global_label "{_esc(name)}" (shape input) (at {p[0][0]:g} {p[0][1]:g} {rot})
    (effects (font (size 1.27 1.27)) (justify {just})) (uuid "{_u()}"))""")
            elif kind == "junction":
                out.append(f"""  (junction (at {p[0][0]:g} {p[0][1]:g}) (diameter {self.dot:g}) (color 0 0 0 0) (uuid "{_u()}"))""")
            elif kind in ("text", "caption", "pinnum"):
                t, size = extra
                out.append(_text_sexpr(t, p[0][0], p[0][1], size))
            elif kind == "envelope":
                pts = " ".join(f"(xy {x:g} {y:g})" for x, y in p)
                out.append(f"""  (polyline (pts {pts})
    (stroke (width {self.ink:g}) (type default) (color {GLASS_RGBA})) (fill (type none)) (uuid "{_u()}"))""")
        return "\n".join(out)

    def write(self, path, notes=(), paper: str | None = None) -> str:
        """Emit the sheet: title block from meta.yaml, paper fitted to the ink,
        prose wrapped into the reserved notes band.

        `notes` accepts plain strings or the legacy (text, x, y, size) tuples —
        their coordinates are discarded, because a note's whole point is that it
        no longer competes with the circuit for a place on the sheet."""
        path = Path(path)
        _seed_uuids(path.parent.name)
        self.split_wires_at_joins()
        queued = list(self.notes)
        for n in notes:
            queued.append(n if isinstance(n, str) else n[0])

        # Order is a priority order. The glass is drawn first because
        # everything else has to clear it; section headings are placed next
        # because a banner has only a few places it can stand and still name
        # the right block; pin numbers next, small and with a ladder of their
        # own; the movable designator blocks last, working around all of it.
        self.add_envelopes()
        self.place_captions()
        self.add_pin_numbers()
        self.place_labels()
        cx0, cy0, cx1, cy1 = self.bbox()
        cw, chh = cx1 - cx0, cy1 - cy0

        # Wrap the prose to the drawing's own width (never narrower than a
        # readable measure, never wider than the circuit it annotates).
        wrap_w = max(cw, MIN_W - 2 * MARGIN)
        chars = max(40, int(wrap_w / (PROSE_W * NOTE_SIZE)))
        lines: list[str] = []
        for n in queued:
            lines.extend(_wrap(n, chars))
        notes_h = (len(lines) - 1) * NOTE_LEAD + LINE_H * NOTE_SIZE if lines else 0.0
        notes_w = max((text_w(l, NOTE_SIZE) for l in lines), default=0.0)

        inner_w = max(cw, notes_w, MIN_W - 2 * MARGIN)
        width = inner_w + 2 * MARGIN
        band = (GAP + notes_h) if lines else 0.0
        height = MARGIN + chh + band + TB_H + 2.0

        if paper:                       # a caller-pinned standard sheet
            std = {"A0": (1189, 841), "A1": (841, 594), "A2": (594, 420),
                   "A3": (420, 297), "A4": (297, 210), "A5": (210, 148)}
            width, height = std.get(paper, (width, height))
            paper_sexpr = f'(paper "{paper}")'
        else:
            paper_sexpr = f'(paper "User" {width:.2f} {height:.2f})'

        # The sheet states its own line group now that it knows its own size.
        self.ink = ink_width(width, height)
        self.dot = junction_d(width, height)
        dx, dy = MARGIN - cx0, MARGIN - cy0
        body = self._render(dx, dy)
        ny = MARGIN + chh + GAP + LINE_H * NOTE_SIZE / 2
        note_sexprs = "\n".join(
            _text_sexpr(t, MARGIN, ny + i * NOTE_LEAD, NOTE_SIZE)
            for i, t in enumerate(lines))

        meta = _read_meta(path)
        tb = _title_block(path, meta)
        doc = f"""(kicad_sch (version 20231120) (generator "circuit-codex")
  (uuid "{_u()}")
  {paper_sexpr}
{tb}
{lib_text(self.ink, extras=self.libs_used(), pt_tap=self._pt_tap, pt_hct=self._pt_hct)}
{body}
{note_sexprs}
  (sheet_instances (path "/" (page "1")))
)
"""
        path.write_text(doc)
        return doc


def _esc(t: str) -> str:
    # KiCad s-expression strings must escape backslash and double quote —
    # kiutils round-trips a raw inner quote, but KiCanvas's tokenizer dies
    # on it (the AC15 "Vibravox" incident). Escape here so no draw script
    # can ship an unrenderable schematic.
    return t.replace("\\", "\\\\").replace('"', '\\"')


def _text_sexpr(t: str, x: float, y: float, size: float) -> str:
    return (f"""  (text "{_esc(t)}" (at {x:g} {y:g} 0)
    (effects (font (size {size:g} {size:g})) (justify left)) (uuid "{_u()}"))""")


def _read_meta(path: Path) -> dict:
    meta_path = path.parent / "meta.yaml"
    if not meta_path.exists():
        return {}
    import yaml
    return yaml.safe_load(meta_path.read_text()) or {}


def _title_block(path: Path, meta: dict) -> str:
    """The sheet's own identity, from the amp's data — never hand-typed.

    A blank title block is a claim in itself: it says the drawing is unfinished.
    Every field here is read from meta.yaml, so a sheet cannot say one thing
    while the corpus says another."""
    amp_id = meta.get("id") or path.parent.name
    style = meta.get("name_style") or ""
    title = f"{display_id(str(amp_id))} — {style}" if style else display_id(str(amp_id))
    ver = meta.get("verification") or {}
    status = str(ver.get("status") or "draft")
    date = ver.get("date") or meta.get("added") or ""
    rev = {"verified": "verified", "draft": "draft"}.get(status, status)
    rows = [f'    (title "{_esc(title)}")',
            f'    (date "{date}")',
            f'    (rev "{_esc(rev)}")',
            '    (company "Circuit Codex")',
            '    (comment 1 "Redrawn from circuit facts — not a reproduction of any factory drawing")',
            '    (comment 2 "CC-BY-SA 4.0 · circuitcodex.com")']
    src = (meta.get("sources") or [{}])[0].get("url", "")
    if src:
        rows.append(f'    (comment 3 "Values read from: {_esc(src)}")')
    return "  (title_block\n" + "\n".join(rows) + ")"
