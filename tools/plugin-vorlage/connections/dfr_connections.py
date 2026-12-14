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
