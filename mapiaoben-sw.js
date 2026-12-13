/* 碼票本 v1.5.3 離線檔：先用手機裡存的版本秒開，背景抓最新版；抓到新版會通知網頁顯示「更新」。沒網路時照樣能開。
 * OBS 掛件（?overlay=1）照舊先抓網路，確保直播畫面是最新版。
 * 1.5.3：修正背景抓新版一直失敗（舊寫法把開網頁的請求直接再拿去抓，Chrome 會拒絕），改成用網址重新抓；換版時通知開著的網頁。 */
const CACHE = 'mapiaoben-v1.5.3';
const PAGE = 'mapiaoben.html';
self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.add(new Request(PAGE, { cache: 'reload' }))).catch(() => {}));
  self.skipWaiting();
});
self.addEventListener('activate', e => {
  e.waitUntil((async () => {
    const old = (await caches.keys()).filter(k => k.startsWith('mapiaoben-') && k !== CACHE);
    await Promise.all(old.map(k => caches.delete(k)));
    await self.clients.claim();
    if (old.length) (await self.clients.matchAll({ type: 'window' })).forEach(cl => cl.postMessage({ type: 'mp-update' }));
  })());
});
self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET') return;
  const u = new URL(r.url);
  if (u.origin !== location.origin || !/\/mapiaoben\.html$/.test(u.pathname)) return;
  const keyUrl = u.origin + u.pathname;
  const net = () => fetch(keyUrl, { cache: 'no-store', credentials: 'same-origin' });
  const store = res => { if (res.ok && res.type === 'basic') { const cp = res.clone(); return caches.open(CACHE).then(c => c.put(keyUrl, cp)).then(() => res, () => res); } return res; };
  if (u.searchParams.get('overlay') === '1') {
    e.respondWith(net().then(store).catch(() => caches.match(keyUrl)));
    return;
  }
  const cachedP = caches.open(CACHE).then(c => c.match(keyUrl)).catch(() => undefined);
  e.respondWith(cachedP.then(cached => cached || net().then(store).catch(() => caches.match(PAGE))));
  e.waitUntil((async () => {
    const cached = await cachedP;
    if (!cached) return;
    try {
      const res = await net();
      if (!res.ok || res.type !== 'basic') return;
      const [a, b] = await Promise.all([res.clone().text(), cached.clone().text()]);
      if (a === b) return;
      await (await caches.open(CACHE)).put(keyUrl, res);
      const id = e.resultingClientId || e.clientId;
      const send = async () => { const cl = id && await self.clients.get(id); if (cl) { cl.postMessage({ type: 'mp-update' }); return true; } return false; };
      if (!(await send())) { await new Promise(t => setTimeout(t, 2500)); await send(); }
    } catch (err) {}
  })());
});
