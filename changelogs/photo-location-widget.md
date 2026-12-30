# Photo Location Widget

## Changes

### 0.1.13 (2026-12-13)
- "Where to show" now remembers your choice (ticking a Remote Frame or the main screen was not saved before).
- Published in the public store on 2026-12-30.

### 0.1.12 (2026-12-13)
- The widget now also shows when the frame has its own overlay setting for landscape or portrait only (before, such a setting hid all widgets); switching the last widget off puts that setting back.
- Works together with the new Widget Placer plugin, which places other plugins' widgets in the same overlay.

### 0.1.11 (2026-12-12)
- New "Where to show": tick the main screen and/or any of your Remote Frames. Each Remote Frame gets its own overlay with only the widgets ticked for it; its overlay from before comes back when no widget is left on it.

### 0.1.10 (2026-12-07)
- Draws only the map look you use instead of all seven for every photo, which saves a lot of processor time; the other looks are drawn when you open the plugin page.
- Gives memory back to the system after working with big pictures, so the plugin stays smaller over time.

### 0.1.9 (2026-12-07)
- If DynaFrame's limit of 3 widgets is reached and one of them belongs to a plugin you disabled, that widget is taken off the frame, so a waiting widget gets its place by itself (within about 5 minutes). Re-enabled, the plugin puts its widget back when there is room.

### 0.1.8 (2026-12-07)
- "Show now" works while the widget is switched off: it puts the widget on the frame for the set time as a test, then takes it off again. To keep it on the frame, switch it on as before.
- If 3 widgets are already on the frame (DynaFrame's limit), the page says so and names them.

### 0.1.7 (2026-12-06)
- DynaFrame shows at most 3 widgets at the same time: if 3 are already on, the plugin page now says so and names them, and this widget appears by itself as soon as one of them is switched off.

### 0.1.6 (2026-12-06)
- Fix: after the frame restarts, the widget no longer shows as an empty box until the plugin has started; it stays invisible until it has something to show.

### 0.1.5 (2026-12-06)
- "Show on the frame" is more reliable: the widget checks that DynaFrame really put it into the overlay and tries again if not.

### 0.1.4 (2026-12-06)
- The widget sits exactly where you chose it (e.g. top right at the edge), even when another widget uses the same area.
- Long place names no longer run into the lines above and below: the widget shows the town only, or shortens the text.
- Switching on retries by itself if the frame does not find the shared overlay at once.

### 0.1.3 (2026-12-06)
- Shares one overlay ("DynaFrame widgets") with the other widgets: switching this widget on or off no longer removes other widgets from the screen.
- When the last widget is switched off, the overlay that ran before comes back.

### 0.1.2 (2026-12-06)
- Three new looks with their own colours and map: DynaFrame (near-black and warm gold), Gallery (ivory passe-partout, gold hairlines, serif type) and Starship console (rounded colour bars, glowing map, coordinates and log number).
- The map of the chosen look is drawn first, the others right after.

### 0.1.1 (2026-12-06)
- Fixed: the map showed "API key required" squares instead of a map. Maps now come straight from OpenStreetMap (no key needed); maps drawn before are drawn again.

### 0.1.0 (2026-12-06)
- First test version: a small map with a pin over photos that have a GPS position, with the place and when it was ("1 year ago today you were here"), in four looks (Map card, Round map, Place strip, Big map), portrait and landscape.
- Switched on and off in the plugin page, or placed yourself in Overlay Studio.
- Shown for a few seconds or as long as the photo is on screen; all photos with a location, only this day in earlier years or only photos at least a year old; optionally not near home; distance from home.
- Colourful, light or dark map from street to continent; colours for background, frame, first line and pin.
- "Keep photo locations on the frame": no photo position leaves the frame, the frame draws a simple map itself.
