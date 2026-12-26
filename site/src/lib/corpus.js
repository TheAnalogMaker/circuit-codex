// Build-time corpus loader — reads ../amps/*/ (meta.yaml, voltages.yaml,
// notes.md) so every page on the site is generated from the repo data.
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import yaml from 'js-yaml';
import { marked } from 'marked';
import { factoryComparison } from './verification.js';

const REPO_ROOT = path.resolve(process.cwd(), '..');
const AMPS_DIR = path.join(REPO_ROOT, 'amps');
const MODELS_DIR = path.join(REPO_ROOT, 'models');
const REFERENCE_DIR = path.join(REPO_ROOT, 'reference');
const HISTORY_DIR = path.join(REPO_ROOT, 'history', 'families');

function readIfExists(p) {
  return fs.existsSync(p) ? fs.readFileSync(p, 'utf8') : null;
}

function readJsonIfExists(p) {
  const raw = readIfExists(p);
  return raw ? JSON.parse(raw) : null;
}

// Build-time memo for the whole-corpus loaders. Every amp page, and most helpers
// below, ask for the corpus again; uncached, a build re-read and re-parsed every
// amp's YAML and markdown 184 times, about 10 s of an 11 s build. Callers treat
// the results as read-only (they map, filter and copy before sorting), which is
// what makes sharing one copy safe.
//
// Under `astro dev` the data files live outside Vite's module graph, so a cached
// copy would serve an edited meta.yaml stale until the server restarts; there
// every call reads afresh, as it always did. Plain node (the check scripts) has
// no import.meta.env and caches like a build.
const CACHE_LOADS = !import.meta.env?.DEV;
const _loaded = new Map();
function cached(key, load) {
  if (!CACHE_LOADS) return load();
  if (!_loaded.has(key)) _loaded.set(key, load());
  return _loaded.get(key);
}

export function loadCorpus() {
  return cached('corpus', readCorpus);
}

function boardPartRefs(svg) {
  const refs = new Set();
  // A group may carry data-net / data-terms after data-part (board-views PR 9).
  const re = /<g data-ref="([^"]*)" data-layer="(part|offboard)"(?: data-part="([^"]*)")?(?: [^>]*)?>/g;
  for (const m of svg.matchAll(re)) {
    const ref = m[2] === 'part' ? m[1] : m[3];
    if (ref) refs.add(ref.replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&lt;/g, '<').replace(/&gt;/g, '>'));
  }
  return [...refs];
}

function readCorpus() {
  const amps = fs.readdirSync(AMPS_DIR, { withFileTypes: true })
    .filter((d) => d.isDirectory() && !d.name.startsWith('_'))
    .map((d) => {
      const dir = path.join(AMPS_DIR, d.name);
      const meta = yaml.load(fs.readFileSync(path.join(dir, 'meta.yaml'), 'utf8'));
      const voltagesRaw = readIfExists(path.join(dir, 'voltages.yaml'));
      const bomRaw = readIfExists(path.join(dir, 'bom.yaml'));
      const notesRaw = readIfExists(path.join(dir, 'notes.md'));
      const layoutRaw = readIfExists(path.join(dir, 'layout.yaml'));
      const layout = layoutRaw ? yaml.load(layoutRaw) : null;
      // Intrinsic width of the redrawn board diagram, in its own viewBox units.
      // The board drawings span 1000 (5F1) to 4400 (Model 1959) units at one
      // fixed type size, so the viewer cannot scale them all to one column
      // width — the biggest would render its 11.5-unit part labels at under
      // 3 CSS px. The page uses this to give each drawing a floor width and
      // scroll the overflow. See layoutMinWidth().
      const layoutSvg = readIfExists(path.join(dir, 'layout.svg'));
      const vb = layoutSvg ? /viewBox="0 0 ([\d.]+) ([\d.]+)"/.exec(layoutSvg) : null;
      // The era layout-sheet drawing of the same board: same layout.yaml, same
      // geometry and the same viewBox, only the drafting style differs. The amp
      // page shows it by default and offers the house drawing beside it.
      const hasLayoutSheet = fs.existsSync(path.join(dir, 'layout-sheet.svg'));
      // The drawn schematic sheet (pipeline/render_schematics.py), where this
      // circuit has one: the same KiCad file, set out for reading and print.
      const schSvg = readIfExists(path.join(dir, 'schematic.svg'));
      const svb = schSvg ? /viewBox="0 0 ([\d.]+) ([\d.]+)"/.exec(schSvg) : null;
      return {
        id: meta.id,
        meta,
        voltages: voltagesRaw ? yaml.load(voltagesRaw) : null,
        bom: bomRaw ? yaml.load(bomRaw) : null,
        notesHtml: notesRaw ? marked.parse(notesRaw.replace(/^# .*\n/, '')) : null,
        layout,
        layoutBoard: boardType(layout),
        hasNetlist: fs.existsSync(path.join(dir, 'netlist.cir')),
        hasSchematic: fs.existsSync(path.join(dir, 'schematic.kicad_sch')),
        sheet: svb ? {
          width: Number(svb[1]),
          height: Number(svb[2]),
          // node -> where the drawing puts its volts ("V1A plate, pin 6")
          points: [...schSvg.matchAll(/data-net="([^"]+)" data-at="([^"]+)"/g)]
            .reduce((o, [, net, at]) => ({ ...o, [net]: [...(o[net] ?? []), at] }), {}),
        } : null,
        hasLayout: !!layoutSvg,
        hasLayoutSheet,
        layoutWidth: vb ? Number(vb[1]) : null,
        // Its height in the same units. The pan-and-zoom viewer needs both to
        // size the drawing before the lazy image has loaded, and the SVG itself
        // can't say: its root sets width="100%" and no height.
        layoutHeight: vb ? Number(vb[2]) : null,
        // The parts-list refs the board drawing carries, read from the semantic
        // groups the renderer writes (docs/layout-schema.md): a board part by its
        // data-ref, an off-board item by its data-part only: a stub's own id
        // (PT, TR1) is a layout name, and only data-part ties it to a parts-list
        // row, even where the two happen to match. The page offers
        // "Show on board" on exactly these rows. Both styles of a board carry the
        // same set, so the house drawing stands for both.
        layoutPartRefs: layoutSvg ? boardPartRefs(layoutSvg) : [],
        // The data-layer values the drawing carries, so the page offers a layer
        // toggle only for a layer that is there to hide.
        layoutLayers: layoutSvg ? [...new Set([...layoutSvg.matchAll(/data-layer="([a-z]+)"/g)].map((m) => m[1]))] : [],
        // The drawn-net sidecar (board-views PR 9): what each net the drawing
        // marks with data-net is, and whether a gate proves it. Generated with
        // the drawings by pipeline/layout_nets.py; docs/layout-schema.md, "Net
        // ids and the net highlight", has the rules.
        layoutNets: layoutSvg ? readJsonIfExists(path.join(dir, 'layout-nets.json')) : null,
      };
    })
    .sort((a, b) => a.id.localeCompare(b.id));
  return amps;
}

export function corpusStats() {
  const amps = loadCorpus();
  const models = fs.readdirSync(MODELS_DIR).filter((f) => f.endsWith('.inc'));
  // --- history tier (added with the family grouping) — every model placed in a
  // family file, documented circuit or not, so the headline counts show the
  // corpus's reach as well as its depth.
  const families = loadHistory();
  return {
    circuits: amps.length,
    compared: amps.filter((a) => factoryComparison(a.id)).length,
    models: models.length,
    families: families.length,
    historyModels: families.reduce((n, f) => n + f.models.length, 0),
  };
}

// ------------------------------------------------------------- id → label
// Most circuit ids are just the designation the factory drawing carries, and they
// render as themselves. Some designations were reused: AB763 heads the Deluxe
// Reverb drawing AND the Twin Reverb drawing, AA864 likewise. Those circuits land
// as `<designation>-<model>` ids (`ab763-twin`) — see docs/schema.md — and the
// hyphen is the signal to render a qualifier, because a bare "AB763" in a
// cross-cut table would name two different amplifiers.
//
// The qualifier text is never typed twice: it is the tail of the circuit's own
// name_style starting at the word the slug matches, which validate.py requires to
// exist. So `ab763-twin` + "Blackface Twin Reverb-style" renders
// "AB763 (Twin Reverb-style)", and the label cannot drift from the entry it labels.
const QUALIFIED_ID = /^([a-z0-9]+)-([a-z0-9]+)$/;

let _styleById = null;
function styleById(id) {
  if (!_styleById) {
    _styleById = new Map(loadCorpus().map((a) => [a.id, a.meta?.name_style || '']));
  }
  return _styleById.get(id) || '';
}

function modelQualifier(slug, nameStyle) {
  const words = String(nameStyle || '').split(/\s+/).filter(Boolean);
  const at = words.findIndex((w) => w.replace(/[^A-Za-z0-9].*$/, '').toLowerCase() === slug);
  // The label sets this in its own parentheses, so a bracketed remark in
  // name_style (or the half of one the slug sits in) is left out.
  if (at >= 0) return words.slice(at).join(' ').replace(/\s*\([^()]*\)/g, '').replace(/[()]/g, '').trim();
  // The model only appears inside brackets: use the name's own spelling of it.
  const own = (String(nameStyle || '').match(/[A-Za-z0-9]+/g) || []).find((w) => w.toLowerCase() === slug);
  if (own) return own;
  // No name_style to hand (or none that names the model): say only what the id
  // itself says rather than inventing a style name for it.
  return slug.charAt(0).toUpperCase() + slug.slice(1);
}

export function displayId(id, nameStyle) {
  const raw = String(id);
  const m = QUALIFIED_ID.exec(raw);
  // Fender's own drawings hyphenate the revision suffix: 5F6-A, 5F2-A, 6G6-B
  const desig = (m ? m[1] : raw).toUpperCase().replace(/^(\d[A-Z]\d+)([AB])$/, '$1-$2');
  if (!m) return desig;
  return `${desig} (${modelQualifier(m[2], nameStyle ?? styleById(raw))})`;
}

// Minimum on-screen width (CSS px) for a board drawing of `units` viewBox units.
// Type in these drawings is set in viewBox units (7.5 for a socket pin number,
// 11–12 for a part label), so legibility is a question of scale, not of column
// width: below about 0.62 the 11.5-unit labels fall under 7 CSS px and the
// drawing reads as a grey smear. Small boards keep fitting the column (the
// floor is under the column width, so `max()` leaves them alone); big ones
// overflow their scroll container instead of shrinking.
//
// The floor is one half of a contract with the amp page, and the two halves have
// to agree or the drawing loses its edges. The page hands this number to the
// figure as `--layout-floor`; the drawing takes `width:100%` but never less than
// the floor, and the element that scrolls is the box the drawing sits in, whose
// scrollable width is therefore the WHOLE drawing — board, caption and footer
// legend alike, since all three live inside the same viewBox. Nothing may clip
// that box (no `overflow:hidden` ancestor, no `min-width:0` on the drawing) or
// the legend becomes unreachable rather than merely off-screen.
//
// That contract is the no-JavaScript path, and the one printing uses. When the
// page's pan-and-zoom script runs, it marks the figure `data-pz` and replaces the
// scroll box with a clipped viewport: the drawing opens fitted whole, zooms up
// to 2 CSS px per viewBox unit (legibility starts at this floor's 0.62), and
// every edge, legend included, stays reachable by panning instead of scrolling.
export const LAYOUT_MIN_SCALE = 0.62;

export function layoutMinWidth(amp) {
  const units = amp?.layoutWidth;
  return units ? Math.round(units * LAYOUT_MIN_SCALE) : null;
}

// ------------------------------------------------- schematic ↔ netlist claim
// pipeline/verify_schematic_nets.py proves a sheet's drawn net structure against
// the circuit's netlist.cir — the schematic twin of the layout wiring gate. A
// sheet whose amps/<id>/sch_map.yaml carries `schematic_claim: verified` is
// HARD-gated: any finding on it fails CI. A sheet without the claim is
// report-only, and its page must therefore say nothing about being checked —
// the claim in the data is the only thing that makes the check binding, so it is
// the only thing the page may read. Absent file, absent key, or any other value
// all mean the same: no claim. See docs/schematic-nets.md.
export function schematicNetsVerified(amp) {
  if (!amp?.hasSchematic) return false;
  const raw = readIfExists(path.join(AMPS_DIR, amp.id, 'sch_map.yaml'));
  if (!raw) return false;
  return yaml.load(raw)?.schematic_claim === 'verified';
}

// ------------------------------------------------- simulated operating points
// reference/op-points.yaml — written by `pipeline/verify_amps.py --export` from
// the same ngspice run that gates each circuit against its published chart, and
// re-checked for staleness by every ordinary gate run. The site cannot run
// ngspice at build time, so this file is how a simulated volt reaches the page.
let _opPoints = null;
export function loadOpPoints() {
  if (_opPoints) return _opPoints;
  const p = path.join(REFERENCE_DIR, 'op-points.yaml');
  const raw = readIfExists(p);
  _opPoints = new Map(Object.entries((raw ? yaml.load(raw) : null)?.amps || {}));
  return _opPoints;
}

// One row per node of an amp's operating-point table, joining the published chart
// (amps/<id>/voltages.yaml) to the simulated value (reference/op-points.yaml).
//
// `dev_pct` is computed here, from the two numbers in the row, rather than being
// a third stored figure that could drift from either. A node the chart does not
// carry, and a node whose printed value the corpus disputes, both have a
// simulated value and no meaningful deviation *against the chart*: the disputed
// row keeps its arithmetic (a reader deserves to see how far apart they are) but
// is marked as excluded from gating, exactly as verify_amps.py treats it.
export function ampOpPoints(amp) {
  const nodes = amp?.voltages?.nodes;
  if (!nodes) return [];
  const sims = loadOpPoints().get(amp.id) || {};
  return Object.entries(nodes).map(([node, e]) => {
    const chart = e.chart === null || e.chart === undefined ? null : Number(e.chart);
    const sim = Object.prototype.hasOwnProperty.call(sims, node) ? Number(sims[node]) : null;
    const disputed = !!e.disputed;
    const dev = chart !== null && sim !== null && chart !== 0
      ? Math.abs(sim - chart) / Math.abs(chart) * 100
      : null;
    return {
      node,
      chart,
      sim,
      disputed,
      dev_pct: dev,
      tol_pct: e.tol_pct ?? 5,
      // Only a node with a chart value and no dispute is gated by verify_amps.py;
      // the page's "within tolerance" reading must match that rule exactly.
      gated: chart !== null && !disputed,
      within: dev !== null && !disputed ? dev <= (e.tol_pct ?? 5) : null,
      note: e.note || '',
      dispute_note: e.dispute_note || '',
    };
  });
}

// ------------------------------------------------------- designator scheme
// What the parts list may honestly claim about its reference designators.
//
// `pipeline/validate.py` cross-checks every designator in bom.yaml against
// schematic.kicad_sch in both directions (multi-section bottles collapse: V1A
// and V1B are both V1) — but only when the amp has both files, and it never
// sees a part the drawing shows only as an annotation, which is listed with no
// designator at all. So the page states the match where that gate proves it,
// names the parts outside it, and — because valve numbers are the source
// drawing's own and are never renumbered here to close a gap — says which
// bottles this circuit actually carries when the run has a hole in it. A reader
// who counts V1, V2, V5 on the page should be told that is the drawing's
// numbering, not a missing row.
const TUBE_REF = /^V(\d+)[AB]?$/;

export function designatorScheme(amp) {
  const items = amp?.bom?.items || [];
  const undesignated = items.filter((i) => !i.ref || i.ref === '—').length;
  const tubes = [...new Set(items
    .map((i) => TUBE_REF.exec(String(i.ref || '')))
    .filter(Boolean)
    .map((m) => Number(m[1])))].sort((a, b) => a - b);
  const gaps = tubes.length
    ? Array.from({ length: tubes[tubes.length - 1] - tubes[0] + 1 },
                 (_, k) => tubes[0] + k).filter((n) => !tubes.includes(n))
    : [];
  return {
    // The CI cross-check runs on exactly this pair of files.
    crossChecked: !!(amp?.hasSchematic && items.length),
    undesignated,
    tubes: tubes.map((n) => `V${n}`),
    tubeGaps: gaps.map((n) => `V${n}`),
  };
}

// "V1, V3 and V5" — an Oxford-comma-free list for prose.
export function listPhrase(parts) {
  const a = [...parts];
  if (a.length <= 1) return a[0] || '';
  if (a.length === 2) return `${a[0]} and ${a[1]}`;
  return `${a.slice(0, -1).join(', ')} and ${a[a.length - 1]}`;
}

// Board construction, read from the amp's own layout.yaml (board.title) — so the
// layout image's alt text is data-driven and honest. Fender-style circuits are
// eyelet boards redrawn from a published factory layout sheet; the JTM45 is a
// turret board reconstructed from the schematic (no factory layout drawing exists).
export function boardType(layout) {
  const title = String(layout?.board?.title || '').toLowerCase();
  const kind = title.includes('turret') ? 'turret'
    : title.includes('eyelet') ? 'eyelet'
    : 'circuit';
  // "(derived)" in the title means the board diagram was reconstructed from the
  // schematic rather than a published layout sheet — the documented convention
  // (docs/layout-schema.md), and the same marker the renderer keys its derived
  // banner on (Renderer.board_derived). The title marker alone: matching the bare
  // word anywhere in source.desc also caught the 5G9, whose source says its board
  // order is "not derived from the schematic".
  const derived = title.includes('(derived)');
  return { kind, derived };
}

// Data-driven alt text for the redrawn board-layout image. Neutral about the
// source: "redrawn reference diagram" for boards taken from a published layout
// sheet, "reconstructed from the schematic" for boards with no factory layout.
// `style` names which of the two drawings of that same board is being described
// — 'current' (the house style) or 'sheet' (the era layout-sheet drafting
// style, which letters each part's value on its body in period shorthand). The
// provenance sentence is identical in both: the styles differ in how the board
// is drawn, never in what is claimed about it.
export function layoutAlt(amp, style = 'current') {
  const name = displayId(amp.id);
  const { kind, derived } = amp.layoutBoard || boardType(amp.layout);
  const board = kind === 'circuit' ? 'board' : `${kind} board`;
  const drawn = style === 'sheet'
    ? ', drawn in the period layout-sheet style with each value lettered on the part'
    : '';
  // `derived` records what THIS diagram was built from — the circuit's own
  // redrawn schematic rather than a published layout drawing. It is not a claim
  // about what exists in the world, and the alt text said so until 2026-09-09
  // ("no factory layout sheet exists") on twelve pages. At least one of them was
  // false: the AB763 Super's own cited archive carries two factory layout copies.
  // A flag about our sourcing cannot establish a negative about the record, and
  // alt text is the worst place to assert one, being read aloud and indexed while
  // invisible to anyone reviewing the page by eye.
  return derived
    ? `${name} ${board} layout — an original diagram reconstructed from this circuit's redrawn schematic rather than from a published layout drawing, showing the principal parts in board order${drawn}.`
    : `${name} ${board} layout — an original diagram redrawn from the published layout drawing, showing the principal parts in the order that drawing places them on the board${drawn}.`;
}

/** "1955–1960", or a single year when only one is documented. */
export function eraText(era) {
  return era.start === era.end ? `${era.start}` : `${era.start}–${era.end}`;
}

// A per-amp meta description built from the circuit's own metadata (era, output,
// tube lineup, topology) so every amp page reads distinctly — 5E1 vs 5F1, etc.
// The closing sentence names what every page carries, so it claims no checking.
export function ampMetaDescription(m) {
  const tubes = (m.tubes || []).join(', ');
  const rect = m.topology?.rectifier?.type || m.topology?.rectifier?.kind || 'tube';
  const bias = m.topology?.bias ? `${m.topology.bias}-bias` : null;
  const pi = m.topology?.phase_inverter && m.topology.phase_inverter !== 'none'
    ? `${m.topology.phase_inverter} phase inverter` : null;
  const topo = [bias, pi].filter(Boolean).join(', ');
  const era = m.era ? eraText(m.era) : '';
  const artifacts = 'Redrawn schematic, simulated operating point, parts list and cited sources.';
  return `${m.name_style} (${era}), ${m.wattage} W on ${tubes}` +
    (topo ? `, ${topo}` : '') + `, ${rect} rectifier. ` + artifacts;
}

export const GITHUB = 'https://github.com/TheAnalogMaker/circuit-codex';

// ---------------------------------------------------------------- topology lib
// Cross-cut "every X amp in one place" pages are generated from the same
// meta.topology fields the amp panel shows. Each dimension names how to read its
// value off an amp, the display label used in the amp's own metadata panel (so a
// panel <dd> can link straight to the matching page), an index blurb, and a fixed
// display order for the values that actually occur in the corpus. Values are
// grouped by what is *present* — a dimension a circuit doesn't record is skipped,
// never invented.

export const TOPOLOGY_DIMENSIONS = [
  {
    key: 'phase_inverter',
    dt: 'Phase inv.',
    label: 'Phase inverter',
    blurb: 'How a push-pull amp splits one signal into the two opposite-phase drives its output tubes need — or why a single-ended amp, with one output tube or two in parallel, needs none.',
    read: (m) => m.topology?.phase_inverter ?? null,
    order: ['long-tailed-pair', 'cathodyne', 'paraphase', 'none'],
    values: {
      'long-tailed-pair': { slug: 'phase-inverter-ltp', label: 'Long-tailed pair' },
      'cathodyne': { slug: 'phase-inverter-cathodyne', label: 'Cathodyne' },
      'paraphase': { slug: 'phase-inverter-paraphase', label: 'Paraphase' },
      'none': { slug: 'phase-inverter-none', label: 'Single-ended (no inverter)' },
    },
  },
  {
    key: 'bias',
    dt: 'Bias',
    label: 'Output-stage bias',
    blurb: 'How the output tubes are held at their idle operating point — a self-setting cathode resistor, or a separate negative supply.',
    read: (m) => m.topology?.bias ?? null,
    order: ['fixed', 'cathode'],
    values: {
      'fixed': { slug: 'bias-fixed', label: 'Fixed bias' },
      'cathode': { slug: 'bias-cathode', label: 'Cathode bias' },
    },
  },
  {
    key: 'rectifier',
    dt: 'Rectifier',
    label: 'Rectifier',
    blurb: 'What turns the power transformer\'s high-voltage AC into the DC B+ rail — a vacuum diode that sags under load, or stiff silicon.',
    read: (m) => m.topology?.rectifier?.kind ?? null,
    order: ['tube', 'solid-state'],
    values: {
      'tube': { slug: 'rectifier-tube', label: 'Tube rectifier' },
      'solid-state': { slug: 'rectifier-solid-state', label: 'Solid-state rectifier' },
    },
  },
  {
    key: 'tone_stack',
    dt: 'Tone stack',
    label: 'Tone stack',
    blurb: 'The passive control network that shapes the amp\'s response — from no tone control at all to the three-knob stack that defined lead tone.',
    read: (m) => m.topology?.tone_stack ?? null,
    order: ['cathode-follower-fmv', 'fmv', 'cathode-follower-tb', 'tb', 'per-channel-tb', 'hiwatt-passive', 'single-knob', 'top-cut', 'none'],
    values: {
      'cathode-follower-fmv': { slug: 'tone-stack-cf-fmv', label: 'Cathode-follower FMV stack' },
      'cathode-follower-tb': { slug: 'tone-stack-cf-tb', label: 'Cathode-follower treble/bass' },
      'fmv': { slug: 'tone-stack-fmv', label: 'Treble/middle/bass (FMV) stack' },
      'tb': { slug: 'tone-stack-tb', label: 'Treble/bass stack' },
      'per-channel-tb': { slug: 'tone-stack-per-channel-tb', label: 'Per-channel treble/bass' },
      'hiwatt-passive': { slug: 'tone-stack-hiwatt-passive', label: 'Plate-driven Hiwatt passive stack' },
      'top-cut': { slug: 'tone-stack-top-cut', label: 'Top-cut control' },
      'single-knob': { slug: 'tone-stack-single-knob', label: 'Single tone control' },
      'none': { slug: 'tone-stack-none', label: 'No tone stack' },
    },
  },
];

// How the output bottles share the transformer, as a reader's phrase. Declared
// in meta.topology.output_stage where phase_inverter alone would mislead — two
// output tubes in parallel are single-ended, and "no inverter" on its own reads
// as one tube. Absent a declaration the phrase follows phase_inverter. The
// declaration is gated against the netlist by pipeline/check_architectures.py.
export const OUTPUT_STAGE_LABELS = {
  'single-ended': 'single-ended',
  'parallel-single-ended': 'parallel single-ended',
  'push-pull': 'push-pull',
};

export function outputStageLabel(m) {
  const declared = m?.topology?.output_stage;
  if (declared) return OUTPUT_STAGE_LABELS[declared] || String(declared).replaceAll('-', ' ');
  const pi = m?.topology?.phase_inverter;
  if (!pi) return null;
  return pi === 'none' ? 'single-ended' : 'push-pull';
}

// The href for the cross-cut page matching an amp's value on one dimension, or
// null when the amp doesn't record that dimension (so a panel link degrades to
// plain text rather than pointing nowhere).
export function topologyHref(dimKey, m) {
  const dim = TOPOLOGY_DIMENSIONS.find((d) => d.key === dimKey);
  if (!dim) return null;
  const val = dim.read(m);
  const cfg = val != null ? dim.values[val] : null;
  return cfg ? `/topology/${cfg.slug}/` : null;
}

// One record per (dimension, value) actually present in the corpus, each with the
// matching amps attached — the source of both the /topology/ index groups and the
// per-page getStaticPaths.
export function topologyCrossCuts() {
  const amps = loadCorpus();
  const dims = TOPOLOGY_DIMENSIONS.map((dim) => {
    const byVal = new Map();
    for (const amp of amps) {
      const val = dim.read(amp.meta);
      if (val === null || val === undefined) continue;
      if (!byVal.has(val)) byVal.set(val, []);
      byVal.get(val).push(amp);
    }
    const order = dim.order.filter((v) => byVal.has(v))
      .concat([...byVal.keys()].filter((v) => !dim.order.includes(v)));
    const pages = order.map((val) => ({
      dimKey: dim.key,
      dimLabel: dim.label,
      dt: dim.dt,
      value: val,
      slug: dim.values[val]?.slug || `${dim.key}-${val}`.replace(/[^a-z0-9]+/gi, '-'),
      label: dim.values[val]?.label || val,
      amps: byVal.get(val),
    }));
    return { key: dim.key, label: dim.label, blurb: dim.blurb, dt: dim.dt, pages };
  });
  return dims;
}

// Flat list of every cross-cut page (for getStaticPaths). Each carries its sibling
// dimensions so a page can show, per amp, the neighbouring topology choices.
export function topologyPages() {
  const dims = topologyCrossCuts();
  const flat = [];
  for (const dim of dims) {
    for (const page of dim.pages) {
      flat.push({ ...page, siblings: TOPOLOGY_DIMENSIONS.filter((d) => d.key !== page.dimKey) });
    }
  }
  return flat;
}

// Human-readable value for one topology dimension of an amp (used in the
// comparison tables' neighbour columns): rectifier shows the specific tube/type,
// everything else shows the recorded token.
export function topologyValueDisplay(dimKey, m) {
  if (dimKey === 'rectifier') return m.topology?.rectifier?.type || m.topology?.rectifier?.kind || '—';
  return m.topology?.[dimKey] ?? '—';
}

// ---------------------------------------------------------------- reference lib
// The /reference/ section renders from reference/sources.yaml, reference/tubes/
// *.yaml, and reference/studies/*.md — the same build-time data pattern the amp
// pages use. Nothing here is rehosted; every entry points at a holding archive.

export function loadSources() {
  const raw = fs.readFileSync(path.join(REFERENCE_DIR, 'sources.yaml'), 'utf8');
  return (yaml.load(raw).sources || []).map((s) => ({ ...s, host: hostOf(s.url) }));
}

export function loadTubes() {
  return cached('tubes', readTubes);
}

function readTubes() {
  const dir = path.join(REFERENCE_DIR, 'tubes');
  const tubes = fs.readdirSync(dir)
    .filter((f) => f.endsWith('.yaml'))
    .map((f) => {
      const t = yaml.load(fs.readFileSync(path.join(dir, f), 'utf8'));
      return { ...t, name: String(t.name), datasheets: (t.datasheets || []).map((d) => ({ ...d, host: hostOf(d.url) })) };
    })
    .sort((a, b) => a.name.localeCompare(b.name, 'en', { numeric: true }));
  // The "Used in" list is derived from each circuit's own tubes: field, not
  // typed into the tube file. A hand list went stale (the 6SJ7 page said no
  // circuit used it while the 5C1 listed one). pipeline/check_tube_used_in.py
  // still gates the YAML so the files stay honest for anyone reading them.
  const amps = loadCorpus();
  return tubes.map((t) => ({ ...t, used_in: circuitsUsingTube(t, amps) }));
}

// A bottle lettered on an amp matches a tube page if the designation, after
// stripping punctuation and parentheticals, equals the page's name, slug, or
// one of its also_known_as tokens. 7025 and ECC83 therefore land on the 12AX7
// page; 6L6GB lands on 6L6G, not 5881. Keep this rule in lockstep with
// pipeline/check_tube_used_in.py.
export function designationToken(s) {
  return String(s ?? '').split('(')[0].split('·')[0].replace(/[^A-Za-z0-9]/g, '').toUpperCase();
}

export function tubeNameTokens(t) {
  const names = new Set([
    designationToken(t.name),
    designationToken(t.tube),
  ]);
  for (const aka of t.also_known_as || []) names.add(designationToken(aka));
  names.delete('');
  return names;
}

export function circuitsUsingTube(t, amps = loadCorpus()) {
  const names = tubeNameTokens(t);
  return amps
    .filter((a) => (a.meta.tubes || []).some((lab) => names.has(designationToken(lab))))
    .map((a) => a.id);
}

export function loadStudies() {
  const dir = path.join(REFERENCE_DIR, 'studies');
  if (!fs.existsSync(dir)) return [];
  return fs.readdirSync(dir)
    .filter((f) => f.endsWith('.md'))
    .map((f) => parseStudy(path.join(dir, f), f.replace(/\.md$/, '')))
    .sort((a, b) => a.title.localeCompare(b.title));
}

export function loadStudy(slug) {
  const p = path.join(REFERENCE_DIR, 'studies', `${slug}.md`);
  return fs.existsSync(p) ? parseStudy(p, slug) : null;
}

function parseStudy(filePath, slug) {
  let md = fs.readFileSync(filePath, 'utf8');
  // Optional YAML frontmatter. `added` records the day the study was published
  // (its feed date) — explicit, because the production build is a shallow clone
  // whose git history cannot date anything (see gitCreationDate).
  let front = {};
  const fm = md.match(/^---\n([\s\S]*?)\n---\n/);
  if (fm) {
    front = yaml.load(fm[1]) || {};
    md = md.slice(fm[0].length);
  }
  const titleMatch = md.match(/^#\s+(.+)$/m);
  const title = titleMatch ? titleMatch[1].trim() : slug;
  // Subtitle: a leading italic line just under the H1 (e.g. *A metrology study…*).
  const subMatch = md.match(/^#\s+.+\n+\*(.+?)\*\s*$/m);
  const subtitle = subMatch ? subMatch[1].trim() : null;
  // Strip H1 and the subtitle line from the rendered body — they become the header.
  let body = md.replace(/^#\s+.+\n/, '');
  if (subtitle) body = body.replace(/^\s*\*.+?\*\s*\n/, '');
  return { slug, title, subtitle, added: front.added ?? null, html: marked.parse(body) };
}

function hostOf(url) {
  try { return new URL(url).hostname.replace(/^www\./, ''); } catch { return url; }
}

// ----------------------------------------------------------------- load lines
// The load-line explorer runs the Koren plate-current equations in the browser. Its
// parameters are not typed into the page — they are parsed out of the corpus's own
// CC0 model files at build time, so the curves a visitor drags a load line across
// are drawn from the same numbers ngspice simulates the circuits with.
//
// A model .inc carries everything needed on two lines:
//   .subckt 6V6GT P G2 G1 K            -> node order tells triode from pentode
//   * fitted: MU=9.6 EX=1.5 KG1=... KG2=... KP=... KVB=30
// plus an "* Anchor (source): ..." header line naming the datasheet point it was
// fitted to. Rectifier diodes (.subckt … A K, PERV=…) have no grid and are skipped:
// there is no load line to draw.

const FITTED = /^\*\s*fitted:\s*(.+)$/m;
const SUBCKT = /^\.subckt\s+(\S+)\s+(.+)$/gm;
const ANCHOR = /^\*\s*Anchor\s*\(([^)]*)\):\s*(.+)$/m;

// One .inc file may define several .subckt blocks (the 7199's pentode and triode
// sections). Walk each .subckt with the *fitted line that follows it, so both
// sections reach the load-line explorer.
function parseModelFile(text, file) {
  const anchor = text.match(ANCHOR);
  const out = [];
  const re = /^\.subckt\s+(\S+)\s+(.+)$/gm;
  let m;
  while ((m = re.exec(text)) !== null) {
    // Bound the section to the next .subckt so a dual-section file (7199P then
    // 7199T) pairs each header with its own * fitted line, not the first one.
    const rest = text.slice(m.index);
    const next = rest.slice(m[0].length).search(/^\.subckt\s+/m);
    const section = next === -1 ? rest : rest.slice(0, m[0].length + next);
    const fit = section.match(FITTED);
    if (!fit) continue;
    const nodes = m[2].trim().split(/\s+/);
    const kind = nodes.length === 4 ? 'pentode' : nodes.length === 3 ? 'triode' : 'diode';
    if (kind === 'diode') continue;
    const params = {};
    for (const [, k, v] of fit[1].matchAll(/([A-Z0-9]+)=([-\d.eE+]+)/g)) {
      params[k.toLowerCase()] = Number(v);
    }
    if (!isFinite(params.kg1) || !isFinite(params.mu)) continue;
    if (kind === 'pentode' && !isFinite(params.kg2)) continue;
    out.push({
      name: m[1],
      kind,
      nodes,
      params,
      file,
      anchor: anchor ? anchor[2].trim() : null,
      anchorSource: anchor ? anchor[1].trim() : null,
    });
  }
  return out;
}

function resolveTubeRef(byName, modelName) {
  const upper = String(modelName).toUpperCase();
  if (byName.has(upper)) return byName.get(upper);
  // Dissimilar dual-section SPICE names (7199P / 7199T) share one reference page.
  for (const [name, ref] of byName) {
    if (upper.startsWith(name) && upper.length > name.length) return ref;
  }
  return null;
}

// Every amplifying tube model in models/, keyed for the explorer. Each is joined to
// its reference/tubes/<id>.yaml entry so the page can show the tube's role, its
// datasheet-sourced maximum ratings, and a link to its own page.
export function loadTubeModels() {
  const tubes = loadTubes();
  const byName = new Map(tubes.map((t) => [String(t.name).toUpperCase(), t]));
  return fs.readdirSync(MODELS_DIR)
    .filter((f) => f.endsWith('.inc'))
    .flatMap((f) => parseModelFile(fs.readFileSync(path.join(MODELS_DIR, f), 'utf8'), `models/${f}`))
    .map((m) => {
      const ref = resolveTubeRef(byName, m.name);
      // reference/tubes/5881.yaml carries `tube: 5881`, which js-yaml reads as a
      // number — force the slug back to text so the /reference/tubes/ link works.
      const slug = ref?.tube != null ? String(ref.tube) : m.name.toLowerCase();
      // Model headers append the datasheet URL to the anchor source; the page links
      // the sheet separately, so keep the citation prose on its own.
      const anchorSource = m.anchorSource ? m.anchorSource.split(/;\s*https?:/)[0].trim() : null;
      // Prefer a per-section anchor from the tube YAML when the bottle has two
      // fitted sections; otherwise the shared header anchor / YAML model.anchor.
      const sectionAnchor = Array.isArray(ref?.model?.sections)
        ? ref.model.sections.find((s) => String(s.subckt).toUpperCase() === m.name.toUpperCase())?.anchor
        : null;
      return {
        ...m,
        slug,
        anchorSource,
        // The tube's own reference entry writes the anchor in house notation
        // (→, µmho); the .inc header is plain ASCII for SPICE. Prefer the former.
        anchor: sectionAnchor ?? ref?.model?.anchor ?? m.anchor,
        role: ref?.role ?? null,
        limits: ref?.max_ratings?.limits ?? null,
        // Which rating system the sheet uses is recorded as a field on the tube
        // rather than inferred from the wording of its citation: GEC's KT66 sheet
        // heads its design-maximum column "design", and no phrase-match survives
        // that kind of variation.
        ratingSystem: ref?.max_ratings?.rating_system ?? null,
        ratingsSource: ref?.max_ratings?.source ?? null,
        ratingsSourceUrl: ref?.max_ratings?.source_url ?? null,
        usedIn: ref?.used_in ?? [],
      };
    })
    .sort((a, b) => (a.kind === b.kind
      ? a.name.localeCompare(b.name, 'en', { numeric: true })
      : a.kind.localeCompare(b.kind)));
}

// Output-stage presets, straight from reference/loadlines.yaml — the file
// pipeline/export_loadlines.py generates by reading each amp's netlist.cir and
// simulating it. Amp title and verification status are joined in from the corpus so
// a preset never claims more than the circuit itself does.
export function loadLoadlineStages() {
  const p = path.join(REFERENCE_DIR, 'loadlines.yaml');
  if (!fs.existsSync(p)) return [];
  const stages = yaml.load(fs.readFileSync(p, 'utf8')).stages || [];
  const amps = new Map(loadCorpus().map((a) => [a.id, a]));
  return stages.map((s) => {
    const amp = amps.get(s.amp) || null;
    return {
      ...s,
      display: displayId(s.amp),
      wattage: amp?.meta?.wattage ?? null,
    };
  });
}

export function loadGlossary() {
  const raw = fs.readFileSync(path.join(REFERENCE_DIR, 'glossary.yaml'), 'utf8');
  const terms = yaml.load(raw).terms || [];
  return [...terms].sort((a, b) => a.sort_key.localeCompare(b.sort_key, 'en'));
}

// ------------------------------------------------------------------ history lib
// The history tier (history/families/*.yaml) documents each amp *line* as a
// chronological chain of models — most of them not yet fully documented circuits.
// It renders the /history/ pages and feeds the lineage graph's ghost nodes. A model
// carries a documented circuit only where its circuit_ref names a real amps/ entry;
// everything else is a history-tier entry (an outline chip / "not yet documented"
// badge). Nothing is invented: eras, tubes, and prose come straight from the YAML.

// Compact designation for a chip label: the first token of a multi-designation
// string ("6G6 / 6G6-A" → "6G6", "5E6 / 5E6-A" → "5E6") so timeline chips stay tight.
//
// The separator is a SPACED slash, and only a spaced slash. Fender's files list two
// designations for one model that way; Vox's do not — "AC30/4", "AC30/6" and "AC1/15"
// are single model names that happen to contain a slash, and "AC30 (AC/30)" carries
// one inside a parenthesis. Splitting on any slash turned all three AC30 variants
// into an identical "AC30" chip and cut the fourth off mid-word as "AC30 (AC".
export function shortDesignation(desig) {
  return String(desig).split(/\s+\/\s+/)[0].trim();
}

// A model's own fragment id, stable against row order. The table used to number
// rows `m-0`, `m-1` … which meant inserting one newly researched model silently
// re-pointed every anchor below it — including the ones the lineage graph and any
// link carried off-site. The identity a model already owns is used instead: its
// circuit id where one exists (validate.py proves circuit_ref unique across the
// history tier), otherwise its designation slugged.
//
// Designations are NOT unique on their own. Three families list the same one twice
// — the two AA764 Champs, the two GA-40 Gibsons, the two 6161 Supros — because a
// factory kept a number across a revision the corpus treats as two models. Where
// that collides, the model's first production year separates them (`m-6161-1957`),
// and an ordinal is the last resort.
function slugDesignation(desig) {
  return String(desig).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
}

function assignAnchors(models) {
  const used = new Set();
  for (const m of models) {
    if (!m.documented) continue;
    m.anchor = `m-${m.ampId}`;
    used.add(m.anchor);
  }
  for (const m of models) {
    if (m.documented) continue;
    const base = `m-${slugDesignation(m.designation)}`;
    let a = base;
    if (used.has(a) && m.years?.start != null) a = `${base}-${m.years.start}`;
    for (let n = 2; used.has(a); n++) a = `${base}-${n}`;
    m.anchor = a;
    used.add(a);
  }
  return models;
}

// Load every family file, tag each model documented/ghost against the live corpus,
// and attach a slug + era span. Sorted by the first model's start year (oldest lines
// first) so the /history/ index and lineage lanes read chronologically.
//
// Documentation availability and factory comparison are two different facts and
// are carried as two different fields. `documented` says a circuit directory
// exists; `compared` is read from reference/source-reviews.yaml and from nowhere
// else — never from the directory existing, never from a voltage chart having rows. A family page that inferred one from the other put a check
// mark on four Marshall circuits whose own pages said draft.
export function loadHistory() {
  return cached('history', readHistory);
}

function readHistory() {
  if (!fs.existsSync(HISTORY_DIR)) return [];
  const byId = new Map(loadCorpus().map((a) => [a.id, a]));
  const fams = fs.readdirSync(HISTORY_DIR)
    .filter((f) => f.endsWith('.yaml'))
    .map((f) => {
      const fam = yaml.load(fs.readFileSync(path.join(HISTORY_DIR, f), 'utf8'));
      const slug = f.replace(/\.ya?ml$/, '');
      const models = assignAnchors((fam.models || []).map((m) => {
        const ref = m.circuit_ref ?? null;
        const documented = !!(ref && byId.has(ref));
        const compared = documented && Boolean(factoryComparison(ref));
        return {
          ...m,
          circuit_ref: ref,
          documented,
          compared,
          // One word for the three states the page has to keep apart, so a template
          // never has to recombine two booleans and get it wrong.
          tier: documented ? (compared ? 'compared' : 'documented') : 'history',
          ampId: documented ? ref : null,
          shortDesig: shortDesignation(m.designation),
          sources: m.sources || [],
        };
      }));
      const starts = models.map((m) => m.years?.start).filter((y) => y != null);
      const ends = models.map((m) => m.years?.end).filter((y) => y != null);
      return {
        slug,
        family: fam.family,
        title: fam.title,
        maker_style: fam.maker_style,
        summary: (fam.summary || '').trim(),
        notes: (fam.notes || '').trim(),
        models,
        documentedCount: models.filter((m) => m.documented).length,
        comparedCount: models.filter((m) => m.compared).length,
        eraStart: starts.length ? Math.min(...starts) : null,
        eraEnd: ends.length ? Math.max(...ends) : null,
      };
    });
  return fams.sort((a, b) =>
    (a.eraStart ?? 9999) - (b.eraStart ?? 9999) || a.slug.localeCompare(b.slug));
}

// ------------------------------------------------------- contribution routes
// Context-preserving links into the repository's existing issue forms. GitHub's
// issue-form prefill fills a field by its `id` in .github/ISSUE_TEMPLATE/*.yml, so
// these names are a contract with those files: `designation`/`style`/`why`/`sources`
// on wanted-circuit.yml, `circuit`/`kind`/`claim`/`source` on correction.yml.
//
// Two rules bind what may go in a query string here. Nothing is prefilled that is
// not already printed on the page the reader came from — the link carries page
// context, never anything the reader has not seen. And the reader's own finding is
// never written for them: every prefill ends at the blank line where their text
// starts. A prefill link only opens a form; GitHub still requires the reader to
// submit it, so ordinary navigation never files anything.
const ISSUE_NEW = `${GITHUB}/issues/new`;

// GitHub truncates a prefilled form silently past roughly 8 kB of URL. The longest
// per-model source block in the corpus is about 2 kB of description text, so the
// budget is generous — but it is enforced rather than assumed, and when it bites,
// the descriptions drop and the URLs stay, because a bare link is still checkable.
const PREFILL_BUDGET = 6000;

function sourceBlock(sources) {
  const full = (sources || []).map((s) => `- ${s.desc} — ${s.url}`).join('\n');
  if (full.length <= PREFILL_BUDGET) return full;
  return (sources || []).map((s) => `- ${s.url}`).join('\n');
}

function issueUrl(template, fields) {
  const q = new URLSearchParams({ template });
  for (const [k, v] of Object.entries(fields)) if (v) q.set(k, v);
  return `${ISSUE_NEW}?${q.toString()}`;
}

// "Suggest research for <designation>" — a history-tier model with no drawn
// circuit. Designation, the row's page URL and the citations already printed in
// that row go in; why it matters and what else to read do not.
export function wantedCircuitUrl({ designation, pageUrl, sources }) {
  const cited = sourceBlock(sources);
  return issueUrl('wanted-circuit.yml', {
    title: `Wanted: ${designation}`,
    designation,
    sources: cited
      ? `Already cited on ${pageUrl} for this model:\n${cited}\n\nOther published sources you would read from:\n`
      : `Published sources you would read from:\n`,
    why: `Requested from the Circuit Codex history page for this model: ${pageUrl}\n\nWhat this circuit adds:\n`,
  });
}

// "Report a correction for <circuit>" — a drawn circuit's own page. The circuit id
// and the page URL are the context; what is wrong and what it was checked against
// are the reader's to write, and the form's own dropdown stays unset rather than
// guessing which kind of error brought them here.
export function correctionUrl({ ampId, display, pageUrl }) {
  return issueUrl('correction.yml', {
    title: `Correction: ${display}`,
    circuit: ampId,
    claim: `Page: ${pageUrl}\n\nWhat it currently says:\n`,
  });
}

// "I built or measured this" — the build-report form with the circuit filled in.
export function buildReportUrl({ ampId, display }) {
  return issueUrl('build-report.yml', { title: `Build report: ${display}`, circuit: ampId });
}

// Open issues already mentioning a designation. Offered ahead of the new-request
// action so a reader joins an existing thread instead of opening its duplicate.
// The absence of a maintained model→issue mapping is not evidence that no issue
// exists, so this searches rather than asserting either way.
export function issueSearchUrl(designation) {
  const q = new URLSearchParams({ q: `is:issue state:open ${designation}` });
  return `${GITHUB}/issues?${q.toString()}`;
}

// Reverse lookup: circuit id → the history family that documents it (title + slug),
// for the amp page's "Family line" link. Built once from loadHistory(); a documented
// circuit belongs to exactly one family (validate.py enforces uniqueness).
export function circuitFamilyMap() {
  const map = new Map();
  for (const fam of loadHistory()) {
    for (const m of fam.models) {
      if (m.documented && !map.has(m.ampId)) {
        map.set(m.ampId, { slug: fam.slug, title: fam.title, family: fam.family });
      }
    }
  }
  return map;
}

// --------------------------------------------------------- corpus by family
// The homepage grid is grouped by the amp line each circuit belongs to. The
// grouping key is the history family that documents the circuit — a reverse
// lookup through the family files' circuit_refs — so a circuit and its line
// carry the same name on both pages. A circuit no family file claims yet falls
// back to its own meta.family era string, so a newly added amp always lands
// under a heading rather than disappearing.
//
// Groups run oldest era first — the tweed lines, then blackface, then the British
// circuits — ranked by the earliest era style in the group and, on a tie, by the
// earliest year. Everything comes from the data; no list of amps or families is
// written down here.
//
// The order below IS meta.family's controlled vocabulary (docs/schema.md), in the
// order that enum declares, which already runs oldest first. It is written out
// rather than inferred so that a value the schema does not define sorts last and
// loudly instead of silently landing mid-list; ERA_STYLES must be kept in step with
// the schema enum. (It previously listed brown, brownface and silverface — none of
// which the schema defines, so they could never match — while omitting vox, which
// it does.)
const ERA_STYLES = ['tweed', 'blackface', 'british', 'vox', 'boutique', 'other'];

// "other" is the enum's catch-all for a circuit whose cosmetic era the vocabulary
// has no word for — the 6G3 brown Deluxe is the corpus's one case. It is a
// placeholder, not an era name, so it ranks but never captions a group.
const ERA_STYLE_PLACEHOLDER = 'other';

function eraRank(style) {
  const i = ERA_STYLES.indexOf(String(style || '').toLowerCase());
  return i === -1 ? ERA_STYLES.length : i;
}

export function corpusByFamily() {
  const famOf = circuitFamilyMap();
  const groups = new Map();
  for (const amp of loadCorpus()) {
    const fam = famOf.get(amp.id) || null;
    const style = amp.meta.family || 'other';
    const key = fam ? `history:${fam.slug}` : `era:${style}`;
    if (!groups.has(key)) {
      groups.set(key, {
        key,
        // a circuit no history family links: name the group, not the raw enum value
        title: fam ? fam.title
          : style === ERA_STYLE_PLACEHOLDER ? 'Other circuits'
          : `Other ${style[0].toUpperCase()}${style.slice(1)} circuits`,
        href: fam ? `/history/${fam.slug}/` : null,
        inHistory: !!fam,
        amps: [],
      });
    }
    groups.get(key).amps.push(amp);
  }
  return [...groups.values()]
    .map((g) => {
      const starts = g.amps.map((a) => a.meta.era?.start).filter((y) => y != null);
      const ends = g.amps.map((a) => a.meta.era?.end).filter((y) => y != null);
      return {
        ...g,
        amps: [...g.amps].sort((a, b) =>
          (a.meta.era?.start ?? 0) - (b.meta.era?.start ?? 0) || a.id.localeCompare(b.id)),
        styles: [...new Set(g.amps.map((a) => a.meta.family)
          .filter((s) => s && s !== ERA_STYLE_PLACEHOLDER))],
        rank: Math.min(...g.amps.map((a) => eraRank(a.meta.family))),
        eraStart: starts.length ? Math.min(...starts) : null,
        eraEnd: ends.length ? Math.max(...ends) : null,
      };
    })
    .sort((a, b) => a.rank - b.rank
      || (a.eraStart ?? 9999) - (b.eraStart ?? 9999)
      || a.title.localeCompare(b.title));
}

// Split a pd_basis string ("pd-outright (published 1920)") into its leading
// controlled-vocabulary token and the human-readable remainder.
export function pdBasis(str) {
  if (!str) return { token: null, rest: '' };
  const token = str.split(/\s/)[0];
  const rest = str.slice(token.length).replace(/^[\s—–-]+/, '').trim();
  return { token, rest };
}

// -------------------------------------------------------------- tone-stack lib
// The tone-stack lab (/reference/guides/tone-stack-lab/) plots the frequency
// response of the passive control networks the corpus documents. No component
// value is written here: each preset names the reference designators, and the
// values are read out of that circuit's own bom.yaml at build time — so a curve
// on the page cannot drift away from the parts list it claims to plot.
//
// `drive` records how the network is fed, because it changes the answer. A
// cathode follower presents roughly 1/gm; a plate presents rp ∥ its plate load,
// with rp = µ/gm. Both figures come from the driving tube's published
// small-signal data in reference/tubes/*.yaml, never from a guess.

const SI_MULT = { p: 1e-12, n: 1e-9, 'µ': 1e-6, u: 1e-6, k: 1e3, M: 1e6 };

// "56 kΩ · ½ W" → 56000 · "0.02 µF · 400 V" → 2e-8 · "250 kΩ-A" → 250000.
export function componentValue(str) {
  const m = String(str).match(/([\d.]+)\s*(p|n|µ|u|k|M)?\s*(F|Ω)/u);
  if (!m) throw new Error(`tone-stack lab: cannot read a component value from "${str}"`);
  return parseFloat(m[1]) * (m[2] ? SI_MULT[m[2]] : 1);
}

// µ and gm as the tube's datasheet-anchor line records them, in SI units.
function tubeSmallSignal(tubeId) {
  const tube = loadTubes().find((t) => String(t.tube) === tubeId);
  const anchor = String(tube?.model?.anchor || '');
  const gm = /gm=([\d.]+)\s*µmho/.exec(anchor);
  const mu = /µ=([\d.]+)/.exec(anchor);
  if (!gm || !mu) throw new Error(`tone-stack lab: no small-signal anchor for ${tubeId}`);
  return { gm: parseFloat(gm[1]) * 1e-6, mu: parseFloat(mu[1]) };
}

// One entry per tone stack the corpus documents completely enough to plot.
// `refs` are reference designators in that amp's bom.yaml; `drive` and `load`
// name the stage feeding the network and the resistance hanging off its output.
// `wiring` names which of the two stack wirings the amp's own schematic draws —
// 'ladder' (the published-sheet form: treble-wiper-only output, bass rheostat,
// mid cap into the mid wiper) or 'joined' (the textbook form: wipers joined at
// one output node). Both are documented in site/src/lib/tonestack.js, and
// pipeline/check_tonestack_wiring.py asserts each drawing against the wiring
// its preset claims.
//
// This table is deliberately not generated. Every entry is a claim about how one
// circuit is wired — which part is the slope resistor, whether the middle leg is a
// pot or a fixed bleed, what drives the network — and those claims are read off the
// amp's own parts list and its recorded topology.tone_stack, not inferred. A circuit
// is listed only where its stack is one of the networks tonestack.js actually
// solves. Circuits that carry a tone control and are still absent from this table
// are named on the guide page, which derives them from the corpus and sorts them
// into four groups — so that paragraph stays true as the archive grows. No count
// is repeated here, because a number written into a comment goes stale the first
// time a circuit lands and nobody notices. The notes below say why each of the
// long-standing absentees is absent; they are reasons, not a census:
//
//   ac15   topology.tone_stack: top-cut — a cap and pot across the two phase-inverter
//          outputs, a differential cut with no counterpart here. Not a variant of the
//          single-knob network; it would need its own model.
//   ac30   the AC15's differential Top Cut again (250 kΩ and 0.0047 µF across the two
//          inverter outputs). The sheet this page documents is the AC30/6 Normal
//          circuit, which has no Top Boost; the Cut is its only tone control.
//   5d3    single-knob, but with a 500 pF treble path alongside the cut capacitor.
//   6g3    two single-knob controls, each with the same extra treble path.
//   5e3    single-knob blend inside the interactive volume pair: the volumes are fed
//          on their wipers, the tone pot runs from the instrument volume's wiper
//          through 500 pF and to ground through 0.005 µF, and its wiper sits on the
//          V2A grid line the volumes' end lugs feed (F-EE, both pages; V1 audit
//          2026-10-03). No single-stage drive, so this solver's model does not apply.
//   5f10   single-knob blend, not a cut: the tone pot's wiper sits on the volume's
//          input, one end bleeds to ground through 0.005 µF and the other reaches
//          the volume wiper through 500 pF (F-EF, both pages; V1 audit 2026-10-03).
//   6g2    the 5F10's blend, not a cut: the same tone-pot wiring, the coupler on the
//          volume's top lug and the tone wiper, 0.005 µF to ground and 500 pF to the
//          volume wiper (H-FA, both pages; V1 audit 2026-10-03).
//   5f2a   the 5F10's blend, not a cut: the coupler on the volume's top lug and the
//          tone wiper, 0.005 µF to ground and 500 pF to the volume wiper (K-EG, both
//          pages; read 2026-10-02 and again 2026-12-09). Until then it was this lab's
//          plotted single-knob preset, solved as a rheostat cut it is not.
//
// Adding one is cheap once the wiring is known; publishing a curve for a network
// that is not the circuit's own is not recoverable.
const TONE_STACK_SPECS = [
  {
    id: '5f6', kind: 'fmv', wiring: 'ladder',
    blurb: 'The first Fender three-knob stack, plotted as the 5F6 sheet draws it: the output is the treble wiper alone, the bass pot is a rheostat in the ladder, and the middle capacitor feeds the middle pot\'s wiper.',
    drive: { kind: 'cathode-follower', tube: '12ax7' },
    load: 'RGA',
    refs: { slope: 'RSL', trebleCap: 'C5', treblePot: 'VR3', bassCap: 'C6', bassPot: 'VR4', midCap: 'C7', midPot: 'VR5' },
    midLeg: { kind: 'series', ref: 'VR6' },
    note: 'The 5F6 returns the middle control\'s foot to ground through the 5 kΩ presence pot instead of straight to ground — the arrangement the 5F6-A moved to the phase-inverter tail. The curve is plotted with Presence at the end of its travel that leaves no resistance in the leg; winding it up adds up to 5 kΩ under the middle control and lifts the notch a little.',
  },
  {
    id: '5f6a', kind: 'fmv', wiring: 'ladder',
    blurb: 'The tweed Bassman network — the three-knob stack every later lead amp is measured against, plotted as the 5F6-A sheet draws it: treble-wiper output, bass rheostat in the ladder, middle capacitor into the middle pot\'s wiper.',
    drive: { kind: 'cathode-follower', tube: '12ax7' },
    load: 'RGA',
    refs: { slope: 'RSL', trebleCap: 'C4', treblePot: 'VR3', bassCap: 'C5', bassPot: 'VR4', midCap: 'C5b', midPot: 'VR5' },
    note: 'The parts list records one 0.02 µF value covering both the bass and the mid position; both are plotted at it. Unlike the 5F6, the middle pot\'s foot runs straight to ground — the presence control moved to the phase-inverter tail.',
  },
  {
    id: '5f8a', kind: 'fmv', wiring: 'ladder',
    blurb: 'The Bassman ladder as the high-power tweed Twin draws it — the same network, the same values and the same cathode-follower drive, on four output bottles instead of two.',
    drive: { kind: 'cathode-follower', tube: '12ax7' },
    load: 'RGA',
    refs: { slope: 'RSL', trebleCap: 'C4', treblePot: 'VR3', bassCap: 'C5', bassPot: 'VR4', midCap: 'C5b', midPot: 'VR5' },
    note: 'Part for part the 5F6-A network, down to the single 0.02 µF value the parts list records for both the bass and the mid position. Like the 5F6-A and unlike the 5F6, the middle pot\'s foot runs straight to ground: this circuit\'s presence control sits at the phase-inverter tail instead.',
  },
  {
    id: 'jtm45', kind: 'fmv', wiring: 'ladder',
    blurb: 'The Marshall drawing specifies a 270 pF treble capacitor and 0.02 µF bass and middle capacitors. Plotted as drawn: treble-wiper output, bass rheostat, mid cap into the middle pot\'s wiper.',
    drive: { kind: 'cathode-follower', tube: '12ax7' },
    load: 'RGA',
    refs: { slope: 'RSL', trebleCap: 'C4', treblePot: 'VR3', bassCap: 'C5', bassPot: 'VR4', midCap: 'C6', midPot: 'VR5' },
  },
  {
    id: 'jtm100', kind: 'fmv', wiring: 'ladder',
    blurb: 'Like the JTM45, the 100-watt head uses a 270 pF treble capacitor and 0.02 µF bass and middle capacitors. Plotted as the 100 W drawing wires it: treble-wiper output, bass rheostat, mid cap into the middle pot\'s wiper.',
    drive: { kind: 'cathode-follower', tube: '12ax7' },
    load: 'RGA',
    refs: { slope: 'RSL', trebleCap: 'C4', treblePot: 'VR3', bassCap: 'C5', bassPot: 'VR4', midCap: 'C6', midPot: 'VR5' },
  },
  {
    id: 'm1987', kind: 'fmv', wiring: 'ladder',
    blurb: 'The British lead variant: a 33 kΩ slope resistor and a 500 pF treble cap move the whole curve. Plotted as the Unicord drawing wires it — the same ladder as the JTM45.',
    drive: { kind: 'cathode-follower', tube: '12ax7' },
    load: 'RGA',
    refs: { slope: 'RSL', trebleCap: 'C8', treblePot: 'VR3', bassCap: 'C9', bassPot: 'VR4', midCap: 'C10', midPot: 'VR5' },
  },
  {
    id: 'm1959', kind: 'fmv', wiring: 'ladder',
    blurb: 'The 100 W Super Lead carries the same stack as the 50 W head, component for component and wire for wire — the difference between the two amplifiers is downstream of this network, not in it.',
    drive: { kind: 'cathode-follower', tube: '12ax7' },
    load: 'RGA',
    refs: { slope: 'RSL', trebleCap: 'C8', treblePot: 'VR3', bassCap: 'C9', bassPot: 'VR4', midCap: 'C10', midPot: 'VR5' },
  },
  {
    id: 'm2204', kind: 'fmv', wiring: 'ladder',
    blurb: 'The master-volume head keeps the M1987\'s ladder with three changed parts: a 470 pF treble capacitor instead of 500 pF, a 220 kΩ treble control instead of 250 kΩ, and a 22 kΩ middle control instead of 25 kΩ. The output feeds a master volume rather than the phase inverter directly.',
    drive: { kind: 'cathode-follower', tube: '12ax7' },
    load: 'VR2',
    refs: { slope: 'R15', trebleCap: 'C10', treblePot: 'VR3', bassCap: 'C11', bassPot: 'VR5', midCap: 'C12', midPot: 'VR4' },
    note: 'The stack\'s output reaches the master volume through the panel link the drawing carries in the R14 position, so the control that loads this network is the 1 MΩ master volume.',
  },
  {
    id: 'dr103', kind: 'fmv', wiring: 'ladder',
    blurb: 'The Hiwatt-style four-input head draws the same ladder as the Marshall presets, on very different parts: a 100 pF treble capacitor, 0.047 µF bass and middle capacitors, a 470 kΩ bass control and a 22 kΩ middle control. Plotted as the S/N 903 drawing wires it: treble-wiper output, bass rheostat, mid capacitor into the middle pot\'s wiper.',
    drive: { kind: 'cathode-follower', tube: '12ax7' },
    // The treble wiper leaves through RTM into the master volume's top lug; the
    // master's other end is grounded and its wiper feeds the next grid, so the
    // stack sees RTM and the whole master track in series wherever the master
    // is set.
    load: ['RTM', 'VR6'],
    refs: { slope: 'RSL', trebleCap: 'C4', treblePot: 'VR3', bassCap: 'C5', bassPot: 'VR4', midCap: 'C6', midPot: 'VR5' },
    note: 'The output leaves the treble wiper through a 220 kΩ resistor into the top of the 470 kΩ master volume, so the stack is loaded by the two in series wherever the master is set. The values are those of the drawing taken from one amplifier, serial number 903. The early-1970s wiring diagram letters different controls — a 500 kΩ bass, a 250 kΩ treble and master volume and a 100 kΩ middle — variation within the era, recorded on the circuit page rather than merged here.',
  },
  {
    id: '5f4', kind: 'split', wiring: 'split',
    blurb: 'The tweed Super\'s tone circuit as the 5F4 sheet draws it — not a two-knob cut of the Bassman ladder but a different network: treble on a 250 pF divider with its cold end bled to ground through 0.01 µF, bass on a 0.1 µF-coupled chain injected into the bass pot\'s wiper, the two recombined through 220 kΩ at the phase inverter\'s grid.',
    drive: { kind: 'cathode-follower', tube: '12ax7' },
    refs: { trebleCap: 'C5', treblePot: 'VR3', trebleShuntCap: 'C6', bassCoupler: 'C16', bassShunt: 'RSH', bassSeries: 'RSL', bassPot: 'VR4', bassLegCap: 'C7', outSeries: 'RSR' },
    note: 'The stack output runs straight into the phase inverter\'s grid — no coupling capacitor and no grid-leak resistor load it, so no load resistor is entered here. The 4.7 MΩ feedback resistor returning to the bass branch is not modelled; it is large beside every impedance in the network.',
  },
  {
    // The board is drawn twice, once per channel, part for part; channel 1 is
    // plotted and channel 2 is held in TONE_STACK_GATE_EXTRAS.
    id: 'b15n', kind: 'james', wiring: 'james', channel: 'channel 1',
    blurb: 'The Ampeg bass amp\'s printed tone board — a different two-knob network from the Fender and Marshall stacks. Bass and treble ride separate paths: 220 kΩ into a 1 MΩ bass pot with a capacitor across each half of its track, and 470 pF into a 1 MΩ treble pot with 0.0047 µF below it. A 120 kΩ resistor joins the two wipers, and the treble wiper is the output. There is no slope resistor and no middle leg.',
    // V1's second triode, whose 2.2 kΩ cathode resistor the drawing leaves
    // unbypassed, feeding the board through its own 0.1 µF coupler.
    drive: { kind: 'plate', tube: '6sl7gt', plateLoad: 'R15', cathode: 'R16' },
    load: 'R18',
    refs: { coupler: 'C10', bassSeries: 'RTA1', bassPot: 'VR2', bassTopCap: 'CTA1', bassFootCap: 'CTA2', bassFoot: 'RTA2', link: 'R17', trebleCap: 'CTA3', treblePot: 'VR3', trebleFootCap: 'CTA4' },
    note: 'The board leaves through the 270 kΩ mixing resistor R18 into the driver grid, which the 10 kΩ feedback resistor R40 ties to the output transformer\'s speaker winding. That node is entered as ground, so the board is loaded by R18 alone; the feedback signal and the other channel\'s board, which also arrive there, are outside this plot. Channel 2 carries an identical board.',
  },
  {
    id: 'aa763-dr', kind: 'tb', wiring: 'ladder',
    blurb: 'The blackface AA763 two-knob stack, fed from a plate rather than a follower — the normal channel, plotted as the J-FC sheet wires it: treble-wiper output, a bass rheostat above the fixed 6.8 kΩ leg, and a 0.033 µF middle-leg capacitor (AB763 later changed it to 0.047 µF). The vibrato channel draws the identical network.',
    drive: { kind: 'plate', tube: '12ax7', plateLoad: 'RLN1' },
    load: 'VRVN',
    refs: { slope: 'RSN', trebleCap: 'CTN', treblePot: 'VRTN', bassCap: 'CBN', bassPot: 'VRBN', midCap: 'CBN2' },
    midLeg: { kind: 'fixed', ref: 'RSLN' },
  },
  {
    id: 'ab763', kind: 'tb', wiring: 'ladder',
    blurb: 'The blackface two-knob stack, fed from a plate rather than a follower — the normal channel, plotted as the AB763 sheet wires it: treble-wiper output and a bass rheostat above the fixed 6.8 kΩ leg. The vibrato channel draws the identical network.',
    drive: { kind: 'plate', tube: '12ax7', plateLoad: 'RLN1' },
    load: 'VRVN',
    refs: { slope: 'RSN', trebleCap: 'CTN', treblePot: 'VRTN', bassCap: 'CBN', bassPot: 'VRBN', midCap: 'CBN2' },
    midLeg: { kind: 'fixed', ref: 'RSLN' },
  },
  {
    id: 'aa763-tremolux', kind: 'tb', wiring: 'ladder', channel: 'normal',
    blurb: 'The blackface Tremolux\'s two-knob stack, fed from a 7025 plate — the Normal channel, plotted as the AA763 sheet wires it: treble-wiper output, bass rheostat, and a fixed 6.8 kΩ mid resistor. The Vibrato channel draws the identical network, part for part.',
    drive: { kind: 'plate', tube: '12ax7', plateLoad: 'RLN1' },
    load: 'VRVN',
    refs: { slope: 'RSN', trebleCap: 'CTN', treblePot: 'VRTN', bassCap: 'CBN', bassPot: 'VRBN', midCap: 'CBN2' },
    midLeg: { kind: 'fixed', ref: 'RSLN' },
    note: 'Both channels carry identical parts, so this preset plots the Normal channel; the Vibrato channel is held by the wiring check below.',
  },
  {
    id: 'aa964', kind: 'tb', wiring: 'ladder',
    blurb: 'The blackface Princeton\'s two-knob stack — 100 kΩ slope, 250 pF treble, 6.8 kΩ bleed — plotted as the AA964 sheet wires it: the output is the treble wiper alone and the bass pot is a rheostat above the fixed leg.',
    drive: { kind: 'plate', tube: '12ax7', plateLoad: 'RL1A' },
    load: 'VRV',
    refs: { slope: 'RS', trebleCap: 'CT', treblePot: 'VRT', bassCap: 'CB1', bassPot: 'VRB', midCap: 'CB2' },
    midLeg: { kind: 'fixed', ref: 'RBL' },
  },
  {
    id: 'aa1164', kind: 'tb', wiring: 'ladder',
    blurb: 'The Princeton Reverb keeps the same two-knob network its non-reverb sibling uses, wire for wire — the AA1164 sheet draws the same ladder as the AA964: treble-wiper output, bass rheostat, 6.8 kΩ fixed leg. Adding the tank changed what feeds the stack, not the stack.',
    drive: { kind: 'plate', tube: '12ax7', plateLoad: 'RLN1' },
    load: 'VRVOL',
    refs: { slope: 'RS', trebleCap: 'CT', treblePot: 'VRT', bassCap: 'CB1', bassPot: 'VRB', midCap: 'CB2' },
    midLeg: { kind: 'fixed', ref: 'RSL' },
  },
  {
    id: 'aa764', kind: 'tb', wiring: 'ladder',
    blurb: 'The blackface Champ\'s two-knob stack — the same ladder the Princeton presets solve, with a 15 kΩ fixed leg and a 0.047 µF mid capacitor — plotted as the AA764 sheet wires it: treble-wiper output, bass rheostat.',
    drive: { kind: 'plate', tube: '12ax7', plateLoad: 'R4' },
    load: 'VR1',
    refs: { slope: 'R6', trebleCap: 'C2', treblePot: 'VR2', bassCap: 'C3', bassPot: 'VR3', midCap: 'C4' },
    midLeg: { kind: 'fixed', ref: 'R7' },
  },
  {
    id: 'ab165', kind: 'tb', wiring: 'ladder',
    blurb: 'The blackface Bassman\'s two-knob stack, plotted from the Normal channel as the AB165 sheet wires it: treble-wiper output, bass rheostat, 6.8 kΩ fixed leg. The bass-instrument channel is the same ladder with a 330 pF treble cap and an 8.2 kΩ foot — gated against that drawing, not plotted twice.',
    drive: { kind: 'plate', tube: '12ax7', plateLoad: 'RLN1' },
    load: 'VRVN',
    refs: { slope: 'RSN', trebleCap: 'CTN', treblePot: 'VRTN', bassCap: 'CBN', bassPot: 'VRBN', midCap: 'CBN2' },
    midLeg: { kind: 'fixed', ref: 'RSLN' },
    note: 'The Bassman sheet draws this network twice. This preset is the Normal channel; the bass-instrument channel\'s different part values are held by the wiring gate rather than plotted as a second curve.',
  },
  {
    id: 'ab763-twin', kind: 'fmv', wiring: 'ladder',
    blurb: 'The Twin Reverb\'s three-knob stack, fed from a plate rather than a follower — the Normal channel, plotted as the AB763 Twin sheet wires it: treble-wiper output, bass rheostat, mid capacitor into a 10 kΩ middle pot. The Vibrato channel draws the identical network, part for part.',
    drive: { kind: 'plate', tube: '12ax7', plateLoad: 'RLN1' },
    load: 'VRVN',
    refs: { slope: 'RSN', trebleCap: 'CTN', treblePot: 'VRTN', bassCap: 'CBN', bassPot: 'VRBN', midCap: 'CBN2', midPot: 'VRMN' },
    note: 'Both channels are identical, so the curve is the Normal channel\'s and does not need a second preset. The Vibrato channel stays in the wiring gate so a later drawing change cannot silently desync them.',
  },
  {
    id: 'ab763-super', kind: 'fmv', wiring: 'ladder', channel: 'vibrato',
    blurb: 'The Super Reverb Vibrato channel\'s three-knob stack, plotted as the Super Reverb sheet wires it: treble-wiper output, bass rheostat, mid capacitor into a 10 kΩ middle pot — the same Middle value the Twin Reverb preset carries. What is unusual here is not the pot but its neighbour: the Normal channel on this same amp puts a fixed 6.8 kΩ bleed resistor in that leg, so one chassis carries both a three-knob and a two-knob ladder. That Normal channel is gated, not plotted, below.',
    drive: { kind: 'plate', tube: '12ax7', plateLoad: 'RLV1' },
    load: 'VRVV',
    refs: { slope: 'RSV', trebleCap: 'CTV', treblePot: 'VRTV', bassCap: 'CBV', bassPot: 'VRBV', midCap: 'CBV2', midPot: 'VRMV' },
  },
  {
    id: 'ga40', kind: 'single-knob', wiring: 'treble-cut',
    blurb: 'The same one-knob cut as the tweed control — a capacitor and a rheostat bleeding treble to ground — in a different place. Gibson put it after the preamp, on the plate of the phase inverter\'s first half: 0.005 µF and a 1 MΩ pot whose wiper is grounded. The inverter\'s second half takes its signal from the first half\'s output, so the one control shapes both output valves.',
    drive: { kind: 'plate', tube: '12ax7', plateLoad: 'RL4A' },
    // The first output grid's return is the paraphase divider, RPA over RPB to
    // ground; the inverted half's grid sits on the tap and draws no current.
    load: ['RPA', 'RPB'],
    omits: ['CC1'],
    refs: { tonePot: 'VR3', cutCap: 'CT1' },
    note: 'The control\'s signal node is the inverter plate, which reaches the first output valve\'s grid through a 0.02 µF coupler; that grid returns to ground through the paraphase divider, 470 kΩ over 7.5 kΩ, which is the load entered here. The drawing prints no taper for the Tone pot.',
  },
  {
    id: 'aa763-deluxe', kind: 'tb', wiring: 'ladder',
    blurb: 'The non-reverb blackface Deluxe two-knob stack, plotted from the normal channel as the AA763 (I-FC) sheet wires it: treble-wiper output, bass rheostat above the 6.8 kΩ fixed leg, and a 0.033 µF middle-leg capacitor instead of the Deluxe Reverb\'s 0.047 µF. The vibrato channel draws the identical network.',
    drive: { kind: 'plate', tube: '12ax7', plateLoad: 'RLN1' },
    load: 'VRVN',
    refs: { slope: 'RSN', trebleCap: 'CTN', treblePot: 'VRTN', bassCap: 'CBN', bassPot: 'VRBN', midCap: 'CBN2' },
    midLeg: { kind: 'fixed', ref: 'RSLN' },
  },
];

// Read but not plotted: multi-knob tone networks the wiring gate asserts that
// the lab does not (yet) carry as a preset. pipeline/check_tonestack_wiring.py
// reads this table alongside TONE_STACK_SPECS, so every drawing the corpus
// claims to have read at lug level is walked by the same gate — and the refs
// live here, beside the preset table, so the two cannot drift apart.
//
//   ab763 vibrato — the AB763 draws its two-knob ladder twice; the preset
//     solves the normal channel, and this entry keeps the vibrato channel gated.
//   ab165 bass instrument — the preset plots the Normal channel; this channel
//     is the same ladder with different part values (330 pF / 8.2 kΩ).
//   ab763-twin vibrato — the preset plots the Normal channel; this channel is
//     identical part for part and stays gated so a later drawing change cannot
//     silently desync them.
//   ab763-super normal — the preset plots the Vibrato channel's genuine
//     three-knob network; the Normal channel is the plain two-knob ladder
//     (a different kind, not a duplicate) and stays gated here.
//   aa764-vibro — the Vibro Champ's audio path (including the tone stack) is
//     component-for-component identical to the plain aa764 preset (same
//     refs, same values); this entry keeps its own schematic gated so a later
//     drawing change to either sibling cannot silently desync them.
//   b15n channel 2 — the preset plots channel 1's tone board; channel 2's is
//     identical part for part and stays gated so the two cannot drift apart.
// eslint-disable-next-line no-unused-vars -- read by pipeline/check_tonestack_wiring.py
const TONE_STACK_GATE_EXTRAS = [
  {
    id: 'aa763-dr', kind: 'tb', wiring: 'ladder', channel: 'vibrato',
    refs: { slope: 'RSV', trebleCap: 'CTV', treblePot: 'VRTV', bassCap: 'CBV', bassPot: 'VRBV', midCap: 'CBV2' },
    midLeg: { kind: 'fixed', ref: 'RSLV' },
  },
  {
    id: 'ab763', kind: 'tb', wiring: 'ladder', channel: 'vibrato',
    refs: { slope: 'RSV', trebleCap: 'CTV', treblePot: 'VRTV', bassCap: 'CBV', bassPot: 'VRBV', midCap: 'CBV2' },
    midLeg: { kind: 'fixed', ref: 'RSLV' },
  },
  {
    id: 'aa763-tremolux', kind: 'tb', wiring: 'ladder', channel: 'vibrato',
    refs: { slope: 'RSV', trebleCap: 'CTV', treblePot: 'VRTV', bassCap: 'CBV', bassPot: 'VRBV', midCap: 'CBV2' },
    midLeg: { kind: 'fixed', ref: 'RSLV' },
  },
  {
    id: 'ab165', kind: 'tb', wiring: 'ladder', channel: 'bass instrument',
    refs: { slope: 'RSB', trebleCap: 'CTB', treblePot: 'VRTB', bassCap: 'CBB', bassPot: 'VRBB', midCap: 'CBB2' },
    midLeg: { kind: 'fixed', ref: 'RSLB' },
  },
  {
    id: 'ab763-twin', kind: 'fmv', wiring: 'ladder', channel: 'vibrato',
    refs: { slope: 'RSV', trebleCap: 'CTV', treblePot: 'VRTV', bassCap: 'CBV', bassPot: 'VRBV', midCap: 'CBV2', midPot: 'VRMV' },
  },
  {
    id: 'ab763-super', kind: 'tb', wiring: 'ladder', channel: 'normal',
    refs: { slope: 'RSN', trebleCap: 'CTN', treblePot: 'VRTN', bassCap: 'CBN', bassPot: 'VRBN', midCap: 'CBN2' },
    midLeg: { kind: 'fixed', ref: 'RSLN' },
  },
  {
    id: 'aa764-vibro', kind: 'tb', wiring: 'ladder',
    refs: { slope: 'R6', trebleCap: 'C2', treblePot: 'VR2', bassCap: 'C3', bassPot: 'VR3', midCap: 'C4' },
    midLeg: { kind: 'fixed', ref: 'R7' },
  },
  {
    id: 'aa864-bassman', kind: 'tb', wiring: 'ladder', channel: 'normal',
    refs: { slope: 'RSN', trebleCap: 'CTN', treblePot: 'VRTN', bassCap: 'CBN', bassPot: 'VRBN', midCap: 'CBN2' },
    midLeg: { kind: 'fixed', ref: 'RSLN' },
  },
  {
    id: '5e4a', kind: 'split', wiring: 'split',
    refs: { trebleCap: 'C5', treblePot: 'VR3', trebleShuntCap: 'C6', bassCoupler: 'C16', bassShunt: 'RSH', bassSeries: 'RSL', bassPot: 'VR4', bassLegCap: 'C7', outSeries: 'RSR' },
  },
  {
    // The 5E6-A draws the 5F4's split network off its cathode follower, with
    // 220 kOhm where the 5F4 has 100 kOhm in the bass branch and a 10 MOhm
    // return to the gain stage's grid. Wiring-only: the layout page's 47 pF
    // across the Treble control is not an element the solver models.
    id: '5e6a', kind: 'split', wiring: 'split',
    refs: { trebleCap: 'C4', treblePot: 'VR3', trebleShuntCap: 'C7', bassCoupler: 'C3', bassShunt: 'RBL', bassSeries: 'RTS', bassPot: 'VR4', bassLegCap: 'CBS', outSeries: 'RTO' },
  },
  {
    // The 5E8-A draws the same split network off its cathode follower as the
    // 5E6-A (both drawing code A-EE), with 220 kOhm in the bass branch and a
    // 10 MOhm return to V3A's grid. Wiring-only: the layout page's 47 pF
    // across the Treble control is not an element the solver models.
    id: '5e8a', kind: 'split', wiring: 'split',
    refs: { trebleCap: 'C4', treblePot: 'VR3', trebleShuntCap: 'C7', bassCoupler: 'C3', bassShunt: 'RBL', bassSeries: 'RTS', bassPot: 'VR4', bassLegCap: 'CBS', outSeries: 'RTO' },
  },
  {
    id: '5e5a', kind: 'split', wiring: 'split',
    refs: { trebleCap: 'C8', treblePot: 'VR4', trebleShuntCap: 'C7', bassCoupler: 'C14', bassShunt: 'RSH', bassSeries: 'RSL', bassPot: 'VR3', bassLegCap: 'C15', outSeries: 'RSR' },
  },
  {
    // Wiring-only, and it must stay that way until the solver grows an element
    // for it: the ladder tonestack.js models has no resistor between the treble
    // capacitor and the treble pot, and this channel's drawing has one. The
    // AA864 drawing letters 220 kOhm there, above a 50 kOhm Treble pot.
    id: 'aa864-bassman', kind: 'tb', wiring: 'ladder', channel: 'bass instrument',
    refs: { slope: 'RSB1', trebleCap: 'CTB', trebleSeries: 'RTB', treblePot: 'VRTB', bassCap: 'CBB1', bassPot: 'VRBB', midCap: 'CBB2' },
    midLeg: { kind: 'ground' },
  },
  {
    // The B-15N's second tone board (P.E.C. 250762-1), part for part the
    // plotted channel 1's.
    id: 'b15n', kind: 'james', wiring: 'james', channel: 'channel 2',
    refs: { coupler: 'C8', bassSeries: 'RTB1', bassPot: 'VR5', bassTopCap: 'CTB1', bassFootCap: 'CTB2', bassFoot: 'RTB2', link: 'R21', trebleCap: 'CTB3', treblePot: 'VR6', trebleFootCap: 'CTB4' },
  },
  // Single-knob cuts: a capacitor and a rheostat bleeding treble to ground.
  // GA-40 is a plotted preset and is walked from TONE_STACK_SPECS; the 6161
  // below draws the same branch and is held here at lug level. (The 5F2-A,
  // plotted with this model until 2026-12, draws a blend.)
  {
    // The 6161 hangs a second, fixed 500 pF shunt (CT1) on the same node. The
    // gate walks the branch the control is in; the fixed cap is a parallel
    // element of the voicing, not part of the cut.
    id: '6161', kind: 'single-knob', wiring: 'treble-cut',
    refs: { tonePot: 'VR3', cutCap: 'CT2' },
  },
  {
    // The Vox AC4 (JMI OS/051) places a 0.001 µF treble-cut capacitor (C11) in
    // series with a 1 MΩ log rheostat (RV2, wiper grounded, clockwise lug open)
    // across the C3 / RV3 volume-input node.
    id: 'ac4', kind: 'single-knob', wiring: 'treble-cut',
    refs: { tonePot: 'RV2', cutCap: 'C11' },
  },
  {
    // The tweed 5B6 Bassman hangs a 0.1 µF · 600 V treble-cut capacitor (CT1)
    // in series with a 250 kΩ rheostat (VR1, wiper grounded, clockwise lug open)
    // directly off the paralleled 6SC7 plates ahead of the 0.1 µF coupler.
    id: '5b6', kind: 'single-knob', wiring: 'treble-cut',
    refs: { tonePot: 'VR1', cutCap: 'CT1' },
  },
  // Two-knob networks the wiring gate walks lug for lug but this lab has NO
  // model for as drawn (TONE_STACK_UNMODELLED_WIRINGS). Declared so the drawings
  // are compared against their factory sheets; never plotted as the blackface
  // ladder, which they are not.
  {
    // The 6G6 Normal channel: same tapped-treble ladder as the 6G6-B (350 kΩ
    // Treble pot with a 70 kΩ tap, 0.1 µF to the tap, 0.005 µF bleed), with a
    // 0.02 µF mid capacitor rather than 0.05 µF.
    id: '6g6', kind: 'tb', wiring: 'tapped-ladder', channel: 'normal',
    refs: { slope: 'RTN5', trebleCap: 'CTN4', treblePot: 'VR3', bassCap: 'CTN7', bassPot: 'VR4', midCap: 'CTN5', trebleBleedCap: 'CTN6' },
    midLeg: { kind: 'fixed', ref: 'RTN4' },
  },
  {
    // The 6G6-B Normal channel: a blackface-shaped ladder on a Treble pot with
    // a 70 kΩ TAP. The E-FB sheet lands the 0.1 µF on the tap, not on the
    // pot's cold end lug, and bleeds that lug to ground through 0.005 µF.
    id: '6g6b', kind: 'tb', wiring: 'tapped-ladder', channel: 'normal',
    refs: { slope: 'RTN5', trebleCap: 'CTN4', treblePot: 'VR3', bassCap: 'CTN7', bassPot: 'VR4', midCap: 'CTN5', trebleBleedCap: 'CTN6' },
    midLeg: { kind: 'fixed', ref: 'RTN4' },
  },
  {
    // The 6G9-B Normal and Bright channels use the same tapped-ladder network
    // as the 6G6-B Normal channel, with a 500 pF treble capacitor.
    id: '6g9b', kind: 'tb', wiring: 'tapped-ladder', channel: 'normal',
    refs: { slope: 'RTN1', trebleCap: 'CTN1', treblePot: 'VR1', bassCap: 'CTN3', bassPot: 'VR2', midCap: 'CTN4', trebleBleedCap: 'CTN2' },
    midLeg: { kind: 'fixed', ref: 'RTN2' },
  },
  {
    id: '6g9b', kind: 'tb', wiring: 'tapped-ladder', channel: 'bright',
    refs: { slope: 'RTN3', trebleCap: 'CTN5', treblePot: 'VR4', bassCap: 'CTN7', bassPot: 'VR5', midCap: 'CTN8', trebleBleedCap: 'CTN6' },
    midLeg: { kind: 'fixed', ref: 'RTN4' },
  },
  {
    // The brown-Tolex 6G4/6G5 network: a 0.05 µF coupler from the plate into
    // the stack, the Treble pot across the treble-cap output and the slope
    // foot, and a Bass DIVIDER from the slope foot to ground — 0.01 µF across
    // its upper section, 10 kΩ across its lower one, the wiper between them.
    id: '6g4', kind: 'tb', wiring: 'bass-divider', channel: 'channel 1',
    refs: { coupler: 'CC1T', slope: 'RS1T', trebleCap: 'CT1', treblePot: 'VRT1', bassCap: 'CB1T', bassPot: 'VRB1', bassFoot: 'RSL1' },
  },
  {
    id: '6g4', kind: 'tb', wiring: 'bass-divider', channel: 'channel 2',
    refs: { coupler: 'CC2T', slope: 'RS2T', trebleCap: 'CT2', treblePot: 'VRT2', bassCap: 'CB2T', bassPot: 'VRB2', bassFoot: 'RSL2' },
  },
  {
    id: '6g5', kind: 'tb', wiring: 'bass-divider', channel: 'channel 1',
    refs: { coupler: 'CC1T', slope: 'RS1T', trebleCap: 'CT1', treblePot: 'VRT1', bassCap: 'CF1', bassPot: 'VRB1', bassFoot: 'RF1' },
  },
  {
    id: '6g5', kind: 'tb', wiring: 'bass-divider', channel: 'channel 2',
    refs: { coupler: 'CC2T', slope: 'RS2T', trebleCap: 'CT2', treblePot: 'VRT2', bassCap: 'CF2', bassPot: 'VRB2', bassFoot: 'RF2' },
  },
  {
    // G-12 channel 2 is the same James PEC board as the B-15N, fed straight
    // from the second-stage coupler. Channel 1 is named in UNCHECKED_NETWORKS:
    // Intensity and the LDR sit between its coupler and the board.
    id: 'g12', kind: 'james', wiring: 'james', channel: 'channel 2',
    refs: { coupler: 'C13', bassSeries: 'R67', bassPot: 'VR5', bassTopCap: 'C45', bassFootCap: 'C46', bassFoot: 'R68', link: 'R20', trebleCap: 'C44', treblePot: 'VR6', trebleFootCap: 'C47' },
  },
  {
    id: 'aa763-deluxe', kind: 'tb', wiring: 'ladder', channel: 'vibrato',
    refs: { slope: 'RSV', trebleCap: 'CTV', treblePot: 'VRTV', bassCap: 'CBV', bassPot: 'VRBV', midCap: 'CBV2' },
    midLeg: { kind: 'fixed', ref: 'RSLV' },
  },
  {
    // The non-reverb AB763 Deluxe (C-FD) draws the same two-knob ladder as
    // ab763 (0.047 µF middle-leg capacitor) on both channels.
    id: 'ab763-deluxe', kind: 'tb', wiring: 'ladder', channel: 'normal',
    refs: { slope: 'RSN', trebleCap: 'CTN', treblePot: 'VRTN', bassCap: 'CBN', bassPot: 'VRBN', midCap: 'CBN2' },
    midLeg: { kind: 'fixed', ref: 'RSLN' },
  },
  {
    id: 'ab763-deluxe', kind: 'tb', wiring: 'ladder', channel: 'vibrato',
    refs: { slope: 'RSV', trebleCap: 'CTV', treblePot: 'VRTV', bassCap: 'CBV', bassPot: 'VRBV', midCap: 'CBV2' },
    midLeg: { kind: 'fixed', ref: 'RSLV' },
  },
  {
    // The 6G9 Bright and Normal channels: the same tapped-ladder network as
    // 6G6-B Normal, with a 0.003 µF cold-lug bleed cap instead of 0.005 µF.
    id: '6g9', kind: 'tb', wiring: 'tapped-ladder', channel: 'bright',
    refs: { slope: 'RS1', trebleCap: 'CT1', treblePot: 'VRT1', bassCap: 'CB1', bassPot: 'VRB1', midCap: 'CM1', trebleBleedCap: 'CTB1' },
    midLeg: { kind: 'fixed', ref: 'RF1' },
  },
  {
    id: '6g9', kind: 'tb', wiring: 'tapped-ladder', channel: 'normal',
    refs: { slope: 'RS2', trebleCap: 'CT2', treblePot: 'VRT2', bassCap: 'CB2', bassPot: 'VRB2', midCap: 'CM2', trebleBleedCap: 'CTB2' },
    midLeg: { kind: 'fixed', ref: 'RF2' },
  },
  {
    // The 6G9-A Normal channel: same tapped-ladder network (350 kΩ w/ 70 kΩ
    // tap), with 0.1 µF in both the bass and mid capacitor positions.
    id: '6g9a', kind: 'tb', wiring: 'tapped-ladder', channel: 'normal',
    refs: { slope: 'RTN1', trebleCap: 'CTN1', treblePot: 'VR1', bassCap: 'CTN3', bassPot: 'VR2', midCap: 'CTN4', trebleBleedCap: 'CTN2' },
    midLeg: { kind: 'fixed', ref: 'RTN2' },
  },
  {
    // The 6G9-A Bright channel: identical tapped-ladder network to Normal.
    id: '6g9a', kind: 'tb', wiring: 'tapped-ladder', channel: 'bright',
    refs: { slope: 'RTB1', trebleCap: 'CTB1', treblePot: 'VR4', bassCap: 'CTB3', bassPot: 'VR5', midCap: 'CTB4', trebleBleedCap: 'CTB2' },
    midLeg: { kind: 'fixed', ref: 'RTB2' },
  },
  {
    // The 6G11 Normal channel: the same tapped-ladder network on a 350 kΩ
    // Treble pot with a 70 kΩ tap, 0.1 µF from slope foot to tap, 0.05 µF to
    // the 6.8 kΩ Bass foot, and 0.005 µF from the cold lug to ground.
    id: '6g11', kind: 'tb', wiring: 'tapped-ladder', channel: 'normal',
    refs: { slope: 'RSN', trebleCap: 'CTN1', treblePot: 'VR2', bassCap: 'CTN2', bassPot: 'VR1', midCap: 'CTN3', trebleBleedCap: 'CTN4' },
    midLeg: { kind: 'fixed', ref: 'RBN' },
  },
  {
    // The 6G11 Bright channel: identical tapped-ladder topology (its 47 pF
    // bright cap sits across the Volume pot downstream, not in the stack).
    id: '6g11', kind: 'tb', wiring: 'tapped-ladder', channel: 'bright',
    refs: { slope: 'RSB', trebleCap: 'CTB1', treblePot: 'VR5', bassCap: 'CTB2', bassPot: 'VR4', midCap: 'CTB3', trebleBleedCap: 'CTB4' },
    midLeg: { kind: 'fixed', ref: 'RBB' },
  },
  {
    // JMI OS/005 (AC15 second circuit) carries an independent passive treble-cut
    // control on each channel: 0.022 uF + 250 kOhm linear off the ECF82 triode
    // anode on Channel I, and 250 kOhm linear + 0.01 uF off the EF86 grid on
    // Channel II. Both are walked here.
    id: 'ac15-second', kind: 'single-knob', wiring: 'treble-cut', channel: 'channel 1',
    refs: { tonePot: 'VR4', cutCap: 'CT2' },
  },
  {
    id: 'ac15-second', kind: 'single-knob', wiring: 'treble-cut', channel: 'channel 2',
    refs: { tonePot: 'VR1', cutCap: 'CT1' },
  },
];

// Wirings the gate walks that tonestack.js has no element list for: a drawing
// declared under one of these is read at lug level and compared against its
// sheet, but cannot be plotted until the solver grows the network.
export const TONE_STACK_UNMODELLED_WIRINGS = ['tapped-ladder', 'bass-divider'];
export const TONE_STACK_GATE_ONLY_IDS = [...new Set(TONE_STACK_GATE_EXTRAS
  .filter((e) => TONE_STACK_UNMODELLED_WIRINGS.includes(e.wiring)).map((e) => e.id))];

// The gate-extras' own ids. The tone-stack lab's absentee accounting has to
// separate "read at lug level, held by the wiring gate, simply not built into a
// preset yet" from "not read that closely yet" — and that distinction is exactly
// this table's membership, so the page reads it rather than restating it.
export const TONE_STACK_GATED_IDS = [...new Set(TONE_STACK_GATE_EXTRAS.map((e) => e.id))];

export const TONE_STACK_KINDS = {
  fmv: { label: 'Three-knob stack', controls: ['treble', 'mid', 'bass'] },
  tb: { label: 'Two-knob stack', controls: ['treble', 'bass'] },
  split: { label: 'Split treble/bass', controls: ['treble', 'bass'] },
  'single-knob': { label: 'Single tone control', controls: ['tone'] },
  james: { label: 'Bass/treble board', controls: ['treble', 'bass'] },
};

// Build every plottable preset: values resolved from the BOM, source and load
// resistances derived from published tube data and the circuit's own parts.
export function toneStackPresets() {
  const amps = new Map(loadCorpus().map((a) => [a.id, a]));
  return TONE_STACK_SPECS.map((spec) => {
    const amp = amps.get(spec.id);
    if (!amp) throw new Error(`tone-stack lab: no circuit "${spec.id}" in the corpus`);
    const byRef = new Map((amp.bom?.items || []).map((i) => [String(i.ref), i]));
    const item = (ref) => {
      const it = byRef.get(ref);
      if (!it) throw new Error(`tone-stack lab: ${spec.id} has no BOM entry ${ref}`);
      return it;
    };
    const val = (ref) => componentValue(item(ref).value);

    const { gm, mu } = tubeSmallSignal(spec.drive.tube);
    // A plate is its plate resistance in parallel with its load. Where the
    // drawing leaves the stage's cathode resistor unbypassed (`drive.cathode`),
    // the resistance looking into the plate is rp + (µ + 1)·Rk, not rp.
    const plateOhms = (rk) => {
      const rp = mu / gm + (mu + 1) * rk, rl = val(spec.drive.plateLoad);
      return (rp * rl) / (rp + rl);
    };
    const rSource = spec.drive.kind === 'cathode-follower'
      ? 1 / gm
      : plateOhms(spec.drive.cathode ? val(spec.drive.cathode) : 0);
    // A spec without a load names none because its stack output really drives
    // nothing but the next grid (the 5F4's runs straight into the phase
    // inverter with no coupling network) — solved unloaded, and said so.
    // A load given as a list is those parts in series to ground (the DR103's
    // output resistor into its master volume, the GA-40's paraphase divider).
    const loadRefs = spec.load ? [].concat(spec.load) : [];
    const rLoad = loadRefs.reduce((sum, ref) => sum + val(ref), 0);

    const parts = { rSource, rLoad, wiring: spec.wiring || 'joined' };
    const bill = [];
    const push = (ref, role) => {
      const it = item(ref);
      if (!bill.some((b) => b.ref === ref)) bill.push({ ref, value: it.value, part: it.part, role });
    };

    if (spec.kind === 'single-knob') {
      parts.tonePot = val(spec.refs.tonePot);
      parts.cutCap = val(spec.refs.cutCap);
      push(spec.refs.tonePot, 'Tone pot');
      push(spec.refs.cutCap, 'Cut capacitor');
    } else if (spec.kind === 'james') {
      const roles = {
        coupler: 'Coupling capacitor from the driving plate',
        bassSeries: 'Series resistor into the bass pot\'s top lug',
        bassPot: 'Bass pot',
        bassTopCap: 'Capacitor, bass pot top lug to wiper',
        bassFootCap: 'Capacitor, bass pot bottom lug to wiper',
        bassFoot: 'Bass pot bottom lug to ground',
        link: 'Link, bass wiper to treble wiper',
        trebleCap: 'Treble capacitor',
        treblePot: 'Treble pot (its wiper is the output)',
        trebleFootCap: 'Capacitor, treble pot bottom lug to ground',
      };
      for (const [key, role] of Object.entries(roles)) {
        parts[key] = val(spec.refs[key]);
        push(spec.refs[key], role);
      }
    } else if (spec.kind === 'split') {
      parts.trebleCap = val(spec.refs.trebleCap);
      parts.treblePot = val(spec.refs.treblePot);
      parts.trebleShuntCap = val(spec.refs.trebleShuntCap);
      parts.bassCoupler = val(spec.refs.bassCoupler);
      parts.bassShunt = val(spec.refs.bassShunt);
      parts.bassSeries = val(spec.refs.bassSeries);
      parts.bassPot = val(spec.refs.bassPot);
      parts.bassLegCap = val(spec.refs.bassLegCap);
      parts.outSeries = val(spec.refs.outSeries);
      push(spec.refs.trebleCap, 'Treble capacitor');
      push(spec.refs.treblePot, 'Treble pot');
      push(spec.refs.trebleShuntCap, 'Treble-pot cold-end capacitor to ground');
      push(spec.refs.bassCoupler, 'Bass-branch coupling capacitor');
      push(spec.refs.bassShunt, 'Bass-branch leak to ground');
      push(spec.refs.bassSeries, 'Bass-branch series resistor');
      push(spec.refs.bassPot, 'Bass pot (branch injected at its wiper)');
      push(spec.refs.bassLegCap, 'Bass-pot leg capacitor to ground');
      push(spec.refs.outSeries, 'Series resistor into the output node');
    } else {
      parts.slope = val(spec.refs.slope);
      parts.trebleCap = val(spec.refs.trebleCap);
      parts.treblePot = val(spec.refs.treblePot);
      parts.bassCap = val(spec.refs.bassCap);
      parts.bassPot = val(spec.refs.bassPot);
      parts.midCap = spec.refs.midCap ? val(spec.refs.midCap) : 0;
      parts.midPot = spec.refs.midPot ? val(spec.refs.midPot) : 0;
      parts.midFixed = spec.midLeg?.kind === 'fixed' ? val(spec.midLeg.ref) : 0;
      push(spec.refs.slope, 'Slope resistor');
      push(spec.refs.trebleCap, 'Treble capacitor');
      push(spec.refs.treblePot, 'Treble pot');
      push(spec.refs.bassCap, 'Bass capacitor');
      push(spec.refs.bassPot, 'Bass pot');
      if (spec.refs.midCap) push(spec.refs.midCap, 'Mid capacitor');
      if (spec.refs.midPot) push(spec.refs.midPot, 'Mid pot');
      if (spec.midLeg?.kind === 'fixed') push(spec.midLeg.ref, 'Fixed mid leg');
    }

    return {
      id: spec.id,
      kind: spec.kind,
      wiring: spec.wiring || 'joined',
      label: displayId(spec.id),
      style: amp.meta.name_style,
      era: amp.meta.era,
      blurb: spec.blurb,
      note: spec.note || null,
      controls: TONE_STACK_KINDS[spec.kind].controls,
      drive: {
        kind: spec.drive.kind,
        tube: spec.drive.tube.toUpperCase(),
        ohms: rSource,
        cathodeRef: spec.drive.cathode || null,
        // What the same plate would present with its cathode bypassed — the
        // page quotes the difference.
        ohmsBypassed: spec.drive.cathode ? plateOhms(0) : null,
      },
      loadRef: loadRefs.length ? loadRefs.join(' + ') : null,
      loadOhms: rLoad,
      midLeg: spec.midLeg?.kind || (spec.refs.midPot ? 'pot' : null),
      omits: (spec.omits || []).map((ref) => ({ ref, value: item(ref).value, role: item(ref).role })),
      bill,
      parts,
      topologyHref: topologyHref('tone_stack', amp.meta),
    };
  });
}

// Circuit ids that the lab carries a preset for — the amp pages use this to
// decide whether to offer the "plot this stack" link.
export function toneStackPresetIds() {
  return new Set(TONE_STACK_SPECS.map((s) => s.id));
}

// ------------------------------------------------------------- dates for feeds
// A dated entry needs a date the repository can actually prove. The sources, in
// order: a chart-gated circuit carries verification.date, every other circuit and
// study carries an explicit `added` date in its own file (validate.py requires it), and — as a local-only backstop — a full git checkout knows when a
// file first appeared. The explicit dates are what production uses: Workers Builds
// clones shallow, so the git fallback correctly reports nothing there. Where every
// source is absent, the entry ships without a date rather than with today's.

let _gitUsable = null;
function gitUsable() {
  if (_gitUsable !== null) return _gitUsable;
  try {
    const shallow = execFileSync('git', ['rev-parse', '--is-shallow-repository'],
      { cwd: REPO_ROOT, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim();
    // A shallow clone (CI checkouts, `clone --depth 1`) reports every path as first
    // seen at the single grafted commit, which would date the whole corpus to the
    // day of the build. Treat that as "no date available".
    _gitUsable = shallow === 'false';
  } catch {
    _gitUsable = false; // no git binary, or not a checkout
  }
  return _gitUsable;
}

// Date a file first entered the repository, or null when that cannot be known.
// Takes a single file path — `--follow` (which carries the date across renames)
// accepts exactly one pathspec.
export function gitCreationDate(relPath) {
  if (!gitUsable()) return null;
  try {
    const out = execFileSync(
      'git', ['log', '--diff-filter=A', '--follow', '--format=%aI', '-1', '--', relPath],
      { cwd: REPO_ROOT, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim();
    if (!out) return null;
    const d = new Date(out);
    return isNaN(d) ? null : d;
  } catch {
    return null;
  }
}

function asDate(v) {
  if (!v) return null;
  const d = v instanceof Date ? v : new Date(v);
  return isNaN(d) ? null : d;
}

// ------------------------------------------------------------------- feed items
// One entry per documented circuit and per reference study, newest first, undated
// entries last. A circuit is dated by the day its operating point first passed
// the published chart, otherwise by its explicit `added` date; a study by
// its frontmatter `added`. The git-creation fallback only matters in a full local
// checkout — production builds are shallow clones, where it yields nothing.
export function feedEntries() {
  const circuits = loadCorpus().map((amp) => {
    const m = amp.meta;
    const date = asDate(m.verification?.date) || asDate(m.added)
      || gitCreationDate(`amps/${amp.id}/meta.yaml`);
    return {
      kind: 'circuit',
      title: `${displayId(amp.id)} — ${m.name_style}`,
      link: `/amps/${amp.id}/`,
      description: ampMetaDescription(m),
      categories: ['Circuit'],
      date,
    };
  });
  const studies = loadStudies().map((s) => ({
    kind: 'study',
    title: s.title,
    link: `/reference/studies/${s.slug}/`,
    description: s.subtitle || `A Circuit Codex reference study: ${s.title}.`,
    categories: ['Study'],
    date: asDate(s.added) || gitCreationDate(`reference/studies/${s.slug}.md`),
  }));
  return [...circuits, ...studies].sort((a, b) => {
    if (a.date && b.date) return b.date - a.date;
    if (a.date) return -1;
    if (b.date) return 1;
    return a.title.localeCompare(b.title);
  });
}

// --------------------------------------------------------------- dataset record
// The corpus described as one machine-readable Dataset (schema.org), for Google
// Dataset Search and any other catalogue that reads structured data. Every field is
// computed from the repository or fixed by its licence files — nothing is asserted
// here that the corpus does not carry.

export const DATA_LICENSE = 'https://creativecommons.org/licenses/by-sa/4.0/';
export const REPO_ARCHIVE = `${GITHUB}/archive/refs/heads/main.zip`;

// Earliest and latest production year the archive covers, taken from the circuits'
// own era spans and the history tier's model years — so adding a 1940s model or a
// later revision moves the coverage without anyone editing prose.
export function corpusTemporalCoverage() {
  const years = [];
  for (const a of loadCorpus()) {
    if (a.meta.era?.start) years.push(a.meta.era.start);
    if (a.meta.era?.end) years.push(a.meta.era.end);
  }
  for (const fam of loadHistory()) {
    for (const m of fam.models) {
      if (m.years?.start) years.push(m.years.start);
      if (m.years?.end) years.push(m.years.end);
    }
  }
  if (!years.length) return null;
  return `${Math.min(...years)}/${Math.max(...years)}`;
}

// Most recent date the corpus can prove something changed: the newest verification
// date on any circuit. Understates rather than overstates — a draft added since then
// carries no date of its own.
function corpusDateModified() {
  const dates = loadCorpus()
    .map((a) => asDate(a.meta.verification?.date))
    .filter(Boolean);
  return dates.length ? new Date(Math.max(...dates)).toISOString().slice(0, 10) : null;
}

export function datasetJsonLd(site) {
  const base = site ? new URL('/', site).href : 'https://circuitcodex.com/';
  const stats = corpusStats();
  const coverage = corpusTemporalCoverage();
  const modified = corpusDateModified();
  const ids = loadCorpus().map((a) => displayId(a.id));
  return {
    '@context': 'https://schema.org',
    '@type': 'Dataset',
    // One stable identity for the one dataset: the / and /about/ copies of this
    // block carry the same @id, so catalogues merge them instead of counting two.
    '@id': `${base}#dataset`,
    name: 'Circuit Codex — vintage guitar tube-amplifier circuit corpus',
    alternateName: 'Circuit Codex corpus',
    description:
      `Structured, machine-readable records for ${stats.circuits} vintage guitar tube-amplifier ` +
      `circuits (${stats.compared} compared line by line with their factory drawings): independently redrawn KiCad schematics, ngspice netlists, parts lists, ` +
      `board layouts, and circuit metadata (era, tube complement, rectifier, bias, phase inverter, ` +
      `tone stack). Includes ${stats.models} clean-room tube SPICE models dedicated to the public ` +
      `domain and a history tier placing ${stats.historyModels} models across ${stats.families} ` +
      `amplifier lines. Circuit data CC-BY-SA-4.0; tube models CC0.`,
    url: base,
    sameAs: GITHUB,
    license: DATA_LICENSE,
    isAccessibleForFree: true,
    inLanguage: 'en',
    creator: { '@type': 'Organization', name: 'The Analog Maker', url: base },
    publisher: { '@type': 'Organization', name: 'Circuit Codex', url: base },
    keywords: [
      'guitar amplifier', 'vacuum tube amplifier', 'tube amp circuits', 'schematic',
      'SPICE netlist', 'ngspice', 'KiCad', 'tube SPICE models', 'voltage chart',
      'eyelet board layout', 'tone stack', 'phase inverter', 'amplifier history',
      ...ids,
    ],
    ...(coverage ? { temporalCoverage: coverage } : {}),
    ...(modified ? { dateModified: modified } : {}),
    // "or cited published measurements": not every circuit has a factory
    // chart — the 5E3 is compared with Robinette's published measurements — and the
    // technique statement must cover what the gate actually compares against.
    measurementTechnique:
      'ngspice DC operating-point simulation of each redrawn netlist, compared node by node ' +
      'against the circuit\'s published factory voltage chart or cited published measurements',
    variableMeasured: [
      { '@type': 'PropertyValue', name: 'DC node voltage', unitText: 'V' },
      { '@type': 'PropertyValue', name: 'Component value', description: 'Resistance (Ω), capacitance (F) and voltage rating per parts-list entry' },
      { '@type': 'PropertyValue', name: 'Rated output power', unitText: 'W' },
    ],
    distribution: [
      {
        '@type': 'DataDownload',
        name: 'Corpus repository archive (ZIP)',
        description: 'Full repository snapshot: amps/, models/, history/ and reference/ data.',
        encodingFormat: 'application/zip',
        contentUrl: REPO_ARCHIVE,
      },
      {
        '@type': 'DataDownload',
        name: 'Circuit metadata and netlists (Git repository)',
        description: 'Per-circuit meta.yaml, voltages.yaml, bom.yaml, layout.yaml and netlist.cir.',
        encodingFormat: 'text/yaml',
        contentUrl: GITHUB,
      },
    ],
  };
}

// ------------------------------------------------------------------ breadcrumbs
// BreadcrumbList in schema.org terms. Callers pass the trail as {name, url} pairs
// (paths are resolved against the site origin); the leaf keeps its own URL so the
// list is self-describing.
export function breadcrumbJsonLd(trail, site) {
  const abs = (u) => (site ? new URL(u, site).href : u);
  return {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: trail.map((c, i) => ({
      '@type': 'ListItem',
      position: i + 1,
      name: c.name,
      item: abs(c.url),
    })),
  };
}
