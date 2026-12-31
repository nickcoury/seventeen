// Offline play: network first for code, cache first for heavy assets.
const V = '17-v2'; // bump whenever anything in assets/ changes
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x !== V).map(x => caches.delete(x)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url); if (e.request.method !== 'GET' || u.origin !== location.origin) return; const heavy = /\/assets\//.test(u.pathname);
  const net = () => fetch(e.request).then(r => { if (r.ok) { const c = r.clone(); caches.open(V).then(x => x.put(e.request, c)); } return r; });
  e.respondWith(heavy ? caches.match(e.request).then(r => r || net()) : net().catch(() => caches.match(e.request).then(r => r || caches.match('./'))));
});
