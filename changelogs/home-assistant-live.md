# Home Assistant Live

<!-- about:start -->
**Current version: 0.1.7** (2026-12-20) · [Report a problem](https://github.com/Archonw/Jans-DynaframePro-Store/issues/new?title=Home%20Assistant%20Live)

## What it can do

- Shows what happens at home the moment it happens: a window or door opens, someone rings the doorbell (with the camera picture), the washing machine is done.
- Connects to your own Home Assistant with its address and a long-lived access token, finds windows, doors, doorbell and appliances by itself, and hands the screen back to your playlist afterwards.
- German, English or Spanish.

<sub>This part is generated from the store catalog. The changes below are written for every new version.</sub>
<!-- about:end -->

## Changes

### 0.1.7 (2026-12-17)
- Logins: the plugin now takes Home Assistant from DynaFrame's own Shared Settings first (Plugins → Shared Data → My Settings, DynaFrame 2026.12.16 or newer), then from the Connections plugin. A login entered in the plugin itself still wins. The hint below the login fields says where the login comes from.

### 0.1.6 (2026-12-14)
- The Connections hint now sits below the login fields instead of between them.

### 0.1.5 (2026-12-14)
- Can use the Home Assistant login from the new Connections plugin (enter it once for all plugins); your own fields here still take priority.
- The login card shows whether the login comes from Connections, is waiting for your OK there, or how to set it up once.

### 0.1.4 (2026-11-21)
- Scene starts its plugin right away after a restart.

### 0.1.3 (2026-11-16)
- Picture no longer freezes after a takeover.

### 0.1.2 (2026-11-15)
- Scene reaches its plugin also with DynaFrame's new HTTPS/login.

### 0.1.1 (2026-10-24)
- Takeover playlist is stopped if nothing was playing before.

### 0.1.0 (2026-10-18)
- First test version.
