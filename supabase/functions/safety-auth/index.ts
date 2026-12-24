// ანგარიშის შექმნა და პაროლის აღდგენა ერთჯერადი ბმულით. შესვლა და მონაცემები აქ არ გადის.
const URL_ = Deno.env.get("SUPABASE_URL")!, KEY = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
const CORS = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "content-type,apikey,authorization", "Access-Control-Allow-Methods": "POST" };
const out = (s: number, b: unknown) => new Response(JSON.stringify(b), { status: s, headers: { ...CORS, "Content-Type": "application/json", "Cache-Control": "no-store" } });
const call = async (path: string, method: string, body: unknown) => {
  const r = await fetch(URL_ + path, { method, headers: { apikey: KEY, Authorization: "Bearer " + KEY, "Content-Type": "application/json" }, body: JSON.stringify(body) });
  return { s: r.status, j: await r.json().catch(() => ({})) };
};
Deno.serve(async (req: Request) => {
  if (req.method === "OPTIONS") return new Response(null, { headers: CORS });
  if (req.method !== "POST") return out(405, { message: "უარყოფილია." });
  try {
    const b = await req.json(), ip = (req.headers.get("x-forwarded-for") || "").split(",")[0].trim();
    const db = async (x: Record<string, unknown>) => { const r = await call("/rest/v1/rpc/safety_token", "POST", { p: { ...x, ip } }); if (r.s >= 300) throw r; return r.j; };
    const t = typeof b.t === "string" ? b.t : "", pass = typeof b.pass === "string" ? b.pass : "";
    if (b.a === "check") { const i = await db({ do: "check", t }); return out(200, { type: i.type, email: i.email, exists: i.exists, n: i.n }); }
    if (pass.length < 10 || new TextEncoder().encode(pass).length > 72) return out(400, { message: "პაროლი 10-დან 72 სიმბოლომდე უნდა იყოს." });
    if (b.a === "reset") {
      const i = await db({ do: "check", t }); if (i.type !== "reset" || !i.uid) return out(410, { message: "ბმული არასწორია." });
      await db({ do: "use", t }); const r = await call("/auth/v1/admin/users/" + i.uid, "PUT", { password: pass }); return r.s < 300 ? out(200, { email: i.email }) : out(400, { message: "პაროლი ვერ შეიცვალა. აირჩიე უფრო რთული და მოითხოვე ახალი ბმული." });
    }
    let email = String(b.email || "").trim().toLowerCase();
    if (b.a === "accept") { const i = await db({ do: "check", t }); if (i.type === "reset") return out(400, { message: "ბმული არასწორია." }); if (i.email) email = i.email; }
    else if (b.a !== "signup") return out(400, { message: "უცნობი მოთხოვნა." });
    const e = await db({ do: "signup", email }); if (e.exists) return out(409, { message: "ამ მეილით ანგარიში უკვე არსებობს. შედი არსებული პაროლით." });
    const r = await call("/auth/v1/admin/users", "POST", { email, password: pass, email_confirm: true });
    return r.s < 300 ? out(200, { email }) : out(400, { message: "ანგარიში ვერ შეიქმნა. სცადე უფრო რთული პაროლი." });
  } catch (e) { const x = e as { s?: number; j?: { message?: string } }; return out(x.s && x.s < 500 ? x.s : 500, { message: (x.s && x.s < 500 && x.j?.message) || "სერვერის შეცდომა. სცადე თავიდან." }); }
});
