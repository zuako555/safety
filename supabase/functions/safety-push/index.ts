// ნებართვების შეტყობინებების გაგზავნა (Web Push, RFC 8291/8292). იძახებს მხოლოდ ბაზა საიდუმლო კოდით; გასაღები ბაზაშია და გარეთ არ გადის.
const URL_ = Deno.env.get("SUPABASE_URL")!, KEY = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
const te = new TextEncoder(), S = crypto.subtle, EC = { name: "ECDH", namedCurve: "P-256" }, DS = { name: "ECDSA", namedCurve: "P-256" };
const b64 = (b: ArrayBuffer | Uint8Array) => btoa(String.fromCharCode(...new Uint8Array(b as ArrayBuffer))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
const un = (s: string) => Uint8Array.from(atob(s.replace(/-/g, "+").replace(/_/g, "/")), (c) => c.charCodeAt(0));
const cat = (...a: Uint8Array[]) => { const r = new Uint8Array(a.reduce((n, x) => n + x.length, 0)); let i = 0; for (const x of a) { r.set(x, i); i += x.length; } return r; };
const hkdf = async (salt: Uint8Array, ikm: Uint8Array, info: Uint8Array, n: number) => new Uint8Array(await S.deriveBits({ name: "HKDF", hash: "SHA-256", salt, info }, await S.importKey("raw", ikm, "HKDF", false, ["deriveBits"]), n * 8));
const rpc = async (p: unknown) => { const r = await fetch(`${URL_}/rest/v1/rpc/safety_ptw_push`, { method: "POST", headers: { apikey: KEY, Authorization: "Bearer " + KEY, "Content-Type": "application/json" }, body: JSON.stringify({ p }) }); if (!r.ok) throw Object.assign(new Error("rpc " + r.status), { s: r.status }); return await r.json(); };
const seal = async (k: string, a: string, text: string) => {
  const ua = un(k), me = await S.generateKey(EC, true, ["deriveBits"]) as CryptoKeyPair, pub = new Uint8Array(await S.exportKey("raw", me.publicKey)), salt = crypto.getRandomValues(new Uint8Array(16));
  const sh = new Uint8Array(await S.deriveBits({ name: "ECDH", public: await S.importKey("raw", ua, EC, false, []) }, me.privateKey, 256));
  const ikm = await hkdf(un(a), sh, cat(te.encode("WebPush: info\0"), ua, pub), 32), cek = await hkdf(salt, ikm, te.encode("Content-Encoding: aes128gcm\0"), 16), iv = await hkdf(salt, ikm, te.encode("Content-Encoding: nonce\0"), 12);
  const c = new Uint8Array(await S.encrypt({ name: "AES-GCM", iv }, await S.importKey("raw", cek, "AES-GCM", false, ["encrypt"]), cat(te.encode(text), new Uint8Array([2]))));
  return cat(salt, new Uint8Array([0, 0, 16, 0, 65]), pub, c);
};
Deno.serve(async (req: Request) => {
  const out = (s: number, b: unknown) => new Response(JSON.stringify(b), { status: s, headers: { "Content-Type": "application/json" } });
  try {
    const { k } = await req.json().catch(() => ({})); if (typeof k !== "string" || k.length < 32) return out(403, {});
    let q = await rpc({ a: "take", k });
    if (q.init) { const g = await S.generateKey(DS, true, ["sign"]) as CryptoKeyPair; await rpc({ a: "keys", k, pub: b64(await S.exportKey("raw", g.publicKey)), jwk: await S.exportKey("jwk", g.privateKey) }); q = await rpc({ a: "take", k }); }
    if (!q.m.length) return out(200, { n: 0 });
    const { d, x, y } = q.jwk, key = await S.importKey("jwk", { kty: "EC", crv: "P-256", d, x, y }, DS, false, ["sign"]), jw = new Map<string, string>(), gone: string[] = []; let ok = 0, bad = 0;
    const auth = async (aud: string) => { let t = jw.get(aud); if (!t) { const h = b64(te.encode('{"typ":"JWT","alg":"ES256"}')) + "." + b64(te.encode(JSON.stringify({ aud, exp: Math.floor(Date.now() / 1000) + 36000, sub: "https://zuako555.github.io/safety/" }))); t = h + "." + b64(await S.sign({ name: "ECDSA", hash: "SHA-256" }, key, te.encode(h))); jw.set(aud, t); } return `vapid t=${t}, k=${q.pub}`; };
    const one = async (m: { id: string; e: string; k: string; a: string; j: unknown }) => {
      try {
        const body = await seal(m.k, m.a, JSON.stringify(m.j)), hd = { Authorization: await auth(new URL(m.e).origin), "Content-Encoding": "aes128gcm", "Content-Type": "application/octet-stream", TTL: "43200", Urgency: "high" };
        for (let i = 0; i < 2; i++) { const r = await fetch(m.e, { method: "POST", headers: hd, body, redirect: "manual", signal: AbortSignal.timeout(8000) }); await r.body?.cancel(); if (r.ok) { ok++; return; } if (r.status === 404 || r.status === 410) { gone.push(m.id); return; } if (r.status < 500 && r.status !== 429 || i) { bad++; console.error("push", new URL(m.e).host, r.status); return; } await new Promise((z) => setTimeout(z, 1500)); }
      } catch (e) { bad++; console.error("push", String(e).slice(0, 150)); }
    };
    for (let i = 0; i < q.m.length; i += 20) await Promise.all(q.m.slice(i, i + 20).map(one));
    if (gone.length) await rpc({ a: "gone", k, ids: gone });
    return out(200, { ok, bad, gone: gone.length });
  } catch (e) { const s = (e as { s?: number }).s; if (s !== 403) console.error(String(e).slice(0, 200)); return out(s === 403 ? 403 : 500, {}); }
});
