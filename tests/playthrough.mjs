// Plays the whole game through its own rules, start to finish, and checks that nobody can be stranded.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as G from '../public/src/game.js';
import * as L from '../public/src/logic.js';
import { hint } from '../public/src/hints.js';
import { PAPERS } from '../public/src/papers.js';
const ins = JSON.parse(readFileSync(new URL('../public/src/inscriptions.json', import.meta.url)));

// every way, both directions, and every key exists
for (const [id, n] of Object.entries(G.NODES)) for (const p of n.spots) {
  assert(p.at.length === 3 && p.at.every(Number.isFinite) && p.r > 0, id);
  if (p.kind === 'go') assert(G.NODES[p.to], id + ' > ' + p.to);
  if (p.kind === 'rub') assert(ins.items[p.key], p.key);
  if (p.kind === 'read') assert(PAPERS[p.key], p.key);
}
const walk = (s, to) => { // shortest walk through open ways
  const seen = new Map([[s.node, []]]), q = [s.node];
  while (q.length) { const n = q.shift(); if (n === to) { for (const k of seen.get(n)) { G.go(s, k); touch(s); } return true; } for (const p of G.NODES[n].spots) if (p.kind === 'go' && (!p.if || p.if({ ...s, node: n })) && !seen.has(p.to)) { seen.set(p.to, [...seen.get(n), p.to]); q.push(p.to); } }
  return false;
};
const touch = s => { for (const p of G.spots(s)) { if (p.kind === 'rub') G.rub(s, p.key, ins.items[p.key]); if (p.kind === 'read') G.read(s, p.key); if (p.kind === 'take') G.take(s, p.key); } };
const at = (s, to, dev) => { assert(walk(s, to), `cannot reach ${to} from ${s.node} at ${s.tide}`); if (dev) assert(G.nearDev(s, dev), dev + ' not at ' + to); };
const reach = s => { const seen = new Set([s.node]), q = [s.node]; while (q.length) for (const p of G.NODES[q.shift()].spots) if (p.kind === 'go' && (!p.if || p.if(s)) && !seen.has(p.to)) { seen.add(p.to); q.push(p.to); } return seen; };

function play(order) {
  const s = G.fresh(); touch(s); assert.equal(hint(s).key, 'chest');
  assert.equal(G.lever(s, 'down'), 'nocrank'); assert(!reach(s).has('street') && !reach(s).has('foundry') && !reach(s).has('study') && !reach(s).has('threshold'));
  // everything needed for the first lock is reachable before it opens
  at(s, 'counting', 'scale'); G.weigh(s, 'fish', 'l'); G.weigh(s, 'small', 'r'); G.weigh(s, 'large', 'r'); assert.equal(G.tilt(s), 1); G.weigh(s, 'medium', 'l'); assert.equal(G.tilt(s), 0);
  s.scale = {}; for (const [k, v] of [['anchor', 'l'], ['crate', 'r'], ['large', 'r'], ['small', 'l']]) G.weigh(s, k, v); assert.equal(G.tilt(s), 0);
  assert(G.nearDev(s, 'chest')); let r; L.CHEST.forEach((v, i) => { r = G.slide(s, i, v); }); assert.equal(r, 'solved');
  at(s, 'terrace', 'lever'); assert.equal(G.lever(s, 'down'), 'fitted'); assert.equal(G.lever(s, 'mid'), 'plugged'); assert.equal(G.lever(s, 'down'), 'low'); s.flags.sawlow = true;
  const jobs = {
    school() { at(s, 'school', 'reading'); assert(['light.up', 'light.mid', 'light.down', 'water.up', 'water.down', 'person.mid', 'door.up', 'door.down', 'hand.mid', 'boat.up'].every(g => s.glyphs.includes(g) || g.startsWith('boat') || g.startsWith('hand')), 'signs seen'); L.READING.forEach(([a, b], i) => { r = G.stone(s, 'reading', i, a, b); }); assert.equal(r, 'solved'); at(s, 'reading'); assert(s.papers.includes('ilfra') && s.rub.includes('almanac')); },
    boat() { at(s, 'belfry', 'hours'); at(s, 'counting'); assert(s.rub.includes('ledger')); at(s, 'terrace', 'lever'); if (s.tide !== 'high') G.lever(s, 'up'); at(s, 'boatstair', 'tanks'); assert(!G.canGo(s, 'ledge')); for (const [i, j] of [[2, 0], [1, 2], [2, 0], [1, 2]]) r = G.pour(s, i, j); assert.equal(r, 'refilled'); at(s, 'terrace', 'lever'); G.lever(s, 'down'); at(s, 'boatstair', 'tanks'); assert.equal(s.tanks[1], 0); assert.equal(G.pour(s, 0, 1), 'drained'); r = G.pour(s, 2, 0); assert.equal(r, 'level');
      at(s, 'ledge', 'drum5'); assert.equal(G.crank(s, 'drum5'), 'no'); L.BELL.forEach((v, i) => { if (v) G.pin(s, 'drum5', i, v); }); assert.equal(G.crank(s, 'drum5'), 'solved'); at(s, 'foundry'); assert(s.flags.drift && s.papers.includes('brannoch')); },
    warden() { assert(s.rub.includes('almanac') || order.indexOf('warden') < order.indexOf('school')); at(s, 'wardendoor', 'clock'); assert(!G.canGo(s, 'study')); assert.equal(G.hands(s, ...L.CLOCK), 'solved'); at(s, 'study'); assert(s.papers.includes('marrec')); },
  };
  for (const j of order) jobs[j]();
  // the word itself is never shown anywhere
  assert(!s.glyphs.includes('water.mid') && !s.glyphs.includes('boat.mid') && !s.glyphs.includes('door.mid'));
  at(s, 'terrace', 'lever'); if (s.tide === 'low') G.lever(s, 'up'); assert(!G.canGo(s, 'threshold')); assert.equal(G.lever(s, 'mid'), 'cleared'); assert.equal(G.lever(s, 'mid'), 'slack');
  at(s, 'threshold', 'creed'); L.CREED.forEach(([a, b], i) => { r = G.stone(s, 'creed', i, a, b); }); assert.equal(r, 'solved');
  at(s, 'gateroom', 'drum8'); assert.equal(G.crank(s, 'drum8'), 'no'); assert(['songstone', 'songbronze', 'songwater'].every(k => s.rub.includes(k)) && s.papers.includes('office') && s.papers.includes('brannoch'), 'the song can be known'); s.drum8 = [...L.SONG]; assert.equal(G.crank(s, 'drum8'), 'solved'); at(s, 'ending'); assert(['strake', 'under'].includes(hint(s).key)); assert(s.papers.includes('last'));
  assert(!s.flags.gauge, 'the second island is never needed');
  // the optional way down: not needed above, and open to anyone who tries it
  if (s.tide === 'slack') { at(s, 'terrace', 'lever'); G.lever(s, 'up'); } at(s, 'belfry', 'hours'); assert(!G.canGo(s, 'undercroft')); s.hour = 5; assert.equal(G.cord(s), 'rung'); s.hour = 0; assert.equal(G.cord(s), 'solved'); at(s, 'undercroft'); assert(s.papers.includes('wall') && s.papers.includes('keeper') && s.papers.includes('office') && s.papers.includes('chart')); 
  // the other island: a pin from the sea floor, then a boat on the flood
  assert(!s.flags.pin); at(s, 'jettyend'); assert(!G.canGo(s, 'sland')); at(s, 'terrace', 'lever'); G.lever(s, 'down'); at(s, 'doorfoot'); at(s, 'seabed'); assert(s.flags.pin); at(s, 'jettyend'); assert(!G.canGo(s, 'sland'), 'no boat over mud');
  at(s, 'terrace', 'lever'); G.lever(s, 'up'); at(s, 'gaugeroom', 'gauge'); assert(!G.canGo(s, 'scrown')); assert.equal(G.strike(s), 'no'); L.NINTH.forEach((v, i) => G.mark(s, i, v)); assert.equal(G.strike(s), 'solved'); for (const n of ['scourt', 'sbeach', 'scrown', 'overlook', 'westshore', 'belltop', 'crane', 'terrace']) at(s, n);
  assert.deepEqual(Object.keys(PAPERS).filter(k => !s.papers.includes(k)), []); assert(!s.glyphs.includes('water.mid')); assert.equal(hint(s), null); return s;
}
for (const o of [['school', 'boat', 'warden'], ['boat', 'school', 'warden'], ['school', 'warden', 'boat']]) play(o);

// while pictures are still being made, the places that lack one are stepped over and the game can still be finished
{ const later = ['arch', 'crane', 'path', 'streetend', 'jettyend', 'belltop', 'overlook', 'westshore', 'seabed', 'doorfoot', 'sland']; G.setBuilt((s, id) => !later.includes(id));
  for (const [t, a, b] of [['high', 'landing', 'square'], ['high', 'square', 'stairs'], ['high', 'east', 'wardendoor'], ['low', 'street', 'school']]) for (const [x, y] of [[a, b], [b, a]]) assert(G.canGo({ ...G.fresh(), tide: t, node: x }, y), `${x} > ${y}`);
  for (const n in G.NODES) for (const p of G.spots({ ...G.fresh(), node: n, tide: 'low' })) assert(p.kind !== 'go' || !later.includes(p.to)); G.setBuilt(() => true); }

// no matter where you stand or how the tide is, the engine can always be reached again
{ const s = G.fresh(); Object.assign(s.flags, { crank: 1, fitted: 1, plug: 1, reading: 1, foundry: 1, warden: 1, mouth: 1, gate: 1, pin: 1, gauge: 1 }); s.tanks = [7, 6, 0];
  for (const t of ['high', 'low', 'slack']) { s.tide = t; s.node = 'terrace'; for (const n of reach(s)) { const q = { ...s, node: n }; assert(reach(q).has('terrace'), `stuck in ${n} at ${t}`); } } }
// the drowned street, from which the engine must stay reachable, is only open at low water, and leaving never needs a change of tide
console.log('played to the end in 3 orders, no dead ends');
