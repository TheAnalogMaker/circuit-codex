#!/usr/bin/env python3
"""Render the per-amp social cards: site/public/og/<id>.png, 1200x630.

A link to an amp page posted on a forum or in a chat is unrolled into a preview
card, and until now every one of them showed the same generic brand image. This
generates one card per circuit instead: the house brand card (dark ground, amber
wordmark) carrying the circuit designation, the descriptive style name, the era,
the power and tube complement, the verification chip — and, across the bottom
third, a full-bleed crop of that amp's own era layout-sheet drawing.

The visual is not decoration: it is a real region of amps/<id>/layout-sheet.svg,
inlined (same SVG namespace, no rasterised intermediate) and clipped to the band,
so a card can never show a board the corpus does not draw. That also means a card
goes stale the moment its layout does, which is what --check gates.

    python3 pipeline/render_og.py            # write every card
    python3 pipeline/render_og.py 5f1 5e3    # write named cards
    python3 pipeline/render_og.py --check    # CI gate: no card is stale

Rendering needs rsvg-convert (`brew install librsvg`; apt in CI). --check needs
neither rsvg nor fonts: it recomputes each card's SVG and compares digests
against pipeline/og_manifest.json, written whenever the PNGs are.


================================ THE CROP ==================================
Deterministic, and the same rule for every board in the corpus.

  height    The window is framed to the drawing's under-chassis view: from just
            below the row of pots and jacks along the board's top edge, down
            past the tube sockets to the bottom of their captions. Framing to
            the content rather than to a fixed zoom is what makes an 18-column
            Champ board and a 50-column Super Lead board read at the same
            weight on their cards (they land within 0.68–0.71 card px per
            viewBox unit; the four boards narrower than the frame are simply
            shown whole, larger).

  legibility  The zoom never falls below LAYOUT_MIN_SCALE = 0.62 card px per
            viewBox unit — the floor site/src/lib/corpus.js uses for a board
            drawing, under which the 11.5-unit part labels fall below 7 px and
            the drawing reads as a grey smear. No card shows type the site
            itself would call illegible. The frame also stays inside the
            drawing: never the sheet title above the board, never the
            attribution and legend below it.

  position  Horizontally the window lands on the busiest stretch of board — the
            placement enclosing the most part bodies, ties broken toward the
            board's centre. That is what makes a Bassman card look like a
            Bassman: the crop finds the filter and tone-stack cluster rather
            than an arbitrary run of bare eyelets.
============================================================================
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

from render_layouts import SheetRenderer, esc, fmt, load_bom

ROOT = Path(__file__).resolve().parent.parent
AMPS = ROOT / "amps"
OUT_DIR = ROOT / "site" / "public" / "og"
MANIFEST = Path(__file__).resolve().parent / "og_manifest.json"
# Same worklist site/src/lib/verification.js reads: verified circuits whose
# facts no longer match the maintainer's stamp, or that were never stamped.
FRESHNESS = ROOT / "reference" / "verification-freshness.yaml"

# ---- card geometry ---------------------------------------------------------
CARD_W, CARD_H = 1200, 630
BAND_Y = 356                       # top of the layout-sheet band
BAND_H = CARD_H - BAND_Y           # 274 — the bottom ~43% of the card
PAD_L, PAD_R = 78, 1122            # type margins

# The site's own legibility floor for a board drawing, in card px per viewBox
# unit. Keep in step with LAYOUT_MIN_SCALE in site/src/lib/corpus.js.
MIN_SCALE = 0.62
CROP_INSET = 52.0                  # a part this close to the edge is not "inside"

# ---- house palette (site/src/layouts/Base.astro :root) ---------------------
GROUND = "#171310"
INK, MUTED, FAINT = "#eee2c8", "#a3927b", "#7a6a54"
AMBER, AMBER_DIM, LINE = "#e89b3f", "#b97c33", "#3a3025"
OK = "#8fae7e"
DISP = "'Avenir Next Condensed','Arial Narrow','Helvetica Neue',Arial,sans-serif"
ADV_DISP = 0.53                    # mean advance per em of the condensed face


def adv(s: str, size: float, spacing: float = 0.0) -> float:
    """Estimated advance width of a condensed-face run, letter-spacing included."""
    return len(s) * (size * ADV_DISP + spacing)


def txt(x, y, s, fill, size, *, weight=600, spacing=0.0, anchor="start",
        opacity=None) -> str:
    ls = f' letter-spacing="{fmt(spacing)}"' if spacing else ""
    op = f' opacity="{fmt(opacity)}"' if opacity is not None else ""
    return (f'<text x="{fmt(x)}" y="{fmt(y)}" fill="{fill}" font-size="{fmt(size)}" '
            f'font-family="{DISP}" font-weight="{weight}" text-anchor="{anchor}"'
            f'{ls}{op}>{esc(s)}</text>')


# ---- corpus reading --------------------------------------------------------
def amp_ids() -> list[str]:
    """Every published amp gets a card. A layout-backed entry carries a crop of
    its own board drawing; a data-core entry (no layout.yaml) gets the same
    header with a human-readable circuit summary in the board band — never the
    raw netlist — so a shared link still previews as the amp page it is, not as
    the generic brand image."""
    return sorted(d.name for d in AMPS.iterdir()
                  if d.is_dir() and not d.name.startswith("_")
                  and (d / "meta.yaml").exists())


def pending_verified_ids() -> set[str]:
    """Ids listed in reference/verification-freshness.yaml. Presence alone is
    the contract (mirrors reviewPending() in site/src/lib/verification.js)."""
    if not FRESHNESS.exists():
        return set()
    data = yaml.safe_load(FRESHNESS.read_text()) or {}
    return set((data.get("amps") or {}).keys())


def verification_chip(meta: dict, amp_id: str, pending: set[str]) -> tuple[str, str, str]:
    """(label, fill, stroke) for the card's verification chip.

    A circuit whose facts have moved since the maintainer's stamp — or that was
    never stamped — must not show an unqualified '✓ VERIFIED' on a social
    preview. The site cards say 'verified · re-review pending'; the OG chip
    uses the same wording, without the check mark that would read as a clean
    pass in a 40-pixel badge.
    """
    v = meta.get("verification") or {}
    if v.get("status") != "verified":
        return "DRAFT", MUTED, LINE
    if amp_id in pending:
        return "VERIFIED · RE-REVIEW PENDING", MUTED, LINE
    date = v.get("date")
    label = f"✓  VERIFIED  {date}" if date else "✓  VERIFIED"
    return label, OK, OK


def _notes_lede(amp_dir: Path) -> str | None:
    """Opening prose paragraph of notes.md, markdown decoration stripped."""
    path = amp_dir / "notes.md"
    if not path.exists():
        return None
    blocks = re.split(r"\n\s*\n", path.read_text().strip())
    for block in blocks:
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if not lines:
            continue
        # Skip the H1 title and any later headings.
        if all(ln.startswith("#") for ln in lines):
            continue
        text = " ".join(ln.lstrip("#").strip() for ln in lines)
        text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
        text = re.sub(r"\*([^*]+)\*", r"\1", text)
        text = re.sub(r"`([^`]+)`", r"\1", text)
        text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
        text = re.sub(r"\s+", " ", text).strip()
        if text:
            return text
    return None


def _wrap_words(text: str, width: int) -> list[str]:
    """Greedy word wrap to at most `width` characters per line."""
    words = text.split()
    if not words:
        return []
    lines: list[str] = []
    cur = words[0]
    for w in words[1:]:
        if len(cur) + 1 + len(w) <= width:
            cur = f"{cur} {w}"
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def layoutless_band_lines(amp_dir: Path, meta: dict) -> list[str]:
    """Human-readable lines for a card with no board drawing.

    Prefer the circuit's own notes lede; fall back to a compact metadata
    summary. Never paste the SPICE netlist into a social preview.
    """
    name = str(meta.get("name_style") or "")
    era = meta.get("era") or {}
    yrs = ""
    if era.get("start"):
        yrs = f"{era['start']}–{era.get('end', era['start'])}"
    watts = meta.get("wattage")
    head = " · ".join(p for p in (name, yrs, f"{watts} W" if watts is not None else "") if p)

    topo = meta.get("topology") or {}
    bits: list[str] = []
    if topo.get("bias"):
        bits.append(BIAS.get(topo["bias"], f"{topo['bias']} bias"))
    out = topo.get("output_stage")
    if out == "parallel-single-ended":
        bits.append("Parallel single-ended")
    elif out and out != "single-ended":
        bits.append(str(out).replace("-", " ").title())
    ts = topo.get("tone_stack")
    if ts:
        bits.append(TONE.get(ts, f"{ts} tone control"))
    if (topo.get("rectifier") or {}).get("kind"):
        kind = topo["rectifier"]["kind"]
        bits.append(RECT.get(kind, f"{kind} rectifier"))
    tubes = tube_line(meta)
    status = "Draft" if (meta.get("verification") or {}).get("status") != "verified" \
        else "Verified"
    meta_lines = [head]
    if tubes:
        meta_lines.append(tubes)
    if bits:
        meta_lines.append(" · ".join(bits))
    meta_lines.append(f"{status} circuit · redrawn schematic, simulated operating point")

    lede = _notes_lede(amp_dir)
    if not lede:
        return meta_lines
    # Keep the headline facts, then the story's opening — truncate so the band
    # stays a preview, not a wall of type.
    wrapped = _wrap_words(lede, 78)
    return meta_lines[:3] + [""] + wrapped[:6]


# A qualified id — `<designation>-<model>`, e.g. `ab763-twin` — marks a designation
# the factory reused across two amplifiers (AB763 heads both the Deluxe Reverb and
# the Twin Reverb drawing). See docs/schema.md and QUALIFIED_ID in corpus.js.
QUALIFIED_ID = re.compile(r"^([a-z0-9]+)-([a-z0-9]+)$")


def model_qualifier(slug: str, name_style: str) -> str:
    """The qualifier text, taken from the circuit's own name_style starting at the
    word the slug matches — never typed twice. Mirrors modelQualifier() in
    site/src/lib/corpus.js."""
    words = [w for w in str(name_style or "").split() if w]
    for i, w in enumerate(words):
        if re.sub(r"[^A-Za-z0-9].*$", "", w).lower() == slug:
            return " ".join(words[i:])
    return slug[:1].upper() + slug[1:]


def display_id_parts(amp_id: str, name_style: str = "") -> tuple[str, str | None]:
    """(designation, qualifier) for a circuit id. The designation is printed as the
    drawings print it — Fender hyphenates the revision suffix (5F6-A, 5F2-A,
    6G6-B). A qualified id carries a second element; an unqualified one does not.
    Mirrors displayId() in site/src/lib/corpus.js, which renders the pair as
    "AB763 (Twin Reverb-style)" — the card sets the same two parts as type."""
    m = QUALIFIED_ID.match(amp_id)
    desig = re.sub(r"^(\d[A-Z]\d+)([AB])$", r"\1-\2",
                   (m.group(1) if m else amp_id).upper())
    if not m:
        return desig, None
    return desig, model_qualifier(m.group(2), name_style)


def display_id(amp_id: str, name_style: str = "") -> str:
    """The full label, parenthetical and all — the string corpus.js's displayId()
    returns for the same circuit."""
    desig, qual = display_id_parts(amp_id, name_style)
    return desig if qual is None else f"{desig} ({qual})"


# Display names for the topology values, verbatim from TOPOLOGY_DIMENSIONS in
# site/src/lib/corpus.js — a card and the amp page's own metadata panel must call
# a circuit's parts by the same names.
BIAS = {"fixed": "Fixed bias", "cathode": "Cathode bias"}
RECT = {"tube": "Tube rectifier", "solid-state": "Solid-state rectifier"}
TONE = {"cathode-follower-fmv": "Cathode-follower FMV stack",
        "cathode-follower-tb": "Cathode-follower treble/bass",
        "tb": "Treble/bass stack",
        "single-knob": "Single tone control",
        "none": "No tone stack"}


def spec_bits(m: dict) -> list[str]:
    """The spec strip, most load-bearing first — the tail is what gets dropped
    when a long circuit's strip will not fit the card."""
    topo = m.get("topology") or {}
    ts = topo.get("tone_stack")
    bits = [f"{m['wattage']} W"]
    if topo.get("bias"):
        bits.append(BIAS.get(topo["bias"], f"{topo['bias']} bias"))
    if (topo.get("rectifier") or {}).get("kind"):
        kind = topo["rectifier"]["kind"]
        bits.append(RECT.get(kind, f"{kind} rectifier"))
    if ts:
        # An unmapped control (the AC15's top cut is not an FMV-style stack) is
        # named for what it is, never promoted to "tone stack".
        bits.append(TONE.get(ts, f"{ts} tone control"))
    return [b.upper() for b in bits]


def tube_line(m: dict) -> str:
    """The tube complement as a count, in order of first appearance: a Super Lead
    reads 'ECC83 ×3 · EL34 ×4', not the same bottle printed seven times."""
    counts: dict[str, int] = {}
    for t in (m.get("tubes") or []):
        t = str(t)
        counts[t] = counts.get(t, 0) + 1
    return " · ".join(t if n == 1 else f"{t} ×{n}" for t, n in counts.items())


# ---- the crop --------------------------------------------------------------
def crop_window(rend: SheetRenderer) -> tuple[float, float, float, float]:
    """(x0, y0, w, h) in layout-sheet viewBox units — see THE CROP above.

    `rend` must have rendered: the frame is measured from the boxes the renderer
    registered for every glyph and every placed label, so the crop knows where
    the drawing's ink actually ends rather than assuming a fixed offset (socket
    captions are placed, and stagger to clear each other)."""
    W, H = float(rend.width), float(rend.height)
    bx, by, bw, bh = (float(rend.board_x), float(rend.board_y),
                      float(rend.board_w), float(rend.board_h))

    # Vertical content band: below the sheet title, above the footer stack.
    attrib_row = len(rend._footer_stack()) - 1
    top_limit = max(14.0, by - 96.0)
    bot_limit = min(H - 14.0, rend._footer_y(attrib_row) - 24.0 * rend.cs)
    avail_h = max(60.0, bot_limit - top_limit)

    # The band the card wants to show: from just under the row of pots and jacks
    # along the board's top edge down through the tube sockets below it and their
    # captions. That is the whole of the under-chassis view, and framing to it —
    # rather than to a fixed zoom — is what makes an 18-column Champ board and a
    # 50-column Super Lead board read at the same weight on their cards.
    tops = [rend.off_pos(it)[1] for it in rend.offboard if it.get("edge") == "top"]
    socks = [rend.off_pos(it)[1] for it in rend.offboard
             if it.get("edge", "bottom") == "bottom"]
    # Top edge: just clear of the pot and jack glyphs, so the frame opens on
    # their leads running down into the board rather than on half a pot body.
    ctop = (min(tops) + 38.0) if tops else (by - 24.0)
    if socks:
        # Bottom edge: under the socket captions, which the label placer staggers
        # to clear each other — so the depth is measured, not assumed. Bounded,
        # so one long harness label cannot drag the whole frame down.
        sy = max(socks)
        low = [d["box"][3] for d in rend.labels
               if sy - 40.0 < (d["box"][1] + d["box"][3]) / 2 < sy + 96.0]
        cbot = min((max(low) if low else sy + 54.0) + 10.0, sy + 84.0)
    else:
        cbot = by + bh + 24.0
    ctop, cbot = max(ctop, top_limit), min(cbot, bot_limit)
    # A bound must not slice type. The sy+84 cap above exists so one long
    # harness label cannot drag the frame down — but a bottom-edge POT's
    # staggered name+value pair can extend past it (b15n's "Hum balance /
    # 100 Ω-L" shipped with the value cut in half at the card edge). If the
    # computed bottom passes through any caption box, extend it just past
    # that caption instead of through it.
    for _ in range(4):
        hit = [d["box"][3] for d in rend.labels
               if d["box"][1] - 3.0 < cbot < d["box"][3] + 3.0]
        if not hit:
            break
        cbot = min(max(hit) + 8.0, bot_limit)
        if cbot >= bot_limit:
            break

    aspect = CARD_W / BAND_H
    crop_w = min((cbot - ctop) * aspect, W - 24.0, CARD_W / MIN_SCALE)
    crop_h = crop_w / aspect
    crop_h = min(crop_h, avail_h)
    crop_w = crop_h * aspect

    # Horizontal: the placement enclosing the most part bodies; ties to centre.
    xs: list[float] = []
    for p in rend.parts:
        a, b = p.get("a"), p.get("b")
        if not (a and b):
            continue
        xs.append((rend.ex(a[1]) + rend.ex(b[1])) / 2.0)
    board_cx = bx + bw / 2.0
    lo, hi = 0.0, max(0.0, W - crop_w)
    best = (-1, 0.0, lo)
    x = lo
    while x <= hi + 1e-9:
        inner0, inner1 = x + CROP_INSET, x + crop_w - CROP_INSET
        n = sum(1 for v in xs if inner0 <= v <= inner1)
        off = abs((x + crop_w / 2.0) - board_cx)
        if n > best[0] or (n == best[0] and off < best[1]):
            best = (n, off, x)
        x += 2.0
    x0 = best[2]

    # Vertical: the whole content band when the window is tall enough for it
    # (any surplus split evenly, so the drawing sits centred on the paper);
    # otherwise a board this wide cannot be framed whole at a legible zoom, so
    # the board itself is centred and the crop reads as a detail.
    if crop_h >= cbot - ctop:
        y0 = ctop - (crop_h - (cbot - ctop)) / 2.0
    else:
        y0 = by + bh / 2.0 - crop_h / 2.0
    y0 = min(max(y0, top_limit), max(top_limit, bot_limit - crop_h))
    # Last-resort slice guard on the edge the card actually ships: whatever
    # the band arithmetic above produced, the final window bottom must not
    # pass through a caption. Lift the window until the edge lands in clear
    # air (a caption then falls wholly outside rather than half inside).
    for _ in range(4):
        edge = y0 + crop_h
        hit = [d["box"] for d in rend.labels
               if d["box"][1] - 3.0 < edge < d["box"][3] + 3.0]
        if not hit:
            break
        y0 = max(top_limit, min(b[1] for b in hit) - 3.0 - crop_h)
        if y0 <= top_limit:
            break
    return (round(x0, 2), round(y0, 2), round(crop_w, 2), round(crop_h, 2))


def sheet_inner(svg_path: Path) -> str:
    """The drawing content of a committed layout-sheet.svg, root element removed.
    These sheets carry no <defs> and no ids, so inlining one cannot collide with
    the card's own clip path."""
    text = svg_path.read_text()
    m = re.match(r"<svg\b[^>]*>", text)
    if not m:
        raise SystemExit(f"{svg_path}: no <svg> root")
    return text[m.end():].rsplit("</svg>", 1)[0].strip()


# ---- the card --------------------------------------------------------------
def card_svg(amp_id: str) -> str:
    amp_dir = AMPS / amp_id
    meta = yaml.safe_load((amp_dir / "meta.yaml").read_text())
    has_layout = (amp_dir / "layout.yaml").exists()
    layout = yaml.safe_load((amp_dir / "layout.yaml").read_text()) if has_layout else {}
    if has_layout:
        rend = SheetRenderer(layout, load_bom(amp_dir), amp_id)
        rend.render()      # populates the glyph/label boxes the crop measures
        cx0, cy0, cw, ch = crop_window(rend)
        s = CARD_W / cw

    name = str(meta.get("name_style", ""))
    did, qual = display_id_parts(amp_id, name)
    # A parenthetical that the style line directly beneath already contains is
    # the card saying its own name twice in adjacent lines ("AB763 (Super
    # Reverb-style)" over "Blackface Super Reverb-style") — the style line is
    # the disambiguation, so the headline keeps the bare designation.
    if qual and qual.lower() in name.lower():
        qual = None
    era = meta.get("era") or {}
    tubes = tube_line(meta)
    pending = pending_verified_ids()
    chip, chip_col, chip_edge = verification_chip(meta, amp_id, pending)

    e: list[str] = []
    e.append(f'<rect width="{CARD_W}" height="{CARD_H}" fill="{GROUND}"/>')

    # --- brand row ---------------------------------------------------------
    e.append(f'<g transform="translate({PAD_L},40)">'
             f'<circle cx="20" cy="26" r="18" fill="none" stroke="{AMBER}" stroke-width="4.6"/>'
             f'<rect x="15" y="0" width="9" height="18" rx="3" fill="{AMBER}"/></g>')
    e.append(txt(PAD_L + 54, 76, "CIRCUIT", INK, 26, weight=700, spacing=5.2))
    e.append(txt(PAD_L + 54 + adv("CIRCUIT ", 26, 5.2), 76, "CODEX", AMBER,
                 26, weight=700, spacing=5.2))
    e.append(txt(PAD_R, 76, f"circuitcodex.com/amps/{amp_id}/", FAINT, 22,
                 weight=600, spacing=1.4, anchor="end"))

    # --- circuit designation, and the verification chip on its baseline ----
    # A reused designation is only half a name: "AB763" alone heads two different
    # amplifiers, so a qualified id carries its parenthetical here exactly as every
    # other surface renders it — set smaller, on the designation's own baseline, so
    # the designation keeps the display size it earns.
    id_size = 146 if len(did) <= 3 else (128 if len(did) <= 5 else 112)
    id_w = adv(did, id_size, 2)
    e.append(txt(PAD_L - 4, 212, did, AMBER, id_size, weight=700, spacing=2))

    # Pending chips are longer ("VERIFIED · RE-REVIEW PENDING"); shrink tracking
    # slightly so the badge still fits beside a long qualified designation.
    chip_size, chip_sp = (19, 1.8) if len(chip) > 18 else (21, 2.6)
    cwid = adv(chip, chip_size, chip_sp) + 44
    chip_x = PAD_R - cwid

    if qual:
        # Set to fit the room left between the designation and the verification
        # chip, so the parenthetical can never run under the chip on a longer
        # style name or a verified card's dated badge.
        q_txt, q_gap = f"({qual})", 18
        q_x = PAD_L - 4 + id_w + q_gap
        q_size = 40
        while q_size > 24 and q_x + adv(q_txt, q_size, 1.6) > chip_x - 26:
            q_size -= 2
        e.append(txt(q_x, 212, q_txt, AMBER_DIM, q_size, weight=600, spacing=1.6))
        id_w += q_gap + adv(q_txt, q_size, 1.6)
    e.append(f'<rect x="{PAD_L}" y="236" width="104" height="5" rx="2.5" fill="{AMBER_DIM}"/>')

    e.append(f'<rect x="{fmt(chip_x)}" y="171" width="{fmt(cwid)}" height="40" '
             f'rx="20" fill="none" stroke="{chip_edge}" stroke-width="1.5"/>')
    e.append(txt(PAD_R - 22, 198, chip, chip_col, chip_size, spacing=chip_sp,
                 anchor="end"))

    # A signal rail runs from the designation to the chip — the brand card's
    # motif, and it keeps the space between them from reading as a hole. Drawn
    # only where there is room for the whole run.
    rail0, rail1 = PAD_L - 4 + id_w + 44, chip_x - 30
    if rail1 - rail0 >= 230:
        mid = (rail0 + rail1) / 2
        e.append(f'<g stroke="{LINE}" stroke-width="2.4" fill="none" '
                 f'stroke-linejoin="round">'
                 f'<path d="M{fmt(rail0)} 191 H{fmt(mid - 62)} l14 -13 14 26 14 -26 '
                 f'14 26 14 -13 H{fmt(rail1)}"/>'
                 f'<circle cx="{fmt(rail0)}" cy="191" r="4.5" fill="{LINE}" stroke="none"/>'
                 f'<circle cx="{fmt(rail1)}" cy="191" r="4.5" fill="{LINE}" stroke="none"/>'
                 f'</g>')

    # --- style name + era ---------------------------------------------------
    yrs = f"{era['start']}–{era.get('end', era['start'])}" if era.get("start") else ""
    era_w = adv(yrs, 32, 3) + 40 if yrs else 0
    name_size = 46
    while name_size > 34 and adv(name, name_size, 1.2) > (PAD_R - PAD_L - era_w):
        name_size -= 2
    e.append(txt(PAD_L, 292, name, INK, name_size, weight=600, spacing=1.2))
    if yrs:
        e.append(txt(PAD_R, 292, yrs, MUTED, 32, weight=600, spacing=3, anchor="end"))

    # --- spec strip: topology left, tube complement right -------------------
    e.append(f'<rect x="{PAD_L}" y="312" width="{PAD_R - PAD_L}" height="1" fill="{LINE}"/>')
    # Two runs share this line, so it is set to fit: type comes down a short
    # ladder first, and only a strip that still will not fit gives up its tail
    # facet. The tube complement is never dropped.
    LADDER = ((19.0, 1.5), (18.0, 1.4), (17.0, 1.2), (16.0, 1.0))
    bits, gap, avail = spec_bits(meta), 30.0, float(PAD_R - PAD_L)
    while True:
        spec = " · ".join(bits)
        for size, sp in LADDER:
            if adv(spec, size, sp) + gap + adv(tubes, size, sp) <= avail:
                break
        else:
            if len(bits) > 2:
                bits = bits[:-1]
                continue
        break
    e.append(txt(PAD_L, 337, spec, MUTED, size, weight=600, spacing=sp))
    if tubes:
        e.append(txt(PAD_R, 337, tubes, FAINT, size, weight=600, spacing=sp,
                     anchor="end"))

    # --- the board band (or, for a data-core entry, a human summary) --------
    if has_layout:
        e.append(f'<g clip-path="url(#band)">'
                 f'<rect x="0" y="{BAND_Y}" width="{CARD_W}" height="{BAND_H}" fill="#e9dcba"/>'
                 f'<g transform="translate(0,{BAND_Y}) scale({fmt(s)}) '
                 f'translate({fmt(-cx0)},{fmt(-cy0)})" '
                 f'font-family="{DISP}">{sheet_inner(amp_dir / "layout-sheet.svg")}</g></g>')
    else:
        # No board is drawn for this entry, and a card may never show a board
        # the corpus does not draw — so the band carries a human-readable
        # summary of the circuit (notes lede + topology), never the raw
        # SPICE deck. A shared link should preview as the amp page it is.
        body_lines = []
        ty = BAND_Y + 38.0
        for i, ln in enumerate(layoutless_band_lines(amp_dir, meta)):
            if not ln:
                ty += 10.0
                continue
            # Headline facts a touch larger; the story lede reads as body copy.
            size = 22 if i < 3 else 18
            weight = 700 if i == 0 else 600
            fill = "#2a2118" if i < 3 else "#4a3d2c"
            body_lines.append(
                f'<text x="{PAD_L}" y="{fmt(ty)}" fill="{fill}" font-size="{fmt(size)}" '
                f'font-family="{DISP}" font-weight="{weight}">{esc(ln[:110])}</text>')
            ty += 26.0 if i < 3 else 22.0
        e.append(f'<g clip-path="url(#band)">'
                 f'<rect x="0" y="{BAND_Y}" width="{CARD_W}" height="{BAND_H}" fill="#e9dcba"/>'
                 + "".join(body_lines) + '</g>')
    # seam: an amber rule where the dark card meets the drafting paper
    e.append(f'<rect x="0" y="{BAND_Y - 4}" width="{CARD_W}" height="4" fill="{AMBER}"/>')

    if has_layout:
        board = "turret" if "turret" in str((layout.get("board") or {}).get("title", "")).lower() \
            else "eyelet"
        alt = (f"{did} — {name}. Circuit Codex card: {spec_bits(meta)[0].lower()}, "
               f"with a detail of the redrawn {board}-board layout drawing.")
    else:
        alt = (f"{did} — {name}. Circuit Codex card: {spec_bits(meta)[0].lower()}, "
               f"with a short summary of the circuit.")
    body = "\n".join(e)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{CARD_W}" height="{CARD_H}" '
            f'viewBox="0 0 {CARD_W} {CARD_H}" role="img" aria-label="{esc(alt)}">\n'
            f'<defs><clipPath id="band"><rect x="0" y="{BAND_Y}" width="{CARD_W}" '
            f'height="{BAND_H}"/></clipPath></defs>\n{body}\n</svg>\n')


# ---- rasterising -----------------------------------------------------------
def ensure_rsvg() -> str:
    exe = shutil.which("rsvg-convert")
    if exe:
        return exe
    raise SystemExit("rsvg-convert not found — install librsvg "
                     "(brew install librsvg / apt-get install librsvg2-bin)")


def write_png(svg: str, out: Path) -> None:
    """Rasterise at 1200x630 and quantise. The card's palette is small by
    construction (house inks, drafting paper, a handful of era wire colours), so
    an 8-bit palette is visually lossless here and keeps a card near 100 kB —
    small enough that a preview unrolls instantly."""
    exe = ensure_rsvg()
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "card.svg"
        src.write_text(svg)
        raw = subprocess.run([exe, "-w", str(CARD_W), "-h", str(CARD_H), "-f", "png",
                              str(src)], stdout=subprocess.PIPE, check=True).stdout
    from io import BytesIO

    from PIL import Image
    img = Image.open(BytesIO(raw)).convert("RGB")
    pal = img.quantize(colors=256, method=Image.Quantize.MAXCOVERAGE, dither=Image.Dither.FLOYDSTEINBERG)
    buf, best = BytesIO(), None
    pal.save(buf, format="PNG", optimize=True)
    best = buf.getvalue()
    buf = BytesIO()
    img.save(buf, format="PNG", optimize=True)
    if len(buf.getvalue()) < len(best):
        best = buf.getvalue()
    out.write_bytes(best)


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()[:16]


def build(ids: list[str]) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    cards = dict(manifest.get("cards") or {})
    for amp_id in ids:
        svg = card_svg(amp_id)
        out = OUT_DIR / f"{amp_id}.png"
        write_png(svg, out)
        cards[amp_id] = {"svg": sha(svg.encode()), "png": sha(out.read_bytes())}
        print(f"og {out.relative_to(ROOT)}  {out.stat().st_size // 1024} kB")
    MANIFEST.write_text(json.dumps(
        {"note": "Digests of the generated social cards. Regenerate with "
                 "pipeline/render_og.py; gated by pipeline/render_og.py --check.",
         "cards": dict(sorted(cards.items()))}, indent=2) + "\n")


# Worked examples of the label the card must print, one per shape the id grammar
# allows. They exist because display_id() is a hand-written mirror of displayId()
# in site/src/lib/corpus.js: the two diverged silently once — the card headlined
# "AB763-TWIN", a designation Fender never printed and no other surface uses — and
# only a mirror the gate actually executes stops that happening twice. Any new
# shape of id belongs here on the day it lands.
#
# Note the card HEADLINE may still legitimately omit the parenthetical these
# examples carry: when the style line printed directly beneath it already
# contains the qualifier ("Blackface Twin Reverb-style" under "AB763"), the
# headline keeps the bare designation rather than saying the name twice —
# see card_svg(). The examples gate display_id() the mirror, not the headline.
DISPLAY_ID_EXAMPLES = [
    # (id, name_style, expected label)
    ("5e3", "Tweed Deluxe-style", "5E3"),
    ("5f6a", "Tweed Bassman-style", "5F6-A"),
    ("6g6b", "Brown Bassman-style", "6G6-B"),
    ("ab763", "Blackface Deluxe Reverb-style", "AB763"),
    ("ab763-twin", "Blackface Twin Reverb-style", "AB763 (Twin Reverb-style)"),
    ("aa864-bassman", "Blackface Bassman-style", "AA864 (Bassman-style)"),
    ("jtm45", "British 45 W-style", "JTM45"),
]


def check_display_id() -> list[str]:
    """Prove the mirror still mirrors, on the worked examples and on the corpus."""
    errs = []
    for amp_id, style, want in DISPLAY_ID_EXAMPLES:
        got = display_id(amp_id, style)
        if got != want:
            errs.append(f"display_id({amp_id!r}) = {got!r}, expected {want!r} — "
                        f"the card label has diverged from displayId() in "
                        f"site/src/lib/corpus.js")
    for amp_id in amp_ids():
        if QUALIFIED_ID.match(amp_id):
            meta = yaml.safe_load((AMPS / amp_id / "meta.yaml").read_text())
            _, qual = display_id_parts(amp_id, str(meta.get("name_style", "")))
            if not qual or qual[0].islower():
                # Without a derivable qualifier the card can disambiguate the
                # reused designation neither in the headline nor via the style
                # line (which is where a contained qualifier lives instead).
                errs.append(f"{amp_id}: model-qualified id derives no usable "
                            f"qualifier for its social card")
    return errs


def check() -> int:
    """Staleness gate. Needs no rsvg and no fonts: it rebuilds each card's SVG
    from the corpus and compares digests with the manifest written beside the
    committed PNGs, so an edited layout, meta.yaml or renderer shows up as a
    stale card, and a hand-edited PNG shows up too. It also re-proves the one
    piece of corpus.js this file duplicates (the id → label mirror)."""
    if not MANIFEST.exists():
        print("og cards missing — run pipeline/render_og.py", file=sys.stderr)
        return 1
    cards = (json.loads(MANIFEST.read_text()).get("cards") or {})
    ids = amp_ids()
    errs: list[str] = check_display_id()
    for amp_id in ids:
        rec = cards.get(amp_id)
        png = OUT_DIR / f"{amp_id}.png"
        if rec is None:
            errs.append(f"{amp_id}: no social card")
            continue
        if not png.exists():
            errs.append(f"{amp_id}: site/public/og/{amp_id}.png missing")
            continue
        if sha(card_svg(amp_id).encode()) != rec.get("svg"):
            errs.append(f"{amp_id}: card is stale — its layout or metadata changed")
        elif sha(png.read_bytes()) != rec.get("png"):
            errs.append(f"{amp_id}: {amp_id}.png does not match the manifest")
    for extra in sorted(set(cards) - set(ids)):
        errs.append(f"{extra}: card for an amp that is no longer in the corpus")
    for msg in errs:
        print(f"FAIL {msg}", file=sys.stderr)
    if errs:
        print(f"\n{len(errs)} stale social card(s) — regenerate with "
              f"python3 pipeline/render_og.py", file=sys.stderr)
        return 1
    print(f"og cards: {len(ids)} current")
    return 0


def main(argv: list[str]) -> int:
    args = [a for a in argv if a != "--check"]
    if "--check" in argv:
        return check()
    build(args or amp_ids())
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
