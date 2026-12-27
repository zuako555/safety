import re,secrets,os,zipfile,shutil
A='/home/claude/app/';R=lambda p:open(p).read()
def sub(s,L):
    for a,b in L:
        assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
    return s
h=R(A+'head.html');css=h[h.index('<style>')+7:h.index('</style>')]
css+='''#net{font-size:14px}#net.nb{background:#ffcc00;color:#10202f;padding:4px 10px;border-radius:4px}[hidden]{display:none!important}.au{max-width:560px}hr{width:100%;border:0;border-top:1px solid var(--line)}.nums{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));background:var(--soft);border-radius:8px}.nums div{padding:14px 18px}.nums b{display:block;font-size:34px;line-height:1.1}.dx{background:var(--soft);padding:16px;border-radius:8px;max-height:50vh;overflow:auto}.call{min-height:84px;background:var(--soft);font-weight:600;text-decoration:none}.call svg{width:48px;height:48px}main .ok:not(.tag){color:var(--ok)}
@media(max-width:900px){#mb[hidden]{display:none!important}header #ub{padding:8px}}'''
core=R(A+'core.js');L=core.split('\n')
def line(p):
    x=[i for i,l in enumerate(L) if l.startswith(p)];assert len(x)==1,(p,x);return x[0]
for p in('const idb=','const openDb=','const bc=','let saving=','const save=','const getF='): L[line(p)]=''
core='\n'.join(L)
core=sub(core,[("const draw=()=>{","const drawApp=()=>{"),("ro=!!r.ok,sec","ro=!!r.ok||RO()||MED(m)&&noMed(),sec"),("ro?B('unlock','გახსნა ჩასასწორებლად')","r.ok&&!RO()&&mayOk(m)?B('unlock','გახსნა ჩასასწორებლად'):ro?''"),
("by:co().spec||co().dir||'პასუხისმგებელი პირი'","by:ME.name"),("||!(co().hide||{})[m]","||!(co().hide||{})[m]&&!(co().mods||[]).includes(m)"),
("['cos','set','bin'].map(k=>ni","SYS().map(k=>ni"),("k=D.ch>15||D.bk&&Date.now()-D.bk>7*DAY||!D.bk&&D.ch>5","k=false")])
core=re.sub(r"(const lg=a=>r\.log\.push\(\{t:[^}]*?),a\}\)",r"\1,a:a+' · '+ME.name})",core);assert "ME.name})" in core
act=R(A+'act.js');act=act[:act.index("bc&&(bc.onmessage")]
i=act.index('async function backup(){');j=act.index('async function addFiles');k=act.index('const signPad=')
imp='''async function backup(){if(pending())await push();say('ვამზადებ ასლს…',6e4);const ids=[...new Set(D.recs.flatMap(r=>[...(r.files||[]),...(r.after||[])].map(f=>f.id)))],parts=['{"app":"shromis-usafrtxoeba","v":1,"at":'+Date.now()+',"d":'+JSON.stringify({v:1,cos:[JSON.parse(cdat(co()))].map(c=>({id:D.cur,...c})),recs:D.recs,cur:D.cur})+',"ptw":'+JSON.stringify(PT.cos.some(x=>x.id===D.cur)?await pxGet(D.cur,1):null)+',"files":['];let n=0,bad=0;for(const i of ids)try{const b=await getF(i);parts.push((n++?',':'')+JSON.stringify({id:i,type:b.type,b:await b64(b)}))}catch{bad++}parts.push(']}');dl(new Blob(parts,{type:'application/json'}),`უსაფრთხოება ${co().n} ${iso(0)}.json`);say(bad?`ასლი ჩამოიტვირთა, მაგრამ ${bad} ფაილი ვერ ჩაჯდა.`:'ასლი ჩამოიტვირთა.',6e3)}
async function restore(file){let j;try{j=JSON.parse(await file.text());if(j.app!=='shromis-usafrtxoeba'||!Array.isArray(j.d?.cos)||!Array.isArray(j.d?.recs))throw 0}catch{return say('ეს ამ პროგრამის ასლი არ არის.',5e3)}
dlg(`<h2>გადმოტანა</h2><p>ჩანაწერები დაემატება კომპანიას: <b>${esc(co().n)}</b>. არსებული არ წაიშლება.</p><div class="f"><label class="lb" for="ic">რომელი კომპანია გადმოვიტანო ფაილიდან?</label><select id="ic">${j.d.cos.map(c=>`<option value="${esc(c.id)}">${esc(c.n)} (${j.d.recs.filter(r=>r.co===c.id).length} ჩანაწერი)</option>`).join('')}</select></div><label class="ck"><input type="checkbox" id="icc" checked> კომპანიის მონაცემები და ტესტის პასუხებიც</label><div class="row">${B('doimp','გადმოტანა','','p')}${B('x','გაუქმება')}</div>`);
A.doimp=async()=>{const ci=$('ic').value,rs=j.d.recs.filter(r=>r.co===ci),cc=$('icc').checked;if(D.imp?.has(j.at+ci))return say('ეს ასლი უკვე გადმოტანილია.');const mp={};let s=JSON.stringify(rs);for(const r of rs){mp[r.id]=nid();for(const f of [...(r.files||[]),...(r.after||[])])mp[f.id]=nid()}s=s.replace(/"([a-z0-9]{8,40})"/g,(m,i)=>Object.hasOwn(mp,i)?`"${mp[i]}"`:m);const nw=JSON.parse(s),fs=(j.files||[]).filter(f=>mp[f.id]);const up=new Set;let n=0;for(const f of fs){say(`ფაილები: ${++n} / ${fs.length}`,6e4);const b=await(await fetch(`data:application/octet-stream;base64,${f.b}`)).blob();await putF(mp[f.id],new File([b],'f'));up.add(mp[f.id])}
for(const r of nw){r.co=D.cur;for(const k of['files','after'])if(r[k])r[k]=r[k].filter(f=>up.has(f.id));D.recs.push(r)}if(cc){const o=j.d.cos.find(c=>c.id===ci),c=co();for(const k of CK)if(o[k]!==undefined&&o[k]!==''&&(k!=='n'))c[k]=o[k]}(D.imp=D.imp||new Set).add(j.at+ci);shut();await push();let pn=0;if(j.ptw?.con?.length&&ROLE==='admin'){pn=(await post('/rest/v1/rpc/safety_ptw_x',{p:{a:'imp',co:D.cur,x:j.ptw}},await bearer())).con;await pxLoad();PT.d=null}draw();say(`გადმოვიდა ${nw.length} ჩანაწერი, ${fs.length} ფაილი${pn?` და ${pn} კონტრაქტორი`:''}.`,6e3)}}
'''
add=act[j:k];add=re.sub(r"try\{await idb\('files'.*?\}catch\{say\(.*?\);break\}","let t;try{say('ფაილი იტვირთება…',6e4);t=await putF(i,f);say('ფაილი აიტვირთა.')}catch(e){say(esc(f.name)+': '+esc(e.message),7e3);break}",add,flags=re.S);assert 'putF(i,f)' in add and 'idb' not in add
add=add.replace("type:f.type,size:f.size","type:t.type,size:t.size")
act=act[:i]+imp+add+act[k:];assert 'idb(' not in act and 'localStorage' not in act
data=sub(R(A+'data.js'),[("const insText=n=>INS[n]?IBASE(n,...INS[n]):'';","const insText=n=>TP.instr?.[n]||(INS[n]?IBASE(n,...INS[n]):'');")])
js='"use strict";\n'+data+R(A+'schema.js')+core+'\n'+R('src/net.js')+R(A+'docs.js')+act+R('src/ui.js')
D='dist';shutil.rmtree(D,ignore_errors=True);os.makedirs(D)
open(D+'/app.js','w').write(js);open(D+'/style.css','w').write(css)
key=os.environ.get('KEY') or secrets.token_hex(8)
for f in('api.php','lib.php','cron.php','index.php','.htaccess','.user.ini'): shutil.copy(f,D)
open(D+'/install.php','w').write(R('install.php').replace('@@KEY@@',key));open(D+'/KEY','w').write(key)
print('key',key,len(js))
