# Endless Stairs

<!-- about:start -->
**Current version: 0.1.9** (2026-12-15) · [Report a problem](https://github.com/Archonw/Jans-DynaframePro-Store/issues/new?title=Endless%20Stairs)

## What it can do

- You slowly climb an endless staircase.
- On the wall to your left hang your photos in all kinds of picture frames, as in a family home: black, white, oak, walnut, silver and gold, small and large, sometimes two above each other.
- The right wall is closed, with a simple handrail.
- After every flight of about ten pictures (adjustable) the stairs reach a landing, turn right and go on up, without end.
- New photos are always hung around the corner, so you never see them appear.
- Now and then (or at every picture) you stop, turn to a picture and look at it for a few seconds.
- Two stairwells: light (grey plaster, oak steps, black handrail) or dark (green striped wallpaper, stair runner, gold frames with picture lights).
- Pace adjustable.
- Photos come from the whole DynaFrame library, chosen folders or playlists, or an Immich server, with the same filters as Photo Mosaic.
- Drawn in 3D on the graphics chip (three.js); lowers its resolution by itself if a frame is too slow.
- Installs the plugin together with its scene.
- English, German or Spanish.

<sub>This part is generated from the store catalog. The changes below are written for every new version.</sub>
<!-- about:end -->

## Changes

### 0.1.9 (2026-12-14)
- Can use the Immich and WebDAV logins from the new Connections plugin (enter them once for all plugins); your own fields here still take priority.
- The login card shows whether the login comes from Connections, is waiting for your OK there, or how to set it up once.

### 0.1.8 (2026-12-07)
- Gives memory back to the system after working with big pictures, so the plugin stays smaller over time.

### 0.1.7 (2026-12-07)
- Uses less memory while reading your photo library, and keeps its previous photo list if DynaFrame stops answering halfway through.
- Checks every 2 minutes instead of every minute whether playlists of turned-off plugins need to be put away, which takes load off DynaFrame.

### 0.1.6 (2026-12-06)
- Playlists of turned-off plugins are also removed when the plugin is still installed in an older version, and the plugin keeps its "A playlist for it" setting when they come back.

### 0.1.5 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off now disappear from the playlist list and come back with the same name and settings when the plugin is turned on again (playlists in your Quick Mix are only switched off).

### 0.1.4 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off are switched off until that plugin is turned on again; playlists you switched off yourself stay off.

### 0.1.3 (2026-11-21)
- Scene starts its plugin right away after a restart.
- Published in the public store on 2026-11-24.

### 0.1.2 (2026-11-20)
- Folder list on the plugin page with short names, works well on a phone.

### 0.1.1 (2026-11-18)
- Smooth turn at the landing; photos are loaded ahead of time.

### 0.1.0 (2026-11-18)
- First test version: climb an endless staircase past your photos in picture frames (light or dark stairwell).
