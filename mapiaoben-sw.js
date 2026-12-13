/* 碼票本 v1.5.0 離線檔：先用手機裡存的版本秒開，背景抓最新版；抓到新版會通知網頁顯示「更新」。沒網路時照樣能開。
 * OBS 掛件（?overlay=1）照舊先抓網路，確保直播畫面是最新版。 */
const CACHE = 'mapiaoben-v1.5.0';
const PAGE = 'mapiaoben.html';
self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.add(new Request(PAGE, { cache: 'reload' }))).catch(() => {}));
  self.skipWaiting();
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(ks => Promise.all(ks.filter(k => k.startsWith('mapiaoben-') && k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET') return;
  const u = new URL(r.url);
  if (u.origin !== location.origin || !/\/mapiaoben\.html$/.test(u.pathname)) return;
  const key = new Request(u.origin + u.pathname);
  const fromNet = () => fetch(r, { cache: 'no-cache' }).then(res => {
    if (res.ok && res.type === 'basic') { const cp = res.clone(); caches.open(CACHE).then(c => c.put(key, cp)); }
    return res;
  });
  if (u.searchParams.get('overlay') === '1') {
    e.respondWith(fromNet().catch(() => caches.match(key)));
    return;
  }
  e.respondWith(caches.open(CACHE).then(async c => {
    const cached = await c.match(key);
    if (!cached) return fromNet().catch(() => caches.match(PAGE));
    e.waitUntil((async () => {
      try {
        const res = await fetch(r, { cache: 'no-cache' });
        if (!res.ok || res.type !== 'basic') return;
        const [a, b] = await Promise.all([res.clone().text(), cached.clone().text()]);
        await c.put(key, res);
        if (a !== b) {
          const id = e.resultingClientId || e.clientId;
          const send = async () => { const cl = id && await self.clients.get(id); if (cl) { cl.postMessage({ type: 'mp-update' }); return true; } return false; };
          if (!(await send())) { await new Promise(t => setTimeout(t, 2500)); await send(); }
        }
      } catch (err) {}
    })());
    return cached;
  }));
});
