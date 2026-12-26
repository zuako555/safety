exec(open('t.py').read().split("setup=sql")[0])
setup=sql("select safety.tok('setup',null,168)")
with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');cx=b.new_context(viewport={'width':1280,'height':900},accept_downloads=True);g=cx.new_page()
    g.on('pageerror',lambda e:er.append(str(e)));g.on('console',lambda m:er.append(m.text) if m.type=='error' and 'status of 4' not in m.text else 0);w=g.wait_for_timeout;E=g.evaluate
    c=lambda a,v=None:g.locator(('dialog ' if g.locator('dialog[open]').count() else '')+f'[data-a="{a}"]'+(f'[data-v="{v}"]' if v is not None else '')).first.click()
    g.goto(U+'#t-'+setup);g.wait_for_selector('#rn');g.fill('#em','boss@t.ge');g.fill('#rn','ნინო მაისურაძე');g.fill('#pw','superpass1234');c('accept');w(1300)
    i1=E("async()=>(await api('s-new',{c:{n:'შპს ნიმუში',cnt:'2'},self:true})).id");i2=E("async()=>(await api('s-new',{c:{n:'მეორე',cnt:'1'},self:true})).id");E('enter()');w(900);E("i=>loadCo(i).then(draw)",i1);w(400)
    # empty company opens clean
    g.goto(U+'#rep');w(500);ck('empty company',g.locator('.rn').count()>30);g.screenshot(path='r0.png')
    ck('no record made by looking',E("recs('rep').length"),0)
    # Easter, holidays, workdays checked against known calendars
    ck('easter',E("[2024,2025,2026,2027].map(y=>[...rpHol(y)].filter(x=>/-(04|05)-/.test(x)&&!/04-09|05-09|05-12|05-17|05-26/.test(x)).sort()[2]||'')"),['2024-05-05','2025-04-20','2026-04-12','2027-05-02'])
    ck('workdays dec26',E("rpDays('2026-12-01','2026-12-31',5)('2026-12-01','2026-12-31')"),23);ck('workdays jan26',E("rpDays('2026-01-01','2026-01-31',5)('2026-01-01','2026-01-31')"),18)
    E("""()=>{let n=0;window.AD=(m,o)=>{const id=nid()+(n++).toString(36);D.recs.push({id,m,co:D.cur,at:Date.parse('2026-10-01')+n,log:[],...o});return id};
    const s1=AD('staff',{n:'გიორგი ბერიძე',job:'მტვირთავი',start:'2026-09-01'}),s2=AD('staff',{n:'ანა ლომიძე',job:'ოპერატორი',start:'2026-12-14'});window.S=[s1,s2];
    AD('brief',{kind:'შესავალი',date:'2026-09-01',topic:'ზოგადი',staff:[s1],who:'ნ'});
    for(const[d,t]of[['2026-12-03','საფეხმავლო ბილიკები'],['2026-12-10','ქარში უსაფრთხო მუშაობა'],['2026-12-17','ბრმა ზონები'],['2026-11-05','ძველი']])AD('brief',{kind:XB[0],date:d,topic:t,staff:[s1,s2],who:'ნ'});
    AD('brief',{kind:XB[1],date:'2026-12-09',topic:'PPE-ის სწორი გამოყენება',staff:[s1],who:'ნ'});AD('brief',{kind:XB[2],date:'2026-12-31',topic:'თვის შეჯამება',staff:[s1],who:'ნ'});
    AD('insp',{date:'2026-12-11',place:'საწყობი',tpl:'საწყობი',who:'ნ',chk:[]});AD('issue',{x:'გასასვლელთან ფიცრები აწყვია',place:'საწყობი',date:'2026-12-11',due:'2026-12-20',done:'2026-12-12'});AD('issue',{x:'სანათი არ მუშაობს',place:'ეზო',date:'2026-12-15',due:'2027-01-05'});
    AD('near',{when:'2026-12-16T10:00',place:'ეზო',x:'ფუთა ჩამოცურდა',flg:[NFL[0]]});AD('near',{when:'2026-10-16T10:00',place:'ეზო',x:'სხვა'});
    AD('inc',{cat:INCK[1],when:'2026-10-20T10:00',place:'ეზო',result:['ჯანმრთელობის დაზიანება'],p1:'ა',staff:[s1]});AD('inc',{cat:INCK[0],when:'2026-10-21T10:00',place:'ეზო',result:['ჯანმრთელობის დაზიანება'],p1:'ბ',staff:[s1]});
    AD('risk',{h:'ნაკლული'});AD('task',{n:'დასასვენებელი ჯიხურის მოწყობა',due:'2027-01-20'});rpYM='2026-12';return push()}""");E('draw()');w(500)
    v=lambda:E("rpModel(rpCur()).v")
    V=v();ck('tbt m/y/c',V['tbt'],[3,4,4]);ck('meeting last day',V['meet'][0],1);ck('lti oct',V['lti'],[0,1,1]);ck('hpot',V['hpot'],[1,1,1]);ck('unsafe',V['unsafe'],[2,3,3])
    # s1 23 days, s2 from 14 Dec: 14 days
    ck('hours dec',V['hrs'][0],(23+14)*8);ytd=V['hrs'][1];ck('freq',V['freq'][1],round(1e6/ytd,2));ck('pre: TBT does not count',V['pre'][0],50);ck('risk pct',V['risk'][0],0)
    ck('TBT does not clear briefing due',E("dues().some(x=>x.p===S[1]&&/არ ჩატარებულა/.test(x.t))"));ck('unfilled target listed',g.locator('.note li').count()>=3)
    # settings with baseline
    c('rpcfg');g.fill('#rc-nen','Sample LLC');g.fill('#rc-prk','ხის ყუთების აწყობა');g.fill('#rc-pre','Wooden Box Assembly');g.fill('#rc-cs','2024-08-04');g.fill('#rc-ce','2027-08-04');g.locator('dialog details summary').click();g.fill('#rb-y-tbt','13');c('rpcs');ck('baseline needs date',g.locator('dialog[open]').count(),1)
    g.fill('#rb-d','2026-11-30');g.fill('#rb-c-tbt','40');g.fill('#rb-y-hrs','318');g.fill('#rb-c-hrs','1000');g.screenshot(path='r2.png');c('rpcs');w(1200)
    V=v();ck('baseline tbt',V['tbt'],[3,16,43]);ck('baseline hrs',V['hrs'],[296,614,1296]);ck('blank baseline keeps old injury',V['lti'],[0,1,1])
    ck('november ignores later baseline',E("rpModel('2026-10').v.tbt"),[0,0,0]);ck('jan resets year',E("rpModel('2027-01').v.tbt"),[0,0,43])
    # correction flows to totals
    c('rpsrc','hrs:m');g.screenshot(path='r3.png');g.fill('#rpv','280');c('rpset','hrs');w(600);ck('corrected',v()['hrs'],[280,598,1280]);c('rpsrc','tbt:m');ck('sources',g.locator('.rpl a').count(),3);g.fill('#rpv','1.5');c('rpset','tbt');ck('no half TBT',g.locator('dialog[open]').count(),1);c('x')
    # text edit
    ck('draft','ბრმა ზონები' in g.input_value('#rx-hi-ka'));g.fill('#rx-lo-en','Lighting repair pending.');g.locator('#rx-lo-ka').click();w(500);g.locator('h1').click();w(900);ck('text saved',sql("select data->'tx'->'lo'->>'en' from safety.records where m='rep' and data->>'ym'='2026-12'"),'Lighting repair pending.')
    ck('other half kept','სანათი' in g.input_value('#rx-lo-ka'))
    E('scrollTo(0,0)');w(4000);g.screenshot(path='r1.png',full_page=True)
    ck('empty work not in doc','შესრულებული სამუშაო' not in E("rpDoc('2026-12')"));g.fill('#rx-wk-ka','500 ხის ყუთის აწყობა');g.fill('#rx-wk-en','500 wooden boxes assembled');g.locator('h1').click();w(600)
    ck('reminder',E("(()=>{const o=[];rpDue((d,t,m,i)=>o.push(i));return o.includes(rpNow())})()"));g.goto(U+'#plan');w(400);c('rprem');w(400);ck('reminder opens report',(g.locator('.rn').count()>30,E('!!W')),(True,False));E("rpYM='2026-12';draw()");w(300)
    # document
    c('rpdoc');w(300);t=g.inner_text('#paper');ck('doc',all(x in t for x in['შპს ნიმუში','Sample LLC','04.08.2024','DECEMBER'.title()+' 2026','Lighting repair','500 ხის ყუთის','500 wooden']) and not any(x in t for x in['APM','Internal','Submit by']))
    with g.expect_download() as d: c('word')
    d.value.save_as('report.docx');c('x')
    # lock: later records do not change it, but unlocked later months use the locked figure
    c('rplock');c('rplock');w(700);E("AD('brief',{kind:XB[0],date:'2026-12-20',topic:'გვიან',staff:S,who:'ნ'});draw()");w(300);ck('no reminder once locked',E("(()=>{const o=[];rpDue((d,t,m,i)=>o.push(i));return o.includes('2026-12')})()"),False);ck('locked',v()['tbt'],[3,16,43]);ck('locked in totals',E("rpModel('2027-01').v.tbt[2]"),43);ck('locked inputs',g.locator('#rx-hi-ka').is_disabled());g.screenshot(path='r4.png')
    c('rpopen');w(300);ck('reopened',v()['tbt'],[4,17,44])
    g.reload();w(1500);E("rpYM='2026-12';draw()");ck('persisted',v()['hrs'],[280,598,1280])
    # preset record from the missing list
    E("rpYM=rpNow();draw()");
    if g.locator('[data-a=rpnew][data-v=drl]').count(): c('rpnew','drl');w(300);ck('preset drill',E('W.m'),'drill')
    g.goto(U+'#brief/new');w(300);g.select_option('#f-kind','HSE შეხვედრა');ck('no next date',g.input_value('#f-next'),'')
    # admin switches the tab off for one company only
    g.goto(U+'#sup');w(900);c('smods',i1);g.locator('dialog input[value=rep]').uncheck();c('dosm');w(900);ck('off',(E("shown('rep')"),g.locator('nav a[href="#rep"]').count()),(False,0));g.goto(U+'#rep');w(300);ck('off: address too',g.locator('.rn').count(),0)
    E("i=>loadCo(i).then(draw)",i2);w(500);ck('still on for other',g.locator('nav a[href="#rep"]').count(),1);ck('other company empty',E("rpModel('2026-12').v.tbt"),[0,0,0])
    ck('hide by company',E("()=>{co().hide={rep:true};draw();return shown('rep')}"),False);E('co().hide={}');
    # phone
    E("i=>loadCo(i).then(()=>{co().mods=[];rpYM='2026-12';location.hash='rep';draw()})",i1);g.set_viewport_size({'width':390,'height':844});w(500);ck('phone no overflow',E('document.documentElement.scrollWidth<=390'));g.screenshot(path='r5.png')
print('FAILED',bad,er)
