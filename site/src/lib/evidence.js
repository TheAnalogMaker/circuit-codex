import fs from 'node:fs';
import path from 'node:path';
import yaml from 'js-yaml';
import { ampOpPoints, schematicNetsVerified, buildReportUrl, displayId } from './corpus.js';
import { loadVerificationReports, factoryComparison, verificationRows } from './verification.js';
import { ampCorrections } from './revisions.js';

// What is known about one circuit, as separate facts that are each true on their
// own. There is no single "verified" grade: every circuit once agreed with itself
// in all three files and passed every check while two resistors sat the wrong way
// round, so "the drawings agree" and "somebody compared it with the factory page"
// are never folded into one word.
const plural = (n, one, many = `${one}s`) => `${n} ${n === 1 ? one : many}`;
let reports;
// An unquoted date reaches us as a Date object, so both spellings are accepted.
export function parseBuildReports(text) {
  return (yaml.load(text)?.reports || []).map((r) => {
    const date = r.date instanceof Date ? r.date.toISOString().slice(0, 10) : r.date;
    if (typeof r.amp !== 'string') throw new Error(`Invalid build report #${r.issue}: put the amp id in quotes`);
    if (!/^[a-z0-9-]+$/.test(r.amp) || !fs.existsSync(path.resolve(process.cwd(), '..', 'amps', r.amp, 'meta.yaml'))
      || !/^\d{4}-\d{2}-\d{2}$/.test(date || '') || !['built', 'measured', 'both'].includes(r.kind)
      || !Number.isInteger(r.issue) || !r.by || !r.note) throw new Error(`Invalid build report: ${r.amp || 'missing amp'} #${r.issue}`);
    return { ...r, date };
  });
}
export function buildReports() {
  reports ||= parseBuildReports(fs.readFileSync(path.resolve(process.cwd(), '..', 'reference/build-reports.yaml'), 'utf8'));
  return reports;
}

export function drawingsFact(rows) {
  const by = Object.fromEntries(rows.map((r) => [r.id, r]));
  const href = '#verification';
  if (by.drawings?.status === 'Open findings') return { id: 'drawings', ok: false, href,
    label: 'Drawings: open findings', note: `Schematic against board: ${by.drawings.summary}` };
  if (by.schematic?.status === 'Checked' && by.board?.status === 'Checked' && by.drawings?.status === 'No open findings') {
    return { id: 'drawings', ok: true, href, label: 'Drawings agree',
      note: 'The schematic, the board and the simulated netlist connect the same way. This cannot catch a mistake all three share.' };
  }
  return { id: 'drawings', ok: false, href, label: 'Drawings not fully checked',
    note: 'At least one of the schematic, board and netlist comparisons is not available for this circuit.' };
}

export function voltagesFact(opRows, borrowed) {
  const gated = opRows.filter((n) => n.gated);
  const out = gated.filter((n) => n.within === false).length;
  const missing = gated.filter((n) => typeof n.within !== 'boolean' || !Number.isFinite(n.sim) || !Number.isFinite(n.chart)).length;
  const disputed = opRows.filter((n) => n.disputed).length;
  const aside = disputed ? ` ${plural(disputed, 'printed value')} that ${disputed === 1 ? 'contradicts' : 'contradict'} the rest of the source ${disputed === 1 ? 'is' : 'are'} left out.` : '';
  const f = (ok, label, note) => ({ id: 'voltages', ok, label, note: note + aside, href: '#op-point' });
  if (!gated.length) return f(false, 'No published voltages', 'There are no usable published voltages to compare with. The voltages shown are simulated.');
  if (missing) return f(false, 'Voltages not fully compared', `${missing} of ${plural(gated.length, 'published voltage')} could not be compared.`);
  if (out) return f(false, `${plural(out, 'voltage')} outside tolerance`, `${out} of ${plural(gated.length, 'published voltage')} ${out === 1 ? 'differs' : 'differ'} from the simulation by more than the stated tolerance.`);
  // Figures taken on a sibling circuit are a comparison, not a match for this one.
  if (borrowed) return f(false, 'Voltages compared with a related amp only', `No usable voltages are published for this circuit. The simulation lands within tolerance of ${plural(gated.length, 'published voltage')} from a related one, the ${borrowed}.`);
  return f(true, 'Voltages match published figures', `The simulation lands within tolerance of ${gated.length === 1 ? 'the 1 published voltage' : `all ${gated.length} published voltages`} compared.`);
}

export function comparedFact(id) {
  const c = factoryComparison(id);
  if (!c) return { id: 'compared', ok: false, href: '#verification', label: 'Not yet compared with the factory drawing',
    note: 'The facts were read from the cited sources, but no line-by-line comparison with the factory drawing is on record.' };
  return { id: 'compared', ok: !c.changed, href: '#verification', date: c.date, url: c.url,
    label: `Compared with the factory drawing ${c.date}${c.changed ? ' · changed since' : ''}`,
    note: `${c.by === 'person' ? 'A person' : 'An AI-assisted review'} read the factory pages separately, compared them with this circuit, and fixed the errors found. Points the drawings leave open are listed.`
      + (c.changed ? ' The circuit has changed since and has not been compared again.' : '') };
}

export function builtFact(id, list = buildReports()) {
  const mine = list.filter((r) => r.amp === id);
  const people = new Set(mine.map((r) => String(r.by).toLowerCase())).size;
  return { id: 'built', ok: people > 0, count: people, href: '#verification', reports: mine,
    label: people ? `Built or measured by ${people === 1 ? '1 person' : `${people} people`}` : 'No build reports yet',
    note: people ? 'Reported by readers and accepted by the maintainer. Each report links to its public record.'
      : 'Nobody has reported building or measuring one from this page.' };
}

const memo = new Map();
export function ampEvidence(amp) {
  if (!memo.has(amp.id)) {
    const opRows = ampOpPoints(amp);
    const rows = verificationRows(amp, { schematicChecked: schematicNetsVerified(amp), opRows, reports: loadVerificationReports() });
    memo.set(amp.id, { facts: [drawingsFact(rows), voltagesFact(opRows, amp.voltages?.reference_circuit), comparedFact(amp.id), builtFact(amp.id)],
      rows, corrections: ampCorrections(amp.id).length,
      reportUrl: buildReportUrl({ ampId: amp.id, display: displayId(amp.id) }) });
  }
  return memo.get(amp.id);
}
export const fact = (amp, id) => ampEvidence(amp).facts.find((f) => f.id === id);
