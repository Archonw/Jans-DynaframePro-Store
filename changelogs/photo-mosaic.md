# Photo Mosaic

<!-- about:start -->
**Current version: 0.1.24** (2026-12-15) · [Report a problem](https://github.com/Archonw/Jans-DynaframePro-Store/issues/new?title=Photo%20Mosaic)

## What it can do

- One of your photos, rebuilt from hundreds of your own photos as small tiles, matched by colour.
- The tiles settle over the picture in a wave, then the camera glides slowly towards a single tile, which turns into the real photo with its date and place, and finally the mosaic fades back to the original.
- In the endless flow the camera dives into the tile until it fills the screen, and that photo becomes the next mosaic.
- Tiles and motifs come from a DynaFrame playlist, the whole DynaFrame library or an Immich server (all photos or an album), and can come from different sources.
- The plugin prepares the tiles once in the background and caches them, so playback stays light on the Pi.
- Tile size, tint, pace and captions can be set on the plugin page.
- Installs the plugin together with its scene.
- English, German or Spanish.

<sub>This part is generated from the store catalog. The changes below are written for every new version.</sub>
<!-- about:end -->

## Changes

### 0.1.24 (2026-12-14)
- Can use the Immich and WebDAV logins from the new Connections plugin (enter them once for all plugins); your own fields here still take priority.
- The login card shows whether the login comes from Connections, is waiting for your OK there, or how to set it up once.

### 0.1.23 (2026-12-07)
- Gives memory back to the system after working with big pictures, so the plugin stays smaller over time.

### 0.1.22 (2026-12-07)
- Uses less memory while reading your photo library, and keeps its previous photo list if DynaFrame stops answering halfway through.
- Checks every 2 minutes instead of every minute whether playlists of turned-off plugins need to be put away, which takes load off DynaFrame.

### 0.1.21 (2026-12-06)
- Playlists of turned-off plugins are also removed when the plugin is still installed in an older version, and the plugin keeps its "A playlist for it" setting when they come back.

### 0.1.20 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off now disappear from the playlist list and come back with the same name and settings when the plugin is turned on again (playlists in your Quick Mix are only switched off).

### 0.1.19 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off are switched off until that plugin is turned on again; playlists you switched off yourself stay off.

### 0.1.18 (2026-12-06)
- Shared Immich login: if the Immich address is empty, Photo Mosaic uses the Immich profile from DynaFrame (Plugins → Profiles). Your own address and key still win if you enter them.
- The Immich card shows which login is in use.

### 0.1.17 (2026-11-21)
- Scene starts its plugin right away after a restart.

### 0.1.16 (2026-11-20)
- Folder list on the plugin page with short names, works well on a phone.

### 0.1.15 (2026-11-17)
- Maintenance release (version number only, no visible change).

### 0.1.14 (2026-11-17)
- Maintenance release (version number only, no visible change).

### 0.1.13 (2026-11-17)
- Plugin page: cards you don't need right now are folded away and show in their header what is set.

### 0.1.12 (2026-11-15)
- Scene reaches its plugin also with DynaFrame's new HTTPS/login.

### 0.1.11 (2026-11-12)
- English plugin name in every language.

### 0.1.10 (2026-11-11)
- Star ratings from the media database also for playlist items without a rating; scan signature stored only as a hash.

### 0.1.9 (2026-11-11)
- Folder list loads in the background; star filter for single playlist files and folder photos; no old tiles when nothing matches.

### 0.1.8 (2026-11-11)
- Filter for DynaFrame photos (stars, time span, camera, place …) from the media database.

### 0.1.7 (2026-11-09)
- Card "A playlist for it" like in the other plugins.

### 0.1.6 (2026-11-09)
- Tour: zoom in, zoom out, pause, next tile; many Immich filters.

### 0.1.5 (2026-11-09)
- Upload your own photos as motifs; tiles from chosen folders or several playlists.

### 0.1.4 (2026-11-08)
- The hint "From … of your own photos" has its own switch, off by default.

### 0.1.3 (2026-11-08)
- Immich filters: several albums, stars, favourites, archive.

### 0.1.2 (2026-11-08)
- Motif and zoom tile from WebDAV in full resolution (optional own login).

### 0.1.1 (2026-11-08)
- Tells DynaFrame that the scene is ready (it did not run on the TV before).

### 0.1.0 (2026-11-07)
- First test version: photo mosaic from your own photos.
- Published in the public store on 2026-11-08.
