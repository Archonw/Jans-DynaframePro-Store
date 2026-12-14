# Block: Shared Data (Werte für andere Widgets, Automationen, Home Assistant)

Seit DynaFrame 2026.12.14 können Plugins Werte als **Shared Data** teilen. Andere Widgets zeigen sie
(Overlay Studio: Inhalt > Shared Data), Automationen und andere Plugins lesen sie, und unter
Plugins > Shared Data kann der Besitzer sie per MQTT an Home Assistant geben.

Einbau:
1. `shared_data.py` neben `plugin.py` legen.
2. In `manifest.json` die Werte unter `"SharedOutputs"` deklarieren:
   `{"id": "cpu", "label": "CPU", "type": "number", "unit": "%", "min": 0, "max": 100, "ttlSeconds": 120}`.
   IDs `^[a-z][a-z0-9_-]{0,63}$`, Typen number/integer/boolean/string/color/timestamp, max. 128 Werte.
   `shared-data-v2` NICHT in RequiredFeatures (sonst nicht mehr auf älteren Rahmen installierbar).
3. Im Plugin: `SHARE = shared_data.Sharer(plugin, log)` und in der Schleife `SHARE.offer({...})`
   (alle deklarierten IDs, `None` = nicht verfügbar). Sendet höchstens alle 30 s, früher bei
   deutlicher Änderung. `SHARE.status()` für die Status-Karte.

Nur Werte teilen, die für andere gedacht sind; keine Zugangsdaten. Referenz: System Load Widget 0.1.14.
