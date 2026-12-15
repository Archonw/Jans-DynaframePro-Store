# Comic Day

<!-- about:start -->
**Current version: 0.1.12** (2026-12-15) · [Report a problem](https://github.com/Archonw/Jans-DynaframePro-Store/issues/new?title=Comic%20Day)

## What it can do

- Every outing becomes a comic page.
- The plugin finds the days you were away from home in your photos (from GPS and date: day trips, weekends, holidays with one page per day, and optionally big days at home like birthdays), picks the best shots by stars and favourites for 3 to 8 panels, and the frame draws them like a comic with its own graphics chip: ink lines, flat colours and halftone dots, in four styles (classic, pop art, pencil sketch, noir).
- No cloud, no AI service: your photos stay at home.
- Captions come from the time of day and the place ("Late morning, somewhere in the Allgäu …", "At last: Neuschwanstein Castle!", place names from OpenStreetMap), optionally with the weather of that day.
- Sound words like SPLASH!, CHOO CHOO! or HOORAY! appear on action photos: bursts of photos, fast movement, words in tags and file names, thunder or rain that day, and with Immich its smart search.
- Page by page a family comic book grows, with issue numbers and a cover page now and then.
- On the plugin page you see every page, can give it your own title or first caption, hide it, and check all connections.
- Photos from the whole DynaFrame library, a DynaFrame playlist or an Immich server, with filters.
- Installs the plugin together with its scene.
- Landscape and portrait; English, German or Spanish.

<sub>This part is generated from the store catalog. The changes below are written for every new version.</sub>
<!-- about:end -->

## Changes

### 0.1.12 (2026-12-14)
- Can use the Immich login from the new Connections plugin (enter it once for all plugins); your own fields here still take priority.
- The login card shows whether the login comes from Connections, is waiting for your OK there, or how to set it up once.

### 0.1.11 (2026-12-07)
- Gives memory back to the system after working with big pictures, so the plugin stays smaller over time.

### 0.1.10 (2026-12-07)
- Uses less memory while reading your photo library, and keeps its previous photo list if DynaFrame stops answering halfway through.
- Checks every 2 minutes instead of every minute whether playlists of turned-off plugins need to be put away, which takes load off DynaFrame.

### 0.1.9 (2026-12-06)
- Playlists of turned-off plugins are also removed when the plugin is still installed in an older version, and the plugin keeps its "A playlist for it" setting when they come back.

### 0.1.8 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off now disappear from the playlist list and come back with the same name and settings when the plugin is turned on again (playlists in your Quick Mix are only switched off).

### 0.1.7 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off are switched off until that plugin is turned on again; playlists you switched off yourself stay off.

### 0.1.6 (2026-11-26)
- Privacy switch "Keep photo locations on the frame": no place lookups on the internet when it is on.
- Published in the public store on 2026-11-29.

### 0.1.5 (2026-11-21)
- Scene starts its plugin right away after a restart.

### 0.1.4 (2026-11-17)
- Maintenance release (version number only, no visible change).

### 0.1.3 (2026-11-17)
- Plugin page: cards you don't need right now are folded away and show in their header what is set.

### 0.1.2 (2026-11-15)
- Scene reaches its plugin also with DynaFrame's new HTTPS/login.

### 0.1.1 (2026-11-14)
- Reads the media database instead of walking folders on the NAS; finished pages are kept.

### 0.1.0 (2026-11-14)
- First test version: trips and days out as comic pages.
