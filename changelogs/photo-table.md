# Photo Table

<!-- about:start -->
**Current version: 0.1.11** (2026-12-15) · [Report a problem](https://github.com/Archonw/Jans-DynaframePro-Store/issues/new?title=Photo%20Table)

## What it can do

- Lots of your photos lie scattered on a table as prints.
- The whole table swings far around, sometimes more, sometimes less, to the left and to the right, and every time it stops you see a whole new part of the table with new photos, with one large photo lying on top in the middle, sometimes straighter, sometimes more tilted, while the photos underneath lie every which way.
- Choose a wooden table, linen or a dark table, white borders or instant-photo frames with month, year and place in handwriting, the print size, how close the prints lie, the pause between turns, how far and which way it turns.
- Photos come from the whole DynaFrame library, chosen folders or playlists, or an Immich server, with the same filters as Photo Mosaic.
- Drawn on the graphics chip and only while the table turns, so it stays light on a Pi 4.
- Installs the plugin together with its scene.
- English, German or Spanish.
- Inspired by Geektoolkit.

<sub>This part is generated from the store catalog. The changes below are written for every new version.</sub>
<!-- about:end -->

## Changes

### 0.1.11 (2026-12-14)
- Can use the Immich and WebDAV logins from the new Connections plugin (enter them once for all plugins); your own fields here still take priority.
- The login card shows whether the login comes from Connections, is waiting for your OK there, or how to set it up once.

### 0.1.10 (2026-12-07)
- Gives memory back to the system after working with big pictures, so the plugin stays smaller over time.

### 0.1.9 (2026-12-07)
- Uses less memory while reading your photo library, and keeps its previous photo list if DynaFrame stops answering halfway through.
- Checks every 2 minutes instead of every minute whether playlists of turned-off plugins need to be put away, which takes load off DynaFrame.

### 0.1.8 (2026-12-06)
- Playlists of turned-off plugins are also removed when the plugin is still installed in an older version, and the plugin keeps its "A playlist for it" setting when they come back.

### 0.1.7 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off now disappear from the playlist list and come back with the same name and settings when the plugin is turned on again (playlists in your Quick Mix are only switched off).

### 0.1.6 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off are switched off until that plugin is turned on again; playlists you switched off yourself stay off.

### 0.1.5 (2026-11-21)
- Scene starts its plugin right away after a restart.

### 0.1.4 (2026-11-20)
- Folder list on the plugin page with short names, works well on a phone.

### 0.1.3 (2026-11-17)
- Note "Inspired by Geektoolkit" in the descriptions.
- Published in the public store on 2026-11-18.

### 0.1.2 (2026-11-17)
- Photos lie criss-cross; the top photo sometimes straighter, sometimes more tilted.

### 0.1.1 (2026-11-17)
- Every turn ends on a big photo on top; more and livelier turns.

### 0.1.0 (2026-11-17)
- First test version: photos scattered on a table that turns left and right.
