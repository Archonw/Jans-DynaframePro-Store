# Life Lines

<!-- about:start -->
**Current version: 0.1.15** (2026-12-15) · [Report a problem](https://github.com/Archonw/Jans-DynaframePro-Store/issues/new?title=Life%20Lines)

## What it can do

- Your life as a metro map.
- The years are drawn as a line diagram: lines stand for people or places, stations for trips, big days and moves, and where lines meet there are photos together.
- A train travels along the map and stops at every station for a moment with a few photos, name, dates and who was there; every visit shows other photos.
- Trips are found from the GPS data and dates of your photos (also several homes when you moved), big days from days with many photos at home (birthdays, Christmas, New Year's Eve and Easter are recognised), people from Immich's face recognition (also for photos from DynaFrame), with one person's life as the main line, place names from the photos, folders or OpenStreetMap.
- Lines for people, places you return to or both, landscape or portrait, light like a printed map or dark, with an overview and legend now and then.
- The photos come from a DynaFrame playlist, the whole DynaFrame library or an Immich server (all photos or an album), with filters for stars, favourites, albums and more.
- Installs the plugin together with its scene.
- English, German or Spanish.

<sub>This part is generated from the store catalog. The changes below are written for every new version.</sub>
<!-- about:end -->

## Changes

### 0.1.15 (2026-12-14)
- Can use the Immich login from the new Connections plugin (enter it once for all plugins); your own fields here still take priority.
- The login card shows whether the login comes from Connections, is waiting for your OK there, or how to set it up once.

### 0.1.14 (2026-12-07)
- Gives memory back to the system after working with big pictures, so the plugin stays smaller over time.

### 0.1.13 (2026-12-07)
- Uses less memory while reading your photo library, and keeps its previous photo list if DynaFrame stops answering halfway through.
- Checks every 2 minutes instead of every minute whether playlists of turned-off plugins need to be put away, which takes load off DynaFrame.

### 0.1.12 (2026-12-06)
- Playlists of turned-off plugins are also removed when the plugin is still installed in an older version, and the plugin keeps its "A playlist for it" setting when they come back.

### 0.1.11 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off now disappear from the playlist list and come back with the same name and settings when the plugin is turned on again (playlists in your Quick Mix are only switched off).

### 0.1.10 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off are switched off until that plugin is turned on again; playlists you switched off yourself stay off.

### 0.1.9 (2026-11-26)
- Privacy switch "Keep photo locations on the frame": no place lookups on the internet when it is on.
- Published in the public store on 2026-11-27.

### 0.1.8 (2026-11-21)
- Scene starts its plugin right away after a restart.

### 0.1.7 (2026-11-20)
- Waiting screen, faster start, people from Immich also for DynaFrame photos, main person.

### 0.1.6 (2026-11-19)
- Line map and photos also in Remote Frame without logging in.

### 0.1.5 (2026-11-17)
- Maintenance release (version number only, no visible change).

### 0.1.4 (2026-11-17)
- Plugin page: cards you don't need right now are folded away and show in their header what is set.

### 0.1.3 (2026-11-15)
- Faster photo scan: no folder walk over the network share when DynaFrame's media database has the photos.

### 0.1.2 (2026-11-15)
- Scene reaches its plugin also with DynaFrame's new HTTPS/login.

### 0.1.1 (2026-11-12)
- English plugin name in every language.

### 0.1.0 (2026-11-12)
- First test version: your life as a metro map (lines = people/places, stations = trips, big days, moves).
