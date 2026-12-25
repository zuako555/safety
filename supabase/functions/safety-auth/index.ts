// ანგარიშის შექმნა, პაროლის აღდგენა ერთჯერადი ბმულით და Google-ით შესვლა. მონაცემები აქ არ გადის.
// app_metadata: open = მეილის პატრონობა დაუდასტურებელია, nopw = პაროლი არ აქვს (შედის Google-ით)
const URL_ = Deno.env.get("SUPABASE_URL")!, KEY = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
const CID = "811306391053-746do7rm2l31onkssm30j0l53b0mpc0j.apps.googleusercontent.com", SEC = Deno.env.get("GOOGLE_CLIENT_SECRET") || "";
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
    if (b.a === "google-url") {
      if (!SEC) return out(503, { message: "Google-ით შესვლა ჯერ არ არის გამართული." });
      return out(200, { url: "https://accounts.google.com/o/oauth2/v2/auth?" + new URLSearchParams({ client_id: CID, redirect_uri: String(b.redirect), response_type: "code", scope: "openid email profile", prompt: "select_account", state: String(b.state), code_challenge: String(b.challenge), code_challenge_method: "S256", ...(b.hint ? { login_hint: String(b.hint) } : {}) }) });
    }
    if (b.a === "google") {
      const g = await fetch("https://oauth2.googleapis.com/token", { method: "POST", body: new URLSearchParams({ client_id: CID, client_secret: SEC, grant_type: "authorization_code", code: String(b.code), code_verifier: String(b.verifier), redirect_uri: String(b.redirect) }) }), gj = await g.json().catch(() => ({}));
      if (!g.ok || !gj.id_token) return out(400, { message: "Google-მა შესვლა არ დაადასტურა. სცადე თავიდან." });
      // id_token პირდაპირ Google-იდან მოდის (TLS), ამიტომ მოწმდება მხოლოდ ვისთვის და ვის მიერაა გაცემული
      const p = gj.id_token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/"), c = JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(p + "=".repeat((4 - p.length % 4) % 4)), (x) => x.charCodeAt(0))));
      if (c.aud !== CID || !["https://accounts.google.com", "accounts.google.com"].includes(c.iss) || c.email_verified !== true || !c.email) return out(403, { message: "Google-ის ანგარიშის მეილი დადასტურებული არ არის." });
      const email = String(c.email).toLowerCase(), rp = () => btoa(String.fromCharCode(...crypto.getRandomValues(new Uint8Array(36))));
      if (!(await db({ do: "signup", email })).exists) { const r = await call("/auth/v1/admin/users", "POST", { email, password: rp(), email_confirm: true, app_metadata: { nopw: true } }); if (r.s >= 300 && r.s !== 422) return out(400, { message: "ანგარიში ვერ შეიქმნა. სცადე თავიდან." }); }
      const link = () => call("/auth/v1/admin/generate_link", "POST", { type: "magiclink", email });
      let l = await link(); if (l.s >= 300) throw l;
      // ვიღაცამ ეს მეილი დაუდასტურებლად დაარეგისტრირა: მისი პაროლი და სესიები უქმდება
      const reset = l.j.app_metadata?.open === true; if (reset) { const r = await call("/auth/v1/admin/users/" + l.j.id, "PUT", { password: rp(), app_metadata: { open: false, nopw: true } }); if (r.s >= 300) throw r; l = await link(); if (l.s >= 300) throw l; }
      const v = await call("/auth/v1/verify", "POST", { type: "magiclink", token_hash: l.j.hashed_token }); if (v.s >= 300 || !v.j.access_token) { console.error("verify", v.s, v.j?.error_code); throw { s: 500 }; }
      if (reset) { const o = await fetch(URL_ + "/auth/v1/logout?scope=others", { method: "POST", headers: { apikey: KEY, Authorization: "Bearer " + v.j.access_token } }); if (!o.ok) { console.error("logout", o.status); throw { s: 500 }; } }
      return out(200, { session: { access_token: v.j.access_token, refresh_token: v.j.refresh_token, expires_in: v.j.expires_in }, name: String(c.name || "").slice(0, 190), reset });
    }
    if (pass.length < 10 || new TextEncoder().encode(pass).length > 72) return out(400, { message: "პაროლი 10-დან 72 სიმბოლომდე უნდა იყოს." });
    if (b.a === "setpw") {
      const u = await fetch(URL_ + "/auth/v1/user", { headers: { apikey: KEY, Authorization: req.headers.get("authorization") || "" } }), uj = await u.json().catch(() => ({}));
      if (!u.ok || !uj.id) return out(401, { message: "შედი სისტემაში." }); if (uj.app_metadata?.nopw !== true) return out(403, { message: "პაროლი უკვე გაქვს. შეცვალე ძველი პაროლით." });
      const r = await call("/auth/v1/admin/users/" + uj.id, "PUT", { password: pass, app_metadata: { nopw: false } }); return r.s < 300 ? out(200, {}) : out(400, { message: "პაროლი ვერ დაყენდა. აირჩიე უფრო რთული." });
    }
    if (b.a === "reset") {
      const i = await db({ do: "check", t }); if (i.type !== "reset" || !i.uid) return out(410, { message: "ბმული არასწორია." });
      await db({ do: "use", t }); const r = await call("/auth/v1/admin/users/" + i.uid, "PUT", { password: pass, app_metadata: { nopw: false } }); return r.s < 300 ? out(200, { email: i.email }) : out(400, { message: "პაროლი ვერ შეიცვალა. აირჩიე უფრო რთული და მოითხოვე ახალი ბმული." });
    }
    let email = String(b.email || "").trim().toLowerCase(), open = true;
    if (b.a === "accept") { const i = await db({ do: "check", t }); if (i.type === "reset") return out(400, { message: "ბმული არასწორია." }); if (i.type === "setup") open = false; if (i.email) email = i.email; }
    else if (b.a !== "signup") return out(400, { message: "უცნობი მოთხოვნა." });
    const e = await db({ do: "signup", email }); if (e.exists) return out(409, { message: "ამ მეილით ანგარიში უკვე არსებობს. შედი არსებული პაროლით." });
    const r = await call("/auth/v1/admin/users", "POST", { email, password: pass, email_confirm: true, app_metadata: { open } });
    return r.s < 300 ? out(200, { email }) : out(400, { message: "ანგარიში ვერ შეიქმნა. სცადე უფრო რთული პაროლი." });
  } catch (e) { const x = e as { s?: number; j?: { message?: string } }; return out(x.s && x.s < 500 ? x.s : 500, { message: (x.s && x.s < 500 && x.j?.message) || "სერვერის შეცდომა. სცადე თავიდან." }); }
});
