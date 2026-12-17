# Postcards

<!-- about:start -->
**Current version: 0.1.8** (2026-12-17) · [Report a problem](https://github.com/Archonw/Jans-DynaframePro-Store/issues/new?title=Postcards)

## What it can do

- Postcards to your frame.
- Grandma or friends get a link from you, pick a photo on their phone, write a greeting and send it, from anywhere, no app needed.
- On the TV the postcard flies in, shows the photo, turns over to the greeting while the postmark of their town stamps down next to a little stamp, and then pins itself to a cork board with the other postcards.
- In a playlist the scene brings postcards from the board to the front in turn.
- Photo and greeting are encrypted on the sender's phone with the key in the link; your frame picks them up from a relay (ntfy.sh by default, or your own ntfy server) and opens no port to the internet.
- In your Wi-Fi there is also a send page with a QR code.
- One link per person, block a link any time, approve postcards first if you like, quiet hours at night.
- Installs the plugin together with its scene.
- English, German or Spanish.

<sub>This part is generated from the store catalog. The changes below are written for every new version.</sub>
<!-- about:end -->

## Changes

### 0.1.8 (2026-12-07)
- Gives memory back to the system after working with big pictures, so the plugin stays smaller over time.
- Published in the public store on 2026-12-17.

### 0.1.7 (2026-12-07)
- Checks every 2 minutes instead of every minute whether playlists of turned-off plugins need to be put away, which takes load off DynaFrame.

### 0.1.6 (2026-12-06)
- Playlists of turned-off plugins are also removed when the plugin is still installed in an older version, and the plugin keeps its "A playlist for it" setting when they come back.

### 0.1.5 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off now disappear from the playlist list and come back with the same name and settings when the plugin is turned on again (playlists in your Quick Mix are only switched off).

### 0.1.4 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off are switched off until that plugin is turned on again; playlists you switched off yourself stay off.

### 0.1.3 (2026-11-21)
- Scene starts its plugin right away after a restart.

### 0.1.2 (2026-11-16)
- Picture no longer freezes after a takeover.

### 0.1.1 (2026-11-15)
- Scene reaches its plugin also with DynaFrame's new HTTPS/login.

### 0.1.0 (2026-11-14)
- First test version: postcards from family and friends, encrypted via an ntfy relay, fly in and land on the pinboard.
