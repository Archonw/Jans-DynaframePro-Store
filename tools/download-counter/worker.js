// Jans DynaFrame Store: Download-Zähler mit Land.
// Aufruf:  /p/<pack-id>-<version>/<Datei>.zip  (öffentlicher Store)
//          /t/<pack-id>-<version>/<Datei>.zip  (Test-Store)
// Zählt Paket, Version, Land und Tag und reicht die Datei vom GitHub-Release direkt durch (kein Redirect).
// Gespeichert wird KEINE IP-Adresse.
// Statistik: /stats (HTML), /stats.json (Daten). Optional mit Secret STATS_KEY: /stats?key=...

const REPOS = { p: "Archonw/Jans-DynaframePro-Store", t: "Archonw/Dynaframe-Testing" };
const SAFE = /^[A-Za-z0-9._-]{1,120}$/;
const TAG = /^([a-z0-9][a-z0-9-]*?)-(\d[0-9A-Za-z.]*)$/;

const SCHEMA = `CREATE TABLE IF NOT EXISTS downloads (
  day TEXT NOT NULL, store TEXT NOT NULL, pack TEXT NOT NULL, version TEXT NOT NULL,
  country TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (day, store, pack, version, country))`;

let schemaReady = false;
async function ensureSchema(db) {
  if (!schemaReady) { await db.prepare(SCHEMA).run(); schemaReady = true; }
}

async function count(env, store, pack, version, country) {
  await ensureSchema(env.DB);
  const day = new Date().toISOString().slice(0, 10);
  await env.DB.prepare(
    `INSERT INTO downloads (day, store, pack, version, country, n) VALUES (?1, ?2, ?3, ?4, ?5, 1)
     ON CONFLICT(day, store, pack, version, country) DO UPDATE SET n = n + 1`
  ).bind(day, store, pack, version, country).run();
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
  const q = (sql) => env.DB.prepare(sql).bind(store, since).all().then((r) => r.results);
  const [countries, packs, packCountries, perDay] = await Promise.all([
    q(`SELECT country, SUM(n) AS n FROM downloads WHERE store=?1 AND day>=?2 GROUP BY country ORDER BY n DESC`),
    q(`SELECT pack, SUM(n) AS n FROM downloads WHERE store=?1 AND day>=?2 GROUP BY pack ORDER BY n DESC`),
    q(`SELECT pack, country, SUM(n) AS n FROM downloads WHERE store=?1 AND day>=?2 GROUP BY pack, country ORDER BY pack, n DESC`),
    q(`SELECT day, SUM(n) AS n FROM downloads WHERE store=?1 AND day>=?2 GROUP BY day ORDER BY day DESC LIMIT 60`),
  ]);
  const total = countries.reduce((s, r) => s + r.n, 0);
  return { store, since, total, countries, packs, packCountries, perDay };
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
<a href="?store=${s.store}&days=30${k}">last 30 days</a> · <a href="?store=${s.store}${k}">all</a> · <a href="/stats.json?store=${s.store}${k}">JSON</a></p>
<div class="card"><div class="big">${s.total}</div><div class="muted">downloads since ${esc(s.since)} (${s.store === "t" ? "test" : "public"} store)</div>
<div>${pct(covered)} come from countries covered by DE/EN/ES.</div></div>
<h2>Countries</h2><table><tr><th>Country</th><th>Downloads</th><th>Share</th><th>Language today</th></tr>
${rows(s.countries, (r) => `<tr><td>${flagName(r.country)}</td><td class="n">${r.n}</td><td class="n">${pct(r.n)}</td><td>${LANG[r.country] || "<b>missing</b>"}</td></tr>`)}</table>
<h2>Packs</h2>${rows(s.packs, (p) => `<details><summary>${esc(p.pack)}: ${p.n}</summary><table>${rows(byPack[p.pack] || [], (r) => `<tr><td>${flagName(r.country)}</td><td class="n">${r.n}</td></tr>`)}</table></details>`)}
<h2>Per day</h2><table>${rows(s.perDay, (r) => `<tr><td>${esc(r.day)}</td><td class="n">${r.n}</td></tr>`)}</table>
<p class="muted">Only pack, version, country and day are stored. No IP addresses.</p></html>`;
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const parts = url.pathname.split("/").filter(Boolean);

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
        ctx.waitUntil(count(env, parts[0], m[1], m[2], country).catch((e) => console.log("count failed", e)));
      }
      return new Response(request.method === "HEAD" ? null : up.body, { status: up.status, headers });
    }

    if (parts.length === 0) return new Response("Jans DynaFrame Store download counter. Stats: /stats\n");
    return new Response("Not found", { status: 404 });
  },
};
