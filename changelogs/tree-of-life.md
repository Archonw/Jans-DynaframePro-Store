# Tree of Life

<!-- about:start -->
**Current version: 0.1.15** (2026-12-18) · [Report a problem](https://github.com/Archonw/Jans-DynaframePro-Store/issues/new?title=Tree%20of%20Life)

## What it can do

- Your photos as a growing tree: the trunk climbs through the years, every year is a branch and every photo a leaf in that photo's own colour.
- Along a branch the year runs outwards, one twig per month; trips (several days in a row far away from home, found via the GPS of your photos) get their own, especially dense twigs.
- The tree grows slowly, sways a little in the wind, and now and then a leaf falls and opens as the full photo with its date, place, rating and trip; afterwards it lies on the ground and a new leaf grows back.
- Evening (dark) or paper (light) look.
- Photos come from the whole DynaFrame library, chosen folders or playlists, or an Immich server, with the same filters as Photo Mosaic.
- Installs the plugin together with its scene.
- English, German or Spanish.
- The tree keeps growing while you are away: come back later or open it on another device and it is as far grown as it would be (a new tree grows once a day).

<sub>This part is generated from the store catalog. The changes below are written for every new version.</sub>
<!-- about:end -->

## Changes

### 0.1.15 (2026-12-17)
- Logins: the plugin now takes Immich and WebDAV from DynaFrame's own Shared Settings first (Plugins → Shared Data → My Settings, DynaFrame 2026.12.16 or newer), then from the Connections plugin. A login entered in the plugin itself still wins. The hint below the login fields says where the login comes from.
- Published in the public store on 2026-12-18.

### 0.1.14 (2026-12-14)
- Can use the Immich and WebDAV logins from the new Connections plugin (enter them once for all plugins); your own fields here still take priority.
- The login card shows whether the login comes from Connections, is waiting for your OK there, or how to set it up once.

### 0.1.13 (2026-12-07)
- Gives memory back to the system after working with big pictures, so the plugin stays smaller over time.

### 0.1.12 (2026-12-07)
- Uses less memory while reading your photo library, and keeps its previous photo list if DynaFrame stops answering halfway through.
- Checks every 2 minutes instead of every minute whether playlists of turned-off plugins need to be put away, which takes load off DynaFrame.

### 0.1.11 (2026-12-06)
- Playlists of turned-off plugins are also removed when the plugin is still installed in an older version, and the plugin keeps its "A playlist for it" setting when they come back.

### 0.1.10 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off now disappear from the playlist list and come back with the same name and settings when the plugin is turned on again (playlists in your Quick Mix are only switched off).

### 0.1.9 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off are switched off until that plugin is turned on again; playlists you switched off yourself stay off.

### 0.1.8 (2026-11-29)
- The scene carries on where it left off instead of starting over.

### 0.1.7 (2026-11-21)
- Scene starts its plugin right away after a restart.

### 0.1.6 (2026-11-20)
- Folder list on the plugin page with short names, works well on a phone.

### 0.1.5 (2026-11-17)
- Maintenance release (version number only, no visible change).

### 0.1.4 (2026-11-17)
- Plugin page: cards you don't need right now are folded away and show in their header what is set.

### 0.1.3 (2026-11-15)
- Faster photo scan: no folder walk over the network share when DynaFrame's media database has the photos.

### 0.1.2 (2026-11-15)
- Scene reaches its plugin also with DynaFrame's new HTTPS/login.

### 0.1.1 (2026-11-13)
- Gnarled, irregular tree.

### 0.1.0 (2026-11-13)
- First test version: photos as a growing tree (years as branches, photos as leaves, trips as dense twigs).
