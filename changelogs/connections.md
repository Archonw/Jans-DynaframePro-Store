# Connections

## Changes

### 0.3.0 (2026-12-15)
- New card "Own services": add any other server or web service with its address and login (key in a header, bearer token, user name and password, key in the address or Jellyfin/Emby token), with a connection test. Plugins can ask for it like for the built-in services.
- New card "Own values": read single values from your services or your servers above (read only), try the address and click the field you want, and share them as DynaFrame Shared Data under their own names, for widgets, scenes and other plugins.
- Each own value has its own reading interval (from 1 minute).

### 0.2.2 (2026-12-14)
- Fix: "Test connection" for Jellyfin also sends the newer login header that current Jellyfin servers expect.

### 0.2.1 (2026-12-14)
- Shared Home Assistant values now appear in DynaFrame under their real names (e.g. "Kitchen temperature") instead of 120 numbered places, and only the ones you picked.
- Numbers, on/off states and text are shared with the right type, numbers with their unit.
- No more setting for the number of places: pick up to 64 values.
- After you change the choice, Connections restarts once by itself so DynaFrame learns the new names.

### 0.2.0 (2026-12-14)
- Published in the public store on 2026-12-14.
- New: Plex, Audiobookshelf and Ollama servers.
- New card group "API keys of online services": Spotify, TMDB, Tankerkönig, aisstream.io, OpenSky, Google Maps, Mapbox, Windy Webcams, Twitch, Kick, YouTube, Telegram bot, Trakt, Hardcover, Claude and Gemini, each with a connection test where the service offers one.
- Fix: switching the page language works again.

### 0.1.2 (2026-12-14)
- Fix: the plugin no longer crashes right at the start on a real frame.

### 0.1.1 (2026-12-14)
- Share as many Home Assistant values as you need, up to 40: set the number of places on the page and change it any time.
- With many values, Connections reads them from Home Assistant in one go.

### 0.1.0 (2026-12-14)
- First test version: one page for the logins of Home Assistant, Music Assistant, Jellyfin, WebDAV/Nextcloud and Immich, each with "Test connection".
- Other plugins ask Connections for a login; the first time, you allow or deny each plugin on the page, and you can take it back any time.
- Immich uses DynaFrame's own Immich profile when there is one.
- Up to 16 Home Assistant values you pick are shared as DynaFrame Shared Data for scenes, widgets, automations and other plugins.
