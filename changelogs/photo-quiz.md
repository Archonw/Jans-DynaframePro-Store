# Photo Quiz

<!-- about:start -->
**Current version: 0.1.16** (2026-12-15) · [Report a problem](https://github.com/Archonw/Jans-DynaframePro-Store/issues/new?title=Photo%20Quiz)

## What it can do

- A guessing game with your own photos for the whole family.
- The TV shows a photo, at first pixelated, zoomed in or blurred and getting clearer, and everyone guesses on their phone when (the year) and where (a tap on the map) it was taken.
- Join by scanning the QR code on the TV, no app needed.
- Up to three hints appear during the round: season and time of day, the weather back then, the camera, how far and in which direction from home, the country.
- The reveal shows date, place and a map with everyone's guesses and points; after the last round the final standings crown the winner.
- Play the year only, the place only or both; rounds, time per round and the reveal effect are adjustable.
- Start it as a playlist or straight from a phone (the frame switches to the quiz and back afterwards).
- Photos come from the DynaFrame library (with filters for stars, dates, camera and more), a playlist, folders or an Immich server (with album, star, favourite and archive filters).
- Installs the plugin together with its scene.
- English, German or Spanish.

<sub>This part is generated from the store catalog. The changes below are written for every new version.</sub>
<!-- about:end -->

## Changes

### 0.1.16 (2026-12-14)
- Can use the Immich login from the new Connections plugin (enter it once for all plugins); your own fields here still take priority.
- The login card shows whether the login comes from Connections, is waiting for your OK there, or how to set it up once.

### 0.1.15 (2026-12-07)
- Gives memory back to the system after working with big pictures, so the plugin stays smaller over time.

### 0.1.14 (2026-12-07)
- Uses less memory while reading your photo library, and keeps its previous photo list if DynaFrame stops answering halfway through.
- Uses less processor time while the game is not on screen.
- Checks every 2 minutes instead of every minute whether playlists of turned-off plugins need to be put away, which takes load off DynaFrame.

### 0.1.13 (2026-12-06)
- Playlists of turned-off plugins are also removed when the plugin is still installed in an older version, and the plugin keeps its "A playlist for it" setting when they come back.

### 0.1.12 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off now disappear from the playlist list and come back with the same name and settings when the plugin is turned on again (playlists in your Quick Mix are only switched off).

### 0.1.11 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off are switched off until that plugin is turned on again; playlists you switched off yourself stay off.

### 0.1.10 (2026-11-28)
- Year in Review: optional cards for clusterflux's Year in Review plugin (switch "Share with Year in Review", off by default).

### 0.1.9 (2026-11-26)
- Privacy switch "Keep photo locations on the frame": no place lookups on the internet when it is on.

### 0.1.8 (2026-11-21)
- Scene starts its plugin right away after a restart.

### 0.1.7 (2026-11-17)
- Maintenance release (version number only, no visible change).

### 0.1.6 (2026-11-17)
- Plugin page: cards you don't need right now are folded away and show in their header what is set.

### 0.1.5 (2026-11-16)
- Picture no longer freezes after a takeover.

### 0.1.4 (2026-11-15)
- Faster photo scan: no folder walk over the network share when DynaFrame's media database has the photos.

### 0.1.3 (2026-11-15)
- Scene reaches its plugin also with DynaFrame's new HTTPS/login.

### 0.1.2 (2026-11-13)
- Network port can be changed on the plugin page.

### 0.1.1 (2026-11-12)
- English name everywhere.

### 0.1.0 (2026-11-12)
- First test version: guessing game with your own photos, guess on your phone.
- Published in the public store on 2026-11-12.
