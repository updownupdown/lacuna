// Code comes from the network first, pictures from the cache first, so a new version always shows.
const C = 'lacuna-img-v1', K = 'lacuna-code';
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('lacuna') && k !== C && k !== K).map(k => caches.delete(k)))).then(() => clients.claim())));
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url); if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  if (u.pathname.includes('/img/')) e.respondWith(caches.open(C).then(async c => (await c.match(e.request)) || fetch(e.request).then(r => { if (r.ok) c.put(e.request, r.clone()); return r; })));
  else e.respondWith(fetch(e.request, { cache: 'no-cache' }).then(r => { if (r.ok) { const q = r.clone(); caches.open(K).then(c => c.put(e.request, q)); } return r; }).catch(() => caches.match(e.request, { ignoreSearch: true })));
});
