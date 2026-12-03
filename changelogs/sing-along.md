# Sing-along

<!-- about:start -->
**Current version: 0.1.8** (2026-11-28) · [Report a problem](https://github.com/Archonw/Jans-DynaframePro-Store/issues/new?title=Sing-along)

## What it can do

- Karaoke on the side: while music plays via Music Assistant, Spotify or Jellyfin, the frame shows the lyrics line by line in time with the song, with the album cover and the song's progress.
- The current line lights up from left to right like in a karaoke bar, instrumental breaks show three dots that count down to the next line.
- By itself it slides in over your photos while a song with lyrics plays and hands the screen back when the music stops (with 'Allow takeover'), or it plays in its own Sing-along playlist.
- Lyrics come from LRCLIB, a free collection of synced lyrics without account or key; songs found once are remembered on the frame.
- Music Assistant and Jellyfin are read from your own servers (settings are taken over from Playlist Music or Jellyfin Now Playing if they have them), Spotify either from Playlist Music on this frame without any setup or from your Spotify account with your own free Spotify app.
- Three layouts, three text sizes and an offset for speakers with delay.
- A connections card shows whether LRCLIB and the music sources can be reached.
- Allow lrclib.net in a Pi-hole.
- Installs the plugin together with its scene.
- English, German or Spanish.

<sub>This part is generated from the store catalog. The changes below are written for every new version.</sub>
<!-- about:end -->

## Changes

### 0.1.8 (2026-11-28)
- Year in Review: optional cards for clusterflux's Year in Review plugin (switch "Share with Year in Review", off by default).

### 0.1.7 (2026-11-21)
- Scene starts its plugin right away after a restart.

### 0.1.6 (2026-11-17)
- Maintenance release (version number only, no visible change).

### 0.1.5 (2026-11-17)
- Plugin page: cards you don't need right now are folded away and show in their header what is set.

### 0.1.4 (2026-11-16)
- Picture no longer freezes after a takeover.

### 0.1.3 (2026-11-16)
- Language can be changed again.

### 0.1.2 (2026-11-15)
- Karaoke colour runs line by line on wrapped lines.
- Published in the public store on 2026-11-15.

### 0.1.1 (2026-11-15)
- Scene reaches its plugin also with DynaFrame's new HTTPS/login.

### 0.1.0 (2026-11-14)
- First test version: song lyrics from LRCLIB in time with the music (Music Assistant, Spotify, Jellyfin).
