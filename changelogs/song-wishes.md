# Song Wishes

## Changes

### 0.1.4 (2026-12-17)
- Logins: the plugin now takes Jellyfin and Music Assistant from DynaFrame's own Shared Settings first (Plugins → Shared Data → My Settings, DynaFrame 2026.12.16 or newer), then from the Connections plugin. A login entered in the plugin itself still wins. The hint below the login fields says where the login comes from.
- Published in the public store on 2026-12-30.

### 0.1.3 (2026-12-14)
- Fix: Jellyfin covers and lists work with newer Jellyfin servers that no longer accept the old login header.

### 0.1.2 (2026-12-14)
- The Connections hint now sits below the login fields instead of between them.

### 0.1.1 (2026-12-14)
- Can use the Music Assistant, Spotify and Jellyfin logins from the new Connections plugin (enter them once for all plugins); your own fields here still take priority.
- The login cards show whether the login comes from Connections, is waiting for your OK there, or how to set it up once.
- Widget placement on Remote Frames is more reliable.

### 0.1.0 (2026-12-13)
- First version: party guests scan the QR code, search a song on their phone and wish it; the widget shows the QR code, the wish playing now, the next ones and who wished them.
- Wishes play one after another right after the current song, without replacing your playlist; fair order per guest, a limit per guest, the same song again counts as +1.
- Plays through Music Assistant, a Spotify account (Spotify Connect) or Jellyfin.
- Four looks (Card, List, QR code, Strip) on party, dark, light or no background; "Show now" works while switched off, with example wishes while the list is empty.
- Plugin page: see the whole list, move a wish to the front, remove it, pause wishes, clear the list.
