# Extra Transitions

<!-- about:start -->
**Current version: 0.5.7** (2026-12-20) · [Report a problem](https://github.com/Archonw/Jans-DynaframePro-Store/issues/new?title=Extra%20Transitions)

## What it can do

- 50 photo transitions that DynaFrame does not have built in: doors that swing open, paper folding up in pleats, jigsaw pieces spinning away, rain drops on the glass showing the next photo, frost that freezes over and thaws, newspaper halftone dots, camera aperture blades, a focus pull with bokeh, an old tube TV switching off and on, a photo tearing in two, a photo melting away, sliding stripes, a wandering spotlight, an instant photo developing, a slide projector, a rolling film strip, glowing neon edges, pixel sorting, soap bubbles, sliding tiles, toppling dominoes, a paper plane flying away, a shaken snow globe, an hourglass of sand, a twisty cube, liquid filling the screen, a thunderstorm, fireworks, a thermal camera, a rewinding video tape, a day-and-night cycle, a pop-up book, a confetti shower, balloons carrying the photo away, paint splashes, a zipper, wobbling jelly, a slot machine, a scratch card, a balloon that pops, and ten for Christmas: a growing snow crystal, a blizzard, an advent calendar, gift wrap, fairy lights, cookie cutters, a Christmas bauble, a reindeer sleigh ride, fir branches and a golden star.
- Tick which ones are used (all or one by one, random or in turn) at the top of the plugin page, with a live preview of each one using your own photos.
- Length of a transition, time per photo, full screen or whole photo with a blurred background, optional very slow zoom and date taken.
- Photos from a DynaFrame playlist, the whole DynaFrame library or an Immich server, with filters.
- Drawn by the graphics chip (WebGL).
- Also works on Remote Frames.
- Installs the plugin together with its scene.
- Landscape and portrait; English, German or Spanish.

<sub>This part is generated from the store catalog. The changes below are written for every new version.</sub>
<!-- about:end -->

## Changes

### 0.5.7 (2026-12-17)
- Logins: the plugin now takes Immich from DynaFrame's own Shared Settings first (Plugins → Shared Data → My Settings, DynaFrame 2026.12.16 or newer), then from the Connections plugin. A login entered in the plugin itself still wins. The hint below the login fields says where the login comes from.
- Published in the public store on 2026-12-20.

### 0.5.6 (2026-12-14)
- Can use the Immich login from the new Connections plugin (enter it once for all plugins); your own fields here still take priority.
- The login card shows whether the login comes from Connections, is waiting for your OK there, or how to set it up once.

### 0.5.5 (2026-12-07)
- Gives memory back to the system after working with big pictures, so the plugin stays smaller over time.

### 0.5.4 (2026-12-07)
- Uses less memory while reading your photo library, and keeps its previous photo list if DynaFrame stops answering halfway through.
- Checks every 2 minutes instead of every minute whether playlists of turned-off plugins need to be put away, which takes load off DynaFrame.

### 0.5.3 (2026-12-06)
- Playlists of turned-off plugins are also removed when the plugin is still installed in an older version, and the plugin keeps its "A playlist for it" setting when they come back.

### 0.5.2 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off now disappear from the playlist list and come back with the same name and settings when the plugin is turned on again (playlists in your Quick Mix are only switched off).

### 0.5.1 (2026-12-06)
- Playlists that only show the scene of a plugin you turned off are switched off until that plugin is turned on again; playlists you switched off yourself stay off.

### 0.5.0 (2026-12-01)
- Ten Christmas transitions (50 in total).

### 0.4.0 (2026-11-25)
- Eight playful transitions (40 in total).

### 0.3.0 (2026-11-21)
- Twelve more transitions (32 in total).

### 0.2.1 (2026-11-21)
- Scene starts its plugin right away after a restart.

### 0.2.0 (2026-11-20)
- Ten more transitions (20 in total).

### 0.1.1 (2026-11-20)
- Works in Remote Frame too.

### 0.1.0 (2026-11-20)
- First test version: ten transitions that DynaFrame does not have.
