// Lacuna: puzzle rules. Pure functions, no DOM. SPOILERS below.
export const ROOTS = ['water', 'light', 'person', 'hand', 'door', 'boat'];
export const POS = ['up', 'mid', 'down'];

// Balanced ternary, smallest place first.
export function digits(n, len = 0) {
  const d = [];
  while (n !== 0) {
    let r = ((n % 3) + 3) % 3;
    if (r === 2) r = -1;
    d.push(r);
    n = (n - r) / 3;
  }
  while (d.length < len) d.push(0);
  return d;
}
export const value = d => d.reduce((s, x, i) => s + x * 3 ** i, 0);
export const wrap27 = h => ((((h + 13) % 27) + 27) % 27) - 13;

// 1. Scale and chest
export const WEIGHTS = { small: 1, medium: 3, large: 9 };
export const GOODS = {
  pebble: { w: 1, tag: true }, jar: { w: 2, tag: true }, sack: { w: 5, tag: true },
  crate: { w: 14, tag: true }, fish: { w: 7, tag: false }, anchor: { w: 22, tag: false },
};
export function tilt(left, right) {
  const W = k => WEIGHTS[k] ?? GOODS[k].w;
  const s = a => a.reduce((t, k) => t + W(k), 0);
  return Math.sign(s(right) - s(left)); // -1 left heavy, 0 level, 1 right heavy
}
export const CHEST = [...digits(7, 4), ...digits(22, 4)];

// 4. Boat stair. The tall tank is open to the sea: brim full at flood however much is drawn, empty at ebb however much
// is poured in, and at slack nothing passes. So the shaft can be filled at one tide and only let down at the other.
export const TANKS = { cap: [13, 8, 5], start: [0, 8, 5], ledge: 7 };
export const seaTank = (tide, now) => tide === 'high' ? TANKS.cap[1] : tide === 'low' ? 0 : now;
export function pour(s, i, j, tide) {
  if (tide === 'slack' && (i === 1 || j === 1)) return [...s];
  const m = Math.min(s[i], TANKS.cap[j] - s[j]);
  const n = [...s]; n[i] -= m; n[j] += m; n[1] = seaTank(tide, n[1]); return n;
}

// 3 and 8. Written answers, as [root, position]
export const READING = [['boat', 'mid'], ['door', 'mid'], ['light', 'mid']];
export const CREED = [['water', 'mid'], ['hand', 'mid'], ['person', 'mid']];

// 5. Bell weight
export const LEDGER = [
  { icon: 'boat', given: 11, taken: 3 },
  { icon: 'lamp', given: 24, taken: 18 },
  { icon: 'copper', given: 44, taken: 7, cut: true },
  { icon: 'tin', given: 19, taken: 0, cut: true },
];
export const BELL = digits(LEDGER.filter(r => r.cut).reduce((s, r) => s + r.given - r.taken, 0), 5);

// 6. Tide clock
export const flood = day => wrap27(-4 + 2 * (day - 1));
export const ebb = day => wrap27(flood(day) + 7);
export const LEFT_DAY = 11;
export const CLOCK = [flood(LEFT_DAY), ebb(LEFT_DAY)];

// 9. Gate song: a loop of 8 beats, any rotation counts
export const SONG = [1, 0, -1, 0, 1, 0, -1, 0];
export const songOk = b => SONG.some((_, r) => SONG.every((x, i) => x === b[(i + r) % 8]));

// The song was kept three times. Each copy was spoiled, but never two of them at the same beat. null = broken away.
export const COPIES = { stone: [1, 0, -1, 0, 1, null, null, null], bronze: [1, -1, -1, 1, 1, 0, -1, 0], water: [0, 0, 1, 0, -1, 0, -1, 0] };

// 10. The gauge on Strake. The float rubs the rule bright from the ebb to the flood; what the table wants is the level when
// the sea is still, halfway between. The eight lines above it climb and slow and stop. The ninth is lower.
export const GAUGE = { table: [-38, -14, 3, 12, 17, 20, 21, 21], ebb: 11, flood: 27 };
export const NINTH = digits((GAUGE.ebb + GAUGE.flood) / 2, 4);

export const same = (a, b) => a.length === b.length && a.every((x, i) => Array.isArray(x) ? same(x, b[i]) : x === b[i]);
