-- დაცვა: ჩანაწერი გზაში არ უნდა დაიკარგოს. არსებული safety_api უცვლელია.

-- 1. შენახვა თითო ჩანაწერად: ერთი უარყოფილი დანარჩენს აღარ აჩერებს
create function public.safety_push(p jsonb) returns jsonb language plpgsql security definer set search_path='' as $$
declare me safety.users;k safety.companies;c uuid;ro text;sq bigint;x jsonb;d jsonb;o safety.records;i text;vs jsonb:='{}';cf jsonb:='[]';bd jsonb:='[]';cv int;cc jsonb;cb text;td text:=to_char(now() at time zone 'Asia/Tbilisi','YYYY-MM-DD');begin
 k:=safety.need(p->>'co',array['admin','spec'],true);c:=k.id;ro:=safety.role_of(c);sq:=k.seq+1;select * into me from safety.users where id=auth.uid();
 if jsonb_array_length(coalesce(p->'recs','[]'))>1000 then perform safety.err(413,'ერთ ჯერზე ძალიან ბევრი ჩანაწერია.');end if;
 for x in select * from jsonb_array_elements(coalesce(p->'recs','[]')) loop begin
  d:=x->'d';o:=null;select * into o from safety.records where co=c and id=d->>'id';
  if o.id is not null and (o.gone or o.ver<>coalesce((x->>'v')::int,0)) then cf:=cf||jsonb_build_object('id',o.id,'v',o.ver,'d',case when o.gone then null else o.data end);continue;end if;
  if coalesce(d->'ok','null')<>'null' then d:=d||jsonb_build_object('ok',case when o.id is not null and coalesce(o.data->'ok','null')<>'null' then o.data->'ok' else jsonb_build_object('by',me.name,'at',td) end);else d:=d-'ok';end if;
  d:=safety.rdata(d,c);
  if o.id is not null then if o.m<>d->>'m' then perform safety.err(400,'ტიპის შეცვლა არ შეიძლება.');end if;
   if o.data?'ok' then if d?'ok' then if (o.data-array['sigs','log','up'])<>(d-array['sigs','log','up']) then perform safety.err(409,'დამტკიცებული დოკუმენტი ჯერ უნდა გაიხსნას.');end if;else perform safety.log(c,'unlock',o.m||':'||o.id);end if;elsif d?'ok' then perform safety.log(c,'approve',o.m||':'||o.id);end if;end if;
  vs:=vs||jsonb_build_object(d->>'id',safety.put(c,d,o,sq));
 exception when others then bd:=bd||jsonb_build_object('id',x->'d'->>'id','t',case when sqlstate like 'PT%' then sqlerrm else 'სერვერმა ჩანაწერი ვერ მიიღო.' end,'c',case when sqlstate like 'PT%' then substr(sqlstate,3)::int else 400 end);end;end loop;
 for i in select * from jsonb_array_elements_text(coalesce(p->'del','[]')) loop begin
  if ro<>'admin' then perform safety.err(403,'სამუდამოდ წაშლა მხოლოდ კომპანიის ადმინს შეუძლია.');end if;o:=null;select * into o from safety.records where co=c and id=i and not gone;
  if o.id is not null then if o.data?'ok' then perform safety.err(409,'დამტკიცებული დოკუმენტის წაშლა არ შეიძლება.');end if;
   if o.m='staff' and exists(select 1 from safety.records z where z.co=c and not z.gone and z.id<>i and strpos(z.data::text,'"'||i||'"')>0) then perform safety.err(409,'ეს თანამშრომელი საბუთებში წერია, ამიტომ „წაშლილებში“ რჩება.');end if;
   update safety.records set gone=true,seq=sq,ver=ver+1,up=now() where co=c and id=i;perform safety.log(c,'erase',o.m||':'||i);end if;
 exception when others then bd:=bd||jsonb_build_object('id',i,'t',case when sqlstate like 'PT%' then sqlerrm else 'ვერ წაიშალა.' end,'c',case when sqlstate like 'PT%' then substr(sqlstate,3)::int else 400 end);end;end loop;
 cv:=k.ver;if p?'c' then begin if coalesce((p->>'cv')::int,0)<>cv then cc:=safety.crow(k);else update safety.companies set data=safety.cdata(p->'c'),ver=k.ver+1 where id=c;cv:=k.ver+1;end if;exception when others then cv:=k.ver;cb:=case when sqlstate like 'PT%' then sqlerrm else 'კომპანიის მონაცემები ვერ შეინახა.' end;end;end if;
 update safety.companies set seq=sq,used=now() where id=c;return jsonb_build_object('v',vs,'conf',cf,'bad',bd,'cbad',cb,'cv',cv,'cc',cc,'seq',sq,'prev',sq-1);end$$;

-- 2. ძველი ვერსიები
create function public.safety_hist(p jsonb) returns jsonb language plpgsql security definer set search_path='' as $$declare k safety.companies;begin
 k:=safety.need(p->>'co',array['admin','spec','support']);
 return coalesce((select jsonb_agg(jsonb_build_object('v',q.ver,'at',q.at,'by',coalesce(u.name,''),'d',q.data) order by q.ver desc) from(select h.* from safety.history h where h.co=k.id and h.id=safety.s(p,'id') and exists(select 1 from safety.records r where r.co=k.id and r.id=h.id and not r.gone) order by h.ver desc limit 30)q left join safety.users u on u.id=q.by_u),'[]');end$$;

-- 3. კონტრაქტორის ბარათის ისტორია: ვინ დაამატა, დაუშვა, ჩაუტარა ინსტრუქტაჟი, გააუქმა
alter table safety.ptw_con add column log jsonb not null default '[]';
create function safety.ptw_con_log() returns trigger language plpgsql security definer set search_path='' as $$declare w text;l jsonb:='[]';v jsonb;b jsonb;n jsonb:='[]';begin
 if coalesce(current_setting('safety.quiet',true),'')='1' then return new;end if;
 w:=coalesce((select u.name from safety.users u where u.id=auth.uid()),'კონტრაქტორი');
 if tg_op='INSERT' then new.log:=safety.ptw_e(w,'დაამატა კონტრაქტორი');return new;end if;
 if new.data is distinct from old.data or new.dept<>old.dept then l:=l||safety.ptw_e(w,'შეცვალა მონაცემები'||case when new.dept<>old.dept then ' და დეპარტამენტი' else '' end);end if;
 if new.till<>old.till then l:=l||safety.ptw_e(w,'შეცვალა ხელშეკრულების ვადა: '||to_char(old.till,'DD.MM.YYYY')||' → '||to_char(new.till,'DD.MM.YYYY'));end if;
 if new.ws is distinct from old.ws then
  for v in select * from jsonb_array_elements(new.ws) loop select z into b from jsonb_array_elements(old.ws) z where z->>'id'=v->>'id';
   if b is null then l:=l||safety.ptw_e(w,'დაამატა მუშა: '||(v->>'n'));elsif b->>'n'<>v->>'n' then l:=l||safety.ptw_e(w,'შეცვალა მუშა: '||(b->>'n')||' → '||(v->>'n'));elsif b->>'cert' is distinct from v->>'cert' then l:=l||safety.ptw_e(w,'შეცვალა სერტიფიკატის ვადა: '||(v->>'n'));end if;
   if coalesce(v->>'brief','')<>'' and coalesce(b->>'brief','')='' then l:=l||safety.ptw_e(w,'ჩაუტარა ინსტრუქტაჟი: '||(v->>'n'));v:=v||jsonb_build_object('bby',w);elsif coalesce(v->>'brief','')='' then v:=v-'bby';end if;n:=n||jsonb_build_array(v);b:=null;end loop;
  for b in select z from jsonb_array_elements(old.ws) z where not exists(select 1 from jsonb_array_elements(new.ws) y where y->>'id'=z->>'id') loop l:=l||safety.ptw_e(w,'ამოიღო მუშა: '||(b->>'n')||case when coalesce(b->>'brief','')<>'' then ' (ინსტრუქტაჟი '||(b->>'brief')||coalesce(', '||(b->>'bby'),'')||')' else '' end);end loop;new.ws:=n;end if;
 if new.sent and not old.sent then l:=l||safety.ptw_e(w,'გაგზავნა უსაფრთხოებასთან');elsif old.sent and not new.sent then l:=l||safety.ptw_e(w,'დააბრუნა: '||new.note);end if;
 if new.adm and not old.adm then l:=l||safety.ptw_e(w,'დაუშვა ობიექტზე');end if;
 if new.fin and not old.fin then l:=l||safety.ptw_e(w,'გამოაცხადა დასრულება');end if;
 if new.hash is distinct from old.hash then l:=l||safety.ptw_e(w,'შექმნა ახალი ლინკი');elsif old.link and not new.link then l:=l||safety.ptw_e(w,'ლინკი გაუქმდა: '||new.why);end if;
 if l<>'[]' then new.log:=old.log||l;end if;return new;end$$;
create trigger ptw_con_hist before insert or update on safety.ptw_con for each row execute function safety.ptw_con_log();

-- 4. სრული ამონაწერი (გეგმა, რეპორტი, ასლი) და ასლიდან დაბრუნება
create function safety.ptw_dump(c uuid,ph boolean) returns jsonb language sql stable security definer set search_path='' as $$select jsonb_build_object(
 'cfg',(select jsonb_build_object('depts',g.depts,'rules',g.rules) from safety.ptw_cfg g where g.co=c),
 'con',coalesce((select jsonb_agg(to_jsonb(z)-array['co','hash','pin','tries','lock_until']||jsonb_build_object('live',safety.ptw_live(z)) order by z.created) from safety.ptw_con z where z.co=c),'[]'),
 'per',coalesce((select jsonb_agg(to_jsonb(z)-'co' order by z.id) from safety.ptw_per z where z.co=c),'[]'),
 'photo',case when ph then coalesce((select jsonb_agg(jsonb_build_object('per',z.per,'what',z.what,'data',z.data,'at',z.at) order by z.at) from safety.ptw_photo z where z.co=c),'[]') else '[]' end,
 'nph',(select count(*) from safety.ptw_photo z where z.co=c))$$;
create function public.safety_ptw_x(p jsonb) returns jsonb language plpgsql security definer set search_path='' as $$
#variable_conflict use_variable
declare k safety.companies;c uuid;x jsonb;v jsonb;m jsonb:='{}';g safety.ptw_cfg;i uuid;nw boolean;n int;o int;nc int:=0;np int:=0;mp jsonb:='{}';begin
 if p->>'a'='all' then k:=safety.need(p->>'co',array['admin','spec','support']);return safety.ptw_dump(k.id,p->>'ph'='1');end if;
 if p->>'a' is distinct from 'imp' then perform safety.err(400,'უცნობი მოთხოვნა.');end if;
 k:=safety.need(p->>'co',array['admin'],true);c:=k.id;x:=p->'x';if length(x::text)>60000000 then perform safety.err(413,'ასლი ძალიან დიდია.');end if;perform set_config('safety.quiet','1',true);
 insert into safety.ptw_cfg(co) values(c) on conflict do nothing;select * into g from safety.ptw_cfg z where z.co=c for update;
 for v in select * from jsonb_array_elements(coalesce(x->'cfg'->'depts','[]')) loop if v->>'id'~'^[a-z0-9]{1,24}$' and not exists(select 1 from jsonb_array_elements(g.depts) z where z->>'id'=v->>'id') then g.depts:=g.depts||jsonb_build_object('id',v->>'id','n',safety.s(v,'n'));end if;end loop;update safety.ptw_cfg set depts=g.depts where co=c;
 for v in select * from jsonb_array_elements(coalesce(x->'con','[]')) loop
  if coalesce(v->>'id','')!~'^[0-9a-f-]{36}$' or jsonb_typeof(v->'data') is distinct from 'object' or jsonb_typeof(v->'ws') is distinct from 'array' then continue;end if;
  if exists(select 1 from safety.ptw_con z where z.id=(v->>'id')::uuid and z.co=c) then continue;end if;
  i:=case when exists(select 1 from safety.ptw_con z where z.id=(v->>'id')::uuid) then gen_random_uuid() else (v->>'id')::uuid end;
  insert into safety.ptw_con(id,co,dept,data,till,ws,docs,kinds,sent,adm,fin,link,why,note,created,log) values(i,c,safety.s(v,'dept'),v->'data',(v->>'till')::date,v->'ws',coalesce(v->'docs','{}'),coalesce((select array_agg(z) from jsonb_array_elements_text(v->'kinds') z where g.rules?z),'{}'),coalesce((v->>'sent')::boolean,false),coalesce((v->>'adm')::boolean,false),coalesce((v->>'fin')::boolean,false),false,'აღდგა ასლიდან. საჭიროა ახალი ლინკი.',safety.s(v,'note',500),coalesce((v->>'created')::timestamptz,now()),case when jsonb_typeof(v->'log')='array' then v->'log' else '[]' end||safety.ptw_e((select u.name from safety.users u where u.id=auth.uid()),'აღადგინა ასლიდან'));m:=m||jsonb_build_object(v->>'id',i);nc:=nc+1;end loop;
 for v in select * from jsonb_array_elements(coalesce(x->'per','[]')) loop
  if not m?(v->>'con') or not g.rules?(v->>'kind') then continue;end if;o:=(v->>'id')::int;n:=o;if exists(select 1 from safety.ptw_per z where z.co=c and z.id=n) then select max(z.id)+1 into n from safety.ptw_per z where z.co=c;end if;
  insert into safety.ptw_per(co,id,con,kind,x,place,f,t,crew,need,ap,st,note,log) values(c,n,(m->>(v->>'con'))::uuid,v->>'kind',safety.s(v,'x',500),safety.s(v,'place',300),(v->>'f')::timestamptz,(v->>'t')::timestamptz,coalesce(v->'crew','[]'),coalesce((select array_agg(z) from jsonb_array_elements_text(v->'need') z where z in('dep','fire','hse')),'{dep}'),coalesce(v->'ap','{}'),v->>'st',safety.s(v,'note',500),coalesce(v->'log','[]'));mp:=mp||jsonb_build_object(o::text,n);np:=np+1;end loop;
 for v in select * from jsonb_array_elements(coalesce(x->'photo','[]')) loop if mp?(v->>'per') and v->>'data'~'^data:image/jpeg;base64,[A-Za-z0-9+/=]+$' and length(v->>'data')<=400000 then insert into safety.ptw_photo(co,per,what,data,at) values(c,(mp->>(v->>'per'))::int,left(v->>'what',20),v->>'data',coalesce((v->>'at')::timestamptz,now()));end if;end loop;
 delete from safety.ptw_msg z where z.co=c and z.sent is null and z.at=now();perform safety.log(c,'ptw-imp',nc||' / '||np);return jsonb_build_object('con',nc,'per',np);end$$;

-- 5. დრო გავიდა, სამუშაო კი არ დახურულა: შეხსენება ყოველ 4 საათში, ორი დღე
create or replace function safety.ptw_rem() returns void language plpgsql security definer set search_path='' as $$declare z record;begin
 for z in select q.*,k.dept,k.data->>'n' cn from safety.ptw_per q join safety.ptw_con k on k.id=q.con where q.st='wait' and q.t>now() and (q.log->-1->>'t')::timestamptz<now()-interval '30 minutes' and safety.ptw_on(q.co) and not exists(select 1 from safety.ptw_msg m where m.co=q.co and m.per=q.id and m.rem and m.at>(q.log->-1->>'t')::timestamptz) loop
  perform safety.ptw_say(z.co,z.id,z.con,array(select case v when 'dep' then 'dep:'||z.dept else v end from unnest(z.need) v where not z.ap?v)||array['hse'],'N-'||z.id||' ჯერ კიდევ პასუხს ელოდება',safety.ptw_kn(z.kind)||', '||z.place||'. '||z.cn||' 30 წუთია იცდის.',true);end loop;
 for z in select q.*,k.dept,k.data->>'n' cn from safety.ptw_per q join safety.ptw_con k on k.id=q.con where q.st in('run','stop') and q.t<now()-interval '5 minutes' and q.t>now()-interval '2 days' and safety.ptw_on(q.co) and not exists(select 1 from safety.ptw_msg m where m.co=q.co and m.per=q.id and m.rem and m.at>greatest(q.t,now()-interval '4 hours')) loop
  perform safety.ptw_say(z.co,z.id,z.con,array['con','dep:'||z.dept,'hse']||case when 'fire'=any(z.need) then array['fire'] else '{}'::text[] end,'N-'||z.id||': დრო გავიდა',safety.ptw_kn(z.kind)||', '||z.place||'. '||z.cn||'. ნებართვა '||to_char(z.t at time zone 'Asia/Tbilisi','HH24:MI')||'-მდე იყო, სამუშაო კი არ დახურულა.',true);end loop;
 if exists(select 1 from safety.ptw_msg m where m.sent is null and m.at between now()-interval '1 hour' and now()-interval '1 minute') then perform safety.ptw_kick();end if;delete from safety.ptw_msg m where m.at<now()-interval '14 days';end$$;

-- 6. ყოველდღიური სრული ასლი კომპანიის Drive-ში, პროგრამის გახსნის გარეშე
insert into safety.settings values('bk',jsonb_build_object('k',replace(gen_random_uuid()::text||gen_random_uuid()::text,'-',''))) on conflict do nothing;
create function public.safety_bk(p jsonb) returns jsonb language plpgsql security definer set search_path='' as $$declare c uuid;k safety.companies;ph boolean;begin
 if p->>'do'='list' then if p->>'k' is null or p->>'k' is distinct from (select z.v->>'k' from safety.settings z where z.name='bk') then perform safety.err(403,'ამის უფლება არ გაქვს.');end if;
  return coalesce((select jsonb_agg(q.co) from(select d.co from safety.drives d join safety.companies y on y.id=d.co where not d.broken and y.status='on' and (d.bk_at is null or d.bk_at<now()-interval '20 hours') and exists(select 1 from safety.records r where r.co=d.co) order by random() limit 3)q),'[]');end if;
 c:=(p->>'co')::uuid;select * into k from safety.companies where id=c;if k.id is null then perform safety.err(404,'კომპანია ვერ მოიძებნა.');end if;
 ph:=(select coalesce(sum(length(z.data)),0) from safety.ptw_photo z where z.co=c)<12000000;
 return jsonb_build_object('app','shromis-usafrtxoeba','v',1,'at',floor(extract(epoch from now())*1000),'d',jsonb_build_object('v',1,'cur',c,'cos',jsonb_build_array(k.data||jsonb_build_object('id',c)),'recs',coalesce((select jsonb_agg(r.data order by r.id) from safety.records r where r.co=c and not r.gone),'[]')),'files','[]'::jsonb,'ptw',safety.ptw_dump(c,ph));end$$;
create function safety.bk_kick() returns void language plpgsql security definer set search_path='' as $$begin
 if exists(select 1 from pg_catalog.pg_namespace n where n.nspname='net') then execute 'select net.http_post(url:=$1,body:=$2,headers:=$3,timeout_milliseconds:=60000)' using 'https://fyhfgcctceliwcpwluih.supabase.co/functions/v1/safety-drive',(select jsonb_build_object('a','cron','k',z.v->>'k') from safety.settings z where z.name='bk'),'{"Content-Type":"application/json"}'::jsonb;end if;
exception when others then raise warning 'bk_kick: %',sqlerrm;end$$;
do $$begin if exists(select 1 from pg_namespace where nspname='cron') then execute $q$select cron.schedule('safety-bk','17 * * * *','select safety.bk_kick()')$q$;end if;end$$;

revoke all on function safety.ptw_con_log(),safety.ptw_dump(uuid,boolean),safety.bk_kick(),public.safety_push(jsonb),public.safety_hist(jsonb),public.safety_ptw_x(jsonb),public.safety_bk(jsonb) from public,anon,authenticated;
grant execute on function public.safety_push(jsonb),public.safety_hist(jsonb),public.safety_ptw_x(jsonb) to authenticated;grant execute on function public.safety_bk(jsonb) to service_role;
