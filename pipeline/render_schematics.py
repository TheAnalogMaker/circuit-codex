#!/usr/bin/env python3
"""Render amps/<id>/schematic.kicad_sch as a drawn sheet: amps/<id>/schematic.svg.

The KiCad file stays the source of record. Every wire, pin, junction and ground
here is read from it, so the checks that prove that file against the netlist
(verify_schematic_nets.py) and against the board (verify_sheet_vs_board.py)
cover what this sheet connects. What this script decides is only how it looks:
factory-style symbols, ground signs instead of GND flags, lettering placed by
its own search, and volts lettered where a meter goes.

Volts come from voltages.yaml (the cited reference figure) and, where that has
none or the figure is disputed, from reference/op-points.yaml (the simulated
one, in round brackets; a supply the netlist is given, in square ones). A pin gets a figure only if verify_schematic_nets solves its
net to a netlist node. Nothing is guessed: an unsolved net carries no figure.

A capacitor gets a '+' only where the DC sign is known: one end on ground, the
other on a node or rail whose volts are known, or on a cathode pin; or the parts
list says "+ to ground". One with no known sign is reported, and fails --check.

    python3 render_schematics.py            # every amp that has a sheet
    python3 render_schematics.py 5e3        # one amp, or a new sheet
    python3 render_schematics.py --check    # committed SVGs match, lettering clear
"""
from __future__ import annotations

import math
import re
import sys
from pathlib import Path

import yaml

import verify_schematic_nets as vsn
import verify_sheet_vs_board as vsb
from sch_nets import _transform
from verify_layout_nets import node_volts

ROOT = Path(__file__).resolve().parent.parent
AMPS = ROOT / "amps"


def drawn() -> list:
    """The amps with a sheet: committing schematic.svg is what adds one, after
    someone has looked at it (CONTRIBUTING.md, "The drawn sheet")."""
    return sorted(p.parent.name for p in AMPS.glob("*/schematic.svg"))

U = 8.0                       # drawing units per mm of the KiCad sheet
INK, PAPER, MUTED = "#1c1812", "#f3ead2", "#6b5d47"
REFV, SIMV = "#9b2d1f", "#285a86"
FONT = "'Avenir Next Condensed','Arial Narrow','Helvetica Neue',Arial,sans-serif"
W_WIRE, W_SYM = 0.26, 0.34    # mm
SZ_VAL, SZ_REF, SZ_TUBE, SZ_RAIL, SZ_VOLT, SZ_PIN = 2.35, 1.75, 2.9, 2.1, 2.05, 1.45

esc = lambda t: str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
n = lambda v: f"{v * U:.1f}".rstrip("0").rstrip(".")


# Advance widths in em, the wider of Avenir Next Condensed Demi and Arial Narrow
# Bold, so lettering placed clear in one is clear in the other.
_ADV = {0.25: "'|,.ijl ", 0.27: "I/\\f()-[]`·", 0.32: "t:;!r{}", 0.41: '"z', 0.46: "aceksvxyJ#–*",
        0.51: "0123456789bdghopqFLTZ$?_nu", 0.59: "EPSVXYµABCDHKNRU&", 0.67: "wGOQΩ+<=>^~−≈",
        0.77: "%½MmW", 0.82: "@—"}
ADV = {c: w for w, cs in _ADV.items() for c in cs}


def tw(s: str, size: float) -> float:
    return sum(ADV.get(c, 0.6) for c in s) * size


def seg_box(a, b, pad=0.35):
    return (min(a[0], b[0]) - pad, min(a[1], b[1]) - pad, max(a[0], b[0]) + pad, max(a[1], b[1]) + pad)


def overlap(a, b) -> float:
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    return w * h if w > 0 and h > 0 else 0.0


def apart(a, b) -> float:
    return math.hypot(max(a[0] - b[2], b[0] - a[2], 0), max(a[1] - b[3], b[1] - a[3], 0))


# ---- values ---------------------------------------------------------------
def pretty(value: str, kind: str, rating: str | None) -> str:
    """The sheet's own value with its unit written out: .1u -> .1 µF."""
    v = value
    if kind in ("C", "DUALCAN"):
        v = re.sub(r"^([\d.]+)u$", r"\1 µF", v)
        v = re.sub(r"^([\d.]+)p$", r"\1 pF", v)
        if rating and "V" not in v:
            v += f" {rating}"
    return v.replace("k", "K") if kind in ("R", "POT", "POT_TAP") else v


def fmt_volts(v: float, printed: bool = False) -> str:
    """A simulated figure is rounded; a printed one is lettered as the source gives it."""
    a = abs(v)
    t = f"{v:g}" if printed else f"{v:.0f}" if a >= 100 else f"{v:.1f}"
    if t.endswith(".0"):
        t = t[:-2]
    return t.replace("-", "−") + " V"


class Sheet:
    def __init__(self, amp: str):
        self.amp = amp
        d = AMPS / amp
        self.meta = yaml.safe_load((d / "meta.yaml").read_text())
        self.res = vsn.check_amp(amp)
        self.G, self.M = self.res.graph, self.res.node_of_root
        self.sch = self.G.nets.sch
        volt = yaml.safe_load((d / "voltages.yaml").read_text()) or {}
        self.volt = volt.get("nodes") or {}
        self.plate_chart = volt.get("output_plate_chart")           # printed at the output plates
        nv = node_volts(amp)
        self.sim = {k: v for k, (v, _) in nv.items()}               # solved nodes + driven rails
        self.driven = {k for k, (_, why) in nv.items() if why.startswith("ideal source")}
        bom = yaml.safe_load((d / "bom.yaml").read_text())["items"]
        self.bom = {str(i.get("ref")): i for i in bom}
        self.solid: list = []      # boxes lettering must keep off
        self.placed: list = []     # (box, what) of placed lettering
        self.clash: list = []
        self.unsigned: list = []   # electrolytics whose + nothing states
        self.crossed: list = []    # electrolytics the board and the sheet sign differently
        self.board = None          # (sheet, board, nets) once polarity needs it
        self.wire_out, self.sym_out, self.text_out = [], [], []

    # ---- volts --------------------------------------------------------
    def node(self, root):
        return self.M.get(root)

    def reading(self, node):
        """(text, kind) or None; kind is True for a reference figure, False for
        a simulated one, None for a supply the netlist is given."""
        if node in (None, "0"):
            return None
        row = self.volt.get(node) or {}
        if row.get("chart") is not None and not row.get("disputed"):
            return fmt_volts(float(row["chart"]), True), True
        if node in self.sim:
            # A supply the netlist is given is an input, not a result: it gets
            # square brackets and its own line in the key.
            v = fmt_volts(self.sim[node])
            return (f"[{v}]", None) if node in self.driven else (f"({v})", False)
        return None

    def sign(self, root):
        """+1 / -1 / None: the DC sign of a net, where something states it."""
        node = self.node(root)
        row = self.volt.get(node) or {}
        v = row.get("chart") if row.get("chart") is not None else self.sim.get(node)
        if v is not None and abs(float(v)) > 0.2:
            return 1 if float(v) > 0 else -1
        for m in self.members.get(root, ()):
            if re.fullmatch(r"<B\+[\dV]?>", m):
                return 1
            if re.fullmatch(r"<[-−]\d+V>", m):
                return -1
            ref, _, num = m.rpartition(".")
            if self.G.lib.get(ref) in ("cx:TRIODE",) and num == "3":
                return 1
            if self.G.lib.get(ref) == "cx:PENTODE" and num == "4":
                return 1
        return None

    def can_sign(self, root):
        """sign(), or that of the rectifier whose DC side this net is: positive
        at a cathode, negative at an anode. A net a resistor away from a rail is
        NOT taken to share its sign: that got the AA1164's bias filter wrong."""
        if self.sign(root):
            return self.sign(root)
        far = {{"2": 1, "1": -1}[m.rpartition(".")[2]] for m in self.members.get(root, ())
               if self.G.lib.get(m.rpartition(".")[0]) in ("cx:DIODE_TUBE", "cx:DIODE_SS")}
        return far.pop() if len(far) == 1 else None

    # ---- output helpers ------------------------------------------------
    def line(self, pts, w=W_SYM, extra=""):
        p = " ".join(f"{n(x)},{n(y)}" for x, y in pts)
        return (f'<polyline points="{p}" fill="none" stroke="{INK}" stroke-width="{n(w)}" '
                f'stroke-linecap="round" stroke-linejoin="round"{extra}/>')

    def letter(self, x, y, s, size, fill=INK, anchor="start", weight=600, style="", attrs=""):
        st = f' font-style="{style}"' if style else ""
        self.text_out.append(
            f'<text x="{n(x)}" y="{n(y)}" font-size="{n(size)}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{fill}"{st}{attrs}>{esc(s)}</text>')

    # ---- symbols -------------------------------------------------------
    def symbols(self):
        libs = {(l.libId if ":" in l.libId else f"cx:{l.entryName}"): l for l in self.sch.libSymbols}
        self.items = []
        for s in self.sch.schematicSymbols:
            props = {p.key: p for p in s.properties}
            ref, val = props["Reference"].value, props["Value"].value
            kind = s.libId.replace("cx:", "")
            ang = int(s.position.angle or 0) % 360

            def at(x, y, s=s, ang=ang):
                dx, dy = _transform(x, y, ang, s.mirror)
                return s.position.X + dx, s.position.Y + dy
            out, ext = self.glyph(kind, libs[s.libId], at, ref)
            xs, ys = [p[0] for p in ext], [p[1] for p in ext]
            box = (min(xs) - 0.3, min(ys) - 0.3, max(xs) + 0.3, max(ys) + 0.3)
            self.solid.append(box)
            bref = ref if ref in self.bom else re.sub(r"[A-D]$", "", ref)
            row = self.bom.get(bref) or {}
            rating = re.search(r"\b(\d+)\s*V\b", str(row.get("value", "")))
            title = " — ".join(t for t in (ref, str(row.get("value") or val), row.get("role") or row.get("part")) if t)
            self.sym_out.append(f'<g data-ref="{esc(ref)}" data-part="{esc(bref)}" data-layer="part">'
                                f"<title>{esc(title)}</title>{''.join(out)}</g>")
            # leads run from the body to the pin; a letter must not sit on one
            for num, p in self.G.nets.pins.get(ref, {}).items():
                q = (min(max(p[0], box[0]), box[2]), min(max(p[1], box[1]), box[3]))
                self.solid.append(seg_box(p, q, 0.25))
            many = re.search(r"\(×(\d)\)", str(row.get("value", "")))
            self.items.append(dict(ref=ref, val=(f"{many.group(1)} × " if many else "")
                                   + pretty(val, kind, rating.group(1) + " V" if rating else None),
                                   kind=kind, box=box, c=(s.position.X, s.position.Y),
                                   upright=ang % 180 == 0 and kind not in ("OT_PP", "OT_SE", "PT", "CHOKE", "TANK", "OPTO")))

    def glyph(self, kind, lib, at, ref):
        """(svg parts, extent points) — own symbols for R, C and pots, the
        library's own graphics for the rest."""
        zig = [(0, 2.54)] + [((0.95 if i % 2 else -0.95), 2.54 - 0.4233 - i * 0.8466) for i in range(6)] + [(0, -2.54)]
        L = lambda pts, w=W_SYM: self.line([at(*p) for p in pts], w)
        if kind == "R":
            return ([L([(0, 3.81), (0, 2.54)], W_WIRE), L(zig), L([(0, -2.54), (0, -3.81)], W_WIRE)],
                    [at(-0.95, 2.54), at(0.95, -2.54)])
        if kind in ("POT",):
            return ([L([(0, 3.81), (0, 2.54)], W_WIRE), L(zig), L([(0, -2.54), (0, -3.81)], W_WIRE),
                     L([(5.08, 0), (1.3, 0)], W_WIRE), L([(2.3, 0.62), (1.2, 0), (2.3, -0.62)])],
                    [at(-0.95, 2.54), at(2.3, -2.54)])
        if kind == "C":
            up = self.plus_pin(ref)
            out = [L([(0, 3.81), (0, 0.5)], W_WIRE), L([(0, -0.5), (0, -3.81)], W_WIRE)]
            if self.polar(ref):
                # straight plate = positive, curved plate = negative
                f = -1 if up == "2" else 1
                arc = [(x / 10, f * (-0.5 - 0.055 * (x / 10) ** 2 * 1.6)) for x in range(-19, 20, 2)]
                out += [L([(-1.9, 0.5 * f), (1.9, 0.5 * f)], 0.42), L(arc, 0.42)]
                if not up:
                    self.unsigned.append(ref)
                else:
                    a = at(-1.7, 1.35 * f)
                    out += [self.line([(a[0] - .5, a[1]), (a[0] + .5, a[1])], .24),
                            self.line([(a[0], a[1] - .5), (a[0], a[1] + .5)], .24)]
                return out, [at(-2.2, 1.9), at(1.9, -1.9)]
            out += [L([(-1.9, 0.5), (1.9, 0.5)], 0.42), L([(-1.9, -0.5), (1.9, -0.5)], 0.42)]
            return out, [at(-1.9, 0.6), at(1.9, -0.6)]
        out, ext = [], []
        for unit in [lib, *lib.units]:
            for g in unit.graphicItems:
                t = type(g).__name__
                if t == "SyCircle":
                    c = at(g.center.X, g.center.Y)
                    out.append(f'<circle cx="{n(c[0])}" cy="{n(c[1])}" r="{n(g.radius)}" fill="{PAPER if g.radius > 3 else "none"}" '
                               f'stroke="{INK}" stroke-width="{n(W_SYM)}"/>')
                    ext += [(c[0] - g.radius, c[1] - g.radius), (c[0] + g.radius, c[1] + g.radius)]
                elif t == "SyRect":
                    a, b = g.start, g.end
                    p = [(a.X, a.Y), (b.X, a.Y), (b.X, b.Y), (a.X, b.Y), (a.X, a.Y)]
                    out.append(L(p)); ext += [at(*q) for q in p]
                elif t == "SyPolyLine":
                    p = [(q.X, q.Y) for q in g.points]
                    out.append(L(p)); ext += [at(*q) for q in p]
                elif t == "SyArc":
                    p = arc_pts((g.start.X, g.start.Y), (g.mid.X, g.mid.Y), (g.end.X, g.end.Y))
                    out.append(L(p)); ext += [at(*q) for q in p]
            for p in unit.pins:
                a = math.radians(int(p.position.angle or 0))
                out.append(L([(p.position.X, p.position.Y),
                              (p.position.X + p.length * math.cos(a), p.position.Y + p.length * math.sin(a))], W_WIRE))
        # circles first: their paper fill must not cover the electrodes
        out.sort(key=lambda s: not s.startswith("<circle"))
        return out, ext

    def polar(self, ref):
        return "lectrolytic" in str((self.bom.get(ref) or {}).get("part", ""))

    def board_plus(self, ref):
        """The pin that carries the + the board layout declares. Every drawn can's
        `plus:` cites a printed + or a DC sign beside it in layout.yaml
        (docs/electrolytic-polarity.md); the nets the two drawings share say
        which pin of this sheet that lead is."""
        if self.board is None:
            self.board = False
            if (AMPS / self.amp / "layout.yaml").exists():
                sh, bd = vsb.load_amp(self.amp)
                self.board = sh, bd, vsb.check_pair(sh, bd, AMPS / self.amp).net_of
        if not self.board:
            return None
        sh, bd, net_of = self.board
        lead = (bd.R.part_by_ref.get(ref) or next((o for o in bd.R.offboard if ref in (o.get("ref"), o.get("id"))), {})).get("plus")
        terms = bd.part_terms(ref)
        if lead not in ("a", "b") or terms is None:
            return None
        plus, minus = (bd.bnet(terms["ab".index(q)]) for q in (lead, "b" if lead == "a" else "a"))
        on = {k: net_of.get(sh.term(f"{ref}.{k}")) for k in ("1", "2")}
        # Either lead settles it; both must agree.
        says = {k for k, o in (("1", "2"), ("2", "1"))
                if plus != minus and ((plus is not None and on[k] == plus) or (minus is not None and on[o] == minus))}
        return says.pop() if len(says) == 1 else None

    def plus_pin(self, ref):
        """The + pin: the board's declaration, else the sign of the net. Where
        both speak they must agree."""
        board, sheet = self.board_plus(ref), self.sheet_plus(ref)
        if board and sheet and board != sheet:
            self.crossed.append(ref)
        return board or sheet

    def sheet_plus(self, ref):
        r = {k: self.G.term(f"{ref}.{k}") for k in ("1", "2")}
        gnd = self.G.term("<GND>")
        for a, b in (("1", "2"), ("2", "1")):
            if r[b] == gnd and r[a] != gnd:
                # A parts-list row that says so outranks the sign read off the net.
                role = str((self.bom.get(ref) or {}).get("role", ""))
                if re.search(r"(?<!\w)\+ to ground", role):
                    return b
                if re.search(r"(?<!\w)negative to ground", role):
                    return a
                s = self.can_sign(r[a]) or (1 if self.stack_reaches_pos(r[a], ref, gnd) else None)
                return a if s == 1 else b if s == -1 else None
        # Any can in a series stack between a positive rail and ground: + toward the rail,
        # provided removing this can separates the positive side from ground.
        for a, b in (("1", "2"), ("2", "1")):
            if (self.stack_reaches_pos(r[a], ref, gnd) and not self.stack_reaches_pos(r[b], ref, gnd)
                    and self.stack_reaches_gnd(r[b], ref, gnd) and not self.stack_reaches_gnd(r[a], ref, gnd)):
                return a
        # Any can in a series capacitive dropper between an AC winding and a negative
        # clamp/bias node: + away from the negative node (toward the winding).
        for a, b in (("1", "2"), ("2", "1")):
            if (self.stack_reaches_neg(r[b], ref, gnd) and not self.stack_reaches_neg(r[a], ref, gnd)
                    and self.stack_reaches_winding(r[a], ref, gnd) and not self.stack_reaches_winding(r[b], ref, gnd)):
                return a
        # Parallel upper cans sharing a stacked midpoint (e.g. dual 50 uF on 220 uF):
        # both ends have known simulated DC volts, so the higher-potential pin is +.
        v1, v2 = self.sim.get(self.node(r["1"])), self.sim.get(self.node(r["2"]))
        if v1 is not None and v2 is not None and abs(v1 - v2) > 0.2:
            return "1" if v1 > v2 else "2"
        return None

    def cans(self, root) -> set:
        return {m.rpartition(".")[0] for m in self.members.get(root, ()) if self.polar(m.rpartition(".")[0])}

    def _stack_walk(self, start, skip, gnd, target_fn):
        seen, q = {start}, [start]
        while q:
            u = q.pop()
            if u == gnd:
                if target_fn(u):
                    return True
                continue
            if target_fn(u):
                return True
            if self.can_sign(u) == -1:
                continue
            for o in self.cans(u) - {skip}:
                for k in "12":
                    v = self.G.term(f"{o}.{k}")
                    if v != u and v not in seen:
                        seen.add(v); q.append(v)
        return False

    def stack_reaches_pos(self, start, skip, gnd) -> bool:
        return self._stack_walk(start, skip, gnd, lambda u: u != gnd and self.can_sign(u) == 1)

    def stack_reaches_gnd(self, start, skip, gnd) -> bool:
        return self._stack_walk(start, skip, gnd, lambda u: u == gnd)

    def stack_reaches_neg(self, start, skip, gnd) -> bool:
        seen, q = {start}, [start]
        while q:
            u = q.pop()
            if u == gnd:
                continue
            if self.can_sign(u) == -1:
                return True
            for o in self.cans(u) - {skip}:
                for k in "12":
                    v = self.G.term(f"{o}.{k}")
                    if v != u and v not in seen:
                        seen.add(v); q.append(v)
        return False

    def stack_reaches_winding(self, start, skip, gnd) -> bool:
        return self._stack_walk(start, skip, gnd, lambda u: any(
            self.G.lib.get(m.rpartition(".")[0]) == "cx:PT" for m in self.members.get(u, ())))

    # ---- wires, joints, labels -----------------------------------------
    def wires(self):
        for w in self.sch.graphicalItems:
            pts = [(p.X, p.Y) for p in getattr(w, "points", None) or []]
            if len(pts) < 2:
                continue
            if getattr(w, "type", None) != "wire":
                self.sym_out.append(self.line(pts))         # rectifier envelope
                self.solid += [seg_box(a, b, 0.2) for a, b in zip(pts, pts[1:])]
                continue
            root = self.G.nets.at(*pts[0])
            nid = self.net_id(root)
            self.wire_out.append(self.line(pts, W_WIRE, f' data-layer="wire" data-net="{esc(nid)}"'))
            self.solid.append(seg_box(*pts))
        for j in self.sch.junctions:
            self.wire_out.append(f'<circle cx="{n(j.position.X)}" cy="{n(j.position.Y)}" r="{n(0.55)}" fill="{INK}"/>')

    def net_id(self, root):
        node = self.node(root)
        if node is not None:
            return node
        return min(self.members.get(root) or ["?"])

    def labels(self):
        self.flags = []
        for g in self.sch.globalLabels:
            x, y, rot = g.position.X, g.position.Y, int(g.position.angle or 0) % 360
            if g.text == "GND":
                d = -1 if rot == 90 else 1
                out = [self.line([(x, y), (x, y + d * 1.2)], W_WIRE)]
                out += [self.line([(x - w, y + d * (1.2 + k * .6)), (x + w, y + d * (1.2 + k * .6))], .36)
                        for k, w in enumerate((1.6, 1.0, 0.4))]
                self.wire_out.append(f'<g data-layer="ground">{"".join(out)}</g>')
                self.solid.append((x - 1.7, min(y, y + d * 2.6), x + 1.7, max(y, y + d * 2.6)))
                continue
            self.flags.append((g.text, x, y, rot))

    def near_misses(self, gap=1.0):
        """Flags drawn so close to another net's wire that they read as joined."""
        out = []
        for t, x, y, rot in self.flags:
            root = self.G.nets.at(x, y)
            up = {90: (0, -1), 270: (0, 1), 0: (1, 0), 180: (-1, 0)}[rot]
            hot = seg_box((x, y), (x + up[0] * 1.5, y + up[1] * 1.5), gap)
            for w in self.sch.graphicalItems:
                if getattr(w, "type", None) != "wire":
                    continue
                a, b = [(p.X, p.Y) for p in w.points]
                if self.G.nets.at(*a) != root and overlap(hot, seg_box(a, b, .05)):
                    out.append(f"{t} flag at {x:g},{y:g} all but touches a wire of another net")
                    break
        return out

    def collisions(self):
        """Symbols drawn over each other, or over a flag or wire that is not theirs."""
        out = []
        wires = [(self.G.nets.at(*q[0]), q) for w in self.sch.graphicalItems if getattr(w, "type", None) == "wire"
                 for q in [[(p.X, p.Y) for p in w.points]]]
        flags = [(t, self.G.nets.at(x, y), self.hot(x, y, rot, pad=.1)) for t, x, y, rot in self.flags]
        its = [i for i in self.items if i["kind"] != "DIODE_TUBE"]
        for k, i in enumerate(its):
            b = i["box"][0] + .4, i["box"][1] + .4, i["box"][2] - .4, i["box"][3] - .4
            mine = {self.G.nets.at(*p) for p in self.G.nets.pins.get(i["ref"], {}).values()}
            out += [f'{i["ref"]} is drawn over {o["ref"]}' for o in its[k + 1:] if overlap(b, o["box"]) > .15]
            out += [f'{i["ref"]} is drawn over a {t} flag' for t, root, h in flags if root not in mine and overlap(b, h) > .02]
            if any(root not in mine and overlap(b, seg_box(*q, .05)) > .02 for root, q in wires):
                out.append(f'{i["ref"]} is drawn over a wire of another net')
        return out

    # ---- lettering: a small search -------------------------------------
    def cost(self, box):
        c = sum(overlap(box, b) for b in self.solid)
        return c + 3 * sum(overlap(box, b) for b, _ in self.placed)

    def astray(self, box, own, others) -> bool:
        """Would a reader take this lettering for something else's? True when it
        sits far from its own symbol, or nearer one of `others`."""
        d = apart(box, own)
        return d > 4.5 or any(o != own and apart(box, o) < d - 1.5 for o in others)

    def place(self, what, cands, own=None, others=()):
        """cands: [(box, payload)] in order of preference."""
        best = None
        for i, (box, pay) in enumerate(cands):
            c, lost = self.cost(box), own is not None and self.astray(box, own, others)
            k = c * 40 + 20 * lost + i * 0.12
            if best is None or k < best[0]:
                best = (k, box, pay, c, lost)
            if c == 0 and not lost:
                break
        _, box, pay, c, lost = best
        if c > 0.25:
            self.clash.append(f"{what} overlaps other ink by {c:.2g} mm²")
        if lost:
            self.clash.append(f"{what} reads as belonging to something nearer it")
        self.placed.append((box, what))
        return pay

    def around(self, box, w, h, gap=0.7, reach=(0, 1.2, 2.4, 3.6, 5)):
        """Boxes of w x h on the four sides of `box`, nearest first."""
        cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        out = []
        for k in reach:
            for dy in (0, -1.5, 1.5, -3, 3):
                y = cy - h / 2 + dy
                out.append(("start", (box[2] + gap + k, y, box[2] + gap + k + w, y + h)))
                out.append(("end", (box[0] - gap - k - w, y, box[0] - gap - k, y + h)))
        for k in reach:
            for dx in (0, -2, 2, -4, 4):
                x = cx - w / 2 + dx
                out.append(("middle", (x, box[1] - gap - k - h, x + w, box[1] - gap - k)))
                out.append(("middle", (x, box[3] + gap + k, x + w, box[3] + gap + k + h)))
        # Crowded: anywhere close by, still nearest first.
        far = []
        for k in (0, 1, 2, 3, 4, 5, 6.5, 8):
            for d in (-9, -7.5, -6, -4.5, -3, 0, 3, 4.5, 6, 7.5, 9):
                y, x = cy - h / 2 + d, cx - w / 2 + d
                far += [(k + abs(d), "start", (box[2] + gap + k, y, box[2] + gap + k + w, y + h)),
                        (k + abs(d), "end", (box[0] - gap - k - w, y, box[0] - gap - k, y + h)),
                        (k + abs(d), "middle", (x, box[1] - gap - k - h, x + w, box[1] - gap - k)),
                        (k + abs(d), "middle", (x, box[3] + gap + k, x + w, box[3] + gap + k + h))]
        return out + [(a, b) for _, a, b in sorted(far, key=lambda q: q[0])]

    def with_ground(self, it):
        """A part's box, taken out to the ground symbol hanging from it."""
        b = it["box"]
        for g in self.sch.globalLabels:
            x, y = g.position.X, g.position.Y
            if g.text == "GND" and any(abs(x - p[0]) < .01 and abs(y - p[1]) < 3
                                       for p in self.G.nets.pins.get(it["ref"], {}).values()):
                b = b[0], min(b[1], y - 2.6), b[2], max(b[3], y + 2.6)
        return b

    def part_labels(self):
        order = sorted(self.items, key=lambda i: (i["kind"] not in ("TRIODE", "PENTODE"), i["c"]))
        done = set()
        bodies = [i["box"] for i in self.items]
        for it in order:
            if it["kind"] == "DIODE_TUBE":
                base = re.sub(r"[A-D]$", "", it["ref"])
                if base in done:
                    continue
                done.add(base)
                it = dict(it, ref=base)
            tube = it["kind"] in ("TRIODE", "PENTODE", "DIODE_TUBE")
            sv, sr = (SZ_TUBE, SZ_REF + .35) if tube else (SZ_VAL, SZ_REF)
            w, h = max(tw(it["val"], sv), tw(it["ref"], sr)), sv + sr + 0.35
            c = self.around(it["box"], w, h)
            one = it["val"], it["ref"]
            if not it["upright"] or tube:
                c = sorted(c, key=lambda q: q[0] != "middle") if not tube else c
            anchor, b = self.place(f'{it["ref"]} label', [(b, (a, b)) for a, b in c], self.with_ground(it), bodies)
            x = {"start": b[0], "end": b[2], "middle": (b[0] + b[2]) / 2}[anchor]
            self.letter(x, b[1] + sv * .82, one[0], sv, anchor=anchor, weight=700)
            self.letter(x, b[1] + sv + .35 + sr * .8, one[1], sr, fill=MUTED, anchor=anchor)

    def hot(self, x, y, rot, reach=1.5, pad=.3):
        up = {90: (0, -1), 270: (0, 1), 0: (1, 0), 180: (-1, 0)}[rot]
        return seg_box((x, y), (x + up[0] * reach, y + up[1] * reach), pad)

    def flag_labels(self):
        hots = [self.hot(x, y, rot) for _, x, y, rot in self.flags]
        for t, x, y, rot in self.flags:
            rail = bool(re.match(r"(B\+|HT|[-−]\d)", t))
            root = self.G.nets.at(x, y)
            up = {90: (0, -1), 270: (0, 1), 0: (1, 0), 180: (-1, 0)}[rot]
            tip = (x + up[0] * 1.5, y + up[1] * 1.5)
            if rail:
                s = [self.line([(x, y), tip], W_WIRE)]
                px, py = up[1], up[0]
                s.append(self.line([(tip[0] - up[0] * .9 + px * .6, tip[1] - up[1] * .9 + py * .6), tip,
                                    (tip[0] - up[0] * .9 - px * .6, tip[1] - up[1] * .9 - py * .6)], .3))
            else:
                s = [f'<circle cx="{n(x + up[0] * .55)}" cy="{n(y + up[1] * .55)}" r="{n(.55)}" fill="{PAPER}" '
                     f'stroke="{INK}" stroke-width="{n(.26)}"/>']
            self.wire_out.append(f'<g data-layer="flag" data-net="{esc(self.net_id(root))}">{"".join(s)}</g>')
            hot = self.hot(x, y, rot)
            w, h = tw(t, SZ_RAIL), SZ_RAIL * .95
            c = self.around(hot, w, h, gap=.45, reach=(0, 1, 2.2))
            want = {90: "above", 270: "below", 0: "right", 180: "left"}[rot]

            def side(b):
                return ("right" if b[0] >= hot[2] else "left" if b[2] <= hot[0]
                        else "above" if b[3] <= hot[1] else "below")
            c = sorted(c, key=lambda q: side(q[1]) != want)
            anchor, b = self.place(f"{t} flag", [(b, (a, b)) for a, b in c], hot, hots)
            xx = {"start": b[0], "end": b[2], "middle": (b[0] + b[2]) / 2}[anchor]
            self.letter(xx, b[1] + SZ_RAIL * .8, t.replace("-", "−"), SZ_RAIL, anchor=anchor, weight=700)

    def ot_plates(self):
        """{net: shares its node with the supply} for every output-transformer
        plate end. With no winding resistance in the model the supply's figure
        lands on the plate, which really sits below it."""
        plates = {"cx:OT_SE": "1", "cx:OT_PP": "13"}            # pin 2 is the supply end
        out = {}
        for ref, lib in self.G.lib.items():
            for p in plates.get(lib, ""):
                net = self.G.term(f"{ref}.{p}")
                if net is not None:
                    out[net] = net == self.G.term(f"{ref}.2")
        return out

    def volt_labels(self):
        self.used = set()
        want = []
        pinrole = {"TRIODE": {"1": "plate", "3": "cathode"},
                   "PENTODE": {"1": "plate", "2": "grid", "3": "screen", "4": "cathode"}}
        ot = self.ot_plates()
        for it in self.items:
            for num, role in pinrole.get(it["kind"], {}).items():
                root = self.G.term(f'{it["ref"]}.{num}')
                r = self.reading(self.node(root))
                if role == "plate" and it["kind"] == "PENTODE" and root in ot:
                    if self.plate_chart is not None:
                        r = (fmt_volts(float(self.plate_chart), True), True)
                    elif ot[root]:
                        r = None                 # the supply's figure, not the plate's
                # A driven supply says nothing about the plate behind it.
                if self.node(root) in self.driven and not (r and r[1]):
                    continue
                if not r or (role == "grid" and re.fullmatch(r"\(?−?0(\.\d)? V\)?", r[0])):
                    continue
                want.append((f'{it["ref"]} {role}', self.G.nets.pins[it["ref"]][num], root, r))
            if it["kind"] == "C" and self.polar(it["ref"]):
                for num in ("1", "2"):
                    root = self.G.term(f'{it["ref"]}.{num}')
                    if any(re.fullmatch(r"<(B\+\d?|[-−]\d+V)>", m) for m in self.members.get(root, ())):
                        r = self.reading(self.node(root))
                        if r:
                            want.append((f'{it["ref"]} supply', self.G.nets.pins[it["ref"]][num], root, r))
        lettered = [(t.text.strip(), t.position.X, t.position.Y) for t in self.sch.texts
                    if re.fullmatch(r"[\d,]+", t.text.strip())]
        def dot(p):
            return p[0] - .2, p[1] - .2, p[0] + .2, p[1] + .2
        dots = [dot(p) for _, p, root, _ in want]
        for what, p, root, (s, isref) in want:
            self.used.add(isref)
            # Where to put the meter, for the print pack's voltage page: the
            # valve, the electrode and the socket pin lettered beside it.
            near = min(lettered, default=None, key=lambda t: math.dist(t[1:], p))
            ref, role = what.split(" ", 1)
            at = f"{ref[1:] and ref} {role}"
            if role != "supply" and near and math.dist(near[1:], p) < 6:
                at += f", pin {near[0]}"
            w, h = tw(s, SZ_VOLT), SZ_VOLT * .95
            c = self.around((p[0] - .2, p[1] - .2, p[0] + .2, p[1] + .2), w, h, gap=.55, reach=(0, .8, 1.6, 2.6, 4))
            anchor, b = self.place(f"{what} volts", [(b, (a, b)) for a, b in c], dot(p), dots)
            x = {"start": b[0], "end": b[2], "middle": (b[0] + b[2]) / 2}[anchor]
            self.letter(x, b[1] + SZ_VOLT * .8, s, SZ_VOLT, fill=REFV if isref else SIMV if isref is False else MUTED, anchor=anchor,
                        weight=700, style="italic" if isref is False else "",
                        attrs=f' data-layer="volts" data-net="{esc(self.net_id(root))}" data-at="{esc(at)}"')

    def texts(self):
        self.notes, heads = [], []
        for t in self.sch.texts:
            size = t.effects.font.height if t.effects else 1.6
            s = t.text.replace("\\n", " ").strip()
            x, y = t.position.X, t.position.Y
            if re.fullmatch(r"[\d,]+", s):                         # socket pin numbers
                w = tw(s, SZ_PIN)
                b = (x, y - SZ_PIN * .5, x + w, y + SZ_PIN * .5)
                self.solid.append(b)
                self.letter(x, y + SZ_PIN * .38, s, SZ_PIN, fill=MUTED)
            elif size <= 1.25 and len(s) > 26:                     # a remark about the sheet
                self.notes.append((y, s))
            else:
                heads.append((s, x, y))                       # a title, or a note on the spot it is about
        self.notes = [s for _, s in sorted(self.notes)]
        return heads

    # ---- the sheet -------------------------------------------------------
    def render(self) -> str:
        self.members = self.G.members()
        self.symbols(); self.wires(); self.labels()
        heads = self.texts()
        self.solid += [self.hot(x, y, rot) for _, x, y, rot in self.flags]
        self.part_labels(); self.flag_labels(); self.volt_labels()
        for s, x, y in heads:
            w, h = tw(s, 2.2), 2.2
            c = [((x + dx, y - h / 2 + dy, x + dx + w, y + h / 2 + dy),) * 2
                 for dy in (0, -2, 2, -4, 4, -6, 6) for dx in (0, 6, -6, 12)]
            c += [((x + dx, y - h / 2 + dy, x + dx + w, y + h / 2 + dy),) * 2
                  for dy, dx in sorted(((a, b) for a in range(-12, 13) for b in range(-30, 31, 3)),
                                       key=lambda q: abs(q[0]) * 2 + abs(q[1]))]
            b = self.place(f"heading {s[:24]}", c)
            self.letter(b[0], b[1] + h * .8, s, 2.2, fill=MUTED, weight=600)
        boxes = self.solid + [b for b, _ in self.placed]
        x0, y0 = min(b[0] for b in boxes) - 9, min(b[1] for b in boxes) - 17
        x1, y1 = max(b[2] for b in boxes) + 9, max(b[3] for b in boxes) + 5
        W = x1 - x0
        src = str((yaml.safe_load((AMPS / self.amp / "voltages.yaml").read_text()) or {}).get("source") or "")
        foot = []
        key = []
        if True in self.used:
            key.append(("140 V", REFV, "", "reference reading, from the source cited on the amp page"))
        if False in self.used:
            key.append(("(1.8 V)", SIMV, "italic", "worked out by the simulation, where the source gives no figure or a disputed one"))
        if None in self.used:
            key.append(("[370 V]", MUTED, "", "supply voltage the simulation is given"))
        lines = []
        for s in self.notes + ["Redrawn from circuit facts — not a reproduction of any factory drawing."]:
            cur = ""
            for word in s.split():
                if tw(cur + " " + word, 1.9) > W - 20 and cur:
                    lines.append(cur); cur = word
                else:
                    cur = (cur + " " + word).strip()
            lines.append(cur)
        fy = y1 + 3
        x = x0 + 9
        foot.append(f'<circle cx="{n(x + .6)}" cy="{n(fy - .6)}" r="{n(.55)}" fill="{INK}"/>')
        T = lambda x, y, s, size, fill=MUTED, weight=500, st="", anchor="start": foot.append(
            f'<text x="{n(x)}" y="{n(y)}" font-size="{n(size)}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}"{f" font-style={chr(34)}{st}{chr(34)}" if st else ""}>{esc(s)}</text>')
        T(x + 2, fy, "joined", 1.9); x += 2 + tw("joined", 1.9) + 4
        foot.append(self.line([(x, fy - .6), (x + 3, fy - .6)], W_WIRE) + self.line([(x + 1.5, fy - 2), (x + 1.5, fy + .8)], W_WIRE))
        T(x + 4, fy, "crossing, not joined", 1.9); x += 4 + tw("crossing, not joined", 1.9) + 4
        for a, col, st, b in key:
            if x + tw(a, 1.95) + 1.2 + tw(b, 1.9) > x1 - 6:
                x, fy = x0 + 9, fy + 2.9
            T(x, fy, a, 1.95, col, 700, st); x += tw(a, 1.95) + 1.2
            T(x, fy, b, 1.9); x += tw(b, 1.9) + 4
        for k, s in enumerate(lines):
            T(x0 + 9, fy + 3.4 + k * 2.7, s, 1.9)
        yb = fy + 3.4 + len(lines) * 2.7 + 2
        H = yb - y0
        m = self.meta
        did = self.amp.upper()
        style = str(m.get("name_style", ""))
        head = [f'<text x="{n(x0 + 9)}" y="{n(y0 + 9.6)}" font-size="{n(4.6)}" font-weight="700" '
                f'letter-spacing="{n(.35)}" fill="{INK}">{esc(did)} · SCHEMATIC</text>',
                f'<text x="{n(x1 - 9)}" y="{n(y0 + 9.6)}" font-size="{n(2.6)}" font-weight="600" text-anchor="end" '
                f'fill="{MUTED}">{esc(style)} · circuitcodex.com · CC BY-SA 4.0</text>']
        frame = (f'<rect x="{n(x0)}" y="{n(y0)}" width="{n(W)}" height="{n(H)}" fill="{PAPER}"/>'
                 f'<rect x="{n(x0 + 2)}" y="{n(y0 + 2)}" width="{n(W - 4)}" height="{n(H - 4)}" fill="none" '
                 f'stroke="{INK}" stroke-width="{n(.35)}"/>')
        nl = "\n"
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n(W)} {n(H)}" role="img" '
                f'aria-label="{esc(did)} schematic, redrawn" font-family="{FONT}">\n<g transform="translate({n(-x0)} {n(-y0)})">\n{frame}\n{nl.join(head)}\n'
                f'<g data-group="wires">\n{nl.join(self.wire_out)}\n</g>\n<g data-group="parts">\n{nl.join(self.sym_out)}\n</g>\n'
                f'<g data-group="lettering">\n{nl.join(self.text_out)}\n</g>\n{nl.join(foot)}\n</g>\n</svg>\n')


def arc_pts(a, b, c, k=10):
    (x1, y1), (x2, y2), (x3, y3) = a, b, c
    d = 2 * (x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))
    if abs(d) < 1e-9:
        return [a, b, c]
    s1, s2, s3 = x1 * x1 + y1 * y1, x2 * x2 + y2 * y2, x3 * x3 + y3 * y3
    ux = (s1 * (y2 - y3) + s2 * (y3 - y1) + s3 * (y1 - y2)) / d
    uy = (s1 * (x3 - x2) + s2 * (x1 - x3) + s3 * (x2 - x1)) / d
    r = math.hypot(x1 - ux, y1 - uy)
    t = [math.atan2(y - uy, x - ux) for x, y in (a, b, c)]
    ccw = (t[1] - t[0]) % (2 * math.pi) < (t[2] - t[0]) % (2 * math.pi)
    span = (t[2] - t[0]) % (2 * math.pi) if ccw else -((t[0] - t[2]) % (2 * math.pi))
    return [(ux + r * math.cos(t[0] + span * i / k), uy + r * math.sin(t[0] + span * i / k)) for i in range(k + 1)]


def main(argv) -> int:
    check = "--check" in argv
    ids = [a for a in argv if not a.startswith("-")] or drawn()
    bad = 0
    for amp in ids:
        sh = Sheet(amp)
        svg = sh.render()
        out = AMPS / amp / "schematic.svg"
        if check:
            if not out.exists() or out.read_text() != svg:
                print(f"{amp}: schematic.svg is not what the renderer draws — run render_schematics.py"); bad += 1
        else:
            out.write_text(svg)
        for ref in sh.unsigned:
            print(f"{amp}: {ref} is an electrolytic with no + known"); bad += check
        for ref in sh.crossed:
            print(f"{amp}: {ref} has its + at one end on the board and the other by the sheet's volts"); bad += 1
        faults = sh.near_misses() + sh.collisions() + sh.clash
        for what in faults:
            print(f"{amp}: {what}"); bad += check
        print(f"{amp}: {len(sh.items)} symbols, {len(sh.placed)} letterings, {len(faults)} clashes")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
