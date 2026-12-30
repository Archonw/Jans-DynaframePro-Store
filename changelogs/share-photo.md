# Share Photo

## Changes

### 0.1.6 (2026-12-17)
- Logins: the plugin now takes Immich and WebDAV from DynaFrame's own Shared Settings first (Plugins → Shared Data → My Settings, DynaFrame 2026.12.16 or newer), then from the Connections plugin. A login entered in the plugin itself still wins. The hint below the login fields says where the login comes from.
- Published in the public store on 2026-12-30.

### 0.1.5 (2026-12-15)
- "Remove the location" now also leaves the place name off the phone page, the postcard (it then shows the date large) and the widget's card and gallery label, not only the GPS data in the file.

### 0.1.4 (2026-12-15)
- Fixes "not compatible" when installing 0.1.3: the new gallery label look was not fully declared in the package.

### 0.1.3 (2026-12-15)
- Photographer and gallery mode: upload your own logo on the plugin page; a white background can be made see-through by itself.
- Your logo shows next to the QR code on the widget (a dark logo is drawn light on dark widgets), on the phone page with your studio name and a second line, on postcards and on the printable table card.
- New look "Gallery label": a museum-style label with logo, name, second line and the photo's date and place, plus the new colour theme "Ivory".
- Own headline and second line for the widget instead of "Take this photo home".
- Optional watermark in every downloaded photo (single photos, ZIP, postcards, photos sent to another frame): logo, text or both, four positions, size, opacity and logo colour, with a live preview on the plugin page. The photo on the frame and your files stay untouched.
- The phone page says when a photo carries a watermark.

### 0.1.2 (2026-12-14)
- Can use the Immich and WebDAV logins from the new Connections plugin (enter them once for all plugins); your own fields here still take priority.
- The login card shows whether the login comes from Connections, is waiting for your OK there, or how to set it up once.

### 0.1.1 (2026-12-14)
- "As a postcard": the photo on cream paper with place and date in large type (optional own line), ready to send on.
- "Select several": tick photos in "Just shown" and save them at once as a ZIP.
- "Send to a frame": send the photo to another DynaFrame in the WLAN that runs Share Photo; frames are found by themselves or entered on the plugin page.
- New card "Photos from other frames": take photos from other frames (off by default), optional PIN, show a received photo at once for a few minutes; received photos stay in the library (folder Share Photo).
- Printable A6 card (PDF or PNG) with the QR code, three steps and optionally the Wi-Fi name, for the party table.

### 0.1.0 (2026-12-14)
- First version: a small QR code over the photo on the screen; scanning it opens a page on the phone (same WLAN) to save exactly this photo in full resolution.
- The phone page also shows the photos shown just before it (up to 20, default 10), each with "Save photo" and "Open full size".
- Originals come from the folder on the frame, from Immich for photos from Immich Slideshow, or from WebDAV; otherwise DynaFrame's largest preview, and the page says so.
- The location (GPS) is removed by default before a photo leaves the frame; JPEGs keep their full quality. Optional size limit (4K or 2048 px), PIN and limit per phone.
- QR tile, bar or card with date and place, in dark, light or black and gold, six positions, three sizes; always or only at the start of each photo. "Where to show" for the main screen and Remote Frames.
- "Show now" shows the widget for 30 seconds, also while it is switched off. The plugin page shows what phones get for the photo on the screen and the latest photos taken.
