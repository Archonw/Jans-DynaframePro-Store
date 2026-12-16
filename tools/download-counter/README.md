# Download-Zähler (Cloudflare Worker)

Läuft im Cloudflare-Konto von Jan unter `https://dynaframe-downloads.store-geo-counter.workers.dev`.

- `/p/<pack-id>-<version>/<Zip>.zip` (öffentlicher Store) bzw. `/t/...` (Test-Store): zählt einen GET-Download
  (Tag, Store, Paket, Version, Land aus Cloudflare) in der D1-Datenbank `dynaframe-downloads` und reicht
  die Datei direkt vom GitHub Release durch (kein Redirect, manche DynaFrame-Builds folgen 302 nicht). Keine IP-Adressen gespeichert. Fehler beim Zählen halten den Download nicht auf.
- Jeder Download bekommt eine Art: `own` (Jans eigene Adressen aus dem Secret `OWN_IPS`), `bot` (Rechenzentrum laut
  ASN-Name oder Skript-User-Agent wie curl/python) oder `frame`. Zeilen von vor dem 16.12.2026 heißen `old` und lassen sich nicht aufteilen.
- Verschiedene Rahmen pro Tag: Hash aus IP + User-Agent + Tages-Salz (Tabelle `frames`). Das Salz wird am nächsten Tag
  gelöscht, also kein Wiedererkennen über Tage. Zwei Rahmen im selben Heimnetz mit gleichem User-Agent zählen als einer.
- `/stats` (HTML) und `/stats.json`, Parameter `store=t` für den Test-Store, `days=30`, `all=1` (eigene + Bots mitzählen).
  Standard ist ohne `own` und `bot`; `total`, `countries`, `packCountries` bleiben im alten Format (HA-Karte).
- `/whoami` zeigt die IP, die der Worker sieht, und ob sie als eigene erkannt wird.
- Eigene Adressen setzen (Komma-Liste, CIDR erlaubt, z. B. `1.2.3.4,2001:db8:1200::/56`):
  `npx wrangler secret put OWN_IPS`. Ändert sich das IPv6-Präfix, neu setzen.
  Optionales Secret `STATS_KEY` macht die Statistik nur mit `?key=...` sichtbar.
- Frei: 100.000 Aufrufe pro Tag.

Ändern und neu ausrollen (auf Jans Linux-Rechner, Node 22 in `~/.local/node22`, Login in `~/.config/.wrangler`):

```
cd tools/download-counter && npx wrangler deploy
```

`tracking_url` im Katalog setzt `tools/pack_releases.py` (Konstante `COUNTER`); `download_url` bleibt immer GitHub.
