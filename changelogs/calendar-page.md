# Calendar Page

<!-- about:start -->
**Current version: 0.1.15** (2026-12-15) · [Report a problem](https://github.com/Archonw/Jans-DynaframePro-Store/issues/new?title=Calendar%20Page)

## What it can do

- Your frame becomes a wall calendar: every month gets a beautiful page with photos from the same month in earlier years (the best one of each year, with the date, the place and how many years ago), the family's appointments from calendar links (Google, Nextcloud, iCloud, Outlook and other iCal/ICS links) or Home Assistant calendars, each in its own colour, birthdays with the person's face from Immich, public holidays worked out on the frame and school holidays from the free OpenHolidays service.
- Today is circled, a "Coming up" list shows the next days.
- On the first of the month, and optionally on birthdays, the new page is shown over your playlist (takeover).
- On the plugin page you choose the look (cream paper, white paper or a dark evening page), country and state, calendars, birthdays and which photos may be used.
- Photos from the whole DynaFrame library, a DynaFrame playlist or an Immich server, with filters.
- Installs the plugin together with its scene.
- Landscape and portrait; English, German or Spanish.

<sub>This part is generated from the store catalog. The changes below are written for every new version.</sub>
<!-- about:end -->

## Changes

### 0.1.15 (2026-12-14)
- The Connections hint now sits below the login fields instead of between them.

### 0.1.14 (2026-12-14)
- Can use the Home Assistant and Immich logins from the new Connections plugin (enter them once for all plugins); your own fields here still take priority.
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

### 0.1.8 (2026-11-21)
- Scene starts its plugin right away after a restart.
- Published in the public store on 2026-11-28.

### 0.1.7 (2026-11-17)
- Maintenance release (version number only, no visible change).

### 0.1.6 (2026-11-17)
- Plugin page: cards you don't need right now are folded away and show in their header what is set.

### 0.1.5 (2026-11-16)
- Picture no longer freezes after a takeover.

### 0.1.4 (2026-11-15)
- The scene no longer stays empty when its data request hangs.

### 0.1.3 (2026-11-15)
- Faster photo scan: no folder walk over the network share when DynaFrame's media database has the photos.

### 0.1.2 (2026-11-15)
- First scan over a network share (NAS) is fast; the scene reaches its plugin through the scene bridge.

### 0.1.1 (2026-11-15)
- Scene reaches its plugin also with DynaFrame's new HTTPS/login.

### 0.1.0 (2026-11-14)
- First test version: a wall calendar page with photos from the same month in earlier years.
