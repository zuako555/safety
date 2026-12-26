// თვის რეპორტის ტექსტის თარგმნა Google Cloud Translation-ით. გასაღები მხოლოდ სერვერზეა, უფლებასა და ლიმიტს ბაზა ამოწმებს.
const URL_ = Deno.env.get("SUPABASE_URL")!, KEY = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, ANON = Deno.env.get("SUPABASE_ANON_KEY")!;
const CORS = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "content-type,apikey,authorization", "Access-Control-Allow-Methods": "POST" };
const out = (s: number, b: unknown) => new Response(JSON.stringify(b), { status: s, headers: { ...CORS, "Content-Type": "application/json", "Cache-Control": "no-store" } });
class E extends Error { s: number; constructor(s: number, m: string) { super(m); this.s = s; } }
const rpc = async (fn: string, body: unknown, auth: string, key: string) => {
  const r = await fetch(`${URL_}/rest/v1/rpc/${fn}`, { method: "POST", headers: { apikey: key, Authorization: auth, "Content-Type": "application/json" }, body: JSON.stringify(body) });
  const j = await r.json().catch(() => ({})); if (!r.ok) throw new E(r.status < 500 ? r.status : 500, j.message || "სერვერის შეცდომა."); return j;
};
Deno.serve(async (req: Request) => {
  if (req.method === "OPTIONS") return new Response(null, { headers: CORS });
  try {
    const b = await req.json().catch(() => ({})), co = String(b.co || ""), G = Deno.env.get("GOOGLE_TRANSLATE_KEY") || "";
    await rpc("safety_api", { a: "drive-check", p: { co, op: "bk" } }, req.headers.get("authorization") || "", ANON);
    const tr = (n: number) => rpc("safety_tr", { p: { co, n } }, "Bearer " + KEY, KEY);
    if (b.a === "on") return out(200, { on: !!G && (await tr(0)).on === true });
    const q = b.q, to = b.to;
    if (!["en", "ru"].includes(to) || !Array.isArray(q) || !q.length || q.length > 20 || q.some((x: unknown) => typeof x !== "string" || !x.trim())) throw new E(400, "არასწორი მონაცემი.");
    const n = q.reduce((a: number, x: string) => a + [...x].length, 0); if (n > 20000) throw new E(413, "ტექსტი ძალიან გრძელია.");
    if (!G) throw new E(503, "თარგმნა ჯერ არ არის გამართული.");
    if ((await tr(n)).on !== true) throw new E(403, "თარგმნა ამ კომპანიაში ჩართული არ არის.");
    const r = await fetch("https://translation.googleapis.com/language/translate/v2", { method: "POST", headers: { "Content-Type": "application/json", "X-goog-api-key": G }, body: JSON.stringify({ q, source: "ka", target: to, format: "text" }) });
    const j = await r.json().catch(() => ({})), t = j.data?.translations?.map((x: { translatedText: string }) => x.translatedText);
    if (!r.ok || t?.length !== q.length) { console.error("translate", r.status, j.error?.status || "", String(j.error?.message || "").slice(0, 200)); throw new E(502, "Google-მა ვერ თარგმნა. სცადე ცოტა ხანში."); }
    return out(200, { t });
  } catch (e) { if (!(e instanceof E)) console.error(e); return e instanceof E ? out(e.s, { message: e.message }) : out(500, { message: "სერვერის შეცდომა. სცადე თავიდან." }); }
});
