// 離線使用：頁面有網路時抓新版，沒網路用存好的。模型檔由頁面自己保存
const C='redpoint-shell-1.0.1',F=['./','lib/ort.webgpu.min.js','lib/ort-wasm-simd-threaded.jsep.mjs','lib/ort.wasm.min.js','lib/ort-wasm-simd-threaded.mjs','manifest.webmanifest','icon-192.png','icon-512.png'];
self.addEventListener('install',e=>e.waitUntil(caches.open(C).then(c=>c.addAll(F)).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('redpoint-shell-')&&x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
  const u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin||/\.(wasm|bin)$/.test(u.pathname))return;
  const page=e.request.mode==='navigate'&&/\/(index\.html)?$/.test(u.pathname);
  e.respondWith(page?fetch(e.request).then(r=>{if(r.ok){const k=r.clone();caches.open(C).then(c=>c.put('./',k))}return r}).catch(()=>caches.match('./')):caches.match(e.request,{ignoreSearch:true}).then(r=>r||fetch(e.request)));
});
