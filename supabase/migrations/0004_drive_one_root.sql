-- ერთი Google ანგარიშის ყველა კომპანია ერთ საქაღალდეში, თითო თავისი სახელით
alter table safety.drives add column fname text;
create or replace function public.safety_tidy(p jsonb) returns jsonb language plpgsql security definer set search_path='' as $$declare c uuid:=(p->>'co')::uuid;d safety.drives;v jsonb;l jsonb;sb jsonb;rt text;nm text;begin
 if p->>'do'='shared' then return jsonb_build_object('root',(select z.root from safety.drives z where z.email=p->>'email' and z.root is not null order by z.at,z.co limit 1));end if;
 select * into d from safety.drives where co=c;if d.co is null then return '{"off":1}';end if;
 if p->>'do'='start' then
  select z.v into v from safety.settings z where name='tidy';if v is null or not(v='"all"' or v @> to_jsonb(c::text)) or d.broken then return '{"off":1}';end if;
  perform pg_advisory_xact_lock(hashtext('tidy:'||d.email));
  if exists(select 1 from safety.drives z where z.email=d.email and z.tidy_at>now()-interval '2 minutes') then return '{"busy":1}';end if;
  select safety.dname(k.data->>'n') into nm from safety.companies k where k.id=c;
  select jsonb_agg(jsonb_build_object('id',q.id,'drive',q.drive,'dir',q.want,'name',q.nm)) into l from (select f.id,f.drive,safety.fdir(c,f.id) want,to_char(f.at at time zone 'Asia/Tbilisi','YYYY-MM-DD')||' '||f.name nm,f.dir from safety.files f where f.co=c order by f.at) q where q.want is not null and q.want is distinct from q.dir;
  -- ამავე ანგარიშის სხვა კომპანიები: ჯერ არ გადასულა ან სახელი შეეცვალა
  select jsonb_agg(jsonb_build_object('co',z.co,'folder',z.folder,'name',safety.dname(k.data->>'n'))) into sb from safety.drives z join safety.companies k on k.id=z.co where z.email=d.email and z.co<>c and not z.broken and (v='"all"' or v @> to_jsonb(z.co::text)) and (z.root is null or z.fname is distinct from safety.dname(k.data->>'n'));
  if l is null and sb is null and d.root is not null and d.fname is not distinct from nm then return '{"n":0}';end if;
  select z.root into rt from safety.drives z where z.email=d.email and z.root is not null order by z.at,z.co limit 1;
  update safety.drives set tidy_at=now() where co=c;
  return jsonb_build_object('n',coalesce(jsonb_array_length(l),0),'enc',d.enc,'folder',d.folder,'dirs',d.dirs,'root',d.root,'shared',rt,'rename',case when d.fname is distinct from nm then nm end,'sibs',coalesce(sb,'[]'),'files',coalesce((select jsonb_agg(x) from (select x from jsonb_array_elements(l) x limit 20) q),'[]'));
 elsif p->>'do'='root' then update safety.drives set root=coalesce(p->>'root',root),fname=coalesce(p->>'name',fname) where co=c;
 elsif p->>'do'='dir' then update safety.drives set dirs=dirs||jsonb_build_object(p->>'path',p->>'id') where co=c;
 elsif p->>'do'='moved' then update safety.files set dir=p->>'dir' where co=c and id=p->>'id';
 elsif p->>'do'='end' then update safety.drives set tidy_at=null where co=c;
 end if;
 return '{}';end$$;
