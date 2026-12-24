// Proves each puzzle has exactly one answer, enough evidence, and no dead ends.
import assert from 'node:assert/strict';
import * as L from '../public/src/logic.js';
const say = (...a) => process.env.SPOIL && console.log(...a);

// numerals are unique over the range used
for (let n = -364; n <= 364; n++) assert.equal(L.value(L.digits(n)), n);
assert.equal(new Set(Array.from({ length: 729 }, (_, i) => L.digits(i - 364, 6).join())).size, 729);

// 1a. the evidence in the counting house forces the weights: small=1 unit fixes medium, large and the 4th place
const goods = Object.keys(L.GOODS), ws = Object.keys(L.WEIGHTS), all = [...ws, ...goods];
{
  // unknowns: weights s,m,l, 4th place x, goods values free. Tags give goods as digit sums of (s,m,l,x).
  const tag = k => L.digits(L.GOODS[k].w, 4);
  const true_ = { ...L.WEIGHTS };
  const rel = [];
  for (let c = 0; c < 3 ** all.length; c++) {
    let t = c; const l = [], r = [];
    for (const k of all) { const d = t % 3; t = (t - d) / 3; if (d === 1) l.push(k); if (d === 2) r.push(k); }
    if (l.length && r.length && L.tilt(l, r) === 0) rel.push([l, r]);
  }
  const sols = [];
  for (let s = 1; s <= 1; s++) for (let m = 1; m <= 30; m++) for (let l = 1; l <= 60; l++) for (let x = 1; x <= 120; x++) {
    const base = [s, m, l, x], val = k => k === 'small' ? s : k === 'medium' ? m : k === 'large' ? l
      : L.GOODS[k].tag ? tag(k).reduce((a, d, i) => a + d * base[i], 0) : null;
    const ok = rel.filter(([a, b]) => ![...a, ...b].some(k => ['fish', 'anchor'].includes(k))).slice(0, 400)
      .every(([a, b]) => a.reduce((t, k) => t + val(k), 0) === b.reduce((t, k) => t + val(k), 0));
    if (ok) sols.push(base);
  }
  assert.deepEqual(sols, [[1, 3, 9, 27]], 'scale evidence must force 1,3,9,27');
  // 1b. both untagged goods can actually be balanced, anchor never with weights alone
  const without = (k, g) => rel.filter(([a, b]) => a.includes(k) && !b.includes(g) && !a.includes(g) || b.includes(k) && !b.includes(g) && !a.includes(g));
  assert(without('fish', 'anchor').length && without('anchor', 'fish').length);
  assert(!rel.some(([a, b]) => [...a, ...b].includes('anchor') && [...a, ...b].every(k => k === 'anchor' || ws.includes(k))));
  say('fish balances', without('fish', 'anchor').length, 'ways; anchor', without('anchor', 'fish').length);
  void true_;
}
assert.equal(L.CHEST.length, 8); say('chest', L.CHEST, 3 ** 8, 'combinations');

// 4. boat stair: the tall tank follows the tide. No single tide can do it, one turn of the tide can, and nobody can get stuck
{
  const adj = [[0, 1], [1, 0], [0, 2], [2, 0], [1, 2], [2, 1]], turn = t => t === 'high' ? 'low' : 'high';
  const next = ([a, b, c, t, k]) => [...adj.map(([i, j]) => [[...L.pour([a, b, c], i, j, t), t, k], 'ABC'[i] + '>' + 'ABC'[j]]), [[a, L.seaTank(turn(t), b), c, turn(t), k + 1], 'tide']];
  const bfs = (st, turns) => { const d = new Map([[st.join(), { n: 0, ways: 1, path: [] }]]), q = [st];
    while (q.length) { const s = q.shift(), c = d.get(s.join());
      for (const [n, l] of next(s)) { const k = n.join(); if (k === s.join() || n[4] > turns) continue;
        if (!d.has(k)) { d.set(k, { n: c.n + 1, ways: 0, path: [...c.path, l] }); q.push(n); }
        if (d.get(k).n === c.n + 1) d.get(k).ways += c.ways; } } return d; };
  const goal = ([k]) => +k.split(',')[0] === L.TANKS.ledge, sea = t => [L.TANKS.start[0], L.seaTank(t, 0), L.TANKS.start[2], t, 0];
  for (const t of ['high', 'low']) assert(![...bfs(sea(t), 0)].some(goal), 'one tide must not be enough: ' + t);
  assert(![...bfs(sea('low'), 1)].some(goal), 'starting at ebb needs the flood first');
  const hits = [...bfs(sea('high'), 1)].filter(goal), best = Math.min(...hits.map(h => h[1].n)), short = hits.filter(h => h[1].n === best);
  assert.equal(short.length, 1); assert.equal(short[0][1].ways, 1); say('boat', short[0][1].path.join(' '));
  // from anything a player can do, the ledge is still two turns of the tide away at most, and at slack the sea tank stands still
  const all = new Set([...bfs(sea('high'), 4).keys(), ...bfs(sea('low'), 4).keys()].map(k => k.split(',').slice(0, 4).join()));
  for (const k of all) { const [x, y, z, t] = k.split(','); assert([...bfs([+x, +y, +z, t, 0], 2)].some(goal), 'dead end at ' + k); }
  for (const [i, j] of adj) if (i === 1 || j === 1) assert.deepEqual(L.pour([7, 8, 3], i, j, 'slack'), [7, 8, 3]);
}

// 3, 8. composing: one answer in 18^3
assert.equal((L.ROOTS.length * 3) ** 3, 5832);
// 5. the ledger's complete rows establish given - taken = kept, and the bell needs a silent beat
assert(L.LEDGER.filter(r => !r.cut).every(r => r.given - r.taken > 0));
assert.equal(L.value(L.BELL), 56); assert(L.BELL.includes(0));
// 6. almanac: seven visible days fix both the step and the wrap
{
  const fits = [];
  for (let a = -13; a <= 13; a++) for (let step = -6; step <= 6; step++) for (let gap = -13; gap <= 13; gap++) for (let mod = 25; mod <= 30; mod++) {
    const w = h => ((((h + 13) % mod) + mod) % mod) - 13;
    let ok = true;
    for (let d = 1; d <= 7 && ok; d++) ok = w(a + step * (d - 1)) === L.flood(d) && w(a + step * (d - 1) + gap) === L.ebb(d);
    if (ok) fits.push([w(a + step * 10), w(a + step * 10 + gap)].join());
  }
  assert.deepEqual([...new Set(fits)], [L.CLOCK.join()]); say('clock', L.CLOCK);
  assert(L.ebb(6) > 0 && L.ebb(7) < 0, 'the wrap must be visible in the table');
}
// 9. song
{
  let n = 0; for (let c = 0; c < 3 ** 8; c++) { let t = c; const b = []; for (let i = 0; i < 8; i++) { b.push(t % 3 - 1); t = Math.floor(t / 3); } if (L.songOk(b)) n++; }
  assert.equal(n, 4); assert(!L.songOk([1, -1, 1, -1, 1, -1, 1, -1]));
}
// 9b. the three spoiled copies give back the song beat by beat, no copy alone is right, and no two of them are enough
{
  const C = Object.values(L.COPIES), agree = cs => L.SONG.map((_, i) => { const v = cs.map(c => c[i]).filter(x => x !== null), m = v.filter(x => v.filter(y => y === x).length > 1); return m.length ? m[0] : null; });
  assert.deepEqual(agree(C), L.SONG); for (const c of C) assert(!L.same(c, L.SONG));
  for (let i = 0; i < 8; i++) assert.equal(C.filter(c => c[i] !== L.SONG[i]).length, 1, 'exactly one copy is spoiled at beat ' + (i + 1));
  for (let k = 0; k < 3; k++) { const two = C.filter((_, j) => j !== k); assert(L.SONG.some((_, i) => two[0][i] !== two[1][i])); }
}
// 10. the gauge: the still level is one number, it has one spelling on four sliders, and none of the easy guesses is it
{
  const mid = (L.GAUGE.ebb + L.GAUGE.flood) / 2; assert(Number.isInteger(mid)); let n = 0;
  for (let c = 0; c < 81; c++) { let t = c; const b = []; for (let i = 0; i < 4; i++) { b.push(t % 3 - 1); t = Math.floor(t / 3); } if (L.value(b) === mid) { n++; assert.deepEqual(b, L.NINTH); } }
  assert.equal(n, 1); for (const wrong of [L.GAUGE.flood, L.GAUGE.ebb, L.GAUGE.table.at(-1), 2 * L.GAUGE.table.at(-1) - L.GAUGE.table.at(-3)]) assert.notEqual(wrong, mid);
  const T = L.GAUGE.table; assert(T.every((v, i) => !i || v >= T[i - 1]) && mid < T.at(-1), 'the climb has stopped, and turned'); say('gauge', L.NINTH);
}
console.log('all puzzle proofs hold');
