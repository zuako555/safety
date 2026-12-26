exec(open('t.py').read().split("setup=sql")[0])
import json,base64
setup=sql("select safety.tok('setup',null,168)")
sql("""update safety.settings set v=v||'{"pub":"BAAA"}' where name='push'""")
FAKE="""()=>{const N={permission:'default'};Object.defineProperty(Notification,'permission',{get:()=>window.__perm||'default'});Notification.requestPermission=async()=>window.__perm=window.__ans||'granted';let s=null;const mk=e=>({endpoint:e,options:{},getKey:k=>new Uint8Array(k==='auth'?16:65).fill(4).buffer,unsubscribe:async()=>{s=null;localStorage.removeItem('fk');return true}});PushManager.prototype.subscribe=async()=>{localStorage.setItem('fk','1');return s=mk('https://fcm.googleapis.com/fcm/send/dev1')};PushManager.prototype.getSubscription=async()=>s||(localStorage.getItem('fk')?s=mk('https://fcm.googleapis.com/fcm/send/dev1'):null);if(localStorage.getItem('fk'))window.__perm='granted'}"""
with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    def new(ctx=None,**k):
        x=ctx or b.new_context(viewport={'width':390,'height':844},timezone_id='Asia/Tbilisi',**k);x.grant_permissions(['notifications'],origin=U.rstrip('/').split('/#')[0]) if not ctx else 0;x.add_init_script('('+FAKE+')()') if not ctx else 0
        g=x.new_page();g.on('pageerror',lambda e:er.append(str(e)));g.on('console',lambda m:er.append(m.text) if m.type=='error' and 'status of 4' not in m.text else 0);g.set_default_timeout(6000);return g
    def c(g,a,v=None,w=800): g.locator(('dialog ' if g.locator('dialog[open]').count() else '')+f'[data-a="{a}"]'+(f'[data-v="{v}"]' if v is not None else '')).first.click();g.wait_for_timeout(w)
    S=new();S.goto(U+'#t-'+setup);S.wait_for_selector('#rn');S.fill('#em','boss@t.ge');S.fill('#rn','მთავარი');S.fill('#pw','superpass1234');c(S,'accept',w=1500);E=S.evaluate
    i1=E("async()=>(await api('s-new',{c:{n:'ორგ 1'},self:true})).id");i2=E("async()=>(await api('s-new',{c:{n:'ორგ 2'},self:true})).id");E("async a=>{for(const co of a)await ptwAdm({co,on:true});await enter();await loadCo(a[0])}",[i1,i2])
    ck('no service worker before switching on',E("navigator.serviceWorker.getRegistrations().then(r=>r.length)"),0)
    S.goto(U+'#ptw');S.wait_for_timeout(900);ck('bar offered',S.locator('[data-a=ptpe]').inner_text(),'შეტყობინებების ჩართვა');S.screenshot(path='pp1.png');c(S,'ptpe',w=1500)
    ck('on',S.locator('[data-a=ptpt]').count(),1);S.screenshot(path='pp2.png');ck('device saved',sql("select count(*)||max(e) from safety.ptw_sub"),'1https://fcm.googleapis.com/fcm/send/dev1');ck('test queued',sql("select t from safety.ptw_msg"),'safety: შეტყობინება მუშაობს')
    ck('sw active',E("navigator.serviceWorker.ready.then(r=>r.active.scriptURL.split('/').pop())"),'sw.js');S.reload();S.wait_for_timeout(4200);ck('stays on after reload',S.locator('[data-a=ptpt]').count(),1)
    # contractor + permit in org 2, click a notification while org 1 is open
    d=E("async co=>{const o=PT.co;PT.co=co;await ptq({a:'cfg',depts:[{id:'d1',n:'ტექნიკური'}]});const t=(await ptq({a:'con',d:{n:'შპს ა',pers:'ვ',tel:'5',work:'w',place:'p',dept:'d1',till:'2030-01-01'}})).t;PT.co=o;return t}",i2)
    G=new();G.goto(U+'#k-'+d);G.wait_for_selector('#gp2');G.fill('#gp','4321');G.fill('#gp2','4321');c(G,'ptpin');c(G,'ptpe',w=1500);ck('contractor device saved',sql("select count(*) from safety.ptw_sub where con is not null"),'1');ck('contractor on',G.locator('[data-a=ptpt]').count(),1);G.screenshot(path='pp3.png')
    ck('link kept on device',G.evaluate("async()=>(await(await(await caches.open('safety-push')).match(new URL('__k/'+PT.d.c.id,location.href.split('#')[0]).href)).text())"),U+'#k-'+d)
    ck('bad PIN cannot subscribe',G.evaluate("post('/rest/v1/rpc/safety_ptw_sub',{p:{op:'add',t:PT.g.t,pin:'0000',e:'x'}}).then(r=>r.err)"),'PIN კოდი არასწორია.')
    ck('foreign address refused',G.evaluate("ptpQ({op:'add',e:'https://evil.example/x',k:'A'.repeat(87),s:'A'.repeat(22)}).catch(e=>e.code)"),400)
    con=sql("select id from safety.ptw_con");sql(f"""update safety.ptw_con set adm=true;insert into safety.ptw_per(co,id,con,kind,x,place,f,t,crew,need,st,log) values('{i2}',101,'{con}','height','კოჭი','p',now(),now()+interval '3 hours','[]','{{dep,hse}}','wait','[]')""")
    # real service worker shows it
    q=S.context.new_cdp_session(S);reg={};q.on('ServiceWorker.workerRegistrationUpdated',lambda e:[reg.update(id=r['registrationId']) for r in e['registrations']]);q.send('ServiceWorker.enable');S.wait_for_timeout(500)
    q.send('ServiceWorker.deliverPushMessage',{'origin':U.split('/#')[0].rstrip('/'),'registrationId':reg['id'],'data':json.dumps({'t':'ახალი ნებართვა N-101','b':'ტექსტი','g':'p1','u':f'n-{i2}-101'})});S.wait_for_timeout(900)
    ck('shown by phone',E("navigator.serviceWorker.ready.then(r=>r.getNotifications()).then(l=>l.map(n=>[n.title,n.body,n.data.u]))"),[['ახალი ნებართვა N-101','ტექსტი',f'n-{i2}-101']])
    E("u=>navigator.serviceWorker.dispatchEvent(new MessageEvent('message',{data:{ptw:u}}))",f'n-{i2}-101');S.wait_for_timeout(1500);ck('open app jumps to card',(S.locator('dialog[open]').count() and 'N-101' in S.inner_text('dialog'),E('D.cur')),(True,i2));S.screenshot(path='pp4.png')
    T=new(S.context) if 0 else S.context.new_page();T.goto(U+f'#n-{i2}-101');T.wait_for_timeout(2500);ck('closed app opens card',T.locator('dialog[open]').count() and 'N-101' in T.inner_text('dialog'));ck('clean address',T.evaluate('location.hash'),'#ptw')
    T.goto(U+f'#n-{i1}-999');T.reload();T.wait_for_timeout(2000);ck('missing permit is calm',T.locator('h1').inner_text(),'კონტრაქტორის ნებართვები');T.close()
    c(S,'x');c(S,'ptpx');ck('off removes device',sql("select count(*) from safety.ptw_sub where u is not null"),'0');c(S,'ptpe',w=1200);S.wait_for_timeout(300);E("A.logout()");S.wait_for_timeout(1500);ck('logout removes device',sql("select count(*) from safety.ptw_sub where u is not null"),'0')
    I=b.new_context(viewport={'width':390,'height':844},user_agent='Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 Version/18.0 Mobile/15E148 Safari/604.1').new_page();I.goto(U+'#k-'+d);I.wait_for_selector('#gp');I.fill('#gp','4321');c(I,'ptpin');ck('iphone gets steps',I.locator('[data-a=ptpe]').inner_text(),'როგორ ჩავრთო?');c(I,'ptpe');ck('five steps',I.locator('dialog li').count(),5);I.screenshot(path='pp5.png')
    ck('phone width',I.evaluate('document.documentElement.scrollWidth<=390'))
print('errors',er,'BAD',bad)
