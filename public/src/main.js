import { Viewer } from './viewer.js';
import * as G from './game.js';
import * as A from './audio.js';
import { loadDrawings, inscription, rubbing, symbol } from './draw.js';
import { loadRects, openDevice, hasDevice } from './devices.js';
import { PAPERS } from './papers.js';
import { hint } from './hints.js';
const $ = q => document.querySelector(q), SAVE = 'lacuna.v1', SET = 'lacuna.settings';
const el = (t, c, p, txt) => { const e = document.createElement(t); if (c) e.className = c; if (txt != null) e.textContent = txt; p?.append(e); return e; };
let S, V, meta, playing = false, busy = false, device = null, sheet = null;
const settings = { volume: .8, tilt: false, ways: true, ...load(SET) };
function load(k) { try { return JSON.parse(localStorage.getItem(k)) || null; } catch { return null; } }
function save() { if (V && S) V.hourGoal = hour(); try { localStorage.setItem(SAVE, JSON.stringify(S)); } catch { /* private window: play on without saving */ } }
const keep = () => { try { localStorage.setItem(SET, JSON.stringify(settings)); } catch { /* same */ } };

const SUN = { day: [-.72, -.51, .47], dusk: [-.93, .37, .04] };
const PETALS = { square: 34, terrace: 14, east: 12, stairs: 10, wardendoor: 26, landing: 7, overlook: 18, path: 8, westshore: 16, crane: 8, arch: 5, belltop: 6, scourt: 26, scamp: 8, spath: 8, shead: 12 };
const LVL = { high: 4, low: -5.5, slack: 0 }, WIND = { high: 1, low: .5, slack: .05 };
function spec(id = S.node) {
  const n = G.NODES[id], src = G.picture(S, id), dusk = S.tide === 'slack' || n.dusk, ps = (n.patch?.(S) || []).filter(p => meta.patches[p]);
  return { key: src + '|' + ps.join(), src: 'img/pano/' + src, eye: n.eye, water: !!n.out, light: dusk ? .45 : 1, sun: dusk ? SUN.dusk : SUN.day, petals: PETALS[id] || 0, patches: ps.map(p => ({ src: `img/pano/${p}.webp`, x: meta.patches[p][0], y: meta.patches[p][1] })) };
}
// the day moves on as the island opens: full sun at the jetty, low gold light by the time the Warden's door gives way
const hour = () => { const f = S.flags; return (f.crank ? .12 : 0) + (f.reading ? .22 : 0) + (f.foundry ? .22 : 0) + (f.warden ? .30 : 0) + (f.plug ? .14 : 0); };
const yawTo = (from, to) => Math.atan2(to[0] - from[0], to[1] - from[1]);
const AMB = { undercroft: 'deep', counting: 'room', belfry: 'room', boatstair: 'cave', ledge: 'cave', foundry: 'fire', school: 'wet', reading: 'room', study: 'fire', gateroom: 'cave', gaugeroom: 'cave', threshold: 'still', ending: 'still' };
const TREES = ['square', 'wardendoor', 'overlook', 'scourt', 'westshore']; const ambience = () => { A.place(AMB[S.node] || (S.tide === 'high' && TREES.includes(S.node) ? 'tree' : { high: 'out', low: 'low', slack: 'still' }[S.tide])); A.recite(!!S.flags.done && ['ending', 'gateroom', 'threshold', 'undercroft', 'belfry'].includes(S.node)); };

let sayT; function say(t, ms = 3600) { const p = $('#say'); p.textContent = t; p.classList.add('on'); clearTimeout(sayT); sayT = setTimeout(() => p.classList.remove('on'), Math.max(ms, 1400 + t.length * 55)); }

const built = id => (G.picture(S, id) + '.webp') in meta.v;
async function travel(spot) {
  if (busy) return; if (!built(spot.to)) return say('The way on is still being built.'); busy = true; ahead++; const from = S.node, to = spot.to, a = G.NODES[from], b = G.NODES[to]; marks(false); clearMarks();
  G.go(S, to); if (spot.boat) A.row(); else if (spot.door) { A.knock(); A.steps(3); } else A.steps(4, !!b.low || to === 'school');
  // arrive facing the way you were walking
  const turn = !b.out || !a.out; const back = b.spots.find(p => p.kind === 'go' && p.to === from);
  let yaw = turn && back ? yawTo(b.eye, back.at) + Math.PI : yawTo(a.eye, b.eye); if (!a.out && b.out && back) yaw = yawTo(b.eye, back.at) + Math.PI;
  if (b.face != null) yaw = b.face;   // a place climbed to for its view opens on that view
  try {
    if (spot.door || spot.boat || turn) { $('#fade').classList.add('on'); await Promise.all([waiting(V.load(spec())), wait(spot.boat ? 1700 : 650)]); await V.show(spec(), { ms: 10, yaw, pitch: 0 }); $('#fade').classList.remove('on'); }
    else { const y0 = V.yaw; let d = (yaw - y0) % (2 * Math.PI); if (d > Math.PI) d -= 2 * Math.PI; if (d < -Math.PI) d += 2 * Math.PI; if (Math.abs(d) < 1.2) V.yaw = y0; else yaw = y0; await waiting(V.load(spec())); await V.show(spec(), { ms: 950, push: .5 }); }
    save(); ambience(); near(); if (to === 'ending' && !S.flags.ended) { S.flags.ended = true; save(); setTimeout(() => say('The sea is quite still.'), 1500); }
  } catch (e) { G.NODES[from] && (S.node = from); $('#fade').classList.remove('on'); say('That place has not loaded. Check your connection and try again.'); console.error(e); }
  busy = false; layMarks(); setTimeout(() => marks(true), 250); setTimeout(() => marks(false), 2400);
}
const wait = ms => new Promise(r => setTimeout(r, ms));
// fetch the neighbouring places one at a time, so that the one you walk to never waits behind the others
let ahead = 0; async function near() { const me = ++ahead; for (const p of G.spots(S)) if (p.kind === 'go' && built(p.to)) { if (me !== ahead) return; await V.load(spec(p.to)).catch(() => {}); } }
// a quiet sign that the way is still coming into view
function waiting(job) { const t = setTimeout(() => $('#wait').hidden = false, 450); return job.finally(() => { clearTimeout(t); $('#wait').hidden = true; }); }
async function refresh() { try { await V.show(spec(), { ms: 700 }); } catch (e) { console.error(e); } clearMarks(); layMarks(); near(); }

async function tide(t) {
  busy = true; V.tideGoal = LVL[t]; V.windGoal = WIND[t]; A.rush(t === 'slack' ? 6 : 9, t !== 'low'); ambience(); clearMarks();
  try { const n = spec(); if (n.key !== V.a.key) V.show(n, { ms: 6500 }).catch(() => {}); } catch { /* keep the old light */ }
  await wait(t === 'slack' ? 6800 : 5200); busy = false; layMarks(); near();
  if (t === 'low' && !S.flags.sawlow) { S.flags.sawlow = true; say('The sea has left. There is a street down there.'); } if (t === 'slack' && !S.flags.sawslack) { S.flags.sawslack = true; say('Nothing moves. Neither in nor out.'); } save();
}
async function finale() { busy = true; await wait(600); A.rush(7, true); await V.show(spec(), { ms: 4200 }).catch(() => {}); save(); busy = false; clearMarks(); layMarks(); marks(true); say('The gate stands open.'); setTimeout(() => marks(false), 3500); }

// ---- things you can touch
let mk = [];
function clearMarks() { $('#marks').textContent = ''; mk = []; for (const e of [L_, R_]) e.classList.remove('on'); }
// two small arrows at the edges of the picture: a way on lies further round that side
const L_ = $('#way-l'), R_ = $('#way-r'); for (const e of [L_, R_]) e.onclick = () => { if (e.goal == null || busy || device || sheet) return; A.wake(); V.turn(e.goal); };
const DEV = { scale: 'The balance', chest: 'The chest', lever: 'The tide engine', hours: 'The hour dial', clock: 'The clock', tanks: 'The tanks', reading: 'Three rings', creed: 'Three rings', drum5: 'The small drum', drum8: 'The great drum', gauge: 'The bronze rule' };
const label = p => p.kind === 'go' ? 'Go to ' + G.NODES[p.to].name.replace(/^[TBI]/, c => c.toLowerCase()) : p.kind === 'rub' ? 'Take a rubbing' : p.kind === 'dev' ? DEV[p.key] : p.kind === 'read' ? 'Read ' + PAPERS[p.key].title.replace(/^A /, 'a ').replace(/^The/, 'the') : p.kind === 'take' ? { drift: 'Take the tool', pin: 'Take a pin', watered: 'Water the tree' }[p.key] : 'Look closer';
function layMarks() { clearMarks(); for (const p of G.spots(S)) { const e = el('button', 'mk' + (p.kind === 'go' ? p.door ? ' go door' : ' go' : '')); el('i', '', e); e.setAttribute('aria-label', label(p)); e.onclick = () => { if (!busy && !device && !sheet) { A.wake(); act(p); } }; e.onfocus = () => { if (e.matches(':focus-visible')) { V.yaw = yawTo(V.a.eye, p.at); V.vy = 0; marks(true); } }; $('#marks').append(e); mk.push({ e, p }); } }
let markT; function marks(on) { clearTimeout(markT); for (const m of mk) m.e.classList.toggle('on', on); if (on) markT = setTimeout(() => marks(false), 2600); }
function frame() {
  const W = innerWidth, half = V.halfWidth(); let near_ = null, nd = .30, hand_ = null, hd = .16, l = null, r = null, ld = 9, rd = 9;
  for (const m of mk) {
    const { e, p } = m, q = V.project(p.at, V.a.eye), go = p.kind === 'go'; let d = 0;
    if (go) { d = (yawTo(V.a.eye, p.at) - V.yaw) % (2 * Math.PI); if (d > Math.PI) d -= 2 * Math.PI; if (d < -Math.PI) d += 2 * Math.PI; }
    const seen = q && q.x > 24 && q.x < W - 24;
    if (go && settings.ways) { if (seen) { const c = Math.hypot((q.x / W - .5), (q.y / innerHeight - .5) * .5); if (c < nd) { nd = c; near_ = m; } } else if (d < 0 && -d < ld) { ld = -d; l = p; } else if (d >= 0 && d < rd) { rd = d; r = p; } }
    // whatever can be used shows itself faintly once you look straight at it
    if (!go && p.kind !== 'say' && seen && settings.ways) { const c = Math.hypot(q.x / W - .5, (q.y / innerHeight - .5) * .5); if (c < hd) { hd = c; hand_ = m; } }
    if (!q) { e.style.transform = 'translate(-999px,-999px)'; continue; } e.style.transform = `translate(${q.x.toFixed(1)}px,${q.y.toFixed(1)}px)`;
    if (go) { const k = Math.min(1.35, Math.max(.62, 7 / Math.hypot(p.at[0] - V.a.eye[0], p.at[1] - V.a.eye[1]))); e.style.setProperty('--k', k.toFixed(2)); }
  }
  for (const m of mk) { m.e.classList.toggle('near', m === near_); m.e.classList.toggle('touch', m === hand_); }
  for (const [e, p] of [[L_, l], [R_, r]]) { const on = !!p && !busy && playing && settings.ways; e.classList.toggle('on', on); e.tabIndex = on ? 0 : -1; if (on && e.at !== p) { e.at = p; e.goal = yawTo(V.a.eye, p.at); e.setAttribute('aria-label', 'Turn towards ' + label(p).slice(6)); } }
}
function tap(x, y) {
  A.wake(); if (busy || device || sheet || !playing) return; let best = null, bs = 1e9;
  for (const p of G.spots(S)) { const q = V.project(p.at, V.a.eye); if (!q) continue; const r = Math.max(p.kind === 'go' ? 44 : 30, p.r * q.k), d = Math.hypot(q.x - x, q.y - y); if (d < r && d / Math.sqrt(r) + (p.kind === 'say' ? 3 : 0) < bs) { bs = d / Math.sqrt(r) + (p.kind === 'say' ? 3 : 0); best = p; } }
  if (!best) { let bd = .22; const a = V.ray(x, y); if (a.pitch < .04) for (const p of G.spots(S)) if (p.kind === 'go') { let d = Math.abs(yawTo(V.a.eye, p.at) - a.yaw) % (2 * Math.PI); if (d > Math.PI) d = 2 * Math.PI - d; if (d < bd) { bd = d; best = p; } } }
  if (!best) { marks(true); return; } act(best);
}
function act(p) {
  if (p.kind === 'go') return travel(p);
  if (p.kind === 'say') return say(typeof p.text === 'function' ? p.text(S) : p.text);
  if (p.kind === 'rub') { const first = !S.rub.includes(p.key); G.rub(S, p.key, inscription(p.key)); save(); A.charcoal(); showRubbing(p.key); if (first) $('#b-book').classList.add('new'); return; }
  if (p.kind === 'read') { G.read(S, p.key); save(); A.page(); return showPaper(p.key, 0, p.key === 'last' && !S.flags.done ? close_ : undefined); }
  if (p.kind === 'take') { G.take(S, p.key); save(); A.clink(); say(p.say || 'A founder’s drift and hammer. Small, heavy, made for one job.', 4600); return refresh(); }
  if (p.kind === 'dev') { if (!hasDevice(p.key)) return say('This is still being built.'); V.paused = true; document.body.classList.add('work'); if (p.key === 'scale' && !S.rub.includes('tags')) { G.rub(S, 'tags', inscription('tags')); save(); $('#b-book').classList.add('new'); } device = openDevice(p.key, { state: S, save, say, refresh, tide, finale, closed() { device = null; V.paused = false; document.body.classList.remove('work'); } }); }
}

// the last page folded: the bells begin, and the light goes
async function close_() {
  S.flags.done = true; save(); busy = true; ambience(); await wait(2600); say('The bells have started. Nobody is ringing them.', 5200); await wait(7600);
  const e = $('#end'); e.hidden = false; await wait(60); e.classList.add('on'); const b = e.querySelector('button'); b.onclick = () => { e.classList.remove('on'); setTimeout(() => e.hidden = true, 1600); busy = false; layMarks(); marks(true); }; b.focus?.({ preventScroll: true });
}

// ---- paper
function openSheet(node) { closeSheet(); const s = $('#sheet'); s.textContent = ''; s.append(node); const x = el('button', 'x', s); x.setAttribute('aria-label', 'Put away'); x.innerHTML = '<svg viewBox="0 0 24 24"><path d="M14.500 5.500L8 12l6.500 6.500"/></svg>'; x.onclick = closeSheet; s.onclick = e => { if (e.target === s) closeSheet(); }; s.hidden = false; sheet = node; }
let onclose = null; function closeSheet() { if (!sheet) return; sheet = null; $('#sheet').hidden = true; $('#sheet').textContent = ''; const f = onclose; onclose = null; f?.(); }
function showRubbing(key) { const w = innerWidth - (innerWidth > innerHeight ? 150 : 44), h = innerHeight - (innerWidth > innerHeight ? 44 : 170), d = el('div', 'paper rub'); d.append(rubbing(key, Math.min(w, 860), h - 54)); const b = el('button', 'keep', d), t = () => b.textContent = held(key) ? 'Put this one back' : 'Keep this one to hand'; t(); b.onclick = () => { A.page(); hold(key); t(); }; openSheet(d); }
// up to three rubbings can be kept to hand, to lay side by side or to look at while working something
const held = k => (S.pins ||= []).includes(k); function hold(k) { S.pins = held(k) ? S.pins.filter(x => x !== k) : [...S.pins, k].slice(-3); save(); hands(); }
function hands() { const n = S?.pins?.length || 0, b = $('#b-hand'); b.hidden = !n; b.dataset.n = n; }
function lay() { const n = S.pins.length, land = innerWidth > innerHeight, w = Math.min(860, innerWidth - (land ? 150 : 44)), h = (innerHeight - 50) / n - 14, d = el('div', 'paper lay'); for (const k of S.pins) { const q = el('button', '', d); q.append(rubbing(k, w, h)); q.setAttribute('aria-label', 'Rubbing to hand'); q.onclick = () => { showRubbing(k); }; } openSheet(d); }
function showPaper(key, i = 0, done) { const P = PAPERS[key], d = el('article', 'paper letter ' + (P.hand || '')); edge(d); const p = el('p', '', d); P.pages[i].split('{}').forEach((t, j) => { if (j) { const h = el('span', 'hole', p); h.setAttribute('role', 'img'); h.setAttribute('aria-label', 'a hole cut in the paper'); } p.append(t); });
  const n = el('div', 'pg', d), b = el('button', '', n, 'Back'); el('span', '', n, `${i + 1} of ${P.pages.length}`); const f = el('button', '', n, i < P.pages.length - 1 ? 'Next' : 'Fold'); b.disabled = !i; b.onclick = () => { A.page(); onclose = null; showPaper(key, i - 1, done); }; f.onclick = () => { A.page(); if (i < P.pages.length - 1) { onclose = null; showPaper(key, i + 1, done); } else closeSheet(); }; openSheet(d); onclose = done || null; d.scrollTop = 0; }
// torn, uneven edges, never the same twice
function edge(d) { const a = [], j = () => (Math.random() ** 2 * .9).toFixed(2), n = 22; for (let i = 0; i <= n; i++) a.push(`${(100 * i / n).toFixed(1)}% ${j()}%`); for (let i = 1; i <= n; i++) a.push(`${100 - j()}% ${(100 * i / n).toFixed(1)}%`); for (let i = 1; i <= n; i++) a.push(`${(100 - 100 * i / n).toFixed(1)}% ${100 - j()}%`); for (let i = 1; i < n; i++) a.push(`${j()}% ${(100 - 100 * i / n).toFixed(1)}%`); d.style.clipPath = `polygon(${a.join()})`; }
let tab = 'rub';
function book() {
  $('#b-book').classList.remove('new'); const d = el('section', 'paper book'), t = el('div', 'tabs', d), b = el('div', 'body', d); t.setAttribute('role', 'tablist');
  for (const [k, n] of [['rub', 'Rubbings'], ['sym', 'Signs'], ['pap', 'Papers'], ['memo', 'Notes']]) { const q = el('button', '', t, n); q.setAttribute('role', 'tab'); q.setAttribute('aria-selected', k === tab); q.onclick = () => { tab = k; A.page(); book(); }; }
  if (tab === 'rub') { if (!S.rub.length) el('p', 'empty', b, 'Tap a carving to take a rubbing of it. It will be kept here.'); const g = el('div', 'grid', b); for (const k of S.rub) { const q = el('button', held(k) ? 'held' : '', g); q.append(rubbing(k, 150, 108)); q.setAttribute('aria-label', 'Rubbing'); q.onclick = () => { showRubbing(k); onclose = () => book(); }; } }
  if (tab === 'sym') { if (!S.glyphs.length) el('p', 'empty', b, 'Signs you have met are listed here, with room to write what you think they mean.'); const g = el('div', 'syms', b); const o = r => S.glyphs.filter(x => x.startsWith(r)); for (const r of [...new Set(S.glyphs.map(x => x.split('.')[0]))]) for (const k of ['up', 'mid', 'down'].map(p => r + '.' + p).filter(k => o(r).includes(k))) { const l = el('label', '', g); l.append(symbol(...k.split('.'))); const i = el('input', '', l); i.type = 'text'; i.value = S.notes[k] || ''; i.maxLength = 40; i.setAttribute('aria-label', 'What this sign means'); i.oninput = () => { S.notes[k] = i.value; save(); }; } }
  if (tab === 'pap') { const g = el('div', 'menu', b); g.style.padding = 0; for (const k of S.papers) { const q = el('button', 'row', g, PAPERS[k].title); q.onclick = () => { A.page(); showPaper(k, 0, () => book()); }; } }
  if (tab === 'memo') { const a = el('textarea', '', b); a.value = S.memo; a.placeholder = 'Anything you want to remember'; a.oninput = () => { S.memo = a.value; save(); }; }
  openSheet(d);
}
const ways = () => document.body.classList.toggle('ways', settings.ways); ways();
function menu() {
  const d = el('section', 'paper menu'); let r = el('label', 'row', d, 'Sound'); const v = el('input', '', r); v.type = 'range'; v.min = 0; v.max = 1; v.step = .05; v.value = settings.volume; v.oninput = () => { settings.volume = +v.value; A.volume(settings.volume); keep(); }; v.onchange = () => A.bell(true, 0, .4);
  if ('DeviceOrientationEvent' in window && matchMedia('(pointer:coarse)').matches) { r = el('label', 'row', d, 'Look by tilting the phone'); const c = el('input', '', r); c.type = 'checkbox'; c.checked = settings.tilt; c.onchange = async () => { settings.tilt = c.checked; if (c.checked && DeviceOrientationEvent.requestPermission) { try { if (await DeviceOrientationEvent.requestPermission() !== 'granted') { c.checked = settings.tilt = false; } } catch { c.checked = settings.tilt = false; } } gyro = null; keep(); }; }
  if (document.documentElement.requestFullscreen) { r = el('button', 'row', d, document.fullscreenElement ? 'Leave full screen' : 'Full screen'); r.onclick = () => { document.fullscreenElement ? document.exitFullscreen() : full(); closeSheet(); }; }
  r = el('label', 'row', d, 'Show rings and arrows'); { const c = el('input', '', r); c.type = 'checkbox'; c.checked = settings.ways; c.onchange = () => { settings.ways = c.checked; ways(); keep(); }; }
  r = el('button', 'row', d, 'Show what can be touched'); r.onclick = () => { closeSheet(); marks(true); };
  if (playing) { r = el('button', 'row', d, 'Ask for a nudge'); r.onclick = () => nudge(); }
  r = el('button', 'row', d, 'Start again'); r.onclick = () => { if (r.dataset.sure) { localStorage.removeItem(SAVE); location.reload(); } else { r.dataset.sure = 1; r.textContent = 'Tap again to lose this journey'; } };
  openSheet(d);
}
function nudge(n) {
  const h = hint(S), d = el('article', 'paper letter'); if (!h) { el('p', '', d, 'There is nothing left to solve.'); return openSheet(d); }
  S.asked ??= {}; n ??= Math.max(1, S.asked[h.key] || 1); S.asked[h.key] = Math.max(n, S.asked[h.key] || 0); save();
  for (const t of h.steps.slice(0, n)) el('p', '', d, t); const g = el('div', 'pg', d); el('span', '', g, `${n} of ${h.steps.length}`); if (n < h.steps.length) { const b = el('button', '', g, 'Tell me more'); b.onclick = () => { A.page(); nudge(n + 1); }; } openSheet(d);
}
const full = () => document.documentElement.requestFullscreen?.({ navigationUI: 'hide' }).then(() => screen.orientation?.lock?.('landscape')).catch(() => {});

// ---- tilt to look
let gyro = null; addEventListener('deviceorientation', e => {
  if (!settings.tilt || !playing || device || sheet || e.beta == null) return; const o = (screen.orientation?.angle ?? 0), a = e.alpha, b = o === 90 ? -e.gamma : o === 270 || o === -90 ? e.gamma : e.beta;
  if (gyro && V && !V.held && !busy) { let d = a - gyro.a; if (d > 180) d -= 360; if (d < -180) d += 360; if (Math.abs(d) < 20) V.yaw -= d * Math.PI / 180; const q = b - gyro.b; if (Math.abs(q) < 20) V.pitch += q * Math.PI / 180; } gyro = { a, b };
});

async function begin(isNew) {
  A.wake(); A.volume(settings.volume); if (matchMedia('(pointer:coarse)').matches && !matchMedia('(display-mode:fullscreen)').matches) full();
  if (isNew) { S = G.fresh(); save(); } $('#title').classList.add('off'); setTimeout(() => $('#title').hidden = true, 1300); $('#bar').hidden = false; playing = true; hands(); ambience();
  V.tide = V.tideGoal = LVL[S.tide]; V.wind = V.windGoal = WIND[S.tide]; await V.show(spec(), { ms: 700, yaw: isNew ? 0 : undefined, pitch: isNew ? 0 : undefined }).catch(() => {}); layMarks(); near();
  const go = () => { say('Drag to look around. Tap a ring to walk there.', 5200); marks(true); };
  if (isNew) setTimeout(() => showPaper('letter', 0, go), 900); else { marks(true); }
}
async function boot() {
  const note = $('#t-note'); note.textContent = 'Loading…';
  try {
    S = { ...G.fresh(), ...(load(SAVE) || {}) }; if (!G.NODES[S.node]) S.node = 'landing'; S.tanks[1] = G.seaTank(S.tide, S.tanks[1] ? 8 : 0);
    V = new Viewer($('#view'), u => u + "?v=7"); V.onframe = frame; V.still = matchMedia('(prefers-reduced-motion:reduce)').matches; V.ontap = tap; V.onrestore = () => { V.a = V.b = null; V.show(spec()); };
    [meta] = await Promise.all([fetch('src/panos.json').then(r => r.json()), loadDrawings(), loadRects()]);
    G.setBuilt((s, id) => (G.picture(s, id) + '.webp') in meta.v); V.url = u => u + '?v=' + (meta.v[u.split('/').pop()] || 0); 
    V.tide = V.tideGoal = LVL[S.tide]; V.wind = V.windGoal = WIND[S.tide]; V.hour = V.hourGoal = hour(); V.wet = S.tide === 'low' ? [4, .5] : [-9, 0]; await V.show(spec(), { yaw: G.NODES[S.node].yaw ?? 0 });
    note.textContent = ''; const b = $('#t-acts'), old = load(SAVE); if (old) { const c = el('button', '', b, 'Continue'); c.onclick = () => begin(false); } const n = el('button', '', b, old ? 'New journey' : 'Begin'); n.onclick = () => { if (old && !n.dataset.sure) { n.dataset.sure = 1; n.textContent = 'Start over?'; return; } begin(true); };
    const drift = () => { if (!playing) { V.yaw += .0006; requestAnimationFrame(drift); } }; if (!matchMedia('(prefers-reduced-motion:reduce)').matches) drift();
  } catch (e) { console.error(e); note.textContent = /WebGL/.test(e.message) ? e.message : 'The island could not be loaded. Check your connection and reload.'; }
}
$('#b-book').onclick = () => { A.wake(); A.page(); book(); }; $('#b-menu').onclick = () => menu(); $('#b-hand').onclick = () => { A.page(); lay(); };
document.addEventListener('visibilitychange', () => A.hush(document.hidden));
addEventListener('keydown', e => { if (e.key === 'Escape') { if (sheet) closeSheet(); else if (device) device(); } });
if ('serviceWorker' in navigator && location.protocol === 'https:') navigator.serviceWorker.register('sw.js').catch(() => {});
boot();
