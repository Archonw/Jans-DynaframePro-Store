_yir_backfill = {"done": set()}


def year_review(ctx):
    """Year in Review: Werbung, die Pi-hole geblockt hat, Datenvolumen der Fritzbox und Geräte im Netz.
    Die Tageswerte (60 Tage im Plugin) wandern ins Jahres-Tagebuch; ältere Tage holt es, soweit
    Pi-holes Langzeit-Datenbank sie noch hat (je Lauf höchstens 40 Tage)."""
    if ctx.year != ctx.today.year:
        return None                      # vergangene Jahre bleiben, wie sie zuletzt waren
    rollup = yir._state["rollup"]
    with _history_lock:
        rows = {k: dict(v) for k, v in daily.items() if k.startswith(str(ctx.year))}
        devices = {k: dict(v) for k, v in registry.items()}
        seeded = registry_meta.get("seeded") or 0
    for key, row in rows.items():
        for field in ("total", "blocked", "down", "up"):
            if row.get(field):
                rollup.put(field, row[field], key)
        online = max((row.get("online") or {}).values(), default=0)
        if online:
            rollup.put("online", online, key)
    sources_v6 = list({(p.nodename or p.base): p for p in piholes
                       if p.enabled and p.version == 6 and p.status["state"] == "ok"}.values())
    if sources_v6:
        have = set(rollup.year(ctx.year).days())
        start = datetime(ctx.year, 1, 1)
        asked = 0
        while start.date() < ctx.today and asked < 40:
            key = start.strftime("%Y-%m-%d")
            if key not in have and key not in rows and key not in _yir_backfill["done"]:
                _yir_backfill["done"].add(key)
                asked += 1
                parts = [p.daily6(start.timestamp(), (start + timedelta(days=1)).timestamp() - 1) for p in sources_v6]
                if parts and all(parts) and sum(p["total"] for p in parts):
                    rollup.put("total", sum(p["total"] for p in parts), key)
                    rollup.put("blocked", sum(p["blocked"] for p in parts), key)
            start += timedelta(days=1)
        if asked:
            yir.touch()
    year = rollup.year(ctx.year)
    t, lang = ctx.t, ctx.lang
    blocked, total = year.total("blocked"), year.total("total")
    down, up = year.total("down"), year.total("up")
    jan1 = datetime(ctx.year, 1, 1).timestamp()
    seen = sum(1 for d in devices.values() if (d.get("last") or 0) >= jan1)
    new = sum(1 for d in devices.values() if seeded and (d.get("first") or 0) >= max(jan1, seeded + 1))
    screens = []
    if blocked:
        facts = []
        if total:
            facts.append({"label": t("ANTEIL", "SHARE", "PARTE"), "value": f"{ctx.number(blocked / total * 100, 1)} %",
                          "note": t("aller Anfragen", "of all lookups", "de las consultas")})
            facts.append({"label": t("ANFRAGEN", "LOOKUPS", "CONSULTAS"), "value": ctx.number(total),
                          "note": t("an Pi-hole", "to Pi-hole", "a Pi-hole")})
        day, most = year.best_day("blocked")
        if day:
            facts.append({"label": t("STÄRKSTER TAG", "BUSIEST DAY", "DÍA CON MÁS"), "value": ctx.day(day),
                          "note": t(f"{ctx.number(most)} geblockt", f"{ctx.number(most)} blocked", f"{ctx.number(most)} bloqueadas"),
                          "color": "amber"})
        screens.append({
            "id": "blocked", "layout": "chart", "label": t("WERBUNG GEBLOCKT", "ADS BLOCKED", "ANUNCIOS BLOQUEADOS"),
            "color": "green",
            "figure": {"value": ctx.number(blocked), "caption": t("Anfragen geblockt", "lookups blocked", "consultas bloqueadas"),
                       "note": t("Werbung und Tracker, die nie ankamen", "Ads and trackers that never arrived",
                                 "Anuncios y rastreadores que nunca llegaron")},
            "series": {"heading": t("GEBLOCKT JE MONAT", "BLOCKED BY MONTH", "BLOQUEADAS POR MES"), "unit": "",
                       "points": ctx.months(year.by_month("blocked"))},
            "facts": facts[:4]})
    tiles = []
    if down:
        tiles.append({"label": t("GELADEN", "DOWNLOADED", "DESCARGADO"), "value": texts.size(lang, down)[:9],
                      "caption": t("aus dem Internet", "from the internet", "de internet"),
                      "series": [round(v / 1e9, 1) for v in year.by_month("down")][: ctx.today.month]})
    if up:
        tiles.append({"label": t("HOCHGELADEN", "UPLOADED", "SUBIDO"), "value": texts.size(lang, up)[:9],
                      "caption": t("ins Internet", "to the internet", "a internet")})
    if seen:
        tiles.append({"label": t("GERÄTE", "DEVICES", "DISPOSITIVOS"), "value": ctx.number(seen),
                      "caption": t("im Netz gesehen", "seen on the network", "vistos en la red"),
                      "note": t(f"{new} davon neu", f"{new} of them new", f"{new} de ellos nuevos") if new else ""})
    peak_day, peak = year.highest("online")
    if peak:
        tiles.append({"label": t("GLEICHZEITIG", "AT ONCE", "A LA VEZ"), "value": ctx.number(peak),
                      "caption": t("Geräte online, Rekord", "devices online, the record", "dispositivos en línea, récord"),
                      "note": ctx.day(peak_day)})
    for tile in tiles:
        if not tile.get("note"):
            tile.pop("note", None)
        if len(tile.get("series") or []) < 2:
            tile.pop("series", None)
    if len(tiles) >= 2:
        screens.append({"id": "network", "layout": "tiles", "label": t("DEIN HEIMNETZ", "YOUR HOME NETWORK", "TU RED DOMÉSTICA"),
                        "tiles": tiles[:4]})
    if not screens:
        return None
    summary = ({"label": t("GEBLOCKT", "BLOCKED", "BLOQUEADAS"), "value": ctx.number(blocked)[:9], "unit": t("Anfragen", "lookups", "consultas")}
               if blocked else {"label": t("GELADEN", "DOWNLOADED", "DESCARGADO"), "value": texts.size(lang, down)[:9], "unit": ""})
    return {"title": t("Heimnetz", "Home network", "Red doméstica"), "source": t("Aus Network Overview", "From Network Overview", "De Network Overview"),
            "summary": summary, "screens": screens}
