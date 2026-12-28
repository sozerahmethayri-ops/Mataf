// MATAF'ın web sürümü (iPhone) internetsiz de açılsın: sayfa, kodlar, Kur'an hattı ve harita kütüphanesi cihazda durur.
// VERSION ve FILES yayınlarken tools/web-offline/build.mjs ile dolar. Sayfa hep cihazdaki sürümden açılır (zayıf ağda
// yeni sayfa gelip kodu gelmeyince boş ekran kalmasın); yeni sürüm arkada bütün olarak iner, uygulama kapatılıp
// açılınca geçerli olur. Başka sitelere giden istekler (Kur'an, harita karosu, ses) buradan geçmez.
const VERSION = 'dev';
const FILES = [];
const CACHE = `mataf-${VERSION}`;
const ROOT = new URL('./', self.location.href).pathname;
const PAGE = `${ROOT}index.html`;

self.addEventListener('install', (event) => {
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE);
    const todo = [...FILES];
    const next = async () => {
      for (let path = todo.shift(); path; path = todo.shift()) {
        if (await cache.match(path)) continue; // yarıda kalan kurulum kaldığı yerden sürer
        // Adında özet olan dosya değişmez: önceki sürümün kopyası kullanılır, yeniden inmez
        const old = path === PAGE ? undefined : await caches.match(path);
        const res = old ?? await fetch(path, { cache: path === PAGE ? 'reload' : 'default' });
        if (!res.ok) throw new Error(`${res.status} ${path}`);
        await cache.put(path, res);
      }
    };
    await Promise.all([next(), next(), next(), next()]);
  })());
});

self.addEventListener('activate', (event) => {
  event.waitUntil((async () => {
    for (const key of await caches.keys()) if (key.startsWith('mataf-') && key !== CACHE) await caches.delete(key);
    await self.clients.claim();
  })());
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  const url = new URL(req.url);
  if (req.method !== 'GET' || url.origin !== self.location.origin || !url.pathname.startsWith(ROOT) || req.headers.has('range')) return;
  event.respondWith((async () => {
    const cache = await caches.open(CACHE);
    if (req.mode === 'navigate') return (await cache.match(PAGE)) ?? fetch(req);
    const hit = await cache.match(req, { ignoreVary: true });
    if (hit) return hit;
    const res = await fetch(req);
    // Yazı tipi, fotoğraf ve sesler ilk kullanımda saklanır
    if (res.status === 200 && url.pathname.startsWith(`${ROOT}assets/`)) event.waitUntil(cache.put(req, res.clone()));
    return res;
  })());
});
