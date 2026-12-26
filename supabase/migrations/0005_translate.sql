-- თვის რეპორტის თარგმნა. ვის აქვს ჩართული: safety.settings 'tr' ("all" ან კომპანიების ნომრების სია); ხარჯის ზღვარი თვეში: 'tr_max' (სულ) და 'tr_co' (ერთ კომპანიაზე), სიმბოლოებში
create table safety.trans_use(co uuid not null references safety.companies(id) on delete cascade,ym text not null,n bigint not null default 0,primary key(co,ym));
alter table safety.trans_use enable row level security;revoke all on safety.trans_use from public,anon,authenticated;
insert into safety.settings values('tr','[]'),('tr_max','450000'),('tr_co','100000') on conflict do nothing;
create function public.safety_tr(p jsonb) returns jsonb language plpgsql security definer set search_path='' as $$declare c uuid:=(p->>'co')::uuid;v jsonb;y text:=to_char(now() at time zone 'America/Los_Angeles','YYYY-MM');k int:=coalesce((p->>'n')::int,0);begin
 select z.v into v from safety.settings z where z.name='tr';if v is null or not(v='"all"' or v @> to_jsonb(c::text)) then return '{"on":false}';end if;
 if k>0 then
  perform safety.lim('tr:'||c,60,60);perform pg_advisory_xact_lock(hashtext('safety-tr'));
  if (select coalesce(sum(n),0) from safety.trans_use where ym=y)+k>(select (z.v#>>'{}')::bigint from safety.settings z where z.name='tr_max') or (select coalesce(sum(n),0) from safety.trans_use where ym=y and co=c)+k>(select (z.v#>>'{}')::bigint from safety.settings z where z.name='tr_co') then perform safety.err(429,'ამ თვის თარგმნის ლიმიტი ამოიწურა. მომავალ თვეში განახლდება.');end if;
  insert into safety.trans_use values(c,y,k) on conflict(co,ym) do update set n=safety.trans_use.n+excluded.n;
 end if;
 return '{"on":true}';end$$;
revoke all on function public.safety_tr(jsonb) from public,anon,authenticated;grant execute on function public.safety_tr(jsonb) to service_role;
