# Music Quiz

<!-- about:start -->
**Current version: 0.1.13** (2026-12-15) · [Report a problem](https://github.com/Archonw/Jans-DynaframePro-Store/issues/new?title=Music%20Quiz)

## What it can do

- A music guessing game for the whole room.
- The frame plays short song clips through Music Assistant or Spotify, and everyone guesses on their phone what year the song is from and who sings it (pick from four, or type it for the harder game).
- Scan the QR code, no app needed.
- While the clip plays the TV shows a pixelated cover that slowly gets sharper; then the answer with cover, year, title and everyone's points, and a final score after each game.
- Theme rounds: the 60s to the 2020s, kids' songs, Christmas songs, your most played songs and up to four of your own playlists; players vote for the next theme in the lobby.
- Release years are checked at MusicBrainz, so remasters and best-of albums do not give the wrong year.
- A connections card on the settings page shows whether Music Assistant, Spotify and MusicBrainz are reachable.
- Opens on its own from a phone with 'Allow takeover'.
- Phones connect on port 8175.
- Installs the plugin together with its scene.
- English, German or Spanish.

<sub>This part is generated from the store catalog. The changes below are written for every new version.</sub>
<!-- about:end -->

## Changes

### 0.1.13 (2026-12-14)
- The Connections hint now sits below the login fields instead of between them.

### 0.1.12 (2026-12-14)
- Can use the Music Assistant and Spotify logins from the new Connections plugin (enter them once for all plugins); your own fields here still take priority.
- The login cards show whether the login comes from Connections, is waiting for your OK there, or how to set it up once.

### 0.1.11 (2026-12-07)
- Gives memory back to the system after working with big pictures, so the plugin stays smaller over time.

### 0.1.10 (2026-12-07)
- Uses less processor time while the game is not on screen.
- Checks every 2 minutes instead of every minute whether playlists of turned-off plugins need to be put away, which takes load off DynaFrame.

### 0.1.9 (2026-12-06)
- Playlists of turned-off plugins are also removed when the plugin is still installed in an older version, and the plugin keeps its "A playlist for it" setting when they come back.

### 0.1.8 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off now disappear from the playlist list and come back with the same name and settings when the plugin is turned on again (playlists in your Quick Mix are only switched off).

### 0.1.7 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off are switched off until that plugin is turned on again; playlists you switched off yourself stay off.

### 0.1.6 (2026-11-28)
- Year in Review: optional cards for clusterflux's Year in Review plugin (switch "Share with Year in Review", off by default).

### 0.1.5 (2026-11-21)
- Scene starts its plugin right away after a restart.

### 0.1.4 (2026-11-17)
- Maintenance release (version number only, no visible change).

### 0.1.3 (2026-11-17)
- Plugin page: cards you don't need right now are folded away and show in their header what is set.

### 0.1.2 (2026-11-16)
- Picture no longer freezes after a takeover.

### 0.1.1 (2026-11-15)
- Scene reaches its plugin also with DynaFrame's new HTTPS/login.

### 0.1.0 (2026-11-14)
- First test version: guess the year and artist of song clips on your phone.
