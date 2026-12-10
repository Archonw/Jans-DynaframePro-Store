# Download-Zähler (Cloudflare Worker)

Läuft im Cloudflare-Konto von Jan unter `https://dynaframe-downloads.store-geo-counter.workers.dev`.

- `/p/<pack-id>-<version>/<Zip>.zip` (öffentlicher Store) bzw. `/t/...` (Test-Store): zählt einen GET-Download
  (Tag, Store, Paket, Version, Land aus Cloudflare) in der D1-Datenbank `dynaframe-downloads` und reicht
  die Datei direkt vom GitHub Release durch (kein Redirect, manche DynaFrame-Builds folgen 302 nicht). Keine IP-Adressen gespeichert. Fehler beim Zählen halten den Download nicht auf.
- `/stats` (HTML) und `/stats.json`, Parameter `store=t` für den Test-Store, `days=30`.
  Optionales Secret `STATS_KEY` macht die Statistik nur mit `?key=...` sichtbar.
- Frei: 100.000 Aufrufe pro Tag.

Ändern und neu ausrollen (auf Jans Linux-Rechner, Node 22 in `~/.local/node22`, Login in `~/.config/.wrangler`):

```
cd tools/download-counter && npx wrangler deploy
```

`tracking_url` im Katalog setzt `tools/pack_releases.py` (Konstante `COUNTER`); `download_url` bleibt immer GitHub.
