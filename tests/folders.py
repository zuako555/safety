exec(open('t.py').read().split("setup=sql")[0])
setup=sql("select safety.tok('setup',null,168)")
get=lambda p:json.load(urllib.request.urlopen('http://127.0.0.1:9000'+p))
def tree(): return sorted(x[0] for x in get('/tree') if x[1] and 'ასლი' not in x[0])
with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');g=b.new_page()
    g.on('pageerror',lambda e:er.append(str(e)));w=g.wait_for_timeout;E=g.evaluate
    c=lambda a:g.locator(('dialog ' if g.locator('dialog[open]').count() else '')+f'[data-a="{a}"]').first.click()
    g.goto(U+'#t-'+setup);g.wait_for_selector('#rn');g.fill('#em','boss@t.ge');g.fill('#rn','ა');g.fill('#pw','superpass1234');c('accept');w(1300)
    ids=[]
    for n in['ერთი','ორი','სამი']:
        ids.append(E("async n=>{const r=await api('s-new',{c:{n,cnt:'1'},self:true});return r.id}",n))
    E("enter()");w(1000)
    def use(i): E("i=>loadCo(i).then(()=>draw())",i);w(300)
    def conn(i,m): E("async([c,m])=>{await drv({a:'finish',co:c,code:'C-'+m,redirect:'x'})}",[i,m])
    conn(ids[0],'z');conn(ids[1],'z');conn(ids[2],'q')
    roots=[x for x in get('/tree') if x[0].endswith(':/safety')];ck('two safety roots before',len([r for r in roots if r[0]=='z:/safety']),2)
    ADD="""async([m,o,n])=>{const id=nid(),fid=nid();if(n)await putF(fid,new File(['data-'+n],n,{type:'application/pdf'}));D.recs.push({id,m,co:D.cur,at:1,log:[],...(n?{files:[{id:fid,name:n,type:'application/pdf',size:1}]}:{}),...o});await push();return[id,fid]}"""
    add=lambda m,o,n='':E(ADD,[m,o,n])
    use(ids[0]);s1=add('staff',{'n':'გიორგი ბერიძე','job':'მძღოლი'})[0];s2=add('staff',{'n':'ანა/ლომი'})[0]
    a=add('file',{'n':'x','kind':'აქტი'},'აქტი.pdf');add('file',{'n':'y','kind':''},'y.pdf');add('med',{'staff':s1},'ცნობა.pdf');add('order',{'kind':'ბ'},'2.pdf');add('train',{'staff':s2},'კ.pdf');add('staff',{'n':'ნინო'},'ხელშ.pdf')
    sh=E(ADD,['med',{'staff':s1},'საერთო.pdf']);E("f=>{const r=D.recs.find(r=>r.id===f[0]);D.recs.push({...r,id:nid(),staff:f[1]});return push()}",[sh[0],s2])
    w(5500);ck('off: nothing moved',len([t for t in tree() if t.startswith('z:/safety/ერთი/') and t.count('/')==3]),7)
    # only company 1
    sql(f"update safety.settings set v='[\"{ids[0]}\"]' where name='tidy'")
    tidy=lambda:E("async()=>{for(let i=0;i<9;i++){const r=await drv({a:'tidy',co:D.cur});if(!r.left)return r}}")
    print(tidy());d=sql("select to_char(now() at time zone 'Asia/Tbilisi','YYYY-MM-DD')");print('\n'.join(tree()))
    ck('placed',tree(),sorted('z:/safety/ერთი/'+x for x in[f'სხვა დოკუმენტები/აქტი/{d} აქტი.pdf',f'სხვა დოკუმენტები/დაუხარისხებელი/{d} y.pdf',f'სამედიცინო შემოწმება/გიორგი ბერიძე/{d} ცნობა.pdf',f'ბრძანებები და პოლიტიკა/{d} 2.pdf',f'სწავლება და სერტიფიკატები/ანა-ლომი/{d} კ.pdf',f'თანამშრომლები/ნინო/{d} ხელშ.pdf',f'სამედიცინო შემოწმება/{d} საერთო.pdf']))
    ck('opens after move',E("async i=>(await (await getF(i)).text())",a[1]),'data-აქტი.pdf')
    n=len(get('/tree'));tidy();ck('second run no dup',len(get('/tree')),n)
    # change kind -> auto-tidy by client; date not doubled
    E("i=>{D.recs.find(r=>r.id===i).kind='ხელშეკრულება';return push()}",a[0]);w(5500);ck('auto after save',f'z:/safety/ერთი/სხვა დოკუმენტები/ხელშეკრულება/{d} აქტი.pdf' in tree())
    # user moved a file himself
    fid=sql(f"select drive from safety.files where id='{a[1]}'");root=[r[2] for r in roots if r[0]=='z:/safety'][0]
    get(f'/gdmove?id={fid}&to={root}');E("i=>{D.recs.find(r=>r.id===i).kind='აქტი';return push()}",a[0]);w(5500);ck('user move respected',f'z:/safety/{d} აქტი.pdf' in tree())
    # trashed category folder is recreated
    t=[x[2] for x in get('/tree') if x[0].endswith('/ბრძანებები და პოლიტიკა')][0];get('/trash?id='+t);add('order',{'kind':'ბ'},'3.pdf');w(5500)
    ck('recreated',len([x for x in get('/tree') if x[0].endswith('/ბრძანებები და პოლიტიკა')]),2)
    # >20 files, everyone on; roots merge
    sql("update safety.settings set v='\"all\"' where name='tidy'");use(ids[1])
    for i in range(23): add('file',{'n':str(i),'kind':'აქტი'},f'{i}.pdf')
    w(9000);ck('23 sorted',len([t for t in tree() if '/ორი/სხვა დოკუმენტები/აქტი/' in t]),23)
    use(ids[0]);tidy();co=[x for x in get('/tree') if x[0] in('z:/safety/ერთი','z:/safety/ორი')];P2=sql("select count(distinct root) from safety.drives where email='z'");ck('one shared root',(P2,len(co)),('1',2))
    par=E("1");use(ids[2]);add('file',{'n':'q','kind':'აქტი'},'q.pdf');w(5500);ck('other account separate',f'q:/safety/სამი/სხვა დოკუმენტები/აქტი/{d} q.pdf' in tree())
    i4=E("async()=>(await api('s-new',{c:{n:'ოთხი',cnt:'1'},self:true})).id");conn(i4,'z');ck('new company reuses root',len([x for x in get('/tree') if x[0]=='z:/safety']),2)
    # opening ONE company gathers all of the account, and a renamed company renames its folder
    i5=[E("async n=>(await api('s-new',{c:{n,cnt:'1'},self:true})).id",n) for n in('ა1','ა2','ა3')]
    for x in i5: conn(x,'k')
    F=lambda x:sql(f"select folder from safety.drives where co='{x}'");P=lambda:{x[2]:x[0] for x in get('/tree')}
    old=[r[2] for r in get('/tree') if r[0]=='k:/safety'];ck('no root known yet',len(old),3);E('enter()');w(800);use(i5[1]);w(4500);t=P()
    ck('all three in one',len({t[F(x)].rsplit('/',1)[0] for x in i5})==1 and [t[F(x)].split('/')[-1] for x in i5]==['ა1','ა2','ა3']);ck('one root id',sql("select count(distinct root) from safety.drives where email='k'"),'1')
    E("async()=>{co().n='ახალი / სახელი';await push()}");use(i5[0]);w(4500);ck('renamed',P()[F(i5[1])].split('/')[-1],'ახალი - სახელი');n=len(get('/tree'));use(i5[2]);w(3500);ck('stable',len(get('/tree')),n)
    ck('other account untouched',P()[F(ids[2])].startswith('q:/safety/'))
    ck('claims released',sql("select count(*) from safety.drives where tidy_at is not null"),'0')
    ck('client cannot call',E("async()=>{try{await post('/rest/v1/rpc/safety_tidy',{p:{}},await bearer());return 1}catch(e){return e.code}}")in(403,404))
    g.screenshot(path='x.png')
print('FAILED',bad,er)
