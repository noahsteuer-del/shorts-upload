// Bei jeder Änderung an reime.txt die Nummer in CACHE erhöhen: die Wortliste kommt immer aus dem Speicher.
// Offline-Betrieb: Netz zuerst, damit neue Versionen sofort ankommen, sonst der gespeicherte Stand.
const CACHE='rapbuch-2', FILES=['./','reime.js','reime.txt','archivo.woff2','manifest.webmanifest','icon-180.png','icon-192.png','icon-512.png'];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES)))});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n.startsWith('rapbuch-')&&n!==CACHE).map(n=>caches.delete(n)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
  const r=e.request; if(r.method!=='GET'||!r.url.startsWith(self.registration.scope))return;
  if(r.url.endsWith('/reime.txt'))return e.respondWith(caches.open(CACHE).then(c=>c.match(r).then(a=>a||fetch(r).then(b=>{if(b.ok)c.put(r,b.clone());return b}))));
  e.respondWith(fetch(r).then(a=>{if(a.ok){const b=a.clone();e.waitUntil(caches.open(CACHE).then(c=>c.put(r,b)))}return a}).catch(()=>caches.match(r,{ignoreSearch:true}).then(a=>a||(r.mode==='navigate'?caches.match('./'):Response.error()))));
});
