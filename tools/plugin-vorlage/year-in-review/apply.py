#!/usr/bin/env python3
"""Year in Review (clusterflux) in ein Pack einbauen.

    python3 tools/plugin-vorlage/year-in-review/apply.py <pack-ordner> <pack-id> [--build karten.py]

- kopiert yir.py und review_data.py (clusterflux, unverändert) ins Plugin,
- plugin.py: `import yir`, Einstellung ShareYearInReview (bool, AUS) in SCHEMA/SETTINGS,
  `yir.bind(...)` vor save_settings, `"yearInReview": yir.status()` in den Stand,
  `yir.start(year_review)` am Anfang von main(),
- `--build`: hängt die Datei mit `def year_review(ctx)` (und Zählstellen-Hilfen)
  zwischen Marken vor `def main():` ein; ein zweiter Lauf erneuert sie,
- index.html: Karte „Year in Review“ vor „Eine Playlist dafür“ (sonst vor dem
  Support-Fuß), Text in der Sprache von <html lang>, Beschreibung aus what.json[pack-id],
- studio.js: block.js zwischen Marken anhängen.

Die Zählstellen (yir.add / yir.tally) setzt man von Hand. Siehe README.md.
"""
import argparse
import html
import json
import re
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEXTS = json.loads((HERE / "texts.json").read_text(encoding="utf-8"))
WHAT = json.loads((HERE / "what.json").read_text(encoding="utf-8"))
CARD_START, CARD_END = "<!-- year-in-review:start -->", "<!-- year-in-review:end -->"
JS_START, JS_END = "// ==== year-in-review:start", "// ==== year-in-review:end ===="
PY_START, PY_END = "# ==== year-in-review:build start", "# ==== year-in-review:build end ===="


def card(pack_id, lang):
    tx = TEXTS.get(lang) or TEXTS["en"]
    what = (WHAT.get(pack_id) or {}).get(lang) or (WHAT.get(pack_id) or {}).get("en", "")
    return "\n".join([
        CARD_START,
        '    <section class="card" id="yearInReview">',
        f'      <h2 data-yir="title">{html.escape(tx["title"])}</h2>',
        f'      <label class="field check"><input type="checkbox" id="ShareYearInReview"><span data-yir="label">{html.escape(tx["label"])}</span></label>',
        f'      <p class="hint" data-yir="hint">{html.escape(tx["hint"].replace("{what}", what))}</p>',
        f'      <p class="hint" data-yir="where">{html.escape(tx["where"].replace("{folder}", "~/yearinreview"))}</p>',
        f'      <p class="status" id="yearInReviewNote">{html.escape(tx["off"])}</p>',
        "    </section>",
        "    " + CARD_END,
    ])


def plugin_dir(pack):
    pack = Path(pack)
    return pack / "plugin" if (pack / "plugin" / "plugin.py").exists() else pack


def patch_python(py, pack_id, name, build):
    src = py.read_text(encoding="utf-8")
    new = src
    if "import yir" not in new:
        anchor = r"^(import texts\b[^\n]*)\n" if re.search(r"^import texts\b", new, re.M) else r"^(import page\b[^\n]*)\n"
        new = re.sub(anchor, r"\1\nimport yir  # noqa: E402  Year in Review\n", new, count=1, flags=re.M)
        assert "import yir" in new, f"{py}: kein 'import texts' gefunden"
    if "update(yir.SCHEMA)" not in new:
        m = re.search(r"\n(SCHEMA|SETTINGS) = \{", new)
        if m:
            end = new.index("\n}\n", m.start()) + 3
            new = new[:end] + f"{m.group(1)}.update(yir.SCHEMA)   # Share with Year in Review (aus)\n" + new[end:]
        else:  # Einstellungen in page.py (z. B. Jellyfin Now Playing)
            assert re.search(r"^import page\b", new, re.M), f"{py}: kein SCHEMA/SETTINGS"
            new = re.sub(r"^(import yir\b[^\n]*)\n", r"\1\npage.SETTINGS.update(yir.SCHEMA)   # Share with Year in Review (aus)\n",
                         new, count=1, flags=re.M)
    if "yir.bind(" not in new:
        if "\ndef save_settings(" in new:
            at, getter = new.index("\ndef save_settings("), "settings"
        else:
            at, getter = new.index("\ndef main("), "page.settings"
        new = new[:at] + f'\nyir.bind({getter}, "{pack_id}", "{name}", globals().get("log") or getattr(globals().get("plugin"), "log", None))\n\n' + new[at:]
    if '"yearInReview": yir.status()' not in new:
        lines = new.split("\n")
        hits = [i for i, line in enumerate(lines)
                if re.match(r'^\s+"settings": (values|public|shown|public_settings\(values\)|current),?$', line)]
        if not hits and "def page_state():" in new:  # page.py legt "settings" selbst dazu
            at = new.index("return {", new.index("def page_state():")) + len("return {")
            new = new[:at] + '"yearInReview": yir.status(), ' + new[at:]
        else:
            assert hits, f"{py}: Stand ohne \"settings\""
            i = hits[-1]
            indent = re.match(r"^(\s+)", lines[i]).group(1)
            if not lines[i].endswith(","):
                lines[i] += ","
            lines.insert(i + 1, f'{indent}"yearInReview": yir.status(),')
            new = "\n".join(lines)
    if build:
        code = Path(build).read_text(encoding="utf-8").rstrip("\n")
        block = f"{PY_START} (tools/plugin-vorlage/year-in-review/eingebaut) ====\n{code}\n{PY_END}\n"
        pat = re.compile(re.escape(PY_START) + r".*?" + re.escape(PY_END) + r"\n", re.S)
        if pat.search(new):
            new = pat.sub(lambda _: block, new)
        else:
            at = new.index("\ndef main(")
            new = new[:at] + "\n\n" + block + new[at:]
    if "yir.start(year_review)" not in new:
        m = re.search(r"\ndef main\([^)]*\):\n((?:\s+\"\"\"(?:.|\n)*?\"\"\"\n)?)", new)
        at = m.end()
        new = new[:at] + "    yir.start(year_review)   # Year in Review: nur aktiv, wenn eingeschaltet\n" + new[at:]
    if new != src:
        py.write_text(new, encoding="utf-8")
        return True
    return False


def main(pack, pack_id, build=None):
    plugin = plugin_dir(pack)
    py, js, page = plugin / "plugin.py", plugin / "studio/studio.js", plugin / "studio/index.html"
    manifest = json.loads((plugin / "manifest.json").read_text(encoding="utf-8"))
    name = manifest.get("Name") or manifest.get("name")
    done = []
    for f in ("yir.py", "review_data.py"):
        shutil.copyfile(HERE / f, plugin / f)
        done.append(f)
    if patch_python(py, pack_id, name, build):
        done.append("plugin.py")

    src = page.read_text(encoding="utf-8")
    lang = (re.search(r'<html[^>]*\blang="([a-z]{2})', src) or [None, "en"])[1]
    block = card(pack_id, lang)
    if CARD_START in src:
        new = re.sub(re.escape(CARD_START) + r".*?" + re.escape(CARD_END), lambda _: block.strip(), src, flags=re.S)
    else:
        if 'id="MakePlaylist"' in src:
            at = src.rindex('<section class="card"', 0, src.index('id="MakePlaylist"'))
        else:
            at = src.index('<footer class="support"')
        at = src.rindex("\n", 0, at) + 1
        new = src[:at] + "    " + block.lstrip() + "\n" + src[at:]
    if new != src:
        page.write_text(new, encoding="utf-8"); done.append("index.html")

    src = js.read_text(encoding="utf-8")
    what = {k: v for k, v in (WHAT.get(pack_id) or {}).items()}
    add = ((HERE / "block.js").read_text(encoding="utf-8")
           .replace("/*YIR_TEXT*/{}", json.dumps(TEXTS, ensure_ascii=False, indent=2))
           .replace("/*YIR_WHAT*/{}", json.dumps(what, ensure_ascii=False))).rstrip("\n") + "\n"
    pat = re.compile(re.escape(JS_START) + r".*?" + re.escape(JS_END) + r"\n?", re.S)
    new = pat.sub(lambda _: add, src) if pat.search(src) else src.rstrip("\n") + "\n\n" + add
    if new != src:
        js.write_text(new, encoding="utf-8"); done.append("studio.js")
    return done


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("pack")
    parser.add_argument("pack_id")
    parser.add_argument("--build", help="Datei mit def year_review(ctx)")
    args = parser.parse_args()
    print(args.pack, main(args.pack, args.pack_id, args.build))
