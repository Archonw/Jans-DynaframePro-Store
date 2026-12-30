# NFC Tag Widget

## Changes

### 0.1.20 (2026-12-24)
- Fix: a tag with your own name lost its "on/off" line when Home Assistant only knew it as "Tag …"; it now shows what it does (and "now on/off") below your name.
- Fix: automations that pick their devices with a template no longer show the template as a device name; the device is taken from the automation's variables.
- Published in the public store on 2026-12-30.

### 0.1.19 (2026-12-24)
- On/off tags whose Home Assistant automation picks "turn on" or "turn off" with a template (for example switch.turn_{{ target }}) are recognised as on/off too, with "now on/off" after the scan.

### 0.1.18 (2026-12-24)
- On/off tags whose Home Assistant automation uses "if on, turn off, else turn on" are recognised too: the widget says "on/off" and, a moment after the scan, whether it is now on or off.

### 0.1.17 (2026-12-24)
- For tags used in Home Assistant automations, the widget now says what the tag really does instead of only the automation's name: "Plays on Kitchen", "Playlist “Dynaframe's Magic Mirror”", "Kitchen screen on/off".
- On/off tags: a moment after the scan the widget shows the result, e.g. "Kitchen screen: now off".
- Tags that Home Assistant only knows as "Tag 448FE9EB" get a name from what they do.
- Switched-off Home Assistant automations are no longer counted.

### 0.1.16 (2026-12-17)
- Logins: the plugin now takes Home Assistant from DynaFrame's own Shared Settings first (Plugins → Shared Data → My Settings, DynaFrame 2026.12.16 or newer), then from the Connections plugin. A login entered in the plugin itself still wins. The hint below the login fields says where the login comes from.

### 0.1.15 (2026-12-14)
- The Connections hint now sits below the login fields instead of between them.

### 0.1.14 (2026-12-14)
- Can use the Home Assistant login from the new Connections plugin (enter it once for all plugins); your own fields here still take priority.
- The login card shows whether the login comes from Connections, is waiting for your OK there, or how to set it up once.

### 0.1.13 (2026-12-14)
- Shares the last scan as DynaFrame Shared Data (needs DynaFrame from 14 Dec 2026): tag name, tag ID, what it starts, time, reader and scans today. Test scans and hidden tags stay out. Other widgets, scenes and automations can use them, and under Plugins > Shared Data you can send them to Home Assistant.
- Fix: when placed on a Remote Frame, the widget no longer copies other widgets there and can always be switched off again.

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
- "Show" on a tag and "Try it" work the same way while the widget is switched off.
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
- Shares one overlay with the other widgets instead of replacing it: switching a widget on or off no longer removes the others.
- If the widget would lie on top of another widget, it moves below (or above) it.

### 0.1.1 (2026-12-06)
- Fix: "Show on the frame" failed with "Overlay design was not found", so the widget did not appear on a scan.

### 0.1.0 (2026-12-06)
- First test version: shows which NFC tag was just held to the frame's reader and what it starts, as an overlay widget in three looks (tag card, tag strip, tag badge), switched on and off in the plugin page, portrait and landscape.
- Names every tag by itself from your DynaFrame NFC automations and, optionally, from Home Assistant tags and the automations that start on them; no tag ids to type.
- New tags appear on the plugin page as soon as they are scanned; each tag can get its own name and icon or be hidden.
- Optional sound on a scan (blip, chime, rise or your own).
