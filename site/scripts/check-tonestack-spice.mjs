// Parity gate for the tone-stack lab — and for the wiring study's numbers.
//
// The lab solves each preset's network in the browser by nodal analysis
// (src/lib/tonestack.js). The study at /reference/studies/tone-stack-ladder/
// quotes decibel figures from that solver and states that ngspice reproduces
// them. This script makes both claims checkable from the repository instead of
// resting on an authoring-time run:
//
//   1. PARITY — for every network form the study cites (the joined reference
//      form, the ladder in both its mid-leg forms, the 5F4's split network),
//      the element list from networkFor() is emitted as an ngspice netlist,
//      swept 10 Hz–100 kHz at 40 points/decade, and compared against the
//      browser solver at every frequency ngspice reports.
//
//   2. STUDY FIGURES — every decibel and hertz figure the study prints is
//      re-derived from the same solver and asserted at the precision the study
//      states it, so the published table cannot drift from the code.
//
// Run from site/:  node scripts/check-tonestack-spice.mjs   (needs ngspice)

import { execFileSync } from 'node:child_process';
import { mkdtempSync, writeFileSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { toneStackPresets } from '../src/lib/corpus.js';
import { networkFor, responseDb, summarise, GND, SRC } from '../src/lib/tonestack.js';

const PARITY_TOL_DB = 1e-3; // authoring-time observed worst case ~5e-5 dB

const presets = toneStackPresets();
const byId = (id) => presets.find((p) => p.id === id);
const asJoined = (p) => ({ ...p, parts: { ...p.parts, wiring: 'joined' } });
const pos = (t, m, b) => ({ treble: t / 10, mid: m / 10, bass: b / 10 });

const p5f6a = byId('5f6a');
const j5f6a = asJoined(p5f6a);
const pab = byId('ab763');
const jab = asJoined(pab);
const p5f4 = byId('5f4');
const pb15n = byId('b15n');
const tb = (t, b) => ({ treble: t / 10, bass: b / 10 });

let failures = 0;
const fail = (msg) => { failures++; console.log(`FAIL ${msg}`); };

// ---------------------------------------------------------------- 1. parity
// SRC (-2) becomes node 999 driven by the 1 V AC source; GND (-1) becomes
// node 0; unknown node i becomes i+1 — same elements, same values.
function spiceNetlist(els, out) {
  const node = (x) => (x === GND ? '0' : x === SRC ? '999' : String(x + 1));
  const lines = ['* tone-stack parity sweep', 'V1 999 0 dc 0 ac 1'];
  let nr = 0, nc = 0;
  for (const e of els) {
    if (e.k === 'R') lines.push(`R${++nr} ${node(e.a)} ${node(e.b)} ${e.v}`);
    else if (e.v > 0) lines.push(`C${++nc} ${node(e.a)} ${node(e.b)} ${e.v}`);
  }
  lines.push('.ac dec 40 10 100k');
  return { text: lines.join('\n'), outVec: `v(${node(out)})` };
}

function ngspiceSweep(els, out, dir, tag) {
  const { text, outVec } = spiceNetlist(els, out);
  const cir = join(dir, `${tag}.cir`);
  const dat = join(dir, `${tag}.txt`);
  writeFileSync(cir, `${text}\n.control\nrun\nset filetype=ascii\nwrdata ${dat} ${outVec}\nquit\n.endc\n.end\n`);
  execFileSync('ngspice', ['-b', cir], { stdio: ['ignore', 'ignore', 'pipe'] });
  return readFileSync(dat, 'utf8').trim().split('\n').map((line) => {
    const [f, re, im] = line.trim().split(/\s+/).map(Number);
    return { f, db: 20 * Math.log10(Math.hypot(re, im)) };
  });
}

const parityCases = [
  ['5f6a ladder, five all round', p5f6a, pos(5, 5, 5)],
  ['5f6a joined, five all round', j5f6a, pos(5, 5, 5)],
  ['5f6a ladder, Bass and Middle at zero', p5f6a, pos(5, 0, 0)],
  ['5f6a joined, Bass and Middle at zero', j5f6a, pos(5, 0, 0)],
  ['ab763 ladder (fixed leg), five and five', pab, pos(5, 5, 5)],
  ['ab763 joined (fixed leg), five and five', jab, pos(5, 5, 5)],
  ['5f4 split, five and five', p5f4, pos(5, 5, 5)],
  ['b15n james board, five and five', pb15n, tb(5, 5)],
  ['b15n james board, Treble 0 and Bass 10', pb15n, tb(0, 10)],
  ['b15n james board, Treble 10 and Bass 0', pb15n, tb(10, 0)],
];

const dir = mkdtempSync(join(tmpdir(), 'tonestack-spice-'));
let worst = { d: 0, label: '' };
try {
  for (const [label, preset, position] of parityCases) {
    const { els, n, out } = networkFor(preset, position);
    void n;
    const sweep = ngspiceSweep(els, out, dir, label.replace(/[^a-z0-9]+/gi, '-'));
    let w = 0;
    for (const { f, db } of sweep) {
      const d = Math.abs(db - responseDb(preset, position, f));
      if (d > w) w = d;
    }
    if (w > worst.d) worst = { d: w, label };
    const ok = w <= PARITY_TOL_DB;
    if (!ok) failures++;
    console.log(`${ok ? 'ok  ' : 'FAIL'} parity ${label}: worst |Δ| ${w.toExponential(2)} dB over ${sweep.length} points`);
  }
} finally {
  rmSync(dir, { recursive: true, force: true });
}
console.log(`     worst parity residual overall: ${worst.d.toExponential(2)} dB (${worst.label})`);

// ------------------------------------------- 1b. independent topology check
// Parity above proves the solver's arithmetic: ngspice is handed the SAME
// element list networkFor() builds, so a wrong wire would pass it. This check
// is independent of the element lists. Yeh and Smith published the '59
// Bassman stack's transfer function in closed form (D. T. Yeh and J. O. Smith,
// "Discretization of the '59 Fender Bassman tone stack", DAFx-06), with the
// treble (t), middle (m) and bass (l) pots as track fractions. Their H(s) is
// evaluated here on the Bassman values against the lab's 'ladder' network with
// an ideal source and no load — the conditions the closed form assumes. It
// agrees to within rounding; the 'joined' form misses it by several dB, which
// is why the lab plots the ladder.
const YEH_TOL_DB = 5e-3; // observed ~7e-4 dB: the solver's 0.5 Ω pot end-stop floor
function yehDb({ C1, C2, C3, R1, R2, R3, R4 }, t, m, l, f) {
  const b1 = t*C1*R1 + m*C3*R3 + l*(C1*R2 + C2*R2) + (C1*R3 + C2*R3);
  const b2 = t*(C1*C2*R1*R4 + C1*C3*R1*R4) - m*m*(C1*C3*R3*R3 + C2*C3*R3*R3)
    + m*(C1*C3*R1*R3 + C1*C3*R3*R3 + C2*C3*R3*R3) + l*(C1*C2*R1*R2 + C1*C2*R2*R4 + C1*C3*R2*R4)
    + l*m*(C1*C3*R2*R3 + C2*C3*R2*R3) + (C1*C2*R1*R3 + C1*C2*R3*R4 + C1*C3*R3*R4);
  const b3 = l*m*(C1*C2*C3*R1*R2*R3 + C1*C2*C3*R2*R3*R4) - m*m*(C1*C2*C3*R1*R3*R3 + C1*C2*C3*R3*R3*R4)
    + m*(C1*C2*C3*R1*R3*R3 + C1*C2*C3*R3*R3*R4) + t*C1*C2*C3*R1*R3*R4 - t*m*C1*C2*C3*R1*R3*R4
    + t*l*C1*C2*C3*R1*R2*R4;
  const a1 = (C1*R1 + C1*R3 + C2*R3 + C2*R4 + C3*R4) + m*C3*R3 + l*(C1*R2 + C2*R2);
  const a2 = m*(C1*C3*R1*R3 - C2*C3*R3*R4 + C1*C3*R3*R3 + C2*C3*R3*R3) + l*m*(C1*C3*R2*R3 + C2*C3*R2*R3)
    - m*m*(C1*C3*R3*R3 + C2*C3*R3*R3) + l*(C1*C2*R2*R4 + C1*C2*R1*R2 + C1*C3*R2*R4 + C2*C3*R2*R4)
    + (C1*C2*R1*R4 + C1*C3*R1*R4 + C1*C2*R3*R4 + C1*C2*R1*R3 + C1*C3*R3*R4 + C2*C3*R3*R4);
  const a3 = l*m*(C1*C2*C3*R1*R2*R3 + C1*C2*C3*R2*R3*R4) - m*m*(C1*C2*C3*R1*R3*R3 + C1*C2*C3*R3*R3*R4)
    + m*(C1*C2*C3*R3*R3*R4 + C1*C2*C3*R1*R3*R3 - C1*C2*C3*R1*R3*R4) + l*C1*C2*C3*R1*R2*R4
    + C1*C2*C3*R1*R3*R4;
  const w = 2 * Math.PI * f; // s = jω
  const num = Math.hypot(-b2 * w * w, b1 * w - b3 * w ** 3);
  const den = Math.hypot(1 - a2 * w * w, a1 * w - a3 * w ** 3);
  return 20 * Math.log10(num / den);
}
{
  const yv = { C1: 250e-12, C2: 20e-9, C3: 20e-9, R1: 250e3, R2: 1e6, R3: 25e3, R4: 56e3 };
  const parts = { slope: yv.R4, trebleCap: yv.C1, treblePot: yv.R1, bassCap: yv.C2, bassPot: yv.R2,
    midCap: yv.C3, midPot: yv.R3, rSource: 0 };
  const ladder = { kind: 'fmv', parts: { ...parts, wiring: 'ladder' } };
  const joined = { kind: 'fmv', parts: { ...parts, wiring: 'joined' } };
  const settings = [[5, 5, 5], [10, 10, 10], [2, 8, 3], [9, 1, 7], [5, 0, 5], [5, 10, 0], [0, 5, 10]];
  const freqs = [20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000];
  let wL = 0, wJ = 0;
  for (const [t, m, b] of settings) for (const f of freqs) {
    const y = yehDb(yv, t / 10, m / 10, b / 10, f);
    wL = Math.max(wL, Math.abs(y - responseDb(ladder, pos(t, m, b), f)));
    wJ = Math.max(wJ, Math.abs(y - responseDb(joined, pos(t, m, b), f)));
  }
  const ok = wL <= YEH_TOL_DB;
  if (!ok) failures++;
  console.log(`${ok ? 'ok  ' : 'FAIL'} topology ladder vs Yeh & Smith closed form: worst |Δ| ${wL.toExponential(2)} dB over ${settings.length * freqs.length} points`);
  // The joined form must NOT match — if it ever does, the two wirings have
  // been made the same network and the check above proves nothing.
  if (!(wJ > 1)) fail(`topology joined form agrees with the closed form (worst |Δ| ${wJ.toFixed(2)} dB) — the networks are no longer distinct`);
  else console.log(`ok   topology joined form differs from the closed form, as it should: worst |Δ| ${wJ.toFixed(1)} dB`);
}

// ------------------------------------- 1c. the James board, independently
// Parity above hands ngspice the element list jamesElements() builds, so a
// wrong wire there would pass it. Two checks here do not read that list.
//
// (i) A SPICE deck written out by hand from the B-15N drawing, node by node in
// the drawing's own terms (the netlist of amps/b15n/schematic.kicad_sch, as
// pipeline/check_tonestack_wiring.py walks it), with only the part VALUES taken
// from the preset. It must agree with the lab at every setting tried.
//
// (ii) Closed-form limits, with an ideal source, a coupler large enough to be a
// wire and no load. At very low frequency every board capacitor is open: the
// treble path is cut off, nothing flows in the link, and the output is the bass
// wiper's tap on the series chain 220 kΩ · bass track · 22 kΩ, so
//     H(0) = (Rb·b + Rf) / (Ra + Rb + Rf)
// whatever the Treble control does. At very high frequency every capacitor is
// a short: the bass pot is shorted out end to end, its wiper node sits on Ra to
// the input and Rf to ground, and the treble pot divides between the input and
// ground with the link between the two:
//     (1 − O)/Rt1 − O/Rt2 + (X − O)/Rl = 0,   (1 − X)/Ra − X/Rf + (O − X)/Rl = 0
// with Rt1 = Rt(1 − t) and Rt2 = Rt·t — two equations solved below by hand, and
// independent of the Bass control.
const JAMES_TOL_DB = 1e-3;
{
  const P = pb15n.parts;
  const deck = (t, b) => [
    '* B-15N channel 1 tone board, written from the drawing',
    'VS src 0 dc 0 ac 1',
    `RSRC src plate ${P.rSource}`,
    `C10 plate board_in ${P.coupler}`,
    `RTA1 board_in vr2_top ${P.bassSeries}`,
    `RVR2A vr2_top vr2_wiper ${Math.max(P.bassPot * (1 - b), 0.5)}`,
    `RVR2B vr2_wiper vr2_bottom ${Math.max(P.bassPot * b, 0.5)}`,
    `CTA1 vr2_top vr2_wiper ${P.bassTopCap}`,
    `CTA2 vr2_bottom vr2_wiper ${P.bassFootCap}`,
    `RTA2 vr2_bottom 0 ${P.bassFoot}`,
    `R17 vr2_wiper vr3_wiper ${P.link}`,
    `CTA3 board_in vr3_top ${P.trebleCap}`,
    `RVR3A vr3_top vr3_wiper ${Math.max(P.treblePot * (1 - t), 0.5)}`,
    `RVR3B vr3_wiper vr3_bottom ${Math.max(P.treblePot * t, 0.5)}`,
    `CTA4 vr3_bottom 0 ${P.trebleFootCap}`,
    `R18 vr3_wiper 0 ${P.rLoad}`,
    '.ac dec 40 10 100k',
  ].join('\n');
  const hdir = mkdtempSync(join(tmpdir(), 'tonestack-james-'));
  let w = 0, n = 0;
  try {
    for (const [t, b] of [[5, 5], [0, 10], [10, 0], [2, 8], [9, 3]]) {
      const cir = join(hdir, `b15n-${t}-${b}.cir`), dat = join(hdir, `b15n-${t}-${b}.txt`);
      writeFileSync(cir, `${deck(t / 10, b / 10)}\n.control\nrun\nset filetype=ascii\nwrdata ${dat} v(vr3_wiper)\nquit\n.endc\n.end\n`);
      execFileSync('ngspice', ['-b', cir], { stdio: ['ignore', 'ignore', 'pipe'] });
      for (const line of readFileSync(dat, 'utf8').trim().split('\n')) {
        const [f, re, im] = line.trim().split(/\s+/).map(Number);
        w = Math.max(w, Math.abs(20 * Math.log10(Math.hypot(re, im)) - responseDb(pb15n, tb(t, b), f)));
        n++;
      }
    }
  } finally {
    rmSync(hdir, { recursive: true, force: true });
  }
  const ok = w <= JAMES_TOL_DB;
  if (!ok) failures++;
  console.log(`${ok ? 'ok  ' : 'FAIL'} topology b15n board vs a deck written from the drawing: worst |Δ| ${w.toExponential(2)} dB over ${n} points`);

  // The coupler stands in for a wire: a megafarad at the low limit, where its
  // reactance must vanish beside 1.24 MΩ, and one farad at the high limit, where
  // a larger value only costs the elimination its precision.
  const idealLo = { ...pb15n, parts: { ...P, rSource: 0, rLoad: 0, coupler: 1e6 } };
  const idealHi = { ...pb15n, parts: { ...P, rSource: 0, rLoad: 0, coupler: 1 } };
  const { bassSeries: Ra, bassPot: Rb, bassFoot: Rf, treblePot: Rt, link: Rl } = P;
  let wLo = 0, wHi = 0;
  for (const [t, b] of [[5, 5], [1, 9], [9, 1], [3, 3], [7, 7], [2, 6]]) {
    const lo = 20 * Math.log10((Rb * b / 10 + Rf) / (Ra + Rb + Rf));
    wLo = Math.max(wLo, Math.abs(lo - responseDb(idealLo, tb(t, b), 1e-4)));
    // Cramer's rule on the two high-frequency node equations, unknowns O and X.
    const g1 = 1 / (Rt * (1 - t / 10)), g2 = 1 / (Rt * t / 10), gl = 1 / Rl, ga = 1 / Ra, gf = 1 / Rf;
    const a11 = g1 + g2 + gl, a12 = -gl, a21 = -gl, a22 = ga + gf + gl;
    const o = (g1 * a22 - a12 * ga) / (a11 * a22 - a12 * a21);
    wHi = Math.max(wHi, Math.abs(20 * Math.log10(o) - responseDb(idealHi, tb(t, b), 1e7)));
  }
  for (const [label, worst] of [['low-frequency limit', wLo], ['high-frequency limit', wHi]]) {
    const good = worst <= JAMES_TOL_DB;
    if (!good) failures++;
    console.log(`${good ? 'ok  ' : 'FAIL'} topology b15n board ${label} vs closed form: worst |Δ| ${worst.toExponential(2)} dB`);
  }
}

// -------------------------------------------------------- 2. study figures
const at1k = (p, q) => responseDb(p, q, 1000);
function expect(label, got, want, tol) {
  const ok = Math.abs(got - want) <= tol;
  if (!ok) failures++;
  console.log(`${ok ? 'ok  ' : 'FAIL'} study ${label}: computed ${got.toFixed(3)}, study prints ${want}`);
}

// The comparison table, on the 5F6-A's parts (one-decimal figures, gaps from
// the unrounded values).
const rows = [
  ['Treble 5 · Middle 5 · Bass 5', pos(5, 5, 5), -12.8, -13.8, 0.9],
  ['Treble 10 · Middle 1 · Bass 9', pos(10, 1, 9), -13.5, -23.2, 9.7],
  ['Treble 5 · Middle 0 · Bass 0', pos(5, 0, 0), -17.2, -100.7, 83.5],
  ['Treble 10 · Middle 0 · Bass 0', pos(10, 0, 0), -12.3, -100.9, 88.6],
];
for (const [label, q, lWant, jWant, gapWant] of rows) {
  const l = at1k(p5f6a, q), j = at1k(j5f6a, q);
  expect(`${label} · ladder`, l, lWant, 0.06);
  expect(`${label} · joined`, j, jWant, 0.06);
  expect(`${label} · gap`, l - j, gapWant, 0.06);
}

// Worst 1 kHz disagreement across the whole-number dial settings with neither
// Bass nor Middle at zero.
let detentMax = { g: -Infinity, t: 0, m: 0, b: 0 };
for (let t = 0; t <= 10; t++) for (let m = 1; m <= 10; m++) for (let b = 1; b <= 10; b++) {
  const g = Math.abs(at1k(p5f6a, pos(t, m, b)) - at1k(j5f6a, pos(t, m, b)));
  if (g > detentMax.g) detentMax = { g, t, m, b };
}
expect('worst detent gap (Bass, Middle ≥ 1)', detentMax.g, 9.7, 0.06);
if (!(detentMax.t === 10 && detentMax.m === 1 && detentMax.b === 9)) {
  fail(`study worst detent gap sits at T${detentMax.t}·M${detentMax.m}·B${detentMax.b}, study prints T10·M1·B9`);
}

// The floors: Bass and Middle at zero, Treble at five.
const sL = summarise(p5f6a, pos(5, 0, 0));
const sJ = summarise(j5f6a, pos(5, 0, 0));
expect('ladder floor (min, B0·M0·T5)', sL.minDb, -30.8, 0.06);
expect('ladder at 1 kHz (B0·M0·T5)', sL.at1k, -17.2, 0.06);
expect('joined floor (min, B0·M0·T5)', sJ.minDb, -104.7, 0.06);

// The notch positions: Bass 10, the others at five.
const nL = summarise(p5f6a, pos(5, 5, 10));
const nJ = summarise(j5f6a, pos(5, 5, 10));
expect('ladder deepest point (B10), Hz', nL.minHz, 710, 5);
expect('joined deepest point (B10), Hz', nJ.minHz, 2100, 60);

// The blackface two-knob case: floors a decibel apart, 1 kHz still 9 dB apart.
const bL = summarise(pab, pos(5, 5, 0));
const bJ = summarise(jab, pos(5, 5, 0));
expect('ab763 ladder floor (Bass 0)', bL.minDb, -29.3, 0.06);
expect('ab763 joined floor (Bass 0)', bJ.minDb, -30.5, 0.06);
expect('ab763 gap at 1 kHz (Bass 0)', Math.abs(bL.at1k - bJ.at1k), 9, 0.5);

console.log(`\ntone-stack solver vs. ngspice + study figures: ${failures} failure(s)`);
process.exit(failures ? 1 : 0);
