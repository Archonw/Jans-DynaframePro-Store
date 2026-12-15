# Travel Scrapbook

<!-- about:start -->
**Current version: 0.1.13** (2026-12-15) · [Report a problem](https://github.com/Archonw/Jans-DynaframePro-Store/issues/new?title=Travel%20Scrapbook)

## What it can do

- Finds your trips by itself (several days far from home, from the GPS and date of your photos; your home is found automatically, also if you moved) and turns every trip into a scrapbook page: pasted prints chosen by stars (DynaFrame's media database or Immich), a small hand-drawn route map with the places and the way home, a ticket with days, kilometres and photos, a postmark, the weather of every day from the free Open-Meteo archive and handwritten notes (hottest day, rainy days, stations, five-star photos).
- The frame shows one holiday after another, matching the season, newest, oldest or random, with an optional cover page of all trips.
- On the plugin page you see all trips and can give each one your own title, a note in blue ink, or leave it out.
- Paper: kraft, cream or black photo album; landscape and portrait.
- Photos from a DynaFrame playlist, the whole DynaFrame library or an Immich server, with filters.
- Installs the plugin together with its scene.
- English, German or Spanish.

<sub>This part is generated from the store catalog. The changes below are written for every new version.</sub>
<!-- about:end -->

## Changes

### 0.1.13 (2026-12-14)
- Can use the Immich login from the new Connections plugin (enter it once for all plugins); your own fields here still take priority.
- The login card shows whether the login comes from Connections, is waiting for your OK there, or how to set it up once.

### 0.1.12 (2026-12-07)
- Gives memory back to the system after working with big pictures, so the plugin stays smaller over time.

### 0.1.11 (2026-12-07)
- Uses less memory while reading your photo library, and keeps its previous photo list if DynaFrame stops answering halfway through.
- Checks every 2 minutes instead of every minute whether playlists of turned-off plugins need to be put away, which takes load off DynaFrame.

### 0.1.10 (2026-12-06)
- Playlists of turned-off plugins are also removed when the plugin is still installed in an older version, and the plugin keeps its "A playlist for it" setting when they come back.

### 0.1.9 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off now disappear from the playlist list and come back with the same name and settings when the plugin is turned on again (playlists in your Quick Mix are only switched off).

### 0.1.8 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off are switched off until that plugin is turned on again; playlists you switched off yourself stay off.

### 0.1.7 (2026-11-26)
- Privacy switch "Keep photo locations on the frame": no place lookups on the internet when it is on.

### 0.1.6 (2026-11-21)
- Scene starts its plugin right away after a restart.

### 0.1.5 (2026-11-17)
- Maintenance release (version number only, no visible change).

### 0.1.4 (2026-11-17)
- Maintenance release (version number only, no visible change).

### 0.1.3 (2026-11-17)
- Plugin page: cards you don't need right now are folded away and show in their header what is set.

### 0.1.2 (2026-11-15)
- Scene reaches its plugin also with DynaFrame's new HTTPS/login.

### 0.1.1 (2026-11-12)
- English plugin name in every language.

### 0.1.0 (2026-11-12)
- First test version: detects trips automatically, one scrapbook page per trip (prints by stars, route map, weather, notes).
- Published in the public store on 2026-11-12.
