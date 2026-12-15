# Playlist Music

<!-- about:start -->
**Current version: 0.2.8** (2026-12-15) · [Report a problem](https://github.com/Archonw/Jans-DynaframePro-Store/issues/new?title=Playlist%20Music)

## What it can do

- Plays music while certain playlists are running, each playlist with its own music: internet radio, your own stream (e.g. SHOUTcast), Jellyfin, a folder on the frame, Spotify (Premium; the frame becomes a Spotify Connect speaker, pairing by code, no developer key) or Music Assistant (e.g. YouTube Music), or music from the time of the photos (the next ones in the real order, also when shuffled, or the last ones): radio from that decade, your own songs from those years (Jellyfin, Spotify liked songs) or a matching hits playlist.
- Plays on the frame or on another speaker (Spotify Connect devices, Music Assistant speakers such as Sonos).
- Fades in and out or keeps playing, pauses or gets quieter for videos and when another plugin shows something, doesn't start if music is already playing, only at the times you choose.
- German, English or Spanish.

<sub>This part is generated from the store catalog. The changes below are written for every new version.</sub>
<!-- about:end -->

## Changes

### 0.2.8 (2026-12-14)
- Fix: Jellyfin covers and lists work with newer Jellyfin servers that no longer accept the old login header.

### 0.2.7 (2026-12-14)
- The Connections hint now sits below the login fields instead of between them.

### 0.2.6 (2026-12-14)
- Can use the Music Assistant and Jellyfin logins from the new Connections plugin (enter them once for all plugins); your own fields here still take priority.
- The login cards show whether the login comes from Connections, is waiting for your OK there, or how to set it up once.

### 0.2.5 (2026-12-07)
- Gives memory back to the system after working with big pictures, so the plugin stays smaller over time.

### 0.2.4 (2026-11-28)
- Year in Review: optional cards for clusterflux's Year in Review plugin (switch "Share with Year in Review", off by default).

### 0.2.3 (2026-11-12)
- English plugin name in every language.

### 0.2.2 (2026-11-12)
- Hint for SHOUTcast stations when you enter your own stream address.

### 0.2.1 (2026-11-12)
- Music from the time of the photos looks at the next photos (also with shuffle).

### 0.2.0 (2026-11-12)
- Music from the time of the photos (radio, Jellyfin, Spotify, Music Assistant).

### 0.1.1 (2026-11-12)
- Spotify (go-librespot) starts reliably.
- Published in the public store on 2026-11-12.

### 0.1.0 (2026-11-12)
- First test version: music per playlist (radio, stream, Jellyfin, folder, Spotify, Music Assistant).
