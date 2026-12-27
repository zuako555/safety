# ძველი ტაბი „კონტრაქტორები“ ამოღებულია; ბაზაში დარჩენილი ჩანაწერი არაფერს აფუჭებს და არ იკარგება
exec(open('t.py').read().split("setup=sql")[0])
setup=sql("select safety.tok('setup',null,168)")
with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);S=b.new_context(viewport={'width':1100,'height':900},timezone_id='Asia/Tbilisi').new_page();S.on('pageerror',lambda e:er.append(str(e)));E=S.evaluate;w=S.wait_for_timeout
    S.goto(U+'#t-'+setup);S.wait_for_selector('#rn');S.fill('#em','boss@t.ge');S.fill('#rn','მთავარი');S.fill('#pw','superpass1234');S.locator('[data-a=accept]').first.click();w(1500)
    co=E("async()=>{const co=(await api('s-new',{c:{n:'ორგ'},self:true})).id;await ptwAdm({co,on:true});await enter();await loadCo(co);D.recs.push({id:nid(),m:'contr',co,at:Date.now(),n:'ძველი ჩანაწერი',next:iso(1),docs:[]},{id:nid(),m:'contr',co,at:Date.now(),n:'წაშლილი',del:Date.now(),docs:[]},{id:nid(),m:'task',co,at:Date.now(),n:'საქმე',due:iso(2),rep:'',who:''});save();return co}");w(2500)
    ck('old records on server',sql("select count(*) from safety.records where m='contr'"),'2')
    S.goto(U+'#home');S.reload();w(1500);E("c=>loadCo(c).then(draw)",co);w(800)
    H=E("[...document.querySelectorAll('nav a')].map(a=>a.hash.slice(1))");ck('one contractor tab',(H.count('contr'),H.count('ptw'),'permit' in H),(0,1,True))
    for h in H+['contr','contr/new','bin','pack','plan','set','sup']:
        E('h=>{shut();location.hash=h}',h);w(250);ck('opens '+h,len(S.inner_text('#main'))>5)
    E("c=>{location.hash='home'}",co);w(300);ck('dues work',E("dues().some(x=>x.t==='საქმე')"));ck('no contr in tab lists',E("'contr' in GRP||'contr' in M"),False)
    E("()=>{D.recs.find(r=>r.m==='task').n='შეცვლილი';save()}");w(2000);ck('saving still works',sql("select data->>'n' from safety.records where m='task'"),'შეცვლილი');ck('old records kept',sql("select count(*) from safety.records where m='contr' and not gone"),'2')
print('errors',er,'BAD',bad)
