// pay.html 的離線快取（Service Worker）
// - 頁面本身：先連網路取最新版，3.5 秒沒回應或離線時用上次存下的版本
// - CDN 函式庫（Firebase、jsQR、Tesseract、Google 登入）：網址含版本號，存一次就重複使用，背景再更新
// - Firestore、匯率等資料請求：不經過快取，照常連線
const PAGE_CACHE = "pay-page-v1";
const LIB_CACHE = "pay-lib-v1";
const LIB_HOSTS = ["cdn.jsdelivr.net", "www.gstatic.com", "accounts.google.com", "cdn-icons-png.flaticon.com", "upload.wikimedia.org", "unpkg.com"];

self.addEventListener("install", event => {
    event.waitUntil((async () => {
        const cache = await caches.open(PAGE_CACHE);
        const page = new URL(self.registration.scope).pathname;
        try { await cache.add(new Request(page, { cache: "reload" })); } catch (_) {}
        await self.skipWaiting();
    })());
});

self.addEventListener("activate", event => {
    event.waitUntil((async () => {
        const keep = [PAGE_CACHE, LIB_CACHE];
        for (const key of await caches.keys()) if (key.startsWith("pay-") && !keep.includes(key)) await caches.delete(key);
        await self.clients.claim();
    })());
});

function timeout(ms) { return new Promise((_, reject) => setTimeout(() => reject(new Error("timeout")), ms)); }

async function pageFirstFromNetwork(request) {
    const cache = await caches.open(PAGE_CACHE);
    const key = new URL(request.url); key.search = ""; key.hash = "";
    try {
        const res = await Promise.race([fetch(request), timeout(3500)]);
        if (res && res.ok) cache.put(key.href, res.clone());
        return res;
    } catch (_) {
        const hit = await cache.match(key.href);
        if (hit) return hit;
        return new Response("<!doctype html><meta charset=utf-8><title>離線</title><p style='font:16px system-ui;padding:24px'>目前沒有網路，而且這台裝置還沒有存過記帳頁。請連上網路後再開一次。</p>", { status: 503, headers: { "Content-Type": "text/html; charset=utf-8" } });
    }
}

async function libCacheFirst(event) {
    const cache = await caches.open(LIB_CACHE);
    const hit = await cache.match(event.request);
    const update = fetch(event.request).then(res => {
        if (res && (res.ok || res.type === "opaque")) cache.put(event.request, res.clone());
        return res;
    }).catch(() => null);
    if (hit) { event.waitUntil(update); return hit; }
    const res = await update;
    return res || new Response("", { status: 504 });
}

self.addEventListener("fetch", event => {
    const req = event.request;
    if (req.method !== "GET") return;
    const url = new URL(req.url);
    if (req.mode === "navigate" && url.origin === self.location.origin) {
        event.respondWith(pageFirstFromNetwork(req));
        return;
    }
    // Google 登入只快取函式庫本身（/gsi/client），其餘登入流程一律直接連線
    if (url.hostname === "accounts.google.com" && url.pathname !== "/gsi/client") return;
    // gstatic 只快取 Firebase SDK
    if (url.hostname === "www.gstatic.com" && !url.pathname.startsWith("/firebasejs/")) return;
    if (LIB_HOSTS.includes(url.hostname)) {
        event.respondWith(libCacheFirst(event));
    }
});
