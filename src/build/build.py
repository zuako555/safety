import re,os,shutil,hashlib,sys
os.chdir('/home/claude/srv');src=open('build.py').read();exec(src[:src.index("js='\"use strict\"")])
os.chdir('/home/claude/safety')
SB,KEY=(sys.argv+['http://127.0.0.1:9000','local'])[1:3]
net=R('/home/claude/srv/src/net.js');ui=R('/home/claude/srv/src/ui.js')
i=net.index('const api=async');j=net.index('const CK=')
net=net[:i]+'''const SB=self.SAFETY.url,SK=self.SAFETY.key,SSK='safety-session';
const bad=(m,c)=>Object.assign(Error(m||'შეცდომა'),{code:c});
const http=async(path,o={})=>{if(!SB)throw bad('ბაზა ჯერ არ არის მიერთებული. შესვლა მალე ჩაირთვება.',0);let r;try{r=await fetch(SB+path,{...o,headers:{apikey:SK,...o.headers}})}catch{throw bad('კავშირი არ არის. შეამოწმე ინტერნეტი.',0)}return r};
const post=async(path,b,h={},m='POST')=>{const r=await http(path,{method:m,headers:{'Content-Type':'application/json',...h},body:JSON.stringify(b)}),j=await r.json().catch(()=>({}));if(!r.ok)throw Object.assign(bad(j.message||j.msg||j.error_description,r.status),{ec:j.error_code||j.code});return j};
const ses={get(){try{return JSON.parse(localStorage.getItem(SSK))}catch{return null}},set(j){const s={at:j.access_token,rt:j.refresh_token,exp:Date.now()+(j.expires_in-60)*1000};localStorage.setItem(SSK,JSON.stringify(s));return s},del(){try{localStorage.removeItem(SSK)}catch{}}};
const lock=f=>navigator.locks?navigator.locks.request('safety-refresh',f):f();
const bearer=async force=>{let s=ses.get();if(!s)throw bad('შედი სისტემაში.',401);if(force||s.exp<Date.now())s=await lock(async()=>{const n=ses.get();if(!n)throw bad('შედი სისტემაში.',401);if(n.at!==s.at)return n;try{return ses.set(await post('/auth/v1/token?grant_type=refresh_token',{refresh_token:n.rt}))}catch(e){if(e.code>=400&&e.code<500&&e.code!==429){ses.del();throw bad('სესია დასრულდა. შედი თავიდან.',401)}throw e}});return{Authorization:'Bearer '+s.at}};
const login=async(email,password)=>{try{ses.set(await post('/auth/v1/token?grant_type=password',{email:email.trim().toLowerCase(),password}))}catch(e){throw e.code===429?bad('ბევრი მცდელობა იყო. სცადე ცოტა ხანში.',429):e.code===400?bad('მეილი ან პაროლი არასწორია.',400):e}};
const edge=x=>post('/functions/v1/safety-auth',x);
const linkOf=r=>r.t?{...r,link:location.origin+location.pathname+'#t-'+r.t}:r;
const api=async(a,x={})=>{if(a==='me'&&!ses.get())return{u:null};const go=async f=>post('/rest/v1/rpc/safety_api',{a,p:x},await bearer(f));try{return linkOf(await go())}catch(e){if(e.code===401&&ses.get())try{return linkOf(await go(true))}catch(e2){if(a==='me'&&e2.code===401)return{u:null};throw e2}if(a==='me'&&e.code===401)return{u:null};throw e}};
'''+net[j:]
i=net.index('const getF=async');j=net.index('const saving=')
net=net[:i]+'''let GD=null;const okT=/^(image\\/(png|jpeg|gif|webp)|application\\/pdf)$/,GF='/functions/v1/safety-drive';
const gerr=async r=>bad((await r.json().catch(()=>({}))).message||'Google Drive არ პასუხობს.',r.status);
const getF=async i=>{const r=await http(`${GF}?co=${D.cur}&id=${encodeURIComponent(i)}`,{headers:await bearer()});if(!r.ok){const e=await gerr(r);say(esc(e.message),7e3);throw e}const b=await r.blob();return new Blob([b],{type:okT.test(b.type)?b.type:'application/octet-stream'})},furl=async i=>urls[i]||(urls[i]=URL.createObjectURL(await getF(i)));
const putD=async(q,f,t)=>{const r=await http(`${GF}?co=${D.cur}&${q}`,{method:'POST',headers:{'Content-Type':'application/octet-stream','X-Type':t,...await bearer()},body:f});if(!r.ok)throw await gerr(r)};
const putF=async(i,f)=>{if(f.size>26214400)throw Error('ფაილი 25 MB-ზე დიდია.');const t=okT.test(f.type)?f.type:'application/octet-stream';await putD(`up=${i}&name=${encodeURIComponent(f.name||'file')}`,f,t);return{id:i,type:t,size:f.size}};
const drv=async x=>post(GF,x,await bearer());
async function autoBk(){if(!GD||GD.broken||!['admin','spec'].includes(ROLE)||GD.bk&&Date.now()-new Date(GD.bk)<20*36e5||!D.recs.length)return;try{await putD('bk=1',new Blob([JSON.stringify({app:'shromis-usafrtxoeba',v:1,at:Date.now(),d:{v:1,cos:[{id:D.cur,...JSON.parse(cdat(co()))}],recs:D.recs,cur:D.cur},files:[]})]),'application/json');GD.bk=new Date().toISOString()}catch{}}
'''+net[j:]
net=sub(net,[(",dues:dues().map(x=>[isoD(x.d),x.t])",""),("ROLE=r.role;D.cur=id;","ROLE=r.role;GD=r.drive;D.cur=id;"),("if(ROLE!=='support')mig()}","if(ROLE!=='support'){mig();setTimeout(autoBk,4e3)}}")])
i=ui.index('forgot:()=>auth(');j=ui.index('let au=')
ui=ui[:i]+'''forgot:()=>auth('პაროლის აღდგენა',`<p class="lead">სთხოვე შენი კომპანიის ადმინს აღდგენის ბმული. თუ ადმინი თავად ხარ, მიმართე პროგრამის მთავარ ადმინს.</p><div>${B('au','უკან','login','p')}</div>`),
reg:()=>auth('კომპანიის განაცხადი',`<p class="lead">მთავარი ადმინი განიხილავს და დაგიკავშირდება. შენ გახდები კომპანიის ადმინი და სხვებს თავად მოიწვევ.</p><div class="gr">${coMini()}${ME?.new||ME?'':inp('rn','შენი სახელი, გვარი')+inp('em','შენი მეილი','email')+inp('pw','პაროლი','password','მინიმუმ 10 სიმბოლო. თუ ანგარიში უკვე გაქვს, მისი პაროლი.','','autocomplete="new-password"')}</div><div class="row">${B('register','გაგზავნა','','add')}${B('au','უკან','login')}</div>`),
tok:()=>auth({reset:'ახალი პაროლი',setup:'მთავარი ადმინის ანგარიში',invite:'მოწვევა: '+esc(TOK.n)}[TOK.type],`${TOK.email?`<p>${esc(TOK.email)}</p>`:inp('em','შენი მეილი','email','ამ მეილით შეხვალ პროგრამაში.')}${TOK.type==='reset'||TOK.exists?'':inp('rn','შენი სახელი, გვარი')}${inp('pw',TOK.exists&&TOK.type!=='reset'?'შენი არსებული პაროლი':'პაროლი','password',TOK.exists&&TOK.type!=='reset'?'ამ მეილით ანგარიში უკვე გაქვს.':'მოიფიქრე ახალი, მინიმუმ 10 სიმბოლო.','','autocomplete="new-password"')}<div>${B('accept','გაგრძელება','','p')}</div>`)};
'''+ui[j:]
def rx(p,b):
    global ui;n=len(re.findall(p,ui,re.S));assert n==1,(n,p);ui=re.sub(p,lambda m:b,ui,flags=re.S)
rx(r"async login\(\)\{.*?\},async relogin\(\)\{.*?\},","async login(){await login(gv('em'),$('pw').value);await enter()},async relogin(){await login(ME.email,$('rpw').value);shut();say('გაგრძელდა.');push()},")
ui=sub(ui,[("await api('logout');","try{await http('/auth/v1/logout?scope=local',{method:'POST',headers:await bearer()})}catch{}ses.del();")])
rx(r"async forgot\(\)\{.*?\},\n","")
rx(r"async register\(\)\{.*?\},\n","""async register(){const c=coMiniV();if(!c.n){$('rc-n').focus();return say('ჩაწერე კომპანიის სახელი.')}let n='';if(!ME){const e=gv('em'),p=$('pw').value;n=gv('rn');if(!n){$('rn').focus();return say('ჩაწერე სახელი.')}try{await edge({a:'signup',email:e,pass:p})}catch(x){if(x.code!==409)throw x}await login(e,p)}await api('register',{c,name:n});au='login';go('home');await enter();say('განაცხადი გაიგზავნა.',5e3)},
""")
rx(r"async accept\(\)\{.*?\},\nasync pwd\(\)\{.*?\},","""async accept(){const p=$('pw').value,n=gv('rn');let e=TOK.email||gv('em');if($('rn')&&!n){$('rn').focus();return say('ჩაწერე სახელი.')}if(TOK.type==='reset')await edge({a:'reset',t:TOK.t,pass:p});else if(!TOK.exists)try{await edge({a:'accept',t:TOK.t,email:e,pass:p})}catch(x){if(x.code!==409)throw x}await login(e,p);if(TOK.type!=='reset')await api('join',{t:TOK.t,name:n});au='login';TOK='';history.replaceState(null,'','#home');await enter()},
async pwd(){const p=$('pw').value;if(p.length<10)return say('ახალი პაროლი მინიმუმ 10 სიმბოლო უნდა იყოს.');await login(ME.email,$('po').value);await post('/auth/v1/user',{password:p},await bearer(),'PUT');await http('/auth/v1/logout?scope=others',{method:'POST',headers:await bearer()});draw();say('პაროლი შეიცვალა.')},""")
rx(r"\$\{ROLE==='worker'\?'':`<label class=\"ck\"><input type=\"checkbox\" data-c=\"digest\".*?</label>`\}","")
rx(r"if\(c==='digest'\).*?\.catch\(fail\);","")
ui=sub(ui,[("const dt=v=>v?fd(v)+' '+String(v).slice(11,16):'არასდროს';","const dt=v=>{if(!v)return'არასდროს';const d=new Date(v);return fd(isoD(d))+' '+p2(d.getHours())+':'+p2(d.getMinutes())};"),
("new Date(co().grant.replace(' ','T'))","new Date(co().grant)"),("esc(a.name+', '+a.email)+(+a.verified?'':' (მეილი დაუდასტურებელია)')","esc(a.name+', '+a.email)"),
("+B('role','წვდომის გაუქმება',u.id+':')","+B('rlink','პაროლის აღდგენა',u.id)+B('role','წვდომის გაუქმება',u.id+':')"),
("+B('sst','შეჩერება',c.id+':off')","+(c.adm[0]&&c.adm[0].id!==ME.id?B('srlink','ადმინის პაროლი',c.adm[0].id):'')+B('sst','შეჩერება',c.id+':off')"),
("async uninv(h)","async rlink(u){linkD(await api('resetlink',{co:D.cur,u}),1)},async srlink(u){linkD(await api('s-reset',{u}),1)},async uninv(h)"),
("const AC={","const AC={'reset-link':'შექმნა პაროლის აღდგენის ბმული',"),("იწვევს","იწვევს") if 0 else ("მოვიწვიო მეილით","მოვიწვიო ბმულით"),
("snew dosnew tsave","snew dosnew srlink register accept tsave"),
("'დამტკიცებისთანავე მეილზე მოგივა შეტყობინება.'","'დამტკიცების შემდეგ იმავე მეილითა და პაროლით შემოდი.'"),
("'<p class=\"mut\">ჯერ არც ერთ კომპანიაში არ ხარ.</p>'","`<p class=\"mut\">ჯერ არც ერთ კომპანიაში არ ხარ.</p><div>${B('au','კომპანიის განაცხადი','reg','p')}</div>`"),
("if(!ME||au==='tok')","if(!ME||au==='tok'||au==='reg')"),("say(s==='on'?'კომპანია აქტიურია.'","say(s==='on'?'კომპანია აქტიურია. აცნობე ადმინს, რომ შემოვიდეს.'"),
("TOK={t,...await api('token',{t})}","TOK={t,...await edge({a:'check',t})}"),("ME=r.u;CS=r.cos||[]","ME=r.u;if(ME?.new)ME.name='ახალი';CS=r.cos||[]"),("შექმნისას. უკვე","შექმნისას. უკვე") if 0 else ("setNav('');$('cosel').hidden=true;","setNav('');$('cosel').hidden=true;$('ub').hidden=au!=='login'||!ME;")])
i=ui.index("const linkD=");j=ui.index("const SAFE=")
ui=ui[:i]+'''const linkD=(r,p)=>dlg(`<h2>${p?'პაროლის აღდგენის ბმული':'მოწვევის ბმული მზადაა'}</h2><p>გაუგზავნე ეს ბმული პირადად: მეილით, WhatsApp-ით ან Viber-ით.</p><input id="lk" readonly value="${esc(r.link)}"><p class="mut">ერთჯერადია და ${p?'24 საათი':'7 დღე'} მოქმედებს. ვისაც ბმული აქვს, ის შემოვა, ამიტომ საერთო ჯგუფში ნუ დადებ.</p><div class="row">${B('copy','კოპირება','','p')}${B('x','დახურვა')}</div>`);
'''+ui[j:]
ui=sub(ui,[("<section><h2>რომელი ტაბები გჭირდება?</h2><p class=\"mut\">გამორთული ტაბის","<section class=\"box\"><h2>Google Drive</h2>${GD?`<p>${GD.broken?'<b class=\"bad\">კავშირი გაწყდა. დააკავშირე თავიდან.</b><br>':''}ანგარიში: <b>${esc(GD.email)}</b>. ატვირთული ფაილები და ჩანაწერების ყოველდღიური ასლი ამ Drive-ში, საქაღალდე „safety“-ში ინახება.${GD.bk?' ბოლო ასლი: '+dt(GD.bk)+'.':''}</p>`:'<p>ატვირთული ფაილები შენი კომპანიის Google Drive-ში შეინახება. პროგრამა მხოლოდ თავის შექმნილ ფაილებს ხედავს, დანარჩენს ვერა.</p>'}${ROLE==='admin'?`<div class=\"row\">${B('gd',GD?'თავიდან დაკავშირება':'Google Drive-ის დაკავშირება','',GD&&!GD.broken?'':'p')}${GD?B('gdoff','გათიშვა'):''}</div>`:'<p class=\"mut\">დაკავშირება კომპანიის ადმინს შეუძლია.</p>'}</section><section><h2>რომელი ტაბები გჭირდება?</h2><p class=\"mut\">გამორთული ტაბის"),
("async rlink(u)","async gd(){const st=[...crypto.getRandomValues(new Uint8Array(16))].map(x=>x.toString(16).padStart(2,'0')).join(''),r=await drv({a:'url',co:D.cur,state:st,redirect:location.origin+location.pathname});sessionStorage.setItem('safety-gd',JSON.stringify({st,co:D.cur}));location.href=r.url},async gdoff(v,b){if(!b.dataset.ok){b.dataset.ok=1;b.textContent='ძველი ფაილები აღარ გაიხსნება. გავთიშო?';return}await drv({a:'off',co:D.cur});GD=null;draw()},async rlink(u)"),
("const AC={","const AC={'drive-on':'დააკავშირა Google Drive','drive-off':'გათიშა Google Drive',"),
("const boot=async()=>{const h=location.hash;","const gdBack=async()=>{const q=new URLSearchParams(location.search);if(!q.has('state'))return;history.replaceState(null,'',location.pathname+'#set');let s;try{s=JSON.parse(sessionStorage.getItem('safety-gd'));sessionStorage.removeItem('safety-gd')}catch{}if(!s||s.st!==q.get('state'))return say('დაკავშირება ვერ დადასტურდა. სცადე თავიდან.',6e3);if(!q.get('code'))return say('Google Drive არ დაკავშირდა.',5e3);if(D.cur!==s.co)await loadCo(s.co);await drv({a:'finish',co:s.co,code:q.get('code'),redirect:location.origin+location.pathname});await loadCo(s.co);draw();say('Google Drive დაკავშირებულია.',5e3)};\nconst boot=async()=>{const h=location.hash;"),
("try{await enter()}catch(e){draw();fail(e)}};","try{await enter();await gdBack()}catch(e){draw();fail(e)}};"),
("sz(c.sz)} · ბოლოს","sz(c.sz)}${c.drive?' Drive-ში':c.drive===false?' · Drive-ის კავშირი გაწყდა':' · Drive არ არის დაკავშირებული'} · ბოლოს")])
core=sub(core,[("const g=gaps?.","const g=gaps?.")]) if 0 else core
DX="""const lib=u=>new Promise((ok,no)=>{if(document.querySelector(`script[src="${u}"]`)?.dataset.ok)return ok();const s=document.createElement('script');s.src=u;s.onload=()=>{s.dataset.ok=1;ok()};s.onerror=()=>{s.remove();no(Error('ფაილის სანახავი ვერ ჩაიტვირთა. შეამოწმე ინტერნეტი.'))};document.head.append(s)});
let DXF=null;
const zfix=async b=>{const u=new Uint8Array(await b.arrayBuffer()),v=new DataView(u.buffer),z=new JSZip();let p=0,n=0;while(p+30<=u.length&&v.getUint32(p,true)===0x04034b50){const fl=v.getUint16(p+6,true),me=v.getUint16(p+8,true),cs=v.getUint32(p+18,true),nl=v.getUint16(p+26,true),s=p+30+nl+v.getUint16(p+28,true),nm=new TextDecoder().decode(u.subarray(p+30,p+30+nl));if(fl&8||s+cs>u.length||![0,8].includes(me))throw Error('zip');let d=u.slice(s,s+cs);if(me===8)d=new Uint8Array(await new Response(new Blob([d]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer());z.file(nm,d);n++;p=s+cs}if(!n)throw Error('zip');return z.generateAsync({type:'blob'})};
async function docxV(b,n){DXF=[b,n];dlg(`<div class="row"><b style="flex:1;overflow-wrap:anywhere">${esc(n)}</b>${B('dxdl','ჩამოტვირთვა')}${B('x','დახურვა','','p')}</div><p id="dxs" class="mut" role="status">დოკუმენტი იხსნება…</p><div id="dx"></div>`,'dxd');
try{await lib('jszip.min.js');await lib('docx-preview.min.js');const box=$('dx');if(!box||DXF?.[0]!==b)return;let src=b;try{await JSZip.loadAsync(b)}catch{src=await zfix(b)}const o=document.createElement('div'),st=document.createElement('div');await docx.renderAsync(src,o,st,{className:'dxp',inWrapper:true,useBase64URL:true,renderAltChunks:false,renderComments:false,experimental:true});if(!$('dx')||DXF?.[0]!==b)return;
o.querySelectorAll('iframe,object,embed,script').forEach(x=>x.remove());o.querySelectorAll('a[href]').forEach(x=>{const h=x.getAttribute('href');if(/^https?:/i.test(h)){x.target='_blank';x.rel='noopener noreferrer'}else x.removeAttribute('href')});
box.append(st,o);$('dxs').textContent='Word-ში ოდნავ სხვანაირად შეიძლება ჩანდეს. შესაცვლელად ჩამოტვირთე.';const w=Math.max(...[...o.querySelectorAll('section')].map(x=>x.offsetWidth),1),k=Math.min(1,(box.clientWidth-2)/w);if(k<1)o.style.zoom=k}
catch(e){if($('dxs'))$('dxs').textContent='აქ ვერ გაიხსნა. ჩამოტვირთე და Word-ში გახსენი.'}}
A.dxdl=()=>DXF&&dl(...DXF);
"""
DXT=r"/\.docx$/i.test(N)"
act=sub(act,[("}else{say('ამ ტიპის ფაილი","}else if("+DXT.replace('N','f.name')+"){docxV(await getF(i),f.name)}else{say('ამ ტიპის ფაილი")])
css+='\ndialog.dxd{width:min(1000px,calc(100vw - 12px));padding:12px;background:var(--desk)}#dx{overflow:auto}#dx .dxp-wrapper{background:none;padding:0;color:#000;display:flex;flex-flow:column;align-items:center;gap:14px}#dx section.dxp{background:#fff;color:#000;margin:0;max-width:none}\n'
ui=sub(ui,[("async wfile(i){dl(await getF(i),MY.docs.flatMap(d=>d.files).find(f=>f.id===i).name)}","async wfile(i){const n=MY.docs.flatMap(d=>d.files).find(f=>f.id===i).name,b=await getF(i);"+DXT.replace('N','n')+"?docxV(b,n):dl(b,n)}"),("const SAFE=new Set('go ","const SAFE=new Set('dxdl go ")])
ui=sub(ui,[("<div>${B('au','განაცხადის შევსება','reg','add')}</div>`),","<div>${B('au','განაცხადის შევსება','reg','add')}</div><p class=\"mut\">პროგრამა შრომის უსაფრთხოების საბუთების შესავსებად და შესანახად. <a href=\"privacy.html\" style=\"color:var(--link)\">კონფიდენციალურობა</a></p>`),")])
ui=sub(ui,[("const setNav=h=>{$('nav').innerHTML=h;","const setNav=h=>{$('nav').innerHTML=h;$('ob').hidden=!ME;"),("$('nav').insertAdjacentHTML('afterbegin',SUPN());","$('nav').insertAdjacentHTML('afterbegin',SUPN());$('ob').hidden=false;$('nav').insertAdjacentHTML('beforeend',OUT);"),("<span>${PG[x][0]}</span></a>`).join(''));document","<span>${PG[x][0]}</span></a>`).join('')+OUT);document"),("const setNav=","const OUT='<button type=\"button\" class=\"mo\" data-a=\"logout\">გასვლა</button>';const setNav=")])
css+='\n.mo{display:none}@media(max-width:900px){#ob{display:none!important}.mo{display:flex;margin:18px 10px}}\n'
css+='\n.srow{display:grid;grid-template-columns:auto 1fr;align-items:stretch}.srow .li{min-width:0}.sck{display:flex;align-items:center;padding:0 14px 0 4px;cursor:pointer}.sck input,.sbar input,.xt [type=checkbox]{width:22px;height:22px;min-height:0;margin:0}.sbar{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;min-height:52px;padding:4px}.sbar label{display:flex;gap:10px;align-items:center;cursor:pointer}.xt{overflow:auto;max-height:52vh;border:1px solid var(--line);border-radius:8px}.xt table{border-collapse:collapse;min-width:1120px;width:100%}.xt th{position:sticky;top:0;z-index:1;background:var(--soft);text-align:left;font-size:14px}.xt td,.xt th{padding:6px;border-bottom:1px solid var(--line);vertical-align:top}.xt td:nth-child(3){min-width:190px}.xt td small{display:block;margin-top:4px}.xt td input:not([type=checkbox]){width:100%;min-width:120px;padding:6px}.xt td:nth-child(2) input{min-width:180px!important}.xfoot{position:sticky;bottom:-22px;z-index:2;background:var(--bg);padding:12px 0 22px;margin-bottom:-22px}.xt .x-dup input:not([type=checkbox]){opacity:.65}.xd{margin:10px 0}.xl{max-height:40vh;overflow:auto}.xb{cursor:pointer}\n'
js='"use strict";\n'+data+R(A+'schema.js')+core+'\n'+net+R(A+'docs.js')+act+DX+R(A+'staff.js')+ui
assert 'api.php' not in js, js[js.index('api.php')-100:][:200]
D='site';shutil.rmtree(D,ignore_errors=True);os.makedirs(D)
shutil.copy('privacy.html',D)
for f in os.listdir('lib'):shutil.copy('lib/'+f,D)
open(D+'/app.js','w').write(js);open(D+'/style.css','w').write(css);open(D+'/config.js','w').write(f'self.SAFETY={{url:{SB!r},key:{KEY!r}}};\n');open(D+'/.nojekyll','w').write('')
v=hashlib.sha256((js+css+SB+KEY).encode()).hexdigest()[:10]
open(D+'/index.html','w').write(f'''<!DOCTYPE html>
<html lang="ka"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src data:; connect-src 'self' data: {SB}; base-uri 'none'; form-action 'none'"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><meta name="referrer" content="no-referrer"><title>შრომის უსაფრთხოება</title><link rel="stylesheet" href="style.css?{v}"></head><body>
<header><button type="button" id="mb" data-a="menu" hidden>მენიუ</button><b>შრომის უსაფრთხოება</b><span id="net"></span><select id="cosel" aria-label="კომპანია" hidden></select><button type="button" id="ub" data-a="go" data-v="me" title="ჩემი ანგარიში" hidden></button><button type="button" id="ob" data-a="logout" hidden>გასვლა</button></header>
<div class="lay"><nav id="nav" aria-label="მთავარი მენიუ"></nav><main id="main"></main></div><dialog id="dlg"></dialog><div id="toast" role="status"></div>
<script src="config.js?{v}"></script><script src="app.js?{v}"></script></body></html>
''');print('built',v,len(js))
