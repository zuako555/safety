from playwright.sync_api import sync_playwright as P
import subprocess,json,urllib.request
U='http://127.0.0.1:8090/';er=[];bad=0
def sql(q): return subprocess.check_output(['psql','-h','/tmp','-p','5544','-U','postgres','-d','s','-Atc',q]).decode().strip()
def ck(n,g,w=True):
    global bad;ok=g==w;bad+=not ok;print('OK ' if ok else 'BAD',n,'' if ok else (g,w))
setup=sql("select safety.tok('setup',null,168)")
with P() as p:
    b=p.chromium.launch()
    def new(w=1200,h=900):
        g=b.new_context(viewport={'width':w,'height':h},accept_downloads=True).new_page();g.on('pageerror',lambda e:er.append(str(e)));g.on('console',lambda m:er.append(m.text) if m.type=='error' and 'status of 4' not in m.text else 0);return g
    def c(g,a,v=None): g.locator(('dialog ' if g.locator('dialog[open]').count() else '')+f'[data-a="{a}"]'+(f'[data-v="{v}"]' if v is not None else '')).first.click()
    def go(g,h): g.evaluate('h=>location.hash=h',h);g.wait_for_timeout(300)
    def api(g,a,**k): return g.evaluate("async([a,k])=>{try{const r=await api(a,k);return a==='push'&&r.bad?.length?[r.bad[0].c,r.bad[0].t]:[200,r]}catch(e){return[e.code,e.message]}}",[a,k])
    s=new();s.goto(U+'#t-'+setup);s.wait_for_selector('#rn');s.screenshot(path='1.png');s.fill('#em','Boss@t.ge');s.fill('#rn','მთავარი ადმინი');s.fill('#pw','superpass1234');c(s,'accept');s.wait_for_timeout(1300);ck('setup → super',s.inner_text('#main h1'),'კომპანიების მართვა')
    a=new();a.goto(U);a.wait_for_selector('#em');c(a,'au','reg');a.fill('#rc-n','შპს პირველი');a.select_option('#rc-sect','მშენებლობა');a.fill('#rc-cnt','30');a.fill('#rn','ანა');a.fill('#em','ana@t.ge');a.fill('#pw','anapassword1');c(a,'register');a.wait_for_timeout(1300);ck('waiting',a.inner_text('#main h1'),'განაცხადი განიხილება')
    s.reload();s.wait_for_timeout(1200);go(s,'sup');s.locator('[data-a=sst]',has_text='დამტკიცება').click();s.wait_for_timeout(700)
    c(s,'snew');s.fill('#rc-n','შპს მეორე');s.select_option('#sw','self');c(s,'dosnew');s.wait_for_timeout(1300);go(s,'staff');c(s,'new','staff');s.fill('#f-n','საიდუმლო');c(s,'save');s.wait_for_timeout(900)
    a.reload();a.wait_for_timeout(1000);go(a,'staff');c(a,'new','staff');a.fill('#f-n','გიორგი მუშა');a.fill('#f-job','მტვირთავი');c(a,'save');a.wait_for_timeout(700)
    con=lambda g,e:(go(g,'set'),g.route('https://accounts.google.com/**',lambda r:r.fulfill(status=302,headers={'location':U+'?code=c-'+e+'&state='+__import__('urllib.parse').parse.parse_qs(r.request.url.split('?')[1])['state'][0]})),c(g,'gd'),g.wait_for_timeout(1800))
    ck('no drive → upload refused',a.evaluate("putF('aaaaaaaaaa',new File(['x'],'x.txt')).catch(e=>e.message.slice(0,12))"),'Google Drive')
    con(a,'ana@gmail.com');ck('drive connected',(a.inner_text('#toast')[:12],'ana@gmail.com' in a.inner_text('#main')),('Google Drive',True));a.screenshot(path='3.png');con(s,'boss@gmail.com')
    go(a,'instr');c(a,'new','instr');a.select_option('#f-kind','მტვირთავი');a.fill('#f-who','დ');a.locator('[name=f-staff]').first.check();a.set_input_files('input[data-c=file]','/home/claude/app/ph.png');a.wait_for_selector('#fl-files .file');c(a,'approve');a.wait_for_timeout(1000);a.reload();a.wait_for_timeout(1200);go(a,'instr');ck('approved persisted','დამტკიცებულია' in a.inner_text('#ls'))
    links={};go(a,'users');a.wait_for_timeout(500)
    for e,r in(('spec@t.ge','spec'),('gio@t.ge','worker')):
        c(a,'inv');a.select_option('#ir',r);a.fill('#ie',e)
        if r=='worker':a.select_option('#is',index=1)
        c(a,'doinv');a.wait_for_selector('#lk');links[e]=a.input_value('#lk');c(a,'x');a.wait_for_timeout(500)
    sp=new();sp.goto(links['spec@t.ge']);sp.wait_for_selector('#rn');sp.fill('#rn','სპეც');sp.fill('#pw','specpassword1');c(sp,'accept');sp.wait_for_timeout(1300);ck('spec in',sp.evaluate('ROLE'),'spec')
    w=new(390,800);w.goto(links['gio@t.ge']);w.wait_for_selector('#rn');w.fill('#rn','გიორგი');w.fill('#pw','giopassword12');c(w,'accept');w.wait_for_timeout(1300);w.screenshot(path='2.png')
    c(w,'wopen');w.wait_for_timeout(200);c(w,'wsign');x=w.locator('#cv').bounding_box();w.mouse.move(x['x']+30,x['y']+30);w.mouse.down();w.mouse.move(x['x']+200,x['y']+70,steps=5);w.mouse.up();c(w,'sgok');w.wait_for_timeout(900);ck('worker signed',w.locator('.tag.ok').count(),1)
    c(w,'wrep');w.fill('#wx','კაბელი <img src=x onerror=alert(1)>');w.set_input_files('#wf','/home/claude/app/ph.png');c(w,'dowrep');w.wait_for_timeout(1200)
    for g in(a,sp): g.reload();g.wait_for_timeout(1200);go(g,'issue');g.locator('#ls .lnk').first.click();g.wait_for_timeout(500)
    ck('report photo',a.evaluate("document.querySelector('#fl-files img')?.naturalWidth"),400)
    a.fill('#f-ms','A');sp.fill('#f-ms','B');c(a,'save');a.wait_for_timeout(800);c(sp,'save');sp.wait_for_timeout(1200);sp.locator('#toast [data-a=mine]').click();sp.wait_for_timeout(300);ck('conflict kept mine',sp.input_value('#f-ms'),'B');c(sp,'save');sp.wait_for_timeout(900)
    go(a,'set');a.set_input_files('#restore','/home/claude/app/bk.json');a.wait_for_selector('#ic');c(a,'doimp');a.wait_for_timeout(4000);n=a.evaluate("D.recs.length");a.reload();a.wait_for_timeout(1300);ck('import persisted',a.evaluate("D.recs.length"),n);print('recs',n)
    with a.expect_download() as d:(go(a,'set'),c(a,'backup'))
    c1=a.evaluate('D.cur');c2=s.evaluate('D.cur')
    # security
    for nm,g in(('ana',a),('spec',sp),('worker',w)): ck(nm+' reads company2',api(g,'pull',co=c2)[0],404);ck(nm+' super api',api(g,'s-list')[0],403)
    ck('super reads company1',api(s,'pull',co=c1)[0],404);ck('worker pull',api(w,'pull',co=c1)[0],403);ck('worker push',api(w,'push',co=c1,recs=[])[0],403);ck('push to c2',api(a,'push',co=c2,recs=[])[0],404)
    for q in('users','invite','grant','role','resetlink'): ck('spec '+q,api(sp,q,co=c1,email='q@t.ge',role='admin',u='x')[0],403)
    ck('spec erase',api(sp,'push',co=c1,**{'del':['aaaaaaaa']})[0],403)
    f=sql(f"select id from safety.files where co='{c1}' limit 1");gf="async([co,f])=>{const r=await http(`${GF}?co=${co}&id=${f}`,{headers:await bearer()});return r.status}"
    ck('own file',a.evaluate(gf,[c1,f]),200);ck('super file',s.evaluate(gf,[c1,f]),404);allf=sql(f"select id from safety.files where co='{c1}'").split();ck('worker sees 2 files only',sum(w.evaluate(gf,[c1,x])==200 for x in allf),2);print('files',len(allf))
    ck('upload to other co',a.evaluate("async co=>{const r=await http(`${GF}?co=${co}&up=aaaaaaaaaa&name=x`,{method:'POST',headers:await bearer(),body:'x'});return r.status}",c2),404)
    ck('spec cannot connect',sp.evaluate("co=>drv({a:'url',co,state:'x',redirect:'x'}).catch(e=>e.code)",c1),403);ck('no login drive',a.evaluate("async co=>(await http(`${GF}?co=${co}&id=aaaaaaaa`)).status",c1),403)
    a.evaluate("async()=>{GD.bk=null;await autoBk()}");G=json.load(urllib.request.urlopen('http://127.0.0.1:9000/gd'));ck('files only in own drive',{x[0] for x in G if x[2] and 'ასლი' not in x[1]},{'ana@gmail.com'});print([x[1] for x in G]);k=sql("select v->>'k' from safety.settings where name='bk'")
    def cr(kk):
        r=urllib.request.Request('http://127.0.0.1:9000/functions/v1/safety-drive',json.dumps({'a':'cron','k':kk}).encode(),{'Content-Type':'application/json'})
        try:return json.load(urllib.request.urlopen(r))
        except Exception as e:return getattr(e,'code',str(e))
    ck('cron wrong key',cr('x'),403);sql("update safety.drives set bk='{}',bk_at=null");n=sql('select count(*) from safety.drives');r=cr(k);print('cron',r,n);ck('cron all ok',(r['ok']>0,r['bad']),(True,0));ck('two copies',sql("select min((select count(*) from jsonb_object_keys(bk))) from safety.drives where bk_at is not null"),'2');ck('not again same day',cr(k),{'ok':0,'bad':0});sql("update safety.drives set bk_at=now()-interval '2 days'");m0=json.load(urllib.request.urlopen('http://127.0.0.1:9000/gd'));cr(k);ck('same files updated',len(json.load(urllib.request.urlopen('http://127.0.0.1:9000/gd'))),len(m0));ck('token stored encrypted','R-' in sql("select string_agg(enc,'') from safety.drives"),False)
    for nm,x in(('sig',{'sigs':{'aaaaaaaa':'x" onerror="a'}}),('file',{'files':[{'id':'zzzzzzzz9','name':'a','size':1}]}),('score',{'l':'<b>'}),('mod',{'m':'zz'})): ck('bad '+nm,api(a,'push',co=c1,recs=[{'v':0,'d':{'id':'testtest1','m':'risk',**x}}])[0],400)
    r=[x for x in api(a,'pull',co=c1)[1]['recs'] if x['d'] and x['d'].get('ok')][0];e=dict(r['d']);e['x']='z';ck('edit approved',api(a,'push',co=c1,recs=[{'v':r['v'],'d':e}])[0],409);e=dict(r['d']);e['del']=1;ck('del approved',api(a,'push',co=c1,recs=[{'v':r['v'],'d':e}])[0],409);ck('erase approved',api(a,'push',co=c1,**{'del':[r['id']]})[0],409)
    y=[z for z in api(a,'pull',co=c1)[1]['recs'] if z['d'] and z['d']['m']=='issue'][0];e=dict(y['d']);e['ok']={'by':'ყალბი','at':'2020-01-01'};api(a,'push',co=c1,recs=[{'v':y['v'],'d':e}]);ck('forged approver',sql(f"select data->'ok'->>'by' from safety.records where id='{y['id']}'"),'ანა')
    o=sql(f"select id from safety.records where co='{c1}' and m='brief' limit 1");ck('sign others',api(w,'sign',co=c1,id=o,sig='data:image/png;base64,AAAA')[0],404)
    ck('last admin',api(a,'role',co=c1,u=a.evaluate('ME.id'),role='')[0],400)
    for role in('anon','authenticated'):
        for q in("select * from safety.records","select public.safety_token('{}')","select public.safety_drive('{}')","select * from safety.drives","insert into safety.tokens values('x','setup',null,null,null,null,now())")+(("select public.safety_api('me')",) if role=='anon' else ()):
            r=subprocess.run(['psql','-h','/tmp','-p','5544','-U','postgres','-d','s','-c',f'set role {role}','-c',q],capture_output=True,text=True);ck(f'{role} {q[:36]}','permission denied' in r.stderr)
    ck('setup link reused',a.evaluate("t=>edge({a:'check',t}).catch(e=>e.code)",setup),410)
    ck('invite for other mail',api(w,'join',t=a.evaluate("async c=>(await api('invite',{co:c,email:'zz@t.ge',role:'admin'})).t",c1))[0],403)
    # stop/resume, grant, template, reset
    api(s,'s-status',co=c1,status='off');ck('stopped',api(sp,'pull',co=c1)[0],403);api(s,'s-status',co=c1,status='on')
    api(a,'grant',co=c1,on=1);ck('granted read',api(s,'pull',co=c1)[0],200);ck('granted write',api(s,'push',co=c1,recs=[])[0],403);api(a,'grant',co=c1,on=0);ck('revoked',api(s,'pull',co=c1)[0],404)
    uid=sql("select id from safety.users where email='gio@t.ge'");lk=api(a,'resetlink',co=c1,u=uid)[1]['link'];w2=new();w2.goto(lk);w2.wait_for_selector('#pw');w2.fill('#pw','giopassword99');c(w2,'accept');w2.wait_for_timeout(1300);ck('reset works',w2.evaluate('ROLE'),'worker');ck('reset reuse',w2.evaluate("t=>edge({a:'reset',t,pass:'xxxxxxxxxxxx'}).catch(e=>e.code)",lk.split('#t-')[1]),410)
    go(s,'tpl');s.fill('#tx','ახალი {კომპანია}');c(s,'tsave');s.wait_for_timeout(500);a.reload();a.wait_for_timeout(1200);go(a,'order/new');a.select_option('#f-kind',index=1);ck('template',a.input_value('#f-x'),'ახალი შპს პირველი')
    fid=allf[0];go(a,'set');c(a,'gdoff');c(a,'gdoff');a.wait_for_timeout(700);ck('drive off',a.evaluate(gf,[c1,fid]),409);con(a,'ana@gmail.com');
    a.evaluate("()=>{const s=ses.get();s.exp=0;s.at='dead';localStorage.setItem(SSK,JSON.stringify(s))}");a.reload();a.wait_for_timeout(1300);ck('token refresh',a.evaluate('ROLE'),'admin')
    ov=[]
    for g in(a,s,w2):
        g.set_viewport_size({'width':360,'height':760})
        for h in['home','users','cos','me','sup','tpl','set','risk']:
            go(g,h);x=g.evaluate('document.documentElement.scrollWidth')
            if x>360:ov.append((h,x))
    ck('overflow',ov,[]);c(a,'logout') if 0 else None
print('FAILED',bad,'ERR',er)
