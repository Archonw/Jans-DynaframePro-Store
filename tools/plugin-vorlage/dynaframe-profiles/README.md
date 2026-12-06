# Baustein: Immich-Anmeldung aus DynaFrame (Profiles)

Seit DynaFrame 2026.12.05 (Plugin-Plattform 16) trägt man Immich einmal in der WebUI unter
**Plugins → Profiles** ein (Typ Immich, Modus „Automatic“). Plugins mit diesem Baustein nehmen dann
diese Anmeldung, solange ihr eigenes Adressfeld leer ist. Eine eigene Adresse geht immer vor.
Ältere DynaFrame-Versionen: Route fehlt → Zustand `unsupported`, das Plugin arbeitet wie bisher.

Erstmals eingebaut: Immich Slideshow 0.2.7, Photo Mosaic 0.1.18 (Test, 06.12.2026).

## Einbau

1. `dfr_profiles.py` neben `plugin.py` legen, `import dfr_profiles`.
2. Überall, wo die Immich-Anmeldung gebraucht wird:
   `url, key, quelle = dfr_profiles.immich_login(values["ServerUrl"], values["ApiKey"], engine_base(), engine_headers(), PLUGIN_ID)`
   (`engine_headers()` muss `X-Dfr-Plugin-Credential` und `X-Dfr-Plugin-Generation` senden; nur im Backend.)
   „Verbindung testen“ mit `fresh=True`, damit ein neues Profil sofort gefunden wird.
3. Für die Seite (ohne Schlüssel): `dfr_profiles.public(...)` → `{source, state, name, serverUrl}` in den State.
4. Seite: unter `#testNote` ein `<p class="status" id="profileNote"></p>`, Texte `profileUsed`, `profileHint`,
   `profileAmbiguous` und `renderImmichProfile()` aus Immich Slideshow bzw. Photo Mosaic übernehmen.
   Listen (Alben, Personen) auch laden, wenn `source === "dynaframe"`.
5. Nie die Profilwerte in `settings.json` schreiben (nur zur Laufzeit einsetzen).

## Engine-Fakten (Küche, 2026.12.05.2139)

- `GET /plugins/{Name}/integration-profiles/immich.v1/resolve` → `{"success":true,"profile":{id,type,mode,name,serverUrl,apiKey}}`;
  404 `not_configured`/`unavailable`, 409 `ambiguous` (mehrere automatische Profile), 401 falscher Prozess-Ausweis.
  Braucht keinen Manifest-Eintrag.
- Typen gibt es nur `immich.v1` und `location.v1`. Kein Music Assistant, Home Assistant, Jellyfin, WebDAV.
- Plugins können Profile nur lesen, nicht anlegen oder „teilen“ (alle Schreib-Routen nur für den Besitzer).
- Allgemeine Felder (`/plugins/{Name}/profiles/resolve?instanceId=&key=`) brauchen `RequestedProfileData`
  plus versteckte `profile-select`/`profile-field-select`-Einstellungen im Manifest, sonst 403. Noch nicht genutzt.
- Kein Feature-Flag; wer es zwingend braucht, setzt `Compatibility.MinHostVersion`.
