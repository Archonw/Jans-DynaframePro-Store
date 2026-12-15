# Photo Scanner

<!-- about:start -->
**Current version: 0.1.8** (2026-12-15) · [Report a problem](https://github.com/Archonw/Jans-DynaframePro-Store/issues/new?title=Photo%20Scanner)

## What it can do

- Your photos, scanned like in a science fiction film.
- Each photo appears with a sweeping scan line, a focus lock on its most detailed spot and data panels that type themselves in: resolution, megapixels, format and file size; date, weekday, time and age; camera, lens, focal length, aperture, shutter, ISO and exposure value; GPS position (exact, rounded or hidden), altitude and place name on a small rotating globe; the six main colours, RGB histogram and colour temperature; brightness, contrast, saturation, colourfulness, sharpness and detail; stars, tags and, with Immich, the people in the photo.
- Along the bottom run live readings of the frame: CPU, memory, network traffic, temperature, storage and the size of your library (photos, videos, gigabytes).
- Data from the photo itself, DynaFrame's media database or Immich; place names from OpenStreetMap (can be switched off).
- Display colour cyan, amber, green, magenta, white or taken from each photo.
- Photos from a DynaFrame playlist, the whole DynaFrame library or an Immich server, with filters.
- Inspired by Geektoolkit.
- Installs the plugin together with its scene.
- Landscape and portrait; English, German or Spanish.

<sub>This part is generated from the store catalog. The changes below are written for every new version.</sub>
<!-- about:end -->

## Changes

### 0.1.8 (2026-12-14)
- Can use the Immich and WebDAV logins from the new Connections plugin (enter them once for all plugins); your own fields here still take priority.
- The login card shows whether the login comes from Connections, is waiting for your OK there, or how to set it up once.

### 0.1.7 (2026-12-07)
- Gives memory back to the system after working with big pictures, so the plugin stays smaller over time.

### 0.1.6 (2026-12-07)
- Uses less memory while reading your photo library, and keeps its previous photo list if DynaFrame stops answering halfway through.
- Checks every 2 minutes instead of every minute whether playlists of turned-off plugins need to be put away, which takes load off DynaFrame.

### 0.1.5 (2026-12-06)
- Playlists of turned-off plugins are also removed when the plugin is still installed in an older version, and the plugin keeps its "A playlist for it" setting when they come back.

### 0.1.4 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off now disappear from the playlist list and come back with the same name and settings when the plugin is turned on again (playlists in your Quick Mix are only switched off).

### 0.1.3 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off are switched off until that plugin is turned on again; playlists you switched off yourself stay off.

### 0.1.2 (2026-11-26)
- Privacy: with hidden GPS coordinates no requests go to OpenStreetMap; with rounded ones only the rounded position.

### 0.1.1 (2026-11-21)
- Scene starts its plugin right away after a restart.
- Published in the public store on 2026-11-25.

### 0.1.0 (2026-11-17)
- First test version: sci-fi photo scan (EXIF, GPS globe, spectrum, image analysis) with live values of the frame, inspired by Geektoolkit.
