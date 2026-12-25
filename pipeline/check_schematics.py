#!/usr/bin/env python3
"""CI gate: every amps/<id>/schematic.kicad_sch must parse, round-trip through
kiutils (KiCad 6+ grammar check), tokenize the way KiCanvas does — and be a
drawing a reader can actually read.

The grammar checks catch a file KiCanvas refuses to open. They said nothing
about the far more common failure: a file that opens and is unusable. Three
classes of that shipped to the live site simultaneously —

  * lettering printed through live circuitry (a B+ flag over the sheet title,
    three tremolo sentences over a phase-shift ladder, a bias note over the
    power supply's own symbols);
  * drawings laid onto a fixed A4/A3 sheet regardless of their size, so
    KiCanvas's fit-to-page default framed mostly blank paper;
  * content laid into the bottom-right corner, where KiCad's worksheet prints
    the title block over the top of it.

None of the three is visible to a parser, and all three are pure geometry. So
this gate reconstructs the drawing's geometry from the file itself — symbol
bodies and pins from the sheet's own `lib_symbols`, property and free text from
the stroke-font metrics — and fails on overlap, on intrusion into the title
block, and on a sheet the drawing does not fill.

Geometry is not the whole claim, though. A sheet can be perfectly legible and
still draw a circuit the file does not contain, because KiCad joins wires at
their ENDPOINTS: a pin sitting partway along a wire, or 0.6 mm short of one,
renders as a clean connection and is electrically open. `--connectivity` runs
the corpus's own connectivity extractor (`sch_nets.Nets`) over each sheet and
reports every pin whose net holds nothing else, with the distance from the pin
to the nearest ink so a fixer can tell a 0.64 mm gap from a 9.47 mm open.

    python3 check_schematics.py            # gate
    python3 check_schematics.py --report   # list every box that overlaps,
                                           #   and every isolated pin
    python3 check_schematics.py --connectivity=error   # gate on connectivity too
    python3 check_schematics.py --connectivity=selftest  # prove the check fails
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

from kiutils.schematic import Schematic

sys.path.insert(0, str(Path(__file__).resolve().parent))
from schematic_lib import (            # noqa: E402
    FRAME, TB_H, TB_W, label_box, text_box, _rot_local,
)
from sch_nets import Nets            # noqa: E402

ROOT = Path(__file__).resolve().parent.parent

# A box pair must share this much in BOTH axes before it counts as a clash.
# Stroke-font advance here is an estimate (schematic_lib.CHAR_W): re-ruling
# this gate with the renderer's true advance table was tried 2026-08-08 and
# red-flagged 28 of 34 sheets over abutments already judged sub-visual, so
# the gate keeps the coarse ruler while PLACEMENT aims with the true one
# (schematic_lib's two-rulers note). Asking for a real overlap rather than a
# touch keeps the estimate from inventing findings.
OVERLAP_MM = 0.8

# Which side of its anchor a global label's name letters on. KiCanvas (and
# KiCad) draw the text horizontally at 0/180 and vertically at 90/270, then
# take the side from the justification, NOT from the rotation: the flag body
# lies right/below of the anchor at 0/90 and left/above at 180/270. Only
# these pairings put the name inside the flag outline; any other justification
# letters the net name over the very wire the flag terminates — which is how
# 219 rotated labels shipped with their names struck through, because nothing
# in this gate modelled global-label text at all.
GLABEL_JUSTIFY = {0: "left", 90: "left", 180: "right", 270: "right"}
# Fraction of the sheet's DRAWABLE area the drawing must occupy — drawable
# meaning inside the 10 mm frame and above the title-block strip, the region a
# drawing is actually allowed to use. Measuring against the raw page instead
# would charge every sheet for furniture it cannot avoid, and would make the
# gate unsatisfiable for a small circuit. Every sheet this pipeline emits is
# cut to its own drawing and lands near 90%; the way to fall under the floor is
# to pin a paper size by hand and leave the drawing rattling around inside it.
UTILISATION_FLOOR = 0.62


def strict_tokenize_errors(text: str) -> list[str]:
    """Tokenize the way KiCanvas does — stricter than kiutils.

    kiutils forgives a raw double quote inside a string; KiCanvas's tokenizer
    throws and the schematic renders as a blank panel (the AC15 'Vibravox'
    incident). A string ends at the first unescaped quote, and the next
    non-space character must close or open an s-expression.
    """
    errors: list[str] = []
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c == '"':
            # A quote may only OPEN a string after whitespace or a paren —
            # a quote mid-atom is exactly where KiCanvas throws. (Two strings
            # back to back, '"Reference" "R"', are separated by a space and
            # are legal.)
            if i > 0 and text[i - 1] not in " \t\r\n(":
                errors.append(
                    f"quote opens mid-atom at index {i}: "
                    f"{text[max(0, i - 30):i + 12]!r}")
            j = i + 1
            while j < n:
                if text[j] == "\\":
                    j += 2
                    continue
                if text[j] == '"':
                    break
                j += 1
            if j >= n:
                errors.append(f"unterminated string opened at index {i}")
            i = j + 1
        else:
            i += 1
    return errors


# ---------------------------------------------------------------------------
# Geometry, reconstructed from the file
# ---------------------------------------------------------------------------
def _lib_geometry(sch: Schematic) -> dict[str, tuple]:
    """For each library symbol: (body box, [pin segment boxes]) in symbol space.

    Body and pins are kept apart on purpose. A tube is a circle in a square
    box; its bounding rectangle's corners are empty paper, and lettering placed
    there is correct, not a clash. Pins are thin — a 0.5 mm-wide segment each —
    so a designator sitting beside a pin stub does not read as an overlap
    either."""
    out: dict[str, tuple] = {}
    for lib in sch.libSymbols:
        bx: list[float] = []
        by: list[float] = []
        pins: list[tuple[float, float, float, float]] = []
        for unit in [lib, *lib.units]:
            for g in unit.graphicItems:
                for x, y in _shape_points(g):
                    bx.append(x)
                    by.append(y)
            for p in unit.pins:
                x, y, ang = p.position.X, p.position.Y, (p.position.angle or 0)
                dx, dy = {0: (-1, 0), 90: (0, -1), 180: (1, 0), 270: (0, 1)}[int(ang) % 360]
                ex, ey = x + dx * p.length, y + dy * p.length
                pins.append((min(x, ex) - 0.25, min(y, ey) - 0.25,
                             max(x, ex) + 0.25, max(y, ey) + 0.25))
        body = (min(bx), min(by), max(bx), max(by)) if bx else None
        out[lib.libId if ":" in lib.libId else f"cx:{lib.entryName}"] = (body, pins)
    return out


def _shape_points(g) -> list[tuple[float, float]]:
    name = type(g).__name__
    if name == "SyRect":
        return [(g.start.X, g.start.Y), (g.end.X, g.end.Y)]
    if name == "SyCircle":
        c, r = g.center, g.radius
        return [(c.X - r, c.Y - r), (c.X + r, c.Y + r)]
    if name == "SyArc":
        return [(g.start.X, g.start.Y), (g.mid.X, g.mid.Y), (g.end.X, g.end.Y)]
    if name == "SyPolyLine":
        return [(p.X, p.Y) for p in g.points]
    return []


def _place(box, x, y, rot, mirror) -> tuple[float, float, float, float]:
    pts = [_rot_local(a, b, rot, mirror)
           for a in (box[0], box[2]) for b in (box[1], box[3])]
    return (x + min(p[0] for p in pts), y + min(p[1] for p in pts),
            x + max(p[0] for p in pts), y + max(p[1] for p in pts))


def sheet_boxes(sch: Schematic) -> list[tuple[str, str, float, float, float, float]]:
    """Every inked element as (class, label, x0, y0, x1, y1)."""
    geo = _lib_geometry(sch)
    out: list[tuple] = []
    for s in sch.schematicSymbols:
        x, y = s.position.X, s.position.Y
        rot = int(s.position.angle or 0)
        mirror = s.mirror or ""
        body, pins = geo.get(s.libId, (None, []))
        ref = next((p.value for p in s.properties if p.key == "Reference"), s.libId)
        if body:
            out.append(("symbol", ref, *_place(body, x, y, rot, mirror)))
        for pin in pins:
            out.append(("pin", ref, *_place(pin, x, y, rot, mirror)))
        for p in s.properties:
            if p.effects and p.effects.hide:
                continue
            size = p.effects.font.height if p.effects else 1.27
            out.append(("property", f"{ref}.{p.key}={p.value}",
                        *text_box(p.value, p.position.X, p.position.Y, size)))
    for t in sch.texts:
        size = t.effects.font.height if t.effects else 1.6
        out.append(("text", t.text, *text_box(t.text, t.position.X, t.position.Y, size)))
    for lab in [*sch.globalLabels, *sch.labels, *sch.hierarchicalLabels]:
        out.append(("label", lab.text,
                    *label_box(lab.text, lab.position.X, lab.position.Y,
                               int(lab.position.angle or 0))))
    for g in sch.graphicalItems:
        pts = getattr(g, "points", None)
        if not pts:
            continue
        out.append(("wire", "", min(p.X for p in pts), min(p.Y for p in pts),
                    max(p.X for p in pts), max(p.Y for p in pts)))
    for j in sch.junctions:
        out.append(("wire", "", j.position.X - 0.4, j.position.Y - 0.4,
                    j.position.X + 0.4, j.position.Y + 0.4))
    return out


def _overlap(a, b) -> tuple[float, float]:
    """Shared extent of two (class, label, x0, y0, x1, y1) boxes, per axis."""
    return (min(a[4], b[4]) - max(a[2], b[2]),
            min(a[5], b[5]) - max(a[3], b[3]))


# Which class pairs are a defect. Wires cross symbols and each other by design;
# a pin ends inside its own body; lettering, however, must never be printed
# over another glyph or over live circuitry.
CLASH_PAIRS = {
    ("text", "symbol"), ("text", "text"), ("text", "property"), ("text", "label"),
    ("property", "symbol"), ("property", "property"), ("property", "label"),
    ("label", "symbol"), ("label", "label"),
    # schematic_lib.Sch.boxes() names its classes the same way, so the same
    # table drives the in-script debug view (see the module docstring).
    ("value", "symbol"), ("ref", "symbol"), ("spec", "symbol"),
}


def lint_sheet(sch: Schematic, boxes) -> list[str]:
    errs: list[str] = []

    # Global-label text geometry: the name must letter INSIDE the flag body,
    # which happens only when justification compensates rotation (see
    # GLABEL_JUSTIFY). The flag box itself is already in the collision set;
    # this clause pins the text to it.
    for lab in sch.globalLabels:
        rot = int(lab.position.angle or 0) % 360
        want = GLABEL_JUSTIFY.get(rot)
        have = (lab.effects and lab.effects.justify
                and lab.effects.justify.horizontally) or "left"
        if want and have != want:
            errs.append(f"global label {lab.text!r} at {rot} deg carries "
                        f"(justify {have}) — its name letters outside the flag, "
                        f"struck through by its own wire; needs (justify {want})")

    lettering = [b for b in boxes if b[0] in ("text", "property", "label", "symbol")]
    for i, a in enumerate(lettering):
        for b in lettering[i + 1:]:
            pair = (a[0], b[0]) if (a[0], b[0]) in CLASH_PAIRS else (b[0], a[0])
            if pair not in CLASH_PAIRS:
                continue
            ox, oy = _overlap(a, b)
            if ox >= OVERLAP_MM and oy >= OVERLAP_MM:
                errs.append(f"overlap {a[0]} {a[1]!r} x {b[0]} {b[1]!r} "
                            f"({ox:.1f} x {oy:.1f} mm)")

    paper = sch.paper
    std = {"A0": (1189, 841), "A1": (841, 594), "A2": (594, 420),
           "A3": (420, 297), "A4": (297, 210), "A5": (210, 148)}
    if paper.paperSize == "User":
        pw, ph = paper.width, paper.height
    else:
        pw, ph = std.get(paper.paperSize, (297, 210))
        if paper.portrait:
            pw, ph = ph, pw

    # KiCad's worksheet hangs a 110 x 34 mm title block off the bottom-right
    # corner and prints it over anything laid there.
    tb = (pw - TB_W, ph - TB_H, pw, ph)
    for b in boxes:
        ox = min(b[4], tb[2]) - max(b[2], tb[0])
        oy = min(b[5], tb[3]) - max(b[3], tb[1])
        if ox > 0 and oy > 0:
            errs.append(f"title-block region holds {b[0]} {b[1]!r}")
    for b in boxes:
        if b[2] < FRAME - 0.5 or b[3] < FRAME - 0.5 or b[4] > pw - FRAME + 0.5 or b[5] > ph - FRAME + 0.5:
            errs.append(f"outside the {FRAME:g} mm frame: {b[0]} {b[1]!r}")

    if boxes:
        x0 = min(b[2] for b in boxes)
        y0 = min(b[3] for b in boxes)
        x1 = max(b[4] for b in boxes)
        y1 = max(b[5] for b in boxes)
        draw_w = max(pw - 2 * FRAME, 1.0)
        draw_h = max(ph - FRAME - TB_H, 1.0)
        util = ((x1 - x0) * (y1 - y0)) / (draw_w * draw_h)
        if util < UTILISATION_FLOOR:
            errs.append(f"sheet utilisation {util:.0%} < {UTILISATION_FLOOR:.0%} "
                        f"— drawing {x1 - x0:.0f}x{y1 - y0:.0f} in a "
                        f"{draw_w:.0f}x{draw_h:.0f} drawable area "
                        f"({pw:.0f}x{ph:.0f} paper)")
    return errs


# ---------------------------------------------------------------------------
# Connectivity: does the sheet's file make the connections its picture shows?
# ---------------------------------------------------------------------------
# The geometry lint above proves a sheet is readable. It cannot prove the sheet
# is true. KiCad's connectivity engine matches connection POINTS — a wire joins
# at its two ends and nowhere else — so a pin that stops 0.64 mm short of a bus,
# or lands partway along one, draws as a finished connection and carries no
# current. Six sheets shipped a phase inverter whose tail was drawn onto the
# wrong electrode this way, three of them under a verified badge, and no gate in
# the repo could see it: the netlists were right and the drawings were not.
#
# `sch_nets.Nets` already rebuilds the nets the way KiCad does. This wires its
# dormant `isolated_pins()` into the gate: every symbol pin must share its net
# with at least one other pin or label.
#
# Distance matters to whoever fixes it, so each finding carries the gap from the
# pin to the nearest ink. 0.00 mm means the pin sits on a dead stub; a fraction
# of a millimetre is a lead that stops short and looks connected at page zoom; a
# centimetre is a part drawn with no leads at all. They are three different
# repairs.
GAP_NEAR_MM = 1.5          # under this, the break is invisible at page zoom

# Blocking since 2026-09-02, when the corpus reached zero isolated pins (it had
# 251 on 26 sheets the day the check was written). `--connectivity=<mode>` on the
# command line beats CX_CONNECTIVITY in the environment, which beats this.
CONNECTIVITY_DEFAULT = "error"
ALLOWLIST = Path(__file__).resolve().parent / "sch_open_pins.yaml"


def _seg_distance(p: tuple, a: tuple, b: tuple) -> float:
    (x, y), (x1, y1), (x2, y2) = p, a, b
    dx, dy = x2 - x1, y2 - y1
    span = dx * dx + dy * dy
    if span < 1e-12:
        return ((x - x1) ** 2 + (y - y1) ** 2) ** 0.5
    tt = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / span))
    return ((x - x1 - tt * dx) ** 2 + (y - y1 - tt * dy) ** 2) ** 0.5


def isolated_pin_report(path: Path) -> list[tuple[str, float, bool]]:
    """[(pin, mm of gap, has a lead), ...] for every pin whose net holds
    nothing else.

    The gap measured is the one a fixer has to close: from anywhere on the
    dangling pin's own net — the pin and any stub wire hanging off it — to the
    nearest ink that belongs to a DIFFERENT net. Measuring to the nearest ink
    of any kind would read 0.00 mm for every pin that ends a stub going
    nowhere, which is true and useless. This says instead how far the stub
    stops short: 0.64 mm is a lead that looks joined at page zoom, 9.47 mm is a
    lead drawn to the wrong electrode, 45 mm is a valve nobody wired at all.

    The third field says whether a wire is attached to the pin at all, because
    the two cases are different repairs. A pin with a lead has a stub going
    nowhere: the wire exists and stops in the wrong place, so the fix is the
    coordinate it stops at. A bare pin was never wired at all, and the fix is
    to draw the lead. Both read as connected on the page, which is why both
    are here.
    """
    nets = Nets(path)
    bad = nets.isolated_pins()
    if not bad:
        return []

    segs = []
    for w in nets.sch.graphicalItems:
        if getattr(w, "type", None) != "wire":
            continue
        a = (w.points[0].X, w.points[0].Y)
        b = (w.points[1].X, w.points[1].Y)
        segs.append((nets.at(*a), a, b))
    marks = [(nets.at(j.position.X, j.position.Y), (j.position.X, j.position.Y))
             for j in nets.sch.junctions]
    for anchors in nets.labels.values():
        marks.extend((nets.dsu.find(a), a) for a in anchors)
    for ref, pinmap in nets.pins.items():
        marks.extend((nets.dsu.find(q), q) for q in pinmap.values())

    out = []
    for name in bad:
        ref, num = name.rsplit(".", 1)
        pt = nets.pins[ref][num]
        net = nets.dsu.find(pt)
        # the dangling net's own ink: the pin, plus the ends of any stub on it
        mine = [pt]
        for owner, a, b in segs:
            if owner == net:
                mine.extend((a, b))
        gaps = [_seg_distance(q, a, b)
                for owner, a, b in segs if owner != net for q in mine]
        gaps += [((q[0] - m[0]) ** 2 + (q[1] - m[1]) ** 2) ** 0.5
                 for owner, m in marks if owner != net for q in mine]
        has_lead = any(owner == net for owner, _, _ in segs)
        out.append((name, min(gaps) if gaps else float("inf"), has_lead))
    return out


def dangling_label_report(path: Path) -> list[tuple[str, tuple, float]]:
    """[(label name, anchor, mm to the nearest wire or pin), ...] for every
    label whose anchor touches no wire (end or interior), no pin and no
    junction dot.

    KiCad joins a label to a net only where its anchor sits on one. A label
    drawn a few millimetres short of its wire still ties together every OTHER
    label carrying its name, so nothing on the sheet reads as an isolated pin:
    the wire it was meant to name is simply a separate net. That is how the
    dry path into the AB763 family's mixer grid went missing on claimed sheets
    (the MIXG label 4 mm off its wire on the Deluxe, the Super and the Twin),
    and why the isolated-pin check above could not see it."""
    from sch_nets import _key, _on_segment
    nets = Nets(path)
    segs = [(_key(w.points[0].X, w.points[0].Y), _key(w.points[1].X, w.points[1].Y))
            for w in nets.sch.graphicalItems if getattr(w, "type", None) == "wire"]
    pins = {q for pinmap in nets.pins.values() for q in pinmap.values()}
    juncs = {_key(j.position.X, j.position.Y) for j in nets.sch.junctions}
    out = []
    for name, anchors in sorted(nets.labels.items()):
        for a in anchors:
            if a in pins or a in juncs or any(_on_segment(a, s0, s1) for s0, s1 in segs):
                continue
            gaps = [_seg_distance(a, s0, s1) for s0, s1 in segs]
            gaps += [((a[0] - q[0]) ** 2 + (a[1] - q[1]) ** 2) ** 0.5 for q in pins]
            out.append((name, a, min(gaps) if gaps else float("inf")))
    return out


def shorted_part_report(path: Path) -> list[tuple[str, str, list]]:
    """[(reference, library id, the net's members), ...] for every two-terminal
    symbol whose two pins the drawing puts on ONE net.

    A resistor, capacitor or diode with both ends on one node does nothing, so
    a drawing that shows one is always wrong — and nothing else sees it when
    the part sits outside the DC netlist (a coupler, a tremolo-ladder part). On
    the AB763 the phase inverter's .001 had both ends on V6A's grid, so the mix
    node reached no inverter at all; on the Super a tremolo resistor was
    grounded at both ends."""
    nets = Nets(path)
    lib = {}
    for sym in nets.sch.schematicSymbols:
        ref = next((pr.value for pr in sym.properties if pr.key == "Reference"), None)
        if ref:
            lib[ref] = sym.libId
    out = []
    for ref, pinmap in sorted(nets.pins.items()):
        if len(pinmap) != 2:
            continue
        a, b = (pinmap[k] for k in sorted(pinmap))
        if nets.dsu.find(a) == nets.dsu.find(b):
            out.append((ref, lib.get(ref, "?"), nets.net_members(nets.dsu.find(a))))
    return out


def _load_allowlist() -> dict[str, dict[str, str]]:
    """{amp: {pin: reason}} — pins this corpus draws open on purpose."""
    if not ALLOWLIST.exists():
        return {}
    import yaml
    doc = yaml.safe_load(ALLOWLIST.read_text()) or {}
    out: dict[str, dict[str, str]] = {}
    for amp, entries in (doc.get("amps") or {}).items():
        for e in entries or []:
            pin = str(e.get("pin", "")).strip()
            reason = str(e.get("reason", "")).strip()
            if not pin:
                raise ValueError(f"{ALLOWLIST.name}: {amp} has an entry with no pin")
            if len(reason) < 12:
                raise ValueError(
                    f"{ALLOWLIST.name}: {amp} {pin} needs a reason sentence saying "
                    f"why that end is open on purpose")
            out.setdefault(amp, {})[pin] = reason
    return out


def describe_gap(mm: float, has_lead: bool = True) -> str:
    """How far short the pin stops, and whether it has a lead to move."""
    lead = "stub stops short" if has_lead else "no lead drawn"
    if mm == float("inf"):
        return f"nothing else on the sheet · {lead}"
    if mm < 0.005:
        return f"touching another net 0.00 mm, needs a junction · {lead}"
    if mm < GAP_NEAR_MM:
        return f"gap {mm:.2f} mm · {lead}"
    return f"open {mm:.2f} mm · {lead}"


def connectivity_findings(path: Path, waived: dict[str, str]) -> tuple[list, list]:
    """(findings, stale waivers) for one sheet."""
    found = isolated_pin_report(path)
    live = [r for r in found if r[0] not in waived]
    names = {r[0] for r in found}
    stale = [n for n in waived if n not in names]
    return live, stale


def connectivity_selftest() -> int:
    """A gate that cannot fail proves nothing. Plant an open on a clean net and
    require the check to name it.

    The fault is the commonest real one: a lead deleted so a pin that the
    picture still shows joined to the cathode bus is joined to nothing."""
    import re
    import shutil
    src = ROOT / "amps" / "5e3" / "schematic.kicad_sch"
    target = "RK1.1"
    before = {r[0] for r in isolated_pin_report(src)}
    if target in before:
        print(f"SELFTEST INCONCLUSIVE: {target} is already isolated on the 5E3")
        return 1
    nets = Nets(src)
    ref, num = target.split(".")
    px, py = nets.pins[ref][num]
    text = src.read_text()
    # Every wire whose end lands on that pin — the leads the picture draws.
    pattern = re.compile(
        r"  \(wire \(pts [^\n]*\)\n    \(stroke[^\n]*\)\n?", re.M)
    kept, cut = [], 0
    for m in pattern.finditer(text):
        ends = [(float(a), float(b)) for a, b in
                re.findall(r"\(xy (-?[\d.]+) (-?[\d.]+)\)", m.group(0))]
        if any(abs(x - px) < 1e-3 and abs(y - py) < 1e-3 for x, y in ends):
            kept.append((m.start(), m.end()))
            cut += 1
    if not cut:
        print(f"SELFTEST INCONCLUSIVE: no wire ends on {target}")
        return 1
    for start, end in reversed(kept):
        text = text[:start] + text[end:]
    with tempfile.TemporaryDirectory() as tmpdir:
        planted = Path(tmpdir) / "schematic.kicad_sch"
        shutil.copy(src, planted)
        planted.write_text(text)
        after = {r[0] for r in isolated_pin_report(planted)}
    gained = after - before
    if target not in gained:
        print(f"SELFTEST FAILED: deleting {cut} lead(s) at {target} left the "
              f"connectivity check silent (new findings: {sorted(gained)})")
        return 1
    print(f"selftest ok: deleting the {cut} lead(s) drawn to {target} on the 5E3 "
          f"is caught as an isolated pin ({len(gained)} new finding(s))")
    rc = label_selftest(src)
    return rc or part_selftest(src)


def label_selftest(src: Path) -> int:
    """Move one global label 4 mm along x, off its wire — the AB763 family's
    MIXG fault — and require the dangling-label check to name it."""
    import re
    import shutil
    if dangling_label_report(src):
        print("SELFTEST INCONCLUSIVE: the 5E3 already has a dangling label")
        return 1
    text = src.read_text()
    m = re.search(r'\(global_label "([^"]+)"[^\n]*?\(at (-?[\d.]+) (-?[\d.]+)', text)
    if not m:
        print("SELFTEST INCONCLUSIVE: no global label on the 5E3")
        return 1
    name, x, y = m.group(1), float(m.group(2)), float(m.group(3))
    # Moving a label ALONG its wire leaves it on the wire; choose the first
    # offset that the original geometry proves lands on no wire and no pin.
    from sch_nets import _key, _on_segment
    nets = Nets(src)
    segs = [(_key(w.points[0].X, w.points[0].Y), _key(w.points[1].X, w.points[1].Y))
            for w in nets.sch.graphicalItems if getattr(w, "type", None) == "wire"]
    pins = {q for pinmap in nets.pins.values() for q in pinmap.values()}
    for dx, dy in ((4, 0), (-4, 0), (0, 4), (0, -4), (4, 4.13), (-4, -4.13)):
        q = _key(x + dx, y + dy)
        if q not in pins and not any(_on_segment(q, s0, s1) for s0, s1 in segs):
            break
    else:
        print(f"SELFTEST INCONCLUSIVE: every trial offset of <{name}> lands on ink")
        return 1
    moved = (text[:m.start(2)] + f"{x + dx:g} {y + dy:g}" + text[m.end(3):])
    with tempfile.TemporaryDirectory() as tmpdir:
        planted = Path(tmpdir) / "schematic.kicad_sch"
        shutil.copy(src, planted)
        planted.write_text(moved)
        found = dangling_label_report(planted)
    if not any(n == name for n, _, _ in found):
        print(f"SELFTEST FAILED: <{name}> moved ({dx:+g}, {dy:+g}) mm off its wire was not reported ({found})")
        return 1
    print(f"selftest ok: <{name}> moved ({dx:+g}, {dy:+g}) mm off its wire on the 5E3 is "
          f"caught as a label touching no wire or pin")
    return 0


# A wire may overlap a two-pin part's lead (leads are about 1.3 mm); past that
# it runs over the body.
LEAD_OVERLAP_MM = 1.3


def overdrawn_part_report(path: Path) -> list[tuple[str, float]]:
    """[(reference, mm), ...] for every two-terminal part with a wire drawn
    along its own axis, over its body.

    The net list is right in this case, because KiCad joins wires at their
    ends. The picture is wrong: a wire over a capacitor's plates reads as a
    short, and one part-way down a resistor reads as a tap. The 6G2's 56K tail
    resistor was live like that until 2026-12-25."""
    nets = Nets(path)
    wires = [[(q.X, q.Y) for q in g.points] for g in nets.sch.graphicalItems
             if getattr(g, "type", "") == "wire"]
    out = []
    for ref, pinmap in sorted(nets.pins.items()):
        if len(pinmap) != 2:
            continue
        p, q = pinmap.values()
        for axis in (0, 1):
            other = 1 - axis
            if abs(p[other] - q[other]) > 0.01:
                continue
            lo, hi = sorted((p[axis], q[axis]))
            worst = 0.0
            for w in wires:
                for a, b in zip(w, w[1:]):
                    if abs(a[other] - p[other]) < 0.01 and abs(b[other] - p[other]) < 0.01:
                        s, e = sorted((a[axis], b[axis]))
                        worst = max(worst, min(hi, e) - max(lo, s))
            if worst > LEAD_OVERLAP_MM:
                out.append((ref, worst))
    return out


def part_selftest(src: Path) -> int:
    """Draw a wire from one pin of a two-terminal part to its other pin — the
    AB763's .001 that sat with both ends on one grid — and require the
    shorted-part check to name the part."""
    import re
    import shutil
    target = "RK1"
    if any(r == target for r, _, _ in shorted_part_report(src)):
        print(f"SELFTEST INCONCLUSIVE: {target} is already shorted on the 5E3")
        return 1
    nets = Nets(src)
    pins = nets.pins.get(target, {})
    if len(pins) != 2:
        print(f"SELFTEST INCONCLUSIVE: {target} is not a two-terminal part on the 5E3")
        return 1
    (x1, y1), (x2, y2) = (pins[k] for k in sorted(pins))
    text = src.read_text()
    m = re.search(r"  \(wire \(pts [^\n]*\)\n    \(stroke[^\n]*\)\n?(    \(uuid [^\n]*\)\n)?", text)
    if not m:
        print("SELFTEST INCONCLUSIVE: no wire block to copy on the 5E3")
        return 1
    block = m.group(0)
    new = re.sub(r"\(pts [^\n]*\)", f"(pts (xy {x1:g} {y1:g}) (xy {x2:g} {y2:g}))", block, count=1)
    new = re.sub(r'\(uuid "?[0-9a-fA-F-]+"?\)', '(uuid "00000000-0000-4000-8000-00000000beef")', new)
    planted_text = text[:m.end()] + new + text[m.end():]
    with tempfile.TemporaryDirectory() as tmpdir:
        planted = Path(tmpdir) / "schematic.kicad_sch"
        shutil.copy(src, planted)
        planted.write_text(planted_text)
        found = shorted_part_report(planted)
        over = overdrawn_part_report(planted)
    if not any(r == target for r, _, _ in found):
        print(f"SELFTEST FAILED: a wire across {target}'s two pins was not reported ({found})")
        return 1
    if not any(r == target for r, _ in over):
        print(f"SELFTEST FAILED: a wire over {target}'s body was not reported ({over})")
        return 1
    print(f"selftest ok: a wire drawn across {target}'s two pins on the 5E3 is caught as a "
          f"part shorted by the drawing")
    print(f"selftest ok: a wire drawn over {target}'s body on the 5E3 is caught")
    return 0


def main() -> int:
    import os
    report = "--report" in sys.argv
    mode = os.environ.get("CX_CONNECTIVITY", CONNECTIVITY_DEFAULT)
    for arg in sys.argv[1:]:
        if arg.startswith("--connectivity="):
            mode = arg.split("=", 1)[1]
        elif arg == "--connectivity":
            mode = "error"
    if mode not in ("off", "warn", "error", "selftest"):
        print(f"unknown --connectivity mode {mode!r} "
              f"(off | warn | error | selftest)")
        return 2
    if mode == "selftest":
        return connectivity_selftest()

    allow = _load_allowlist() if mode != "off" else {}
    conn_total = 0
    conn_sheets = 0
    conn_failures = 0
    dang_total = 0
    short_total = 0
    over_total = 0
    dang_sheets = 0

    files = sorted((ROOT / "amps").glob("*/schematic.kicad_sch"))
    failures = 0
    for f in files:
        try:
            sch = Schematic.from_file(str(f))
            with tempfile.NamedTemporaryFile(suffix=".kicad_sch", delete=True) as tmp:
                sch.to_file(tmp.name)
            strict = strict_tokenize_errors(f.read_text())
            if strict:
                raise ValueError(
                    "KiCanvas-strict tokenization failed: " + "; ".join(strict[:3]))
            tb = sch.titleBlock
            if not tb or not tb.title or not tb.date:
                raise ValueError("empty title block (title/date) — the sheet "
                                 "must name itself from meta.yaml")
            errs = lint_sheet(sch, sheet_boxes(sch))
            if errs:
                raise ValueError(f"{len(errs)} layout problem(s): "
                                 + ("; ".join(errs) if report else "; ".join(errs[:4])))
            print(f"ok   {f.relative_to(ROOT)}: {len(sch.schematicSymbols)} symbols")
        except Exception as exc:  # noqa: BLE001 — any parse failure is a CI failure
            print(f"FAIL {f.relative_to(ROOT)}: {exc}")
            failures += 1
            continue

        if mode == "off":
            continue
        amp = f.parent.name
        waived = allow.get(amp, {})
        found, stale = connectivity_findings(f, waived)
        if found:
            conn_total += len(found)
            conn_sheets += 1
            word = "FAIL" if mode == "error" else "warn"
            print(f"{word} {amp}: {len(found)} isolated pin(s) — drawn as "
                  f"connected, wired to nothing")
            # Worst first: the widest gap is the one that says what went
            # wrong on the sheet, and it is what a truncated view must show.
            ranked = sorted(found, key=lambda r: -r[1])
            shown = ranked if report else ranked[:4]
            for name, mm, has_lead in shown:
                print(f"       {name:<12} {describe_gap(mm, has_lead)}")
            if not report and len(found) > len(shown):
                print(f"       … {len(found) - len(shown)} more (--report)")
        if stale:
            print(f"{'FAIL' if mode == 'error' else 'warn'} {amp}: "
                  f"sch_open_pins.yaml still waives {', '.join(sorted(stale))}, "
                  f"which no longer hang open — delete the entry")
        dangling = dangling_label_report(f)
        if dangling:
            dang_total += len(dangling)
            dang_sheets += 1
            word = "FAIL" if mode == "error" else "warn"
            print(f"{word} {amp}: {len(dangling)} label(s) touching no wire or pin — "
                  f"the name joins its other labels, the anchor joins nothing")
            ranked = sorted(dangling, key=lambda r: -r[2])
            for name, a, mm in (ranked if report else ranked[:4]):
                print(f"       <{name}> at ({a[0]:.2f}, {a[1]:.2f}), {mm:.2f} mm from the nearest wire or pin")
            if not report and len(ranked) > 4:
                print(f"       … {len(ranked) - 4} more (--report)")
        shorted = shorted_part_report(f)
        if shorted:
            short_total += len(shorted)
            word = "FAIL" if mode == "error" else "warn"
            print(f"{word} {amp}: {len(shorted)} two-terminal part(s) with both pins on one net")
            for ref, lib, members in shorted:
                more = " …" if len(members) > 6 else ""
                print(f"       {ref} ({lib}): {', '.join(members[:6])}{more}")
        overdrawn = overdrawn_part_report(f)
        if overdrawn:
            over_total += len(overdrawn)
            print(f"{'FAIL' if mode == 'error' else 'warn'} {amp}: wire drawn over the body of "
                  + ", ".join(f"{r} ({mm:.1f} mm)" for r, mm in overdrawn))
        if mode == "error" and (found or stale or dangling or shorted or overdrawn):
            conn_failures += 1

    print(f"checked {len(files)} schematic(s), {failures} failure(s)")
    if mode != "off":
        tail = {"warn": "REPORT ONLY — run --connectivity=error to gate on it",
                "error": f"{conn_failures} sheet(s) failed"}[mode]
        waived_n = sum(len(v) for v in allow.values())
        print(f"connectivity: {conn_total} isolated pin(s) on {conn_sheets} "
              f"sheet(s), {waived_n} waived — {tail}")
        print(f"labels: {dang_total} touching no wire or pin on {dang_sheets} sheet(s)")
        print(f"parts: {short_total} two-terminal part(s) with both pins on one net")
        print(f"wires: {over_total} part(s) with a wire drawn over the body")
    return 1 if (failures or conn_failures) else 0


if __name__ == "__main__":
    sys.exit(main())
