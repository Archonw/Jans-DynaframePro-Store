"""Playlists abgeschalteter Plugins ausschalten, und wieder an, wenn das Plugin zurückkommt.

DynaFrame beendet ein Plugin beim Abschalten sofort hart (SIGKILL, kein Aufräumen),
und eine Playlist weiß nicht, welches Plugin sie angelegt hat. Deshalb gleicht
dieses Modul von außen ab: Jedes unserer Plugins startet es (own_playlist.py tut
das von selbst), aber nur eins auf dem Rahmen arbeitet (Sperrdatei neben den
Plugin-Ordnern; stirbt der Halter, übernimmt beim nächsten Durchgang ein anderes).

Jede Minute:
- GET /plugins: welche Packs (installation.storePackId) haben nur abgeschaltete Plugins.
- GET /dynamic-scenes: Szene -> Pack (packageId; immich-slideshow gehört zum Pack immich).
- GET /playlists (+ /items): Eine eingeschaltete Playlist, die NUR Szenen solcher Packs enthält,
  wird ausgeschaltet (PUT isEnabled false) und in der gemeinsamen Datei gemerkt.
- Gemerkte Playlists, deren Plugin wieder an ist, werden wieder eingeschaltet.
  Nur die, die wir selbst ausgeschaltet haben. Schaltet jemand eine gemerkte
  Playlist von Hand wieder an, solange das Plugin aus ist, bleibt sie an.
- Playlisten mit Fotos, Ordnern oder Szenen anderer Packs bleiben unberührt,
  ebenso die gerade laufende Playlist (nächster Durchgang).

Einbau ohne own_playlist.py:
    import playlist_sync
    playlist_sync.start(engine_call, log)      # engine_call(method, path, payload=None)
"""

import fcntl
import json
import os
import threading
import time
from pathlib import Path

VERSION = 1
EVERY = 60
HOME = Path(__file__).resolve().parent.parent   # .../dfr/plugins (Ordner aller Plugins)
if not os.access(HOME, os.W_OK):
    HOME = Path.home() / ".cache"
STATE_FILE = HOME / ".jans-playlist-sync.json"
LOCK_FILE = HOME / ".jans-playlist-sync.lock"

# Szenen-Pack -> Plugin-Pack, wo die Kennungen abweichen
ALIASES = {"immich-slideshow": "immich"}

_started = False
_start_lock = threading.Lock()


def _rows(data, *keys):
    if isinstance(data, dict):
        for key in keys:
            if isinstance(data.get(key), list):
                return data[key]
        return []
    return data if isinstance(data, list) else []


def _load():
    try:
        data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _save(data):
    tmp = STATE_FILE.with_name(STATE_FILE.name + f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps(data, indent=1), encoding="utf-8")
    tmp.replace(STATE_FILE)


def off_packs(plugins):
    """Packs, deren Plugins alle abgeschaltet sind -> und alle Packs mit Plugin."""
    on, seen = set(), set()
    for row in _rows(plugins, "plugins", "items"):
        if not isinstance(row, dict):
            continue
        pack = ((row.get("installation") or {}).get("storePackId") or "").strip()
        if not pack:
            continue
        seen.add(pack)
        if row.get("enabled") is not False:
            on.add(pack)
    return seen - on, seen


def scene_packs(scenes):
    """Szenen-Kennungen (Zahl und Name) -> Pack."""
    packs = {}
    for row in _rows(scenes, "scenes", "dynamicScenes", "items"):
        if not isinstance(row, dict) or not row.get("packageId"):
            continue
        for key in ("id", "sceneId", "key", "slug"):
            if row.get(key) not in (None, ""):
                packs[str(row[key])] = ALIASES.get(row["packageId"], row["packageId"])
    return packs


def scenes_only(playlist):
    """Vorfilter aus der Liste (dort ist items leer): nur Szenen, keine Fotos/Ordner."""
    def n(key):
        try:
            return int(playlist.get(key) or 0)
        except (TypeError, ValueError):
            return 1
    return (n("dynamicSceneCount") > 0 and n("mediaItemCount") == 0 and n("directoryCount") == 0
            and not playlist.get("directoryPath"))


def playlist_packs(items, packs):
    """Die Packs der Szenen einer Playlist, oder None, wenn sie etwas anderes enthält."""
    items = _rows(items, "items")
    if not items:
        return None
    found = set()
    for item in items:
        if not isinstance(item, dict):
            return None
        pack = None
        for key in ("dynamicSceneId", "sceneId"):
            if item.get(key) not in (None, ""):
                pack = packs.get(str(item[key])) or pack
        if pack is None:
            return None      # Foto, Ordner oder fremde Szene
        found.add(pack)
    return found


def sync_once(engine_call, log):
    raw = [engine_call("GET", path) for path in ("/plugins", "/dynamic-scenes", "/playlists")]
    if any(not isinstance(data, (list, dict)) for data in raw):
        return          # eine Antwort fehlt: lieber nichts tun als Gemerktes verlieren
    off, known = off_packs(raw[0])
    packs = scene_packs(raw[1])
    playlists = {str(p["id"]): p for p in _rows(raw[2], "playlists")
                 if isinstance(p, dict) and p.get("id") is not None}
    if not playlists or not known:
        return
    try:
        status = engine_call("GET", "/slideshow/status") or {}
    except Exception:
        status = {}
    playing = str(status.get("activePlaylistId") or "")
    state = _load()
    hidden = state.setdefault("hidden", {})
    changed = False

    # 1. Gemerkte: wieder einschalten, wenn das Plugin zurück ist.
    for pid, note in list(hidden.items()):
        row = playlists.get(pid)
        if row is None:
            hidden.pop(pid)
            changed = True
            continue
        still_off = bool(set(note.get("packs") or []) & off)
        if still_off:
            if row.get("isEnabled") and not note.get("userOn"):
                note["userOn"] = True       # von Hand wieder angeschaltet: in Ruhe lassen
                changed = True
            continue
        if not row.get("isEnabled") and not note.get("userOn"):
            engine_call("PUT", f"/playlists/{row['id']}", {"isEnabled": True})
            log(f"Playlist {row.get('name')} wieder eingeschaltet (Plugin ist wieder an).")
        hidden.pop(pid)
        changed = True

    # 2. Neue: ausschalten, wenn alle ihre Szenen zu abgeschalteten Plugins gehören.
    if off:
        for pid, row in playlists.items():
            if pid in hidden or not row.get("isEnabled") or pid == playing or not scenes_only(row):
                continue
            found = playlist_packs(engine_call("GET", f"/playlists/{row['id']}/items"), packs)
            if not found or not found <= off or not found <= known:
                continue
            engine_call("PUT", f"/playlists/{row['id']}", {"isEnabled": False})
            hidden[pid] = {"name": row.get("name"), "packs": sorted(found), "at": int(time.time())}
            changed = True
            log(f"Playlist {row.get('name')} ausgeschaltet, solange {', '.join(sorted(found))} aus ist.")
    if changed:
        state["version"] = VERSION
        _save(state)


def _loop(engine_call, log, stop_event, every):
    lock, last = None, ""
    while not (stop_event and stop_event.is_set()):
        try:
            if lock is None:
                handle = open(LOCK_FILE, "a+")
                try:
                    fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    lock = handle          # bleibt offen, solange dieser Prozess lebt
                except OSError:
                    handle.close()
            if lock is not None:
                sync_once(engine_call, log)
            last = ""
        except Exception as exc:  # Engine kurz weg o. ä.: nächster Durchgang
            if str(exc) != last:       # dieselbe Meldung nicht jede Minute
                last = str(exc)
                try:
                    log(f"Playlist-Abgleich: {exc}", "warning")
                except Exception:
                    pass
        if stop_event:
            stop_event.wait(every)
        else:
            time.sleep(every)


def start(engine_call, log=lambda text, level="info": None, stop_event=None, every=EVERY, delay=90):
    """Einmal pro Prozess; startet nach `delay` Sekunden (Boot in Ruhe lassen)."""
    global _started
    with _start_lock:
        if _started:
            return
        _started = True

    def run():
        if stop_event is not None:
            if stop_event.wait(delay):
                return
        else:
            time.sleep(delay)
        _loop(engine_call, log, stop_event, every)

    threading.Thread(target=run, name="playlist-sync", daemon=True).start()
