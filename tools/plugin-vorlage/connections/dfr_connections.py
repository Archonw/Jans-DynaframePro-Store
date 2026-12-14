"""Logins from the Connections plugin (enter once, use in every plugin). Jan, 14.12.2026.

Usage in a plugin (keep the plugin's own fields as fallback):

    import dfr_connections
    login = dfr_connections.login("homeassistant")     # {"url", "token"} or None
    if login is None:
        login = {"url": values["Url"], "token": values["Token"]}   # own fields as before
    dfr_connections.status("homeassistant")            # for the page, see STATUS below

Services and what comes back:
    homeassistant  {url, token}
    musicassistant {url, token}        token may be ""
    jellyfin       {url, apiKey, user} user may be ""
    webdav         {url, user, password}
    immich         {url, apiKey}       DynaFrame's own Immich profile first
    plex {url, token} · ollama {url} · audiobookshelf {url, token}
    spotify / opensky / twitch / kick {clientId, clientSecret} · trakt {clientId}
    tmdb / tankerkoenig / aisstream / googlemaps / windy / youtube / anthropic / gemini {apiKey}
    mapbox / hardcover {token} · telegram {botToken}

The first call of a plugin is "pending" until the owner allows it on the Connections page;
call again later (the answer is cached for 60 s, a refusal for 20 s). Never store the login in
the plugin's own settings; ask again after a restart.
"""
import json
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

PORTS = (8093, 8094, 8095, 8096)
STATUS = {
    "ok": ["Zugang aus Connections", "Login from Connections", "Acceso desde Connections"],
    "pending": ["Wartet auf dein OK in Connections", "Waiting for your OK in Connections", "Esperando tu permiso en Connections"],
    "denied": ["In Connections abgelehnt", "Denied in Connections", "Rechazado en Connections"],
    "not-set-up": ["In Connections noch nicht eingerichtet", "Not set up in Connections yet", "Aún sin configurar en Connections"],
    "missing": ["Connections ist nicht installiert", "Connections is not installed", "Connections no está instalado"],
}
_cache = {}      # service -> (time, ttl, login or None, status)
_port = {"value": None}


def _ports():
    if _port["value"]:
        yield _port["value"]
    try:   # Connections writes the port it got, in case 8093 was taken
        here = Path(__file__).resolve().parent
        endpoint = json.loads((here.parent / "Connections" / "data" / "endpoint.json").read_text())
        yield int(endpoint["port"])
    except (OSError, ValueError, KeyError, TypeError):
        pass
    yield from PORTS


def _ask(service, timeout):
    seen = set()
    for port in _ports():
        if port in seen:
            continue
        seen.add(port)
        url = f"http://127.0.0.1:{port}/v1/login/{service}"
        try:
            with urlopen(url, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            _port["value"] = port
            return (data.get("login") or None), "ok"
        except HTTPError as exc:
            try:
                data = json.loads(exc.read().decode("utf-8"))
            except (ValueError, OSError):
                data = {}
            if "status" in data:            # Connections answered
                _port["value"] = port
                return None, str(data["status"])
        except (URLError, OSError, ValueError):
            continue
    return None, "missing"


def login(service, timeout=3):
    """The login for service from Connections, or None (then use the plugin's own fields)."""
    now = time.time()
    hit = _cache.get(service)
    if hit and now - hit[0] < hit[1]:
        return hit[2]
    data, status = _ask(service, timeout)
    _cache[service] = (now, 60 if status == "ok" else 20, data, status)
    return data


def status(service):
    """'ok' | 'pending' | 'denied' | 'not-set-up' | 'missing' | 'unknown-caller' (after login())."""
    hit = _cache.get(service)
    return hit[3] if hit else "missing"


def status_text(service, lang_index=1):
    return STATUS.get(status(service), STATUS["missing"])[lang_index]


def forget(service=None):
    """Drop the cached answer (e.g. after a 401 from the server: the login may have changed)."""
    if service is None:
        _cache.clear()
    else:
        _cache.pop(service, None)


# Hint for the plugin page, shown in each login card (Jan, 14.12.2026): tells people they can
# enter the login once in Connections instead. Put it in the page state, e.g.
#     state["hub"] = {"musicassistant": dfr_connections.hint("musicassistant", lang, bool(values["MaUrl"]))}
# and show it with hub_note.js (hubNote(el("hubNote-musicassistant"), state.hub.musicassistant)).
HINTS = {
    "missing": [
        "Tipp: Mit dem Plugin „Connections“ aus dem Store gibst du diese Zugangsdaten nur einmal für alle Plugins ein. Dann kannst du die Felder hier leer lassen.",
        "Tip: with the \"Connections\" plugin from the store you enter this login only once for all plugins. Then you can leave these fields empty.",
        "Consejo: con el plugin \"Connections\" de la tienda introduces este acceso una sola vez para todos los plugins. Así puedes dejar vacíos estos campos.",
    ],
    "not-set-up": [
        "Connections ist installiert: Trag {name} einmal dort ein und lass die Felder hier leer.",
        "Connections is installed: enter {name} there once and leave these fields empty.",
        "Connections está instalado: introduce {name} allí una vez y deja vacíos estos campos.",
    ],
    "pending": [
        "Erlaube dieses Plugin auf der Connections-Seite, dann nutzt es {name} von dort und du kannst die Felder hier leer lassen.",
        "Allow this plugin on the Connections page, then it uses {name} from there and you can leave these fields empty.",
        "Permite este plugin en la página de Connections; así usa {name} de allí y puedes dejar vacíos estos campos.",
    ],
    "denied": [
        "Du hast diesem Plugin {name} in Connections verweigert. Auf der Connections-Seite kannst du das ändern.",
        "You denied {name} to this plugin in Connections. You can change that on the Connections page.",
        "Has denegado {name} a este plugin en Connections. Puedes cambiarlo en la página de Connections.",
    ],
    "ok": [
        "Nutzt {name} aus Connections. Was du hier einträgst, hat Vorrang.",
        "Uses {name} from Connections. Anything you enter here takes priority.",
        "Usa {name} de Connections. Lo que introduzcas aquí tiene prioridad.",
    ],
    "own": [
        "Nutzt die eigenen Zugangsdaten hier. Leer lassen, um die aus Connections zu nehmen.",
        "Uses the login entered here. Leave it empty to use the one from Connections.",
        "Usa el acceso introducido aquí. Déjalo vacío para usar el de Connections.",
    ],
}
NAMES = {"homeassistant": "Home Assistant", "musicassistant": "Music Assistant", "jellyfin": "Jellyfin",
         "webdav": "WebDAV", "immich": "Immich", "plex": "Plex", "ollama": "Ollama",
         "audiobookshelf": "Audiobookshelf", "spotify": "Spotify", "tmdb": "TMDB", "tankerkoenig": "Tankerkönig",
         "aisstream": "aisstream.io", "opensky": "OpenSky", "googlemaps": "Google Maps", "mapbox": "Mapbox",
         "windy": "Windy", "twitch": "Twitch", "kick": "Kick", "youtube": "YouTube", "telegram": "Telegram",
         "trakt": "Trakt", "hardcover": "Hardcover", "anthropic": "Claude", "gemini": "Gemini"}


def hint(service, lang_index=1, own_set=False):
    """{"state", "text"} for the page. own_set = the plugin's own fields are filled.
    With empty own fields it asks Connections (cached), so the plugin shows up there to be allowed.
    With own fields it asks nothing and only says that Connections could take over."""
    lang_index = lang_index if lang_index in (0, 1, 2) else 1
    name = NAMES.get(service, service)
    if own_set:
        if not installed():
            return {"state": "own", "text": ""}
        return {"state": "own", "text": HINTS["own"][lang_index].format(name=name)}
    login(service, timeout=1.5)
    state = status(service)
    if state not in HINTS:
        state = "missing"
    return {"state": state, "text": HINTS[state][lang_index].format(name=name)}


def installed():
    """Is the Connections plugin in the plugins folder (next to this plugin)?"""
    try:
        return (Path(__file__).resolve().parent.parent / "Connections" / "plugin.py").exists()
    except OSError:
        return False


def lang_index(language):
    """'de' -> 0, 'en' -> 1, 'es' -> 2 (anything else: English)."""
    return {"de": 0, "en": 1, "es": 2}.get(str(language or "").lower()[:2], 1)


def hints(values, fields, language="en"):
    """state["hub"] in one go: fields = {"musicassistant": "MaUrl", "spotify": "SpotifyClientId"}
    (the plugin's own setting that, when filled, means it uses its own login)."""
    index = lang_index(language)
    return {service: hint(service, index, bool(str(values.get(field) or "").strip()))
            for service, field in fields.items()}


def fill(values, mapping):
    """Copy of values with empty own login fields filled from Connections (never save the result!).
    mapping = {"homeassistant": {"HaUrl": "url", "HaToken": "token"}}; the FIRST own field decides:
    filled by the user -> their login stays; empty -> the whole login comes from Connections."""
    out = dict(values)
    for service, fields in mapping.items():
        names = list(fields)
        if not names or str(out.get(names[0]) or "").strip():
            continue
        hub = login(service)
        if hub:
            for own, theirs in fields.items():
                out[own] = hub.get(theirs) or ""
    return out
