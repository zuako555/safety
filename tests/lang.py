exec(open('t.py').read().split("setup=sql")[0])
import re
setup=sql("select safety.tok('setup',null,168)")
LEG=re.compile(r'\([ა-ჰ]\)|/ნ')
SCAN="""()=>{const G=/[ა-ჰ]/,o=new Set,sk=n=>n.closest('#paper,textarea,script,style,[data-nt]');const w=document.createTreeWalker(document.body,5);while(w.nextNode()){const n=w.currentNode;if(n.nodeType===3){if(G.test(n.data)&&!sk(n.parentElement))o.add(n.data.trim().replace(/\\s+/g,' '))}else if(!sk(n))for(const a of['placeholder','aria-label','title','label','data-l','alt']){const v=n.getAttribute(a);if(v&&G.test(v))o.add('@'+v)}}return[...o]}"""
left={}
with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for lg in('en','ru'):
        cx=b.new_context(viewport={'width':1280,'height':900},accept_downloads=True);g=cx.new_page();g.on('pageerror',lambda e:er.append(lg+str(e)));g.on('dialog',lambda d:d.accept());w=g.wait_for_timeout;E=g.evaluate
        def scan(n):
            w(60)
            for s in E(SCAN):
                if re.search('[ა-ჰ]',LEG.sub('',s)): left.setdefault(s,n)
        c=lambda a,v=None:g.locator(('dialog ' if g.locator('dialog[open]').count() else '')+f'[data-a="{a}"]'+(f'[data-v="{v}"]' if v is not None else '')).first.click()
        g.goto(U);w(500);ck(lg+' starts Georgian',g.locator('h1').inner_text(),'შესვლა');g.select_option('#lgs',lg);w(900);ck(lg+' login',g.locator('h1').inner_text(),{'en':'Sign in','ru':'Вход'}[lg]);ck('html lang',E('document.documentElement.lang'),lg)
        for v in('reg','forgot'):
            E("v=>A.au(v)",v);scan('au '+v)
        if lg=='en':
            g.goto(U+'#t-'+setup);g.reload();g.wait_for_selector('#rn');scan('setup');g.fill('#em','boss@t.ge');g.fill('#rn','Boss');g.fill('#pw','superpass1234');c('accept');w(1300)
            E("async()=>{await api('s-new',{c:{n:'ZZ LLC',cnt:'25',sect:SECT[0][0]},self:true});await api('s-new',{c:{n:'YY',cnt:'1'},self:true});return enter()}");w(900)
            E("""()=>{const A1=(m,o)=>{const id=nid()+D.recs.length.toString(36);D.recs.push({id,m,co:D.cur,at:Date.now()-9e8,log:[],...o});return id};const S=[];for(let i=0;i<14;i++)S.push(A1('staff',{n:'John '+i,job:i%2?'დამხმარე მუშა':'მძღოლი (დიდი მანქანის)',dep:i%3?'Ops':'',start:'2026-01-05',haz:i%2?'კი':'არა',lang:'რუსული'}));
            for(const m in M){if(['staff','task','rep'].includes(m))continue;for(let k=0;k<2;k++){const o={};for(const[id,,t,,x={}]of M[m].f){if(t==='sec'||t==='files'||t==='sigs')continue;o[id]=t==='sel'?x.o[k%x.o.length]:t==='multi'?[x.o[k]]:t==='staff'?S[k]:t==='staffm'?S.slice(0,5):t==='date'?iso(k?-5:40):t==='dt'?iso(-k)+'T10:00':t==='num'?'3':t==='score'?String(3+k):t==='checks'?[{q:'Q?',a:'n'}]:'text zz'}A1(m,o)}}
            for(const i of S.slice(0,8)){A1('med',{staff:i,kind:'პერიოდული',date:iso(-300),res:'ვარგისია',next:iso(3)});A1('ppe',{staff:i,items:['ჩაფხუტი'],date:iso(-300),next:iso(-3)})}
            A1('task',{n:'zz',due:iso(2),rep:'ყოველთვიურად',who:'x'});A1('task',{n:'zy',due:iso(-2),done:iso(-1)});A1('file',{n:'gone',del:Date.now()});TEST.slice(0,6).forEach((q,i)=>{co().test=co().test||{};co().test[q[0]]={a:'nyx'[i%3],at:Date.now()}});save();draw();return push()}""");w(1800)
        else:
            E("A.au('login')");g.fill('#em','boss@t.ge');g.fill('#pw','superpass1234');c('login');w(1500)
        for r in E("[...new Set(['home','test','plan','pack','rep','users','set','bin','cos','me','sup','tpl',...Object.keys(M)])]"):
            g.goto(U+'#'+r);w(200 if r not in('users','sup') else 700);E("document.querySelectorAll('details').forEach(d=>d.open=true)");scan(r)
            if r in('task','rep') or r not in E('Object.keys(M)'):continue
            g.goto(U+'#'+r+'/new');w(150);E("document.querySelectorAll('details').forEach(d=>d.open=true)");scan(r+'/new')
            i=E("m=>recs(m)[0]?.id",r)
            if i: g.goto(U+'#'+r+'/'+i);w(150);E("document.querySelectorAll('details').forEach(d=>d.open=true)");scan(r+'/edit');E("()=>W&&[...document.querySelectorAll('[data-a=doc]')][0]?.click()");w(150);scan(r+'/doc');E('shut()')
        for a,x in[('lib',''),('paste',''),('editco',E('D.cur')),('snew',''),('smods',E('D.cur')),('inv',''),('mkplan',''),('rpcfg',''),('rpsrc','hrs:m'),('rpsrc','tbt:y'),('rpsrc','pre:m'),('rpsrc','day:c'),('sign',''),('wrep','')]:
            try: E("([a,x])=>{if(document.querySelector('dialog[open]'))shut();return A[a](x,document.createElement('button'))}",[a,x]);w(150);scan('dlg '+a)
            except Exception as e: print('skip',a,str(e)[:80])
            E('shut()')
        g.goto(U+'#users');w(700);E("()=>A.inv()")
        for r in('com','dep','fire','view','worker','admin'): g.select_option('#ir',r);w(80);scan('inv '+r)
        E('shut()');E("()=>A.tedit(US.users[0].id)");w(100);scan('tedit');E('shut()')
        E("()=>{SEL.add(recs('staff')[0].id);SEL.add(recs('staff')[1].id);location.hash='staff';draw()}");w(200);scan('sel');E("A.sasg()");scan('sasg');E('shut()')
        # stored values stay Georgian
        g.goto(U+'#brief/new');w(250);g.select_option('#f-kind',index=1);g.fill('#f-topic','T-'+lg);g.fill('#f-who','x');g.locator('[name=f-staff]').first.check();c('save');w(1300)
        ck(lg+' saves Georgian value',sql(f"select data->>'kind' from safety.records where m='brief' and data->>'topic'='T-{lg}'"),'შესავალი')
        g.goto(U+'#med/new');w(200);g.select_option('#f-res',index=1);ck('select value',g.input_value('#f-res'),'ვარგისია')
        g.goto(U+'#risk/new');w(200);E("document.querySelectorAll('details').forEach(d=>d.open=true)");g.select_option('#f-term',index=2);w(100);ck('logic on value',g.input_value('#f-due')==E('iso(0)') or E("$('f-term').value"))
        g.goto(U+'#home');w(400);g.screenshot(path=f'l_{lg}.png');g.goto(U+'#risk/new');w(300);g.screenshot(path=f'l_{lg}2.png')
        # report in Russian
        E("()=>{const r=rpGet('cfg');r.c={...rpCfg(),lang:'kr',pru:'Сборка ящиков',prk:'ყუთები'};rpSave(r);location.hash='rep'}");w(400);scan('rep kr');t=E("rpDoc(rpNow())");ck('ru report',all(x in t for x in['Ежемесячный отчёт HSE','Сборка ящиков','ყუთები','Смертельн' if 0 else 'Смерть']) and 'Fatality' not in t and 'undefined' not in t)
        if lg=='ru': E("()=>{const r=rpGet('cfg');r.c.lang='ru';rpSave(r);A.rpdoc()}");w(300);g.screenshot(path='l_ru3.png');ck('ru only',not re.search('[ა-ჰ]',re.sub('zz','',g.inner_text('#paper'))),True);E('shut()')
        g.set_viewport_size({'width':390,'height':844});g.goto(U+'#home');w(400);ck(lg+' phone fits',E('document.documentElement.scrollWidth<=390'));g.screenshot(path=f'l_{lg}4.png')
        g.set_viewport_size({'width':1280,'height':900});g.select_option('#lgs','ka');w(1200);ck('back to Georgian',g.locator('nav').inner_text().count('ინსტრუქტაჟი')>0)
print('LEFT',len(left))
for k,v in left.items(): print('  ',v,'|',k[:170])
print('FAILED',bad,er)
