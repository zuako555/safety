exec(open('t.py').read().split("setup=sql")[0])
setup=sql("select safety.tok('setup',null,168)")
get=lambda p:urllib.request.urlopen('http://127.0.0.1:9000'+p).read()
with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');g=b.new_context(viewport={'width':1280,'height':900},accept_downloads=True).new_page();g.on('pageerror',lambda e:er.append(str(e)));w=g.wait_for_timeout;E=g.evaluate
    c=lambda a,v=None:g.locator(('dialog ' if g.locator('dialog[open]').count() else '')+f'[data-a="{a}"]'+(f'[data-v="{v}"]' if v is not None else '')).first.click()
    g.goto(U+'#t-'+setup);g.wait_for_selector('#rn');g.fill('#em','boss@t.ge');g.fill('#rn','B');g.fill('#pw','superpass1234');c('accept');w(1300)
    i1=E("async()=>(await api('s-new',{c:{n:'ირაკლი',cnt:'2'},self:true})).id");i2=E("async()=>(await api('s-new',{c:{n:'სხვა კომპანია',cnt:'1'},self:true})).id");E('enter()');w(900)
    sql(f"update safety.settings set v='[\"{i1}\"]' where name='tr'")
    # the main admin gives it to a company from Manage companies -> Tabs
    A="p=>trAdm(p).catch(e=>e.code)";E("i=>loadCo(i).then(draw)",i2);g.goto(U+'#sup');w(900);c('smods',i2);w(600);ck('off by default',g.locator('#smtr').is_checked(),False);g.locator('#smtr').check();g.screenshot(path='x3.png');c('dosm');w(1000)
    ck('turned on',sql(f"select v ? '{i2}' and v ? '{i1}' from safety.settings where name='tr'"),'t');g.goto(U+'#rep');w(1000);ck('buttons appear',g.locator('[data-a=rplg]').count(),4)
    g.goto(U+'#sup');w(700);c('smods',i2);w(500);ck('remembers',g.locator('#smtr').is_checked());g.locator('#smtr').uncheck();c('dosm');w(1000);ck('turned off, other kept',sql("select v from safety.settings where name='tr'"),'["%s"]'%i1)
    ck('bad input',E(A,{'co':i2,'on':'x'}),400);sql("update safety.users set super=false");ck('only main admin',(E(A,{}),E(A,{'co':i2,'on':True})),(403,403));sql("update safety.users set super=true")
    E("i=>loadCo(i).then(draw)",i2);g.goto(U+'#rep');w(900);ck('hidden for others',g.locator('[data-a=rplg]').count(),0)
    T="([co,q])=>bearer().then(h=>post(rpTF,{a:'tr',co,to:'en',q},h)).then(r=>r.t).catch(e=>e.code)"
    ck('server refuses others',E(T,[i2,['ტექსტი']]),403);ck('stranger refused',E("co=>post(rpTF,{a:'tr',co,to:'en',q:['ა']},{}).catch(e=>e.code)",i1)in(401,403))
    E("i=>loadCo(i).then(draw)",i1);w(900);ck('shown for the pilot',g.locator('[data-a=rplg]').count(),4)
    E("()=>{const r=rpGet('cfg');r.c={...rpCfg(),prk:'ხის ყუთების აწყობა'};rpSave(r)}")
    g.fill('#rx-hi-ka','ჩატარდა 4 საუბარი.\nგასასვლელი გათავისუფლდა.');g.fill('#rx-wk-ka','500 ყუთი');g.locator('h1').click();w(700)
    c('rplg','en');w(1200);ck('translated in place',g.input_value('#rx-hi-en'),'EN line 1 [18]\nEN line 2 [24]');ck('one field',g.locator('#rx-hi-ka').count(),0);ck('headings English','HIGHLIGHTS' in g.inner_text('#main') and 'Fatality' in g.inner_text('#main'));g.screenshot(path='x1.png',full_page=True)
    t=E("rpDoc(rpCur())");import re;ck('whole report English',re.findall('[ა-ჰ]+',t.replace('ირაკლი','')),[]);ck('project translated','EN line 1 [18]' in t)
    n=sql("select n from safety.trans_use");c('rplg','ka');w(500);ck('Georgian original back',g.input_value('#rx-hi-ka'),'ჩატარდა 4 საუბარი.\nგასასვლელი გათავისუფლდა.');c('rplg','en');w(700);ck('no second charge',sql("select n from safety.trans_use"),n)
    # hand edit survives; a changed original is flagged and not overwritten silently
    g.fill('#rx-hi-en','My own wording');g.locator('h1').click();w(500);c('rplg','ka');w(300);c('rplg','en');w(500);ck('hand edit kept',g.input_value('#rx-hi-en'),'My own wording');ck('no stale note',g.locator('[data-a=rpretr]').count(),0)
    c('rplg','ka');w(300);g.fill('#rx-hi-ka','ახალი');g.locator('h1').click();w(400);c('rplg','en');w(700);ck('stale flagged',(g.input_value('#rx-hi-en'),g.locator('[data-a=rpretr]').count()),('My own wording',1));c('rpretr');w(1000);ck('retranslated',(g.input_value('#rx-hi-en'),g.locator('[data-a=rpretr]').count()),('EN line 1 [5]',0))
    c('rplg','ru');w(1000);ck('russian',g.input_value('#rx-hi-ru'),'RU line 1 [5]');ck('whole report Russian',re.findall('[ა-ჰ]+',E("rpDoc(rpCur())").replace('ირაკლი','')),[])
    g.reload();w(1800);ck('kept after reload',g.input_value('#rx-hi-ru'),'RU line 1 [5]')
    c('rplg','');w(500);ck('two languages back',(g.locator('#rx-hi-ka').count(),g.input_value('#rx-hi-en')),(1,'EN line 1 [5]'))
    # Google failing: nothing lost, message shown
    get('/trfail?v=1');c('rplg','ka');w(300);g.fill('#rx-lo-ka','ფიცრები');g.locator('h1').click();w(300);E("()=>{const r=rpGet(rpCur());delete r.tr;for(const k in r.tx)delete r.tx[k].ru;rpSave(r)}");c('rplg','ru');w(900);ck('failure message','ვერ თარგმნა' in g.inner_text('#toast'));ck('stays Georgian',g.input_value('#rx-lo-ka'),'ფიცრები');ck('buttons alive',g.locator('[data-a=rplg]').first.is_enabled());get('/trfail?v=0')
    # limit
    sql("update safety.settings set v='10' where name='tr_co'");c('rplg','ru');w(900);ck('limit message','ლიმიტი' in g.inner_text('#toast'));sql("update safety.settings set v='100000' where name='tr_co'")
    c('rplg','ru');w(1000);c('rplock');c('rplock');w(700);ck('locked: no buttons',g.locator('[data-a=rplg]').count(),0);ck('locked stays Russian','Ежемесячный' in E("rpDoc(rpCur())"))
    g.set_viewport_size({'width':390,'height':844});c('rpopen');w(500);ck('phone fits',E('document.documentElement.scrollWidth<=390'));E('scrollTo(0,250)');w(3500);g.screenshot(path='x2.png')
print('FAILED',bad,er)
