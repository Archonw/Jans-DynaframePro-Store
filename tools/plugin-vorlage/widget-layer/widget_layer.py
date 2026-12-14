"""One shared overlay for all of Jan's widget plugins (tools/plugin-vorlage/widget-layer).

Before (until Dec 2026) every widget plugin saved its own overlay design and
assigned it as the overlay for everything. With several widgets on, they
replaced each other, and switching one off restored a state that removed the
others. Now all widget plugins share ONE design, "DynaFrame widgets":

- On:  take the elements of the overlay that ran before (the first widget
       remembers it), remove only our own element, add it again with the
       current look/position, save, assign it to everything, overlays on.
- Off: remove only our own element. The last widget to leave restores the
       overlay that ran before (and switches overlays off again if they were).
- Check (every few minutes): our element is missing from the overlay for
       everything -> put it back.

Shared state (who is on, what ran before) lives in
~/.local/share/jans-widgets/layer.json, guarded by a file lock, so plugins
running at the same moment do not overwrite each other.

Use (in plugin.py):
    import widget_layer
    LAYER = widget_layer.WidgetLayer(engine_call, log, layer_id=LAYER_ID, element=layer_for_values,
                                     legacy_design_ids=[OLD_DESIGN_ID], own_state=LAYER_STATE)
    LAYER.sync(on=True)   # or on=False
    LAYER.check()         # every 5 min while switched on
    LAYER.show_for(20)    # test button while switched off: on for 20 s, then off again
    LAYER.end_leftover_test()  # at start while switched off (plugin was stopped during a test)
where layer_for_values(orientation) returns the widget element for "landscape"/"portrait".

Where to show (Jan, 12.12.2026): optional screens=lambda: ["main", "rf:1", ...]. "main" = the frame's own
screen (shared design, assigned to everything, as above). "rf:<id>" = a Remote Frame: each Remote Frame gets
its own design "DynaFrame widgets Remote Frame <id>" holding only the widgets picked for it, set as that
Remote Frame's overlay (its overlay that ran before is taken as base and restored by the last widget out).
LAYER.remote_frames() lists the Remote Frames for the plugin page. Without screens= it is ["main"].
"""

import fcntl
import hashlib
import json
import os
import threading
import time
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import quote

DESIGN_ID = hashlib.md5(b"jans-widgets.shared-design").hexdigest()
DESIGN_NAME = "DynaFrame widgets"
DESIGN_DIR = f"User/dynaframe-widgets-{DESIGN_ID}"  # the engine finds a design only as <name-slug>-<id>
CANVASES = ("landscape", "portrait")
SHARED_DIR = Path.home() / ".local" / "share" / "jans-widgets"
# Every widget plugin's own design from before the shared one (taken over as a base, never restored to).
LEGACY_NAMES = ["FootballScoreWidget", "AmericanFootballScoreWidget", "BiathlonScoreWidget", "PhotoLocationWidget",
                "HomeAssistantWidget", "NfcTagWidget", "InfoAlertsWidget", "SystemLoadWidget",
                "NeonWeatherClock", "AnimatedBorder", "NowPlayingWidget", "LiveNowWidget", "SongWishes", "EmojiReactions", "PartyCards",
                "PhotoCaptionWidget", "SharePhoto", "PhotoWish", "SportsScoreWidgets"]
LEGACY_IDS = {hashlib.md5(f"{n}.design".encode()).hexdigest() for n in LEGACY_NAMES}
MAIN = "main"
# Widget Placer (13.12.2026): puts widgets of OTHER plugins (e.g. the DynaFrame developer's Word Clock) into the
# shared overlay. Its elements carry the provider's PluginName and an Id starting with this prefix.
PLACER_PREFIX = "widget-placer-"
PLACER_PLUGIN = "WidgetPlacer"


def is_ours(element):
    """A widget element put there by one of Jan's widget plugins (incl. Widget Placer)."""
    if str(_field(element, "$type") or "") != "widget":
        return False
    eid = str(_field(element, "id") or "")
    return (str(_field(element, "pluginName") or "") in LEGACY_NAMES or eid in WidgetLayer.NAMES
            or eid.startswith(PLACER_PREFIX))


def remote_design(frame_id):
    """(design id, name, folder) of the widgets design of one Remote Frame."""
    design_id = hashlib.md5(f"jans-widgets.remote-frame-{frame_id}".encode()).hexdigest()
    return design_id, f"DynaFrame widgets Remote Frame {frame_id}", \
        f"User/dynaframe-widgets-remote-frame-{frame_id}-{design_id}"


def clean_screens(raw):
    """Setting value (list or "main,rf:1") -> list of screen ids, in order, without doubles."""
    items = raw if isinstance(raw, (list, tuple)) else str(raw or "").split(",")
    out = []
    for item in items:
        item = str(item).strip().lower()
        if (item == MAIN or (item.startswith("rf:") and item[3:].isdigit())) and item not in out:
            out.append(item)
    return out


def _field(obj, name):
    if not isinstance(obj, dict):
        return None
    for key in (name, name[:1].lower() + name[1:], name[:1].upper() + name[1:]):
        if key in obj:
            return obj[key]
    return None


def _read(path, default):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def _write(path, payload):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


class WidgetLayer:
    RETRY_SECONDS = 20     # switching on failed (e.g. design not found yet): try again this often ...
    RETRY_TIMES = 30       # ... this many times (10 min); after that the plugin's 5-minute check() takes over
    FULL_RETRY_SECONDS = 300   # DynaFrame's 3-widget limit: only look again every 5 minutes (Küche 07.12.2026:
                               # retrying every 20 s just filled the log; a slot only frees when someone acts)
    # DynaFrame refuses a 4th widget in one overlay ("at most three video layers", Engine 2026.12.05).
    MAX_WIDGETS = 3          # when full, widgets of disabled plugins are taken out (_drop_disabled)

    def __init__(self, engine_call, log, layer_id, element, legacy_design_ids=(), own_state=None, shared_dir=None,
                 on_result=None, avoid_overlap=False, screens=None, remote_element=None):
        self.call = engine_call
        self.log = log
        self.layer_id = layer_id
        self.element = element
        self.screens = screens          # optional: callable -> ["main", "rf:<id>", ...] (where to show)
        # optional: callable(orientation) -> element for Remote Frames, if it must differ from the main screen's
        # (Animated Border 14.12.2026: the Remote Frame page stretches part boxes per axis, see its plugin.py)
        self.remote_element = remote_element
        self._frames_cache = (0.0, [])
        self.own_legacy = set(legacy_design_ids)
        self.legacy = self.own_legacy | LEGACY_IDS
        self.own_state = Path(own_state) if own_state else None
        self.dir = Path(shared_dir) if shared_dir else SHARED_DIR
        self.state_file = self.dir / "layer.json"
        self.ok = None
        self.note = ""
        # True: move below/above another widget instead of covering it. Off by default (Jan, 06.12.2026):
        # a widget sits exactly where it was put, even if a mostly hidden widget is there too.
        self.avoid_overlap = avoid_overlap
        self.label = None               # optional: name for the "3 widgets are on" note (Widget Placer)
        self.language = None            # optional: callable returning "de"/"en"/"es" for page notes
        self.on_result = on_result      # optional: called with (ok, note) after a retry in the background
        self._wanted = None
        self._retry = None
        self._retries = 0
        self._full = False              # last failure was DynaFrame's 3-widget limit
        self._last_error = ""           # logged once until it changes
        self._retry_lock = threading.Lock()
        self._test_lock = threading.Lock()
        self._test_gen = 0
        self._test_timer = None

    # ---- engine helpers ------------------------------------------------------
    @contextmanager
    def _lock(self):
        self.dir.mkdir(parents=True, exist_ok=True)
        with open(self.dir / "lock", "a+") as handle:
            fcntl.flock(handle, fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(handle, fcntl.LOCK_UN)

    def _global(self):
        data = self.call("GET", "/overlay/assignments") or []
        if isinstance(data, dict):
            data = data.get("assignments") or []
        for row in data:
            if _field(row, "scopeType") == "global":
                return row
        return {"mode": "none", "designId": None}

    def _set_global(self, mode, design_id):
        self.call("PUT", "/overlay/assignments", {"scopeType": "global", "scopeId": "global", "scopeLabel": "Everything",
                                                  "orientation": None, "mode": mode, "designId": design_id,
                                                  "recursive": False})

    def _orient_rows(self):
        """Global assignments for ONE orientation (dfvm 13.12.2026: a "landscape only" row with mode none wins over
        the row for both, so the widgets never showed although the shared design was assigned)."""
        data = self.call("GET", "/overlay/assignments") or []
        if isinstance(data, dict):
            data = data.get("assignments") or []
        return [r for r in data if _field(r, "scopeType") == "global" and _field(r, "orientation")]

    def _set_orient(self, orientation, mode, design_id):
        self.call("PUT", "/overlay/assignments", {"scopeType": "global", "scopeId": "global", "scopeLabel": "Everything",
                                                  "orientation": orientation, "mode": mode, "designId": design_id,
                                                  "recursive": False})

    def _take_orient(self, shared):
        """Point global per-orientation rows at the shared design; remember what they were (once)."""
        prev = shared.setdefault("prevOrient", {})
        for row in self._orient_rows():
            orientation = str(_field(row, "orientation"))
            if _field(row, "mode") == "overlay" and _field(row, "designId") == DESIGN_ID:
                continue
            prev.setdefault(orientation, [_field(row, "mode") or "none", _field(row, "designId")])
            self._set_orient(orientation, "overlay", DESIGN_ID)
            self.log(f"The overlay for {orientation} frames had its own setting; it now shows the widgets too.")

    def _give_back_orient(self, shared):
        for orientation, (mode, design_id) in (shared.pop("prevOrient", None) or {}).items():
            try:
                self._set_orient(orientation, mode, design_id)
            except Exception as exc:  # noqa: BLE001
                self.log(f"Could not restore the overlay for {orientation} frames: {exc}", "warning")

    def _orient_ok(self):
        return all(_field(r, "mode") == "overlay" and _field(r, "designId") == DESIGN_ID for r in self._orient_rows())

    def _master(self):
        data = self.call("GET", "/renderer/overlay/settings") or {}
        return bool(_field(data, "enabled")), str(_field(data, "current_overlay") or _field(data, "currentOverlay") or "")

    def _set_master(self, enabled):
        _, current = self._master()
        self.call("POST", "/renderer/overlay/settings", {"enabled": enabled, "currentOverlay": current})

    def _files(self, design_id):
        """{orientation: (file name, config)} of a saved design."""
        out = {}
        if not design_id:
            return out
        data = self.call("GET", "/overlay/list") or []
        if isinstance(data, dict):
            data = data.get("overlays") or data.get("items") or []
        for entry in data:
            if not isinstance(entry, dict) or _field(entry, "designId") != design_id:
                continue
            orientation = str(_field(entry, "orientation") or "landscape").lower()
            name = _field(entry, "fileName")
            if orientation not in CANVASES or not name:
                continue
            try:
                config = self.call("GET", "/overlay/load/" + quote(str(name), safe="/")) or {}
            except Exception as exc:  # noqa: BLE001
                self.log(f"Could not read the overlay {name}: {exc}", "warning")
                continue
            out[orientation] = (str(name), config.get("config") or config)
        return out

    def _elements(self, design_id):
        return {o: list(_field(c, "elements") or []) for o, (_n, c) in self._files(design_id).items()}

    def _mine(self, element):
        return str(_field(element, "id") or "") == self.layer_id

    def _save(self, elements, design=(DESIGN_ID, DESIGN_NAME, DESIGN_DIR)):
        design_id, name, folder = design
        for orientation in CANVASES:
            config = {"DesignId": design_id,
                      "VariantId": hashlib.md5(f"{design_id}-{orientation}".encode()).hexdigest(),
                      "Name": name, "Description": "Shared by Jan's widget plugins. Switch widgets on and off "
                                                   "on their plugin pages.",
                      "Orientation": orientation, "Elements": elements.get(orientation) or []}
            answer = self.call("POST", "/overlay/save", {"Config": config, "FileName": f"{folder}/{orientation}.json"})
            # The engine may answer HTTP 200 with {"success": false, ...}: that is a failed save, too.
            if isinstance(answer, dict) and (answer.get("success") is False or answer.get("Success") is False):
                raise RuntimeError(f"Saving the shared overlay ({orientation}) was refused: {json.dumps(answer)[:300]}")

    def _verify(self, on, design_id=DESIGN_ID):
        """Read the design back: is our element really in it (or really gone)? Küche 06.12.2026: a save
        reported success but the file kept its old elements."""
        for orientation, elements in self._elements(design_id).items():
            if any(self._mine(e) for e in elements) != on:
                raise RuntimeError(f"The shared overlay ({orientation}) did not take the change; trying again.")

    def _assign_shared(self):
        """A freshly saved design can take a few seconds until the engine lists it (seen on Küche)."""
        for attempt in range(6):
            try:
                self._set_global("overlay", DESIGN_ID)
                return
            except Exception:  # noqa: BLE001
                if attempt == 5:
                    raise
                time.sleep(2)

    # ---- the three things a plugin does ----------------------------------------
    def sync(self, on, _retry=False):
        if not _retry:
            self._wanted, self._retries = on, 0
            self._cancel_test()  # switched on or off for real: a running test does not take it off later
        try:
            with self._lock():
                self._sync(on)
            self.ok, self.note = True, ""
            self._full, self._last_error = False, ""
        except Exception as exc:  # noqa: BLE001
            text = str(exc)
            self._full = "at most three" in text.lower()
            if text != self._last_error:      # the same error again is not logged again
                self.log(f"Overlay layer: {text}" + (" (looking again every 5 minutes)" if self._full else ""),
                         "warning")
                self._last_error = text
            self.ok, self.note = False, self._explain(exc)
            if on:
                self._schedule_retry()
        return self.ok

    NAMES = {"photo-wish": "Photo Wish", "share-photo": "Share Photo", "photo-caption-widget": "Photo Caption", "emoji-reactions": "Emoji Reactions", "song-wishes": "Song Wishes", "party-cards": "Party Cards", "now-playing-widget": "Now Playing", "football-score-widget": "Football", "american-football-score-widget": "American Football",
             "biathlon-score-widget": "Biathlon", "photo-location-widget": "Photo Location",
             "home-assistant-widget": "Home Assistant", "nfc-tag-widget": "NFC Tag",
             "info-alerts-widget": "Info Alerts", "system-load-widget": "System Load", "animated-border": "Animated Border", "live-now-widget": "Live Now"}
    TOO_MANY = {
        "de": "DynaFrame zeigt höchstens 3 Widgets gleichzeitig, und 3 sind schon an{names}. Schalte eins davon aus, "
              "dann erscheint dieses Widget von selbst.",
        "en": "DynaFrame shows at most 3 widgets at the same time and 3 are already on{names}. Switch one of them off; "
              "this widget then appears by itself.",
        "es": "DynaFrame muestra como máximo 3 widgets a la vez y ya hay 3 activos{names}. Desactiva uno; "
              "este widget aparecerá solo.",
    }

    TOO_MANY_TEST = {
        "de": "DynaFrame zeigt höchstens 3 Widgets gleichzeitig, und 3 sind schon an{names}. Zum Testen eins davon "
              "ausschalten.",
        "en": "DynaFrame shows at most 3 widgets at the same time and 3 are already on{names}. Switch one of them off "
              "to try this one.",
        "es": "DynaFrame muestra como máximo 3 widgets a la vez y ya hay 3 activos{names}. Desactiva uno para probar "
              "este.",
    }
    TEST_SHOWN = {
        "de": "Zum Testen {s} s auf dem Rahmen, danach verschwindet es wieder. Damit es bleibt, das Widget oben "
              "auf dem Bildschirm einschalten.",
        "en": "On the frame for {s} s as a test, then it goes away again. To keep it, switch the widget on the "
              "screen further up.",
        "es": "En el marco {s} s como prueba; después desaparece. Para que se quede, activa el widget en la "
              "pantalla más arriba.",
    }

    # ---- Remote Frames (Jan, 12.12.2026) ---------------------------------------
    def _frames(self, fresh=False):
        """Remote Frame definitions from the engine (GET /remote-frame/settings)."""
        at, frames = self._frames_cache
        if fresh or time.time() - at > 60:
            data = self.call("GET", "/remote-frame/settings") or {}
            frames = [f for f in (_field(data, "frames") or []) if isinstance(f, dict) and _field(f, "id") is not None]
            self._frames_cache = (time.time(), frames)
        return frames

    def remote_frames(self):
        """For the plugin page: [{"id": "rf:<n>", "name": ..., "enabled": bool}]; [] if there are none."""
        try:
            return [{"id": f"rf:{_field(f, 'id')}", "name": str(_field(f, "name") or f"Remote Frame {_field(f, 'id')}"),
                     "enabled": _field(f, "enabled") is not False} for f in self._frames()]
        except Exception:  # noqa: BLE001
            return []

    def _set_frame_overlay(self, frame, enabled, design_id):
        """PUT the whole Remote Frame definition back with only the overlay changed (keeps all other fields)."""
        body = dict(frame)
        for key in list(body):
            if key.lower() == "overlayenabled":
                body.pop(key)
            if key.lower() == "overlaydesignid":
                body.pop(key)
        body["overlayEnabled"], body["overlayDesignId"] = bool(enabled), design_id
        fid = _field(frame, "id")
        for attempt in range(6):        # a freshly saved design can take a few seconds until the engine lists it
            try:
                self.call("PUT", f"/remote-frame/frames/{fid}", body)
                return
            except Exception:  # noqa: BLE001
                if attempt == 5:
                    raise
                time.sleep(2)

    def _ours(self, element):
        return is_ours(element)

    def _sync_remote(self, wanted, test=False):
        """Put our element into the widgets design of every Remote Frame in `wanted` ("rf:<id>") and take it out
        of all others. Remote Frames have their own overlay switch + design (not the assignments)."""
        shared = _read(self.state_file, {}) or {}
        remote = shared.get("remote") or {}
        if not wanted and not any(self.layer_id in (st.get("members") or []) for st in remote.values()):
            return                              # never on a Remote Frame: no engine call at all
        try:
            frames = self._frames(fresh=True)
        except Exception:  # noqa: BLE001
            if not wanted:
                return                          # engine without Remote Frames: nothing to take off
            raise
        errors = []
        for frame in frames:
            fid = _field(frame, "id")
            key = f"rf:{fid}"
            design = remote_design(fid)
            did = design[0]
            st = remote.setdefault(str(fid), {})
            members = [m for m in st.get("members") or [] if m != self.layer_id]
            current = _field(frame, "overlayDesignId") if _field(frame, "overlayEnabled") else None
            try:
                if key in wanted:
                    if current == did:
                        base = self._elements(did)
                    else:
                        # The Remote Frame shows another overlay (or none): it becomes the base, restored later.
                        base = self._elements(current) if current else {}
                        # Only real layers come along, not our widgets in it (VM 14.12.2026: System Load sat in
                        # the copied main overlay of Remote Frame 0 and could never take itself out again).
                        base = {o: [e for e in els if not self._ours(e)] for o, els in base.items()}
                        st["prevEnabled"] = bool(_field(frame, "overlayEnabled"))
                        st["prevDesign"] = _field(frame, "overlayDesignId")
                        members = []
                    for orientation in CANVASES:
                        els = [e for e in base.get(orientation, []) if not self._mine(e)]
                        els.append((self.remote_element or self.element)(orientation))
                        base[orientation] = els
                    self._save(base, design)
                    self._verify(True, did)
                    if current != did:
                        self._set_frame_overlay(frame, True, did)
                    members.append(self.layer_id)
                    self.log(f"Widget {self.layer_id} is on Remote Frame {fid} ({len(members)} widget(s) there).")
                elif current == did:
                    base = self._elements(did)
                    if any(self._mine(e) for els in base.values() for e in els):
                        for orientation in CANVASES:
                            base[orientation] = [e for e in base.get(orientation, []) if not self._mine(e)]
                        self._save(base, design)
                        self.log(f"Widget {self.layer_id} taken off Remote Frame {fid}.")
                    if not members and not any(self._ours(e) for els in base.values() for e in els):
                        self._set_frame_overlay(frame, st.get("prevEnabled", False), st.get("prevDesign"))
                        self.log(f"Last widget off Remote Frame {fid}: its overlay from before is back.")
                        st.pop("prevEnabled", None)
                        st.pop("prevDesign", None)
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)
            st["members"] = members
        # Remote Frames that were deleted: forget them.
        ids = {str(_field(f, "id")) for f in frames}
        shared = _read(self.state_file, {}) or {}
        shared["remote"] = {k: v for k, v in remote.items() if k in ids}
        _write(self.state_file, shared)
        missing = [w for w in wanted if w[3:] not in ids]
        if missing:
            self.log(f"Remote Frame(s) {', '.join(missing)} no longer exist: skipped.", "warning")
        if errors:
            raise errors[0]

    def _remote_ok(self):
        """Switched on: is our element in the design of every Remote Frame it should be on, and is that design
        the Remote Frame's overlay?"""
        wanted = [s for s in self.wanted_screens() if s != MAIN]
        if not wanted:
            return True
        frames = {f"rf:{_field(f, 'id')}": f for f in self._frames(fresh=True)}
        for key in wanted:
            frame = frames.get(key)
            if frame is None:
                continue
            did = remote_design(_field(frame, "id"))[0]
            if not _field(frame, "overlayEnabled") or _field(frame, "overlayDesignId") != did:
                return False
            if not any(self._mine(e) for els in self._elements(did).values() for e in els):
                return False
        return True

    def _lang(self):
        try:
            return str(self.language() if callable(self.language) else self.language or "en")[:2].lower()
        except Exception:  # noqa: BLE001
            return "en"

    def _explain(self, exc, test=False):
        """Küche 06.12.2026: DynaFrame takes at most three widgets in one overlay and refuses a fourth with
        "An overlay variant can contain at most three video layers". Say that plainly on the plugin page;
        the retries keep going, so the widget appears by itself once another widget is switched off.
        Set plugin.LAYER.language = lambda: settings()["Language"] for the page language."""
        text = str(exc)
        if "at most three" not in text.lower():
            return text
        lang = self._lang()
        shared = _read(self.state_file, {}) or {}
        labels = shared.get("labels") or {}
        others = [self.NAMES.get(m) or labels.get(m) or m for m in shared.get("members") or [] if m != self.layer_id]
        texts = self.TOO_MANY_TEST if test else self.TOO_MANY
        return texts.get(lang, texts["en"]).format(names=f" ({', '.join(others)})" if others else "")

    def _schedule_retry(self):
        """The engine sometimes does not find a freshly saved design for a while (Küche, 06.12.2026):
        keep trying every 20 s instead of waiting for the next 5-minute check."""
        with self._retry_lock:
            if self._retries >= self.RETRY_TIMES or (self._retry and self._retry.is_alive()):
                return
            self._retries += 1
            if self._full:
                self._retries = 0           # the limit can last for hours: no count, just slow
            delay = self.FULL_RETRY_SECONDS if self._full else self.RETRY_SECONDS
            self._retry = threading.Timer(delay, self._run_retry)
            self._retry.daemon = True
            self._retry.start()

    def _run_retry(self):
        with self._retry_lock:
            self._retry = None          # this timer is done; a failure below may schedule the next one
        if self._wanted is not True or self.ok is not False:
            return
        if not self._full:
            self.log(f"Overlay layer: trying again ({self._retries}/{self.RETRY_TIMES}).")
        ok = self.sync(True, _retry=True)
        if ok:
            self.log("Overlay layer: the widget is on the screen now.")
        if self.on_result:
            try:
                self.on_result(self.ok, self.note)
            except Exception:  # noqa: BLE001
                pass

    # ---- test button while the widget is switched off (Jan, 07.12.2026) ------------
    def show_for(self, seconds):
        """The plugin's "Show now"/try button while the widget is NOT switched on: put it into the shared
        overlay for `seconds`, then take it out again (the last widget out restores what ran before).
        Blocks until the widget is on the screen (a few seconds). Returns (ok, note in page language).
        Switched on for real meanwhile (sync(True)): stays. Pressed again: the time starts again.
        Does not touch ok/note (the page's "on the screen" line) and starts no background retries."""
        seconds = max(3, int(seconds or 20))
        if self._wanted is True:
            return True, ""
        with self._test_lock:
            self._test_gen += 1
            gen = self._test_gen
            if self._test_timer:
                self._test_timer.cancel()
                self._test_timer = None
        ok, note = True, ""
        try:
            with self._lock():
                self._sync(True, test=True)
            self.log(f"Widget {self.layer_id} on the screen for {seconds} s as a test (switched off otherwise).")
        except Exception as exc:  # noqa: BLE001
            self.log(f"Overlay layer (test): {exc}", "warning")
            ok, note = False, self._explain(exc, test=True)
        with self._test_lock:
            if gen == self._test_gen:
                # Also after a failure: a half-done change (element saved, assigning failed) is taken out again.
                self._test_timer = threading.Timer(seconds + 1 if ok else 1, self._end_test, args=(gen,))
                self._test_timer.daemon = True
                self._test_timer.start()
        if ok:
            note = self.TEST_SHOWN.get(self._lang(), self.TEST_SHOWN["en"]).format(s=seconds)
        return ok, note

    def _cancel_test(self):
        with self._test_lock:
            self._test_gen += 1
            if self._test_timer:
                self._test_timer.cancel()
                self._test_timer = None

    def _end_test(self, gen):
        with self._test_lock:
            if gen != self._test_gen:
                return
            self._test_timer = None
        if self._wanted is True:
            return
        try:
            with self._lock():
                if gen != self._test_gen or self._wanted is True:
                    return
                self._sync(False)
            self.log(f"Test over: widget {self.layer_id} taken off the screen again.")
        except Exception as exc:  # noqa: BLE001
            self.log(f"Overlay layer (end of test): {exc}", "warning")

    def end_leftover_test(self):
        """At plugin start while switched off: the plugin was stopped during a test, so the widget may still be
        in the shared overlay. Only reads a local file unless that is the case."""
        shared = _read(self.state_file, {}) or {}
        if self.layer_id not in (shared.get("testing") or []) or self._wanted is True:
            return False
        try:
            with self._lock():
                self._sync(False)
            self.log(f"Widget {self.layer_id} was left on the screen by a test: taken off again.")
            return True
        except Exception as exc:  # noqa: BLE001
            self.log(f"Overlay layer (leftover test): {exc}", "warning")
            return False

    def wanted_screens(self):
        try:
            screens = clean_screens(self.screens() if callable(self.screens) else self.screens or [MAIN])
        except Exception:  # noqa: BLE001
            screens = [MAIN]
        return screens or [MAIN]

    def _sync(self, on, test=False):
        screens = self.wanted_screens() if on else []
        self._sync_main(on and MAIN in screens, test)
        self._sync_remote([s for s in screens if s != MAIN], test)

    def _sync_main(self, on, test=False):
        shared = _read(self.state_file, {}) or {}
        was_testing = self.layer_id in (shared.get("testing") or [])
        testing = [m for m in shared.get("testing") or [] if m != self.layer_id]
        if on and test:
            testing.append(self.layer_id)
        shared["testing"] = testing
        was_member = self.layer_id in (shared.get("members") or [])
        members = [m for m in shared.get("members") or [] if m != self.layer_id]
        current = self._global()
        current_id = _field(current, "designId")
        if not on and current_id != DESIGN_ID:
            own = _read(self.own_state, {}) if self.own_state else {}
            if current_id in self.own_legacy and own.get("active"):
                # Still on this plugin's own design from before the shared one: put back what ran before it.
                self._set_global(own.get("prevMode") or "none", own.get("prevDesign"))
                if own.get("prevEnabled") is False:
                    self._set_master(False)
                self.log("Widget taken off the screen, overlay settings restored.")
            if was_member or was_testing:
                shared["members"] = members
                _write(self.state_file, shared)
            if self.own_state and own.get("active"):
                _write(self.own_state, {"active": False, "shared": True})
            return
        if current_id == DESIGN_ID:
            base = self._elements(DESIGN_ID)
        else:
            # Someone else's overlay is on (or none, or an old per-widget design): it becomes the base.
            base = self._elements(current_id)
            if current_id not in self.legacy or "prevMode" not in shared:
                own = _read(self.own_state, {}) if self.own_state else {}
                if current_id in self.own_legacy and own.get("active"):
                    shared["prevMode"], shared["prevDesign"] = own.get("prevMode") or "none", own.get("prevDesign")
                    shared["prevEnabled"] = own.get("prevEnabled", True) is not False
                else:
                    shared["prevMode"], shared["prevDesign"] = _field(current, "mode") or "none", current_id
                    shared["prevEnabled"] = self._master()[0]
                members = []  # whoever was on before is no longer on the screen
        for orientation in CANVASES:
            base[orientation] = [e for e in base.get(orientation, []) if not self._mine(e)]
        if on:
            gone = self._drop_disabled(base)
            if gone:
                members = [m for m in members if m not in gone]
                testing = [m for m in testing if m not in gone]
                shared["testing"] = testing
            for orientation in CANVASES:
                own = self.element(orientation)
                base[orientation].append(self._make_room(own, base[orientation], orientation) if self.avoid_overlap else own)
            members.append(self.layer_id)
            if self.label:
                shared.setdefault("labels", {})[self.layer_id] = str(self.label)[:40]
            self._save(base)
            self._verify(True)
            self._assign_shared()
            self._take_orient(shared)
            if not self._master()[0]:
                self._set_master(True)
            self.log(f"Widget {self.layer_id} is in the shared overlay ({len(members)} widget(s) on).")
        else:
            self._save(base)
            # Widgets of plugins that do not use this block yet stay as they are, so they count too.
            ours = [e for els in base.values() for e in els if is_ours(e) and not self._mine(e)]
            if not members and not ours and _field(self._global(), "designId") == DESIGN_ID:
                if shared.get("prevDesign") in self.legacy:
                    # What ran before was an old per-widget overlay: keep its other layers (now without widgets).
                    self.log("Last widget off: the shared overlay keeps the other layers.")
                else:
                    self._set_global(shared.get("prevMode") or "none", shared.get("prevDesign"))
                    self.log("Last widget off: the overlay that ran before is back.")
                if shared.get("prevEnabled") is False:
                    self._set_master(False)
                self._give_back_orient(shared)
                for key in ("prevMode", "prevDesign", "prevEnabled"):
                    shared.pop(key, None)
            else:
                self.log(f"Widget {self.layer_id} taken out of the shared overlay.")
            (shared.get("labels") or {}).pop(self.layer_id, None)
        shared["members"] = members
        _write(self.state_file, shared)
        if self.own_state:
            _write(self.own_state, {"active": False, "shared": True})

    def _drop_disabled(self, base):
        """Jan, 07.12.2026: a widget plugin that is disabled in DynaFrame is killed at once and cannot take its
        element out of the shared overlay, so it kept one of the 3 places. When the overlay is full, take out the
        widgets of our plugins that are disabled; a waiting widget then gets the free place. The
        disabled plugin puts its widget back itself when it is enabled again (if there is room)."""
        def ours(e):
            return is_ours(e) and not self._mine(e)
        if max(sum(1 for e in els if str(_field(e, "$type") or "") == "widget" and not self._mine(e))
               for els in list(base.values()) + [[]]) < self.MAX_WIDGETS:
            return set()
        try:
            data = self.call("GET", "/plugins")
        except Exception as exc:  # noqa: BLE001
            self.log(f"Could not read the plugin list: {exc}", "warning")
            return set()
        rows = data if isinstance(data, list) else next(
            (data[k] for k in ("plugins", "items") if isinstance(data, dict) and isinstance(data.get(k), list)), [])
        rows = [r for r in rows if isinstance(r, dict)]
        if not rows:
            return set()
        on, off = set(), set()
        for row in rows:
            keys = {str(row.get(k) or "") for k in ("name", "id", "folderName")} | {
                str((row.get("installation") or {}).get("storePackId") or "")}
            keys.discard("")
            (off if row.get("enabled") is False else on).update(keys)
        gone = set()
        for orientation in CANVASES:
            keep = []
            for e in base.get(orientation, []):
                keys = {str(_field(e, "pluginName") or ""), str(_field(e, "id") or "")} - {""}
                placed = str(_field(e, "id") or "").startswith(PLACER_PREFIX)
                # Widget Placer: gone when Widget Placer itself or the widget's own plugin is disabled
                dead = (PLACER_PLUGIN in off or bool(keys & off)) if placed else (keys & off and not keys & on)
                if ours(e) and dead:
                    gone.add(str(_field(e, "id") or ""))
                    continue
                keep.append(e)
            base[orientation] = keep
        if gone:
            labels = (_read(self.state_file, {}) or {}).get("labels") or {}
            names = ", ".join(sorted(self.NAMES.get(g) or labels.get(g) or g for g in gone))
            self.log(f"Overlay full: took out the widget(s) of disabled plugin(s) ({names}) to make room.")
        return gone

    def _make_room(self, element, others, orientation):
        """Widgets at the same place would lie on top of each other: stack ours below (top half of the
        screen) or above (bottom half) the widgets it would cover."""
        canvas_h = 1080 if orientation == "landscape" else 1920
        gap = 20
        el = dict(element)
        boxes = []
        for other in others:
            if str(_field(other, "$type") or "") != "widget":
                continue
            try:
                boxes.append(tuple(float(_field(other, k) or 0) for k in ("X", "Y", "Width", "Height")))
            except (TypeError, ValueError):
                continue
        x, y, w, h = (float(el[k]) for k in ("X", "Y", "Width", "Height"))
        downwards = y + h / 2 < canvas_h / 2
        for _ in range(len(boxes) + 1):
            hit = [b for b in boxes if x < b[0] + b[2] and b[0] < x + w and y < b[1] + b[3] and b[1] < y + h]
            if not hit:
                break
            y = max(b[1] + b[3] for b in hit) + gap if downwards else min(b[1] for b in hit) - h - gap
        if y < 0 or y + h > canvas_h:
            return element  # no room: keep the chosen place
        if y != el["Y"]:
            self.log(f"Moved widget {self.layer_id} ({orientation}) to y={int(y)} so it does not cover another widget.")
            el["Y"] = int(y)
            if "YPercent" in el:
                el["YPercent"] = round(y / canvas_h * 100, 3)
        return el

    def check(self):
        """Switched on: put the widget back if the overlay for everything lost it."""
        if self._retry is not None and self._retry.is_alive():
            return False                    # a retry is already waiting (e.g. the 3-widget limit)
        try:
            main_ok = True
            if MAIN in self.wanted_screens():
                current = _field(self._global(), "designId")
                main_ok = current == DESIGN_ID and self._orient_ok() and any(
                    self._mine(e) for els in self._elements(DESIGN_ID).values() for e in els)
            if main_ok and self._remote_ok():
                return False
        except Exception:  # noqa: BLE001
            return False
        if not self._full:
            self.log("The widget is missing on a screen it should be on: putting it back.")
        self.sync(True)
        return True
