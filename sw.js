// Sempre prima la rete (saltando la memoria di 10 minuti), la copia salvata solo se sei offline
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{
  const u=new URL(e.request.url);
  if(e.request.method!=='GET'||u.origin!==location.origin||u.pathname.endsWith('version.txt'))return;
  const chiave=u.origin+u.pathname;
  e.respondWith(fetch(e.request.url,{cache:'no-store'}).then(r=>{
    if(r.ok){const copia=r.clone();e.waitUntil(caches.open('bilancio').then(c=>c.put(chiave,copia)))}
    return r;
  }).catch(()=>caches.match(chiave).then(r=>r||Response.error())));
});
