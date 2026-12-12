// Board ↔ schematic name map (board-views PR 10). The amp page links a part on
// the board drawing to its symbol in the KiCanvas schematic viewer and back, by
// reference designator. Most parts carry the same designator in both places. A
// valve does not: the board draws one socket (V1), and the sheet letters each
// section as its own symbol (V1A, V1B). The map is read from the schematic file
// at build time, so the page never guesses a name the sheet doesn't carry.
import fs from 'node:fs';
import path from 'node:path';

const AMPS_DIR = path.resolve(process.cwd(), '..', 'amps');

// The end of the s-expression that opens at `start` (an index of "("), with
// quoted strings skipped, so a ")" inside a property value can't end it early.
function closeParen(text, start) {
  let depth = 0;
  for (let i = start; i < text.length; i++) {
    const ch = text[i];
    if (ch === '"') {
      for (i++; i < text.length && text[i] !== '"'; i++) if (text[i] === '\\') i++;
    } else if (ch === '(') depth++;
    else if (ch === ')' && --depth === 0) return i;
  }
  return -1;
}

// The reference designators of the symbols placed on the sheet, in file order.
// The library templates inside (lib_symbols …) also carry a "Reference"
// property (a bare R, C or V), so that block is cut out first. Power and flag
// symbols (#PWR01) are not parts and are left out.
export function placedSchematicRefs(text) {
  const lib = text.indexOf('(lib_symbols');
  if (lib >= 0) {
    const end = closeParen(text, lib);
    if (end < 0) throw new Error('unbalanced (lib_symbols …) block');
    text = text.slice(0, lib) + text.slice(end + 1);
  }
  const refs = [];
  for (const m of text.matchAll(/\(symbol\s+\(lib_id\s+"/g)) {
    const end = closeParen(text, m.index);
    if (end < 0) throw new Error('unbalanced placed symbol');
    const ref = /\(property\s+"Reference"\s+"((?:[^"\\]|\\.)*)"/.exec(text.slice(m.index, end));
    if (ref && !ref[1].startsWith('#')) refs.push(ref[1]);
  }
  return refs;
}

// The bottle a section designator belongs to: V1A and V1B are both V1. This is
// the CI gate's own rule, `_strip_unit` in pipeline/validate.py, which the
// parts list's "V1A and V1B are both V1" note rests on. It is mirrored here
// rather than reinvented, and check-kicanvas-api.mjs proves the two agree.
export function bottleRef(ref) {
  return ref.length > 1 && 'AB'.includes(ref.at(-1)) && 'VTLD'.includes(ref[0])
    ? ref.slice(0, -1) : ref;
}

// { boardRef: [schematic refs] } for every board ref the sheet carries: the
// same designator where the sheet has it, then each section the sheet letters
// for that bottle, in order. A board ref with no symbol gets no entry, so the
// page offers no link for it.
export function boardToSchematic(boardRefs, schematicRefs) {
  const placed = new Set(schematicRefs);
  const map = {};
  for (const ref of boardRefs) {
    const targets = [
      ...(placed.has(ref) ? [ref] : []),
      ...[...placed].filter((s) => s !== ref && bottleRef(s) === ref).sort(),
    ];
    if (targets.length) map[ref] = targets;
  }
  return map;
}

// The map for one amp page, or null where there is no board or no sheet.
export function schematicLinkMap(amp) {
  if (!amp?.hasSchematic || !amp?.hasLayout) return null;
  const file = path.join(AMPS_DIR, amp.id, 'schematic.kicad_sch');
  const map = boardToSchematic(amp.layoutPartRefs || [], placedSchematicRefs(fs.readFileSync(file, 'utf8')));
  return Object.keys(map).length ? map : null;
}
