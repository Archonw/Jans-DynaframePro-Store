# Living Planet

<!-- about:start -->
**Current version: 0.1.9** (2026-12-15) · [Report a problem](https://github.com/Archonw/Jans-DynaframePro-Store/issues/new?title=Living%20Planet)

## What it can do

- A live 3D globe of everything happening on Earth right now.
- Real aircraft from the OpenSky Network fly on with their course and speed, ships report via AIS (AISStream.io with a free key, Norway, the Baltic Sea, AISHub or your own receiver), lightning flashes live from Blitzortung.org, earthquakes of the last 24 hours pulse by magnitude (USGS), the ISS circles on its real orbit, and live satellite clouds drift over a globe with real day and night, city lights and sun glint on the oceans.
- Your own photos join in: every place you took photos glows as a light, prints of your photos hang around the globe connected to their place, and a card shows a photo from a place where the sun is just rising or setting.
- The camera tours from event to event with a label at each stop (home, the ISS, the biggest thunderstorm, your photo places, the sunset line, the strongest earthquake, the busiest sky), follows the sunset or turns slowly.
- Photos from the whole DynaFrame library, a DynaFrame playlist or an Immich server, with filters; only photos with GPS appear.
- Layers, camera, home, 3D quality (light for a Raspberry Pi), clock, numbers and legend on the plugin page.
- Installs the plugin together with its scene.
- Landscape and portrait; English, German or Spanish.

<sub>This part is generated from the store catalog. The changes below are written for every new version.</sub>
<!-- about:end -->

## Changes

### 0.1.9 (2026-12-14)
- Can use the OpenSky and aisstream.io keys from the new Connections plugin (enter them once for all plugins); your own fields here still take priority.
- The settings page shows whether a login comes from Connections, is waiting for your OK there, or how to set it up once.

### 0.1.8 (2026-12-14)
- Can use the Immich login from the new Connections plugin (enter it once for all plugins); your own fields here still take priority.
- The login card shows whether the login comes from Connections, is waiting for your OK there, or how to set it up once.

### 0.1.7 (2026-12-07)
- Gives memory back to the system after working with big pictures, so the plugin stays smaller over time.

### 0.1.6 (2026-12-07)
- Uses less memory while reading your photo library, and keeps its previous photo list if DynaFrame stops answering halfway through.
- Checks every 2 minutes instead of every minute whether playlists of turned-off plugins need to be put away, which takes load off DynaFrame.

### 0.1.5 (2026-12-06)
- Playlists of turned-off plugins are also removed when the plugin is still installed in an older version, and the plugin keeps its "A playlist for it" setting when they come back.

### 0.1.4 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off now disappear from the playlist list and come back with the same name and settings when the plugin is turned on again (playlists in your Quick Mix are only switched off).

### 0.1.3 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off are switched off until that plugin is turned on again; playlists you switched off yourself stay off.

### 0.1.2 (2026-11-26)
- Privacy switch "Keep photo locations on the frame": no place lookups on the internet when it is on.

### 0.1.1 (2026-11-22)
- Size of the prints selectable.

### 0.1.0 (2026-11-21)
- First test version.
