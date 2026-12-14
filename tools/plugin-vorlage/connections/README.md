# Block: Zugangsdaten aus dem Plugin „Connections“ (einmal eingeben, überall nutzen)

Seit 14.12.2026 gibt es das Plugin **Connections** (Pack `connections`): eine Seite für die Zugänge zu
Home Assistant, Music Assistant, Jellyfin, WebDAV/Nextcloud und Immich. Andere Plugins fragen dort nach
dem Zugang; beim ersten Mal erlaubt der Besitzer das Plugin auf der Connections-Seite.

Einbau in ein Plugin (eigene Felder bleiben als Rückfall, nichts geht kaputt ohne Connections):

1. `dfr_connections.py` neben `plugin.py` legen (nur Standardbibliothek).
2. Wo das Plugin seine Zugangsdaten liest: **eigene Felder gewinnen**, sind sie leer, Connections fragen:
   ```python
   values = {...eigene Einstellungen...}
   if not values["Url"]:
       hub = dfr_connections.login("homeassistant")     # {"url", "token"} oder None
       if hub:
           values.update(Url=hub["url"], Token=hub["token"])   # NICHT speichern
   ```
   Referenz: Home Assistant Widget 0.1.15, `settings(raw=False)`; die Seite zeigt `settings(raw=True)`.
3. Auf der Plugin-Seite: Hinweis „Du hast das Plugin Connections? Lass die Felder leer …“ und den Zustand
   `dfr_connections.STATUS[dfr_connections.status(service)][sprache]` (z. B. „Wartet auf dein OK in Connections“).
4. Nach einem 401 vom Server `dfr_connections.forget(service)` aufrufen (Zugang evtl. geändert).

Dienste: `homeassistant {url, token}`, `musicassistant {url, token}`, `jellyfin {url, apiKey, user}`,
`webdav {url, user, password}`, `immich {url, apiKey}` (Immich: DynaFrames eigenes Profil immich.v1 zuerst),
`plex {url, token}`, `ollama {url}`, `audiobookshelf {url, token}`; API-Schlüssel (ab 0.2.0):
`spotify`/`opensky`/`twitch`/`kick {clientId, clientSecret}`, `trakt {clientId}`,
`tmdb`/`tankerkoenig`/`aisstream`/`googlemaps`/`windy`/`youtube`/`anthropic`/`gemini {apiKey}`,
`mapbox`/`hardcover {token}`, `telegram {botToken}`.

Regel (Jan 14.12.2026): eigene Felder haben Vorrang, Einstellungsnamen bleiben gleich, ohne Connections
läuft alles wie bisher; Seite zeigt den Stand. Im öffentlichen Store erst umstellen, wenn Connections dort ist.
Gerätebezogene Passwörter (FRITZ!Box, Pi-hole, Reolink, Kalender im Pendler Cockpit) bleiben im Plugin.

Technik: Connections hört nur auf 127.0.0.1:8093 (sonst 8094-8096, steht in `Connections/data/endpoint.json`),
`GET /v1/login/<dienst>`. Den Aufrufer erkennt es am Prozess (/proc), nicht an einem Schlüssel; Plugins
außerhalb des Plugin-Ordners bekommen nichts. Antworten werden 60 s (Absage 20 s) zwischengespeichert.
Zugangsdaten nie in die eigenen Einstellungen schreiben.
