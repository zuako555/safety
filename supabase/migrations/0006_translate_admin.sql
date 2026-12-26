-- თარგმნის ჩართვა კომპანიაზე: მხოლოდ მთავარი ადმინი
create function public.safety_tr_admin(p jsonb default '{}') returns jsonb language plpgsql security definer set search_path='' as $$declare v jsonb;i text:=p->>'co';y text:=to_char(now() at time zone 'America/Los_Angeles','YYYY-MM');begin
 if not exists(select 1 from safety.users u where u.id=auth.uid() and u.super) then perform safety.err(403,'ამის უფლება არ გაქვს.');end if;
 select z.v into v from safety.settings z where z.name='tr' for update;
 if v is null or jsonb_typeof(v)<>'array' then select case when v='"all"' then coalesce(jsonb_agg(c.id::text),'[]') else '[]' end into v from safety.companies c;end if;
 if i is not null then
  if jsonb_typeof(p->'on') is distinct from 'boolean' or not exists(select 1 from safety.companies c where c.id::text=i) then perform safety.err(400,'არასწორი მონაცემი.');end if;
  if (p->>'on')::boolean<>(v ? i) then
   v:=case when (p->>'on')::boolean then v||to_jsonb(i) else v-i end;insert into safety.settings values('tr',v) on conflict on constraint settings_pkey do update set v=excluded.v;perform safety.log(i::uuid,case when (p->>'on')::boolean then 'tr-on' else 'tr-off' end);
  end if;
 end if;
 return jsonb_build_object('on',v,'use',coalesce((select jsonb_object_agg(t.co,t.n) from safety.trans_use t where t.ym=y),'{}'),'max',(select (z.v#>>'{}')::bigint from safety.settings z where z.name='tr_co'));end$$;
revoke all on function public.safety_tr_admin(jsonb) from public,anon,authenticated;grant execute on function public.safety_tr_admin(jsonb) to authenticated;
