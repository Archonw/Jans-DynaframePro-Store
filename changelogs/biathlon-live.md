# Biathlon Live

<!-- about:start -->
**Current version: 0.1.15** (2026-11-26) · [Report a problem](https://github.com/Archonw/Jans-DynaframePro-Store/issues/new?title=Biathlon%20Live)

## What it can do

- Biathlon results with shooting, live standings during a race, schedule, next venue and World Cup standings from the IBU (biathlonresults.com): World Cup, World Championships, IBU Cup and more.
- A rebuild of the MagicMirror module MMM-Biathlon by 2hdlockness.
- Installs the plugin together with its scene and can show it over the running playlist every few minutes, at race start or when a result is in.
- Pick your nation to highlight its athletes.
- English, German or Spanish.

<sub>This part is generated from the store catalog. The changes below are written for every new version.</sub>
<!-- about:end -->

## Changes

### 0.1.15 (2026-11-26)
- Fresh IBU results: works around a stale cached answer from the IBU server.

### 0.1.14 (2026-11-26)
- During a race the IBU only publishes the start list; the scene now says so instead of showing '0 finished'.

### 0.1.13 (2026-11-26)
- Shows athletes who have finished during a live race (provisional rank by finish time).

### 0.1.12 (2026-11-21)
- Scene starts its plugin right away after a restart.

### 0.1.11 (2026-11-16)
- Picture no longer freezes after a takeover.

### 0.1.10 (2026-11-15)
- Scene reaches its plugin also with DynaFrame's new HTTPS/login.

### 0.1.9 (2026-11-14)
- Finds the IBU key even when the IBU website changes how it loads its scripts.

### 0.1.8 (2026-11-14)
- Reads the IBU's public API key, which the IBU now requires (results failed with HTTP 401 before).

### 0.1.7 (2026-11-09)
- Repacked with correct file permissions (installation failed).

### 0.1.6 (2026-11-09)
- Unified card "A playlist for it" at the end of the plugin page.

### 0.1.5 (2026-10-31)
- English is the default language.

### 0.1.4 (2026-10-24)
- Takeover playlist is stopped if nothing was playing before.

### 0.1.3 (2026-10-22)
- Removed the plugin page's own back button (DynaFrame already shows one).

### 0.1.2 (2026-10-22)
- Links point to the new store.

### 0.1.1 (2026-10-20)
- Season shown on the plugin page and on the result pages.
- First version in this store (moved here from the old Dynaframe-Stuff store on 2026-10-21).

### 0.1.0 (2026-10-19)
- First test version, based on the MagicMirror module MMM-Biathlon.
