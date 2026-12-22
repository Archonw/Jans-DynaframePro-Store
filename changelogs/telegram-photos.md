# Telegram Photos

<!-- about:start -->
**Current version: 0.1.7** (2026-12-22) · [Report a problem](https://github.com/Archonw/Jans-DynaframePro-Store/issues/new?title=Telegram%20Photos)

## What it can do

- Send photos to your frame via Telegram, from anywhere.
- Create your own free bot with @BotFather in a minute, paste its token, and share the invitation link or QR code with the family.
- Then everyone just sends photos or albums to the bot: the frame picks them up, shows new photos right away for a few minutes (quiet hours at night) and keeps them in a folder for your playlists.
- The bot answers "On the frame", /undo takes a photo back, captions and senders are saved with the photo, unknown senders wait for your approval.
- The frame opens no port.
- English, German or Spanish.

<sub>This part is generated from the store catalog. The changes below are written for every new version.</sub>
<!-- about:end -->

## Changes

### 0.1.7 (2026-12-14)
- Can use the Telegram bot token from the new Connections plugin (enter it once for all plugins); your own fields here still take priority.
- The settings page shows whether a login comes from Connections, is waiting for your OK there, or how to set it up once.
- Published in the public store on 2026-12-22.

### 0.1.6 (2026-12-07)
- Checks every 2 minutes instead of every minute whether playlists of turned-off plugins need to be put away, which takes load off DynaFrame.

### 0.1.5 (2026-12-06)
- Playlists of turned-off plugins are also removed when the plugin is still installed in an older version, and the plugin keeps its "A playlist for it" setting when they come back.

### 0.1.4 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off now disappear from the playlist list and come back with the same name and settings when the plugin is turned on again (playlists in your Quick Mix are only switched off).

### 0.1.3 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off are switched off until that plugin is turned on again; playlists you switched off yourself stay off.

### 0.1.2 (2026-11-17)
- Plugin page: cards you don't need right now are folded away and show in their header what is set.
- Clear message when saving is refused (401) or the key is wrong.

### 0.1.1 (2026-11-16)
- Fixed a crash on start.

### 0.1.0 (2026-11-16)
- First test version: photos to the frame via your own Telegram bot.
