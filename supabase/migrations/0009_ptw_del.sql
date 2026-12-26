-- დასრულებული კონტრაქტორის წაშლა: მხოლოდ კომპანიის ადმინი, მხოლოდ გაუქმებული წვდომით და ღია ნებართვის გარეშე
create function public.safety_ptw_del(p jsonb) returns jsonb language plpgsql security definer set search_path='' as $$declare k safety.ptw_con;begin
 if auth.uid() is null then perform safety.err(401,'შედი სისტემაში.');end if;
 select z.* into k from safety.ptw_con z where z.id::text=safety.s(p,'id') and z.co::text=safety.s(p,'co');
 if k.id is null or not safety.ptw_on(k.co) or not (safety.ptw_roles(k.co)->>'adm')::boolean then perform safety.err(403,'კონტრაქტორის წაშლა მხოლოდ კომპანიის ადმინს შეუძლია.');end if;
 perform 1 from safety.ptw_cfg z where z.co=k.co for update;select z.* into k from safety.ptw_con z where z.id=k.id for update;if k.id is null then perform safety.err(404,'კონტრაქტორი ვერ მოიძებნა.');end if;
 if safety.ptw_live(k) then perform safety.err(409,'ჯერ ლინკი გააუქმე. მოქმედი კონტრაქტორი არ იშლება.');end if;
 if exists(select 1 from safety.ptw_per q where q.con=k.id and q.st not in('closed','no')) then perform safety.err(409,'კონტრაქტორს ღია ნებართვა აქვს. ჯერ ის დახურე ან გააუქმე.');end if;
 delete from safety.ptw_msg m where m.con=k.id;delete from safety.ptw_con z where z.id=k.id;perform safety.log(k.co,'ptw-del',left(k.data->>'n',100));return '{"ok":1}';end$$;
revoke all on function public.safety_ptw_del(jsonb) from public,anon,authenticated;grant execute on function public.safety_ptw_del(jsonb) to authenticated;
