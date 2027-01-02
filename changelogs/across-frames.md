# Across Frames

## Changes

### 0.7.9 (2027-01-02)
- Published in the public store on 2027-01-02.
- Wall map: screens that are offline while you drag others keep their place relative to the wall.
- The map hint says that dragging a screen switches the arrangement to “free, as on the map”.

### 0.7.8 (2027-01-02)
- Wall map: a dragged screen now stays exactly where you drop it, and the other screens no longer jump or change size on the map.
- Screens snap to each other's edges a little more easily on phones.

### 0.7.7 (2027-01-01)
- Plugin page: every card is numbered and can be folded; the DynaFrame, Immich, WebDAV and folder cards now come after the video and set cards.

### 0.7.6 (2027-01-01)
- Photo sources are now tick boxes: combine DynaFrame (all photos, folders, playlists), Immich (all photos, albums) and the web images at the same time. Your previous choice is kept.
- If one source fails (for example Immich is unreachable), the others still play.

### 0.7.5 (2027-01-01)
- Combine sources: mix the web images (starter pack and your own picks) into your DynaFrame or Immich photos, with an adjustable share of rounds.

### 0.7.4 (2027-01-01)
- Image search: NASA images without a size in their details (e.g. older Space Shuttle photos) can now be added; the frame reads the size from the image itself.

### 0.7.3 (2027-01-01)
- Step 3 now also lists Remote Frames with the scene that no device has open yet, with the address to open on the device. Before, they were simply missing until a device connected.

### 0.7.2 (2027-01-01)
- Image search: previews from Wikimedia Commons show again, and Commons images can be added.
- When Wikimedia is busy, the search tries again and then says so, instead of showing no results.
- Categories now find images in the NASA library too (e.g. "Space").
- The search shows photos only (no diagrams or drawings).

### 0.7.1 (2027-01-01)
- New on the plugin page: "Find your own images on the web". Search Wikimedia Commons or the NASA image library by category (space, mountains, sea, cities at night, northern lights and more) or by your own search word, see previews, and add the images you like.
- The search can show only images that fit the shape of your wall, and on Commons only featured photos.
- Your picks run on the wall together with the starter pack, with their credits. The starter pack can now be left out.
- The photo source is now called "Images from the web (starter pack and your own picks)".

### 0.7.0 (2027-01-01)
- New photo source "Across Frames starter images": 72 free pictures of mountains, sea, desert, cities at night and space (NASA, ESA/Webb, ESA/Hubble, Wikimedia Commons), sized for one, two or three screens side by side and for photo walls. The wall picks the ones that fit its shape.
- Pictures load from their source only when they are due, at the size your wall needs.
- A small credit line (title, author, licence) shows at the bottom right of the wall; it can be switched off, and the full list of credits is on the plugin page.
- New installs start with the starter images, so the wall has something to show right away.

### 0.6.24 (2026-12-30)
- When photos follow photos without a pause (e.g. only "Photos across the whole wall" ticked), the next round now cross-fades seamlessly instead of dipping to black.

### 0.6.23 (2026-12-30)
- Panorama and photo wall are now one item, "Photos across the whole wall": choose how many photos in a row, seconds per photo, and fill / show whole / slowly pan. Your previous settings are taken over.
- Step 4 explains that the ticked items take turns and shows a line with what is currently in the mix.
- Clearer wording on the page ("Programmpunkt" instead of "Nummer" in German).

### 0.6.22 (2026-12-30)
- The internal helper playlist is now called "Across Frames (internal, don't start)", so it is clear which playlist to start.
- Clearer descriptions of panorama (one photo for a long time, also extra wide, can pan) and photo wall (slideshow of photos about as wide as the wall).

### 0.6.21 (2026-12-30)
- When the playlist switches the wall on, the leading frame no longer tries to take over its own screen (it already shows the scene); before, this could stop the playlist and switch the wall off again right away.
- A leading frame without its own screen is recognised in more cases.

### 0.6.20 (2026-12-30)
- The wall also switches on when the Across Frames scene is started by "Play" in the web interface (DynaFrame then plays it as "Selected Media" instead of the playlist).

### 0.6.19 (2026-12-30)
- The plugin writes to the DynaFrame plugin log again (0.6.16 to 0.6.18 were silent).
- The status card keeps showing how many photos match your filters after a restart.

### 0.6.18 (2026-12-30)
- Back, pause/play and next for the whole wall: buttons next to the wall switch and plugin actions "Wall: next", "Wall: previous" and "Wall: pause/play" (for automations and Playlist Button keys). Pause freezes pictures, videos and sound on every screen.

### 0.6.17 (2026-12-30)
- Big "Wall is on / off" switch at the top of the plugin page, next to the language.
- Starting the playlist "Across Frames" on the leading frame switches the wall on, and it goes off again when the playlist ends. A wall switched on by hand stays on.
- Steps 6 (videos) and 7 (own sets) fold up like the other cards and show a short summary.

### 0.6.16 (2026-12-30)
- A leading frame without its own screen (e.g. DynaFrame in Docker) no longer shows the red line "something else has the screen"; it says that the wall runs on the other screens.

### 0.6.15 (2026-12-30)
- New act "Videos" with its own step: plays videos from DynaFrame or from Immich (all or chosen albums, with the Immich filters) across the whole wall, cut per screen. A small pool of videos is kept ready and each one plays a few times before the next one comes.
- Photo order: random, or by date with the oldest or the newest first. By date, the act continues where it stopped, also after a restart.
- The status card now shows at the top how many photos each act really picks from, after all filters including the edge value. An act without any fitting photo says so.
- The hint under "Pause between acts" explains what it does.
- A host without its own screen no longer shows a red "something else has the screen" warning.

### 0.6.14 (2026-12-30)
- The plugin page is reorganised into six numbered steps: role of this frame, which frames take part, how the screens hang, what runs, where the photos come from, and your own sets.
- Each act (birds, train, panorama, photo wall, sets) has a short description, and its settings appear right below it when ticked.
- "Wall on/off" is now at the top in the status card; the sync test and the port moved to "Advanced".

### 0.6.13 (2026-12-30)
- Photos from Immich are loaded as originals when a panorama or the photo wall needs more than Immich's preview size, so wide panoramas stay sharp.
- The status card shows how many photos match your filters and how many of them are in rotation.

### 0.6.12 (2026-12-30)
- New setting "Panorama: photo": fill the wall and pan slowly (as before), or show the whole photo standing still with dark bars above and below.

### 0.6.11 (2026-12-30)
- Panoramas wider than the wall are always allowed for the panorama act, which pans through them, whatever the edge/crop limit.
- After an update that changes how photos are stored, the plugin reads the photos in again by itself.

### 0.6.10 (2026-12-30)
- Photos from Immich now know their shape, so the panorama and the photo wall pick fitting photos and the edge/crop limit works with Immich.
- When the photo limit is reached, wide photos (panoramas) are always kept.

### 0.6.9 (2026-12-30)
- Plugin page: the "Mirror" and "Plays" ticks of each screen no longer overlap.

### 0.6.8 (2026-12-30)
- New setting for the panorama and the photo wall: at most this much edge or crop (%). Only photos whose shape fits the whole wall are shown, e.g. real panoramas on two screens side by side; the page shows how many photos fit.

### 0.6.7 (2026-12-30)
- Each screen has a "Video size" choice. On automatic a Raspberry Pi gets pieces of at most 1280 pixels, so a Pi 4 keeps up with the video.
- A screen whose video keeps falling behind gets smaller pieces by itself (one step every few minutes at most).
- Video pieces are never cut bigger than the part of the video they show.
- A screen that lags catches up faster and learns how long it needs after a jump.

### 0.6.6 (2026-12-30)
- Sound stays in sync with the picture: the frame that plays the sound keeps a copy of the sound track, checks its position every few seconds and corrects itself when it is more than 80 ms off.
- The screen list shows for each screen how far its video picture is from the shared clock ("video ±x ms").

### 0.6.5 (2026-12-30)
- Screens reload the wall by themselves when the leading frame gets a new version, so TVs and Remote Frames that run for days pick up fixes without a manual reload.

### 0.6.4 (2026-12-30)
- Video sets have a new choice "At the end of the video": carry on as planned, loop seamlessly (no fade between rounds), or play once and then switch the wall off.

### 0.6.3 (2026-12-30)
- A video no longer keeps playing on part of the wall when a screen joins or changes: it fades out, and the next video starts on all screens together once every piece is cut.

### 0.6.2 (2026-12-30)
- Screens report their real pixels: a Remote Frame on a Fire TV stick with an HD TV now gets sharp 1920×1080 video pieces instead of 960×540.
- Old entries of the same frame (from earlier connections) disappear from the screen list by themselves.
- Small changes of a window's shape (bars, zoom) no longer cause the video to be cut again.

### 0.6.1 (2026-12-30)
- "Wall off" now also stops Remote Frames and browsers showing the wall: they turn dark with the note "The wall is switched off" and join in again when the wall is switched on (the sync test still runs while the wall is off).

### 0.6.0 (2026-12-30)
- Screens keep their real size: a portrait screen next to landscape ones is now as tall as it really is (same model assumed); enter each screen's diagonal in inches if they differ.
- Side by side, screens are centred in the row instead of top-aligned.
- New arrangement "free": drag screens on the wall map to where they really hang, with snapping to the edges of the others.
- New per screen: "mirror" for a screen on the opposite wall (birds and train turn round; photos and videos stay readable).
- Videos: choose "fills the whole wall", "shown whole (with dark edges)" or "every screen shows the whole video".
- A frame without a screen of its own (e.g. DynaFrame in Docker) no longer asks for the screen every 30 seconds.

### 0.5.4 (2026-12-30)
- Logins: Immich and WebDAV/Nextcloud now come from DynaFrame's own Shared Settings first (Plugins → Shared Data → My Settings, DynaFrame 2026.12.16 or newer), then from the Connections plugin. A login entered in the plugin itself still wins.
- The Immich and WebDAV cards say where the login comes from.

### 0.5.3 (2026-12-28)
- Frames that lead a wall now show up as buttons under the address field; tap one to join it.
- If exactly one leading frame is found, it is filled in by itself when you switch to "joins another frame".
- If no leading frame answers yet, the page searches again every 10 seconds; frames that are just restarting are asked a second time.
- After an update the settings page always loads its new version instead of an old copy from the browser.

### 0.5.2 (2026-12-28)
- The list of frames to join reloads when you switch to "joins another frame" and when you tap the address field, so newly found frames show up without reloading the page.

### 0.5.1 (2026-12-28)
- Finds frames that have several addresses, such as DynaFrame in Docker: every address is tried and the one where Across Frames answers is used (before, an old or internal address could be picked and the frame was never found).
- The list of frames shows which ones already run Across Frames and lead a wall.

### 0.5.0 (2026-12-25)
- Videos with sound: on each video set pick where the sound plays (this frame or one of the joining frames) and how loud. Only one frame plays it, so nothing echoes; it stays in step with the picture.

### 0.4.5 (2026-12-25)
- Video sets can take their video straight from DynaFrame ("Pick from DynaFrame": any video DynaFrame already knows, for example from your NAS) or from a web address such as a Nextcloud share link, so big videos no longer have to go through the phone's browser.
- Picking the same file again after a stopped upload now really carries on where it stopped (Android gave every pick a new timestamp).
- Clearer message when Chrome on Android loses access to the file during an upload.

### 0.4.4 (2026-12-25)
- When an upload from the page fails, the frame's log now says what the browser reported, to find the cause faster.

### 0.4.3 (2026-12-25)
- A new try with the same video carries on where the last one stopped, and a half-uploaded set is kept for that.
- Empty video sets get an "Upload video" button.
- If the phone cannot read the file any further (common for videos from Google Photos or the cloud), the page says so and explains what to do.

### 0.4.2 (2026-12-25)
- Uploads survive a lost connection: when the phone switches networks or the page goes to the background, the page waits up to about 2 minutes and carries on where it stopped.
- The phone screen stays on while a file uploads.

### 0.4.1 (2026-12-25)
- Uploading videos and pictures on the plugin page now works through DynaFrame's web interface too (also from a phone); large files go up in small pieces and the page shows the progress in MB.
- If the upload of a new set fails, the empty set is removed again.
- Videos are cut only once the screens have stayed in place for a moment, so switching the wall off and on no longer starts extra cuts; cutting is also faster.

### 0.4.0 (2026-12-25)
- Videos across all screens: upload one wide video in a new "Video" set on the plugin page, the leading frame cuts a matching piece for every screen and all screens play it in step.
- The page shows how far the cutting is; until it is done the wall keeps playing the other parts.
- Short videos repeat until at least 30 seconds have passed.
- The set card is now called "Photo and video sets".

### 0.3.0 (2026-12-25)
- Your own photo sets, uploaded right on the plugin page: a panorama across all screens (each shows its part) or a sequence where every picture moves on by one frame at each step.
- Sets run as one part of the show, or alone with "Show only the photo sets".
- The other frames fetch the pictures from the leading frame, nothing to copy.

### 0.2.0 (2026-12-25)
- One switch on the leading frame turns the whole wall on and off: every ticked frame shows Across Frames, whatever it was playing, and goes back to it afterwards.
- Joining frames show up on the leading frame's page by themselves, even while they play something else; tick which ones belong to the wall.
- While the wall is on it wins over playlists on the ticked frames and comes back after a few seconds if something else took the screen.
- New plugin actions "Wall on", "Wall off" and "Wall on/off" for automations and Playlist Button.
- Needs "Allow takeover" for Across Frames on each frame's Plugins page.

### 0.1.1 (2026-12-25)
- "Create Remote Frame" now sets up a complete Remote Frame that shows Across Frames right away (before it was empty and switched off).
- Photos from WebDAV work again.
- Much faster first start: photos come from DynaFrame's media library instead of searching the network drive file by file.

### 0.1.0 (2026-12-25)
- First test version: several screens (this frame, its Remote Frames and other DynaFrames in the home network) play together as one wall.
- Shows a flock of birds, a train with your photos, panoramas over all screens and a photo wall that splits each photo across the screens.
- Choose which screens take part and arrange them side by side, stacked or as a grid; gap and delay per screen.
- Sync test with running bar, flash every 2 seconds and millisecond clock.
