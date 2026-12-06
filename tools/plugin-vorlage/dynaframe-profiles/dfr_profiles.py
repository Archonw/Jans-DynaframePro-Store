"""DynaFrame-Profile: eine Immich-Anmeldung für alle Plugins.

Seit DynaFrame 2026.12.05 (Plugin-Plattform 16) trägt man Immich einmal unter
Plugins -> Profiles ein. Plugins holen sie sich hier, wenn ihre eigenen Felder
leer sind. Eine eigene Adresse geht immer vor; Adresse leer = Profil. Ältere DynaFrame-Versionen: "unsupported",
das Plugin arbeitet wie bisher nur mit seinen eigenen Feldern.

Route: GET {engine}/plugins/{Name}/integration-profiles/immich.v1/resolve
       (Header X-Dfr-Plugin-Credential / X-Dfr-Plugin-Generation, nur im Backend)
Antwort: {"success": true, "profile": {id, type, mode, name, serverUrl, apiKey}}
Fehler:  404 not_configured/unavailable, 409 ambiguous, 401 Prozess-Ausweis.
"""
import threading
import time

import requests

TTL = 60          # Sekunden, so oft fragt das Plugin höchstens nach
_cache = {}
_lock = threading.Lock()


def _fetch(base, headers, plugin_name, ptype):
    url = f"{base}/plugins/{plugin_name}/integration-profiles/{ptype}/resolve"
    try:
        response = requests.get(url, headers=headers, timeout=(3, 6))
    except requests.RequestException:
        return {"state": "unreachable"}
    try:
        body = response.json()
    except ValueError:
        body = {}
    body = body if isinstance(body, dict) else {}
    profile = body.get("profile")
    if response.status_code == 200 and body.get("success") and isinstance(profile, dict):
        url_value = str(profile.get("serverUrl") or "").strip()
        key_value = str(profile.get("apiKey") or "").strip()
        if not (url_value and key_value):
            return {"state": "not_configured"}
        return {"state": "ok", "name": str(profile.get("name") or ""), "serverUrl": url_value,
                "apiKey": key_value, "mode": str(profile.get("mode") or "")}
    code = str(body.get("errorCode") or "")
    if code in ("not_configured", "unavailable"):
        return {"state": "not_configured"}
    if code == "ambiguous" or response.status_code == 409:
        return {"state": "ambiguous"}
    if response.status_code in (404, 405):
        return {"state": "unsupported"}   # DynaFrame ohne Profiles
    if response.status_code in (401, 403):
        return {"state": "denied"}
    return {"state": "error"}


def resolve(base, headers, plugin_name, ptype="immich.v1", fresh=False):
    """Das Profil (mit Schlüssel!) oder {"state": ...}. Nur im Backend verwenden."""
    now = time.time()
    with _lock:
        hit = _cache.get(ptype)
        ttl = TTL if hit and hit[1].get("state") == "ok" else 10
        if hit and not fresh and now - hit[0] < ttl:
            return dict(hit[1])
    result = _fetch(base, headers, plugin_name, ptype)
    with _lock:
        _cache[ptype] = (now, result)
    return dict(result)


def immich_login(own_url, own_key, base, headers, plugin_name, fresh=False):
    """(Adresse, Schlüssel, Quelle): eigene Felder, sonst DynaFrames Immich-Profil.
    Quelle: "own", "dynaframe" oder "" (nichts da)."""
    own_url, own_key = str(own_url or "").strip(), str(own_key or "").strip()
    if own_url:  # eine eigene Adresse heißt: eigene Anmeldung (Adresse leeren = DynaFrames Profil)
        return own_url, own_key, "own"
    info = resolve(base, headers, plugin_name, "immich.v1", fresh)
    if info.get("state") == "ok":
        return info["serverUrl"], info["apiKey"], "dynaframe"
    return "", "", ""


def public(own_url, own_key, base, headers, plugin_name):
    """Für die Plugin-Seite, ohne Schlüssel: {source, state, name, serverUrl}."""
    if str(own_url or "").strip():
        return {"source": "own", "state": "", "name": "", "serverUrl": ""}
    info = resolve(base, headers, plugin_name, "immich.v1")
    return {"source": "dynaframe" if info.get("state") == "ok" else "", "state": info.get("state", ""),
            "name": info.get("name", ""), "serverUrl": info.get("serverUrl", "")}
