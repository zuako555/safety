from playwright.sync_api import sync_playwright as P
exec(open('t.py').read().split("setup=sql")[0])
setup=sql("select safety.tok('setup',null,168)")
SEED="""()=>{const c=D.cur,J=['მტვირთავი','მძღოლი','ბუღალტერი','მოლარე','დამლაგებელი','დაცვა'],ids=[];const add=(m,o)=>{const id=nid()+D.recs.length.toString(36);D.recs.push({id,m,co:c,at:Date.now()+D.recs.length,log:[],...o});return id};
for(let i=0;i<60;i++)ids.push(add('staff',{n:'სახელი'+String.fromCharCode(4304+i%30)+' გვარაძე'+String.fromCharCode(4304+(i*7)%30),job:J[i%6],dep:['ლოჯისტიკა','ადმინისტრაცია','გაყიდვები',''][i%4],place:i%2?'საწყობი':'ოფისი',start:iso(-400+i*3),haz:i%3?'არა':'კი',lang:'ქართული'}));
add('brief',{kind:'შესავალი',date:iso(-60),topic:'ზოგადი',staff:ids.slice(0,48),who:'დ',next:iso(305),lang:'ქართული'});
ids.slice(0,20).forEach((s,i)=>add('ppe',{staff:s,items:['ჩაფხუტი'],date:iso(-100),next:iso(20)}));ids.slice(0,15).forEach(s=>add('med',{staff:s,kind:'პერიოდული',date:iso(-300),res:'ვარგისია',next:iso(12)}));
for(let i=0;i<25;i++)add('risk',{h:LIB[i%LIB.length].h,place:'საწყობი',l:'3',s:'4',l2:'2',s2:'3',due:iso(30),term:'კონკრეტულ თარიღამდე'});for(let i=0;i<8;i++)add('issue',{x:'ხარვეზი '+i,date:iso(-10),due:iso(i-3),place:'საწყობი'});co().rev=90;save();draw()}"""
with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    g=b.new_context(viewport={'width':1200,'height':900}).new_page();g.on('pageerror',lambda e:er.append(str(e)));w=g.wait_for_timeout
    c=lambda a:g.locator(('dialog ' if g.locator('dialog[open]').count() else '')+f'[data-a="{a}"]').first.click()
    go=lambda h:(g.evaluate('h=>{shut();location.hash=h}',h),w(250))
    g.goto(U+'#t-'+setup);g.wait_for_selector('#rn');g.fill('#em','boss@t.ge');g.fill('#rn','ადმინი');g.fill('#pw','superpass1234');c('accept');w(1300)
    go('sup');c('snew');g.fill('#rc-n','შპს ნიმუში');g.select_option('#sw','self');c('dosnew');w(1300);g.evaluate(SEED);w(3000)

    S=lambda n:g.screenshot(path='v_'+n+'.png')
    E=g.evaluate
    go('home');S('home');print('groups',E('plan4().map(l=>l.map(x=>gT(x)+" @"+isoD(x.d)))'),E('dues().length'))
    go('plan');S('plan');g.locator('.gd summary').first.click();w(150);S('plan2');E('draw()');ck('open kept',g.locator('.gd[open]').count()>=1)
    n0=E("recs('brief').length");u=g.locator('.unit [data-a=gnew]').first;u.click();w(400);ck('unit prefilled',E("W.r.staff.length>0&&W.r.staff.every(i=>unit(rec(i))===unit(rec(W.r.staff[0])))"));ck('kind',g.input_value('#f-kind'),'შესავალი');S('brief')
    # partial attendance: uncheck one
    ids=E('W.r.staff');g.locator('[name=f-staff]:checked').first.uncheck();g.fill('#f-topic','ტესტი');g.fill('#f-who','დ');c('approve');w(900);b2=E("recs('brief').at(-1).staff.length");ck('absent stays',b2,len(ids)-1);left=[i for i in ids if i not in E("recs('brief').at(-1).staff")][0]
    ck('absent still due',E('i=>dues().some(x=>x.p===i&&/არ ჩატარებულა/.test(x.t))',left))
    # ppe batch from plan
    go('plan');k=E("Object.keys(GMAP).find(k=>k.includes('|ppe'))||Object.keys(GMAP).find(k=>k.includes('ppe|'))");n=E('k=>GMAP[k].list.length',k);E('k=>A.gnew(k)',k);w(400);S('ppe');ck('ppe items',E('W.r.items'),['ჩაფხუტი']);p0=E("recs('ppe').length")
    g.fill('#f-next',E('iso(200)'));c('save');w(1500);ck('ppe split',E("recs('ppe').length")-p0,n);ck('ppe old due gone',E("dues().filter(x=>x.m==='ppe'&&x.d<new Date(Date.now()+50*DAY)).length"),0);ck('all string staff',E("recs('ppe').every(r=>typeof r.staff==='string'&&rec(r.staff))"));ck('db ppe',sql("select count(distinct data->>'staff') from safety.records where m='ppe'"),str(n))
    # picker filters
    go('med/new');E("document.querySelector('[data-pk=j]').value='მძღოლი';document.querySelector('[data-pk=j]').dispatchEvent(new Event('change',{bubbles:true}))");c('all');ck('drivers',E("W.r.staff.length===staffOn().filter(p=>p.job==='მძღოლი').length&&W.r.staff.every(i=>rec(i).job==='მძღოლი')"));S('pick');g.locator('[data-pk=q]').fill('სახელია');w(100);print('visible',g.locator('.pick label:visible').count());ck('kept hidden checks',E('W.r.staff.length'),10)
    g.fill('#f-date',E('iso(0)'));g.select_option('#f-res','ვარგისია');g.fill('#f-next',E('iso(365)'));c('approve');w(1200);ck('med',E("recs('med').length"),25);ck('approved all',E("recs('med').filter(r=>r.ok).length"),10);ck('superseded med',E("dues().filter(x=>x.m==='med').length"),15+10-3)
    # dismissed
    s1=E("recs('med').find(r=>!r.ok).staff");E('i=>{rec(i).end=iso(-1);save()}',s1);ck('dismissed',E('i=>dues().filter(x=>x.p===i).length',s1),0)
    # single edit unchanged
    go('ppe');g.locator('#ls .lnk').first.click();w(300);ck('single select',E("document.getElementById('f-staff').tagName"),'SELECT')
    # staff
    # filters
    F=lambda k,v:(E("([k,v])=>{const e=document.querySelector(`[data-ff='${k}']`);e.value=v;e.dispatchEvent(new Event('change',{bubbles:true}))}",[k,v]),w(150))
    O=lambda q:E("q=>[...document.querySelector(q).options].map(o=>o.value)",q)
    go('brief');F('brief:u','ლოჯისტიკა');js=O("[data-ff='brief:j']");ck('jobs limited to dept',set(js[1:]),set(E("staffOn().filter(p=>p.dep==='ლოჯისტიკა').map(p=>p.job)")));F('brief:j',js[1]);S('ffbrief')
    ck('brief print narrowed',E("fRecs('brief').every(r=>r.staff.every(i=>rec(i).dep==='ლოჯისტიკა'))&&recs('brief')[0].staff.length>fRecs('brief')[0].staff.length"));c('jr');w(300);ck('extract note','ამონაწერი: ლოჯისტიკა' in g.inner_text('#paper'));E('shut()')
    go('ppe');F('ppe:j','მძღოლი');ck('ppe filter',E("[...document.querySelectorAll('#ls .li')].length===recs('ppe').filter(r=>rec(r.staff).job==='მძღოლი').length"));S('ffppe');go('home');go('ppe');ck('filter remembered',E("!!fGet('ppe')"));c('fclr');ck('cleared',E("!fGet('ppe')"))
    go('order/new');E("()=>{const e=document.querySelector('[data-pk=u]');e.value='გაყიდვები';e.dispatchEvent(new Event('change',{bubbles:true}))}");ck('picker cascade',set(O('[data-pk=j]')[1:]),set(E("staffOn().filter(p=>p.dep==='გაყიდვები').map(p=>p.job)")))
    bk=E("()=>{const o={};for(const p of recs('staff'))if(p.dep){o[p.id]=p.dep;p.dep=''}draw();return o}");go('staff');S('nodep');ck('no dept: no dept ui',(g.locator("[data-ff='staff:u']").count(),g.locator('[data-v=dep]').count(),g.locator('.sg').count()),(0,0,6))
    go('plan');g.locator('.gd summary').first.click();w(100);S('nodepplan');go('med/new');ck('picker no dept',g.locator('[data-pk=u]').count(),0);E("o=>{for(const i in o)rec(i).dep=o[i];save()}",bk);w(900)
    go('staff');S('staff');g.locator('[data-sg]').first.check();ck('dept select',E('SEL.size'),15);c('sasg');g.fill('#as-dep','ახალი განყოფილება');S('asg');c('doasg');w(900);ck('assigned',sql("select count(*) from safety.records where data->>'dep'='ახალი განყოფილება'"),'15');c('sview');g.locator('[data-v=job]').click();w(200);S('staffjob')
    g.locator('.sg').nth(0).locator('[data-sg]').check();g.locator('[data-a=smk][data-v=brief]').click();w(300);ck('brief from selection',E('W.m+W.r.staff.length'),'brief10')
    i=E("staffOn().find(p=>recs('ppe').some(r=>r.staff===p.id)).id");go('staff/'+i);S('card');g.locator('[data-a=pnew][data-v=ppe]').click();w(300);ck('from card',E('W.r.staff'),[i])
    # forms
    go('risk/new');S('risk');c('nsec');w(200);ck('sec2',E("[...document.querySelectorAll('.sec')].map(x=>x.open).indexOf(true)"),1);c('approve');w(300);print(g.inner_text('#toast'));ck('jump opens',g.locator('#f-place').is_visible())
    go('home');go('inc/new');S('inc');go('home');E('A.gins()');w(300);ck('ins prefilled',E('W.r.staff.length>5&&W.r.staff.every(i=>rec(i).haz==="კი")'));
    go('plan')
    with g.expect_download() as d:c('ics')
    t=open(d.value.path()).read();print('ics events',t.count('BEGIN:VEVENT'));c('prplan');w(500);S('year');E('shut()')
    go('staff')
    for W in(1200,375):
        g.set_viewport_size({'width':W,'height':900 if W>500 else 780})
        for h in['home','plan','staff','brief/new','ppe/new','ins/new','risk/new','inc/new','order/new','staff/new','staff/'+i]:
            E('OPEN.clear()');go('users');go(h);w(200);r=E('[document.documentElement.scrollHeight,document.documentElement.scrollWidth]');print(W,h[:12],round(r[0]/(900 if W>500 else 780),1),'OVER' if r[1]>W else '')
            if W<500:S('m_'+h.replace('/','_')[:9])
print('FAILED',bad,er)
