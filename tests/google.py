from playwright.sync_api import sync_playwright as P
import urllib.parse as up
exec(open('t.py').read().split("setup=sql")[0])
setup=sql("select safety.tok('setup',null,168)")
with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');seen=[]
    def new():
        g=b.new_context(viewport={'width':1000,'height':900}).new_page();g.on('pageerror',lambda e:er.append(str(e)));g.goto(U);g.wait_for_selector('#em');return g
    def c(g,a,v=None): g.locator(('dialog ' if g.locator('dialog[open]').count() else '')+f'[data-a="{a}"]'+(f'[data-v="{v}"]' if v is not None else '')).first.click()
    def goo(g,mail,cancel=False):
        g.unroute_all()
        def f(r):
            q=up.parse_qs(r.request.url.split('?')[1]);seen.append(q);r.fulfill(status=302,headers={'location':U+('?error=access_denied' if cancel else '?code=L-'+mail)+'&state='+q['state'][0]})
        g.route('https://accounts.google.com/**',f);c(g,'glogin');g.wait_for_timeout(1800)
    api=lambda g,a,**k:g.evaluate("async([a,k])=>{try{return[200,await api(a,k)]}catch(e){return[e.code,e.message]}}",[a,k])
    s=new();s.goto(U+'#t-'+setup);s.reload();s.wait_for_selector('#rn');s.fill('#em','boss@t.ge');s.fill('#rn','მთავარი');s.fill('#pw','superpass1234');c(s,'accept');s.wait_for_timeout(1300)
    n=new();n.screenshot(path='g1.png');c(n,'au','reg');n.screenshot(path='g2.png')
    goo(n,'x',True);ck('cancel',n.locator('#em').count(),1)
    goo(n,'Nino@Gmail.com');q=seen[-1];ck('scope/pkce',(q['scope'][0],q['code_challenge_method'][0],'access_type' in q),('openid email profile','S256',False));ck('reg screen, no password',(n.locator('#pw').count(),n.input_value('#rn')),(0,'გუგლ სახელი'));n.screenshot(path='g3.png')
    n.fill('#rc-n','შპს ნინო');c(n,'register');n.wait_for_timeout(1000);ck('waiting',n.inner_text('#main h1'),'განაცხადი განიხილება');ck('name',sql("select name from safety.users where email='nino@gmail.com'"),'გუგლ სახელი')
    n.evaluate("location.hash='me'");n.wait_for_timeout(300);ck('no old pw field',n.locator('#po').count(),0);n.fill('#pw','ninopass12345');c(n,'pwd');n.wait_for_timeout(900);ck('pw set',n.locator('#po').count(),1);ck('setpw twice',n.evaluate("async()=>post('/functions/v1/safety-auth',{a:'setpw',pass:'zzzzzzzzzzzz'},await bearer()).catch(e=>e.code)"),403)
    n.evaluate("location.hash='cos'");n.wait_for_timeout(300);c(n,'au','reg');n.fill('#rc-n','შპს ნინო ორი');c(n,'register');n.wait_for_timeout(1000);ck('second company',sql("select count(*) from safety.members m join safety.users u on u.id=m.u where u.email='nino@gmail.com'"),'2');n.screenshot(path='g4.png')
    m=new();m.fill('#em','nino@gmail.com');m.fill('#pw','ninopass12345');c(m,'login');m.wait_for_timeout(900);ck('password works too',m.evaluate("ME.email"),'nino@gmail.com')
    m=new();goo(m,'nino@gmail.com');ck('same account',(m.evaluate("CS.length"),sql("select count(*) from auth.users where email='nino@gmail.com'")),(2,'1'));ck('own password kept',m.evaluate("login('nino@gmail.com','ninopass12345').then(()=>1)"),1)
    # someone pre-registers victim's address
    x=new();c(x,'au','reg');x.fill('#rc-n','თაღლითი');x.fill('#rn','x');x.fill('#em','victim@gmail.com');x.fill('#pw','attacker12345');c(x,'register');x.wait_for_timeout(1000)
    v=new();goo(v,'victim@gmail.com');ck('notice','გაუქმდა' in v.inner_text('#toast'));ck('attacker pw dead',x.evaluate("login('victim@gmail.com','attacker12345').catch(e=>e.code)"),400);y=x.evaluate("async()=>{const s=ses.get();s.exp=0;localStorage.setItem(SSK,JSON.stringify(s));return api('me').then(r=>!!r.u)}");ck('attacker session dead',y,False)
    v2=new();goo(v2,'victim@gmail.com');ck('second time no notice','გაუქმდა' in v2.inner_text('#toast'),False)
    # setup/owner account keeps password
    o=new();goo(o,'boss@t.ge');ck('owner is super',o.evaluate('ME.super'));sql("select 1")
    # unverified google mail
    w=new();goo(w,'unv@t.ge');ck('unverified refused',(w.evaluate('ME'),sql("select count(*) from auth.users where email='unv@t.ge'")),(None,'0'))
    # invites
    api(s,'s-new',c={'n':'შპს ს','cnt':'1'},self=True);s.reload();s.wait_for_timeout(1300);co=s.evaluate('D.cur')
    def inv(mail): return s.evaluate("async([c,m])=>(await api('invite',{co:c,email:m,role:'spec'})).link",[co,mail])
    L=inv('spec@gmail.com');i=new();i.goto(L);i.reload();i.wait_for_selector('[data-a=glogin]');i.screenshot(path='g5.png');goo(i,'other@gmail.com');ck('invite wrong mail refused',('სხვა მეილზეა' in i.inner_text('#toast'),i.evaluate('ROLE')),(True,''))
    i=new();i.goto(L);i.reload();i.wait_for_selector('[data-a=glogin]');goo(i,'spec@gmail.com');ck('invite ok',i.evaluate('ROLE'),'spec');ck('hint',seen[-1].get('login_hint'),['spec@gmail.com'])
    ck('forged state',new().evaluate("async()=>{sessionStorage.setItem('safety-gl',JSON.stringify({st:'a',k:'b'}));history.replaceState(null,'','?code=L-boss@t.ge&state=evil');return glBack()}"),False)
print('FAILED',bad,er)
