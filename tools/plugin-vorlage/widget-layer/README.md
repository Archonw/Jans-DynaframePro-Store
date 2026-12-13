# Ein gemeinsames Overlay für alle Widget-Plugins

Problem (06.12.2026, Küche): Jedes Widget-Plugin (Football/American Football/Biathlon
Score, Photo Location, Home Assistant, Info Alerts, NFC Tag) speicherte sein **eigenes**
Overlay-Design und setzte es als „Overlay für alles“. Mit mehreren Widgets haben sie sich
gegenseitig ersetzt, beim Ausschalten den alten Stand zurückgestellt und damit die anderen
mitgenommen; die Designs zeigten im Kreis aufeinander. Dazu lagen Widgets an derselben
Stelle übereinander.

Lösung: `widget_layer.py`. Alle Widgets teilen **ein** Design „DynaFrame widgets“
(feste ID, Ordner `User/dynaframe-widgets-<id>`; DynaFrame findet ein Design nur unter
`<Name-als-slug>-<id>`).

- **An:** Elemente des Overlays, das vorher lief, übernehmen (das erste Widget merkt sich,
  was vorher lief), nur das **eigene** Element (Id = `LAYER_ID`) entfernen und neu einsetzen,
  speichern, für alles zuweisen, Overlays einschalten.
- **Aus:** nur das eigene Element entfernen. Erst das **letzte** Widget stellt das vorherige
  Overlay wieder her (und schaltet Overlays wieder aus, wenn sie aus waren). War das vorherige
  ein altes Widget-Design, bleibt das gemeinsame Design mit seinen übrigen Ebenen.
- **Prüfen** (alle 5 Min., wenn an): fehlt das eigene Element im Overlay für alles, wieder einsetzen.
- **Position:** Das Widget sitzt genau dort, wo man es eingestellt hat, auch wenn dort ein
  anderes (meist unsichtbares) Widget liegt (Jan, 06.12.2026). Nur mit `avoid_overlap=True`
  rückt es unter (obere Bildhälfte) bzw. über (untere Hälfte) andere Widgets.
- Gemeinsamer Stand in `~/.local/share/jans-widgets/layer.json` mit Dateisperre
  (`members`, `prevMode`, `prevDesign`, `prevEnabled`).
- Ein frisch gespeichertes Design findet die Engine manchmal erst nach Sekunden: Zuweisung
  bis zu 6× im Abstand von 2 s. Klappt das Einschalten trotzdem nicht („Overlay design was not
  found“, Küche 06.12.2026), versucht der Baustein es selbst alle 20 s weiter (bis zu 30×, also
  10 Min.); danach übernimmt der 5-Minuten-Check. Optional `on_result=lambda ok, note: ...` an
  `WidgetLayer(...)` übergeben, damit die Plugin-Seite den neuen Stand sofort zeigt.
- Alte Plugins (noch eigenes Design) vertragen sich damit: ihr Element im gemeinsamen
  Design zählt als „auf dem Bildschirm“, ihr alter Check ist damit zufrieden.

## Einbau

    python3 tools/plugin-vorlage/widget-layer/apply.py <pack-ordner>

In `plugin.py` (Beispiel: NFC Tag Widget 0.1.2):

```python
import widget_layer

OLD_DESIGN_ID = hashlib.md5(b"<PluginName>.design").hexdigest()  # eigenes Design von früher
LAYER = widget_layer.WidgetLayer(engine_call, lambda text, level="info": log(text, level), layer_id=LAYER_ID,
                                 element=lambda orientation: layer_for(settings(), orientation),
                                 legacy_design_ids=[OLD_DESIGN_ID], own_state=DATA_DIR / "layer.json")

def sync_layer():
    with _layer["busy"]:
        on = settings()["ShowOnScreen"]
        ok = LAYER.sync(on)
        _layer.update(ok=ok if on or LAYER.note else None, note=LAYER.note)

def check_layer():
    if _layer["busy"].locked() or not settings()["ShowOnScreen"]:
        return
    with _layer["busy"]:
        LAYER.check()
        _layer.update(ok=LAYER.ok, note=LAYER.note)
```

`layer_for(values, orientation)` liefert das Widget-Element (`"$type": "widget"`, `Id`,
`PluginName`, `WidgetId`, `SourceServiceId`, `SourceItemId`, `X/Y/Width/Height`, …) wie bisher.
Die alten Funktionen `save_design`, `borrowed_elements`, `strip_from_design`, `set_global`
usw. fallen weg. Neue Widget-Plugins: Namen in `LEGACY_NAMES` ergänzen (damit ihre Elemente
als Widgets zählen) und dieses Verzeichnis neu verteilen.

## Too many widgets (06.12.2026)
DynaFrame takes at most 3 widgets in one overlay (Engine 2026.12.05: "An overlay variant can contain at most three video layers"). The block then shows a plain note in the page language (set `LAYER.language = lambda: settings()["Language"]` in plugin.py) naming the widgets that are on, and keeps retrying, so the widget appears by itself once another one is switched off.

## Test button while switched off (07.12.2026, Jan)
"Show now" (and try/test buttons) must work without switching the widget on first. `LAYER.show_for(seconds)` puts the widget into the shared overlay for that time and takes it out again afterwards (the last widget out restores what ran before). It blocks until the widget is on the screen and returns `(ok, note)`; `note` is in the page language (set `LAYER.language`) and says it is only a test, or names the 3 widgets that are on when DynaFrame's limit is reached. No background retries for a test. Switching on for real during a test keeps the widget (`sync(True)` cancels the test's end). Shared state lists running tests in `testing`; at plugin start while switched off call `LAYER.end_leftover_test()` in a thread (only reads a local file unless the plugin was stopped during a test).

In plugin.py:

```python
def test_on_screen(seconds):
    if settings()["ShowOnScreen"]:
        return True, ""
    ok, note = LAYER.show_for(seconds)
    _pub["last"] = None  # publish the state again for the freshly added widget
    _wake.set()
    return ok, note
```

`show_now()` calls it before setting `forceUntil` again and returns `{"success": ok, "note": note}`; the page shows `answer.note` in the status line.

## Disabled widget plugins free their place (07.12.2026, Jan)
Disabling a plugin in DynaFrame kills it at once, so its widget element stayed in the shared overlay and kept one of the 3 places. When a widget wants on and the overlay already holds 3 widgets, `_drop_disabled()` reads GET /plugins once and takes out the elements of our widget plugins whose row has `enabled: false` (matched by plugin name or store pack id); the waiting widget then takes the place on its next try (every 5 min while full). The disabled plugin puts its widget back itself when enabled again, if there is room. /plugins is only read when the overlay is full.

## Wo anzeigen: Hauptbildschirm und Remote Frames (12.12.2026, Jan)

Statt nur Ja/Nein wählt man auf der Plugin-Seite, **wo** das Widget läuft: Hauptbildschirm (der Rahmen selbst) und/oder einzelne Remote Frames.

- Setting `Screens` (Text, Standard `"main"`, sonst z. B. `"main,rf:0,rf:3"`), säubern mit `widget_layer.clean_screens(raw)`.
- `WidgetLayer(..., screens=lambda: settings()["Screens"])`. `"main"` = gemeinsames Design wie bisher (für alles zugewiesen). `"rf:<id>"` = Remote Frame: jeder bekommt ein **eigenes** Design „DynaFrame widgets Remote Frame <id>“ (`remote_design(id)`), nur mit den Widgets, die für ihn angekreuzt sind. Das Plugin schaltet beim Remote Frame „Show overlay“ ein und setzt dieses Design (`PUT /remote-frame/frames/<id>` mit der ganzen Definition aus `GET /remote-frame/settings`). Das Overlay, das der Remote Frame vorher hatte, wird übernommen (seine Ebenen bleiben) und vom letzten Widget wieder zurückgestellt. Stand in `layer.json` unter `remote`.
- Remote Frames verwalten Overlays selbst (nicht über die Zuweisungen), deshalb taucht „DynaFrame widgets“ dort erst auf, wenn ein Widget es angelegt hat.
- `LAYER.remote_frames()` liefert die Liste für die Seite (60 s Cache). Im State: `"screens": [{"id": "main"}] + LAYER.remote_frames()`.
- Seite: `screens.js` (kopiert `apply.py` mit) laden, `<div id="Screens" class="screens"></div>` in die Bildschirm-Karte, bei jedem State `WidgetScreens.render(el("Screens"), state.screens, s.Screens, LANGS.indexOf(s.Language), (v) => save({ Screens: v }))`. Mindestens ein Bildschirm bleibt angekreuzt. Änderung an `Screens` löst `sync_layer()` aus wie `ShowOnScreen`.
- `check()` prüft auch die Remote Frames. Testknopf (`show_for`) zeigt auf allen gewählten Bildschirmen.
- Referenz: Neon Weather Clock 0.1.3.

## Widgets anderer Plugins: Widget Placer (13.12.2026, Jan)

Das Plugin **Widget Placer** (`widget-placer`, Plugin `WidgetPlacer`) setzt Widgets **fremder** Plugins (z. B. Word Clock, Clock Faces, Clock of Clocks, Animated Weather des DynaFrame-Entwicklers aus dem Patreon-Store) in dasselbe gemeinsame Overlay. Es nutzt pro platziertem Widget eine eigene `WidgetLayer`-Instanz.

- Element-`Id` beginnt mit `PLACER_PREFIX` (`widget-placer-`), `PluginName` ist der fremde Anbieter. `is_ours(element)` zählt solche Elemente mit (für „letztes Widget aus“ und für `_drop_disabled`).
- `_drop_disabled`: ein Placer-Element fliegt raus, wenn Widget Placer selbst **oder** das Anbieter-Plugin ausgeschaltet ist.
- Optional `LAYER.label = "Word Clock"`: Name für den Hinweis „3 Widgets sind an (…)“; steht in `layer.json` unter `labels`.
