# Home Assistant Widget

## Changes

### 0.1.17 (2026-12-20)
- Fix: with the Home Assistant login from DynaFrame's My Settings or from the Connections plugin (address and token on the page left empty), the list "What the widget shows" stayed empty and said "Connect Home Assistant first". It now loads as soon as the widget is connected.
- Doorbells with a real doorbell event (for example UniFi Protect): the other switches and sensors of the same device (status light, "is dark" ...) are no longer listed as doorbells. If the device carries the "DynaFrame" label they appear under "More with the label DynaFrame", unticked.

### 0.1.16 (2026-12-17)
- Published in the public store on 2026-12-20.
- Logins: the plugin now takes Home Assistant from DynaFrame's own Shared Settings first (Plugins → Shared Data → My Settings, DynaFrame 2026.12.16 or newer), then from the Connections plugin. A login entered in the plugin itself still wins. The hint below the login fields says where the login comes from.

### 0.1.15 (2026-12-14)
- Can use the Home Assistant login from the new Connections plugin: leave address and token empty and allow the widget on the Connections page.
- Fix: when placed on a Remote Frame, the widget no longer copies other widgets there and can always be switched off again.

### 0.1.14 (2026-12-13)
- "Where to show" now remembers your choice (ticking a Remote Frame or the main screen was not saved before).

### 0.1.13 (2026-12-13)
- The widget now also shows when the frame has its own overlay setting for landscape or portrait only (before, such a setting hid all widgets); switching the last widget off puts that setting back.
- Works together with the new Widget Placer plugin, which places other plugins' widgets in the same overlay.

### 0.1.12 (2026-12-12)
- New "Where to show": tick the main screen and/or any of your Remote Frames. Each Remote Frame gets its own overlay with only the widgets ticked for it; its overlay from before comes back when no widget is left on it.

### 0.1.11 (2026-12-09)
- Fix: lists with a choice such as DynaFrame's playlist selection are no longer offered (and ticked) as washing machines; only appliances that report a running and a finished programme count.

### 0.1.10 (2026-12-07)
- Gives memory back to the system after working with big pictures, so the plugin stays smaller over time.

### 0.1.9 (2026-12-07)
- If DynaFrame's limit of 3 widgets is reached and one of them belongs to a plugin you disabled, that widget is taken off the frame, so a waiting widget gets its place by itself (within about 5 minutes). Re-enabled, the plugin puts its widget back when there is room.

### 0.1.8 (2026-12-07)
- Checks less often while nothing on the widget changes, which saves processor time; new events still show right away.

### 0.1.7 (2026-12-07)
- "Show now" works while the widget is switched off: it puts the widget on the frame for the set time as a test, then takes it off again. To keep it on the frame, switch it on as before.
- "Try it" works the same way while the widget is switched off.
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
- Shares one overlay with the other widgets: switching it on or off no longer removes other widgets from the screen, and widgets no longer sit on top of each other.

### 0.1.1 (2026-12-06)
- Fix: "Show on the frame" now finds its overlay and puts the widget on the screen.

### 0.1.0 (2026-12-06)
- First test version: events from Home Assistant as an overlay widget in four looks (event card, camera card, event strip, house status), switched on and off in the plugin page, portrait and landscape.
- Finds doorbells (with camera), windows and doors, washing machine/dryer/dishwasher (power or programme), parcels (Mail and Packages, 17TRACK), CO2, smoke/water/gas alarms, bin calendars, people and batteries by itself; you only tick what you want.
- Entities with the Home Assistant label "DynaFrame" are offered first.
- Try every kind on the frame without the sensor; own messages from Home Assistant automations; quiet hours; optional sound (ding-dong, chime, alert or your own).
