// Run from site/: node --test scripts/check-tonestack-state.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { toneStackPresets } from '../src/lib/corpus.js';
import { curvePath, maxPositions, responseDb, sweepFrequencies } from '../src/lib/tonestack.js';
import {
  CONTROLS, readLabState, writeLabState, selectLabPreset, pinLabComparison,
  referenceSetting, labCurvePaths,
} from '../src/lib/tonestack-state.js';

const presets = toneStackPresets();
const byId = (id) => presets.find((p) => p.id === id);
const frequencies = sweepFrequencies();

test('legacy preset links restore five for every active control', () => {
  for (const preset of presets) {
    const state = readLabState('?preset=' + preset.id, presets);
    assert.equal(state.preset, preset);
    assert.equal(state.comparison, null);
    for (const c of preset.controls) assert.equal(state.pos[c], 0.5);
  }
  assert.equal(readLabState('?preset=unknown', presets).preset, presets[0]);
  assert.equal(readLabState('', presets).preset, presets[0]);
});

// Links already shared before a preset was added, frozen as literals rather than
// derived from the current table: a test that loops over today's presets cannot
// notice a preset renamed, removed or re-ordered ahead of the default, and an
// old link (an antique-radio forum post, a search result) would then open a
// different circuit or different settings without any test failing. Each row is
// a link in the format the lab has always written, the circuit it must open, and
// its level at 100 Hz, 1 kHz and 5 kHz, recorded from the lab as it stood before
// the non-Fender presets were added. The id and the positions are the contract;
// the levels follow the circuits' parts lists, so a corrected value on one of
// these circuits legitimately moves its row — update the level, never the link.
const LEGACY_LINKS = [
  ['?preset=5f6&treble=2&mid=7.3&bass=9.1', '5f6', [-3.4881, -11.387, -8.5173]],
  ['?preset=5f6a&treble=2&mid=7.3&bass=9.1', '5f6a', [-3.4881, -11.387, -8.5173]],
  ['?preset=5f8a&treble=2&mid=7.3&bass=9.1', '5f8a', [-3.4881, -11.387, -8.5173]],
  ['?preset=jtm45&treble=2&mid=7.3&bass=9.1', 'jtm45', [-3.4888, -11.2727, -8.437]],
  ['?preset=jtm100&treble=2&mid=7.3&bass=9.1', 'jtm100', [-3.4888, -11.2727, -8.437]],
  ['?preset=m1987&treble=2&mid=7.3&bass=9.1', 'm1987', [-2.2964, -7.8591, -6.5393]],
  ['?preset=m1959&treble=2&mid=7.3&bass=9.1', 'm1959', [-2.2964, -7.8591, -6.5393]],
  ['?preset=m2204&treble=2&mid=7.3&bass=9.1', 'm2204', [-2.2139, -8.5619, -6.9425]],
  ['?preset=5f4&treble=2&bass=7.3', '5f4', [-8.8111, -9.4549, -8.8156]],
  ['?preset=ab763&treble=2&bass=7.3', 'ab763', [-13.6518, -22.7737, -16.079]],
  ['?preset=aa964&treble=2&bass=7.3', 'aa964', [-13.6518, -22.7737, -16.079]],
  ['?preset=aa1164&treble=2&bass=7.3', 'aa1164', [-13.6518, -22.7737, -16.079]],
  ['?preset=aa764&treble=2&bass=7.3', 'aa764', [-13.0868, -18.4393, -13.7208]],
  ['?preset=ab165&treble=2&bass=7.3', 'ab165', [-13.6518, -22.7737, -16.079]],
  ['?preset=ab763-twin&treble=2&mid=7.3&bass=9.1', 'ab763-twin', [-13.548, -22.4358, -15.9056]],
  ['?preset=ab763-super&treble=2&mid=7.3&bass=9.1', 'ab763-super', [-8.9135, -22.4859, -15.9633]],
];

test('links shared before the non-Fender presets still open the same circuit and settings', () => {
  for (const [query, id, levels] of LEGACY_LINKS) {
    const state = readLabState(query, presets);
    assert.equal(state.preset.id, id, query);
    const params = new URLSearchParams(query);
    for (const c of state.preset.controls) assert.ok(Math.abs(state.pos[c] - Number(params.get(c)) / 10) < 1e-12, query);
    [100, 1000, 5000].forEach((f, i) => {
      assert.ok(Math.abs(responseDb(state.preset, state.pos, f) - levels[i]) < 1e-3,
        `${query} at ${f} Hz: ${responseDb(state.preset, state.pos, f)} dB, was ${levels[i]} dB`);
    });
    // Writing the restored state back gives the same link, so re-sharing an
    // old link does not rewrite what it points at.
    const again = readLabState(writeLabState(state), presets);
    assert.equal(again.preset.id, id);
    assert.deepEqual(again.pos, state.pos);
  }
  // A bare address, and an unknown or retired id, still open the 5F6 the lab
  // has always opened on. The 5F2-A preset was retired in 2026-12: its drawing
  // shows a blend this lab does not model, so its old links open the default.
  for (const query of ['', '?preset=', '?preset=retired-id&treble=3', '?preset=5f2a&tone=2']) {
    assert.equal(readLabState(query, presets).preset.id, '5f6', query);
  }
  const pinned = readLabState('?preset=jtm45&treble=2&mid=7.3&bass=9.1&compare=5f6a&compare_treble=8', presets);
  assert.equal(pinned.comparison.preset.id, '5f6a');
  assert.equal(pinned.comparison.pos.treble, 0.8);
  assert.equal(pinned.comparison.pos.mid, 0.5);
});

test('malformed, non-finite and absent positions default; finite values clamp and match slider steps', () => {
  for (const raw of ['', ' ', 'NaN', 'Infinity', '-Infinity', '1e999', '5oops', '0x8', '<script>']) {
    const state = readLabState('?preset=5f6a&treble=' + encodeURIComponent(raw), presets);
    assert.equal(state.pos.treble, 0.5, raw);
  }
  const state = readLabState('?preset=5f6a&treble=-15&mid=25&bass=8.14', presets);
  assert.deepEqual(state.pos, { treble: 0, mid: 1, bass: 0.81, tone: 0.5 });
  assert.equal(readLabState('?preset=5f6a&treble=8e0', presets).pos.treble, 0.8);
});

test('all presets round-trip extremes and interior positions without changing plotted curves', () => {
  for (const preset of presets) for (const position of [0, 0.01, 0.37, 0.5, 0.81, 1]) {
    const state = readLabState('?preset=' + preset.id, presets);
    for (const c of preset.controls) state.pos[c] = position;
    const restored = readLabState(writeLabState(state), presets);
    assert.deepEqual(restored, state);
    assert.equal(labCurvePaths(restored, frequencies).live, curvePath(preset, state.pos, frequencies));
    for (const f of [100, 1000, 5000]) {
      assert.equal(responseDb(restored.preset, restored.pos, f), responseDb(preset, state.pos, f));
    }
  }
});

test('preset and family switches reset sliders and remove irrelevant control parameters', () => {
  let state = readLabState('?preset=5f6a&treble=8&mid=2&bass=9&tone=4', presets);
  for (const id of ['aa764', '5f4', 'aa1164', 'ab763-super']) {
    state = selectLabPreset(state, byId(id));
    const query = writeLabState(state, '?treble=8&mid=2&bass=9&tone=4&utm_source=forum');
    assert.equal(query.get('utm_source'), 'forum');
    for (const c of CONTROLS) {
      assert.equal(query.get(c), state.preset.controls.includes(c) ? '5.0' : null);
    }
    assert.deepEqual(readLabState(query, presets), state);
  }
});

test('pinned comparison is a snapshot retained across edits, preset switches and resets', () => {
  let state = pinLabComparison(readLabState('?preset=5f6a&treble=8&mid=2.3&bass=0', presets));
  const saved = { ...state.comparison.pos };
  const expected = curvePath(byId('5f6a'), saved, frequencies);
  state.pos.treble = 0.1;
  assert.deepEqual(state.comparison.pos, saved);
  for (const id of ['ab763', 'aa764', '5f4', 'm2204']) {
    state = selectLabPreset(state, byId(id));
    state.pos[state.preset.controls[0]] = 0.73;
    const restored = readLabState(writeLabState(state), presets);
    const paths = labCurvePaths(restored, frequencies);
    assert.equal(paths.reference, expected);
    assert.equal(paths.live, curvePath(state.preset, state.pos, frequencies));
    assert.deepEqual(restored.comparison.pos, saved);
    state = selectLabPreset(state, state.preset);
    assert.deepEqual(state.comparison.pos, saved);
  }
});

test('comparison URLs support default positions and safely reject unknown presets', () => {
  const state = readLabState('?preset=jtm45&compare=5f6a', presets);
  assert.equal(state.comparison.preset.id, '5f6a');
  assert.equal(state.comparison.pos.treble, 0.5);
  const malformed = readLabState('?preset=5f6a&compare=aa764&compare_treble=Infinity&compare_mid=7', presets);
  assert.equal(malformed.comparison.pos.treble, 0.5);
  assert.equal(writeLabState(malformed).has('compare_mid'), false);
  const unknown = readLabState('?preset=5f6a&compare=missing&compare_treble=8', presets);
  assert.equal(unknown.comparison, null);
  assert.equal(writeLabState(unknown).has('compare_treble'), false);
});

test('replacing or clearing a comparison drops old family values and restores the correct reference', () => {
  let state = pinLabComparison(readLabState('?preset=5f6a&treble=8', presets));
  const oldQuery = writeLabState(state);
  state = pinLabComparison(selectLabPreset(state, byId('aa764')));
  const query = writeLabState(state, oldQuery);
  assert.equal(query.get('compare_treble'), '5.0');
  assert.equal(query.has('compare_tone'), false);
  assert.equal(query.has('compare_mid'), false);
  state.comparison = null;
  const cleared = writeLabState(state, query);
  assert.equal(cleared.has('compare'), false);
  assert.equal(cleared.has('compare_treble'), false);
  assert.deepEqual(referenceSetting(state).pos, maxPositions());
  assert.equal(labCurvePaths(state, frequencies).reference, curvePath(byId('aa764'), maxPositions(), frequencies));
  state = selectLabPreset(state, byId('aa764'));
  assert.equal(referenceSetting(state).pos.treble, 1);
  assert.equal(referenceSetting(state).pos.bass, 1);
});

// ---- url-sync: the labs' address writer (src/lib/url-sync.js) --------------
import { urlSync } from '../src/lib/url-sync.js';

function fakeClock() {
  let now = 0, next = 1;
  const timers = new Map();
  return {
    setTimer: (fn, ms) => { const id = next++; timers.set(id, { fn, at: now + ms }); return id; },
    clearTimer: (id) => timers.delete(id),
    advance(ms) {
      now += ms;
      for (const [id, t] of [...timers]) if (t.at <= now) { timers.delete(id); t.fn(); }
    },
  };
}

test('a burst of control changes writes the address once, with the last setting', () => {
  const clock = fakeClock();
  const writes = [];
  let value = 0;
  const sync = urlSync(() => `/lab/?bass=${value}`, {
    history: { replaceState: (_s, _t, url) => writes.push(url) }, target: {}, ...clock,
  });
  for (value = 0; value <= 400; value++) { sync.schedule(); clock.advance(16); }
  value = 7.3;
  sync.schedule();
  assert.equal(writes.length, 0, 'nothing is written while the controls are moving');
  clock.advance(300);
  assert.deepEqual(writes, ['/lab/?bass=7.3']);
});

test('a throttled History API does not throw out of the lab', () => {
  const clock = fakeClock();
  const sync = urlSync(() => '/lab/', {
    history: { replaceState: () => { throw new Error('SecurityError: replaceState throttled'); } },
    target: {}, ...clock,
  });
  sync.schedule();
  assert.doesNotThrow(() => clock.advance(300));
  assert.doesNotThrow(() => sync.flush());
});

test('leaving the page inside the settle window still writes the latest setting', () => {
  const clock = fakeClock();
  const writes = [];
  const handlers = {};
  const sync = urlSync(() => '/lab/?treble=2.0', {
    history: { replaceState: (_s, _t, url) => writes.push(url) },
    target: { addEventListener: (type, fn) => { handlers[type] = fn; } }, ...clock,
  });
  sync.schedule();
  handlers.pagehide();
  assert.deepEqual(writes, ['/lab/?treble=2.0']);
});
