-- როლები: სპეციალისტი ადგენს, ადმინი ამტკიცებს; მაყურებელი; დამატებითი ფუნქცია ვადით; კომენტარები
alter table safety.members drop constraint members_role_check,add constraint members_role_check check(role in('admin','spec','worker','view')),add column extra jsonb not null default '{}',add column till date;
alter table safety.tokens add column extra jsonb,add column days int;
create or replace function safety.role_of(c uuid) returns text language sql stable security definer set search_path='' as $$select coalesce((select m.role from safety.members m join safety.companies k on k.id=m.co where m.co=c and m.u=auth.uid() and k.status='on' and (m.till is null or m.till>=safety.ptw_day())),(select 'support' from safety.companies k join safety.users u on u.id=auth.uid() where k.id=c and k.status='on' and u.super and k.grant_until>now()))$$;
-- დამატებითი ფუნქციები სპეციალისტისთვის: med სამედიცინო, appr დამტკიცება, inc მოკვლევა, com კონტრაქტორის დამატება, resume სხვისი შეჩერებულის განახლება
create function safety.rights(c uuid) returns jsonb language sql stable security definer set search_path='' as $$select coalesce((select jsonb_agg(e.key) from safety.members m,jsonb_each_text(m.extra) e where m.co=c and m.u=auth.uid() and m.role='spec' and (e.value='' or e.value::date>=safety.ptw_day())),'[]')$$;
create function safety.can(c uuid,k text) returns boolean language sql stable security definer set search_path='' as $$select coalesce(safety.role_of(c) in('admin','support') or safety.role_of(c)='spec' and safety.rights(c)?k,false)$$;
create function safety.nn(v jsonb) returns text language sql immutable set search_path='' as $$select case when v is null or v in('null','""','[]','{}') then '' else v::text end$$;
-- რას ხედავს როლი. null: საერთოდ ვერ ხედავს
create function safety.vis(d jsonb,ro text,md boolean) returns jsonb language plpgsql immutable set search_path='' as $$declare m text:=d->>'m';begin
 if ro in('admin','support') then return d;end if;
 if m='prof' and not md or ro='view' and coalesce(d->>'del','')<>'' then return null;end if;
 if m='med' and not md then return (select jsonb_object_agg(e.key,e.value) from jsonb_each(d) e where e.key in('id','co','m','staff','date','next','res','lim','at','del'));end if;
 if ro='view' then
  if m='staff' then return d-array['pn','born','adr','tel','files','log'];end if;
  if m='inc' then d:=d-array['oth','com','wit','whopn','whotel','treat','files'];end if;
  if d?'apsn' then d:=jsonb_set(d,'{apsn,p}',coalesce((select jsonb_object_agg(e.key,e.value-array['pn','born','adr','tel']) from jsonb_each(d->'apsn'->'p') e),'{}'));end if;end if;return d;end$$;
create function safety.fok(c uuid,i text) returns boolean language plpgsql stable security definer set search_path='' as $$declare ro text:=safety.role_of(c);h text[];f jsonb:=jsonb_build_array(jsonb_build_object('id',i));begin
 h:=case when ro='view' then array['med','prof','staff','inc'] when safety.can(c,'med') then array[]::text[] else array['med','prof'] end;
 return not exists(select 1 from safety.records r where r.co=c and r.m=any(h) and (r.data->'files' @> f or r.data->'after' @> f)) and (ro<>'view' or exists(select 1 from safety.records r where r.co=c and not r.gone and coalesce(r.data->>'del','')='' and (r.data->'files' @> f or r.data->'after' @> f)));end$$;
create or replace function safety.ptw_roles(c uuid) returns jsonb language sql stable set search_path='' as $$
 with m as(select x.role r from safety.members x where x.co=c and x.u=auth.uid() and x.role in('admin','spec')),q as(select z.role,z.dept from safety.ptw_people z where z.co=c and z.u=auth.uid())
 select jsonb_build_object('adm',exists(select 1 from m where r='admin'),'hse',exists(select 1 from m),'com',safety.can(c,'com') and exists(select 1 from m) or exists(select 1 from q where role='com'),'fire',exists(select 1 from q where role='fire'),'dep',coalesce((select jsonb_agg(distinct dept) from q where role='dep'),'[]'))$$;

-- კომენტარები: საბუთს არ ცვლის. მაყურებელი ხედავს თავისსა და პასუხებს, ადმინი და სპეციალისტი ყველას
create table safety.notes(id bigint generated always as identity primary key,co uuid not null references safety.companies(id) on delete cascade,rec text not null,re bigint references safety.notes(id) on delete cascade,u uuid references safety.users(id) on delete set null,w text not null,x text not null,at timestamptz not null default now(),done text not null default '');
create index on safety.notes(co,id);create index on safety.notes(re);alter table safety.notes enable row level security;revoke all on safety.notes from public,anon,authenticated;
create function public.safety_note(p jsonb) returns jsonb language plpgsql security definer set search_path='' as $$declare k safety.companies;ro text;me safety.users;r safety.records;n safety.notes;t text;ti text;begin
 k:=safety.need(p->>'co',array['admin','spec','view']);ro:=safety.role_of(k.id);select * into me from safety.users where id=auth.uid();
 if p->>'a'='add' then t:=safety.s(p,'x',1000);if t='' then perform safety.err(400,'დაწერე კომენტარი.');end if;perform safety.lim('note:'||me.id,60,60);
  if safety.s(p,'re')<>'' then select z.* into n from safety.notes z where z.co=k.id and z.id::text=p->>'re' and z.re is null and (ro<>'view' or z.u=me.id);if n.id is null then perform safety.err(404,'კომენტარი ვერ მოიძებნა.');end if;end if;
  select * into r from safety.records z where z.co=k.id and z.id=coalesce(n.rec,safety.s(p,'rec')) and not z.gone;if r.id is null or safety.vis(r.data,ro,safety.can(k.id,'med')) is null then perform safety.err(404,'ჩანაწერი ვერ მოიძებნა.');end if;
  insert into safety.notes(co,rec,re,u,w,x) values(k.id,r.id,n.id,me.id,me.name,t);if n.id is not null and ro='view' then update safety.notes set done='' where id=n.id;end if;
  if ro='view' and safety.ptw_on(k.id) then perform safety.ptw_say(k.id,null,null,array['hse'],'კომენტარი: '||me.name,t);end if;
 elsif p->>'a'='done' then if ro='view' then perform safety.err(403,'ამის უფლება არ გაქვს.');end if;update safety.notes z set done=case when p->>'on'='0' then '' else me.name end where z.co=k.id and z.id::text=safety.s(p,'id') and z.re is null;end if;
 return coalesce((select jsonb_agg(jsonb_build_object('id',z.id,'rec',z.rec,'re',z.re,'w',z.w,'x',z.x,'at',z.at,'done',z.done,'my',z.u=me.id) order by z.id) from safety.notes z left join safety.notes y on y.id=z.re where z.co=k.id and (ro<>'view' or z.u=me.id or y.u=me.id)),'[]');end$$;

-- გუნდი: როლი, დამატებითი ფუნქციები, ვადა
create function safety.xtra(x jsonb,ro text) returns jsonb language sql immutable set search_path='' as $$select case when ro='spec' and jsonb_typeof(x)='object' then coalesce((select jsonb_object_agg(e.key,case when e.value~'^20[0-9]{2}-[01][0-9]-[0-3][0-9]$' then e.value else '' end) from jsonb_each_text(x) e where e.key in('med','appr','inc','com','resume')),'{}') else '{}' end$$;
create function public.safety_team(p jsonb) returns jsonb language plpgsql security definer set search_path='' as $$declare k safety.companies;r jsonb;ro text;i text;x jsonb;m safety.members;begin
 k:=safety.need(p->>'co',array['admin']);ro:=safety.s(p,'role');x:=safety.xtra(p->'extra',ro);
 if p->>'a'='inv' then r:=public.safety_api('invite',p);update safety.tokens set extra=x,days=case when ro='view' then least(greatest(coalesce((nullif(p->>'days',''))::int,0),0),730) end where hash=encode(sha256(convert_to(r->>'t','utf8')),'hex');return r;end if;
 if p->>'a'='set' then i:=safety.s(p,'u');select z.* into m from safety.members z where z.co=k.id and z.u::text=i;if m.u is null or m.role='worker' then perform safety.err(404,'მომხმარებელი ვერ მოიძებნა.');end if;
  if ro not in('admin','spec','view') then perform safety.err(400,'აირჩიე როლი.');end if;if m.u=auth.uid() and ro<>'admin' then perform safety.err(400,'საკუთარ როლს ვერ შეიცვლი.');end if;
  if ro<>m.role then perform public.safety_api('role',jsonb_build_object('co',k.id,'u',i,'role',ro));end if;
  update safety.members z set extra=x,till=case when ro='view' and coalesce(p->>'till','')<>'' then safety.ptw_date(p->>'till','ვადა არასწორია.') end where z.co=k.id and z.u=m.u;perform safety.log(k.id,'rights',i||': '||ro||' '||(select coalesce(string_agg(z,','),'') from jsonb_object_keys(x) z));end if;
 if p->>'a'='padd' then i:=safety.s(p,'u');ro:=safety.s(p,'role');if not safety.ptw_on(k.id) then perform safety.err(403,'კონტრაქტორის ნებართვები ამ კომპანიაში ჩართული არ არის.');end if;if ro not in('com','dep','fire') then perform safety.err(400,'აირჩიე როლი.');end if;
  select z.* into m from safety.members z where z.co=k.id and z.u::text=i and z.role in('admin','spec');if m.u is null then perform safety.err(404,'მომხმარებელი ვერ მოიძებნა.');end if;
  if ro='dep' and not exists(select 1 from safety.ptw_cfg g,jsonb_array_elements(g.depts) v where g.co=k.id and v->>'id'=safety.s(p,'dept')) then perform safety.err(400,'აირჩიე დეპარტამენტი.');end if;
  if not exists(select 1 from safety.ptw_people z where z.co=k.id and z.u=m.u and z.role=ro and z.dept is not distinct from case when ro='dep' then safety.s(p,'dept') end) then insert into safety.ptw_people(co,role,dept,n,u) select k.id,ro,case when ro='dep' then safety.s(p,'dept') end,u.name,u.id from safety.users u where u.id=m.u;end if;end if;
 return jsonb_build_object('on',safety.ptw_on(k.id),'m',coalesce((select jsonb_object_agg(z.u,jsonb_build_object('extra',z.extra,'till',z.till)) from safety.members z where z.co=k.id),'{}'),'depts',coalesce((select z.depts from safety.ptw_cfg z where z.co=k.id),'[]'),
  'ptw',coalesce((select jsonb_agg(jsonb_build_object('id',z.id,'role',z.role,'dept',z.dept,'n',coalesce(u.name,z.n),'email',u.email,'u',z.u,'exp',z.exp) order by z.n) from safety.ptw_people z left join safety.users u on u.id=z.u where z.co=k.id),'[]'));end$$;

create or replace function public.safety_hist(p jsonb) returns jsonb language plpgsql security definer set search_path='' as $$declare k safety.companies;ro text;md boolean;begin
 k:=safety.need(p->>'co',array['admin','spec','support']);ro:=safety.role_of(k.id);md:=safety.can(k.id,'med');
 return coalesce((select jsonb_agg(jsonb_build_object('v',q.ver,'at',q.at,'by',coalesce(u.name,''),'d',safety.vis(q.data,ro,md)) order by q.ver desc) from(select h.* from safety.history h where h.co=k.id and h.id=safety.s(p,'id') and (md or h.data->>'m' not in('med','prof')) and exists(select 1 from safety.records r where r.co=k.id and r.id=h.id and not r.gone) order by h.ver desc limit 30)q left join safety.users u on u.id=q.by_u),'[]');end$$;

-- არსებულ ფუნქციებში მხოლოდ დასახელებული ადგილები იცვლება; თუ ტექსტი ზუსტად ერთხელ არ მოიძებნა, მიგრაცია ჩერდება
do $do$declare q record;d text;f text:='';begin
 for q in select * from(values
 (1,'public.safety_api(text,jsonb)','insert into safety.members values(tk.co,me.id,tk.role,tk.staff);','insert into safety.members(co,u,role,staff,extra,till) values(tk.co,me.id,tk.role,tk.staff,coalesce(tk.extra,''{}''),case when tk.days>0 then safety.ptw_day()+tk.days end);'),
 (2,'public.safety_api(text,jsonb)','join safety.companies k2 on k2.id=m.co where m.u=me.id union all','join safety.companies k2 on k2.id=m.co where m.u=me.id and (m.till is null or m.till>=safety.ptw_day()) union all'),
 (3,'public.safety_api(text,jsonb)','if a=''pull'' then k:=safety.need(p->>''co'',array[''admin'',''spec'',''support'']);','if a=''pull'' then k:=safety.need(p->>''co'',array[''admin'',''spec'',''support'',''view'']);'),
 (4,'public.safety_api(text,jsonb)','return jsonb_build_object(''role'',ro,','return jsonb_build_object(''role'',ro,''x'',safety.rights(k.id),''nn'',(select max(z.id) from safety.notes z where z.co=k.id),'),
 (5,'public.safety_api(text,jsonb)','from safety.drives z where z.co=k.id),''seq'',k.seq','from safety.drives z where z.co=k.id and ro<>''view''),''seq'',k.seq'),
 (6,'public.safety_api(text,jsonb)','case when q.gone then null else q.data end)) from safety.records q where q.co=k.id and q.seq>sq)','case when q.gone then null else safety.vis(q.data,ro,w.md) end)) from safety.records q,(select safety.can(k.id,''med'') md) w where q.co=k.id and q.seq>sq)'),
 (7,'public.safety_api(text,jsonb)','elsif a=''push'' then k:=','elsif a=''push'' then return public.safety_push(p);k:='),
 (8,'public.safety_api(text,jsonb)','if not ro=any(array[''admin'',''spec'',''worker'']) then','if not ro=any(array[''admin'',''spec'',''worker'',''view'']) then'),
 (9,'public.safety_api(text,jsonb)','elsif ro in(''admin'',''spec'') then update safety.members m set role=ro where','elsif ro in(''admin'',''spec'',''view'') then update safety.members m set role=ro,extra=''{}'',till=null where'),
 (10,'public.safety_api(text,jsonb)','else k:=safety.need(p->>''co'',array[''admin'',''spec'',''support'',''worker'']);i:=safety.s(p,''id'');','else k:=safety.need(p->>''co'',array[''admin'',''spec'',''support'',''worker'',''view'']);i:=safety.s(p,''id'');if safety.role_of(k.id) in(''spec'',''view'') and not safety.fok(k.id,i) then perform safety.err(404,''ფაილი ვერ მოიძებნა.'');end if;'),
 (11,'public.safety_push(jsonb)','select * into o from safety.records where co=c and id=d->>''id'';','select * into o from safety.records where co=c and id=d->>''id'';if ro=''spec'' and coalesce(o.m,d->>''m'') in(''med'',''prof'') and not safety.can(c,''med'') then perform safety.err(403,''სამედიცინო ჩანაწერი ადმინს შეჰყავს.'');end if;'),
 (12,'public.safety_push(jsonb)','d:=safety.rdata(d,c);','d:=safety.rdata(d,c);if ro=''spec'' and d->>''m'' in(''risk'',''order'',''instr'') and (d?''ok'') is distinct from coalesce(o.data?''ok'',false) and not safety.can(c,''appr'') then perform safety.err(403,''დამტკიცება ადმინს შეუძლია. გაუგზავნე დასამტკიცებლად.'');end if;if ro=''spec'' and d->>''m''=''inc'' and not safety.can(c,''inc'') and exists(select 1 from unnest(array[''cdate'',''com'',''binfo'',''treat'',''wit'',''env'',''an'',''viol'',''ms'',''op'',''num'',''end'',''send2'']) z where safety.nn(d->z)<>safety.nn(o.data->z)) then perform safety.err(403,''მოკვლევის ნაწილს ადმინი ავსებს.'');end if;'),
 (13,'public.safety_ptw_x(jsonb)','array[''admin'',''spec'',''support'']','array[''admin'',''spec'',''support'',''view'']'),
 (17,'public.safety_ptw_x(jsonb)','return safety.ptw_dump(k.id,p->>''ph''=''1'');','if safety.role_of(k.id)=''view'' then x:=safety.ptw_dump(k.id,false);return x||jsonb_build_object(''con'',coalesce((select jsonb_agg(jsonb_set(z-''note'',''{data}'',(z->''data'')-array[''tel'',''code'']) order by o) from jsonb_array_elements(x->''con'') with ordinality q(z,o)),''[]''));end if;return safety.ptw_dump(k.id,p->>''ph''=''1'');'),
 (14,'public.safety_ptw(jsonb)','if a=''resume'' then if n.st<>''stop'' then','if a=''resume'' then if safety.role_of(c)=''spec'' and not safety.can(c,''resume'') and (select v->>''w'' from jsonb_array_elements(n.log) with ordinality z(v,o) where v->>''x'' like ''შეაჩერა%'' order by o desc limit 1) is distinct from me.name then perform safety.err(403,''ეს სამუშაო სხვამ შეაჩერა. განახლება მას ან ადმინს შეუძლია.'');end if;if n.st<>''stop'' then'),
 (15,'public.safety_bk(jsonb)','''ptw'',safety.ptw_dump(c,ph))','''ptw'',safety.ptw_dump(c,ph),''notes'',coalesce((select jsonb_agg(to_jsonb(z)-''co'' order by z.id) from safety.notes z where z.co=c),''[]''))'),
 (16,'safety.need(text,text[],boolean)','else ''კომპანია შეჩერებულია.'' end','when ''on'' then ''წვდომის ვადა გავიდა.'' else ''კომპანია შეჩერებულია.'' end')
 )v(n,f,a,b) order by n loop
  d:=pg_get_functiondef(q.f::regprocedure);if (length(d)-length(replace(d,q.a,'')))/length(q.a)<>1 then raise exception 'patch % not unique',q.n;end if;execute replace(d,q.a,q.b);end loop;end$do$;
revoke all on function safety.rights(uuid),safety.can(uuid,text),safety.nn(jsonb),safety.vis(jsonb,text,boolean),safety.fok(uuid,text),safety.xtra(jsonb,text),public.safety_note(jsonb),public.safety_team(jsonb) from public,anon,authenticated;
grant execute on function public.safety_note(jsonb),public.safety_team(jsonb) to authenticated;
