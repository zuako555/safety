-- თვის რეპორტი: ახალი ტაბი 'rep' (ჩანაწერები, ტაბის დამალვა და გათიშვა)
create or replace function safety.mods() returns text[] language sql immutable set search_path='' as $$select array['task','staff','brief','train','med','ppe','ins','risk','review','insp','issue','permit','equip','fire','drill','contr','inc','near','prof','order','instr','file','rep']$$;
