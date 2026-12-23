// Every sound is made here, from noise and sine waves.
let C, master, amb = {}, vol = .8, wanted = 'out';
export function wake() {
  if (C) { if (C.state !== 'running') C.resume(); return; }
  const A = window.AudioContext || window.webkitAudioContext; if (!A) return;
  C = new A(); master = C.createGain(); master.gain.value = vol; const comp = C.createDynamicsCompressor(); comp.threshold.value = -14; comp.ratio.value = 4; master.connect(comp).connect(C.destination);
  rev = C.createConvolver(); rev.buffer = impulse(3.4, 2.2); revG = C.createGain(); revG.gain.value = .3; rev.connect(revG).connect(master);
  for (const k of ['sea', 'wind', 'drip', 'fire', 'leaves', 'hum', 'gulls']) amb[k] = bed(k); place(wanted);
}
let rev, revG;
export function volume(v) { vol = v; if (master) master.gain.setTargetAtTime(v, C.currentTime, .05); }
export function hush(on) { if (C) (on ? C.suspend() : C.resume()); }
function impulse(s, d) { const n = C.sampleRate * s, b = C.createBuffer(2, n, C.sampleRate); for (let c = 0; c < 2; c++) { const a = b.getChannelData(c); for (let i = 0; i < n; i++) a[i] = (Math.random() * 2 - 1) * (1 - i / n) ** (d * 2); } return b; }
let nb; function noise() { if (!nb) { nb = C.createBuffer(1, C.sampleRate * 6, C.sampleRate); const a = nb.getChannelData(0); let l = 0; for (let i = 0; i < a.length; i++) { const w = Math.random() * 2 - 1; l = (l + .03 * w) / 1.03; a[i] = l * 9 + w * .12; } } const s = C.createBufferSource(); s.buffer = nb; s.loop = true; s.loopStart = 0; return s; }
function bed(k) {
  const g = C.createGain(); g.gain.value = 0; g.connect(master);
  if (k === 'sea' || k === 'wind') {
    for (const [f, q, rate, dep, pan] of k === 'sea' ? [[420, .4, .09, .75, -.5], [620, .5, .067, .8, .5], [180, .5, .05, .5, 0]] : [[320, 1.6, .06, .8, -.3], [760, 3, .11, .9, .4]]) {
      const s = noise(), b = C.createBiquadFilter(), v = C.createGain(), o = C.createOscillator(), d = C.createGain(), p = C.createStereoPanner(); b.type = 'bandpass'; b.frequency.value = f; b.Q.value = q; p.pan.value = pan;
      v.gain.value = .5; o.frequency.value = rate; d.gain.value = dep * .45; o.connect(d).connect(v.gain); s.connect(b).connect(v).connect(p).connect(g); s.start(0, Math.random() * 5); o.start();
    }
  } else if (k === 'leaves') {
    for (const [f, rate, pan] of [[3200, .13, -.4], [5200, .19, .45]]) { const s = noise(), b = C.createBiquadFilter(), v = C.createGain(), o = C.createOscillator(), d = C.createGain(), p = C.createStereoPanner(); b.type = 'bandpass'; b.frequency.value = f; b.Q.value = .7; v.gain.value = .5; o.frequency.value = rate; d.gain.value = .42; p.pan.value = pan; o.connect(d).connect(v.gain); s.connect(b).connect(v).connect(p).connect(g); s.start(0, Math.random() * 5); o.start(); }
  } else if (k === 'hum') { // the thing the island stands on, turning over in its sleep
    for (const [f, a] of [[43, .5], [64.6, .3], [86.3, .16], [129.6, .05]]) { const o = C.createOscillator(), v = C.createGain(), l = C.createOscillator(), d = C.createGain(); o.frequency.value = f; v.gain.value = a; l.frequency.value = .05 + Math.random() * .06; d.gain.value = a * .5; l.connect(d).connect(v.gain); o.connect(v).connect(g); o.start(); l.start(); }
    let n = 0; setInterval(() => { if (g.gain.value > .1 && C.state === 'running') { n++; if (n % 3) tick(n % 9 ? 420 : 300, .06, .05); } }, 1400);
  } else if (k === 'gulls') setInterval(() => { if (g.gain.value > .02 && C.state === 'running' && Math.random() < .10) { const n = 1 + (Math.random() * 3 | 0), p = C.createStereoPanner(); p.pan.value = Math.random() * 1.6 - .8; p.connect(g); for (let i = 0; i < n; i++) { const t = C.currentTime + i * .42, o = C.createOscillator(), v = C.createGain(), f = 900 + Math.random() * 240; o.type = 'triangle'; o.frequency.setValueAtTime(f, t); o.frequency.linearRampToValueAtTime(f * 1.45, t + .08); o.frequency.exponentialRampToValueAtTime(f * .82, t + .36); v.gain.setValueAtTime(0, t); v.gain.linearRampToValueAtTime(.05, t + .05); v.gain.exponentialRampToValueAtTime(.0004, t + .38); o.connect(v); v.connect(p); v.connect(rev); o.start(t); o.stop(t + .4); } } }, 2300);
  else if (k === 'fire') { const s = noise(), b = C.createBiquadFilter(); b.type = 'lowpass'; b.frequency.value = 240; s.connect(b).connect(g); s.start(); setInterval(() => { if (g.gain.value > .02 && C.state === 'running' && Math.random() < .7) tick(1500 + Math.random() * 2500, .02, .05 * Math.random()); }, 260); }
  else setInterval(() => { if (g.gain.value > .02 && C.state === 'running' && Math.random() < .55) { const t = C.currentTime, o = C.createOscillator(), v = C.createGain(); const f = 700 + Math.random() * 900; o.frequency.setValueAtTime(f, t); o.frequency.exponentialRampToValueAtTime(f * 1.7, t + .07); v.gain.setValueAtTime(0, t); v.gain.linearRampToValueAtTime(.05, t + .004); v.gain.exponentialRampToValueAtTime(.0004, t + .16); o.connect(v); v.connect(rev); v.connect(master); o.start(t); o.stop(t + .2); } }, 1300);
  return g;
}
const MIX = { out: { sea: .34, wind: .13, gulls: .5 }, tree: { sea: .24, wind: .12, leaves: .20, gulls: .4, hum: .05 }, deep: { hum: .55, drip: .25 }, low: { sea: .10, wind: .2, drip: .4 }, still: { sea: .035, wind: .05 }, room: { sea: .05, wind: .05 }, wet: { sea: .05, drip: 1 }, fire: { fire: .5, sea: .02 }, cave: { drip: 1, fire: .14, sea: .03 } };
export function place(k) { wanted = k; if (!C) return; for (const n in amb) amb[n].gain.setTargetAtTime(MIX[k]?.[n] || 0, C.currentTime, .9); }
function env(node, t, peak, dec, dest = master, wet = .5) { const v = C.createGain(); v.gain.setValueAtTime(0, t); v.gain.linearRampToValueAtTime(peak, t + .004); v.gain.exponentialRampToValueAtTime(.0003, t + dec); node.connect(v); v.connect(dest); if (wet) { const w = C.createGain(); w.gain.value = wet; v.connect(w).connect(rev); } return v; }
// high bell or low bell
export function bell(high, at = 0, loud = .5) {
  if (!C) return; const t = C.currentTime + at, f = high ? 523 : 262;
  for (const [r, a, d] of [[.5, .5, 5], [1, 1, 4], [1.183, .55, 3], [1.506, .4, 2.4], [2, .62, 2], [2.514, .3, 1.3], [2.662, .22, 1.1], [3.011, .25, .8], [4.166, .16, .5]]) { const o = C.createOscillator(); o.frequency.value = f * r * (1 + (Math.random() - .5) * .0012); env(o, t, loud * a * .16, d * (high ? .8 : 1.15), master, .7); o.start(t); o.stop(t + d * 1.3); }
  strike(t, high ? 3400 : 1700, .16 * loud, .05);
}
function strike(t, f, g, d) { const s = noise(), b = C.createBiquadFilter(); b.type = 'bandpass'; b.frequency.value = f; b.Q.value = 1.5; s.connect(b); env(b, t, g * 3, d); s.start(t, Math.random() * 4); s.stop(t + d + .1); }
export function tick(f = 900, d = .05, g = .16, at = 0) { if (C) strike(C.currentTime + at, f, g, d); }
export function knock(at = 0) { if (!C) return; const t = C.currentTime + at, o = C.createOscillator(); o.frequency.setValueAtTime(170, t); o.frequency.exponentialRampToValueAtTime(70, t + .09); env(o, t, .3, .14); o.start(t); o.stop(t + .2); strike(t, 600, .1, .05); }
export function clink() { if (!C) return; const t = C.currentTime; for (const f of [2100, 3170, 4730]) { const o = C.createOscillator(); o.frequency.value = f * (1 + Math.random() * .02); env(o, t, .035, .3); o.start(t); o.stop(t + .4); } strike(t, 2600, .07, .03); }
export function grind(s = 1.4, g = .3, f = 190) { if (!C) return; const t = C.currentTime, n = noise(), b = C.createBiquadFilter(), v = C.createGain(), o = C.createOscillator(), d = C.createGain(); b.type = 'lowpass'; b.frequency.value = f * 2.4; b.Q.value = 3; o.type = 'square'; o.frequency.value = 17; d.gain.value = g * .35; v.gain.setValueAtTime(0, t); v.gain.linearRampToValueAtTime(g, t + .12); v.gain.setValueAtTime(g, t + s * .8); v.gain.linearRampToValueAtTime(0, t + s); o.connect(d); const m = C.createGain(); m.gain.value = 1; d.connect(m.gain); n.connect(b).connect(m).connect(v); v.connect(master); v.connect(rev); n.start(t, Math.random() * 3); n.stop(t + s); o.start(t); o.stop(t + s); knock(s * .92); }
export function rush(s = 9, up = true) { if (!C) return; const t = C.currentTime, n = noise(), b = C.createBiquadFilter(), v = C.createGain(); b.type = 'bandpass'; b.Q.value = .5; b.frequency.setValueAtTime(up ? 260 : 900, t); b.frequency.linearRampToValueAtTime(up ? 900 : 220, t + s); v.gain.setValueAtTime(0, t); v.gain.linearRampToValueAtTime(.55, t + s * .25); v.gain.setValueAtTime(.55, t + s * .6); v.gain.linearRampToValueAtTime(0, t + s); n.connect(b).connect(v); v.connect(master); v.connect(rev); n.start(t); n.stop(t + s); }
export function pourS() { rush(1.3, true); }
export function open() { grind(2.2, .34, 130); if (C) { const t = C.currentTime + .3; for (const [f, d] of [[131, 5], [196, 5.5], [262, 6]]) { const o = C.createOscillator(); o.type = 'triangle'; o.frequency.value = f; const v = C.createGain(); v.gain.setValueAtTime(0, t); v.gain.linearRampToValueAtTime(.05, t + 1.2); v.gain.linearRampToValueAtTime(0, t + d); o.connect(v); v.connect(rev); v.connect(master); o.start(t); o.stop(t + d); } } }
export function steps(n = 4, wet = false) { for (let i = 0; i < n; i++) tick(wet ? 420 : 260 + Math.random() * 90, .07, wet ? .10 : .085, i * .27 + Math.random() * .03); }
export function row() { for (let i = 0; i < 3; i++) { setTimeout(() => { rush(.8, false); tick(300, .1, .1); }, i * 900); } }
export function page() { tick(2600, .12, .05); tick(3800, .1, .03, .05); }
export function charcoal() { for (let i = 0; i < 6; i++) tick(3000 + Math.random() * 900, .11, .028, i * .12); }
// digits as beats: high, low, or a beat with only the wooden clapper
export function song(ds, beat = .62, onbeat) { wake(); ds.forEach((d, i) => { tick(1250, .03, .11, i * beat); if (d) bell(d > 0, i * beat, .8); if (onbeat) setTimeout(() => onbeat(i, d), i * beat * 1000); }); return ds.length * beat * 1000; }

// at the end the bells begin to read out everything they were given to keep
let told; export function recite(on = true) { clearInterval(told); if (!on) return; let k = 0; const say = () => { if (!C || C.state !== 'running') return; const d = [1, 0, -1, 0, 1, 1, -1, 0, -1, 1, 0, 0, 1, -1, 0][k++ % 15] * (Math.random() < .2 ? -1 : 1); if (d) bell(d > 0, 0, .17); }; told = setInterval(say, 1900); say(); }
