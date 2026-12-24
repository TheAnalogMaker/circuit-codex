#!/usr/bin/env python3
"""CI gate: prove a board layout's drawn wiring is ELECTRICALLY EQUIVALENT to
the amp's verified netlist.

This is the check that upgrades a layout from a careful drawing to *provably
correct connectivity*. `check_layouts.py` proves a layout renders and reads
cleanly; this proves the wires actually go where the simulated circuit says
they do. No existing layout tool (DIYLC included) does this — a layout editor
knows nothing of the amp's netlist.

------------------------------------------------------------------------------
WHAT "electrically equivalent" means here
------------------------------------------------------------------------------
The netlist (`netlist.cir`) is a DC-operating-point model: it deliberately
omits DC-open and DC-transparent parts (coupling/bypass/tone/filter caps, grid
stoppers), the power-supply front end (PT + rectifier + reservoir, replaced by
an ideal source at B+1), and transformer winding DCR (plate node = B+). The
layout is the full physical board. So we cannot demand a naive 1:1 net match;
we build BOTH graphs and prove the layout, restricted to what the netlist
models, is *isomorphic* to the netlist — every modelled component's terminals
land on the same nodes, no accidental shorts, no missing joins — while every
part the netlist abstracts away is accounted for honestly (never silently).

The mapping is solved, not assumed:
  * tube socket pins ANCHOR nodes via basing (plate/grid/cathode/screen ->
    subckt pin order), with the section<->triode-half assignment SOLVED;
  * two-terminal parts have unknown a/b<->node orientation — resolved by
    CONSTRAINT PROPAGATION from the anchors to a globally consistent whole;
  * transformer leads, the speaker jack, and grid stoppers that the netlist
    abstracts are reconciled through an explicit, reviewable `net_map` block in
    layout.yaml (data, not code heuristics).

------------------------------------------------------------------------------
SCOPE (printed every run, honestly)
------------------------------------------------------------------------------
Heaters (twisted runs), the pilot lamp, the power-transformer HT/AC secondary,
and the rectifier are NOT in netlist.cir; they are an annotation layer, excluded
by EXPLICIT rules — never by widening an exclusion to bury a failure. The
checker prints how many runs it checked and how many it excluded and why; the
full tube accounting (every bottle anchored / rectifier excluded / UNANCHORED);
which netlist elements have no discrete board part (pots modelled as grid-leak
resistors, input grid leaks mounted at the jacks); and — loudly — the board
terminals inside the UNVERIFIED control-network island the netlist abstracts.

------------------------------------------------------------------------------
GATE HARDENING (2026-07-19) — closing the adversarial-audit escapes
------------------------------------------------------------------------------
An audit planted 26 faults; 12 escaped. Each escape is now closed at the level
that makes it impossible, not patched at the symptom:

  H1  valve-alias  a valve printed under its EU name ('ECC83 (12AX7)') resolves
      to its basing slug ('12ax7') via resolve_tube_slug (data-driven from every
      reference/tubes YAML's `also_known_as`). Basing-not-found for a tube on a
      claimed amp is a HARD FAILURE, never a silent skip.
  H2  anchoring    netlist bottles bind to sockets by id, else by unique tube
      TYPE (_resolve_bottles) — a function-named instance (XPIA) still anchors,
      so a naming convention can't defeat the check.
  H3  accounting   EVERY netlist tube is anchored / declared-excluded (rectifier)
      / UNANCHORED, and the tally prints regardless; UNANCHORED on a claimed amp
      fails CI.
  H4  island       the pot/mixer/tone control networks the netlist abstracts are
      declared terminal-by-terminal ("unverified island"), so a mis-lugged pot
      ground can't hide in silence.
  H5/H6  the DATA fix: netlist.cir now carries the signal-path parts it used to
      omit — PI-plate→output-grid coupling caps, output-tube grid leaks, grid
      stoppers — so the isomorphism check covers inter-stage routing and push-
      pull phase NATIVELY (a coupler on the wrong grid, or crossed PI outputs,
      is now a WRONG TERMINAL). DC-open caps / no-grid-current leaks don't move
      the op point (verified against voltages.yaml, not assumed).
  H7  twisted      a style:twisted (heater) run is validated to land on heater
      pins; a signal run relabelled 'twisted' to duck the check is a HARD FAILURE.
  H8  anchors      each net_map anchor is re-solved with it removed and labelled
      CONSTRAINING or REDUNDANT, so an inert anchor can't masquerade as support.

ROUND-2 RE-AUDIT CLOSURE (2026-07-19) — three further escapes:
  PP  phantom-pin  pin anchors/checks thread BOTTLE->SOCKET (_solve): a function-
      named bottle (PI) now anchors its real socket terminal (V3.pin6), not a
      phantom 'PI.pin6' that exists on no board net. Full-path selftest.
  EN  enumeration  EVERY terminal of EVERY non-modelled two-lead part and EVERY
      pot lug is enumerated (_enumerate_unchecked) with its net, tagged 'placement
      not DC-checked', REGARDLESS of net — so a mis-lugged pot ground or a bias
      resistor on a live rail can't hide by landing on a netlist-carrying net.
  SH  shrink       every DC-open cap with both leads on named DC nodes is now in
      netlist.cir (couplers + cathode-bypass, all 8 amps); op point unmoved.

------------------------------------------------------------------------------
RECTIFIER POLARITY (2026-09-10) — BLOCKING since 2026-09-11
------------------------------------------------------------------------------
A board diode's orientation lives only in its `cathode: a|b` field, and the
boards copied theirs from sheets on which 25 of 68 diodes turned out to be
drawn backwards. Every diode the board draws (parts[] rows, and off-board
`kind: part` items whose BOM type is a diode or rectifier) is judged through
this board's node map by judge_diode, the rule the schematic gate applies to
cx:DIODE_SS: REVERSED if the cathode sits below -5 V, the anode above +50 V, or
the part is forward-biased by more than 1 V between two modelled nodes; volts
from reference/op-points.yaml, else the netlist's own ideal source to ground.
A terminal on no modelled node inherits one through supply_walk (unmodelled
resistors, fuses, chokes, every lug of a pot, a two-terminal switch; path
printed; used only when the nodes reached agree in sign). A diode with no
`cathode:` is listed as not checked. Every REVERSED diode prints with its amp,
ref and both nodes' volts, per amp and in the closing summary. The list went
empty on 2026-09-11, after a board-repair wave corrected the `cathode:` fields
the boards had copied from backwards sheets, and POLARITY_BLOCKING was set: a
REVERSED diode is now a DIFF, and it fails the run on every board, claimed or
not (BLOCKING_PREFIXES). Diodes the model cannot decide stay listed as not
checked.

The same rule set reads each board diode's FEED (UNFED RECTIFIER): a diode
the model gives a role (rectifier_role: exactly one end on a supply) is
walked from its other end, its AC side, to a lead of a power transformer (an
xfmr stub whose label or BOM part says power or mains), across the parts
above plus the other diodes of its own stack or bridge (diode_groups), never
into ground or a DC node. Polarity knows which side of ground a supply sits
on; this knows a winding feeds it. It blocks under the same switch.

------------------------------------------------------------------------------
ELECTROLYTIC POLARITY — BLOCKING, with an explicit undecided worklist
------------------------------------------------------------------------------
The drawings place each can's '+' at the lead its `plus:` declares, else by
position (render_layouts.plus_side: the left end of a can along a row, the top
of a standing one).
board_electrolytics holds that drawn '+' to the DC sign through the same node
map (_BoardNodes): the '+' lead must sit on the more positive node, ground is
0 V, and the joint of a series-stacked pair lies between its ends. Verdicts:
right / WRONG / undecided / unmarked (no '+' drawn). They are written to
reference/electrolytics.yaml by --export, and a full run fails when that file
is stale. They join res.errors only when ELECTROLYTIC_BLOCKING is set.

------------------------------------------------------------------------------
SHORTED PARTS (2026-09-11) — BLOCKING, its own switch
------------------------------------------------------------------------------
A two-lead part (resistor, capacitor, diode, choke; an off-board kind: part
stub; an off-board choke with two leads) whose a and b land on ONE net is
shorted out. shorted_parts reads the board AS DRAWN, a fresh LayoutGraph
before any net_map union, because a series_bridge or a pair of co-anchored
leads joins two ends on purpose. It found none on 6ce2a23 (1,730 parts), so
it keeps no worklist, and SHORTED_PART_BLOCKING is set: a shorted part is a
DIFF that fails the run on every board (BLOCKING_PREFIXES). A transformer with
two leads on one net other than ground is read the same way: that shorts a
winding, and the DC comparison cannot see it, because a netlist that leaves out
winding resistance puts both leads on one node.

------------------------------------------------------------------------------
VERDICT + GATE
------------------------------------------------------------------------------
Per amp: PASS/FAIL with per-net diffs in builder language (extra connection /
missing connection / wrong terminal / unanchored tube / twisted-on-signal-pin).
An amp whose layout.yaml carries `wiring_claim: verified` is HARD-GATED (a
failure fails CI); an amp without the claim is report-only. Mirrors the
`verification.status: verified` netlist gate.

Run it (imports render_layouts, so pipeline/ must be on sys.path):
    python3 pipeline/render_layouts.py            # (re)generate SVGs first
    cd pipeline && python3 verify_layout_nets.py  # check all amps
    python3 verify_layout_nets.py --analyze 5e3   # dump graphs + tube anchoring
    python3 verify_layout_nets.py --selftest      # planted-fault mutation test
"""
from __future__ import annotations

import copy
import math
import re
import sys
from collections import Counter
from itertools import product
from pathlib import Path

import yaml

from render_layouts import (
    Renderer,
    category,
    is_heater_run,
    load_bom,
    load_tube_heater_pins,
    primary_value,
    resolve_tube_slug,
)

ROOT = Path(__file__).resolve().parent.parent
MODELS = ROOT / "models"
TUBES = ROOT / "reference" / "tubes"

# Tube elements that are never part of the DC signal netlist (heaters, dead
# pins). A signal pin is anything else (plate/grid/cathode/screen/anode).
_NONSIGNAL_ELEMENTS = {"heater", "heater-ct", "filament", "nc"}

# .subckt header pin-name -> canonical role. The netlist matches a tube pin to a
# subckt argument by POSITION; the header names tell us which role each position
# is, and basing tells us which physical pin carries that role.
_ROLE_OF_HEADER = {
    "P": "plate", "A": "plate", "PLATE": "plate", "ANODE": "plate",
    "G": "grid", "G1": "grid", "GRID": "grid",
    "G2": "screen", "SCREEN": "screen",
    "K": "cathode", "CATH": "cathode", "CATHODE": "cathode",
}
_ROLE_OF_ELEMENT = {
    "plate": "plate", "grid": "grid", "cathode": "cathode",
    "screen-grid": "screen", "screen": "screen",
    "diode-plate": "plate", "anode": "plate",
}


# ============================================================================
# union-find
# ============================================================================
class UF:
    def __init__(self):
        self.parent: dict = {}

    def add(self, x):
        self.parent.setdefault(x, x)

    def find(self, x):
        self.add(x)
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:
            self.parent[x], x = root, self.parent[x]
        return root

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[ra] = rb
        return self.find(a)

    def members(self) -> dict:
        out: dict = {}
        for x in list(self.parent):
            out.setdefault(self.find(x), []).append(x)
        return out


# ============================================================================
# layout net graph (physical connectivity)
# ============================================================================
GND = "GND"


def _as_rc(pt):
    """A bare list endpoint is [row, col] (see render_layouts.resolve)."""
    return float(pt[0]), float(pt[1])


def _pt_seg_dist_rc(p, a, b):
    (pr, pc), (ar, ac), (br, bc) = p, a, b
    vr, vc = br - ar, bc - ac
    wr, wc = pr - ar, pc - ac
    denom = vr * vr + vc * vc
    t = 0.0 if denom < 1e-12 else max(0.0, min(1.0, (wr * vr + wc * vc) / denom))
    return math.hypot(pr - (ar + t * vr), pc - (ac + t * vc))


class LayoutGraph:
    """Union-find over physical terminals -> layout nets.

    Terminal identities mirror render_layouts.resolve() exactly:
      board part eyelet     REF.a / REF.b   (unioned to its eyelet node)
      off-board 2-lead part REF.a / REF.b   (kind: part)
      tube socket pin       V1.pin6
      pot lug               VR1.lug2
      jack                  JI / JI.tip / JI.sleeve
      transformer lead      T2.blue
      bare eyelet [r,c]     -> GND if on the ground bus, else eyelet node @r,c
    Joins: every run joins its two endpoints (vias are the same wire); the
    ground bus is one net; two leads in the same board eyelet are joined; a
    component's own two leads are never joined directly.
    """

    def __init__(self, R: Renderer):
        self.R = R
        self.uf = UF()
        self.errors: list[str] = []
        # eyelet coordinate -> which part leads land there (for share reporting)
        self.eyelet_leads: dict = {}
        self.bus_segs = self._bus_segments()
        self._build()

    # -- endpoint -> canonical terminal identity ----------------------------
    def _bus_segments(self):
        segs = []
        for spec in self.R.bus:
            a, b = spec.get("from"), spec.get("to")
            if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
                segs.append((_as_rc(a), _as_rc(b)))
        return segs

    def _on_bus(self, r, c):
        for a, b in self.bus_segs:
            if _pt_seg_dist_rc((r, c), a, b) < 0.25:
                return True
        return False

    def term(self, ep, ctx=""):
        """Canonical terminal id for a run/bus endpoint, or None on a bad ref
        (the error is also recorded; render_layouts would have failed first)."""
        R = self.R
        if isinstance(ep, (list, tuple)):
            if len(ep) != 2:
                self.errors.append(f"{ctx}: bad eyelet endpoint {ep!r}")
                return None
            r, c = _as_rc(ep)
            if self._on_bus(r, c):
                return GND
            return f"@{r:g},{c:g}"
        if not isinstance(ep, str):
            self.errors.append(f"{ctx}: bad endpoint {ep!r}")
            return None
        if "." not in ep:
            it = R.off_by_id.get(ep)
            if it is None:
                self.errors.append(f"{ctx}: unknown endpoint '{ep}'")
                return None
            return ep  # jack body / bare off-board id
        name, suffix = ep.split(".", 1)
        if name in R.part_by_ref:
            return f"{name}.{suffix}"  # board part eyelet
        it = R.off_by_id.get(name)
        if it is None:
            self.errors.append(f"{ctx}: unknown endpoint '{ep}'")
            return None
        return f"{name}.{suffix}"  # tube pin / pot lug / jack pin / xfmr lead / off-board part

    def _eyelet_node(self, r, c):
        return f"@{float(r):g},{float(c):g}"

    def _build(self):
        R = self.R
        # board parts: each lead joins its eyelet node (this realizes
        # eyelet-sharing: two leads in one eyelet share a net).
        for p in R.parts:
            ref = p.get("ref")
            if ref is None:
                continue
            for ab in ("a", "b"):
                if ab not in p:
                    continue
                r, c = _as_rc(p[ab])
                node = self._eyelet_node(r, c)
                self.uf.union(f"{ref}.{ab}", node)
                self.eyelet_leads.setdefault(node, []).append(f"{ref}.{ab}")
        # runs
        for i, spec in enumerate(R.runs):
            ta = self.term(spec.get("from"), f"run[{i}].from")
            tb = self.term(spec.get("to"), f"run[{i}].to")
            if ta is not None and tb is not None:
                self.uf.union(ta, tb)
        # (the ground bus is a single net rooted at GND; runs onto it were
        # already mapped to GND by term())

    # -- queries ------------------------------------------------------------
    def net(self, term):
        return self.uf.find(term)

    def nets(self) -> dict:
        return self.uf.members()


# ============================================================================
# netlist model
# ============================================================================
class Comp:
    __slots__ = ("ref", "kind", "nodes", "value", "subckt", "inst", "bottle",
                 "section", "roles")

    def __init__(self, ref, kind, nodes, value=None, subckt=None):
        self.ref = ref
        self.kind = kind          # 'R' | 'C' | 'L' | 'V' | 'I' | 'X'
        self.nodes = nodes        # ordered node names
        self.value = value
        self.subckt = subckt      # for X: subckt name
        self.inst = None          # for X: instance label without leading X (V1A)
        self.bottle = None        # for X: physical bottle (V1)
        self.section = None       # for X: 'A' | 'B' | None
        self.roles = {}           # for X: role -> node  (plate/grid/cathode/screen)


def _subckt_roles(name: str) -> list[str] | None:
    """Ordered roles for a subckt's pins, read from models/<name>.inc header.

    Dissimilar dual-section bottles (7199P / 7199T) share one file
    ``models/7199.inc`` containing both ``.subckt`` definitions. Search every
    ``models/*.inc`` for a matching ``.subckt`` name first; if none matches,
    fall back to the first ``.subckt`` in ``models/<name>.inc`` (legacy
    single-section files where the filename and the subckt name agree).
    """
    want = name.upper()
    paths: list[Path] = []
    direct = MODELS / f"{name.lower()}.inc"
    if direct.exists():
        paths.append(direct)
    paths.extend(p for p in sorted(MODELS.glob("*.inc")) if p not in paths)

    for path in paths:
        for line in path.read_text().splitlines():
            s = line.strip()
            if not s.lower().startswith(".subckt"):
                continue
            toks = s.split()[1:]  # drop .subckt
            if toks and toks[0].upper() == want:
                return [_ROLE_OF_HEADER.get(t.upper(), t.lower()) for t in toks[1:]]

    if direct.exists():
        for line in direct.read_text().splitlines():
            s = line.strip()
            if s.lower().startswith(".subckt"):
                toks = s.split()[1:]
                return [_ROLE_OF_HEADER.get(t.upper(), t.lower()) for t in toks[1:]]
    return None


def _split_inst(label: str):
    """Split a netlist X-instance label into (bottle, section).

      XV1A -> ('V1', 'A');  XV2 -> ('V2', None);  XPIA -> ('PI', 'A')

    A trailing A/B/C/D is a triode-half SECTION only when it follows a
    multi-character stem (so a lone 'A'/'B' bottle isn't mangled). The stem no
    longer has to end in a digit — 'PIA'/'PIB' (a phase-inverter labelled by
    function, not socket number) must split to bottle 'PI' so the robust
    bottle->socket resolver can still anchor it (H2). Anchoring never relies on
    the bottle string alone: _resolve_bottles() cross-references by socket id and
    tube type, and an unresolved bottle on a claimed amp is a hard failure (H3),
    so a misleading label can neither defeat anchoring nor pass silently."""
    if (label and label[-1] in ("A", "B", "C", "D") and len(label) >= 3
            and not label[:-1].isdigit()):
        return label[:-1], label[-1]
    return label, None


def parse_netlist(path: Path) -> tuple[list[Comp], set]:
    comps: list[Comp] = []
    nodes: set = set()
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line or line[0] in "*.":
            continue
        toks = line.split()
        head = toks[0]
        k = head[0].upper()
        if k in ("R", "C", "L"):
            if len(toks) < 4:
                continue
            n1, n2 = toks[1], toks[2]
            comps.append(Comp(head, k, [n1, n2], value=toks[3]))
            nodes.update((n1, n2))
        elif k in ("V", "I"):
            if len(toks) < 3:
                continue
            n1, n2 = toks[1], toks[2]
            comps.append(Comp(head, k, [n1, n2]))
            nodes.update((n1, n2))
        elif k == "X":
            sub = toks[-1]
            nds = toks[1:-1]
            c = Comp(head, "X", nds, subckt=sub)
            c.inst = head[1:]
            c.bottle, c.section = _split_inst(c.inst)
            roles = _subckt_roles(sub)
            if roles and len(roles) == len(nds):
                c.roles = {roles[i]: nds[i] for i in range(len(nds))}
            comps.append(c)
            nodes.update(nds)
    return comps, nodes


# ============================================================================
# rectifier polarity — ONE rule, shared by both drawing gates
# ============================================================================
# Which way round a diode goes is a physical fact neither drawing states in
# words: the schematic encodes it only as the rotation of a cx:DIODE_SS symbol,
# the board only as a part's `cathode: a|b` field. The DC netlist models no
# diode (the supply front end is an ideal source), so neither equivalence check
# could see it, and on 2026-09-10 a measurement found 25 of 68 sheet diodes
# drawn backwards (18 negative-bias rectifiers with the cathode on the negative
# node, all six 6G6-B HT diodes pointing away from B+), with the boards' bands
# copied from the sheets. What the netlist DOES fix is the sign of every supply.
# A diode terminal whose net carries a modelled node has a simulated voltage,
# and three facts follow from it:
#   * a cathode on a node below POL_NEG_V is backwards: a negative supply is
#     charged through a rectifier's ANODE (turned round, the same diode would
#     charge that node positive);
#   * an anode on a node above POL_BPLUS_V is backwards: B+ is taken off a
#     rectifier's CATHODE;
#   * with both terminals on modelled nodes, V(anode) - V(cathode) above
#     POL_FWD_V is a diode forward-biased at DC between two nodes the netlist
#     holds apart: it would conduct, and the circuit has no such path.
# Volts come from reference/op-points.yaml (what the amp pages print, gated for
# staleness by verify_amps.py) and, for a node that export does not list, from
# the netlist's own ideal source to ground (`VBIAS NBIAS 0 DC -41`), whose
# simulated voltage IS the source value. Node 0 is 0 V. Any other node carries
# no simulated volts here and decides nothing.
POL_NEG_V = -5.0
POL_BPLUS_V = 50.0
POL_FWD_V = 1.0
OP_POINTS = ROOT / "reference" / "op-points.yaml"
_OP_POINTS: dict = {}
_VSRC_RE = re.compile(
    r"^\s*(V\S*)\s+(\S+)\s+(\S+)\s+(?:DC\s+)?([-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)",
    re.IGNORECASE)


def node_volts(amp_id: str, netlist_path: "Path | None" = None) -> dict:
    """node -> (simulated volts, provenance) for every node the DC model fixes:
    the op-points export first, then an ideal source to ground, then node 0."""
    if "amps" not in _OP_POINTS:
        data = yaml.safe_load(OP_POINTS.read_text()) if OP_POINTS.exists() else None
        _OP_POINTS["amps"] = (data or {}).get("amps") or {}
    out: dict = {"0": (0.0, "ground")}
    for node, v in (_OP_POINTS["amps"].get(amp_id) or {}).items():
        out[str(node)] = (float(v), "op-points")
    path = netlist_path or ROOT / "amps" / amp_id / "netlist.cir"
    for raw in path.read_text().splitlines():
        m = _VSRC_RE.match(raw)
        if not m:
            continue
        ref, n1, n2, val = m.groups()
        if n2 == "0" and n1 not in out:
            out[n1] = (float(val), f"ideal source {ref}")
        elif n1 == "0" and n2 not in out:
            out[n2] = (-float(val), f"ideal source {ref}")
    return out


def polarity_violations(va, vk) -> list:
    """The rules a diode breaks with its anode at `va` and its cathode at `vk`
    volts; None is a terminal on no node with simulated volts."""
    out = []
    if vk is not None and vk < POL_NEG_V:
        out.append(f"cathode on {vk:+.1f} V, and a negative supply is fed from a "
                   f"rectifier's ANODE")
    if va is not None and va > POL_BPLUS_V:
        out.append(f"anode on {va:+.1f} V, and B+ is taken off a rectifier's CATHODE")
    if va is not None and vk is not None and va - vk > POL_FWD_V:
        out.append(f"forward-biased at DC ({va - vk:+.1f} V anode to cathode) "
                   f"between two nodes the netlist holds apart")
    return out


def supply_walk(start, node_of, neighbours) -> list:
    """Breadth-first from net `start` across the DC-conducting parts the netlist
    does not model, to the modelled nets they reach: [(node, [crossed refs])],
    nearest first. `node_of(net)` is the solved netlist node or None;
    `neighbours(net)` yields (part ref, net on the part's far side) for each
    crossable part with a lead on `net`. A modelled net ends its branch: the
    walk never goes on through a node the netlist already accounts for."""
    seen, frontier, reached = {start}, [(start, [])], []
    while frontier:
        net, path = frontier.pop(0)
        for ref, nxt in neighbours(net):
            if nxt is None or nxt in seen:
                continue
            seen.add(nxt)
            node = node_of(nxt)
            if node is not None:
                reached.append((node, path + [ref]))
            else:
                frontier.append((nxt, path + [ref]))
    return reached


def inherit_node(reached: list, volts: dict) -> tuple:
    """((node, via), "") for the node a diode terminal inherits from what
    supply_walk reached, or (None, reason).

    A supply's own first node, the one its rectifier charges, often sits behind
    series parts the netlist does not model: a bias row's resistor and trim pot,
    an HT standby switch, fuse or choke. The rectifier is the source of the
    supply it feeds, so that node lies at least as far from ground as any node
    it reaches through resistors alone, and on the same side of ground. The
    terminal inherits the reached node NEAREST ground, the conservative bound.
    Three things decide nothing: ground (or a node within POL_FWD_V of it)
    reached through a resistor, which is a bleeder's or a divider's foot; a
    reached node with no simulated volts, which could be either sign; and
    nodes of both signs, which break the one-source premise."""
    live = [(n, p) for n, p in reached if n != "0"]
    unknown = [n for n, _p in live if n not in volts]
    if unknown:
        return None, f"reaches {', '.join(unknown)}, with no simulated volts"
    signed = [(n, p) for n, p in live if abs(volts[n][0]) >= POL_FWD_V]
    if not signed:
        return None, ("reaches only ground, through " + ", ".join(reached[0][1])
                      if reached else "")
    if len({volts[n][0] > 0 for n, _p in signed}) > 1:
        return None, "reaches nodes of both signs: " + ", ".join(
            f"{n} {volts[n][0]:+.1f} V" for n, _p in signed)
    return min(signed, key=lambda np_: abs(volts[np_[0]][0])), ""


def judge_diode(ref: str, anode: tuple, cathode: tuple, volts: dict) -> dict:
    """One diode's polarity verdict. `anode` / `cathode` are (terminal, node,
    via, note): `node` is the netlist node the terminal sits on (None when it
    reaches none); `via` lists the unmodelled parts a supply_walk crossed to
    reach it (empty when the terminal's own net carries it); `note` says why no
    node was inherited. The last two may be omitted.

      REVERSED   the drawn orientation breaks a rule;
      confirmed  it keeps every rule AND the same part turned round would break
                 one, so the DC model actually decided the orientation;
      unchecked  nothing decided it, and `why` says which of three reasons: no
                 terminal on a modelled node; modelled nodes with no simulated
                 volts; or volts that decide neither orientation (a terminal on
                 ground with the other end off the model).
    """
    (ta, na, via_a, note_a), (tk, nk, via_k, note_k) = (
        tuple(t) + ((), "")[len(t) - 2:] for t in (anode, cathode))
    va = volts[na][0] if na in volts else None
    vk = volts[nk][0] if nk in volts else None

    def say(term, node, via, note):
        if node is None:
            return f"{term} on no modelled node" + (f" ({note})" if note else "")
        if node not in volts:
            return f"{term} on {node} (no simulated volts)"
        v, src = volts[node]
        through = f" through {', '.join(via)}" if via else ""
        return f"{term} on {node} = {v:+.1f} V ({src}){through}"

    p = {"ref": ref, "va": va, "vk": vk, "why": "",
         "desc": f"anode {say(ta, na, via_a, note_a)}; "
                 f"cathode {say(tk, nk, via_k, note_k)}"}
    bad = polarity_violations(va, vk)
    if bad:
        p.update(verdict="REVERSED", why="; ".join(bad))
    elif polarity_violations(vk, va):
        p.update(verdict="confirmed")
    elif na is None and nk is None:
        p.update(verdict="unchecked", why="no terminal on a modelled node")
    elif va is None and vk is None:
        p.update(verdict="unchecked", why="modelled node(s) with no simulated volts")
    else:
        p.update(verdict="unchecked", why="the DC model decides neither orientation")
    return p


def rectifier_role(va, vk) -> "tuple | None":
    """(kind, supply end) for a diode whose simulated volts name the supply it
    feeds: ('HT', end) when exactly one end sits above POL_BPLUS_V, ('bias',
    end) when exactly one sits below POL_NEG_V. The OTHER end is the AC side,
    the one a transformer winding must feed: the anode of an HT rectifier, the
    cathode of a negative-bias one, whichever way round the part is drawn (a
    REVERSED part keeps its role; its supply end is where it was drawn). None
    when the model names no supply at either end, or one at both."""
    ends = []
    for end, v in (("cathode", vk), ("anode", va)):
        if v is not None and v > POL_BPLUS_V:
            ends.append(("HT", end))
        elif v is not None and v < POL_NEG_V:
            ends.append(("bias", end))
    return ends[0] if len(ends) == 1 else None


def diode_groups(nets_of: dict, is_stop) -> dict:
    """ref -> the diodes of its own stack or bridge (itself included): diodes
    that share a net which is neither ground nor a modelled DC node, i.e. a
    stack's inner joints, a bridge's AC corners, a full-wave pair's unmodelled
    reservoir. `nets_of` is ref -> the nets its two ends sit on."""
    parent = {r: r for r in nets_of}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    by_net: dict = {}
    for ref, nets in nets_of.items():
        for net in nets:
            if net is not None and not is_stop(net):
                by_net.setdefault(net, []).append(ref)
    for refs in by_net.values():
        for other in refs[1:]:
            ra, rb = find(refs[0]), find(other)
            if ra != rb:
                parent[ra] = rb
    groups: dict = {}
    for ref in nets_of:
        groups.setdefault(find(ref), set()).add(ref)
    return {ref: groups[find(ref)] for ref in nets_of}


def judge_feed(ref: str, role: tuple, ac_term: str, start, is_stop, feeds,
               neighbours, node_of) -> dict:
    """Is a rectifier FED? Breadth-first from `start`, the net of its AC side
    `ac_term`, to a transformer winding. `feeds(net)` describes a winding end on
    the net, or None; `is_stop(net)` is a net the walk may neither enter nor
    leave through: ground, or any node the DC netlist models, since a
    rectifier's AC side is never a DC node; `neighbours(net)` yields (part ref,
    far net) for each part the walk may cross. Verdict 'fed' or 'UNFED'."""
    f = {"ref": ref, "role": role[0], "ac": ac_term, "path": [], "seen": set()}
    if start is None:
        f.update(verdict="UNFED", why=f"no lead reaches {ac_term}")
        return f
    if is_stop(start):
        node = node_of(start)
        f.update(verdict="UNFED", seen={start},
                 why=f"{ac_term} sits on {'ground' if node == '0' else node}, a "
                     f"node the DC model holds, where no winding can feed it")
        return f
    seen, frontier, crossed = {start}, [(start, [])], []
    while frontier:
        net, path = frontier.pop(0)
        hit = feeds(net)
        if hit:
            f.update(verdict="fed", path=path, seen=seen,
                     why=f"{ac_term} reaches {hit}"
                         + (f" through {', '.join(path)}" if path else ""))
            return f
        for pref, nxt in neighbours(net):
            if nxt is None or nxt in seen or is_stop(nxt):
                continue
            seen.add(nxt)
            if pref not in crossed:
                crossed.append(pref)
            frontier.append((nxt, path + [pref]))
    f.update(verdict="UNFED", seen=seen,
             why=f"the walk from {ac_term}"
                 + (f" across {', '.join(crossed)}" if crossed else "")
                 + " reaches no transformer winding")
    return f


def load_basing(slug: str) -> dict | None:
    """pin(int) -> {'role': canonical, 'unit': int|None} for signal pins only."""
    path = TUBES / f"{slug}.yaml"
    if not path.exists():
        return None
    data = yaml.safe_load(path.read_text()) or {}
    pins = ((data.get("basing") or {}).get("pins") or {})
    out: dict = {}
    for k, meta in pins.items():
        try:
            num = int(k)
        except (TypeError, ValueError):
            continue
        if not isinstance(meta, dict):
            continue
        el = str(meta.get("element", "")).lower()
        if el in _NONSIGNAL_ELEMENTS:
            continue
        role = _ROLE_OF_ELEMENT.get(el)
        if role is None:
            continue
        out[num] = {"role": role, "unit": meta.get("unit")}
    return out or None


# ============================================================================
# analysis dump (--analyze)
# ============================================================================
def analyze(amp_id: str) -> int:
    amp_dir = ROOT / "amps" / amp_id
    layout = yaml.safe_load((amp_dir / "layout.yaml").read_text())
    bom = load_bom(amp_dir)
    R = Renderer(layout, bom, amp_id)
    LG = LayoutGraph(R)

    print(f"=== {amp_id}: LAYOUT NET GRAPH ===")
    nets = LG.nets()
    # order nets by size desc for readability
    for root, members in sorted(nets.items(), key=lambda kv: -len(kv[1])):
        terms = sorted(m for m in members if not m.startswith("@"))
        eyelets = sorted(m for m in members if m.startswith("@"))
        if not terms and root == GND:
            terms = ["GND"]
        tag = "GND" if root == GND else ""
        print(f"  net{tag}: {terms}  eyelets={eyelets}")

    print(f"\n=== {amp_id}: SHARED EYELETS (>=2 part leads) ===")
    any_share = False
    for node, leads in sorted(LG.eyelet_leads.items()):
        if len(leads) >= 2:
            any_share = True
            print(f"  {node}: {leads}")
    if not any_share:
        print("  (none)")

    print(f"\n=== {amp_id}: NETLIST ===")
    comps, nodes = parse_netlist(amp_dir / "netlist.cir")
    print(f"  nodes: {sorted(nodes)}")
    for c in comps:
        if c.kind == "X":
            print(f"  {c.ref}: bottle={c.bottle} section={c.section} "
                  f"subckt={c.subckt} roles={c.roles}")
        else:
            print(f"  {c.ref} ({c.kind}): {c.nodes} {c.value or ''}")

    print(f"\n=== {amp_id}: TUBE BASING (signal pins) ===")
    for it in R.offboard:
        if it.get("kind") == "tube" and it.get("ref"):
            slug = resolve_tube_slug(primary_value(R.bom_for(it["ref"])["value"]))
            print(f"  {it['id']} ({slug}): {load_basing(slug)}")

    print(f"\n=== {amp_id}: TUBE ANCHORING (netlist bottle -> socket) ===")
    basing_inv, bottle_socket, unresolved, excluded_sockets, _sk = \
        _tube_anchoring(comps, R)
    for bottle, sid in sorted(bottle_socket.items()):
        print(f"  {bottle} -> socket {sid}  (anchored: {sorted(basing_inv.get(bottle, {}).values())} pins)")
    for sid, why in excluded_sockets:
        print(f"  socket {sid}: EXCLUDED — {why}")
    for bottle, why in unresolved:
        print(f"  {bottle}: UNRESOLVED — {why}")
    return 0


# ============================================================================
# equivalence solver + verdict
# ============================================================================
class Result:
    def __init__(self, amp_id):
        self.amp_id = amp_id
        self.claim = False
        self.ok = False
        self.errors: list[str] = []       # per-net diffs (builder language)
        self.scope: list[str] = []        # honest coverage lines
        self.info: list[str] = []         # declared reconciliations
        self.anchor_class: dict = {}      # net_map anchor -> CONSTRAINING|REDUNDANT (H8)
        self.node_of_root: dict = {}      # the solved map: layout net root -> node
        self.polarity: list = []          # board_polarity() verdicts
        self.electrolytics: list = []     # board_electrolytics() verdicts
        self.shorted_parts: list = []     # shorted_parts() on the drawn board
        # Board terminals whose node the solve CHECKS, not merely assigns: the
        # ground bus, every anchored tube pin (check 3) and both leads of every
        # modelled two-lead part (check 2). A net_map anchor is a declaration
        # and is not in here. Read by pipeline/layout_nets.py, which marks a
        # drawn net proved only where it holds one of these.
        self.checked_terms: set = set()
        self.gate_uf = None               # the union-find whose roots key node_of_root


def _invert_basing(basing: dict) -> dict:
    """pin->{role,unit}  ==>  (role, unit)->pin."""
    out = {}
    for pin, meta in basing.items():
        out[(meta["role"], meta["unit"])] = pin
    return out


def _part_terms(R: Renderer) -> dict:
    """ref -> (terminal_a, terminal_b) for every 2-lead part (board or off-board
    kind:part) — the parts a netlist R/C/L can be matched against."""
    terms = {}
    for ref in R.part_by_ref:
        terms[ref] = (f"{ref}.a", f"{ref}.b")
    for it in R.offboard:
        if it.get("kind") == "part" and "id" in it:
            terms[it["id"]] = (f"{it['id']}.a", f"{it['id']}.b")
    return terms


def _sockets(R: Renderer) -> dict:
    """socket id -> {slug, part, ref, value, heater_pins} for every off-board
    tube, using the EU/US-aware slug resolver (H1) so a valve printed under its
    European name ('ECC83 (12AX7)') still resolves to its basing ('12ax7')."""
    out = {}
    for it in R.offboard:
        if it.get("kind") == "tube" and it.get("ref"):
            rec = R.bom_for(it["ref"])
            val = primary_value(rec["value"])
            slug = resolve_tube_slug(val)
            out[it["id"]] = {
                "slug": slug,
                "part": str(rec.get("part", "")),
                "ref": it["ref"],
                "value": val,
                "heater_pins": load_tube_heater_pins(slug),
            }
    return out


def _resolve_bottles(comps, sockets: dict,
                     excluded_ids: "dict | None" = None) -> tuple[dict, list, list]:
    """Map every netlist tube BOTTLE to a physical socket, robustly (H2/H3).

    Returns (bottle_socket, unresolved, excluded_sockets):
      bottle_socket    netlist-bottle -> socket-id
      unresolved       [(bottle, reason)] bottles that anchor to no socket
      excluded_sockets [(socket_id, reason)] tube sockets with NO netlist device
                       (rectifiers / PS front-end tubes abstracted to the rail;
                       plus any DECLARED in net_map.excluded_tubes — see below)

    A netlist bottle binds to a socket by (1) exact id match — the socket basing
    is authoritative even when the SPICE model differs (a 6L6G socket runs the
    5881 model); (2) failing that, a unique unbound socket of the same tube TYPE,
    so a function-named instance (XPIA) still lands on its socket without relying
    on the label. Anything left over is UNRESOLVED — a hard failure on a claimed
    amp (never a silent skip). A non-rectifier socket with no netlist device is
    also unresolved coverage (a whole signal tube left unmodelled) — UNLESS it is
    named in `excluded_ids` (net_map.excluded_tubes), the EXPLICIT, reviewable
    declaration for a tube the DC netlist legitimately omits (a tremolo/vibrato
    oscillator has no static operating point, so it cannot be a quiescent stage —
    see amps/ab763). A declaration turns that one socket into an annotation-layer
    exclusion, printed loudly like the rectifier; an UNdeclared unmodelled signal
    tube still fails (you cannot bury a dropped tube by leaving it undeclared)."""
    excluded_ids = excluded_ids or {}
    xbottles: dict = {}
    for c in comps:
        if c.kind != "X":
            continue
        info = xbottles.setdefault(c.bottle, {"sections": set(), "slug": None})
        info["sections"].add(c.section)
        if info["slug"] is None:
            info["slug"] = resolve_tube_slug(c.subckt)
    bound_sockets: set = set()
    bottle_socket: dict = {}
    unresolved: list = []
    for bottle in xbottles:                       # pass 1: exact socket-id match
        if bottle in sockets:
            bottle_socket[bottle] = bottle
            bound_sockets.add(bottle)
    for bottle, info in xbottles.items():         # pass 2: unique type match
        if bottle in bottle_socket:
            continue
        cands = [sid for sid, meta in sockets.items()
                 if sid not in bound_sockets and meta["slug"] == info["slug"]]
        if len(cands) == 1:
            bottle_socket[bottle] = cands[0]
            bound_sockets.add(cands[0])
        elif not cands:
            unresolved.append((bottle,
                f"no socket id '{bottle}' and no unbound '{info['slug']}' socket "
                f"to cross-reference"))
        else:
            unresolved.append((bottle,
                f"ambiguous — {len(cands)} unbound '{info['slug']}' sockets "
                f"({', '.join(sorted(cands))}); label the instance with its socket id"))
    excluded_sockets: list = []
    for sid, meta in sockets.items():
        if sid in bound_sockets:
            continue
        if "rectifier" in meta["part"].lower():
            excluded_sockets.append((sid,
                f"{meta['value']} rectifier — not in the DC netlist "
                f"(PT+rectifier+reservoir abstracted to the ideal rail)"))
        elif sid in excluded_ids:
            excluded_sockets.append((sid,
                f"{meta['value']} — DECLARED EXCLUDED (net_map.excluded_tubes): "
                f"{excluded_ids[sid]}"))
        else:
            unresolved.append((f"socket:{sid}",
                f"socket {sid} ({meta['value']}) carries no netlist device — a "
                f"signal tube left unmodelled"))
    return bottle_socket, unresolved, excluded_sockets


def _tube_anchoring(comps, R: Renderer):
    """Resolve every netlist tube to a socket + basing (H1/H2/H3). Returns
    (basing_inv, bottle_socket, unresolved, excluded_sockets, sockets), with
    basing_inv keyed by NETLIST BOTTLE: bottle -> (role,unit)->pin."""
    sockets = _sockets(R)
    excluded_ids = (R.layout.get("net_map") or {}).get("excluded_tubes") or {}
    bottle_socket, unresolved, excluded_sockets = _resolve_bottles(comps, sockets, excluded_ids)
    basing_inv: dict = {}
    for bottle, sid in list(bottle_socket.items()):
        b = load_basing(sockets[sid]["slug"])
        if b:
            basing_inv[bottle] = _invert_basing(b)
        else:
            unresolved.append((bottle,
                f"socket {sid} tube '{sockets[sid]['slug']}' has no basing in "
                f"reference/tubes — cannot anchor"))
            del bottle_socket[bottle]
    return basing_inv, bottle_socket, unresolved, excluded_sockets, sockets


def _apply_netmap_unions(LG: "LayoutGraph", uf: UF, net_map: dict, part_terms: dict):
    """Apply the reviewable net_map contractions to the layout graph:
      * series_bridge parts (DC-transparent grid stoppers) -> short their leads;
      * anchors that name the SAME netlist node -> a declared DC bridge, so the
        co-anchored terminals are one net (e.g. the OT primary DCR the netlist
        omits, or the OT-secondary DCR folded into ground).
    Ground ("0") is seeded with the bus sentinel so an anchor to ground (the
    speaker/NFB return) collapses onto the bus rather than reading as a split."""
    for ref in (net_map.get("series_bridge") or {}):
        if ref in part_terms:
            uf.union(*part_terms[ref])
    by_node: dict = {"0": [GND]}
    for term, node in (net_map.get("anchors") or {}).items():
        t = LG.term(term, f"net_map anchor {term}")
        if t is not None:
            by_node.setdefault(str(node), []).append(t)
    for _node, terms in by_node.items():
        for t in terms[1:]:
            uf.union(terms[0], t)


def _run_terminal_names(R: Renderer, spec) -> list[str]:
    """The raw endpoint strings of a run (for scope classification)."""
    out = []
    for key in ("from", "to"):
        ep = spec.get(key)
        if isinstance(ep, str):
            out.append(ep)
    return out


def _check_layout(amp_id: str, layout: dict, bom: dict, net_map=None,
                  netlist_path: "Path | None" = None,
                  plus_override: "dict | None" = None) -> Result:
    """Solve one layout (in-memory) against its netlist and return the best
    Result. Shared by check_amp, the mutation self-test, and the H8 anchor
    classifier. `net_map` overrides layout['net_map'] when given (the classifier
    passes a copy with one anchor removed); `netlist_path` overrides the amp's
    netlist.cir (the phantom-pin self-test feeds a function-named-bottle variant
    to prove anchoring binds to the SOCKET, not the bottle label). A fresh
    Renderer/LayoutGraph/UF is built each call so union-find state never leaks
    between trials."""
    R = Renderer(copy.deepcopy(layout), bom, amp_id)
    LG = LayoutGraph(R)
    uf = LG.uf
    comps, nodes = parse_netlist(netlist_path or ROOT / "amps" / amp_id / "netlist.cir")
    if net_map is None:
        net_map = layout.get("net_map") or {}
    unplaced = net_map.get("netlist_unplaced") or {}
    part_terms = _part_terms(R)

    # -- contractions declared in net_map (honest, reviewable) --------------
    _apply_netmap_unions(LG, uf, net_map, part_terms)

    # -- tube anchoring: EU/US alias (H1) + robust bottle->socket (H2/H3) ----
    basing_inv, bottle_socket, unresolved, excluded_sockets, sockets = \
        _tube_anchoring(comps, R)
    anchoring = {"bottle_socket": bottle_socket, "unresolved": unresolved,
                 "excluded_sockets": excluded_sockets, "sockets": sockets,
                 "basing_inv": basing_inv}

    # section<->triode-half assignment is unknown; enumerate the small space.
    xcomps = [c for c in comps if c.kind == "X"]
    by_bottle: dict = {}
    for c in xcomps:
        by_bottle.setdefault(c.bottle, []).append(c)
    choices = []   # list of (bottle, [(section_comp, unit), ...]) option-lists
    for bottle, secs in by_bottle.items():
        if bottle not in basing_inv:
            continue  # unresolved tube — accounted as a hard failure in _solve
        # HALF-BOTTLE / H9 (closed 2026-08-02, found while claiming the AA964 and
        # hit again immediately by the AA1164): enumerate the half-assignment for
        # EVERY multi-section bottle, including one whose netlist models only ONE
        # of its two triode halves — both Princetons' cathodynes, each sharing a
        # 12AX7 with an unmodelled tremolo oscillator; the AB763's normal-channel
        # input stage. Gating this on len(secs) > 1 left unit=None on those
        # bottles, every (role, unit) basing lookup missed, no pin was anchored,
        # and the socket's whole signal wiring went silently unchecked — a lead
        # moved to a wrong pin passed, as did a stage wired ACROSS the two halves.
        # The netlist does not say which half, so enumerate both and let the
        # solver pick: whichever it is, all of a section's pins land on the SAME
        # one. A candidate unit must carry EVERY role the netlist instance uses,
        # so a numbered detector-diode plate (6AT6 pins 5/6, unit 1/2) is never
        # mistaken for a triode half whose plate is the unnumbered pin 7.
        needed = {r for c in secs for r in c.roles}
        units = sorted({u for (_r, u) in basing_inv[bottle] if u is not None
                        and all((role, u) in basing_inv[bottle] for role in needed)})
        secs_sorted = sorted(secs, key=lambda c: c.section or "")
        perms = []
        if units:
            from itertools import permutations
            for perm in permutations(units, len(secs_sorted)):
                perms.append(list(zip(secs_sorted, perm)))
        # No candidate half carries every role this bottle's sections need (or
        # there are more sections than qualifying halves): fall back to the
        # un-anchored assignment rather than leaving an EMPTY option list, which
        # would silently collapse the product and leave the amp unsolved.
        choices.append((bottle, perms or [[(s, None) for s in secs_sorted]]))

    option_lists = [opts for (_b, opts) in choices]
    best = None
    for combo in (product(*option_lists) if option_lists else [()]):
        assignment = {}
        for per_bottle in combo:
            for (sec, unit) in per_bottle:
                assignment[id(sec)] = unit
        trial = _solve(amp_id, layout, R, LG, uf, comps, nodes, net_map,
                       part_terms, basing_inv, assignment, unplaced, anchoring)
        score = len(trial.errors)
        if best is None or score < best[0]:
            best = (score, trial)
        if score == 0:
            break
    res = best[1]
    res.gate_uf = uf
    # Rectifier polarity, judged once on the winning trial's node map. It lands
    # in res.polarity, not in the trials' errors, so it cannot sway which
    # half-assignment trial wins; POLARITY_BLOCKING (set since 2026-09-11) then
    # adds each REVERSED or UNFED rectifier to res.errors below.
    volts = node_volts(amp_id, netlist_path)
    modelled = {c.ref for c in comps if c.kind in ("R", "C", "L")}
    res.polarity = board_polarity(R, uf, res.node_of_root, volts, modelled)
    # Electrolytic polarity: each can's DRAWN '+' against the DC sign, on the
    # same node map. Report-only (res.electrolytics) until ELECTROLYTIC_BLOCKING.
    res.electrolytics = board_electrolytics(
        R, _BoardNodes(R, uf, res.node_of_root, volts, modelled), plus_override)
    if ELECTROLYTIC_BLOCKING:
        for c in res.electrolytics:
            if c["verdict"] == "WRONG":
                res.errors.append(f"REVERSED ELECTROLYTIC: {c['ref']}: {c['why']} "
                                  f"({c['desc']})")
    # Shorted parts, read on the board AS DRAWN (a fresh LayoutGraph, before
    # the net_map unions above). SHORTED_PART_BLOCKING (set) makes each a DIFF.
    res.shorted_parts = shorted_parts(R)
    if SHORTED_PART_BLOCKING:
        for s in res.shorted_parts:
            res.errors.append(f"SHORTED PART: {s['ref']}: {s['cause']}, so "
                              f"{s['terms'][0]} and {s['terms'][1]} are one board net")
    if POLARITY_BLOCKING:
        for p in res.polarity:
            if p["verdict"] == "REVERSED":
                res.errors.append(f"REVERSED DIODE: {p['ref']} (cathode: "
                                  f"{p['cathode']}): {p['why']} ({p['desc']})")
            if (p.get("feed") or {}).get("verdict") == "UNFED":
                res.errors.append(f"UNFED RECTIFIER: {p['ref']}: {p['feed']['why']}")
    res.ok = not res.errors
    return res


def check_amp(amp_id: str, verbose: bool = True) -> Result:
    amp_dir = ROOT / "amps" / amp_id
    layout = yaml.safe_load((amp_dir / "layout.yaml").read_text())
    bom = load_bom(amp_dir)
    res = _check_layout(amp_id, layout, bom)
    # H8: classify each net_map anchor CONSTRAINING vs REDUNDANT by re-solving
    # with it removed and asking whether the verdict changed.
    res.anchor_class = _classify_anchors(amp_id, layout, bom, res)
    if verbose:
        _print_result(res)
    return res


def _classify_anchors(amp_id: str, layout: dict, bom: dict, baseline: Result) -> dict:
    """For each net_map anchor: re-solve with it removed; CONSTRAINING if the
    error set changes, REDUNDANT if the verdict is identical without it (H8)."""
    net_map = layout.get("net_map") or {}
    anchors = net_map.get("anchors") or {}
    out: dict = {}
    base_errs = sorted(baseline.errors)
    for term in anchors:
        nm = copy.deepcopy(net_map)
        nm["anchors"] = {t: v for t, v in anchors.items() if t != term}
        trial = _check_layout(amp_id, layout, bom, net_map=nm)
        out[term] = "REDUNDANT" if sorted(trial.errors) == base_errs else "CONSTRAINING"
    return out


def _solve(amp_id, layout, R, LG, uf, comps, nodes, net_map, part_terms,
           basing_inv, assignment, unplaced, anchoring=None) -> Result:
    res = Result(amp_id)
    res.claim = str(layout.get("wiring_claim", "")).lower() == "verified"
    anchors = net_map.get("anchors") or {}
    # PHANTOM-PIN FIX: a netlist bottle carries a FUNCTION name (XPIA -> bottle
    # 'PI') that need not match its physical socket id; _resolve_bottles cross-
    # references it to the real socket (PI -> V3). The board's terminal identity
    # is the SOCKET pin ('V3.pin6'), never the bottle ('PI.pin6'), so every pin
    # anchor/check below must resolve bottle -> socket before forming the term,
    # or it silently anchors a phantom that doesn't exist on the board.
    bottle_socket = (anchoring or {}).get("bottle_socket", {})

    M: dict = {}                 # net root -> netlist node (first binding)
    cause: dict = {}             # net root -> readable cause of M[root]
    assigns: dict = {}           # net root -> {node: cause}  (for shorts)

    def assign(term, node, why):
        r = uf.find(term)
        assigns.setdefault(r, {}).setdefault(node, why)
        if r not in M:
            M[r] = node
            cause[r] = why

    # anchors: ground bus, net_map, tube pins
    assign(GND, "0", "ground bus")
    res.checked_terms.add(GND)
    for term, node in anchors.items():
        t = LG.term(term, "net_map")
        if t is not None:
            assign(t, str(node), f"net_map anchor {term}")
    for c in comps:
        if c.kind != "X" or c.bottle not in basing_inv:
            continue
        unit = assignment.get(id(c))
        sid = bottle_socket.get(c.bottle, c.bottle)   # bottle -> physical socket
        for role, node in c.roles.items():
            pin = basing_inv[c.bottle].get((role, unit))
            if pin is None:
                pin = basing_inv[c.bottle].get((role, None))
            if pin is None:
                continue
            assign(f"{sid}.pin{pin}", node, f"{sid}.pin{pin} ({role})")
            res.checked_terms.add(f"{sid}.pin{pin}")

    # constraint propagation across 2-terminal components present on the board
    two_term = [c for c in comps if c.kind in ("R", "C", "L") and c.ref in part_terms]
    for c in two_term:
        res.checked_terms.update(part_terms[c.ref])
    changed = True
    while changed:
        changed = False
        for c in two_term:
            ta, tb = part_terms[c.ref]
            ra, rb = uf.find(ta), uf.find(tb)
            n1, n2 = c.nodes
            ma, mb = M.get(ra), M.get(rb)
            if ma is not None and mb is None:
                other = n2 if ma == n1 else (n1 if ma == n2 else None)
                if other is not None:
                    assign(tb, other, f"through {c.ref}")
                    changed = True
            elif mb is not None and ma is None:
                other = n2 if mb == n1 else (n1 if mb == n2 else None)
                if other is not None:
                    assign(ta, other, f"through {c.ref}")
                    changed = True

    node_name = _node_labeler(nodes)

    # ---- (1) shorts: a layout net carrying two different netlist nodes -----
    for r, nd in assigns.items():
        if len(nd) > 1:
            members = sorted(m for m in uf.members().get(r, []) if not m.startswith("@"))
            got = sorted(nd.keys())
            where = _describe_merge(LG, uf, r)
            res.errors.append(
                f"EXTRA CONNECTION: {' and '.join(node_name(n) for n in got)} are the "
                f"same net but the netlist keeps them apart{where}. "
                f"[{', '.join(f'{n}<-{nd[n]}' for n in got)}]")

    # ---- (2) wrong terminal: a modelled component lands on wrong nodes ------
    for c in comps:
        if c.kind not in ("R", "C", "L"):
            continue
        if c.ref not in part_terms:
            continue    # coverage handled below
        ta, tb = part_terms[c.ref]
        ra, rb = uf.find(ta), uf.find(tb)
        ma, mb = M.get(ra), M.get(rb)
        want = {c.nodes[0], c.nodes[1]}
        got = {ma, mb}
        if None in got:
            miss = ta if ma is None else tb
            res.errors.append(
                f"UNMAPPED: {c.ref} lead {miss} is not on any netlist node "
                f"(expected {node_name(c.nodes[0])}/{node_name(c.nodes[1])})")
        elif got != want:
            res.errors.append(
                f"WRONG TERMINAL: {c.ref} is wired {node_name(ma)}<->{node_name(mb)} "
                f"but the netlist has it {node_name(c.nodes[0])}<->{node_name(c.nodes[1])}")

    # ---- (3) tube pins on the wrong node -----------------------------------
    for c in comps:
        if c.kind != "X" or c.bottle not in basing_inv:
            continue
        unit = assignment.get(id(c))
        sid = bottle_socket.get(c.bottle, c.bottle)   # bottle -> physical socket
        for role, node in c.roles.items():
            pin = basing_inv[c.bottle].get((role, unit)) or basing_inv[c.bottle].get((role, None))
            if pin is None:
                continue
            r = uf.find(f"{sid}.pin{pin}")
            got = M.get(r)
            if got is not None and got != node:
                res.errors.append(
                    f"WRONG TERMINAL: {sid}.pin{pin} ({c.inst} {role}) is on "
                    f"{node_name(got)} but the netlist puts it on {node_name(node)}")

    # ---- (4) missing connection: a node split across >1 layout net ----------
    node_roots: dict = {}
    for r, n in M.items():
        node_roots.setdefault(n, []).append(r)
    for n, roots in node_roots.items():
        if len(roots) > 1:
            groups = []
            for r in roots:
                mem = sorted(m for m in uf.members().get(r, []) if not m.startswith("@"))
                groups.append(mem)
            res.errors.append(
                f"MISSING CONNECTION: netlist node {node_name(n)} is realised as "
                f"{len(roots)} separate board nets that are never joined: "
                f"{' | '.join('{' + ', '.join(g) + '}' for g in groups)}")

    # ---- (5) coverage of netlist components --------------------------------
    modelled_refs = {c.ref for c in comps if c.kind in ("R", "C", "L")}
    for c in comps:
        if c.kind == "V":
            res.info.append(f"source {c.ref} ({node_name(c.nodes[0])}) — PS front end, "
                            f"not on the board (PT+rectifier+reservoir abstracted to an ideal rail)")
            continue
        if c.kind not in ("R", "C", "L"):
            continue
        if c.ref not in part_terms:
            if c.ref in unplaced:
                res.info.append(f"{c.ref} — {unplaced[c.ref]}")
            else:
                res.errors.append(
                    f"MISSING COMPONENT: netlist {c.ref} "
                    f"({node_name(c.nodes[0])}<->{node_name(c.nodes[1])}) has no board part "
                    f"and is not declared in net_map.netlist_unplaced")

    # ---- (5b) EVERY netlist tube must anchor (H3) — never a silent skip -----
    anchoring = anchoring or {}
    for bottle, why in anchoring.get("unresolved", []):
        res.errors.append(
            f"UNANCHORED TUBE: {bottle} — {why}. A tube the netlist models must "
            f"anchor to a socket by basing, or the amp's wiring past it is unchecked.")

    # ---- (5c) twisted (heater) runs must land on heater pins (H7) -----------
    _check_twisted_heaters(res, R, anchoring.get("sockets", {}))

    # ---- (6) honest scope report -------------------------------------------
    _scope_report(res, R, LG, uf, M, comps, basing_inv, part_terms, modelled_refs,
                  anchoring)
    # ---- (7) declare the unverified control-network island (H4) ------------
    _declare_island(res, R, LG, uf, M, anchoring)
    # ---- (8) enumerate EVERY unchecked terminal — the completeness backstop
    #      that closes the two round-2 HIGH escapes (a non-modelled lead / pot
    #      lug landing on a netlist-carrying net was silently accepted). ------
    _enumerate_unchecked(res, R, uf, M, comps, part_terms, anchoring, node_name)
    res.node_of_root = M
    return res


# BLOCKING since 2026-09-11, when the board-repair wave left the REVERSED list
# empty: a REVERSED or UNFED board rectifier joins res.errors, and main() fails
# the run for it on EVERY board, claimed or not (BLOCKING_PREFIXES). Diodes the
# model cannot decide stay listed as not checked.
POLARITY_BLOCKING = True


class _BoardNodes:
    """A board's solved node map plus the unmodelled parts a walk may cross,
    shared by the rectifier and the electrolytic checks so both read one graph.

    Crossable (`body`): resistors, fuses and chokes as board or off-board parts
    that carry no netlist element, every lug of a pot, and a switch with exactly
    two terminals. Never a capacitor, a transformer lead, a tube pin or a diode."""

    def __init__(self, R: Renderer, uf: UF, M: dict, volts: dict, modelled: set):
        self.R, self.uf, self.M, self.volts, self.modelled = R, uf, M, volts, modelled
        self.by_prefix: dict = {}
        for term in uf.parent:
            if isinstance(term, str) and "." in term and not term.startswith("@"):
                self.by_prefix.setdefault(term.split(".", 1)[0], []).append(term)
        self.body: dict = {}
        for p in R.parts:
            ref = p.get("ref")
            if ref and self._conducts(ref):
                self._cross(ref, [f"{ref}.a", f"{ref}.b"])
        for it in R.offboard:
            oid, kind = it.get("id"), it.get("kind")
            if not oid:
                continue
            terms = sorted(self.by_prefix.get(oid, []))
            if kind == "part" and it.get("ref") and self._conducts(it["ref"]):
                self._cross(oid, [f"{oid}.a", f"{oid}.b"])
            elif kind in ("pot", "choke") or (kind == "switch" and len(terms) == 2):
                self._cross(oid, terms)
        self.members = uf.members()

    def cat(self, ref):
        return category(str((self.R.bom.get(ref) or {}).get("part", "")))

    def _conducts(self, bom_ref):
        part = str((self.R.bom.get(bom_ref) or {}).get("part", "")).lower()
        return self.cat(bom_ref) in ("res", "choke") or "fuse" in part

    def _cross(self, ref, terms):
        if ref in self.modelled or len(terms) < 2:
            return
        for term in terms:
            self.body[term] = (ref, terms)

    def neighbours(self, root):
        for term in self.members.get(root, ()):
            if term in self.body:
                ref, terms = self.body[term]
                for other in terms:
                    if other != term and other in self.uf.parent:
                        yield ref, self.uf.find(other)

    def locate(self, term):
        """(term, node, via, note) for judge_diode: the node a terminal sits on,
        or inherits through supply_walk. Never uf.find() a terminal no run
        reaches: find() would ADD it."""
        if term not in self.uf.parent:
            return (term, None, (), "no run reaches it")
        root = self.uf.find(term)
        if self.M.get(root) is not None:
            return (term, self.M[root])
        found, note = inherit_node(supply_walk(root, self.M.get, self.neighbours),
                                   self.volts)
        return (term, found[0], found[1]) if found else (term, None, (), note)

    def interval(self, term):
        """((lo, hi, open), description) for the DC level an electrolytic's lead
        sits at, or (None, reason). A point for a modelled node, or one the lead
        inherits through supply_walk; an OPEN interval for the joint of a
        series-stacked pair (_midpoint)."""
        if term not in self.uf.parent:
            return None, "no run reaches it"
        root = self.uf.find(term)
        node = self.M.get(root)
        if node is not None:
            if node not in self.volts:
                return None, f"on {node}, which has no simulated volts"
            v, src = self.volts[node]
            return (v, v, False), f"{node} = {v:+.1f} V ({src})"
        mid = self._midpoint(root)
        if mid:
            return mid
        found, note = inherit_node(supply_walk(root, self.M.get, self.neighbours),
                                   self.volts)
        if found:
            n, via = found
            v, src = self.volts[n]
            return (v, v, False), f"{n} = {v:+.1f} V ({src}) through {', '.join(via)}"
        others = [m for m in self.members.get(root, ())
                  if not m.startswith("@") and m != term]
        return None, (note or ("a lead on nothing else" if not others
                               else "on no modelled node"))

    def _midpoint(self, root):
        """The joint of a series-stacked pair of filter cans: a net whose only
        leads are two or more electrolytics' and unmodelled resistors' (the
        stack's balancing resistors). At DC it lies strictly BETWEEN the far ends
        of those parts, which is all a polarity needs. supply_walk's nearest-
        ground rule would put it at B+ and decide nothing for the upper can."""
        leads = [m for m in self.members.get(root, ()) if not m.startswith("@")]
        cans = [m for m in leads if self.cat(m.split(".", 1)[0]) == "electro"]
        if len(cans) < 2:
            return None
        for m in leads:
            pre = m.split(".", 1)[0]
            if m not in cans and (self.cat(pre) != "res" or pre in self.modelled):
                return None
        far = []
        for m in leads:
            pre, _, end = m.partition(".")
            other = f"{pre}.{'b' if end == 'a' else 'a'}"
            if other not in self.uf.parent:
                continue
            r2 = self.uf.find(other)
            if r2 == root:
                continue
            node = self.M.get(r2)
            if node is None:
                found, _note = inherit_node(
                    supply_walk(r2, self.M.get, self.neighbours), self.volts)
                node = found[0] if found else None
            if node is not None and node in self.volts:
                far.append(self.volts[node][0])
        if len(far) < 2 or max(far) - min(far) < ELEC_MARGIN_V:
            return None
        lo, hi = min(far), max(far)
        stack = sorted({m.split(".", 1)[0] for m in cans})
        return (lo, hi, True), (f"between {lo:+.1f} V and {hi:+.1f} V, the joint of the "
                                f"series stack {', '.join(stack)}")


def _is_power_xfmr(R: Renderer, it: dict) -> bool:
    """A supply transformer by its own words: the stub's label or its BOM part
    says power or mains (so never an output or a reverb transformer)."""
    part = (R.bom.get(it.get("ref")) or {}).get("part", "") if it.get("ref") else ""
    words = f"{it.get('label', '')} {part}".lower()
    return "power" in words or "mains" in words


def board_polarity(R: Renderer, uf: UF, M: dict, volts: dict,
                   modelled: set) -> list:
    """Judge every diode the board draws through the board's own node map, with
    the rule the schematic gate applies to cx:DIODE_SS (judge_diode): parts[]
    rows, and off-board `kind: part` items, whose BOM part type is a diode or
    rectifier. `cathode: a|b` names the cathode's terminal; a diode without it
    is drawn unbanded and listed as not checked, never guessed at.

    A terminal whose net carries no netlist node inherits one through
    supply_walk, across the DC-conducting parts the netlist does not model
    (`modelled` holds the refs it does): resistors, fuses and chokes as board or
    off-board parts, every lug of a pot, and a switch with exactly two
    terminals. Never across a capacitor, a transformer lead, a tube pin or
    another diode."""
    def cat(ref):
        return category(str((R.bom.get(ref) or {}).get("part", "")))

    items = []
    for p in R.parts:
        ref = p.get("ref")
        if ref and cat(ref) == "diode":
            items.append((ref, ref, p, "parts[]"))
    for it in R.offboard:
        ref = it.get("ref")
        if it.get("kind") == "part" and ref and it.get("id") and cat(ref) == "diode":
            items.append((ref, it["id"], it, "offboard"))

    # the DC-conducting bodies a walk may cross, the node map, and the walk
    bn = _BoardNodes(R, uf, M, volts, modelled)
    by_prefix, body, members, locate = bn.by_prefix, bn.body, bn.members, bn.locate

    out = []
    for ref, tid, spec, where in items:
        end = str(spec.get("cathode", "")).strip().lower()
        if end not in ("a", "b"):
            out.append({"ref": ref, "verdict": "unchecked", "va": None, "vk": None,
                        "why": "no `cathode:` declared, so the body is drawn unbanded",
                        "desc": f"{where} {tid}", "cathode": None})
            continue
        ta, tk = f"{tid}.{'b' if end == 'a' else 'a'}", f"{tid}.{end}"
        p = judge_diode(ref, locate(ta), locate(tk), volts)
        p["cathode"] = end
        out.append(p)

    # ---- rectifier feed (UNFED RECTIFIER), under polarity's switch. --------
    # Polarity says which side of ground a supply sits on, not that a winding
    # feeds it. A diode the model gives a role (rectifier_role) is walked from
    # its AC side to a power-transformer lead, across the parts above plus the
    # other diodes of its own stack or bridge, never into ground or a DC node.
    def is_stop(root):
        return M.get(root) is not None

    pt_terms: set = set()
    for it in R.offboard:
        if it.get("kind") == "xfmr" and it.get("id") and _is_power_xfmr(R, it):
            pt_terms.update(by_prefix.get(it["id"], []))

    def feeds(root):
        hits = sorted(t for t in members.get(root, ()) if t in pt_terms)
        return f"the power-transformer lead {hits[0]}" if hits else None

    tids = [tid for _r, tid, _s, _w in items]
    nets_of = {tid: [uf.find(t) for t in (f"{tid}.a", f"{tid}.b") if t in uf.parent]
               for tid in tids}
    groups = diode_groups(nets_of, is_stop)

    def neighbours_for(tid):
        mates = groups.get(tid, {tid}) - {tid}

        def nb(root):
            for term in members.get(root, ()):
                pre = term.split(".", 1)[0]
                if term in body:
                    pref, terms = body[term]
                elif pre in mates:
                    pref, terms = pre, [f"{pre}.a", f"{pre}.b"]
                else:
                    continue
                for other in terms:
                    if other != term and other in uf.parent:
                        yield pref, uf.find(other)
        return nb

    judged: set = set()
    for p, tid in zip(out, tids):
        role = rectifier_role(p["va"], p["vk"]) if p.get("cathode") else None
        if role is None:
            continue
        k = p["cathode"]
        ac = f"{tid}.{('b' if k == 'a' else 'a') if role[1] == 'cathode' else k}"
        start = uf.find(ac) if ac in uf.parent else None
        p["feed"] = judge_feed(p["ref"], role, ac, start, is_stop, feeds,
                               neighbours_for(tid), M.get)
        judged.add(tid)
    for p, tid in zip(out, tids):
        if "feed" in p:
            continue
        mates = sorted(groups.get(tid, {tid}) & judged)
        p["feed"] = ({"verdict": "covered", "ref": p["ref"],
                      "why": f"no role of its own; walked as part of "
                             f"{', '.join(mates)}'s stack or bridge"} if mates else
                     {"verdict": "unchecked", "ref": p["ref"],
                      "why": "no role (no `cathode:`, or the model names no "
                             "supply at either end) and no stack- or bridge-mate "
                             "with one"})
    return out


# ============================================================================
# electrolytic polarity — declared marks, DC sign, blocking on every board
# ============================================================================
# A declared '+' names a physical lead. Ground is 0 V; a series-stack joint
# lies between its ends. WRONG blocks independently of drawing claims; missing
# DC evidence stays undecided and remains visible in the committed worklist.
ELECTROLYTIC_BLOCKING = True
ELEC_MARGIN_V = 0.1        # two leads closer than this are not ordered
ELEC_WORKLIST = ROOT / "reference" / "electrolytics.yaml"
ELEC_WORKLIST_HEADER = """\
# GENERATED - pipeline/verify_layout_nets.py --export. Do not hand-edit.
# Every evaluated board has counts, including boards with zero cans/findings.
# `plus:` names the lead carrying each drawn '+'. WRONG means the DC model
# places that lead below the other lead and blocks CI on every board.
# `not_decided` is retained evidence, never a claim of correct polarity: the
# DC model cannot order those leads. Source declarations can establish the
# physical orientation without turning an unmodelled node into a checked one.
# Layout comments cite printed marks or explicitly identify DC-sign reasoning.
# Both styles mark off-board cans as well as the principal board's cans.
"""


def judge_can(plus: tuple, minus: tuple) -> str:
    """'right' | 'WRONG' | 'undecided' for a can whose '+' lead sits at `plus`
    and other lead at `minus`, each (lo, hi, open). Points must differ by
    ELEC_MARGIN_V; an open interval (a stack's joint) lies strictly inside."""
    (plo, phi, popen), (mlo, mhi, mopen) = plus, minus
    if not (popen or mopen):
        d = plo - mlo
        return "right" if d >= ELEC_MARGIN_V else ("WRONG" if d <= -ELEC_MARGIN_V
                                                   else "undecided")
    if plo > mhi or (plo >= mhi and (popen or mopen)):
        return "right"
    if phi < mlo or (phi <= mlo and (popen or mopen)):
        return "WRONG"
    return "undecided"


def board_electrolytics(R: Renderer, bn: _BoardNodes,
                        plus_override: "dict | None" = None) -> list:
    """Every electrolytic the board draws (parts[] rows, and off-board
    `kind: part` items whose BOM type is electrolytic), its drawn '+'
    (R.plus_side, or `plus_override` in the self-test), and whether that '+'
    sits on the more positive lead."""
    items = []
    for p in R.parts:
        ref = p.get("ref")
        if ref and bn.cat(ref) == "electro":
            items.append((ref, ref, p))
    for it in R.offboard:
        ref = it.get("ref")
        if it.get("kind") == "part" and ref and it.get("id") and bn.cat(ref) == "electro":
            items.append((ref, it["id"], it))
    words = {"right": "the '+' is on the more positive lead",
             "WRONG": "the '+' is drawn on the MORE NEGATIVE lead",
             "undecided": f"the two leads sit within {ELEC_MARGIN_V:g} V"}
    out = []
    for ref, tid, spec in items:
        if plus_override and ref in plus_override:
            plus, how = plus_override[ref], "the self-test's override"
        else:
            plus, how = R.plus_side(spec)
        c = {"ref": ref, "tid": tid, "plus": plus, "how": how, "desc": ""}
        if plus is None:
            c.update(verdict="unmarked", why=how)
            out.append(c)
            continue
        minus = "b" if plus == "a" else "a"
        ip, dp = bn.interval(f"{tid}.{plus}")
        im, dm = bn.interval(f"{tid}.{minus}")
        c["desc"] = f"'+' lead {tid}.{plus}: {dp}; other lead {tid}.{minus}: {dm}"
        if ip is None or im is None:
            c.update(verdict="undecided",
                     why=f"{tid}.{plus}: {dp}" if ip is None else f"{tid}.{minus}: {dm}")
        else:
            v = judge_can(ip, im)
            c.update(verdict=v, why=words[v])
        out.append(c)
    return out


def electrolytic_worklist(electro: dict) -> dict:
    """reference/electrolytics.yaml's body: the summary, then per board every
    can whose '+' is drawn on the more negative lead, and every can not decided."""
    summary = {"cans": 0, "right": 0, "wrong": 0, "undecided": 0, "unmarked": 0}
    amps: dict = {}
    for amp in sorted(electro):
        wrong, rest = [], []
        counts = dict.fromkeys(summary, 0)
        for c in electro[amp]:
            summary["cans"] += 1
            key = {"WRONG": "wrong"}.get(c["verdict"], c["verdict"])
            summary[key] += 1
            counts["cans"] += 1
            counts[key] += 1
            if c["verdict"] == "WRONG":
                wrong.append({"ref": c["ref"], "plus_drawn_at": c["plus"],
                              "placed": c["how"], "leads": c["desc"]})
            elif c["verdict"] in ("undecided", "unmarked"):
                rest.append({"ref": c["ref"], "verdict": c["verdict"], "why": c["why"],
                             "plus_drawn_at": c["plus"], "leads": c["desc"]})
        entry: dict = {"counts": counts}
        if wrong:
            entry["wrong"] = wrong
        if rest:
            entry["not_decided"] = rest
        amps[amp] = entry
    return {"summary": summary, "amps": amps}


def _layout_amp_ids() -> list:
    return [d.name for d in sorted((ROOT / "amps").iterdir())
            if d.is_dir() and d.name != "_template"
            and (d / "layout.yaml").exists() and (d / "netlist.cir").exists()]


def export_electrolytics() -> int:
    electro = {}
    for amp in _layout_amp_ids():
        layout, bom = _load_layout(amp)
        electro[amp] = _check_layout(amp, layout, bom).electrolytics
    data = electrolytic_worklist(electro)
    class AmpID(str):
        pass

    class WorklistDumper(yaml.SafeDumper):
        pass

    WorklistDumper.add_representer(
        AmpID, lambda dumper, value: dumper.represent_scalar(
            "tag:yaml.org,2002:str", value, style="'"))
    data["amps"] = {AmpID(key): value for key, value in data["amps"].items()}
    ELEC_WORKLIST.write_text(ELEC_WORKLIST_HEADER
                             + yaml.dump(data, Dumper=WorklistDumper, sort_keys=True,
                                         width=100, allow_unicode=True))
    print(f"exported {ELEC_WORKLIST.relative_to(ROOT)} - "
          + ", ".join(f"{k} {v}" for k, v in data["summary"].items()))
    return 0


def check_electrolytic_worklist(electro: dict) -> list:
    """The committed worklist must be what a fresh run produces: a stale one
    would misstate the size of the job it exists to measure."""
    rel = ELEC_WORKLIST.relative_to(ROOT)
    if not ELEC_WORKLIST.exists():
        return [f"{rel} is missing - regenerate with pipeline/verify_layout_nets.py --export"]
    committed = yaml.safe_load(ELEC_WORKLIST.read_text()) or {}
    fresh = electrolytic_worklist(electro)
    if committed == fresh:
        return []
    out = [f"{rel} is stale - regenerate with pipeline/verify_layout_nets.py --export"]
    if committed.get("summary") != fresh.get("summary"):
        out.append(f"    committed summary: {committed.get('summary')}")
        out.append(f"    fresh     summary: {fresh.get('summary')}")
    ca, fa = committed.get("amps") or {}, fresh.get("amps") or {}
    changed = sorted(k for k in set(ca) | set(fa) if ca.get(k) != fa.get(k))
    if changed:
        out.append(f"    boards that differ: {', '.join(changed)}")
    return out


def _print_electrolytic_summary(electro: dict):
    data = electrolytic_worklist(electro)
    s = data["summary"]
    print(f"\nelectrolytic polarity on the boards: {s['cans']} can(s); {s['right']} '+' on "
          f"the more positive lead, {s['wrong']} WRONG, {s['undecided']} undecided, "
          f"{s['unmarked']} drawn with no '+'")
    print("  " + ("BLOCKING (ELECTROLYTIC_BLOCKING is set)" if ELECTROLYTIC_BLOCKING else
                  "REPORT-ONLY: polarity blocking is disabled; the worklist "
                  "reference/electrolytics.yaml is drift-gated"))
    for amp, entry in data["amps"].items():
        if entry.get("wrong"):
            print(f"  WRONG {amp}: " + ", ".join(w["ref"] for w in entry["wrong"]))


# ============================================================================
# shorted parts (2026-09-11) — BLOCKING, its own switch
# ============================================================================
# A two-lead part whose two leads the drawing puts on ONE board net is shorted
# out: a resistor that drops nothing, a cap that couples or filters nothing, a
# diode that rectifies nothing. The equivalence proof sees that only for a part
# the netlist models, and never for one a declaration joins on purpose (a
# series_bridge grid stopper, transformer leads co-anchored to one node), so
# this reads the board AS DRAWN: a fresh LayoutGraph of runs, eyelets and the
# ground bus, before any net_map union. The 6G6-B's C13 was one: its lower
# eyelet shared RB1.b while a run also took it to the bus. The sheet-side twin
# lives in verify_schematic_nets. None were found on 6ce2a23 (1,730 parts), so
# it blocked from the day it went in: every shorted part fails the run.
SHORTED_PART_BLOCKING = True
SHORTED_PART_CATS = {"res", "film", "mica", "electro", "diode", "choke"}


def shorted_parts(R: Renderer) -> list:
    """Every two-lead part the board draws with both leads on one net, read on
    the drawn board: parts[] rows whose BOM type is a resistor, capacitor, diode
    or choke; off-board `kind: part` stubs (a pilot-lamp glyph aside, which
    check_heaters owns); an off-board `kind: choke` with exactly two leads; and
    a transformer with two leads on one net other than ground. Pots, tubes,
    jacks and switches have no single pair of ends and are not read."""
    LG = LayoutGraph(R)
    uf = LG.uf
    members = uf.members()

    def cat(ref):
        return category(str((R.bom.get(ref) or {}).get("part", "")))

    items = []
    for p in R.parts:
        ref = p.get("ref")
        if ref and "a" in p and "b" in p and cat(ref) in SHORTED_PART_CATS:
            items.append((ref, f"{ref}.a", f"{ref}.b", p))
    for it in R.offboard:
        oid, kind, ref = it.get("id"), it.get("kind"), it.get("ref")
        if not oid:
            continue
        if (kind == "part" and it.get("glyph") != "lamp"
                and (ref is None or cat(ref) in SHORTED_PART_CATS)):
            items.append((ref or oid, f"{oid}.a", f"{oid}.b", it))
        elif kind == "choke":
            ends = sorted(t for t in uf.parent
                          if isinstance(t, str) and t.startswith(oid + "."))
            if len(ends) == 2:
                items.append((ref or oid, ends[0], ends[1], it))
    out = []
    for ref, ta, tb, spec in items:
        if ta not in uf.parent or tb not in uf.parent:
            continue                      # a lead no run reaches cannot short
        root = uf.find(ta)
        if uf.find(tb) != root:
            continue
        if spec.get("a") is not None and spec.get("a") == spec.get("b"):
            cause = "both leads are drawn in one eyelet"
        elif GND in uf.parent and root == uf.find(GND):
            cause = "both leads land on the ground bus"
        else:
            cause = "a run or a shared eyelet joins its two leads"
        net = sorted(m for m in members.get(root, []) if not m.startswith("@"))
        out.append({"ref": ref, "terms": [ta, tb], "cause": cause, "net": net})
    # A transformer's leads. No two of them belong on one net: that shorts the
    # winding between them, or ties two windings together. The one exception is
    # ground, where a centre tap, a heater return and a speaker return all meet.
    gnd = uf.find(GND) if GND in uf.parent else None
    for it in R.offboard:
        if it.get("kind") != "xfmr" or not it.get("id"):
            continue
        oid = it["id"]
        by_root: dict = {}
        for t in sorted(t for t in uf.parent
                        if isinstance(t, str) and t.startswith(oid + ".")):
            by_root.setdefault(uf.find(t), []).append(t)
        for root, terms in by_root.items():
            if len(terms) < 2 or root == gnd:
                continue
            net = sorted(m for m in members.get(root, []) if not m.startswith("@"))
            out.append({"ref": it.get("ref") or oid, "terms": terms[:2],
                        "cause": "two transformer leads land on one connection",
                        "net": net})
    return out


def _check_twisted_heaters(res, R, sockets: dict):
    """A heater-styled run (style: twisted, a pair; or style: heater, one
    conductor) is EXCLUDED from equivalence checking as heater wiring; validate
    that self-declaration (H7) — every tube endpoint of such a run must be a
    heater/filament pin. A signal pin on one is a hard error (a signal run
    cannot be hidden from the gate by relabelling it heater wiring).

    What this does NOT do is check the heater wiring itself: supply voltage,
    series-vs-parallel grouping, return completeness and leg separation are
    pipeline/check_heaters.py's claim, not this one.
    """
    for i, spec in enumerate(R.runs):
        if not is_heater_run(spec):
            continue
        for key in ("from", "to"):
            ep = spec.get(key)
            if not (isinstance(ep, str) and "." in ep):
                continue
            name, suffix = ep.split(".", 1)
            meta = sockets.get(name)
            if meta is None:
                continue                    # not a modelled tube socket
            digits = "".join(ch for ch in suffix if ch.isdigit())
            if not digits:
                continue
            pin = int(digits)
            heaters = meta.get("heater_pins")
            if heaters is not None and pin not in heaters:
                res.errors.append(
                    f"TWISTED RUN ON A SIGNAL PIN: run[{i}] is styled 'twisted' "
                    f"(excluded as a heater run) but lands on {name}.pin{pin}, "
                    f"which is not a heater pin ({sorted(heaters)} per basing). "
                    f"Relabelling a signal run 'twisted' cannot hide it from the gate.")


def _declare_island(res, R, LG, uf, M, anchoring=None):
    """H4 — name the board terminals electrically inside the UNVERIFIED control
    network (the pot / mixer / tone island the DC netlist abstracts). These are
    the nets carrying named terminals that anchor to NO netlist node and are not
    part of the heater / PT / rectifier / speaker annotation layer (already
    declared in the excluded-runs tally). Declared loudly, terminal-by-terminal,
    so the scope says exactly what is not machine-checked rather than staying
    silent — the silence is precisely what let a mis-lugged pot ground hide."""
    anchoring = anchoring or {}
    # annotation-layer base ids whose nets are declared elsewhere, not islands
    annot_ids = {it["id"] for it in R.offboard if it.get("kind") in ("xfmr", "choke")}
    annot_ids |= {it["id"] for it in R.offboard
                  if it.get("kind") == "part" and it.get("glyph") == "lamp"}
    annot_ids |= {it["id"] for it in R.offboard if it.get("kind") == "jack"
                  and it["id"].upper().startswith(("SPK", "SPEAK", "OUT"))}
    annot_ids |= {sid for sid, _why in anchoring.get("excluded_sockets", [])}
    twisted_roots: set = set()
    for spec in R.runs:
        if is_heater_run(spec):
            for key in ("from", "to"):
                t = LG.term(spec.get(key), "")
                if t is not None:
                    twisted_roots.add(uf.find(t))
    # gather every net's members once, then classify per-net
    members = uf.members()
    islands: list = []
    for root, mem in members.items():
        if M.get(root) is not None:            # anchored to a netlist node
            continue
        if root in twisted_roots:              # heater annotation layer
            continue
        named = sorted(m for m in mem if not m.startswith("@") and m != GND)
        if not named:
            continue
        if any(m.split(".")[0] in annot_ids for m in named):   # PT/rect/speaker
            continue
        islands.append(named)
    if islands:
        n_terms = sum(len(g) for g in islands)
        res.scope.append(
            f"unverified island: {len(islands)} control-network net(s) "
            f"({n_terms} board terminals) carry no netlist node — the "
            f"pot/mixer/tone-stack wiring the DC netlist abstracts, NOT machine-checked:")
        for g in sorted(islands, key=lambda g: (-len(g), g)):
            res.scope.append(f"    island net: {{{', '.join(g)}}}")


_BOM_ROLE_CACHE: dict = {}


def _bom_roles(amp_id: str) -> dict:
    """ref -> role string, straight from bom.yaml (the role render's load_bom
    drops). Cached — used to classify a non-modelled part into an enumeration
    heading (a 'bias' role is the abstracted negative-supply front end)."""
    if amp_id not in _BOM_ROLE_CACHE:
        raw = yaml.safe_load((ROOT / "amps" / amp_id / "bom.yaml").read_text()) or {}
        _BOM_ROLE_CACHE[amp_id] = {
            it["ref"]: str(it.get("role", ""))
            for it in (raw.get("items") or [])
            if it.get("ref") and it["ref"] != "—"}
    return _BOM_ROLE_CACHE[amp_id]


# enumeration headings — every non-DC-checked terminal lands in exactly one
_UC_CTRL = "control networks (pots / mixers / tone-stack resistors)"
_UC_DCOPEN = "DC-open parts (coupling / bypass / tone / filter caps)"
_UC_BIAS = "abstracted bias supply (negative-grid front end: RB*/C15/D1 class)"
_UC_PTAC = "PT-AC / rectifier / pilot (annotation layer, abstracted to the rail)"
_UC_HEAT = "heaters (annotation layer — see check_heaters.py)"


def _enumerate_unchecked(res, R, uf, M, comps, part_terms, anchoring, node_name):
    """Close the two round-2 HIGH escapes. The unverified-island declaration only
    lists nets carrying NO netlist node, so a non-modelled part's lead — or a pot
    lug — landing on a net that ALREADY carries one (a rail, a cathode, ground)
    vanished into silence: a mis-lugged pot ground or a bias resistor dropped on a
    live rail simply did not appear. This enumerates EVERY terminal of EVERY non-
    modelled two-lead part and EVERY pot lug, tagged 'placement not DC-checked',
    with the net each sits on — REGARDLESS of that net — grouped under explicit
    headings. The DC netlist verifies only the modelled parts (whose placement IS
    checked terminal-for-terminal); everything here is drawn from the sources but
    not machine-checked, and is named so silence can never read as coverage."""
    anchoring = anchoring or {}
    modelled = {c.ref for c in comps if c.kind in ("R", "C", "L")}
    roles = _bom_roles(R.amp_id)
    members = uf.members()

    def netdesc(t):
        root = uf.find(t)
        node = M.get(root)
        if node is not None:
            return f"on the '{node_name(node)}' net [carries a netlist node]"
        mem = sorted(m for m in members.get(root, [])
                     if not m.startswith("@") and m != t and m != GND)
        if not mem:
            return "on an isolated net"
        head = ", ".join(mem[:3]) + ("…" if len(mem) > 3 else "")
        return f"on an unchecked island net {{{head}}}"

    def bucket(cat, role):
        if "bias" in (role or "").lower():
            return _UC_BIAS
        if cat in ("electro", "film", "mica"):
            return _UC_DCOPEN
        return _UC_CTRL                       # resistors / diodes / misc controls

    groups: dict = {h: [] for h in (_UC_CTRL, _UC_DCOPEN, _UC_BIAS, _UC_PTAC, _UC_HEAT)}
    n_terms = 0
    seen: set = set()

    def add_two_lead(ref, off_board):
        nonlocal n_terms
        if ref in modelled or ref in seen:
            return
        seen.add(ref)
        it = R.off_by_id.get(ref) if off_board else None
        role = roles.get(ref, "")
        cat = category((R.bom.get(ref) or {}).get("part", ""))   # no error pollution
        ta, tb = part_terms.get(ref, (f"{ref}.a", f"{ref}.b"))
        if it is not None and it.get("glyph") == "lamp":
            groups[_UC_PTAC].append(f"{ref} (pilot lamp): a {netdesc(ta)}; b {netdesc(tb)}")
            n_terms += 2
            return
        tag = f"{ref} ({role or cat}{', off-board' if off_board else ''})"
        groups[bucket(cat, role)].append(f"{tag}: a {netdesc(ta)}; b {netdesc(tb)}")
        n_terms += 2

    for p in R.parts:
        if p.get("ref"):
            add_two_lead(p["ref"], off_board=False)
    for it in R.offboard:
        if it.get("kind") == "part":
            add_two_lead(it["id"], off_board=True)

    # every pot lug — pots are NEVER discrete netlist devices, so all three lugs
    # are unchecked regardless of what each lands on (this is where the mis-lugged
    # ground used to hide).
    for it in R.offboard:
        if it.get("kind") != "pot":
            continue
        pid = it["id"]
        # a tapped pot (layout `tap: true`) carries a fourth terminal, the tap
        nums = (1, 2, 3, 4) if it.get("tap") else (1, 2, 3)
        lugs = "; ".join(f"lug{n}{' (tap)' if n == 4 else ''} {netdesc(f'{pid}.lug{n}')}"
                         for n in nums)
        groups[_UC_CTRL].append(f"{pid} ({it.get('label', pid)} pot): {lugs}")
        n_terms += len(nums)

    # annotation-layer runs, counted (their nets are the excluded run tally): the
    # PT/rectifier AC+HT side and the twisted heater pairs.
    n_twist = sum(1 for s in R.runs if is_heater_run(s))
    if n_twist:
        groups[_UC_HEAT].append(
            f"{n_twist} heater run(s) — validated onto heater/filament "
            f"pins (H7), excluded from DC equivalence; the heater wiring itself "
            f"is checked separately by check_heaters.py")
    pt_ids = sorted(it["id"] for it in R.offboard if it.get("kind") in ("xfmr", "choke"))
    rect_ids = sorted(sid for sid, _why in anchoring.get("excluded_sockets", []))
    if pt_ids or rect_ids:
        bits = []
        if pt_ids:
            bits.append("transformer/choke " + ", ".join(pt_ids))
        if rect_ids:
            bits.append("rectifier socket " + ", ".join(rect_ids))
        groups[_UC_PTAC].append("; ".join(bits) + " — AC/HT side abstracted to the ideal rail")

    res.scope.append(
        f"unchecked terminals — placement NOT DC-checked, enumerated so silence "
        f"never reads as coverage ({n_terms} terminal(s); the netlist verifies "
        f"only the modelled parts, terminal-for-terminal):")
    for head in (_UC_CTRL, _UC_DCOPEN, _UC_BIAS, _UC_PTAC, _UC_HEAT):
        if not groups[head]:
            continue
        res.scope.append(f"    {head}:")
        for line in sorted(groups[head]):
            res.scope.append(f"        {line}")


def _node_labeler(nodes):
    def name(n):
        return "ground" if n == "0" else n
    return name


def _describe_merge(LG, uf, root) -> str:
    """Point at the shared eyelet (if any) that fused two nodes into one net."""
    for node, leads in LG.eyelet_leads.items():
        if len(leads) >= 2 and uf.find(node) == root:
            return f" at board eyelet {node[1:]} ({' + '.join(leads)})"
    return ""


def _scope_report(res, R, LG, uf, M, comps, basing_inv, part_terms, modelled_refs,
                  anchoring=None):
    anchoring = anchoring or {}
    bottle_socket = anchoring.get("bottle_socket", {})
    excluded_sockets = anchoring.get("excluded_sockets", [])
    unresolved = anchoring.get("unresolved", [])
    # runs: checked vs excluded (and why). A "rect tube" for run-exclusion is any
    # off-board tube socket NOT bound to a netlist device (rectifier / abstracted).
    bound_socket_ids = set(bottle_socket.values())
    rect_tubes = {it["id"] for it in R.offboard
                  if it.get("kind") == "tube" and it["id"] not in bound_socket_ids}
    pilot_ids = {it["id"] for it in R.offboard if it.get("kind") == "part" and it.get("glyph") == "lamp"}
    pt_ids = {it["id"] for it in R.offboard if it.get("kind") in ("xfmr", "choke")}

    checked = 0
    excl = {"heater wiring (pair or single lead)": 0, "pilot lamp": 0,
            "power transformer / rectifier (AC + HT, abstracted to the rail)": 0,
            "out-of-DC-scope node (coupling-cap far side / speaker)": 0}
    for i, spec in enumerate(R.runs):
        if is_heater_run(spec):
            excl["heater wiring (pair or single lead)"] += 1
            continue
        names = _run_terminal_names(R, spec)
        base_ids = {n.split(".")[0] for n in names}
        ta = LG.term(spec.get("from"), "")
        tb = LG.term(spec.get("to"), "")
        if base_ids & pilot_ids:
            excl["pilot lamp"] += 1
        elif base_ids & pt_ids and not _anchored_xfmr(spec, R):
            # a transformer run is in DC scope only when its lead(s) are named in
            # net_map anchors (e.g. the OT primary -> B+1); otherwise it is the
            # PT / rectifier AC + HT side, abstracted to the ideal rail.
            excl["power transformer / rectifier (AC + HT, abstracted to the rail)"] += 1
        elif base_ids & rect_tubes:
            excl["power transformer / rectifier (AC + HT, abstracted to the rail)"] += 1
        elif ta is not None and tb is not None and M.get(uf.find(ta)) is not None \
                and M.get(uf.find(tb)) is not None:
            checked += 1
        else:
            excl["out-of-DC-scope node (coupling-cap far side / speaker)"] += 1

    total = len(R.runs)
    res.scope.append(f"runs: {checked} checked against the netlist / "
                     f"{total - checked} excluded of {total} total")
    for k, v in excl.items():
        if v:
            res.scope.append(f"    excluded {v}: {k}")
    # netlist coverage
    n_mod = len([c for c in comps if c.kind in ('R', 'C', 'L')])
    n_matched = len([c for c in comps if c.kind in ('R', 'C', 'L') and c.ref in part_terms])
    n_tubes = len([c for c in comps if c.kind == "X" and c.bottle in basing_inv])
    res.scope.append(f"netlist: {n_matched}/{n_mod} R/C/L matched to board parts, "
                     f"{n_tubes} tube section(s) anchored by basing")
    # tube accounting (H3): every netlist device is anchored, and every socket is
    # anchored / declared-excluded (rectifier) / UNANCHORED — printed regardless.
    n_bottles = len(bottle_socket)
    n_excl = len(excluded_sockets)
    n_unres = len(unresolved)
    res.scope.append(f"tubes: {n_bottles} netlist bottle(s) anchored to sockets, "
                     f"{n_excl} socket(s) declared-excluded, {n_unres} UNANCHORED")
    for bottle, sid in sorted(bottle_socket.items()):
        via = "id" if bottle == sid else "type x-ref"
        res.scope.append(f"    anchored  {bottle} -> socket {sid} (by {via})")
    for sid, why in excluded_sockets:
        res.scope.append(f"    excluded  socket {sid}: {why}")
    for bottle, why in unresolved:
        res.scope.append(f"    UNANCHORED {bottle}: {why}")
    # net_map reconciliations — the load-bearing, human-reviewable declarations
    # the gate was handed. Echo them at check-time so a reviewer reading CI logs
    # sees exactly what was anchored/bridged, never just a bare PASS.
    net_map = R.layout.get("net_map") or {}
    anchors = net_map.get("anchors") or {}
    bridges = net_map.get("series_bridge") or {}
    if anchors or bridges:
        res.scope.append(f"net_map: {len(anchors)} anchor(s) + {len(bridges)} "
                         f"series-bridge(s) applied (reviewable in layout.yaml):")
        for term, node in anchors.items():
            res.scope.append(f"    anchor  {term} := {'ground' if str(node) == '0' else node}")
        for ref in bridges:
            res.scope.append(f"    bridge  {ref} (DC-transparent part, leads shorted)")


def _anchored_xfmr(spec, R) -> bool:
    """True if every transformer-lead endpoint of this run is named in net_map
    anchors (so the run is in DC scope), else False."""
    net_map = (R.layout.get("net_map") or {})
    anchors = net_map.get("anchors") or {}
    for key in ("from", "to"):
        ep = spec.get(key)
        if isinstance(ep, str) and "." in ep:
            name = ep.split(".")[0]
            it = R.off_by_id.get(name)
            if it and it.get("kind") in ("xfmr", "choke") and ep not in anchors:
                return False
    return True


def _print_result(res: Result):
    tag = "claims wiring_claim: verified" if res.claim else "report-only (no wiring_claim)"
    head = "PASS" if res.ok else "FAIL"
    print(f"\n=== {res.amp_id}: {head} — {tag} ===")
    for s in res.scope:
        extra = ""
        # H8: annotate each net_map anchor CONSTRAINING vs REDUNDANT (does the
        # verdict change with it removed?) so a reviewer sees which anchors
        # actually hold the verdict up and which are echoed but inert.
        if s.lstrip().startswith("anchor  ") and res.anchor_class:
            term = s.split("anchor  ", 1)[1].split(" :=", 1)[0].strip()
            if term in res.anchor_class:
                extra = f"  [{res.anchor_class[term]}]"
        print(f"  scope | {s}{extra}")
    for s in res.info:
        print(f"  note  | {s}")
    if res.errors:
        for e in res.errors:
            print(f"  DIFF  | {e}")
    else:
        print("  layout wiring is electrically equivalent to the netlist "
              "(within the documented DC scope)")
    for p in res.polarity:
        if p["verdict"] == "REVERSED":
            print(f"  POLAR | REVERSED {p['ref']} (cathode: {p['cathode']}): "
                  f"{p['why']} [{p['desc']}]"
                  + ("" if POLARITY_BLOCKING else "  (report-only)"))
    for p in res.polarity:
        f = p.get("feed") or {}
        if f.get("verdict") == "UNFED":
            print(f"  POLAR | UNFED {p['ref']} ({f['role']} rectifier): {f['why']}"
                  + ("" if POLARITY_BLOCKING else "  (report-only)"))
    for c in res.electrolytics:
        if c["verdict"] == "WRONG":
            print(f"  CAN   | WRONG {c['ref']}: {c['why']}, '+' drawn at {c['plus']} "
                  f"({c['how']}) [{c['desc']}]"
                  + ("" if ELECTROLYTIC_BLOCKING else "  (report-only)"))
    if res.electrolytics:
        n = Counter(c["verdict"] for c in res.electrolytics)
        print(f"  can   | electrolytics: {len(res.electrolytics)}; {n['right']} '+' on the "
              f"more positive lead, {n['WRONG']} WRONG, {n['undecided']} undecided, "
              f"{n['unmarked']} drawn with no '+'")
    for s in res.shorted_parts:
        print(f"  SHORT | SHORTED PART {s['ref']}: {s['cause']}, so {s['terms'][0]} and "
              f"{s['terms'][1]} are one board net {{{', '.join(s['net'][:6])}}}"
              + ("" if SHORTED_PART_BLOCKING else "  (report-only)"))
    conf = [p["ref"] for p in res.polarity if p["verdict"] == "confirmed"]
    if conf:
        print(f"  polar | orientation confirmed by the DC model: {', '.join(conf)}")
    for p in res.polarity:
        if p["verdict"] == "unchecked":
            print(f"  polar | polarity not checked: {p['ref']}, {p['why']} "
                  f"[{p['desc']}]")


# ============================================================================
# mutation self-test — a gate that can't catch planted faults is decoration
# ============================================================================
def _load_layout(amp_id: str):
    d = ROOT / "amps" / amp_id
    return yaml.safe_load((d / "layout.yaml").read_text()), load_bom(d)


def _reroute(layout: dict, frm, to, new_from=None, new_to=None):
    """Deep-copy `layout` and rewrite the first run matching (frm -> to). A run
    that is not there raises: a planted fault that plants nothing is not a test."""
    return _replant(layout, [(frm, to, new_from or frm, new_to or to)])


def _replant(layout: dict, moves):
    """Deep-copy `layout` and apply every (from, to, new_from, new_to), all
    matched against the board as drawn before any of them is rewritten."""
    m = copy.deepcopy(layout)
    hits = []
    for frm, to, nf, nt in moves:
        run = next((r for r in m.get("runs", [])
                    if r.get("from") == frm and r.get("to") == to), None)
        if run is None:
            raise LookupError(f"selftest: the board draws no run {frm} -> {to}; "
                              f"point this case at the lead as it is drawn now")
        hits.append((run, nf, nt))
    for run, nf, nt in hits:
        run["from"], run["to"] = nf, nt
    return m


def selftest() -> int:
    """A gate that can't catch planted faults is decoration. This plants the
    adversarial audit's EXACT faults — one per proven hole class (H1..H8) — and
    asserts each is caught (or, for the naming/anchoring holes, that the robust
    resolver anchors what a misleading label used to hide). CI runs it."""
    fails: list[str] = []
    print("=== baselines (must PASS before mutations mean anything) ===")
    for amp in ("5f1", "5f6a", "jtm45", "5f4", "aa1164"):
        layout, bom = _load_layout(amp)
        r = _check_layout(amp, layout, bom)
        print(f"  {amp}: {'PASS' if r.ok else 'FAIL ' + str(r.errors[:2])}")
        if not r.ok:
            fails.append(f"baseline {amp} must pass")
    if fails:
        for f in fails:
            print(f"  !! {f}")
        return 1

    l5f1, b5f1 = _load_layout("5f1")
    l6a, b6a = _load_layout("5f6a")
    ljtm, bjtm = _load_layout("jtm45")

    caught_cases: list[tuple[str, str, Result]] = []   # (hole, label, result)

    def case(hole, label, amp, layout, bom):
        r = _check_layout(amp, layout, bom)
        caught_cases.append((hole, label, r))

    # ---- original topological faults (kept) -------------------------------
    case("core", "run rerouted to a wrong pin (V1B plate -> cathode node)", "5f1",
         _reroute(l5f1, "V1.pin6", "R7.a", new_to="R6.a"), b5f1)
    m = copy.deepcopy(l5f1)
    m["runs"] = [r for r in m["runs"]
                 if not (r.get("from") == "R9.a" and r.get("to") == "V2.pin5")]
    case("core", "a run deleted (6V6 grid leak R9 -> grid)", "5f1", m, b5f1)
    m = _replant(l5f1, [("V1.pin3", "R4.a", "V1.pin8", "R4.a"),
                        ("V1.pin8", "R6.a", "V1.pin3", "R6.a")])
    case("core", "two endpoints swapped (V1A/V1B cathode feeds exchanged)", "5f1", m, b5f1)

    # ---- H1 valve-alias: an ECC83 socket now anchors, so a wrong-pin on it is
    #      caught (before the alias fix, jtm45's whole ECC83 preamp/PI was
    #      silently skipped and this landed nowhere). --------------------------
    case("H1", "ECC83 (aliased) plate load moved plate->cathode pin", "jtm45",
         _reroute(ljtm, "V1.pin6", "RL1.b", new_from="V1.pin8"), bjtm)

    # ---- H5 coupler to the WRONG output grid (now modelled as C8/C9) --------
    case("H5", "PI->output coupler C8 rerouted to the V5 grid", "5f6a",
         _reroute(l6a, "C8.b", "V4.pin5", new_to="V5.pin5"), b6a)

    # ---- H6 crossed PI outputs (swap the two PI-plate coupler feeds) --------
    m = _replant(l6a, [("RLA.b", "C8.a", "RLA.b", "C9.a"),
                       ("RLB.b", "C9.a", "RLB.b", "C8.a")])
    case("H6", "crossed PI outputs (C8/C9 plate feeds swapped)", "5f6a", m, b6a)

    # ---- H9 a bottle whose netlist models only ONE of its two triode halves
    #      (aa964's V2: the cathodyne is modelled, its tremolo-oscillator half is
    #      not). Its half-assignment must still be enumerated, or no pin is
    #      anchored and the whole socket's signal wiring goes unchecked. --------
    laa, baa = _load_layout("aa964")
    case("H9", "single-section bottle (aa964 V2B) plate moved to a wrong socket pin",
         "aa964", _reroute(laa, "RLPI.b", "V2.pin6", new_to="V2.pin9"), baa)

    # ---- HB the same hole from the other side: a stage the netlist models as ONE
    #      section of a dual triode must land entirely on ONE half. Before H9 an
    #      inverter wired plate-on-one-half / grid+cathode-on-the-other passed. --
    l64, b64 = _load_layout("aa1164")
    m = _replant(l64, [("V4.pin8", "RKPI.a", "V4.pin3", "RKPI.a"),
                       ("V4.pin8", "C2.a", "V4.pin3", "C2.a"),
                       ("V4.pin7", "RGPI.b", "V4.pin2", "RGPI.b")])
    case("HB", "half-bottle inverter split across both triode halves", "aa1164", m, b64)

    # ---- H7 a signal run relabelled style:twisted (would remove it from the
    #      equivalence check as a 'heater' run) — must land on heater pins ----
    m = copy.deepcopy(l5f1)
    for run in m["runs"]:
        if run.get("from") == "R9.a" and run.get("to") == "V2.pin5":
            run["style"] = "twisted"      # V2.pin5 is a 6V6 grid, not a heater pin
            break
    case("H7", "signal run relabelled 'twisted' (6V6 grid, not a heater pin)", "5f1", m, b5f1)

    passed = 0
    for hole, label, r in caught_cases:
        caught = not r.ok
        print(f"  [{hole}] {'CAUGHT' if caught else 'MISSED'}: {label}")
        if caught and r.errors:
            print(f"          -> {r.errors[0]}")
        passed += 1 if caught else 0
    n_mut = len(caught_cases)
    ok_mut = passed == n_mut

    # ---- H2/H3 robust anchoring: exercise the resolver directly ------------
    print("=== H2/H3 bottle->socket resolver ===")
    def _fakecomp(bottle, section, subckt):
        c = Comp(f"X{bottle}{section or ''}", "X", [], subckt=subckt)
        c.bottle, c.section = bottle, section
        return c
    def _fakesock(slug, part="Preamp tube", value=None):
        return {"slug": slug, "part": part, "ref": "?", "value": value or slug,
                "heater_pins": load_tube_heater_pins(slug)}
    # a function-named PI ('PI' from XPIA/XPIB) must still anchor to socket V3 by
    # type cross-reference, though its label matches no socket id (H2).
    comps_h2 = [_fakecomp("V1", "A", "12AY7"), _fakecomp("V1", "B", "12AY7"),
                _fakecomp("V2", "A", "12AX7"), _fakecomp("V2", "B", "12AX7"),
                _fakecomp("PI", "A", "12AX7"), _fakecomp("PI", "B", "12AX7")]
    socks_h2 = {"V1": _fakesock("12ay7"), "V2": _fakesock("12ax7"),
                "V3": _fakesock("12ax7"), "V6": _fakesock("gz34", "Rectifier tube")}
    bs, unres, excl = _resolve_bottles(comps_h2, socks_h2)
    h2_ok = bs.get("PI") == "V3" and not unres
    print(f"  [H2] function-named 'PI' -> socket {bs.get('PI')} "
          f"(cross-referenced by type): {'OK' if h2_ok else 'FAIL'}")
    h2b_ok = any(sid == "V6" for sid, _ in excl)
    print(f"  [H2] rectifier socket V6 declared-excluded: {'OK' if h2b_ok else 'FAIL'}")
    # an unanchorable bottle (no socket id, no type match) must be UNRESOLVED,
    # never silently skipped (H3).
    comps_h3 = [_fakecomp("VX", None, "EL34")]
    socks_h3 = {"V1": _fakesock("12ax7")}
    _bs3, unres3, _e3 = _resolve_bottles(comps_h3, socks_h3)
    h3_ok = any(b == "VX" for b, _ in unres3)
    print(f"  [H3] unanchorable EL34 bottle 'VX' -> UNRESOLVED: {'OK' if h3_ok else 'FAIL'}")
    # and a non-rectifier socket with no netlist device is a hard coverage hole
    _bs3b, unres3b, _e3b = _resolve_bottles([_fakecomp("V1", None, "12AX7")],
                                            {"V1": _fakesock("12ax7"),
                                             "V2": _fakesock("6v6gt", "Power tube")})
    h3b_ok = any(b == "socket:V2" for b, _ in unres3b)
    print(f"  [H3] unmodelled signal socket V2 -> UNRESOLVED: {'OK' if h3b_ok else 'FAIL'}")
    # DECLARED tube-exclusion (net_map.excluded_tubes): a documented non-DC tube
    # (a tremolo oscillator has no static operating point) may be declared excluded
    # so its socket is annotation, not a hard failure — but an UNDECLARED unmodelled
    # signal tube still fails (a dropped tube cannot hide behind the declaration).
    _bs3c, unres3c, excl3c = _resolve_bottles(
        [_fakecomp("V1", None, "12AX7")],
        {"V1": _fakesock("12ax7"), "V5": _fakesock("12ax7", "Preamp tube")},
        excluded_ids={"V5": "tremolo oscillator — no static DC point"})
    h3c_ok = (any(sid == "V5" for sid, _ in excl3c)
              and not any(b == "socket:V5" for b, _ in unres3c))
    print(f"  [EXC] declared-excluded tremolo socket V5 -> excluded, not "
          f"UNRESOLVED: {'OK' if h3c_ok else 'FAIL'}")
    _bs3d, unres3d, _e3d = _resolve_bottles(
        [_fakecomp("V1", None, "12AX7")],
        {"V1": _fakesock("12ax7"), "V5": _fakesock("12ax7", "Preamp tube"),
         "V7": _fakesock("6v6gt", "Power tube")},
        excluded_ids={"V5": "declared"})
    h3d_ok = any(b == "socket:V7" for b, _ in unres3d)   # V7 undeclared -> still fails
    print(f"  [EXC] undeclared unmodelled socket V7 still UNRESOLVED despite an "
          f"excluded_tubes block: {'OK' if h3d_ok else 'FAIL'}")

    # ---- PHANTOM-PIN full path: a FUNCTION-named bottle must anchor to the
    #      physical SOCKET, not to a 'bottle.pin' terminal that isn't on the
    #      board. Rename 5f1's XV1A/XV1B to XPREA/XPREB — bottle 'PRE' matches no
    #      socket id, so it resolves to the unique 12AX7 socket V1 by type x-ref
    #      (H2). The board's terminals are 'V1.pinN'. Before the fix the solver
    #      anchored 'PRE.pinN' (a phantom that exists on no net), which (a) split
    #      every V1 node between the phantom and the real pin — so the CORRECT
    #      wiring failed spuriously — and (b) left V1's real pins unchecked, so a
    #      broken V1 wire escaped. The fix threads bottle->socket, so correct
    #      wiring PASSES and a broken V1 pin is caught ON THE REAL SOCKET. ------
    print("=== phantom-pin: function-named bottle anchors to the real socket ===")
    import os
    import tempfile
    fn_src = ((ROOT / "amps" / "5f1" / "netlist.cir").read_text()
              .replace("XV1A", "XPREA").replace("XV1B", "XPREB"))
    _fh = tempfile.NamedTemporaryFile("w", suffix=".cir", delete=False)
    _fh.write(fn_src)
    _fh.close()
    fn_path = Path(_fh.name)
    try:
        r_fn_ok = _check_layout("5f1", l5f1, b5f1, netlist_path=fn_path)
        # break V1B plate (pin 6): reroute its plate-load feed onto the cathode
        r_fn_break = _check_layout("5f1", _reroute(l5f1, "V1.pin6", "R7.a",
                                                   new_to="R6.a"),
                                   b5f1, netlist_path=fn_path)
    finally:
        os.unlink(fn_path)
    pp_base_ok = r_fn_ok.ok
    pp_break_caught = (not r_fn_break.ok) and any("V1.pin" in e for e in r_fn_break.errors)
    print(f"  [PP] function-named 'PRE' anchors socket V1; correct wiring PASSES: "
          f"{'OK' if pp_base_ok else 'FAIL ' + str(r_fn_ok.errors[:2])}")
    print(f"  [PP] broken V1 pin on the function-named bottle is CAUGHT on the "
          f"real socket: {'OK' if pp_break_caught else 'FAIL'}")
    if pp_break_caught:
        print(f"          -> {next(e for e in r_fn_break.errors if 'V1.pin' in e)}")

    # ---- H4 the unverified control-network island is declared (not silent) --
    print("=== H4 unverified-island declaration ===")
    r6a = _check_layout("5f6a", l6a, b6a)
    island_lines = [s for s in r6a.scope if "island net:" in s]
    island_blob = " ".join(island_lines)
    h4_ok = bool(island_lines) and ("VR" in island_blob or "RM" in island_blob)
    print(f"  [H4] 5f6a island declares {len(island_lines)} control net(s) "
          f"incl. pot/mixer terminals: {'OK' if h4_ok else 'FAIL'}")

    # ---- H8 anchors classified CONSTRAINING vs REDUNDANT -------------------
    print("=== H8 anchor CONSTRAINING/REDUNDANT classification ===")
    cls = _classify_anchors("5f6a", l6a, b6a, r6a)
    # a deliberately redundant anchor (a filter-cap lead to the node it already
    # sits on) must read REDUNDANT; a real OT-plate anchor must read CONSTRAINING.
    l6a_red = copy.deepcopy(l6a)
    l6a_red.setdefault("net_map", {}).setdefault("anchors", {})["C11.a"] = "BP1"
    r6a_red = _check_layout("5f6a", l6a_red, b6a)
    cls_red = _classify_anchors("5f6a", l6a_red, b6a, r6a_red)
    h8_red_ok = cls_red.get("C11.a") == "REDUNDANT"
    h8_con_ok = cls.get("T3.blue") == "CONSTRAINING"
    print(f"  [H8] injected redundant anchor C11.a:=BP1 -> {cls_red.get('C11.a')} "
          f"({'OK' if h8_red_ok else 'FAIL'})")
    print(f"  [H8] OT-plate anchor T3.blue:=BP1 -> {cls.get('T3.blue')} "
          f"({'OK' if h8_con_ok else 'FAIL'})")

    # ---- enumeration backstop: silent mis-placements must SURFACE ----------
    #      A mis-lugged pot ground and a bias resistor dropped on a live rail are
    #      NON-modelled placements: they split no netlist node, so the equivalence
    #      check cannot (and should not) raise a DIFF. They must instead appear in
    #      the enumerated unchecked-terminal report — the fix for the two round-2
    #      HIGHs, where such leads landing on a netlist-carrying net were silent.
    print("=== enumeration surfaces silent mis-placements (pot ground / bias rail) ===")
    # (1) mis-lug the Middle-pot ground (VR5.lug1) off the ground bus onto the B+1
    #     rail (C11.a). No netlist node is split -> no DIFF -> must show as VR5 on 'BP1'.
    l_poterr = copy.deepcopy(l6a)
    for run in l_poterr["runs"]:
        if run.get("from") == "VR5.lug1" and isinstance(run.get("to"), list):
            run["to"] = "C11.a"
            break
    r_poterr = _check_layout("5f6a", l_poterr, b6a)
    pot_surfaced = any("VR5" in s and "BP1" in s for s in r_poterr.scope)
    print(f"  [ENUM] mis-lugged Middle-pot ground -> report shows VR5 on 'BP1': "
          f"{'OK' if pot_surfaced else 'FAIL'}"
          + ("" if r_poterr.ok else "  (+ raised a DIFF)"))
    # (2) move the bias series resistor RB1's input lead from the rectifier onto
    #     the B+1 rail (C11.a). RB1 is unmodelled -> no DIFF -> must show as RB1 on 'BP1'.
    l_biaserr = _reroute(l6a, "C15b.a", "RB1.a", new_from="C11.a")
    r_biaserr = _check_layout("5f6a", l_biaserr, b6a)
    bias_surfaced = any("RB1" in s and "BP1" in s for s in r_biaserr.scope)
    print(f"  [ENUM] bias resistor RB1 dropped on the B+1 rail -> report shows "
          f"RB1 on 'BP1': {'OK' if bias_surfaced else 'FAIL'}"
          + ("" if r_biaserr.ok else "  (+ raised a DIFF)"))

    # ---- H9 false-positive guard: the half-enumeration must not mistake a
    #      NUMBERED detector-diode plate for a triode half. The 6AT6 (5f10) keys
    #      its two diode plates unit 1/2 while the triode plate is unnumbered, so
    #      a naive unit list would anchor the plate to pin 6 and split the node.
    #      A candidate unit must carry every role the netlist instance uses.
    print("=== H9 single-section half-enumeration (no diode-plate false positive) ===")
    l10, b10 = _load_layout("5f10")
    r10 = _check_layout("5f10", l10, b10)
    h9_fp_ok = r10.ok
    print(f"  [H9] 6AT6 diode-plate units not mistaken for a triode half — "
          f"5f10's correct wiring still PASSES: "
          f"{'OK' if h9_fp_ok else 'FAIL ' + str(r10.errors[:2])}")

    # ---- rectifier polarity through the board's own node map. The rule must
    #      bite, and while POLARITY_BLOCKING is set a REVERSED band must fail
    #      the board's verdict. The 5F8-A's bias rectifier reaches the -41 V rail
    #      only through RB1, so this also proves the walk across an unmodelled
    #      resistor. -------------------------------------------------------------
    print(f"=== rectifier polarity ({'blocking' if POLARITY_BLOCKING else 'report-only'};"
          f" the rule itself must bite) ===")
    l8a, b8a = _load_layout("5f8a")
    base8a = _check_layout("5f8a", l8a, b8a)
    pol_results: list = []
    for end, want in (("b", "REVERSED"), ("a", "confirmed")):
        m = copy.deepcopy(l8a)
        for it in m.get("offboard", []):
            if it.get("id") == "D1":
                it["cathode"] = end
        r = _check_layout("5f8a", m, b8a)
        got = next((p for p in r.polarity if p["ref"] == "D1"), None)
        verdict = got["verdict"] if got else "absent"
        pol_results.append(verdict == want)
        print(f"  [POL] 5f8a D1 cathode: {end} -> {verdict} (want {want}): "
              f"{'OK' if verdict == want else 'FAIL'}")
        if got:
            print(f"          -> {(got['why'] + ' ') if got['why'] else ''}[{got['desc']}]")
        if end == "b" and POLARITY_BLOCKING:
            gated = (not r.ok) and any(e.startswith("REVERSED DIODE: D1")
                                       for e in r.errors)
            pol_results.append(gated)
            print(f"  [POL] BLOCKING: the REVERSED diode is a DIFF and fails the "
                  f"board's verdict: {'OK' if gated else 'FAIL'}")
        elif end == "b":
            same = r.ok == base8a.ok and sorted(r.errors) == sorted(base8a.errors)
            pol_results.append(same)
            print(f"  [POL] a REVERSED diode leaves the wiring verdict untouched "
                  f"while the list is report-only: {'OK' if same else 'FAIL'}")

    # ---- rectifier feed: the 5F8-A's bias rectifier is fed from PT.red-blue.
    #      As committed it must read fed; with that one run deleted, UNFED. ----
    base_feed = next((p.get("feed") or {} for p in base8a.polarity
                      if p["ref"] == "D1"), {}).get("verdict")
    pol_results.append(base_feed == "fed")
    print(f"  [FEED] 5f8a D1 as committed -> {base_feed} (want fed): "
          f"{'OK' if base_feed == 'fed' else 'FAIL'}")
    m = copy.deepcopy(l8a)
    m["runs"] = [run for run in m["runs"]
                 if not (run.get("from") == "PT.red-blue" and run.get("to") == "D1.a")]
    r = _check_layout("5f8a", m, b8a)
    got = next((p.get("feed") or {} for p in r.polarity if p["ref"] == "D1"), {})
    pol_results.append(got.get("verdict") == "UNFED")
    print(f"  [FEED] 5f8a D1 with its run from PT.red-blue deleted -> "
          f"{got.get('verdict')} (want UNFED): "
          f"{'OK' if got.get('verdict') == 'UNFED' else 'FAIL'}")
    if got.get("why"):
        print(f"          -> {got['why']}")
    if POLARITY_BLOCKING:
        gated = (not r.ok) and any(e.startswith("UNFED RECTIFIER: D1") for e in r.errors)
        pol_results.append(gated)
        print(f"  [FEED] BLOCKING: the UNFED rectifier is a DIFF and fails the "
              f"board's verdict: {'OK' if gated else 'FAIL'}")

    # ---- electrolytic polarity: the drawn '+' against the DC sign. The list is
    #      blocking on every board, must bite in both directions, and the joint
    #      of a series stack must be decided, not shrugged. ------------------
    print("=== electrolytic polarity (declared leads, blocking) ===")
    can_results: list = []

    def _can(amp, ref, override=None, edit=None):
        lay, bm = _load_layout(amp)
        if edit:
            lay = copy.deepcopy(lay)
            edit(lay)
        r_ = _check_layout(amp, lay, bm, plus_override=override)
        return r_, next((c for c in r_.electrolytics if c["ref"] == ref), None)

    # The exemplar: the 5F4's C15 declares plus: b, read from C-EG's printed '+'.
    # Declared it reads right; its declaration turned reads WRONG; with it
    # removed the can falls back to the position default, '+' on the -40 V node.
    def _plus(value):
        def edit(lay):
            for p in lay.get("parts", []):
                if p.get("ref") == "C15":
                    if value is None:
                        p.pop("plus", None)
                    else:
                        p["plus"] = value
        return edit

    for edit, want, how, label in (
            (None, "right", "declared", "5F4 C15 as committed, plus: b declared"),
            (_plus("a"), "WRONG", "declared", "5F4 C15 with its declaration turned to a"),
            (_plus(None), "WRONG", "by position",
             "5F4 C15 with plus: removed, the position default: '+' on -40 V")):
        _r4, c4 = _can("5f4", "C15", edit=edit)
        ok = bool(c4) and c4["verdict"] == want and c4["how"].startswith(how)
        can_results.append(ok)
        print(f"  [CAN] {label} -> {c4['verdict'] if c4 else 'absent'} "
              f"({c4['how'] if c4 else ''}): {'OK' if ok else 'FAIL'}")
        if want == "WRONG":
            gated = not _r4.ok and any(e.startswith("REVERSED ELECTROLYTIC: C15")
                                      for e in _r4.errors)
            can_results.append(gated)
            print(f"  [CAN] reversed declared/fallback lead blocks: {'OK' if gated else 'FAIL'}")

    for amp, ref, want, label in (
            ("5f4", "C3", "right", "5F4 cathode bypass C3 as drawn"),
            ("ab763", "CKN1", "right", "AB763 cathode bypass CKN1 as declared")):
        r_, c = _can(amp, ref)
        got = c["verdict"] if c else "absent"
        can_results.append(got == want)
        print(f"  [CAN] {label} -> {got} (want {want}): {'OK' if got == want else 'FAIL'}")
        if c:
            print(f"          -> {c['desc'][:150]}")
        flip_want = {"WRONG": "right", "right": "WRONG"}[want]
        if c and c["plus"]:
            _r2, c2 = _can(amp, ref, {ref: "b" if c["plus"] == "a" else "a"})
            got2 = c2["verdict"] if c2 else "absent"
            can_results.append(got2 == flip_want)
            print(f"  [CAN] ... with its '+' turned to the other lead -> {got2} (want "
                  f"{flip_want}): {'OK' if got2 == flip_want else 'FAIL'}")
        if not ELECTROLYTIC_BLOCKING:
            quiet = not any(e.startswith("REVERSED ELECTROLYTIC") for e in r_.errors)
            can_results.append(quiet)
            if not quiet:
                print("  [CAN] a report-only verdict leaked into the errors: FAIL")
    for ref in ("C13", "C14"):
        _r3, c3 = _can("jtm100", ref)
        decided = bool(c3) and c3["verdict"] in ("right", "WRONG") and "series stack" in c3["desc"]
        can_results.append(decided)
        print(f"  [CAN] JTM100 {ref}, half of a series-stacked pair, decided through its "
              f"joint -> {c3['verdict'] if c3 else 'absent'}: {'OK' if decided else 'FAIL'}")

    # Exercise the actual glyph path in BOTH renderers. Capture the emitted
    # '+' coordinates, then compare them with the terminal positions, including
    # reversed endpoint order and every off-board edge. A correct plus_side()
    # alone would not catch a body renderer that ignores its result.
    import render_layouts as drawing
    from unittest.mock import patch
    mark = drawing.plus_mark
    glyph_cases = 0
    for cls in (drawing.Renderer, drawing.SheetRenderer):
        for shape in ("horizontal", "horizontal-reversed", "vertical", "vertical-reversed",
                      "top", "bottom", "left", "right"):
            for positive in ("a", "b"):
                points = []
                def capture(x, y, *args):
                    points.append((x, y))
                    return mark(x, y, *args)
                spec = {"ref": "C1", "plus": positive}
                if shape.startswith("horizontal"):
                    spec.update(a=[0, 1], b=[0, 4])
                elif shape.startswith("vertical"):
                    spec.update(a=[0, 1], b=[1, 1])
                else:
                    spec.update(id="CF", kind="part", edge=shape, at=1)
                if shape.endswith("reversed"):
                    spec["a"], spec["b"] = spec["b"], spec["a"]
                off = "kind" in spec
                layout = {"board": {"rows": 2, "cols": 8},
                          "parts": [] if off else [spec], "offboard": [spec] if off else []}
                renderer = cls(layout, {"C1": {"part": "Electrolytic capacitor", "value": "25uF"}}, "test")
                with patch.object(drawing, "plus_mark", capture):
                    if off:
                        x, y = renderer.off_pos(spec)
                        renderer._part_glyph(spec, x, y, "C1", "25uF")
                        pa = renderer.part_terminal_pos(spec, "a")
                        pb = renderer.part_terminal_pos(spec, "b")
                    else:
                        renderer.part_body(spec)
                        pa, pb = [(renderer.ex(spec[k][1]), renderer.ey(spec[k][0])) for k in ("a", "b")]
                if len(points) == 1:
                    px, py = points[0]
                    da = (px-pa[0])**2 + (py-pa[1])**2
                    db = (px-pb[0])**2 + (py-pb[1])**2
                    correct = da < db if positive == "a" else db < da
                    if off:
                        # Keep the mark clear of the terminal ring as well.
                        correct = correct and min(da, db) > 6.5**2
                else:
                    correct = False
                can_results.append(correct)
                glyph_cases += 1
                if not correct:
                    print(f"  [CAN] glyph {cls.__name__} {shape} plus:{positive}: FAIL ({points})")
    print(f"  [CAN] {glyph_cases} emitted glyph/terminal cases in both styles")

    # Unclaimed boards fail physical polarity too; declaring a source lead is
    # not itself evidence that the electrical check has decided it.
    lay, bm = _load_layout("5e4a")
    lay = copy.deepcopy(lay)
    lay.pop("wiring_claim", None)
    next(p for p in lay["parts"] if p.get("ref") == "C15")["plus"] = "a"
    bad = _check_layout("5e4a", lay, bm)
    can_results.append(any(e.startswith("REVERSED ELECTROLYTIC:") for e in bad.errors))
    for amp, ref in (("aa764", "C5"), ("ab763", "CKTO2")):
        _r, unresolved = _can(amp, ref)
        can_results.append(bool(unresolved) and unresolved["verdict"] == "undecided")
    clean = electrolytic_worklist({"5e3": [], "aa764": [_can("aa764", "C5")[1]]})
    can_results.append(clean["amps"]["5e3"]["counts"]["cans"] == 0
                       and clean["amps"]["aa764"]["counts"]["undecided"] == 1
                       and len(clean["amps"]["aa764"]["not_decided"]) == 1)

    # ---- shorted parts: a two-lead part with both leads on one DRAWN net. -----
    print(f"=== shorted parts (read on the board as drawn; "
          f"{'blocking' if SHORTED_PART_BLOCKING else 'report-only'}) ===")
    sp_results: list = []

    def _cat(bm, ref):
        return category(str((bm.get(ref) or {}).get("part", "")))

    r0 = _check_layout("5f1", l5f1, b5f1)
    sp_results.append(not r0.shorted_parts)
    print(f"  [SHORT] 5f1 as committed -> {len(r0.shorted_parts)} shorted part(s) "
          f"(want 0): {'OK' if not r0.shorted_parts else 'FAIL'}")
    rp = next(p for p in l5f1["parts"] if p.get("ref") and _cat(b5f1, p["ref"]) == "res")
    m = copy.deepcopy(l5f1)
    m["runs"].append({"from": list(rp["a"]), "to": list(rp["b"])})
    r = _check_layout("5f1", m, b5f1)
    hit = [s for s in r.shorted_parts if s["ref"] == rp["ref"]]
    sp_results.append(bool(hit))
    print(f"  [SHORT] 5f1: a run planted between {rp['ref']}'s two eyelets {rp['a']} "
          f"and {rp['b']} -> {'CAUGHT' if hit else 'MISSED'}")
    if hit:
        print(f"          -> {hit[0]['ref']}: {hit[0]['cause']}, net {hit[0]['net'][:5]}")
    if SHORTED_PART_BLOCKING:
        gated = (not r.ok) and any(e.startswith(f"SHORTED PART: {rp['ref']}")
                                   for e in r.errors)
        sp_results.append(gated)
        print(f"  [SHORT] BLOCKING: the planted short is a DIFF and fails the "
              f"board's verdict: {'OK' if gated else 'FAIL'}")
    else:
        quiet = not any(e.startswith("SHORTED PART") for e in r.errors)
        sp_results.append(quiet)
        print(f"  [SHORT] the planted short stays out of the DIFF lines while "
              f"report-only: {'OK' if quiet else 'FAIL'}")
    stub, samp, slay, sbom = None, None, None, None
    for amp in ("5f1", "5f4", "jtm45", "aa1164", "5f6a"):
        slay, sbom = _load_layout(amp)
        stub = next((it for it in slay.get("offboard", []) or []
                     if it.get("kind") == "part" and it.get("ref") and it.get("id")
                     and _cat(sbom, it["ref"]) == "res"), None)
        if stub:
            samp = amp
            break
    if stub:
        m = copy.deepcopy(slay)
        m["runs"].append({"from": f"{stub['id']}.a", "to": f"{stub['id']}.b"})
        r = _check_layout(samp, m, sbom)
        hit = any(s["ref"] == stub["ref"] for s in r.shorted_parts)
        sp_results.append(hit)
        print(f"  [SHORT] {samp}: a run planted between off-board stub {stub['id']}'s "
              f"terminals a and b -> {'CAUGHT' if hit else 'MISSED'}")
    else:
        sp_results.append(False)
        print("  [SHORT] no off-board resistor stub on the baseline boards: FAIL")
    # A transformer: the speaker return moved onto the hot secondary lead's jack
    # contact shorts the winding; the grounded leads of the power transformer on
    # the same board (heater return, HT centre tap) must stay quiet.
    slay, sbom = _load_layout("6g3")
    r0 = _check_layout("6g3", slay, sbom)
    m = copy.deepcopy(slay)
    m["runs"].append({"from": "T2.red", "to": "T2.green"})
    r = _check_layout("6g3", m, sbom)
    hit = any(s["ref"] == "T2" for s in r.shorted_parts) and not r.ok
    sp_results += [hit, not r0.shorted_parts]
    print(f"  [SHORT] 6g3: two output-transformer leads joined -> "
          f"{'CAUGHT' if hit else 'MISSED'}; its grounded leads are not read as "
          f"shorted: {'OK' if not r0.shorted_parts else 'FAIL'}")
    bridged = None
    for amp in _layout_amp_ids():
        lay, bm = _load_layout(amp)
        refs = [ref for ref in ((lay.get("net_map") or {}).get("series_bridge") or {})
                if any(p.get("ref") == ref for p in lay.get("parts", []) or [])]
        if refs:
            bridged = (amp, refs, _check_layout(amp, lay, bm))
            break
    if bridged:
        amp, refs, r = bridged
        leaked = [s["ref"] for s in r.shorted_parts if s["ref"] in refs]
        sp_results.append(not leaked)
        print(f"  [SHORT] {amp}'s series_bridge stopper(s) {', '.join(refs)}, which the "
              f"contracted graph joins on purpose, are not read as shorted: "
              f"{'OK' if not leaked else 'FAIL ' + str(leaked)}")

    unit_checks = [h2_ok, h2b_ok, h3_ok, h3b_ok, h3c_ok, h3d_ok, h4_ok,
                   h8_red_ok, h8_con_ok, pp_base_ok, pp_break_caught,
                   pot_surfaced, bias_surfaced, h9_fp_ok]
    unit_ok = all(unit_checks)
    pol_ok = all(pol_results)
    can_ok = all(can_results)
    sp_ok = all(sp_results)
    all_ok = ok_mut and unit_ok and pol_ok and can_ok and sp_ok
    n_cases = (n_mut + len(unit_checks) + len(pol_results) + len(can_results)
               + len(sp_results))
    print(f"\nselftest: {passed}/{n_mut} planted-fault mutations caught; "
          f"resolver/island/anchor unit checks {'all OK' if unit_ok else 'FAILED'}; "
          f"rectifier polarity and feed {sum(pol_results)}/{len(pol_results)}; "
          f"electrolytic polarity {sum(can_results)}/{len(can_results)}; "
          f"shorted parts {sum(sp_results)}/{len(sp_results)} "
          f"({n_cases} cases)"
          + ("" if all_ok else "  !! GATE IS LEAKY"))
    return 0 if all_ok else 1


# ============================================================================
# entry
# ============================================================================
# Findings that fail the run on EVERY board, claimed or not. A wiring claim is
# about DC equivalence; a reversed band, an unfed rectifier and a shorted part
# are physical faults a builder would copy whatever the board claims. Each is in
# res.errors only while its corresponding blocking switch is set.
BLOCKING_PREFIXES = ("REVERSED DIODE:", "UNFED RECTIFIER:", "SHORTED PART:",
                     "REVERSED ELECTROLYTIC:")


def main(argv: list[str]) -> int:
    if argv and argv[0] == "--analyze":
        return analyze(argv[1])
    if argv and argv[0] == "--selftest":
        return selftest()
    if argv and argv[0] == "--export":
        return export_electrolytics()
    only = None
    if argv and argv[0] == "--amp":
        only = argv[1]
    amp_dirs = sorted(d for d in (ROOT / "amps").iterdir()
                      if d.is_dir() and d.name != "_template"
                      and (d / "layout.yaml").exists()
                      and (d / "netlist.cir").exists())
    hard_fail = 0
    report_only_fail = 0
    checked = 0
    polarity: list = []
    electro: dict = {}
    shorted: list = []
    physical: list = []
    for d in amp_dirs:
        if only and d.name != only:
            continue
        res = check_amp(d.name, verbose=True)
        polarity.extend((d.name, p) for p in res.polarity)
        electro[d.name] = res.electrolytics
        shorted.extend((d.name, s) for s in res.shorted_parts)
        if any(e.startswith(BLOCKING_PREFIXES) for e in res.errors):
            physical.append(d.name)
        checked += 1
        if not res.ok:
            if res.claim:
                hard_fail += 1
            else:
                report_only_fail += 1
    print(f"\n{'=' * 70}")
    print(f"checked {checked} amp(s): {hard_fail} claiming wiring_claim:verified FAILED "
          f"(blocking), {report_only_fail} report-only with diffs")
    if hard_fail:
        print("BLOCKING: an amp claims its wiring is verified but it is not "
              "electrically equivalent to the netlist.")
    if physical:
        print(f"BLOCKING: {', '.join(physical)} draw(s) a reversed rectifier or electrolytic, "
              f"an unfed rectifier, or a shorted part; these fail the run on every board, claimed or not.")
    _print_polarity_summary(polarity)
    _print_electrolytic_summary(electro)
    print(f"\nshorted two-lead parts on the boards, read as drawn: {len(shorted)} "
          + ("(BLOCKING: SHORTED_PART_BLOCKING is set)" if SHORTED_PART_BLOCKING
             else "(report-only: SHORTED_PART_BLOCKING is off)"))
    for amp, s in shorted:
        print(f"  SHORTED {amp} {s['ref']}: {s['cause']}")
    # The worklist is committed, so a full run that disagrees with it fails:
    # a stale worklist misstates the size of the job it exists to measure.
    stale = [] if only else check_electrolytic_worklist(electro)
    for line in stale:
        print(f"FAIL {line}" if not line.startswith("    ") else line)
    return 1 if (hard_fail or stale or physical) else 0


def _print_polarity_summary(polarity: list):
    """Every REVERSED board diode with its amp, ref and both nodes' volts, and
    the count of those the model did not decide: nothing here is silent."""
    rev = [(a, p) for a, p in polarity if p["verdict"] == "REVERSED"]
    unc = [(a, p) for a, p in polarity if p["verdict"] == "unchecked"]
    n_conf = sum(1 for _a, p in polarity if p["verdict"] == "confirmed")
    print(f"\nrectifier polarity on the boards: {len(polarity)} diode(s); {n_conf} "
          f"confirmed by the DC model, {len(rev)} REVERSED, {len(unc)} not checked")
    print("  " + ("BLOCKING (POLARITY_BLOCKING is set)" if POLARITY_BLOCKING else
                  "REPORT-ONLY: blocks nothing until the REVERSED list below is "
                  "empty; then set POLARITY_BLOCKING in verify_layout_nets.py"))
    for a, p in rev:
        print(f"  REVERSED {a} {p['ref']} (cathode: {p['cathode']}): {p['why']} "
              f"[{p['desc']}]")
    reasons: dict = {}
    for a, p in unc:
        reasons.setdefault(p["why"], []).append(f"{a} {p['ref']}")
    for why, items in sorted(reasons.items()):
        print(f"  polarity not checked ({why}): {len(items)} — {', '.join(items)}")
    fs = [(a, p["feed"]) for a, p in polarity if p.get("feed")]
    unfed = [(a, f) for a, f in fs if f["verdict"] == "UNFED"]
    n_fed = sum(1 for _a, f in fs if f["verdict"] == "fed")
    n_cov = sum(1 for _a, f in fs if f["verdict"] == "covered")
    n_unc = sum(1 for _a, f in fs if f["verdict"] == "unchecked")
    print(f"rectifier feed on the boards: {n_fed + len(unfed)} rectifier(s) the "
          f"model gives a role; {n_fed} fed, {len(unfed)} UNFED; {n_cov} more walked "
          f"as part of a stack or bridge, {n_unc} not checked "
          f"({'blocking' if POLARITY_BLOCKING else 'report-only'}, as above)")
    for a, f in unfed:
        print(f"  UNFED {a} {f['ref']} ({f['role']} rectifier): {f['why']}")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
