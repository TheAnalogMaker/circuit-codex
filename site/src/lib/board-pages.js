// Cut a wide board drawing into print pages.
//
// A cut never crosses a part, a socket or a control. Wires, the ground bus and
// the board's outline run over it, and every wire that does gets the same number
// on both pages, so it can be followed without lining paper up. The pages butt
// together: nothing is repeated and nothing falls between them. Lettering that
// sits on a cut is printed whole on both pages, over the margin. The notes and
// colour key under the drawing are not cut at all: they are set again as text.
//
// It reads the committed SVG (docs/layout-schema.md), so a page cannot show
// anything the drawing doesn't.

export const SPAN = 1500; // widest page, in drawing units: about 0.17 mm each on Letter
export const ONE = 1700; // a drawing up to this wide stays whole
const CLEAR = 5; // least space between a cut and anything it must not touch

const attr = (tag, name) => {
  const m = new RegExp(`\\s${name}="([^"]*)"`).exec(tag);
  return m ? m[1] : null;
};
const num = (tag, name) => Number(attr(tag, name) ?? 0);

// Points along a path of M/L/Q/A/q commands. Curves are sampled.
export function pathPoints(d) {
  const t = d.match(/[A-Za-z]|-?[\d.]+(?:e-?\d+)?/g) ?? [];
  const out = [];
  let i = 0, c = 'M', x = 0, y = 0;
  const n = () => Number(t[i++]);
  while (i < t.length) {
    if (/[A-Za-z]/.test(t[i])) c = t[i++];
    if (c === 'Z' || c === 'z') continue;
    if (c === 'M' || c === 'L') { x = n(); y = n(); out.push([x, y]); }
    else if (c === 'Q' || c === 'q') {
      const r = c === 'q' ? [x, y] : [0, 0];
      const a = [n() + r[0], n() + r[1]], b = [n() + r[0], n() + r[1]];
      for (let k = 1; k <= 8; k++) {
        const s = k / 8, u = 1 - s;
        out.push([u * u * x + 2 * u * s * a[0] + s * s * b[0], u * u * y + 2 * u * s * a[1] + s * s * b[1]]);
      }
      [x, y] = b;
    } else if (c === 'A') {
      let r = n(); n(); n();
      const large = n(), sweep = n(), ex = n(), ey = n();
      const dx = ex - x, dy = ey - y, chord = Math.hypot(dx, dy);
      if (chord > 0) {
        r = Math.max(r, chord / 2);
        const h = Math.sqrt(r * r - (chord * chord) / 4) * (large === sweep ? -1 : 1);
        const cx = (x + ex) / 2 - (dy / chord) * h, cy = (y + ey) / 2 + (dx / chord) * h;
        const from = Math.atan2(y - cy, x - cx);
        let turn = Math.atan2(ey - cy, ex - cx) - from;
        if (sweep && turn < 0) turn += 2 * Math.PI;
        if (!sweep && turn > 0) turn -= 2 * Math.PI;
        for (let k = 1; k <= 8; k++) out.push([cx + r * Math.cos(from + (turn * k) / 8), cy + r * Math.sin(from + (turn * k) / 8)]);
      }
      [x, y] = [ex, ey];
    } else throw new Error(`board-pages: path command ${c} is not handled`);
  }
  return out;
}

// Every element's box and its layer. Only rotate(a cx cy) is used by the renderer.
export function boxes(svg) {
  const out = [];
  const stack = [];
  const re = /<(\/?)(g|rect|circle|line|path|text|polyline|ellipse)\b([^>]*?)(\/?)>([^<]*)/g;
  for (const [all, close, name, a, self, body] of svg.matchAll(re)) {
    if (name === 'g') {
      if (close) stack.pop();
      else if (!self) stack.push({ layer: attr(a, 'data-layer'), ref: attr(a, 'data-ref'), rot: attr(a, 'transform') });
      continue;
    }
    if (close) continue;
    let pts;
    if (name === 'rect') {
      const x = num(a, 'x'), y = num(a, 'y'), w = num(a, 'width'), h = num(a, 'height');
      pts = [[x, y], [x + w, y], [x, y + h], [x + w, y + h]];
    } else if (name === 'circle' || name === 'ellipse') {
      const x = num(a, 'cx'), y = num(a, 'cy'), r = num(a, name === 'circle' ? 'r' : 'rx'), q = num(a, name === 'circle' ? 'r' : 'ry');
      pts = [[x - r, y - q], [x + r, y + q], [x - r, y + q], [x + r, y - q]];
    } else if (name === 'line') pts = [[num(a, 'x1'), num(a, 'y1')], [num(a, 'x2'), num(a, 'y2')]];
    else if (name === 'path') pts = pathPoints(attr(a, 'd'));
    else if (name === 'polyline') pts = attr(a, 'points').trim().split(/\s+/).map((p) => p.split(',').map(Number));
    else {
      const x = num(a, 'x'), y = num(a, 'y'), s = num(a, 'font-size');
      const mono = /Mono|Menlo|Consolas/.test(attr(a, 'font-family') ?? '');
      const w = body.replace(/&[^;]+;/g, '&').length * s * ((mono ? 0.61 : 0.55) + (parseFloat(attr(a, 'letter-spacing')) || 0));
      const anchor = attr(a, 'text-anchor');
      const l = anchor === 'middle' ? x - w / 2 : anchor === 'end' ? x - w : x;
      pts = [[l, y - s], [l + w, y + s * 0.3], [l, y + s * 0.3], [l + w, y - s]];
    }
    for (const rot of [attr(a, 'transform'), ...stack.map((g) => g.rot).reverse()].filter(Boolean)) {
      const m = /^rotate\((-?[\d.]+)[ ,]+(-?[\d.]+)[ ,]+(-?[\d.]+)\)$/.exec(rot);
      if (!m) throw new Error(`board-pages: transform ${rot} is not handled`);
      const [k, cx, cy] = [(Number(m[1]) * Math.PI) / 180, Number(m[2]), Number(m[3])];
      pts = pts.map(([x, y]) => [cx + (x - cx) * Math.cos(k) - (y - cy) * Math.sin(k), cy + (x - cx) * Math.sin(k) + (y - cy) * Math.cos(k)]);
    }
    const g = [...stack].reverse().find((s) => s.layer) ?? {};
    const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
    out.push({
      name, body, pts, src: all, rot: Boolean(attr(a, 'transform')) || stack.some((g) => g.rot), layer: g.layer ?? null, ref: g.ref ?? null,
      x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys),
    });
  }
  return out;
}

const RUNS = new Set(['wire', 'heater', 'ground']);

// The cheapest set of cuts. One more page costs about as much as cutting along a
// wire, a sliver more than that, and uneven widths cost a little.
function cutLine(width, blocked, cost) {
  const free = [];
  let to = 0;
  for (const [a, b] of [...blocked.sort((p, q) => p[0] - q[0]), [width, width]]) {
    for (let x = Math.ceil(to); x < a; x += 2) free.push(x);
    to = Math.max(to, b);
  }
  const at = [0, ...free.filter((x) => x > 0 && x < width), width];
  const price = at.map((x, i) => (i === 0 || i === at.length - 1 ? 0 : cost(x)));
  const best = [[0, -1]];
  for (let j = 1; j < at.length; j++) {
    best[j] = null;
    for (let i = j - 1; i >= 0 && at[j] - at[i] <= SPAN; i--) {
      if (!best[i]) continue;
      const c = best[i][0] + price[j] + 50 + (1 - (at[j] - at[i]) / SPAN) ** 2 * 40 + (at[j] - at[i] < 450 ? 80 : 0);
      if (!best[j] || c < best[j][0]) best[j] = [c, i];
    }
  }
  if (!best.at(-1)) return null;
  const cuts = [];
  for (let j = at.length - 1; j >= 0; j = best[j][1]) cuts.unshift(at[j]);
  return cuts;
}

const crossings = (runs, x) => {
  const seen = new Map();
  for (const r of runs) {
    for (let i = 1; i < r.pts.length; i++) {
      const [[ax, ay], [bx, by]] = [r.pts[i - 1], r.pts[i]];
      if ((ax < x) === (bx < x)) continue;
      const y = ay + ((by - ay) * (x - ax)) / (bx - ax);
      const key = `${r.ref}@${Math.round(y / 3)}`;
      if (!seen.has(key)) seen.set(key, { y, ground: r.layer === 'ground' });
    }
  }
  return [...seen.values()].sort((p, q) => p.y - q.y);
};

// The key as rows of {swatch, text}: each swatch is the drawing's own marks to
// the left of its lettering, in a box of its own.
function keyRows(low, height) {
  const texts = low.filter((b) => b.name === 'text').sort((p, q) => p.y1 - q.y1 || p.x0 - q.x0);
  const rows = [];
  for (const t of texts) {
    const row = rows.at(-1);
    if (row && Math.abs(row[0].y1 - t.y1) < 6) row.push(t);
    else rows.push([t]);
  }
  return rows.map((row) => row.sort((p, q) => p.x0 - q.x0).map((t, i) => {
    const mid = (t.y0 + t.y1) / 2;
    const from = i ? row[i - 1].x0 + 1 : -Infinity;
    const marks = low.filter((b) => b.name !== 'text' && b.x0 > from && b.x0 < t.x0 && Math.abs((b.y0 + b.y1) / 2 - mid) < 14);
    if (!marks.length) return { text: t.body };
    const x = Math.min(...marks.map((m) => m.x0)) - 2, y = Math.min(...marks.map((m) => m.y0)) - 2;
    const w = Math.max(...marks.map((m) => m.x1)) + 2 - x, h = Math.max(...marks.map((m) => m.y1)) + 2 - y;
    return { text: t.body, box: [x, y, w, Math.min(h, height - y)] };
  }));
}

// null when the drawing cannot be cut this way; the page then falls back to
// plain overlapping strips.
export function boardPages(svg, width, height) {
  if (width <= ONE) return null;
  const all = boxes(svg);
  const drawn = all.filter((b) => b.layer && b.layer !== 'board');
  const note = all.find((b) => b.name === 'text' && /^Redrawn from/.test(b.body));
  if (!note || note.y0 <= Math.max(...drawn.map((b) => b.y1))) return null;
  const band = note.y0 - 12;

  const big = (b) => b.name !== 'text' && b.x1 - b.x0 > width * 0.6; // paper, borders, the board's outline
  const above = all.filter((b) => b.y0 < band && !big(b));
  const runs = all.filter((b) => RUNS.has(b.layer) && b.name === 'path');
  const words = above.filter((b) => b.name === 'text');
  const bodies = above.filter((b) => b.name !== 'text' && (b.layer === 'part' || b.layer === 'offboard'));
  const marks = above.filter((b) => b.name !== 'text' && !bodies.includes(b) && !runs.includes(b));
  const upright = [];
  for (const r of runs) {
    for (let i = 1; i < r.pts.length; i++) {
      const [p, q] = [r.pts[i - 1], r.pts[i]];
      if (Math.abs(q[1] - p[1]) > Math.abs(q[0] - p[0]) * 1.2) upright.push({ x0: Math.min(p[0], q[0]), x1: Math.max(p[0], q[0]) });
    }
  }
  const on = (list, x, gap) => list.filter((b) => b.x0 - gap < x && b.x1 + gap > x).length;
  const cuts = cutLine(width, bodies.map((b) => [b.x0 - CLEAR, b.x1 + CLEAR]),
    (x) => crossings(runs, x).length + 60 * on(upright, x, 8) + 15 * on(marks, x, 2) + 25 * on(words, x, 4));
  if (!cuts) return null;

  let k = 0;
  const at = cuts.map((x, i) => (i === 0 || i === cuts.length - 1 ? [] : crossings(runs, x).map((c) => ({ y: c.y, label: c.ground ? 'GND' : String(++k) }))));
  const over = (x) => words.filter((b) => b.x0 - 2 < x && b.x1 + 2 > x && !b.rot).map((b) => b.src + '</text>').join('');
  const pages = cuts.slice(0, -1).map((x, i) => ({
    x, w: cuts[i + 1] - x, left: at[i], right: at[i + 1],
    whole: (i ? over(x) : '') + (i < cuts.length - 2 ? over(cuts[i + 1]) : ''),
  }));
  return { pages, band, key: keyRows(all.filter((b) => b.y0 >= band && !big(b)), height), span: Math.max(...pages.map((p) => p.w)) };
}

// Labels at least `gap` apart, each as near its wire as that allows.
export function spread(marks, gap, max) {
  const y = marks.map((m) => m.y);
  for (let i = 1; i < y.length; i++) y[i] = Math.max(y[i], y[i - 1] + gap);
  for (let i = y.length - 1, top = max; i >= 0; i--) { y[i] = Math.min(y[i], top); top = y[i] - gap; }
  return marks.map((m, i) => ({ ...m, at: y[i] }));
}
