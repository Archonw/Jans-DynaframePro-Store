# Contact Sheet

<!-- about:start -->
**Current version: 0.1.13** (2026-12-15) · [Report a problem](https://github.com/Archonw/Jans-DynaframePro-Store/issues/new?title=Contact%20Sheet)

## What it can do

- Your photos on an endless analogue film strip, running sideways or from top to bottom: 35 mm frames with sprocket holes, small frame numbers and subtle edge printing with date and place.
- The strip stops on a photo for a few seconds (if you like, a red grease pencil marks it, with 15 different strokes and changing doodles such as stars, hearts, ticks or a quick word, so it never looks the same twice), then starts slowly and often spools a long way at full speed, smeared by motion blur, before it brakes and stops on the next photo; sometimes it moves just one frame on.
- On a light table, contact sheet paper, a wooden table or a dark surface, in colour or black and white, with film grain.
- Portrait photos are cropped or turned into the frame like on real film.
- Photos come from the whole DynaFrame library, chosen folders or playlists, or an Immich server, with the same filters as Photo Mosaic.
- Drawn on the graphics chip and only while the strip moves, so it stays light on a Pi 4.
- Installs the plugin together with its scene.
- English, German or Spanish.

<sub>This part is generated from the store catalog. The changes below are written for every new version.</sub>
<!-- about:end -->

## Changes

### 0.1.13 (2026-12-14)
- Can use the Immich and WebDAV logins from the new Connections plugin (enter them once for all plugins); your own fields here still take priority.
- The login card shows whether the login comes from Connections, is waiting for your OK there, or how to set it up once.

### 0.1.12 (2026-12-07)
- Gives memory back to the system after working with big pictures, so the plugin stays smaller over time.

### 0.1.11 (2026-12-07)
- Uses less memory while reading your photo library, and keeps its previous photo list if DynaFrame stops answering halfway through.
- Checks every 2 minutes instead of every minute whether playlists of turned-off plugins need to be put away, which takes load off DynaFrame.

### 0.1.10 (2026-12-06)
- Playlists of turned-off plugins are also removed when the plugin is still installed in an older version, and the plugin keeps its "A playlist for it" setting when they come back.

### 0.1.9 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off now disappear from the playlist list and come back with the same name and settings when the plugin is turned on again (playlists in your Quick Mix are only switched off).

### 0.1.8 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off are switched off until that plugin is turned on again; playlists you switched off yourself stay off.

### 0.1.7 (2026-11-22)
- More robust during short outages.

### 0.1.6 (2026-11-21)
- Starts its plugin right away after a restart.

### 0.1.5 (2026-11-20)
- Folder list on the plugin page with short names, works well on a phone.

### 0.1.4 (2026-11-17)
- Maintenance release (version number only, no visible change).

### 0.1.3 (2026-11-17)
- Plugin page: cards you don't need right now are folded away and show in their header what is set.

### 0.1.2 (2026-11-16)
- Film strip can also run vertically (top to bottom); 15 changing grease-pencil marks, 11 symbols and handwritten words.

### 0.1.1 (2026-11-16)
- More travel: often fast-forwards 10 to 30 photos at full speed with strong motion blur.
- Published in the public store on 2026-11-16.

### 0.1.0 (2026-11-15)
- First test version: photos on an endless film strip that stops, starts with motion blur and brakes at the next photo.
