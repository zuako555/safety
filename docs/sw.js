// მხოლოდ შეტყობინებები. გვერდებსა და მოთხოვნებს არ ეხება (fetch დამმუშავებელი განზრახ არ არის).
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('push',e=>{let d={};try{d=e.data.json()}catch{}e.waitUntil(self.registration.showNotification(d.t||'safety',{body:d.b||'გახსენი პროგრამა.',icon:'icon-192.png',badge:'badge.png',tag:d.g||undefined,renotify:!!d.g,data:{u:d.u||''},lang:'ka',vibrate:[200,100,200]}))});
self.addEventListener('notificationclick',e=>{e.notification.close();const u=e.notification.data?.u||'',base=self.registration.scope;e.waitUntil((async()=>{
 let url=base+'#ptw';if(u.startsWith('k:')){const r=await(await caches.open('safety-push')).match(base+'__k/'+u.slice(2));url=r?await r.text():base}else if(u)url=base+'#'+u;
 const all=await self.clients.matchAll({type:'window',includeUncontrolled:true}),k=u.startsWith('k:'),c=all.find(w=>k?w.url===url:w.url.startsWith(base)&&!/#[kpt]-/.test(w.url));
 if(c){await c.focus();c.postMessage({ptw:u});return}await self.clients.openWindow(url)})())});
