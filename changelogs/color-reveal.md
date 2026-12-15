# Color Reveal

<!-- about:start -->
**Current version: 0.1.10** (2026-12-15) · [Report a problem](https://github.com/Archonw/Jans-DynaframePro-Store/issues/new?title=Color%20Reveal)

## What it can do

- Black and white turns to colour.
- Every photo starts in black and white and slowly fills with colour within a few seconds: restrained and calm, used sparingly it looks lovely.
- Choose how the colour comes in: evenly over the whole photo, from the light (highlights first, shadows last), from the most colourful spot of the photo outwards (a red dress, a blue door), like a soft brush stroke, or changing with every photo.
- Set how long the black and white lasts and how long the colour takes, how much colour there is at the end (full or muted), the black-and-white look (neutral, rich contrast or warm like a silver print), back to black and white before the next photo, and leave out photos that are already black and white.
- Full screen, whole photo or in a frame with mat like a print on the wall; optional very slow zoom and date taken.
- Photos from a DynaFrame playlist, the whole DynaFrame library or an Immich server, with filters.
- The colour is drawn by the graphics chip, so it stays smooth on a Pi 4.
- Installs the plugin together with its scene.
- Landscape and portrait; English, German or Spanish.

<sub>This part is generated from the store catalog. The changes below are written for every new version.</sub>
<!-- about:end -->

## Changes

### 0.1.10 (2026-12-14)
- Can use the Immich login from the new Connections plugin (enter it once for all plugins); your own fields here still take priority.
- The login card shows whether the login comes from Connections, is waiting for your OK there, or how to set it up once.

### 0.1.9 (2026-12-07)
- Gives memory back to the system after working with big pictures, so the plugin stays smaller over time.

### 0.1.8 (2026-12-07)
- Uses less memory while reading your photo library, and keeps its previous photo list if DynaFrame stops answering halfway through.
- Checks every 2 minutes instead of every minute whether playlists of turned-off plugins need to be put away, which takes load off DynaFrame.

### 0.1.7 (2026-12-06)
- Playlists of turned-off plugins are also removed when the plugin is still installed in an older version, and the plugin keeps its "A playlist for it" setting when they come back.

### 0.1.6 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off now disappear from the playlist list and come back with the same name and settings when the plugin is turned on again (playlists in your Quick Mix are only switched off).

### 0.1.5 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off are switched off until that plugin is turned on again; playlists you switched off yourself stay off.

### 0.1.4 (2026-11-21)
- Scene starts its plugin right away after a restart.
- Published in the public store on 2026-11-23.

### 0.1.3 (2026-11-17)
- Maintenance release (version number only, no visible change).

### 0.1.2 (2026-11-17)
- Plugin page: cards you don't need right now are folded away and show in their header what is set.

### 0.1.1 (2026-11-15)
- The scene finds its plugin right away over HTTPS and in Remote Frame.

### 0.1.0 (2026-11-15)
- First test version: photos start in black and white and slowly turn to colour.
