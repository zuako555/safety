-- Drive-ში ფაილების დალაგება საქაღალდეებად. ირთვება safety.settings-ის ჩანაწერით 'tidy': "all" ან კომპანიების ნომრების სია.
alter table safety.files add column dir text;
alter table safety.drives add column dirs jsonb not null default '{}',add column root text,add column tidy_at timestamptz;

-- საქაღალდის სახელი: ზედმეტი სიმბოლოების გარეშე
create function safety.dname(t text) returns text language sql immutable set search_path='' as $$select left(btrim(regexp_replace(replace(coalesce(t,''),'/','-'),'\s+',' ','g')),80)$$;

-- სად უნდა იდოს ფაილი: "ტაბი" ან "ტაბი/ქვესაქაღალდე". null: ჩანაწერი ჯერ არ არსებობს.
create function safety.fdir(c uuid,i text) returns text language plpgsql stable set search_path='' as $$declare r record;t text;s text;n int;sid text;begin
 select z.m,z.data into r from safety.records z where z.co=c and not z.gone and (z.data->'files' @> jsonb_build_array(jsonb_build_object('id',i)) or z.data->'after' @> jsonb_build_array(jsonb_build_object('id',i))) order by z.id limit 1;
 if r.m is null then return null;end if;
 t:=('{"task":"დავალებები","staff":"თანამშრომლები","brief":"ინსტრუქტაჟი","train":"სწავლება და სერტიფიკატები","med":"სამედიცინო შემოწმება","ppe":"დამცავი საშუალებები","ins":"დაზღვევა","risk":"რისკის შეფასება","review":"რისკის შეფასება","insp":"შემოწმება","issue":"ხარვეზები","permit":"სამუშაოს ნებართვები","equip":"ტექნიკა და მოწყობილობა","fire":"ცეცხლმაქრები","drill":"ევაკუაციის წვრთნა","contr":"კონტრაქტორები","inc":"უბედური შემთხვევა","near":"საშიში შემთხვევა","prof":"პროფესიული დაავადება","order":"ბრძანებები და პოლიტიკა","instr":"უსაფრთხოების ინსტრუქციები","file":"სხვა დოკუმენტები"}'::jsonb)->>r.m;
 if t is null then t:='სხვა დოკუმენტები';end if;
 if r.m='file' then s:=safety.dname(r.data->>'kind');if s='' then s:='დაუხარისხებელი';end if;
 elsif r.m='staff' then sid:=r.data->>'id';
 elsif r.m in('train','med','ppe','prof') then
  -- ერთი ფაილი რამდენიმე თანამშრომელზე ტაბის საქაღალდეში რჩება
  select count(distinct z.data->>'staff'),min(z.data->>'staff') into n,sid from safety.records z where z.co=c and not z.gone and z.m=r.m and jsonb_typeof(z.data->'staff')='string' and z.data->'files' @> jsonb_build_array(jsonb_build_object('id',i));
  if n<>1 then sid:=null;end if;
 end if;
 if sid is not null then select safety.dname(z.data->>'n')||case when exists(select 1 from safety.records y where y.co=c and y.m='staff' and not y.gone and y.id<>z.id and safety.dname(y.data->>'n')=safety.dname(z.data->>'n')) then ' ('||coalesce(nullif(safety.dname(z.data->>'job'),''),'')||' '||left(z.id,4)||')' else '' end into s from safety.records z where z.co=c and z.id=sid and z.m='staff' and not z.gone;end if;
 return t||case when coalesce(s,'')<>'' then '/'||s else '' end;end$$;

create function public.safety_tidy(p jsonb) returns jsonb language plpgsql security definer set search_path='' as $$declare c uuid:=(p->>'co')::uuid;d safety.drives;v jsonb;l jsonb;rt text;begin
 if p->>'do'='shared' then return jsonb_build_object('root',(select z.root from safety.drives z where z.email=p->>'email' and z.root is not null order by z.at,z.co limit 1));end if;
 select * into d from safety.drives where co=c;if d.co is null then return '{"off":1}';end if;
 if p->>'do'='start' then
  select z.v into v from safety.settings z where name='tidy';if v is null or not(v='"all"' or v @> to_jsonb(c::text)) or d.broken then return '{"off":1}';end if;
  -- ერთ Google ანგარიშზე ერთდროულად მხოლოდ ერთი დალაგება მიდის
  perform pg_advisory_xact_lock(hashtext('tidy:'||d.email));
  if exists(select 1 from safety.drives z where z.email=d.email and z.tidy_at>now()-interval '2 minutes') then return '{"busy":1}';end if;
  select jsonb_agg(jsonb_build_object('id',q.id,'drive',q.drive,'dir',q.want,'name',q.nm)) into l from (select f.id,f.drive,safety.fdir(c,f.id) want,to_char(f.at at time zone 'Asia/Tbilisi','YYYY-MM-DD')||' '||f.name nm,f.dir from safety.files f where f.co=c order by f.at) q where q.want is not null and q.want is distinct from q.dir;
  if l is null and d.root is not null then return '{"n":0}';end if;
  select z.root into rt from safety.drives z where z.email=d.email and z.root is not null order by z.at,z.co limit 1;
  update safety.drives set tidy_at=now() where co=c;
  return jsonb_build_object('n',coalesce(jsonb_array_length(l),0),'enc',d.enc,'folder',d.folder,'dirs',d.dirs,'root',d.root,'shared',rt,'files',coalesce((select jsonb_agg(x) from (select x from jsonb_array_elements(l) x limit 20) q),'[]'));
 elsif p->>'do'='root' then update safety.drives set root=p->>'root' where co=c;
 elsif p->>'do'='dir' then update safety.drives set dirs=dirs||jsonb_build_object(p->>'path',p->>'id') where co=c;
 elsif p->>'do'='moved' then update safety.files set dir=p->>'dir' where co=c and id=p->>'id';
 elsif p->>'do'='end' then update safety.drives set tidy_at=null where co=c;
 end if;
 return '{}';end$$;
revoke all on function safety.dname(text),safety.fdir(uuid,text),public.safety_tidy(jsonb) from public,anon,authenticated;grant execute on function public.safety_tidy(jsonb) to service_role;

-- სხვა Google ანგარიშზე გადასვლისას ძველი საქაღალდეები ივიწყება
create function safety.drive_reset() returns trigger language plpgsql set search_path='' as $$begin if new.folder<>old.folder then new.dirs:='{}';new.root:=null;new.tidy_at:=null;end if;return new;end$$;
revoke all on function safety.drive_reset() from public,anon,authenticated;
create trigger drive_reset before update on safety.drives for each row execute function safety.drive_reset();
insert into safety.settings values('tidy','[]') on conflict do nothing;
