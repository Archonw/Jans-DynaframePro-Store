// Jans DynaFrame Store: Download-Zähler mit Land.
// Aufruf:  /p/<pack-id>-<version>/<Datei>.zip  (öffentlicher Store)
//          /t/<pack-id>-<version>/<Datei>.zip  (Test-Store)
// Zählt Paket, Version, Land, Tag und Art (frame / own / bot) und reicht die Datei vom GitHub-Release direkt durch
// (kein Redirect). Gespeichert wird KEINE IP-Adresse.
// - own:   Aufrufe von Jans eigenen Adressen (Secret OWN_IPS, Komma-Liste, IPv4/IPv6 auch als CIDR, z. B. "1.2.3.4,2001:db8:1200::/56")
// - bot:   Rechenzentren / Skripte (ASN-Name oder User-Agent), z. B. Crawler, die Links aus catalog.json abrufen
// - frame: alles andere, also echte Rahmen
// Verschiedene Rahmen pro Tag: Hash aus IP + User-Agent + Tages-Salz. Das Salz liegt nur für heute in D1 und wird
// danach gelöscht, alte Hashes lassen sich also keiner IP mehr zuordnen.
// /whoami zeigt die eigene IP (zum Einrichten von OWN_IPS), wird nicht gespeichert.
// Statistik: /stats (HTML), /stats.json (Daten). Optional mit Secret STATS_KEY: /stats?key=...

const REPOS = { p: "Archonw/Jans-DynaframePro-Store", t: "Archonw/Dynaframe-Testing" };
const SAFE = /^[A-Za-z0-9._-]{1,120}$/;
const TAG = /^([a-z0-9][a-z0-9-]*?)-(\d[0-9A-Za-z.]*)$/;

// downloads = alte Tabelle (bis zur Einführung der Art). Ihre Zeilen werden einmalig mit kind "old" nach dl kopiert.
const SCHEMA = [
  `CREATE TABLE IF NOT EXISTS downloads (
  day TEXT NOT NULL, store TEXT NOT NULL, pack TEXT NOT NULL, version TEXT NOT NULL,
  country TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (day, store, pack, version, country))`,
  `CREATE TABLE IF NOT EXISTS dl (
  day TEXT NOT NULL, store TEXT NOT NULL, pack TEXT NOT NULL, version TEXT NOT NULL,
  country TEXT NOT NULL, kind TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (day, store, pack, version, country, kind))`,
  `CREATE TABLE IF NOT EXISTS frames (
  day TEXT NOT NULL, store TEXT NOT NULL, country TEXT NOT NULL, kind TEXT NOT NULL, h TEXT NOT NULL,
  PRIMARY KEY (day, store, h))`,
  `CREATE TABLE IF NOT EXISTS salt (day TEXT PRIMARY KEY, salt TEXT NOT NULL)`,
  `CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT)`,
];

let schemaReady = false;
async function ensureSchema(db) {
  if (schemaReady) return;
  for (const sql of SCHEMA) await db.prepare(sql).run();
  const done = await db.prepare(`SELECT v FROM meta WHERE k='migrated_old'`).first();
  if (!done) {
    await db.batch([
      db.prepare(`INSERT OR IGNORE INTO dl (day, store, pack, version, country, kind, n)
        SELECT day, store, pack, version, country, 'old', n FROM downloads`),
      db.prepare(`INSERT OR REPLACE INTO meta (k, v) VALUES ('migrated_old', ?1)`).bind(new Date().toISOString()),
    ]);
  }
  schemaReady = true;
}

// ---- Art des Aufrufs ----
function ipToBig(ip) {
  if (ip.includes(":")) {
    let [a, b = ""] = ip.split("::");
    const head = a ? a.split(":") : [], tail = b ? b.split(":") : [];
    if (!ip.includes("::") && head.length !== 8) return null;
    const parts = [...head, ...Array(8 - head.length - tail.length).fill("0"), ...tail];
    if (parts.length !== 8) return null;
    let v = 0n;
    for (const p of parts) { if (!/^[0-9a-f]{1,4}$/i.test(p)) return null; v = (v << 16n) + BigInt(parseInt(p, 16)); }
    return { v, bits: 128 };
  }
  const o = ip.split(".");
  if (o.length !== 4 || o.some((x) => !/^\d{1,3}$/.test(x) || +x > 255)) return null;
  return { v: o.reduce((a, x) => (a << 8n) + BigInt(+x), 0n), bits: 32 };
}

function inList(ip, list) {
  const a = ip && ipToBig(ip.trim());
  if (!a || !list) return false;
  for (const raw of list.split(",")) {
    const [net, len] = raw.trim().split("/");
    const b = net && ipToBig(net);
    if (!b || b.bits !== a.bits) continue;
    const l = len === undefined ? a.bits : Math.min(Math.max(parseInt(len, 10) || 0, 0), a.bits);
    const shift = BigInt(a.bits - l);
    if ((a.v >> shift) === (b.v >> shift)) return true;
  }
  return false;
}

const DC = /amazon|aws|google(?! fiber)|microsoft|azure|digitalocean|hetzner|ovh|linode|akamai|oracle|alibaba|tencent|contabo|leaseweb|choopa|vultr|scaleway|github|fastly|hostinger|ionos|m247|datacamp|cdn77|zscaler|censys|shodan|internet-measurement/i;
const BOT_UA = /bot|crawl|spider|scan|curl|wget|python|go-http|java\/|okhttp|headless|libwww|httpclient\/4|node-fetch|axios|monitor|uptime|check/i;

function kindOf(request, env) {
  const ip = request.headers.get("cf-connecting-ip") || "";
  if (inList(ip, env.OWN_IPS)) return "own";
  const org = (request.cf && request.cf.asOrganization) || "";
  const ua = request.headers.get("user-agent") || "";
  if (DC.test(org) || BOT_UA.test(ua)) return "bot";
  return "frame";
}

async function todaysSalt(db, day) {
  const row = await db.prepare(`SELECT salt FROM salt WHERE day=?1`).bind(day).first();
  if (row) return row.salt;
  const salt = [...crypto.getRandomValues(new Uint8Array(16))].map((b) => b.toString(16).padStart(2, "0")).join("");
  await db.batch([
    db.prepare(`INSERT OR IGNORE INTO salt (day, salt) VALUES (?1, ?2)`).bind(day, salt),
    db.prepare(`DELETE FROM salt WHERE day < ?1`).bind(day),   // altes Salz weg: alte Hashes sind anonym
  ]);
  const again = await db.prepare(`SELECT salt FROM salt WHERE day=?1`).bind(day).first();
  return again.salt;
}

async function frameHash(salt, request) {
  const ip = request.headers.get("cf-connecting-ip") || "";
  const ua = request.headers.get("user-agent") || "";
  const d = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(`${salt}|${ip}|${ua}`));
  return [...new Uint8Array(d)].slice(0, 12).map((b) => b.toString(16).padStart(2, "0")).join("");
}

async function count(env, request, store, pack, version, country) {
  await ensureSchema(env.DB);
  const day = new Date().toISOString().slice(0, 10);
  const kind = kindOf(request, env);
  const h = await frameHash(await todaysSalt(env.DB, day), request);
  await env.DB.batch([
    env.DB.prepare(
      `INSERT INTO dl (day, store, pack, version, country, kind, n) VALUES (?1, ?2, ?3, ?4, ?5, ?6, 1)
       ON CONFLICT(day, store, pack, version, country, kind) DO UPDATE SET n = n + 1`
    ).bind(day, store, pack, version, country, kind),
    env.DB.prepare(`INSERT OR IGNORE INTO frames (day, store, country, kind, h) VALUES (?1, ?2, ?3, ?4, ?5)`)
      .bind(day, store, country, kind, h),
  ]);
}

function allowed(url, env) {
  if (!env.STATS_KEY) return true;
  return url.searchParams.get("key") === env.STATS_KEY;
}

async function stats(env, url) {
  await ensureSchema(env.DB);
  const store = url.searchParams.get("store") === "t" ? "t" : "p";
  const days = Math.min(Math.max(parseInt(url.searchParams.get("days") || "3650", 10) || 3650, 1), 3650);
  const since = new Date(Date.now() - days * 86400000).toISOString().slice(0, 10);
  // Standard: ohne eigene Aufrufe und ohne Bots (mit ?all=1 alles). "old" = vor der Unterscheidung, bleibt drin.
  const all = url.searchParams.get("all") === "1";
  const K = all ? "" : `AND kind NOT IN ('own','bot')`;
  const q = (sql) => env.DB.prepare(sql).bind(store, since).all().then((r) => r.results);
  const [countries, packs, packCountries, perDay, kinds, frames, framesPerDay] = await Promise.all([
    q(`SELECT country, SUM(n) AS n FROM dl WHERE store=?1 AND day>=?2 ${K} GROUP BY country ORDER BY n DESC`),
    q(`SELECT pack, SUM(n) AS n FROM dl WHERE store=?1 AND day>=?2 ${K} GROUP BY pack ORDER BY n DESC`),
    q(`SELECT pack, country, SUM(n) AS n FROM dl WHERE store=?1 AND day>=?2 ${K} GROUP BY pack, country ORDER BY pack, n DESC`),
    q(`SELECT day, SUM(n) AS n FROM dl WHERE store=?1 AND day>=?2 ${K} GROUP BY day ORDER BY day DESC LIMIT 60`),
    q(`SELECT kind, SUM(n) AS n FROM dl WHERE store=?1 AND day>=?2 GROUP BY kind ORDER BY n DESC`),
    q(`SELECT country, COUNT(*) AS n FROM frames WHERE store=?1 AND day>=?2 ${K} GROUP BY country ORDER BY n DESC`),
    q(`SELECT day, COUNT(*) AS n FROM frames WHERE store=?1 AND day>=?2 ${K} GROUP BY day ORDER BY day DESC LIMIT 60`),
  ]);
  const total = countries.reduce((s, r) => s + r.n, 0);
  const byKind = Object.fromEntries(kinds.map((r) => [r.kind, r.n]));
  const framesSince = await env.DB.prepare(`SELECT MIN(day) AS d FROM frames WHERE store=?1`).bind(store).first();
  return { store, since, all, total, countries, packs, packCountries, perDay,
    kinds: byKind, own: byKind.own || 0, bots: byKind.bot || 0,
    frames, framesPerDay, framesSince: (framesSince && framesSince.d) || null };
}

const LANG = { DE: "de", AT: "de", CH: "de", LI: "de", LU: "de", GB: "en", US: "en", IE: "en", CA: "en", AU: "en", NZ: "en",
  ES: "es", MX: "es", AR: "es", CO: "es", CL: "es", PE: "es" };
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

function flagName(cc) {
  if (!/^[A-Z]{2}$/.test(cc)) return esc(cc);
  let name = cc;
  try { name = new Intl.DisplayNames(["en"], { type: "region" }).of(cc) || cc; } catch {}
  const flag = String.fromCodePoint(...[...cc].map((c) => 0x1f1a5 + c.charCodeAt(0)));
  return `${flag} ${esc(name)}`;
}

function html(s, key) {
  const k = key ? `&key=${encodeURIComponent(key)}` : "";
  const pct = (n) => (s.total ? ((100 * n) / s.total).toFixed(1) : "0.0") + " %";
  const covered = s.countries.filter((r) => LANG[r.country]).reduce((a, r) => a + r.n, 0);
  const rows = (arr, f) => arr.map(f).join("");
  const byPack = {};
  for (const r of s.packCountries) (byPack[r.pack] ||= []).push(r);
  return `<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Store downloads by country</title>
<style>body{font:15px system-ui,sans-serif;max-width:900px;margin:24px auto;padding:0 16px;background:#0f1115;color:#e7e9ee}
a{color:#7cc4ff}table{border-collapse:collapse;width:100%;margin:8px 0 24px}td,th{padding:5px 8px;border-bottom:1px solid #2a2f3a;text-align:left}
td.n{text-align:right;font-variant-numeric:tabular-nums}.card{background:#171a21;border-radius:12px;padding:14px 18px;margin:14px 0}
.big{font-size:28px;font-weight:600}.muted{color:#9aa3b2}details summary{cursor:pointer;padding:4px 0}</style>
<h1>Store downloads by country</h1>
<p><a href="?store=p${k}">Public store</a> · <a href="?store=t${k}">Test store</a> ·
<a href="?store=${s.store}&days=30${k}">last 30 days</a> · <a href="?store=${s.store}${k}">all</a> · <a href="/stats.json?store=${s.store}${k}">JSON</a> ·
${s.all ? `<a href="?store=${s.store}${k}">without own + bots</a>` : `<a href="?store=${s.store}&all=1${k}">include own + bots</a>`}</p>
<div class="card"><div class="big">${s.total}</div><div class="muted">downloads since ${esc(s.since)} (${s.store === "t" ? "test" : "public"} store${s.all ? ", including own and bots" : ""})</div>
<div>${pct(covered)} come from countries covered by DE/EN/ES.</div>
<div class="muted">Left out: ${s.own} own downloads, ${s.bots} from bots/data centres.${(s.kinds.old || 0) ? ` ${s.kinds.old} older downloads (before ${esc(s.framesSince || "now")}) can't be split and are included.` : ""}</div></div>
<h2>Different frames per day and country</h2>
<p class="muted">A frame that downloads 20 packs on one day counts once here. Counted since ${esc(s.framesSince || "now")}. A frame seen on two days counts twice.</p>
<table><tr><th>Country</th><th>Frame-days</th></tr>
${rows(s.frames, (r) => `<tr><td>${flagName(r.country)}</td><td class="n">${r.n}</td></tr>`)}</table>
<h2>Countries</h2><table><tr><th>Country</th><th>Downloads</th><th>Share</th><th>Language today</th></tr>
${rows(s.countries, (r) => `<tr><td>${flagName(r.country)}</td><td class="n">${r.n}</td><td class="n">${pct(r.n)}</td><td>${LANG[r.country] || "<b>missing</b>"}</td></tr>`)}</table>
<h2>Packs</h2>${rows(s.packs, (p) => `<details><summary>${esc(p.pack)}: ${p.n}</summary><table>${rows(byPack[p.pack] || [], (r) => `<tr><td>${flagName(r.country)}</td><td class="n">${r.n}</td></tr>`)}</table></details>`)}
<h2>Per day</h2><table><tr><th>Day</th><th>Downloads</th><th>Frames</th></tr>${rows(s.perDay, (r) => `<tr><td>${esc(r.day)}</td><td class="n">${r.n}</td><td class="n">${(s.framesPerDay.find((f) => f.day === r.day) || {}).n ?? "–"}</td></tr>`)}</table>
<p class="muted">Stored: pack, version, country, day, kind (frame/own/bot) and a per-day hash to tell frames apart. The hash key is deleted after each day. No IP addresses.</p></html>`;
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const parts = url.pathname.split("/").filter(Boolean);

    if (parts[0] === "whoami") {
      const ip = request.headers.get("cf-connecting-ip") || "";
      return new Response(`${ip}\nown: ${inList(ip, env.OWN_IPS) ? "yes" : "no"}\n`, {
        headers: { "content-type": "text/plain", "cache-control": "no-store" } });
    }

    if (parts[0] === "stats" || parts[0] === "stats.json") {
      if (!allowed(url, env)) return new Response("Forbidden", { status: 403 });
      const s = await stats(env, url);
      if (parts[0] === "stats.json") return Response.json(s, { headers: { "cache-control": "no-store", "access-control-allow-origin": "*" } });
      return new Response(html(s, url.searchParams.get("key")), {
        headers: { "content-type": "text/html; charset=utf-8", "cache-control": "no-store" } });
    }

    if (parts.length === 3 && REPOS[parts[0]] && SAFE.test(parts[1]) && SAFE.test(parts[2]) && parts[2].toLowerCase().endsWith(".zip")) {
      const target = `https://github.com/${REPOS[parts[0]]}/releases/download/${parts[1]}/${parts[2]}`;
      const m = TAG.exec(parts[1]);
      if (request.method === "OPTIONS") {
        return new Response(null, { status: 204, headers: {
          "access-control-allow-origin": "*", "access-control-allow-methods": "GET, HEAD, OPTIONS",
          "access-control-allow-headers": "*", "access-control-max-age": "86400" } });
      }
      if (request.method !== "GET" && request.method !== "HEAD") {
        return new Response("Method not allowed", { status: 405, headers: { allow: "GET, HEAD, OPTIONS" } });
      }
      // Kein Redirect mehr: manche DynaFrame-Builds folgen 302 nicht. Datei wird durchgereicht.
      const range = request.headers.get("range");
      const up = await fetch(target, { method: request.method, redirect: "follow",
        headers: range ? { range } : {} });
      const headers = new Headers({
        "content-type": up.headers.get("content-type") || "application/zip",
        "cache-control": "no-store",
        "access-control-allow-origin": "*",
        "access-control-expose-headers": "*",
        "content-disposition": `attachment; filename="${parts[2]}"`,
      });
      for (const h of ["content-length", "content-range", "accept-ranges", "etag", "last-modified"]) {
        const v = up.headers.get(h);
        if (v) headers.set(h, v);
      }
      if (!up.ok) {
        return new Response(request.method === "HEAD" ? null : `Upstream ${up.status}\n`, {
          status: up.status, headers: { "content-type": "text/plain", "cache-control": "no-store", "access-control-allow-origin": "*" } });
      }
      // Gezählt wird nur ein erfolgreicher GET; Range-Fortsetzungen (nicht ab Byte 0) nicht doppelt.
      const firstPart = !range || /^bytes=0-/.test(range.trim());
      if (request.method === "GET" && m && firstPart) {
        const country = (request.cf && request.cf.country) || "XX";
        // Zählen darf den Download nie aufhalten oder kaputt machen.
        ctx.waitUntil(count(env, request, parts[0], m[1], m[2], country).catch((e) => console.log("count failed", e)));
      }
      return new Response(request.method === "HEAD" ? null : up.body, { status: up.status, headers });
    }

    if (parts.length === 0) return new Response("Jans DynaFrame Store download counter. Stats: /stats\n");
    return new Response("Not found", { status: 404 });
  },
};
