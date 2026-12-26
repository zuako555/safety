exec(open('t.py').read().split("setup=sql")[0])
setup=sql("select safety.tok('setup',null,168)")
with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');S=b.new_context(viewport={'width':1100,'height':900},timezone_id='Asia/Tbilisi').new_page();S.on('pageerror',lambda e:er.append(str(e)));S.set_default_timeout(6000);E=S.evaluate
    def c(a,v=None,w=700): S.locator(('dialog ' if S.locator('dialog[open]').count() else '')+f'[data-a="{a}"]'+(f'[data-v="{v}"]' if v is not None else '')).first.click();S.wait_for_timeout(w)
    S.goto(U+'#t-'+setup);S.wait_for_selector('#rn');S.fill('#em','boss@t.ge');S.fill('#rn','მთავარი');S.fill('#pw','superpass1234');c('accept',w=1500)
    i=E("async()=>{const co=(await api('s-new',{c:{n:'ორგ'},self:true})).id;await ptwAdm({co,on:true});await enter();await loadCo(co);PT.co=co;await ptq({a:'cfg',depts:[{id:'d1',n:'ტექნიკური'},{id:'d2',n:'საწყობი'}]});await ptq({a:'inv',role:'dep',dept:'d1',self:true,n:''});for(const n of['ძველი','ახალი'])await ptq({a:'con',d:{n,pers:'ვ',tel:'5',work:'w',place:'p',dept:'d1',till:'2030-01-01'}});return co}")
    old=sql("select id from safety.ptw_con where data->>'n'='ძველი'");new=sql("select id from safety.ptw_con where data->>'n'='ახალი'")
    sql(f"insert into safety.ptw_per(co,id,con,kind,x,place,f,t,crew,need,st) values('{i}',101,'{old}','gen','x','p',now(),now()+interval '1 hour','[]','{{dep}}','closed');insert into safety.ptw_photo(co,per,what,data) values('{i}',101,'end','x');update safety.ptw_con set link=false,why='დასრულდა' where id='{old}'")
    S.goto(U+'#ptw');S.wait_for_timeout(800);E("PT.b='com';ptLoad().then(()=>{PT.b='com';draw()})");S.wait_for_timeout(500)
    main="[...document.querySelectorAll('.pts .ptc h3')].map(x=>x.textContent)";ck('main list only active',E(main),['ახალი']);ck('archive folded',(S.locator('details[data-ptarc] summary').inner_text(),S.locator('details[data-ptarc] .ptc').first.is_visible()),('არქივი (1)',False))
    S.click('details[data-ptarc] summary');S.wait_for_timeout(200);E('draw()');ck('stays open on refresh',S.locator('details[data-ptarc] .ptc').first.is_visible());S.screenshot(path='pd1.png')
    ck('no delete on active',S.locator(f'[data-a=ptdel][data-v="{new}"]').count(),0);J="id=>post('/rest/v1/rpc/safety_ptw_del',{p:{co:PT.co,id}},{Authorization:'Bearer '+ses.get().at}).then(()=>200).catch(e=>e.code)"
    J="async id=>post('/rest/v1/rpc/safety_ptw_del',{p:{co:PT.co,id}},await bearer()).then(()=>200).catch(e=>e.code)";ck('server refuses active',E(J,new),409)
    sql(f"update safety.ptw_per set st='stop' where con='{old}'");ck('server refuses open permit',E(J,old),409);E('ptLoad().then(draw)');S.wait_for_timeout(400);E("PT.b='com';draw()");ck('open permit keeps it in main list',len(E(main)),2);sql(f"update safety.ptw_per set st='closed' where con='{old}'")
    sql("update safety.members set role='spec'");ck('only admin deletes',E(J,old),403);sql("update safety.members set role='admin'");E("ptLoad().then(()=>{PT.b='com';draw()})");S.wait_for_timeout(500)
    c('ptdel',old);c('ptok');ck('needs tick','მონიშნე' in S.inner_text('#pter'));S.screenshot(path='pd2.png');S.check('#ptdk');c('ptok');ck('gone with permits and photos',sql("select (select count(*) from safety.ptw_con)||' '||(select count(*) from safety.ptw_per)||' '||(select count(*) from safety.ptw_photo)"),'1 0 0');ck('logged',sql("select count(*) from safety.audit where act='ptw-del'"),'1')
    c('ptb','adm');c('ptdd','d1');ck('says who blocks',('მთავარი' in S.inner_text('dialog'),'ახალი' in S.inner_text('dialog')),(True,True));S.screenshot(path='pd3.png');c('x');c('ptdd','d2',w=1800);ck('free one deletes',E("PT.d.depts.map(x=>x.n)"),['ტექნიკური'])
print('errors',er,'BAD',bad)
