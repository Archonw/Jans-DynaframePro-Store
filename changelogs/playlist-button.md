# Playlist Button

<!-- about:start -->
**Current version: 1.17.0** (2026-12-11) · [Report a problem](https://github.com/Archonw/Jans-DynaframePro-Store/issues/new?title=Playlist%20Button)

## What it can do

- Playlist menu on the screen: open it, pick a playlist, a scene or a game and start it with the TV remote (HDMI-CEC), a keyboard/USB remote or a GPIO button.
- Shows as its own screen, also over scenes, with font, size, colours and background adjustable on the plugin page.
- New: a menu for your DynaFrame automations on a key of your choice, and any remote key (colour keys, digits) can run an automation, start a playlist or open a menu, and one key can switch off all your frames at once.

<sub>This part is generated from the store catalog. The changes below are written for every new version.</sub>
<!-- about:end -->

## Changes

### 1.17.0 (2026-12-11)
- The menu opens faster: the frame starts switching to the menu screen while the menu entries are still being loaded.
- While the menu screen loads, the frame shows a picture of the menu instead of the old logo image.
- The menu screen tells the frame it is ready sooner, so it no longer waits up to 8 seconds in rare cases.

### 1.16.2 (2026-12-11)
- Scenes whose plugin is switched off no longer appear in the menu (they would not play), and keys for them do nothing.

### 1.16.1 (2026-12-11)
- If a chosen scene does not appear on the screen within 20 seconds, the frame goes back to the playlist that was playing before instead of freezing on the last photo.

### 1.16.0 (2026-12-11)
- New setting "Where do scenes & games go?": all playlists with "Scenes & games ›" at the very top (default), all scenes & games with "Playlists ›" at the very top, or first a choice between the two.

### 1.15.0 (2026-12-11)
- Scenes and games now sit in their own submenu "Scenes & games ›" at the end of the menu: OK opens it, Back returns to the main list.
- New switch on the plugin page to show them directly in the main list instead.

### 1.14.0 (2026-12-11)
- Scenes and games (Party Wall, quizzes, Game Night …) appear in the menu after the playlists and can be put on a remote key; picking one switches the frame to it.
- New switch on the plugin page: "Also show scenes and games".

### 1.13.1 (2026-12-03)
- Star keys show a 3-second confirmation in their own overlay, then the previous overlay returns.

### 1.13.0 (2026-12-03)
- Key tasks for star ratings 1-5 (and remove), info on/off, shuffle on/off; keyboard digits work like remote digits.

### 1.12.9 (2026-12-03)
- Key tasks previous photo, next photo, pause/resume.

### 1.12.8 (2026-12-03)
- Maintenance release (version number only, no visible change).

### 1.12.7 (2026-12-02)
- Key task "All frames off" and plugin action all-frames-off (no automation needed).

### 1.12.6 (2026-12-02)
- Back to the behaviour of 1.12.3 (only frames off/on as an automation step; no toggle, no wake by TV).

### 1.12.5 (2026-12-02)
- Turning on the TV wakes all frames (HDMI-CEC) if Playlist Button switched them off.

### 1.12.4 (2026-12-02)
- Key task "All frames on/off (toggle)" and plugin action all-frames-toggle.

### 1.12.3 (2026-12-02)
- Plugin actions "Other frames: screen off/on" for automations; card "Other frames".

### 1.12.2 (2026-12-02)
- Old overlay menu removed (menu screen only).

### 1.12.1 (2026-12-02)
- Own automations menu on its own key; plugin page cards can be folded.

### 1.12.0 (2026-12-02)
- DynaFrame automations in the menu and freely assignable keys (automation, playlist, menu).

### 1.11.2 (2026-12-02)
- No more lgpio build during installation; menu timeout counts from when the menu is visible.

### 1.11.1 (2026-12-02)
- Waits until DynaFrame has the screen back after the menu before switching the playlist.

### 1.11.0 (2026-12-02)
- Look of the menu screen adjustable; hint and button for the takeover order.

### 1.10.0 (2026-12-02)
- Menu as its own screen (also over scenes).

### 1.9.1 (2026-12-02)
- Frame announces itself as active source via CEC; keys directly via CEC.

### 1.9.0 (2026-12-01)
- Control the playlist menu with the TV remote (HDMI-CEC).

### 1.8.2 (2026-10-27)
- Issue link points to the public store.

### 1.8.1 (2026-10-27)
- Menu box grows with font size, number of lines and name length.

### 1.8.0 (2026-10-20)
- All settings on its own plugin page (German/English/Spanish, colour preview, show menu).

### 1.7.0 (2026-10-20)
- Coloured, semi-transparent background (colour and opacity adjustable).

### 1.6.3 (2026-10-21)
- First version in this store (moved here from the old Dynaframe-Stuff store on 2026-10-21).

### 1.6.2 (2026-10-18)
- No GPIO pin preset; plugin reports ready before setting up GPIO.

### 1.6.1 (2026-10-18)
- Page "About & support".
