-- კონტრაქტორის ნებართვები: მხოლოდ ახალი ცხრილები და ფუნქციები. არსებული ცხრილები, როლები და safety_api უცვლელია.
-- ჩართვა კომპანიაზე: safety.settings 'ptw' (კომპანიების ნომრების სია), მხოლოდ მთავარი ადმინი.
create table safety.ptw_cfg(co uuid primary key references safety.companies(id) on delete cascade,depts jsonb not null default '[]',rules jsonb not null default '{"hot":["dep","fire"],"height":["dep","hse"],"conf":["dep","hse"],"el":["dep","hse"],"lift":["dep","hse"],"dig":["dep"],"gen":["dep"]}');
create table safety.ptw_people(id uuid primary key default gen_random_uuid(),co uuid not null references safety.companies(id) on delete cascade,role text not null check(role in('com','dep','fire')),dept text,n text not null,u uuid references safety.users(id) on delete cascade,hash text unique,exp timestamptz);
create index on safety.ptw_people(co);create index on safety.ptw_people(u);
create table safety.ptw_con(id uuid primary key default gen_random_uuid(),co uuid not null references safety.companies(id) on delete cascade,dept text not null,data jsonb not null,till date not null,ws jsonb not null default '[]',docs jsonb not null default '{}',kinds text[] not null default '{}',sent boolean not null default false,adm boolean not null default false,fin boolean not null default false,link boolean not null default true,why text not null default '',note text not null default '',hash text unique,pin text,tries int not null default 0,lock_until timestamptz,created timestamptz not null default now());
create index on safety.ptw_con(co);
create table safety.ptw_per(co uuid not null references safety.companies(id) on delete cascade,id int not null,con uuid not null references safety.ptw_con(id) on delete cascade,kind text not null,x text not null,place text not null,f timestamptz not null,t timestamptz not null,crew jsonb not null,need text[] not null,ap jsonb not null default '{}',st text not null check(st in('wait','back','no','ok','run','stop','done','closed')),note text not null default '',log jsonb not null default '[]',primary key(co,id));
create index on safety.ptw_per(con);
create table safety.ptw_photo(id uuid primary key default gen_random_uuid(),co uuid not null,per int not null,what text not null,data text not null,at timestamptz not null default now(),foreign key(co,per) references safety.ptw_per(co,id) on delete cascade);
create index on safety.ptw_photo(co,per);
do $$declare t text;begin foreach t in array array['ptw_cfg','ptw_people','ptw_con','ptw_per','ptw_photo'] loop execute format('alter table safety.%I enable row level security',t);execute format('revoke all on safety.%I from public,anon,authenticated',t);end loop;end$$;
insert into safety.settings values('ptw','[]') on conflict do nothing;

create function safety.ptw_on(c uuid) returns boolean language sql stable set search_path='' as $$select exists(select 1 from safety.companies k join safety.settings z on z.name='ptw' where k.id=c and k.status='on' and z.v ? c::text)$$;
create function safety.ptw_hash(x text) returns text language sql immutable set search_path='' as $$select encode(sha256(convert_to(x,'utf8')),'hex')$$;
create function safety.ptw_day() returns date language sql stable set search_path='' as $$select (now() at time zone 'Asia/Tbilisi')::date$$;
create function safety.ptw_e(w text,x text) returns jsonb language sql stable set search_path='' as $$select jsonb_build_array(jsonb_build_object('t',now(),'w',w,'x',x))$$;
-- როლები ამ ტაბში: hse = კომპანიის ადმინი ან სპეციალისტი, დანარჩენი ptw_people-დან
create function safety.ptw_roles(c uuid) returns jsonb language sql stable set search_path='' as $$
 with m as(select x.role r from safety.members x where x.co=c and x.u=auth.uid() and x.role in('admin','spec')),q as(select z.role,z.dept from safety.ptw_people z where z.co=c and z.u=auth.uid())
 select jsonb_build_object('adm',exists(select 1 from m where r='admin'),'hse',exists(select 1 from m),'com',exists(select 1 from m) or exists(select 1 from q where role='com'),'fire',exists(select 1 from q where role='fire'),'dep',coalesce((select jsonb_agg(distinct dept) from q where role='dep'),'[]'))$$;
create function safety.ptw_wok(w jsonb,d date) returns boolean language sql immutable set search_path='' as $$select coalesce(w->>'brief','')<>'' and coalesce(w->>'cert','')>=to_char(d,'YYYY-MM-DD')$$;
create function safety.ptw_live(z safety.ptw_con) returns boolean language sql stable set search_path='' as $$select z.link and z.till>=safety.ptw_day()$$;
create function safety.ptw_cj(z safety.ptw_con) returns jsonb language sql stable set search_path='' as $$select z.data||jsonb_build_object('id',z.id,'dept',z.dept,'till',z.till,'ws',z.ws,'docs',z.docs,'kinds',z.kinds,'sent',z.sent,'adm',z.adm,'fin',z.fin,'link',safety.ptw_live(z),'why',z.why,'note',z.note,'opened',z.pin is not null)$$;
create function safety.ptw_pj(z safety.ptw_per) returns jsonb language sql stable set search_path='' as $$select jsonb_build_object('id',z.id,'con',z.con,'cn',q.data->>'n','safe',q.data->>'safe','dept',q.dept,'kind',z.kind,'x',z.x,'place',z.place,'f',z.f,'t',z.t,'crew',z.crew,'need',z.need,'ap',z.ap,'st',z.st,'note',z.note,'log',z.log,'ph',coalesce((select jsonb_agg(jsonb_build_object('id',h.id,'what',h.what) order by h.at) from safety.ptw_photo h where h.co=z.co and h.per=z.id),'[]')) from safety.ptw_con q where q.id=z.con$$;
create function safety.ptw_pic(c uuid,n int,w text,d text) returns void language plpgsql set search_path='' as $$begin
 if coalesce(d,'')='' then return;end if;if length(d)>400000 or d!~'^data:image/jpeg;base64,[A-Za-z0-9+/=]+$' then perform safety.err(400,'ფოტო ვერ მივიღეთ. სცადე სხვა ფოტო.');end if;
 if (select count(*) from safety.ptw_photo h where h.co=c and h.per=n)>=8 then perform safety.err(400,'ერთ ნებართვაზე 8 ფოტოზე მეტი ვერ დაემატება.');end if;insert into safety.ptw_photo(co,per,what,data) values(c,n,w,d);end$$;
-- ბოლო ნებართვის დახურვის შემდეგ ლინკი თვითონ უქმდება
create function safety.ptw_end(i uuid) returns boolean language plpgsql set search_path='' as $$begin
 update safety.ptw_con z set link=false,why='ყველა სამუშაო დასრულდა და ნებართვები დაიხურა.' where z.id=i and z.fin and z.link and not exists(select 1 from safety.ptw_per q where q.con=i and q.st not in('closed','no'));return found;end$$;
create function safety.ptw_txt(p jsonb,key text,msg text,mx int default 190) returns text language plpgsql stable set search_path='' as $$declare x text:=safety.s(p,key,mx);begin if x='' then perform safety.err(400,msg);end if;return x;end$$;
create function safety.ptw_date(x text,msg text) returns date language plpgsql stable set search_path='' as $$begin if coalesce(x,'')!~'^20[0-9]{2}-[01][0-9]-[0-3][0-9]$' then perform safety.err(400,msg);end if;return x::date;exception when datetime_field_overflow or invalid_datetime_format then perform safety.err(400,msg);end$$;

-- ორგანიზაციის მხარე
create function public.safety_ptw(p jsonb) returns jsonb language plpgsql security definer set search_path='' as $$
#variable_conflict use_variable
declare a text:=p->>'a';me safety.users;c uuid;r jsonb;k safety.ptw_con;n safety.ptw_per;h safety.ptw_people;g safety.ptw_cfg;x jsonb;y jsonb;i text;t text;ro text;cl text;e boolean;
begin
if auth.uid() is null then perform safety.err(401,'შედი სისტემაში.');end if;
select * into me from safety.users u where u.id=auth.uid();
if a='mine' then return coalesce((select jsonb_agg(jsonb_build_object('id',q.id,'n',q.data->>'n') order by q.created) from safety.companies q where safety.ptw_on(q.id) and (exists(select 1 from safety.members m where m.co=q.id and m.u=auth.uid() and m.role in('admin','spec')) or exists(select 1 from safety.ptw_people z where z.co=q.id and z.u=auth.uid()))),'[]');end if;
if a='accept' then
 select * into h from safety.ptw_people z where z.hash=safety.ptw_hash(safety.s(p,'t')) and z.exp>now() for update;
 if h.id is null or not safety.ptw_on(h.co) then perform safety.err(410,'ბმული ვადაგასულია ან უკვე გამოყენებულია.');end if;
 if me.id is null then insert into safety.users(id,email,name) select z.id,lower(z.email),coalesce(nullif(safety.s(p,'name'),''),h.n) from auth.users z where z.id=auth.uid();end if;
 update safety.ptw_people set u=auth.uid(),hash=null,exp=null where id=h.id;return jsonb_build_object('co',h.co);end if;
if me.id is null then perform safety.err(403,'ამის უფლება არ გაქვს.');end if;
if coalesce(p->>'co','')!~'^[0-9a-f-]{36}$' then perform safety.err(404,'კომპანია ვერ მოიძებნა.');end if;c:=(p->>'co')::uuid;
if not safety.ptw_on(c) then perform safety.err(403,'ეს ტაბი კომპანიისთვის ჩართული არ არის.');end if;
r:=safety.ptw_roles(c);if not((r->>'com')::boolean or (r->>'fire')::boolean or r->'dep'<>'[]') then perform safety.err(403,'ამის უფლება არ გაქვს.');end if;
if a='load' then
 insert into safety.ptw_cfg(co) values(c) on conflict do nothing;select * into g from safety.ptw_cfg z where z.co=c;
 return jsonb_build_object('n',(select q.data->>'n' from safety.companies q where q.id=c),'r',r,'me',me.name,'depts',g.depts,'rules',case when (r->>'hse')::boolean then g.rules end,
 'cons',coalesce((select jsonb_agg(case when (r->>'hse')::boolean then safety.ptw_cj(z) else safety.ptw_cj(z)-array['ws','docs'] end order by z.created desc) from safety.ptw_con z where z.co=c and ((r->>'com')::boolean or r->'dep' ? z.dept)),'[]'),
 'pers',coalesce((select jsonb_agg(safety.ptw_pj(q) order by q.id desc) from(select z.* from safety.ptw_per z join safety.ptw_con w on w.id=z.con where z.co=c and ((r->>'hse')::boolean or r->'dep' ? w.dept or (r->>'fire')::boolean and 'fire'=any(z.need)) order by z.st in('closed','no'),z.id desc limit 400)q),'[]'),
 'people',case when (r->>'adm')::boolean then coalesce((select jsonb_agg(jsonb_build_object('id',z.id,'role',z.role,'dept',z.dept,'n',coalesce(u.name,z.n),'email',u.email,'on',z.u is not null,'exp',z.exp) order by z.role,z.n) from safety.ptw_people z left join safety.users u on u.id=z.u where z.co=c),'[]') end);
elsif a='photo' then select z.* into n from safety.ptw_per z join safety.ptw_photo f on f.co=z.co and f.per=z.id where z.co=c and f.id::text=safety.s(p,'id');select z.* into k from safety.ptw_con z where z.id=n.con;
 if n.id is null or not((r->>'hse')::boolean or r->'dep' ? k.dept or (r->>'fire')::boolean and 'fire'=any(n.need)) then perform safety.err(404,'ფოტო ვერ მოიძებნა.');end if;return (select to_jsonb(f.data) from safety.ptw_photo f where f.id::text=safety.s(p,'id'));end if;

select * into g from safety.ptw_cfg z where z.co=c for update;if g.co is null then insert into safety.ptw_cfg(co) values(c) returning * into g;end if;
if a in('cfg','inv','unp') then if not (r->>'adm')::boolean then perform safety.err(403,'ეს მხოლოდ კომპანიის ადმინს შეუძლია.');end if;
 if a='cfg' then
  if p?'depts' then y:='[]';if jsonb_typeof(p->'depts')<>'array' or jsonb_array_length(p->'depts')>60 then perform safety.err(400,'არასწორი მონაცემი.');end if;
   for x in select * from jsonb_array_elements(p->'depts') loop if coalesce(x->>'id','')!~'^[a-z0-9]{1,24}$' then perform safety.err(400,'არასწორი მონაცემი.');end if;y:=y||jsonb_build_object('id',x->>'id','n',safety.ptw_txt(x,'n','ჩაწერე დეპარტამენტის სახელი.'));end loop;
   if exists(select 1 from(select z.dept d from safety.ptw_con z where z.co=c union select z.dept from safety.ptw_people z where z.co=c and z.dept is not null)q where not exists(select 1 from jsonb_array_elements(y) v where v->>'id'=q.d)) then perform safety.err(400,'ეს დეპარტამენტი უკვე გამოიყენება და ვერ წაიშლება.');end if;update safety.ptw_cfg set depts=y where co=c;end if;
  if p?'kind' then i:=p->>'kind';if not g.rules?i or p->>'role' not in('fire','hse') or jsonb_typeof(p->'on') is distinct from 'boolean' then perform safety.err(400,'არასწორი მონაცემი.');end if;
   select jsonb_agg(v) into y from unnest(array['dep','fire','hse']) v where case when v=p->>'role' then (p->>'on')::boolean else g.rules->i ? v end;update safety.ptw_cfg set rules=jsonb_set(g.rules,array[i],y) where co=c;end if;
 elsif a='inv' then ro:=safety.s(p,'role');if ro not in('com','dep','fire') then perform safety.err(400,'აირჩიე როლი.');end if;i:=case when ro='dep' then safety.s(p,'dept') end;
  if ro='dep' and not exists(select 1 from jsonb_array_elements(g.depts) v where v->>'id'=i) then perform safety.err(400,'აირჩიე დეპარტამენტი.');end if;
  if p->>'self'='true' then if exists(select 1 from safety.ptw_people z where z.co=c and z.u=me.id and z.role=ro and z.dept is not distinct from i) then perform safety.err(400,'ეს როლი უკვე გაქვს.');end if;insert into safety.ptw_people(co,role,dept,n,u) values(c,ro,i,me.name,me.id);
  else perform safety.lim('ptwi:'||c,200,60);t:=replace(gen_random_uuid()::text||gen_random_uuid()::text,'-','');insert into safety.ptw_people(co,role,dept,n,hash,exp) values(c,ro,i,safety.ptw_txt(p,'n','ჩაწერე სახელი და გვარი.'),safety.ptw_hash(t),now()+interval '7 days');return jsonb_build_object('t',t);end if;
 else delete from safety.ptw_people z where z.co=c and z.id::text=safety.s(p,'id');end if;
elsif a in('con','link','cut') then if not (r->>'com')::boolean then perform safety.err(403,'ეს კომერციულ განყოფილებას შეუძლია.');end if;
 if a='con' then y:='{}';foreach i in array array['n','code','pers','tel','safe','work','place'] loop y:=y||jsonb_build_object(i,safety.s(p->'d',i));end loop;
  if '' in(y->>'n',y->>'pers',y->>'tel',y->>'work',y->>'place') then perform safety.err(400,'შეავსე კომპანია, პასუხისმგებელი, კონტაქტი, სამუშაო და ადგილი.');end if;
  if not exists(select 1 from jsonb_array_elements(g.depts) v where v->>'id'=p->'d'->>'dept') then perform safety.err(400,'აირჩიე დეპარტამენტი.');end if;
  if p?'id' then select * into k from safety.ptw_con z where z.co=c and z.id::text=safety.s(p,'id');if k.id is null then perform safety.err(404,'კონტრაქტორი ვერ მოიძებნა.');end if;update safety.ptw_con set data=y,dept=p->'d'->>'dept',till=safety.ptw_date(p->'d'->>'till','მიუთითე ხელშეკრულების ვადა.') where id=k.id;return '{"ok":1}';end if;
  if safety.ptw_date(p->'d'->>'till','მიუთითე ხელშეკრულების ვადა.')<safety.ptw_day() then perform safety.err(400,'ხელშეკრულების ვადა უკვე გასულია.');end if;
  t:=replace(gen_random_uuid()::text||gen_random_uuid()::text,'-','');insert into safety.ptw_con(co,dept,data,till,hash) values(c,p->'d'->>'dept',y,(p->'d'->>'till')::date,safety.ptw_hash(t));return jsonb_build_object('t',t);end if;
 select * into k from safety.ptw_con z where z.co=c and z.id::text=safety.s(p,'id');if k.id is null then perform safety.err(404,'კონტრაქტორი ვერ მოიძებნა.');end if;
 if a='link' then if k.till<safety.ptw_day() then perform safety.err(400,'ჯერ ხელშეკრულების ვადა გააგრძელე.');end if;t:=replace(gen_random_uuid()::text||gen_random_uuid()::text,'-','');update safety.ptw_con set hash=safety.ptw_hash(t),pin=null,tries=0,lock_until=null,link=true,why='',fin=false where id=k.id;return jsonb_build_object('t',t);end if;
 t:=safety.ptw_txt(p,'note','ჩაწერე მიზეზი.');update safety.ptw_con set link=false,why='ორგანიზაციამ გააუქმა: '||t where id=k.id;
 update safety.ptw_per z set st=case when z.st='run' then 'stop' else 'no' end,note='კონტრაქტორის ლინკი გაუქმდა: '||t,log=z.log||safety.ptw_e(me.name,'ლინკი გააუქმა: '||t) where z.con=k.id and z.st in('wait','back','ok','run');
elsif a in('admit','cback','brief') then if not (r->>'hse')::boolean then perform safety.err(403,'ეს შრომის უსაფრთხოებას შეუძლია.');end if;
 select * into k from safety.ptw_con z where z.co=c and z.id::text=safety.s(p,'id');if k.id is null then perform safety.err(404,'კონტრაქტორი ვერ მოიძებნა.');end if;
 if a='cback' then update safety.ptw_con set sent=false,note=safety.ptw_txt(p,'note','ჩაწერე, რა უნდა გაასწოროს.',500) where id=k.id and not adm;
 else y:=(select coalesce(jsonb_agg(case when coalesce(v->>'brief','')='' and coalesce(p->'ws','[]') ? (v->>'id') then v||jsonb_build_object('brief',safety.ptw_day()) else v end order by o),'[]') from jsonb_array_elements(k.ws) with ordinality q(v,o));
  if a='admit' then if not k.sent or k.adm then perform safety.err(409,'კონტრაქტორს ჯერ არ გამოუგზავნია.');end if;
   if (select count(*) from jsonb_array_elements_text(coalesce(p->'docs','[]')) v where v in('list','cert','risk','plan'))<4 then perform safety.err(400,'დაშვებამდე ოთხივე საბუთი უნდა იყოს შემოწმებული.');end if;
   if not exists(select 1 from jsonb_array_elements_text(coalesce(p->'kinds','[]'))) then perform safety.err(400,'მონიშნე სამუშაოს სახე.');end if;if exists(select 1 from jsonb_array_elements_text(p->'kinds') v where not g.rules?v) then perform safety.err(400,'არასწორი მონაცემი.');end if;
   if not exists(select 1 from jsonb_array_elements(y) v where coalesce(v->>'brief','')<>'') then perform safety.err(400,'დაშვებამდე ერთ მუშას მაინც უნდა ჰქონდეს ინსტრუქტაჟი.');end if;
   update safety.ptw_con set adm=true,note='',docs=p->'docs',kinds=(select array_agg(distinct v) from jsonb_array_elements_text(p->'kinds') v) where id=k.id;end if;
  update safety.ptw_con set ws=y where id=k.id;end if;
else
 select * into n from safety.ptw_per z where z.co=c and z.id::text=safety.s(p,'id');if n.id is null then perform safety.err(404,'ნებართვა ვერ მოიძებნა.');end if;select * into k from safety.ptw_con z where z.id=n.con;cl:=case when 'fire'=any(n.need) then 'fire' else 'dep' end;
 if a in('ap','ret') then ro:=safety.s(p,'role');if not(ro=any(n.need)) or not(case ro when 'dep' then r->'dep' ? k.dept when 'fire' then (r->>'fire')::boolean when 'hse' then (r->>'hse')::boolean else false end) then perform safety.err(403,'ამ ნებართვის დამტკიცების უფლება არ გაქვს.');end if;
  if n.st<>'wait' or n.ap?ro then perform safety.err(409,'ეს ნებართვა უკვე განხილულია.');end if;
  if a='ap' then if n.t<now() then perform safety.err(409,'ნებართვის დრო უკვე გავიდა. დააბრუნე, რომ კონტრაქტორმა ახალი დრო მიუთითოს.');end if;if p->>'seen' is distinct from 'true' then perform safety.err(400,'დამტკიცებამდე ადგილი უნდა ნახო.');end if;
   y:=n.ap||jsonb_build_object(ro,jsonb_build_object('s','y','by',me.name,'t',now()));update safety.ptw_per z set ap=y,st=case when y ?& n.need then 'ok' else 'wait' end,log=z.log||safety.ptw_e(me.name,'დაამტკიცა') where z.co=c and z.id=n.id;perform safety.ptw_pic(c,n.id,'ap',p->>'ph');
  else t:=safety.ptw_txt(p,'note','ჩაწერე მიზეზი, რომ კონტრაქტორმა იცოდეს.',500);e:=coalesce(p->>'final'='true',false);update safety.ptw_per z set ap=n.ap||jsonb_build_object(ro,jsonb_build_object('s','n','by',me.name,'t',now())),st=case when e then 'no' else 'back' end,note=t,log=z.log||safety.ptw_e(me.name,case when e then 'უარი: ' else 'დააბრუნა: ' end||t) where z.co=c and z.id=n.id;perform safety.ptw_end(k.id);end if;
 elsif a='stop' then if not((r->>'hse')::boolean or (r->>'fire')::boolean and 'fire'=any(n.need) or r->'dep' ? k.dept) then perform safety.err(403,'ამის უფლება არ გაქვს.');end if;if n.st<>'run' then perform safety.err(409,'ეს სამუშაო ახლა არ მიმდინარეობს.');end if;t:=safety.ptw_txt(p,'note','ჩაწერე მიზეზი.',500);update safety.ptw_per z set st='stop',note='შეჩერდა: '||t,log=z.log||safety.ptw_e(me.name,'შეაჩერა: '||t) where z.co=c and z.id=n.id;
 elsif a in('resume','cancel') then if not (r->>'hse')::boolean then perform safety.err(403,'ეს შრომის უსაფრთხოებას შეუძლია.');end if;
  if a='resume' then if n.st<>'stop' then perform safety.err(409,'ეს სამუშაო შეჩერებული არ არის.');end if;if not safety.ptw_live(k) then perform safety.err(409,'კონტრაქტორის ლინკი გაუქმებულია.');end if;if n.t<now() then perform safety.err(409,'ნებართვის დრო უკვე გავიდა. გააუქმე და კონტრაქტორმა ახალი მოითხოვოს.');end if;update safety.ptw_per z set st='run',note='',log=z.log||safety.ptw_e(me.name,'განაახლა') where z.co=c and z.id=n.id;
  else if n.st not in('wait','back','ok','stop') then perform safety.err(409,'ეს ნებართვა ახლა ვერ გაუქმდება.');end if;t:=safety.ptw_txt(p,'note','ჩაწერე მიზეზი.',500);update safety.ptw_per z set st='no',note=t,log=z.log||safety.ptw_e(me.name,'გააუქმა: '||t) where z.co=c and z.id=n.id;perform safety.ptw_end(k.id);end if;
 elsif a='close' then if not(case cl when 'fire' then (r->>'fire')::boolean else r->'dep' ? k.dept end) then perform safety.err(403,'ამის უფლება არ გაქვს.');end if;if n.st<>'done' then perform safety.err(409,'სამუშაო ჯერ არ დასრულებულა.');end if;if p->>'seen' is distinct from 'true' then perform safety.err(400,'ჯერ ადგილი შეამოწმე.');end if;
  update safety.ptw_per z set st='closed',log=z.log||safety.ptw_e(me.name,'შეამოწმა და დახურა') where z.co=c and z.id=n.id;perform safety.ptw_pic(c,n.id,'close',p->>'ph');return jsonb_build_object('end',safety.ptw_end(k.id));
 else perform safety.err(400,'უცნობი მოთხოვნა.');end if;end if;
return '{"ok":1}';end$$;

-- კონტრაქტორის მხარე: მხოლოდ ლინკით და PIN კოდით. არასწორი PIN პასუხია და არა შეცდომა, რომ მცდელობა ჩაიწეროს
create function public.safety_ptw_guest(p jsonb) returns jsonb language plpgsql security definer set search_path='' as $$
#variable_conflict use_variable
declare a text:=p->>'a';k safety.ptw_con;n safety.ptw_per;h safety.ptw_people;g safety.ptw_cfg;org text;cn text;x jsonb;y jsonb;i text;pin text;f1 timestamptz;t1 timestamptz;d date:=safety.ptw_day();
begin
if a='inv' then select * into h from safety.ptw_people z where z.hash=safety.ptw_hash(safety.s(p,'t')) and z.exp>now();if h.id is null or not safety.ptw_on(h.co) then perform safety.err(410,'ბმული ვადაგასულია ან უკვე გამოყენებულია.');end if;
 return jsonb_build_object('n',(select q.data->>'n' from safety.companies q where q.id=h.co),'role',h.role,'who',h.n,'dept',(select v->>'n' from safety.ptw_cfg z,jsonb_array_elements(z.depts) v where z.co=h.co and v->>'id'=h.dept));end if;
select * into k from safety.ptw_con z where z.hash=safety.ptw_hash(safety.s(p,'t'));if k.id is null then perform safety.err(410,'ეს ლინკი აღარ მოქმედებს. სთხოვე ორგანიზაციას ახალი.');end if;
perform 1 from safety.ptw_cfg z where z.co=k.co for update;select * into k from safety.ptw_con z where z.id=k.id for update;select q.data->>'n' into org from safety.companies q where q.id=k.co;cn:=k.data->>'n';
if not safety.ptw_on(k.co) or not safety.ptw_live(k) then return jsonb_build_object('off',true,'n',org,'cn',cn,'why',case when k.why<>'' then k.why else 'ხელშეკრულების ვადა გავიდა.' end);end if;
pin:=safety.s(p,'pin');
if a='open' and pin='' then return jsonb_build_object('need',case when k.pin is null then 'new' else 'pin' end,'n',org,'cn',cn);end if;
if k.lock_until>now() then return jsonb_build_object('err','ბევრი არასწორი მცდელობა იყო. სცადე 15 წუთში.','pin',true);end if;
if k.pin is null then if a<>'open' then return jsonb_build_object('err','ჯერ PIN კოდი დააყენე.','pin',true);end if;if pin!~'^[0-9]{4,8}$' then perform safety.err(400,'PIN კოდი 4-8 ციფრი უნდა იყოს.');end if;update safety.ptw_con set pin=safety.ptw_hash(k.id||':'||pin) where id=k.id;
elsif k.pin<>safety.ptw_hash(k.id||':'||pin) then update safety.ptw_con set tries=case when k.tries>=4 then 0 else k.tries+1 end,lock_until=case when k.tries>=4 then now()+interval '15 minutes' end where id=k.id;return jsonb_build_object('err','PIN კოდი არასწორია.','pin',true);
elsif k.tries>0 then update safety.ptw_con set tries=0 where id=k.id;end if;
if a='open' then return jsonb_build_object('n',org,'c',safety.ptw_cj(k),'pers',coalesce((select jsonb_agg(safety.ptw_pj(z) order by z.id desc) from safety.ptw_per z where z.con=k.id),'[]'),'dept',(select v->>'n' from safety.ptw_cfg z,jsonb_array_elements(z.depts) v where z.co=k.co and v->>'id'=k.dept));
elsif a='photo' then return (select to_jsonb(f.data) from safety.ptw_photo f join safety.ptw_per z on z.co=f.co and z.id=f.per where z.con=k.id and f.id::text=safety.s(p,'id'));
elsif a='w' then x:=jsonb_build_object('n',safety.ptw_txt(p,'n','ჩაწერე სახელი და გვარი.'),'j',safety.ptw_txt(p,'j','ჩაწერე პროფესია.'),'cert',safety.ptw_date(p->>'cert','მიუთითე სერტიფიკატის ვადა.'));
 if safety.s(p,'id')<>'' then y:=(select jsonb_agg(case when v->>'id'=p->>'id' then v||x||(case when v->>'n'<>x->>'n' then '{"brief":""}'::jsonb else '{}'::jsonb end) else v end order by o) from jsonb_array_elements(k.ws) with ordinality q(v,o));else if jsonb_array_length(k.ws)>=200 then perform safety.err(400,'სია სავსეა.');end if;y:=k.ws||(x||jsonb_build_object('id',left(replace(gen_random_uuid()::text,'-',''),12),'brief',''));end if;update safety.ptw_con set ws=coalesce(y,'[]') where id=k.id;
elsif a='wdel' then if exists(select 1 from safety.ptw_per z where z.con=k.id and z.st not in('closed','no') and z.crew @> jsonb_build_array(jsonb_build_object('id',p->>'id'))) then perform safety.err(400,'ეს მუშა ღია ნებართვაში წერია.');end if;update safety.ptw_con set ws=(select coalesce(jsonb_agg(v order by o),'[]') from jsonb_array_elements(k.ws) with ordinality q(v,o) where v->>'id'<>p->>'id') where id=k.id;
elsif a='send' then if k.adm then perform safety.err(409,'უკვე დაშვებული ხარ.');end if;if k.ws='[]' then perform safety.err(400,'დაამატე ერთი მუშა მაინც.');end if;update safety.ptw_con set sent=true,note='' where id=k.id;
elsif a='allfin' then update safety.ptw_con set fin=true where id=k.id and adm;perform safety.ptw_end(k.id);
elsif a='per' then
 if not k.adm then perform safety.err(403,'ჯერ უსაფრთხოებამ უნდა დაგიშვას.');end if;select * into g from safety.ptw_cfg z where z.co=k.co;
 if safety.s(p,'id')<>'' then select * into n from safety.ptw_per z where z.con=k.id and z.id::text=p->>'id';if n.id is null or not(n.st='back' or n.st in('wait','ok') and n.t<now()) then perform safety.err(409,'ეს ნებართვა ახლა ვერ შეიცვლება.');end if;elsif k.fin then perform safety.err(409,'სამუშაოების დასრულება უკვე გამოცხადებულია.');else perform safety.lim('ptwp:'||k.id,60,1440);end if;
 i:=safety.s(p,'kind');if not(i='gen' or i=any(k.kinds)) then perform safety.err(400,'ამ სახის სამუშაო შენთვის ნებადართული არ არის.');end if;if p->>'chk' is distinct from 'true' then perform safety.err(400,'ყველა პუნქტი უნდა შესრულდეს. სანამ რომელიმე აკლია, ნებართვა არ მოითხოვება.');end if;
 begin f1:=(p->>'f')::timestamptz;t1:=(p->>'e')::timestamptz;exception when others then f1:=null;end;if f1 is null or t1 is null then perform safety.err(400,'მიუთითე თარიღი და დრო.');end if;
 if t1<=f1 or t1-f1>interval '12 hours' then perform safety.err(400,'ნებართვა ერთ ცვლაზე გაიცემა, არაუმეტეს 12 საათისა.');end if;if t1<now() then perform safety.err(400,'ეს დრო უკვე გავიდა.');end if;d:=(t1 at time zone 'Asia/Tbilisi')::date;if (f1 at time zone 'Asia/Tbilisi')::date>k.till then perform safety.err(400,'ხელშეკრულება ამ თარიღამდე მთავრდება.');end if;
 select jsonb_agg(jsonb_build_object('id',v->>'id','n',v->>'n','j',v->>'j')) into y from jsonb_array_elements(k.ws) v where coalesce(p->'crew','[]') ? (v->>'id') and safety.ptw_wok(v,d);
 if y is null or jsonb_array_length(y)<>jsonb_array_length(p->'crew') then perform safety.err(400,'მონიშნე მუშები, რომლებსაც ინსტრუქტაჟი და მოქმედი სერტიფიკატი აქვთ.');end if;
 if n.id is null then select coalesce(max(z.id),100)+1 into n.id from safety.ptw_per z where z.co=k.co;insert into safety.ptw_per(co,id,con,kind,x,place,f,t,crew,need,st,log) values(k.co,n.id,k.id,i,safety.ptw_txt(p,'x','ჩაწერე, რას აკეთებთ.'),safety.ptw_txt(p,'place','ჩაწერე ადგილი.'),f1,t1,y,array(select jsonb_array_elements_text(g.rules->i)),'wait',safety.ptw_e(cn,'მოითხოვა'));
 else update safety.ptw_per z set kind=i,x=safety.ptw_txt(p,'x','ჩაწერე, რას აკეთებთ.'),place=safety.ptw_txt(p,'place','ჩაწერე ადგილი.'),f=f1,t=t1,crew=y,need=array(select jsonb_array_elements_text(g.rules->i)),ap='{}',st='wait',note='',log=z.log||safety.ptw_e(cn,'გაასწორა და ხელახლა გაგზავნა') where z.co=k.co and z.id=n.id;end if;perform safety.ptw_pic(k.co,n.id,'start',p->>'ph');
else select * into n from safety.ptw_per z where z.con=k.id and z.id::text=safety.s(p,'id');if n.id is null then perform safety.err(404,'ნებართვა ვერ მოიძებნა.');end if;
 if a='start' then if n.st<>'ok' then perform safety.err(409,'ნებართვა ჯერ დამტკიცებული არ არის.');end if;if n.t<now() then perform safety.err(409,'ნებართვის დრო უკვე გავიდა.');end if;if n.f-interval '1 hour'>now() then perform safety.err(409,'ჯერ ადრეა. დაწყება შეგიძლია მითითებულ დრომდე ერთი საათით ადრე.');end if;
  if exists(select 1 from jsonb_array_elements(n.crew) v where not exists(select 1 from jsonb_array_elements(k.ws) w where w->>'id'=v->>'id' and safety.ptw_wok(w,d))) then perform safety.err(409,'ერთ-ერთ მუშას ინსტრუქტაჟი ან სერტიფიკატი აღარ აქვს.');end if;update safety.ptw_per z set st='run',log=z.log||safety.ptw_e(cn,'სამუშაო დაიწყო') where z.co=k.co and z.id=n.id;
 elsif a='fin' then if n.st<>'run' then perform safety.err(409,'ეს სამუშაო ახლა არ მიმდინარეობს.');end if;if p->>'seen' is distinct from 'true' then perform safety.err(400,'ჯერ ადგილი დაასუფთავეთ.');end if;update safety.ptw_per z set st='done',log=z.log||safety.ptw_e(cn,'სამუშაო დაასრულა') where z.co=k.co and z.id=n.id;perform safety.ptw_pic(k.co,n.id,'end',p->>'ph');
 elsif a='drop' then if n.st not in('wait','back','ok') then perform safety.err(409,'ეს ნებართვა ახლა ვერ გაუქმდება.');end if;update safety.ptw_per z set st='no',note='კონტრაქტორმა გააუქმა.',log=z.log||safety.ptw_e(cn,'გააუქმა') where z.co=k.co and z.id=n.id;perform safety.ptw_end(k.id);
 else perform safety.err(400,'უცნობი მოთხოვნა.');end if;end if;
return '{"ok":1}';end$$;

-- ჩართვა კომპანიაზე: მხოლოდ მთავარი ადმინი
create function public.safety_ptw_admin(p jsonb default '{}') returns jsonb language plpgsql security definer set search_path='' as $$declare v jsonb;i text:=p->>'co';begin
 if not exists(select 1 from safety.users u where u.id=auth.uid() and u.super) then perform safety.err(403,'ამის უფლება არ გაქვს.');end if;select z.v into v from safety.settings z where z.name='ptw' for update;
 if i is not null then if jsonb_typeof(p->'on') is distinct from 'boolean' or not exists(select 1 from safety.companies c where c.id::text=i) then perform safety.err(400,'არასწორი მონაცემი.');end if;
  if (p->>'on')::boolean<>(v ? i) then v:=case when (p->>'on')::boolean then v||to_jsonb(i) else v-i end;insert into safety.settings values('ptw',v) on conflict on constraint settings_pkey do update set v=excluded.v;perform safety.log(i::uuid,case when (p->>'on')::boolean then 'ptw-on' else 'ptw-off' end);end if;end if;return jsonb_build_object('on',v);end$$;
do $$declare f text;begin for f in select q.oid::regprocedure::text from pg_proc q join pg_namespace s on s.oid=q.pronamespace where s.nspname='safety' and q.proname like 'ptw%' or s.nspname='public' and q.proname like 'safety_ptw%' loop execute format('revoke all on function %s from public,anon,authenticated',f);end loop;end$$;
grant execute on function public.safety_ptw(jsonb),public.safety_ptw_admin(jsonb) to authenticated;grant execute on function public.safety_ptw_guest(jsonb) to anon,authenticated;
