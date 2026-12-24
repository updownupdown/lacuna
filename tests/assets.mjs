// Every picture the game can ask for is there (or its door says it is not built yet).
import { readFileSync, existsSync } from 'node:fs';
import * as G from '../public/src/game.js';
const root = new URL('../public/', import.meta.url), meta = JSON.parse(readFileSync(new URL('src/panos.json', root))), R = JSON.parse(readFileSync(new URL('src/rects.json', root)));
const strict = process.env.STRICT || meta.complete; const miss = [];
const need = n => { if (!existsSync(new URL(n, root))) miss.push(n); };
for (const t of ['high', 'low', 'slack']) for (const gate of [0, 1]) for (const id in G.NODES) { if (G.NODES[id].low && t !== 'low') continue; if (/^s(land|camp|court|path|head|beach|crown)$/.test(id) && t !== 'high') continue; if (id === 'threshold' && t !== 'slack') continue; const p = G.picture({ tide: t, flags: { gate } }, id); need(`img/pano/${p}.webp`); if (G.NODES[id].out) need(`img/pano/${p}.d.webp`); }
for (const k of ['scale', 'chest', 'lever', 'dial', 'glyph', 'tanks', 'drum5', 'drum8', 'gauge']) if (!R[k]) miss.push('rects:' + k);
const u = [...new Set(miss)]; if (u.length) console.log((strict ? 'MISSING ' : 'not built yet: ') + u.join(', ')); if (strict && u.length) process.exit(1); if (!u.length) console.log('all pictures present');
for (const f of ['index.html', 'style.css', 'manifest.webmanifest', 'sw.js', 'icons/icon-192.png']) if (!existsSync(new URL(f, root))) throw new Error('missing ' + f);
