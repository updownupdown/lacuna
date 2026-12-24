// The framed close-ups. Pictures of each moving part are laid over a base picture, rectangle by rectangle.
import * as G from './game.js';
import * as L from './logic.js';
import * as A from './audio.js';
let RECTS;
export async function loadRects() { RECTS = await fetch('src/rects.json').then(r => r.json()); Q = '?v=' + RECTS.v; }
const pc = x => x * 100 + '%';
const el = (t, c, p) => { const e = document.createElement(t); if (c) e.className = c; p?.append(e); return e; };
const D = 'img/dev/'; let Q = '';
const arrow = up => `<svg viewBox="0 0 24 24"><path d="${up ? 'M5 15l7-7 7 7' : 'M5 9l7 7 7-7'}"/></svg>`;
export const preload = urls => Promise.all(urls.map(u => new Promise(r => { const i = new Image(); i.onload = i.onerror = r; i.src = u; })));

const TABLE = { clock: 'dial', hours: 'dial', reading: 'glyph', creed: 'glyph' };
export const hasDevice = k => !!RECTS[TABLE[k] || k];
export function openDevice(key, ctx) {
  const box = document.getElementById('dev'); box.textContent = ''; box.hidden = false;
  const st = el('div', 'stage', box), x = el('button', 'x', box); x.setAttribute('aria-label', 'Step back'); x.innerHTML = '<svg viewBox="0 0 24 24"><path d="M14.500 5.500L8 12l6.500 6.500"/></svg>';
  let shut = false; const close = () => { if (shut) return; shut = true; box.hidden = true; box.textContent = ''; clean?.(); ctx.closed(); };
  x.onclick = close; box.onclick = e => { if (e.target === box) close(); };
  const S = ctx.state, R = RECTS[TABLE[key] || key];
  const base = u => { let b = st.querySelector('img.base'); if (!b) { b = el('img', 'base'); st.prepend(b); b.alt = ''; b.draggable = false; } b.src = D + u + '.webp' + Q; return b; };
  const put = (e, r) => Object.assign(e.style, { left: pc(r[0]), top: pc(r[1]), width: pc(r[2] - r[0]), height: pc(r[3] - r[1]) });
  // show `u` (a picture of the region `all`) inside rectangle r only
  const slot = (r, all) => { const e = el('div', 'slot', st); put(e, r); const W = r[2] - r[0], H = r[3] - r[1], w = all[2] - all[0], h = all[3] - all[1];
    e.style.backgroundSize = `${w / W * 100}% ${h / H * 100}%`; e.style.backgroundPosition = `${w === W ? 0 : (r[0] - all[0]) / (w - W) * 100}% ${h === H ? 0 : (r[1] - all[1]) / (h - H) * 100}%`; return u => { e.style.backgroundImage = u ? `url(${D}${u}.webp${Q})` : 'none'; }; };
  const hit = (r, fn, label, pad = 0, drag = false) => { const b = el('button', 'hit', st); put(b, [r[0] - pad, r[1] - pad * 2, r[2] + pad, r[3] + pad * 2]); b.setAttribute('aria-label', label); b.addEventListener('pointerdown', e => { e.preventDefault(); const q = b.getBoundingClientRect(); fn((e.clientX - q.left) / q.width, (e.clientY - q.top) / q.height, b); if (drag) { try { b.setPointerCapture(e.pointerId); } catch { } b.onpointermove = m => { if (!m.buttons && m.pointerType === 'mouse') return b.onpointermove = null; const y = (m.clientY - q.top) / q.height; fn(.5, Math.max(0, Math.min(1, y)), b); }; b.onpointerup = b.onpointercancel = () => { b.onpointermove = null; }; } }); b.onkeydown = e => { const y = { Enter: .5, ' ': .5, ArrowUp: .1, ArrowDown: .9 }[e.key]; if (y) { e.preventDefault(); fn(.5, y, b); } }; return b; };
  const saved = () => ctx.save(); const later = (f, ms) => setTimeout(() => { if (!shut) f(); }, ms);
  let clean = null;

  if (key === 'scale') {
    let t = G.tilt(S); base('scale_' + t); preload(['scale_0', 'scale_-1', 'scale_1'].map(u => D + u + '.webp' + Q));
    const it = {};
    const lay = () => {
      t = G.tilt(S); base('scale_' + t); const pans = R['pans' + t];
      for (const [side, c] of [['l', pans[0]], ['r', pans[1]]]) { const p = G.pan(S, side), widths = p.map(k => (R['it_' + k][2] - R['it_' + k][0])), step = Math.min(.05, .15 / Math.max(1, p.length)); p.forEach((k, i) => pose(k, c[0] + (i - (p.length - 1) / 2) * step, c[1] + (i % 2) * .006, 1 / R.panscale, 5 + i)); void widths; }
      G.SCALE_ITEMS.forEach((k, i) => { if (!S.scale[k]) pose(k, R.home[i][0], R.home[i][1], 1, 20); });
    };
    const pose = (k, x, y, s, z) => { const r = R['it_' + k], an = R['an_' + k], e = it[k]; Object.assign(e.style, { left: pc(x + (r[0] - an[0]) * s), top: pc(y + (r[1] - an[1]) * s), width: pc((r[2] - r[0]) * s), zIndex: z }); };
    for (const k of G.SCALE_ITEMS) { const im = el('img', 'item', st); im.src = `${D}item_${k}.webp${Q}`; im.alt = k; im.draggable = false; it[k] = im; }
    lay();
    // drag anything to a pan, or tap to move it along: table, left, right, table
    let drag = null; const loc = e => { const q = st.getBoundingClientRect(); return [(e.clientX - q.left) / q.width, (e.clientY - q.top) / q.height]; };
    const at = (x, y) => { let best = null, bd = 1e9; for (const k of G.SCALE_ITEMS) { const q = it[k], w = parseFloat(q.style.width) / 100, l = parseFloat(q.style.left) / 100, tp = parseFloat(q.style.top) / 100, h = w * 2 * q.naturalHeight / Math.max(1, q.naturalWidth); const cx = l + w / 2, cy = tp + h * .68; if (x < l - .01 || x > l + w + .01 || y < tp - .03 || y > tp + h + .03) continue; const d = Math.hypot(x - cx, (y - cy) / 2); if (d < bd) { bd = d; best = k; } } return best; };
    st.addEventListener('pointerdown', e => { const [px, py] = loc(e), k = at(px, py); if (!k) return; st.setPointerCapture(e.pointerId); drag = { k, px, py, moved: false }; A.tick(700, .03, .05); });
    st.addEventListener('pointermove', e => { if (!drag) return; const [px, py] = loc(e); if (Math.hypot(px - drag.px, py - drag.py) > .015) drag.moved = true; if (drag.moved) { it[drag.k].style.transition = 'none'; pose(drag.k, px, py + .08, 1, 40); } });
    const drop = e => { if (!drag) return; const d = drag; drag = null; it[d.k].style.transition = ''; const [px, py] = loc(e); let side = S.scale[d.k] || null;
      if (d.moved) { const p = R['pans' + t]; side = py < .74 && Math.abs(px - p[0][0]) < .15 ? 'l' : py < .74 && Math.abs(px - p[1][0]) < .15 ? 'r' : null; } else side = side === null ? 'l' : side === 'l' ? 'r' : null;
      const o = t; G.weigh(S, d.k, side); lay(); A.clink(); if (t !== o) A.tick(500, .2, .08, .15); saved(); };
    st.addEventListener('pointerup', drop); st.addEventListener('pointercancel', drop);
  }
  if (key === 'chest') {
    if (S.flags.chest) base('chest_open'); else {
      base('chest_0'); preload([D + 'chest_1.webp' + Q, D + 'chest_-1.webp' + Q, D + 'chest_open.webp' + Q]);
      S.chest.forEach((v, i) => { const r = R['s' + i], set = slot(r, R.all), show = () => set(S.chest[i] ? 'chest_' + S.chest[i] : null); show();
        hit(r, (hx, hy) => { const n = hy < .36 ? 1 : hy > .64 ? -1 : 0; if (n === S.chest[i]) return; const w = G.slide(S, i, n); show(); A.tick(520, .06, .14); saved();
          if (w === 'solved') { A.open(); later(() => { st.textContent = ''; base('chest_open'); ctx.say('A crank, wrapped in oiled cloth.'); }, 900); ctx.refresh(); } }, `Slider ${i % 4 + 1}, row ${i < 4 ? 1 : 2}`, .008, true); });
    }
  }
  if (key === 'gauge') {
    base('gauge_0'); preload(['gauge_1', 'gauge_-1'].map(u => D + u + '.webp' + Q));
    S.gauge.forEach((v, i) => { const r = R['s' + i], set = slot(r, R.all), show = () => set(S.gauge[i] ? 'gauge_' + S.gauge[i] : null); show(); hit(r, (hx, hy) => { const n = hy < .36 ? 1 : hy > .64 ? -1 : 0; if (n === S.gauge[i]) return; if (G.mark(S, i, n) === 'open') return; show(); A.tick(520, .06, .14); saved(); }, `Slider ${i + 1}`, .008, true); });
    const b = el('button', 'act', st); b.textContent = 'Set the mark'; Object.assign(b.style, { left: '34%', bottom: '4%', transform: 'translateX(-50%)' }); if (S.flags.gauge) b.hidden = true; let busy = false;
    b.onclick = () => { if (busy) return; busy = true; A.knock(0); A.bell(false, .15, .35); later(() => { busy = false; const w = G.strike(S); saved(); if (w === 'solved') { b.hidden = true; A.open(); ctx.refresh(); ctx.say('Something in the wall takes the mark, and keeps it. The bars swing back from the ladder.', 5200); later(close, 2600); } else ctx.say('The plate takes the mark, waits, and lets it go again.'); }, 700); };
  }
  if (key === 'lever') {
    const pic = () => !S.flags.fitted ? 'none' : (S.tide === 'high' ? 'up' : S.tide === 'low' ? 'down' : 'mid') + (S.flags.plug ? '_c' : ''); base('lever_' + pic()); preload(['up', 'down', 'stuck', 'stuck_low', 'up_c', 'down_c', 'mid_c'].map(u => D + 'lever_' + u + '.webp' + Q));
    let busy = false; const work = pos => { if (busy) return; const w = G.lever(S, pos);
      if (w === 'nocrank') return ctx.say('There is a square socket where a crank should go.');
      if (w === 'fitted') { base('lever_' + pic()); A.clink(); A.knock(.1); saved(); return ctx.say('The crank fits.'); }
      if (w === 'plugged') { busy = true; base(S.tide === 'low' ? 'lever_stuck_low' : 'lever_stuck'); A.grind(.7, .3, 260); later(() => { base('lever_' + pic()); busy = false; }, 800); return ctx.say('The middle notch has been filled with lead.'); }
      if (w === 'cleared') { busy = true;[0, .55, 1.1].forEach(q => { A.knock(q); A.tick(2300, .2, .25, q); }); later(() => { base('lever_' + pic()); busy = false; ctx.say('Three blows, and the lead drops out.'); }, 1500); return saved(); }
      if (w === 'same') return;
      busy = true; base('lever_' + pic()); A.grind(1.2, .32, 150); A.bell(w !== 'low', 1.0, .5); if (w === 'slack') { /* nothing is struck */ } saved(); later(close, 1300); setTimeout(() => ctx.tide(w), 700);
    };
    hit([.44, 0, .72, .37], () => work('up'), 'Upper notch'); hit([.44, .37, .72, .63], () => work('mid'), 'Middle notch'); hit([.44, .63, .72, 1], () => work('down'), 'Lower notch');
    if (!S.flags.fitted) hit([.2, .2, .6, .8], () => work('up'), 'Socket');
  }
  if (key === 'reading' || key === 'creed') {
    base('glyph_empty'); const flag = key === 'reading' ? 'reading' : 'mouth'; const order = L.ROOTS;
    if (!S.flags[flag]) preload(order.flatMap(r => L.POS.map(p => `${D}glyph_${r}_${p}.webp${Q}`)));
    for (let i = 0; i < 3; i++) {
      const r = R['s' + i], set = slot(r, R.all), show = () => { const v = S[key][i]; set(v ? `glyph_${v[0]}_${v[1]}` : null); }; show(); if (S.flags[flag]) continue;
      const turn = (root, pos) => { const w = G.stone(S, key, i, root, pos); show(); A.grind(.35, .16, 300); saved(); if (w === 'solved') { A.open(); ctx.refresh(); later(() => ctx.say(key === 'reading' ? 'The door beside it swings back.' : 'Deep in the wall, something lets go.'), 500); later(close, 2200); } };
      const cur = () => S[key][i] || [order[(i * 2 + 5) % 6], 'up']; const cx = (r[0] + r[2]) / 2;
      hit(r, () => { const v = S[key][i]; if (!v) return turn(...cur()); turn(order[(order.indexOf(v[0]) + 1) % 6], v[1]); }, `Stone ${i + 1}: next sign`);
      for (const up of [true, false]) { const b = el('button', 'nudge', st); b.innerHTML = arrow(up); b.style.left = pc(cx); b.style.top = pc(up ? r[1] - .085 : r[3] + .085); b.setAttribute('aria-label', `Stone ${i + 1}: ${up ? 'raise' : 'lower'}`); b.onclick = () => { const v = cur(), k = ['down', 'mid', 'up'], j = Math.max(0, Math.min(2, k.indexOf(v[1]) + (up ? 1 : -1))); if (k[j] !== v[1] || !S[key][i]) turn(v[0], S[key][i] ? k[j] : v[1]); }; }
    }
  }
  if (key === 'drum5' || key === 'drum8') {
    const n = key === 'drum5' ? 5 : 8; base(key + '_0'); preload([`${D}${key}_1.webp${Q}`, `${D}${key}_-1.webp${Q}`]); const cells = [];
    for (let i = 0; i < n; i++) { const r = R['s' + i], set = slot(r, R.all), show = () => set(S[key][i] ? `${key}_${S[key][i]}` : null); show(); const c = hit(r, (hx, hy) => { if (busy) return; G.pin(S, key, i, hy < .5 ? 1 : -1); show(); A.tick(1500, .04, .12); saved(); }, `Beat ${i + 1}`); cells.push(c); }
    let busy = false; const b = el('button', 'act', st); b.textContent = 'Turn the crank'; Object.assign(b.style, { left: '50%', bottom: '3%', transform: 'translateX(-50%)' });
    b.onclick = () => { if (busy) return; busy = true; const ds = [...S[key]], ms = A.song(ds, .62, i => { if (shut) return; cells.forEach((c, j) => c.classList.toggle('sel', j === i)); });
      later(() => { cells.forEach(c => c.classList.remove('sel')); busy = false; const w = G.crank(S, key); saved();
        if (w === 'solved') { A.open(); if (key === 'drum8') { close(); ctx.finale(); } else { ctx.refresh(); ctx.say('The bronze door gives a long, low answer, and opens.'); later(close, 2300); } }
        else if (w === 'no') { if (key === 'drum8') { A.grind(1.1, .4, 90); ctx.say('The gate strains, shudders, and holds.'); } else { A.knock(.1); ctx.say('The door hears it out, and does not answer.'); } } }, ms + 250); };
  }
  if (key === 'hours' || key === 'clock') {
    base('dial_base'); const [cx, cy] = R.c, names = key === 'clock' ? [['hand_down', 1], ['hand_up', 0]] : [['hand_one', 0]], hs = [];
    const get = i => key === 'clock' ? S.clock[i] : S.hour;
    for (const [nm, i] of names) { const r = R[nm], im = el('img', 'hand', st); im.src = `${D}${nm}.webp${Q}`; im.alt = ''; im.draggable = false; put(im, r); im.style.transformOrigin = `${(cx - r[0]) / (r[2] - r[0]) * 100}% ${(cy - r[1]) / (r[3] - r[1]) * 100}%`; hs[i] = im; }
    const show = (i, a = get(i) * 360 / 27) => { hs[i].style.transform = `rotate(${a}deg)`; }; hs.forEach((_, i) => show(i));
    let g = null; const ang = e => { const q = st.getBoundingClientRect(); return Math.atan2((e.clientX - q.left) / q.width - cx, cy / 2 - (e.clientY - q.top) / q.height / 2) * 180 / Math.PI; }; const gap = (a, b) => Math.abs(((a - b) % 360 + 540) % 360 - 180);
    st.addEventListener('pointerdown', e => { if (e.target.closest('button')) return; const a = ang(e); if (key === 'clock' && S.flags.warden) return; g = { i: hs.length > 1 && gap(a, get(1) * 360 / 27) < gap(a, get(0) * 360 / 27) ? 1 : 0, h: null }; st.setPointerCapture(e.pointerId); move(e); });
    const move = e => { if (!g) return; const a = ang(e), h = Math.max(-13, Math.min(13, Math.round(a / 360 * 27))); if (h !== g.h) { if (g.h !== null) A.tick(1100, .03, .08); g.h = h; } show(g.i, h * 360 / 27); };
    st.addEventListener('pointermove', move);
    const up = () => { if (!g) return; const { i, h } = g; g = null; if (key === 'hours') { S.hour = h; saved(); return; } const c = [...S.clock]; c[i] = h; const w = G.hands(S, ...c); saved(); if (w === 'solved') { A.open(); ctx.refresh(); ctx.say('Bolts slide back inside the door.'); later(close, 2000); } };
    st.addEventListener('pointerup', up); st.addEventListener('pointercancel', up);
    if (key === 'hours') { let busy = false; const b = el('button', 'act', st); b.textContent = 'Pull the cord'; Object.assign(b.style, { right: '3%', bottom: '5%' }); b.onclick = () => { if (busy) return; busy = true; const ms = A.song(L.digits(S.hour, 3), .8); setTimeout(() => busy = false, ms + 300); if (G.cord(S) === 'solved') { saved(); later(() => { A.open(); ctx.refresh(); ctx.say('Nothing rings. Then something under the floor answers.'); }, ms + 900); later(close, ms + 3600); } }; }
  }
  if (key === 'tanks') {
    base('tanks_0'); preload([...Array(14)].map((_, i) => `${D}tanks_${i}.webp${Q}`)); const n = ['A', 'B', 'C'], full = [0, 0, 1, 1], sets = n.map(k => slot(R[k], full)), show = () => sets.forEach((f, i) => f(`tanks_${S.tanks[i]}`)); show();
    let from = null; const told = {}, hs = n.map((k, i) => hit(R[k], () => { A.tick(600, .04, .1); if (from === null) { if (!S.tanks[i]) return ctx.say('It is empty.'); from = i; hs[i].classList.add('sel'); return; }
      hs[from].classList.remove('sel'); const f = from; from = null; if (f === i) return; const was = [...S.tanks], w = G.pour(S, f, i); if (w === 'none') return ctx.say('It will not take any more.'); if (w === 'still') return ctx.say('The water in the tall tank does not stir.'); A.pourS();
      // the sea answers in plain sight: the tall tank's gauge falls and fills again, or fills and falls away
      const sea = w === 'refilled' ? 8 - (S.tanks[i] - was[i]) : w === 'drained' ? was[f] - S.tanks[f] : null; later(() => { show(); if (sea != null) { sets[1](`tanks_${sea}`); later(() => { A.pourS(); show(); }, 1000); } }, 350); ctx.refresh(); saved(); if (w === 'refilled' && !told.r) { told.r = 1; later(() => ctx.say('The tall tank is brim full again before the pipe stops knocking.'), 1700); } if (w === 'drained' && !told.d) { told.d = 1; later(() => ctx.say('It goes in, and it is gone. The tall tank stands empty.'), 1700); } if (w === 'level') later(() => ctx.say('The boat comes level with the doorway.'), 900); }, ['The shaft', 'The tall tank', 'The short tank'][i]));
    const p = el('div', 'act', st); p.textContent = 'Tap where the water leaves, then where it goes'; Object.assign(p.style, { left: '50%', bottom: '2.5%', transform: 'translateX(-50%)', pointerEvents: 'none', fontSize: '.95rem', whiteSpace: 'nowrap', transition: 'opacity .6s' }); setTimeout(() => p.style.opacity = 0, 4500);
  }
  return close;
}
