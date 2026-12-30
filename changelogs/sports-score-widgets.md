# Sports Score Widgets

## Changes

### 0.1.2 (2026-12-14)
- Shares the match or race each sport shows as DynaFrame Shared Data (needs DynaFrame from 14 Dec 2026): teams, score, status, league and whether it is live; for biathlon race, leader line, status and live. Other widgets, scenes and automations can use them, and under Plugins > Shared Data you can send them to Home Assistant.
- Published in the public store on 2026-12-30.

### 0.1.1 (2026-12-14)
- A widget put on a Remote Frame no longer copies other widgets from the overlay that Remote Frame showed before, so those widgets can still be switched off.

### 0.1.0 (2026-12-14)
- New: Football Score Widget, American Football Score Widget and Biathlon Score Widget in one plugin. All three sports run in one process, so the frame needs less memory than with three separate plugins.
- An overview page shows which sports are on the frame; each sport has its own page with all its looks, designs, colours and sounds as before.
- On the first start the settings and own sounds of the old single plugins are taken over. One button switches the old plugins off and moves their widgets over to this plugin; afterwards you can uninstall them.
- The language chosen on the overview page applies to all three sports.
