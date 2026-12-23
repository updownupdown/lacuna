// Charcoal rubbings: the inscriptions of the island, drawn on paper.
let R, D;
export async function loadDrawings() { [R, D] = await Promise.all([fetch('src/glyphs.json').then(r => r.json()).then(j => j.roots), fetch('src/inscriptions.json').then(r => r.json())]); }
export const inscription = k => D.items[k];
const rnd = s => () => ((s = Math.imul(s ^ (s >>> 15), 2246822519) + 0x6D2B79F5 | 0) >>> 0) / 4294967296;
function pen(c, k, h) {
  const X = x => x * k, Y = y => (h - y) * k;
  const line = (a, b, t) => { c.lineWidth = t * 2 * k; c.beginPath(); c.moveTo(X(a[0]), Y(a[1])); c.lineTo(X(b[0]), Y(b[1])); c.stroke(); };
  const arc = (x, y, r, a0, a1, t) => { c.lineWidth = t * 2 * k; c.beginPath(); for (let i = 0; i <= 28; i++) { const a = (a0 + (a1 - a0) * i / 28) * Math.PI / 180; c[i ? 'lineTo' : 'moveTo'](X(x + r * Math.cos(a)), Y(y + r * Math.sin(a))); } c.stroke(); };
  const glyph = (root, pos, x, y, s = 1, t = .075, bar = true) => {
    if (bar) line([x - s, y], [x + s, y], t * .8);
    for (const g of pos === 'up' ? [1] : pos === 'down' ? [-1] : [1, -1]) for (const q of R[root]) q[0] === 'line' ? line([x + q[1] * s, y + g * q[2] * s], [x + q[3] * s, y + g * q[4] * s], t) : arc(x + q[1] * s, y + g * q[2] * s, q[3] * s, g * q[4], g * q[5], t);
  };
  return { X, Y, line, arc, glyph };
}
function hollow(c, p, x, y, r, seed) { const q = rnd(seed * 977 + 13), n = 30; c.save(); c.beginPath(); for (let i = 0; i < n; i++) { const a = i / n * 2 * Math.PI, d = r * (.95 + q() * .13); c[i ? 'lineTo' : 'moveTo'](p.X(x + d * Math.cos(a)), p.Y(y + d * Math.sin(a))); } c.closePath(); c.globalCompositeOperation = 'destination-out'; c.fill(); c.globalCompositeOperation = 'source-over'; c.lineWidth = Math.max(1, .035 * p.X(1)); c.setLineDash([5, 4]); c.stroke(); c.restore(); }
// a full rubbing: dark charcoal field, carved lines left pale, hollows left as torn blanks
export function rubbing(key, cssW, cssH) {
  const I = D.items[key], dpr = Math.min(2, devicePixelRatio || 1), k = Math.min(cssW / I.w, cssH / I.h) * dpr, cv = document.createElement('canvas'); cv.width = Math.round(I.w * k); cv.height = Math.round(I.h * k); cv.style.width = cv.width / dpr + 'px'; cv.style.aspectRatio = cv.width + '/' + cv.height;
  const c = cv.getContext('2d'), q = rnd(key.length * 7919 + 5); c.lineCap = c.lineJoin = 'round';
  // charcoal field
  const f = document.createElement('canvas'); f.width = cv.width; f.height = cv.height; const g = f.getContext('2d'); g.fillStyle = 'rgba(38,34,32,.66)'; g.fillRect(k * .12, k * .12, f.width - k * .24, f.height - k * .24);
  g.lineCap = 'round'; for (let i = 0; i < 520; i++) { const x = q() * f.width, y = q() * f.height, l = (30 + q() * 90) * dpr; g.strokeStyle = q() < .5 ? `rgba(25,22,21,${.05 + q() * .13})` : `rgba(214,199,163,${.03 + q() * .09})`; g.lineWidth = (1 + q() * 5) * dpr; g.beginPath(); g.moveTo(x, y); g.lineTo(x + l * .86, y - l * .5); g.stroke(); }
  g.globalCompositeOperation = 'destination-out'; for (let i = 0; i < f.width * f.height / 60; i++) { g.fillStyle = `rgba(0,0,0,${q() * .4})`; g.fillRect(q() * f.width, q() * f.height, 1.3 * dpr, 1.3 * dpr); }
  const p = pen(g, k, I.h); g.strokeStyle = 'rgba(0,0,0,.94)'; g.fillStyle = '#000'; g.lineCap = g.lineJoin = 'round'; items(I, p, (x, y, r, s) => { hollow(g, p, x, y, r, s); });
  c.drawImage(f, 0, 0);
  // the blanks: faint broken edge
  const pp = pen(c, k, I.h); c.strokeStyle = 'rgba(70,52,36,.5)'; hollows(I, (x, y, r, s) => { const z = rnd(s * 977 + 13); c.lineWidth = Math.max(1, .03 * k); c.beginPath(); for (let i = 0; i < 30; i++) { const a = i / 30 * 2 * Math.PI, d = r * (.95 + z() * .13); c[i ? 'lineTo' : 'moveTo'](pp.X(x + d * Math.cos(a)), pp.Y(y + d * Math.sin(a))); } c.closePath(); c.stroke(); });
  return cv;
}
function hollows(I, h) { let s = 1; for (const it of I.items) { const t = it[0]; if (t === 'h') h(it[1], it[2], it[3], s++); else if (t === 'n') { const [, ds, x, y, k] = it, pt = 1.5 * k, x0 = x - (ds.length - 1) * pt / 2; ds.forEach((d, i) => { if (!d) h(x0 + i * pt, y, .5 * k, s++); }); } else if (t === 'b') for (let i = 0; i < 9; i++) h(it[1] + (i / 8 - .5) * it[3], it[2] + ((i * 7) % 3 - 1) * .12, it[4] * .55, s++); } }
function items(I, p, hol) {
  for (const it of I.items) { const t = it[0];
    if (t === 'g') p.glyph(it[1], it[2], it[3], it[4], it[5]);
    else if (t === 'n') { const [, ds, x, y, k] = it, pt = 1.5 * k, x0 = x - (ds.length - 1) * pt / 2; p.line([x0 - .7 * pt, y], [x0 + (ds.length - .3) * pt, y], .05); ds.forEach((d, i) => { if (d) p.arc(x0 + i * pt, y, .6 * k, 0, 180 * d, .065); }); }
    else if (t === 'l') p.line([it[1], it[2]], [it[3], it[4]], .05); else if (t === 'c') p.arc(it[1], it[2], it[3], 0, 360, .055); else if (t === 'a') p.arc(it[1], it[2], it[3], it[4], it[5], .055);
    else if (t === 'p') for (const q of D.pics[it[1]]) { const [x, y, k] = it.slice(2); q[0] === 'line' ? p.line([x + q[1] * k, y + q[2] * k], [x + q[3] * k, y + q[4] * k], .05) : p.arc(x + q[1] * k, y + q[2] * k, q[3] * k, q[4], q[5], .05); }
  }
  hollows(I, hol);
}
export function symbol(root, pos, px = 54) { const dpr = Math.min(2, devicePixelRatio || 1), c = document.createElement('canvas'); c.width = c.height = px * dpr; const x = c.getContext('2d'); x.strokeStyle = '#2c2119'; x.lineCap = x.lineJoin = 'round'; pen(x, px * dpr / 2.4, 2.4).glyph(root, pos, 1.2, 1.2, 1, .06); return c; }
