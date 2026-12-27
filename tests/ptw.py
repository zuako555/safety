exec(open('t.py').read().split("setup=sql")[0])
setup=sql("select safety.tok('setup',null,168)")
with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    def new(w=1280,h=900):
        g=b.new_context(viewport={'width':w,'height':h},timezone_id='Asia/Tbilisi').new_page();g.on('pageerror',lambda e:er.append(str(e)));g.on('console',lambda m:er.append(m.text) if m.type=='error' and 'status of 4' not in m.text else 0);g.set_default_timeout(6000);return g
    def c(g,a,v=None,w=700): g.locator(('dialog ' if g.locator('dialog[open]').count() else '')+f'[data-a="{a}"]'+(f'[data-v="{v}"]' if v is not None else '')).first.click();g.wait_for_timeout(w)
    lk=lambda g:g.input_value('#lk')
    S=new();S.goto(U+'#t-'+setup);S.wait_for_selector('#rn');S.fill('#em','boss@t.ge');S.fill('#rn','მთავარი');S.fill('#pw','superpass1234');c(S,'accept',w=1500)
    E=S.evaluate;i1=E("async()=>(await api('s-new',{c:{n:'დიდი ორგანიზაცია'},self:true})).id");i2=E("async()=>(await api('s-new',{c:{n:'სხვა'},self:true})).id");E('enter()');S.wait_for_timeout(900)
    E("i=>loadCo(i).then(draw)",i1);S.goto(U+'#home');S.wait_for_timeout(500)
    ck('off by default: no tab',S.locator('nav a[href="#ptw"]').count(),0);ck('off: server refuses',E("co=>{PT.co=co;return ptq({a:'load'}).catch(e=>e.code)}",i1),403)
    S.goto(U+'#sup');S.wait_for_timeout(800);c(S,'smods',i1);S.check('#smpw');c(S,'dosm',w=1500);S.goto(U+'#ptw');S.wait_for_timeout(1000)
    ck('tab right after permits',E("()=>{const l=[...document.querySelectorAll('nav a')].map(a=>a.hash);return l[l.indexOf('#permit')+1]}"),'#ptw')
    ck('opens on setup',S.locator('#ptdn').count(),1)
    for n in('ტექნიკური','საწყობი'): S.fill('#ptdn',n);c(S,'ptda')
    d1,d2=E("PT.d.depts.map(x=>x.id)")
    def inv(n,r):
        E('A.ptinv()');S.wait_for_timeout(200);S.fill('#pi-n',n);S.select_option('#pi-r',r);c(S,'ptok');u=lk(S);c(S,'x');return u
    U1=inv('გიორგი','dep:'+d1);U2=inv('ირაკლი','fire');U3=inv('ნინო','com');U4=inv('მარიამ','dep:'+d2);S.screenshot(path='p_adm.png',full_page=True)
    def join(u,e):
        g=new();g.goto(u);g.wait_for_selector('#em');g.fill('#em',e);g.fill('#pw','password1234');c(g,'ptacc',w=2000);return g
    T=join(U1,'dep@t.ge');F=join(U2,'fire@t.ge');N=join(U3,'com@t.ge');M=join(U4,'dep2@t.ge')
    ck('dep sees only board',(T.locator('nav a').all_inner_texts(),'ტექნიკური' in T.inner_text('#main')),(['კონტრაქტორის ნებართვები','კომპანიები','ჩემი ანგარიში'],True))
    ck('invite single use',T.evaluate("t=>ptq({a:'accept',t}).catch(e=>e.code)",U1.split('#p-')[1]),410)
    ck('board user cannot read company',T.evaluate("co=>api('pull',{co}).catch(e=>e.code)",i1),404)
    ck('dep cannot configure or add',T.evaluate("d=>Promise.all([ptq({a:'cfg',depts:[]}),ptq({a:'con',d:{}}),ptq({a:'inv',role:'fire',n:'x'})].map(x=>x.catch(e=>e.code)))",d1),[403,403,403])
    # contractor
    c(N,'ptcon','');
    for k,v in dict(n='შპს მონტაჟი <b>',pers='ვახო',tel='555',safe='თეა',work='კარკასის შედუღება',place='საწყობი 2').items():N.fill('#pc-'+k,v)
    N.select_option('#pc-dept',d1);c(N,'ptok');K=lk(N);c(N,'x');ck('com does not see workers',N.evaluate("'ws' in PT.d.cons[0]"),False)
    ck('fire sees no contractors',F.evaluate("ptLoad().then(()=>PT.d.cons.length)"),0);ck('other dep sees none',M.evaluate("ptLoad().then(()=>PT.d.cons.length)"),0)
    G=new(390,844);G.goto(K);G.wait_for_selector('#gp2');G.screenshot(path='p_pin.png');G.fill('#gp','4321');G.fill('#gp2','4321');c(G,'ptpin')
    ck('guest page has no menu',G.locator('nav a').count(),0);cid=sql("select id from safety.ptw_con")
    Q="p=>ptg(p).then(()=>200).catch(e=>e.code+' '+e.message)"
    ck('permit before admission',G.evaluate(Q,{'a':'per'})[:3],'403')
    for n,d in(('ზაზა','2030-01-01'),('ლაშა','2020-01-01'),('რატი','2030-01-01')): c(G,'ptgw','');G.fill('#gw-n',n);G.fill('#gw-j','შემდუღებელი');G.fill('#gw-c',d);c(G,'ptok')
    c(G,'ptgs');E("ptLoad().then(()=>{PT.b='hse';draw()})");S.wait_for_timeout(500)
    ws=G.evaluate("PT.d.c.ws.map(w=>w.id)");c(S,'ptadm');S.check('input[name=ptk][value=hot]');S.check(f'input[value="{ws[0]}"]');S.check(f'input[value="{ws[1]}"]');c(S,'ptok');ck('needs papers','ოთხივე' in S.inner_text('#pter'))
    for x in('list','cert','risk','plan'):S.check(f'input[name=ptd][value={x}]')
    S.screenshot(path='p_adm2.png');c(S,'ptok');c(G,'ptgr')
    # request
    c(G,'ptgn','');G.fill('#gn-x','კოჭის შედუღება');ck('only allowed kinds',G.locator('#gn-k option').all_inner_texts(),['ცეცხლითი (შედუღება, ჭრა)','სხვა სამუშაო']);ck('expired and unbriefed blocked',[G.locator(f'input[value="{w}"]').is_disabled() for w in ws],[False,True,True]);G.check(f'input[value="{ws[0]}"]')
    open('/tmp/x.png','wb').write(G.screenshot());G.set_input_files('#ptph','/tmp/x.png');c(G,'ptok');ck('checklist enforced','ყველა პუნქტი' in G.inner_text('#pter'))
    for x in G.locator('input[name=gck]').all():x.check()
    c(G,'ptok',w=1500);ck('requested',G.locator('.ptc').count(),1);G.screenshot(path='p_g.png',full_page=True)
    ck('cannot start early',G.evaluate(Q,{'a':'start','id':101})[:3],'409');ck('guest cannot approve',G.evaluate("post('/rest/v1/rpc/safety_ptw',{p:{a:'ap',id:101,role:'dep'}}).then(()=>200).catch(e=>e.code)")!=200)
    J="p=>ptq(p).then(()=>200).catch(e=>e.code)"
    ck('wrong people refused',(M.evaluate(J,{'a':'ap','id':101,'role':'dep','seen':True}),T.evaluate(J,{'a':'ap','id':101,'role':'fire','seen':True}),E(J,{'a':'ap','id':101,'role':'dep','seen':True}),E(J,{'a':'ap','id':101,'role':'hse','seen':True})),(403,403,403,403))
    R=lambda g:(g.evaluate("ptLoad().then(draw)"),g.wait_for_timeout(300))
    R(T);R(F);T.screenshot(path='p_dep.png');c(T,'ptap');c(T,'ptok');ck('must have seen site','ადგილი უნდა ნახო' in T.inner_text('#pter'));T.check('#ptsn');c(T,'ptok')
    c(F,'ptret');F.fill('#ptno','ცეცხლმაქრი შორსაა');c(F,'ptok');c(G,'ptgr');c(G,'ptgn','101')
    for x in G.locator('input[name=gck]').all():x.check()
    c(G,'ptok');ck('resend clears approvals',sql("select st||ap::text from safety.ptw_per"),'wait{}')
    for g in(T,F):R(g);c(g,'ptap');g.check('#ptsn');c(g,'ptok')
    ck('approved',sql("select st from safety.ptw_per"),'ok');c(G,'ptgr');c(G,'ptgo');ck('running',sql("select st from safety.ptw_per"),'run')
    R(S);c(S,'ptstop');S.fill('#ptno','ქარი');c(S,'ptok');ck('stopped guest cannot finish',G.evaluate(Q,{'a':'fin','id':101,'seen':True})[:3],'409');c(S,'ptresume');S.screenshot(path='p_hse.png',full_page=True)
    c(G,'ptgr');c(G,'ptgall');c(G,'ptok');c(G,'ptgf');G.check('#ptsn');G.set_input_files('#ptph','/tmp/x.png');c(G,'ptok',w=1200)
    ck('link still alive until check',sql("select link from safety.ptw_con"),'t');ck('dep cannot close hot',T.evaluate(J,{'a':'close','id':101,'seen':True}),403)
    R(F);c(F,'ptv');F.wait_for_timeout(600);ck('photo visible to fire',F.evaluate("[...document.querySelectorAll('.ptph img')].every(i=>i.naturalWidth>0)"));F.screenshot(path='p_card.png');c(F,'x');c(F,'ptclose');F.check('#ptsn');c(F,'ptok');ck('link ended',sql("select link||why from safety.ptw_con")[:5],'false')
    G.reload();G.wait_for_timeout(900);ck('guest sees cancelled',G.inner_text('h1'),'წვდომა გაუქმებულია');ck('no writes after end',G.evaluate("ptg({a:'w',n:'x',j:'y',cert:'2030-01-01'}).then(r=>r.off)"),True)
    # new link: old dies, PIN lockout
    R(N);N.click('details[data-ptarc] summary');c(N,'ptlink');c(N,'ptok');K2=lk(N);c(N,'x');G.goto(U);G.goto(K);G.wait_for_timeout(700);ck('old link dead',G.inner_text('h1'),'ლინკი არ გაიხსნა')
    H=new();H.goto(K2);H.fill('#gp','1111');H.fill('#gp2','1111');c(H,'ptpin');Z=new();Z.goto(K2);Z.wait_for_selector('#gp')
    for _ in range(5):Z.fill('#gp','0000');c(Z,'ptpin',w=250)
    ck('locked even with right PIN',Z.evaluate("()=>{PT.g.pin='1111';return ptg({a:'open'}).catch(e=>e.message)}"),'ბევრი არასწორი მცდელობა იყო. სცადე 15 წუთში.')
    # off again / isolation / old tables untouched
    ck('other company refused',E("co=>{const o=PT.co;PT.co=co;return ptq({a:'load'}).catch(e=>e.code).finally(()=>PT.co=o)}",i2),403);ck('no old records made',sql("select count(*) from safety.records"),'0')
    ck('boards users are not members',sql("select count(*) from safety.members"),'2');ck('not super cannot enable',T.evaluate("co=>ptwAdm({co,on:true}).catch(e=>e.code)",i2),403)
    ck('direct tables closed',sql("select bool_or(has_table_privilege(r,'safety.'||t,'select')) from unnest(array['anon','authenticated']) r,unnest(array['ptw_con','ptw_per','ptw_photo','ptw_people','ptw_cfg']) t"),'f')
    ck('phone width',G.evaluate('document.documentElement.scrollWidth<=390'));E("ptwAdm({co:'%s',on:false})"%i1);T.reload();T.wait_for_timeout(1000);ck('switched off hides board',T.locator('nav a[href="#ptw"]').count(),0)
print('errors',er,'BAD',bad)
