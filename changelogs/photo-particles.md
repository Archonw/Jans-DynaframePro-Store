# Photo Particles

<!-- about:start -->
**Current version: 0.1.15** (2026-12-15) · [Report a problem](https://github.com/Archonw/Jans-DynaframePro-Store/issues/new?title=Photo%20Particles)

## What it can do

- Your photo made of about 20,000 colour dots.
- When the next photo comes, the dots fly apart and reassemble into it: every dot looks for a spot of similar brightness, so the colours travel across.
- Once all dots have arrived, the photo turns sharp in full resolution (the wind keeps moving it, rain and snow fall over it) and turns back into dots before the next change.
- The live weather outside moves the dots all the time: wind sends waves and swirls through the picture, gusts push through, rain lets dots run down like drops, snow drifts down white, sunshine makes bright dots sparkle, fog softens everything, thunderstorms flash, heat shimmers and night darkens.
- Transitions follow the weather too (fly apart, swirl, rain down, blow away).
- Weather comes from Open-Meteo (no key) for the place you set; you can also preview any weather.
- Photos come from the whole DynaFrame library, chosen folders or playlists, or an Immich server, with the same filters as Photo Mosaic.
- The dots are drawn on the graphics chip (WebGL); if the frame gets slow, the scene uses fewer dots by itself.
- Installs the plugin together with its scene.
- English, German or Spanish.

<sub>This part is generated from the store catalog. The changes below are written for every new version.</sub>
<!-- about:end -->

## Changes

### 0.1.15 (2026-12-14)
- Can use the Immich and WebDAV logins from the new Connections plugin (enter them once for all plugins); your own fields here still take priority.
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

### 0.1.9 (2026-11-21)
- Scene starts its plugin right away after a restart.
- Published in the public store on 2026-12-02.

### 0.1.8 (2026-11-20)
- Folder list on the plugin page with short names, works well on a phone.

### 0.1.7 (2026-11-17)
- Maintenance release (version number only, no visible change).

### 0.1.6 (2026-11-17)
- Plugin page: cards you don't need right now are folded away and show in their header what is set.

### 0.1.5 (2026-11-15)
- Faster photo scan: no folder walk over the network share when DynaFrame's media database has the photos.

### 0.1.4 (2026-11-15)
- Scene reaches its plugin also with DynaFrame's new HTTPS/login.

### 0.1.3 (2026-11-13)
- Stars and sun sparkle with fine rays instead of round dots.

### 0.1.2 (2026-11-13)
- Stars and sun sparkle also over the sharp photo.

### 0.1.1 (2026-11-13)
- The photo turns sharp once all dots are in place.

### 0.1.0 (2026-11-13)
- First test version: a photo made of 20,000 colour dots, moved by the weather outside.
