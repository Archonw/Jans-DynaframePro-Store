# Info Alerts Widget

## Changes

### 0.1.13 (2026-12-14)
- Can use the Tankerkönig key from the new Connections plugin (enter it once for all plugins); your own fields here still take priority.
- The settings page shows whether a login comes from Connections, is waiting for your OK there, or how to set it up once.
- Published in the public store on 2026-12-30.

### 0.1.12 (2026-12-13)
- "Where to show" now remembers your choice (ticking a Remote Frame or the main screen was not saved before).

### 0.1.11 (2026-12-13)
- The widget now also shows when the frame has its own overlay setting for landscape or portrait only (before, such a setting hid all widgets); switching the last widget off puts that setting back.
- Works together with the new Widget Placer plugin, which places other plugins' widgets in the same overlay.

### 0.1.10 (2026-12-12)
- New "Where to show": tick the main screen and/or any of your Remote Frames. Each Remote Frame gets its own overlay with only the widgets ticked for it; its overlay from before comes back when no widget is left on it.

### 0.1.9 (2026-12-07)
- If DynaFrame's limit of 3 widgets is reached and one of them belongs to a plugin you disabled, that widget is taken off the frame, so a waiting widget gets its place by itself (within about 5 minutes). Re-enabled, the plugin puts its widget back when there is room.

### 0.1.8 (2026-12-07)
- Checks less often while nothing on the widget changes, which saves processor time; new events still show right away.

### 0.1.7 (2026-12-07)
- "Show now" works while the widget is switched off: it puts the widget on the frame for the set time as a test, then takes it off again. To keep it on the frame, switch it on as before.
- "Try it" works the same way while the widget is switched off (before it only showed in the page preview).
- If 3 widgets are already on the frame (DynaFrame's limit), the page says so and names them.

### 0.1.6 (2026-12-06)
- DynaFrame shows at most 3 widgets at the same time: if 3 are already on, the plugin page now says so and names them, and this widget appears by itself as soon as one of them is switched off.

### 0.1.5 (2026-12-06)
- Fix: after the frame restarts, the widget no longer shows as an empty box until the plugin has started; it stays invisible until it has something to show.

### 0.1.4 (2026-12-06)
- "Show on the frame" is more reliable: the widget checks that DynaFrame really put it into the overlay and tries again if not.

### 0.1.3 (2026-12-06)
- "Show on the frame": the widget stays exactly where you put it, even if another widget is placed there too.

### 0.1.2 (2026-12-06)
- If the frame does not find the widget overlay right away after switching it on, the plugin now keeps trying every 20 seconds by itself instead of showing an error until the next check.
- The place shows just the town (e.g. "Marl") instead of the full street address.
- "Try it" now says why nothing appears when the widget is not on the screen yet.

### 0.1.1 (2026-12-06)
- "Show on the frame" now shares one overlay with the other widgets (football, biathlon, Home Assistant, NFC, photo location): switching one on or off no longer pushes the others off the screen, and widgets no longer sit on top of each other.

### 0.1.0 (2026-12-06)
- First test version: new headlines, DWD weather warnings and cheap fuel as an overlay widget that only appears when something new happens, in four looks (alert card, alert strip, lower third, at a glance), switched on and off in the plugin page, portrait and landscape.
- News: every new headline of tagesschau.de (or BBC, El País, any RSS feed) is shown once for a few seconds; nothing old pops up after adding a feed; word filters.
- Weather warnings for your place from the level you choose, again when one gets worse or begins; red and purple warnings come first, also during quiet hours.
- Fuel: reports when the cheapest price near you drops below your limit or below its own average; takes over the Tankerkönig key of Commuter Cockpit or the Magic Mirror fuel module.
- Place from DynaFrame's location, your own entry or Commuter Cockpit; try every kind on the frame; quiet hours; optional sound.
