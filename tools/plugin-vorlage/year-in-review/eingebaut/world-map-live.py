sources.SEEN_HOOK = lambda kind, ident: yir.add_unique(kind, str(ident))   # zählt nur, wenn geteilt wird


def year_review(ctx):
    """Year in Review: Flugzeuge, Schiffe und Blitze, die die Karte im Jahr gezeigt hat (jedes einmal am Tag)."""
    year, t = ctx.days, ctx.t
    planes, ships, flashes = year.total("planes"), year.total("ships"), year.total("lightning")
    if not (planes or ships or flashes):
        return None
    screens = []
    if planes:
        facts = []
        day, most = year.best_day("planes")
        if day:
            facts.append({"label": t("STÄRKSTER TAG", "BUSIEST DAY", "DÍA CON MÁS"), "value": ctx.day(day),
                          "note": t(f"{ctx.number(most)} Flugzeuge", f"{ctx.number(most)} aircraft", f"{ctx.number(most)} aviones"),
                          "color": "amber"})
        counted = year.days_with("planes")
        if counted:
            facts.append({"label": t("JE TAG", "PER DAY", "POR DÍA"), "value": ctx.number(planes / counted),
                          "note": t(f"an {counted} Tagen gezählt", f"counted on {counted} days", f"contados en {counted} días")})
        if ships:
            facts.append({"label": t("SCHIFFE", "SHIPS", "BARCOS"), "value": ctx.number(ships)})
        if flashes:
            facts.append({"label": t("BLITZE", "LIGHTNING", "RAYOS"), "value": ctx.number(flashes)})
        screens.append({
            "id": "planes", "layout": "chart", "label": t("FLUGZEUGE AUF DER KARTE", "AIRCRAFT ON THE MAP", "AVIONES EN EL MAPA"),
            "figure": {"value": ctx.number(planes)[:9], "caption": t("Flugzeuge gesehen", "aircraft seen", "aviones vistos"),
                       "note": t("jedes einmal am Tag gezählt", "each counted once a day", "cada uno contado una vez al día")},
            "series": {"heading": t("FLUGZEUGE JE MONAT", "AIRCRAFT BY MONTH", "AVIONES POR MES"), "unit": "",
                       "points": ctx.months(year.by_month("planes"))},
            "facts": facts[:4]})
    tiles = []
    for key, label, caption, color in (
            ("ships", t("SCHIFFE", "SHIPS", "BARCOS"), t("Schiffe gesehen", "ships seen", "barcos vistos"), "cyan"),
            ("lightning", t("BLITZE", "LIGHTNING", "RAYOS"), t("Blitze gezählt", "strikes counted", "rayos contados"), "amber")):
        total = year.total(key)
        if total:
            day, most = year.best_day(key)
            tiles.append({"label": label, "value": ctx.number(total)[:9], "caption": caption, "color": color,
                          "note": t(f"die meisten am {ctx.day(day)}: {ctx.number(most)}", f"most on {ctx.day(day)}: {ctx.number(most)}",
                                    f"más el {ctx.day(day)}: {ctx.number(most)}"),
                          "series": year.by_month(key)[: ctx.today.month if ctx.year == ctx.today.year else 12]})
    if not planes and tiles:
        if len(tiles) == 1:
            tiles.append({"label": t("TAGE", "DAYS", "DÍAS"), "value": ctx.number(max(year.days_with("ships"), year.days_with("lightning"))),
                          "caption": t("mit Daten", "with data", "con datos")})
        screens.append({"id": "map", "layout": "tiles", "label": t("AUF DER KARTE", "ON THE MAP", "EN EL MAPA"), "tiles": tiles})
    summary_key = "planes" if planes else ("ships" if ships else "lightning")
    unit = {"planes": t("Flugzeuge", "aircraft", "aviones"), "ships": t("Schiffe", "ships", "barcos"), "lightning": t("Blitze", "strikes", "rayos")}
    return {"title": "World Map Live", "source": t("Aus World Map Live", "From World Map Live", "De World Map Live"),
            "summary": {"label": t("GESEHEN", "SEEN", "VISTOS"), "value": ctx.number(year.total(summary_key))[:9], "unit": unit[summary_key]},
            "screens": screens}
