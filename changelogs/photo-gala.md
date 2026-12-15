# Photo Gala

<!-- about:start -->
**Current version: 0.1.13** (2026-12-15) · [Report a problem](https://github.com/Archonw/Jans-DynaframePro-Store/issues/new?title=Photo%20Gala)

## What it can do

- The photo awards of the year with a red carpet, on New Year's Eve or whenever you like.
- The frame nominates three photos of the year in each category by itself: most beautiful sunset (sun position from date and GPS plus a red sky), funniest face, farthest from home, best animal photo, tastiest food and most colourful photo, optionally highest place, snow, beach, night, group photo and favourite (stars).
- Faces, animals and food come from keywords or the Immich smart search.
- Everybody votes on their phone by scanning a QR code; after a drum roll the envelope is opened and the winner gets a fanfare, confetti and a golden trophy.
- At the end the winners compete for the photo of the year, and until March the scene shows the winners.
- Starts by itself on 31 December at the time you choose, or by hand, with a short rehearsal.
- On the plugin page you choose categories and can swap nominees.
- Photos from the whole DynaFrame library, a DynaFrame playlist or an Immich server, with filters.
- Installs the plugin together with its scene.
- Landscape and portrait; English, German or Spanish.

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
- Uses less processor time while the game is not on screen.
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
- Plugin page: cards you don't need right now are folded away and show in their header what is set.

### 0.1.3 (2026-11-16)
- Picture no longer freezes after a takeover.

### 0.1.2 (2026-11-15)
- Faster photo scan: no folder walk over the network share when DynaFrame's media database has the photos.

### 0.1.1 (2026-11-15)
- Scene reaches its plugin also with DynaFrame's new HTTPS/login.

### 0.1.0 (2026-11-14)
- First test version: the photo awards of the year with voting on the phone.
