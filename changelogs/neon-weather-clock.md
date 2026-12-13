# Neon Weather Clock

## Changes

### 0.1.8 (2026-12-13)
- Fixes 0.1.7: DynaFrame did not accept the widget (it disappeared from the screen). The smoothly circling light on the weather ring now works.

### 0.1.7 (2026-12-13)
- The light circling the weather ring now glides smoothly: DynaFrame turns it itself like a second hand, once around per minute.
- The ring's tick marks and the weather icon move in smaller, more frequent steps.

### 0.1.6 (2026-12-13)
- All animations (ring, landscape, bars) run smoothly again: the clock is now plain text that DynaFrame updates once a second, instead of a scene that DynaFrame redrew 30 times a second.
- The digits use the seven-segment font DSEG7, which the plugin installs on the frame; DynaFrame uses it after its next restart (until then the time shows in a standard font).
- "Unlit segments" works again (faint 88:88 behind the time). The colon does not blink.
- Works again on DynaFrame from early December 2026.

### 0.1.5 (2026-12-13)
- The clock now ticks smoothly every second: DynaFrame draws and counts the time itself (segment digits in your accent colour), instead of the plugin sending a new picture each second, which DynaFrame only picked up every 5 seconds.
- Accent colour and 12/24 h of the clock are handed to DynaFrame with the widget; changing them on the plugin page updates the clock.
- The colon no longer blinks and unlit segments are always faintly visible (that is how DynaFrame draws its segment digits).
- Needs DynaFrame from 11 December 2026 or newer.

### 0.1.4 (2026-12-13)
- The widget now also shows when the frame has its own overlay setting for landscape or portrait only (before, such a setting hid all widgets); switching the last widget off puts that setting back.
- Works together with the new Widget Placer plugin, which places other plugins' widgets in the same overlay.

### 0.1.3 (2026-12-12)
- New "Where to show": tick the main screen and/or any of your Remote Frames. Each Remote Frame gets its own overlay with only the widgets ticked for it; its overlay from before comes back when no widget is left on it.

### 0.1.2 (2026-12-11)
- No more squashed or misplaced pieces when you resize the widget in Overlay Studio: the plugin now notices the size and shape you dragged it to (within a minute) and redraws every piece to fit, so the clock, ring, forecast, landscape and bars stay sharp and line up with the background.
- Pictures are drawn at the resolution of the box you chose, so a bigger widget also looks sharper.

### 0.1.1 (2026-12-09)
- The widget now sits right at the top or bottom edge of the screen (and at the side for left/right positions). A new setting "Gap to the screen edge" lets you leave space if you want.
- Published in the public store on 2026-12-09.

### 0.1.0 (2026-12-09)
- First version: big neon clock with seconds and date, the weather now in a turning ring, the next four days, a 24-hour temperature landscape with five animation styles and hourly bars, as an overlay widget (wide and tall layout).
