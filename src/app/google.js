// ===== Google-ით შესვლა =====
let GNM='';
const rnd=n=>[...crypto.getRandomValues(new Uint8Array(n))].map(x=>x.toString(16).padStart(2,'0')).join('');
const jwt=()=>{try{const p=ses.get().at.split('.')[1].replace(/-/g,'+').replace(/_/g,'/');return JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(p),c=>c.charCodeAt(0))))}catch{return{}}},noPw=()=>!!jwt().app_metadata?.nopw;
const gBtn=(v='',x='')=>`<div class="gl">${B('glogin','<b>G</b> Google-ით გაგრძელება',v)}${x?`<small class="mut">${x}</small>`:''}${/Android|iPhone|iPad/.test(navigator.userAgent)?'<small class="mut">თუ ბმული Viber-იდან ან Facebook-იდან გახსენი და Google არ გიშვებს, გახსენი Chrome-ში ან Safari-ში.</small>':''}</div>`;
A.glogin=async v=>{const st=rnd(16),k=rnd(32),h=btoa(String.fromCharCode(...new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(k))))).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,''),r=await edge({a:'google-url',state:st,challenge:h,redirect:location.origin+location.pathname,...(TOK?.email?{hint:TOK.email}:{})});sessionStorage.setItem('safety-gl',JSON.stringify({st,k,t:TOK?.t||'',v}));location.href=r.url};
// Google-იდან დაბრუნება. true ნიშნავს, რომ ეკრანი უკვე დახატულია
const glBack=async()=>{const q=new URLSearchParams(location.search);let g;try{g=JSON.parse(sessionStorage.getItem('safety-gl'))}catch{}if(!g||q.get('state')!==g.st)return false;sessionStorage.removeItem('safety-gl');history.replaceState(null,'',location.pathname+'#home');
if(!q.get('code')){if(g.t){location.hash='t-'+g.t;return true}draw();say('Google-ით შესვლა გაუქმდა.',5e3);return true}
const r=await edge({a:'google',code:q.get('code'),verifier:g.k,redirect:location.origin+location.pathname});ses.set(r.session);GNM=r.name||'';let err='';
if(g.t)try{await api('join',{t:g.t,name:GNM})}catch(e){err=e.message}
await enter();if(ME&&(g.v==='reg'||ME.new&&!g.t)){au='reg';draw()}
if(err)say(esc(err),9e3);else if(r.reset)say('შეხვედი. ამ მეილზე ადრე დაყენებული პაროლი გაუქმდა, რადგან მეილი დადასტურებული არ იყო. ახალი პაროლი შეგიძლია „ჩემი ანგარიშიდან“ დააყენო.',12e3);return true};
