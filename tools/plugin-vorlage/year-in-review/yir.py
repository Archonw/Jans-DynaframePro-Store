"""Year in Review (clusterflux) für Jans Plugins (tools/plugin-vorlage/year-in-review).

Year in Review spielt das Jahr als kurze Show auf dem Rahmen ab. Ein Plugin gibt
Karten dazu, indem es ~/yearinreview/<pack-id>/<jahr>/review.json schreibt
(review_data.py von clusterflux, unverändert daneben).

Pflicht: Schalter „Share with Year in Review“, ab Werk AUS. Solange er aus ist,
schreibt dieses Modul nichts nach ~/yearinreview (add/tally tun nichts). Wird er
ausgeschaltet, nimmt es die Karten dieses Jahres zurück (withdraw).

    import yir
    SCHEMA.update(yir.SCHEMA)                     # bzw. SETTINGS.update(...)
    yir.bind(settings, "travel-map", "TravelMap", log)   # nach def settings()
    yir.start(build)                              # in main(), einmal
    yir.add("games")                              # zählt nur, wenn an
    yir.tally("songs", "Titel – Künstler")        # Rangliste fürs Jahr
    yir.status()                                  # für /api/state

`build(ctx)` gibt das review-dict (ohne v/year/plugin/through, die setzt yir)
oder None zurück, wenn es noch nichts zu zeigen gibt. ctx hat .year, .today,
.days (DailyRollup-YearView), .tally(name), .lang, .t(de, en, es), .day(iso),
.month(n) und .number(x). Bilder: build gibt {"review": {...}, "media": {...}}.
"""

import atexit
import json
import os
import re
import threading
import time
from datetime import date
from pathlib import Path

import review_data

KEY = "ShareYearInReview"
SCHEMA = {KEY: {"kind": "bool", "default": False}}

PUBLISH_SECONDS = 30 * 60       # bei neuen Zahlen spätestens nach so langer Zeit veröffentlichen
CHECK_SECONDS = 60              # so oft auf den Schalter schauen
TALLY_LIMIT = 400               # so viele Einträge je Rangliste, die kleinsten fliegen raus
MAX_MEDIA = 2 * 1024 * 1024

MONTHS = {
    "de": ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"],
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
    "es": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"],
}
SHORT = {
    "de": ["JAN", "FEB", "MÄR", "APR", "MAI", "JUN", "JUL", "AUG", "SEP", "OKT", "NOV", "DEZ"],
    "en": ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"],
    "es": ["ENE", "FEB", "MAR", "ABR", "MAY", "JUN", "JUL", "AGO", "SEP", "OCT", "NOV", "DIC"],
}
LETTERS = {
    "de": list("JFMAMJJASOND"),
    "en": list("JFMAMJJASOND"),
    "es": list("EFMAMJJASOND"),
}

_state = {
    "getter": None, "id": "", "plugin": "", "log": None, "rollup": None, "module": None,
    "build": None, "on": None, "dirty": True, "published_at": 0.0, "problem": "",
    "cards": 0, "photos": 0, "through": "", "started": False, "unique": {}, "tallies": {},
}
_lock = threading.Lock()
_wake = threading.Event()


def _say(message, level="info"):
    log = _state["log"]
    if log:
        try:
            log(message, level)
        except TypeError:
            try:
                log(message)
            except Exception:
                pass
        except Exception:
            pass


def bind(getter, module_id, plugin_name, log=None):
    """getter() liefert die Einstellungen (dict); module_id = Store-Pack-ID."""
    _state.update(getter=getter, id=module_id, plugin=plugin_name, log=log)
    _state["rollup"] = review_data.DailyRollup(module_id)
    _state["module"] = review_data.Module(module_id, log=lambda m, lvl="warning": _say("Year in Review: " + m, lvl))


_active = {"at": 0.0, "on": False}


def active():
    """Schalter an? (höchstens alle 5 s aus den Einstellungen gelesen: Zählstellen sind häufig)"""
    if time.monotonic() - _active["at"] < 5:
        return _active["on"]
    try:
        values = _state["getter"]() if _state["getter"] else {}
        on = bool(isinstance(values, dict) and values.get(KEY))
    except Exception:  # noqa: BLE001 - Einstellungen kaputt: lieber nichts teilen
        on = False
    _active.update(at=time.monotonic(), on=on)
    return on


def refresh():
    """Nach dem Speichern der Einstellungen: Schalter sofort neu lesen."""
    _active["at"] = 0.0
    _wake.set()


def language():
    try:
        return str((_state["getter"]() or {}).get("Language") or "en")[:2]
    except Exception:  # noqa: BLE001
        return "en"


# ---------------------------------------------------------------- zählen

def add(key, amount=1, day=None):
    if active() and _state["rollup"]:
        _state["rollup"].add(key, amount, day)
        _state["dirty"] = True


def highest(key, value, day=None):
    if active() and _state["rollup"]:
        _state["rollup"].highest(key, value, day)
        _state["dirty"] = True


def put(key, value, day=None):
    if active() and _state["rollup"]:
        _state["rollup"].put(key, value, day)
        _state["dirty"] = True


def add_unique(key, item, day=None):
    """Zählt item höchstens einmal am Tag (z. B. jedes Flugzeug einmal)."""
    if not active():
        return False
    name = day or date.today().isoformat()
    with _lock:
        seen = _state["unique"].setdefault(key, {"day": name, "items": set()})
        if seen["day"] != name:
            seen.update(day=name, items=set())
        if item in seen["items"]:
            return False
        seen["items"].add(item)
        if len(seen["items"]) > 200000:
            seen["items"].clear()
    add(key, 1, day)
    return True


class Tally:
    """Rangliste fürs Jahr: ~/yearinreview/<id>/tally-<jahr>.json {name: {item: {n, extra}}}."""

    def __init__(self, module_dir, year):
        self.path = Path(module_dir) / f"tally-{year}.json"
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            data = {}
        self.data = data if isinstance(data, dict) else {}
        self.saved_at = time.monotonic()
        self.dirty = False

    def add(self, name, item, amount=1, extra=None):
        rows = self.data.setdefault(name, {})
        row = rows.setdefault(item, {"n": 0})
        row["n"] = round(row.get("n", 0) + amount, 3)
        if extra:
            row.update({k: v for k, v in extra.items() if v not in (None, "")})
        if len(rows) > TALLY_LIMIT:
            for drop, _ in sorted(rows.items(), key=lambda kv: kv[1].get("n", 0))[: len(rows) - TALLY_LIMIT]:
                rows.pop(drop, None)
        self.dirty = True

    def top(self, name, count=5):
        rows = self.data.get(name) or {}
        return [dict(row, item=item) for item, row in sorted(rows.items(), key=lambda kv: -kv[1].get("n", 0))[:count]]

    def save(self, force=False):
        if not self.dirty or (not force and time.monotonic() - self.saved_at < review_data.ROLLUP_SAVE_SECONDS):
            return
        try:
            review_data._write_json(self.path, self.data)
            self.dirty = False
        except OSError:
            pass
        self.saved_at = time.monotonic()


def _tally(year=None):
    year = int(year or date.today().year)
    with _lock:
        found = _state["tallies"].get(year)
        if found is None:
            found = _state["tallies"][year] = Tally(review_data.module_dir(_state["id"]), year)
        return found


def tally(name, item, amount=1, extra=None):
    """Ein Eintrag mehr für die Rangliste name (nur wenn geteilt wird)."""
    if not active() or not item:
        return
    found = _tally()
    with _lock:
        found.add(name, str(item)[:120], amount, extra)
        found.save()
    _state["dirty"] = True


def save():
    if _state["rollup"]:
        try:
            _state["rollup"].save()
        except Exception:  # noqa: BLE001
            pass
    with _lock:
        for found in _state["tallies"].values():
            found.save(force=True)


def touch():
    """Das Plugin hat neue Zahlen (ohne add/tally): bald neu veröffentlichen."""
    _state["dirty"] = True
    _wake.set()


# ---------------------------------------------------------------- veröffentlichen

class Context:
    def __init__(self, year):
        self.year = year
        self.today = date.today()
        self.lang = language()
        self.days = _state["rollup"].year(year) if _state["rollup"] else review_data.YearView({})

    def t(self, de, en, es=None):
        return {"de": de, "es": es or en}.get(self.lang, en)

    def tally(self, name, count=5):
        return _tally(self.year).top(name, count)

    def number(self, value, decimals=0):
        text = review_data.number(value, decimals)
        if self.lang in ("de", "es"):
            text = text.replace(",", "\0").replace(".", ",").replace("\0", ".")
        return text

    def day(self, iso):
        try:
            y, m, d = (int(x) for x in str(iso)[:10].split("-"))
        except ValueError:
            return ""
        return f"{d} {SHORT.get(self.lang, SHORT['en'])[m - 1]}"

    def month(self, n):
        return MONTHS.get(self.lang, MONTHS["en"])[int(n) - 1]

    def months(self, values):
        letters = LETTERS.get(self.lang, LETTERS["en"])
        return [{"label": letters[i], "value": max(0, round(values[i], 1)), "name": self.month(i + 1).upper()[:16]}
                for i in range(12)]

    def through(self):
        return self.today.isoformat() if self.today.year == self.year else f"{self.year}-12-31"


def fetch_image(url, timeout=10):
    """Bild von url: (bytes, endung) oder None. Nur jpg/png/webp bis 2 MB; zwischengespeichert
    in ~/yearinreview/<id>/cache (nur wenn geteilt wird, also nur dann aufrufen)."""
    if not url or not str(url).startswith(("http://", "https://")):
        return None
    import hashlib
    cache = review_data.module_dir(_state["id"]) / "cache"
    key = hashlib.sha256(str(url).encode()).hexdigest()[:24]
    for ext in ("jpg", "png", "webp"):
        hit = cache / f"{key}.{ext}"
        if hit.is_file():
            try:
                return hit.read_bytes(), ext
            except OSError:
                break
    try:
        import requests
        res = requests.get(url, timeout=timeout, headers={"User-Agent": "DynaFrame-YearInReview/1"})
        kind = res.headers.get("Content-Type", "").split(";")[0].strip()
        ext = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}.get(kind)
        if res.ok and ext and 0 < len(res.content) <= MAX_MEDIA:
            try:
                cache.mkdir(parents=True, exist_ok=True)
                (cache / f"{key}.{ext}").write_bytes(res.content)
                files = sorted(cache.iterdir(), key=lambda f: f.stat().st_mtime)
                for old in files[:-60]:
                    old.unlink()
            except OSError:
                pass
            return res.content, ext
    except Exception:  # noqa: BLE001
        pass
    return None


def shrink(path_or_bytes, longest=1280):
    """Foto auf longest Pixel verkleinern (Pillow, wenn da), als JPEG-bytes; sonst unverändert."""
    try:
        from io import BytesIO
        from PIL import Image, ImageOps
        img = Image.open(BytesIO(path_or_bytes) if isinstance(path_or_bytes, (bytes, bytearray)) else path_or_bytes)
        img = ImageOps.exif_transpose(img).convert("RGB")
        img.thumbnail((longest, longest))
        out = BytesIO()
        img.save(out, "JPEG", quality=82)
        return out.getvalue()
    except Exception:  # noqa: BLE001
        if isinstance(path_or_bytes, (bytes, bytearray)):
            return bytes(path_or_bytes)
        try:
            return Path(path_or_bytes).read_bytes()
        except OSError:
            return None


def _cut(value, limit):
    value = str(value or "")
    return value if len(value) <= limit else value[: limit - 1].rstrip() + "…"


def _media_ok(media):
    good = {}
    for name, source in (media or {}).items():
        try:
            size = len(source) if isinstance(source, (bytes, bytearray)) else os.path.getsize(source)
        except OSError:
            continue
        if 0 < size <= MAX_MEDIA and re.match(r"^[A-Za-z0-9_.-]+\.(jpg|jpeg|png|webp)$", name):
            good[name] = source
        if len(good) >= 24:
            break
    return good


def _drop_missing_images(review, media):
    """Bildschirme, deren Bilder fehlen, ohne Bild weiterführen bzw. weglassen."""
    screens = []
    for screen in review.get("screens") or []:
        items = screen.get("items")
        if isinstance(items, list):
            for item in items:
                if item.get("image") and item["image"] not in media:
                    item.pop("image", None)
            if screen.get("layout") == "mosaic":
                screen["items"] = [i for i in items if i.get("image")][:6]
                if len(screen["items"]) < 3:
                    continue
            if screen.get("layout") == "ranked" and any(i.get("image") for i in items) and not all(i.get("image") for i in items):
                for item in items:
                    item.pop("image", None)
        screens.append(screen)
    review["screens"] = screens[:6]


def publish_now(year=None):
    """Baut und schreibt das Modul. Gibt "" oder das Problem zurück."""
    if not (_state["build"] and _state["module"]):
        return ""
    year = int(year or date.today().year)
    ctx = Context(year)
    try:
        result = _state["build"](ctx)
    except Exception as exc:  # noqa: BLE001 - ein Fehler hier darf das Plugin nie stoppen
        _say(f"Year in Review: building the cards failed: {exc}", "warning")
        return str(exc)
    media = {}
    if isinstance(result, dict) and "review" in result:
        media = _media_ok(result.get("media"))
        result = result["review"]
    if not result or not (result.get("screens") or result.get("tiles") or result.get("photos")):
        if year != date.today().year:
            return ""           # ein altes Jahr nie zurücknehmen: das ist sein Endstand
        if _state["module"].is_published(year):
            _state["module"].withdraw(year)
        _state.update(cards=0, photos=0, through="", problem="")
        return ""
    review = {"v": 1, "year": year, "through": ctx.through(), "plugin": _state["plugin"]}
    review.update(result)
    review["title"] = _cut(review.get("title") or _state["plugin"], 32)
    if review.get("source"):
        review["source"] = _cut(review["source"], 32)
    _drop_missing_images(review, media)
    if not review["screens"]:
        review.pop("screens")
        if not (review.get("tiles") or review.get("photos")):
            return publish_now_withdraw(year) if year == date.today().year else ""
    problem = _state["module"].publish(review, media=media)
    if year == date.today().year:
        _state.update(problem=problem, published_at=time.time(), dirty=False,
                      cards=len(review.get("screens") or []) or (1 if review.get("tiles") else 0),
                      photos=sum(((review.get("photos") or {}).get("days") or {}).values()),
                      through=review["through"])
    return problem


def publish_now_withdraw(year):
    _state["module"].withdraw(year)
    _state.update(cards=0, photos=0, through="")
    return ""


def withdraw():
    if _state["module"]:
        _state["module"].withdraw()
    _state.update(cards=0, photos=0, through="", problem="")


def _loop():
    time.sleep(20)
    while True:
        try:
            on = active()
            was = _state["on"]
            if on and was is not True:
                _say("Year in Review: sharing is on")
                publish_now()
            elif not on and was is True:
                _say("Year in Review: sharing turned off, cards withdrawn")
                save()
                withdraw()
            elif on and _state["dirty"] and time.time() - _state["published_at"] >= PUBLISH_SECONDS:
                publish_now()
            elif on and time.time() - _state["published_at"] >= 6 * 3600:
                publish_now()       # neuer Tag, neues „through“
                last = date.today().year - 1
                if date.today().month == 1 and _state["module"].is_published(last):
                    publish_now(last)   # im Januar das alte Jahr noch bis 31.12. vervollständigen
            _state["on"] = on
            if on:
                with _lock:
                    for found in _state["tallies"].values():
                        found.save()
        except Exception as exc:  # noqa: BLE001
            _say(f"Year in Review: {exc}", "warning")
        _wake.wait(CHECK_SECONDS)
        _wake.clear()


def start(build):
    """build(ctx) -> review-dict | {"review":…, "media":…} | None. Startet den Hintergrund-Thread."""
    _state["build"] = build
    if _state["started"]:
        return
    _state["started"] = True
    threading.Thread(target=_loop, name="year-in-review", daemon=True).start()
    atexit.register(save)


def status():
    """Für die Plugin-Seite: an/aus, Karten, Stand."""
    _active["at"] = 0.0
    return {"on": active(), "cards": _state["cards"], "photos": _state["photos"], "through": _state["through"],
            "problem": _state["problem"], "folder": str(review_data.HOME_DIR / (_state["id"] or "?"))}


# ---------------------------------------------------------------- Spiele (Quiz, Spieleabend)

def game_finished(board, rounds=0):
    """Nach einem Spiel: board = [{"name", "score", "winner"}]. Zählt nur, wenn geteilt wird."""
    if not active() or not board:
        return
    add("games")
    add("players", len(board))
    if rounds:
        add("rounds", rounds)
    scores = [row.get("score") or 0 for row in board]
    if scores:
        highest("best", max(scores))
    for row in board:
        name = str(row.get("name") or "").strip()
        if not name:
            continue
        tally("players", name, 1)
        if row.get("winner"):
            tally("wins", name, 1)


def wrap_finish(cls, rounds_attr="round", board_attr="final"):
    """cls.finish(...) so umhüllen, dass jedes fertige Spiel gezählt wird (record=False zählt nicht)."""
    original = cls.finish
    if getattr(original, "_yir", False):
        return

    def finish(self, *args, **kwargs):
        out = original(self, *args, **kwargs)
        try:
            if kwargs.get("record", True) is not False and not (len(args) >= 3 and args[2] is False):
                game_finished(getattr(self, board_attr, None) or [], getattr(self, rounds_attr, 0) or 0)
        except Exception:  # noqa: BLE001
            pass
        return out

    finish._yir = True
    cls.finish = finish


def games_review(ctx, title, source, label, color="amber", noun=None):
    """Karten für ein Spiel-Plugin aus game_finished(): Spiele, Spieler, Rekord, Siegerliste."""
    days, t = ctx.days, ctx.t
    games = days.total("games")
    if not games:
        return None
    noun = noun or (t("Spiele gespielt", "games played", "partidas jugadas"))
    facts = []
    day, most = days.best_day("games")
    if day and most > 1:
        facts.append({"label": t("STÄRKSTER TAG", "BUSIEST DAY", "DÍA CON MÁS"), "value": ctx.day(day),
                      "note": t(f"{most} Spiele", f"{most} games", f"{most} partidas")})
    players = ctx.tally("players", 400)
    if players:
        facts.append({"label": t("MITSPIELER", "PLAYERS", "JUGADORES"), "value": ctx.number(len(players)),
                      "note": t("verschiedene Namen", "different names", "nombres distintos")})
    if days.total("rounds"):
        facts.append({"label": t("RUNDEN", "ROUNDS", "RONDAS"), "value": ctx.number(days.total("rounds"))})
    best_day, best = days.highest("best")
    if best:
        facts.append({"label": t("BESTE PUNKTZAHL", "HIGH SCORE", "MEJOR PUNTUACIÓN"), "value": ctx.number(best),
                      "note": ctx.day(best_day), "color": "green"})
    screens = [{"id": "games", "layout": "hero", "label": label, "color": color,
                "figure": {"value": ctx.number(games), "caption": noun,
                           "note": t(f"an {days.days_with('games')} Tagen", f"on {days.days_with('games')} days",
                                     f"en {days.days_with('games')} días")},
                "facts": facts[:4]}]
    wins = ctx.tally("wins", 5)
    played = {row["item"]: row.get("n", 0) for row in players}
    if len(wins) >= 2:
        screens.append({"id": "champions", "layout": "ranked", "label": t("SIEGER", "CHAMPIONS", "CAMPEONES"), "color": color,
                        "heading": t("DIE MEISTEN SIEGE", "MOST WINS", "MÁS VICTORIAS"),
                        "items": [{"name": row["item"], "value": row["n"],
                                   "display": t(f"{int(row['n'])} Siege", f"{int(row['n'])} wins", f"{int(row['n'])} victorias"),
                                   "note": t(f"{int(played.get(row['item'], 0))} Spiele mitgespielt",
                                             f"played {int(played.get(row['item'], 0))} games",
                                             f"jugó {int(played.get(row['item'], 0))} partidas")}
                                  for row in wins]})
    return {"title": title, "source": source,
            "summary": {"label": label[:14], "value": ctx.number(games), "unit": t("Spiele", "games", "partidas")},
            "screens": screens}


def keep_image(name, data, kind="image/jpeg"):
    """Ein Bild (z. B. Cover) für spätere Karten aufheben (nur wenn geteilt wird). name: [a-z0-9-]."""
    ext = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}.get(str(kind).split(";")[0].strip())
    if not active() or not ext or not data or len(data) > MAX_MEDIA or not re.match(r"^[a-z0-9-]{1,60}$", name):
        return
    cache = review_data.module_dir(_state["id"]) / "cache"
    try:
        if any((cache / f"{name}.{e}").is_file() for e in ("jpg", "png", "webp")):
            return
        cache.mkdir(parents=True, exist_ok=True)
        (cache / f"{name}.{ext}").write_bytes(bytes(data))
        files = sorted(cache.iterdir(), key=lambda f: f.stat().st_mtime)
        for old in files[:-300]:
            old.unlink()
    except OSError:
        pass


def cached_image(name):
    """(bytes, endung) eines mit keep_image aufgehobenen Bildes oder None."""
    cache = review_data.module_dir(_state["id"]) / "cache"
    for ext in ("jpg", "png", "webp"):
        try:
            return (cache / f"{name}.{ext}").read_bytes(), ext
        except OSError:
            continue
    return None


def listening_review(ctx, title, source, label, heading, color="violet", extra_screens=None):
    """Hören/Mitsingen: Minuten (rollup "minutes"), Rangliste tally "top" mit optionalem Bild."""
    days, t = ctx.days, ctx.t
    minutes = days.total("minutes")
    if minutes < 30:
        return None
    hours = minutes / 60
    facts = []
    day, most = days.best_day("minutes")
    if day:
        facts.append({"label": t("STÄRKSTER TAG", "BIGGEST DAY", "DÍA CON MÁS"), "value": ctx.day(day),
                      "note": t(f"{ctx.number(most / 60, 1)} Stunden", f"{ctx.number(most / 60, 1)} hours", f"{ctx.number(most / 60, 1)} horas"),
                      "color": "amber"})
    if days.total("items"):
        facts.append({"label": t("TITEL", "TRACKS", "CANCIONES"), "value": ctx.number(days.total("items"))})
    distinct = len(ctx.tally("top", 400))
    if distinct > 1:
        facts.append({"label": t("VERSCHIEDENE", "DIFFERENT", "DISTINTAS"), "value": ctx.number(distinct)})
    facts.append({"label": t("TAGE", "DAYS", "DÍAS"), "value": ctx.number(days.days_with("minutes"))})
    screens = [{"id": "hours", "layout": "chart", "label": label, "color": color,
                "figure": {"value": ctx.number(hours, 1 if hours < 10 else 0), "caption": t("Stunden", "hours", "horas")},
                "series": {"heading": t("STUNDEN JE MONAT", "HOURS BY MONTH", "HORAS POR MES"), "unit": t("Std.", "hours", "horas"),
                           "points": ctx.months([m / 60 for m in days.by_month("minutes")])},
                "facts": facts[:4]}]
    media, items = {}, []
    for i, row in enumerate(ctx.tally("top", 5)):
        item = {"name": row["item"][:30], "value": round(row["n"], 1)}
        if row.get("count"):
            item["display"] = t(f"{int(row['count'])}×", f"{int(row['count'])}×", f"{int(row['count'])}×")
        else:
            item["display"] = t(f"{ctx.number(row['n'] / 60, 1)} Std.", f"{ctx.number(row['n'] / 60, 1)} h", f"{ctx.number(row['n'] / 60, 1)} h")
        got = cached_image(row["img"]) if row.get("img") else None
        if got:
            name = f"top-{i + 1}.{got[1]}"
            media[name] = got[0]
            item["image"] = name
        items.append(item)
    if len(items) >= 2:
        screens.append({"id": "top", "layout": "ranked", "label": heading, "color": color, "items": items})
    screens += extra_screens or []
    return {"review": {"title": title, "source": source,
                       "summary": {"label": label[:14], "value": ctx.number(hours), "unit": t("Stunden", "hours", "horas")},
                       "screens": screens}, "media": media}
