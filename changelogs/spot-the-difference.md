# Spot the Difference

<!-- about:start -->
**Current version: 0.1.13** (2026-12-19) · [Report a problem](https://github.com/Archonw/Jans-DynaframePro-Store/issues/new?title=Spot%20the%20Difference)

## What it can do

- Spot the difference with your own photos.
- The screen shows a photo twice side by side, and in the right copy the frame has changed a few small things: something gets a different colour, is mirrored, gets bigger, appears twice, is retouched away, or gets lighter or darker.
- Players join with their phone (scan the QR code on the screen, no app needed) and tap the differences on their phone, with a magnifier to aim.
- Whoever finds all of them first wins the round; points for every find, a speed bonus and a weekly leaderboard.
- If it gets stuck, a spotlight gives a hint, and at the end yellow circles and a slow before/after fade reveal everything.
- No AI and no subscription: the changes are made with classic image editing right on the frame, and every change is checked to be visible. 3 to 9 differences, three difficulty levels.
- Plays inside your normal slideshow (the plugin briefly takes over the screen with exactly the photo that was showing; needs 'Allow takeover') or as its own playlist with photos from the DynaFrame library (filters for stars, dates, camera and more), a playlist, folders or an Immich server.
- Phones join on port 8150.
- Installs the plugin together with its scene.
- English, German or Spanish.

<sub>This part is generated from the store catalog. The changes below are written for every new version.</sub>
<!-- about:end -->

## Changes

### 0.1.13 (2026-12-17)
- Logins: the plugin now takes Immich from DynaFrame's own Shared Settings first (Plugins → Shared Data → My Settings, DynaFrame 2026.12.16 or newer), then from the Connections plugin. A login entered in the plugin itself still wins. The hint below the login fields says where the login comes from.
- Published in the public store on 2026-12-19.

### 0.1.12 (2026-12-14)
- Can use the Immich login from the new Connections plugin (enter it once for all plugins); your own fields here still take priority.
- The login card shows whether the login comes from Connections, is waiting for your OK there, or how to set it up once.

### 0.1.11 (2026-12-07)
- Gives memory back to the system after working with big pictures, so the plugin stays smaller over time.

### 0.1.10 (2026-12-07)
- Uses less memory while reading your photo library, and keeps its previous photo list if DynaFrame stops answering halfway through.
- Uses less processor time while the game is not on screen.
- Checks every 2 minutes instead of every minute whether playlists of turned-off plugins need to be put away, which takes load off DynaFrame.

### 0.1.9 (2026-12-06)
- Playlists of turned-off plugins are also removed when the plugin is still installed in an older version, and the plugin keeps its "A playlist for it" setting when they come back.

### 0.1.8 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off now disappear from the playlist list and come back with the same name and settings when the plugin is turned on again (playlists in your Quick Mix are only switched off).

### 0.1.7 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off are switched off until that plugin is turned on again; playlists you switched off yourself stay off.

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
- First test version: spot the difference with your own photos, without AI.
