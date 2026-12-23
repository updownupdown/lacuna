// Run on the deploy copy only: ties every script, style and table to this version, so a phone never mixes two versions.
import { readFileSync, writeFileSync, readdirSync } from 'node:fs';
const v = (process.argv[2] || Date.now().toString(36)).slice(0, 8), dir = process.argv[3] || 'public';
const edit = (f, fn) => writeFileSync(f, fn(readFileSync(f, 'utf8')));
for (const f of readdirSync(dir + '/src').filter(f => f.endsWith('.js'))) edit(`${dir}/src/${f}`, s => s.replace(/(from '\.\/[\w-]+\.js)'/g, `$1?v=${v}'`).replace(/fetch\('(src\/[\w-]+\.json)'\)/g, `fetch('$1?v=${v}')`));
edit(dir + '/index.html', s => s.replace('src="src/main.js"', `src="src/main.js?v=${v}"`).replace('href="style.css"', `href="style.css?v=${v}"`));
console.log('stamped', v);
