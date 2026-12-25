// 1FF21 離線版：只處理 1FF21.html 和它的圖片，不影響網站其他頁面
const C='1ff21-v1';
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
const pageUrl=()=>new URL('1FF21.html',self.registration.scope).href;
const good=t=>t.includes('<footer>v1.');
async function page(req){
  const c=await caches.open(C),old=await c.match(pageUrl());
  const net=(async()=>{
    const r=await fetch(req.url,{cache:'no-cache',credentials:'same-origin'}),t=await r.clone().text();
    if(r.ok&&good(t)){await c.put(pageUrl(),new Response(t,{headers:{'Content-Type':'text/html; charset=utf-8'}}));return r.redirected?new Response(t,{headers:{'Content-Type':'text/html; charset=utf-8'}}):r}
    if(!r.ok&&old)return old.clone();
    return r;
  })();
  if(!old)return net;
  // 有存檔時最多等 6 秒，連不上或太慢就先用存檔
  const slow=new Promise(z=>setTimeout(()=>z(old.clone()),6000));
  net.catch(()=>{});
  return Promise.race([net.catch(()=>old.clone()),slow]);
}
async function pic(req){
  const c=await caches.open(C),hit=await c.match(req.url);
  if(hit)return hit;
  const r=await fetch(req);
  if(r.ok&&(r.headers.get('content-type')||'').startsWith('image/'))c.put(req.url,r.clone()).catch(()=>{});
  return r;
}
self.addEventListener('fetch',e=>{
  const u=new URL(e.request.url);
  if(e.request.method!=='GET'||u.origin!==location.origin)return;
  if(e.request.mode==='navigate'&&u.pathname.endsWith('/1FF21.html'))e.respondWith(page(e.request));
  else if(/\/1FF21-(all|day\d)\.webp$/.test(u.pathname)&&/^\?v=\d+$/.test(u.search))e.respondWith(pic(e.request));
});
