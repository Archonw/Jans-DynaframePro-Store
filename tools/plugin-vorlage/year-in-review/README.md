# Baustein „Year in Review“ (clusterflux)

Year in Review (Plugin von clusterflux, Store clusterflux.io, ab 28.11.2026) spielt das
Jahr als kurze Show auf dem Rahmen ab. Andere Plugins geben Karten dazu, indem sie
**nur Daten** nach `~/yearinreview/<pack-id>/<jahr>/review.json` (+ `media/`) schreiben.
Year in Review zeichnet die Karten selbst. Anleitung von clusterflux:
https://dynaframe.clusterflux.io/plugin_packs/year-in-review/docs/ (Kit-Kopie in
`/mnt/project-files/year-in-review/year-in-review-kit/`, mit `review_check.py` zum Prüfen
und für Bildschirmfotos der Karten).

**Pflicht (clusterflux):** Schalter „Share with Year in Review“ auf der Plugin-Seite,
**ab Werk aus**. Solange er aus ist, schreibt das Plugin nichts nach `~/yearinreview`.
Ausschalten nimmt die Karten des Jahres zurück. Orte nur mit `"sensitive": "location"`.

## Dateien

| Datei | Wofür |
|---|---|
| `review_data.py` | von clusterflux, **unverändert** (Module, DailyRollup) |
| `yir.py` | unser Kleber: Schalter, `add`/`add_unique`/`highest`/`put` (Tageszahlen), `tally` (Ranglisten), `keep_image`/`fetch_image`/`shrink` (Bilder), Hintergrund-Thread (veröffentlicht höchstens alle 30 min, nimmt beim Ausschalten zurück, ergänzt im Januar das alte Jahr), `status()` für die Seite, fertige Karten für Spiele (`wrap_finish`, `games_review`) und Hören (`listening_review`) |
| `block.js`, `texts.json` | Karte „Year in Review“ auf der Plugin-Seite (DE/EN/ES) |
| `what.json` | je Pack-ID der Satz, **was** gezählt und geteilt wird (Pflicht laut clusterflux) |
| `apply.py` | baut alles ein |
| `eingebaut/<pack-id>.py` | die Karten je Plugin (`def year_review(ctx)` + Zählstellen) |

## Einbau

    python3 tools/plugin-vorlage/year-in-review/apply.py <pack-ordner> <pack-id> --build eingebaut/<pack-id>.py

Das Skript kopiert `yir.py` + `review_data.py`, setzt `import yir`, die Einstellung
`ShareYearInReview` (bool, aus) in `SCHEMA`/`SETTINGS`, `yir.bind(...)`,
`"yearInReview": yir.status()` in den Stand, `yir.start(year_review)` in `main()`, die
Karte vor „Eine Playlist dafür“ (sonst vor dem Support-Fuß) und `block.js` an `studio.js`.
Ein zweiter Lauf erneuert alles (Marken). Packs mit Einstellungen in `page.py` (wie Jellyfin
Now Playing) gehen auch: dann `page.SETTINGS.update(...)`, `yir.bind(page.settings, ...)` und
`yir.status()` in `page_state()`.

`year_review(ctx)` gibt ein review-dict (ohne `v`/`year`/`plugin`/`through`) zurück, oder
`{"review": …, "media": {"name.jpg": bytes}}`, oder `None` (nichts zu zeigen). `ctx` hat
`year`, `today`, `lang`, `t(de, en, es)`, `days` (Tageszahlen), `tally(name, n)`,
`number()`, `day()`, `month()`, `months(zwölf_zahlen)`. Texte in der Plugin-Sprache.
Grenzen (Zeichen) siehe clusterflux `STANDARD.md`; nach dem Bauen immer
`review_check.py <ordner> --shots out` und die Bilder ansehen.

Testen ohne Rahmen: Harness, der `plugin.py` ohne `main()` lädt, Testdaten setzt und
`yir.publish_now()` ruft (Vorlage im Thread „Connect plugins to Year In Review“).

## Eingebaut (28.11.2026, Test-Store)

| Pack | Karten | Daten |
|---|---|---|
| Gaming Stats 0.1.7 | Stunden je Monat, Top-Spiele mit Bild | eigenes Spieltagebuch + Erfolge (ganzes Jahr) |
| Immich Slideshow 0.2.6 | keine eigenen, `photos.days` | Immich-Suche je Jahr (gewählte Alben oder alles) |
| Network Overview 0.1.8 | geblockte Werbung je Monat, Heimnetz-Kacheln | Tageswerte + Pi-hole-Langzeit-DB (Nachholen, 40 Tage je Lauf) |
| World Map Live 0.4.8 | Flugzeuge je Monat, Schiffe/Blitze | `sources.SEEN_HOOK`, jedes einmal am Tag |
| Photo Quiz 0.1.10, Trivia Night 0.1.9, Music Quiz 0.1.6 | Spiele, Rekord, Siegerliste | `yir.wrap_finish(Game)` |
| Game Night 0.1.6 | Partien je Monat, Lieblingsspiele, Sieger | Liga (ganzes Jahr) |
| Guestbook 0.1.6 | Einträge je Monat, Stammgäste, Selfie-Mosaik | Gästebuch (ganzes Jahr) |
| Party Wall 0.1.7 | Party-Fotos, Lieblingsfotos-Mosaik | alle Partys (ganzes Jahr) |
| Photo Booth 0.1.8 | Streifen, Mosaik | Sammlung (ganzes Jahr) |
| Sing-along 0.1.8 | Stunden mitgesungen, meistgesungene Lieder mit Cover | ab Einschalten gezählt |
| Playlist Music 0.2.4 | Stunden Musik, was am meisten lief | ab Einschalten gezählt |
| Travel Map 0.1.33 | Orte, Länder, Lieblingsorte (alles `location`) | beim Einlesen (ganzes Jahr) |
| Football Live 0.4.28 | Bilanz des eigenen Vereins, Tore je Monat | ESPN-Spielplan des Vereins (ganzes Jahr) |
| Jellyfin Now Playing 0.4.6 | Stunden Filme/Serien je Monat, Lieblingsserien und letzte Filme mit Poster, mit Musik: meistgehörte Künstler | Jellyfin-API, gesehene Items mit letzter Wiedergabe im Jahr (ganzes Jahr) |
| Audiobookshelf Year 0.1.0 (neu) | Hörstunden je Monat, beendete Hörbücher als Cover-Regal, Top-Titel | eigene Hörsitzungen + beendete Bücher aus Audiobookshelf (ganzes Jahr) |
