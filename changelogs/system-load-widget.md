# System Load Widget

## Changes

### 0.1.15 (2026-12-30)
- New widget family "System load: single value" (needs DynaFrame from 28 Dec 2026): a single bar, a big number or a square tile. Select it in Overlay Studio and pick on the right under Content which value it shows (CPU, RAM, swap, temperature, network, storage, CPU clock, DynaFrame's memory, or plugins · widgets running) and its colours for calm, busy, overloaded and the text. Every widget you place can show something else.
- The plugin page and the description explain where to set up the single values.
- The existing looks (gauges, bars, strip, chart) stay as they are.

### 0.1.14 (2026-12-14)
- Shares its readings as DynaFrame Shared Data (needs DynaFrame from 14 Dec 2026): frame load (calm/busy/overloaded), CPU, memory, swap, temperature, load, storage, CPU clock, DynaFrame's memory, plugins and widgets running, router reply time, Wi-Fi signal and throttling. Other widgets can show them (Overlay Studio: Content > Shared Data), automations can use them, and under Plugins > Shared Data you can send them to Home Assistant.
- The plugin page shows whether sharing works.
- Fix: when placed on a Remote Frame, the widget no longer gets stuck there and can be switched off again.
- Published in the public store on 2026-12-23.

### 0.1.13 (2026-12-13)
- "Where to show" now remembers your choice (ticking a Remote Frame or the main screen was not saved before).

### 0.1.12 (2026-12-13)
- The widget now also shows when the frame has its own overlay setting for landscape or portrait only (before, such a setting hid all widgets); switching the last widget off puts that setting back.
- Works together with the new Widget Placer plugin, which places other plugins' widgets in the same overlay.

### 0.1.11 (2026-12-12)
- New "Where to show": tick the main screen and/or any of your Remote Frames. Each Remote Frame gets its own overlay with only the widgets ticked for it; its overlay from before comes back when no widget is left on it.

### 0.1.10 (2026-12-07)
- Sharper on the TV: rings, bars and the background are now drawn at the size the frame really shows them, instead of being shrunk a lot by DynaFrame.
- Larger text everywhere; sizes small/medium/large are bigger than before.
- With 7 or more values the gauges use two rows, with 6 or more values the strip uses two lines, so upright (portrait) frames show them large enough.

### 0.1.9 (2026-12-07)
- Gives memory back to the system after working with big pictures, so the plugin stays smaller over time.

### 0.1.8 (2026-12-07)
- If DynaFrame's limit of 3 widgets is reached and one of them belongs to a plugin you disabled, that widget is taken off the frame, so a waiting widget gets its place by itself (within about 5 minutes). Re-enabled, the plugin puts its widget back when there is room.

### 0.1.7 (2026-12-07)
- When DynaFrame already shows 3 widgets (its limit), the widget now looks again only every 5 minutes instead of every 20 seconds and writes the message to the log once, not over and over. It still appears by itself once a slot is free.

### 0.1.6 (2026-12-07)
- DynaFrame's memory no longer counts small helper shells, only DynaFrame's own programs.

### 0.1.5 (2026-12-07)
- DynaFrame's memory now counts all of DynaFrame: engine, display (incl. HTML scenes) and its other services (web page, licence, system service), shown as engine + display + other in MB. Limits now 30 % / 45 % of the memory.
- Low voltage and heat throttling are now also detected on the Raspberry Pi 5 (asks the Pi's firmware every 30 s when the old system file is missing).

### 0.1.4 (2026-12-07)
- Three new values to tick: free space on the SD card (or SSD/USB disk), CPU clock with fan speed, and the memory DynaFrame itself uses (engine + display).
- Clock turns amber when the Pi slows itself down because of heat and red on low voltage; storage and DynaFrame memory have their own limits on the plugin page.
- Up to ten values fit: with all ten ticked, plugins and widgets share one place; in the bars look they are now the last row.

### 0.1.3 (2026-12-07)
- Tick list on the plugin page: choose which values the widget shows (CPU, memory, swap, temperature, network, running plugins, running widgets).
- The widget shrinks to the ticked values and leaves no gaps in every look; unticked values no longer turn it amber or red.
- Plugin and widget counts in the gauges look are now tiles in the row, like the rings.

### 0.1.2 (2026-12-07)
- New fifth value: the network connection. On Wi-Fi it shows signal strength (percent and dBm) and bit rate, on a cable the link speed; both with the router's reply time and current traffic.
- Amber or red when the Wi-Fi signal gets weak (limits adjustable on the plugin page) or the router answers slowly or not at all.
- Gauges now have five rings, bars and strip a fifth row, the chart line names the connection too.

### 0.1.1 (2026-12-07)
- "Show now" works while the widget is switched off: it puts the widget on the frame for the set time as a test, then takes it off again. To keep it on the frame, switch it on as before.
- If 3 widgets are already on the frame (DynaFrame's limit), the page says so and names them.

### 0.1.0 (2026-12-07)
- First version: CPU, memory, swap and temperature as an overlay widget that can stay on the screen, with running plugins and widgets counted separately; green, amber or red by load.
- Four looks (gauges, bars, strip, history chart) and eight designs, visible all the time or only while the frame is busy.
- Plugin page shows which plugins use the most memory and the frame's registration state.
