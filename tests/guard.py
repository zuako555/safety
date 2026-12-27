# ინფორმაცია გზაში არ უნდა დაიკარგოს
import json,urllib.request
exec(open('t.py').read().split("setup=sql")[0])
setup=sql("select safety.tok('setup',null,168)")
SIG='data:image/png;base64,AAAA'
with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    def new():
        cx=b.new_context(viewport={'width':1200,'height':900},accept_downloads=True,timezone_id='Asia/Tbilisi');g=cx.new_page();g.on('pageerror',lambda e:er.append(str(e)));g.on('dialog',lambda d:d.accept());return g
    A1=new();E=A1.evaluate;w=A1.wait_for_timeout
    A1.goto(U+'#t-'+setup);A1.wait_for_selector('#rn');A1.fill('#em','boss@t.ge');A1.fill('#rn','მთავარი');A1.fill('#pw','superpass1234');A1.locator('[data-a=accept]').first.click();w(1500)
    co=E("async()=>{const co=(await api('s-new',{c:{n:'ორგ'},self:true})).id;await ptwAdm({co,on:true});await enter();await loadCo(co);draw();return co}")
    t=E("async()=>(await api('invite',{co:D.cur,email:'spec@t.ge',role:'spec',staff:''})).t")
    B1=new();B1.goto(U+'#t-'+t);B1.wait_for_selector('#rn');B1.fill('#rn','სპეც');B1.fill('#pw','superpass1234');B1.locator('[data-a=accept]').first.click();B1.wait_for_timeout(1800);F=B1.evaluate
    q=lambda i,f:sql(f"select data->>'{f}' from safety.records where id='{i}'")
    # 1. ერთი უარყოფილი
    E("()=>{D.recs.push({id:'goodrec001',m:'issue',co:D.cur,at:1,x:'კარგი',log:[]},{id:'badrec0001',m:'issue',co:D.cur,at:1,x:'ცუდი',files:[{id:'nofile0001',name:'x.pdf',size:1,type:'application/pdf'}],log:[]});save()}");w(2000)
    ck('good one saved',q('goodrec001','x'),'კარგი');ck('bad one kept on screen',E("!!rec('badrec0001')"));E("()=>{location.hash='home';draw()}");w(300);ck('home lists it','ცუდი' in A1.inner_text('#main') and 'x.pdf' in A1.inner_text('#main'));ck('header says so','არ შეინახა' in A1.inner_text('#net'));A1.screenshot(path='g1.png')
    ck('not blocking company switch',E('pending()'),False);A1.reload();w(2500);ck('bad one survives reload',E("!!rec('badrec0001')"));E("()=>{const r=rec('badrec0001');r.files=[];save()}");w(1200);ck('fixed and saved',(q('badrec0001','x'),E('Object.keys(BAD).length'),A1.inner_text('#net')),('ცუდი',0,''))
    # 2. ინტერნეტის გარეშე, გვერდი მოკვდა
    A1.context.set_offline(True);E("()=>{D.recs.push({id:'offline001',m:'issue',co:D.cur,at:1,x:'უინტერნეტოდ',log:[]});rec('goodrec001').x='შეცვლილი';save()}");w(900);A1.context.set_offline(False);A1.goto('about:blank');A1.goto(U);w(3000)
    ck('offline work came back and saved',(q('offline001','x'),q('goodrec001','x')),('უინტერნეტოდ','შეცვლილი'));w(300);ck('queue cleaned',E("async()=>await qDo('readonly',s=>s.count())"),0)
    # პასუხი დაიკარგა, სერვერმა კი შეინახა
    E("async()=>{const r={id:'ackrec0001',m:'issue',co:D.cur,at:1,x:'ერთხელ',zz:{b:1,aa:2},log:[]};D.recs.push(r);await api('push',{co:D.cur,recs:[{v:0,d:r}],del:[]});return push()}");w(300);ck('lost answer is not a conflict',(E('LOST.length'),sql("select count(*) from safety.records where id='ackrec0001'")),(0,'1'))
    # 3. ორი ადამიანი
    E("()=>{for(const i of['conf000001','conf000002','conf000003'])D.recs.push({id:i,m:'issue',co:D.cur,at:1,x:'საწყისი',place:'ეზო',log:[]});return push()}");F("()=>pull()")
    F("()=>{rec('conf000001').x='სპეცი';rec('conf000002').x='სპეცი';rec('conf000003').place='სახურავი';return push()}");E("()=>{for(const i of['conf000001','conf000002','conf000003'])rec(i).x='ადმინი';return push()}");w(600)
    ck('different fields merge',(q('conf000003','x'),q('conf000003','place')),('ადმინი','სახურავი'));ck('both real conflicts kept',E("LOST.map(x=>x.id).sort().join()"),'conf000001,conf000002')
    A1.reload();w(2500);E("()=>{location.hash='home';draw()}");w(200);ck('conflicts survive reload',A1.locator('#main [data-a=mine]').count(),2);A1.screenshot(path='g2.png')
    A1.locator('#main [data-a=mine]').first.click();w(400);ck('my text in form',A1.input_value('#f-x'),'ადმინი');A1.locator('[data-a=save]').first.click();w(1200);ck('one left',(E('LOST.length'),sql("select count(*) from safety.records where id like 'conf%' and data->>'x'='ადმინი'")),(1,'2'))
    E("()=>{location.hash='home';draw()}");w(300);A1.locator('#main [data-a=nomine]').click();A1.locator('#main [data-a=nomine]').click();w(300);ck('dismissed',E('LOST.length'),0)
    # 4. ხელმოწერა
    E("()=>{D.recs.push({id:'staffaaa01',m:'staff',co:D.cur,at:1,n:'გიორგი',job:'შემდუღებელი',log:[]},{id:'briefaaa01',m:'brief',co:D.cur,at:1,date:iso(0),kind:'პირველადი',topic:'თემა',staff:['staffaaa01'],sigs:{},log:[]});return push()}");F("()=>pull()")
    F(f"()=>{{rec('briefaaa01').sigs={{staffaaa01:'{SIG}'}};return push()}}");E("()=>{rec('briefaaa01').topic='ახალი თემა';return push()}");w(400);ck('signature and edit both kept',(q('briefaaa01','topic'),SIG in q('briefaaa01','sigs')),('ახალი თემა',True))
    # ღია ფორმა, ამასობაში სხვამ შეცვალა
    E("()=>{location.hash='brief/briefaaa01'}");w(400);F("async()=>{await pull();rec('briefaaa01').who='სპეცი';rec('briefaaa01').sigs.zzzzzzzz='data:image/png;base64,BBBB';return push()}");E('()=>pull()');A1.fill('#f-topic','ფორმიდან');A1.locator('[data-a=save]').first.click();w(1200)
    ck('open form does not overwrite',(q('briefaaa01','topic'),q('briefaaa01','who'),'BBBB' in q('briefaaa01','sigs')),('ფორმიდან','სპეცი',True))
    E("()=>{location.hash='issue/conf000003'}");w(400);F("async()=>{await pull();rec('conf000003').x='სპეცის ახალი';return push()}");E('()=>pull()');A1.fill('#f-x','ჩემი ახალი');A1.locator('[data-a=save]').first.click();w(700);ck('same field asks first',(q('conf000003','x'),A1.input_value('#f-x')),('სპეცის ახალი','ჩემი ახალი'));A1.locator('[data-a=save]').first.click();w(1000);ck('second save goes',q('conf000003','x'),'ჩემი ახალი')
    # 5. დამტკიცებული საბუთი
    E("()=>{location.hash='brief/briefaaa01'}");w(400);E("()=>{for(const f of M.brief.f)if(f[5]&&!(W.r[f[0]]?.length))W.r[f[0]]=f[2]==='date'?iso(0):f[4]?.o?f[4].o[0]:'x';W.r.ok={by:'',at:iso(0)};W.r.apsn=snapOf(W.r);const c=JSON.parse(JSON.stringify(W.r));W=null;D.recs[D.recs.findIndex(r=>r.id===c.id)]=c;return push()}");w(500)
    doc="()=>{const r=rec('briefaaa01');return wS(r,()=>M.brief.doc?M.brief.doc(r):dDef('brief',r))+dBrief([r])}";d1=E(doc);E("()=>{Object.assign(rec('staffaaa01'),{n:'სხვა სახელი',job:'მძღოლი'});return push()}");d2=E(doc);ck('approved doc frozen',(d1==d2,'გიორგი' in d2,'სხვა' in d2),(True,True,False));ck('card itself changed',E("nm('staffaaa01')"),'სხვა სახელი')
    ck('approved saved with names',q('briefaaa01','apsn')!='');E("()=>{rec('staffaaa01').del=Date.now();D.recs=D.recs.filter(r=>r.id!=='staffaaa01');return push()}");w(500);ck('staff in papers cannot vanish',(sql("select gone from safety.records where id='staffaaa01'"),E("!!rec('staffaaa01')")),('f',True))
    # 6. ძველი ვერსია
    E("()=>{location.hash='issue/conf000003'}");w(400);A1.locator('details.log summary').click();A1.locator('[data-a=hist]').click();w(600);A1.screenshot(path='g3.png');A1.locator('dialog [data-a=histv]').last.click();w(300);A1.screenshot(path='g4.png');old=A1.locator('dialog td').nth(1).inner_text();A1.locator('dialog [data-a=histr]').click();w(1200);ck('old version restored',old in (q('conf000003','x'),q('conf000003','place')));ck('spec sees history',F("async()=>(await api('hist',{co:D.cur,id:'conf000003'})).length")>2)
    # 7. კონტრაქტორები საერთო სურათში
    E("async co=>{PT.co=co;await ptq({a:'cfg',depts:[{id:'d1',n:'ტექ'}]});await ptq({a:'inv',role:'dep',dept:'d1',self:true,n:''});await ptq({a:'con',d:{n:'კონტრ-X',pers:'ვ',tel:'5',work:'დემონტაჟი',place:'ეზო',dept:'d1',till:iso(5)}})}",co);cid=sql("select id from safety.ptw_con")
    tk=E("async i=>(await ptq({a:'link',id:i})).t",cid);g=lambda **k:E("p=>fetch(SB+'/rest/v1/rpc/safety_ptw_guest',{method:'POST',headers:{apikey:SK,'Content-Type':'application/json'},body:JSON.stringify({p})}).then(r=>r.json())",{'t':tk,'pin':'1234',**k})
    g(a='open');g(a='w',n='მუშა ერთი',j='შემდ',cert='2030-01-01');g(a='send');wid=sql("select ws->0->>'id' from safety.ptw_con")
    E("async([i,w])=>{await ptq({a:'admit',id:i,docs:['list','cert','risk','plan'],kinds:['hot'],ws:[w]});}",[cid,wid])
    L=sql("select string_agg(x->>'w'||': '||(x->>'x'),' | ') from safety.ptw_con,jsonb_array_elements(log) x");ck('who admitted and briefed',all(x in L for x in('მთავარი: დაუშვა ობიექტზე','მთავარი: ჩაუტარა ინსტრუქტაჟი: მუშა ერთი','კონტრაქტორი: დაამატა მუშა')));ck('briefer on worker',sql("select ws->0->>'bby' from safety.ptw_con"),'მთავარი')
    ck('guest cannot see log','log' in g(a='open')['c'],False)
    sql(f"insert into safety.ptw_per(co,id,con,kind,x,place,f,t,crew,need,st) values('{co}',101,'{cid}','hot','PTWWORK','ეზო',now()-interval '9 hours',now()-interval '1 hour','[]','{{dep,fire}}','run');insert into safety.ptw_per(co,id,con,kind,x,place,f,t,crew,need,st) values('{co}',102,'{cid}','hot','OLDWORK','ეზო',now()-interval '1 hours',now(),'[]','{{dep,fire}}','closed');insert into safety.ptw_photo(co,per,what,data) values('{co}',102,'close','data:image/jpeg;base64,QUFB')")
    E('()=>pxLoad().then(()=>{location.hash="plan";draw()})');w(400);T=A1.inner_text('#main');ck('plan: contract and overdue',('კონტრ-X' in T,'N-101: დრო გავიდა' in T),(True,True));A1.screenshot(path='g5.png');E("()=>{location.hash='home';draw()}");w(200);A1.screenshot(path='g6.png')
    ym=E("isoD(new Date()).slice(0,7)");ck('report',('კონტრ-X' in E("y=>rpDraft('hi',y,rpCfg()).ka",ym)));E("()=>{location.hash='pack'}");w(300);A1.locator('#main [data-a=pack]').click();w(500);ck('inspector pack','OLDWORK' in A1.inner_text('body'));A1.screenshot(path='g7.png');E('shut()')
    E("()=>{location.hash='ptw';draw()}");w(900);E("()=>{PT.b='com';draw()}");w(200);ck('history on card','დაუშვა ობიექტზე' in A1.locator('details[data-ok^=px]').first.inner_text(timeout=2000) or A1.locator('details[data-ok^=px]').count()==1);A1.locator('details[data-ok^=px] summary').first.click();A1.screenshot(path='g8.png')
    sql("select safety.ptw_rem()");sql("select safety.ptw_rem()");ck('overdue tells once',sql("select string_agg(tg,',' order by tg) from safety.ptw_msg where per=101"),'con,dep:d1,fire,hse')
    # 8. ასლი და დაბრუნება
    with A1.expect_download(timeout=15000) as dl: E("A.backup()")
    J=json.load(open(dl.value.path()));ck('backup has contractors',(len(J['ptw']['con']),len(J['ptw']['per']),len(J['ptw']['photo']),'hash' in J['ptw']['con'][0],'pin' in J['ptw']['con'][0]),(1,2,1,False,False));open('bk2.json','w').write(json.dumps(J))
    c2=E("async()=>{const co=(await api('s-new',{c:{n:'მეორე'},self:true})).id;await ptwAdm({co,on:true});await enter();await loadCo(co);location.hash='set';draw();return co}");w(500);m0=sql('select count(*) from safety.ptw_msg');A1.set_input_files('#restore','bk2.json');A1.wait_for_selector('#ic');A1.locator('dialog [data-a=doimp]').click();w(3500)
    ck('restored contractors',(sql(f"select count(*) from safety.ptw_con where co='{c2}'"),sql(f"select count(*) from safety.ptw_per where co='{c2}'"),sql(f"select count(*) from safety.ptw_photo where co='{c2}'"),sql(f"select link from safety.ptw_con where co='{c2}'"),sql('select count(*) from safety.ptw_msg')==m0),('1','2','1','f',True))
    ck('spec cannot import',F("async co=>{try{await post('/rest/v1/rpc/safety_ptw_x',{p:{a:'imp',co,x:{}}},await bearer());return 1}catch(e){return e.code}}",co),403)
    ck('stranger',F("async co=>{const o=[];for(const[f,p]of[['safety_ptw_x',{a:'all',co}],['safety_push',{co,recs:[]}],['safety_hist',{co,id:'x'}]])try{await post('/rest/v1/rpc/'+f,{p},await bearer());o.push(1)}catch(e){o.push(e.code)}return o.join()}",c2),'404,404,404')
    ck('backup rpc closed',F("async co=>{try{await post('/rest/v1/rpc/safety_bk',{p:{co}},await bearer());return 1}catch(e){return e.code}}",co)!=1)
print('errors',er,'BAD',bad)
