from playwright.sync_api import sync_playwright as P
src=open('flow.py').read();exec(open('t.py').read().split("setup=sql")[0]);SEED=src.split('SEED="""')[1].split('"""')[0]
setup=sql("select safety.tok('setup',null,168)")
with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);cx=b.new_context(viewport={'width':1908,'height':868},locale='ka-GE');g=cx.new_page();g.on('pageerror',lambda e:er.append(str(e)));w=g.wait_for_timeout;E=g.evaluate
    c=lambda a:g.locator(('dialog ' if g.locator('dialog[open]').count() else '')+f'[data-a="{a}"]').first.click()
    go=lambda h:(E('h=>{shut();location.hash=h}',h),w(250))
    g.goto(U+'#t-'+setup);g.wait_for_selector('#rn');g.fill('#em','boss@t.ge');g.fill('#rn','ადმინი');g.fill('#pw','superpass1234');c('accept');w(1300)
    go('sup');c('snew');g.fill('#rc-n','შპს ნიმუში');g.select_option('#sw','self');c('dosnew');w(1300);E(SEED);w(2500)
    ck('nav at left',E("$('nav').getBoundingClientRect().left"),0)
    ON="()=>{const a=document.querySelectorAll('nav a.on'),n=$('nav').getBoundingClientRect(),x=a[0]?.getBoundingClientRect();return[a.length,a[0]?.getAttribute('aria-current'),!!x&&x.top>=n.top-1&&x.bottom<=n.bottom+1,a[0]?.getAttribute('href')]}"
    for h in E("[...document.querySelectorAll('nav a')].map(a=>a.getAttribute('href').slice(1))"):
        go(h);r=E(ON);k=E("document.querySelector('.kick')?.textContent||''")
        if r[:3]!=[1,'page',True] or r[3]!='#'+h:ck('sel '+h,r)
        if h not in('home','test','plan','pack','rep') and not k:ck('kick '+h,k)
    print('tabs checked',E("document.querySelectorAll('nav a').length"))
    go('users');w(500);g.screenshot(path='m1.png');go('risk');g.screenshot(path='m2.png')
    # manual menu scroll survives background redraw
    E("$('nav').scrollTop=0");go('users');y=E("$('nav').scrollTop");E("$('nav').scrollTop=0;draw()");ck('no jump on redraw',E("$('nav').scrollTop"),0)
    go('risk/new');r=E(ON);ck('form keeps tab',r[3],'#risk')
    for W_,H_ in((1366,768),(1024,768),(901,700),(390,780),(360,700)):
        g.set_viewport_size({'width':W_,'height':H_})
        for h in('home','risk','users','staff','sup'):
            go(h);x=E('document.documentElement.scrollWidth')
            if x>W_:ck(f'overflow {W_} {h}',x)
        if W_==1366:go('brief');g.screenshot(path='m3.png')
    g.set_viewport_size({'width':390,'height':780});go('users');c('menu');w(200);ck('mobile menu shows selected',E(ON)[2]);g.screenshot(path='m4.png')
    g.locator('nav a[href="#risk"]').click();w(300);ck('menu closes',E("document.body.classList.contains('nav')"),False);g.screenshot(path='m5.png')
    g.emulate_media(color_scheme='dark');g.set_viewport_size({'width':1366,'height':768});go('risk');g.screenshot(path='m6.png')
print('BAD',bad,'ERR',er)
