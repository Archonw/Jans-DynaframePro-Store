"""Put the Connections hint into a plugin page (Jan 14.12.2026).

    python3 apply.py <studio-dir> <service>=<input-id> [<service>=<input-id> ...]

Copies dfr_connections.py next to plugin.py is NOT done here (do it yourself), but this:
- appends hub_note.css to studio/*.css (first stylesheet found) and hub_note.js to studio.js,
- inserts <p class="note hub-note" id="hubNote-<service>" hidden></p> after the <label> holding <input id>.
You still add state["hub"] in plugin.py and call hubNotes(state) where the page renders its state.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main(studio, pairs):
    studio = Path(studio)
    html_path = studio / "index.html"
    html = html_path.read_text(encoding="utf-8")
    for pair in pairs:
        service, input_id = pair.split("=", 1)
        if f'id="hubNote-{service}"' in html:
            continue
        m = re.search(rf'<input[^>]*id="{re.escape(input_id)}"[^>]*>.*?</label>', html, re.S)
        if not m:
            sys.exit(f"input {input_id} not found")
        indent = re.search(r'\n([ \t]*)[^\n]*$', html[:m.start()]).group(1)
        html = html[:m.end()] + f'\n{indent}<p class="note hub-note" id="hubNote-{service}" hidden></p>' + html[m.end():]
    html_path.write_text(html, encoding="utf-8")
    css = sorted(studio.glob("*.css"))
    if css:
        text = css[0].read_text(encoding="utf-8")
        if ".hub-note" not in text:
            css[0].write_text(text.rstrip("\n") + "\n\n" + (HERE / "hub_note.css").read_text(encoding="utf-8"), encoding="utf-8")
    else:   # inline <style>
        html = html_path.read_text(encoding="utf-8")
        if ".hub-note" not in html:
            html = html.replace("</style>", (HERE / "hub_note.css").read_text(encoding="utf-8") + "</style>", 1)
            html_path.write_text(html, encoding="utf-8")
    js = studio / "studio.js"
    text = js.read_text(encoding="utf-8")
    if "function hubNotes" not in text:
        js.write_text(text.rstrip("\n") + "\n\n" + (HERE / "hub_note.js").read_text(encoding="utf-8"), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
