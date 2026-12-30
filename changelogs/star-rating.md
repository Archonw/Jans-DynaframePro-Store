# Star Rating

## Changes

### 0.1.2 (2026-12-17)
- Logins: the plugin now takes Immich from DynaFrame's own Shared Settings first (Plugins → Shared Data → My Settings, DynaFrame 2026.12.16 or newer), then from the Connections plugin. A login entered in the plugin itself still wins. The hint below the login fields says where the login comes from.
- Published in the public store on 2026-12-30.

### 0.1.1 (2026-12-14)
- Can use the Immich login from the new Connections plugin (enter it once for all plugins); your own fields here still take priority.
- The login card shows whether the login comes from Connections, is waiting for your OK there, or how to set it up once.

### 0.1.0 (2026-12-13)
- First version: shows the stars of the photo on the screen as an overlay widget; family and guests change them from their phone via the QR code.
- The phone page shows the photo on the frame and the last five before it; tap one to five stars or remove them. Changed stars pop on the frame a few seconds later.
- Each tap sets the stars (family) or everyone votes and the average counts (party); optional PIN and names shown on the frame.
- Stars are saved in DynaFrame's media library like the web UI's star button, optionally in an XMP sidecar next to the photo (like StarSwipe) and, for photos from Immich Slideshow, in Immich.
- Slim bar, card with QR code or stars only, in dark, light or black and gold, six positions, three sizes; always, at each new photo or only on changes.
- "Show now" shows the widget for 30 seconds with example stars, also while it is switched off. The plugin page lists the latest changes with Undo.
