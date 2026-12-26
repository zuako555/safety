exec(open('t.py').read().split("setup=sql")[0])
setup=sql("select safety.tok('setup',null,168)")
with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');g=b.new_context(viewport={'width':390,'height':844}).new_page();g.on('pageerror',lambda e:er.append(str(e)));w=g.wait_for_timeout;E=g.evaluate
    c=lambda a:g.locator(('dialog ' if g.locator('dialog[open]').count() else '')+f'[data-a="{a}"]').first.click()
    N=lambda:sql("select count(*) from safety.records where m='file' and not gone")
    g.goto(U+'#t-'+setup);g.wait_for_selector('#rn');g.fill('#em','boss@t.ge');g.fill('#rn','B');g.fill('#pw','superpass1234');c('accept');w(1300)
    E("async()=>{await api('s-new',{c:{n:'Z',cnt:'5'},self:true});return enter()}");w(900)
    g.goto(U+'#file/new');w(300);g.fill('#f-n','დოკუმენტი');c('save');w(700);ck('blocked without kind',(N(),'ჯერ აირჩიე სახე' in g.inner_text('#toast'),E("document.activeElement.id")),('0',True,'f-kind'));g.screenshot(path='k1.png')
    g.select_option('#f-kind','სხვა');w(200);c('save');w(700);ck('blocked with empty Other',N(),'0')
    g.select_option('#f-kind','სხვა');w(200);g.fill('#f-kindX','გეგმა');c('save');w(1200);ck('own name',sql("select data->>'kind' from safety.records where m='file'"),'გეგმა')
    g.goto(U+'#file/new');w(300);g.fill('#f-n','2');g.select_option('#f-kind','აქტი');c('save');w(1200);ck('list kind',N(),'2')
    # old record without a kind still opens, is flagged, and is asked on save
    E("()=>{D.recs.push({id:nid(),m:'file',co:D.cur,at:1,n:'ძველი',kind:'',log:[]});return push()}");g.goto(U+'#file');E('draw()');w(400);ck('old flagged','შესავსებია' in g.inner_text('#main'))
    g.locator('#ls [data-a=open]',has_text='ძველი').first.click(timeout=4000);w(300);c('save');w(500);ck('old asks',E('!!W'));g.select_option('#f-kind','ხელშეკრულება');c('save');w(1200);ck('old saved',sql("select count(*) from safety.records where data->>'kind'='ხელშეკრულება'"),'1')
    # other tabs unaffected
    g.goto(U+'#order/new');w(300);c('save');w(900);ck('other tab saves draft',sql("select count(*) from safety.records where m='order'"),'1')
print('FAILED',bad,er)
