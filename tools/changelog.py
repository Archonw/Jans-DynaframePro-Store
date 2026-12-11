#!/usr/bin/env python3
"""Changelogs der Packs: changelogs/<pack-id>.md (Test-Store: DynaframPro/Jans-store/changelogs/).

Aufbau einer Datei (Texte auf Englisch, sie sind für Store-Nutzer):

    # <Titel>
    <!-- about:start -->  ... wird aus catalog.json erzeugt, nicht von Hand ändern ...
    <!-- about:end -->

    ## Changes

    ### 0.1.8 (2026-12-04)
    - What changed, in one line per point.

    ### 0.1.7 (2026-12-03)
    - ...

Jede neue Version bekommt oben unter "## Changes" einen eigenen Abschnitt.

Aufrufe:
  python3 tools/changelog.py                 Kopfteil ("What it can do", aktuelle Version) aller
                                             Dateien aus catalog.json erneuern, fehlende Dateien anlegen
  python3 tools/changelog.py check           welche Packs zur aktuellen Version keinen Abschnitt haben
  python3 tools/changelog.py notes ID VER [VORHER]
                                             Text für das GitHub Release ID-VER ausgeben
                                             (alle Abschnitte > VORHER bis VER)
  python3 tools/changelog.py sync-releases   Text aller Pack-Releases des Repos auf den Stand der
                                             Changelogs bringen (braucht gh + GH_TOKEN, läuft im
                                             Workflow Pack-Releases)
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STORE = ROOT / "DynaframPro/Jans-store" if (ROOT / "DynaframPro/Jans-store").is_dir() else ROOT
DIR = STORE / "changelogs"
CATALOG = STORE / "catalog.json"
PARKED = STORE / "parked.json"
REPO = os.environ.get("GITHUB_REPOSITORY") or (
    "Archonw/Dynaframe-Testing" if STORE != ROOT else "Archonw/Jans-DynaframePro-Store")
PUBLIC = "Archonw/Jans-DynaframePro-Store"
START, END = "<!-- about:start -->", "<!-- about:end -->"
HEAD_RE = re.compile(r"^###\s+v?(\d+(?:\.\d+)+)\b(.*)$")


def vt(v):
    return tuple(int(x) for x in re.findall(r"\d+", v))


def packs():
    """Alle Packs aus catalog.json (und parked.json im Test-Store), id -> Eintrag."""
    out = {}
    if PARKED.exists():
        for p in json.loads(PARKED.read_text(encoding="utf-8")).get("packs", []):
            p = p.get("pack", p)
            out[p["id"]] = p
    for p in json.loads(CATALOG.read_text(encoding="utf-8"))["packs"]:
        out[p["id"]] = p
    return out


def path(pid):
    return DIR / f"{pid}.md"


def sentences(text):
    text = re.sub(r"\s+", " ", text.strip())
    parts, start = [], 0
    for m in re.finditer(r"[.!?](?=\s+[A-Z\"'(])", text):
        head = text[start:m.end()]
        if re.search(r"\b(e\.g|i\.e|etc|incl|approx|vs|No)\.$", head) or head.count("(") > head.count(")"):
            continue
        parts.append(head.strip())
        start = m.end()
    if text[start:].strip():
        parts.append(text[start:].strip())
    return parts


def about(p):
    date = (p.get("updated") or "")[:10]
    issue = f"https://github.com/{PUBLIC}/issues/new?title=" + p["title"].replace(" ", "%20")
    lines = [START,
             f"**Current version: {p['version']}**" + (f" ({date})" if date else "")
             + f" · [Report a problem]({issue})", "",
             "## What it can do", ""]
    lines += [f"- {s}" for s in sentences(p.get("description", ""))]
    lines += ["", "<sub>This part is generated from the store catalog. "
              "The changes below are written for every new version.</sub>", END]
    return "\n".join(lines)


def read(pid):
    f = path(pid)
    return f.read_text(encoding="utf-8") if f.exists() else ""


def sections(text):
    """[(version, Überschrift-Rest, Text)] in Datei-Reihenfolge."""
    out, cur = [], None
    body = text.split("## Changes", 1)[1] if "## Changes" in text else ""
    for line in body.splitlines():
        m = HEAD_RE.match(line)
        if m:
            cur = [m.group(1), m.group(2).strip(), []]
            out.append(cur)
        elif cur is not None:
            cur[2].append(line)
    return [(v, rest, "\n".join(lines).strip()) for v, rest, lines in out]


def refresh():
    DIR.mkdir(exist_ok=True)
    changed = []
    for pid, p in sorted(packs().items()):
        old = read(pid)
        if not old:
            new = f"# {p['title']}\n\n{about(p)}\n\n## Changes\n"
        else:
            if START in old and END in old:
                head, rest = old.split(START, 1)
                new = head + about(p) + rest.split(END, 1)[1]
            else:
                new = old
            new = re.sub(r"\A# .*", f"# {p['title']}", new, count=1)
        if new != old:
            path(pid).write_text(new, encoding="utf-8")
            changed.append(pid)
    print(f"Changelogs aktualisiert: {', '.join(changed) or 'keine'}")


def missing():
    cat = json.loads(CATALOG.read_text(encoding="utf-8"))["packs"]
    return [f"{p['id']} {p['version']}" for p in cat
            if p["version"] not in {v for v, _, _ in sections(read(p["id"]))}]


def notes(pid, version, prev=None, with_about=None):
    p = packs().get(pid, {"title": pid, "version": version, "description": ""})
    secs = [s for s in sections(read(pid))
            if vt(s[0]) <= vt(version) and (prev is None or vt(s[0]) > vt(prev))]
    if prev is None:
        secs = [s for s in secs if s[0] == version] or secs[:1]
    out = []
    if secs:
        out.append(f"## What's new in {p['title']} {version}" if len(secs) == 1
                   else f"## What's new since {p['title']} {prev}")
        for v, rest, body in secs:
            if len(secs) > 1:
                out += ["", f"### {v} {rest}".rstrip()]
            out += ["", body or "- Maintenance release."]
    else:
        out.append(f"## {p['title']} {version}")
    if with_about is None:
        with_about = p.get("version") == version
    if with_about and p.get("description"):
        out += ["", "## What it can do", ""] + [f"- {s}" for s in sentences(p["description"])]
    link = f"https://github.com/{REPO}/blob/main/{path(pid).relative_to(ROOT)}"
    out += ["", f"Full changelog: {link}"]
    return "\n".join(out).strip() + "\n"


def gh_api(*args):
    r = subprocess.run(["gh", "api", *args], capture_output=True, text=True)
    if r.returncode != 0:
        # gh schreibt die Antwort von GitHub (mit den Details zu "Validation Failed") nach stdout
        raise RuntimeError(" ".join(x for x in (r.stderr.strip(), r.stdout.strip()[:500]) if x))
    return json.loads(r.stdout) if r.stdout.strip() else None


def release_tags():
    rels, page = [], 1
    while True:
        batch = gh_api(f"repos/{REPO}/releases?per_page=100&page={page}")
        rels += batch
        if len(batch) < 100:
            return rels
        page += 1


def split_tag(tag, ids):
    m = re.match(r"^(.+)-(\d+(?:\.\d+)+)$", tag)
    if m and m.group(1) in ids:
        return m.group(1), m.group(2)
    return None, None


def sync_releases():
    ids = set(packs()) | {f.stem for f in DIR.glob("*.md")}
    rels = release_tags()
    by_pack = {}
    for r in rels:
        pid, ver = split_tag(r["tag_name"], ids)
        if pid:
            by_pack.setdefault(pid, []).append((ver, r))
    n, failed = 0, []
    for pid, items in by_pack.items():
        if not path(pid).exists():
            continue
        items.sort(key=lambda x: vt(x[0]))
        for i, (ver, r) in enumerate(items):
            prev = items[i - 1][0] if i else None
            body = notes(pid, ver, prev)
            if (r.get("body") or "").strip() != body.strip():
                try:
                    gh_api("-X", "PATCH", f"repos/{REPO}/releases/{r['id']}", "-f", f"body={body}")
                except RuntimeError as exc:
                    twins = [x for x in rels if x["tag_name"] == r["tag_name"] and x["id"] != r["id"]]
                    unused = all(not a.get("download_count") for a in r.get("assets") or [])
                    if "already_exists" in str(exc) and twins and unused:
                        # Doppeltes Release zum selben Tag (gleichzeitige Workflow-Laeufe am 07.12.2026):
                        # GitHub laesst es nicht mehr bearbeiten. Das ungenutzte Doppel wird entfernt,
                        # das andere Release mit derselben ZIP bleibt.
                        gh_api("-X", "DELETE", f"repos/{REPO}/releases/{r['id']}")
                        rels.remove(r)
                        print(f"{r['tag_name']}: doppeltes Release {r['id']} entfernt (bleibt: {twins[0]['id']})")
                        continue
                    # Ein einzelnes kaputtes Release (z. B. 422) soll die anderen nicht aufhalten (11.12.2026)
                    failed.append(r["tag_name"])
                    print(f"::warning::{r['tag_name']}: Release-Text nicht gesetzt: {exc}")
                    continue
                n += 1
                print(f"{r['tag_name']}: Release-Text aktualisiert")
    print(f"{n} Release-Texte aktualisiert" + (f", {len(failed)} fehlgeschlagen: {', '.join(failed)}" if failed else ""))


def main():
    args = sys.argv[1:]
    if not args:
        refresh()
        m = missing()
        if m:
            print("Ohne Changelog-Abschnitt zur aktuellen Version: " + ", ".join(m))
    elif args[0] == "check":
        m = missing()
        for x in m:
            print(f"::warning::Changelog fehlt: {x} (Abschnitt in {DIR.relative_to(ROOT)}/<id>.md)"
                  if os.environ.get("GITHUB_ACTIONS") else f"Changelog fehlt: {x}")
        print(f"{len(m)} Pack(s) ohne Abschnitt zur aktuellen Version")
    elif args[0] == "notes":
        sys.stdout.write(notes(args[1], args[2], args[3] if len(args) > 3 else None))
    elif args[0] == "sync-releases":
        sync_releases()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
