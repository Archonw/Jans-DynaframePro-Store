# Halloween Scare

<!-- about:start -->
**Current version: 0.1.11** (2026-12-15) · [Report a problem](https://github.com/Archonw/Jans-DynaframePro-Store/issues/new?title=Halloween%20Scare)

## What it can do

- This pack is a demo: it shows how a plugin can react to triggers from Home Assistant (motion sensors, doorbells, switches, events) and take over the screen for a moment.
- Halloween is just the example.
- A Halloween jump scare for your frame.
- It shows your photos as usual until a motion sensor or the doorbell in your Home Assistant goes off.
- Then one of four scares comes over the playlist: a haunted portrait whose eyes find you before it turns into a screaming ghoul, a pale ghost standing in the photo that is on screen right now before it jumps at you, the picture breaking up like an old TV while a dark figure comes closer with every glitch, or a monster grabbing the edge of the frame and roaring "Trick or treat!".
- Every scare has a gentle version for children.
- The frame plays the screams and noises itself, right on cue, and sets the volume back afterwards.
- Pause between scares, chance per trigger, quiet hours, "only around Halloween" and an arm switch; Home Assistant automations can start a scare with the halloween_scare event.
- All pictures and sounds are made by the plugin itself.
- You can also add your own pictures and videos (e.g. photorealistic images or jump-scare clips with sound), with an idle video that loops until the trigger cuts to the scare.
- Installs the plugin together with its scene.
- English, German or Spanish.

<sub>This part is generated from the store catalog. The changes below are written for every new version.</sub>
<!-- about:end -->

## Changes

### 0.1.11 (2026-12-14)
- Can use the Home Assistant login from the new Connections plugin (enter it once for all plugins); your own fields here still take priority.
- The settings page shows whether a login comes from Connections, is waiting for your OK there, or how to set it up once.

### 0.1.10 (2026-12-03)
- Maintenance release (version number only, no visible change).

### 0.1.9 (2026-11-21)
- Scene starts its plugin right away after a restart.

### 0.1.8 (2026-11-16)
- Picture no longer freezes after a takeover.

### 0.1.7 (2026-11-15)
- Scene reaches its plugin also with DynaFrame's new HTTPS/login.

### 0.1.6 (2026-11-07)
- Own idle picture or idle video until the scare is triggered.

### 0.1.5 (2026-11-07)
- Your own pictures and videos as scares.

### 0.1.4 (2026-11-07)
- WebDAV photos in full size instead of a 512-pixel preview.
- Published in the public store on 2026-11-07.

### 0.1.3 (2026-11-07)
- Maintenance release (version number only, no visible change).

### 0.1.2 (2026-11-07)
- Switches and lights as triggers; changes from Home Assistant shown under "Last seen".

### 0.1.1 (2026-11-07)
- The plugin page no longer rebuilds the sensor lists every 5 seconds.

### 0.1.0 (2026-11-06)
- First test version: scare by motion sensor or doorbell (haunted portrait, ghost in the photo, signal glitch, monster).
