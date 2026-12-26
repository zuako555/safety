-- შეტყობინებები კონტრაქტორის ნებართვებისთვის. მხოლოდ ptw ცხრილებზეა მიბმული; შეცდომა ნებართვას არასდროს აჩერებს.
create table safety.ptw_sub(id uuid primary key default gen_random_uuid(),u uuid references safety.users(id) on delete cascade,con uuid references safety.ptw_con(id) on delete cascade,e text not null,k text not null,a text not null,created timestamptz not null default now(),check((u is null)<>(con is null)));
create unique index on safety.ptw_sub(e,coalesce(u,con));create index on safety.ptw_sub(u);create index on safety.ptw_sub(con);
create table safety.ptw_msg(id bigint generated always as identity primary key,co uuid references safety.companies(id) on delete cascade,per int,con uuid,tg text not null,t text not null,b text not null,rem boolean not null default false,at timestamptz not null default now(),sent timestamptz);
create index on safety.ptw_msg(at) where sent is null;create index on safety.ptw_msg(co,per);
alter table safety.ptw_sub enable row level security;alter table safety.ptw_msg enable row level security;revoke all on safety.ptw_sub,safety.ptw_msg from public,anon,authenticated;
insert into safety.settings values('push',jsonb_build_object('k',replace(gen_random_uuid()::text||gen_random_uuid()::text,'-',''))) on conflict do nothing;
do $$begin if exists(select 1 from pg_available_extensions where name='pg_net') then create extension if not exists pg_net;end if;if exists(select 1 from pg_available_extensions where name='pg_cron') then create extension if not exists pg_cron;end if;end$$;

create function safety.ptw_kick() returns void language plpgsql security definer set search_path='' as $$begin
 if exists(select 1 from pg_catalog.pg_namespace n where n.nspname='net') then execute 'select net.http_post(url:=$1,body:=$2,headers:=$3,timeout_milliseconds:=20000)' using 'https://fyhfgcctceliwcpwluih.supabase.co/functions/v1/safety-push',(select jsonb_build_object('k',z.v->>'k') from safety.settings z where z.name='push'),'{"Content-Type":"application/json"}'::jsonb;end if;
exception when others then raise warning 'ptw_kick: %',sqlerrm;end$$;
create function safety.ptw_kick_t() returns trigger language plpgsql security definer set search_path='' as $$begin perform safety.ptw_kick();return null;end$$;
create trigger ptw_msg_kick after insert on safety.ptw_msg for each statement execute function safety.ptw_kick_t();
create function safety.ptw_say(c uuid,n int,i uuid,g text[],x text,y text,r boolean default false) returns void language sql set search_path='' as $$insert into safety.ptw_msg(co,per,con,tg,t,b,rem) select distinct c,n,i,q,left(x,120),left(y,300),r from unnest(g) q$$;
create function safety.ptw_kn(k text) returns text language sql immutable set search_path='' as $$select case k when 'hot' then 'ცეცხლითი სამუშაო' when 'height' then 'სიმაღლეზე მუშაობა' when 'conf' then 'დახურულ სივრცეში მუშაობა' when 'el' then 'ელექტროსამუშაო' when 'dig' then 'მიწის სამუშაო' when 'lift' then 'ამწით აწევა' else 'სამუშაო' end$$;

create function safety.ptw_per_t() returns trigger language plpgsql security definer set search_path='' as $$
declare k safety.ptw_con;d text;w text;h text;begin
 select * into k from safety.ptw_con z where z.id=new.con;d:='dep:'||k.dept;h:='N-'||new.id;w:=safety.ptw_kn(new.kind)||', '||new.place||'. '||(k.data->>'n');
 if new.st='wait' and (tg_op='INSERT' or old.st<>'wait' or old.log->0 is not null and new.ap='{}' and new.log<>old.log) then perform safety.ptw_say(new.co,new.id,new.con,array(select case q when 'dep' then d else q end from unnest(new.need) q),'ახალი ნებართვა '||h,w||'. შენს თანხმობას ელოდება.');
 elsif tg_op='UPDATE' and new.st<>old.st then
  if new.st='ok' then perform safety.ptw_say(new.co,new.id,new.con,array['con'],h||' დამტკიცებულია',new.x||', '||new.place||'. შეგიძლია დაიწყო '||to_char(new.f at time zone 'Asia/Tbilisi','DD.MM HH24:MI')||'-დან.');
  elsif new.st in('back','no') and new.note<>'კონტრაქტორმა გააუქმა.' then perform safety.ptw_say(new.co,new.id,new.con,array['con'],h||case new.st when 'back' then ' დაგიბრუნდა' else ' გაუქმდა' end,new.note);
  elsif new.st='done' then perform safety.ptw_say(new.co,new.id,new.con,array[case when 'fire'=any(new.need) then 'fire' else d end],h||': სამუშაო დასრულდა',w||'. ადგილი შესამოწმებელია.');
  elsif new.st='stop' then perform safety.ptw_say(new.co,new.id,new.con,array['con',d,'hse'],'სამუშაო შეჩერებულია: '||h,new.x||', '||new.place||'. '||new.note);
  elsif new.st='run' and old.st='stop' then perform safety.ptw_say(new.co,new.id,new.con,array['con',d],h||': სამუშაო განახლდა',new.x||', '||new.place);
  elsif new.st='closed' then perform safety.ptw_say(new.co,new.id,new.con,array['con'],h||' დაიხურა',new.x||', '||new.place||'. ადგილი შემოწმებულია.');end if;end if;
 return null;exception when others then raise warning 'ptw_per_t: %',sqlerrm;return null;end$$;
create trigger ptw_per_say after insert or update on safety.ptw_per for each row execute function safety.ptw_per_t();
create function safety.ptw_con_t() returns trigger language plpgsql security definer set search_path='' as $$declare n text:=new.data->>'n';begin
 if tg_op='INSERT' then perform safety.ptw_say(new.co,null,new.id,array['hse'],'ახალი კონტრაქტორი: '||n,(new.data->>'work')||', '||(new.data->>'place'));return null;end if;
 if new.hash is distinct from old.hash then delete from safety.ptw_sub z where z.con=new.id;end if;
 if new.sent and not old.sent then perform safety.ptw_say(new.co,null,new.id,array['hse'],n||' დაშვებას ელოდება','შეამოწმე საბუთები და ჩაუტარე ინსტრუქტაჟი.');end if;
 if not new.sent and old.sent and new.note<>'' then perform safety.ptw_say(new.co,null,new.id,array['con'],'უსაფრთხოებამ დაგიბრუნა',new.note);end if;
 if new.adm and not old.adm then perform safety.ptw_say(new.co,null,new.id,array['con'],'დაშვებული ხარ','შეგიძლია ნებართვა მოითხოვო.');end if;
 if old.link and not new.link then perform safety.ptw_say(new.co,null,new.id,array['con'],'წვდომა დასრულდა',new.why);end if;
 if old.adm and jsonb_array_length(new.ws)>jsonb_array_length(old.ws) then perform safety.ptw_say(new.co,null,new.id,array['hse'],'ახალ მუშას ინსტრუქტაჟი სჭირდება',n);end if;
 return null;exception when others then raise warning 'ptw_con_t: %',sqlerrm;return null;end$$;
create trigger ptw_con_say after insert or update on safety.ptw_con for each row execute function safety.ptw_con_t();

-- 30 წუთი პასუხის გარეშე: ერთხელ შეახსენოს მათ, ვისაც ელოდება, და უსაფრთხოებას
create function safety.ptw_rem() returns void language plpgsql security definer set search_path='' as $$declare z record;begin
 for z in select q.*,k.dept,k.data->>'n' cn from safety.ptw_per q join safety.ptw_con k on k.id=q.con where q.st='wait' and q.t>now() and (q.log->-1->>'t')::timestamptz<now()-interval '30 minutes' and safety.ptw_on(q.co) and not exists(select 1 from safety.ptw_msg m where m.co=q.co and m.per=q.id and m.rem and m.at>(q.log->-1->>'t')::timestamptz) loop
  perform safety.ptw_say(z.co,z.id,z.con,array(select case v when 'dep' then 'dep:'||z.dept else v end from unnest(z.need) v where not z.ap?v)||array['hse'],'N-'||z.id||' ჯერ კიდევ პასუხს ელოდება',safety.ptw_kn(z.kind)||', '||z.place||'. '||z.cn||' 30 წუთია იცდის.',true);end loop;
 if exists(select 1 from safety.ptw_msg m where m.sent is null and m.at between now()-interval '1 hour' and now()-interval '1 minute') then perform safety.ptw_kick();end if;delete from safety.ptw_msg m where m.at<now()-interval '14 days';end$$;
do $$begin if exists(select 1 from pg_namespace where nspname='cron') then execute $q$select cron.schedule('safety-ptw-rem','*/5 * * * *','select safety.ptw_rem()')$q$;end if;end$$;

-- მოწყობილობის ჩართვა: ორგანიზაციის ადამიანი ანგარიშით, კონტრაქტორი ლინკით და PIN-ით
create function public.safety_ptw_sub(p jsonb) returns jsonb language plpgsql security definer set search_path='' as $$
#variable_conflict use_variable
declare o text:=p->>'op';i uuid;g uuid;r jsonb;ed text:=safety.s(p,'e',800);sid uuid;begin
 if o='key' then return jsonb_build_object('key',(select z.v->>'pub' from safety.settings z where z.name='push'));end if;
 if p?'t' then r:=public.safety_ptw_guest(jsonb_build_object('a','open','t',p->>'t','pin',p->>'pin'));if not r?'c' then return jsonb_build_object('err',coalesce(r->>'err','წვდომა არ არის.'),'pin',true);end if;g:=(r->'c'->>'id')::uuid;
 else i:=auth.uid();if i is null then perform safety.err(401,'შედი სისტემაში.');end if;
  if o<>'del' and not exists(select 1 from safety.ptw_people z where z.u=i) and not exists(select 1 from safety.members z where z.u=i and z.role in('admin','spec')) then perform safety.err(403,'ამის უფლება არ გაქვს.');end if;end if;
 if o='del' then delete from safety.ptw_sub z where z.e=ed and coalesce(z.u,z.con)=coalesce(i,g);return '{"ok":1}';end if;
 if o='add' then
  if ed!~'^https://(fcm\.googleapis\.com|[a-z0-9-]+\.push\.apple\.com|updates\.push\.services\.mozilla\.com|[a-z0-9.-]+\.notify\.windows\.com)/[A-Za-z0-9_:/?=%&.~+-]+$' or coalesce(p->>'k','')!~'^[A-Za-z0-9_-]{87}$' or coalesce(p->>'s','')!~'^[A-Za-z0-9_-]{22}$' then perform safety.err(400,'ამ ბრაუზერში შეტყობინებები ვერ ჩაირთო.');end if;
  perform safety.lim('ptwn:'||coalesce(i,g),60,60);insert into safety.ptw_sub(u,con,e,k,a) values(i,g,ed,p->>'k',p->>'s') on conflict(e,(coalesce(u,con))) do update set k=excluded.k,a=excluded.a;
  delete from safety.ptw_sub z where z.id in(select q.id from safety.ptw_sub q where coalesce(q.u,q.con)=coalesce(i,g) order by q.created desc offset 10);return '{"ok":1}';end if;
 if o='test' then perform safety.lim('ptwt:'||coalesce(i,g),10,60);select z.id into sid from safety.ptw_sub z where z.e=ed and coalesce(z.u,z.con)=coalesce(i,g);if sid is null then perform safety.err(404,'შეტყობინებები ამ მოწყობილობაზე ჩართული არ არის.');end if;
  insert into safety.ptw_msg(con,tg,t,b) values(g,'sub:'||sid,'safety: შეტყობინება მუშაობს','ახალ ამბავს ასე მიიღებ, პროგრამა დახურულიც რომ იყოს.');return '{"ok":1}';end if;
 perform safety.err(400,'უცნობი მოთხოვნა.');end$$;

-- გამგზავნი ფუნქციისთვის (მხოლოდ service_role და საიდუმლო კოდი)
create function public.safety_ptw_push(p jsonb) returns jsonb language plpgsql security definer set search_path='' as $$declare q jsonb;r jsonb;begin
 select z.v into q from safety.settings z where z.name='push' for update;if q->>'k' is null or q->>'k' is distinct from p->>'k' then perform safety.err(403,'ამის უფლება არ გაქვს.');end if;
 if p->>'a'='keys' then if not q?'pub' then update safety.settings z set v=q||jsonb_build_object('pub',p->>'pub','jwk',p->'jwk') where z.name='push';end if;return '{"ok":1}';end if;
 if p->>'a'='gone' then delete from safety.ptw_sub z where z.id::text in(select jsonb_array_elements_text(p->'ids'));return '{"ok":1}';end if;
 if not q?'pub' then return '{"init":true}';end if;
 with m as(update safety.ptw_msg z set sent=now() where z.id in(select y.id from safety.ptw_msg y where y.sent is null order by y.id limit 100 for update skip locked) returning z.*),
 h as(select distinct on(m.id,s.e) m.id mid,s.id,s.e,s.k,s.a,jsonb_build_object('t',m.t,'b',m.b,'g',case when m.per is null then 'm'||m.id else 'p'||m.co||m.per end,'u',case when m.tg='con' or s.con is not null then 'k:'||s.con when m.co is null then '' else 'n-'||m.co||'-'||coalesce(m.per,0) end) j from m join safety.ptw_sub s on case when m.tg='con' then s.con=m.con when m.tg like 'sub:%' then s.id::text=substr(m.tg,5) when m.tg='hse' then exists(select 1 from safety.members w where w.co=m.co and w.u=s.u and w.role in('admin','spec')) when m.tg='fire' then exists(select 1 from safety.ptw_people w where w.co=m.co and w.u=s.u and w.role='fire') else exists(select 1 from safety.ptw_people w where w.co=m.co and w.u=s.u and w.role='dep' and 'dep:'||w.dept=m.tg) end where m.at>now()-interval '1 hour' and (m.co is null or safety.ptw_on(m.co)))
 select jsonb_agg(to_jsonb(h)-'mid' order by h.mid) into r from h;return jsonb_build_object('pub',q->>'pub','jwk',q->'jwk','m',coalesce(r,'[]'));end$$;
do $$declare f text;begin for f in select q.oid::regprocedure::text from pg_proc q join pg_namespace s on s.oid=q.pronamespace where s.nspname='safety' and q.proname in('ptw_kick','ptw_kick_t','ptw_say','ptw_kn','ptw_per_t','ptw_con_t','ptw_rem') or s.nspname='public' and q.proname in('safety_ptw_sub','safety_ptw_push') loop execute format('revoke all on function %s from public,anon,authenticated',f);end loop;end$$;
grant execute on function public.safety_ptw_sub(jsonb) to anon,authenticated;grant execute on function public.safety_ptw_push(jsonb) to service_role;
