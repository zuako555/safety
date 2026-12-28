// ფაილები კომპანიის Google Drive-ში. უფლებას ყოველ ჯერზე ბაზა ამოწმებს, Drive-ის გასაღები ბრაუზერში არ გადის.
const URL_ = Deno.env.get("SUPABASE_URL")!, KEY = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, ANON = Deno.env.get("SUPABASE_ANON_KEY")!;
const CID = "811306391053-746do7rm2l31onkssm30j0l53b0mpc0j.apps.googleusercontent.com", SEC = Deno.env.get("GOOGLE_CLIENT_SECRET") || "", SCOPE = "https://www.googleapis.com/auth/drive.file";
const CORS = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "content-type,apikey,authorization,x-type", "Access-Control-Allow-Methods": "GET,POST" };
const out = (s: number, b: unknown) => new Response(JSON.stringify(b), { status: s, headers: { ...CORS, "Content-Type": "application/json", "Cache-Control": "no-store" } });
class E extends Error { s: number; constructor(s: number, m: string) { super(m); this.s = s; } }
const rpc = async (fn: string, body: unknown, auth: string, key: string) => {
  const r = await fetch(`${URL_}/rest/v1/rpc/${fn}`, { method: "POST", headers: { apikey: key, Authorization: auth, "Content-Type": "application/json" }, body: JSON.stringify(body) });
  const j = await r.json().catch(() => ({})); if (!r.ok) throw new E(r.status < 500 ? r.status : 500, j.message || "სერვერის შეცდომა."); return j;
};
const srv = (p: unknown) => rpc("safety_drive", { p }, "Bearer " + KEY, KEY);
const key = async () => crypto.subtle.importKey("raw", await crypto.subtle.digest("SHA-256", new TextEncoder().encode("safety-drive:" + KEY)), "AES-GCM", false, ["encrypt", "decrypt"]);
const b64 = (u: Uint8Array) => btoa(String.fromCharCode(...u)), un = (s: string) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
const enc = async (t: string, co: string) => { const iv = crypto.getRandomValues(new Uint8Array(12)); return b64(iv) + "." + b64(new Uint8Array(await crypto.subtle.encrypt({ name: "AES-GCM", iv, additionalData: new TextEncoder().encode(co) }, await key(), new TextEncoder().encode(t)))); };
const dec = async (s: string, co: string) => { const [i, d] = s.split("."); return new TextDecoder().decode(await crypto.subtle.decrypt({ name: "AES-GCM", iv: un(i), additionalData: new TextEncoder().encode(co) }, await key(), un(d))); };
const goog = async (p: Record<string, string>) => { const r = await fetch("https://oauth2.googleapis.com/token", { method: "POST", body: new URLSearchParams({ client_id: CID, client_secret: SEC, ...p }) }); return { ok: r.ok, j: await r.json().catch(() => ({})) }; };
const access = async (d: { enc: string }, co: string) => {
  const r = await goog({ grant_type: "refresh_token", refresh_token: await dec(d.enc, co) }); if (r.ok) return "Bearer " + r.j.access_token;
  if (r.j.error === "invalid_grant") { await srv({ do: "broken", co }); throw new E(409, "Google Drive-თან კავშირი გაწყდა. კომპანიის ადმინმა თავიდან უნდა დააკავშიროს."); } throw new E(502, "Google დროებით არ პასუხობს.");
};
const D3 = "https://www.googleapis.com/drive/v3/files", UP = "https://www.googleapis.com/upload/drive/v3/files";
const folder = async (at: string, name: string, parent?: string) => { const r = await fetch(D3 + "?fields=id", { method: "POST", headers: { Authorization: at, "Content-Type": "application/json" }, body: JSON.stringify({ name, mimeType: "application/vnd.google-apps.folder", ...(parent ? { parents: [parent] } : {}) }) }); if (!r.ok) throw new E(502, "Drive-ში საქაღალდე ვერ შეიქმნა."); return (await r.json()).id; };
const create = async (at: string, meta: unknown, type: string, body: Uint8Array) => {
  const b = "x" + crypto.randomUUID(), r = await fetch(UP + "?uploadType=multipart&fields=id", { method: "POST", headers: { Authorization: at, "Content-Type": "multipart/related; boundary=" + b }, body: new Blob([`--${b}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n${JSON.stringify(meta)}\r\n--${b}\r\nContent-Type: ${type}\r\n\r\n`, body, `\r\n--${b}--`]) });
  if (!r.ok) { const t = await r.text(); throw new E(r.status === 403 ? 409 : 502, /storageQuota/.test(t) ? "Google Drive სავსეა. გაათავისუფლე ადგილი." : /notFound|File not found/.test(t) ? "საქაღალდე „safety“ Drive-დან წაშლილია. აღადგინე ურნიდან ან გათიშე და თავიდან დააკავშირე Drive." : "ფაილი Drive-ში ვერ აიტვირთა."); } return (await r.json()).id;
};
const tdb = (p: unknown) => rpc("safety_tidy", { p }, "Bearer " + KEY, KEY);
const info = async (at: string, id: string) => { const r = await fetch(`${D3}/${encodeURIComponent(id)}?fields=id,name,parents,trashed`, { headers: { Authorization: at } }); if (r.status === 404) return null; if (!r.ok) throw new E(502, "Google Drive დროებით არ პასუხობს."); const j = await r.json(); return j.trashed ? null : j as { id: string; name: string; parents?: string[] }; };
const move = async (at: string, id: string, to: string, from: string, name?: string) => { const r = await fetch(`${D3}/${encodeURIComponent(id)}?` + new URLSearchParams({ fields: "id", ...(to !== from ? { addParents: to, removeParents: from } : {}) }), { method: "PATCH", headers: { Authorization: at, "Content-Type": "application/json" }, body: JSON.stringify(name ? { name } : {}) }); if (!r.ok) throw new E(502, "ფაილი საქაღალდეში ვერ გადავიდა."); };
// ფაილების დალაგება: ტაბი / თანამშრომელი ან სახე. არაფერი იშლება; რაც მომხმარებელმა თვითონ გადაიტანა, ადგილზე რჩება.
const tidy = async (co: string) => {
  const d = await tdb({ do: "start", co }); if (!d.enc) return { left: 0, busy: !!d.busy };
  try {
    const at = await access(d, co), base = await info(at, d.folder); if (!base) throw new E(409, "კომპანიის საქაღალდე Drive-ში წაშლილია.");
    let root = d.root || "";
    if (!root) {
      root = base.parents?.[0] || ""; const sh = d.shared && d.shared !== root ? await info(at, d.shared) : null;
      if (root && sh) { await move(at, d.folder, sh.id, root); root = sh.id; }
      await tdb({ do: "root", co, root });
    }
    if (d.rename) { if (base.name !== d.rename) await move(at, d.folder, root, root, d.rename); await tdb({ do: "root", co, name: d.rename }); }
    // ამავე Google ანგარიშის დანარჩენი კომპანიები იმავე საქაღალდეში
    if (root) for (const s of d.sibs || []) { const x = await info(at, s.folder), from = x?.parents?.[0] || ""; if (x && (from !== root || x.name !== s.name)) await move(at, s.folder, from ? root : "", from, s.name); await tdb({ do: "root", co: s.co, root, name: s.name }); }
    const ok = new Map<string, string>(), known = new Set<string>([d.folder, ...Object.values(d.dirs as Record<string, string>)]);
    const dir = async (path: string): Promise<string> => {
      if (!path) return d.folder; if (ok.has(path)) return ok.get(path)!; const i = path.lastIndexOf("/"), up = await dir(i < 0 ? "" : path.slice(0, i));
      let id = d.dirs[path] || ""; if (!id || !(await info(at, id))) { id = await folder(at, path.slice(i + 1), up); await tdb({ do: "dir", co, path, id }); known.add(id); }
      ok.set(path, id); return id;
    };
    for (const f of d.files) {
      const x = await info(at, f.drive), from = x?.parents?.[0] || "";
      if (x && known.has(from)) { const to = await dir(f.dir); if (to !== from) await move(at, f.drive, to, from, /^\d{4}-\d\d-\d\d /.test(x.name) ? undefined : f.name); }
      await tdb({ do: "moved", co, id: f.id, dir: f.dir });
    }
    return { left: d.n - d.files.length };
  } finally { await tdb({ do: "end", co }); }
};
// სრული ასლი: ჩანაწერებს ბაზა თვითონ აგროვებს. ორი ფაილი: თვის და კვირის დღის, რომ ერთმა ცუდმა დღემ ყველა ასლი ვერ გააფუჭოს.
const DAYS = ["კვირა", "ორშაბათი", "სამშაბათი", "ოთხშაბათი", "ხუთშაბათი", "პარასკევი", "შაბათი"];
// ასლები ცალკე საქაღალდეში. თუ ვერ შეიქმნა, ასლი მაინც კომპანიის საქაღალდეში ჩაიწერება.
const BKDIR = "სარეზერვო ასლები";
const find = async (at: string, q: string) => { const r = await fetch(D3 + "?" + new URLSearchParams({ q: q + " and trashed=false", fields: "files(id)", orderBy: "createdTime", pageSize: "100" }), { headers: { Authorization: at } }); if (!r.ok) throw new E(502, "Google Drive დროებით არ პასუხობს."); return ((await r.json()).files as { id: string }[]).map((x) => x.id); };
const backup = async (co: string) => {
  const d = await srv({ do: "get", co }), at = await access(d, co), body = new TextEncoder().encode(JSON.stringify(await rpc("safety_bk", { p: { co } }, "Bearer " + KEY, KEY))), t = new Date(Date.now() + 144e5), m = t.toISOString().slice(0, 7), w = t.getUTCDay();
  const to: string = await find(at, `'${d.folder}' in parents and name='${BKDIR}' and mimeType='application/vnd.google-apps.folder'`).then((l) => l[0] || folder(at, BKDIR, d.folder)).catch((e) => { console.error("bkdir", co, String(e).slice(0, 150)); return d.folder; });
  for (const [k, n] of [["w" + w, DAYS[w]], [m, m]]) {
    const old = d.bk[k]; let ok = false; if (old && await info(at, old)) ok = (await fetch(`${UP}/${old}?uploadType=media`, { method: "PATCH", headers: { Authorization: at, "Content-Type": "application/json" }, body })).ok;
    await srv({ do: "bk", co, month: k, drive: ok ? old : await create(at, { name: `ჩანაწერების ასლი ${n}.json`, parents: [to] }, "application/json", body) });
  }
  // ადრინდელი ასლები კომპანიის საქაღალდიდან იქვე გადადის; რაც მომხმარებელმა თვითონ გადაიტანა, ადგილზე რჩება
  if (to !== d.folder) try { const own = new Set(Object.values(d.bk)); for (const id of await find(at, `'${d.folder}' in parents and mimeType='application/json'`)) if (own.has(id)) await move(at, id, to, d.folder); } catch (e) { console.error("bkmove", co, String(e).slice(0, 150)); }
};
const TYPES = /^(image\/(png|jpeg|gif|webp)|application\/pdf)$/;
Deno.serve(async (req: Request) => {
  if (req.method === "OPTIONS") return new Response(null, { headers: CORS });
  try {
    if (!CID || !SEC) throw new E(503, "Google Drive ჯერ არ არის გამართული. მიმართე მთავარ ადმინს.");
    const auth = req.headers.get("authorization") || "", q = new URL(req.url).searchParams, check = (co: string, op: string, id = "") => rpc("safety_api", { a: "drive-check", p: { co, op, id } }, auth, ANON);
    if (req.method === "GET") {
      const co = q.get("co") || "", id = q.get("id") || ""; await check(co, "get", id); const d = await srv({ do: "get", co, id }); if (!d.file) throw new E(404, "ფაილი ვერ მოიძებნა.");
      const r = await fetch(`${D3}/${encodeURIComponent(d.file.drive)}?alt=media`, { headers: { Authorization: await access(d, co) } }); if (r.status === 404) throw new E(404, "ფაილი Google Drive-ში წაშლილია ან სხვა ანგარიშშია."); if (!r.ok) throw new E(502, "ფაილი Drive-დან ვერ გაიხსნა.");
      return new Response(r.body, { headers: { ...CORS, "Content-Type": TYPES.test(d.file.type) ? d.file.type : "application/octet-stream", "Content-Disposition": "attachment", "X-Content-Type-Options": "nosniff", "Cache-Control": "private, no-store" } });
    }
    const co = q.get("co") || "";
    if (q.has("up")) {
      const id = q.get("up") || ""; if (+(req.headers.get("content-length") || 0) > 26214400) throw new E(413, "ფაილი 25 MB-ზე დიდია."); const c = await check(co, "put", id), d = await srv({ do: "get", co }), body = new Uint8Array(await req.arrayBuffer()); if (body.length > 26214400) throw new E(413, "ფაილი 25 MB-ზე დიდია."); if (!body.length) throw new E(400, "ფაილი ცარიელია.");
      const at = await access(d, co);
      const t = TYPES.test(req.headers.get("x-type") || "") ? req.headers.get("x-type")! : "application/octet-stream", name = (q.get("name") || "file").slice(0, 190);
      await srv({ do: "add", co, id, uid: c.uid, name, type: t, size: body.length, drive: await create(at, { name, parents: [d.folder] }, t, body) }); return out(200, { id });
    }
    const b = await req.json();
    if (b.a === "cron") { let ok = 0, bad = 0; for (const c of await rpc("safety_bk", { p: { do: "list", k: String(b.k || "") } }, "Bearer " + KEY, KEY)) try { await backup(c); ok++; } catch (e) { bad++; console.error("backup", c, String(e).slice(0, 150)); } return out(200, { ok, bad }); }
    if (b.a === "bk") { await check(String(b.co || ""), "bk"); await backup(String(b.co)); return out(200, {}); }
    if (b.a === "tidy") { await check(String(b.co || ""), "bk"); return out(200, await tidy(String(b.co))); }
    const k = await check(String(b.co || ""), "admin");
    if (b.a === "url") return out(200, { url: "https://accounts.google.com/o/oauth2/v2/auth?" + new URLSearchParams({ client_id: CID, redirect_uri: String(b.redirect), response_type: "code", scope: "openid email " + SCOPE, access_type: "offline", prompt: "consent", state: String(b.state) }) });
    if (b.a === "finish") {
      const r = await goog({ grant_type: "authorization_code", code: String(b.code), redirect_uri: String(b.redirect) }); if (!r.ok || !r.j.refresh_token) throw new E(400, "Google-მა დაკავშირება არ დაადასტურა. სცადე თავიდან."); if (!String(r.j.scope).split(" ").includes(SCOPE)) throw new E(400, "დაკავშირებისას მონიშნე Google Drive-ის ნებართვაც.");
      const p = r.j.id_token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/"), email = JSON.parse(new TextDecoder().decode(un(p + "=".repeat((4 - p.length % 4) % 4)))).email, at = "Bearer " + r.j.access_token;
      const cur = await srv({ do: "get", co: b.co }).catch(() => null); let f = cur && cur.email === email ? cur.folder : "";
      if (!f) { const sh = (await tdb({ do: "shared", co: b.co, email })).root, up = sh && await info(at, sh); f = await folder(at, k.n || "კომპანია", up ? up.id : await folder(at, "safety")); }
      await srv({ do: "save", co: b.co, uid: k.uid, email, enc: await enc(r.j.refresh_token, b.co), folder: f }); return out(200, { email });
    }
    if (b.a === "off") { const d = await srv({ do: "get", co: b.co }).catch(() => null); if (d) await fetch("https://oauth2.googleapis.com/revoke", { method: "POST", body: new URLSearchParams({ token: await dec(d.enc, b.co) }) }).catch(() => {}); await rpc("safety_api", { a: "drive-off", p: { co: b.co } }, auth, ANON); return out(200, {}); }
    throw new E(400, "უცნობი მოთხოვნა.");
  } catch (e) { if (!(e instanceof E)) console.error(e); return e instanceof E ? out(e.s, { message: e.message }) : out(500, { message: "სერვერის შეცდომა. სცადე თავიდან." }); }
});
