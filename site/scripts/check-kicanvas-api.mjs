// The board ↔ schematic link (board-views PR 10, src/components/SchematicLink.astro)
// drives the vendored KiCanvas build through names it doesn't publish as an
// API. This check fails CI when a KiCanvas upgrade drops one, so a broken link
// is caught here, not on the page. (The page also checks at run time and hides
// its controls if a name is missing, so a miss here never breaks a page; it
// only stops the link from quietly disappearing.)
//
// It reads the component's own KC list, the single line of JSON marked
// `// kicanvas-api`, and asserts every name on it against the bundle. A name
// with no assertion here fails too, so the list and the check can't drift.
// The bundle is minified, so the assertions anchor on what minification keeps:
// class names (esbuild's keepNames writes `c(this,"SchematicViewer")`), method
// and property names, event names and element names, never a minified
// identifier.
//
// This is a static check. It proves the names and the code paths exist, not
// that a browser runs them: the visitor-click and phone-tap behaviour was
// tested in a browser when the link was built.
//
// The second half tests the name map (src/lib/schematic-refs.js) on every amp
// that has both a board drawing and a schematic.
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { loadCorpus } from '../src/lib/corpus.js';
import { placedSchematicRefs, bottleRef, boardToSchematic, schematicLinkMap } from '../src/lib/schematic-refs.js';

const BUNDLE = fs.readFileSync(new URL('../public/vendor/kicanvas.js', import.meta.url), 'utf8');
const COMPONENT = fs.readFileSync(new URL('../src/components/SchematicLink.astro', import.meta.url), 'utf8');

export function kcList(source) {
  const line = source.split('\n').find((l) => l.includes('// kicanvas-api'));
  if (!line) throw new Error('no `// kicanvas-api` line in SchematicLink.astro');
  const m = /var KC = (\{.*\});/.exec(line);
  if (!m) throw new Error('the kicanvas-api line is not `var KC = {…};`');
  return JSON.parse(m[1]);
}

const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

// The text of one named class: from its keepNames marker to the next class's.
function classBody(bundle, name) {
  const at = bundle.indexOf(`c(this,"${name}")`);
  if (at < 0) return null;
  const next = bundle.indexOf('static{c(this,"', at + 1);
  return bundle.slice(at, next < 0 ? at + 20000 : next);
}
// The minified identifier a class is bound to, read from its definition, so
// a later assertion can follow it without naming it.
function boundTo(bundle, name) {
  const m = new RegExp(`(?:var |,)([\\w$]+)=class(?: [\\w$]+)? extends [\\w$]+\\{(?:[^{}]|\\{[^{}]*\\})*?static\\{c\\(this,"${esc(name)}"\\)`).exec(bundle);
  return m ? m[1] : null;
}

// Every problem with the bundle for the names on the list; [] when all hold.
export function apiProblems(bundle, kc) {
  const out = [];
  const need = (ok, what) => { if (!ok) out.push(what); };
  const viewer = classBody(bundle, 'Viewer') || '';
  const schViewer = classBody(bundle, 'SchematicViewer') || '';
  const appBase = classBody(bundle, 'KCViewerAppElement') || '';
  const selectEvent = boundTo(bundle, 'KiCanvasSelectEvent');
  const loadEvent = boundTo(bundle, 'KiCanvasLoadEvent');

  const checks = {
    // <kicanvas-embed> renders a <kc-schematic-app> into an open shadow root.
    [`app:${kc.app}`]: () => {
      need(bundle.includes('customElements.define("kicanvas-embed"'), 'kicanvas-embed is defined');
      need(bundle.includes('attachShadow({mode:"open"})'), 'shadow roots are open');
      need(bundle.includes(`<${kc.app}`), `the embed renders <${kc.app}>`);
      const app = (new RegExp(`customElements\\.define\\("${esc(kc.app)}",([\\w$]+)\\)`).exec(bundle) || [])[1];
      need(app, `${kc.app} is defined`);
      if (!app) return;
      need(new RegExp(`(?:var |,)${esc(app)}=class extends ([\\w$]+)\\{static\\{c\\(this,"KCSchematicAppElement"\\)`).test(bundle),
        `${kc.app} is the KCSchematicAppElement class`);
      const base = boundTo(bundle, 'KCViewerAppElement');
      need(base && new RegExp(`${esc(app)}=class extends ${esc(base)}\\{`).test(bundle),
        `${kc.app} extends KCViewerAppElement`);
    },
    // The app element hands out its viewer.
    [`viewer:${kc.viewer}`]: () => {
      need(new RegExp(`get ${esc(kc.viewer)}\\(\\)\\{return this\\.#?[\\w$]+\\.viewer\\}`).test(appBase),
        `KCViewerAppElement has a \`${kc.viewer}\` getter`);
      need(/static\{c\(this,"Viewer"\)/.test(bundle) && /=class extends EventTarget\{constructor\([\w$]+,[\w$]+=!0\)\{super\(\);this\.canvas=/.test(bundle),
        'Viewer is an EventTarget');
    },
    'method:select': () => {
      need(/(?:^|[;}])select\([\w$]+\)\{this\.selected=[\w$]+\}/.test(viewer), 'Viewer.select(item) sets the selection');
      need(/select\(([\w$])\)\{if\([\w$]+\(\1\)&&\(\1=this\.schematic\.find_symbol\(\1\)/.test(schViewer) && schViewer.includes('super.select('),
        'SchematicViewer.select(name) looks the symbol up by name');
      need(/find_symbol\(([\w$])\)\{[^}]*\.reference==\1/.test(bundle), 'find_symbol matches a reference designator');
    },
    'method:zoom_to_selection': () => {
      need(/zoom_to_selection\(\)\{this\.selected&&/.test(viewer), 'Viewer.zoom_to_selection() zooms to the selection');
    },
    // EventTarget's own; the Viewer's addEventListener wraps it and still calls it.
    'method:addEventListener': () => {
      need(/addEventListener\(([\w$]),([\w$]),([\w$])\)\{return super\.addEventListener\(\1,\2,\3\)/.test(viewer)
        || !/addEventListener\(/.test(viewer), 'Viewer.addEventListener reaches EventTarget');
    },
    'method:removeEventListener': () => {
      need(!/removeEventListener\([\w$]+,[\w$]+(?:,[\w$]+)?\)\{(?!return super)/.test(viewer), 'Viewer.removeEventListener is EventTarget’s');
    },
    'prop:selected': () => {
      need(/get selected\(\)\{return this\.#?[\w$]+\}/.test(viewer) && /set selected\(([\w$])\)\{this\._set_selected\(\1\)\}/.test(viewer),
        'Viewer has a `selected` getter and setter');
    },
    'event:kicanvas:select': () => {
      need(selectEvent && bundle.includes('this.type="kicanvas:select"'), 'KiCanvasSelectEvent is "kicanvas:select"');
      need(selectEvent && viewer.includes(`this.dispatchEvent(new ${selectEvent}({item:`),
        'the Viewer dispatches it with { item } on every selection');
      // A visitor's click selects too, under any controls but "none": the
      // canvas click handler is installed when the viewer is interactive, and
      // only controls="none" turns interaction off.
      need(/[\w$]+\(this\.canvas,"click",[\w$]+=>\{let ([\w$]+)=this\.layers\.query_point\(this\.mouse_position\);this\.on_pick\(this\.mouse_position,\1\)\}\)/.test(viewer),
        'a click on the canvas picks the item under it');
      need(/\.disableinteraction=([\w$]+)=="none"/.test(appBase), 'only controls="none" disables interaction');
    },
    'event:kicanvas:load': () => {
      need(loadEvent && bundle.includes('this.type="kicanvas:load"'), 'KiCanvasLoadEvent is "kicanvas:load"');
      need(loadEvent && (classBody(bundle, 'KCViewerElement') || '').includes(`this.dispatchEvent(new ${loadEvent})`),
        'the viewer element dispatches it when the sheet is in');
      need(/constructor\(([\w$]),([\w$]),([\w$])=!1\)\{super\(\1,\{detail:\2,composed:!0,bubbles:\3\}\)\}/.test(bundle),
        'KiCanvas events are composed, so the load event reaches <kicanvas-embed>');
    },
  };

  const names = [`app:${kc.app}`, `viewer:${kc.viewer}`,
    ...kc.methods.map((n) => `method:${n}`), ...kc.props.map((n) => `prop:${n}`), ...kc.events.map((n) => `event:${n}`)];
  for (const n of names) {
    if (!checks[n]) out.push(`${n} is on the component's KC list but has no assertion in check-kicanvas-api.mjs`);
    else checks[n]();
  }
  return out;
}

test('the vendored KiCanvas build has every name the link uses', () => {
  const kc = kcList(COMPONENT);
  assert.ok(kc.methods.length && kc.events.length, 'the KC list is not empty');
  assert.deepEqual(apiProblems(BUNDLE, kc), []);
});

test('the check fails on a build that lost a name', () => {
  const kc = kcList(COMPONENT);
  const mutations = [
    ['zoom_to_selection(){', 'zoom_to_sel(){'],
    ['this.type="kicanvas:select"', 'this.type="kicanvas:pick"'],
    ['.find_symbol(', '.find_sym('],
    ['customElements.define("kc-schematic-app"', 'customElements.define("kc-sch-app"'],
    ['attachShadow({mode:"open"})', 'attachShadow({mode:"closed"})'],
    ['.disableinteraction=t=="none"', '.disableinteraction=t!="full"'],
  ];
  for (const [from, to] of mutations) {
    assert.ok(BUNDLE.includes(from), `mutation anchor still in the bundle: ${from}`);
    assert.notDeepEqual(apiProblems(BUNDLE.replace(from, to), kc), [], `caught: ${from} -> ${to}`);
  }
  assert.notDeepEqual(apiProblems(BUNDLE, { ...kc, methods: [...kc.methods, 'select_all'] }), [],
    'a name with no assertion fails');
});

test('every KiCanvas name the script uses is on the KC list', () => {
  const kc = kcList(COMPONENT);
  const script = COMPONENT.slice(COMPONENT.indexOf('<script is:inline>'), COMPONENT.indexOf('</script>', COMPONENT.indexOf('<script is:inline>')));
  // Calls on the viewer go through KC (v[m], KC.events[n]) or are on the list.
  for (const m of script.matchAll(/\bv\.([A-Za-z_]+)\(/g))
    assert.ok(kc.methods.includes(m[1]), `v.${m[1]}() is on the KC list`);
  assert.ok(!/['"]kicanvas:/.test(script.replace(/var KC = .*\/\/ kicanvas-api/, '')),
    'event names are read from the KC list');
  assert.ok(!/['"]kc-/.test(script.replace(/var KC = .*\/\/ kicanvas-api/, '')),
    'element names are read from the KC list');
});

// ---------------------------------------------------------------- name map

test('placed symbols only: the lib_symbols templates are not parts', () => {
  const sheet = `(kicad_sch (lib_symbols
      (symbol "cx:R" (property "Reference" "R" (at 0 0 0)) (property "Value" "x)y" (at 0 0 0))))
    (symbol (lib_id "cx:R") (at 1 1 0) (property "Reference" "R1n" (at 0 0 0)))
    (symbol (lib_id "cx:TRIODE") (at 2 2 0) (property "Reference" "V1A" (at 0 0 0)))
    (symbol (lib_id "cx:TRIODE") (at 3 3 0) (property "Reference" "V1B" (at 0 0 0)))
    (symbol (lib_id "power:GND") (at 4 4 0) (property "Reference" "#PWR01" (at 0 0 0))))`;
  assert.deepEqual(placedSchematicRefs(sheet), ['R1n', 'V1A', 'V1B']);
  assert.deepEqual(boardToSchematic(['R1n', 'V1', 'V2', 'C9'], placedSchematicRefs(sheet)),
    { R1n: ['R1n'], V1: ['V1A', 'V1B'] });
});

test('sections collapse by the CI gate’s own rule (pipeline/validate.py _strip_unit)', () => {
  const py = fs.readFileSync(new URL('../../pipeline/validate.py', import.meta.url), 'utf8');
  assert.match(py, /def _strip_unit\(ref: str\) -> str:\n(?:\s+""".*"""\n)?\s+if len\(ref\) > 1 and ref\[-1\] in "AB" and ref\[0\] in "VTLD":\n\s+return ref\[:-1\]\n\s+return ref\n/,
    'validate.py _strip_unit is still the rule bottleRef mirrors; if it changed, change bottleRef to match');
  for (const [ref, bottle] of [['V1A', 'V1'], ['V5B', 'V5'], ['V1', 'V1'], ['VR3', 'VR3'], ['T1A', 'T1'],
    ['L2B', 'L2'], ['D3A', 'D3'], ['R1A', 'R1A'], ['V1C', 'V1C'], ['A', 'A'], ['VB', 'V']])
    assert.equal(bottleRef(ref), bottle, ref);
});

test('every amp with a board and a sheet: the map names placed symbols, once each, and only valves split', () => {
  const amps = loadCorpus().filter((a) => a.hasSchematic && a.hasLayout);
  assert.ok(amps.length >= 30, `found ${amps.length} amps with both drawings`);
  for (const amp of amps) {
    const placed = placedSchematicRefs(fs.readFileSync(new URL(`../../amps/${amp.id}/schematic.kicad_sch`, import.meta.url), 'utf8'));
    const count = placed.reduce((m, r) => m.set(r, (m.get(r) || 0) + 1), new Map());
    const map = schematicLinkMap(amp) || {};
    for (const [board, targets] of Object.entries(map)) {
      assert.ok((amp.layoutPartRefs || []).includes(board), `${amp.id}: ${board} is on the board`);
      for (const t of targets) {
        // KiCanvas selects the first symbol of a name, so a name used twice
        // would land on one of them without saying which.
        assert.equal(count.get(t), 1, `${amp.id}: ${t} is placed exactly once on the sheet`);
      }
    }
    // A target with more than one symbol is a valve's sections, never two
    // different parts that happen to share a stem.
    for (const [board, targets] of Object.entries(map))
      if (targets.length > 1) assert.match(board, /^V\d+$/, `${amp.id}: ${board} -> ${targets.join(', ')}`);
  }
});

test('named cases: AB763 and S1484 valves link to each section the sheet letters', () => {
  const amps = loadCorpus();
  const ab763 = schematicLinkMap(amps.find((a) => a.id === 'ab763'));
  assert.deepEqual(ab763.V1, ['V1A', 'V1B']);
  assert.deepEqual(ab763.RD1, ['RD1']);
  assert.equal(ab763.R1n, undefined, 'R1n is on the sheet only, so it gets no entry');
  const s1484 = schematicLinkMap(amps.find((a) => a.id === 's1484'));
  for (const v of ['V1', 'V2', 'V3', 'V4', 'V5', 'V6']) assert.deepEqual(s1484[v], [`${v}A`, `${v}B`]);
  assert.deepEqual(s1484.OPTO1, ['OPTO1']);
});
