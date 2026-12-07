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
  wird weggeräumt (Jans Wahl 06.12.2026, DynaFrame zeigt ausgeschaltete Playlists weiter an):
  Name, Beschreibung, Reihenfolge, Dauer und Einträge kommen in die gemeinsame Datei, dann
  DELETE. Kommt das Plugin wieder, wird sie mit denselben Werten neu angelegt (neue ID;
  own_playlist.py übernimmt sie über moved()). Automationen spielen Playlists per Name ab.
  Vor dem Löschen vergisst das (gestoppte) Plugin die ID in data/own_playlist.json, damit
  es sie nicht für „vom Nutzer gelöscht“ hält (auch ältere Versionen).
- Nur ausgeschaltet (PUT isEnabled false) statt gelöscht wird eine Playlist, wenn ihr Plugin
  trotzdem läuft oder ihre ID in der Quick-Mix-Auswahl/als gespeicherte Playlist steht. Schaltet jemand so eine Playlist von Hand wieder an,
  solange das Plugin aus ist, bleibt sie an.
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
EVERY = 120                     # Sekunden; 120 statt 60 seit dem Ressourcen-Check 07.12.2026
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


# Felder, die beim Neuanlegen zurückkommen
KEEP = ("orderBy", "defaultDurationSeconds", "defaultOverlayName", "mediaTypes", "isEnabled")
ITEM_KEEP = ("customDurationSeconds", "playbackMode", "isEnabled")


def plugin_dirs(plugins):
    """Pack -> [(Plugin-Ordner, läuft?)]."""
    dirs = {}
    for row in _rows(plugins, "plugins", "items"):
        if isinstance(row, dict):
            pack = ((row.get("installation") or {}).get("storePackId") or "").strip()
            if pack and row.get("folderPath"):
                dirs.setdefault(pack, []).append((Path(row["folderPath"]), bool(row.get("running"))))
    return dirs


def can_delete(found, dirs):
    """Nur löschen, solange keins der Plugins läuft (dann ändert niemand seine Dateien)."""
    for pack in found:
        rows = dirs.get(pack) or []
        if not rows or any(running for _, running in rows):
            return False
    return True


def release(found, dirs, playlist_id):
    """Im own_playlist.json der (gestoppten) Plugins die ID vergessen. So hält ein Plugin
    die Playlist beim Wiederkommen nicht für „vom Nutzer gelöscht“ (das würde
    „Eine Playlist dafür“ auf Nein stellen), sondern übernimmt die neu angelegte über
    den Namen oder legt sie selbst wieder an. Geht auch mit älteren Plugin-Versionen."""
    for pack in found:
        for folder, _ in dirs.get(pack) or []:
            # own_playlist.py: {"id"}; ältere eigene Logik (Growing Up, Fußball Live …): state.json {"ownerPlaylistId"}
            for name, key, flag in (("own_playlist.json", "id", "deleted"),
                                    ("state.json", "ownerPlaylistId", "ownerPlaylistDeleted")):
                path = folder / "data" / name
                try:
                    data = json.loads(path.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    continue
                if isinstance(data, dict) and str(data.get(key)) == str(playlist_id):
                    data.update({key: None, flag: False})
                    tmp = path.with_name(path.name + ".sync.tmp")
                    tmp.write_text(json.dumps(data), encoding="utf-8")
                    tmp.replace(path)


def snapshot(row, items):
    snap = {key: row.get(key) for key in KEEP if row.get(key) is not None}
    snap.update(name=row.get("name"), description=row.get("description") or "")
    snap["items"] = [dict({k: i.get(k) for k in ITEM_KEEP if i.get(k) is not None},
                          sceneId=i.get("sceneId"), dynamicSceneId=i.get("dynamicSceneId"))
                     for i in _rows(items, "items") if isinstance(i, dict)]
    return snap


def recreate(engine_call, snap, scenes_by_key):
    created = engine_call("POST", "/playlists", {"name": snap["name"], "description": snap.get("description", "")}) or {}
    new_id = created.get("id") or (created.get("playlist") or {}).get("id")
    if not new_id:
        raise RuntimeError(f"Playlist {snap['name']} konnte nicht neu angelegt werden")
    for item in snap.get("items") or []:
        scene = scenes_by_key.get(str(item.get("sceneId"))) or item.get("dynamicSceneId")
        body = {k: item[k] for k in ITEM_KEEP if k in item}
        body["dynamicSceneId"] = scene
        engine_call("POST", f"/playlists/{new_id}/items", body)
    rest = {k: snap[k] for k in KEEP if k in snap}
    if rest:
        engine_call("PUT", f"/playlists/{new_id}", rest)
    return new_id


def moved(old_id):
    """Für own_playlist.py: ("hidden", None), solange die Playlist weggeräumt ist,
    ("new", id) nach dem Neuanlegen, sonst (None, None)."""
    state = _load()
    old_id = str(old_id)
    note = (state.get("hidden") or {}).get(old_id)
    if note and note.get("deleted"):
        return "hidden", None
    new_id = (state.get("recreated") or {}).get(old_id)
    return ("new", new_id) if new_id else (None, None)


def sync_once(engine_call, log):
    raw = [engine_call("GET", path) for path in ("/plugins", "/dynamic-scenes", "/playlists")]
    if any(not isinstance(data, (list, dict)) for data in raw):
        return          # eine Antwort fehlt: lieber nichts tun als Gemerktes verlieren
    off, known = off_packs(raw[0])
    dirs = plugin_dirs(raw[0])
    packs = scene_packs(raw[1])
    scenes_by_key = {str(r.get("sceneId")): r.get("id") for r in _rows(raw[1], "scenes", "dynamicScenes")
                     if isinstance(r, dict) and r.get("sceneId")}
    playlists = {str(p["id"]): p for p in _rows(raw[2], "playlists")
                 if isinstance(p, dict) and p.get("id") is not None}
    if not known:
        return
    try:
        status = engine_call("GET", "/slideshow/status") or {}
    except Exception:
        status = {}
    playing = str(status.get("activePlaylistId") or "")
    state = _load()
    hidden = state.setdefault("hidden", {})
    recreated = state.setdefault("recreated", {})
    names = {p.get("name") for p in playlists.values()}
    pinned = pinned_ids(engine_call)
    may_delete = lambda pid, found: pinned is not None and pid not in pinned and can_delete(found, dirs)
    changed = False

    def save():
        state["version"] = VERSION
        _save(state)

    # 1. Gemerkte: zurückholen, wenn das Plugin wieder an ist.
    for pid, note in list(hidden.items()):
        still_off = bool(set(note.get("packs") or []) & off)
        if note.get("deleted"):
            if still_off:
                continue
            snap = note.get("snapshot") or {}
            if snap.get("name") in names:          # schon wieder da (von Hand oder vom Plugin)
                hidden.pop(pid); save(); continue
            new_id = recreate(engine_call, snap, scenes_by_key)
            recreated[pid] = new_id
            hidden.pop(pid); save()
            log(f"Playlist {snap.get('name')} neu angelegt ({new_id}), Plugin ist wieder an.")
            continue
        row = playlists.get(pid)
        if row is None:
            hidden.pop(pid); changed = True
            continue
        if still_off:
            if row.get("isEnabled") and not note.get("userOn"):
                note["userOn"] = True       # von Hand wieder angeschaltet: in Ruhe lassen
                changed = True
            elif not note.get("userOn") and pid != playing and may_delete(pid, note.get("packs") or []):
                # früher nur ausgeschaltet: jetzt ganz wegräumen (war vorher an)
                snap = snapshot(row, engine_call("GET", f"/playlists/{row['id']}/items"))
                snap["isEnabled"] = True
                note.update(deleted=True, snapshot=snap)
                save()
                release(note["packs"], dirs, row["id"])
                engine_call("DELETE", f"/playlists/{row['id']}")
                log(f"Playlist {row.get('name')} weggeräumt, solange {', '.join(note['packs'])} aus ist.")
            continue
        if not row.get("isEnabled") and not note.get("userOn"):
            engine_call("PUT", f"/playlists/{row['id']}", {"isEnabled": True})
            log(f"Playlist {row.get('name')} wieder eingeschaltet (Plugin ist wieder an).")
        hidden.pop(pid)
        changed = True

    # 2. Neue: wegräumen (oder nur ausschalten), wenn alle Szenen zu abgeschalteten Plugins gehören.
    if off:
        for pid, row in playlists.items():
            if pid in hidden or not row.get("isEnabled") or pid == playing or not scenes_only(row):
                continue
            items = engine_call("GET", f"/playlists/{row['id']}/items")
            found = playlist_packs(items, packs)
            if not found or not found <= off or not found <= known:
                continue
            note = {"name": row.get("name"), "packs": sorted(found), "at": int(time.time())}
            if may_delete(pid, found):
                note.update(deleted=True, snapshot=snapshot(row, items))
                hidden[pid] = note
                save()                                # erst merken, dann löschen
                release(found, dirs, row["id"])
                engine_call("DELETE", f"/playlists/{row['id']}")
                log(f"Playlist {row.get('name')} weggeräumt, solange {', '.join(sorted(found))} aus ist.")
            else:
                engine_call("PUT", f"/playlists/{row['id']}", {"isEnabled": False})
                hidden[pid] = note
                changed = True
                log(f"Playlist {row.get('name')} ausgeschaltet, solange {', '.join(sorted(found))} aus ist.")
    if len(recreated) > 200:
        for key in list(recreated)[:-200]:
            recreated.pop(key)
    if changed:
        save()


def pinned_ids(engine_call):
    """Playlists in der Quick-Mix-Auswahl oder als gespeicherte Playlist gewählt: die werden
    nur ausgeschaltet, nicht gelöscht (die Auswahl hängt an der ID)."""
    ids = set()
    try:
        sel = engine_call("GET", "/playback-selection/state") or {}
        qm = sel.get("quickMixState") or {}
        ids |= {str(i) for i in qm.get("enabledSavedPlaylistIds") or []}
        if sel.get("savedPlaylistId") is not None:
            ids.add(str(sel["savedPlaylistId"]))
    except Exception:
        return None                    # unbekannt: dann lieber gar nichts löschen
    return ids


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
