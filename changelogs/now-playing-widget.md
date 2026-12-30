# Now Playing Widget

## Changes

### 0.1.4 (2026-12-17)
- Logins: the plugin now takes Jellyfin and Music Assistant from DynaFrame's own Shared Settings first (Plugins → Shared Data → My Settings, DynaFrame 2026.12.16 or newer), then from the Connections plugin. A login entered in the plugin itself still wins. The hint below the login fields says where the login comes from.
- Published in the public store on 2026-12-30.

### 0.1.3 (2026-12-14)
- Fix: Jellyfin covers and lists work with newer Jellyfin servers that no longer accept the old login header.

### 0.1.2 (2026-12-14)
- The Connections hint now sits below the login fields instead of between them.

### 0.1.1 (2026-12-14)
- Can use the Music Assistant, Jellyfin and Spotify logins from the new Connections plugin (enter them once for all plugins); your own fields here still take priority.
- The login cards show whether the login comes from Connections, is waiting for your OK there, or how to set it up once.

### 0.1.0 (2026-12-13)
- First version: cover, title, artist, album and progress of what is playing, as an overlay widget over your photos, only while something plays.
- Sources: Music Assistant, Jellyfin (music, optionally films and episodes with their poster), Spotify on this frame (Playlist Music) and your Spotify account.
- Four looks (Card, Vinyl, Big cover, Strip) on glass, dark, light or no background; accent colour from the cover or your own.
- Pause sign while paused, hidden after a time you choose; "Show now" works while switched off, with an example song if nothing plays.
