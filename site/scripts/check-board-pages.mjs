// The print pack's board pages (src/lib/board-pages.js), over every committed
// board drawing: no cut touches a part, the pages lose and repeat nothing, and a
// wire that leaves a page has the same number where it comes back.
//   node --test scripts/check-board-pages.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { boardPages, boxes, pathPoints, ONE, SPAN } from '../src/lib/board-pages.js';

const amps = new URL('../../amps/', import.meta.url);
const boards = fs.readdirSync(amps).map((id) => [id, new URL(`${id}/layout-sheet.svg`, amps)])
  .filter(([, f]) => fs.existsSync(f)).map(([id, f]) => {
    const svg = fs.readFileSync(f, 'utf8');
    const [, w, h] = /viewBox="0 0 ([\d.]+) ([\d.]+)"/.exec(svg).map(Number);
    return { id, svg, w, h };
  });

test('an arc is measured where it bulges, not along its chord', () => {
  const xs = pathPoints('M 0 0 A 5 5 0 0 1 0 10').map((p) => p[0]);
  assert.ok(Math.max(...xs) > 4.9 && Math.min(...xs) > -0.01, xs.join());
});

test('every wide board is cut between its parts', () => {
  assert.ok(boards.length > 30);
  for (const { id, svg, w, h } of boards) {
    const r = boardPages(svg, w, h);
    if (w <= ONE) { assert.equal(r, null, id); continue; }
    assert.ok(r, `${id} fell back to overlapping strips`);
    // the same part's marks taken together, so a cut between a body and its lead shows
    const parts = new Map();
    for (const b of boxes(svg)) {
      if (b.name === 'text' || !['part', 'offboard'].includes(b.layer) || b.y0 > r.band) continue;
      const p = parts.get(b.ref) ?? [Infinity, -Infinity];
      parts.set(b.ref, [Math.min(p[0], b.x0), Math.max(p[1], b.x1)]);
    }
    let x = 0;
    r.pages.forEach((p, i) => {
      assert.equal(p.x, x, `${id}: page ${i + 1} starts where the last ended`);
      assert.ok(p.w <= SPAN, `${id}: page ${i + 1} is ${p.w} wide`);
      x += p.w;
      if (i) {
        assert.deepEqual(p.left, r.pages[i - 1].right, `${id}: wire numbers either side of cut ${i}`);
        for (const [ref, [a, b]] of parts) assert.ok(!(a < p.x && b > p.x), `${id}: cut ${i} goes through ${ref}`);
      }
    });
    assert.equal(x, w, `${id}: the pages cover the drawing`);
    const said = r.key.flat().map((k) => k.text).join(' ');
    for (const b of boxes(svg)) if (b.name === 'text' && b.y0 >= r.band) assert.ok(said.includes(b.body), `${id}: key lost "${b.body}"`);
  }
});
