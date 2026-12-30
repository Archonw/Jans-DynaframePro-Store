# Photo Wish

## Changes

### 0.1.2 (2026-12-17)
- Logins: the plugin now takes Immich from DynaFrame's own Shared Settings first (Plugins → Shared Data → My Settings, DynaFrame 2026.12.16 or newer), then from the Connections plugin. A login entered in the plugin itself still wins. The hint below the login fields says where the login comes from.
- Published in the public store on 2026-12-30.

### 0.1.1 (2026-12-14)
- Can use the Immich login from the new Connections plugin (enter it once for all plugins); your own fields here still take priority.
- The login card shows whether the login comes from Connections, is waiting for your OK there, or how to set it up once.

### 0.1.0 (2026-12-14)
- First version: family and guests wish for photos from their phone via the QR code, and the frame shows them for a while.
- Wish for a year (optionally spring, summer, autumn, winter or Christmas), a place, a folder, a person or album from Immich, a free search (with Immich its smart search) or "Surprise me"; the phone shows how many photos match and four of them first.
- Up to 12 photos per wish, spread over the whole match and in the order they were taken; afterwards the playlist from before continues.
- The overlay widget shows who wished what ("Lena wished: Lake Garda 2019"), the progress and the next wish; while nobody wishes anything it shows an invitation with the QR code or nothing.
- Fair queue with a limit per phone, optional PIN and names, "only photos with at least … stars".
- Card, slim bar (with or without QR code) or QR tile, in dark, light or party colours, six positions, three sizes. "Show now" shows the widget for 30 seconds with an example wish, also while it is switched off.
