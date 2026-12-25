from playwright.sync_api import sync_playwright as P
import subprocess,sys
exec(open('t.py').read().split("setup=sql")[0])
setup=sql("select safety.tok('setup',null,168)")
with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    g=b.new_context(viewport={'width':1200,'height':900},accept_downloads=True).new_page();g.on('pageerror',lambda e:er.append(str(e)));g.on('console',lambda m:er.append(m.text) if m.type=='error' else 0)
    w=g.wait_for_timeout
    c=lambda a:g.locator(('dialog ' if g.locator('dialog[open]').count() else '')+f'[data-a="{a}"]').first.click()
    go=lambda h:(g.evaluate('h=>location.hash=h',h),w(300))
    def up(f):
        g.evaluate('shut()');go('staff');c('paste');g.set_input_files('#xf',f);w(900)
    S=lambda:g.evaluate("X.rows.map(r=>[r.n,r.job,r.pn,r.tel,r.start,r.st,r.on,r.why])")
    g.goto(U+'#t-'+setup);g.wait_for_selector('#rn');g.fill('#em','boss@t.ge');g.fill('#rn','ადმინი');g.fill('#pw','superpass1234');c('accept');w(1300)
    go('sup');c('snew');g.fill('#rc-n','შპს ნიმუში');g.select_option('#sw','self');c('dosnew');w(1300)
    go('staff');c('paste');g.screenshot(path='s1.png')
    with g.expect_download() as d:c('xtpl')
    d.value.save_as('tpl.xlsx')
    up('a.xlsx');[print(x) for x in S()];print(g.evaluate('X.skip'),g.inner_text('#xsum'));g.screenshot(path='s2.png')
    i=g.evaluate("X.rows.findIndex(r=>r.n.includes('ლომიძე'))");g.fill(f'[data-x="{i}:job"]','დაცვა');g.keyboard.press('Tab');w(200);print(g.evaluate(f"X.rows[{i}].st"),g.inner_text(f'#xw{i}'))
    c('xadd');w(900);print(g.inner_text('#toast'));g.screenshot(path='s3.png')
    ck('db',sql("select count(*) from safety.records where m='staff'"),'5')
    up('b.xlsx');[print(x) for x in S()];c('xadd');w(900);print(g.inner_text('#toast'));ck('second',sql("select count(*) from safety.records where m='staff'"),'7')
    # fill missing department from file for people already listed
    g.evaluate("()=>{for(const r of recs('staff')){if(r.dep){r.place=r.dep;delete r.dep}}save()}");w(700);up('a.xlsx');g.check('#xfl');print(g.inner_text('#xgo'));c('xadd');w(900);print(g.inner_text('#toast'));ck('dep filled',sql("select count(*) from safety.records where data->>'dep' is not null"),'3');ck('place cleaned',sql("select count(*) from safety.records where data->>'dep'=data->>'place'"),'0')
    # brief linked then bulk delete
    go('staff');print('new Name same job & order:',g.locator('[data-s]').count())
    g.evaluate("SEL.clear();recs('staff').filter(r=>r.job=='მენეჯერი'||r.n=='ახალი კაცი').forEach(r=>SEL.add(r.id));draw()");g.screenshot(path='s4.png');c('sdel');w(200);g.screenshot(path='s5.png');c('dosdel');w(900);ck('left',g.locator('[data-s]').count(),5);ck('db del',sql("select count(*) from safety.records where data?'del'"),'2')
    up('b.xlsx');[print(x) for x in S()];g.locator('[data-xo]').nth(0).check();c('xadd');w(900);print(g.inner_text('#toast'));ck('restored, not duplicated',(g.locator('[data-s]').count(),g.evaluate("D.recs.filter(r=>r.m=='staff').length")),(6,7))
    g.locator('[data-s]').nth(0).check();c('sdel');c('dosdel');w(300);c('undo');w(700);ck('undo',g.locator('[data-s]').count(),6)
    up('big.xlsx');ck('big',g.evaluate("X.rows.length"),400);c('xadd');w(5000);ck('big db',sql("select count(*) from safety.records where m='staff'"),'407')
    g.reload();w(1500);go('staff');g.fill('#q','გვარაძე');w(300);g.check('#sall');c('sdel');c('dosdel');w(5000);ck('bulk filtered delete',sql("select count(*) from safety.records where not data?'del'"),'6')
    go('home');up('tpl.xlsx');ck('empty tpl',g.evaluate("X.rows.length"),0);print(g.evaluate('X.map'))
    for f in('old.xls','bad.xlsx'):up(f);print(f,g.inner_text('#toast'))
    g.evaluate('shut()');go('staff');c('paste');g.locator('dialog summary').click();g.fill('#px','გიორგი ახალაძე\tმღებავი\t01008012345\t599123123\t01.02.2024\nმარი ახალაძე\tმღებავი\t01008012346\t599123124\t01.02.2024');c('dopaste');w(300);[print(x) for x in S()]
    with g.expect_download() as d:(g.evaluate('shut()'),go('staff'),c('csv'))
    d.value.save_as('exp.csv');up('exp.csv');print('own csv',g.inner_text('#xsum'),g.evaluate('X.map.m'))
    g.set_viewport_size({'width':375,'height':780});go('home');up('a.xlsx');g.screenshot(path='m1.png');g.evaluate('shut()');go('staff');g.locator('[data-s]').first.check();g.screenshot(path='m2.png');ck('overflow',g.evaluate('document.documentElement.scrollWidth'),375)
print('FAILED',bad,'ERR',er)
