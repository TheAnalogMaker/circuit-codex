// Run from site/ after `npm run build`: node --test scripts/check-built-site.mjs
// Checks on the built output (dist/) that no source-level test can see.
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';

const dist = new URL('../dist/', import.meta.url);
const read = (rel) => fs.readFileSync(new URL(rel, dist), 'utf8');

// Every corrections-feed link is a fragment on /corrections/, and must name an
// entry that page carries. @astrojs/rss appends a slash by default, which lands
// after the fragment (#id/) and matches nothing.
test('corrections feed links land on their entries', () => {
  const feed = read('corrections.xml');
  const page = read('corrections/index.html');
  const links = [...feed.matchAll(/<link>([^<]+)<\/link>/g)].map((m) => m[1]).slice(1); // [0] is the channel
  assert.ok(links.length > 0, 'the feed has items');
  for (const link of links) {
    const url = new URL(link);
    assert.equal(url.pathname, '/corrections/', link);
    const id = decodeURIComponent(url.hash.slice(1));
    assert.ok(page.includes(`id="${id}"`), `${link} names no element on /corrections/`);
  }
});

// Every JSON data block in every page parses, and carries no raw "<": the HTML
// parser ends a script element at the first "</script" in its text, so one data
// string holding it would spill the rest of the block into the page. Built with
// jsonForScript() (src/lib/json-script.js).
import { jsonForScript } from '../src/lib/json-script.js';

test('jsonForScript leaves the parser nothing to stop on', () => {
  const value = { note: 'see </script><script>alert(1)</script> & <b>', n: 5 };
  const text = jsonForScript(value);
  assert.ok(!text.includes('<'));
  assert.deepEqual(JSON.parse(text), value);
});

test('every JSON script block in dist parses and holds no raw "<"', () => {
  const pages = fs.readdirSync(dist, { recursive: true }).filter((f) => String(f).endsWith('.html'));
  let blocks = 0;
  for (const page of pages) {
    const html = read(String(page));
    for (const m of html.matchAll(/<script type="application\/(?:ld\+)?json"[^>]*>([\s\S]*?)<\/script>/g)) {
      blocks++;
      assert.doesNotThrow(() => JSON.parse(m[1]), `${page}: a JSON block does not parse`);
      assert.ok(!m[1].includes('<'), `${page}: a JSON block holds a raw "<"`);
    }
  }
  assert.ok(blocks > 100, `expected the site's JSON blocks, found ${blocks}`);
});

// Every local <img> names a file in dist, and no _headers rule retypes it. The
// site sends nosniff, so an SVG under a text/plain rule is served with a 200 and
// never drawn; a local server ignores _headers and shows it perfectly.
test('every local image exists and keeps an image content type', () => {
  const rules = [];
  let at = null;
  for (const line of read('_headers').split('\n')) {
    if (/^\//.test(line)) at = line.trim();
    else if (/^\s+content-type:/i.test(line)) rules.push([at, line.split(':')[1].trim()]);
  }
  assert.ok(rules.length > 0, 'the _headers type rule was read');
  const seen = new Set();
  for (const page of fs.readdirSync(dist, { recursive: true }).filter((f) => String(f).endsWith('.html'))) {
    for (const m of read(String(page)).matchAll(/<img\b[^>]*?\ssrc="(\/[^"?#]+)/g)) seen.add(m[1]);
  }
  assert.ok(seen.size > 50, `expected the site's images, found ${seen.size}`);
  for (const src of seen) {
    assert.ok(fs.existsSync(new URL(`.${src}`, dist)), `${src} is not in dist`);
    for (const [path, type] of rules) {
      const hit = path.endsWith('*') ? src.startsWith(path.slice(0, -1)) : src === path;
      assert.ok(!hit || type.startsWith('image/'), `${src} would be served as ${type} (rule ${path})`);
    }
  }
});

// MIT and ISC both ask that the notice travels with every copy of the software.
test('bundled software ships with its licence notices, and the notice page links them', () => {
  const list = read('vendor/LICENSES.txt');
  for (const line of ['KiCanvas is (c) 2022 by Alethea Katherine Flowers', 'Copyright (c) 2016, Mapbox', 'Copyright 2022 Pagefind'])
    assert.ok(list.includes(line), `LICENSES.txt lost "${line}"`);
  assert.match(read('vendor/kicanvas.js').slice(0, 300), /Alethea Katherine Flowers[^]*\/vendor\/LICENSES\.txt/);
  assert.ok(read('notice/index.html').includes('href="/vendor/LICENSES.txt"'));
});
