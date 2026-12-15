# Travel Map

<!-- about:start -->
**Current version: 0.1.39** (2026-12-15) · [Report a problem](https://github.com/Archonw/Jans-DynaframePro-Store/issues/new?title=Travel%20Map)

## What it can do

- A world map in the style of an old globe, studded with push pins where your photos were taken.
- The places come from the photos' GPS data: a DynaFrame playlist, the whole DynaFrame media library (plus extra folders such as a mounted NAS) or your Immich server (all photos or an album).
- Every collection gets its own pin colour and shape (push pin, thumbtack, flag, long pin); close pins are merged.
- The pins go in one by one in the order the photos were taken, then a photo is shown at its pin now and then with place and date.
- Oval world map or three globes, or only the area with pins.
- German, English or Spanish.

<sub>This part is generated from the store catalog. The changes below are written for every new version.</sub>
<!-- about:end -->

## Changes

### 0.1.39 (2026-12-14)
- Can use the Immich login from the new Connections plugin (enter it once for all plugins); your own fields here still take priority.
- The login card shows whether the login comes from Connections, is waiting for your OK there, or how to set it up once.

### 0.1.38 (2026-12-07)
- Gives memory back to the system after working with big pictures, so the plugin stays smaller over time.

### 0.1.37 (2026-12-07)
- Uses less memory while reading your photo library, and keeps its previous photo list if DynaFrame stops answering halfway through.
- Checks every 2 minutes instead of every minute whether playlists of turned-off plugins need to be put away, which takes load off DynaFrame.

### 0.1.36 (2026-12-06)
- Playlists of turned-off plugins are also removed when the plugin is still installed in an older version, and the plugin keeps its "A playlist for it" setting when they come back.

### 0.1.35 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off now disappear from the playlist list and come back with the same name and settings when the plugin is turned on again (playlists in your Quick Mix are only switched off).

### 0.1.34 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off are switched off until that plugin is turned on again; playlists you switched off yourself stay off.

### 0.1.33 (2026-11-28)
- Year in Review: optional cards for clusterflux's Year in Review plugin (switch "Share with Year in Review", off by default).

### 0.1.32 (2026-11-26)
- Privacy switch "Keep photo locations on the frame": no place lookups on the internet when it is on.

### 0.1.31 (2026-11-21)
- Scene starts its plugin right away after a restart.

### 0.1.30 (2026-11-17)
- Maintenance release (version number only, no visible change).

### 0.1.29 (2026-11-17)
- Maintenance release (version number only, no visible change).

### 0.1.28 (2026-11-17)
- Plugin page: cards you don't need right now are folded away and show in their header what is set.

### 0.1.27 (2026-11-15)
- Scene reaches its plugin also with DynaFrame's new HTTPS/login.

### 0.1.26 (2026-11-12)
- English plugin name in every language.

### 0.1.25 (2026-11-11)
- Filter for DynaFrame photos (stars, time span, camera, place …) from the media database.

### 0.1.24 (2026-11-10)
- Immich filters: several albums, stars, favourites, archive.

### 0.1.23 (2026-11-09)
- Repacked with correct file permissions (installation failed).

### 0.1.22 (2026-11-09)
- Playlist card: texts also built into the page (was empty or in the wrong language on first load).

### 0.1.21 (2026-11-09)
- Unified card "A playlist for it" at the end of the plugin page.

### 0.1.20 (2026-10-22)
- Bigger text under the photos.

### 0.1.19 (2026-10-22)
- Order of the photos selectable.

### 0.1.18 (2026-10-21)
- Setting for details on the map in four levels.

### 0.1.17 (2026-10-21)
- Selection reacts to the first tap on a phone; changes are saved reliably; links to the new store.

### 0.1.16 (2026-10-21)
- Changes to collections are saved reliably.

### 0.1.15 (2026-10-21)
- Selection and pin react to the first tap on a phone.

### 0.1.14 (2026-10-21)
- Quick Mix lists (Selected Media) hidden; playlist choice no longer gets lost.

### 0.1.13 (2026-10-21)
- First version in this store (moved here from the old Dynaframe-Stuff store on 2026-10-21).

### 0.1.12 (2026-10-20)
- Bigger photos, may cover a bit of the map.

### 0.1.11 (2026-10-20)
- Whole world map moves aside only a little.

### 0.1.10 (2026-10-20)
- Map also moves aside for the whole world and the globes; bigger photos.

### 0.1.9 (2026-10-20)
- Playlist photos resolved via the media database; collection row fits on a phone.

### 0.1.8 (2026-10-20)
- Plugin page in the map's parchment tone.

### 0.1.7 (2026-10-20)
- The photo finds the freest spot and gets bigger there.

### 0.1.6 (2026-10-20)
- Map rolls aside for the photo; compass rose stays put.

### 0.1.5 (2026-10-20)
- Photo size and thread thickness adjustable; landscape photos bigger.

### 0.1.4 (2026-10-19)
- Preview via file path, also for WebDAV photos.

### 0.1.3 (2026-10-19)
- Photo cards no longer get stuck; scene reports photo errors to the log.

### 0.1.2 (2026-10-19)
- Photos via DynaFrame's preview, also for WebDAV media.

### 0.1.1 (2026-10-19)
- Photos fade in reliably; pause adjustable.

### 0.1.0 (2026-10-19)
- First test version.
