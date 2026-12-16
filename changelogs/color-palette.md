# Color Palette

<!-- about:start -->
**Current version: 0.1.10** (2026-12-16) · [Report a problem](https://github.com/Archonw/Jans-DynaframePro-Store/issues/new?title=Color%20Palette)

## What it can do

- Your photos with their five colours.
- For every photo the plugin picks five colours that match it (colours that cover a lot of the photo and clearly differ, so a beach photo gets sand, sea, sky and the dark green of the trees) and the scene shows them next to the photo: as colour cards with hex codes like a designer's palette, as thin lines or dots at the edge, as graphic areas that fill the screen together with the photo, or as a colour frame of bands around it, or changing with every photo.
- Choose 3 to 8 colours, their order, hex or RGB codes, sizes by share, light paper, dark or a colour from the photo as background, and the date taken.
- Photos from a DynaFrame playlist, the whole DynaFrame library or an Immich server, with filters.
- Each photo is prepared in the size of the screen while the previous one is shown, so it stays smooth on a Pi 4.
- Installs the plugin together with its scene.
- Landscape and portrait; English, German or Spanish.

<sub>This part is generated from the store catalog. The changes below are written for every new version.</sub>
<!-- about:end -->

## Changes

### 0.1.10 (2026-12-14)
- Can use the Immich and WebDAV logins from the new Connections plugin (enter them once for all plugins); your own fields here still take priority.
- The login card shows whether the login comes from Connections, is waiting for your OK there, or how to set it up once.
- Published in the public store on 2026-12-16.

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

### 0.1.3 (2026-11-17)
- Maintenance release (version number only, no visible change).

### 0.1.2 (2026-11-17)
- Plugin page: cards you don't need right now are folded away and show in their header what is set.

### 0.1.1 (2026-11-15)
- The scene finds its plugin right away over HTTPS; WebDAV originals.

### 0.1.0 (2026-11-15)
- First test version: photos with their five colours (colour cards, lines, dots, areas, colour frame).
