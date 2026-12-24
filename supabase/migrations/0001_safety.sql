-- შრომის უსაფრთხოება: ბაზა. ცხრილებთან პირდაპირი წვდომა არავის აქვს, მხოლოდ safety_api ფუნქციით.
create schema if not exists safety;
revoke all on schema safety from public;
create table safety.users(id uuid primary key references auth.users(id) on delete cascade,email text not null unique,name text not null,super boolean not null default false,created timestamptz not null default now(),seen timestamptz);
create table safety.companies(id uuid primary key default gen_random_uuid(),data jsonb not null,status text not null check(status in('wait','on','off')),mods jsonb not null default '[]',ver int not null default 1,seq bigint not null default 1,grant_until timestamptz,created timestamptz not null default now(),used timestamptz);
create table safety.members(co uuid not null references safety.companies(id) on delete cascade,u uuid not null references safety.users(id) on delete cascade,role text not null check(role in('admin','spec','worker')),staff text,primary key(co,u));
create index on safety.members(u);
create table safety.records(co uuid not null references safety.companies(id) on delete cascade,id text not null,m text not null,data jsonb not null,ver int not null default 1,seq bigint not null,gone boolean not null default false,by_u uuid,up timestamptz not null default now(),primary key(co,id));
create index on safety.records(co,seq);
create table safety.history(n bigint generated always as identity primary key,co uuid not null references safety.companies(id) on delete cascade,id text not null,ver int not null,data jsonb not null,by_u uuid,at timestamptz not null);
create index on safety.history(co,id);
create table safety.tokens(hash text primary key,type text not null check(type in('invite','reset','setup')),email text,co uuid references safety.companies(id) on delete cascade,role text,staff text,exp timestamptz not null);
create table safety.tries(k text not null,at timestamptz not null default now());
create index on safety.tries(k,at);
create table safety.audit(n bigint generated always as identity primary key,co uuid,u uuid,act text not null,ref text not null default '',at timestamptz not null default now());
create index on safety.audit(co,at);
create table safety.settings(name text primary key,v jsonb not null);
create table safety.drives(co uuid primary key references safety.companies(id) on delete cascade,email text not null,enc text not null,folder text not null,bk jsonb not null default '{}',bk_at timestamptz,broken boolean not null default false,by_u uuid,at timestamptz not null default now());
create table safety.files(co uuid not null references safety.companies(id) on delete cascade,id text not null check(id~'^[a-z0-9]{8,40}$'),drive text not null,name text not null,type text not null,size bigint not null,by_u uuid,at timestamptz not null default now(),primary key(co,id));
do $$declare t text;begin foreach t in array array['users','companies','members','records','history','tokens','tries','audit','settings','drives','files'] loop execute format('alter table safety.%I enable row level security',t);execute format('revoke all on safety.%I from public,anon,authenticated',t);end loop;end$$;

create function safety.err(code int,msg text) returns void language plpgsql set search_path='' as $$begin raise exception using errcode='PT'||code,message=msg;end$$;
create function safety.mods() returns text[] language sql immutable set search_path='' as $$select array['task','staff','brief','train','med','ppe','ins','risk','review','insp','issue','permit','equip','fire','drill','contr','inc','near','prof','order','instr','file']$$;
create function safety.log(c uuid,a text,r text default '') returns void language sql set search_path='' as $$insert into safety.audit(co,u,act,ref) values(c,auth.uid(),a,left(r,190))$$;
create function safety.lim(key text,mx int,mins int) returns void language plpgsql set search_path='' as $$begin
 delete from safety.tries where at<now()-interval '1 day';
 if (select count(*) from safety.tries where k=key and at>now()-make_interval(mins=>mins))>=mx then perform safety.err(429,'ბევრი მცდელობა იყო. სცადე ცოტა ხანში.');end if;insert into safety.tries(k) values(key);end$$;
create function safety.tok(ty text,em text,h int,c uuid default null,r text default null,st text default null) returns text language plpgsql set search_path='' as $$declare t text:=replace(gen_random_uuid()::text||gen_random_uuid()::text,'-','');begin
 insert into safety.tokens values(encode(sha256(convert_to(t,'utf8')),'hex'),ty,em,c,r,st,now()+make_interval(hours=>h));return t;end$$;
create function safety.s(p jsonb,key text,mx int default 190) returns text language plpgsql immutable set search_path='' as $$begin if jsonb_typeof(p->key) in('object','array','boolean') then perform safety.err(400,'არასწორი მონაცემი.');end if;return left(btrim(coalesce(p->>key,'')),mx);end$$;
create function safety.email(p jsonb) returns text language plpgsql immutable set search_path='' as $$declare e text:=lower(safety.s(p,'email'));begin if e!~'^[^@\s<>"'']+@[^@\s<>"'']+\.[a-z0-9-]{2,}$' then perform safety.err(400,'მეილი არასწორია.');end if;return e;end$$;
create function safety.cdata(d jsonb) returns jsonb language plpgsql immutable set search_path='' as $$declare o jsonb:='{}';k text;v jsonb;h jsonb:='{}';t jsonb:='{}';begin
 foreach k in array array['n','code','adr','tel','act','dir','spec','sect'] loop o:=o||jsonb_build_object(k,safety.s(d,k,300));end loop;
 if o->>'n'='' then perform safety.err(400,'ჩაწერე კომპანიის სახელი.');end if;
 foreach k in array array['cnt','rev'] loop o:=o||jsonb_build_object(k,case when d->>k~'^[1-9][0-9]{0,5}$' then to_jsonb((d->>k)::int) else '""'::jsonb end);end loop;
 if jsonb_typeof(d->'hide')='object' then for k,v in select * from jsonb_each(d->'hide') loop if k=any(safety.mods()) and jsonb_typeof(v)='boolean' then h:=h||jsonb_build_object(k,v);end if;end loop;end if;
 if jsonb_typeof(d->'test')='object' then for k,v in select * from jsonb_each(d->'test') loop if k~'^[a-z0-9]{1,10}$' and v->>'a' in('y','n','x') then t:=t||jsonb_build_object(k,jsonb_build_object('a',v->>'a','at',case when v->>'at'~'^[0-9]{1,15}$' then (v->>'at')::bigint else 0 end));end if;end loop;end if;
 return o||jsonb_build_object('hide',h,'test',t);end$$;
create function safety.rdata(r jsonb,c uuid) returns jsonb language plpgsql stable set search_path='' as $$declare k text;v jsonb;f jsonb;i text;g jsonb;begin
 if jsonb_typeof(r) is distinct from 'object' or coalesce(r->>'id','')!~'^[a-z0-9]{8,40}$' or not coalesce(r->>'m','')=any(safety.mods()) then perform safety.err(400,'არასწორი ჩანაწერი.');end if;
 if length(r::text)>4000000 then perform safety.err(413,'ჩანაწერი ძალიან დიდია.');end if;
 for k,v in select * from jsonb_each(r) loop
  if k!~'^[A-Za-z0-9]{1,12}$' then perform safety.err(400,'არასწორი ველი.');end if;
  if k='sigs' then if jsonb_typeof(v)<>'object' then perform safety.err(400,'არასწორი ხელმოწერა.');end if;
   for i,g in select * from jsonb_each(v) loop if i!~'^[a-z0-9]{8,40}$' or jsonb_typeof(g)<>'string' or length(g#>>'{}')>200000 or (g#>>'{}')!~'^data:image/png;base64,[A-Za-z0-9+/=]+$' then perform safety.err(400,'არასწორი ხელმოწერა.');end if;end loop;
  elsif k in('files','after') then if jsonb_typeof(v)<>'array' then perform safety.err(400,'არასწორი ფაილი.');end if;
   for f in select * from jsonb_array_elements(v) loop if coalesce(f->>'id','')!~'^[a-z0-9]{8,40}$' or jsonb_typeof(f->'size') is distinct from 'number' or jsonb_typeof(f->'name') is distinct from 'string' then perform safety.err(400,'არასწორი ფაილი.');end if;
    if not exists(select 1 from safety.files o where o.co=c and o.id=f->>'id') then perform safety.err(400,'ფაილი ვერ მოიძებნა: '||(f->>'name'));end if;end loop;
  elsif k in('l','s','l2','s2') then if coalesce(v#>>'{}','')!~'^[1-5]?$' then perform safety.err(400,'არასწორი ქულა.');end if;end if;end loop;
 return r||jsonb_build_object('co',c);end$$;
create function safety.crow(c safety.companies) returns jsonb language sql stable set search_path='' as $$select c.data||jsonb_build_object('id',c.id,'status',c.status,'ver',c.ver,'mods',c.mods,'grant',c.grant_until)$$;
-- როლი კომპანიაში: ყველა მოთხოვნა ამაზე გადის
create function safety.role_of(c uuid) returns text language sql stable security definer set search_path='' as $$select coalesce((select m.role from safety.members m join safety.companies k on k.id=m.co where m.co=c and m.u=auth.uid() and k.status='on'),(select 'support' from safety.companies k join safety.users u on u.id=auth.uid() where k.id=c and k.status='on' and u.super and k.grant_until>now()))$$;
create function safety.mine(c uuid,st text) returns setof safety.records language sql stable security definer set search_path='' as $$select * from safety.records r where r.co=c and not r.gone and r.m in('brief','ppe','order','instr','permit') and coalesce(r.data->>'del','')='' and (r.data->'staff'=to_jsonb(st) or (jsonb_typeof(r.data->'staff')='array' and r.data->'staff'?st))$$;
create function safety.need(c text,roles text[],lock boolean default false) returns safety.companies language plpgsql security definer set search_path='' as $$declare k safety.companies;r text;begin
 if auth.uid() is null then perform safety.err(401,'შედი სისტემაში.');end if;if coalesce(c,'')!~'^[0-9a-f-]{36}$' then perform safety.err(404,'კომპანია ვერ მოიძებნა.');end if;
 if lock then select * into k from safety.companies where id=c::uuid for update;else select * into k from safety.companies where id=c::uuid;end if;
 r:=safety.role_of(c::uuid);if r is null then if exists(select 1 from safety.members where co=c::uuid and u=auth.uid()) then perform safety.err(403,case k.status when 'wait' then 'განაცხადი დამტკიცებას ელოდება.' else 'კომპანია შეჩერებულია.' end);end if;perform safety.err(404,'კომპანია ვერ მოიძებნა.');end if;
 if not r=any(roles) then perform safety.err(403,'ამის უფლება არ გაქვს.');end if;return k;end$$;
create function safety.put(c uuid,d jsonb,o safety.records,sq bigint) returns int language plpgsql security definer set search_path='' as $$begin
 if o.id is not null then insert into safety.history(co,id,ver,data,by_u,at) values(c,o.id,o.ver,o.data,o.by_u,o.up);update safety.records set data=d,ver=ver+1,seq=sq,by_u=auth.uid(),up=now() where co=c and id=o.id;return o.ver+1;end if;
 insert into safety.records(co,id,m,data,seq,by_u) values(c,d->>'id',d->>'m',d,sq,auth.uid());return 1;end$$;
create function safety.stamp(a text) returns jsonb language sql stable set search_path='' as $$select jsonb_build_object('t',to_char(now() at time zone 'Asia/Tbilisi','YYYY-MM-DD"T"HH24:MI'),'a',a)$$;

create function public.safety_api(a text,p jsonb default '{}') returns jsonb language plpgsql security definer set search_path='' as $$
declare me safety.users;k safety.companies;c uuid;d jsonb;x jsonb;o safety.records;sq bigint;vs jsonb:='{}';cf jsonb:='[]';cv int;cc jsonb;ro text;st text;t text;e text;i text;r record;td text:=to_char(now() at time zone 'Asia/Tbilisi','YYYY-MM-DD');tk safety.tokens;
begin
if auth.uid() is null then perform safety.err(401,'შედი სისტემაში.');end if;
select * into me from safety.users where id=auth.uid();
-- არსებული ანგარიშით კომპანიაში შესვლა ან განაცხადი
if a in('join','register') then
 e:=lower((select u.email from auth.users u where u.id=auth.uid()));
 if a='join' then select * into tk from safety.tokens where hash=encode(sha256(convert_to(safety.s(p,'t'),'utf8')),'hex') and exp>now() and type in('invite','setup') for update;if tk.hash is null then perform safety.err(410,'ბმული ვადაგასულია ან უკვე გამოყენებულია.');end if;if tk.email is not null and tk.email<>e then perform safety.err(403,'მოწვევა სხვა მეილზეა გაცემული.');end if;end if;
 if me.id is null then insert into safety.users(id,email,name) values(auth.uid(),e,coalesce(nullif(safety.s(p,'name'),''),e)) returning * into me;end if;
 if a='register' then perform safety.lim('reg:'||auth.uid(),5,1440);insert into safety.companies(data,status) values(safety.cdata(p->'c'),'wait') returning id into c;insert into safety.members values(c,me.id,'admin');return '{"ok":1}';end if;
 if tk.type='setup' then update safety.users set super=true where id=me.id;delete from safety.tokens where type='setup';
 else if exists(select 1 from safety.members where co=tk.co and u=me.id) then perform safety.err(400,'ამ კომპანიაში უკვე ხარ.');end if;insert into safety.members values(tk.co,me.id,tk.role,tk.staff);delete from safety.tokens where hash=tk.hash;end if;return '{"ok":1}';end if;
if a='me' then if me.id is null then return jsonb_build_object('u',jsonb_build_object('id',auth.uid(),'name','','email','','super',false,'new',true),'cos','[]'::jsonb,'tpl','{}'::jsonb);end if;
 update safety.users set seen=now() where id=me.id;
 return jsonb_build_object('u',jsonb_build_object('id',me.id,'name',me.name,'email',me.email,'super',me.super),'cos',coalesce((select jsonb_agg(jsonb_build_object('id',q.id,'n',q.n,'status',q.status,'role',q.role) order by q.created) from(select k2.id,k2.data->>'n' n,k2.status,m.role,k2.created from safety.members m join safety.companies k2 on k2.id=m.co where m.u=me.id union all select k2.id,k2.data->>'n',k2.status,'support',k2.created from safety.companies k2 where me.super and k2.grant_until>now() and not exists(select 1 from safety.members m where m.co=k2.id and m.u=me.id))q),'[]'),'tpl',coalesce((select v from safety.settings where settings.name='tpl'),'{}'));end if;
if me.id is null then perform safety.err(403,'ანგარიში ჯერ არც ერთ კომპანიას არ უკავშირდება.');end if;

if a='pull' then k:=safety.need(p->>'co',array['admin','spec','support']);ro:=safety.role_of(k.id);sq:=coalesce((p->>'since')::bigint,0);if sq=0 then update safety.companies set used=now() where id=k.id;if ro='support' then perform safety.log(k.id,'support-open');end if;end if;
 return jsonb_build_object('role',ro,'drive',(select jsonb_build_object('email',z.email,'broken',z.broken,'bk',z.bk_at) from safety.drives z where z.co=k.id),'seq',k.seq,'c',safety.crow(k),'recs',coalesce((select jsonb_agg(jsonb_build_object('id',q.id,'v',q.ver,'d',case when q.gone then null else q.data end)) from safety.records q where q.co=k.id and q.seq>sq),'[]'));
elsif a='push' then k:=safety.need(p->>'co',array['admin','spec'],true);c:=k.id;ro:=safety.role_of(c);sq:=k.seq+1;
 if jsonb_array_length(coalesce(p->'recs','[]'))>1000 then perform safety.err(413,'ერთ ჯერზე ძალიან ბევრი ჩანაწერია.');end if;
 for x in select * from jsonb_array_elements(coalesce(p->'recs','[]')) loop d:=x->'d';o:=null;select * into o from safety.records where co=c and id=d->>'id';
  if coalesce(d->'ok','null')<>'null' then d:=d||jsonb_build_object('ok',case when o.id is not null and coalesce(o.data->'ok','null')<>'null' then o.data->'ok' else jsonb_build_object('by',me.name,'at',td) end);else d:=d-'ok';end if;
  d:=safety.rdata(d,c);
  if o.id is not null and (o.gone or o.ver<>coalesce((x->>'v')::int,0)) then cf:=cf||jsonb_build_object('id',o.id,'v',o.ver,'d',case when o.gone then null else o.data end);continue;end if;
  if o.id is not null then if o.m<>d->>'m' then perform safety.err(400,'ტიპის შეცვლა არ შეიძლება.');end if;
   if o.data?'ok' then if d?'ok' then if (o.data-array['sigs','log','up'])<>(d-array['sigs','log','up']) then perform safety.err(409,'დამტკიცებული დოკუმენტი ჯერ უნდა გაიხსნას.');end if;else perform safety.log(c,'unlock',o.m||':'||o.id);end if;elsif d?'ok' then perform safety.log(c,'approve',o.m||':'||o.id);end if;end if;
  vs:=vs||jsonb_build_object(d->>'id',safety.put(c,d,o,sq));end loop;
 for i in select * from jsonb_array_elements_text(coalesce(p->'del','[]')) loop if ro<>'admin' then perform safety.err(403,'სამუდამოდ წაშლა მხოლოდ კომპანიის ადმინს შეუძლია.');end if;o:=null;select * into o from safety.records where co=c and id=i and not gone;if o.id is not null then if o.data?'ok' then perform safety.err(409,'დამტკიცებული დოკუმენტის წაშლა არ შეიძლება.');end if;update safety.records set gone=true,seq=sq,ver=ver+1,up=now() where co=c and id=i;perform safety.log(c,'erase',o.m||':'||i);end if;end loop;
 cv:=k.ver;if p?'c' then if coalesce((p->>'cv')::int,0)<>cv then cc:=safety.crow(k);else cv:=cv+1;update safety.companies set data=safety.cdata(p->'c'),ver=cv where id=c;end if;end if;
 update safety.companies set seq=sq,used=now() where id=c;return jsonb_build_object('v',vs,'conf',cf,'cv',cv,'cc',cc,'seq',sq,'prev',sq-1);
elsif a='users' then k:=safety.need(p->>'co',array['admin']);return jsonb_build_object('users',(select jsonb_agg(jsonb_build_object('id',u.id,'name',u.name,'email',u.email,'seen',u.seen,'role',m.role,'staff',m.staff) order by u.name) from safety.members m join safety.users u on u.id=m.u where m.co=k.id),'inv',coalesce((select jsonb_agg(jsonb_build_object('h',left(q.hash,16),'email',q.email,'role',q.role,'exp',q.exp)) from safety.tokens q where q.co=k.id and q.type='invite' and q.exp>now()),'[]'),'log',coalesce((select jsonb_agg(z) from(select l.at,l.act,l.ref,u.name from safety.audit l left join safety.users u on u.id=l.u where l.co=k.id order by l.n desc limit 60)z),'[]'));
elsif a='invite' then k:=safety.need(p->>'co',array['admin']);e:=safety.email(p);ro:=safety.s(p,'role');if not ro=any(array['admin','spec','worker']) then perform safety.err(400,'აირჩიე როლი.');end if;perform safety.lim('inv:'||k.id,200,60);
 if ro='worker' then st:=safety.s(p,'staff');if not exists(select 1 from safety.records q where q.co=k.id and q.id=st and q.m='staff' and not q.gone) then perform safety.err(400,'აირჩიე თანამშრომელი სიიდან.');end if;end if;
 if exists(select 1 from safety.members m join safety.users u on u.id=m.u where m.co=k.id and u.email=e) then perform safety.err(400,'ეს მეილი უკვე დამატებულია.');end if;delete from safety.tokens where co=k.id and email=e and type='invite';t:=safety.tok('invite',e,168,k.id,ro,st);perform safety.log(k.id,'invite',e||': '||ro);return jsonb_build_object('t',t);
elsif a='uninvite' then k:=safety.need(p->>'co',array['admin']);delete from safety.tokens where co=k.id and type='invite' and left(hash,16)=safety.s(p,'h');return '{"ok":1}';
elsif a='resetlink' then k:=safety.need(p->>'co',array['admin']);i:=safety.s(p,'u');select u.* into r from safety.users u join safety.members m on m.u=u.id and m.co=k.id where u.id::text=i and u.id<>me.id;if r.id is null then perform safety.err(404,'მომხმარებელი ვერ მოიძებნა.');end if;
 if r.super or exists(select 1 from safety.members m where m.u=r.id and m.co<>k.id) then perform safety.err(403,'ეს ადამიანი სხვა კომპანიაშიც მუშაობს. პაროლს მთავარი ადმინი აღუდგენს.');end if;perform safety.log(k.id,'reset-link',r.email);return jsonb_build_object('t',safety.tok('reset',r.email,24));
elsif a='role' then k:=safety.need(p->>'co',array['admin'],true);i:=safety.s(p,'u');ro:=safety.s(p,'role');select * into r from safety.members m where m.co=k.id and m.u::text=i;if r.u is null then perform safety.err(404,'მომხმარებელი ვერ მოიძებნა.');end if;
 if r.role='admin' and ro<>'admin' and (select count(*) from safety.members m where m.co=k.id and m.role='admin')<2 then perform safety.err(400,'კომპანიას ერთი ადმინი მაინც უნდა ჰყავდეს.');end if;
 if ro='' then delete from safety.members m where m.co=k.id and m.u=r.u;elsif ro in('admin','spec') then update safety.members m set role=ro where m.co=k.id and m.u=r.u;else perform safety.err(400,'ამ როლისთვის ხელახლა მოიწვიე.');end if;perform safety.log(k.id,case when ro='' then 'remove-user' else 'role' end,i||': '||ro);return '{"ok":1}';
elsif a='grant' then k:=safety.need(p->>'co',array['admin']);update safety.companies set grant_until=case when p->>'on' in('1','true') then now()+interval '24 hours' end where id=k.id returning * into k;perform safety.log(k.id,case when k.grant_until is null then 'support-off' else 'support-on' end);return jsonb_build_object('until',k.grant_until);
elsif a='drive-off' then k:=safety.need(p->>'co',array['admin']);delete from safety.drives z where z.co=k.id;perform safety.log(k.id,'drive-off');return '{"ok":1}';
elsif a='drive-check' then t:=safety.s(p,'op');if t='admin' then k:=safety.need(p->>'co',array['admin']);elsif t='bk' then k:=safety.need(p->>'co',array['admin','spec']);elsif t='put' then k:=safety.need(p->>'co',array['admin','spec','worker']);if safety.s(p,'id')!~'^[a-z0-9]{8,40}$' or exists(select 1 from safety.files z where z.co=k.id and z.id=safety.s(p,'id')) then perform safety.err(400,'არასწორი ნომერი.');end if;if safety.role_of(k.id)='worker' then perform safety.lim('wu:'||me.id,30,60);end if;
 else k:=safety.need(p->>'co',array['admin','spec','support','worker']);i:=safety.s(p,'id');if safety.role_of(k.id)='worker' then select staff into st from safety.members where co=k.id and u=me.id;if not exists(select 1 from safety.files z where z.co=k.id and z.id=i and z.by_u=me.id) and not exists(select 1 from safety.mine(k.id,st) q where q.m<>'ppe' and q.data->'files' @> jsonb_build_array(jsonb_build_object('id',i))) then perform safety.err(404,'ფაილი ვერ მოიძებნა.');end if;end if;end if;return jsonb_build_object('uid',me.id,'n',k.data->>'n');
elsif a='my' then k:=safety.need(p->>'co',array['worker']);select staff into st from safety.members where co=k.id and u=me.id;return jsonb_build_object('n',k.data->>'n','me',coalesce((select q.data->>'n' from safety.records q where q.co=k.id and q.id=st),''),'docs',coalesce((select jsonb_agg(jsonb_build_object('id',q.id,'m',q.m,'date',coalesce(q.data->>'date',''),'t',coalesce(q.data->>'n',q.data->>'topic',q.data->>'kind',''),'x',coalesce(q.data->>'x',''),'ms',coalesce(q.data->>'ms',''),'items',coalesce(q.data->'items','[]'),'desc',coalesce(q.data->>'desc',''),'signed',coalesce(q.data->'sigs'?st,false),'files',case when q.m='ppe' then '[]' else coalesce((select jsonb_agg(jsonb_build_object('id',f->>'id','name',f->>'name')) from jsonb_array_elements(q.data->'files') f),'[]') end)) from safety.mine(k.id,st) q),'[]'));
elsif a='sign' then k:=safety.need(p->>'co',array['worker'],true);select staff into st from safety.members where co=k.id and u=me.id;select * into o from safety.mine(k.id,st) q where q.id=safety.s(p,'id');if o.id is null then perform safety.err(404,'დოკუმენტი ვერ მოიძებნა.');end if;if o.data->'sigs'?st then perform safety.err(400,'უკვე ხელმოწერილია.');end if;
 d:=o.data||jsonb_build_object('sigs',coalesce(o.data->'sigs','{}')||jsonb_build_object(st,p->'sig'),'log',coalesce(o.data->'log','[]')||safety.stamp('ხელი მოაწერა: '||me.name||' (საკუთარი ანგარიშიდან)'));perform safety.put(k.id,safety.rdata(d,k.id),o,k.seq+1);update safety.companies set seq=k.seq+1 where id=k.id;perform safety.log(k.id,'sign',o.m||':'||o.id);return '{"ok":1}';
elsif a='report' then k:=safety.need(p->>'co',array['worker'],true);perform safety.lim('rp:'||me.id,30,60);t:=safety.s(p,'x',2000);if t='' then perform safety.err(400,'დაწერე, რა ნახე.');end if;
 d:=jsonb_build_object('id','w'||left(replace(gen_random_uuid()::text,'-',''),20),'m','issue','at',floor(extract(epoch from now())*1000),'x',t,'place',safety.s(p,'place'),'date',td,'src','თანამშრომლის შეტყობინება','due',to_char((now() at time zone 'Asia/Tbilisi')+interval '1 day','YYYY-MM-DD'),'log',jsonb_build_array(safety.stamp('შეტყობინება: '||me.name)),
  'files',coalesce((select jsonb_agg(jsonb_build_object('id',f->>'id','name',left(f->>'name',190),'type',b.type,'size',b.size)) from jsonb_array_elements(coalesce(p->'files','[]')) f join safety.files b on b.co=k.id and b.id=f->>'id' and b.by_u=me.id),'[]'));
 perform safety.put(k.id,safety.rdata(d,k.id),null,k.seq+1);update safety.companies set seq=k.seq+1 where id=k.id;return '{"ok":1}';
end if;
-- მთავარი ადმინი: კომპანიის ბარათი და სტატისტიკა, ჩანაწერების გარეშე
if not me.super then perform safety.err(403,'ამის უფლება არ გაქვს.');end if;
if a='s-list' then return jsonb_build_object('cos',coalesce((select jsonb_agg(jsonb_build_object('id',q.id,'n',q.data->>'n','code',q.data->>'code','tel',q.data->>'tel','sect',q.data->>'sect','cnt',q.data->'cnt','status',q.status,'mods',q.mods,'used',q.used,'created',q.created,'grant',case when q.grant_until>now() then q.grant_until end,'nr',(select count(*) from safety.records z where z.co=q.id and not z.gone),'nu',(select count(*) from safety.members z where z.co=q.id),'sz',(select coalesce(sum(z.size),0) from safety.files z where z.co=q.id),'drive',(select not z.broken from safety.drives z where z.co=q.id),'adm',coalesce((select jsonb_agg(jsonb_build_object('id',u.id,'name',u.name,'email',u.email)) from safety.members m join safety.users u on u.id=m.u where m.co=q.id and m.role='admin'),'[]')) order by q.status='wait' desc,q.created desc) from safety.companies q),'[]'));
elsif a='s-status' then t:=safety.s(p,'status');if t not in('on','off') then perform safety.err(400,'არასწორი სტატუსი.');end if;update safety.companies set status=t where id::text=safety.s(p,'co') returning id into c;if c is null then perform safety.err(404,'ვერ მოიძებნა.');end if;perform safety.log(c,'status',t);return '{"ok":1}';
elsif a='s-mods' then update safety.companies set mods=coalesce((select jsonb_agg(z) from jsonb_array_elements_text(p->'mods') z where z=any(safety.mods())),'[]') where id::text=safety.s(p,'co') returning id into c;perform safety.log(c,'mods');return '{"ok":1}';
elsif a='s-new' then insert into safety.companies(data,status) values(safety.cdata(p->'c'),'on') returning id into c;if p->>'self' in('1','true') then insert into safety.members values(c,me.id,'admin');return jsonb_build_object('id',c);end if;return jsonb_build_object('id',c,'t',safety.tok('invite',safety.email(p),168,c,'admin'));
elsif a='s-reset' then select u.* into r from safety.users u where u.id::text=safety.s(p,'u') and not u.super;if r.id is null then perform safety.err(404,'მომხმარებელი ვერ მოიძებნა.');end if;for c in select m.co from safety.members m where m.u=r.id loop perform safety.log(c,'reset-link',r.email||' (მთავარი ადმინი)');end loop;return jsonb_build_object('t',safety.tok('reset',r.email,24));
elsif a='s-tpl' then d:='{"order":{},"instr":{}}';foreach t in array array['order','instr'] loop for i,x in select * from jsonb_each(coalesce(p->'tpl'->t,'{}')) loop if jsonb_typeof(x)='string' and length(x#>>'{}') between 1 and 50000 then d:=jsonb_set(d,array[t,left(i,190)],x);end if;end loop;end loop;insert into safety.settings values('tpl',d) on conflict on constraint settings_pkey do update set v=excluded.v;perform safety.log(null,'templates');return '{"ok":1}';end if;
perform safety.err(400,'უცნობი მოთხოვნა.');end$$;

-- ბმულების შემოწმება სერვერის ფუნქციისთვის (მხოლოდ service_role)
create function public.safety_token(p jsonb) returns jsonb language plpgsql security definer set search_path='' as $$declare tk safety.tokens;u record;begin
 perform safety.lim('ip:'||coalesce(p->>'ip',''),60,60);
 if p->>'do'='signup' then return jsonb_build_object('exists',exists(select 1 from auth.users z where lower(z.email)=safety.email(p)));end if;
 select * into tk from safety.tokens where hash=encode(sha256(convert_to(safety.s(p,'t'),'utf8')),'hex') and exp>now();if tk.hash is null then perform safety.err(410,'ბმული ვადაგასულია ან უკვე გამოყენებულია.');end if;
 select z.id into u from auth.users z where lower(z.email)=tk.email;
 if p->>'do'='use' then delete from safety.tokens where hash=tk.hash;end if;
 return jsonb_build_object('type',tk.type,'email',tk.email,'uid',u.id,'exists',u.id is not null,'n',coalesce((select data->>'n' from safety.companies where id=tk.co),''));end$$;
-- Google Drive: გასაღებს და ფაილის მისამართს მხოლოდ სერვერის ფუნქცია კითხულობს
create function public.safety_drive(p jsonb) returns jsonb language plpgsql security definer set search_path='' as $$declare c uuid:=(p->>'co')::uuid;d safety.drives;f safety.files;begin
 if p->>'do'='save' then insert into safety.drives(co,email,enc,folder,by_u) values(c,p->>'email',p->>'enc',p->>'folder',(p->>'uid')::uuid) on conflict on constraint drives_pkey do update set email=excluded.email,enc=excluded.enc,folder=case when safety.drives.email=excluded.email then safety.drives.folder else excluded.folder end,by_u=excluded.by_u,at=now(),broken=false,bk=case when safety.drives.email=excluded.email then safety.drives.bk else '{}' end;insert into safety.audit(co,u,act,ref) values(c,(p->>'uid')::uuid,'drive-on',p->>'email');return '{"ok":1}';end if;
 select * into d from safety.drives where co=c;if d.co is null then perform safety.err(409,'Google Drive დაკავშირებული არ არის. ეს კომპანიის ადმინმა უნდა გააკეთოს: პარამეტრები.');end if;
 if p->>'do'='broken' then update safety.drives set broken=true where co=c;return '{}';
 elsif p->>'do'='add' then insert into safety.files(co,id,drive,name,type,size,by_u) values(c,p->>'id',p->>'drive',left(p->>'name',190),left(p->>'type',100),(p->>'size')::bigint,(p->>'uid')::uuid);return '{}';
 elsif p->>'do'='bk' then update safety.drives set bk=bk||jsonb_build_object(p->>'month',p->>'drive'),bk_at=now() where co=c;return '{}';end if;
 if p?'id' then select * into f from safety.files where co=c and id=p->>'id';end if;
 return jsonb_build_object('enc',d.enc,'email',d.email,'folder',d.folder,'bk',d.bk,'file',case when f.id is not null then jsonb_build_object('drive',f.drive,'type',f.type,'name',f.name) end);end$$;
revoke all on all functions in schema safety from public,anon,authenticated;revoke all on function public.safety_api(text,jsonb),public.safety_token(jsonb),public.safety_drive(jsonb) from public,anon,authenticated;
grant execute on function public.safety_api(text,jsonb) to authenticated;grant execute on function public.safety_token(jsonb),public.safety_drive(jsonb) to service_role;

