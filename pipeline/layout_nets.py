#!/usr/bin/env python3
"""The board's drawn nets, named and scoped for the page's net highlight.

Board-views PR 9 lets a reader tap a lead or an eyelet and see every run on
that net. A highlight is a claim, so this module decides three things, once,
for both drawing styles (they share their wiring geometry exactly):

  * WHICH NETS EXIST. A net is a set of terminals the drawing joins: a fresh
    `verify_layout_nets.LayoutGraph` over the board AS DRAWN, before any
    `net_map` contraction. A `series_bridge` grid stopper or a pair of
    co-anchored transformer leads makes two drawn nets ONE netlist node; they
    stay two nets here, because lighting both would show copper the board does
    not join. Heater wiring joins the graph only where the heater layer is
    established (`Renderer.heater_fully_declared`, the drawing's
    check_heaters DECLARED state), and a twisted pair never does: it is two
    conductors drawn as one run, and the graph cannot name its legs.

  * WHAT EACH NET IS CALLED. The id is stable across regenerations and never
    positional: the netlist node name where the DC equivalence gate ties the
    net to one node and no other drawn net shares that node; `<node>~<lowest
    terminal>` where several drawn nets share a node (the ground bus keeps the
    bare `0`); `~<lowest terminal>` where the gate ties it to no node. The
    lowest terminal is the first part terminal in sorted order (`R5.a`,
    `V1.pin6`); bare eyelet coordinates are used only for a net with no part
    terminal at all.

  * WHETHER IT IS PROVED. `dc`: the amp claims `wiring_claim: verified`, the
    gate passes, and the net holds at least one terminal whose node the gate
    checks (the ground bus, an anchored tube pin, a lead of a modelled
    two-lead part). A net that reaches a node only through a `net_map`
    declaration is not proved. `heater`: an established heater layer's own
    net (check_heaters proves it, not the DC gate), on a board that claims
    its wiring and draws no twisted pairs, so the highlight is the whole leg.
    Anything else is not proved, and says why.

The result feeds the SVGs' `data-net` / `data-terms` attributes and the
committed sidecar `amps/<id>/layout-nets.json`. The scope rules are written
up in docs/layout-schema.md, "Net ids and the net highlight".
"""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SIDECAR = "layout-nets.json"
SCHEMA = 1

_CACHE: dict = {}


def _clean(obj):
    """A deep copy without the renderer's private `_`-prefixed keys (a
    Renderer writes `_pins` and friends into the layout it is given)."""
    if isinstance(obj, dict):
        return {k: _clean(v) for k, v in obj.items()
                if not (isinstance(k, str) and k.startswith("_"))}
    if isinstance(obj, list):
        return [_clean(v) for v in obj]
    return copy.deepcopy(obj)


def _is_eyelet(m: str) -> bool:
    return m.startswith("@")


def _lowest(members) -> str:
    terms = sorted(m for m in members if not _is_eyelet(m) and m != "GND")
    if terms:
        return terms[0]
    return sorted(members)[0]


def _bare_tube(R, ep) -> bool:
    """A run end that names a socket but no pin (`V1`): not a terminal."""
    if not isinstance(ep, str) or "." in ep:
        return False
    it = R.off_by_id.get(ep)
    return bool(it) and it.get("kind") == "tube"


def board_nets(amp_id: str, layout: dict, bom: dict) -> dict:
    """The net table for one board. Cached per (amp, layout content), since a
    CI run renders each board several times (both styles, the lint, the OG
    card)."""
    lay = _clean(layout)
    key = (amp_id, hashlib.sha256(json.dumps(
        [lay, bom], sort_keys=True, default=str).encode()).hexdigest())
    if key in _CACHE:
        return _CACHE[key]
    import verify_layout_nets as V                 # imports render_layouts
    from render_layouts import is_heater_run

    R = V.Renderer(copy.deepcopy(lay), bom, amp_id)
    established = bool(R.heater_fully_declared)
    pairs = [i for i, s in enumerate(R.runs)
             if is_heater_run(s) and R.heater_run_is_pair(s)]
    kept: dict = {}            # layout run index -> spec, for runs that carry a net
    heater_runs: set = set()
    for i, spec in enumerate(R.runs):
        if is_heater_run(spec):
            if (not established or i in pairs
                    or _bare_tube(R, spec.get("from")) or _bare_tube(R, spec.get("to"))):
                continue
            heater_runs.add(i)
        kept[i] = spec
    R.runs = list(kept.values())
    LG = V.LayoutGraph(R)
    uf = LG.uf
    phys = {root: set(mem) for root, mem in LG.nets().items()}
    # The same board with every heater run in, to tell a reader when a net's
    # highlight leaves out heater wiring that the drawing joins to it.
    full = V.LayoutGraph(V.Renderer(copy.deepcopy(lay), bom, amp_id))
    full_nets = full.nets()

    # -- the DC gate's view: node per drawn net, and what it checks ----------
    claim = str(lay.get("wiring_claim", "")).lower() == "verified"
    has_netlist = (ROOT / "amps" / amp_id / "netlist.cir").exists()
    node_of: dict = {}
    checked: set = set()
    gate_ok = False
    if has_netlist:
        res = V._check_layout(amp_id, copy.deepcopy(lay), bom)
        gate_ok = bool(res.ok)
        checked = set(res.checked_terms)
        for root, mem in phys.items():
            n = res.node_of_root.get(res.gate_uf.find(sorted(mem)[0]))
            if n is not None:
                node_of[root] = str(n)
    proving = claim and gate_ok

    # -- runs per drawn net (heater-only nets, and the run counts) -----------
    runs_of: dict = {}
    run_net_root: dict = {}
    for i, spec in kept.items():
        t = LG.term(spec.get("from"), f"run[{i}].from")
        if t is None:
            continue
        r = uf.find(t)
        run_net_root[i] = r
        runs_of.setdefault(r, []).append(i)

    # -- ids --------------------------------------------------------------
    per_node: dict = {}
    for root, n in node_of.items():
        per_node.setdefault(n, []).append(root)
    ids: dict = {}
    for root, mem in phys.items():
        n = node_of.get(root)
        if n is None:
            ids[root] = "~" + _lowest(mem)
        elif len(per_node[n]) == 1 or V.GND in mem:
            ids[root] = n
        else:
            ids[root] = f"{n}~{_lowest(mem)}"
    assert len(set(ids.values())) == len(ids), f"{amp_id}: net ids collide"
    for n in per_node:
        assert "~" not in n, f"{amp_id}: node name {n!r} carries '~'"

    # -- proof ------------------------------------------------------------
    nets: dict = {}
    for root, mem in phys.items():
        n = node_of.get(root)
        rs = runs_of.get(root, [])
        heater_only = bool(rs) and all(i in heater_runs for i in rs)
        if n is not None and proving and (mem & checked):
            proof, why = "dc", None
        elif n is None and heater_only and established and not pairs and claim:
            proof, why = "heater", None
        elif heater_only and pairs:
            proof, why = None, "heater-pairs"
        elif not claim:
            proof, why = None, "unclaimed"
        elif not gate_ok:
            proof, why = None, "gate-failing"
        elif n is not None:
            proof, why = None, "declared-only"
        else:
            proof, why = None, "outside-dc"
        nets[ids[root]] = {
            "node": n,
            # How many drawn nets the netlist treats as this one node. The page
            # shows a node's figures only where this is 1: a chart value was
            # read at one point, and several drawn nets do not say which.
            "drawn_nets_for_node": len(per_node[n]) if n is not None else None,
            "proof": proof,
            "why": why,
            "heater": heater_only,
            # Heater wiring the drawing joins to this net but the net leaves
            # out (an unestablished layer, or a twisted pair).
            "omits_heater_wiring": bool(set(full_nets[full.uf.find(sorted(mem)[0])]) - mem),
        }

    # -- where each net is drawn: runs, the bus, grid eyelets, terminals ------
    runs = {i: ids[r] for i, r in run_net_root.items()}
    bus = None
    gnd_root = uf.find(V.GND) if V.GND in uf.parent else None
    if gnd_root is not None and gnd_root in ids:
        bus = ids[gnd_root]
    eyelets: dict = {}
    terms: dict = {}
    for root, mem in phys.items():
        for m in mem:
            if _is_eyelet(m):
                r_, c_ = (float(v) for v in m[1:].split(","))
                if r_.is_integer() and c_.is_integer():
                    eyelets[f"{int(r_)}-{int(c_)}"] = ids[root]
            elif m != V.GND:
                owner, _, term = m.partition(".")
                terms.setdefault(owner, []).append((term or "body", m, ids[root]))
    for owner in terms:
        terms[owner].sort()

    n_dc = sum(1 for v in nets.values() if v["proof"] == "dc")
    n_ht = sum(1 for v in nets.values() if v["proof"] == "heater")
    out = {
        "amp": amp_id,
        "claim": claim,
        "gate_ok": gate_ok,
        "heaters_established": established,
        "heater_pairs": len(pairs),
        "nets": nets,
        "runs": runs,
        "bus": bus,
        "eyelets": eyelets,
        "terms": terms,
        "coverage": {
            "nets": len(nets),
            "proved_dc": n_dc,
            "proved_heater": n_ht,
            "not_proved": len(nets) - n_dc - n_ht,
            "runs": len(lay.get("runs") or []),
            "runs_with_net": len(runs),
            "runs_proved": sum(1 for i, nid in runs.items() if nets[nid]["proof"]),
        },
    }
    _CACHE[key] = out
    return out


def sidecar_text(table: dict) -> str:
    """The committed sidecar: what each net is, never where it is drawn. Run
    indices are positional and stay out of it (docs/layout-schema.md)."""
    body = {
        "schema": SCHEMA,
        "generated_by": "pipeline/render_layouts.py (pipeline/layout_nets.py)",
        "amp": table["amp"],
        "wiring_claim_verified": table["claim"],
        "dc_gate_passes": table["gate_ok"],
        "heaters_established": table["heaters_established"],
        "heater_pairs": table["heater_pairs"],
        "coverage": table["coverage"],
        "nets": {k: table["nets"][k] for k in sorted(table["nets"])},
    }
    return json.dumps(body, indent=1, sort_keys=False, ensure_ascii=False) + "\n"
