"""Year in Review: what a plugin needs to publish a module.

Copy this file, unchanged, into your plugin's folder. It has no dependencies.

Everything it keeps goes in one folder that lasts, outside any plugin, so it
survives restarts, updates and even your plugin being removed:

    ~/yearinreview/<module id>/
        rollup-2026.json        daily numbers, one file per year, kept for good
        2026/review.json        that year's module: what Year in Review shows
        2026/media/             the pictures its screens name
        2027/...                next year's, beside it

On a frame that is /home/pi/yearinreview. Year in Review reads the folder of
the year it is showing. A year's folder is simply left when the year ends, so
its last state is that year's final record.

Two jobs:

1. Keep a year of history. Most plugins know only what is true now.
   DailyRollup keeps one small file of daily numbers per year.

       rollup = review_data.DailyRollup("adsb-live")
       rollup.add("aircraft")                 # one more today
       rollup.add("filament_g", 42.5)
       rollup.highest("temp_f", 104.2)        # keeps the day's highest
       rollup.lowest("temp_f_low", 31.0)
       ...
       year = rollup.year(2026)
       year.total("aircraft")                 # 48210
       year.by_month("aircraft")              # twelve numbers
       year.best_day("aircraft")              # ("2026-07-18", 412)

2. Publish the module.

       module = review_data.Module("adsb-live", log=plugin.log)
       module.publish(review, media={"map.webp": "/path/to/map.webp"})

   `review` is the dict that becomes review.json (see SKILL.md); its "year"
   says which year's folder it goes in. Publish it again whenever the figures
   change: once a day is plenty.

"adsb-live" is the module id: your plugin's Store id, the same in both calls.

A module holds data only. Nothing here runs anything, and Year in Review
never runs anything from a module.
"""

import json
import os
import re
import shutil
import threading
import time
from datetime import date, datetime
from pathlib import Path

# Where every plugin's year data lives. One folder per module, named by its id.
HOME_DIR = Path(os.environ.get("DYNAFRAME_YEAR_IN_REVIEW_DIR") or Path.home() / "yearinreview")

MODULE_ID = re.compile(r"^[a-z0-9][a-z0-9-]{0,39}$")
ROLLUP_SAVE_SECONDS = 15 * 60     # at most one write to the SD card in this long


def _write_json(path, payload):
    """Atomically: a power cut leaves the old file or the new one, never half."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".tmp")
    with open(temp, "w", encoding="utf-8") as stream:
        json.dump(payload, stream, ensure_ascii=False, separators=(",", ":"))
    os.replace(temp, path)


def _read_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as stream:
            return json.load(stream)
    except (OSError, ValueError):
        return default


def module_dir(module_id, home=None):
    """The folder a module's year data is kept in. Raises on an id that isn't one."""
    if not isinstance(module_id, str) or not MODULE_ID.match(module_id):
        raise ValueError("A module id is lower-case letters, digits and hyphens, at most 40: "
                         "usually your plugin's Store id.")
    return Path(home or HOME_DIR) / module_id


# ------------------------------------------------------------------ history

class YearView:
    """One year of a DailyRollup, read-only."""

    def __init__(self, days):
        self._days = days    # {"2026-07-18": {"aircraft": 412, ...}}

    def days(self):
        return sorted(self._days)

    def total(self, key):
        return sum(day.get(key, 0) for day in self._days.values())

    def by_month(self, key):
        months = [0] * 12
        for name, day in self._days.items():
            months[int(name[5:7]) - 1] += day.get(key, 0)
        return months

    def best_day(self, key):
        """(day, value) for the day with the most, or (None, 0)."""
        best = max(((day.get(key, 0), name) for name, day in self._days.items()), default=(0, None))
        return (best[1], best[0]) if best[0] else (None, 0)

    def highest(self, key):
        """(day, value) for the highest value any day recorded, or (None, None)."""
        found = [(day[key], name) for name, day in self._days.items() if key in day]
        return (max(found)[1], max(found)[0]) if found else (None, None)

    def lowest(self, key):
        found = [(day[key], name) for name, day in self._days.items() if key in day]
        return (min(found)[1], min(found)[0]) if found else (None, None)

    def days_with(self, key):
        return sum(1 for day in self._days.values() if day.get(key))


class DailyRollup:
    """Daily numbers, one file per year: ~/yearinreview/<module id>/rollup-<year>.json.

    Every year's file is kept. Changes are held in memory and written at most
    every fifteen minutes (and by save(), which a plugin should call when it
    stops). Safe to use from several threads.
    """

    def __init__(self, module_id, home=None, save_seconds=ROLLUP_SAVE_SECONDS):
        self._dir = module_dir(module_id, home)
        self._save_seconds = save_seconds
        self._lock = threading.Lock()
        self._years = {}       # year -> {"day": {key: value}}
        self._dirty = set()
        self._saved_at = time.monotonic()

    def _path(self, year):
        return self._dir / f"rollup-{year}.json"

    def _load(self, year):
        if year not in self._years:
            stored = _read_json(self._path(year), {})
            days = stored.get("days") if isinstance(stored, dict) else None
            self._years[year] = days if isinstance(days, dict) else {}
        return self._years[year]

    def _day(self, day):
        name = (day or date.today()).isoformat() if not isinstance(day, str) else day
        year = int(name[:4])
        self._dirty.add(year)
        return self._load(year).setdefault(name, {})

    def _changed(self):
        if time.monotonic() - self._saved_at >= self._save_seconds:
            self._save_locked()

    def add(self, key, amount=1, day=None):
        """Add to a day's count (today's, unless `day` is given)."""
        with self._lock:
            row = self._day(day)
            row[key] = round(row.get(key, 0) + amount, 3)
            self._changed()

    def highest(self, key, value, day=None):
        """Keep the day's highest value seen."""
        with self._lock:
            row = self._day(day)
            if key not in row or value > row[key]:
                row[key] = value
            self._changed()

    def lowest(self, key, value, day=None):
        """Keep the day's lowest value seen."""
        with self._lock:
            row = self._day(day)
            if key not in row or value < row[key]:
                row[key] = value
            self._changed()

    def put(self, key, value, day=None):
        """Set a day's value outright (a total your plugin already keeps)."""
        with self._lock:
            self._day(day)[key] = value
            self._changed()

    def _save_locked(self):
        try:
            for year in sorted(self._dirty):
                _write_json(self._path(year), {"v": 1, "year": year, "days": self._years[year]})
            self._dirty.clear()
        except OSError:
            pass    # the disk is full or the folder is gone: keep counting, try again later
        self._saved_at = time.monotonic()

    def save(self):
        with self._lock:
            self._save_locked()

    def years(self):
        """The years there is a file for, oldest first."""
        found = set(self._years)
        for path in self._dir.glob("rollup-*.json"):
            if path.stem[7:].isdigit():
                found.add(int(path.stem[7:]))
        return sorted(found)

    def year(self, year=None):
        with self._lock:
            days = self._load(int(year or date.today().year))
            return YearView({name: dict(row) for name, row in days.items()})


# --------------------------------------------------------------- publishing

class Module:
    """One plugin's Year in Review module.

    `module_id` names it for good: lower-case letters, digits and hyphens,
    usually your plugin's Store id.
    """

    def __init__(self, module_id, log=None, home=None):
        self.id = module_id
        self.dir = module_dir(module_id, home)
        self._log = log
        self._lock = threading.Lock()
        self._problem = ""

    def _say(self, message, level="warning"):
        if self._log:
            try:
                self._log(message, level)
            except Exception:
                pass

    def year_dir(self, year):
        return self.dir / str(int(year))

    def publish(self, review, media=None):
        """Save the module for the year in review["year"].

        `media` is {file name: a path, or bytes}: the pictures the screens
        name. Names are plain file names (no folders), .jpg, .png or .webp;
        the folder ends up holding exactly these. Returns "" or what went
        wrong; it never raises for a full disk or a missing folder.

        The new copy is built beside the old one and moved into place, so
        Year in Review never reads half a module.
        """
        with self._lock:
            try:
                year = int(review["year"])
            except (KeyError, TypeError, ValueError):
                return self._report('The review needs "year": the calendar year its figures are for.')
            target = self.year_dir(year)
            fresh = self.dir / f".{year}.new-{os.getpid()}"
            stale = self.dir / f".{year}.old-{os.getpid()}"
            try:
                self.dir.mkdir(parents=True, exist_ok=True)
                shutil.rmtree(fresh, ignore_errors=True)
                shutil.rmtree(stale, ignore_errors=True)
                (fresh / "media").mkdir(parents=True)
                for name, source in (media or {}).items():
                    if "/" in name or "\\" in name or name.startswith("."):
                        raise OSError(f"{name!r} is not a plain file name")
                    if isinstance(source, (bytes, bytearray)):
                        (fresh / "media" / name).write_bytes(bytes(source))
                    else:
                        shutil.copyfile(Path(source), fresh / "media" / name)
                _write_json(fresh / "review.json", review)
                if target.exists():
                    os.rename(target, stale)
                os.rename(fresh, target)
                shutil.rmtree(stale, ignore_errors=True)
            except OSError as exc:
                shutil.rmtree(fresh, ignore_errors=True)
                if stale.exists() and not target.exists():
                    os.rename(stale, target)      # put the old one back
                return self._report(f"Could not save the Year in Review module in {self.dir}: {exc}")
            return self._report("")

    def _report(self, problem):
        if problem != self._problem:
            self._problem = problem
            if problem:
                self._say(problem)
        return problem

    def is_published(self, year=None):
        return (self.year_dir(year or date.today().year) / "review.json").is_file()

    def years(self):
        """The years a module is kept for, oldest first."""
        return sorted(int(p.name) for p in self.dir.glob("[0-9][0-9][0-9][0-9]") if (p / "review.json").is_file())

    def withdraw(self, year=None):
        """Take one year's module away (this year's, unless `year` is given):
        your plugin has nothing to show for it after all. Other years, and the
        rollups, are left."""
        with self._lock:
            shutil.rmtree(self.year_dir(year or date.today().year), ignore_errors=True)


def publish_module(module_id, review, media=None, log=None):
    """One call for a plugin that publishes once and keeps nothing else:
    save the module. Returns "" or what went wrong."""
    return Module(module_id, log=log).publish(review, media)


# ------------------------------------------------------------- small helpers

def number(value, decimals=0):
    """48210 -> "48,210"; 11.42 with one decimal -> "11.4"."""
    if decimals:
        return f"{value:,.{decimals}f}"
    return f"{int(round(value)):,}"


def day_label(day):
    """"2026-07-18" -> "18 JUL"."""
    try:
        parsed = datetime.strptime(day, "%Y-%m-%d")
    except (TypeError, ValueError):
        return ""
    return f"{parsed.day} {parsed.strftime('%b').upper()}"


MONTH_LETTERS = ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"]
MONTH_NAMES = ["January", "February", "March", "April", "May", "June", "July",
               "August", "September", "October", "November", "December"]


def month_points(values):
    """Twelve numbers -> the points of a chart screen's series."""
    return [{"label": MONTH_LETTERS[i], "value": values[i], "name": MONTH_NAMES[i].upper()}
            for i in range(12)]
