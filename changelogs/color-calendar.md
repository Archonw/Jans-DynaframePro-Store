# Colour Calendar

<!-- about:start -->
**Current version: 0.1.20** (2026-12-15) · [Report a problem](https://github.com/Archonw/Jans-DynaframePro-Store/issues/new?title=Colour%20Calendar)

## What it can do

- Your year as a calendar of colours.
- Every day becomes a cell in the colour of the photos you took that day, so summers, holidays, winters and Christmas show up as a band of colour.
- The photos come from a DynaFrame playlist, the whole DynaFrame media library (WebDAV too, plus extra folders) or your Immich server (all photos or chosen albums; Immich's ThumbHash gives the colours without downloading a single image).
- Immich photos can be filtered by stars, favourites and archive; hidden and locked photos never show.
- Four shapes: months, weeks like a wall planner, a ring (several years as rings inside each other) or stripes with one band per year.
- Last 12 months, this year, a year of your choice or several years; dark or light, squares or dots, vivid colours and the colour of each month.
- Now and then a day lights up and slowly scrolls through its photos, shown whole and uncropped, side by side or one above the other (you choose how many photos or how long, and how fast), with the date and its colours: at random, day by day or this day in earlier years.
- Installs the plugin together with its scene.
- English, German or Spanish.

<sub>This part is generated from the store catalog. The changes below are written for every new version.</sub>
<!-- about:end -->

## Changes

### 0.1.20 (2026-12-14)
- Can use the Immich login from the new Connections plugin (enter it once for all plugins); your own fields here still take priority.
- The login card shows whether the login comes from Connections, is waiting for your OK there, or how to set it up once.

### 0.1.19 (2026-12-07)
- Gives memory back to the system after working with big pictures, so the plugin stays smaller over time.

### 0.1.18 (2026-12-07)
- Uses less memory while reading your photo library, and keeps its previous photo list if DynaFrame stops answering halfway through.
- Checks every 2 minutes instead of every minute whether playlists of turned-off plugins need to be put away, which takes load off DynaFrame.

### 0.1.17 (2026-12-06)
- Playlists of turned-off plugins are also removed when the plugin is still installed in an older version, and the plugin keeps its "A playlist for it" setting when they come back.

### 0.1.16 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off now disappear from the playlist list and come back with the same name and settings when the plugin is turned on again (playlists in your Quick Mix are only switched off).

### 0.1.15 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off are switched off until that plugin is turned on again; playlists you switched off yourself stay off.

### 0.1.14 (2026-11-21)
- Scene starts its plugin right away after a restart.

### 0.1.13 (2026-11-17)
- Maintenance release (version number only, no visible change).

### 0.1.12 (2026-11-17)
- Plugin page: cards you don't need right now are folded away and show in their header what is set.

### 0.1.11 (2026-11-15)
- All DynaFrame photos without walking the folders over the network when the media database has them; shows progress while searching.

### 0.1.10 (2026-11-15)
- Scene reaches its plugin also with DynaFrame's new HTTPS/login.

### 0.1.9 (2026-11-12)
- English plugin name in every language.

### 0.1.8 (2026-11-11)
- Filter for DynaFrame photos (stars, time span, camera, place …) from the media database.

### 0.1.7 (2026-11-11)
- Security: the scan signature is stored only as a SHA-256 hash (the Immich key was in plain text before).

### 0.1.6 (2026-11-11)
- Scroll horizontally or vertically; waits for its Python packages after an update instead of crashing.

### 0.1.5 (2026-11-10)
- Scroll slowly through the photos of one day (by count or time, adjustable speed).

### 0.1.4 (2026-11-10)
- Immich filters: several albums, stars, favourites, archive.

### 0.1.3 (2026-11-09)
- Repacked with correct file permissions (installation failed).

### 0.1.2 (2026-11-09)
- Unified card "A playlist for it" at the end of the plugin page.

### 0.1.1 (2026-11-08)
- Immich filters: several albums, stars, favourites, archive.
- Published in the public store on 2026-11-08.

### 0.1.0 (2026-11-07)
- First test version: your year as a calendar of colours from your photos.
