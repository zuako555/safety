# წაშლილების მასობრივი წაშლა. სერვერი მოწმდება პირდაპირ, ეკრანის გვერდის ავლით
import json
exec(open('t.py').read().split("setup=sql")[0])
setup=sql("select safety.tok('setup',null,168)")
with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    def new(w=1200,h=900):
        g=b.new_context(viewport={'width':w,'height':h},accept_downloads=True,timezone_id='Asia/Tbilisi').new_page();g.on('pageerror',lambda e:er.append(str(e)));g.on('dialog',lambda d:d.accept());return g
    def enter(link,name,mail=None):
        g=new();g.goto(link);g.wait_for_selector('#rn');
        if mail:g.fill('#em',mail)
        g.fill('#rn',name);g.fill('#pw','superpass1234');g.locator('[data-a=accept]').first.click();g.wait_for_timeout(1900);return g
    A1=enter(U+'#t-'+setup,'ადმინი','boss@t.ge');E=A1.evaluate;w=A1.wait_for_timeout;c=lambda g,a:g.locator(('dialog ' if g.locator('dialog[open]').count() else '')+f'[data-a="{a}"]').first.click()
    co=E("async()=>{const co=(await api('s-new',{c:{n:'შპს ნიმუში',spec:'ს'},self:true})).id;await ptwAdm({co,on:true});await enter();await loadCo(co);draw();return co}")
    E("""()=>{const f=(id,m,o)=>D.recs.push({id,m,co:D.cur,at:1,log:[],...o}),x={del:Date.now()};for(let i=0;i<230;i++)f('staffx'+String(i).padStart(4,'0'),'staff',{n:'მუშა '+i,job:'მუშა',...x});
    f('staffkeep1','staff',{n:'ცოცხალი'});f('briefdel01','brief',{topic:'წაშლილი',staff:['staffx0000'],date:'2026-12-01',...x});f('brieflive1','brief',{topic:'ცოცხალი',staff:['staffx0001'],date:'2026-12-01'});return push()}""");w(1500)
    E("location.hash='bin'");w(500);ck('bar',A1.locator('#bbar').count(),1);A1.set_viewport_size({'width':412,'height':860});A1.locator('[data-bn]').nth(3).check();ck('one',A1.inner_text('#bbar').count('მონიშნულია 1')>0);A1.screenshot(path='b1.png');A1.check('#ball');w(100)
    ck('all',E('BN.size'),231);c(A1,'bdel');w(200);A1.screenshot(path='b2.png');c(A1,'dobdel');w(300);ck('needs tick',sql("select count(*) from safety.records where gone"),'0');ck('says one stays','1 ჩანაწერი დარჩება' in A1.inner_text('dialog'));A1.check('#bok');c(A1,'dobdel');w(6000);A1.screenshot(path='b3.png')
    ck('server',sql("select string_agg(id,',' order by id) from safety.records where not gone"),'brieflive1,staffkeep1,staffx0001');ck('bin left',A1.locator('[data-bn]').count(),1);A1.check('#ball');c(A1,'bdel');w(200);ck('blocked',A1.locator('dialog [data-a=dobdel]').count(),0);c(A1,'x');A1.reload();A1.wait_for_timeout(1500);ck('after reload',E('D.recs.length'),3)
    ck('restore',E("()=>{A.undel('staffx0001');return !rec('staffx0001').del}"));w(1500);ck('restored on server',sql("select data?'del' from safety.records where id='staffx0001'"),'f');ck('phone width',E('document.documentElement.scrollWidth<=412'))
    E("()=>{D.recs.push({id:'issuedel01',m:'issue',co:D.cur,at:1,log:[],x:'z',del:1});return push()}");w(700);E("draw()");A1.route('**/safety_push',lambda r:r.abort());A1.check('#ball');c(A1,'bdel');A1.check('#bok');c(A1,'dobdel');w(1500);ck('failure is told','არ დასრულებულა' in A1.inner_text('#toast'))
    A1.unroute('**/safety_push');E('push()');w(1500);ck('finishes later',sql("select gone from safety.records where id='issuedel01'"),'t')
    E("()=>{const r=rec('staffx0001');r.del=1;ROLE='spec';location.hash='bin';draw()}");w(300);ck('spec: no kill',A1.locator('#main [data-a=kill]:visible,#bbar').count(),0)
    b.close()
print('errors',er,'BAD',bad)
